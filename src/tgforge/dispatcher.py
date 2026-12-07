"""The handler registry and dispatch behind the generated ``on_<kind>`` decorators (DEC-041, DEC-052).

The decorators of ``tgforge._generated.handlers`` pass their kind and filters to ``_register``, which checks the filters
at once and returns the decorator that checks the handler and appends it to the handlers of its kind. ``_dispatch``
(awaited on ``AsyncBot``) runs the first handler of the update's kind whose filters all pass, with the payload, in
registration order. An update without a kind this version knows, or without a matching handler, is skipped with a
``DEBUG`` record on the ``tgforge.dispatcher`` logger.

Filters are built by ``tgforge.filters`` (DEC-053): a handler keeps its checks in check order and runs only if all of
them pass. Kinds of callables (DEC-052): ``Bot`` takes plain ``def`` handlers and ``func=`` filters; ``AsyncBot`` takes
``async def`` handlers and ``func=`` filters of either kind (an awaitable result is awaited). The wrong kind raises
``TypeError`` when the decorator runs, naming the callable.

``commands=`` needs the bot's usernames: ``_bot_usernames`` calls ``get_me()`` once, lazily, the first time a command
that names a bot (``/start@name``) has to be checked, and caches the answer for the life of the bot (DEC-054). A failed
call is not cached; the error propagates from the filter and the next such command tries again.

``admin_only=`` asks ``get_chat_member()`` through ``_is_chat_admin`` at every check that reaches it, with no cache, and
lets its errors propagate (DEC-057).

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
"""

from __future__ import annotations

import asyncio
import inspect
import logging
import threading
from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING, Any, ClassVar, Final, NamedTuple, TypeVar

from tgforge._generated.types import BotFullInfo, ChatMember, Update
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind, update_kind_payload
from tgforge.filters import Check, build_checks, is_async, qualified_name

if TYPE_CHECKING:
    from tgforge.router import Router

__all__: list[str] = []

_logger: Final = logging.getLogger(__name__)

_POSITIONAL: Final = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)

_ADMIN_STATUSES: Final = frozenset({"creator", "administrator"})
"""``ChatMember.status`` values that pass ``admin_only=`` (DEC-057)."""


_Middleware = TypeVar("_Middleware", bound=Callable[[Update, Callable[[], Any]], object])
"""A middleware: ``(update, call_next)``; ``call_next()`` returns ``None`` on ``Bot``, an awaitable on ``AsyncBot``."""


def _is_admin(member: ChatMember) -> bool:
    return member.status in _ADMIN_STATUSES


class _Handler(NamedTuple):
    """One registered handler with the checks of its filters, in check order (DEC-053)."""

    callback: Callable[[Any], Any]
    checks: tuple[Check, ...]


def _check_arity(handler: Callable[..., Any], payload: str) -> None:
    """A handler takes exactly one positional argument, the payload; other parameters must be optional keywords."""
    _check_positional(
        handler, 1, f"handler {qualified_name(handler)} must take exactly one positional argument, the {payload}"
    )


def _check_positional(function: Callable[..., Any], count: int, message: str) -> None:
    """``function`` takes exactly ``count`` positional arguments and no required keywords; ``TypeError`` otherwise."""
    try:
        signature = inspect.signature(function)
    except (TypeError, ValueError):  # no signature to read (some builtins): accepted as it is
        return
    parameters = list(signature.parameters.values())
    positional = [p for p in parameters if p.kind in _POSITIONAL]
    variadic = any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in parameters)
    required_keywords = [
        p.name for p in parameters if p.kind is inspect.Parameter.KEYWORD_ONLY and p.default is inspect.Parameter.empty
    ]
    if len(positional) != count or variadic or required_keywords:
        raise TypeError(f"{message}; its signature is {signature}")


