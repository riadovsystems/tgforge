"""The per-key state lock (DEC-072, DEC-078) on both bots: updates of one author that use state are not interleaved.

Handlers block on events and barriers instead of sleeping (``WAIT`` only turns a hang into a failure). ``Spy`` is the
bot's lock table with an event set when an update starts waiting for a key another update holds, so a handler can
wait for the proof that a second update of its key is blocked. Updates come through ``run_polling`` over the
``Script`` of ``test_polling.py`` or through ``process_update``.
"""

from __future__ import annotations

import asyncio
import threading
from collections.abc import Callable
from typing import Any

import msgspec
import pytest
from conftest import BOT_ID, TOKEN, Flavor
from test_polling import Script, batch, message, poll
from test_workers import WAIT, Active, Meeting

from tgforge._async.state import AsyncKeyLocks
from tgforge._sync.state import SyncKeyLocks
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.state import MemoryStorage

TARAS = 384719265
OLENA = 502231877
KEY = f"{BOT_ID}:{TARAS}:{TARAS}"


def by(update_id: int, user_id: int, text: str = "hi") -> dict[str, Any]:
    """A private text message of ``user_id`` (the recorded sample with another author and chat)."""
    update = message(update_id, text)
    sent = update["message"]
    update["message"] = {**sent, "from": {**sent["from"], "id": user_id}, "chat": {**sent["chat"], "id": user_id}}
    return update


class SyncSpy(SyncKeyLocks):
    """``Bot``'s lock table, recording acquisitions and setting ``contended`` when one has to wait; ``waiting`` counts
    the updates inside ``acquire`` (``changed`` notified when one enters)."""

    __slots__ = ("acquired", "changed", "contended", "waiting")

    def __init__(self) -> None:
        super().__init__()
        self.acquired: list[str] = []
        self.contended = threading.Event()
        self.changed = threading.Condition()
        self.waiting = 0

    def acquire(self, key: str) -> None:
        self.acquired.append(key)
        if key in self._locks:
            self.contended.set()
        with self.changed:
            self.waiting += 1
            self.changed.notify_all()
        try:
            super().acquire(key)
        finally:
            with self.changed:
                self.waiting -= 1


class AsyncSpy(AsyncKeyLocks):
    """``AsyncBot``'s lock table, recording acquisitions and setting ``contended`` when one has to wait."""

    __slots__ = ("acquired", "contended")

    def __init__(self) -> None:
        super().__init__()
        self.acquired: list[str] = []
        self.contended = threading.Event()

    async def acquire(self, key: str) -> None:
        self.acquired.append(key)
        if key in self._locks:
            self.contended.set()
        await super().acquire(key)


def spy(bot: Bot | AsyncBot) -> SyncSpy | AsyncSpy:
    bot._state_locks = AsyncSpy() if isinstance(bot, AsyncBot) else SyncSpy()  # type: ignore[assignment]
    return bot._state_locks  # type: ignore[return-value]


def table(bot: Bot | AsyncBot) -> dict[str, Any]:
    return bot._state_locks._locks


def stored(storage: MemoryStorage, key: str = KEY) -> Any:
    raw = storage.get(key)
    return None if raw is None else msgspec.json.decode(raw)


async def wait_async(event: threading.Event) -> None:
    assert await asyncio.to_thread(event.wait, WAIT), "timed out"


def wait(event: threading.Event) -> None:
    assert event.wait(WAIT), "timed out"


def on_message(bot: Bot | AsyncBot, sync: Callable[..., Any], async_: Callable[..., Any], **filters: Any) -> None:
    bot.on_message(**filters)(async_ if isinstance(bot, AsyncBot) else sync)


class Stored(Flavor):
    """``flavor`` whose bots keep their state in ``storage``."""

    def __init__(self, flavor: Flavor, storage: MemoryStorage) -> None:
        super().__init__(flavor.bot_class)
        self.storage = storage

    def make(self, **bot_kwargs: Any) -> Bot | AsyncBot:
        return super().make(storage=self.storage, **bot_kwargs)


def poll_with(
    flavor: Flavor, storage: MemoryStorage, script: Script, setup: Callable[[Any], None], **options: Any
) -> Any:
    """``poll`` over a bot with ``storage``, returning the bot (closed) for inspection."""
    made: list[Any] = []

    def setup_and_keep(bot: Any) -> None:
        made.append(bot)
        setup(bot)

    poll(Stored(flavor, storage), script, setup_and_keep, **options)
    return made[0]


