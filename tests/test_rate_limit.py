"""The opt-in rate limiter (``rate_limit=True``, DEC-085, DEC-101) on ``Bot`` and ``AsyncBot``.

A fake clock replaces ``tgforge._core.limiter.monotonic`` and the pauses are patched: the sequential tests advance the
clock by each pause, the concurrent ones keep it still and check the moments the limiter booked. Nothing really waits.
"""

from __future__ import annotations

import asyncio
import bisect
import contextvars
import json
import random
import threading
import time
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from codegen.generator import GenerationError, rate_limited_methods
from codegen.spec import decode
from conftest import RESPONSES, TOKEN, Flavor

import tgforge._core.limiter as limiter_module
import tgforge._io.aio
import tgforge._io.sync
from tgforge._core.limiter import RateLimiter
from tgforge._generated.methods import RATE_LIMITED_METHODS
from tgforge.bot import AsyncBot, Bot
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
    monkeypatch.setattr(limiter_module, "monotonic", fake)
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

    monkeypatch.setattr(tgforge._io.sync, "sleep", sleep)
    monkeypatch.setattr(tgforge._io.aio, "sleep", async_sleep)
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
    return [lambda bot, chat=chat: bot.send_message(chat, "hi") for chat in chat_ids]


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
    assert recorder.times() == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]  # 1 per second, no burst
    assert waits == [1.0] * 5
    assert most_in_window(recorder.times(), 1.0) == 1


def test_two_chats_are_independent(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*range(1, 21)), rate_limit=True)
    assert waits == []
    assert recorder.times() == [0.0] * 20


def test_the_limiter_frees_up_as_time_passes(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)

    def later(bot: Any) -> Any:
        clock.now += 5.0
        return bot.send_message(7, "hi")

    flavor.run(recorder, *sends(7), later, rate_limit=True)
    assert waits == []


@pytest.mark.parametrize("group", [-100123, "@channel"])
def test_group_limit(flavor: Flavor, waits: list[float], clock: Clock, group: Any) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*[group] * 60), rate_limit=True)
    times = recorder.times()
    assert times[:4] == [0.0, 1.0, 2.0, pytest.approx(60 / 18)]  # 3 at once (1 s apart per chat), then 60/18 s
    assert most_in_window(times, 60.0) == 20
    assert most_in_window(times, 1.0) == 1


def test_bot_wide_limit(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends(*range(1, 101)), rate_limit=True)  # 100 private chats, one message each
    times = recorder.times()
    assert times == [0.0] * 30 + [1.0] * 30 + [2.0] * 30 + [3.0] * 10  # 30 in any second
    assert most_in_window(times, 1.0) == 30


