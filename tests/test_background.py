"""``bot.run_in_background()`` on both bots (DEC-094, DEC-112): a result through the future / task, errors to
``on_error``, the handler returning while the work runs on with no state lock held, the graceful shutdown and
``close_client()`` waiting for the work, the wrong kind of function rejected.

Nothing sleeps: background work waits for events (their timeout only turns a hang into a failure). ``waiting`` is set
when the bot starts waiting for its background work (``_wait_background`` is wrapped), so work that waits for it proves
the wait.
"""

from __future__ import annotations

import asyncio
import gc
import logging
import threading
from concurrent.futures import Future
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor, record_errors
from test_polling import Script, batch, message, poll

import tgforge.dispatcher
from tgforge.bot import AsyncBot, Bot

WAIT = 5.0  # seconds before an event gives up: a failure instead of a hang, never reached when passing


@pytest.fixture
def waiting(monkeypatch: pytest.MonkeyPatch) -> threading.Event:
    """Set when a bot starts waiting for its background work (graceful shutdown or ``close_client()``)."""
    event = threading.Event()
    sync_wait = tgforge.dispatcher._SyncDispatcher._wait_background
    async_wait = tgforge.dispatcher._AsyncDispatcher._wait_background

    def wait(self: Any) -> None:
        event.set()
        sync_wait(self)

    async def wait_async(self: Any) -> None:
        event.set()
        await async_wait(self)

    monkeypatch.setattr(tgforge.dispatcher._SyncDispatcher, "_wait_background", wait)
    monkeypatch.setattr(tgforge.dispatcher._AsyncDispatcher, "_wait_background", wait_async)
    return event


class Boom(Exception):
    pass


# --- the result and the errors --------------------------------------------------------------------------------------


def test_a_result_through_the_future() -> None:
    with Bot(TOKEN) as bot:
        future = bot.run_in_background(lambda a, b=0: a + b, 2, b=3)
        assert isinstance(future, Future)
        assert future.result(WAIT) == 5


def test_a_result_through_the_task() -> None:
    async def add(a: int, b: int = 0) -> int:
        return a + b

    async def main() -> int:
        async with AsyncBot(TOKEN) as bot:
            task = bot.run_in_background(add, 2, b=3)
            assert isinstance(task, asyncio.Task)
            return await task

    assert asyncio.run(main()) == 5


def test_sync_work_runs_in_a_background_thread_with_the_callers_context_variables() -> None:
    import contextvars

    variable: contextvars.ContextVar[str] = contextvars.ContextVar("variable", default="unset")
    variable.set("caller")
    with Bot(TOKEN) as bot:
        name, daemon, value = bot.run_in_background(
            lambda: (threading.current_thread().name, threading.current_thread().daemon, variable.get())
        ).result(WAIT)
    assert name.startswith("tgforge-background")
    assert daemon  # a second Ctrl+C ends the process even while the work runs (DEC-063, DEC-112)
    assert value == "caller"


def test_an_error_reaches_on_error_and_stays_the_futures_exception(flavor: Flavor) -> None:
    def fail(value: int) -> None:
        raise Boom(value)

    async def async_fail(value: int) -> None:
        raise Boom(value)

    bot = flavor.make()
    reported = record_errors(bot)
    try:
        if isinstance(bot, AsyncBot):

            async def main() -> None:
                task = bot.run_in_background(async_fail, 7)
                with pytest.raises(Boom):
                    await task

            asyncio.run(main())
        else:
            assert isinstance(bot, Bot)
            future = bot.run_in_background(fail, 7)
            with pytest.raises(Boom):
                future.result(WAIT)
    finally:
        flavor.close(bot)
    assert len(reported) == 1
    error, update = reported[0]
    assert isinstance(error, Boom) and error.args == (7,)
    assert update is None


def test_without_on_error_the_error_is_logged_naming_the_function(
    flavor: Flavor, caplog: pytest.LogCaptureFixture
) -> None:
    def fail() -> None:
        raise Boom

    async def async_fail() -> None:
        raise Boom

    caplog.set_level(logging.ERROR, logger="tgforge.dispatcher")
    bot = flavor.make()
    try:
        if isinstance(bot, AsyncBot):

            async def main() -> None:
                with pytest.raises(Boom):
                    await bot.run_in_background(async_fail)

            asyncio.run(main())
        else:
            assert isinstance(bot, Bot)
            with pytest.raises(Boom):
                bot.run_in_background(fail).result(WAIT)
    finally:
        flavor.close(bot)
    [record] = [record for record in caplog.records if record.name == "tgforge.dispatcher"]
    assert "background function" in record.getMessage() and "fail raised Boom" in record.getMessage()


