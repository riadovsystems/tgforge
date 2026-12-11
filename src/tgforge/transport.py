"""Failures that are not Bot API error answers: no answer at all, or an answer that is not a Bot API envelope (DEC-023).

``TelegramError`` (DEC-020) is raised only for ``{"ok": false, "error_code": …}`` answers. Everything else a request
can end with raises a :class:`TransportError`: :class:`NetworkError` when no answer arrived (connection refused, reset,
DNS, proxy, …), :class:`TimedOut` when a timeout expired, :class:`BadResponse` when an answer arrived but is not a Bot
API envelope (an HTML page from a proxy, an empty body, a ``502`` without JSON). The ``httpx`` error, if any, is
chained as ``__cause__``. The bot token never appears in these messages (:func:`redact_token`). The bots retry only a
request that never left them (connect error, connect or pool timeout, DEC-045) before raising :class:`NetworkError` /
:class:`TimedOut`; nothing else is retried automatically.

:class:`UndecodableResult` is neither: Telegram answered ``ok``, so the call was done, but its ``result`` does not
decode into the method's return type (a Bot API addition newer than this release, DEC-165).

The token is also kept out of the log records of ``httpx`` / ``httpcore`` (they log the request URL, ``/bot<token>/…``)
and out of the ``request`` of chained ``httpx`` errors: every bot registers its token with :func:`protect_token`, a
filter on those loggers (DEC-032).
"""

from __future__ import annotations

import functools
import logging
import re
import threading
from collections.abc import Callable
from typing import Any, ClassVar, Final, cast
from urllib.parse import quote

import httpx

__all__ = ["BadResponse", "NetworkError", "TimedOut", "TransportError", "UndecodableResult"]

REDACTED: Final = "<token>"
"""What replaces the bot token in exception messages."""

_BODY_EXCERPT: Final = 200
"""How many characters of a non-envelope body :class:`BadResponse` keeps."""


class TransportError(Exception):
    """A request ended without a Bot API answer: a network failure, a timeout or an answer that is not an envelope.

    Not a ``TelegramError``: those are error answers of the Bot API itself. ``method`` is the Bot API method that was
    called. The ``httpx`` error, if any, is ``__cause__``.
    """

    hint: ClassVar[str] = "Check the network, the proxy and base_url; repeating the request later may succeed."
    """What to do about this error; the exception message ends with it."""

    method: str
    """The Bot API method of the request (``sendMessage``)."""
    detail: str
    """What happened, without the hint."""

    def __init__(self, method: str, detail: str) -> None:
        self.method = method
        self.detail = detail
        super().__init__(f"{method}: {detail}. {self.hint}")

    def __reduce__(self) -> tuple[type[TransportError], tuple[str, str]]:
        return type(self), (self.method, self.detail)


class NetworkError(TransportError):
    """No answer arrived: the connection failed, was reset or was refused, or the proxy failed.

    The request may or may not have reached Telegram, so repeating it can send a message twice.
    """

    hint: ClassVar[str] = "Check the network, the proxy and base_url; the request may or may not have reached Telegram."


class TimedOut(NetworkError):
    """A timeout of the HTTP client expired (connect, read, write or pool).

    As with any :class:`NetworkError`, the request may or may not have reached Telegram.
    """

    hint: ClassVar[str] = (
        "Telegram or the network is slow: retry later or give the bot a client with longer timeouts; "
        "the request may or may not have reached Telegram."
    )


class BadResponse(TransportError):
    """An answer arrived but is not a Bot API envelope (HTML from a proxy, an empty body, a 502 without JSON)."""

    hint: ClassVar[str] = (
        "Something between the bot and the Bot API answered instead of it: check base_url and the proxy, "
        "or retry later if Telegram is down."
    )

    status_code: int
    """HTTP status of the answer."""
    body: str
    """The start of the answer body (at most 200 characters, token redacted)."""

    def __init__(self, method: str, detail: str, *, status_code: int, body: str) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(method, detail)

    def __reduce__(self) -> tuple[Any, tuple[str, str]]:
        return functools.partial(type(self), status_code=self.status_code, body=self.body), (self.method, self.detail)

    @classmethod
    def for_answer(cls, method: str, status_code: int, text: str, reason: str) -> BadResponse:
        """A ``BadResponse`` for an HTTP answer whose body ``text`` (token already redacted) is not an envelope."""
        excerpt = text[:_BODY_EXCERPT] + ("…" if len(text) > _BODY_EXCERPT else "")
        shown = repr(excerpt) if text else "an empty body"
        return cls(
            method,
            f"HTTP {status_code} with {shown} is not a Bot API answer ({reason})",
            status_code=status_code,
            body=excerpt,
        )


