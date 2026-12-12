"""``DispatcherCore``: the base of ``SyncDispatcher`` / ``AsyncDispatcher`` with everything they share that does no
I/O (DEC-162): the handler registry and the registration checks (DEC-041, DEC-043, DEC-044, DEC-058, DEC-093), the
options of ``run_polling`` / ``run_webhook`` and the running check (DEC-062, DEC-065, DEC-170), the polling pauses'
lengths, album collection (DEC-089), the work of a batch and of a webhook body (DEC-060, DEC-064), the update-id window
(DEC-168), the callback tracking of the auto-answer (DEC-166), and the skipped-update and error logging (DEC-044,
DEC-060). What waits or runs handlers is in ``tgforge._async.dispatch`` (written once, DEC-181) and per flavour in
:mod:`tgforge.dispatcher`.
"""

from __future__ import annotations

import functools
import logging
import threading
from collections.abc import Awaitable, Callable, Iterator, Sequence
from typing import TYPE_CHECKING, Any, ClassVar, TypeVar

import msgspec

from tgforge._checks import is_instance, is_int
from tgforge._core import albums as albums_core
from tgforge._core.albums import ALBUM_KINDS, Albums, album_update
from tgforge._core.context import payload_state_key_parts
from tgforge._core.health import check_health_options
from tgforge._core.log import TRACEBACK_FORMATTER, logger, which
from tgforge._core.receiving import (
    HEALTH_WINDOW_FACTOR,
    MAX_POLLING_DELAY,
    POLLING_TIMEOUT,
    RETRIED_POLLING_ERRORS,
    backoff,
    check_window,
    next_offset,
)
from tgforge._core.registry import Handler, Wrapper, check_arity, make_handler, takes_context
from tgforge._core.updates import SeenUpdates, undecodable
from tgforge._generated.errors import TooManyRequests
from tgforge._generated.types import BotFullInfo, Message, Update
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind, update_kind_payload
from tgforge.context import Context
from tgforge.filters import Owner, build_checks, is_async, qualified_name
from tgforge.health import HealthStatus, PollHealth
from tgforge.state._record import state_key
from tgforge.transport import redact_exception, redact_token

if TYPE_CHECKING:
    from tgforge._core.context import ContextSlot
    from tgforge.dispatcher import UndecodableUpdate
    from tgforge.router import Router

__all__ = ["DispatcherCore"]


_Middleware = TypeVar(
    "_Middleware",
    bound=Callable[[Update, Callable[[], Any]], object] | Callable[[Update, Callable[[], Any], Context[Any]], object],
)
"""A middleware: ``(update, call_next)`` or ``(update, call_next, context)`` (DEC-067); ``call_next()`` returns ``None``
on ``Bot``, an awaitable on ``AsyncBot``."""

_ErrorHandler = TypeVar(
    "_ErrorHandler",
    bound=Callable[[Exception, "Update | None"], object]
    | Callable[[Exception, "Update | None", "Context[Any] | None"], object],
)
"""An error handler: ``(error, update)`` or ``(error, update, context)`` (DEC-067); ``update`` and ``context`` are
``None`` only for an :class:`UndecodableUpdate` without id and for an error of ``run_in_background`` work (DEC-094)."""

_ThrottledHandler = TypeVar("_ThrottledHandler", bound=Callable[[Any], object] | Callable[[Any, Context[Any]], object])
"""The ``on_throttled`` handler: ``(payload)`` or ``(payload, context)``, like a handler (DEC-067, DEC-093)."""


