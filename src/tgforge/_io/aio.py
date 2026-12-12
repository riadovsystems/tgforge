"""The primitives of ``AsyncBot`` (DEC-162): over ``asyncio``, used from the event loop's thread only.

``tgforge._io.sync`` has the same names for ``Bot``.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import threading
from collections.abc import Awaitable, Callable, Coroutine
from typing import TYPE_CHECKING, Any, ParamSpec, TypeVar

from tgforge._health_server import AsyncHealthServer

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


# --- receiving updates: stops, workers, the album timer, background work (DEC-182) -----------------------------------


def _running_loop() -> asyncio.AbstractEventLoop | None:
    try:
        return asyncio.get_running_loop()
    except RuntimeError:
        return None


def _call_in(loop: asyncio.AbstractEventLoop, function: Callable[[], object]) -> None:
    """``function()`` in ``loop``: right here when it is the running loop, else handed to it (an ``asyncio.Event`` is
    not thread-safe); nothing when that loop is closed."""
    if _running_loop() is loop:
        function()
    else:
        with contextlib.suppress(RuntimeError):  # the loop closed meanwhile: nothing left to wake
            loop.call_soon_threadsafe(function)


class Signal:
    """A stop of ``run_polling`` / ``run_webhook``: made in the running loop, set once from any thread or task,
    :meth:`is_set` at once, :meth:`wait` woken through its loop."""

    __slots__ = ("_event", "_flag", "_loop")

    def __init__(self) -> None:
        self._event = asyncio.Event()
        self._flag = False
        self._loop = asyncio.get_running_loop()

    def is_set(self) -> bool:
        """It was set, whatever the thread that set it."""
        return self._flag

    def set(self) -> None:
        self._flag = True
        _call_in(self._loop, self._event.set)

    async def wait(self, timeout: float | None = None) -> bool:
        """Wait until it is set, at most ``timeout`` seconds (``None``: no limit); whether it is set."""
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(self._event.wait(), timeout)
        return self._flag


async def pause(stop: Signal, delay: float) -> None:
    """The pause of ``run_polling`` after a failure, ``delay`` seconds; ``stop`` ends it early. The runtime looks it up
    at call time, so tests replace it."""
    with contextlib.suppress(TimeoutError):
        await asyncio.wait_for(stop.wait(), delay)


async def unless_stopped(stop: Signal, call: Callable[[], Awaitable[_T]]) -> _T | None:
    """The result of ``call()`` (a ``getUpdates`` long poll), or ``None`` when ``stop`` is set first: the call is then
    abandoned (cancelled) and an answer that came at the same time is left for the next run. Cancelled, it cancels
    the call."""
    fetch = asyncio.ensure_future(call())
    stopped = asyncio.ensure_future(stop.wait())
    try:
        await asyncio.wait((fetch, stopped), return_when=asyncio.FIRST_COMPLETED)
    finally:
        stopped.cancel()
        if not fetch.done():  # stopped, or this task cancelled: the call is abandoned
            fetch.cancel()
    if fetch.cancelled() or not fetch.done():
        await asyncio.wait((fetch,))
        if not fetch.cancelled():
            fetch.exception()  # it finished first after all: retrieved, its answer left for the next run
        return None
    return fetch.result()


def interrupted(error: BaseException) -> bool:
    """``error`` stops a run gracefully, as Ctrl+C does (DEC-047): on ``AsyncBot`` the task's cancellation
    (``asyncio.run`` cancels the main task on Ctrl+C)."""
    return isinstance(error, asyncio.CancelledError)


async def in_own_task(awaitable: Coroutine[Any, Any, _T]) -> _T:
    """Await ``awaitable`` in a new task: free of a cancellation already delivered to the caller, cancelled with it if
    the caller is cancelled again (a shutdown, DEC-047)."""
    return await asyncio.ensure_future(awaitable)


async def start_health_server(host: str, port: int, status: Callable[[], HealthStatus]) -> AsyncHealthServer:
    """The health endpoint of ``run_polling(health_port=…)`` (DEC-152), listening: ``asyncio.start_server`` in the
    running loop."""
    return await AsyncHealthServer.start(host, port, status)


class Workers:
    """The workers of ``run_polling`` / ``run_webhook`` (DEC-047, DEC-063): a task per submitted call, at most
    ``count`` at a time; :meth:`submit` waits for a free one.

    A ``BaseException`` that is not an ``Exception`` (the dispatch contains those) escaping a call, such as a
    ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler, is kept in :attr:`failure` (the first one) and
    ``on_failure`` is called, so the run can stop and raise it; ``asyncio.CancelledError`` is not (only :meth:`join`
    being cancelled, or :meth:`cancel`, cancels the tasks).
    """

    __slots__ = ("_on_failure", "_slots", "_tasks", "failure")

    def __init__(self, count: int, on_failure: Callable[[], object]) -> None:
        self._slots = asyncio.Semaphore(count)
        self._tasks: set[asyncio.Task[None]] = set()
        self._on_failure = on_failure
        self.failure: BaseException | None = None

    async def wait_free(self) -> None:
        """Return once a worker is free (without taking it)."""
        await self._slots.acquire()
        self._slots.release()

    async def submit(self, call: Callable[[], Awaitable[object]]) -> None:
        """Start ``call()`` as a task, waiting for a free worker first."""
        await self._slots.acquire()
        self._start(call)

    async def offer(self, call: Callable[[], Awaitable[object]], stop: Signal) -> bool:
        """Start ``call()`` as a task, waiting for a free worker unless ``stop`` is set first; ``False`` then
        (DEC-065)."""
        if not self._slots.locked():
            await self._slots.acquire()  # free now: does not wait
        else:
            acquire = asyncio.ensure_future(self._slots.acquire())
            stopped = asyncio.ensure_future(stop.wait())
            try:
                await asyncio.wait((acquire, stopped), return_when=asyncio.FIRST_COMPLETED)
            except BaseException:  # cancelled: a slot taken meanwhile is given back
                acquire.cancel()
                if acquire.done() and not acquire.cancelled():
                    self._slots.release()
                raise
            finally:
                stopped.cancel()
            if not acquire.done():  # stopped first
                acquire.cancel()
                await asyncio.wait((acquire,))
                if acquire.cancelled():
                    return False
        self._start(call)
        return True

    def _start(self, call: Callable[[], Awaitable[object]]) -> None:
        """Start ``call()`` in a slot already taken."""
        task = asyncio.ensure_future(self._run(call))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _run(self, call: Callable[[], Awaitable[object]]) -> None:
        try:
            await call()
        except asyncio.CancelledError:
            raise
        except BaseException as failure:  # noqa: BLE001 (kept and raised by the run)
            if self.failure is None:
                self.failure = failure
            self._on_failure()
        finally:
            self._slots.release()

    async def wait_idle(self) -> None:
        """Return once no call runs; the workers stay. Cancelled, it cancels the tasks in flight."""
        if self._tasks:
            await asyncio.gather(*self._tasks, return_exceptions=True)

    async def join(self) -> None:
        """Wait for the tasks in flight; cancelled, it cancels them."""
        await self.wait_idle()

    async def cancel(self) -> None:
        """Cancel the tasks in flight and wait until none is left (a shutdown cancelled a second time, DEC-047)."""
        while self._tasks:
            for task in self._tasks:
                task.cancel()
            await self.join()


class Wake:
    """Wakes the album timer (DEC-109): :meth:`wait` is called with ``condition`` held and lets it go meanwhile (as
    ``threading.Condition.wait`` does); :meth:`set`, from any thread, ends the wait."""

    __slots__ = ("_condition", "_event", "_loop")

    def __init__(self, condition: threading.Condition) -> None:
        self._condition = condition
        self._event = asyncio.Event()
        self._loop: asyncio.AbstractEventLoop | None = None  # the loop of the last wait

    async def wait(self, timeout: float | None) -> None:
        """Wait until :meth:`set` or for ``timeout`` seconds (``None``: no limit), ``condition`` let go meanwhile; the
        caller checks again what it waits for."""
        self._loop = asyncio.get_running_loop()
        self._event.clear()
        self._condition.release()
        try:
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(self._event.wait(), timeout)
        finally:
            self._condition.acquire()

    def set(self) -> None:
        loop = self._loop
        if loop is None:  # nobody waited yet
            self._event.set()
        else:
            _call_in(loop, self._event.set)


class Task:
    """A piece of work running on its own (the album timer, DEC-109): a task of the running loop."""

    __slots__ = ("_task",)

    def __init__(self, work: Callable[[], Coroutine[Any, Any, None]], name: str) -> None:
        self._task = asyncio.get_running_loop().create_task(work(), name=name)

    def running_here(self) -> bool:
        """It runs, in the running loop (a task of a loop that has ended never runs again)."""
        return not self._task.done() and self._task.get_loop() is _running_loop()

    def done(self) -> bool:
        return self._task.done()

    async def stop(self) -> bool:
        """Cancel it and wait for its end; ``True`` unless it had ended."""
        if self._task.done():
            return False
        self._task.cancel()
        await asyncio.wait((self._task,))
        return True


def detach(work: Callable[[], Awaitable[None]], name: str, tasks: set[Any]) -> None:
    """Run ``work()`` on its own, nobody waiting for it (an album dispatched outside the workers, DEC-109): a task of
    the running loop, kept in ``tasks`` while it runs."""
    task = asyncio.ensure_future(work())
    tasks.add(task)
    task.add_done_callback(tasks.discard)


async def _run_background(
    function: Callable[..., Awaitable[_T]],
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    report: Callable[[Exception], Awaitable[object]],
) -> _T:
    """The task of ``run_in_background``: an ``Exception`` reaches the error handler before the task ends."""
    try:
        return await function(*args, **kwargs)
    except Exception as error:
        await report(error)
        raise


class Background:
    """The work of ``run_in_background`` not done yet (DEC-094, DEC-112): tasks of the running loop."""

    __slots__ = ("_tasks",)

    def __init__(self) -> None:
        self._tasks: set[asyncio.Task[Any]] = set()

    def __len__(self) -> int:
        return len(self._tasks)

    def start(
        self,
        function: Callable[..., Awaitable[_T]],
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
        what: str,
        report: Callable[[Exception], Awaitable[object]],
    ) -> asyncio.Task[_T]:
        """Start ``function(*args, **kwargs)`` as a task of the running loop; an ``Exception`` goes to ``report``
        (named ``what`` there) and stays the task's. Outside a running loop, a ``RuntimeError``."""
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            raise RuntimeError(
                "run_in_background needs a running event loop: call it from an async def handler or coroutine"
            ) from None
        task = loop.create_task(_run_background(function, args, kwargs, report))
        self._tasks.add(task)
        task.add_done_callback(self._done)
        return task

    def _done(self, task: asyncio.Task[Any]) -> None:
        self._tasks.discard(task)
        if not task.cancelled():
            task.exception()  # retrieved: the error handler had it, asyncio does not log it again

    def _pending(self) -> list[asyncio.Task[Any]]:
        """The tasks of the running loop, the calling task excepted."""
        loop, own = asyncio.get_running_loop(), asyncio.current_task()
        return [task for task in self._tasks if task is not own and task.get_loop() is loop]

    async def wait(self) -> None:
        """Wait until no task of the running loop is left, tasks started while waiting included, the calling task
        excepted; cancelled, it cancels them and waits for them before re-raising."""
        try:
            while tasks := self._pending():
                await asyncio.wait(tasks)
        except asyncio.CancelledError:
            await self.cancel()
            raise

    async def cancel(self) -> None:
        """Cancel the tasks of the running loop (the calling task excepted) and wait until none is left."""
        while tasks := self._pending():
            for task in tasks:
                task.cancel()
            await asyncio.wait(tasks)
