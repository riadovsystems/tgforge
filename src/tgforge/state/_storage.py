"""The storage protocols: a storage keeps opaque records under bare string keys (DEC-071, DEC-074)."""

from __future__ import annotations

import math
from typing import Protocol

__all__ = ["AsyncStorage", "Storage"]


class Storage(Protocol):
    """A sync storage: three methods over opaque ``bytes`` records, usable by ``Bot`` and ``AsyncBot`` (DEC-071).

    tgforge owns what is inside a record and builds the key (a bare string, no prefix); a storage only keeps the bytes
    it was given and returns them unchanged. ``get`` returns ``None`` for a missing (or expired) key, ``delete`` of a
    missing key does nothing. Expiry, when a storage supports it, is a constructor option (``ttl=``), never a ``set()``
    argument.

    ``AsyncBot`` runs a sync storage's calls in a worker thread (``asyncio.to_thread``) unless the class declares itself
    non-blocking with a class attribute ``nonblocking = True`` (as :class:`~tgforge.state.MemoryStorage` does): then it
    calls it directly in the event loop's thread, so its methods must never wait on I/O. Without the attribute a sync
    storage counts as blocking.
    """

    def get(self, key: str, /) -> bytes | None:
        """Return the record stored under ``key``, or ``None``."""
        ...

    def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``, replacing what was there."""
        ...

    def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        ...


class AsyncStorage(Protocol):
    """An async storage: the methods of :class:`Storage`, awaited; usable by ``AsyncBot`` only (DEC-071)."""

    async def get(self, key: str, /) -> bytes | None:
        """Return the record stored under ``key``, or ``None``."""
        ...

    async def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``, replacing what was there."""
        ...

    async def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        ...


def _check_ttl(ttl: object) -> float | None:
    """Validate a storage's ``ttl=`` option: ``None`` (no expiry) or a positive, finite number of seconds."""
    if ttl is None:
        return None
    if isinstance(ttl, bool) or not isinstance(ttl, int | float):
        raise TypeError(f"ttl must be a number of seconds or None, not {type(ttl).__name__}")
    if not (ttl > 0 and math.isfinite(ttl)):
        raise ValueError(f"ttl must be a positive, finite number of seconds (or None for no expiry), not {ttl!r}")
    return float(ttl)


def _check_key(key: object) -> None:
    if not isinstance(key, str):
        raise TypeError(f"a storage key must be str, not {type(key).__name__}")


def _check_value(value: object) -> None:
    if not isinstance(value, bytes):
        raise TypeError(f"a storage record must be bytes, not {type(value).__name__}")
