"""The opt-in rate limiter (``rate_limit=True``, DEC-085, DEC-101) on ``Bot`` and ``AsyncBot``.

A fake clock replaces ``tgforge.bot._monotonic`` and the pauses are patched: the sequential tests advance the clock by
each pause, the concurrent ones keep it still and check the moments the limiter booked. Nothing really waits.
"""

from __future__ import annotations

import asyncio
import contextvars
import json
import threading
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from codegen.generator import GenerationError, rate_limited_methods
from codegen.spec import decode
from conftest import RESPONSES, TOKEN, Flavor

import tgforge.bot as bot_module
from tgforge._generated.methods import RATE_LIMITED_METHODS
from tgforge.bot import AsyncBot, Bot, _RateLimiter
from tgforge.types import Message

SPEC = decode((Path(__file__).parents[1] / "spec" / "bot_api.json").read_bytes())

EPSILON = 1e-9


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
    """Pauses that move the fake clock on, as a real sleep would; the delays are kept."""
    delays: list[float] = []

    def sleep(delay: float) -> None:
        delays.append(delay)
        clock.now += delay

    async def async_sleep(delay: float) -> None:
        sleep(delay)

    monkeypatch.setattr(bot_module, "_sleep", sleep)
    monkeypatch.setattr(bot_module, "_async_sleep", async_sleep)
    return delays


class Recorder:
    """Answers every request from the recorded fixtures and keeps (method, chat_id, clock time) of each."""

    def __init__(self, clock: Clock) -> None:
        self.clock = clock
        self.sent: list[tuple[str, Any, float]] = []
        self.lock = threading.Lock()

    def moment(self) -> float:
        return self.clock.now

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[1]
        chat_id = json.loads(request.read()).get("chat_id")
        with self.lock:
            self.sent.append((method, chat_id, self.moment()))
        name = "get_me.json" if method == "getMe" else "send_message.json"
        if method == "sendChatAction":
            return httpx.Response(200, json={"ok": True, "result": True})
        return httpx.Response(200, content=(RESPONSES / name).read_bytes())

    def times(self, chat_id: Any = None) -> list[float]:
        return [round(t - 1000.0, 6) for _, chat, t in self.sent if chat_id is None or chat == chat_id]


def sends(*chat_ids: Any) -> list[Any]:
    return [lambda bot, chat=chat: bot.send_message("hi", chat_id=chat) for chat in chat_ids]


def most_in_window(times: list[float], window: float) -> int:
    """The largest number of ``times`` inside any half-open window ``[t, t + window)``."""
    ordered = sorted(times)
    return max(sum(1 for u in ordered if t - EPSILON <= u < t + window - EPSILON) for t in ordered)


# --- options ------------------------------------------------------------------------------------------------------


def test_off_by_default(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*[1] * 10), *sends(*range(-50, 0)))
    assert waits == []
    assert len(recorder.sent) == 60


@pytest.mark.parametrize("value", [1, "yes", None])
def test_rate_limit_must_be_a_bool(flavor: Flavor, value: Any) -> None:
    with pytest.raises(TypeError, match="rate_limit= must be a bool"):
        flavor.make(rate_limit=value)


# --- limits -------------------------------------------------------------------------------------------------------


def test_messages_to_one_chat_are_spaced(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*[7] * 6), rate_limit=True)
    assert recorder.times() == [0.0, 0.0, 0.0, 1.0, 2.0, 3.0]  # a burst of 3, then 1 per second
    assert waits == [1.0, 1.0, 1.0]


def test_two_chats_are_independent(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(1, 2, 1, 2, 1, 2), rate_limit=True)
    assert waits == []
    assert recorder.times() == [0.0] * 6


def test_the_limiter_frees_up_as_time_passes(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)

    def later(bot: Any) -> Any:
        clock.now += 5.0
        return bot.send_message("hi", chat_id=7)

    flavor.run(recorder, *sends(7, 7, 7), later, *sends(7, 7), rate_limit=True)
    assert waits == []


@pytest.mark.parametrize("group", [-100123, "@channel"])
def test_group_limit(flavor: Flavor, waits: list[float], clock: Clock, group: Any) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*[group] * 30), rate_limit=True)
    times = recorder.times()
    assert times[:6] == [0.0, 0.0, 0.0, 3.0, 6.0, 9.0]  # a burst of 3, then 20 per minute
    assert most_in_window(times, 60.0) <= 20 + 2
    assert most_in_window(times, 1.0) <= 3


def test_bot_wide_limit(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*range(1, 101)), rate_limit=True)  # 100 private chats, one message each
    times = recorder.times()
    assert times[:10] == [0.0] * 10  # a burst of 10
    assert times[10] == pytest.approx(1 / 30, abs=1e-5)
    assert times[-1] == pytest.approx(90 / 30, abs=1e-5)
    assert most_in_window(times, 1.0) <= 30 + 9