def process(bot: Bot | AsyncBot, update: dict[str, Any]) -> None:
    if isinstance(bot, AsyncBot):
        asyncio.run(bot.process_update(update))
    else:
        bot.process_update(update)


def in_thread(call: Callable[[], None]) -> threading.Thread:
    """``call`` in a daemon thread; its exception is re-raised by ``finish``."""
    failures: list[BaseException] = []

    def run() -> None:
        try:
            call()
        except BaseException as error:  # noqa: BLE001 (re-raised in the test thread)
            failures.append(error)

    thread = threading.Thread(target=run, daemon=True)
    thread.failures = failures  # type: ignore[attr-defined]
    thread.start()
    return thread


def finish(thread: threading.Thread) -> None:
    thread.join(WAIT)
    assert not thread.is_alive(), "timed out (a deadlock?)"
    if thread.failures:  # type: ignore[attr-defined]
        raise thread.failures[0]  # type: ignore[attr-defined]


# --- one key at a time, different keys concurrent -----------------------------------------------------------------


def test_two_updates_of_one_author_never_run_at_once(flavor: Flavor) -> None:
    """Whichever update holds the key first waits until the other is blocked on the lock: the other never enters its
    state section meanwhile. (On ``Bot`` the lock comes with the first state read, so the section starts there.)"""
    storage = MemoryStorage()
    active = Active()
    log: list[str] = []
    script = Script(batch(by(1, TARAS, "a"), by(2, TARAS, "b")))
    locks: list[Any] = []

    def setup(bot: Any) -> None:
        locks.append(spy(bot))

        def sync_handler(message: Any, ctx: Context[Any]) -> None:
            ctx.data.setdefault("seen", []).append(message.text)
            active.enter()
            if not log:
                wait(locks[0].contended)
            log.append(message.text)
            active.leave()

        async def async_handler(message: Any, ctx: Context[Any]) -> None:
            ctx.data.setdefault("seen", []).append(message.text)
            active.enter()
            if not log:
                await wait_async(locks[0].contended)
            log.append(message.text)
            active.leave()

        on_message(bot, sync_handler, async_handler)

    bot = poll_with(flavor, storage, script, setup, workers=2)
    assert active.most == 1
    assert sorted(log) == ["a", "b"]
    assert stored(storage)["data"] == {"seen": log}  # the second read what the first saved
    assert table(bot) == {}


def test_two_authors_run_concurrently(flavor: Flavor) -> None:
    meeting = Meeting(2)
    script = Script(batch(by(1, TARAS, "a"), by(2, OLENA, "b")))
    texts: list[str] = []

    def setup(bot: Any) -> None:
        def sync_handler(message: Any, ctx: Context[Any]) -> None:
            ctx.state = "met"
            meeting.meet()
            texts.append(message.text)

        async def async_handler(message: Any, ctx: Context[Any]) -> None:
            ctx.state = "met"
            await meeting.async_meet()
            texts.append(message.text)

        on_message(bot, sync_handler, async_handler)

    bot = poll_with(flavor, MemoryStorage(), script, setup, workers=2)
    assert sorted(texts) == ["a", "b"]
    assert table(bot) == {}


def test_fifty_increments_of_one_author_with_four_workers(flavor: Flavor) -> None:
    """Each handler reads the counter, lets the others run, then writes it back.

    On ``Bot`` a handler that read waits until another update is inside the lock's ``acquire`` (it holds the key, so
    that one is blocked) or, without a lock, until another handler has read too; the last reader does not wait. So
    without the lock two handlers deterministically read the same count."""
    storage = MemoryStorage()
    script = Script(batch(*(by(update_id, TARAS) for update_id in range(1, 51))))
    reads: list[int] = []

    def setup(bot: Any) -> None:
        locks = spy(bot)

        def sync_handler(message: Any, ctx: Context[Any]) -> None:
            count = ctx.data.get("count", 0)
            assert isinstance(locks, SyncSpy)
            with locks.changed:
                reads.append(count)
                mine = len(reads)
                locks.changed.notify_all()
                assert locks.changed.wait_for(
                    lambda: len(reads) == 50 or len(reads) > mine or locks.waiting > 0, WAIT
                ), "timed out"
            ctx.data["count"] = count + 1

        async def async_handler(message: Any, ctx: Context[Any]) -> None:
            count = ctx.data.get("count", 0)
            await asyncio.sleep(0)  # another task may run here
            ctx.data["count"] = count + 1

        on_message(bot, sync_handler, async_handler)

    bot = poll_with(flavor, storage, script, setup, workers=4)
    assert stored(storage)["data"] == {"count": 50}
    assert table(bot) == {}


