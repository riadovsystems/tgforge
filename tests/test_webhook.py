"""Webhook building blocks (DEC-048, DEC-064) on both bots: ``process_update`` with the body as bytes, ``str``, a
decoded ``dict`` or an ``Update``; undecodable bodies reaching ``on_error``; ``check_secret_token``; and a view written
the way a web framework calls it, with no framework installed.

Every test that captures logs also checks that the token is not in them (DEC-032).
"""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import msgspec
import pytest
from conftest import TOKEN, Flavor, record_errors

import tgforge.webhook
from tgforge._generated.types import Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES, update_kind_payload
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import UndecodableUpdate
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token

FIXTURES = Path(__file__).parent / "fixtures"
SAMPLES = sorted(path.name for path in (FIXTURES / "updates").glob("*.json"))
SECRET = "s3cret_Webhook-token"  # noqa: S105 (a test value)

# An update this version cannot decode (an unknown ChatMember status), from the DEC-029 recording.
_RECORDED = json.loads((FIXTURES / "responses" / "get_updates_unknown_member_status.json").read_bytes())
UNKNOWN_STATUS = _RECORDED["result"][1]


def _body(name: str) -> bytes:
    return (FIXTURES / "updates" / name).read_bytes()


def _forms(name: str) -> dict[str, Any]:
    """The same recorded update as each form ``process_update`` takes."""
    body = _body(name)
    return {
        "bytes": body,
        "bytearray": bytearray(body),
        "str": body.decode("utf-8"),
        "dict": json.loads(body),
        "Update": msgspec.json.decode(body, type=Update, dec_hook=dec_hook),
    }


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)  # dispatch only: no automatic answers (DEC-087)
    yield made
    flavor.close(made)


