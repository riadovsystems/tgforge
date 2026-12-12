"""The "already running" check of ``run_polling`` / ``run_webhook`` is atomic (DEC-170).

Two starts at once on one bot (two threads behind a barrier on ``Bot``, two tasks on ``AsyncBot``): exactly one runs,
the other gets the ``RuntimeError``. The health server's start is slowed down so the run that wins is still starting
while the other one checks: before DEC-170 both passed the check there and both ran. The loser waits until the winner
has called Telegram, then stops it.
"""

from __future__ import annotations

import asyncio
import socket
import threading
import time
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor

import tgforge._io.aio
import tgforge._io.sync
from tgforge._async.health_server import AsyncHealthServer
from tgforge._sync.health_server import HealthServer
from tgforge.bot import AsyncBot, Bot

SLOW = 0.2  # seconds the health server takes to start: the window the second start falls into
URL = "https://example.com/telegram"


class Api:
    """The fake Bot API: ``getUpdates`` answers an empty batch (a little later), ``setWebhook`` ``True``."""

    def __init__(self) -> None:
        self.polls = 0
        self.webhooks = 0

    def called(self) -> bool:
        return self.polls > 0 or self.webhooks > 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "getUpdates":
            self.polls += 1
            time.sleep(0.005)
            return httpx.Response(200, json={"ok": True, "result": []})
        assert method == "setWebhook", method
        self.webhooks += 1
        return httpx.Response(200, json={"ok": True, "result": True})


@pytest.fixture
def slow_health(monkeypatch: pytest.MonkeyPatch) -> None:
    """The health server of ``run_polling`` takes ``SLOW`` seconds to bind, on both flavours."""

    sync_original = HealthServer.start.__func__  # type: ignore[attr-defined]

    def slow_sync_start(cls: type[HealthServer], *args: Any) -> HealthServer:
        time.sleep(SLOW)
        return sync_original(cls, *args)  # type: ignore[no-any-return]

    original = AsyncHealthServer.start.__func__  # type: ignore[attr-defined]

    async def slow_start(cls: type[AsyncHealthServer], *args: Any) -> AsyncHealthServer:
        await asyncio.sleep(SLOW)
        return await original(cls, *args)

    monkeypatch.setattr(HealthServer, "start", classmethod(slow_sync_start))
    monkeypatch.setattr(AsyncHealthServer, "start", classmethod(slow_start))


def _starts(kinds: tuple[str, str]) -> list[Callable[[Any], Any]]:
    """For each kind, the call that starts it on a bot (polling with the slow health server, a webhook on port 0)."""
    calls = {
        "polling": lambda bot: bot.run_polling(health_port=0, workers=1),
        "webhook": lambda bot: bot.run_webhook(URL, port=0, workers=1),
    }
    return [calls[kind] for kind in kinds]


def _stop(bot: Bot | AsyncBot) -> None:
    bot.stop_polling()
    bot.stop_webhook()


def _check_outcome(bot: Bot | AsyncBot, api: Api, kinds: tuple[str, str], outcomes: list[object]) -> None:
    errors = [outcome for outcome in outcomes if isinstance(outcome, BaseException)]
    assert len(errors) == 1, outcomes  # exactly one start failed ...
    assert isinstance(errors[0], RuntimeError)
    assert "is already running on this bot" in str(errors[0])
    winner = kinds[outcomes.index(next(o for o in outcomes if not isinstance(o, BaseException)))]
    if winner == "polling":  # ... and the other one ran (the loser waited for its call)
        assert api.polls >= 1
        assert api.webhooks == 0
    else:
        assert api.webhooks == 1
    assert not bot._polling  # noqa: SLF001
    assert not bot._webhook  # noqa: SLF001


@pytest.mark.usefixtures("slow_health")
@pytest.mark.parametrize("kinds", [("polling", "polling"), ("polling", "webhook"), ("webhook", "polling")])
def test_two_threads_start_at_once_on_bot(kinds: tuple[str, str]) -> None:
    api = Api()
    bot = Bot(TOKEN, transport=httpx.MockTransport(api))
    barrier = threading.Barrier(2)
    outcomes: list[object] = [None, None]

    def start(index: int, call: Callable[[Any], Any]) -> None:
        barrier.wait()
        if kinds[index] == "webhook":
            time.sleep(SLOW / 4)  # polling checks first and is still starting when the webhook checks
        try:
            call(bot)
        except RuntimeError as error:
            outcomes[index] = error
            _wait_for(api.called)  # the other one runs
            _stop(bot)

    threads = [
        threading.Thread(target=start, args=(index, call), daemon=True) for index, call in enumerate(_starts(kinds))
    ]
    try:
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(10)
        assert not any(thread.is_alive() for thread in threads), "a run did not stop"
    finally:
        _stop(bot)
        bot.close_client()
    _check_outcome(bot, api, kinds, outcomes)


