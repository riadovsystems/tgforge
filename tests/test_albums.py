"""Album collection on ``on_message`` (DEC-089, DEC-109) on both bots.

Nothing really waits: the album clock (``tgforge._core.albums.album_clock``) is a fake the tests move. ``advance`` moves
it and wakes the bot's timer (the thread of ``Bot``, the task of ``AsyncBot``), then waits until the timer has handed
over every album that became due and those albums, dispatched outside any worker here (``process_update``), are done.
A scenario runs ``process_update`` calls and clock moves in one thread (``Bot``) or one event loop (``AsyncBot``) and
keeps what the handlers saw after each step. Polling tests reuse the fake Bot API of ``test_polling.py``.
"""

from __future__ import annotations

import asyncio
import copy
import json
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor, record_errors
from test_polling import Script, batch, poll
from test_run_webhook import FakeApi, call_http, secret_header
from test_workers import Logged

import tgforge._core.albums
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context

UPDATES = Path(__file__).parent / "fixtures" / "updates"
PHOTO: dict[str, Any] = json.loads((UPDATES / "message_photo.json").read_bytes())["message"]
CALLBACK: dict[str, Any] = json.loads((UPDATES / "callback_query.json").read_bytes())
ADMINISTRATOR = (Path(__file__).parent / "fixtures" / "responses" / "get_chat_member_administrator.json").read_bytes()
VIDEO = {"file_id": "BAACAgIAAx", "file_unique_id": "AgADvideo", "width": 640, "height": 360, "duration": 3}
WAIT = 5.0  # seconds before a wait gives up: a failure instead of a hang, never reached when passing

Seen = tuple[str, int, list[int]]
"""What a handler saw: its label, the payload's ``message_id`` and the ``message_id`` of each ``ctx.album`` part."""


class Clock:
    """The fake album clock: ``now`` seconds, moved by the tests only."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    fake = Clock()
    monkeypatch.setattr(tgforge._core.albums, "album_clock", fake)
    return fake


def part(
    update_id: int,
    message_id: int,
    group: str | None = "album-1",
    *,
    video: bool = False,
    chat_id: int | None = None,
    kind: str = "message",
) -> dict[str, Any]:
    """An update carrying one photo (or video) message of the album ``group`` (no ``media_group_id`` for ``None``)."""
    message = copy.deepcopy(PHOTO)
    message["message_id"] = message_id
    if group is not None:
        message["media_group_id"] = group
    if video:
        del message["photo"]
        message["video"] = VIDEO
    if chat_id is not None:
        message["chat"]["id"] = chat_id
    if kind == "channel_post":
        del message["from"]
        message["chat"] = {"id": -1001234567890, "type": "channel", "title": "News"}
    if kind.startswith("edited_"):
        message["edit_date"] = message["date"] + 5
    return {"update_id": update_id, kind: message}


def recorder(flavor: Flavor, seen: list[Seen], label: str) -> Any:
    """A handler of the bot's kind declaring ``ctx`` that records ``(label, message_id, ctx.album ids)``."""

    def record(message: Any, ctx: Context[Any]) -> None:
        album = ctx.album
        assert album is not None
        assert album[0] is message
        seen.append((label, message.message_id, [m.message_id for m in album]))

    if flavor.is_async:

        async def async_record(message: Any, ctx: Context[Any]) -> None:
            record(message, ctx)

        return async_record
    return record


def raiser(flavor: Flavor, error: Exception) -> Any:
    def fail(message: Any) -> None:
        raise error

    if flavor.is_async:

        async def async_fail(message: Any) -> None:
            fail(message)

        return async_fail
    return fail


def held_parts(bot: Bot | AsyncBot) -> int:
    """How many parts the bot holds; read with the albums' condition held on ``Bot``."""
    return sum(len(album.parts) for album in bot._albums.pending.values())


def due(bot: Bot | AsyncBot, clock: Clock) -> bool:
    return any(album.deadline <= clock.now for album in bot._albums.pending.values())


def advance(bot: Bot, clock: Clock, seconds: float) -> None:
    """Move the clock and let ``Bot``'s timer hand over what became due; wait for the albums' threads."""
    albums = bot._albums
    with albums.condition:
        clock.now += seconds
        albums.condition.notify_all()
        assert albums.condition.wait_for(lambda: not due(bot, clock) and not albums.delivering, WAIT)
    for thread in threading.enumerate():
        if thread.name == "tgforge-album":
            thread.join(WAIT)
            assert not thread.is_alive()


