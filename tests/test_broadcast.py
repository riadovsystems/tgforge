"""``bot.broadcast()`` on both bots (DEC-092, DEC-113): a ``send`` function or ``copy=``, the report's lists, the
broadcast's own 429 handling (the full ``retry_after``, ``flood_retries`` times, one retry layer) and its pacing.

Scripted answers per chat over ``httpx.MockTransport``. A fake clock replaces ``tgforge.bot._monotonic`` and the pauses
move it on, as a real sleep would, and keep the delays: nothing really waits.
"""

from __future__ import annotations

import asyncio
import json
import logging
import threading
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN, Flavor

import tgforge.bot as bot_module
from tgforge._generated.errors import ChatNotFound, TooManyRequests
from tgforge.bot import AsyncBot, Bot
from tgforge.transport import TimedOut
from tgforge.types import Chat, Message
from tgforge.utils.broadcast import BroadcastReport

POST = Message(message_id=42, date=0, chat=Chat(id=-100500, type="channel"))

Answer = httpx.Response | type[httpx.RequestError]


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    fake = Clock()
    monkeypatch.setattr(bot_module, "_monotonic", fake)
    return fake


@pytest.fixture
def waits(monkeypatch: pytest.MonkeyPatch, clock: Clock) -> list[float]:
    """Every pause of the bot (pacing and flood waits), in order; each moves the fake clock on."""
    delays: list[float] = []

    def sleep(delay: float) -> None:
        delays.append(delay)
        clock.now += delay

    async def async_sleep(delay: float) -> None:
        sleep(delay)

    monkeypatch.setattr(bot_module, "_sleep", sleep)
    monkeypatch.setattr(bot_module, "_async_sleep", async_sleep)
    return delays


def error(code: int, description: str, **parameters: Any) -> httpx.Response:
    body: dict[str, Any] = {"ok": False, "error_code": code, "description": description}
    if parameters:
        body["parameters"] = parameters
    return httpx.Response(code, json=body)


def flood(retry_after: int | None) -> httpx.Response:
    if retry_after is None:
        return error(429, "Too Many Requests")
    return error(429, f"Too Many Requests: retry after {retry_after}", retry_after=retry_after)


