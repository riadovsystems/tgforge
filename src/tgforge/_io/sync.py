"""The primitives of ``Bot`` (DEC-162): over ``threading``, used from any thread.

``tgforge._io.aio`` has the same names for ``AsyncBot``.
"""

from __future__ import annotations

import concurrent.futures
import contextvars
import functools
import queue
import threading
import time
from collections.abc import Callable
from concurrent.futures import Future
from typing import TYPE_CHECKING, Any, Final, ParamSpec, TypeVar

from tgforge._core.checks import sync_result
from tgforge._health_server import HealthServer

if TYPE_CHECKING:
    from tgforge.health import HealthStatus

__all__ = [
    "Background",
    "Lock",
    "Mutex",
    "Signal",
    "Task",
    "Wake",
    "Workers",
    "detach",
    "filter_result",
    "function_result",
    "in_own_task",
    "interrupted",
    "pause",
    "run_blocking",
    "sleep",
    "start_health_server",
    "unless_stopped",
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


# --- receiving updates: stops, workers, the album timer, background work (DEC-182) -----------------------------------

_TICK: Final = 0.5
"""Seconds between checks for Ctrl+C while the main thread of ``Bot.run_polling`` / ``Bot.run_webhook`` waits for its
workers, its album timer or its background work, or pauses after a failure (a bare lock wait may not see it on Windows,
DEC-169); a wait ends as soon as what it waits for happens, not at the next tick."""


class Signal:
    """A stop of ``run_polling`` / ``run_webhook``: a ``threading.Event``, set once from any thread."""

    __slots__ = ("_event",)

    def __init__(self) -> None:
        self._event = threading.Event()

    def is_set(self) -> bool:
        """It was set."""
        return self._event.is_set()

    def set(self) -> None:
        self._event.set()

    def wait(self, timeout: float | None = None) -> bool:
        """Wait until it is set, at most ``timeout`` seconds (``None``: no limit); whether it is set."""
        return self._event.wait(timeout)


def pause(stop: Signal, delay: float) -> None:
    """The pause of ``run_polling`` after a failure, ``delay`` seconds; ``stop`` ends it early. The runtime looks it up
    at call time, so tests replace it.

    Waits in steps of :data:`_TICK` (DEC-169): a bare ``Event.wait(delay)`` does not see Ctrl+C on Windows before
    Python 3.14, so a 30 s pause or a ``retry_after`` would hold the ``KeyboardInterrupt`` back until it ends."""
    left = delay
    while left > 0 and not stop.wait(min(left, _TICK)):
        left -= _TICK


def unless_stopped(stop: Signal, call: Callable[[], _T]) -> _T | None:
    """The result of ``call()`` (a ``getUpdates`` long poll): ``Bot`` cannot abandon a request in progress, so a stop
    is seen when it returns (DEC-176) and this never returns ``None``."""
    return call()


def interrupted(error: BaseException) -> bool:
    """``error`` stops a run gracefully (DEC-047): on ``Bot`` a ``KeyboardInterrupt`` (Ctrl+C)."""
    return isinstance(error, KeyboardInterrupt)


def in_own_task(awaitable: _T) -> _T:
    """What the call made: ``Bot`` has no tasks, nothing to free from a cancellation."""
    return awaitable


def start_health_server(host: str, port: int, status: Callable[[], HealthStatus]) -> HealthServer:
    """The health endpoint of ``run_polling(health_port=…)`` (DEC-152), listening: a server in a daemon thread."""
    server = HealthServer(host, port, status)
    server.start()
    return server


def _acquire(lock: threading.Semaphore) -> None:
    """Acquire ``lock`` in steps of :data:`_TICK`, so a Ctrl+C in the main thread is not held up (Windows)."""
    while not lock.acquire(timeout=_TICK):
        pass


def _serve(calls: queue.SimpleQueue[Callable[[], object] | None], run: Callable[[Callable[[], object]], None]) -> None:
    """A worker thread: runs the calls handed to it until ``None``."""
    while (call := calls.get()) is not None:
        run(call)


class Workers:
    """The workers of ``run_polling`` / ``run_webhook`` (DEC-047, DEC-063): ``count`` daemon threads running submitted
    calls, at most ``count`` at a time; :meth:`submit` waits for a free one.

    A ``BaseException`` that is not an ``Exception`` (the dispatch contains those) escaping a call, such as a
    ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler, is kept in :attr:`failure` (the first one) and
    ``on_failure`` is called, so the run can stop and raise it. Daemon threads: a handler stuck forever does not keep
    the process alive once the run has been interrupted a second time.
    """

    __slots__ = ("_calls", "_closed", "_on_failure", "_slots", "_threads", "failure")

    def __init__(self, count: int, on_failure: Callable[[], object]) -> None:
        self._slots = threading.Semaphore(count)
        self._calls: queue.SimpleQueue[Callable[[], object] | None] = queue.SimpleQueue()
        self._on_failure = on_failure
        self._closed = False
        self.failure: BaseException | None = None
        self._threads = [
            threading.Thread(
                target=functools.partial(_serve, self._calls, self._run), name=f"tgforge-worker-{number}", daemon=True
            )
            for number in range(1, count + 1)
        ]
        for thread in self._threads:
            thread.start()

    def wait_free(self) -> None:
        """Return once a worker is free (without taking it)."""
        _acquire(self._slots)
        self._slots.release()

    def submit(self, call: Callable[[], object]) -> None:
        """Hand ``call`` to a worker, waiting for a free one."""
        _acquire(self._slots)
        self._start(call)

    def offer(self, call: Callable[[], object], stop: Signal) -> bool:
        """Hand ``call`` to a worker, waiting for a free one unless ``stop`` is set first; ``False`` then (DEC-065)."""
        while not self._slots.acquire(timeout=_TICK):
            if stop.is_set():
                return False
        self._start(call)
        return True

    def _start(self, call: Callable[[], object]) -> None:
        """Hand ``call`` to a worker, in a slot already taken."""
        self._calls.put(call)

    def _run(self, call: Callable[[], object]) -> None:
        try:
            call()
        except BaseException as failure:  # noqa: BLE001 (kept and raised by the run)
            if self.failure is None:
                self.failure = failure
            self._on_failure()
        finally:
            self._slots.release()

    def wait_idle(self) -> None:
        """Return once no worker runs a call (all of them free at the same time); the workers stay."""
        for _ in self._threads:
            _acquire(self._slots)
        for _ in self._threads:
            self._slots.release()

    def join(self) -> None:
        """Let the workers finish the calls handed to them, then end them; a second call only waits."""
        if not self._closed:
            self._closed = True
            for _ in self._threads:
                self._calls.put(None)
        for thread in self._threads:
            while thread.is_alive():
                thread.join(_TICK)

    def cancel(self) -> None:
        """Nothing: a thread cannot be cancelled (a second Ctrl+C leaves the daemon threads to the process's exit)."""


class Wake:
    """Wakes the album timer (DEC-109): :meth:`wait` is ``condition.wait``, called with ``condition`` held;
    :meth:`set`, from any thread, notifies it."""

    __slots__ = ("_condition",)

    def __init__(self, condition: threading.Condition) -> None:
        self._condition = condition

    def wait(self, timeout: float | None) -> None:
        """Wait until :meth:`set` (or another notification of ``condition``) or for ``timeout`` seconds (``None``: no
        limit), a tick at most (Ctrl+C on Windows, DEC-169); the caller checks again what it waits for."""
        self._condition.wait(_TICK if timeout is None else min(timeout, _TICK))

    def set(self) -> None:
        with self._condition:
            self._condition.notify_all()


class Task:
    """A piece of work running on its own (the album timer, DEC-109): a daemon thread."""

    __slots__ = ("_thread",)

    def __init__(self, work: Callable[[], None], name: str) -> None:
        self._thread = threading.Thread(target=work, name=name, daemon=True)
        self._thread.start()

    def running_here(self) -> bool:
        """It runs (a thread serves every caller)."""
        return self._thread.is_alive()

    def done(self) -> bool:
        return not self._thread.is_alive()

    def stop(self) -> bool:
        """Nothing: a thread cannot be stopped; ``False``."""
        return False


def detach(work: Callable[[], None], name: str, tasks: set[Any]) -> None:
    """Run ``work()`` on its own, nobody waiting for it (an album dispatched outside the workers, DEC-109): a daemon
    thread of its own (``tasks`` is for ``AsyncBot``, which has to keep its tasks)."""
    threading.Thread(target=work, name=name, daemon=True).start()


_background: Final = threading.local()
"""``future``: the :class:`~concurrent.futures.Future` of the ``Bot.run_in_background`` work running in this thread,
so that waiting for background work from inside it does not wait for itself (DEC-112)."""


def _run_background(
    future: Future[_T],
    context: contextvars.Context,
    function: Callable[..., _T],
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    what: str,
    report: Callable[[Exception], object],
) -> None:
    """The thread of ``run_in_background``: an ``Exception`` reaches the error handler before the future is done, so
    whoever waits for the future sees the report made."""
    if not future.set_running_or_notify_cancel():  # cancelled before it started
        return
    _background.future = future
    try:
        result = sync_result(context.run(function, *args, **kwargs), what)
    except BaseException as error:  # noqa: BLE001 (kept as the future's exception)
        if isinstance(error, Exception):
            report(error)
        future.set_exception(error)
    else:
        future.set_result(result)
    finally:
        _background.future = None


class Background:
    """The work of ``run_in_background`` not done yet (DEC-094, DEC-112): futures of daemon threads."""

    __slots__ = ("_futures", "_lock")

    def __init__(self) -> None:
        self._lock = threading.Lock()  # guards the set below
        self._futures: set[Future[Any]] = set()

    def __len__(self) -> int:
        with self._lock:
            return len(self._futures)

    def start(
        self,
        function: Callable[..., _T],
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
        what: str,
        report: Callable[[Exception], object],
    ) -> Future[_T]:
        """Run ``function(*args, **kwargs)`` in a daemon thread of its own; an ``Exception`` goes to ``report`` and
        stays the future's; an awaitable result is a ``TypeError`` naming ``what``."""
        future: Future[_T] = Future()
        call = functools.partial(
            _run_background, future, contextvars.copy_context(), function, args, kwargs, what, report
        )
        with self._lock:
            self._futures.add(future)
        future.add_done_callback(self._done)
        threading.Thread(target=call, name="tgforge-background", daemon=True).start()
        return future

    def _done(self, task: Future[Any]) -> None:
        with self._lock:
            self._futures.discard(task)

    def _pending(self) -> list[Future[Any]]:
        """The work not done, that of the calling thread excepted."""
        own = getattr(_background, "future", None)
        with self._lock:
            return [future for future in self._futures if future is not own and not future.done()]

    def wait(self) -> None:
        """Wait until no background work is left, work started while waiting included; called from a piece of
        background work, it does not wait for that piece. A ``KeyboardInterrupt`` stops the waiting (DEC-063)."""
        while pending := self._pending():
            concurrent.futures.wait(pending, timeout=_TICK)  # a tick at most: Ctrl+C is seen on Windows too

    def cancel(self) -> None:
        """Nothing: a thread cannot be cancelled."""
