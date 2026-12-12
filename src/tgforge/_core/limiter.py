"""The rate limiter's bookkeeping (DEC-085, DEC-101): when the next message may go, given the time. The wait is the
bot's (``time.sleep`` or ``asyncio.sleep``, outside the lock)."""

from __future__ import annotations

import bisect
import threading
import time
from typing import TYPE_CHECKING, Final, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "BOT_PER_SECOND",
    "BOT_WINDOW",
    "CHAT_LIMIT",
    "GROUP_LIMIT",
    "PRUNE_AT",
    "Limit",
    "RateLimiter",
    "limiter_chat",
    "monotonic",
]


class Limit(NamedTuple):
    """A GCRA limit of the rate limiter: one message every ``interval`` seconds, ``burst`` of them at once.

    In any window of ``W`` seconds it lets through at most ``burst - 1 + W / interval`` messages (DEC-101).
    """

    interval: float
    burst: int


CHAT_LIMIT: Final = Limit(1.0, 1)
"""Messages into one chat: 1 per second, no burst (at most 1 in any second, DEC-101)."""

GROUP_LIMIT: Final = Limit(60.0 / 18.0, 3)
"""Messages into one group or channel (a negative or ``@username`` ``chat_id``): 3 at once, then one every 60/18 s,
so at most 3 - 1 + 18 = 20 in any minute."""

BOT_PER_SECOND: Final = 30
"""Messages of the whole bot in any one-second window (a sliding window of booked moments, not GCRA, DEC-101)."""

BOT_WINDOW: Final = 1.0

PRUNE_AT: Final = 1024
"""How many chats the limiter keeps before dropping the ones that are idle again."""

monotonic: Callable[[], float] = time.monotonic
"""The clock both bots book by, looked up at call time (``limiter.monotonic``): tests replace it with a fake one."""


def limiter_chat(chat_id: object) -> int | str | None:
    """The chat ``chat_id`` names, as the limiter keys it: an integer given as a ``str`` (``"-100123"``) becomes the
    ``int``; an ``@username`` stays a ``str``; anything else is ``None`` (no chat to pace)."""
    if isinstance(chat_id, bool) or not isinstance(chat_id, (int, str)):
        return None
    if isinstance(chat_id, str):
        digits = chat_id[1:] if chat_id.startswith("-") else chat_id
        if digits.isascii() and digits.isdigit():
            return int(chat_id)
    return chat_id