def test_the_state_filter_holds_the_lock(flavor: Flavor) -> None:
    """A handler chosen by ``state=`` and taking no ``ctx`` still runs under the lock its filter took."""
    bot = flavor.make()
    locks = spy(bot)
    seen: list[Any] = []

    def sync_handler(message: Any) -> None:
        seen.append(dict(table(bot)))

    async def async_handler(message: Any) -> None:
        seen.append(dict(table(bot)))

    on_message(bot, sync_handler, async_handler, state="")
    try:
        process(bot, by(1, TARAS))
    finally:
        flavor.close(bot)
    assert locks.acquired == [KEY]
    assert list(seen[0]) == [KEY]
    assert table(bot) == {}


# --- who takes the lock ---------------------------------------------------------------------------------------------


def test_a_handler_without_ctx_takes_no_lock(flavor: Flavor) -> None:
    bot = flavor.make()
    locks = spy(bot)

    on_message(bot, lambda message: None, _async_noop)
    try:
        process(bot, by(1, TARAS))
    finally:
        flavor.close(bot)
    assert locks.acquired == []


async def _async_noop(message: Any) -> None:
    return None


def test_a_ctx_not_used_for_state_takes_no_lock_on_bot() -> None:
    """On ``Bot`` the lock comes with the first state read; ``ctx.user`` reads nothing."""
    bot = Bot(TOKEN)
    locks = spy(bot)
    users: list[int] = []

    @bot.on_message()
    def handler(message: Any, ctx: Context[Any]) -> None:
        users.append(ctx.user.id)

    try:
        bot.process_update(by(1, TARAS))
    finally:
        bot.close_client()
    assert users == [TARAS]
    assert locks.acquired == []


def test_a_ctx_handed_over_takes_the_lock_on_async_bot() -> None:
    """On ``AsyncBot`` a property cannot wait, so the lock is taken when ``ctx`` is handed over (DEC-078)."""
    bot = AsyncBot(TOKEN)
    locks = spy(bot)

    @bot.on_message()
    async def handler(message: Any, ctx: Context[Any]) -> None:
        assert ctx.user is not None

    try:
        asyncio.run(bot.process_update(by(1, TARAS)))
    finally:
        asyncio.run(bot.close_client())
    assert locks.acquired == [KEY]
    assert table(bot) == {}


def test_an_update_without_a_key_takes_no_lock(flavor: Flavor) -> None:
    bot = flavor.make()
    locks = spy(bot)
    seen: list[str] = []

    def sync_handler(post: Any, ctx: Context[Any]) -> None:
        seen.append(post.text)

    async def async_handler(post: Any, ctx: Context[Any]) -> None:
        seen.append(post.text)

    bot.on_channel_post()(async_handler if isinstance(bot, AsyncBot) else sync_handler)
    sent = {key: value for key, value in message(1)["message"].items() if key != "from"}
    post = {"update_id": 1, "channel_post": {**sent, "chat": {"id": -1001, "type": "channel", "title": "News"}}}
    try:
        process(bot, post)
    finally:
        flavor.close(bot)
    assert seen == ["hi"]
    assert locks.acquired == []


def test_the_lock_is_released_after_a_raising_handler_and_the_error_handler(flavor: Flavor) -> None:
    bot = flavor.make()
    spy(bot)
    held_in_error_handler: list[list[str]] = []
    states: list[str | None] = []

    def sync_handler(message: Any, ctx: Context[Any]) -> None:
        states.append(ctx.state)
        if message.text == "boom":
            ctx.state = "lost"
            raise ValueError("boom")

    async def async_handler(message: Any, ctx: Context[Any]) -> None:
        sync_handler(message, ctx)

    def sync_error(error: Exception, update: Any, ctx: Context[Any]) -> None:
        held_in_error_handler.append(list(table(bot)))

    async def async_error(error: Exception, update: Any, ctx: Context[Any]) -> None:
        sync_error(error, update, ctx)

    on_message(bot, sync_handler, async_handler)
    bot.on_error(async_error if isinstance(bot, AsyncBot) else sync_error)
    try:
        process(bot, by(1, TARAS, "boom"))
        assert table(bot) == {}
        process(bot, by(2, TARAS, "again"))  # would wait forever if the lock had been kept
    finally:
        flavor.close(bot)
    assert held_in_error_handler == [[KEY]]
    assert states == [None, None]
    assert table(bot) == {}