@pytest.mark.usefixtures("slow_health")
@pytest.mark.parametrize("kinds", [("polling", "polling"), ("polling", "webhook"), ("webhook", "polling")])
def test_two_tasks_start_at_once_on_async_bot(kinds: tuple[str, str]) -> None:
    api = Api()
    outcomes: list[object] = [None, None]

    async def main() -> None:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(api)) as bot:

            async def start(index: int, call: Callable[[Any], Any]) -> None:
                try:
                    await call(bot)
                except RuntimeError as error:
                    outcomes[index] = error
                    while not api.called():  # the other one runs
                        await asyncio.sleep(0.01)
                    _stop(bot)

            await asyncio.wait_for(asyncio.gather(*(start(i, call) for i, call in enumerate(_starts(kinds)))), 10)
            _check_outcome(bot, api, kinds, outcomes)
            assert bot._polling_stop is None  # noqa: SLF001
            assert bot._webhook_stop is None  # noqa: SLF001

    asyncio.run(main())


def test_the_flag_is_cleared_when_the_health_port_is_taken(flavor: Flavor) -> None:
    """The run is marked before the health server binds: a port in use clears it again, and a next run starts."""
    api = Api()
    bot = flavor.make(transport=httpx.MockTransport(api))
    try:
        with socket.socket() as taken:
            taken.bind(("127.0.0.1", 0))
            taken.listen()
            port = taken.getsockname()[1]
            with pytest.raises(OSError, match="health endpoint cannot listen"):
                if isinstance(bot, AsyncBot):
                    asyncio.run(bot.run_polling(health_port=port))
                else:
                    bot.run_polling(health_port=port)
        assert not bot._polling  # noqa: SLF001
        assert api.polls == 0
        if isinstance(bot, AsyncBot):
            assert bot._polling_stop is None  # noqa: SLF001

            async def run_and_stop() -> None:
                task = asyncio.ensure_future(bot.run_polling(workers=1))
                while api.polls == 0:
                    await asyncio.sleep(0.01)
                bot.stop_polling()
                await asyncio.wait_for(task, 10)

            asyncio.run(run_and_stop())
        else:
            stopper = threading.Thread(target=lambda: (_wait_for(lambda: api.polls > 0), bot.stop_polling()))
            stopper.start()
            bot.run_polling(workers=1)
            stopper.join()
        assert api.polls >= 1
        assert not bot._polling  # noqa: SLF001
    finally:
        flavor.close(bot)


def _wait_for(condition: Callable[[], bool]) -> None:
    deadline = time.monotonic() + 10
    while not condition():
        assert time.monotonic() < deadline
        time.sleep(0.01)


@pytest.mark.parametrize("kind", ["polling", "webhook"])
def test_an_ending_run_clears_only_its_own_stop(flavor: Flavor, kind: str) -> None:
    """A run that ends leaves the stop of a next run alone: the interleaving is simulated by storing the next run's
    stop while the first runs (and stopping the first), so the first run's end finds a stop that is not its own. Before
    the fix it cleared it, and every ``stop_polling()`` / ``stop_webhook()`` of the next run was lost."""
    attribute = "_polling_stop" if kind == "polling" else "_webhook_stop"
    signals = tgforge._io.aio if flavor.is_async else tgforge._io.sync
    holder: list[Any] = []

    def answer(request: httpx.Request) -> httpx.Response:
        bot = holder[0]
        own = getattr(bot, attribute)
        if len(holder) == 1:
            holder.append(signals.Signal())  # the next run's stop
            setattr(bot, attribute, holder[1])
            own.set()  # the first run stops
        result: object = [] if kind == "polling" else True
        return httpx.Response(200, json={"ok": True, "result": result})

    bot = flavor.make(transport=httpx.MockTransport(answer))
    holder.append(bot)
    try:

        def run() -> Any:
            if kind == "polling":
                return bot.run_polling(workers=1)
            return bot.run_webhook(URL, port=0)

        if isinstance(bot, AsyncBot):

            async def main() -> None:
                await asyncio.wait_for(run(), 10)
                assert getattr(bot, attribute) is holder[1]
                bot.stop_polling() if kind == "polling" else bot.stop_webhook()
                assert holder[1].is_set()

            asyncio.run(main())
        else:
            run()
            assert getattr(bot, attribute) is holder[1]
            bot.stop_polling() if kind == "polling" else bot.stop_webhook()
            assert holder[1].is_set()
        assert not bot._polling and not bot._webhook  # noqa: SLF001
    finally:
        setattr(bot, attribute, None)
        flavor.close(bot)
