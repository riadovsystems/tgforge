"""Decoding a Bot API answer: the envelope, the result, a ``getUpdates`` batch one update at a time, and the error of a
failed download (DEC-016, DEC-022, DEC-029, DEC-044, DEC-136, DEC-165). The answer has been read already; nothing here
waits."""

from __future__ import annotations

import functools
from typing import TYPE_CHECKING, Any, Final

import msgspec

from tgforge._core.log import bot_logger
from tgforge._generated.errors import TelegramError, TooManyRequests, error_for
from tgforge._generated.types import ResponseParameters, Update, dec_hook
from tgforge.transport import BadResponse, UndecodableResult, redact_token

if TYPE_CHECKING:
    import httpx

    from tgforge.dispatcher import UndecodableUpdate

__all__ = [
    "DOWNLOAD",
    "UPDATES",
    "Envelope",
    "UpdateBatch",
    "bad_response",
    "decode_update",
    "decode_updates",
    "download_error",
    "parse",
    "result_decoder",
    "retry_after_header",
    "undecodable_update",
]


DOWNLOAD: Final = "download"
"""The name a failed download is reported under (``TransportError.method``): it calls no Bot API method."""


class Envelope(msgspec.Struct):
    """A Bot API answer: ``result`` on success, ``error_code`` / ``description`` / ``parameters`` on failure."""

    ok: bool
    result: msgspec.Raw = msgspec.field(default_factory=msgspec.Raw)
    error_code: int = 0
    description: str = ""
    parameters: ResponseParameters | None = None


ENVELOPE_DECODER: Final = msgspec.json.Decoder(Envelope)


class UpdateId(msgspec.Struct):
    """Only the ``update_id`` of an update, read when the whole update fails to decode (DEC-029)."""

    update_id: int


UPDATES: Final = list[Update]
"""The return type of ``getUpdates``, whose result is decoded per update (DEC-029)."""

RAW_LIST_DECODER: Final = msgspec.json.Decoder(list[msgspec.Raw])
UPDATE_DECODER: Final = msgspec.json.Decoder(Update, dec_hook=dec_hook)
UPDATE_ID_DECODER: Final = msgspec.json.Decoder(UpdateId)


class UpdateBatch(list[Update]):
    """A ``getUpdates`` result: the updates, plus ``undecodable``, the entries that failed to decode (DEC-044).

    Still a ``list[Update]`` to the caller; the dispatcher reads ``undecodable`` and reports each entry to the error
    handler after dispatching the batch. Nothing is kept on the bot, so a batch nobody dispatches costs nothing.
    """

    __slots__ = ("undecodable",)

    def __init__(self) -> None:
        super().__init__()
        self.undecodable: list[UndecodableUpdate] = []


@functools.cache
def result_decoder(return_type: Any) -> msgspec.json.Decoder[Any]:
    """A decoder of ``return_type`` with the generated ``dec_hook``, built once per return type."""
    return msgspec.json.Decoder(return_type, dec_hook=dec_hook)


def bad_response(method: str, response: httpx.Response, reason: str, token: str) -> BadResponse:
    """The ``BadResponse`` of an answer that is not a Bot API envelope; the token redacted from the body and reason."""
    text = redact_token(response.content.decode("utf-8", errors="replace"), token)
    return BadResponse.for_answer(method, response.status_code, text, redact_token(reason, token))


def parse(method: str, response: httpx.Response, return_type: Any, token: str) -> Any:
    """``result`` of a Bot API answer; ``TelegramError`` for an error answer, ``BadResponse`` for anything else.

    An ``ok`` answer whose ``result`` does not decode into ``return_type`` raises :class:`UndecodableResult` with the
    result as plain JSON and the ``msgspec`` error chained (DEC-165).
    """
    try:
        envelope = ENVELOPE_DECODER.decode(response.content)
    except msgspec.DecodeError as exc:  # also ValidationError: JSON, but not an envelope
        raise bad_response(method, response, str(exc), token) from None
    if not envelope.ok:
        # An envelope without error_code (not seen from Telegram) still gets a class by its HTTP status.
        error_code = envelope.error_code or response.status_code
        description = redact_token(envelope.description, token)
        raise error_for(error_code, description, envelope.parameters)
    if not envelope.result:
        raise bad_response(method, response, "ok without a result", token)
    try:
        if return_type == UPDATES:
            return decode_updates(envelope.result, token)
        return result_decoder(return_type).decode(envelope.result)
    except msgspec.DecodeError as exc:  # a ValidationError: the envelope itself was valid JSON
        reason = redact_token(str(exc), token)
        raise UndecodableResult(method, result_decoder(Any).decode(envelope.result), reason) from exc


