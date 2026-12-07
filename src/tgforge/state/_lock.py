"""Per-key locks of the state sessions (DEC-072, DEC-078): updates of one state key are not interleaved.

A lock exists only while an update holds it or waits for it: it is made by the first ``acquire`` of its key and dropped
by the last ``release``, so the table does not grow with the number of users. ``bot.state(...)`` never takes one.
"""

from __future__ import annotations

import asyncio
import threading
from typing import Generic, TypeVar

__all__: list[str] = []

_LockT = TypeVar("_LockT", threading.Lock, asyncio.Lock)


class _Held(Generic[_LockT]):
    """A key's lock and the number of updates holding it or waiting for it."""

    __slots__ = ("lock", "users")

    def __init__(self, lock: _LockT) -> None:
        self.lock = lock
        self.users = 0


class SyncKeyLocks:
    """``Bot``'s per-key locks: a ``threading.Lock`` per key, the table itself behind one short-held mutex."""

    __slots__ = ("_locks", "_mutex")

    def __init__(self) -> None:
        self._mutex = threading.Lock()
        self._locks: dict[str, _Held[threading.Lock]] = {}

    def acquire(self, key: str) -> None:
        """Wait until no other update holds ``key``, then hold it."""
        with self._mutex:
            held = self._locks.get(key)
            if held is None:
                held = self._locks[key] = _Held(threading.Lock())
            held.users += 1
        acquired = False
        try:
            acquired = held.lock.acquire()
        except BaseException:
            with self._mutex:
                if acquired:
                    held.lock.release()
                self._leave(key, held)
            raise

    def release(self, key: str) -> None:
        with self._mutex:
            held = self._locks[key]
            held.lock.release()
            self._leave(key, held)

    def _leave(self, key: str, held: _Held[threading.Lock]) -> None:
        held.users -= 1
        if not held.users:
            del self._locks[key]


class AsyncKeyLocks:
    """``AsyncBot``'s per-key locks: an ``asyncio.Lock`` per key, used from the event loop's thread only."""

    __slots__ = ("_locks",)

    def __init__(self) -> None:
        self._locks: dict[str, _Held[asyncio.Lock]] = {}

    async def acquire(self, key: str) -> None:
        """Wait until no other update holds ``key``, then hold it; a cancelled wait leaves nothing behind."""
        held = self._locks.get(key)
        if held is None:
            held = self._locks[key] = _Held(asyncio.Lock())
        held.users += 1
        acquired = False
        try:
            acquired = await held.lock.acquire()
        except BaseException:
            if acquired:
                held.lock.release()
            self._leave(key, held)
            raise

    def release(self, key: str) -> None:
        held = self._locks[key]
        held.lock.release()
        self._leave(key, held)

    def _leave(self, key: str, held: _Held[asyncio.Lock]) -> None:
        held.users -= 1
        if not held.users:
            del self._locks[key]