class _Dispatcher:
    """The registry of handlers by kind, shared by both bots; :meth:`_dispatch` is defined per flavour."""

    _is_async: ClassVar[bool]

    def __init__(self) -> None:
        self._handlers: dict[str, list[_Handler]] = {}
        self._routers: set[Router] = set()  # every router included, nested ones too (DEC-058)
        self._usernames: frozenset[str] | None = None  # filled by the first _bot_usernames (DEC-054)
        self._middlewares: list[Callable[..., Any]] = []  # registration order, the first outermost (DEC-043)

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
        is a ``RuntimeError``. Not calling it skips the update. The first registered middleware is the outermost. On
        ``Bot`` it is a plain ``def``; on ``AsyncBot`` an ``async def`` that does ``await call_next()``. The wrong kind,
        or a function that does not take exactly two positional arguments, is a ``TypeError`` here. Returns the
        middleware unchanged.
        """
        if not callable(middleware):
            raise TypeError(f"middleware decorates a function, not {type(middleware).__name__}")
        self._check_kind(middleware, role="middleware")
        name = qualified_name(middleware)
        _check_positional(
            middleware, 2, f"middleware {name} must take exactly two positional arguments, update and call_next"
        )
        self._middlewares.append(middleware)
        return middleware

    def _register(self, kind: UpdateKind, /, **filters: Any) -> Callable[[Any], Any]:
        """Build the filters of ``kind`` now; return the decorator that checks and registers a handler (DEC-041)."""
        checks = build_checks(self, kind, filters)
        payload = UPDATE_KIND_TYPES[kind].__name__

        def register(handler: Callable[..., Any]) -> Callable[..., Any]:
            if not callable(handler):
                raise TypeError(f"on_{kind} decorates a function, not {type(handler).__name__}")
            self._check_kind(handler)
            _check_arity(handler, payload)
            self._handlers.setdefault(kind, []).append(_Handler(handler, checks))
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
        from tgforge.router import Router  # tgforge.router imports this module

        if not isinstance(router, Router):
            raise TypeError(f"include takes a Router, not {type(router).__name__}")
        tree = router._tree()
        if tree & self._routers:
            raise ValueError(f"{router!r} (or a router it includes) is already included into this bot")
        where = f" (included from {router!r})"
        added: list[tuple[str, _Handler]] = []
        for registration in router._registrations:
            self._check_kind(registration.handler, where)
            checks = build_checks(self, registration.kind, registration.filters)
            added.append((registration.kind, _Handler(registration.handler, checks)))
        for kind, handler in added:
            self._handlers.setdefault(kind, []).append(handler)
        self._routers |= tree
        router._close()

    def _candidates(self, update: Update) -> tuple[str, Any, list[_Handler]] | None:
        """``(kind, payload, handlers of the kind)`` of ``update``, or ``None`` (logged) for a kind-less update."""
        found = update_kind_payload(update)
        if found is None:
            _logger.debug("update %d has no kind known to this version, skipped", update.update_id)
            return None
        kind, payload = found
        return kind, payload, self._handlers.get(kind, [])


def _usernames_of(me: BotFullInfo) -> frozenset[str]:
    """The bot's usernames, lowercased: ``username`` and ``active_usernames`` (Telegram usernames ignore case)."""
    names = [me.username, *(me.active_usernames or ())]
    return frozenset(name.lower() for name in names if name)


def _unmatched(update: Update, kind: str) -> None:
    _logger.debug("update %d (%s) matched no handler, skipped", update.update_id, kind)


def _once(called: list[bool], middleware: Callable[..., Any]) -> None:
    """Mark a ``call_next`` as called; a second call is a ``RuntimeError`` naming the middleware it was given to."""
    if called:
        raise RuntimeError(f"call_next of middleware {qualified_name(middleware)} was called twice for one update")
    called.append(True)


def _sync_result(result: Any, what: str) -> Any:
    """``result`` of a call made by ``Bot``; an awaitable (a lambda returning a coroutine) is a ``TypeError``."""
    if inspect.isawaitable(result):
        close = getattr(result, "close", None)
        if callable(close):
            close()  # no "coroutine was never awaited" warning on top of the error
        raise TypeError(f"{what} returned an awaitable, but Bot never awaits; use plain def functions or AsyncBot")
    return result


