"""The filter engine behind the keyword arguments of the ``on_<kind>`` decorators (DEC-041, DEC-042, DEC-053).

Each filter has a builder registered in :data:`_BUILDERS` under its argument name. When a decorator is called,
:func:`build_checks` checks that the kind takes every given filter (``KIND_FILTERS`` of the generated
``handlers.py``), drops the ones left at ``None`` and builds one :class:`Check` per filter, in the order of
:data:`_BUILDERS`: cheap payload filters first, ``func=`` last. A handler runs only if all its checks pass (AND); a list
value of one filter means any of its values (OR). An empty list is a ``ValueError``, a value of the wrong type a
``TypeError``, an unknown value (``chat_type="privat"``) a ``ValueError``, all when the decorator is called.

A check returns a truth value, or an awaitable of one (``func=`` on ``AsyncBot``, and filters that will do I/O);
the dispatcher awaits it on ``AsyncBot`` and rejects it on ``Bot``. This module is internal (DEC-033): users reach
it only through the decorators.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable, Sequence
from typing import Any, Final, NamedTuple, Protocol, get_args

from tgforge._generated.enums import MessageContent
from tgforge._generated.handlers import CHAT_TYPE_PATHS, CHAT_TYPE_VALUES, KIND_FILTERS
from tgforge._generated.updates import UpdateKind

__all__: list[str] = []

_CONTENT_VALUES: Final[tuple[str, ...]] = get_args(MessageContent)


class Check(NamedTuple):
    """One built filter of a handler: ``test(payload)`` is true (or an awaitable of true) when the filter passes."""

    name: str
    """How errors name the filter: ``chat_type=``, ``func=<qualified name>``."""
    test: Callable[[Any], object]


class Owner(Protocol):
    """What a builder may ask of the bot it builds a filter for; later filters (``commands=``) add members."""

    @property
    def _is_async(self) -> bool: ...


Builder = Callable[[Owner, UpdateKind, Any], Check]
"""Builds the :class:`Check` of one filter from the bot, the kind and the argument (not ``None``)."""

_BUILDERS: Final[dict[str, Builder]] = {}
"""Filter name → builder, in check order."""


def _builder(name: str) -> Callable[[Builder], Builder]:
    def register(build: Builder) -> Builder:
        _BUILDERS[name] = build
        return build

    return register


def qualified_name(obj: object) -> str:
    """How an error message names a handler or a filter: its qualified name, or its ``repr``."""
    name = getattr(obj, "__qualname__", None)
    return name if isinstance(name, str) else repr(obj)


def is_async(obj: object) -> bool:
    """``obj`` is an ``async def`` function (also wrapped in ``functools.partial``) or has an ``async def __call__``."""
    call = type(obj).__call__ if callable(obj) and not inspect.isroutine(obj) else None
    return inspect.iscoroutinefunction(obj) or inspect.iscoroutinefunction(call)


def build_checks(owner: Owner, kind: UpdateKind, filters: dict[str, Any]) -> tuple[Check, ...]:
    """The checks of one handler of ``kind`` from the decorator's filter arguments (``None`` means not given)."""
    accepted = KIND_FILTERS[kind]
    if unknown := sorted(name for name in filters if name not in accepted):
        raise TypeError(f"on_{kind} takes no filter {', '.join(f'{name}=' for name in unknown)}")
    return tuple(
        build(owner, kind, filters[name]) for name, build in _BUILDERS.items() if filters.get(name) is not None
    )


def string_values(name: str, value: object, allowed: Sequence[str], where: str | None = None) -> frozenset[str]:
    """The values of a string filter: one ``str`` or a non-empty sequence of them, each one of ``allowed``.

    An error for an unknown value lists ``allowed``, or points to ``where`` (a long list such as ``MessageContent``).
    """
    if isinstance(value, str):
        values: tuple[object, ...] = (value,)
    elif isinstance(value, Sequence) and not isinstance(value, bytes | bytearray):
        values = tuple(value)
        if not values:
            raise ValueError(f"{name}= is an empty list, which matches nothing; leave {name}= out to match all")
    else:
        raise TypeError(f"{name}= takes a string or a list of strings, not {type(value).__name__}")
    for item in values:
        if not isinstance(item, str):
            raise TypeError(f"{name}= takes a string or a list of strings, not a list with {type(item).__name__}")
        if item not in allowed:
            known = f"one of the values of {where}" if where else f"one of: {', '.join(allowed)}"
            raise ValueError(f"{name}={item!r} is not {known}")
    return frozenset(values)


def _walk(payload: object, path: tuple[str, ...]) -> object:
    """The value at ``path`` (attribute names) from ``payload``; ``None`` if any step is missing or ``None``."""
    value = payload
    for attribute in path:
        value = getattr(value, attribute, None)
        if value is None:
            return None
    return value


@_builder("chat_type")
def _chat_type(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The type of the chat the update belongs to is one of the values; no chat (an inline callback) never matches."""
    wanted = string_values("chat_type", value, CHAT_TYPE_VALUES[kind])
    paths = CHAT_TYPE_PATHS[kind]

    def test(payload: object) -> bool:
        for path in paths:
            found = _walk(payload, path)
            if found is not None:
                return found in wanted
        return False

    return Check("chat_type=", test)


@_builder("content")
def _content(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """The message has one of the contents: its field of that name is set."""
    names = tuple(sorted(string_values("content", value, _CONTENT_VALUES, "tgforge.enums.MessageContent")))

    def test(payload: object) -> bool:
        return any(getattr(payload, name, None) is not None for name in names)

    return Check("content=", test)


@_builder("func")
def _func(owner: Owner, kind: UpdateKind, value: Any) -> Check:
    """Any callable of the payload (DEC-052): a plain ``def`` on ``Bot``, ``def`` or ``async def`` on ``AsyncBot``."""
    if not callable(value):
        raise TypeError(f"func= must be a callable taking the payload, not {type(value).__name__}")
    if not owner._is_async and is_async(value):
        raise TypeError(
            f"func={qualified_name(value)} is an async def, but {type(owner).__name__} takes plain def filters "
            "(its result would be a coroutine, always true); make it a plain def or use AsyncBot"
        )
    return Check(f"func={qualified_name(value)}", value)
