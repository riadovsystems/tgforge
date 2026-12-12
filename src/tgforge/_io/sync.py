"""The primitives of ``Bot`` (DEC-162): over ``threading``, used from any thread.

``tgforge._io.aio`` has the same names for ``AsyncBot``.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

from tgforge._core.checks import sync_result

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


def wait_before_property(wait: Callable[[], object]) -> None:
    """``wait()`` before an object whose property needs it is handed out: ``Bot`` waits in the property itself
    (:func:`wait_in_property`, DEC-078), so nothing is done here."""


def sleep(seconds: float) -> None:
    """Pause the thread for ``seconds`` (``time.sleep``; other threads run meanwhile). The runtime looks it up at call
    time, so tests replace it."""
    time.sleep(seconds)


def run_blocking(function: Callable[_P, _T], *args: _P.args, **kwargs: _P.kwargs) -> _T:
    """``function(*args, **kwargs)``, a blocking call (a disk read or write), right here in the caller's thread."""
    return function(*args, **kwargs)


def function_result(value: _T, what: str) -> _T:
    """The result of a call of the user's function named by ``what``: a plain ``def``'s; an awaitable (a lambda
    returning a coroutine) is a ``TypeError``, as ``Bot`` never awaits."""
    result: _T = sync_result(value, what)
    return result


def filter_result(value: object, what: str) -> object:
    """The result of a filter's test named by ``what``: an awaitable (a ``func=`` lambda returning a coroutine) is a
    ``TypeError``, as ``Bot`` never awaits (DEC-052)."""
    result: object = sync_result(value, what)
    return result
