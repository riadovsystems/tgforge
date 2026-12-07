"""The handler registry and dispatch behind the generated ``on_<kind>`` decorators (DEC-041, DEC-052).

The decorators of ``tgforge._generated.handlers`` pass their kind and filters to ``_register``, which checks the filters
at once and returns the decorator that checks the handler and appends it to the handlers of its kind. ``_dispatch``
(awaited on ``AsyncBot``) runs the first handler of the update's kind whose filters all pass, with the payload, in
registration order. An update without a kind this version knows, or without a matching handler, is skipped with a
``DEBUG`` record on the ``tgforge.dispatcher`` logger.

Kinds of callables (DEC-052): ``Bot`` takes plain ``def`` handlers and ``func=`` filters; ``AsyncBot`` takes
``async def`` handlers and ``func=`` filters of either kind (an awaitable result is awaited). The wrong kind raises
``TypeError`` when the decorator runs, naming the callable.
"""

from __future__ import annotations

import inspect
import logging
from collections.abc import Callable
from typing import Any, ClassVar, Final, NamedTuple

from tgforge._generated.types import Update
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind, update_kind_payload

__all__: list[str] = []

_logger: Final = logging.getLogger(__name__)

_POSITIONAL: Final = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)


class _Handler(NamedTuple):
    """One registered handler with its filters."""

    callback: Callable[[Any], Any]
    func: Callable[[Any], Any] | None


def _name(obj: object) -> str:
    """How an error message names a handler or a filter: its qualified name, or its ``repr``."""
    name = getattr(obj, "__qualname__", None)
    return name if isinstance(name, str) else repr(obj)


def _is_async(obj: object) -> bool:
    """``obj`` is an ``async def`` function (also wrapped in ``functools.partial``) or has an ``async def __call__``."""
    call = type(obj).__call__ if callable(obj) and not inspect.isroutine(obj) else None
    return inspect.iscoroutinefunction(obj) or inspect.iscoroutinefunction(call)


def _check_arity(handler: Callable[..., Any], payload: str) -> None:
    """A handler takes exactly one positional argument, the payload; other parameters must be optional keywords."""
    try:
        signature = inspect.signature(handler)
    except (TypeError, ValueError):  # no signature to read (some builtins): accepted as it is
        return
    parameters = list(signature.parameters.values())
    positional = [p for p in parameters if p.kind in _POSITIONAL]
    variadic = any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in parameters)
    required_keywords = [
        p.name for p in parameters if p.kind is inspect.Parameter.KEYWORD_ONLY and p.default is inspect.Parameter.empty
    ]
    if len(positional) != 1 or variadic or required_keywords:
        raise TypeError(
            f"handler {_name(handler)} must take exactly one positional argument, the {payload}; "
            f"its signature is {signature}"
        )


class _Dispatcher:
    """The registry of handlers by kind, shared by both bots; :meth:`_dispatch` is defined per flavour."""

    _is_async: ClassVar[bool]

    def __init__(self) -> None:
        self._handlers: dict[str, list[_Handler]] = {}

    def _register(self, kind: UpdateKind, /, **filters: Any) -> Callable[[Any], Any]:
        """Check the filters of ``kind`` now; return the decorator that checks and registers a handler (DEC-041)."""
        func = filters.pop("func", None)
        if filters:
            raise TypeError(f"unknown filters for {kind} handlers: {', '.join(sorted(filters))}")
        if func is not None:
            if not callable(func):
                raise TypeError(f"func= must be a callable taking the payload, not {type(func).__name__}")
            if not self._is_async and _is_async(func):
                raise TypeError(
                    f"func={_name(func)} is an async def, but {type(self).__name__} takes plain def filters "
                    "(its result would be a coroutine, always true); make it a plain def or use AsyncBot"
                )
        payload = UPDATE_KIND_TYPES[kind].__name__

        def register(handler: Callable[..., Any]) -> Callable[..., Any]:
            if not callable(handler):
                raise TypeError(f"on_{kind} decorates a function, not {type(handler).__name__}")
            if self._is_async and not _is_async(handler):
                raise TypeError(
                    f"handler {_name(handler)} is a plain def, but AsyncBot takes async def handlers; "
                    "make it an async def or use Bot"
                )
            if not self._is_async and _is_async(handler):
                raise TypeError(
                    f"handler {_name(handler)} is an async def, but Bot takes plain def handlers; "
                    "make it a plain def or use AsyncBot"
                )
            _check_arity(handler, payload)
            self._handlers.setdefault(kind, []).append(_Handler(handler, func))
            return handler

        return register

    def _candidates(self, update: Update) -> tuple[str, Any, list[_Handler]] | None:
        """``(kind, payload, handlers of the kind)`` of ``update``, or ``None`` (logged) for a kind-less update."""
        found = update_kind_payload(update)
        if found is None:
            _logger.debug("update %d has no kind known to this version, skipped", update.update_id)
            return None
        kind, payload = found
        return kind, payload, self._handlers.get(kind, [])


def _unmatched(update: Update, kind: str) -> None:
    _logger.debug("update %d (%s) matched no handler, skipped", update.update_id, kind)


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

    def _dispatch(self, update: Update) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        for handler in handlers:
            if handler.func is not None and not _sync_result(handler.func(payload), f"func={_name(handler.func)}"):
                continue
            _sync_result(handler.callback(payload), f"handler {_name(handler.callback)}")
            return True
        _unmatched(update, kind)
        return False


class _AsyncDispatcher(_Dispatcher):
    """Dispatch for :class:`tgforge.bot.AsyncBot`: ``async def`` handlers, ``func=`` of either kind."""

    _is_async: ClassVar[bool] = True

    async def _dispatch(self, update: Update) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        for handler in handlers:
            if handler.func is not None:
                passed = handler.func(payload)
                if inspect.isawaitable(passed):
                    passed = await passed
                if not passed:
                    continue
            await handler.callback(payload)
            return True
        _unmatched(update, kind)
        return False