class DispatcherCore:
    """The registry of handlers by kind, shared by both bots; :meth:`_dispatch` is defined per flavour."""

    _is_async: ClassVar[bool]

    # Set by BotCore, which comes first in the bots' MRO (DEC-024); declared for the type checker (DEC-124).
    _bot_id: int
    _token: str
    _auto_answer_callbacks: bool
    _collect_albums: bool

    if TYPE_CHECKING:  # defined by BotCore (DEC-024), or per flavour below

        def _expect_answer(self, query_id: str) -> None: ...

        def _take_answer(self, query_id: str) -> bool: ...

        def _decode_update(
            self, raw: bytes | msgspec.Raw, body: object, where: str, done: str
        ) -> tuple[Update | None, UndecodableUpdate | None]: ...

        def _undecodable_update(
            self, error: Exception, update_id: int | None, payload: Any, where: str, done: str
        ) -> tuple[Update | None, UndecodableUpdate]: ...

        def _receive(self, update: Update) -> object: ...

        def _ensure_album_timer(self) -> None: ...

        def _report(
            self, error: Exception, update: Update | None, slot: ContextSlot | None = None, source: str | None = None
        ) -> object: ...

    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = {}
        self._routers: set[Router] = set()  # every router included, nested ones too (DEC-058)
        self._me: BotFullInfo | None = None  # the one get_me() of _bot_me, cached (DEC-054, DEC-110)
        self._usernames: frozenset[str] | None = None  # filled by the first _bot_usernames (DEC-054)
        self._middlewares: list[Wrapper] = []  # registration order, the first outermost (DEC-043)
        self._error_handler: Callable[..., Any] | None = None  # set once by on_error (DEC-044)
        self._error_takes_ctx = False  # the error handler declared context (DEC-067)
        self._throttled_handler: Callable[..., Any] | None = None  # set once by on_throttled (DEC-093)
        self._throttled_takes_ctx = False
        self._polling = False  # run_polling is running (DEC-046)
        # the check "neither runs" and setting _polling / _webhook, as one step (DEC-170)
        self._receiving_lock = threading.Lock()
        self._poll_health = PollHealth()  # where polling stands, for health() (DEC-152)
        self._health_address: tuple[str, int] | None = None  # where the health endpoint listens (tests read it)
        self._webhook = False  # run_webhook is running (DEC-065)
        self._webhook_address: tuple[str, int] | None = None  # where run_webhook listens, once bound (tests read it)
        self._albums = Albums()  # album parts held until their flush (DEC-089)
        self._seen_updates = SeenUpdates()  # the update ids process_update took, for updates sent again (DEC-168)
        # where the timer hands a flushed album: the workers' submit while run_polling / run_webhook runs, else None
        self._album_sink: Callable[[Callable[[], Any]], Any] | None = None

    def _bot_usernames(self) -> frozenset[str] | Awaitable[frozenset[str]]:
        """The bot's lowercased usernames from one cached ``get_me()`` (DEC-054); per flavour."""
        raise NotImplementedError

    def _is_chat_admin(self, chat_id: int, user_id: int) -> bool | Awaitable[bool]:
        """The user is the creator or an administrator of the chat (DEC-057); per flavour."""
        raise NotImplementedError

    def _filter_owner(self) -> Owner:
        """What the filters of this bot may ask of it (DEC-124)."""
        return Owner(type(self).__name__, self._is_async, self._bot_usernames, self._is_chat_admin)

    def _check_kind(self, handler: Callable[..., Any], where: str = "", role: str = "handler") -> None:
        """``handler`` is of the kind this bot takes (DEC-041); ``where`` names its router in the error."""
        if self._is_async and not is_async(handler):
            raise TypeError(
                f"{role} {qualified_name(handler)}{where} is a plain def, but AsyncBot takes async def {role}s; "
                "make it an async def or use Bot"
            )
        if not self._is_async and is_async(handler):
            raise TypeError(
                f"{role} {qualified_name(handler)}{where} is an async def, but Bot takes plain def {role}s; "
                "make it a plain def or use AsyncBot"
            )

    def middleware(self, middleware: _Middleware, /) -> _Middleware:
        """Register a middleware that wraps the handling of every update (DEC-043); use as ``@bot.middleware``.

        It is called with ``(update, call_next)`` for every update, those of a kind this version does not know and
        those no handler matches included. ``call_next()`` runs the next middleware or, after the last one, the first
        matching handler; it takes no arguments and returns ``None``, and calling it a second time for the same update
        is a ``RuntimeError``. Not calling it skips the update. The first registered middleware is the outermost. A
        middleware that declares a third positional parameter gets ``context``, the :class:`~tgforge.context.Context` of
        the update, the same object the handler and the error handler get (DEC-067). On ``Bot`` it is a plain ``def``;
        on ``AsyncBot`` an ``async def`` that does ``await call_next()``. The wrong kind, or a function that does not
        take two or three positional arguments (the third without a default), is a ``TypeError`` here. Returns the
        middleware unchanged.
        """
        if not callable(middleware):
            raise TypeError(f"middleware decorates a function, not {type(middleware).__name__}")
        self._check_kind(middleware, role="middleware")
        name = qualified_name(middleware)
        takes_ctx = takes_context(
            middleware,
            2,
            f"middleware {name} must take two positional arguments, update and call_next, or three, update, "
            "call_next and ctx",
        )
        self._middlewares.append(Wrapper(middleware, takes_ctx))
        return middleware

    def on_error(self, handler: _ErrorHandler, /) -> _ErrorHandler:
        """Register the error handler (DEC-044); use as ``@bot.on_error``.

        It is called with ``(error, update)`` for an ``Exception`` escaping a middleware, a filter (such as the
        ``get_me()`` of ``commands=`` or the ``get_chat_member()`` of ``admin_only=``) or a handler, and with an
        :class:`~tgforge.errors.UndecodableUpdate` for an update that could not be decoded (``update`` is then the
        kind-less ``Update(update_id=…)``, or ``None`` when its ``update_id`` could not be read either), and with
        ``update=None`` for an ``Exception`` raised by work of :meth:`run_in_background` (DEC-094). Dispatching
        continues with the next update afterwards. Without an error handler, the error is logged with its traceback on
        the ``tgforge.dispatcher`` logger. An exception the error handler raises is logged and contained.
        ``KeyboardInterrupt`` and other ``BaseException`` that are not an ``Exception`` are never caught.

        A third positional parameter gets ``context``, the :class:`~tgforge.context.Context` of the update (the one its
        middleware and handler got), or ``None`` when there is no update (DEC-067), background work included.

        On ``Bot`` it is a plain ``def``, on ``AsyncBot`` an ``async def``. The wrong kind, a function that does not
        take two or three positional arguments (the third without a default), or a second error handler on the same
        bot is an error here. Returns the handler unchanged.
        """
        if not callable(handler):
            raise TypeError(f"on_error decorates a function, not {type(handler).__name__}")
        self._check_kind(handler, role="error handler")
        name = qualified_name(handler)
        takes_ctx = takes_context(
            handler,
            2,
            f"error handler {name} must take two positional arguments, error and update, or three, error, update "
            "and ctx",
        )
        if self._error_handler is not None:
            raise ValueError(
                f"error handler {qualified_name(self._error_handler)} is already registered; a bot has one error "
                f"handler, so {name} would replace it (use isinstance inside one handler to tell errors apart)"
            )
        self._error_handler = handler
        self._error_takes_ctx = takes_ctx
        return handler

    def on_throttled(self, handler: _ThrottledHandler, /) -> _ThrottledHandler:
        """Register the handler of throttled updates (DEC-093); use as ``@bot.on_throttled``.

        A handler with ``throttle=N`` runs at most once per ``N`` seconds for each user in each chat; an update that
        passed its other filters inside that window is skipped, and no other handler is tried. The first such update of
        each window is passed here, like to a handler: the payload (a ``Message``, a ``CallbackQuery``, ...) and, when a
        second positional parameter is declared, ``context`` (DEC-067); later ones in that window are dropped silently,
        so a "slow down" reply is sent once, not for every message. An exception it raises goes to the error handler.
        Without it, throttled updates are dropped silently and ``run_polling`` / ``run_webhook`` log a warning at
        start::

            @bot.on_message(commands="report", throttle=30)
            def report(message): ...

            @bot.on_throttled
            def slow_down(message):
                bot.reply_to(message, "Not so fast, try again in a moment")

        One per bot, for every handler and kind (a router has none). On ``Bot`` it is a plain ``def``, on ``AsyncBot``
        an ``async def``. The wrong kind, a function that does not take one or two positional arguments (the second
        without a default), or a second one on the same bot is an error here. Returns the handler unchanged.
        """
        if not callable(handler):
            raise TypeError(f"on_throttled decorates a function, not {type(handler).__name__}")
        self._check_kind(handler, role="throttled handler")
        name = qualified_name(handler)
        takes_ctx = takes_context(
            handler,
            1,
            f"throttled handler {name} must take one positional argument, the payload, or two, the payload and ctx",
        )
        if self._throttled_handler is not None:
            raise ValueError(
                f"throttled handler {qualified_name(self._throttled_handler)} is already registered; a bot has one, so "
                f"{name} would replace it (use isinstance on the payload inside one handler to tell kinds apart)"
            )
        self._throttled_handler = handler
        self._throttled_takes_ctx = takes_ctx
        return handler

    def _throttled(self, handler: Handler, kind: UpdateKind, payload: Any, update: Update) -> bool | None:
        """Whether the matched ``handler`` is throttled for ``update`` (DEC-093): ``None`` when it runs, ``True`` when
        the update goes to ``on_throttled``, ``False`` when it is dropped silently."""
        if handler.throttle is None:
            return None
        parts = payload_state_key_parts(kind, payload)
        if parts is None:  # no author in a chat: nobody to throttle
            return None
        verdict = handler.throttle.hit(state_key(self._bot_id, *parts))
        if verdict == "run":
            return None
        logger.debug(
            "update %d (%s) throttled by handler %s, skipped",
            update.update_id,
            kind,
            qualified_name(handler.callback),
        )
        return verdict == "notify" and self._throttled_handler is not None

    def _warn_unhandled_throttle(self) -> None:
        """One ``WARNING`` at the start of ``run_polling`` / ``run_webhook`` when ``throttle=`` drops updates with no
        ``on_throttled`` to tell (DEC-093)."""
        if self._throttled_handler is not None:
            return
        names = [
            qualified_name(handler.callback)
            for handlers in self._handlers.values()
            for handler in handlers
            if handler.throttle is not None
        ]
        if names:
            logger.warning(
                "throttle= is used by %s, but the bot has no @bot.on_throttled handler: throttled updates are "
                "dropped silently",
                ", ".join(names),
            )

    def _log_error(self, error: Exception, update: Update | None, source: str | None = None) -> None:
        """The default report of an error (DEC-044): its traceback at ``ERROR``, token redacted (DEC-032).

        An :class:`UndecodableUpdate` is not logged again: its decoding step already wrote the ``WARNING`` of DEC-029.
        """
        from tgforge.dispatcher import UndecodableUpdate  # defined in the public module, which imports this one

        if isinstance(error, UndecodableUpdate):
            return
        where = which(update) if source is None else source
        self._log_redacted("%s raised %s; dispatching continues", where, type(error).__name__, error=error)

    def _log_failed_error_handler(
        self, failure: Exception, error: Exception, update: Update | None, source: str | None = None
    ) -> None:
        """An exception raised by the error handler itself: logged with its traceback and contained (DEC-044)."""
        redact_exception(error, self._token)
        self._log_redacted(
            "error handler %s raised %s while handling %s of %s; dispatching continues",
            qualified_name(self._error_handler),
            type(failure).__name__,
            type(error).__name__,
            which(update) if source is None else source,
            error=failure,
        )

    def _log_redacted(self, message: str, *args: object, error: BaseException) -> None:
        """Log ``message`` at ``ERROR`` with ``error``'s traceback, the token removed from both (DEC-032, DEC-060).

        The exception (its chain and groups included) is redacted in place for handlers that format it themselves;
        ``exc_text``, which ``logging.Formatter`` uses instead of formatting ``exc_info`` again, is pre-filled with the
        redacted traceback, which also covers what cannot be changed in place (an exception group's own message).
        """
        if not logger.isEnabledFor(logging.ERROR):
            return
        token: str = self._token
        redact_exception(error, token)
        exc_info = (type(error), error, error.__traceback__)
        filename, line, function, _ = logger.findCaller(stacklevel=2)
        record = logger.makeRecord(logger.name, logging.ERROR, filename, line, message, args, exc_info, function)
        record.exc_text = redact_token(TRACEBACK_FORMATTER.formatException(exc_info), token)
        logger.handle(record)

    def _track_answer(self, update: Update, slot: ContextSlot) -> None:
        """With ``auto_answer_callbacks=True`` a ``callback_query`` update is tracked from the start of its dispatch,
        before the middleware and the filters, so an answer from any of them counts (DEC-087, DEC-166)."""
        query = update.callback_query
        if query is not None and self._auto_answer_callbacks:
            slot.answer_query = query.id
            self._expect_answer(query.id)

    def _unanswered(self, slot: ContextSlot) -> str | None:
        """The id of the update's callback query to auto-answer: tracked, matched by a handler and not answered during
        the update; tracking stops here in every case."""
        query_id, slot.answer_query = slot.answer_query, None
        if query_id is None or self._take_answer(query_id) or not slot.answer_matched:
            return None
        return query_id

    def _log_failed_answer(self, error: Exception, query_id: str, update: Update) -> None:
        """A failed auto-answer: a ``WARNING``, token redacted; never raised or sent to the error handler (DEC-087)."""
        logger.warning(
            "auto-answer of callback query %s of %s failed with %s: %s; dispatching continues",
            query_id,
            which(update),
            type(error).__name__,
            redact_token(str(error), self._token),
        )

    def _register(self, kind: UpdateKind, /, **filters: Any) -> Callable[[Any], Any]:
        """Build the filters of ``kind`` now; return the decorator that checks and registers a handler (DEC-041)."""
        checks = build_checks(self._filter_owner(), kind, filters)
        payload = UPDATE_KIND_TYPES[kind].__name__

        def register(handler: Callable[..., Any]) -> Callable[..., Any]:
            if not callable(handler):
                raise TypeError(f"on_{kind} decorates a function, not {type(handler).__name__}")
            self._check_kind(handler)
            takes_ctx = check_arity(handler, payload)
            self._handlers.setdefault(kind, []).append(make_handler(handler, checks, takes_ctx))
            return handler

        return register

    def include(self, router: Router, /) -> None:
        """Add the handlers of ``router`` (and of the routers it includes) here, in their order (DEC-058).

        They are tried as if they were registered at this point: after the bot's handlers registered before the call,
        before those registered after it. Each handler and ``func=`` must be of the kind this bot takes (a ``TypeError``
        naming it otherwise, and nothing is added); a router that is already in this bot, directly or inside another
        router, is a ``ValueError``. The same router may be included into several bots. Once included, the router takes
        no new handlers.
        """
        from tgforge.router import Router  # on use, as before the split (DEC-162): the dispatcher loads without it

        if not is_instance(router, Router):
            raise TypeError(f"include takes a Router, not {type(router).__name__}")
        tree = router._tree()  # pyright: ignore[reportPrivateUsage]  # include (DEC-058)
        if tree & self._routers:
            raise ValueError(f"{router!r} (or a router it includes) is already included into this bot")
        where = f" (included from {router!r})"
        added: list[tuple[str, Handler]] = []
        for registration in router._registrations:  # pyright: ignore[reportPrivateUsage]  # include (DEC-058)
            self._check_kind(registration.handler, where)
            checks = build_checks(self._filter_owner(), registration.kind, registration.filters)
            takes_ctx = check_arity(registration.handler, UPDATE_KIND_TYPES[registration.kind].__name__)
            added.append((registration.kind, make_handler(registration.handler, checks, takes_ctx)))
        for kind, handler in added:
            self._handlers.setdefault(kind, []).append(handler)
        self._routers |= tree
        router._close()  # pyright: ignore[reportPrivateUsage]  # include (DEC-058)

    def _candidates(self, update: Update) -> tuple[UpdateKind, Any, list[Handler]] | None:
        """``(kind, payload, handlers of the kind)`` of ``update``, or ``None`` (logged) for a kind-less update."""
        found = update_kind_payload(update)
        if found is None:
            logger.debug("update %d has no kind known to this version, skipped", update.update_id)
            return None
        kind, payload = found
        return kind, payload, self._handlers.get(kind, [])

    def health(self, *, window: float | None = None) -> HealthStatus:
        """The health of long polling now (DEC-152): a plain method on both bots, never awaited, callable from any
        thread (a health check, a watchdog, a handler)::

            status = bot.health()
            if not status.healthy:
                print("stale for", status.age, "s; polling:", status.running)

        ``running`` is true while :meth:`run_polling` is in its loop, false after :meth:`stop_polling` or once polling
        ends on an error (``Unauthorized``, ``Conflict``); ``last_poll_at`` (UTC) and ``age`` (seconds, monotonic) are
        those of the last ``getUpdates`` it got an answer to, an empty batch too, ``None`` before the first; a failed or
        retried one does not count. ``healthy`` is ``running`` and ``age`` at most ``window`` seconds. The default
        window is twice the long-poll ``timeout`` plus the 30 s backoff cap (80 s with ``timeout=10``), so a flaky
        network that heals within a couple of backoff pauses never reports unhealthy; a window shorter than ``timeout``
        plus 30 s would flap. Fetching waits while every worker is busy, so handlers holding all of them make the bot
        unhealthy too, as it takes no updates then.
        """
        if window is None:
            timeout = self._poll_health.timeout
            window = HEALTH_WINDOW_FACTOR * ((POLLING_TIMEOUT if timeout is None else timeout) + MAX_POLLING_DELAY)
        else:
            check_window(window, "window")
        return self._poll_health.status(float(window))

    def _health_options(self, port: int | None, host: str, window: float | None) -> Callable[[], HealthStatus] | None:
        """Check ``run_polling``'s health endpoint options; what the endpoint answers from, ``None`` when it is off."""
        check_health_options(port, host)
        if window is not None:
            check_window(window, "health_window")
        if port is None:
            return None
        return functools.partial(self.health, window=window)

    def _polling_options(self, timeout: int, allowed_updates: Sequence[str] | None, workers: int) -> list[str]:
        """Check ``run_polling``'s options; the ``allowed_updates`` to send: given, or computed (DEC-046, DEC-062).

        Computed, it is every kind that has a handler (routers included), in the order of the ``Update`` fields; with no
        handler at all it is ``[]``, which Telegram reads as its default set of kinds.
        """
        if not is_int(timeout) or timeout < 0:
            raise ValueError(f"timeout must be an int number of seconds >= 0, not {timeout!r}")
        return self._receiving_options(allowed_updates, workers)

    def _receiving_options(self, allowed_updates: Sequence[str] | None, workers: int) -> list[str]:
        """Check the options ``run_polling`` and ``run_webhook`` share; the ``allowed_updates`` to send (DEC-046).

        Called once at their start, it also logs the warning of ``throttle=`` without ``on_throttled`` (DEC-093)."""
        if not is_int(workers) or workers < 1:
            raise ValueError(f"workers must be an int >= 1, not {workers!r}")
        self._check_not_receiving()  # early, before the throttle warning; _start_receiving checks again under its lock
        if allowed_updates is None:
            kinds = [kind for kind in UPDATE_KIND_TYPES if self._handlers.get(kind)]
        else:
            given = None if isinstance(allowed_updates, (str, bytes)) else list(allowed_updates)  # read once
            if given is None or not all(is_instance(kind, str) for kind in given):
                raise TypeError(
                    f"allowed_updates must be a list of update kinds such as ['message'], not {allowed_updates!r}"
                )
            kinds = given
        self._warn_unhandled_throttle()
        return kinds

    def _check_not_receiving(self) -> None:
        """The ``RuntimeError`` of a second ``run_polling`` / ``run_webhook`` while one runs (DEC-062, DEC-065)."""
        if self._polling:
            raise RuntimeError("run_polling is already running on this bot; call stop_polling() first")
        if self._webhook:
            raise RuntimeError("run_webhook is already running on this bot; call stop_webhook() first")

    def _start_receiving(self, webhook: bool, prepare: Callable[[], None]) -> None:
        """Mark ``run_webhook`` (``webhook``) or ``run_polling`` as running unless one runs, as one step (DEC-170).

        Under ``_receiving_lock`` (two threads) and with no ``await`` (two tasks): the check, ``prepare()`` (the run's
        stop event, so a ``stop_*()`` once the flag is seen is never lost), then the flag. Called before the health
        server or the webhook port is bound; the caller clears the flag in a ``finally`` right after.
        """
        with self._receiving_lock:
            self._check_not_receiving()
            prepare()
            if webhook:
                self._webhook = True
            else:
                self._polling = True

    def _polling_delay(self, error: Exception, failures: int) -> float | None:
        """The pause before polling again after ``error``, the ``failures``-th in a row; ``None`` to raise it.

        ``TooManyRequests`` waits exactly its ``retry_after``; the other retried failures wait 1 s doubled per failure
        in a row, at most 30 s. Each retry is logged as a warning on ``tgforge.dispatcher``, token redacted.
        """
        if not isinstance(error, RETRIED_POLLING_ERRORS):
            return None
        if isinstance(error, TooManyRequests) and error.retry_after is not None:
            delay = float(error.retry_after)
        else:
            delay = backoff(failures)
        logger.warning(
            "getUpdates failed (%s: %s); polling again in %.1f s",
            type(error).__name__,
            redact_token(str(error), self._token),
            delay,
        )
        return delay

    @staticmethod
    def _stalled_delay(updates: list[Update], offset: int | None, failures: int) -> float | None:
        """The pause after a non-empty batch that did not move ``offset``, the ``failures``-th failure in a row;
        ``None`` when the batch was empty or the offset moved (DEC-062).

        Only updates whose ``update_id`` could not be read (DEC-029) leave a batch without moving the offset; polling
        again at once would fetch them again in a tight loop, so the usual backoff pause is taken.
        """
        if not (updates or undecodable(updates)) or next_offset(updates, offset) != offset:
            return None
        delay = backoff(failures)
        logger.warning("getUpdates returned only updates without a readable update_id; polling again in %.1f s", delay)
        return delay

    def _collect(self, update: Update) -> list[tuple[Update, list[Message] | None]]:
        """What to dispatch now for a received ``update`` (DEC-089): ``[(update, None)]``, or for an album part
        nothing while its album waits, else each album the part completed, as ``(first part's update, parts)``."""
        if not self._collect_albums:
            return [(update, None)]
        albums = self._albums
        found = update_kind_payload(update)
        part: tuple[str, Message, str] | None = None  # (kind, message, media_group_id) of an album part
        if found is not None and found[0] in ALBUM_KINDS:
            kind, message = found
            if isinstance(message, Message) and message.media_group_id is not None:  # an ALBUM_KINDS payload is one
                part = (kind, message, message.media_group_id)
        if part is None and not albums.pending:  # the common case: no lock taken
            return [(update, None)]
        with albums.condition:
            # Albums already overdue go first: their timer may be gone with a short-lived event loop (DEC-109).
            ready = albums.due(albums_core.album_clock())
            if part is not None:
                kind, message, group = part
                ready += albums.add((kind, message.chat.id, group), update, message, albums_core.album_clock())
                if albums.pending:
                    self._ensure_album_timer()
        work: list[tuple[Update, list[Message] | None]] = [album_update(parts) for parts in ready]
        if part is None:
            work.append((update, None))
        else:
            logger.debug("update %d is a part of album %s, held", update.update_id, part[2])
        return work

    def _batch_work(self, updates: list[Update]) -> Iterator[tuple[int | None, Callable[[], Any]]]:
        """The work of a ``getUpdates`` batch in order: ``(update_id, dispatch)`` per update, then
        ``(None, report)`` per undecodable update (DEC-060). Calls return ``None`` on ``Bot``, a coroutine on
        ``AsyncBot``.
        """
        dispatch: Callable[[Update], Any] = self._receive
        report: Callable[..., Any] = self._report
        for update in updates:
            yield update.update_id, functools.partial(dispatch, update)
        for error in undecodable(updates):
            yield None, functools.partial(report, error, error.update)

    def _webhook_update(
        self, data: bytes | bytearray | str | dict[str, Any] | Update
    ) -> tuple[Update | None, UndecodableUpdate | None]:
        """The update of ``process_update``'s ``data`` (DEC-064): ``(update, None)``, or for a body that fails to decode
        ``(kind-less update or None, UndecodableUpdate)``, decoded and logged like a ``getUpdates`` entry (DEC-029)."""
        if isinstance(data, Update):
            return data, None
        if isinstance(data, (bytes, bytearray)):
            raw = bytes(data)
        elif isinstance(data, str):
            raw = data.encode("utf-8", "surrogatepass")  # a lone surrogate fails to decode below, as invalid JSON
        elif is_instance(data, dict):
            try:
                raw = msgspec.json.encode(data)
            except (TypeError, ValueError, msgspec.EncodeError) as error:
                # Not JSON data: an object msgspec cannot encode, a str with a lone surrogate (UnicodeEncodeError).
                update_id = data.get("update_id")
                if isinstance(update_id, bool) or not isinstance(update_id, int):
                    update_id = None
                return self._undecodable_update(error, update_id, data, "process_update", "dispatched")
        else:
            raise TypeError(
                "process_update takes the request body as bytes or str, the decoded JSON as a dict, or an Update, "
                f"not {type(data).__name__}"
            )
        return self._decode_update(raw, data, "process_update", "dispatched")

    def _sent_again(self, update: Update | None) -> bool:
        """``process_update`` took an update with this ``update_id`` before (DEC-168): Telegram sent it again (its 200
        was lost, or an album part came back after its album was dispatched); a ``DEBUG`` record, nothing dispatched.
        An update without a readable ``update_id`` is never taken for one sent again."""
        if update is None or self._seen_updates.take(update.update_id):
            return False
        logger.debug("update %d was received before, skipped (sent again)", update.update_id)
        return True

    def _confirm_failed(self, error: Exception, offset: int) -> None:
        """The last ``getUpdates`` of a shutdown failed: a warning, nothing raised (DEC-063)."""
        logger.warning(
            "could not confirm the handled updates with getUpdates(offset=%d) (%s: %s); they may be delivered again",
            offset,
            type(error).__name__,
            redact_token(str(error), self._token),
        )
