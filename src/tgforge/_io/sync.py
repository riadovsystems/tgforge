"""The primitives of ``Bot`` (DEC-162): over ``threading``, used from any thread.

``tgforge._io.aio`` has the same names for ``AsyncBot``.
"""

from __future__ import annotations

import threading
from collections.abc import Callable

__all__ = ["Lock", "Mutex", "wait_in_property"]


class Lock:
    """A lock held across waits: a ``threading.Lock``."""

    __slots__ = ("_lock",)

    def __init__(self) -> None:
        self._lock = threading.Lock()

    def acquire(self) -> bool:
        """Wait until the lock is free, then hold it; ``True``."""
        return self._lock.acquire()

    def release(self) -> None:
        self._lock.release()


class Mutex:
    """A short-held guard of state shared between threads, entered with ``with``: a ``threading.Lock``."""

    __slots__ = ("_lock",)

    def __init__(self) -> None:
        self._lock = threading.Lock()

    def __enter__(self) -> None:
        self._lock.acquire()

    def __exit__(self, *exc_info: object) -> None:
        self._lock.release()


def wait_in_property(wait: Callable[[], object]) -> None:
    """``wait()`` where a property needs it: ``Bot`` waits right there."""
    wait()
