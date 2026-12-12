"""The handler registry and dispatch behind the generated ``on_<kind>`` decorators (DEC-041, DEC-052).

The decorators of ``tgforge._generated.handlers`` pass their kind and filters to ``_register``, which checks the filters
at once and returns the decorator that checks the handler and appends it to the handlers of its kind. ``_dispatch``
(awaited on ``AsyncBot``) runs the first handler of the update's kind whose filters all pass, with the payload, in
registration order. An update without a kind this version knows, or without a matching handler, is skipped with a
``DEBUG`` record on the ``tgforge.dispatcher`` logger.

The logic below that does no I/O (the registry and its checks, context building, album grouping, the update-id window,
the polling offset and backoff, the logging) is in :mod:`tgforge._core`, shared by both flavours (DEC-162); this module
keeps what waits or runs handlers.

Filters are built by ``tgforge.filters`` (DEC-053): a handler keeps its checks in check order and runs only if all of
them pass. Kinds of callables (DEC-052): ``Bot`` takes plain ``def`` handlers and ``func=`` filters; ``AsyncBot`` takes
``async def`` handlers and ``func=`` filters of either kind (an awaitable result is awaited). The wrong kind raises
``TypeError`` when the decorator runs, naming the callable.

A handler, a middleware or the error handler that declares one more positional parameter than it needs gets ``context``
(DEC-067): the :class:`~tgforge.context.Context` of the update, built the first time one of them asks for it and the
same object for all of them. Its ``user`` and ``chat`` come from the generated ``USER_PATHS`` and ``CHAT_PATHS``
tables. Nobody declares it: nothing is built.

``context.state`` / ``context.data`` (DEC-070, DEC-076) are a session made with the ``Context``: its record is read from
the bot's storage at most once per update (the first time ``context.state`` / ``context.data`` is used; on ``AsyncBot``
over an ``AsyncStorage`` or a blocking sync storage before the ``context`` is first handed to a function, since an
attribute cannot await) and written back once after the
middleware chain and the handler returned, only when it changed; nothing is written when they raise.

``state=`` (DEC-069, DEC-077) reads the same session: a handler's ``state=`` check makes it (without a ``Context``
when nobody declared ``context``) and reads the record there, once per update whatever the number of handlers tried, and
the ``context.state`` of the handler that runs is that record. An update without a state key never matches ``state=``
and reads nothing.

Updates of one state key that use state are not interleaved (DEC-072, DEC-078): the update holds an in-process lock of
its key (``tgforge._async.state``, made on demand and dropped when free) from its session's first read to the end of its
dispatch, write-back and error handler included. On ``Bot`` the first read takes it; on ``AsyncBot`` it is awaited
before a ``context`` or a ``state=`` check gets the session, since a property cannot wait. Updates of other keys, and
those that use no state, are not held up. ``bot.state(...)`` never takes it: its writes go straight to the storage, and
the last write wins.

``commands=`` needs the bot's usernames: ``_bot_usernames`` calls ``get_me()`` once, lazily, the first time a command
that names a bot (``/start@name``) has to be checked, and caches the answer for the life of the bot (DEC-054). A failed
call is not cached; the error propagates from the filter and the next such command tries again.

``admin_only=`` asks ``get_chat_member()`` through ``_is_chat_admin`` at every check that reaches it, with no cache, and
lets its errors propagate (DEC-057).

``throttle=N`` (DEC-093) is asked last, once every other filter of the handler passed: its window is per handler and
per state key (the author in the chat, with the bot id; DEC-068, DEC-082), in process memory. Inside the window the
update is skipped and no other handler is tried; the first such update of each window goes to the one
``@bot.on_throttled`` handler, called like a handler with the payload (and ``context`` when declared), later ones are
dropped silently. An update without a state key is never throttled. An album is one dispatch, so one hit (DEC-089). A
throttled callback query is answered like a matched one (DEC-087). ``run_polling`` / ``run_webhook`` log one
``WARNING`` at start when ``throttle=`` is used and no ``on_throttled`` is registered.

``include(router)`` (DEC-058) appends the handlers of a :class:`tgforge.router.Router` (its included routers'
included) at the point of the call, as if they were registered there, after checking each handler's and ``func=``'s
kind against the bot and building its filters with the bot as their owner. All or nothing: one wrong handler leaves
the bot unchanged. A router (or one of its routers) already in the bot is a ``ValueError``; the router is closed to
new handlers from then on.

``@bot.middleware`` (DEC-043, DEC-059) registers a wrap-around function called with ``(update, call_next)`` for every
update, kind-less and unmatched ones included; the first registered is outermost. ``call_next()`` (awaited on
``AsyncBot``) runs the next middleware or, after the last one, handler matching; it takes no arguments, returns
``None`` and may be called at most once per update (a second call is a ``RuntimeError``). A middleware that does not
call it skips the update. Its kind and arity are checked when it is registered, like a handler's.

``@bot.on_error`` (DEC-044, DEC-060) registers the one error handler, called with ``(error, update)`` for an
``Exception`` escaping the middleware chain: from a middleware, a filter (``commands=``'s ``get_me()``,
``admin_only=``'s ``get_chat_member()``, ``func=``) or a handler. Without one the error is logged with its traceback on
this module's logger, token redacted (DEC-032). Either way ``_dispatch`` returns and the next update is dispatched; an
exception raised by the error handler is logged and contained. ``BaseException`` that is not an ``Exception``
(``KeyboardInterrupt``, ``SystemExit``, ``asyncio.CancelledError``) is never caught.

:class:`UndecodableUpdate` is defined here (re-exported by :mod:`tgforge.errors`): ``getUpdates`` returns the updates
that failed to decode with the batch (DEC-029), and ``_dispatch_updates`` reports them to the error handler after the
batch's updates are dispatched.

``run_polling()`` (awaited on ``AsyncBot``, DEC-046, DEC-062) loops ``getUpdates`` with a long-poll ``timeout``, the
offset after the last update received and ``allowed_updates`` computed from the kinds that have handlers (routers
included) unless given. Network failures, answers that are not a Bot API envelope, ``ServerError`` and
``TooManyRequests`` are retried after a pause (exactly ``retry_after`` when Telegram gives one, otherwise 1 s doubled
per failure in a row, at most 30 s); every other error, ``Unauthorized`` and ``Conflict`` first of all, is raised from
``run_polling``.

Each update of a batch (then each undecodable one's report) is handed to one of ``workers`` workers (DEC-047, DEC-063):
daemon threads of a ``_WorkerPool`` on ``Bot``, tasks bounded by a semaphore (``_AsyncWorkers``) on ``AsyncBot``.
Handing over and fetching both wait for a free worker, so at most ``workers`` updates are handled at a time and nothing
queues up beyond the batch in hand; ``workers=1`` is strictly sequential. ``stop_polling()`` (a plain method on both
bots), ``KeyboardInterrupt`` (on ``AsyncBot``: the polling task cancelled, which is what ``asyncio.run`` does on
Ctrl+C) or a ``BaseException`` from a handler stop taking updates, wait for the handlers in flight and confirm the
offset of the updates handed out with a last ``getUpdates(offset=…, limit=1, timeout=0)``. ``health()`` (a plain
method on both bots, DEC-152) reads a ``PollHealth`` that polling updates after every answered ``getUpdates``.

``process_update(data)`` (awaited on ``AsyncBot``, DEC-048, DEC-064) dispatches one webhook update in the caller's own
thread or task, no workers: the body is decoded like a ``getUpdates`` entry, and one that fails reaches the error
handler as an :class:`UndecodableUpdate`.

``run_webhook(url)`` (awaited on ``AsyncBot``, DEC-048, DEC-065) binds a standard-library HTTP server
(:mod:`tgforge.webhook`), calls ``setWebhook`` with a secret and the computed ``allowed_updates``, and hands each
accepted request body to the workers as ``process_update(body)``, answering 200 once a worker has taken it.
``stop_webhook()`` (a plain method) stops it like ``stop_polling()``; the webhook itself is not deleted.

With ``auto_answer_callbacks=True`` (DEC-087, DEC-103, DEC-166), once a ``callback_query`` update whose handler matched
is done (the chain returned or raised, the write-back and the error handler included), an empty ``answerCallbackQuery``
is sent unless the query was answered successfully during the update (tracked by the bots' ``_call`` from the start of
the dispatch, so an answer by a middleware, a filter, the handler or the error handler counts, however it was called).
No matching handler: nothing is sent. A failed auto-answer is a ``WARNING`` on this module's logger.

With ``collect_albums=True`` (DEC-089, DEC-109) an update whose payload is a ``message``, ``channel_post``,
``business_message`` or ``guest_message`` with a ``media_group_id`` (an album part) is not dispatched when it arrives:
``_collect`` holds it per ``(kind, chat id, media_group_id)`` in the bot's ``Albums``. An album is flushed 1 s after
its last part arrived (by a timer: a daemon thread on ``Bot``, a task on ``AsyncBot``, running while albums are held),
at once when its tenth part arrives, and at the graceful shutdown of ``run_polling`` / ``run_webhook``; its parts are
sorted by ``message_id`` and dispatched once as the first part's update, ``context.album`` holding all of them, a
handler matching only when every part passes its filters. The timer only hands the album over: to the workers of the
running ``run_polling`` / ``run_webhook``, otherwise (``process_update`` in a framework's view) to a thread or task of
its own. An album completed by the part in hand (the tenth part, or a part arriving after its album's second was up) is
dispatched right there, by the worker or the ``process_update`` call that received that part. The clock is
``tgforge._core.albums.album_clock``, looked up at call time so tests can replace it.

``run_in_background(function, *args, **kwargs)`` (a plain method on both bots, DEC-094, DEC-112) runs work outside the
update: on ``Bot`` a plain ``def`` in a daemon thread of its own (not the update workers), returning a
``concurrent.futures.Future``; on ``AsyncBot`` an ``async def`` as a task of the running loop, returning it. No state
lock and no ``context``; an ``Exception`` goes to the error handler with ``update=None`` and stays the future's or
task's exception. The graceful shutdown of ``run_polling`` / ``run_webhook`` and ``close_client()`` wait for what is
pending.
"""

