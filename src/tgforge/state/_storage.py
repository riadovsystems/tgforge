"""The storage protocols: a storage keeps opaque records under bare string keys (DEC-071, DEC-074)."""

from __future__ import annotations

import math
from enum import Enum
from typing import Final, Literal, Protocol, TypeAlias

__all__ = ["DEFAULT_MAX_RECORD_SIZE", "DEFAULT_STATE_TTL", "AsyncStorage", "StateTooLarge", "Storage"]

DEFAULT_STATE_TTL: Final = 30 * 24 * 3600
"""Seconds after its last write a key expires in a built-in storage given no ``ttl=``: 30 days (DEC-179)."""

DEFAULT_MAX_RECORD_SIZE: Final = 1024 * 1024
"""The largest encoded state record, in bytes, a built-in storage given no ``max_record_size=`` takes: 1 MiB
(DEC-179)."""


class StateTooLarge(ValueError):
    """A state record is larger than the storage's ``max_record_size=`` (DEC-179); raised before anything is written,
    so the stored record stays as it was."""


class _Unset(Enum):
    UNSET = "UNSET"

    def __repr__(self) -> str:
        return "<unset>"


UNSET: Final = _Unset.UNSET
"""An option of a built-in storage that was not given: its default is in force (DEC-179)."""

Unset: TypeAlias = Literal[_Unset.UNSET]


class Storage(Protocol):
    """A sync storage: three methods over opaque ``bytes`` records, usable by ``Bot`` and ``AsyncBot`` (DEC-071).

    tgforge owns what is inside a record and builds the key (a bare string, no prefix); a storage only keeps the bytes
    it was given and returns them unchanged. ``get`` returns ``None`` for a missing (or expired) key, ``delete`` of a
    missing key does nothing. Expiry, when a storage supports it, is a constructor option (``ttl=``), never a ``set()``
    argument. The size of a record is checked by tgforge before ``set()`` is called: with a ``max_record_size``
    attribute (bytes, or ``None`` for no limit) a storage sets its own limit, without one it gets
    :data:`DEFAULT_MAX_RECORD_SIZE` (DEC-179).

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


def check_ttl(ttl: object) -> float | None:
    """Validate a storage's ``ttl=`` option: ``None`` (no expiry) or a positive, finite number of seconds."""
    if ttl is None:
        return None
    if isinstance(ttl, bool) or not isinstance(ttl, int | float):
        raise TypeError(f"ttl must be a number of seconds or None, not {type(ttl).__name__}")
    if not (ttl > 0 and math.isfinite(ttl)):
        raise ValueError(f"ttl must be a positive, finite number of seconds (or None for no expiry), not {ttl!r}")
    return float(ttl)


def resolve_ttl(ttl: object) -> float | None:
    """A built-in storage's ``ttl=`` in force: :data:`DEFAULT_STATE_TTL` when not given, else the checked value."""
    return float(DEFAULT_STATE_TTL) if ttl is UNSET else check_ttl(ttl)


def check_max_record_size(size: object) -> int | None:
    """Validate a ``max_record_size=`` option: ``None`` (no limit) or a positive number of bytes."""
    if size is None:
        return None
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError(f"max_record_size must be a number of bytes (an int) or None, not {type(size).__name__}")
    if size <= 0:
        raise ValueError(f"max_record_size must be a positive number of bytes (or None for no limit), not {size!r}")
    return size


def resolve_max_record_size(size: object) -> int | None:
    """A built-in storage's ``max_record_size=`` in force: :data:`DEFAULT_MAX_RECORD_SIZE` when not given."""
    return DEFAULT_MAX_RECORD_SIZE if size is UNSET else check_max_record_size(size)


def unset_options(**options: object) -> frozenset[str]:
    """The names of the options of a built-in storage that were not given (their defaults in force)."""
    return frozenset(name for name, value in options.items() if value is UNSET)


def record_size_limit(storage: object) -> int | None:
    """The record size limit of a bot's ``storage=``: its ``max_record_size``, or :data:`DEFAULT_MAX_RECORD_SIZE` for
    a storage without one (a storage of your own, DEC-179)."""
    return check_max_record_size(getattr(storage, "max_record_size", DEFAULT_MAX_RECORD_SIZE))


def check_key(key: object) -> None:
    if not isinstance(key, str):
        raise TypeError(f"a storage key must be str, not {type(key).__name__}")


def check_value(value: object) -> None:
    if not isinstance(value, bytes):
        raise TypeError(f"a storage record must be bytes, not {type(value).__name__}")
