"""Retry of requests that never left the bot (DEC-045) on ``Bot`` and ``AsyncBot`` over ``httpx.MockTransport``.

The pauses are replaced by the autouse ``retry_sleeps`` fixture (``conftest.py``): nothing really waits.
"""

from __future__ import annotations

import inspect
import io
import logging
import traceback
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN, FakeUpload, Flavor

from tgforge.bot import DEFAULT_CONNECT_BACKOFF, DEFAULT_CONNECT_RETRIES, AsyncBot, Bot
from tgforge.input_file import InputFile
from tgforge.transport import NetworkError, TimedOut

SECRET = TOKEN.split(":")[1]

UNSENT = [httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout]
"""The ``httpx`` errors raised before a request is sent: retried."""

MAYBE_SENT = [
    httpx.ReadTimeout,
    httpx.WriteTimeout,
    httpx.ReadError,
    httpx.WriteError,
    httpx.RemoteProtocolError,
    httpx.LocalProtocolError,
    httpx.ProxyError,
    httpx.UnsupportedProtocol,
]
"""Every other ``httpx.RequestError`` a transport raises: the request may have been sent, never retried."""


def get_me_answer() -> httpx.Response:
    return httpx.Response(200, content=(RESPONSES / "get_me.json").read_bytes())


class Failing:
    """Raises ``error`` (with the request URL, token included, in its message) ``times`` times, then answers."""

    def __init__(self, error: type[httpx.RequestError], times: int, answer: Callable[[], httpx.Response]) -> None:
        self.error = error
        self.times = times
        self.answer = answer
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        if len(self.requests) <= self.times:
            raise self.error(f"failed on {request.url}", request=request)
        return self.answer()


def always(error: type[httpx.RequestError]) -> Failing:
    return Failing(error, 10**6, get_me_answer)


def full_text(exc: BaseException) -> str:
    return "".join(traceback.format_exception(exc))


@pytest.mark.parametrize("error", UNSENT, ids=lambda e: e.__name__)
def test_unsent_request_is_retried_then_succeeds(flavor: Flavor, retry_sleeps: list[float], error: type) -> None:
    handler = Failing(error, 2, get_me_answer)
    me = flavor.run_one(handler, lambda bot: bot.get_me())
    assert me.username == "order_desk_bot"
    assert len(handler.requests) == 3
    assert retry_sleeps == [0.5, 1.0]


@pytest.mark.parametrize(
    ("error", "expected"),
    [(httpx.ConnectError, NetworkError), (httpx.ConnectTimeout, TimedOut), (httpx.PoolTimeout, TimedOut)],
    ids=lambda e: e.__name__,
)
def test_retries_run_out(flavor: Flavor, retry_sleeps: list[float], error: type, expected: type[Exception]) -> None:
    handler = always(error)
    with pytest.raises(NetworkError) as info:
        flavor.run(handler, lambda bot: bot.get_me())
    exc = info.value
    assert type(exc) is expected
    assert len(handler.requests) == DEFAULT_CONNECT_RETRIES + 1 == 4
    assert retry_sleeps == [0.5, 1.0, 2.0]
    assert isinstance(exc.__cause__, error)
    assert exc.__cause__.__context__ is None  # only the last failure is chained
    assert exc.detail == f"{error.__name__}: failed on https://api.telegram.org/bot<token>/getMe (after 4 attempts)"
    assert TOKEN not in full_text(exc) and SECRET not in full_text(exc)


@pytest.mark.parametrize("error", MAYBE_SENT, ids=lambda e: e.__name__)
def test_errors_after_the_request_may_have_left_are_not_retried(
    flavor: Flavor, retry_sleeps: list[float], error: type
) -> None:
    handler = always(error)
    with pytest.raises(NetworkError) as info:
        flavor.run(handler, lambda bot: bot.send_message("hi", chat_id=1))
    assert len(handler.requests) == 1
    assert retry_sleeps == []
    assert isinstance(info.value.__cause__, error)
    assert "attempts" not in str(info.value)


@pytest.mark.parametrize(
    ("status", "body"),
    [(400, b'{"ok":false,"error_code":400,"description":"Bad Request: chat not found"}'), (502, b"<html>502</html>")],
    ids=["error answer", "BadResponse"],
)
def test_answers_are_not_retried(flavor: Flavor, retry_sleeps: list[float], status: int, body: bytes) -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(status, content=body)

    with pytest.raises(Exception):  # noqa: B017, PT011 (ChatNotFound or BadResponse, tested elsewhere)
        flavor.run(handler, lambda bot: bot.send_message("hi", chat_id=1))
    assert len(requests) == 1
    assert retry_sleeps == []


