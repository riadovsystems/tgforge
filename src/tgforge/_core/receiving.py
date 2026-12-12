"""The defaults of ``run_polling`` / ``run_webhook``, the polling offset and the backoff (DEC-062, DEC-063, DEC-152)."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Final, cast

from tgforge._checks import is_number
from tgforge._generated.errors import ServerError, TooManyRequests
from tgforge.transport import BadResponse, NetworkError

if TYPE_CHECKING:
    from tgforge._generated.types import Update

__all__ = [
    "HEALTH_WINDOW_FACTOR",
    "MAX_POLLING_DELAY",
    "POLLING_BACKOFF",
    "POLLING_TIMEOUT",
    "RETRIED_POLLING_ERRORS",
    "WEBHOOK_HOST",
    "WEBHOOK_PORT",
    "WORKERS",
    "Offset",
    "backoff",
    "check_window",
    "next_offset",
]


POLLING_TIMEOUT: Final = 10
"""The default long-poll ``timeout`` of ``run_polling``, in seconds (DEC-062)."""

POLLING_BACKOFF: Final = 1.0
"""Seconds before polling again after the first failure in a row; doubled after each next one (DEC-062)."""

MAX_POLLING_DELAY: Final = 30.0
"""The longest backoff pause of ``run_polling``; ``retry_after`` of ``TooManyRequests`` is honoured as it is."""

RETRIED_POLLING_ERRORS: Final = (NetworkError, BadResponse, ServerError, TooManyRequests)
"""Failures of ``getUpdates`` that ``run_polling`` outlives (DEC-046); ``NetworkError`` includes ``TimedOut``."""

HEALTH_WINDOW_FACTOR: Final = 2
"""The default window of ``bot.health()`` is this many times the long-poll ``timeout`` plus the longest backoff pause
(DEC-152): 80 s with the default ``timeout=10``."""


def check_window(window: object, name: str) -> None:
    """A health window is a finite number of seconds > 0 (DEC-152)."""
    if not is_number(window) or not math.isfinite(cast("float", window)) or cast("float", window) <= 0:
        raise ValueError(f"{name} must be a number of seconds > 0, not {window!r}")


WORKERS: Final = 2
"""The default number of updates ``run_polling`` handles at a time (DEC-047)."""

WEBHOOK_HOST: Final = "127.0.0.1"
"""Where ``run_webhook`` listens by default: the local reverse proxy only (DEC-065)."""

WEBHOOK_PORT: Final = 8080
"""The default port of ``run_webhook``."""


class Offset:
    """Where ``run_polling`` stands: ``next``, the offset after the updates handed to workers, and ``confirmed``, the
    offset carried by the last ``getUpdates`` that succeeded (DEC-063)."""

    __slots__ = ("confirmed", "next")

    def __init__(self) -> None:
        self.next: int | None = None
        self.confirmed: int | None = None

    def take(self, update_id: int | None) -> None:
        """An update was handed to a worker: the next ``getUpdates`` confirms it."""
        if update_id is not None:
            self.next = update_id + 1 if self.next is None else max(self.next, update_id + 1)

    def unconfirmed(self) -> int | None:
        """The offset a last ``getUpdates`` has to send, or ``None`` when Telegram already has it."""
        return None if self.next is None or self.next == self.confirmed else self.next


def backoff(failures: int) -> float:
    """The pause of ``run_polling`` after failure number ``failures`` in a row: 1 s doubled each time, at most 30 s."""
    # The exponent is capped: 2 ** 1024 would overflow a float, and the delay is capped anyway.
    return min(POLLING_BACKOFF * 2.0 ** min(failures - 1, 32), MAX_POLLING_DELAY)


def next_offset(updates: list[Update], offset: int | None) -> int | None:
    """The ``offset`` that confirms ``updates``: one more than the highest ``update_id``; unchanged for no updates."""
    if not updates:
        return offset
    return max(update.update_id for update in updates) + 1
