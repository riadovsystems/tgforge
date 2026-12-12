"""The primitives of ``AsyncBot`` (DEC-162): over ``asyncio``, used from the event loop's thread only.

``tgforge._io.sync`` has the same names for ``Bot``.
"""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

__all__ = ["Lock", "Mutex", "wait_in_property"]


class Lock:
    """A lock held across waits: an ``asyncio.Lock``."""

    __slots__ = ("_lock",)

    def __init__(self) -> None:
        self._lock = asyncio.Lock()

    async def acquire(self) -> bool:
        """Wait until the lock is free, then hold it; ``True``."""
        return await self._lock.acquire()

    def release(self) -> None:
        self._lock.release()


class Mutex:
    """A short-held guard of state shared between threads, entered with ``with``: nothing to guard against in the event
    loop's one thread, so entering it does nothing."""

    __slots__ = ()

    def __enter__(self) -> None:
        return None

    def __exit__(self, *exc_info: object) -> None:
        return None


def wait_in_property(wait: Callable[[], Awaitable[object]]) -> None:
    """``wait()`` where a property needs it: a property cannot await, so on ``AsyncBot`` the caller awaited ``wait``
    before handing the object out (DEC-078), and nothing is done here."""