class Telegram:
    """Answers per chat in order (an ``httpx`` error class is raised instead); a chat without a script, or past its
    end, gets a success. Keeps (method, chat_id, clock time) and the body of every request."""

    def __init__(self, clock: Clock, **scripts: list[Answer]) -> None:
        self.clock = clock
        self.scripts = {int(chat.removeprefix("chat")): answers for chat, answers in scripts.items()}
        self.sent: list[tuple[str, Any, float]] = []
        self.bodies: list[dict[str, Any]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[1]
        body = json.loads(request.read())
        chat_id = body.get("chat_id")
        self.bodies.append(body)
        self.sent.append((method, chat_id, self.clock.now))
        answers = self.scripts.get(chat_id)
        if answers:
            answer = answers.pop(0)
            if isinstance(answer, type):
                raise answer("refused", request=request)
            return answer
        name = "copy_message.json" if method == "copyMessage" else "send_message.json"
        return httpx.Response(200, content=(RESPONSES / name).read_bytes())

    def to(self, chat_id: Any) -> int:
        return sum(1 for _, chat, _ in self.sent if chat == chat_id)

    def times(self) -> list[float]:
        return [round(moment - 1000.0, 6) for _, _, moment in self.sent]


def broadcast(
    flavor: Flavor, handler: Telegram, chat_ids: list[Any], *, copy: Message | None = None, **bot_kwargs: Any
) -> BroadcastReport:
    """``bot.broadcast(chat_ids, copy=copy)``, or with a ``send`` function of the bot's kind sending ``"hi"``."""

    def call(bot: Any) -> Any:
        if copy is not None:
            return bot.broadcast(chat_ids, copy=copy)
        if flavor.is_async:

            async def send_async(chat_id: Any) -> None:
                await bot.send_message("hi", chat_id=chat_id)

            return bot.broadcast(chat_ids, send_async)

        def send(chat_id: Any) -> None:
            bot.send_message("hi", chat_id=chat_id)

        return bot.broadcast(chat_ids, send)

    report = flavor.run_one(handler, call, **bot_kwargs)
    assert isinstance(report, BroadcastReport)
    return report


MODES = pytest.mark.parametrize("copy", [None, POST], ids=["send", "copy"])


# --- sending and the report -----------------------------------------------------------------------------------------


@MODES
def test_all_sent(flavor: Flavor, clock: Clock, waits: list[float], copy: Message | None) -> None:
    telegram = Telegram(clock)
    report = broadcast(flavor, telegram, [1, 2, 3], copy=copy)
    assert report == BroadcastReport(sent=[1, 2, 3])
    method = "sendMessage" if copy is None else "copyMessage"
    assert [(name, chat) for name, chat, _ in telegram.sent] == [(method, 1), (method, 2), (method, 3)]
    assert waits == []


def test_copy_request_bodies(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)
    broadcast(flavor, telegram, [1, "@news"], copy=POST)
    assert telegram.bodies == [
        {"chat_id": 1, "from_chat_id": -100500, "message_id": 42},
        {"chat_id": "@news", "from_chat_id": -100500, "message_id": 42},
    ]


@MODES
def test_blocked_and_deactivated_users(flavor: Flavor, clock: Clock, waits: list[float], copy: Message | None) -> None:
    telegram = Telegram(
        clock,
        chat2=[error(403, "Forbidden: bot was blocked by the user")],
        chat3=[error(403, "Forbidden: user is deactivated")],
        chat4=[error(400, "Bad Request: chat not found")],
    )
    report = broadcast(flavor, telegram, [1, 2, 3, 4, 5], copy=copy)
    assert report.sent == [1, 5]
    if copy is None:
        assert report.blocked == [2, 3, 4]
        assert report.failed == []
    else:
        # With copy=, "chat not found" may be about the source chat: failed with the error, not blocked (DEC-113).
        assert report.blocked == [2, 3]
        assert [chat for chat, _ in report.failed] == [4]
        assert isinstance(report.failed[0][1], ChatNotFound)
    assert [telegram.to(chat) for chat in (2, 3, 4)] == [1, 1, 1]


def test_copy_from_a_lost_source_fails_every_chat(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    """The bot lost the source chat: every copy answers "chat not found"; nobody is marked blocked."""
    lost = [error(400, "Bad Request: chat not found")]
    telegram = Telegram(clock, chat1=list(lost), chat2=list(lost), chat3=list(lost))
    report = broadcast(flavor, telegram, [1, 2, 3], copy=POST)
    assert report.sent == [] and report.blocked == []
    assert [chat for chat, _ in report.failed] == [1, 2, 3]


def test_other_api_error_and_network_error_are_failed(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock, chat2=[error(400, "Bad Request: message text is empty")], chat3=[httpx.ReadTimeout])
    report = broadcast(flavor, telegram, [1, 2, 3, 4])
    assert report.sent == [1, 4]
    assert report.blocked == []
    assert [chat for chat, _ in report.failed] == [2, 3]
    assert report.failed[0][1].description == "Bad Request: message text is empty"  # type: ignore[union-attr]
    assert isinstance(report.failed[1][1], TimedOut)
    assert telegram.to(3) == 1  # a read timeout is not retried (DEC-045)


@MODES
def test_an_undecodable_result_counts_as_sent(
    flavor: Flavor, clock: Clock, waits: list[float], copy: Message | None, caplog: pytest.LogCaptureFixture
) -> None:
    """Delivered, only the answer is unreadable: ``sent``, not retried, and the broadcast goes on (DEC-165)."""
    telegram = Telegram(clock, chat2=[httpx.Response(200, json={"ok": True, "result": "from the future"})])
    with caplog.at_level(logging.WARNING, logger="tgforge.bot"):
        report = broadcast(flavor, telegram, [1, 2, 3], copy=copy)
    assert report.sent == [1, 2, 3]
    assert (report.blocked, report.failed) == ([], [])
    assert telegram.to(2) == 1
    assert any("chat 2 counted as sent" in record.getMessage() for record in caplog.records)


def test_a_non_api_exception_stops_it(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)

    class Boom(Exception):
        pass

    def call(bot: Any) -> Any:
        if flavor.is_async:

            async def send_async(chat_id: int) -> None:
                if chat_id == 2:
                    raise Boom
                await bot.send_message("hi", chat_id=chat_id)

            return bot.broadcast([1, 2, 3], send_async)

        def send(chat_id: int) -> None:
            if chat_id == 2:
                raise Boom
            bot.send_message("hi", chat_id=chat_id)

        return bot.broadcast([1, 2, 3], send)

    with pytest.raises(Boom) as info:
        flavor.run_one(telegram, call)
    assert [chat for _, chat, _ in telegram.sent] == [1]
    # The report so far rides on the exception, so a retry can skip the chats that got the message.
    assert info.value.broadcast_report == BroadcastReport(sent=[1])  # type: ignore[attr-defined]
    assert "broadcast stopped after 1 sent" in info.value.__notes__


def test_partial_report_on_keyboard_interrupt(clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock, chat2=[error(403, "Forbidden: bot was blocked by the user")])

    def send(chat_id: int) -> None:
        if chat_id == 4:
            raise KeyboardInterrupt
        bot.send_message("hi", chat_id=chat_id)

    with Bot(TOKEN, transport=httpx.MockTransport(telegram)) as bot, pytest.raises(KeyboardInterrupt) as info:
        bot.broadcast([1, 2, 3, 4, 5], send)
    assert info.value.broadcast_report == BroadcastReport(sent=[1, 3], blocked=[2])  # type: ignore[attr-defined]
    assert "broadcast stopped after 2 sent" in info.value.__notes__


def test_partial_report_on_cancellation(clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)

    async def main() -> asyncio.CancelledError:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(telegram)) as bot:
            stuck = asyncio.Event()

            async def send(chat_id: int) -> None:
                if chat_id == 3:
                    stuck.set()
                    await asyncio.Event().wait()  # never set: only the cancellation ends it
                await bot.send_message("hi", chat_id=chat_id)

            task = asyncio.create_task(bot.broadcast([1, 2, 3, 4], send))
            await stuck.wait()
            task.cancel()
            try:
                await task
            except asyncio.CancelledError as error:
                return error
            raise AssertionError("not cancelled")

    error = asyncio.run(main())
    assert error.broadcast_report == BroadcastReport(sent=[1, 2])  # type: ignore[attr-defined]
    assert "broadcast stopped after 2 sent" in error.__notes__


# --- 429 inside a broadcast -----------------------------------------------------------------------------------------


@MODES
def test_429_waited_and_retried(flavor: Flavor, clock: Clock, waits: list[float], copy: Message | None) -> None:
    telegram = Telegram(clock, chat2=[flood(7)])
    report = broadcast(flavor, telegram, [1, 2, 3], copy=copy)
    assert report == BroadcastReport(sent=[1, 2, 3])
    # One wait of exactly retry_after and one more request: the _call flood retry did not wait and retry as well.
    assert waits == [7.0]
    assert telegram.to(2) == 2


def test_retry_after_above_max_retry_after_is_waited_in_full(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock, chat1=[flood(120)])
    report = broadcast(flavor, telegram, [1, 2])
    assert report.sent == [1, 2]
    assert waits == [120.0]  # max_retry_after is 60 by default
    assert telegram.to(1) == 2


@MODES
def test_still_429_after_flood_retries_goes_to_failed(
    flavor: Flavor, clock: Clock, waits: list[float], copy: Message | None
) -> None:
    telegram = Telegram(clock, chat1=[flood(3)] * 10)
    report = broadcast(flavor, telegram, [1, 2], copy=copy)
    assert report.sent == [2]
    assert [chat for chat, _ in report.failed] == [1]
    assert isinstance(report.failed[0][1], TooManyRequests)
    assert waits == [3.0, 3.0, 3.0]  # flood_retries=3 by default, one wait per 429
    assert telegram.to(1) == 4


def test_flood_retries_option_counts(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock, chat1=[flood(5)] * 10)
    report = broadcast(flavor, telegram, [1], flood_retries=1)
    assert [chat for chat, _ in report.failed] == [1]
    assert waits == [5.0]
    assert telegram.to(1) == 2
    telegram = Telegram(clock, chat1=[flood(5)] * 10)
    report = broadcast(flavor, telegram, [1], flood_retries=0)
    assert [chat for chat, _ in report.failed] == [1]
    assert telegram.to(1) == 1


def test_429_without_retry_after_is_failed_at_once(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock, chat1=[flood(None)])
    report = broadcast(flavor, telegram, [1, 2])
    assert report.sent == [2]
    assert [chat for chat, _ in report.failed] == [1]
    assert telegram.to(1) == 1
    assert waits == []


def test_429_wait_is_logged(flavor: Flavor, clock: Clock, waits: list[float], caplog: pytest.LogCaptureFixture) -> None:
    telegram = Telegram(clock, chat1=[flood(7)])
    with caplog.at_level(logging.WARNING, logger="tgforge.bot"):
        broadcast(flavor, telegram, [1])
    messages = [record.getMessage() for record in caplog.records if record.name == "tgforge.bot"]
    assert messages == ["broadcast: flood control (Too Many Requests: retry after 7); retry 1 of 3 in 7 s"]


def test_calls_outside_the_broadcast_keep_the_usual_retry(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    """The broadcast's switches end with it: a later call is flood-retried by ``_call`` and not paced."""
    telegram = Telegram(clock)

    def call(bot: Any) -> Any:
        report = bot.broadcast([1], copy=POST)
        telegram.scripts[1] = [flood(2)]
        return report

    flavor.run(telegram, call, lambda bot: bot.send_message("hi", chat_id=1))
    assert waits == [2.0]  # the _call retry; no pacing wait although chat 1 got a message a moment ago
    assert telegram.to(1) == 3


def test_background_work_outliving_the_broadcast_is_not_in_it(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    """Work started by ``send`` copies the broadcast's context; once the broadcast ended, that work's calls are not
    paced and get the usual ``_call`` flood retry (DEC-113)."""
    ok = httpx.Response(200, content=(RESPONSES / "send_message.json").read_bytes())
    telegram = Telegram(clock, chat1=[ok, flood(2)])  # the broadcast's message, then the late one refused once

    def call_sync(bot: Any) -> Any:
        release = threading.Event()
        futures: list[Any] = []

        def work() -> None:
            assert release.wait(5)
            bot.send_message("late", chat_id=1)

        def send(chat_id: int) -> None:
            futures.append(bot.run_in_background(work))
            bot.send_message("hi", chat_id=chat_id)

        report = bot.broadcast([1], send)
        release.set()
        futures[0].result(5)
        return report

    async def call_async(bot: Any) -> Any:
        release = asyncio.Event()
        tasks: list[Any] = []

        async def work() -> None:
            await release.wait()
            await bot.send_message("late", chat_id=1)

        async def send(chat_id: int) -> None:
            tasks.append(bot.run_in_background(work))
            await bot.send_message("hi", chat_id=chat_id)

        report = await bot.broadcast([1], send)
        release.set()
        await tasks[0]
        return report

    report = flavor.run_one(telegram, call_async if flavor.is_async else call_sync)
    assert report.sent == [1]
    assert telegram.to(1) == 3  # the broadcast's message, the late one refused, the late one again
    assert waits == [2.0]  # the _call flood retry; no pacing wait although chat 1 got a message a moment ago


# --- pacing ---------------------------------------------------------------------------------------------------------


def test_pacing_with_rate_limit_off(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)
    report = broadcast(flavor, telegram, [5, 5, 5], copy=POST, rate_limit=False)
    assert report.sent == [5, 5, 5]
    assert telegram.times() == [0.0, 1.0, 2.0]  # 1 per second per chat


def test_bot_wide_pacing(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)
    broadcast(flavor, telegram, list(range(1, 41)))
    times = telegram.times()
    assert times[:30] == [0.0] * 30
    assert times[30:] == [1.0] * 10  # 30 per second across the bot


def test_rate_limit_on_books_once(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    """With ``rate_limit=True`` too, each message is booked once: three to one chat go 1 s apart, not 2 s."""
    telegram = Telegram(clock)
    broadcast(flavor, telegram, [5, 5, 5], rate_limit=True)
    assert telegram.times() == [0.0, 1.0, 2.0]


# --- arguments ------------------------------------------------------------------------------------------------------


def test_bad_arguments_are_rejected_before_any_request(flavor: Flavor, clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)

    async def send_async(chat_id: int) -> None:
        pass

    def send(chat_id: int) -> None:
        pass

    right, wrong = (send_async, send) if flavor.is_async else (send, send_async)
    cases: list[tuple[tuple[Any, ...], dict[str, Any], str]] = [
        ((), {}, "exactly one"),
        ((right,), {"copy": POST}, "exactly one"),
        ((), {"copy": "hi"}, "takes a Message"),
        ((wrong,), {}, "broadcast function"),
        ((5,), {}, "function of chat_id"),
    ]
    for args, kwargs, match in cases:
        with pytest.raises(TypeError, match=match):
            flavor.run_one(telegram, lambda bot, args=args, kwargs=kwargs: bot.broadcast([1], *args, **kwargs))
    assert telegram.sent == []


def test_sync_send_returning_an_awaitable_is_rejected(clock: Clock, waits: list[float]) -> None:
    telegram = Telegram(clock)

    async def later() -> None:
        pass

    with Bot(TOKEN, transport=httpx.MockTransport(telegram)) as bot, pytest.raises(TypeError, match="never awaits"):
        bot.broadcast([1], lambda chat_id: later())
    assert telegram.sent == []
