"""The health status of long polling (DEC-152): ``bot.health(window=…)`` on both bots over a scripted ``getUpdates``.

``Polling`` answers each ``getUpdates`` with the next scripted step through ``httpx.MockTransport``; before answering
it keeps ``bot.health()`` as polling sees it then (in ``seen``) and moves the fake clocks by the step's seconds, so the
answer comes at that moment. When the steps run out it calls ``stop_polling()`` and answers an empty batch. The clocks
of ``tgforge.health`` are replaced by one fake clock (``clock``): monotonic time and wall time move together, the wall
clock offset by ``WALL``. Backoff pauses do not wait (``retry_sleeps``, ``tests/conftest.py``).
"""

from __future__ import annotations

import asyncio
import dataclasses
import inspect
import json
import math
import threading
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor

import tgforge.health
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import Conflict, Unauthorized
from tgforge.health import HealthStatus

WALL = 1_800_000_000.0  # the wall clock at monotonic 0 of the fake clock

MESSAGE: dict[str, Any] = {
    "message_id": 1,
    "date": 0,
    "chat": {"id": 1, "type": "private"},
    "from": {"id": 1, "is_bot": False, "first_name": "A"},
    "text": "hi",
}


class Clock:
    """The fake clocks of ``tgforge.health``: ``now`` seconds of monotonic time, the wall clock ``WALL`` ahead."""

    def __init__(self) -> None:
        self.now = 1000.0

    def monotonic(self) -> float:
        return self.now

    def wall(self) -> float:
        return WALL + self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    fake = Clock()
    monkeypatch.setattr(tgforge.health, "_monotonic", fake.monotonic)
    monkeypatch.setattr(tgforge.health, "_wall_clock", fake.wall)
    return fake


Answer = Callable[[httpx.Request], httpx.Response]


def empty(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"ok": True, "result": []})


def updates(*update_ids: int) -> Answer:
    result = [{"update_id": update_id, "message": MESSAGE} for update_id in update_ids]
    return lambda request: httpx.Response(200, json={"ok": True, "result": result})


def failing(status: int, description: str) -> Answer:
    body = {"ok": False, "error_code": status, "description": description}
    return lambda request: httpx.Response(status, json=body)