def test_stream_upload_is_sent_identically_on_the_retry(flavor: Flavor, retry_sleeps: list[float]) -> None:
    reads: list[int] = []

    class Stream(io.BytesIO):
        def read(self, size: int | None = -1, /) -> bytes:
            data = super().read(size)
            reads.append(len(data))
            return data

    upload = FakeUpload("send_document.json")
    failures = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal failures
        if failures == 0:
            failures += 1
            request.read()
            first.append(request.content)
            raise httpx.ConnectError("refused", request=request)
        return upload(request)

    first: list[bytes] = []
    stream = Stream(b"%PDF-1.4 report")
    flavor.run_one(handler, lambda bot: bot.send_document(InputFile(stream, filename="r.pdf"), chat_id=384719265))
    assert reads == [len(b"%PDF-1.4 report")]  # read once, when the request was built
    assert first == [upload.requests[0].content]  # byte for byte, boundary included
    assert upload.parts["document"].content == b"%PDF-1.4 report"
    assert upload.fields() == {"chat_id": "384719265"}
    assert retry_sleeps == [0.5]


def test_call_and_shortcuts_are_retried_too(flavor: Flavor, retry_sleeps: list[float]) -> None:
    handler = Failing(httpx.ConnectError, 1, lambda: httpx.Response(200, content=b'{"ok":true,"result":{"x":1}}'))
    assert flavor.run_one(handler, lambda bot: bot.call("anyNewMethod", a=1)) == {"x": 1}
    assert len(handler.requests) == 2
    assert retry_sleeps == [0.5]


def test_retries_off(flavor: Flavor, retry_sleeps: list[float]) -> None:
    handler = always(httpx.ConnectError)
    with pytest.raises(NetworkError) as info:
        flavor.run(handler, lambda bot: bot.get_me(), connect_retries=0)
    assert len(handler.requests) == 1
    assert retry_sleeps == []
    assert info.value.detail == "ConnectError: failed on https://api.telegram.org/bot<token>/getMe"


def test_backoff_doubles_up_to_30_seconds(flavor: Flavor, retry_sleeps: list[float]) -> None:
    handler = always(httpx.ConnectTimeout)
    with pytest.raises(TimedOut):
        flavor.run(handler, lambda bot: bot.get_me(), connect_retries=7, connect_backoff=3)
    assert len(handler.requests) == 8
    assert retry_sleeps == [3.0, 6.0, 12.0, 24.0, 30.0, 30.0, 30.0]


def test_zero_backoff_retries_at_once(flavor: Flavor, retry_sleeps: list[float]) -> None:
    handler = Failing(httpx.PoolTimeout, 2, get_me_answer)
    flavor.run(handler, lambda bot: bot.get_me(), connect_backoff=0)
    assert retry_sleeps == [0.0, 0.0]


def test_retries_are_logged_without_the_token(
    flavor: Flavor, retry_sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    flavor.run(Failing(httpx.ConnectError, 1, get_me_answer), lambda bot: bot.get_me())
    (record,) = [r for r in caplog.records if r.name == "tgforge.bot"]
    assert record.levelno == logging.WARNING
    assert record.getMessage() == (
        "getMe: the request was not sent (ConnectError: failed on https://api.telegram.org/bot<token>/getMe); "
        "retry 1 of 3 in 0.5 s"
    )
    text = "\n".join(r.getMessage() for r in caplog.records)
    assert TOKEN not in text and SECRET not in text


@pytest.mark.parametrize(
    "options",
    [
        {"connect_retries": -1},
        {"connect_retries": True},
        {"connect_retries": 1.5},
        {"connect_retries": "3"},
        {"connect_backoff": -0.1},
        {"connect_backoff": float("nan")},
        {"connect_backoff": float("inf")},
        {"connect_backoff": True},
        {"connect_backoff": "1"},
    ],
)
def test_bad_options_are_rejected(flavor: Flavor, options: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match=next(iter(options))):
        flavor.make(**options)


def test_options_are_keyword_only_and_the_same_on_both_bots() -> None:
    def options(bot_class: type[Bot] | type[AsyncBot]) -> dict[str, tuple[Any, Any]]:
        parameters = inspect.signature(bot_class).parameters
        names = ("connect_retries", "connect_backoff")
        return {name: (parameters[name].kind, parameters[name].default) for name in names}

    expected = {
        "connect_retries": (inspect.Parameter.KEYWORD_ONLY, DEFAULT_CONNECT_RETRIES),
        "connect_backoff": (inspect.Parameter.KEYWORD_ONLY, DEFAULT_CONNECT_BACKOFF),
    }
    assert options(Bot) == options(AsyncBot) == expected


def test_many_retries_do_not_overflow_the_backoff(flavor: Flavor, retry_sleeps: list[float]) -> None:
    handler = always(httpx.ConnectError)
    with pytest.raises(NetworkError) as info:
        flavor.run(handler, lambda bot: bot.get_me(), connect_retries=2000, connect_backoff=0.5)
    assert type(info.value) is NetworkError
    assert len(handler.requests) == 2001
    assert len(retry_sleeps) == 2000
    assert retry_sleeps[-1] == 30.0