def test_other_methods_never_wait(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    get_me = [lambda bot: bot.get_me()] * 50
    actions = [lambda bot: bot.send_chat_action(7, "typing")] * 50
    flavor.run(recorder, *sends(7), *get_me, *actions, rate_limit=True)
    assert waits == []
    assert len(recorder.sent) == 101


def test_call_by_name_is_limited(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    calls = [lambda bot: bot.call("sendMessage", chat_id=7, text="hi")] * 2
    flavor.run(recorder, *calls, rate_limit=True)
    assert waits == [1.0]


def test_shortcuts_are_limited(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    message = msgspec.json.decode((RESPONSES / "send_message.json").read_bytes())["result"]
    target = msgspec.convert(message, Message)
    flavor.run(recorder, *[lambda bot: bot.reply_to(target, "hi")] * 2, rate_limit=True)
    assert waits == [1.0]


def test_a_numeric_string_chat_id_is_the_same_chat(flavor: Flavor, waits: list[float], clock: Clock) -> None:
    recorder = Recorder(clock)
    flavor.run(recorder, *sends("-100123", -100123, "42", 42), rate_limit=True)
    assert waits == [1.0, 1.0]  # each pair is one chat; -100123 and 42 do not wait for each other


# --- concurrent senders -------------------------------------------------------------------------------------------

_booked: contextvars.ContextVar[float] = contextvars.ContextVar("booked", default=0.0)


class Booked(Recorder):
    """The clock stays still: each request is recorded at the moment its sender was booked for."""

    def moment(self) -> float:
        return self.clock.now + _booked.get()


def check_limits(recorder: Recorder, chats: list[Any]) -> None:
    for chat in set(chats):
        times = recorder.times(chat)
        assert most_in_window(times, 1.0) <= 1
        if isinstance(chat, str) or chat < 0:
            assert most_in_window(times, 60.0) <= 20
    assert most_in_window(recorder.times(), 1.0) <= 30


CHATS = [1, 2, 3, -100, -200, "@channel"] * 12 + list(range(10, 90))


def test_threads_never_exceed_the_limits(monkeypatch: pytest.MonkeyPatch, clock: Clock) -> None:
    monkeypatch.setattr(tgforge._io.sync, "sleep", _booked.set)
    recorder = Booked(clock)
    start = threading.Barrier(len(CHATS))
    errors: list[BaseException] = []
    with Bot(TOKEN, transport=httpx.MockTransport(recorder), rate_limit=True) as bot:

        def sender(chat: int) -> None:
            try:
                start.wait()
                bot.send_message(chat, "hi")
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

    monkeypatch.setattr(tgforge._io.aio, "sleep", sleep)
    recorder = Booked(clock)

    async def main() -> None:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(recorder), rate_limit=True) as bot:
            await asyncio.gather(*(bot.send_message(chat, "hi") for chat in CHATS))

    asyncio.run(main())
    assert len(recorder.sent) == len(CHATS)
    check_limits(recorder, CHATS)
    assert max(recorder.times()) > 3.0


# --- the limiter itself -------------------------------------------------------------------------------------------


def test_idle_chats_are_forgotten() -> None:
    clock = Clock()
    limiter = RateLimiter(clock)
    for chat in range(5000):
        limiter.reserve(chat)
        clock.now += 0.1
    assert len(limiter._next) < 2100


def test_no_chat_means_only_the_bot_wide_limit() -> None:
    limiter = RateLimiter(Clock())
    assert [limiter.reserve(None) for _ in range(31)] == [0.0] * 30 + [1.0]


def test_a_group_backlog_does_not_delay_other_chats() -> None:
    limiter = RateLimiter(Clock())
    backlog = [limiter.reserve(-100) for _ in range(10)]
    assert backlog[-1] > 20.0
    assert limiter.reserve(5) == 0.0
    assert limiter.reserve(-200) == 0.0


def test_out_of_order_bookings_never_exceed_the_bot_limit() -> None:
    clock = Clock()
    limiter = RateLimiter(clock)
    moments: list[float] = []
    for step in range(400):  # backlogs in groups booked into the future, private chats filling the gaps
        chat = [-1, -2, -3, -4][step % 4] if step % 3 == 0 else step
        moments.append(clock.now + limiter.reserve(chat) - 1000.0)
        clock.now += 0.01
    assert most_in_window(moments, 1.0) <= 30


def reference_bot_moment(limiter: RateLimiter, now: float, start: float) -> float:
    """The bot-wide booking by brute force: every candidate moment (``start``, ``x + 1``) checked window by window."""
    booked = limiter._booked
    del booked[: bisect.bisect_right(booked, now - 1.0)]
    for moment in [start] + [x + 1.0 for x in booked if x + 1.0 > start]:
        first = bisect.bisect_right(booked, moment - 1.0)
        starts = [moment, *booked[first : bisect.bisect_right(booked, moment)]]
        if all(bisect.bisect_left(booked, s + 1.0) - bisect.bisect_left(booked, s) < 30 for s in starts):
            bisect.insort(booked, moment)
            return moment
    raise AssertionError("no moment found")


def fullest_window(moments: list[float], window: float) -> int:
    ordered = sorted(moments)
    return max(bisect.bisect_left(ordered, t + window - EPSILON) - i for i, t in enumerate(ordered))


RANDOM_CHATS: list[Any] = [-1, -2, -3, 1, 2, 3, "-1", "@group", None, *range(10, 60)]


def random_moments(seed: int, steps: Any, monkeypatch: pytest.MonkeyPatch, reference: bool) -> list[Any]:
    rng = random.Random(seed)  # noqa: S311 (reproducible test data)
    clock = Clock()
    limiter = RateLimiter(clock)
    if reference:
        monkeypatch.setattr(limiter, "_bot_moment", lambda now, start: reference_bot_moment(limiter, now, start))
    booked = []
    for _ in range(1500):
        clock.now += steps(rng)
        chat = rng.choice(RANDOM_CHATS)
        booked.append((chat, clock.now + limiter.reserve(chat)))
    return booked


@pytest.mark.parametrize("seed", range(5))
def test_bot_wide_booking_matches_brute_force(monkeypatch: pytest.MonkeyPatch, seed: int) -> None:
    # Moments in 1/1024 s and a group interval of 4 s keep the float arithmetic exact, so both must agree exactly.
    monkeypatch.setattr(limiter_module, "GROUP_LIMIT", limiter_module.Limit(4.0, 3))

    def steps(rng: random.Random) -> float:
        return rng.randint(0, 10) / 1024

    fast = random_moments(seed, steps, monkeypatch, reference=False)
    slow = random_moments(seed, steps, monkeypatch, reference=True)
    assert fast == slow


@pytest.mark.parametrize("seed", range(5))
def test_random_senders_never_exceed_the_limits(monkeypatch: pytest.MonkeyPatch, seed: int) -> None:
    booked = random_moments(seed, lambda rng: rng.random() * 0.01, monkeypatch, reference=False)
    moments = [moment for _, moment in booked]
    assert fullest_window(moments, 1.0) <= 30
    assert max(moments) - 1000.0 > 30.0  # the limits held senders back
    for chat in {-1, -2, -3, 1, 2, 3, "@group", *range(10, 60)}:
        times = [moment for c, moment in booked if c == chat or (chat == -1 and c == "-1")]
        if times:
            assert fullest_window(times, 1.0) <= 1
            if isinstance(chat, str) or chat < 0:
                assert fullest_window(times, 60.0) <= 20


def test_booking_stays_fast_under_a_backlog() -> None:
    limiter = RateLimiter(Clock())
    began = time.perf_counter()
    delays = [limiter.reserve(chat) for chat in range(1, 10_001)]  # a mass send, all booked at once
    elapsed = time.perf_counter() - began
    assert delays[-1] == pytest.approx(10_000 // 30)
    assert elapsed < 2.0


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
