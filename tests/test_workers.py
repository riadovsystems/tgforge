"""Concurrency and graceful shutdown of ``run_polling`` (DEC-047, DEC-063) on both bots.

Handlers block on barriers and events instead of sleeping: a barrier of ``n`` parties is passed only when ``n`` handlers
run at the same time (its timeout only turns a hang into a failure). ``joining`` is set when ``run_polling`` starts
waiting for the handlers in flight (the workers' ``join`` is wrapped), so a handler that waits for it proves the wait.
The fake Bot API is ``Script`` of ``test_polling.py``; its ``confirmations`` keep the shutdown's last ``getUpdates``.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import signal
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import Flavor, record_errors
from test_polling import Script, Step, batch, message, poll

import tgforge._io.aio
import tgforge._io.sync
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import Unauthorized

GET_ME = (Path(__file__).parent / "fixtures" / "responses" / "get_me.json").read_bytes()  # username "order_desk_bot"
WAIT = 5.0  # seconds before a barrier or an event gives up: a failure instead of a hang, never reached when passing


def confirmation(offset: int, kinds: list[str] | None = None) -> dict[str, Any]:
    """The body of the last ``getUpdates`` of a graceful shutdown."""
    return {"offset": offset, "limit": 1, "timeout": 0, "allowed_updates": ["message"] if kinds is None else kinds}


class Meeting:
    """``parties`` handlers wait for each other, in threads (``Bot``) or tasks (``AsyncBot``)."""

    def __init__(self, parties: int, action: Callable[[], None] = lambda: None) -> None:
        self.parties = parties
        self.action = action
        self.barrier = threading.Barrier(parties, action, timeout=WAIT)
        self.async_barrier: asyncio.Barrier | None = None

    def meet(self) -> None:
        self.barrier.wait()

    async def async_meet(self) -> None:
        if self.async_barrier is None:
            self.async_barrier = asyncio.Barrier(self.parties)
        async with asyncio.timeout(WAIT):
            index = await self.async_barrier.wait()
        if index == 0:
            self.action()


class Active:
    """Counts the handlers running at a time and keeps the highest count."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.now = 0
        self.most = 0

    def enter(self) -> None:
        with self.lock:
            self.now += 1
            self.most = max(self.most, self.now)

    def leave(self) -> None:
        with self.lock:
            self.now -= 1


def handler(flavor: Flavor, body: Callable[[Any], None], wait: Callable[[Any], bool] | None = None) -> Any:
    """An ``on_message`` handler of the bot's kind: ``body(message)``, after ``wait(message)`` (a blocking call, run in
    a thread on ``AsyncBot``) when given. ``wait`` returns ``False`` on a timeout, which fails the test."""

    def run(message: Any) -> None:
        if wait is not None:
            assert wait(message), "timed out"
        body(message)

    if flavor.is_async:

        async def async_handler(message: Any) -> None:
            if wait is not None:
                assert await asyncio.to_thread(wait, message), "timed out"
            body(message)

        return async_handler
    return run


@pytest.fixture
def joining(monkeypatch: pytest.MonkeyPatch) -> threading.Event:
    """Set when ``run_polling`` starts waiting for the handlers in flight (on ``Bot`` that is ``wait_idle``, before the
    albums held are handed out, DEC-109, and then ``join``)."""
    event = threading.Event()
    pool_join = tgforge._io.sync.Workers.join
    pool_wait_idle = tgforge._io.sync.Workers.wait_idle
    async_wait_idle = tgforge._io.aio.Workers.wait_idle

    def join(self: Any) -> None:
        event.set()
        pool_join(self)

    def wait_idle(self: Any) -> None:
        event.set()
        pool_wait_idle(self)

    async def wait_idle_async(self: Any) -> None:
        event.set()
        await async_wait_idle(self)

    monkeypatch.setattr(tgforge._io.sync.Workers, "join", join)
    monkeypatch.setattr(tgforge._io.sync.Workers, "wait_idle", wait_idle)
    monkeypatch.setattr(tgforge._io.aio.Workers, "wait_idle", wait_idle_async)
    return event


class Logged(Script):
    """``Script`` that also writes ``confirm <offset>`` into ``log`` when the shutdown's last ``getUpdates`` comes."""

    def __init__(self, log: list[str], *steps: Step) -> None:
        super().__init__(*steps)
        self.log = log

    def __call__(self, request: httpx.Request) -> Any:
        body = json.loads(request.content)
        if body.get("limit") == 1:
            self.log.append(f"confirm {body['offset']}")
        return super().__call__(request)