class _SyncDispatcher(_Dispatcher):
    """Dispatch for :class:`tgforge.bot.Bot`: plain ``def`` handlers and filters."""

    _is_async: ClassVar[bool] = False

    def __init__(self) -> None:
        super().__init__()
        self._usernames_lock = threading.Lock()  # handlers run in a thread pool (DEC-047): one getMe for all

    def _bot_usernames(self) -> frozenset[str]:
        """The bot's lowercased usernames from one cached ``get_me()`` (DEC-054)."""
        if self._usernames is None:
            with self._usernames_lock:
                if self._usernames is None:
                    self._usernames = _usernames_of(self.get_me())  # type: ignore[attr-defined]  # Methods
        return self._usernames

    def _is_chat_admin(self, chat_id: int, user_id: int) -> bool:
        """The user is the creator or an administrator of the chat: one ``get_chat_member()`` (DEC-057)."""
        return _is_admin(self.get_chat_member(chat_id, user_id))  # type: ignore[attr-defined]  # Methods

    def _dispatch(self, update: Update) -> bool:
        """Pass ``update`` through the middleware to its first matching handler; ``True`` if a handler ran (DEC-043)."""
        middlewares = tuple(self._middlewares)
        handled = False

        def run(index: int) -> None:
            nonlocal handled
            if index == len(middlewares):
                handled = self._handle(update)
                return
            middleware, called = middlewares[index], []

            def call_next() -> None:
                _once(called, middleware)
                run(index + 1)

            _sync_result(middleware(update, call_next), f"middleware {qualified_name(middleware)}")

        run(0)
        return handled

    def _handle(self, update: Update) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        for handler in handlers:
            if not all(_sync_result(check.test(payload), check.name) for check in handler.checks):
                continue
            _sync_result(handler.callback(payload), f"handler {qualified_name(handler.callback)}")
            return True
        _unmatched(update, kind)
        return False


async def _passes(checks: tuple[Check, ...], payload: Any) -> bool:
    """All ``checks`` pass (``AsyncBot``): tried in order up to the first that fails, awaitable results awaited."""
    for check in checks:
        passed = check.test(payload)
        if inspect.isawaitable(passed):
            passed = await passed
        if not passed:
            return False
    return True


class _AsyncDispatcher(_Dispatcher):
    """Dispatch for :class:`tgforge.bot.AsyncBot`: ``async def`` handlers, ``func=`` of either kind."""

    _is_async: ClassVar[bool] = True

    def __init__(self) -> None:
        super().__init__()
        self._usernames_lock = asyncio.Lock()  # concurrent handler tasks (DEC-047): one getMe for all

    def _bot_usernames(self) -> frozenset[str] | Awaitable[frozenset[str]]:
        """The bot's lowercased usernames: the cached set, or an awaitable of the one ``get_me()`` (DEC-054)."""
        if self._usernames is not None:
            return self._usernames
        return self._fetch_usernames()

    async def _fetch_usernames(self) -> frozenset[str]:
        async with self._usernames_lock:
            if self._usernames is None:
                self._usernames = _usernames_of(await self.get_me())  # type: ignore[attr-defined]  # AsyncMethods
        return self._usernames

    async def _is_chat_admin(self, chat_id: int, user_id: int) -> bool:
        """The user is the creator or an administrator of the chat: one ``get_chat_member()`` (DEC-057)."""
        return _is_admin(await self.get_chat_member(chat_id, user_id))  # type: ignore[attr-defined]  # AsyncMethods

    async def _dispatch(self, update: Update) -> bool:
        """Pass ``update`` through the middleware to its first matching handler; ``True`` if a handler ran (DEC-043)."""
        middlewares = tuple(self._middlewares)
        handled = False

        async def run(index: int) -> None:
            nonlocal handled
            if index == len(middlewares):
                handled = await self._handle(update)
                return
            middleware, called = middlewares[index], []

            async def call_next() -> None:
                _once(called, middleware)
                await run(index + 1)

            await middleware(update, call_next)

        await run(0)
        return handled

    async def _handle(self, update: Update) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        for handler in handlers:
            if not await _passes(handler.checks, payload):
                continue
            await handler.callback(payload)
            return True
        _unmatched(update, kind)
        return False