class UndecodableResult(Exception):  # noqa: N818 (the name says what the result is, like UndecodableUpdate)
    """Telegram answered ``ok``, but the ``result`` does not decode into the method's return type (DEC-165).

    Usually a Bot API addition newer than this release (a new ``MessageOrigin`` type, say). The call **was done** on
    Telegram's side (the message sent, the query answered): repeating it would do it again. Neither a
    ``TelegramError`` (Telegram refused, nothing done) nor a :class:`TransportError` (no answer, or not a Bot API
    one). :attr:`raw` holds the result as plain JSON, as ``bot.call(...)`` returns it; the ``msgspec`` error is
    ``__cause__``. The message names the method and the decoding error, never the result (user data).
    """

    hint: ClassVar[str] = (
        "The call succeeded on Telegram's side, do not repeat it; error.raw holds the result as plain JSON. "
        "This release may be older than the Bot API: upgrade tgforge, or make this call with bot.call(...), "
        "which returns the result as plain JSON."
    )
    """What to do about this error; the exception message ends with it."""

    method: str
    """The Bot API method of the request (``sendMessage``)."""
    raw: Any
    """The result as plain decoded JSON (``dict``, ``list``, ``str``, ``int``, ``bool``…), as ``bot.call`` gives it."""
    reason: str
    """Why decoding failed: the ``msgspec`` error message, token redacted."""

    def __init__(self, method: str, raw: Any, reason: str) -> None:
        self.method = method
        self.raw = raw
        self.reason = reason
        super().__init__(f"{method}: the result could not be decoded: {reason}. {self.hint}")

    def __reduce__(self) -> tuple[type[UndecodableResult], tuple[str, Any, str]]:
        return type(self), (self.method, self.raw, self.reason)


def _token_forms(token: str) -> set[str]:
    """``token`` as is and URL-quoted, the ways it can appear in a URL or a message."""
    return {token, quote(token, safe=""), quote(token)}


def redact_token(text: str, token: str) -> str:
    """``text`` with ``token`` (as is and URL-quoted) replaced by ``<token>``."""
    if not token:
        return text
    for form in _token_forms(token):
        text = text.replace(form, REDACTED)
    return text


def redact_exception(exc: BaseException, token: str) -> None:
    """Remove ``token`` from ``exc`` and from every exception chained to it or grouped in it, in place.

    Redacts the string arguments and notes (DEC-023), ``strerror`` / ``filename`` / ``filename2`` of an ``OSError``,
    and, for ``httpx`` errors, the URL of the attached ``request`` (DEC-032). Sub-exceptions of an exception group are
    visited like chained ones; the group's own message cannot be changed (it is read-only).
    """
    _redact_exception(exc, functools.partial(redact_token, token=token))


def _redact_exception(exc: BaseException, redact: Callable[[str], str]) -> None:
    """:func:`redact_exception` with any text substitution ``redact``."""
    pending: list[BaseException] = [exc]
    seen: set[int] = set()
    while pending:
        current = pending.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        current.args = tuple(redact(a) if isinstance(a, str) else a for a in current.args)
        notes = getattr(current, "__notes__", None)
        if isinstance(notes, list):
            redacted = [redact(n) if isinstance(n, str) else n for n in cast("list[object]", notes)]
            current.__notes__ = cast("list[str]", redacted)  # add_note() adds str; anything else stays as it was
        if isinstance(current, OSError):  # str() reads these attributes, not args
            for name in ("strerror", "filename", "filename2"):
                value = getattr(current, name)
                if isinstance(value, str):
                    setattr(current, name, redact(value))
        if isinstance(current, httpx.HTTPError):
            _redact_request(current, redact)
        pending.extend(linked for linked in (current.__cause__, current.__context__) if linked is not None)
        if isinstance(current, BaseExceptionGroup):
            pending.extend(cast("BaseExceptionGroup[BaseException]", current).exceptions)


def _redact_request(exc: httpx.HTTPError, redact: Callable[[str], str]) -> None:
    """Replace the ``request`` of an ``httpx`` error (and of its ``response``) by a copy with a redacted URL.

    The copy keeps the method, the redacted URL (``bot%3Ctoken%3E``: ``httpx`` quotes ``<`` and ``>``) and the headers;
    the body is dropped.
    """
    try:
        request = exc.request
    except RuntimeError:  # httpx raises it when no request is attached
        return
    url = str(request.url)
    redacted = redact(url)
    if redacted == url:
        return
    copy = httpx.Request(request.method, redacted, headers=request.headers)
    exc.request = copy
    if isinstance(exc, httpx.HTTPStatusError):
        exc.response.request = copy