def network_failure(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("scripted failure", request=request)


class Polling:
    """The fake Bot API: ``(seconds, answer)`` steps in order, then ``stop_polling()`` and an empty batch."""

    def __init__(self, clock: Clock, *steps: tuple[float, Answer]) -> None:
        self.clock = clock
        self.steps = list(steps)
        self.seen: list[HealthStatus] = []
        self.bot: Bot | AsyncBot | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/getUpdates"), request.url.path
        assert self.bot is not None
        if json.loads(request.content).get("limit") == 1:  # the confirmation of the shutdown
            return empty(request)
        self.seen.append(self.bot.health())
        if not self.steps:
            self.bot.stop_polling()
            return empty(request)
        seconds, answer = self.steps.pop(0)
        self.clock.now += seconds
        return answer(request)


def make(flavor: Flavor, transport: Callable[[httpx.Request], httpx.Response]) -> Bot | AsyncBot:
    """A bot over ``transport`` with a no-op message handler."""
    bot = flavor.make(transport=httpx.MockTransport(transport), connect_retries=0)
    if isinstance(bot, AsyncBot):

        async def async_handler(message: Any) -> None:
            pass

        bot.on_message()(async_handler)
    else:

        def handler(message: Any) -> None:
            pass

        bot.on_message()(handler)
    return bot


def poll(bot: Bot | AsyncBot, **options: Any) -> None:
    """``run_polling(workers=1, **options)`` until it returns or raises."""
    if isinstance(bot, AsyncBot):
        asyncio.run(bot.run_polling(workers=1, **options))
    else:
        bot.run_polling(workers=1, **options)


def run(flavor: Flavor, polling: Polling, **options: Any) -> Bot | AsyncBot:
    """A bot over ``polling``, polled until ``run_polling`` returns or raises, then closed."""
    bot = make(flavor, polling)
    polling.bot = bot
    try:
        poll(bot, **options)
    finally:
        flavor.close(bot)
    return bot


def at(seconds: float) -> datetime:
    """``last_poll_at`` of an answer at monotonic ``seconds`` of the fake clock."""
    return datetime.fromtimestamp(WALL + seconds, UTC)


def status(running: bool, last_poll_at: datetime | None, age: float | None, healthy: bool) -> HealthStatus:
    return HealthStatus(running=running, last_poll_at=last_poll_at, age=age, healthy=healthy)


def test_before_polling_nothing_is_known(flavor: Flavor, clock: Clock) -> None:
    bot = flavor.make()
    try:
        assert bot.health() == status(False, None, None, False)
        assert bot.health(window=1) == status(False, None, None, False)
    finally:
        flavor.close(bot)


def test_empty_and_full_batches_reset_the_age(flavor: Flavor, clock: Clock, retry_sleeps: list[float]) -> None:
    polling = Polling(clock, (5, empty), (7, updates(10, 11)), (3, empty))
    bot = run(flavor, polling)
    assert polling.seen == [
        status(True, None, None, False),  # running, nothing answered yet
        status(True, at(1005), 0.0, True),  # each request goes out at the moment the last answer came
        status(True, at(1012), 0.0, True),
        status(True, at(1015), 0.0, True),
    ]
    assert polling.seen[1].last_poll_at == datetime(2027, 1, 15, 8, 16, 45, tzinfo=UTC)  # wall time, UTC
    clock.now += 20
    assert bot.health() == status(False, at(1015), 20.0, False)  # stopped: never healthy, the age goes on
    assert retry_sleeps == []


def test_failed_calls_let_the_age_grow_until_unhealthy(flavor: Flavor, clock: Clock, retry_sleeps: list[float]) -> None:
    polling = Polling(
        clock,
        (1, empty),
        (30, failing(502, "Bad Gateway")),
        (30, network_failure),
        (30, failing(429, "Too Many Requests: retry after 5")),
        (25, empty),
    )
    run(flavor, polling)
    assert polling.seen[1:] == [
        status(True, at(1001), 0.0, True),
        status(True, at(1001), 30.0, True),
        status(True, at(1001), 60.0, True),
        status(True, at(1001), 90.0, False),  # past the default window: 2 * (timeout 10 + backoff cap 30) = 80 s
        status(True, at(1116), 0.0, True),  # answered again: healthy at once
    ]
    assert len(retry_sleeps) == 3


def test_the_window_decides_healthy_while_running(flavor: Flavor, clock: Clock, retry_sleeps: list[float]) -> None:
    windows: list[tuple[bool, bool, bool]] = []

    def check(request: httpx.Request) -> httpx.Response:
        bot = polling.bot
        assert bot is not None
        windows.append((bot.health(window=29.5).healthy, bot.health(window=30).healthy, bot.health().healthy))
        return empty(request)

    polling = Polling(clock, (1, empty), (30, check))
    run(flavor, polling)
    assert windows == [(False, True, True)]  # age 30: within 30 and 80, not within 29.5


def test_the_default_window_follows_the_long_poll_timeout(
    flavor: Flavor, clock: Clock, retry_sleeps: list[float]
) -> None:
    polling = Polling(clock, (1, empty), (150, failing(500, "Internal Server Error")), (1, empty))
    bot = run(flavor, polling, timeout=50)
    assert polling.seen[2] == status(True, at(1001), 150.0, True)  # 2 * (50 + 30) = 160 s
    clock.now += 159
    assert bot.health(window=200) == status(False, at(1152), 159.0, False)


def test_stop_polling_ends_running_at_once(flavor: Flavor, clock: Clock) -> None:
    seen: list[HealthStatus] = []

    def stop(request: httpx.Request) -> httpx.Response:
        assert polling.bot is not None
        polling.bot.stop_polling()
        seen.append(polling.bot.health())
        return empty(request)

    polling = Polling(clock, (1, empty), (2, stop))
    bot = run(flavor, polling)
    assert seen == [status(False, at(1001), 2.0, False)]  # before run_polling has returned
    assert bot.health() == status(False, at(1001), 2.0, False)  # the answer after the stop is not used


@pytest.mark.parametrize(
    ("answer", "raised"),
    [
        (failing(409, "Conflict: terminated by other getUpdates request"), Conflict),
        (failing(401, "Unauthorized"), Unauthorized),
    ],
    ids=["409", "401"],
)
def test_a_stop_on_an_error_ends_running(flavor: Flavor, clock: Clock, answer: Answer, raised: type[Exception]) -> None:
    polling = Polling(clock, (1, empty), (4, answer))
    with pytest.raises(raised):
        run(flavor, polling)
    assert polling.bot is not None
    assert polling.bot.health() == status(False, at(1001), 4.0, False)


def test_a_new_run_keeps_the_last_poll_until_its_first_answer(
    flavor: Flavor, clock: Clock, retry_sleeps: list[float]
) -> None:
    current: list[Polling] = []
    bot = make(flavor, lambda request: current[-1](request))
    try:
        for seconds in (3, 2):
            polling = Polling(clock, (seconds, empty))
            polling.bot = bot
            current.append(polling)
            poll(bot)
            clock.now += 5
    finally:
        flavor.close(bot)
    first, second = current
    assert first.seen[0] == status(True, None, None, False)
    assert second.seen[0] == status(True, at(1003), 5.0, True)  # the first run's answer, 5 s before
    assert second.seen[1] == status(True, at(1010), 0.0, True)


@pytest.mark.parametrize("window", [0, -1, math.nan, math.inf, True, "60"])
def test_window_must_be_a_positive_number(flavor: Flavor, window: Any) -> None:
    bot = flavor.make()
    try:
        with pytest.raises(ValueError, match="window must be a number of seconds > 0"):
            bot.health(window=window)
    finally:
        flavor.close(bot)


def test_health_is_a_plain_method_on_both_bots() -> None:
    for bot_class in (Bot, AsyncBot):
        assert not inspect.iscoroutinefunction(bot_class.health)


def test_the_status_is_frozen() -> None:
    value = status(True, None, None, False)
    with pytest.raises(dataclasses.FrozenInstanceError):
        value.running = False  # type: ignore[misc]


def test_health_is_read_safely_from_other_threads(clock: Clock) -> None:
    """``Bot``: threads reading ``health()`` while polling writes it always see a consistent status."""
    bad: list[HealthStatus] = []
    done = threading.Event()
    polling = Polling(clock, *[(1.0, empty) for _ in range(200)])
    bot = Bot(TOKEN, transport=httpx.MockTransport(polling), connect_retries=0)
    polling.bot = bot

    def read() -> None:
        while not done.is_set():
            seen = bot.health()
            if seen.healthy and (not seen.running or seen.age is None or seen.last_poll_at is None):
                bad.append(seen)

    readers = [threading.Thread(target=read) for _ in range(4)]
    for reader in readers:
        reader.start()
    try:
        bot.run_polling(workers=1)
    finally:
        done.set()
        for reader in readers:
            reader.join()
        bot.close_client()
    assert bad == []
    assert len(polling.seen) == 201
    assert polling.seen[-1] == status(True, at(1200), 0.0, True)
