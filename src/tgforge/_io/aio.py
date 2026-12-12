"""The primitives of ``AsyncBot`` (DEC-162): over ``asyncio``, used from the event loop's thread only.

``tgforge._io.sync`` has the same names for ``Bot``.
"""

from __future__ import annotations

import asyncio
import inspect
from collections.abc import Awaitable, Callable
from typing import ParamSpec, TypeVar

__all__ = [
    "Lock",
    "Mutex",
    "filter_result",
    "function_result",
    "run_blocking",
    "sleep",
    "wait_before_property",
    "wait_in_property",
]

_P = ParamSpec("_P")
_T = TypeVar("_T")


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


async def wait_before_property(wait: Callable[[], Awaitable[object]]) -> None:
    """``wait()`` before an object whose property needs it is handed out: a property cannot await, so ``AsyncBot``
    awaits ``wait`` here (DEC-078); :func:`wait_in_property` then does nothing."""
    await wait()


async def sleep(seconds: float) -> None:
    """Pause the task for ``seconds`` (``asyncio.sleep``; other tasks run meanwhile). The runtime looks it up at call
    time, so tests replace it."""
    await asyncio.sleep(seconds)


async def run_blocking(function: Callable[_P, _T], *args: _P.args, **kwargs: _P.kwargs) -> _T:
    """``function(*args, **kwargs)``, a blocking call (a disk read or write), in a worker thread
    (``asyncio.to_thread``), so the event loop is not blocked."""
    return await asyncio.to_thread(function, *args, **kwargs)


async def function_result(value: Awaitable[_T], what: str) -> _T:
    """The result of a call of the user's function named by ``what``: an ``async def``'s, awaited."""
    return await value


async def filter_result(value: object, what: str) -> object:
    """The result of a filter's test named by ``what``: awaited when it is awaitable (a ``func=`` may be an ``async
    def`` or a plain ``def`` on ``AsyncBot``, DEC-052)."""
    if inspect.isawaitable(value):
        return await value
    return value