from __future__ import annotations

import asyncio
import concurrent.futures
import contextlib
import contextvars
import functools
import inspect
import queue
import threading
from collections.abc import Awaitable, Callable, Coroutine, Sequence
from concurrent.futures import Future
from typing import TYPE_CHECKING, Any, ClassVar, Final, ParamSpec, TypeVar, cast

from tgforge._async.state import AsyncKeyLocks, AsyncSession
from tgforge._core import albums as albums_core
from tgforge._core import context as context_core
from tgforge._core.albums import AlbumParts, album_update, log_dropped
from tgforge._core.checks import sync_passes, sync_result
from tgforge._core.context import payload_state_key_parts
from tgforge._core.dispatcher import DispatcherCore
from tgforge._core.health import HEALTH_HOST
from tgforge._core.log import log_unmatched, logger, which
from tgforge._core.receiving import POLLING_TIMEOUT, WEBHOOK_HOST, WEBHOOK_PORT, WORKERS, Offset
from tgforge._core.registry import admin_answers, is_admin, usernames_of
from tgforge._core.webhook import MAX_LINE, Endpoint, webhook_options
from tgforge._generated.types import BotFullInfo, Message, Update
from tgforge._generated.updates import update_kind_payload
from tgforge._health_server import AsyncHealthServer, HealthServer
from tgforge._sync.state import SyncKeyLocks, SyncSession
from tgforge._webhook_server import HEAD_TIMEOUT, Connections, WebhookServer, serve_connection
from tgforge.context import Context
from tgforge.filters import Check, qualified_name
from tgforge.state._record import state_key

if TYPE_CHECKING:
    import ssl

    from tgforge._generated.methods import AsyncMethods, Methods

__all__ = ["UndecodableUpdate"]


class UndecodableUpdate(Exception):  # noqa: N818 (the name says what the update is, DEC-044)
    """An update from Telegram that failed to decode, reported to the error handler (DEC-029, DEC-044).

    Usually a Bot API addition newer than this release (a new ``ChatMember.status``, say). The update is not lost:
    :attr:`raw` holds it as plain JSON and the ``msgspec`` error is ``__cause__``. The error handler receives it with
    :attr:`update` as its second argument: the ``Update(update_id=…)`` without a kind that took its place in the batch,
    or ``None`` when even the ``update_id`` could not be read. The message names the update and the decoding error,
    never the payload (user data). Reported, not raised: ``bot.get_updates()`` still returns the batch.
    """

    hint: ClassVar[str] = "This release may be older than the Bot API; upgrading tgforge usually fixes it."
    """What to do about this error; the exception message ends with it."""

    raw: Any
    """The update as plain decoded JSON (normally a ``dict``)."""
    update: Update | None
    """The kind-less ``Update(update_id=…)`` dispatched in its place, or ``None`` without a readable ``update_id``."""
    reason: str
    """Why decoding failed: the ``msgspec`` error message, token redacted."""

    def __init__(self, raw: Any, update: Update | None, reason: str) -> None:
        self.raw = raw
        self.update = update
        self.reason = reason
        super().__init__(f"{which(update)} could not be decoded: {reason}. {self.hint}")

    def __reduce__(self) -> tuple[type[UndecodableUpdate], tuple[Any, Update | None, str]]:
        return type(self), (self.raw, self.update, self.reason)


_TICK: Final = 0.5
"""Seconds between checks for Ctrl+C while ``Bot.run_polling`` waits for its workers or pauses after a failure (a bare
lock wait may not see it on Windows); a wait ends as soon as what it waits for happens, not at the next tick."""


# The pauses of run_polling are looked up at call time: tests replace them so that nothing really waits.


def _polling_wait(stop: threading.Event, delay: float) -> None:
    """The pause before ``Bot.run_polling`` polls again after a failure; ``stop_polling()`` ends it early.

    Waits in steps of :data:`_TICK` (DEC-169): a bare ``Event.wait(delay)`` does not see Ctrl+C on Windows before
    Python 3.14, so a 30 s pause or a ``retry_after`` would hold the ``KeyboardInterrupt`` back until it ends."""
    left = delay
    while left > 0 and not stop.wait(min(left, _TICK)):
        left -= _TICK


async def _async_polling_wait(stop: asyncio.Event, delay: float) -> None:
    """The pause before ``AsyncBot.run_polling`` polls again after a failure; ``stop_polling()`` ends it early."""
    with contextlib.suppress(TimeoutError):
        await asyncio.wait_for(stop.wait(), delay)


_P = ParamSpec("_P")
_T = TypeVar("_T")

_background: Final = threading.local()
"""``future``: the :class:`~concurrent.futures.Future` of the ``Bot.run_in_background`` work running in this thread,
so that waiting for background work from inside it does not wait for itself (DEC-112)."""


class ContextSlot:
    """The ``Context`` of one update, built the first time a middleware, handler or error handler declares it and
    shared by all of them (DEC-067), with the session of its ``context.state`` / ``context.data`` (DEC-076).

    The session is made on its own when a ``state=`` filter needs it before any ``context`` (DEC-077); a ``Context``
    built later gets that same session, so the record is read once per update."""

    __slots__ = (
        "_bot",
        "_context",
        "_session_class",
        "_update",
        "album",
        "answer_matched",
        "answer_query",
        "session",
    )

    def __init__(
        self,
        bot: Any,
        update: Update,
        session_class: type[SyncSession] | type[AsyncSession],
        album: list[Message] | None = None,
    ) -> None:
        self._bot = bot
        self._update = update
        # the parts of a collected album, the first one the update's payload (DEC-089); None for a single update
        self.album = album
        self._session_class = session_class
        self._context: Context[Any] | None = None
        # a SyncSession on Bot, an AsyncSession on AsyncBot: made by get_session(), for a state= check (DEC-077)
        # or with the Context
        self.session: Any = None
        # the id of the callback query tracked from the start of the dispatch, to auto-answer after the update when
        # a handler matched it and nothing answered it meanwhile (DEC-087, DEC-103, DEC-166)
        self.answer_query: str | None = None
        self.answer_matched = False

    def get_session(self) -> Any:
        """The update's session, made on first use (no storage access yet)."""
        if self.session is None:
            found = update_kind_payload(self._update)
            parts = None if found is None else payload_state_key_parts(*found)
            self.session = self._session_class(
                self._bot._storage,
                self._bot._state_locks,
                None if found is None else found[0],
                None if parts is None else state_key(self._bot._bot_id, *parts),
                self._bot._max_record_size,
            )
        return self.session

    async def aget_session(self) -> AsyncSession:
        """:meth:`get_session` on ``AsyncBot``, its key's lock held (DEC-078) and its record read when the storage
        cannot be read lazily (DEC-076)."""
        session: AsyncSession = self.get_session()
        await session.lock()
        await session.load()
        return session

    def get(self) -> Context[Any]:
        if self._context is None:
            context = context_core.build_context(self._bot, self._update, self.album)
            context._session = self.get_session()  # pyright: ignore[reportPrivateUsage]  # bot-only (DEC-076)
            self._context = context
        return self._context

    async def aget(self) -> Context[Any]:
        """:meth:`get` on ``AsyncBot``: the key's lock is held (DEC-078) and the session's record read (DEC-076) before
        ``context`` reaches a function."""
        context = self.get()
        await self.aget_session()
        return context

    def release(self) -> None:
        """End of the update: release the lock of its state key if its session took it (DEC-072)."""
        if self.session is not None:
            self.session.release()


async def _async_error_context(slot: ContextSlot | None) -> Context[Any] | None:
    """The ``context`` of an error handler on ``AsyncBot`` (``None`` without an update), its key's lock held and its
    session read when it can be.

    A failed read (often the very error being reported) does not keep the error handler from running: it gets the
    ``context`` anyway, and ``context.state`` / ``context.data`` on it raise ``RuntimeError``.
    """
    if slot is None:
        return None
    context = slot.get()
    await slot.session.lock()
    with contextlib.suppress(Exception):
        await slot.session.load()
    return context


def _acquire(lock: threading.Semaphore) -> None:
    """Acquire ``lock`` in steps of :data:`_TICK`, so a Ctrl+C in the main thread is not held up (Windows)."""
    while not lock.acquire(timeout=_TICK):
        pass


class _WorkerPool:
    """``Bot``'s workers (DEC-047, DEC-063): ``count`` daemon threads running submitted calls, at most ``count`` at a
    time; :meth:`submit` waits for a free one.

    A ``BaseException`` that is not an ``Exception`` (``_dispatch`` contains those) escaping a call, such as a
    ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler, is kept in :attr:`failure` (the first one) and
    ``on_failure`` is called, so ``run_polling`` can stop and raise it. Daemon threads: a handler stuck forever does not
    keep the process alive once ``run_polling`` has been interrupted a second time.
    """

    def __init__(self, count: int, on_failure: Callable[[], object]) -> None:
        self._slots = threading.Semaphore(count)
        self._calls: queue.SimpleQueue[Callable[[], object] | None] = queue.SimpleQueue()
        self._on_failure = on_failure
        self._closed = False
        self.failure: BaseException | None = None
        self._threads = [
            threading.Thread(target=self._work, name=f"tgforge-worker-{number}", daemon=True)
            for number in range(1, count + 1)
        ]
        for thread in self._threads:
            thread.start()

    def wait_free(self) -> None:
        """Return once a worker is free (without taking it)."""
        _acquire(self._slots)
        self._slots.release()

    def wait_idle(self) -> None:
        """Return once no worker runs a call (all of them free at the same time); the workers stay."""
        for _ in self._threads:
            _acquire(self._slots)
        for _ in self._threads:
            self._slots.release()

    def submit(self, call: Callable[[], object]) -> None:
        """Hand ``call`` to a worker, waiting for a free one."""
        _acquire(self._slots)
        self._calls.put(call)

    def offer(self, call: Callable[[], object], stop: threading.Event) -> bool:
        """Hand ``call`` to a worker, waiting for a free one unless ``stop`` is set first; ``False`` then (DEC-065)."""
        while not self._slots.acquire(timeout=_TICK):
            if stop.is_set():
                return False
        self._calls.put(call)
        return True

    def _work(self) -> None:
        while (call := self._calls.get()) is not None:
            try:
                call()
            except BaseException as failure:  # noqa: BLE001 (kept and raised by run_polling)
                if self.failure is None:
                    self.failure = failure
                self._on_failure()
            finally:
                self._slots.release()

    def join(self) -> None:
        """Let the workers finish the calls handed to them, then end them; a second call only waits."""
        if not self._closed:
            self._closed = True
            for _ in self._threads:
                self._calls.put(None)
        for thread in self._threads:
            while thread.is_alive():
                thread.join(_TICK)