def test_an_unawaited_failed_task_is_not_logged_as_never_retrieved(caplog: pytest.LogCaptureFixture) -> None:
    async def fail() -> None:
        raise Boom

    reported: list[Exception] = []

    async def main() -> None:
        async with AsyncBot(TOKEN) as bot:

            @bot.on_error
            async def record(error: Exception, update: Any) -> None:
                reported.append(error)

            bot.run_in_background(fail)  # never awaited: close_client waits for it

    caplog.set_level(logging.ERROR)
    asyncio.run(main())
    gc.collect()
    assert len(reported) == 1
    assert "never retrieved" not in caplog.text


# --- outside the update -------------------------------------------------------------------------------------------


def test_the_handler_returns_while_the_work_runs_on_holding_no_state_lock(flavor: Flavor) -> None:
    """Two updates of one user in one chat, both using state, ``workers=2``: the first starts work that waits for the
    second update's handler; the second (which starts using state once the first handler returned) gets the state lock
    while the work still runs, because the work holds none."""
    log: list[str] = []
    first_returning = threading.Event()
    second_ran = threading.Event()
    script = Script(batch(message(1, "first"), message(2, "second")))

    def work() -> None:
        assert second_ran.wait(WAIT), "timed out"
        log.append("work done")

    async def async_work() -> None:
        assert await asyncio.to_thread(second_ran.wait, WAIT), "timed out"
        log.append("work done")

    def setup(bot: Any) -> None:
        if isinstance(bot, AsyncBot):

            @bot.on_message()
            async def async_handler(message: Any, ctx: Any) -> None:  # the lock is held from the handover (DEC-097)
                if message.text == "first":
                    ctx.state = message.text
                    bot.run_in_background(async_work)
                    log.append("first returned")
                    first_returning.set()
                else:
                    ctx.state = message.text
                    log.append("second ran")
                    second_ran.set()

        else:

            @bot.on_message()
            def handler(message: Any, ctx: Any) -> None:  # the lock is held from the first state access
                if message.text == "first":
                    ctx.state = message.text
                    bot.run_in_background(work)
                    log.append("first returned")
                    first_returning.set()
                else:
                    assert first_returning.wait(WAIT), "timed out"  # the first update has the lock first
                    ctx.state = message.text
                    log.append("second ran")
                    second_ran.set()

    poll(flavor, script, setup, workers=2)
    assert log == ["first returned", "second ran", "work done"]


# --- waiting for the work -----------------------------------------------------------------------------------------


def test_graceful_shutdown_of_run_polling_waits_for_the_work(flavor: Flavor, waiting: threading.Event) -> None:
    started: list[Any] = []
    script = Script(batch(message(1)))

    def work() -> str:
        assert waiting.wait(WAIT), "timed out"
        return "done"

    async def async_work() -> str:
        assert await asyncio.to_thread(waiting.wait, WAIT), "timed out"
        return "done"

    def setup(bot: Any) -> None:
        if isinstance(bot, AsyncBot):

            @bot.on_message()
            async def async_handler(message: Any) -> None:
                started.append(bot.run_in_background(async_work))

        else:

            @bot.on_message()
            def handler(message: Any) -> None:
                started.append(bot.run_in_background(work))

    poll(flavor, script, setup)
    [work_started] = started
    assert work_started.done() and work_started.result() == "done"