async def async_advance(bot: AsyncBot, clock: Clock, seconds: float) -> None:
    """Move the clock and let ``AsyncBot``'s timer task hand over what became due; wait for the albums' tasks."""
    clock.now += seconds
    bot._album_wake.set()
    async with asyncio.timeout(WAIT):
        while due(bot, clock) or bot._album_delivery is not None:
            await asyncio.sleep(0)
        while bot._album_tasks:
            await asyncio.gather(*bot._album_tasks)


Step = tuple[str, Any]


def send(update: dict[str, Any]) -> Step:
    return ("send", update)


def wait(seconds: float) -> Step:
    return ("advance", seconds)


def tick(seconds: float) -> Step:
    """Hold the timer (as a graceful shutdown does), then move the clock: albums become overdue, and only the next
    ``process_update`` can dispatch them, whatever the scheduler does with the timer meanwhile. The next ``wait`` (or
    the end of the scenario) releases the timer."""
    return ("tick", seconds)


def hold_and_move(bot: Bot | AsyncBot, clock: Clock, seconds: float) -> None:
    with bot._albums.condition:
        bot._albums.held = True
        clock.now += seconds


def scenario(bot: Bot | AsyncBot, clock: Clock, seen: list[Any], *steps: Step) -> list[list[Any]]:
    """Run ``steps`` (``process_update`` calls and clock moves) on ``bot``, then close it; ``seen`` after each step.

    No album may be left held at the end: a leftover would be dispatched by a timer after the test."""

    if isinstance(bot, AsyncBot):

        async def main() -> list[list[Any]]:
            snapshots = []
            for action, argument in steps:
                if action == "send":
                    await bot.process_update(argument)
                elif action == "tick":
                    hold_and_move(bot, clock, argument)
                else:
                    bot._release_albums()
                    await async_advance(bot, clock, argument)
                snapshots.append(list(seen))
            return snapshots

        try:
            return asyncio.run(main())
        finally:
            assert not bot._albums.pending
            asyncio.run(bot.close_client())
    try:
        snapshots = []
        for action, argument in steps:
            if action == "send":
                bot.process_update(argument)
            elif action == "tick":
                hold_and_move(bot, clock, argument)
            else:
                bot._release_albums()
                advance(bot, clock, argument)
            snapshots.append(list(seen))
        return snapshots
    finally:
        bot._release_albums()  # a timer held by a tick ends (nothing is held any more)
        assert not bot._albums.pending
        bot.close_client()


def make(flavor: Flavor, **options: Any) -> Bot | AsyncBot:
    return flavor.make(auto_answer_callbacks=False, **options)


# --- the option ----------------------------------------------------------------------------------------------------


def test_collect_albums_is_on_by_default_and_takes_a_bool(flavor: Flavor) -> None:
    bot = make(flavor)
    try:
        assert bot._collect_albums is True
    finally:
        flavor.close(bot)
    with pytest.raises(TypeError, match="collect_albums= must be a bool, not int"):
        flavor.make(collect_albums=1)


def test_collected_kinds_are_the_message_kinds_that_are_not_edits() -> None:
    assert tgforge._core.albums.ALBUM_KINDS == {"message", "channel_post", "business_message", "guest_message"}


# --- process_update: when an album is dispatched -------------------------------------------------------------------