def run(flavor: Flavor, script: Script, setup: Callable[[Any], None], log: list[str], **options: Any) -> None:
    """``poll`` that writes ``returned`` into ``log`` when ``run_polling`` returns or raises."""
    try:
        poll(flavor, script, setup, **options)
    finally:
        log.append("returned")


# --- the option ----------------------------------------------------------------------------------------------------


def test_workers_is_keyword_only_with_default_two(flavor: Flavor) -> None:
    parameter = inspect.signature(flavor.bot_class.run_polling).parameters["workers"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default == 2


@pytest.mark.parametrize("value", [0, -1, 1.5, True, "2", None])
def test_workers_must_be_a_positive_int(flavor: Flavor, value: Any) -> None:
    script = Script()
    with pytest.raises(ValueError, match="workers must be an int >= 1"):
        poll(flavor, script, workers=value)
    assert script.bodies == []


# --- concurrency ---------------------------------------------------------------------------------------------------


def test_two_handlers_run_at_once_by_default(flavor: Flavor) -> None:
    meeting = Meeting(2)
    texts: list[str] = []
    script = Script(batch(message(1, "a"), message(2, "b")))
    bot = flavor.make(transport=httpx.MockTransport(script), connect_retries=0)
    script.bot = bot
    try:
        if isinstance(bot, AsyncBot):

            async def async_handler(message: Any) -> None:
                await meeting.async_meet()
                texts.append(message.text)

            bot.on_message()(async_handler)
            asyncio.run(bot.run_polling())  # the default: 2 workers
        else:
            assert isinstance(bot, Bot)

            def sync_handler(message: Any) -> None:
                meeting.meet()
                texts.append(message.text)

            bot.on_message()(sync_handler)
            bot.run_polling()
    finally:
        flavor.close(bot)
    assert sorted(texts) == ["a", "b"]


@pytest.mark.parametrize("workers", [2, 3])
def test_never_more_than_workers_and_fetching_waits(flavor: Flavor, workers: int) -> None:
    """Six updates in one batch go in groups of ``workers``; while a group runs, no ``getUpdates`` is sent."""
    active = Active()
    seen_requests: list[int] = []
    script = Script(batch(*(message(update_id, str(update_id)) for update_id in range(1, 7))))
    meeting = Meeting(workers, lambda: seen_requests.append(len(script.bodies)))

    def setup(bot: Any) -> None:
        if flavor.is_async:

            async def async_handler(message: Any) -> None:
                active.enter()
                await meeting.async_meet()
                active.leave()

            bot.on_message()(async_handler)
        else:

            def sync_handler(message: Any) -> None:
                active.enter()
                meeting.meet()
                active.leave()

            bot.on_message()(sync_handler)

    poll(flavor, script, setup, workers=workers)
    assert active.most == workers
    assert seen_requests == [1] * (6 // workers)  # every group met before the second getUpdates


def test_one_worker_is_strictly_sequential(flavor: Flavor) -> None:
    log: list[str] = []
    script = Script(batch(message(1, "a"), message(2, "b")), batch(message(3, "c")))

    def body(message: Any) -> None:
        log.append(f"{message.text} after {len(script.bodies)} getUpdates")

    poll(flavor, script, lambda bot: bot.on_message()(handler(flavor, body)), workers=1)
    assert log == ["a after 1 getUpdates", "b after 1 getUpdates", "c after 2 getUpdates"]


def test_middleware_commands_and_on_error_under_concurrency(flavor: Flavor) -> None:
    """Two updates meet in a middleware, then race to ``commands=`` (one ``getMe`` between them) and fail into
    ``on_error`` with their own update."""
    methods: list[str] = []
    command = "/start@order_desk_bot"
    updates = [message(update_id, command) for update_id in (1, 2)]
    for update in updates:
        update["message"]["entities"] = [{"type": "bot_command", "offset": 0, "length": len(command)}]
    script = Script(batch(*updates))

    def api(request: httpx.Request) -> Any:
        methods.append(request.url.path.rsplit("/", 1)[1])
        if request.url.path.endswith("/getMe"):
            return httpx.Response(200, content=GET_ME)
        return script(request)

    meeting = Meeting(2)
    seen: list[int] = []

    class Boom(Exception):
        pass

    bot = flavor.make(transport=httpx.MockTransport(api), connect_retries=0)
    script.bot = bot
    try:
        errors = record_errors(bot)
        if isinstance(bot, AsyncBot):

            async def async_middleware(update: Any, call_next: Any) -> None:
                await meeting.async_meet()
                seen.append(update.update_id)
                await call_next()

            async def async_raise(message: Any) -> None:
                raise Boom(message.message_id)

            bot.middleware(async_middleware)
            bot.on_message(commands=["start"])(async_raise)
            asyncio.run(bot.run_polling(workers=2))
        else:
            assert isinstance(bot, Bot)

            def middleware(update: Any, call_next: Any) -> None:
                meeting.meet()
                seen.append(update.update_id)
                call_next()

            def sync_raise(message: Any) -> None:
                raise Boom(message.message_id)

            bot.middleware(middleware)
            bot.on_message(commands=["start"])(sync_raise)
            bot.run_polling(workers=2)
    finally:
        flavor.close(bot)
    assert methods.count("getMe") == 1
    assert sorted(seen) == [1, 2]
    assert sorted(update.update_id for _, update in errors) == [1, 2]
    assert all(isinstance(error, Boom) for error, _ in errors)


# --- graceful shutdown ---------------------------------------------------------------------------------------------


def test_stop_waits_for_the_handler_in_flight_then_confirms(flavor: Flavor, joining: threading.Event) -> None:
    """``stop`` stops polling while ``slow`` still runs; ``slow`` ends only once shutdown waits for it, and the
    confirming ``getUpdates`` comes after it."""
    log: list[str] = []
    script = Logged(log, batch(message(1, "slow"), message(2, "stop")), batch(message(3, "never")))
    bots: list[Any] = []

    def body(message: Any) -> None:
        if message.text == "stop":
            bots[0].stop_polling()
        log.append(f"{message.text} done")

    def wait(message: Any) -> bool:
        return message.text != "slow" or joining.wait(WAIT)

    def setup(bot: Any) -> None:
        bots.append(bot)
        bot.on_message()(handler(flavor, body, wait))

    run(flavor, script, setup, log, workers=2)
    assert log == ["stop done", "slow done", "confirm 3", "returned"]
    assert len(script.bodies) == 1
    assert script.confirmations == [confirmation(3)]


def test_nothing_to_confirm_when_the_last_request_carried_the_offset(flavor: Flavor) -> None:
    """Stopped during an idle long poll that already sent the offset: no last ``getUpdates``."""
    texts: list[str] = []
    script = Script(batch(message(1)), batch())
    poll(flavor, script, lambda bot: bot.on_message()(handler(flavor, lambda m: texts.append(m.text))), workers=1)
    assert texts == ["hi"]
    if flavor.is_async:  # the stop may interrupt the idle request before its answer is read: then it is confirmed
        assert script.confirmations in ([], [confirmation(2)])
    else:
        assert script.confirmations == []


def test_async_stop_interrupts_a_long_poll_in_progress() -> None:
    """On ``AsyncBot`` ``stop_polling()`` cancels a ``getUpdates`` that would never be answered."""
    flavor = Flavor(AsyncBot)
    in_progress = asyncio.Event()

    async def long_poll(request: httpx.Request) -> httpx.Response:
        in_progress.set()
        await asyncio.Event().wait()  # never answered
        raise AssertionError("not interrupted")

    script = Script(batch(message(1, "first")), long_poll)
    bots: list[Any] = []

    async def stopper(message: Any) -> None:
        await in_progress.wait()
        bots[0].stop_polling()

    def setup(bot: Any) -> None:
        bots.append(bot)
        bot.on_message()(stopper)

    poll(flavor, script, setup, workers=2)
    assert len(script.bodies) == 2
    # The interrupted request does not count as sent: the handled update is confirmed again.
    assert script.confirmations == [confirmation(2)]


@pytest.fixture
def default_sigint() -> Iterator[None]:
    """Python's own SIGINT handler for the test, whatever the runner inherited (an ignored SIGINT, a CI wrapper's
    handler): ``KeyboardInterrupt`` on ``Bot``; ``asyncio.run`` installs its cancelling handler only over this one."""
    previous = signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, previous)


def interrupt(request: httpx.Request) -> httpx.Response:
    """Ctrl+C while ``getUpdates`` is out: a real SIGINT (``asyncio.run`` cancels the polling task on it)."""
    signal.raise_signal(signal.SIGINT)  # Bot: KeyboardInterrupt here; AsyncBot: the polling task is cancelled
    return httpx.Response(200, json={"ok": True, "result": []})


@pytest.mark.usefixtures("default_sigint")
def test_keyboard_interrupt_waits_confirms_and_is_raised(flavor: Flavor, joining: threading.Event) -> None:
    log: list[str] = []
    script = Logged(log, batch(message(1, "slow")), interrupt)

    def wait(message: Any) -> bool:
        return joining.wait(WAIT)

    def setup(bot: Any) -> None:
        bot.on_message()(handler(flavor, lambda m: log.append(f"{m.text} done"), wait))

    with pytest.raises(KeyboardInterrupt):
        run(flavor, script, setup, log, workers=2)
    assert log == ["slow done", "confirm 2", "returned"]
    assert script.confirmations == [confirmation(2)]


def test_async_cancelled_polling_task_shuts_down_and_reraises(joining: threading.Event) -> None:
    flavor = Flavor(AsyncBot)
    log: list[str] = []
    tasks: list[asyncio.Task[None]] = []

    def cancel(request: httpx.Request) -> httpx.Response:
        tasks[0].cancel()
        return httpx.Response(200, json={"ok": True, "result": []})

    script = Logged(log, batch(message(1, "slow")), cancel)
    bot = flavor.make(transport=httpx.MockTransport(script), connect_retries=0)
    assert isinstance(bot, AsyncBot)
    script.bot = bot
    bot.on_message()(handler(flavor, lambda m: log.append(f"{m.text} done"), lambda m: joining.wait(WAIT)))

    async def main() -> None:
        tasks.append(asyncio.ensure_future(bot.run_polling(workers=2)))
        with pytest.raises(asyncio.CancelledError):
            await tasks[0]
        await bot.close_client()

    asyncio.run(main())
    assert log == ["slow done", "confirm 2"]


def test_a_second_cancellation_cancels_the_handlers() -> None:
    flavor = Flavor(AsyncBot)
    started = asyncio.Event()
    cancelled: list[str] = []

    async def long_poll(request: httpx.Request) -> httpx.Response:
        await asyncio.Event().wait()  # never answered
        raise AssertionError("not interrupted")

    script = Script(batch(message(1)), long_poll)

    async def stuck(message: Any) -> None:
        started.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            cancelled.append(message.text)
            raise

    bot = flavor.make(transport=httpx.MockTransport(script), connect_retries=0)
    assert isinstance(bot, AsyncBot)
    script.bot = bot
    bot.on_message()(stuck)

    async def main() -> None:
        task = asyncio.ensure_future(bot.run_polling(workers=2))
        await started.wait()
        task.cancel()  # shutdown begins, waiting for the stuck handler
        for _ in range(5):
            await asyncio.sleep(0)
        assert not task.done()
        task.cancel()  # gives up waiting
        with pytest.raises(asyncio.CancelledError):
            await task
        await bot.close_client()

    asyncio.run(main())
    assert cancelled == ["hi"]


@pytest.mark.parametrize("raised", [SystemExit(3), KeyboardInterrupt()], ids=["SystemExit", "KeyboardInterrupt"])
def test_base_exception_from_a_handler_stops_polling_gracefully(flavor: Flavor, raised: BaseException) -> None:
    texts: list[str] = []
    script = Script(batch(message(1, "exit"), message(2, "next")), batch(message(3, "never")))

    def body(message: Any) -> None:
        texts.append(message.text)
        if message.text == "exit":
            raise raised

    with pytest.raises(type(raised)) as caught:
        poll(flavor, script, lambda bot: bot.on_message()(handler(flavor, body)), workers=1)
    assert caught.value is raised
    assert texts == ["exit", "next"]  # the batch in hand is handed out
    assert len(script.bodies) == 1
    assert script.confirmations == [confirmation(3)]


def test_an_error_that_ends_polling_waits_for_handlers_in_flight(flavor: Flavor, joining: threading.Event) -> None:
    log: list[str] = []
    unauthorized = (Path(__file__).parent / "fixtures" / "responses" / "error_unauthorized.json").read_bytes()
    script = Logged(log, batch(message(1, "slow")), lambda request: httpx.Response(401, content=unauthorized))

    def setup(bot: Any) -> None:
        bot.on_message()(handler(flavor, lambda m: log.append(f"{m.text} done"), lambda m: joining.wait(WAIT)))

    with pytest.raises(Unauthorized):
        run(flavor, script, setup, log, workers=2)
    assert log == ["slow done", "returned"]  # and no confirming getUpdates
    assert script.confirmations == []