def decode_updates(result: msgspec.Raw, token: str) -> list[Update]:
    """The updates of a ``getUpdates`` result, decoded one by one so that one bad update cannot fail the batch.

    An update that fails to decode (e.g. a ``ChatMember.status`` newer than this release, DEC-016) becomes
    ``Update(update_id=…)`` without a kind, like an unknown kind (DEC-019); one whose ``update_id`` cannot be read is
    left out. Either way a warning is logged (DEC-029) and an :class:`~tgforge.errors.UndecodableUpdate` with the raw
    JSON, chaining the decoding error, is collected in the result's ``undecodable`` for the dispatcher to report after
    the batch (DEC-044). A result that is not a JSON array still raises.
    """
    updates = UpdateBatch()
    for raw in RAW_LIST_DECODER.decode(result):
        update, undecodable = decode_update(raw, raw, "getUpdates", "returned", token)
        if update is not None:
            updates.append(update)
        if undecodable is not None:
            updates.undecodable.append(undecodable)
    return updates


def decode_update(
    raw: bytes | msgspec.Raw, body: object, where: str, done: str, token: str
) -> tuple[Update | None, UndecodableUpdate | None]:
    """One update from its JSON ``raw``: ``(update, None)`` or, when it fails to decode, ``(kind-less update,
    UndecodableUpdate)``.

    The kind-less ``Update(update_id=…)`` is ``None`` when even the ``update_id`` cannot be read. A warning naming
    ``where`` (``getUpdates``, ``process_update``) and what is ``done`` with the update is logged (DEC-029); the
    :class:`~tgforge.errors.UndecodableUpdate` carries the decoded JSON, or ``body`` as it was given when ``raw`` is not
    JSON at all (a webhook body, DEC-048), and chains the ``msgspec`` error.
    """
    try:
        return UPDATE_DECODER.decode(raw), None
    except msgspec.DecodeError as exc:  # a ValidationError, or malformed JSON in a webhook body
        error = exc
    try:
        update_id: int | None = UPDATE_ID_DECODER.decode(raw).update_id
    except msgspec.DecodeError:
        update_id = None
    try:
        payload: Any = msgspec.json.decode(raw)
    except msgspec.DecodeError:  # not JSON: the body as it was given
        payload = body
    return undecodable_update(error, update_id, payload, where, done, token)


def undecodable_update(
    error: Exception, update_id: int | None, payload: Any, where: str, done: str, token: str
) -> tuple[Update | None, UndecodableUpdate]:
    """The kind-less ``Update(update_id=…)`` (``None`` without an id) and the :class:`UndecodableUpdate` of an update
    that failed to decode with ``error``; the warning of DEC-029 naming ``where`` is logged."""
    from tgforge.dispatcher import UndecodableUpdate  # defined in the public module, which imports this one

    reason = redact_token(str(error), token)
    update: Update | None = None
    if update_id is None:
        bot_logger.warning("%s: skipped an update without a readable update_id: %s", where, reason)
    else:
        bot_logger.warning(
            "%s: update %d is %s without a kind, it failed to decode: %s", where, update_id, done, reason
        )
        update = Update(update_id=update_id)
    undecodable = UndecodableUpdate(payload, update, reason)
    undecodable.__cause__ = error
    return update, undecodable


def retry_after_header(response: httpx.Response) -> int | None:
    """The ``Retry-After`` header of a 429 download answer in whole seconds, or ``None`` when absent or not a number
    of seconds (an HTTP date is not used: Telegram counts in seconds)."""
    value = response.headers.get("Retry-After", "").strip()
    return int(value) if value.isascii() and value.isdigit() else None


def download_error(response: httpx.Response, token: str) -> TelegramError | BadResponse:
    """The error for a download answered with a status other than 2xx (body already read): the ``TelegramError`` of a
    Bot API error answer (``NotFound`` for a 404), else ``BadResponse``.

    A 429 takes its ``retry_after`` from the answer's ``parameters``, else from a ``Retry-After`` header in seconds;
    with such a header even a body that is not an envelope is a ``TooManyRequests``, so the flood retry of
    ``download()`` can wait it out (DEC-136).
    """
    error: TelegramError | BadResponse
    try:
        parse(DOWNLOAD, response, Any, token)
    except (TelegramError, BadResponse) as exc:
        error = exc
    else:
        error = bad_response(DOWNLOAD, response, "an error status with an ok answer", token)
    if response.status_code != 429 or (isinstance(error, TooManyRequests) and error.retry_after is not None):
        return error
    retry_after = retry_after_header(response)
    if retry_after is None or not isinstance(error, (TooManyRequests, BadResponse)):
        return error
    if isinstance(error, TooManyRequests):
        parameters = msgspec.structs.replace(error.parameters or ResponseParameters(), retry_after=retry_after)
        return TooManyRequests(error.error_code, error.description, parameters)
    description = f"Too Many Requests: retry after {retry_after}"
    return TooManyRequests(429, description, ResponseParameters(retry_after=retry_after))