def test_graceful_shutdown_of_run_webhook_waits_for_the_work(flavor: Flavor, waiting: threading.Event) -> None:
    """``run_webhook`` stopped from the work's caller: it returns only once the work is done."""
    started: list[Any] = []

    def api(request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/setWebhook")
        return httpx.Response(200, json={"ok": True, "result": True})

    def work() -> str:
        assert waiting.wait(WAIT), "timed out"
        return "done"

    async def async_work() -> str:
        assert await asyncio.to_thread(waiting.wait, WAIT), "timed out"
        return "done"

    bot = flavor.make(transport=httpx.MockTransport(api), connect_retries=0)
    url = "https://example.com/hook"
    try:
        if isinstance(bot, AsyncBot):

            async def main() -> None:
                original = bot.set_webhook

                async def set_webhook(*args: Any, **kwargs: Any) -> Any:
                    result = await original(*args, **kwargs)
                    started.append(bot.run_in_background(async_work))
                    bot.stop_webhook()
                    return result

                bot.set_webhook = set_webhook  # type: ignore[method-assign]
                await bot.run_webhook(url, port=0)

            asyncio.run(main())
        else:
            assert isinstance(bot, Bot)
            original_sync = bot.set_webhook

            def set_webhook_sync(*args: Any, **kwargs: Any) -> Any:
                result = original_sync(*args, **kwargs)
                started.append(bot.run_in_background(work))
                bot.stop_webhook()
                return result

            bot.set_webhook = set_webhook_sync  # type: ignore[method-assign]
            bot.run_webhook(url, port=0)
    finally:
        flavor.close(bot)
    [work_started] = started
    assert work_started.done() and work_started.result() == "done"


def test_close_client_waits_for_the_work_and_the_work_it_starts(flavor: Flavor, waiting: threading.Event) -> None:
    done: list[str] = []

    def inner() -> None:
        assert waiting.wait(WAIT), "timed out"
        done.append("inner")

    def outer(bot: Bot) -> None:
        bot.run_in_background(inner)
        done.append("outer")

    async def async_inner() -> None:
        assert await asyncio.to_thread(waiting.wait, WAIT), "timed out"
        done.append("inner")

    async def async_outer(bot: AsyncBot) -> None:
        bot.run_in_background(async_inner)
        done.append("outer")

    if flavor.is_async:

        async def main() -> None:
            async with AsyncBot(TOKEN) as bot:
                bot.run_in_background(async_outer, bot)

        asyncio.run(main())
    else:
        with Bot(TOKEN) as bot:
            bot.run_in_background(outer, bot)
    assert sorted(done) == ["inner", "outer"]


def test_close_client_called_from_the_work_does_not_wait_for_itself(flavor: Flavor) -> None:
    def close(bot: Bot) -> str:
        bot.close_client()
        return "closed"

    async def async_close(bot: AsyncBot) -> str:
        await bot.close_client()
        return "closed"

    if flavor.is_async:

        async def main() -> str:
            bot = AsyncBot(TOKEN)
            return await asyncio.wait_for(bot.run_in_background(async_close, bot), WAIT)

        assert asyncio.run(main()) == "closed"
    else:
        bot = Bot(TOKEN)
        assert bot.run_in_background(close, bot).result(WAIT) == "closed"


def test_a_second_cancellation_during_the_album_flush_cancels_the_background_tasks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The shutdown's drain is cancelled while the albums are still flushed: the background tasks are cancelled and
    awaited before the cancellation goes on (DEC-047, DEC-112)."""
    flushing = asyncio.Event()

    async def flush_forever(self: Any, pool: Any) -> None:
        flushing.set()
        await asyncio.Event().wait()

    monkeypatch.setattr(tgforge.dispatcher._AsyncDispatcher, "_flush_albums", flush_forever)

    async def work_forever() -> None:
        await asyncio.Event().wait()

    async def main() -> None:
        bot = AsyncBot(TOKEN)
        work = bot.run_in_background(work_forever)
        try:
            drain = asyncio.ensure_future(bot._drain(None))  # type: ignore[arg-type]  # the patched flush ignores it
            await asyncio.wait_for(flushing.wait(), WAIT)
            drain.cancel()
            with pytest.raises(asyncio.CancelledError):
                await drain
            assert work.cancelled()
            assert not bot._background_tasks
        finally:
            work.cancel()  # a failing run must not hang in close_client
            await bot.close_client()

    asyncio.run(main())


# --- the wrong kind -----------------------------------------------------------------------------------------------


def test_bot_rejects_an_async_def() -> None:
    async def work() -> None:
        pass

    with Bot(TOKEN) as bot, pytest.raises(TypeError, match="background function .*work is an async def, but Bot"):
        bot.run_in_background(work)


def test_async_bot_rejects_a_plain_def() -> None:
    def work() -> None:
        pass

    async def main() -> None:
        async with AsyncBot(TOKEN) as bot:
            with pytest.raises(TypeError, match="background function .*work is a plain def, but AsyncBot"):
                bot.run_in_background(work)

    asyncio.run(main())


def test_async_bot_outside_a_running_loop_is_a_runtime_error() -> None:
    async def work() -> None:
        pass

    bot = AsyncBot(TOKEN)
    with pytest.raises(RuntimeError, match="needs a running event loop"):
        bot.run_in_background(work)
    asyncio.run(bot.close_client())