_HTTP_LOGGERS: Final = (
    "httpx",
    "httpcore",
    "httpcore.connection",
    "httpcore.http11",
    "httpcore.http2",
    "httpcore.proxy",
    "httpcore.socks",
    "hpack",
    "hpack.hpack",
    "hpack.table",
)
"""The loggers of ``httpx``, ``httpcore`` and ``hpack`` (HTTP/2 header compression, used by ``h2``; it logs the
``:path`` header with the token at ``DEBUG``). A logger's filter sees only the records of that very logger (not those
of its children), so each name gets the filter (DEC-032)."""


_TOKEN_SHAPE: Final = re.compile(r"(\d+):([A-Za-z0-9_-]+)")
"""A Bot API token: the bot id, ``:`` and the secret."""

_TOKEN_START: Final = re.compile(r"(\d+)(?::|%3[Aa])(?=([A-Za-z0-9_-]+))")
"""Where a token may start in a text (``:`` also URL-quoted); the secret is looked at, not consumed, so a near miss
(``12:345:secret``) cannot hide a token that starts inside it."""

_tokens: set[str] = set()
"""Every token given to :func:`protect_token` in this process (DEC-032)."""

_secrets: dict[str, tuple[str, ...]] = {}
"""Secrets of the registered tokens by bot id; read without a lock (a lookup), changed only under ``_tokens_lock``."""

_odd_tokens: tuple[str, ...] = ()
"""Registered tokens not shaped like ``<id>:<secret>`` (a test, a custom server); replaced one by one, normally none."""

_tokens_lock: Final = threading.Lock()


def _redact_registered(text: str) -> str:
    """``text`` with every registered token (as is and URL-quoted) replaced by ``<token>``.

    One scan for token-shaped text with a dictionary lookup per candidate, so the cost does not grow with the number
    of registered tokens.
    """
    if _secrets and (":" in text or "%3" in text):
        parts: list[str] = []
        end = 0
        for match in _TOKEN_START.finditer(text):
            if match.start() < end:
                continue
            digits, secret = match.group(1), match.group(2)
            for offset in range(len(digits)):
                known = next((s for s in _secrets.get(digits[offset:], ()) if secret.startswith(s)), None)
                if known is not None:
                    parts += (text[end : match.start() + offset], REDACTED)
                    end = match.end() + len(known)
                    break
        if parts:
            text = "".join(parts) + text[end:]
    for token in _odd_tokens:
        text = redact_token(text, token)
    return text


class _TokenLogFilter(logging.Filter):
    """Replaces every registered bot token in a log record with ``<token>``; never drops a record (DEC-032).

    A record whose message contains a token (also inside ``bytes`` arguments, rendered as ``b'…'``) gets the redacted
    text as ``record.msg`` and no ``args``; an attached exception is redacted in place like a raised one.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        if not _tokens:
            return True
        try:
            message = record.getMessage()
        except Exception:  # a broken log call: leave it to the handler to report  # noqa: BLE001
            return True
        redacted = _redact_registered(message)
        if redacted != message:
            record.msg = redacted
            record.args = ()
        if record.exc_info and record.exc_info[1] is not None:
            _redact_exception(record.exc_info[1], _redact_registered)
            record.exc_text = None
        return True


_LOG_FILTER: Final = _TokenLogFilter()


def protect_token(token: str) -> None:
    """Redact ``token`` in the log records of ``httpx``, ``httpcore`` and ``hpack`` from now on, in the whole process.

    Adds one filter to each of their loggers (again, if something removed it); their levels, handlers and propagation
    are left as they are, and no other logger is touched. Every bot calls it when created and before each request.
    """
    global _odd_tokens  # noqa: PLW0603 (a process-wide registry, replaced as a whole)
    if token and token not in _tokens:
        with _tokens_lock:
            if token not in _tokens:
                shaped = _TOKEN_SHAPE.fullmatch(token)
                if shaped:
                    bot_id, secret = shaped.groups()
                    _secrets[bot_id] = tuple(sorted((*_secrets.get(bot_id, ()), secret), key=len, reverse=True))
                else:
                    _odd_tokens = (*_odd_tokens, token)
                _tokens.add(token)
    for name in _HTTP_LOGGERS:
        logging.getLogger(name).addFilter(_LOG_FILTER)