# --- bot.state(...) never takes the lock ----------------------------------------------------------------------------


def test_a_handler_calling_bot_state_for_its_own_key_does_not_deadlock(flavor: Flavor) -> None:
    bot = flavor.make()
    locks = spy(bot)
    seen: list[Any] = []

    def sync_handler(message: Any, ctx: Context[Any]) -> None:
        ctx.state = "session"
        bot.state(message).update_data(direct=True)  # type: ignore[union-attr]
        seen.append(bot.state(message).get_data())  # type: ignore[union-attr]

    async def async_handler(message: Any, ctx: Context[Any]) -> None:
        ctx.state = "session"
        await bot.state(message).update_data(direct=True)  # type: ignore[misc]
        seen.append(await bot.state(message).get_data())  # type: ignore[misc]

    on_message(bot, sync_handler, async_handler)
    try:
        finish(in_thread(lambda: process(bot, by(1, TARAS))))
    finally:
        flavor.close(bot)
    assert seen == [{"direct": True}]
    assert locks.acquired == [KEY]
    assert table(bot) == {}


@pytest.mark.parametrize(("changes", "expected"), [(True, "inside"), (False, "outside")])
def test_a_bot_state_write_while_a_session_holds_the_key(flavor: Flavor, changes: bool, expected: str) -> None:
    """``bot.state(...).set()`` from another thread goes straight to the storage while the handler holds the session:
    the session's save overwrites it when the handler changed something, and leaves it when it changed nothing."""
    storage = MemoryStorage()
    bot = flavor.make(storage=storage)
    holding = threading.Event()
    written = threading.Event()

    def sync_handler(message: Any, ctx: Context[Any]) -> None:
        assert ctx.state is None
        holding.set()
        wait(written)
        if changes:
            ctx.state = "inside"

    async def async_handler(message: Any, ctx: Context[Any]) -> None:
        assert ctx.state is None
        holding.set()
        await wait_async(written)
        if changes:
            ctx.state = "inside"

    on_message(bot, sync_handler, async_handler)
    try:
        handling = in_thread(lambda: process(bot, by(1, TARAS)))
        wait(holding)
        handle = bot.state(user_id=TARAS)
        if isinstance(bot, AsyncBot):
            asyncio.run(handle.set("outside"))  # type: ignore[arg-type]
        else:
            handle.set("outside")
        written.set()
        finish(handling)
    finally:
        flavor.close(bot)
    assert stored(storage)["state"] == expected
    assert table(bot) == {}


@pytest.mark.parametrize("read_during", [False, True], ids=["never-read", "read"])
def test_a_ctx_kept_past_its_update_has_no_state(flavor: Flavor, read_during: bool) -> None:
    """A ``ctx`` kept after its update was handled (a timer, another thread) raises instead of taking the key's lock,
    which nothing would release; the next update of the same key is not held up."""
    bot = flavor.make()
    kept: list[Context[Any]] = []
    seen: list[str | None] = []

    def sync_handler(message: Any, ctx: Context[Any]) -> None:
        if not kept:
            kept.append(ctx)
            if read_during:
                seen.append(ctx.state)
        else:
            seen.append(ctx.state)

    async def async_handler(message: Any, ctx: Context[Any]) -> None:
        sync_handler(message, ctx)

    on_message(bot, sync_handler, async_handler)
    try:
        process(bot, by(1, TARAS))
        reads: list[BaseException] = []

        def read_later() -> None:
            for use in (lambda: kept[0].state, lambda: kept[0].data, lambda: setattr(kept[0], "state", "x")):
                with pytest.raises(RuntimeError, match="after the update was handled") as raised:
                    use()
                reads.append(raised.value)

        finish(in_thread(read_later))
        assert len(reads) == 3
        assert table(bot) == {}
        finish(in_thread(lambda: process(bot, by(2, TARAS))))
    finally:
        flavor.close(bot)
    assert seen == ([None, None] if read_during else [None])
    assert table(bot) == {}
