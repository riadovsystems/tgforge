"""``MemoryStorage``: records in a dict of this process, lost on restart (DEC-071, DEC-074)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import ClassVar

from tgforge.state._storage import (
    UNSET,
    BotLimits,
    Unset,
    check_key,
    check_value,
    resolve_max_record_size,
    resolve_ttl,
    unset_options,
)

__all__ = ["MemoryStorage"]

_MIN_SWEEP_INTERVAL = 64


class MemoryStorage(BotLimits):
    """A sync, non-blocking :class:`~tgforge.state.Storage` keeping records in memory; the default of both bots.

    Safe across threads (one ``threading.Lock``, held only for a dict operation) and called directly by ``AsyncBot``
    (``nonblocking = True``). ``ttl=`` (seconds) makes a key expire that long after its last write: 30 days
    (``DEFAULT_STATE_TTL``) when not given, ``ttl=None`` keeps keys until they are deleted (state that must live
    forever). Expiry is checked on read, and expired keys nobody reads are swept from time to time on write, so
    abandoned dialogs do not pile up. ``clock=`` is the time source the expiry is measured with (``time.monotonic`` by
    default; tests pass a fake one).

    ``max_record_size=`` (bytes) is the largest encoded state record tgforge writes into it: 1 MiB
    (``DEFAULT_MAX_RECORD_SIZE``) when not given, ``None`` for no limit; a larger record raises ``StateTooLarge``
    before anything is written.

    An option not given here is taken from the bot the storage is given to (``state_ttl=`` / ``max_state_size=`` of
    ``Bot`` / ``AsyncBot``): a value given here wins over the bot's, the bot's over the default; bots sharing the
    storage must then give the same values (else a ``ValueError`` when the second one is created).
    """

    nonblocking: ClassVar[bool] = True

    def __init__(
        self,
        *,
        ttl: float | None | Unset = UNSET,
        max_record_size: int | None | Unset = UNSET,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._ttl = resolve_ttl(ttl)
        self._max_record_size = resolve_max_record_size(max_record_size)
        self._unset = unset_options(ttl=ttl, max_record_size=max_record_size)  # left to the default
        self._clock = clock
        self._lock = threading.Lock()
        self._records: dict[str, tuple[bytes, float | None]] = {}  # key -> (value, expiry time or None)
        self._writes_since_sweep = 0
        self._sweep_after = _MIN_SWEEP_INTERVAL  # writes until the next sweep: the size the last one left

    @property
    def ttl(self) -> float | None:
        """Seconds after the last write a key expires, or ``None`` (no expiry)."""
        return self._ttl

    @property
    def max_record_size(self) -> int | None:
        """The largest encoded state record in bytes tgforge writes into this storage, or ``None`` (no limit)."""
        return self._max_record_size

    def get(self, key: str, /) -> bytes | None:
        """Return the record under ``key``, or ``None`` when it is missing or expired."""
        check_key(key)
        with self._lock:
            entry = self._records.get(key)
            if entry is None:
                return None
            value, expires = entry
            if expires is not None and self._clock() >= expires:
                del self._records[key]
                return None
            return value

    def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``; with ``ttl`` the key expires ``ttl`` seconds from now."""
        check_key(key)
        check_value(value)
        with self._lock:
            if self._ttl is None:
                self._records[key] = (value, None)
                return
            now = self._clock()
            self._records[key] = (value, now + self._ttl)
            self._writes_since_sweep += 1
            # Amortised O(1) per write: a sweep costs the size it leaves and is followed by as many writes.
            if self._writes_since_sweep >= self._sweep_after:
                expired = [k for k, (_, expires) in self._records.items() if expires is not None and now >= expires]
                for k in expired:
                    del self._records[k]
                self._writes_since_sweep = 0
                self._sweep_after = max(len(self._records), _MIN_SWEEP_INTERVAL)

    def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        check_key(key)
        with self._lock:
            self._records.pop(key, None)

    def __repr__(self) -> str:
        return f"MemoryStorage(ttl={self._ttl!r}, max_record_size={self._max_record_size!r})"
