"""``Router``: a reusable set of handlers, added to a bot by ``bot.include(router)`` (DEC-041, DEC-058).

A router has the same ``on_<kind>`` decorators as the bots, with the same filters, and does not know whether it will
go into a ``Bot`` or an ``AsyncBot``::

    from tgforge.router import Router

    admin = Router()

    @admin.on_message(commands="ban", admin_only=True)
    def ban(message): ...

    bot.include(admin)

Filter values and the handler's arity (the payload, and optionally ``context``, DEC-067) are checked when the decorator
runs, as on a bot. The handler's kind (``def`` or
``async def``) and an ``async def`` ``func=`` are checked when the router is included into a bot, before any update is
dispatched. ``bot.include(router)`` places the router's handlers at the point of the call; ``router.include(other)``
places ``other``'s handlers at that point of ``router``, so nested routers keep one registration order. Including a
router twice into one bot (directly or through another router) or into itself (a cycle) raises ``ValueError``. An
included router is closed: registering on it, or including into it, raises ``RuntimeError``, so a handler can never be
silently missing from a bot that included the router earlier.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any, NamedTuple

from tgforge._generated.handlers import RouterHandlers
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind
from tgforge.dispatcher import _check_arity
from tgforge.filters import build_checks

__all__ = ["Router"]


class _Registration(NamedTuple):
    """A handler of a router with the filter arguments of its decorator; built into checks by the bot (DEC-058)."""

    kind: UpdateKind
    filters: dict[str, Any]
    handler: Callable[..., Any]


class _AnyFlavour:
    """The owner a router checks filter values with: both kinds of ``func=`` pass, the bot checks them at include."""

    _is_async = True

    def _bot_usernames(self) -> frozenset[str] | Awaitable[frozenset[str]]:  # pragma: no cover - checks are not run
        raise RuntimeError("a router's filters run only on the bot that includes it")

    def _is_chat_admin(self, chat_id: int, user_id: int) -> bool | Awaitable[bool]:  # pragma: no cover - as above
        raise RuntimeError("a router's filters run only on the bot that includes it")


_ANY_FLAVOUR = _AnyFlavour()


class Router(RouterHandlers):
    """A set of handlers for ``bot.include(router)``, with the same ``on_<kind>`` decorators as the bots (DEC-058).

    Handlers may be plain ``def`` (for ``Bot``) or ``async def`` (for ``AsyncBot``); the bot checks their kind when it
    includes the router. A router can include other routers and be included into several bots, but only once into
    each; once included it takes no new handlers.
    """

    def __init__(self) -> None:
        self._registrations: list[_Registration] = []  # own and included handlers, in order
        self._routers: set[Router] = set()  # every router included here, nested ones too
        self._closed = False

    def __repr__(self) -> str:
        return f"<Router with {len(self._registrations)} handlers>"

    def _register(self, kind: UpdateKind, /, **filters: Any) -> Callable[[Any], Any]:
        """Check the filter values now; return the decorator that checks the handler's arity and records it."""
        self._check_open()
        build_checks(_ANY_FLAVOUR, kind, filters)
        payload = UPDATE_KIND_TYPES[kind].__name__

        def register(handler: Callable[..., Any]) -> Callable[..., Any]:
            if not callable(handler):
                raise TypeError(f"on_{kind} decorates a function, not {type(handler).__name__}")
            _check_arity(handler, payload)
            self._check_open()
            self._registrations.append(_Registration(kind, dict(filters), handler))
            return handler

        return register

    def include(self, router: Router, /) -> None:
        """Add the handlers of ``router`` (and of the routers it includes) here, in their order (DEC-058).

        They are tried as if they were registered at this point of this router. Including this router itself, or a
        router that includes it, is a cycle (``ValueError``); so is a router already in this one, directly or inside
        another router. ``router`` takes no new handlers afterwards; neither does this router once it is included.
        """
        if not isinstance(router, Router):
            raise TypeError(f"include takes a Router, not {type(router).__name__}")
        tree = router._tree()
        if self in tree:
            raise ValueError(f"including {router!r} into {self!r} would make a cycle")
        self._check_open()
        if tree & self._routers:
            raise ValueError(f"{router!r} (or a router it includes) is already included into {self!r}")
        self._registrations.extend(router._registrations)
        self._routers |= tree
        router._close()

    def _tree(self) -> set[Router]:
        """This router and every router included into it."""
        return {self, *self._routers}

    def _close(self) -> None:
        self._closed = True

    def _check_open(self) -> None:
        if self._closed:
            raise RuntimeError(
                f"{self!r} is already included and takes no new handlers; register handlers and include routers "
                "before including it"
            )
