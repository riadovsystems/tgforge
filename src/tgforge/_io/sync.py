"""The primitives of ``Bot`` (DEC-162): over ``threading``, used from any thread.

``tgforge._io.aio`` has the same names for ``AsyncBot``.
"""

from __future__ import annotations

import _socket
import concurrent.futures
import contextlib
import contextvars
import functools
import logging
import queue
import socket
import socketserver
import ssl
import sys
import threading
import time
from collections.abc import Callable, Generator
from concurrent.futures import Future
from typing import TYPE_CHECKING, Any, Final, ParamSpec, TypeAlias, TypeVar

from tgforge._core.checks import sync_result
from tgforge._core.webhook import LINGER

if TYPE_CHECKING:
    from tgforge._core.webhook import ConnectionSlots

__all__ = [
    "Background",
    "Connection",
    "Lock",
    "Mutex",
    "Server",
    "Signal",
    "Task",
    "Wake",
    "Workers",
    "detach",
    "filter_result",
    "function_result",
    "in_own_task",
    "interrupted",
    "listen",
    "pause",
    "run_blocking",
    "sleep",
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


# --- serving connections: run_webhook's server and the health endpoint (DEC-183) ------------------------------------


def _receive(connection: socket.socket, deadline: float | None, size: int) -> bytes:
    """``connection.recv(size)`` within ``deadline`` (``time.monotonic()``; ``None``: the socket's timeout): the
    socket's timeout is what is left of it, so a client sending a byte at a time cannot stretch it; ``TimeoutError``
    once it has passed."""
    if deadline is not None:
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("the deadline has passed")
        connection.settimeout(left)
    return connection.recv(size)


def _abort(connection: socket.socket) -> None:
    """End a connection from another thread: a read blocked on it fails at once (the ``ssl`` layer is bypassed, so a
    TLS socket is not changed under the thread that reads it).

    ``shutdown`` wakes a blocked read on Linux and macOS. On Windows it does not (only a read that starts after it
    fails), so the handle is also closed there, which cancels the read; the C-level ``close`` is used, which leaves
    the ``socket`` object to its thread. Elsewhere the descriptor is left to its thread: closing it under a blocked
    read would not wake the read, and the number could be reused meanwhile.
    """
    with contextlib.suppress(OSError):
        socket.socket.shutdown(connection, socket.SHUT_RDWR)
    if sys.platform == "win32":
        with contextlib.suppress(OSError):
            _socket.socket.close(connection)


def _end(connection: socket.socket) -> None:
    """Close a connection that was served: end the answer (``FIN``), read and drop what the client still sends for at
    most ``LINGER`` seconds (closing with unread input resets the connection under an answer not yet read), then
    close it."""
    deadline = time.monotonic() + LINGER
    with contextlib.suppress(OSError):
        socket.socket.shutdown(connection, socket.SHUT_WR)
        while (left := deadline - time.monotonic()) > 0:
            connection.settimeout(left)
            if not connection.recv(65536):
                break
    with contextlib.suppress(OSError):
        connection.shutdown(socket.SHUT_WR)
    with contextlib.suppress(OSError):
        connection.close()


def _failed(name: str) -> None:
    """A ``DEBUG`` record of a connection that failed otherwise than by a dropped read (no traceback on stderr)."""
    logging.getLogger(f"tgforge.{name}").debug("%s: connection failed (%s)", name, type(sys.exc_info()[1]).__name__)


class Connection:
    """One connection of a :class:`Server`, read and answered by its ``serve``: a socket read in the connection's
    thread, each read bounded by the deadline of :meth:`reading`."""

    __slots__ = ("_buffer", "_deadline", "_request_deadline", "cut_off", "server", "socket")

    def __init__(self, server: Server, stream: socket.socket) -> None:
        self.server = server
        self.socket = stream
        self.cut_off = False
        """Whether the connection was cut off while :meth:`reading` (set when it ends): on ``Bot`` a shutdown can
        cut it off just as the request has been read; on ``AsyncBot`` a cut-off read raises instead."""
        self._buffer = b""
        self._deadline: float | None = None
        self._request_deadline = 0.0

    @contextlib.contextmanager
    def reading(self, head_timeout: float, request_timeout: float) -> Generator[None, None, None]:
        """Read the request within its deadlines, from now: the head within ``head_timeout`` seconds, the whole of it
        within ``request_timeout`` (once :meth:`head_read` is called); past one, the read in progress fails with
        ``TimeoutError``. A server closing with ``finish`` cuts the read off (on ``AsyncBot`` its task is cancelled).
        On ``Bot`` the TLS handshake comes first, within the same deadlines."""
        start = time.monotonic()
        self._deadline, self._request_deadline = start + head_timeout, start + request_timeout
        try:
            if isinstance(self.socket, ssl.SSLSocket):  # in the connection's thread, under its deadline
                self.socket.settimeout(max(self._deadline - time.monotonic(), 0.001))
                self.socket.do_handshake()
            yield
        finally:
            self._deadline = None
            self.cut_off = not self.server.stop_reading(self)

    def head_read(self) -> None:
        """The request head has been read: the rest of the request has until the request deadline."""
        if self._deadline is not None:
            self._deadline = self._request_deadline

    def read_line(self) -> bytes | None:
        """The next line, with its ``\\n``; ``None`` when it is longer than the server's ``line_limit``. The end of the
        stream first: ``Bot`` returns what came before it (no ``\\n``), ``AsyncBot`` raises ``IncompleteReadError``
        (an ``EOFError``)."""
        limit = self.server.line_limit + 1
        while True:
            end = self._buffer.find(b"\n", 0, limit)
            if end >= 0:
                line, self._buffer = self._buffer[: end + 1], self._buffer[end + 1 :]
                return line
            if len(self._buffer) >= limit:
                self._buffer = self._buffer[limit:]
                return None
            chunk = _receive(self.socket, self._deadline, 65536)
            if not chunk:  # the end of the stream
                line, self._buffer = self._buffer, b""
                return line
            self._buffer += chunk

    def read(self, size: int) -> bytes:
        """At most ``size`` bytes, as soon as some have come; ``b""`` at the end of the stream."""
        if self._buffer:
            data, self._buffer = self._buffer[:size], self._buffer[size:]
            return data
        return _receive(self.socket, self._deadline, size)

    def read_exactly(self, size: int) -> bytes:
        """``size`` bytes. The end of the stream first: ``Bot`` returns fewer, ``AsyncBot`` raises
        ``IncompleteReadError`` (an ``EOFError``)."""
        while len(self._buffer) < size:
            chunk = _receive(self.socket, self._deadline, size - len(self._buffer))
            if not chunk:
                break
            self._buffer += chunk
        data, self._buffer = self._buffer[:size], self._buffer[size:]
        return data

    def answer(self, data: bytes) -> None:
        """Write the answer, within the server's ``timeout``, then read and drop what the client still sends for at
        most ``LINGER`` seconds (closing a socket with unread input would reset the connection under the answer). On
        ``Bot`` a failed write raises ``OSError``; ``AsyncBot`` drops the connection silently (``Bot`` lingers when
        the connection ends, whatever ended it)."""
        self.socket.settimeout(self.server.timeout)
        self.socket.sendall(data)


_Request: TypeAlias = "socket.socket | tuple[bytes, socket.socket]"
"""A request of a ``socketserver`` server: a connection; a datagram server's is ``(data, socket)``."""


def _stream(request: _Request) -> socket.socket:
    """The connection of a request: a TCP server's requests are sockets."""
    if isinstance(request, tuple):
        raise TypeError("the server takes TCP connections, not datagrams")
    return request


class _Listener(socketserver.TCPServer):
    """The listening socket of a :class:`Server` and its accept loop (``handle_request``, returning at least every
    :data:`_TICK` seconds): a connection takes a slot, then a daemon thread of its own."""

    allow_reuse_address = sys.platform != "win32"  # on Windows SO_REUSEADDR lets a second server take the port

    def __init__(self, address: tuple[str, int], owner: Server, ssl_context: ssl.SSLContext | None) -> None:
        self.owner = owner
        self.timeout = _TICK
        super().__init__(address, socketserver.BaseRequestHandler)
        if ssl_context is not None:  # the handshake happens in the connection's thread, under its deadline
            self.socket = ssl_context.wrap_socket(self.socket, server_side=True, do_handshake_on_connect=False)

    def process_request(self, request: _Request, client_address: object) -> None:
        owner = self.owner
        if not owner.slots.take(client_address):  # too many connections: this one is closed at once
            self.close_request(request)
            return
        thread = threading.Thread(
            target=owner.handle, args=(_stream(request), client_address), name=f"tgforge-{owner.name}", daemon=True
        )
        with owner.lock:
            owner.threads.add(thread)
        try:
            thread.start()
        except BaseException:  # no thread (can't start new thread): give everything back, close() must not join it
            with owner.lock:
                owner.threads.discard(thread)
            owner.slots.give(client_address)
            self.close_request(request)
            raise

    def shutdown_request(self, request: _Request) -> None:
        _end(_stream(request))

    def handle_error(self, request: object, client_address: object) -> None:
        # The default prints a traceback to stderr; the connection's own failures are records already.
        _failed(self.owner.name)


class Server:
    """A listening TCP server (:func:`listen`): ``Bot``'s accepts connections in the thread of
    :meth:`serve_until` (or a daemon thread of its own), a daemon thread per connection (:meth:`handle`), at most what
    ``slots`` allows (more are closed at once, unread), each handed to ``serve``. ``name`` is the server's
    (``"webhook"``, ``"health"``): its logger ``tgforge.<name>`` and, on ``Bot``, its threads ``tgforge-<name>``;
    ``timeout`` bounds an answer's write and the close; ``line_limit`` is the longest line
    :meth:`Connection.read_line` reads."""

    __slots__ = (
        "closing",
        "line_limit",
        "listener",
        "lock",
        "name",
        "reading",
        "serve",
        "slots",
        "stop",
        "thread",
        "threads",
        "timeout",
    )

    def __init__(
        self,
        serve: Callable[[Connection], object],
        slots: ConnectionSlots,
        name: str,
        timeout: float,
        line_limit: int,
    ) -> None:
        self.serve = serve
        self.slots = slots
        self.name = name
        self.timeout = timeout
        self.line_limit = line_limit
        self.listener: _Listener | None = None
        self.lock = threading.Lock()  # guards the sets below and closing
        self.threads: set[threading.Thread] = set()  # the connections' threads
        self.reading: set[Connection] = set()  # the connections still reading their request
        self.closing = False
        self.stop: Signal | None = None  # ends the accept thread of listen(in_background=True)
        self.thread: threading.Thread | None = None  # that thread

    @property
    def address(self) -> tuple[str, int]:
        """The host and port it listens on (the port the system chose for port 0)."""
        if self.listener is None:
            raise RuntimeError("the server does not listen")
        return str(self.listener.server_address[0]), int(self.listener.server_address[1])

    def handle(self, stream: socket.socket, peer: object) -> None:
        """One connection from ``peer``: on ``AsyncBot`` its task, which takes a slot (closed at once without one, or
        once the server is closing); handed to ``serve``; closed at the end, its slot given back. On ``Bot`` the
        connection's thread, its slot taken before the thread started; lingers before the close."""
        try:
            connection = Connection(self, stream)
            if self.start_reading(connection):
                try:
                    self.serve(connection)
                finally:
                    self.stop_reading(connection)
        except Exception:  # noqa: BLE001 (a record, as socketserver's handle_error)
            _failed(self.name)
        finally:
            try:
                _end(stream)
            finally:  # whatever the close did: the slot and the thread are given back, close() must not wait for it
                with self.lock:
                    self.threads.discard(threading.current_thread())
                self.slots.give(peer)

    def serve_until(self, stop: Signal) -> None:
        """Serve until ``stop`` is set: on ``AsyncBot`` the loop serves, this waits; on ``Bot`` the calling thread
        accepts the connections, checking ``stop`` (and for Ctrl+C) every half second."""
        listener = self.listener
        if listener is None:
            raise RuntimeError("the server does not listen")
        while not stop.is_set():
            listener.handle_request()

    def close(self, finish: bool) -> None:  # noqa: FBT001 (one flag, always passed by name)
        """Stop listening. With ``finish`` the connections still reading their request are cut off and the others are
        answered and waited for (``run_webhook``); without it every connection in progress is left to end on its own
        within its deadline (``Bot``) or cancelled (``AsyncBot``, the health endpoint)."""
        if self.stop is not None and self.thread is not None:
            self.stop.set()
            while self.thread.is_alive():
                self.thread.join(_TICK)
        if self.listener is not None:
            self.listener.server_close()
        if not finish:
            return
        with self.lock:
            self.closing = True
            reading = list(self.reading)
        for connection in reading:
            self.abort_reading(connection)
        while True:
            with self.lock:
                threads = list(self.threads)
            if not threads:
                return
            for thread in threads:
                thread.join(_TICK)

    def start_reading(self, connection: Connection) -> bool:
        """``connection`` starts reading its request; ``False`` once the server is closing."""
        with self.lock:
            if self.closing:
                return False
            self.reading.add(connection)
            return True

    def stop_reading(self, connection: Connection) -> bool:
        """``connection`` has read its request (or failed to); ``False`` when it was cut off first
        (:meth:`abort_reading`). On ``AsyncBot`` a cut-off read raised in its task, so this is ``True``."""
        with self.lock:
            if connection not in self.reading:
                return False
            self.reading.discard(connection)
            return True

    def abort_reading(self, connection: Connection) -> None:
        """Cut off ``connection`` if it is still reading its request (on ``AsyncBot`` its task is cancelled); one that
        has read it is left alone, so a request is either cut off or handed over, never both."""
        with self.lock:
            if connection not in self.reading:
                return
            self.reading.discard(connection)
            _abort(connection.socket)


def listen(  # noqa: PLR0913 (the server's options, by name)
    host: str,
    port: int,
    serve: Callable[[Connection], object],
    slots: ConnectionSlots,
    name: str,
    *,
    timeout: float,
    line_limit: int,
    ssl_context: ssl.SSLContext | None = None,
    handshake_timeout: float | None = None,
    in_background: bool = False,
) -> Server:
    """A :class:`Server` listening on ``host``:``port`` (``OSError`` when it cannot): ``asyncio.start_server`` in the
    running loop, which serves it from now on, ``in_background`` or not (on ``Bot`` a daemon thread serves it with
    ``in_background``, otherwise :meth:`Server.serve_until`). ``ssl_context`` serves TLS, its handshake within
    ``handshake_timeout`` (before the connection's task starts; on ``Bot`` within the connection's read deadlines)."""
    server = Server(serve, slots, name, timeout, line_limit)
    server.listener = _Listener((host, port), server, ssl_context)
    if in_background:
        stop = server.stop = Signal()
        server.thread = threading.Thread(target=server.serve_until, args=(stop,), name=f"tgforge-{name}", daemon=True)
        server.thread.start()
    return server
