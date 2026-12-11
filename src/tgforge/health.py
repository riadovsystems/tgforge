"""The health status of long polling: what ``bot.health()`` returns (DEC-152)::

    status = bot.health()
    if not status.healthy:
        print("no getUpdates answered for", status.age, "s; polling:", status.running)

``bot.health(window=…)`` is a plain method on ``Bot`` and ``AsyncBot`` (never awaited), callable from any thread: a
health check, a watchdog or a handler. The status is taken from ``run_polling``: every answered ``getUpdates`` (an empty
batch too) resets ``age``; a failed or retried one does not.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime

__all__ = ["HealthStatus"]


@dataclass(frozen=True, kw_only=True)
class HealthStatus:
    """The health of the bot's long polling at one moment (DEC-152), from ``bot.health(window=…)``."""

    running: bool
    """``run_polling`` is in its loop: true from its start until :meth:`~tgforge.bot.Bot.stop_polling` is called or
    polling ends (``Unauthorized``, ``Conflict`` or any other error raised from ``run_polling``)."""
    last_poll_at: datetime | None
    """When the last ``getUpdates`` of ``run_polling`` was answered (wall time, UTC); ``None`` before the first one.
    Kept after polling stops and across runs of ``run_polling`` on the same bot."""
    age: float | None
    """Seconds since that answer, from a monotonic clock (a change of the system time does not move it); ``None``
    before the first one."""
    healthy: bool
    """``running`` and ``age`` at most the window: polling runs and Telegram answered recently."""


# The clocks of the health status, looked up at call time: tests replace them with fake ones.
_monotonic = time.monotonic
_wall_clock = time.time


class PollHealth:
    """Where long polling stands, written by ``run_polling`` and read by ``bot.health()`` from any thread (DEC-152).

    Every access holds a ``threading.Lock`` (a few assignments, no I/O, no await), so a status is never torn between
    two writes on ``Bot`` with its worker threads, nor on ``AsyncBot`` read from another thread.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._running = False
        self._polled: tuple[float, float] | None = None  # (wall time, monotonic time) of the last answered getUpdates
        self.timeout: int | None = None  # the long-poll timeout of the current or last run_polling

    def start(self, timeout: int) -> None:
        """``run_polling`` enters its loop with this long-poll ``timeout``."""
        with self._lock:
            self._running = True
            self.timeout = timeout

    def stop(self) -> None:
        """``run_polling`` was asked to stop, or its loop ended."""
        with self._lock:
            self._running = False

    def polled(self) -> None:
        """A ``getUpdates`` of ``run_polling`` was answered."""
        with self._lock:
            self._polled = (_wall_clock(), _monotonic())

    def status(self, window: float) -> HealthStatus:
        """The status now, ``healthy`` with ``age`` at most ``window`` seconds."""
        with self._lock:
            running, polled = self._running, self._polled
        if polled is None:
            return HealthStatus(running=running, last_poll_at=None, age=None, healthy=False)
        wall, moment = polled
        age = max(_monotonic() - moment, 0.0)
        return HealthStatus(
            running=running,
            last_poll_at=datetime.fromtimestamp(wall, UTC),
            age=age,
            healthy=running and age <= window,
        )
