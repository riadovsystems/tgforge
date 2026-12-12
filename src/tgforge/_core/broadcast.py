"""The bookkeeping of a broadcast (``broadcast`` of both bots, DEC-092, DEC-113, DEC-165): its scope in the current
context, the check of what it was given and where each chat goes in the report. The sends and the waits are the
bot's."""

from __future__ import annotations

import contextvars
from typing import Final

from tgforge._core.log import bot_logger
from tgforge._generated.errors import (
    BotBlocked,
    BotKicked,
    CantInitiateConversation,
    ChatNotFound,
    TelegramError,
    UserDeactivated,
)
from tgforge._generated.types import Message
from tgforge.transport import TransportError, UndecodableResult
from tgforge.utils.broadcast import BroadcastReport

__all__ = [
    "GONE",
    "BroadcastScope",
    "attach_report",
    "broadcasting",
    "check_broadcast",
    "is_broadcasting",
    "record_failure",
    "record_undecodable",
]


GONE: Final = (BotBlocked, UserDeactivated, BotKicked, ChatNotFound, CantInitiateConversation)
"""Errors that put a chat in ``BroadcastReport.blocked``: the user blocked the bot or is gone, or the bot cannot write
there (DEC-092). With ``copy=``, ``ChatNotFound`` goes to ``failed`` instead: it may name the source chat (DEC-113)."""


class BroadcastScope:
    """One running ``broadcast()``: its bot, and whether it still runs (cleared when it ends, DEC-113)."""

    __slots__ = ("active", "bot")

    def __init__(self, bot: object) -> None:
        self.bot = bot
        self.active = True


broadcasting: contextvars.ContextVar[BroadcastScope | None] = contextvars.ContextVar(
    "tgforge_broadcasting", default=None
)
"""The ``broadcast()`` running in this context: while its scope is active, the bot's requests are paced and skip the
flood retry of ``_call`` (DEC-092, DEC-113). A context variable, so the ``send`` function's own calls are covered and
nothing else is; work that copied the context (``run_in_background``) and outlives the broadcast sees the scope
inactive."""


def is_broadcasting(bot: object) -> bool:
    """``bot``'s ``broadcast()`` runs in the current context (DEC-113)."""
    scope = broadcasting.get()
    return scope is not None and scope.bot is bot and scope.active


def check_broadcast(send: object, copy: object) -> None:
    """``broadcast()`` got exactly one of a ``send`` function and a ``copy=`` ``Message`` (the function's kind is
    checked by the bot)."""
    if (send is None) == (copy is None):
        raise TypeError("broadcast() takes a send function or copy=<message>, exactly one of them")
    if copy is not None and not isinstance(copy, Message):
        raise TypeError(f"broadcast(copy=...) takes a Message, not {type(copy).__name__}")
    if send is not None and not callable(send):
        raise TypeError(f"broadcast() takes a function of chat_id, not {type(send).__name__}")


def record_failure(
    report: BroadcastReport, chat_id: int | str, exc: TelegramError | TransportError, *, copying: bool
) -> None:
    """Puts a chat a broadcast could not send to in ``blocked`` (a gone or blocking user, :data:`GONE`) or, with the
    error, in ``failed`` (DEC-092). When ``copying``, ``ChatNotFound`` is ``failed``: the bot may have lost the source
    chat, and the audience must not be marked blocked for it (DEC-113)."""
    if isinstance(exc, GONE) and not (copying and isinstance(exc, ChatNotFound)):
        report.blocked.append(chat_id)
    else:
        report.failed.append((chat_id, exc))


def record_undecodable(report: BroadcastReport, chat_id: int | str, exc: UndecodableResult) -> None:
    """Puts a chat whose send was done but answered with an undecodable result in ``sent``, with a warning: Telegram
    delivered it, so a retry from the report must skip it (DEC-165)."""
    bot_logger.warning("broadcast: chat %s counted as sent, its result could not be decoded: %s", chat_id, exc.reason)
    report.sent.append(chat_id)


def attach_report(exc: BaseException, report: BroadcastReport) -> None:
    """Hands the partial report of a stopped broadcast to its caller on the exception (DEC-113)."""
    exc.__dict__["broadcast_report"] = report  # an attribute of this exception only, not of its class
    exc.add_note(f"broadcast stopped after {len(report.sent)} sent")