def test_parts_are_held_until_a_second_after_the_last_then_dispatched_once_sorted(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    snapshots = scenario(
        bot,
        clock,
        seen,
        send(part(3, 13)),
        send(part(1, 11)),
        wait(0.6),
        send(part(2, 12)),  # the second starts again here
        wait(0.9),
        wait(0.1),
    )
    assert snapshots[:5] == [[]] * 5
    assert snapshots[5] == [("album", 11, [11, 12, 13])]


def test_the_album_is_dispatched_as_its_first_parts_update(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    updates: list[int] = []

    def middleware(update: Any, call_next: Callable[[], Any]) -> Any:
        updates.append(update.update_id)
        return call_next()

    if flavor.is_async:

        async def async_middleware(update: Any, call_next: Callable[[], Any]) -> None:
            updates.append(update.update_id)
            await call_next()

        bot.middleware(async_middleware)
    else:
        bot.middleware(middleware)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    scenario(bot, clock, seen, send(part(8, 22)), send(part(9, 21)), wait(1.0))
    assert updates == [9]  # the middleware sees the album once, as the update of message 21
    assert seen == [("album", 21, [21, 22])]


def test_the_tenth_part_dispatches_the_album_at_once(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    snapshots = scenario(bot, clock, seen, *(send(part(100 + n, 50 - n)) for n in range(10)))
    assert snapshots[8] == []
    assert snapshots[9] == [("album", 41, list(range(41, 51)))]


def test_two_albums_of_one_chat_interleaved(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    scenario(
        bot,
        clock,
        seen,
        send(part(1, 1, "a")),
        send(part(2, 2, "b")),
        send(part(3, 3, "a")),
        send(part(4, 4, "b")),
        send(part(5, 5, "a", chat_id=-100777)),  # the same group id in another chat is another album
        wait(1.0),
    )
    assert seen == [("album", 1, [1, 3]), ("album", 2, [2, 4]), ("album", 5, [5])]


def test_a_part_after_its_albums_second_starts_a_new_album(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    # The timer is held while the clock moves: the second part finds the first one's album overdue.
    scenario(bot, clock, seen, send(part(1, 1)), tick(1.5), send(part(2, 2)), wait(1.0))
    assert seen == [("album", 1, [1]), ("album", 2, [2])]


def test_a_part_sent_twice_is_kept_once(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    scenario(bot, clock, seen, send(part(1, 1)), send(part(2, 2)), send(part(2, 2)), wait(1.0))
    assert seen == [("album", 1, [1, 2])]


def test_a_part_sent_again_after_its_album_was_dispatched_is_skipped(flavor: Flavor, clock: Clock) -> None:
    """Telegram sends a part again (its 200 was lost) after the album's second: not a second album (DEC-168)."""
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "album"))
    snapshots = scenario(
        bot, clock, seen, send(part(1, 1)), send(part(2, 2)), wait(1.0), send(part(2, 2)), wait(1.0), wait(1.0)
    )
    assert snapshots[2] == snapshots[-1] == [("album", 1, [1, 2])]


# --- process_update: what is collected -----------------------------------------------------------------------------


def test_a_single_photo_is_dispatched_at_once_with_itself_as_album(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "single"))
    snapshots = scenario(bot, clock, seen, send(part(1, 7, None)))
    assert snapshots == [[("single", 7, [7])]]


def test_channel_posts_are_collected_and_edited_messages_are_not(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_channel_post()(recorder(flavor, seen, "post"))
    bot.on_edited_message()(recorder(flavor, seen, "edit"))
    snapshots = scenario(
        bot,
        clock,
        seen,
        send(part(1, 1, kind="channel_post")),
        send(part(2, 2, kind="channel_post")),
        send(part(3, 3, kind="edited_message")),
        send(part(4, 4, kind="edited_message")),
        wait(1.0),
    )
    assert snapshots[3] == [("edit", 3, [3]), ("edit", 4, [4])]
    assert seen[2:] == [("post", 1, [1, 2])]


def test_switched_off_every_part_is_dispatched_on_its_own(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor, collect_albums=False)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "part"))
    snapshots = scenario(bot, clock, seen, send(part(1, 2)), send(part(2, 1)))
    assert snapshots == [[("part", 2, [2])], [("part", 2, [2]), ("part", 1, [1])]]


def test_ctx_album_is_none_for_a_callback_query(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    albums: list[Any] = []
    if flavor.is_async:

        async def async_query(query: Any, ctx: Context[Any]) -> None:
            albums.append(ctx.album)

        bot.on_callback_query()(async_query)
    else:

        def query(query: Any, ctx: Context[Any]) -> None:
            albums.append(ctx.album)

        bot.on_callback_query()(query)
    scenario(bot, clock, [], send(CALLBACK))
    assert albums == [None]


# --- process_update: filters and errors ----------------------------------------------------------------------------


def test_a_handler_matches_only_when_every_part_passes(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message(content="photo")(recorder(flavor, seen, "photos"))
    bot.on_message()(recorder(flavor, seen, "any"))
    scenario(
        bot,
        clock,
        seen,
        send(part(1, 1, "mixed")),
        send(part(2, 2, "mixed", video=True)),
        send(part(3, 3, "photos")),
        send(part(4, 4, "photos")),
        wait(1.0),
    )
    assert seen == [("any", 1, [1, 2]), ("photos", 3, [3, 4])]


def test_func_sees_every_part(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    checked: list[int] = []

    def has_photo(message: Any) -> bool:
        checked.append(message.message_id)
        return message.photo is not None

    seen: list[Seen] = []
    bot.on_message(func=has_photo)(recorder(flavor, seen, "func"))
    bot.on_message()(recorder(flavor, seen, "any"))
    scenario(bot, clock, seen, send(part(1, 1)), send(part(2, 2, video=True)), send(part(3, 3)), wait(1.0))
    assert checked == [1, 2]  # stops at the first part that fails
    assert seen == [("any", 1, [1, 2, 3])]


def test_a_raising_handler_reaches_on_error_with_the_first_parts_update(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    reported = record_errors(bot)
    error = ValueError("boom")
    bot.on_message()(raiser(flavor, error))
    scenario(bot, clock, [], send(part(5, 2)), send(part(4, 1)), wait(1.0))
    assert len(reported) == 1
    assert reported[0][0] is error
    assert reported[0][1].update_id == 4


# --- polling -------------------------------------------------------------------------------------------------------


def stopper(update_id: int) -> dict[str, Any]:
    """A text message ``stop``: the handler of ``logging_handler`` calls ``stop_polling()`` for it."""
    message = {key: value for key, value in PHOTO.items() if key not in ("photo", "caption")}
    return {"update_id": update_id, "message": {**message, "message_id": 999, "text": "stop"}}


def logging_handler(flavor: Flavor, log: list[str]) -> Callable[[Any], None]:
    """A ``setup`` for ``poll``: an ``on_message`` handler writing ``album <ids>`` into ``log``, or ``stop`` (then
    stopping polling) for the ``stopper`` message."""

    def setup(bot: Any) -> None:
        def note(message: Any, ctx: Context[Any]) -> None:
            if message.text == "stop":
                log.append("stop")
                bot.stop_polling()
            else:
                log.append("album " + ",".join(str(m.message_id) for m in ctx.album or []))

        if flavor.is_async:

            async def async_note(message: Any, ctx: Context[Any]) -> None:
                note(message, ctx)

            bot.on_message()(async_note)
        else:
            bot.on_message()(note)

    return setup


def noted(log: list[str], note: str, step: Callable[[httpx.Request], httpx.Response]) -> Any:
    """A script step that writes ``note`` into ``log`` when its ``getUpdates`` comes."""

    def run(request: httpx.Request) -> httpx.Response:
        log.append(note)
        return step(request)

    return run


def after(flavor: Flavor, event: threading.Event) -> Any:
    """A middleware setting ``event`` once the update's chain is done."""

    def middleware(update: Any, call_next: Callable[[], Any]) -> None:
        call_next()
        event.set()

    if flavor.is_async:

        async def async_middleware(update: Any, call_next: Callable[[], Any]) -> None:
            await call_next()
            event.set()

        return async_middleware
    return middleware


def test_polling_an_album_in_one_batch_is_flushed_at_shutdown_before_the_confirmation(
    flavor: Flavor, clock: Clock
) -> None:
    log: list[str] = []
    script = Logged(log, batch(part(12, 3), part(10, 1), part(11, 2), stopper(13)))
    poll(flavor, script, logging_handler(flavor, log))
    assert log == ["stop", "album 1,2,3", "confirm 14"]


def test_polling_an_album_split_across_two_batches(flavor: Flavor, clock: Clock) -> None:
    log: list[str] = []

    def later(request: httpx.Request) -> httpx.Response:
        clock.now += 0.5  # half a second between the batches: the same album
        return batch(part(12, 3), stopper(13))(request)

    script = Logged(log, batch(part(10, 1), part(11, 2)), later)
    poll(flavor, script, logging_handler(flavor, log))
    assert log == ["stop", "album 1,2,3", "confirm 14"]


def test_polling_shutdown_waits_for_parts_still_being_added(flavor: Flavor, clock: Clock) -> None:
    """Parts are added by the workers: the albums are drained only once no worker runs, so none is left behind."""
    log: list[str] = []
    script = Logged(log, batch(stopper(10), part(11, 1), part(12, 2)))
    poll(flavor, script, logging_handler(flavor, log), workers=3)
    # The handler's stop may come after the next getUpdates already confirmed the batch: no confirmation then.
    assert log[:2] == ["stop", "album 1,2"]


def test_polling_ten_parts_are_handled_before_the_next_get_updates(flavor: Flavor, clock: Clock) -> None:
    log: list[str] = []
    parts = [part(100 + n, 10 - n) for n in range(10)]
    script = Logged(log, batch(*parts), noted(log, "fetch", batch()))
    poll(flavor, script, logging_handler(flavor, log))  # one worker: the album is done before the next request
    assert log == ["album 1,2,3,4,5,6,7,8,9,10", "fetch"]


def test_polling_the_timer_hands_the_album_to_the_workers(flavor: Flavor, clock: Clock) -> None:
    log: list[str] = []
    handled = threading.Event()
    bots: list[Any] = []

    def setup(bot: Any) -> None:
        bots.append(bot)
        logging_handler(flavor, log)(bot)
        bot.middleware(after(flavor, handled))

    if flavor.is_async:

        async def flush(request: httpx.Request) -> httpx.Response:
            async with asyncio.timeout(WAIT):
                while held_parts(bots[0]) < 2:  # both parts held before the clock moves
                    await asyncio.sleep(0)
            await async_advance(bots[0], clock, 1.0)
            assert await asyncio.to_thread(handled.wait, WAIT)
            log.append("flushed")
            return batch()(request)

        step: Any = flush
    else:

        def sync_flush(request: httpx.Request) -> httpx.Response:
            albums = bots[0]._albums
            with albums.condition:  # both parts held before the clock moves
                assert albums.condition.wait_for(lambda: held_parts(bots[0]) == 2, WAIT)
            advance(bots[0], clock, 1.0)
            assert handled.wait(WAIT)
            log.append("flushed")
            return batch()(request)

        step = sync_flush
    script = Logged(log, batch(part(10, 1), part(11, 2)), step)
    poll(flavor, script, setup)
    assert log == ["album 1,2", "flushed"]


def test_polling_switched_off_dispatches_parts_one_by_one(flavor: Flavor, clock: Clock) -> None:
    log: list[str] = []
    script = Logged(log, batch(part(10, 1), part(11, 2)))

    def setup(bot: Any) -> None:
        bot._collect_albums = False  # poll() makes the bot; the option itself is tested with process_update
        logging_handler(flavor, log)(bot)

    poll(flavor, script, setup)
    assert log == ["album 1", "album 2"]


def test_polling_a_second_cancellation_during_the_drain_cancels_and_logs(
    clock: Clock, caplog: pytest.LogCaptureFixture
) -> None:
    """``AsyncBot``: cancelled again while the held albums are handed out, the handler in flight is cancelled and the
    album that never got a worker is logged as dropped (DEC-047, DEC-109)."""
    outcomes: list[str] = []
    script = Script(batch(part(10, 1, "a"), part(11, 2, "b"), stopper(12)))
    bot = AsyncBot(TOKEN, transport=httpx.MockTransport(script), connect_retries=0)
    script.bot = bot

    async def main() -> None:
        started = asyncio.Event()

        async def handler(message: Any) -> None:
            if message.text == "stop":
                bot.stop_polling()
                return
            outcomes.append(f"started {message.message_id}")
            started.set()
            try:
                await asyncio.Event().wait()  # never set: runs until cancelled
            except asyncio.CancelledError:
                outcomes.append("cancelled")
                raise

        bot.on_message()(handler)
        task = asyncio.ensure_future(bot.run_polling(workers=1))
        async with asyncio.timeout(WAIT):
            await started.wait()
        task.cancel()  # the second stop: stop_polling() was the first
        with pytest.raises(asyncio.CancelledError):
            await task
        assert outcomes == ["started 1", "cancelled"]  # cancelled before run_polling raised

    try:
        asyncio.run(main())
    finally:
        asyncio.run(bot.close_client())
    assert not bot._albums.pending
    assert "shutdown interrupted: 1 album(s) held were not dispatched (update 11)" in caplog.text


# --- run_webhook ---------------------------------------------------------------------------------------------------


def test_webhook_shutdown_dispatches_the_albums_held(flavor: Flavor, clock: Clock) -> None:
    """The parts were answered 200 and held; ``stop_webhook()`` dispatches their album before ``run_webhook``
    returns."""
    bot_ref: list[Any] = []
    seen: list[Seen] = []

    def client(address: tuple[str, int], secret: str) -> None:
        for update in (part(1, 2), part(2, 1)):
            assert call_http(address, "POST", "/hook", json.dumps(update).encode(), **secret_header(secret)) == 200
        bot_ref[0].stop_webhook()

    api = FakeApi(client, bot_ref)

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        bot.on_message()(recorder(flavor, seen, "album"))
        return bot.run_webhook("https://example.com/hook", port=0)

    flavor.run(api, serve, auto_answer_callbacks=False)
    assert api.failure == []
    assert seen == [("album", 1, [1, 2])]
    assert not bot_ref[0]._albums.pending


# --- admin_only= ---------------------------------------------------------------------------------------------------


def test_admin_only_asks_once_per_album(flavor: Flavor, clock: Clock) -> None:
    requests: list[str] = []

    def api(request: httpx.Request) -> httpx.Response:
        requests.append(request.url.path.rsplit("/", 1)[-1])
        return httpx.Response(200, content=ADMINISTRATOR)

    bot = make(flavor, transport=httpx.MockTransport(api))
    seen: list[Seen] = []
    bot.on_message(admin_only=True, content="video")(recorder(flavor, seen, "videos"))  # fails on content=
    bot.on_message(admin_only=True)(recorder(flavor, seen, "admin"))
    scenario(bot, clock, seen, send(part(1, 1)), send(part(2, 2)), send(part(3, 3)), wait(1.0))
    assert seen == [("admin", 1, [1, 2, 3])]
    assert requests == ["getChatMember"]


# --- overdue albums without a timer ---------------------------------------------------------------------------------


def test_an_overdue_album_goes_out_with_the_next_update(flavor: Flavor, clock: Clock) -> None:
    bot = make(flavor)
    seen: list[Seen] = []
    bot.on_message()(recorder(flavor, seen, "message"))
    snapshots = scenario(bot, clock, seen, send(part(1, 1)), send(part(2, 2)), tick(1.5), send(stopper(3)))
    assert snapshots[-1] == [("message", 1, [1, 2]), ("message", 999, [999])]


def test_async_an_event_loop_per_request_does_not_strand_albums(clock: Clock) -> None:
    """``asyncio.run(bot.process_update(...))`` per request: the timer task dies with each loop, and the next call
    dispatches the overdue album instead (DEC-109)."""
    bot = AsyncBot(TOKEN, auto_answer_callbacks=False)
    seen: list[Seen] = []
    bot.on_message()(recorder(Flavor(AsyncBot), seen, "message"))
    asyncio.run(bot.process_update(part(1, 1)))
    asyncio.run(bot.process_update(part(2, 2)))
    clock.now += 1.5
    assert seen == []
    asyncio.run(bot.process_update(stopper(3)))
    assert seen == [("message", 1, [1, 2]), ("message", 999, [999])]
    assert not bot._albums.pending
    asyncio.run(bot.close_client())


def test_polling_a_second_cancellation_while_the_timer_waits_for_a_worker(
    clock: Clock, caplog: pytest.LogCaptureFixture
) -> None:
    """``AsyncBot``, ``workers=1``: a handler blocks the only worker, the timer has taken two due albums and waits in
    ``submit``. The first cancellation waits for that hand-over; the second cancels the handler and the timer, so no
    album handler starts afterwards, and both albums are logged as dropped (DEC-047, DEC-109)."""
    outcomes: list[str] = []
    block = {**stopper(12)}
    block["message"] = {**block["message"], "text": "block"}
    script = Script(batch(part(10, 1, "a"), part(11, 2, "b"), block))
    bot = AsyncBot(TOKEN, transport=httpx.MockTransport(script), connect_retries=0)
    script.bot = bot

    async def main() -> None:
        blocking = asyncio.Event()

        async def handler(message: Any) -> None:
            if message.text != "block":
                outcomes.append(f"album {message.message_id}")
                return
            blocking.set()
            try:
                await asyncio.Event().wait()  # never set: holds the only worker until cancelled
            except asyncio.CancelledError:
                outcomes.append("cancelled")
                raise

        bot.on_message()(handler)
        task = asyncio.ensure_future(bot.run_polling(workers=1))
        async with asyncio.timeout(WAIT):
            await blocking.wait()
            clock.now += 1.0
            bot._album_wake.set()
            while bot._album_delivery is None:  # the timer took both albums and waits for the worker
                await asyncio.sleep(0)
            task.cancel()  # first: the shutdown waits for the timer's hand-over
            while not bot._albums.held:
                await asyncio.sleep(0)
            await asyncio.sleep(0)
        assert not task.done()
        task.cancel()  # second
        with pytest.raises(asyncio.CancelledError):
            await task
        assert outcomes == ["cancelled"]
        assert bot._album_task is not None
        assert bot._album_task.done()
        for _ in range(10):  # nothing left to start a handler later
            await asyncio.sleep(0)
        assert outcomes == ["cancelled"]
        assert not bot._album_tasks

    try:
        asyncio.run(main())
    finally:
        asyncio.run(bot.close_client())
    assert not bot._albums.pending
    assert "shutdown interrupted: 2 album(s) held were not dispatched (update 10, update 11)" in caplog.text