class _AsyncWorkers:
    """``AsyncBot``'s workers (DEC-047, DEC-063): a task per submitted call, at most ``count`` at a time;
    :meth:`submit` waits for a free one. A ``BaseException`` from a call is kept as on :class:`_WorkerPool`;
    ``asyncio.CancelledError`` is not (only :meth:`join` being cancelled cancels the tasks).
    """

    def __init__(self, count: int, on_failure: Callable[[], object]) -> None:
        self._slots = asyncio.Semaphore(count)
        self._tasks: set[asyncio.Task[None]] = set()
        self._on_failure = on_failure
        self.failure: BaseException | None = None

    async def wait_free(self) -> None:
        """Return once a worker is free (without taking it)."""
        await self._slots.acquire()
        self._slots.release()

    async def submit(self, call: Callable[[], Awaitable[object]]) -> None:
        """Start ``call()`` as a task, waiting for a free worker first."""
        await self._slots.acquire()
        self._start(call)

    async def offer(self, call: Callable[[], Awaitable[object]], stop: asyncio.Event) -> bool:
        """Start ``call()`` as a task, waiting for a free worker unless ``stop`` is set first; ``False`` then
        (DEC-065)."""
        if not self._slots.locked():
            await self._slots.acquire()  # free now: does not wait
        else:
            acquire = asyncio.ensure_future(self._slots.acquire())
            stopped = asyncio.ensure_future(stop.wait())
            try:
                await asyncio.wait((acquire, stopped), return_when=asyncio.FIRST_COMPLETED)
            except BaseException:  # cancelled: a slot taken meanwhile is given back
                acquire.cancel()
                if acquire.done() and not acquire.cancelled():
                    self._slots.release()
                raise
            finally:
                stopped.cancel()
            if not acquire.done():  # stopped first
                acquire.cancel()
                await asyncio.wait((acquire,))
                if acquire.cancelled():
                    return False
        self._start(call)
        return True

    def _start(self, call: Callable[[], Awaitable[object]]) -> None:
        """Start ``call()`` in a slot already taken."""
        task = asyncio.ensure_future(self._work(call))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _work(self, call: Callable[[], Awaitable[object]]) -> None:
        try:
            await call()
        except asyncio.CancelledError:
            raise
        except BaseException as failure:  # noqa: BLE001 (kept and raised by run_polling)
            if self.failure is None:
                self.failure = failure
            self._on_failure()
        finally:
            self._slots.release()

    def busy(self) -> bool:
        """Some task is in flight."""
        return bool(self._tasks)

    def cancel(self) -> None:
        """Cancel the tasks in flight."""
        for task in self._tasks:
            task.cancel()

    async def join(self) -> None:
        """Wait for the tasks in flight; cancelled, it cancels them."""
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)


def _once(called: list[bool], middleware: Callable[..., Any]) -> None:
    """Mark a ``call_next`` as called; a second call is a ``RuntimeError`` naming the middleware it was given to."""
    if called:
        raise RuntimeError(f"call_next of middleware {qualified_name(middleware)} was called twice for one update")
    called.append(True)


