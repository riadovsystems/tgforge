"""A registered handler or middleware, the arity checks of what is registered, and the ``admin_only=`` answers
(DEC-052, DEC-053, DEC-057, DEC-067, DEC-093, DEC-109)."""

from __future__ import annotations

import contextvars
import inspect
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from tgforge.filters import Check, Throttle, qualified_name

if TYPE_CHECKING:
    from tgforge._generated.types import BotFullInfo, ChatMember

__all__ = [
    "ADMIN_STATUSES",
    "POSITIONAL",
    "Handler",
    "Wrapper",
    "admin_answers",
    "call_next_once",
    "check_arity",
    "is_admin",
    "make_handler",
    "takes_context",
    "usernames_of",
]


admin_answers: Final[contextvars.ContextVar[dict[tuple[int, int], bool] | None]] = contextvars.ContextVar(
    "admin_answers", default=None
)
"""The ``admin_only=`` answers of the dispatch whose filters are being checked, by ``(chat_id, user_id)``: the parts of
an album share chat and sender, so they ask ``getChatMember`` once (DEC-109). ``None`` outside the filter checks."""


POSITIONAL: Final = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)

ADMIN_STATUSES: Final = frozenset({"creator", "administrator"})
"""``ChatMember.status`` values that pass ``admin_only=`` (DEC-057)."""


def is_admin(member: ChatMember) -> bool:
    return member.status in ADMIN_STATUSES


class Handler(NamedTuple):
    """One registered handler with the checks of its filters, in check order (DEC-053), whether it takes ``context``
    (DEC-067) and the windows of its ``throttle=`` (DEC-093), asked after the checks."""

    callback: Callable[..., Any]
    checks: tuple[Check, ...]
    takes_ctx: bool
    throttle: Throttle | None = None


def make_handler(callback: Callable[..., Any], checks: tuple[Check, ...], takes_ctx: bool) -> Handler:
    """A :class:`Handler` with the ``throttle=`` check taken out of ``checks`` (DEC-093)."""
    throttle = next((check.throttle for check in checks if check.throttle is not None), None)
    tests = tuple(check for check in checks if check.throttle is None)
    return Handler(callback, tests, takes_ctx, throttle)


class Wrapper(NamedTuple):
    """A registered middleware and whether it takes ``context`` (DEC-067)."""

    callback: Callable[..., Any]
    takes_ctx: bool


def check_arity(handler: Callable[..., Any], payload: str) -> bool:
    """A handler takes the payload and, optionally, ``context`` (DEC-052, DEC-067); whether it takes ``context``."""
    return takes_context(
        handler,
        1,
        f"handler {qualified_name(handler)} must take one positional argument, the {payload}, or two, the {payload} "
        "and ctx",
    )


def takes_context(function: Callable[..., Any], count: int, message: str) -> bool:
    """``function`` takes ``count`` positional arguments, or ``count + 1`` with ``context`` last (DEC-067), and no
    required keywords; ``TypeError`` otherwise. ``True`` when it takes ``context``.

    ``context`` is passed by position, so the extra parameter has no default (one with a default would make "is
    ``context`` passed?" a question the reader cannot answer); ``*args`` is refused as before. A callable without a
    readable signature (some builtins) is accepted and gets no ``context``.
    """
    try:
        signature = inspect.signature(function)
    except (TypeError, ValueError):  # no signature to read (some builtins): accepted as it is
        return False
    parameters = list(signature.parameters.values())
    positional = [p for p in parameters if p.kind in POSITIONAL]
    variadic = any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in parameters)
    required_keywords = [
        p.name for p in parameters if p.kind is inspect.Parameter.KEYWORD_ONLY and p.default is inspect.Parameter.empty
    ]
    if variadic or required_keywords or len(positional) not in (count, count + 1):
        raise TypeError(f"{message}; its signature is {signature}")
    if len(positional) == count:
        return False
    if positional[-1].default is not inspect.Parameter.empty:
        raise TypeError(
            f"{message}; ctx is passed only when declared, so it takes no default; its signature is {signature}"
        )
    return True


def usernames_of(me: BotFullInfo) -> frozenset[str]:
    """The bot's usernames, lowercased: ``username`` and ``active_usernames`` (Telegram usernames ignore case)."""
    names = [me.username, *(me.active_usernames or ())]
    return frozenset(name.lower() for name in names if name)


def call_next_once(called: list[bool], middleware: Callable[..., Any]) -> None:
    """Mark a ``call_next`` as called; a second call is a ``RuntimeError`` naming the middleware it was given to
    (DEC-059)."""
    if called:
        raise RuntimeError(f"call_next of middleware {qualified_name(middleware)} was called twice for one update")
    called.append(True)
