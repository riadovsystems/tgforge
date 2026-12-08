"""The report that ``bot.broadcast(chat_ids, send)`` and ``bot.broadcast(chat_ids, copy=message)`` return
(DEC-092)::

    report = bot.broadcast(user_ids, copy=post)
    print(len(report.sent), "sent")
    forget(report.blocked)  # users who blocked the bot or are gone
    for chat_id, error in report.failed:
        log(chat_id, error)
"""

from __future__ import annotations

from dataclasses import dataclass, field

from tgforge._generated.errors import TelegramError
from tgforge.transport import TransportError

__all__ = ["BroadcastReport"]


@dataclass
class BroadcastReport:
    """Where a broadcast got to: every chat id it was given is in exactly one list, in the order they were sent."""

    sent: list[int | str] = field(default_factory=list[int | str])
    """The chats that got the message (``send`` returned without an error)."""
    blocked: list[int | str] = field(default_factory=list[int | str])
    """The chats the bot can no longer write to: the user blocked it or deleted the account, the bot was removed, the
    chat does not exist or the user never started the bot (``BotBlocked``, ``UserDeactivated``, ``BotKicked``,
    ``ChatNotFound``, ``CantInitiateConversation``). Stop sending to them."""
    failed: list[tuple[int | str, TelegramError | TransportError]] = field(
        default_factory=list[tuple[int | str, TelegramError | TransportError]]
    )
    """The chats that got any other API or transport error, each with that error; a chat still refused with
    ``TooManyRequests`` after the retries is here too. Sending to them again later may succeed."""