class SyncDispatcher(DispatcherCore):
    """Dispatch for :class:`tgforge.bot.Bot`: plain ``def`` handlers and filters."""

    _is_async: ClassVar[bool] = False

    if TYPE_CHECKING:  # defined by Bot

        def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any: ...

    @property
    def _api(self) -> Methods:
        """This bot as its generated Bot API methods: the dispatcher is mixed into ``Bot`` only (DEC-124)."""
        return cast("Methods", self)

    def __init__(self) -> None:
        super().__init__()
        self._me_lock = threading.Lock()  # handlers run in a thread pool (DEC-047): one getMe for all
        self._state_locks = SyncKeyLocks()  # one update of a state key at a time (DEC-072)
        self._polling_stop = threading.Event()  # set by stop_polling (DEC-046)
        self._webhook_stop: threading.Event | None = None  # set by stop_webhook while run_webhook runs (DEC-065)
        self._background_lock = threading.Lock()  # guards the set below (DEC-112)
        self._background_futures: set[Future[Any]] = set()  # run_in_background work not done yet

    def _bot_me(self) -> BotFullInfo:
        """The bot itself from one ``get_me()``, made on first use and cached for the bot's lifetime (DEC-054)."""
        if self._me is None:
            with self._me_lock:
                if self._me is None:
                    self._me = self._api.get_me()
        return self._me

    def _bot_usernames(self) -> frozenset[str]:
        """The bot's lowercased usernames from one cached ``get_me()`` (DEC-054)."""
        if self._usernames is None:
            self._usernames = usernames_of(self._bot_me())
        return self._usernames

    def _is_chat_admin(self, chat_id: int, user_id: int) -> bool:
        """The user is the creator or an administrator of the chat: one ``get_chat_member()`` per dispatch (DEC-057,
        DEC-109)."""
        answers = admin_answers.get()
        if answers is not None and (chat_id, user_id) in answers:
            return answers[chat_id, user_id]
        answer = is_admin(self._api.get_chat_member(chat_id, user_id))
        if answers is not None:
            answers[chat_id, user_id] = answer
        return answer

    def run_polling(
        self,
        *,
        timeout: int = POLLING_TIMEOUT,
        allowed_updates: Sequence[str] | None = None,
        workers: int = WORKERS,
        health_port: int | None = None,
        health_host: str = HEALTH_HOST,
        health_window: float | None = None,
    ) -> None:
        """Receive updates with long polling and dispatch them until :meth:`stop_polling` is called (DEC-046).

        Loops ``getUpdates`` with the long-poll ``timeout`` (seconds Telegram holds the request open while there is
        nothing new, 10 by default) and the offset after the last update received, so each update is fetched once.
        Each update goes through middleware, the first matching handler and the error handler (``@bot.on_error``),
        which also gets the updates that could not be decoded. ``allowed_updates`` is computed from the kinds that have
        handlers, those of included routers too (with no handler at all, ``[]``: Telegram's default kinds), so opt-in
        kinds such as ``chat_member`` arrive as soon as they have a handler; pass a list to choose yourself.

        Updates are handled in a pool of ``workers`` threads (2 by default, DEC-047): at most ``workers`` at a time,
        and fetching waits while all of them are busy. With more than one worker, two updates of one chat may be
        handled at the same time and finish in any order; ``workers=1`` handles one update after another. Handlers
        share the bot, so state they change needs a lock of its own. ``context.state`` / ``context.data`` have one
        (DEC-072): two updates of one user in one chat that use them (or ``state=``) run their state part one after the
        other, from the first read of ``context.state`` / ``context.data`` to the save; ``bot.state(...)`` takes no
        lock, and between processes the last write wins.

        A failure that time heals is retried forever: a network failure or timeout (``NetworkError``, ``TimedOut``),
        an answer that is not a Bot API envelope (``BadResponse``), ``ServerError`` (5xx) and ``TooManyRequests``. The
        pause is exactly ``retry_after`` when Telegram gives one, otherwise 1 s, doubled after each failure in a row up
        to 30 s, and back to 1 s after a successful call; each retry is logged as a warning. Any other error is raised
        from here and ends polling once the handlers in flight are done: ``Unauthorized`` (the token is wrong or
        revoked), ``Conflict`` (another instance is polling, or a webhook is set) and other error answers.

        Album parts are held and each album is handed to the workers once (``collect_albums=True``, DEC-089).

        Graceful shutdown (DEC-047): after :meth:`stop_polling` the batch in hand is handed out, a ``getUpdates`` in
        progress is waited for (at most ``timeout`` seconds; what it brings is left for the next run), the handlers in
        flight and the albums still held run to completion, and a last ``getUpdates(timeout=0)`` confirms the handled
        updates so they are not delivered again; then this returns. ``KeyboardInterrupt`` (Ctrl+C) does the same without
        handing out the rest of the batch and is raised afterwards; a second one stops the waiting. On Windows a Ctrl+C
        during the long-poll request is seen when that request returns, within ``timeout`` (10 s by default); on Linux
        and macOS at once (DEC-169). A ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler stops polling the
        same way and is raised here.
        Running it twice at a time on one bot is a ``RuntimeError``.

        ``health_port`` (off by default) serves :meth:`health` over HTTP while polling runs (DEC-152): ``GET /health``
        answers 200 ``ok <age>`` when healthy within ``health_window`` (the default window of :meth:`health`),
        otherwise 503 ``stale <age>`` (``stale never`` before the first answer); any other path is 404, any other
        method 405. It listens on ``health_host``, ``127.0.0.1`` by default (this machine only, enough for a Docker
        ``healthcheck``, which runs inside the container); pass ``"0.0.0.0"`` only for a probe from another container
        of its network, and never publish the port. The server starts before the first ``getUpdates`` (a port in use
        raises ``OSError`` naming it, before polling starts) and stops when this returns or raises. Nothing else is
        served: no token, no update, no other route.
        """
        kinds = self._polling_options(timeout, allowed_updates, workers)
        status = self._health_options(health_port, health_host, health_window)
        self._start_receiving(webhook=False, prepare=self._polling_stop.clear)
        try:
            health_server = (
                None if status is None or health_port is None else HealthServer(health_host, health_port, status)
            )
            if health_server is not None:
                self._health_address = health_server.address
                health_server.start()
            try:
                self._run_polling(timeout, kinds, workers)
            finally:
                if health_server is not None:
                    health_server.close()
                    self._health_address = None
        finally:
            self._polling = False

    def _run_polling(self, timeout: int, kinds: list[str], workers: int) -> None:
        """:meth:`run_polling` after its options are checked, the run is marked and the health endpoint is up."""
        try:
            offset = Offset()
            pool = _WorkerPool(workers, self._polling_stop.set)
            self._album_sink = pool.submit
            interrupt: KeyboardInterrupt | None = None
            self._poll_health.start(timeout)
            try:
                self._poll(pool, offset, timeout, kinds)
            except KeyboardInterrupt as error:
                interrupt = error
            finally:
                self._poll_health.stop()
                self._flush_albums(pool)  # the albums of updates already taken are dispatched before the confirmation
                pool.join()  # an error raised by polling leaves after the handlers in flight, too
                self._wait_background()  # and after the background work they started (DEC-094)
            self._confirm(offset, kinds)
            failure = interrupt or pool.failure
            if failure is not None:
                raise failure
        finally:
            self._release_albums()

    def _poll(self, pool: _WorkerPool, offset: Offset, timeout: int, kinds: list[str]) -> None:
        """The polling loop of :meth:`run_polling`, up to a stop; every update taken is handed to ``pool``."""
        stop = self._polling_stop
        failures = 0
        while True:
            pool.wait_free()
            if stop.is_set():
                return
            try:
                updates: list[Update] = self._api.get_updates(
                    offset=offset.next, timeout=timeout, allowed_updates=kinds
                )
            except Exception as error:
                failures += 1
                delay = self._polling_delay(error, failures)
                if delay is None:
                    raise
                _polling_wait(stop, delay)
                continue
            offset.confirmed = offset.next
            if stop.is_set():  # stopped while the request was out: these updates are left for the next run
                return
            self._poll_health.polled()
            stalled = self._stalled_delay(updates, offset.next, failures + 1)
            failures = 0 if stalled is None else failures + 1
            for update_id, work in self._batch_work(updates):
                pool.submit(work)
                offset.take(update_id)
            if stalled is not None:
                _polling_wait(stop, stalled)

    def _confirm(self, offset: Offset, kinds: list[str]) -> None:
        """Confirm the updates handed out with a last ``getUpdates(timeout=0)`` unless Telegram has the offset."""
        unconfirmed = offset.unconfirmed()
        if unconfirmed is None:
            return
        try:
            self._api.get_updates(offset=unconfirmed, limit=1, timeout=0, allowed_updates=kinds)
        except Exception as error:
            self._confirm_failed(error, unconfirmed)

    def stop_polling(self) -> None:
        """Make a running :meth:`run_polling` return (DEC-046, DEC-047); callable from a handler or another thread.

        No update is taken after the batch in hand; a backoff pause ends at once. ``run_polling`` returns once the
        handlers in flight are done and the handled updates are confirmed. Does nothing when the bot is not polling.
        """
        if self._polling:
            self._poll_health.stop()
            self._polling_stop.set()

    def run_webhook(
        self,
        url: str,
        *,
        host: str = WEBHOOK_HOST,
        port: int = WEBHOOK_PORT,
        path: str | None = None,
        secret_token: str | None = None,
        allowed_updates: Sequence[str] | None = None,
        workers: int = WORKERS,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        """Receive updates with a webhook served by a built-in HTTP server until :meth:`stop_webhook` is called
        (DEC-048, DEC-065); standard library only, meant to run behind a reverse proxy that terminates HTTPS.

        Listens on ``host``:``port`` (``127.0.0.1:8080`` by default: only the proxy on the same machine reaches it;
        ``"0.0.0.0"`` listens everywhere), then calls ``setWebhook`` with ``url`` (the public HTTPS address Telegram
        posts to), ``secret_token`` (a random one when not given) and ``allowed_updates`` (computed from the kinds that
        have handlers unless given, as in :meth:`run_polling`). The server answers ``POST`` requests to ``path`` (the
        path of ``url`` unless given, for a proxy that rewrites it) that carry the secret header and a body of at most
        1 MiB with ``Content-Length``; others get 404 (another path), 405 (another method), 403 (a wrong or missing
        secret), 411, 413 or 400. A client has 10 seconds to send its request. Pass ``ssl_context`` (a server-side
        :class:`ssl.SSLContext` with the certificate loaded) to serve HTTPS directly.

        Each update is handed to one of ``workers`` threads (2 by default, DEC-047) and answered 200 right away, before
        its handler runs; while all workers are busy the request waits for a free one, so Telegram slows down instead
        of updates piling up. Handlers go through middleware and the error handler as with :meth:`process_update`; a
        body that cannot be decoded reaches the error handler as :class:`~tgforge.errors.UndecodableUpdate`.

        Graceful shutdown (DEC-047): after :meth:`stop_webhook` the server stops listening, requests still being read
        are dropped and requests waiting for a worker are answered 503 (Telegram sends them again), the handlers in
        flight and the albums still held (DEC-089) run to completion; then this returns. ``KeyboardInterrupt`` (Ctrl+C)
        does the same and is raised
        afterwards; a ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler stops the server the same way and is
        raised here. The webhook is not deleted (DEC-048): Telegram keeps the updates until the server is back; call
        ``delete_webhook()`` to switch to polling. Errors of ``setWebhook`` and of binding the port are raised. Running
        it while :meth:`run_polling` or another ``run_webhook`` runs on the bot is a ``RuntimeError``.
        """
        path, secret = webhook_options(url, path, host, port, secret_token, ssl_context)
        kinds = self._receiving_options(allowed_updates, workers)
        stop = threading.Event()

        def prepare() -> None:
            self._webhook_stop = stop

        self._start_receiving(webhook=True, prepare=prepare)
        try:
            pool = _WorkerPool(workers, stop.set)
            self._album_sink = pool.submit

            def accept(body: bytes) -> bool:
                return not stop.is_set() and pool.offer(functools.partial(self.process_update, body), stop)

            server: WebhookServer | None = None
            interrupt: KeyboardInterrupt | None = None
            try:
                server = WebhookServer((host, port), Endpoint(path, secret, self._token), accept, ssl_context)
                self._webhook_address = (str(server.server_address[0]), int(server.server_address[1]))
                self._api.set_webhook(url, allowed_updates=kinds, secret_token=secret)
                while not stop.is_set():
                    server.handle_request()
            except KeyboardInterrupt as error:
                interrupt = error
            finally:
                stop.set()  # no update is taken any more, whatever ended the loop
                if server is not None:
                    server.close()
                self._flush_albums(pool)
                pool.join()
                self._wait_background()
            failure = interrupt or pool.failure
            if failure is not None:
                raise failure
        finally:
            self._webhook = False
            self._webhook_stop = None
            self._webhook_address = None
            self._release_albums()

    def stop_webhook(self) -> None:
        """Make a running :meth:`run_webhook` return (DEC-065); callable from a handler or another thread.

        The server stops taking updates (at most half a second later) and ``run_webhook`` returns once the handlers in
        flight are done. The webhook stays set (DEC-048). Does nothing when the bot is not serving a webhook.
        """
        stop = self._webhook_stop
        if stop is not None:
            stop.set()

    def process_update(self, data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None:
        """Dispatch one update received by a webhook (DEC-048); for a web framework's view.

        ``data`` is the request body as it came (``bytes`` or ``str``), the body decoded as JSON (a ``dict``), or an
        :class:`~tgforge.types.Update`. The update goes through middleware, the first matching handler and the error
        handler, as with :meth:`run_polling`, but right here, in the calling thread: no workers (the web server has its
        own), and this returns when the handler is done. A body that cannot be decoded (not JSON, or not an update this
        version knows how to read, or a ``dict`` that cannot be encoded as JSON) is logged as a warning and reaches the
        error handler as an :class:`~tgforge.errors.UndecodableUpdate`; when its ``update_id`` can be read, the
        kind-less ``Update(update_id=…)`` goes through middleware first. Exceptions of handlers do not leave here
        (DEC-044), so the view can always answer 200 and Telegram does not send the update again. Any other type of
        ``data`` is a ``TypeError``. An update Telegram sends again all the same (its 200 lost on the way) is skipped
        with a ``DEBUG`` record: the ``update_id`` of the last 10 000 updates taken are remembered (DEC-168).

        An album part (``collect_albums=True``, DEC-089) is held and this returns at once; the call that brings the
        tenth part dispatches the album here, otherwise it is dispatched 1 s after its last part in a thread of its own
        (or by the workers of :meth:`run_webhook`). Parts that reach other processes are not seen here. The timer needs
        a long-lived process to flush on time; an album whose second is up is also dispatched by the next call, whatever
        update it brings, and one still held when the process exits is lost.

        Check the ``X-Telegram-Bot-Api-Secret-Token`` header with :func:`tgforge.webhook.check_secret_token` before
        calling this::

            if not check_secret_token(request.headers.get(SECRET_TOKEN_HEADER), SECRET):
                return Response(status=403)
            bot.process_update(request.get_data())
            return Response(status=200)
        """
        update, undecodable = self._webhook_update(data)
        if self._sent_again(update):
            return
        if update is not None:
            self._receive(update)
        if undecodable is not None:
            self._report(undecodable, update)

    def _dispatch_updates(self, updates: list[Update]) -> None:
        """Dispatch a ``getUpdates`` batch in order, then report its undecodable updates to the error handler."""
        for _, work in self._batch_work(updates):
            work()

    def _receive(self, update: Update) -> None:
        """Dispatch a received ``update``, or hold it as an album part; an album it completes is dispatched here
        (DEC-089)."""
        for first, album in self._collect(update):
            self._dispatch(first, album)

    def _dispatch_parts(self, parts: AlbumParts) -> None:
        """Dispatch a flushed album as its first part's update (DEC-089)."""
        self._dispatch(*album_update(parts))

    def _ensure_album_timer(self) -> None:
        """Start the timer thread unless it runs; called with the albums' condition held (DEC-109)."""
        albums = self._albums
        if not albums.timer_running:
            threading.Thread(target=self._album_timer, name="tgforge-albums", daemon=True).start()
            albums.timer_running = True

    def _album_timer(self) -> None:
        """The timer thread: hands each album over when it is due; ends when no album is held (DEC-109)."""
        albums = self._albums
        condition = albums.condition
        try:
            while True:
                with condition:
                    while not (ready := [] if albums.held else albums.due(albums_core.album_clock())):
                        deadline = albums.next_deadline()
                        if deadline is None:  # decided under the condition: a part added next starts a new timer
                            albums.timer_running = False
                            return
                        condition.wait(None if albums.held else max(deadline - albums_core.album_clock(), 0.0))
                    albums.delivering += 1
                try:
                    for parts in ready:
                        self._deliver_album(parts)
                finally:
                    with condition:
                        albums.delivering -= 1
                        condition.notify_all()
        except BaseException:  # never expected; the next part held starts a new timer
            with condition:
                albums.timer_running = False
            raise

    def _deliver_album(self, parts: AlbumParts) -> None:
        """Hand a due album to the workers of ``run_polling`` / ``run_webhook``, else to a thread of its own."""
        work = functools.partial(self._dispatch_parts, parts)
        sink = self._album_sink
        try:
            if sink is not None:
                sink(work)
            else:
                threading.Thread(target=work, name="tgforge-album", daemon=True).start()
        except Exception:
            logger.exception("could not hand over the album of %s; it is lost", which(parts[0][0]))

    def _flush_albums(self, pool: _WorkerPool) -> None:
        """Graceful shutdown (DEC-089): the timer stops handing albums over, the calls in hand finish (they may still
        add parts), then every album held is handed to the workers."""
        albums = self._albums
        waiting: list[AlbumParts] = []  # drained, not handed to a worker yet
        try:
            with albums.condition:
                albums.held = True
                while albums.delivering:
                    albums.condition.wait(_TICK)
            pool.wait_idle()
            waiting = albums.drain()
            while waiting:
                pool.submit(functools.partial(self._dispatch_parts, waiting[0]))
                del waiting[0]
        except KeyboardInterrupt:  # a second Ctrl+C stops the waiting (DEC-063): what is left is dropped, said so
            log_dropped(waiting + albums.drain())
            raise

    def _release_albums(self) -> None:
        """After ``run_polling`` / ``run_webhook``: albums go to threads of their own again, the timer runs again."""
        albums = self._albums
        with albums.condition:
            albums.held = False
            self._album_sink = None
            albums.condition.notify_all()

    def _dispatch(self, update: Update, album: list[Message] | None = None) -> bool:
        """Pass ``update`` through the middleware to its first matching handler; ``True`` if a handler ran (DEC-043).

        ``album`` holds the parts of a collected album, ``update`` being the first part's (DEC-089). An ``Exception``
        escaping the chain goes to the error handler, or is logged (DEC-044); ``False`` then.
        """
        slot = ContextSlot(self, update, SyncSession, album)
        self._track_answer(update, slot)
        try:
            handled = self._run_chain(update, slot)
            if slot.session is not None:
                slot.session.save()  # once, after the chain returned (DEC-070)
        except Exception as error:
            handled = False
            self._report(error, update, slot)
        finally:
            slot.release()  # held since the first state read, write-back and error handler included (DEC-072)
            query_id = self._unanswered(slot)
        if query_id is not None:
            self._auto_answer(query_id, update)
        return handled

    def _auto_answer(self, query_id: str, update: Update) -> None:
        """Send the empty ``answerCallbackQuery`` of DEC-087; a failure is logged, never raised."""
        try:
            self._call("answerCallbackQuery", {"callback_query_id": query_id}, bool)
        except Exception as error:
            self._log_failed_answer(error, query_id, update)

    def _report(
        self, error: Exception, update: Update | None, slot: ContextSlot | None = None, source: str | None = None
    ) -> None:
        """Hand ``error`` to the error handler, or log it; an error handler's own exception is logged (DEC-044).

        ``slot`` holds the ``context`` of the update whose dispatch failed; without it a ``context`` is built when
        declared. ``source`` names what raised it in log records when no update did (background work, DEC-112)."""
        handler = self._error_handler
        if handler is None:
            self._log_error(error, update, source)
            return
        own: ContextSlot | None = None  # the slot made here, released here
        if slot is None and update is not None and self._error_takes_ctx:
            slot = own = ContextSlot(self, update, SyncSession)
        try:
            if self._error_takes_ctx:
                result = handler(error, update, None if slot is None else slot.get())
            else:
                result = handler(error, update)
            sync_result(result, f"error handler {qualified_name(handler)}")
        except Exception as failure:
            self._log_failed_error_handler(failure, error, update, source)
        finally:
            if own is not None:
                own.release()

    def run_in_background(self, function: Callable[_P, _T], /, *args: _P.args, **kwargs: _P.kwargs) -> Future[_T]:
        """Run ``function(*args, **kwargs)`` in a daemon thread of its own and return its
        :class:`~concurrent.futures.Future` at once (DEC-094); a plain method, callable from a handler or anywhere.

        For slow work (a report, a big download, an external API): the handler returns right away, its worker takes
        the next update and the state lock of the update is released (DEC-072), since the work runs outside the update,
        with no ``context``. Pass it what it needs, such as the chat id::

            @bot.on_message(commands="report")
            def report(message):
                bot.run_in_background(build_report, message.chat.id)

        An ``Exception`` it raises goes to the error handler (``@bot.on_error``) with ``update=None`` (logged without
        one) and is also the future's exception. The graceful shutdown of :meth:`run_polling` / :meth:`run_webhook`
        and ``close_client()`` wait until every piece of background work is done, work started meanwhile included.
        The thread is a daemon: a second Ctrl+C ends the process even while the work runs (DEC-063). ``function`` is
        a plain ``def``; an ``async def`` is a ``TypeError`` (use ``AsyncBot``).
        """
        self._check_kind(function, role="background function")
        future: Future[_T] = Future()
        call = functools.partial(self._run_background, future, contextvars.copy_context(), function, args, kwargs)
        with self._background_lock:
            self._background_futures.add(future)
        future.add_done_callback(self._background_done)
        threading.Thread(target=call, name="tgforge-background", daemon=True).start()
        return future

    def _run_background(
        self,
        future: Future[_T],
        context: contextvars.Context,
        function: Callable[..., _T],
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
    ) -> None:
        """The thread's part of :meth:`run_in_background`: an ``Exception`` reaches the error handler before the
        future is done, so whoever waits for the future sees the report made."""
        if not future.set_running_or_notify_cancel():  # cancelled before it started
            return
        _background.future = future
        try:
            result = sync_result(
                context.run(function, *args, **kwargs), f"background function {qualified_name(function)}"
            )
        except BaseException as error:  # noqa: BLE001 (kept as the future's exception)
            if isinstance(error, Exception):
                self._report(error, None, source=f"background function {qualified_name(function)}")
            future.set_exception(error)
        else:
            future.set_result(result)
        finally:
            _background.future = None

    def _background_done(self, future: Future[Any]) -> None:
        with self._background_lock:
            self._background_futures.discard(future)

    def _wait_background(self) -> None:
        """Wait until no background work is left (DEC-094), work started while waiting included; called from a piece
        of background work, it does not wait for that piece. A ``KeyboardInterrupt`` stops the waiting (DEC-063)."""
        own = getattr(_background, "future", None)
        while True:
            with self._background_lock:
                pending = [future for future in self._background_futures if future is not own and not future.done()]
            if not pending:
                return
            concurrent.futures.wait(pending, timeout=_TICK)  # a tick at most: Ctrl+C is seen on Windows too

    def _run_chain(self, update: Update, slot: ContextSlot) -> bool:
        """The middleware chain around :meth:`_handle`; exceptions propagate."""
        middlewares = tuple(self._middlewares)
        handled = False

        def run(index: int) -> None:
            nonlocal handled
            if index == len(middlewares):
                handled = self._handle(update, slot)
                return
            middleware, takes_ctx = middlewares[index]
            called: list[bool] = []

            def call_next() -> None:
                _once(called, middleware)
                run(index + 1)

            result = middleware(update, call_next, slot.get()) if takes_ctx else middleware(update, call_next)
            sync_result(result, f"middleware {qualified_name(middleware)}")

        run(0)
        return handled

    def _handle(self, update: Update, slot: ContextSlot) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        parts = (payload,) if slot.album is None else slot.album
        answers = admin_answers.set({})  # admin_only= asks once per dispatch (DEC-109)
        try:
            for handler in handlers:
                if sync_passes(handler.checks, parts, slot.get_session):
                    break
            else:
                log_unmatched(update, kind)
                return False
        finally:
            admin_answers.reset(answers)
        slot.answer_matched = True  # a handler was chosen: its callback query is auto-answered if left (DEC-087)
        throttled = self._throttled(handler, kind, payload, update)
        if throttled is not None:
            notify = self._throttled_handler
            if throttled and notify is not None:  # throttled is True only with an on_throttled handler
                result = notify(payload, slot.get()) if self._throttled_takes_ctx else notify(payload)
                sync_result(result, f"throttled handler {qualified_name(notify)}")
            return False
        result = handler.callback(payload, slot.get()) if handler.takes_ctx else handler.callback(payload)
        sync_result(result, f"handler {qualified_name(handler.callback)}")
        return True


async def _in_own_task(awaitable: Coroutine[Any, Any, None]) -> None:
    """Await ``awaitable`` in a new task: free of a cancellation already delivered to the caller, cancelled with it if
    the caller is cancelled again."""
    await asyncio.ensure_future(awaitable)


async def _passes(checks: tuple[Check, ...], parts: Sequence[Any], slot: ContextSlot) -> bool:
    """All ``checks`` pass for every one of ``parts`` (the payload, or the parts of an album, DEC-089) on ``AsyncBot``:
    tried in order up to the first that fails, awaitable results awaited; a ``state=`` check gets the update's session
    once, read first when it cannot be read lazily (DEC-077)."""
    for check in checks:
        for part in [await slot.aget_session()] if check.takes_state else parts:
            passed = check.test(part)
            if inspect.isawaitable(passed):
                passed = await passed
            if not passed:
                return False
    return True


class AsyncDispatcher(DispatcherCore):
    """Dispatch for :class:`tgforge.bot.AsyncBot`: ``async def`` handlers, ``func=`` of either kind."""

    _is_async: ClassVar[bool] = True

    if TYPE_CHECKING:  # defined by AsyncBot

        async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any: ...

    @property
    def _api(self) -> AsyncMethods:
        """This bot as its generated Bot API methods: the dispatcher is mixed into ``AsyncBot`` only (DEC-124)."""
        return cast("AsyncMethods", self)

    def __init__(self) -> None:
        super().__init__()
        self._me_lock = asyncio.Lock()  # concurrent handler tasks (DEC-047): one getMe for all
        self._state_locks = AsyncKeyLocks()  # one update of a state key at a time (DEC-072)
        self._polling_stopping = False  # set by stop_polling, from any thread (DEC-046)
        self._polling_stop: asyncio.Event | None = None  # wakes a backoff pause; made by run_polling in its loop
        self._polling_loop: asyncio.AbstractEventLoop | None = None
        self._webhook_stopping = False  # set by stop_webhook, from any thread (DEC-065)
        self._webhook_stop: asyncio.Event | None = None  # ends run_webhook's wait; made in its loop
        self._webhook_loop: asyncio.AbstractEventLoop | None = None
        self._album_task: asyncio.Task[None] | None = None  # the timer task while albums are held (DEC-109)
        self._album_wake = asyncio.Event()  # wakes the timer task; made again with each task
        self._album_delivery: asyncio.Future[None] | None = None  # the timer's hand-over in progress, done at its end
        self._album_ready: list[AlbumParts] = []  # albums the timer took and has not handed over yet
        self._album_tasks: set[asyncio.Task[None]] = set()  # albums dispatched outside the workers (process_update)
        self._background_tasks: set[asyncio.Task[Any]] = set()  # run_in_background work not done yet (DEC-112)

    def _bot_usernames(self) -> frozenset[str] | Awaitable[frozenset[str]]:
        """The bot's lowercased usernames: the cached set, or an awaitable of the one ``get_me()`` (DEC-054)."""
        if self._usernames is not None:
            return self._usernames
        return self._fetch_usernames()

    async def _fetch_usernames(self) -> frozenset[str]:
        self._usernames = usernames_of(await self._bot_me())
        return self._usernames

    async def _bot_me(self) -> BotFullInfo:
        """The bot itself from one ``get_me()``, made on first use and cached for the bot's lifetime (DEC-054)."""
        if self._me is None:
            async with self._me_lock:
                if self._me is None:
                    self._me = await self._api.get_me()
        return self._me

    async def _is_chat_admin(self, chat_id: int, user_id: int) -> bool:
        """The user is the creator or an administrator of the chat: one ``get_chat_member()`` per dispatch (DEC-057,
        DEC-109)."""
        answers = admin_answers.get()
        if answers is not None and (chat_id, user_id) in answers:
            return answers[chat_id, user_id]
        answer = is_admin(await self._api.get_chat_member(chat_id, user_id))
        if answers is not None:
            answers[chat_id, user_id] = answer
        return answer

    async def run_polling(
        self,
        *,
        timeout: int = POLLING_TIMEOUT,
        allowed_updates: Sequence[str] | None = None,
        workers: int = WORKERS,
        health_port: int | None = None,
        health_host: str = HEALTH_HOST,
        health_window: float | None = None,
    ) -> None:
        """Receive updates with long polling and dispatch them until :meth:`stop_polling` is called (DEC-046).

        The same as :meth:`tgforge.bot.Bot.run_polling`, awaited: ``getUpdates`` with the long-poll ``timeout`` (10 s by
        default) and the offset, ``allowed_updates`` computed from the kinds that have handlers unless given;
        ``NetworkError``, ``TimedOut``, ``BadResponse``, ``ServerError`` and ``TooManyRequests`` retried after a pause
        (``retry_after`` exactly, otherwise 1 s doubled up to 30 s, with ``asyncio``); ``Unauthorized``, ``Conflict``
        and other errors raised once the handlers in flight are done.

        Each update is handled in a task of its own, at most ``workers`` at a time (2 by default, DEC-047); fetching
        waits while all of them are busy, and ``workers=1`` handles one update after another. With more than one, two
        updates of one chat may be handled at the same time and finish in any order, except that two updates of one user
        in one chat that use ``context`` or ``state=`` run one after the other (DEC-072, DEC-078): the second waits from
        the point its ``context`` or ``state=`` check would be handed over until the first is saved. ``bot.state(...)``
        takes no lock, and between processes the last write wins.

        Graceful shutdown (DEC-047): :meth:`stop_polling` interrupts a ``getUpdates`` in progress (what it would have
        brought is left for the next run) or lets the batch in hand be handed out, waits for the handlers in flight and
        the albums still held (DEC-089) and confirms the handled updates with a last ``getUpdates(timeout=0)``; then
        this returns. Cancelling the task that runs it (``asyncio.run`` does so on Ctrl+C, then raises
        ``KeyboardInterrupt``) does the same without handing out the rest of the batch and re-raises the cancellation; a
        second cancellation cancels the handlers in flight. A ``KeyboardInterrupt`` or ``SystemExit`` raised by a
        handler stops polling the same way and is raised here. Running it twice at a time on one bot is a
        ``RuntimeError``.

        ``health_port``, ``health_host`` and ``health_window`` serve :meth:`health` over HTTP as on
        :meth:`tgforge.bot.Bot.run_polling` (DEC-152), here with ``asyncio.start_server`` in the bot's loop: off by
        default, ``GET /health`` only (200 ``ok <age>`` / 503 ``stale <age>``), on ``127.0.0.1`` unless
        ``health_host`` says otherwise; started before the first ``getUpdates``, closed when this returns or raises.
        """
        kinds = self._polling_options(timeout, allowed_updates, workers)
        status = self._health_options(health_port, health_host, health_window)
        stop, loop = asyncio.Event(), asyncio.get_running_loop()

        def prepare() -> None:
            self._polling_stop, self._polling_loop = stop, loop
            self._polling_stopping = False

        self._start_receiving(webhook=False, prepare=prepare)  # no await since the check: atomic among tasks
        try:
            health_server = (
                None
                if status is None or health_port is None
                else await AsyncHealthServer.start(health_host, health_port, status)
            )
            if health_server is not None:
                self._health_address = health_server.address
            try:
                await self._run_polling(timeout, kinds, workers, stop)
            finally:
                if health_server is not None:
                    await _in_own_task(health_server.close())
                    self._health_address = None
        finally:
            self._polling = False
            self._polling_stop = self._polling_loop = None

    async def _run_polling(self, timeout: int, kinds: list[str], workers: int, stop: asyncio.Event) -> None:
        """:meth:`run_polling` after its options are checked, the run is marked and the health endpoint is up."""
        try:
            offset = Offset()
            pool = _AsyncWorkers(workers, self.stop_polling)
            self._album_sink = pool.submit
            cancelled: asyncio.CancelledError | None = None
            self._poll_health.start(timeout)
            try:
                await self._poll(pool, offset, timeout, kinds, stop)
            except asyncio.CancelledError as error:
                cancelled = error
            except BaseException:
                self._poll_health.stop()
                await _in_own_task(self._drain(pool))  # the error leaves after the handlers in flight
                raise
            self._poll_health.stop()
            # A task of its own: the cancelled polling task may be cancelled again (then the handlers are), and the
            # last getUpdates must not inherit its pending cancellation.
            await _in_own_task(self._finish(pool, offset, kinds))
            failure = cancelled or pool.failure
            if failure is not None:
                raise failure
        finally:
            self._release_albums()

    async def _poll(
        self, pool: _AsyncWorkers, offset: Offset, timeout: int, kinds: list[str], stop: asyncio.Event
    ) -> None:
        """The polling loop of :meth:`run_polling`, up to a stop; every update taken is handed to ``pool``."""
        stopped = asyncio.ensure_future(stop.wait())
        failures = 0
        try:
            while True:
                await pool.wait_free()
                if self._polling_stopping:
                    return
                fetch = asyncio.ensure_future(
                    self._api.get_updates(offset=offset.next, timeout=timeout, allowed_updates=kinds)
                )
                try:
                    await asyncio.wait((fetch, stopped), return_when=asyncio.FIRST_COMPLETED)
                finally:
                    if not fetch.done():  # stop_polling, or this task cancelled: the long poll is abandoned
                        fetch.cancel()
                if fetch.cancelled() or not fetch.done():
                    await asyncio.wait((fetch,))
                    if not fetch.cancelled():
                        fetch.exception()  # it finished first after all: its answer is left for the next run
                    return
                try:
                    updates: list[Update] = fetch.result()
                except Exception as error:
                    failures += 1
                    delay = self._polling_delay(error, failures)
                    if delay is None:
                        raise
                    await _async_polling_wait(stop, delay)
                    continue
                offset.confirmed = offset.next
                if self._polling_stopping:  # stopped as the answer came: these updates are left for the next run
                    return
                self._poll_health.polled()
                stalled = self._stalled_delay(updates, offset.next, failures + 1)
                failures = 0 if stalled is None else failures + 1
                for update_id, work in self._batch_work(updates):
                    await pool.submit(work)
                    offset.take(update_id)
                if stalled is not None:
                    await _async_polling_wait(stop, stalled)
        finally:
            stopped.cancel()

    async def _finish(self, pool: _AsyncWorkers, offset: Offset, kinds: list[str]) -> None:
        """Wait for the handlers in flight and the albums held, then confirm the updates handed out with a last
        ``getUpdates``."""
        await self._drain(pool)
        unconfirmed = offset.unconfirmed()
        if unconfirmed is None:
            return
        try:
            await self._api.get_updates(offset=unconfirmed, limit=1, timeout=0, allowed_updates=kinds)
        except Exception as error:
            self._confirm_failed(error, unconfirmed)

    def stop_polling(self) -> None:
        """Make a running :meth:`run_polling` return (DEC-046, DEC-047); a plain method, callable from a handler,
        another task or another thread.

        A ``getUpdates`` in progress is interrupted, no update is taken after the batch in hand, a backoff pause ends at
        once; ``run_polling`` returns once the handlers in flight are done and the handled updates are confirmed. Does
        nothing when the bot is not polling.
        """
        stop, loop = self._polling_stop, self._polling_loop
        if stop is None or loop is None:
            return
        self._polling_stopping = True  # seen by run_polling before its next getUpdates, whatever the thread
        self._poll_health.stop()
        try:
            running = asyncio.get_running_loop()
        except RuntimeError:
            running = None
        if running is loop:
            stop.set()
        else:  # asyncio.Event is not thread-safe: wake the pause from its own loop
            with contextlib.suppress(RuntimeError):  # the loop closed meanwhile: nothing left to stop
                loop.call_soon_threadsafe(stop.set)

    async def run_webhook(
        self,
        url: str,
        *,
        host: str = WEBHOOK_HOST,
        port: int = WEBHOOK_PORT,
        path: str | None = None,
        secret_token: str | None = None,
        allowed_updates: Sequence[str] | None = None,
        workers: int = WORKERS,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        """Receive updates with a webhook served by a built-in HTTP server until :meth:`stop_webhook` is called
        (DEC-048, DEC-065); standard library only (``asyncio`` streams), meant to run behind a reverse proxy.

        The same as :meth:`tgforge.bot.Bot.run_webhook`, awaited: listens on ``host``:``port`` (``127.0.0.1:8080`` by
        default), calls ``setWebhook`` with ``url``, ``secret_token`` (random when not given) and the computed
        ``allowed_updates``, and answers ``POST`` requests to ``path`` (the path of ``url`` unless given) that carry the
        secret header and a body of at most 1 MiB; others get 404, 405, 403, 411, 413 or 400. ``ssl_context`` serves
        HTTPS directly.

        Each update is handled in a task of its own, at most ``workers`` at a time (2 by default, DEC-047), and answered
        200 before its handler runs; while all workers are busy the request waits for a free one.

        Graceful shutdown (DEC-047): after :meth:`stop_webhook` the server stops listening, requests still being read
        are dropped and requests waiting for a worker are answered 503, the handlers in flight run to completion; then
        this returns. Cancelling the task that runs it (``asyncio.run`` does so on Ctrl+C) does the same and re-raises
        the cancellation; a second cancellation cancels the handlers in flight. The webhook is not deleted (DEC-048).
        """
        path, secret = webhook_options(url, path, host, port, secret_token, ssl_context)
        kinds = self._receiving_options(allowed_updates, workers)
        stop, loop = asyncio.Event(), asyncio.get_running_loop()

        def prepare() -> None:
            self._webhook_stop, self._webhook_loop = stop, loop
            self._webhook_stopping = False

        self._start_receiving(webhook=True, prepare=prepare)  # no await since the check: atomic among tasks
        try:
            pool = _AsyncWorkers(workers, self.stop_webhook)
            self._album_sink = pool.submit
            connections = Connections()
            endpoint = Endpoint(path, secret, self._token)

            async def accept(body: bytes) -> bool:
                if self._webhook_stopping:
                    return False
                return await pool.offer(functools.partial(self.process_update, body), stop)

            async def connected(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
                await serve_connection(endpoint, accept, connections, reader, writer)

            server = await asyncio.start_server(
                connected,
                host,
                port,
                ssl=ssl_context,
                ssl_handshake_timeout=HEAD_TIMEOUT if ssl_context is not None else None,
                limit=MAX_LINE,
            )
            cancelled: asyncio.CancelledError | None = None
            try:
                address = server.sockets[0].getsockname()
                self._webhook_address = (str(address[0]), int(address[1]))
                await self._api.set_webhook(url, allowed_updates=kinds, secret_token=secret)
                await stop.wait()
            except asyncio.CancelledError as error:
                cancelled = error
            except BaseException:
                await _in_own_task(self._close_webhook(server, connections, pool))
                raise
            # A task of its own, as for run_polling: free of the cancellation already delivered here.
            await _in_own_task(self._close_webhook(server, connections, pool))
            failure = cancelled or pool.failure
            if failure is not None:
                raise failure
        finally:
            self._webhook = False
            self._webhook_stop = self._webhook_loop = None
            self._webhook_address = None
            self._release_albums()

    async def _close_webhook(self, server: asyncio.Server, connections: Connections, pool: _AsyncWorkers) -> None:
        """Stop listening, drop the requests still being read, answer the rest, wait for the handlers in flight."""
        self._webhook_stopping = True  # no update is taken any more, whatever ended the wait
        if self._webhook_stop is not None:
            self._webhook_stop.set()
        server.close()
        await connections.close()
        await self._drain(pool)

    def stop_webhook(self) -> None:
        """Make a running :meth:`run_webhook` return (DEC-065); a plain method, callable from a handler, another task
        or another thread.

        The server stops taking updates and ``run_webhook`` returns once the handlers in flight are done. The webhook
        stays set (DEC-048). Does nothing when the bot is not serving a webhook.
        """
        stop, loop = self._webhook_stop, self._webhook_loop
        if stop is None or loop is None:
            return
        self._webhook_stopping = True
        try:
            running = asyncio.get_running_loop()
        except RuntimeError:
            running = None
        if running is loop:
            stop.set()
        else:
            with contextlib.suppress(RuntimeError):
                loop.call_soon_threadsafe(stop.set)

    async def process_update(self, data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None:
        """Dispatch one update received by a webhook (DEC-048); for a web framework's view.

        The same as :meth:`tgforge.bot.Bot.process_update`, awaited: ``data`` is the request body (``bytes`` or
        ``str``), the decoded JSON (a ``dict``) or an :class:`~tgforge.types.Update`; the update goes through
        middleware, the first matching handler and the error handler in the calling task (no workers), and this returns
        when the handler is done. An undecodable body reaches the error handler as an
        :class:`~tgforge.errors.UndecodableUpdate`; handler exceptions do not leave here. An update sent again (an
        ``update_id`` taken before) is skipped as on ``Bot`` (DEC-168). An album part is held as on
        ``Bot`` (DEC-089), its album dispatched by the tenth part's call or, 1 s after the last part, in a task of its
        own. That timer needs a long-lived event loop: with a loop per request (``asyncio.run`` per call) it dies with
        the loop, and an overdue album is dispatched by the next call instead, whatever update it brings. Check the
        secret header with :func:`tgforge.webhook.check_secret_token` first::

            if not check_secret_token(request.headers.get(SECRET_TOKEN_HEADER), SECRET):
                return Response(status_code=403)
            await bot.process_update(await request.body())
            return Response(status_code=200)
        """
        update, undecodable = self._webhook_update(data)
        if self._sent_again(update):
            return
        if update is not None:
            await self._receive(update)
        if undecodable is not None:
            await self._report(undecodable, update)

    async def _dispatch_updates(self, updates: list[Update]) -> None:
        """Dispatch a ``getUpdates`` batch in order, then report its undecodable updates to the error handler."""
        for _, work in self._batch_work(updates):
            await work()

    async def _receive(self, update: Update) -> None:
        """Dispatch a received ``update``, or hold it as an album part; an album it completes is dispatched here
        (DEC-089)."""
        for first, album in self._collect(update):
            await self._dispatch(first, album)

    async def _dispatch_parts(self, parts: AlbumParts) -> None:
        """Dispatch a flushed album as its first part's update (DEC-089)."""
        await self._dispatch(*album_update(parts))

    def _ensure_album_timer(self) -> None:
        """Start the timer task in the running loop unless one runs there (DEC-109)."""
        task, loop = self._album_task, asyncio.get_running_loop()
        if task is not None and not task.done() and task.get_loop() is loop:
            return
        self._album_wake = asyncio.Event()
        self._album_task = loop.create_task(self._album_timer())

    async def _album_timer(self) -> None:
        """The timer task: hands each album over when it is due; ends when no album is held (DEC-109)."""
        albums = self._albums
        wake = self._album_wake
        while True:
            with albums.condition:
                ready = [] if albums.held else albums.due(albums_core.album_clock())
                deadline = albums.next_deadline()
            if ready:
                delivery = self._album_delivery = asyncio.get_running_loop().create_future()
                self._album_ready = ready  # what is left of it is logged if the timer is cancelled (_flush_albums)
                try:
                    while ready:
                        await self._deliver_album(ready[0])
                        del ready[0]
                finally:
                    self._album_delivery = None
                    delivery.set_result(None)
                continue
            if deadline is None:
                return
            wake.clear()
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(
                    wake.wait(), None if albums.held else max(deadline - albums_core.album_clock(), 0.0)
                )

    async def _deliver_album(self, parts: AlbumParts) -> None:
        """Hand a due album to the workers of ``run_polling`` / ``run_webhook``, else to a task of its own."""
        work = functools.partial(self._dispatch_parts, parts)
        sink = self._album_sink
        if sink is not None:
            await sink(work)
        else:
            task = asyncio.ensure_future(work())
            self._album_tasks.add(task)
            task.add_done_callback(self._album_tasks.discard)

    async def _flush_albums(self, pool: _AsyncWorkers) -> None:
        """Graceful shutdown (DEC-089): the timer stops handing albums over, the handlers in flight finish (they may
        still add parts), every album held is handed to the workers, and those finish too."""
        with self._albums.condition:
            self._albums.held = True
        waiting: list[AlbumParts] = []  # drained, not handed to a worker yet
        try:
            delivery = self._album_delivery
            if delivery is not None:
                await asyncio.wait((delivery,))
            await pool.join()
            waiting = self._albums.drain()
            while waiting:
                await pool.submit(functools.partial(self._dispatch_parts, waiting[0]))
                del waiting[0]
            await pool.join()
        except asyncio.CancelledError:  # a second cancellation (DEC-047): the handlers are cancelled, the rest dropped
            await self._cancel_albums(pool, waiting)
            raise

    async def _cancel_albums(self, pool: _AsyncWorkers, waiting: list[AlbumParts]) -> None:
        """A shutdown cancelled a second time: the timer stops even in the middle of a hand-over (blocked in
        ``submit`` while every worker is busy, it would start a handler as soon as a slot frees), every handler task is
        cancelled and awaited until none is left, and the albums not dispatched are logged (DEC-109)."""
        timer = self._album_task
        delivery = self._album_delivery
        if delivery is not None and not delivery.done() and timer is not None and not timer.done():
            timer.cancel()
            await asyncio.wait((timer,))
        undelivered, self._album_ready = self._album_ready, []
        while pool.busy():
            pool.cancel()
            await pool.join()
        log_dropped(undelivered + waiting + self._albums.drain())

    def _release_albums(self) -> None:
        """After ``run_polling`` / ``run_webhook``: albums go to tasks of their own again, the timer runs again."""
        with self._albums.condition:
            self._albums.held = False
            self._album_sink = None
        task = self._album_task
        if task is not None and not task.done():
            with contextlib.suppress(RuntimeError):  # its loop is closed: nothing to wake
                task.get_loop().call_soon_threadsafe(self._album_wake.set)

    async def _dispatch(self, update: Update, album: list[Message] | None = None) -> bool:
        """Pass ``update`` through the middleware to its first matching handler; ``True`` if a handler ran (DEC-043).

        ``album`` holds the parts of a collected album, ``update`` being the first part's (DEC-089). An ``Exception``
        escaping the chain goes to the error handler, or is logged (DEC-044); ``False`` then.
        """
        slot = ContextSlot(self, update, AsyncSession, album)
        self._track_answer(update, slot)
        try:
            handled = await self._run_chain(update, slot)
            if slot.session is not None:
                await slot.session.save()  # once, after the chain returned (DEC-070)
        except Exception as error:
            handled = False
            await self._report(error, update, slot)
        finally:
            slot.release()  # held since context or state= first needed it, write-back and error handler too (DEC-078)
            query_id = self._unanswered(slot)
        if query_id is not None:
            await self._auto_answer(query_id, update)
        return handled

    async def _auto_answer(self, query_id: str, update: Update) -> None:
        """Send the empty ``answerCallbackQuery`` of DEC-087; a failure is logged, never raised."""
        try:
            await self._call("answerCallbackQuery", {"callback_query_id": query_id}, bool)
        except Exception as error:
            self._log_failed_answer(error, query_id, update)

    async def _report(
        self, error: Exception, update: Update | None, slot: ContextSlot | None = None, source: str | None = None
    ) -> None:
        """Hand ``error`` to the error handler, or log it; an error handler's own exception is logged (DEC-044).

        ``slot`` holds the ``context`` of the update whose dispatch failed; without it a ``context`` is built when
        declared. ``source`` names what raised it in log records when no update did (background work, DEC-112)."""
        handler = self._error_handler
        if handler is None:
            self._log_error(error, update, source)
            return
        own: ContextSlot | None = None  # the slot made here, released here
        if slot is None and update is not None and self._error_takes_ctx:
            slot = own = ContextSlot(self, update, AsyncSession)
        try:
            if self._error_takes_ctx:
                await handler(error, update, await _async_error_context(slot))
            else:
                await handler(error, update)
        except Exception as failure:
            self._log_failed_error_handler(failure, error, update, source)
        finally:
            if own is not None:
                own.release()

    def run_in_background(
        self, function: Callable[_P, Coroutine[Any, Any, _T]], /, *args: _P.args, **kwargs: _P.kwargs
    ) -> asyncio.Task[_T]:
        """Run ``function(*args, **kwargs)`` as an :class:`asyncio.Task` of the running loop and return the task at
        once (DEC-094); a plain method (not awaited), callable from a handler or any coroutine of that loop.

        The same as :meth:`tgforge.bot.Bot.run_in_background` with an ``async def``: the handler returns right away
        and the update's state lock is released, the work runs outside the update with no ``context``; an ``Exception``
        goes to the error handler with ``update=None`` and is also the task's exception (await the task to get its
        result or that exception; nothing is logged as never retrieved). The graceful shutdown of :meth:`run_polling` /
        :meth:`run_webhook` and ``close_client()`` wait for every task, tasks started meanwhile included; cancelled
        while waiting, they cancel the tasks. ``function`` is an ``async def``; a plain ``def`` is a ``TypeError``
        (use ``Bot``, or ``asyncio.to_thread`` inside an ``async def`` for blocking code). Outside a running event
        loop it is a ``RuntimeError``.
        """
        self._check_kind(function, role="background function")
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            raise RuntimeError(
                "run_in_background needs a running event loop: call it from an async def handler or coroutine"
            ) from None
        task = loop.create_task(self._run_background(function, args, kwargs))
        self._background_tasks.add(task)
        task.add_done_callback(self._background_done)
        return task

    async def _run_background(
        self, function: Callable[..., Coroutine[Any, Any, _T]], args: tuple[Any, ...], kwargs: dict[str, Any]
    ) -> _T:
        """The task of :meth:`run_in_background`: an ``Exception`` reaches the error handler before the task ends."""
        try:
            return await function(*args, **kwargs)
        except Exception as error:
            await self._report(error, None, source=f"background function {qualified_name(function)}")
            raise

    def _background_done(self, task: asyncio.Task[Any]) -> None:
        self._background_tasks.discard(task)
        if not task.cancelled():
            task.exception()  # retrieved: the error handler had it, asyncio does not log it again

    async def _wait_background(self) -> None:
        """Wait until no background task of this loop is left (DEC-094), tasks started while waiting included, the
        calling task excepted; cancelled, it cancels them and waits for them before re-raising."""
        loop = asyncio.get_running_loop()
        own = asyncio.current_task()

        def pending() -> list[asyncio.Task[Any]]:
            return [task for task in self._background_tasks if task is not own and task.get_loop() is loop]

        try:
            while tasks := pending():
                await asyncio.wait(tasks)
        except asyncio.CancelledError:
            await self._cancel_background()
            raise

    async def _cancel_background(self) -> None:
        """Cancel the background tasks of this loop (the calling task excepted) and wait until none is left."""
        loop = asyncio.get_running_loop()
        own = asyncio.current_task()
        while tasks := [task for task in self._background_tasks if task is not own and task.get_loop() is loop]:
            for task in tasks:
                task.cancel()
            await asyncio.wait(tasks)

    async def _drain(self, pool: _AsyncWorkers) -> None:
        """Graceful shutdown: the handlers in flight and the albums held (DEC-089), then the background work; a
        second cancellation while either is awaited cancels the background tasks too (DEC-047)."""
        try:
            await self._flush_albums(pool)
        except asyncio.CancelledError:
            await self._cancel_background()
            raise
        await self._wait_background()

    async def _run_chain(self, update: Update, slot: ContextSlot) -> bool:
        """The middleware chain around :meth:`_handle`; exceptions propagate."""
        middlewares = tuple(self._middlewares)
        handled = False

        async def run(index: int) -> None:
            nonlocal handled
            if index == len(middlewares):
                handled = await self._handle(update, slot)
                return
            middleware, takes_ctx = middlewares[index]
            called: list[bool] = []

            async def call_next() -> None:
                _once(called, middleware)
                await run(index + 1)

            if takes_ctx:
                await middleware(update, call_next, await slot.aget())
            else:
                await middleware(update, call_next)

        await run(0)
        return handled

    async def _handle(self, update: Update, slot: ContextSlot) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        parts = (payload,) if slot.album is None else slot.album
        answers = admin_answers.set({})  # admin_only= asks once per dispatch (DEC-109)
        try:
            for handler in handlers:
                if await _passes(handler.checks, parts, slot):
                    break
            else:
                log_unmatched(update, kind)
                return False
        finally:
            admin_answers.reset(answers)
        slot.answer_matched = True  # a handler was chosen: its callback query is auto-answered if left (DEC-087)
        throttled = self._throttled(handler, kind, payload, update)
        if throttled is not None:
            notify = self._throttled_handler
            if throttled and notify is not None:  # throttled is True only with an on_throttled handler
                if self._throttled_takes_ctx:
                    await notify(payload, await slot.aget())
                else:
                    await notify(payload)
            return False
        if handler.takes_ctx:
            await handler.callback(payload, await slot.aget())
        else:
            await handler.callback(payload)
        return True
