"""Retry of calls refused with ``TooManyRequests`` after ``retry_after`` (DEC-085) on ``Bot`` and ``AsyncBot``.

Scripted answers over ``httpx.MockTransport``; the pauses are recorded by the autouse ``retry_sleeps`` fixture
(``conftest.py``), so nothing really waits.
"""

from __future__ import annotations

import inspect
import io
import logging
import traceback
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN, Flavor

from tgforge._generated.errors import ServerError, TooManyRequests
from tgforge.bot import DEFAULT_FLOOD_RETRIES, DEFAULT_MAX_RETRY_AFTER, AsyncBot, Bot
from tgforge.input_file import InputFile
from tgforge.types import Chat, Message

SECRET = TOKEN.split(":")[1]

Answer = httpx.Response | type[httpx.RequestError]


def flood(retry_after: int | None = 5) -> httpx.Response:
    """A 429 answer; its description carries the token to check that it never leaks."""
    body: dict[str, Any] = {
        "ok": False,
        "error_code": 429,
        "description": f"Too Many Requests: retry after {retry_after} (bot{TOKEN})",
    }
    if retry_after is not None:
        body["parameters"] = {"retry_after": retry_after}
    return httpx.Response(429, json=body)


def recorded(name: str) -> httpx.Response:
    return httpx.Response(200, content=(RESPONSES / name).read_bytes())


class Script:
    """Gives the scripted answers in order (an ``httpx`` error class is raised instead), the last one forever."""

    def __init__(self, *answers: Answer) -> None:
        self.answers = list(answers)
        self.requests: list[httpx.Request] = []
        self.bodies: list[bytes] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.bodies.append(request.read())
        self.requests.append(request)
        answer = self.answers[min(len(self.requests), len(self.answers)) - 1]
        if isinstance(answer, type):
            raise answer("refused", request=request)
        return answer


def full_text(exc: BaseException) -> str:
    return "".join(traceback.format_exception(exc))