def test_other_methods_never_wait(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    get_me = [lambda bot: bot.get_me()] * 50
    actions = [lambda bot: bot.send_chat_action(7, "typing")] * 50
    flavor.run(recorder, *sends(*[7] * 3), *get_me, *actions, rate_limit=True)
    assert waits == []
    assert len(recorder.sent) == 103


def test_call_by_name_is_limited(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    calls = [lambda bot: bot.call("sendMessage", chat_id=7, text="hi")] * 4
    flavor.run(recorder, *calls, rate_limit=True)
    assert waits == [1.0]


def test_shortcuts_are_limited(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    message = msgspec.json.decode((RESPONSES / "send_message.json").read_bytes())["result"]
    target = msgspec.convert(message, Message)
    flavor.run(recorder, *[lambda bot: bot.reply_to(target, "hi")] * 4, rate_limit=True)
    assert waits == [1.0]


# --- concurrent senders -------------------------------------------------------------------------------------------

_booked: contextvars.ContextVar[float] = contextvars.ContextVar("booked", default=0.0)


class Booked(Recorder):
    """The clock stays still: each request is recorded at the moment its sender was booked for."""

    def moment(self) -> float:
        return self.clock.now + _booked.get()


def check_limits(recorder: Recorder, chats: list[Any]) -> None:
    for chat in set(chats):
        times = recorder.times(chat)
        assert most_in_window(times, 1.0) <= 3
        if isinstance(chat, int) and chat < 0:
            assert most_in_window(times, 60.0) <= 22
    assert most_in_window(recorder.times(), 1.0) <= 39


CHATS = [1, 2, 3, -100, -200] * 12 + list(range(10, 70))


def test_threads_never_exceed_the_limits(monkeypatch: pytest.MonkeyPatch, clock: Clock) -> None:
    monkeypatch.setattr(bot_module, "_sleep", _booked.set)
    recorder = Booked(clock)
    start = threading.Barrier(len(CHATS))
    errors: list[BaseException] = []
    with Bot(TOKEN, transport=httpx.MockTransport(recorder), rate_limit=True) as bot:

        def sender(chat: int) -> None:
            try:
                start.wait()
                bot.send_message("hi", chat_id=chat)
            except BaseException as exc:  # pragma: no cover - reported below
                errors.append(exc)

        threads = [threading.Thread(target=sender, args=(chat,)) for chat in CHATS]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    assert errors == []
    assert len(recorder.sent) == len(CHATS)
    check_limits(recorder, CHATS)
    assert max(recorder.times()) > 3.0  # the limits did hold some senders back


def test_tasks_never_exceed_the_limits(monkeypatch: pytest.MonkeyPatch, clock: Clock) -> None:
    async def sleep(delay: float) -> None:
        _booked.set(delay)
        await asyncio.sleep(0)  # let the other tasks book meanwhile

    monkeypatch.setattr(bot_module, "_async_sleep", sleep)
    recorder = Booked(clock)

    async def main() -> None:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(recorder), rate_limit=True) as bot:
            await asyncio.gather(*(bot.send_message("hi", chat_id=chat) for chat in CHATS))

    asyncio.run(main())
    assert len(recorder.sent) == len(CHATS)
    check_limits(recorder, CHATS)
    assert max(recorder.times()) > 3.0


# --- the limiter itself -------------------------------------------------------------------------------------------


def test_idle_chats_are_forgotten() -> None:
    clock = Clock()
    limiter = _RateLimiter(clock)
    for chat in range(5000):
        limiter.reserve(chat)
        clock.now += 0.1
    assert len(limiter._next) < 2100


def test_no_chat_means_only_the_bot_wide_limit() -> None:
    limiter = _RateLimiter(Clock())
    assert [limiter.reserve(None) for _ in range(11)] == [0.0] * 10 + [pytest.approx(1 / 30)]


# --- the generated table ------------------------------------------------------------------------------------------


def test_the_generated_table() -> None:
    for name in ("sendMessage", "sendPhoto", "sendMediaGroup", "copyMessage", "copyMessages", "forwardMessages"):
        assert name in RATE_LIMITED_METHODS
    for name in ("getMe", "sendChatAction", "sendMessageDraft", "editMessageText", "sendChatJoinRequestWebApp"):
        assert name not in RATE_LIMITED_METHODS
    assert sorted(rate_limited_methods(SPEC)) == sorted(RATE_LIMITED_METHODS)


def test_a_renamed_chat_id_fails_generation() -> None:
    def changed(m: Any) -> Any:
        if m.name != "sendMessage":
            return m
        return msgspec.structs.replace(m, parameters=[p for p in m.parameters if p.name != "chat_id"])

    spec = msgspec.structs.replace(SPEC, methods=[changed(m) for m in SPEC.methods])
    with pytest.raises(GenerationError, match="sendMessage.chat_id: the rate limiter"):
        rate_limited_methods(spec)
