"""The handler registry and dispatch behind the generated ``on_<kind>`` decorators (DEC-041, DEC-052).

The decorators of ``tgforge._generated.handlers`` pass their kind and filters to ``_register``, which checks the filters
at once and returns the decorator that checks the handler and appends it to the handlers of its kind. ``_dispatch``
(awaited on ``AsyncBot``) runs the first handler of the update's kind whose filters all pass, with the payload, in
registration order. An update without a kind this version knows, or without a matching handler, is skipped with a
``DEBUG`` record on the ``tgforge.dispatcher`` logger.

The logic below that does no I/O (the registry and its checks, context building, album grouping, the update-id window,
the polling offset and backoff, the logging) is in :mod:`tgforge._core`, shared by both flavours (DEC-162); running an
update (the middleware chain, the filters, the handler, the error handler, the write-back, the auto-answer,
``process_update``) is written once in ``tgforge._async.dispatch`` and generated into ``tgforge._sync.dispatch``
(DEC-181); polling, the webhook server, their workers, the album timer, background work and the shutdown are written
once in ``tgforge._async.receiving`` and generated into ``tgforge._sync.receiving`` (DEC-182, DEC-183); this module
keeps the public signature of ``run_in_background``, per flavour.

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
the ``Workers`` of the ``tgforge._io`` pair, daemon threads on ``Bot``, tasks bounded by a semaphore on ``AsyncBot``.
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
from collections.abc import Callable, Coroutine
from concurrent.futures import Future
from typing import Any, ClassVar, ParamSpec, TypeVar

from tgforge._async.receiving import AsyncReceiver
from tgforge._core.log import which
from tgforge._generated.types import Update
from tgforge._sync.receiving import Receiver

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


_P = ParamSpec("_P")
_T = TypeVar("_T")


class SyncDispatcher(Receiver):
    """Dispatch for :class:`tgforge.bot.Bot`: plain ``def`` handlers and filters."""

    _is_async: ClassVar[bool] = False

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
        return self._background_tasks.start(function, args, kwargs, *self._background_report(function))


class AsyncDispatcher(AsyncReceiver):
    """Dispatch for :class:`tgforge.bot.AsyncBot`: ``async def`` handlers, ``func=`` of either kind."""

    _is_async: ClassVar[bool] = True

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
        return self._background_tasks.start(function, args, kwargs, *self._background_report(function))