def test_flood_then_success_waits_retry_after_once(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(flood(7), recorded("send_message.json"))
    message = flavor.run_one(script, lambda bot: bot.send_message("hi", chat_id=1))
    assert message.message_id
    assert len(script.requests) == 2
    assert retry_sleeps == [7.0]
    assert script.bodies[0] == script.bodies[1]


def test_flood_four_times_is_raised_after_three_retries(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(flood(3))
    with pytest.raises(TooManyRequests) as info:
        flavor.run(script, lambda bot: bot.send_message("hi", chat_id=1))
    assert len(script.requests) == DEFAULT_FLOOD_RETRIES + 1 == 4
    assert retry_sleeps == [3.0, 3.0, 3.0]
    assert info.value.retry_after == 3
    assert TOKEN not in full_text(info.value) and SECRET not in full_text(info.value)


@pytest.mark.parametrize(("retry_after", "options"), [(61, {}), (11, {"max_retry_after": 10})])
def test_retry_after_above_the_cap_is_raised_at_once(
    flavor: Flavor, retry_sleeps: list[float], retry_after: int, options: dict[str, Any]
) -> None:
    script = Script(flood(retry_after), recorded("get_me.json"))
    with pytest.raises(TooManyRequests) as info:
        flavor.run(script, lambda bot: bot.get_me(), **options)
    assert info.value.retry_after == retry_after
    assert len(script.requests) == 1
    assert retry_sleeps == []


def test_retry_after_at_the_cap_is_waited(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(flood(60), recorded("get_me.json"))
    flavor.run(script, lambda bot: bot.get_me())
    assert retry_sleeps == [DEFAULT_MAX_RETRY_AFTER]


def test_flood_without_retry_after_is_raised_at_once(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(flood(None), recorded("get_me.json"))
    with pytest.raises(TooManyRequests):
        flavor.run(script, lambda bot: bot.get_me())
    assert len(script.requests) == 1
    assert retry_sleeps == []


def test_retries_off(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(flood(1), recorded("get_me.json"))
    with pytest.raises(TooManyRequests):
        flavor.run(script, lambda bot: bot.get_me(), flood_retries=0)
    assert len(script.requests) == 1
    assert retry_sleeps == []


def test_get_updates_is_not_retried(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(flood(1), httpx.Response(200, json={"ok": True, "result": []}))
    with pytest.raises(TooManyRequests):
        flavor.run(script, lambda bot: bot.get_updates())
    assert len(script.requests) == 1
    assert retry_sleeps == []


def test_call_and_shortcuts_are_retried(flavor: Flavor, retry_sleeps: list[float]) -> None:
    message = Message(message_id=5, date=0, chat=Chat(id=1, type="private"))
    script = Script(flood(2), httpx.Response(200, json={"ok": True, "result": {"x": 1}}))
    assert flavor.run_one(script, lambda bot: bot.call("anyNewMethod", a=1)) == {"x": 1}
    script = Script(flood(2), recorded("send_message.json"))
    flavor.run_one(script, lambda bot: bot.reply_to(message, "hi"))
    assert [request.url.path.rsplit("/", 1)[1] for request in script.requests] == ["sendMessage", "sendMessage"]
    assert retry_sleeps == [2.0, 2.0]


def test_upload_is_sent_again_with_identical_bytes(flavor: Flavor, retry_sleeps: list[float]) -> None:
    reads: list[int] = []

    class Stream(io.BytesIO):
        def read(self, size: int | None = -1, /) -> bytes:
            data = super().read(size)
            reads.append(len(data))
            return data

    script = Script(flood(1), recorded("send_document.json"))
    document = InputFile(Stream(b"%PDF-1.4 report"), filename="r.pdf")
    flavor.run_one(script, lambda bot: bot.send_document(document, chat_id=384719265))
    assert reads == [len(b"%PDF-1.4 report")]  # read once, when the request was built
    assert len(script.bodies) == 2
    assert script.bodies[0] == script.bodies[1]  # byte for byte, boundary included
    assert b"%PDF-1.4 report" in script.bodies[1]
    assert script.requests[0].headers["content-type"] == script.requests[1].headers["content-type"]
    assert retry_sleeps == [1.0]


def test_connect_and_flood_retries_combined(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(
        httpx.ConnectError,
        flood(4),
        httpx.ConnectError,
        httpx.ConnectError,
        flood(6),
        recorded("get_me.json"),
    )
    me = flavor.run_one(script, lambda bot: bot.get_me())
    assert me.username == "order_desk_bot"
    assert len(script.requests) == 6
    # Each send gets its own connect retries: the backoff starts again at 0.5 s after a 429.
    assert retry_sleeps == [0.5, 4.0, 0.5, 1.0, 6.0]
    assert len(set(script.bodies)) == 1


def test_server_error_is_raised_after_one_request(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(httpx.Response(500, json={"ok": False, "error_code": 500, "description": "Internal Server Error"}))
    with pytest.raises(ServerError):
        flavor.run(script, lambda bot: bot.send_message("hi", chat_id=1))
    assert len(script.requests) == 1
    assert retry_sleeps == []


def test_waits_are_logged_without_the_token(
    flavor: Flavor, retry_sleeps: list[float], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    flavor.run(Script(flood(7), recorded("send_message.json")), lambda bot: bot.send_message("hi", chat_id=1))
    (record,) = [r for r in caplog.records if r.name == "tgforge.bot"]
    assert record.levelno == logging.WARNING
    assert record.getMessage() == (
        "sendMessage: flood control (Too Many Requests: retry after 7 (bot<token>)); retry 1 of 3 in 7 s"
    )
    text = "\n".join(r.getMessage() for r in caplog.records)
    assert TOKEN not in text and SECRET not in text


@pytest.mark.parametrize(
    "options",
    [
        {"flood_retries": -1},
        {"flood_retries": True},
        {"flood_retries": 1.5},
        {"flood_retries": "3"},
        {"max_retry_after": -1},
        {"max_retry_after": float("nan")},
        {"max_retry_after": float("inf")},
        {"max_retry_after": True},
        {"max_retry_after": "60"},
    ],
)
def test_bad_options_are_rejected(flavor: Flavor, options: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match=next(iter(options))):
        flavor.make(**options)


def test_options_are_keyword_only_and_the_same_on_both_bots() -> None:
    def options(bot_class: type[Bot] | type[AsyncBot]) -> dict[str, tuple[Any, Any]]:
        parameters = inspect.signature(bot_class).parameters
        names = ("flood_retries", "max_retry_after")
        return {name: (parameters[name].kind, parameters[name].default) for name in names}

    expected = {
        "flood_retries": (inspect.Parameter.KEYWORD_ONLY, 3),
        "max_retry_after": (inspect.Parameter.KEYWORD_ONLY, 60.0),
    }
    assert options(Bot) == options(AsyncBot) == expected
