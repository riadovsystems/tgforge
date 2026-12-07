"""``MemoryStorage``: records in a dict of this process, lost on restart (DEC-071, DEC-074)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import ClassVar

from tgforge.state._storage import _check_ttl

__all__ = ["MemoryStorage"]

_MIN_SWEEP_INTERVAL = 64


class MemoryStorage:
    """A sync, non-blocking :class:`~tgforge.state.Storage` keeping records in memory; the default of both bots.

    Safe across threads (one ``threading.Lock``, held only for a dict operation) and called directly by ``AsyncBot``
    (``nonblocking = True``). ``ttl=`` (seconds) makes a key expire that long after its last write; the default
    ``None`` keeps keys until they are deleted. Expiry is checked on read, and expired keys nobody reads are swept
    from time to time on write, so abandoned dialogs do not pile up. ``clock=`` is the time source the expiry is
    measured with (``time.monotonic`` by default; tests pass a fake one).
    """

    nonblocking: ClassVar[bool] = True

    def __init__(self, *, ttl: float | None = None, clock: Callable[[], float] = time.monotonic) -> None:
        self._ttl = _check_ttl(ttl)
        self._clock = clock
        self._lock = threading.Lock()
        self._records: dict[str, tuple[bytes, float | None]] = {}  # key -> (value, expiry time or None)
        self._writes_since_sweep = 0
        self._sweep_after = _MIN_SWEEP_INTERVAL  # writes until the next sweep: the size the last one left

    @property
    def ttl(self) -> float | None:
        """Seconds after the last write a key expires, or ``None`` (no expiry)."""
        return self._ttl

    def get(self, key: str, /) -> bytes | None:
        """Return the record under ``key``, or ``None`` when it is missing or expired."""
        _check_key(key)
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
        _check_key(key)
        if not isinstance(value, bytes):
            raise TypeError(f"a storage record must be bytes, not {type(value).__name__}")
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
        _check_key(key)
        with self._lock:
            self._records.pop(key, None)

    def __repr__(self) -> str:
        return f"MemoryStorage(ttl={self._ttl!r})"


def _check_key(key: object) -> None:
    if not isinstance(key, str):
        raise TypeError(f"a storage key must be str, not {type(key).__name__}")