class RateLimiter:
    """The in-process pacing of messages sent by one bot (DEC-085, DEC-101): ``rate_limit=True`` and ``broadcast()``.

    Each chat, and each group or channel, is a GCRA ("virtual scheduling") bucket: a key's *theoretical arrival time*
    moves ``interval`` later per message, and a message may go once it is at most ``(burst - 1) * interval`` ahead of
    the clock. The bot-wide limit is a sorted list of the booked moments of the last second and the future, with the
    open intervals that full one-second windows block: a message takes the earliest moment its chat allows at which
    every one-second window around it still has room, so a backlog in one chat never delays another chat.
    :meth:`book` books that moment for a given time and returns how long to wait; :meth:`reserve` does it under a lock
    with the clock read there, and the caller waits outside the lock (``time.sleep`` or ``asyncio.sleep``), so waiting
    holds nothing others need, and callers from many threads or tasks are booked one after another. The lock is held
    only to book (no I/O, no await, ``O(log n)``), so it is a ``threading.Lock`` on both bots. A booked moment is not
    given back if the caller then gives up (a task cancelled while waiting): the limiter errs on the slow side. Chats
    idle again are forgotten, so memory follows the chats active in the last seconds, not every chat ever seen.
    Nothing is shared between processes.
    """

    def __init__(self, clock: Callable[[], float] | None = None) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        self._next: dict[tuple[str, int | str], float] = {}
        self._booked: list[float] = []
        self._blocked_lows: list[float] = []
        self._blocked_highs: list[float] = []
        self._prune_at = PRUNE_AT

    def reserve(self, chat_id: object, clock: Callable[[], float] = time.monotonic) -> float:
        """Books a message into ``chat_id`` (``None``: the bot-wide limit only) at the time of the limiter's clock, else
        of ``clock``, read under the lock; returns the seconds to wait first."""
        with self._lock:
            return self.book(chat_id, (self._clock or clock)())

    def book(self, chat_id: object, now: float) -> float:
        """Books a message into ``chat_id`` (``None``: the bot-wide limit only) at the time ``now``; returns the
        seconds to wait first. Not locked: :meth:`reserve` is the thread-safe call."""
        chat = limiter_chat(chat_id)
        limits: list[tuple[tuple[str, int | str], Limit]] = []
        if chat is not None:
            limits.append((("chat", chat), CHAT_LIMIT))
            if isinstance(chat, str) or chat < 0:
                limits.append((("group", chat), GROUP_LIMIT))
        start = now
        for key, limit in limits:
            start = max(start, self._next.get(key, now) - (limit.burst - 1) * limit.interval)
        start = self._bot_moment(now, start)
        for key, limit in limits:
            self._next[key] = max(self._next.get(key, now), start) + limit.interval
        if len(self._next) > self._prune_at:
            self._next = {key: moment for key, moment in self._next.items() if moment > now}
            self._prune_at = max(PRUNE_AT, 2 * len(self._next))
        return start - now

    def _bot_moment(self, now: float, start: float) -> float:
        """Books and returns the earliest moment from ``start`` on at which no window ``[s, s + 1)`` holding it has
        :data:`BOT_PER_SECOND` booked messages yet, in ``O(log n)`` plus the list inserts (DEC-101).

        A window holding ``t`` starts in ``(t - 1, t]``. It is full exactly when it holds ``BOT_PER_SECOND``
        consecutive booked moments ``x[i] … x[i + 29]`` with ``x[i + 29] - x[i] < 1``, and such a run lies in some
        window holding ``t`` exactly when ``x[i + 29] - 1 < t < x[i] + 1``. So every full run blocks one open interval
        of moments; the limiter keeps the union of those intervals, merged where they overlap (intervals that only
        touch stay apart: their common end is free). The answer is ``start``, or the end of the blocked interval that
        holds it. Booking a moment can only make the runs that contain it full, so at most ``BOT_PER_SECOND``
        intervals are added per booking.
        """
        booked, lows, highs = self._booked, self._blocked_lows, self._blocked_highs
        # Nothing at or before now - 1 is in a window holding a moment >= now, and no interval ending by now matters.
        del booked[: bisect.bisect_right(booked, now - BOT_WINDOW)]
        gone = bisect.bisect_right(highs, now)
        del lows[:gone], highs[:gone]
        moment = start
        index = bisect.bisect_right(highs, moment)  # the first interval ending after the moment
        if index < len(lows) and lows[index] < moment:
            moment = highs[index]  # the next interval starts at or after this end: merged ones never touch inside
        position = bisect.bisect_right(booked, moment)
        booked.insert(position, moment)
        run = BOT_PER_SECOND - 1
        for first in range(max(0, position - run), min(position, len(booked) - 1 - run) + 1):
            if booked[first + run] < booked[first] + BOT_WINDOW:  # not a difference: x + 1 - x may be < 1
                self._block(booked[first + run] - BOT_WINDOW, booked[first] + BOT_WINDOW)
        return moment

    def _block(self, low: float, high: float) -> None:
        """Adds the open interval ``(low, high)`` to the blocked ones, merging those it overlaps."""
        lows, highs = self._blocked_lows, self._blocked_highs
        first = bisect.bisect_right(highs, low)  # intervals ending after low …
        last = bisect.bisect_left(lows, high, lo=first)  # … and starting before high overlap it
        if first < last:
            low = min(low, lows[first])
            high = max(high, highs[last - 1])
        lows[first:last] = [low]
        highs[first:last] = [high]