@pytest.fixture
def logs(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    caplog.set_level(logging.DEBUG)
    yield caplog
    assert TOKEN not in caplog.text
    assert all(TOKEN not in record.getMessage() for record in caplog.records)


def process(bot: Bot | AsyncBot, data: Any) -> None:
    """``bot.process_update(data)``, awaited on ``AsyncBot``; it returns ``None`` on both."""
    if isinstance(bot, AsyncBot):
        assert asyncio.run(bot.process_update(data)) is None
    else:
        assert bot.process_update(data) is None


def make(is_async: bool, body: Callable[..., Any]) -> Callable[..., Any]:
    """A function of the kind the bot takes, with ``body``'s arity, running ``body`` (a coroutine result is awaited)."""
    if is_async:

        async def async_function(*args: Any) -> None:
            result = body(*args)
            if asyncio.iscoroutine(result):
                await result

        async_function.__signature__ = inspect.signature(body)  # type: ignore[attr-defined]
        return async_function

    def sync_function(*args: Any) -> None:
        body(*args)

    sync_function.__signature__ = inspect.signature(body)  # type: ignore[attr-defined]
    return sync_function


def every_kind(bot: Bot | AsyncBot, flavor: Flavor) -> list[tuple[str, Any]]:
    """A recording handler for every kind; returns the list of ``(kind, payload)`` they get."""
    calls: list[tuple[str, Any]] = []

    def recorder(kind: str) -> Callable[[Any], None]:
        return lambda payload: calls.append((kind, payload))

    for kind in UPDATE_KIND_TYPES:
        getattr(bot, f"on_{kind}")()(make(flavor.is_async, recorder(kind)))
    return calls


# --- process_update ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", SAMPLES)
def test_each_form_of_a_recorded_update_reaches_the_same_handler(flavor: Flavor, name: str) -> None:
    expected = update_kind_payload(msgspec.json.decode(_body(name), type=Update, dec_hook=dec_hook))
    assert expected is not None
    for form, data in _forms(name).items():
        bot = flavor.make(auto_answer_callbacks=False)
        calls = every_kind(bot, flavor)
        errors = record_errors(bot)
        process(bot, data)
        flavor.close(bot)
        assert calls == [expected], form
        assert errors == [], form


def test_an_update_object_is_dispatched_as_it_is(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    update = _forms("message_private.json")["Update"]
    calls = every_kind(bot, flavor)
    process(bot, update)
    assert calls == [("message", update.message)]
    assert calls[0][1] is update.message


def test_the_update_goes_through_middleware(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    seen: list[Any] = []

    def through(update: Update, call_next: Callable[[], Any]) -> Any:
        seen.append(("middleware", update.update_id))
        return call_next()

    bot.middleware(make(flavor.is_async, through))
    bot.on_message()(make(flavor.is_async, lambda message: seen.append(("handler", message.text))))
    process(bot, _body("message_private.json"))
    assert seen == [("middleware", 918273650), ("handler", "Hi! What can you do?")]


def test_a_handler_error_reaches_on_error_and_does_not_leave(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    boom = ValueError("boom")

    def fail(message: Any) -> None:
        raise boom

    bot.on_message()(make(flavor.is_async, fail))
    errors = record_errors(bot)
    process(bot, _body("message_private.json"))
    assert len(errors) == 1
    assert errors[0][0] is boom
    assert errors[0][1].update_id == 918273650


def test_runs_in_the_callers_thread_and_task(flavor: Flavor) -> None:
    """No workers (DEC-047): the handler runs in the calling thread, inside the calling task, and is done on return."""
    where: list[Any] = []
    bot = flavor.make()
    if isinstance(bot, AsyncBot):

        async def on_message(message: Any) -> None:
            where.append((threading.current_thread(), asyncio.current_task()))

        bot.on_message()(on_message)

        async def main() -> Any:
            await bot.process_update(_body("message_private.json"))
            assert len(where) == 1
            return asyncio.current_task()

        task = asyncio.run(main())
        assert where == [(threading.current_thread(), task)]
    else:
        bot.on_message()(lambda message: where.append(threading.current_thread()))
        bot.process_update(_body("message_private.json"))
        assert where == [threading.current_thread()]
    flavor.close(bot)


def test_data_is_positional_only(flavor: Flavor) -> None:
    bot = flavor.make()
    with pytest.raises(TypeError):
        bot.process_update(data=b"{}")  # type: ignore[call-arg]
    flavor.close(bot)


@pytest.mark.parametrize("data", [123, None, [{"update_id": 1}], memoryview(b"{}")], ids=repr)
def test_other_types_are_a_type_error(flavor: Flavor, bot: Bot | AsyncBot, data: Any) -> None:
    with pytest.raises(TypeError, match="process_update takes the request body"):
        process(bot, data)


# --- undecodable bodies ---------------------------------------------------------------------------------------------

NOT_JSON_DICTS = [{"message": {"text": "\ud83d"}}, {"message": {"when": object()}}]
"""Dicts ``msgspec`` cannot encode: a lone surrogate (``json.loads`` of ``"\\ud83d"`` gives one), an object."""


@pytest.mark.parametrize(
    "body", [b"not json", b"", b'{"update_id": 1', "\ud800", b"\xff\xfe", *NOT_JSON_DICTS], ids=repr
)
def test_a_malformed_body_reaches_on_error(
    flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture, body: Any
) -> None:
    seen: list[Any] = []
    bot.middleware(make(flavor.is_async, lambda update, call_next: seen.append(update)))
    errors = record_errors(bot)
    process(bot, body)
    assert seen == []  # nothing to dispatch: no update_id
    ((error, update),) = errors
    assert isinstance(error, UndecodableUpdate)
    assert update is None and error.update is None
    assert error.raw is body  # not JSON: the body as it was given
    if isinstance(body, dict):
        assert isinstance(error.__cause__, (TypeError, UnicodeEncodeError))
    else:
        assert isinstance(error.__cause__, msgspec.DecodeError)
    assert str(error).startswith("an update without a readable update_id could not be decoded: ")
    warnings = [r for r in logs.records if r.levelno >= logging.WARNING]
    assert [(r.name, r.levelno) for r in warnings] == [("tgforge.bot", logging.WARNING)]
    assert warnings[0].getMessage().startswith("process_update: skipped an update without a readable update_id")


@pytest.mark.parametrize("value", ["\ud83d", object()], ids=["lone-surrogate", "object"])
def test_a_dict_that_cannot_be_encoded_goes_through_middleware_then_on_error(
    flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture, value: Any
) -> None:
    data = {"update_id": 77, "message": {"text": value}}
    seen: list[Any] = []

    def through(update: Update, call_next: Callable[[], Any]) -> Any:
        seen.append(update)
        return call_next()

    bot.middleware(make(flavor.is_async, through))
    errors = record_errors(bot)
    process(bot, data)
    ((error, update),) = errors
    assert update == Update(update_id=77)
    assert seen == [update] and seen[0] is update
    assert isinstance(error, UndecodableUpdate)
    assert error.raw is data and error.update is update
    assert isinstance(error.__cause__, (TypeError, UnicodeEncodeError))
    (warning,) = [r for r in logs.records if r.levelno >= logging.WARNING]
    assert warning.getMessage().startswith("process_update: update 77 is dispatched without a kind")


@pytest.mark.parametrize("update_id", [True, "77", None])
def test_a_dict_without_an_int_update_id_that_cannot_be_encoded(
    flavor: Flavor, bot: Bot | AsyncBot, update_id: Any
) -> None:
    errors = record_errors(bot)
    process(bot, {"update_id": update_id, "x": object()})
    ((error, update),) = errors
    assert isinstance(error, UndecodableUpdate) and update is None


@pytest.mark.parametrize("form", ["bytes", "str", "dict"])
def test_an_update_of_a_newer_bot_api_reaches_on_error_after_middleware(
    flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture, form: str
) -> None:
    body = json.dumps(UNKNOWN_STATUS)
    data = {"bytes": body.encode(), "str": body, "dict": UNKNOWN_STATUS}[form]
    seen: list[Any] = []

    def through(update: Update, call_next: Callable[[], Any]) -> Any:
        seen.append(update)
        return call_next()

    bot.middleware(make(flavor.is_async, through))
    errors = record_errors(bot)
    process(bot, data)
    ((error, update),) = errors
    assert seen == [update] and seen[0] is update  # the kind-less update went through middleware first
    assert update == Update(update_id=UNKNOWN_STATUS["update_id"])
    assert isinstance(error, UndecodableUpdate)
    assert error.update is update
    assert error.raw == UNKNOWN_STATUS
    assert isinstance(error.__cause__, msgspec.ValidationError)
    assert "status" in error.reason
    (warning,) = [r for r in logs.records if r.levelno >= logging.WARNING]
    assert warning.getMessage().startswith(
        f"process_update: update {UNKNOWN_STATUS['update_id']} is dispatched without a kind, it failed to decode"
    )


@pytest.mark.parametrize("body", [b"[]", b'"text"', b"{}", b'{"update_id": "7"}'], ids=repr)
def test_json_that_is_not_an_update_reaches_on_error_with_none(
    flavor: Flavor, bot: Bot | AsyncBot, body: bytes
) -> None:
    errors = record_errors(bot)
    process(bot, body)
    ((error, update),) = errors
    assert isinstance(error, UndecodableUpdate)
    assert update is None
    assert error.raw == json.loads(body)
    assert isinstance(error.__cause__, msgspec.ValidationError)


def test_without_on_error_a_malformed_body_is_logged_once(flavor: Flavor, logs: pytest.LogCaptureFixture) -> None:
    bot = flavor.make()
    process(bot, b"<html>")
    flavor.close(bot)
    records = [r for r in logs.records if r.levelno >= logging.WARNING]
    assert [(r.name, r.levelno) for r in records] == [("tgforge.bot", logging.WARNING)]


def test_no_token_in_the_reason_or_logs(flavor: Flavor, bot: Bot | AsyncBot, logs: pytest.LogCaptureFixture) -> None:
    """A body that names the token (it cannot know it, but a test makes sure) does not put it in the log or reason."""
    errors = record_errors(bot)
    process(bot, f'{{"update_id": "{TOKEN}"}}')
    ((error, _),) = errors
    assert TOKEN not in error.reason
    assert TOKEN not in str(error)


# --- check_secret_token ---------------------------------------------------------------------------------------------


def test_the_header_name() -> None:
    assert SECRET_TOKEN_HEADER == "X-Telegram-Bot-Api-Secret-Token"  # noqa: S105 (a header name)


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        (SECRET, True),
        (SECRET.encode(), True),
        (None, False),
        ("", False),
        (b"", False),
        ("wrong", False),
        (SECRET + "x", False),
        (SECRET[:-1], False),
        (SECRET.upper(), False),
        (" " + SECRET, False),
        ("sécret", False),
        ("\ud800", False),
    ],
    ids=repr,
)
def test_check_secret_token(header: Any, expected: bool) -> None:
    assert check_secret_token(header, SECRET) is expected


def test_the_comparison_is_constant_time(monkeypatch: pytest.MonkeyPatch) -> None:
    compared: list[tuple[bytes, bytes]] = []
    original = tgforge.webhook.hmac.compare_digest

    def compare_digest(a: bytes, b: bytes) -> bool:
        compared.append((a, b))
        return original(a, b)

    monkeypatch.setattr(tgforge.webhook.hmac, "compare_digest", compare_digest)
    assert check_secret_token("guess", SECRET) is False
    assert compared == [(b"guess", SECRET.encode())]


@pytest.mark.parametrize("secret", ["", "a" * 257, "with space", "slash/", "ключ"], ids=repr)
def test_a_secret_that_set_webhook_rejects_is_a_value_error(secret: str) -> None:
    with pytest.raises(ValueError, match="1-256 characters") as raised:
        check_secret_token(secret or "x", secret)
    if secret:
        assert secret not in str(raised.value)  # a secret stays out of the message


def test_the_longest_secret_is_accepted() -> None:
    secret = "A-z_9" * 51 + "x"
    assert len(secret) == 256
    assert check_secret_token(secret, secret) is True


def test_wrong_argument_types() -> None:
    with pytest.raises(TypeError, match="secret_token must be a str"):
        check_secret_token(SECRET, SECRET.encode())  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="header must be"):
        check_secret_token(123, SECRET)  # type: ignore[arg-type]


# --- a framework view ----------------------------------------------------------------------------------------------


class Request:
    """What a web framework hands a view: headers looked up ignoring case, and the raw body."""

    def __init__(self, body: bytes, headers: dict[str, str] | None = None) -> None:
        self.body = body
        self._headers = {name.lower(): value for name, value in (headers or {}).items()}

    def header(self, name: str) -> str | None:
        return self._headers.get(name.lower())


def sync_view(bot: Bot, request: Request) -> int:
    if not check_secret_token(request.header(SECRET_TOKEN_HEADER), SECRET):
        return 403
    bot.process_update(request.body)
    return 200


async def async_view(bot: AsyncBot, request: Request) -> int:
    if not check_secret_token(request.header(SECRET_TOKEN_HEADER), SECRET):
        return 403
    await bot.process_update(request.body)
    return 200


@pytest.mark.parametrize(
    ("headers", "status"),
    [
        ({"X-Telegram-Bot-Api-Secret-Token": SECRET}, 200),
        ({"x-telegram-bot-api-secret-token": SECRET}, 200),
        ({"X-Telegram-Bot-Api-Secret-Token": "wrong"}, 403),
        ({}, 403),
    ],
    ids=["right", "right-lowercase-name", "wrong", "missing"],
)
def test_a_framework_view(flavor: Flavor, headers: dict[str, str], status: int) -> None:
    texts: list[str] = []
    requests = [Request(_body("message_private.json"), headers), Request(b"garbage", headers)]
    bot = flavor.make()
    bot.on_message()(make(flavor.is_async, lambda message: texts.append(message.text)))
    errors = record_errors(bot)
    if isinstance(bot, AsyncBot):

        async def serve() -> list[int]:
            return [await async_view(bot, request) for request in requests]

        statuses = asyncio.run(serve())
    else:
        assert isinstance(bot, Bot)
        statuses = [sync_view(bot, request) for request in requests]
    flavor.close(bot)
    assert statuses == [status, status]  # an undecodable body is still answered 200: Telegram must not resend it
    if status == 200:
        assert texts == ["Hi! What can you do?"]
        assert [type(error) for error, _ in errors] == [UndecodableUpdate]
    else:
        assert texts == []
        assert errors == []
