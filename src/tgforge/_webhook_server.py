"""The built-in server of ``run_webhook`` (DEC-065). Internal (DEC-124): the public names are in
:mod:`tgforge.webhook`. What does no I/O (the head parsing, the answers, the endpoint check, the connection slots) is in
:mod:`tgforge._core.webhook` (DEC-162); here are the sockets, threads, tasks and deadlines."""

from __future__ import annotations

import _socket
import asyncio
import contextlib
import socket
import socketserver
import ssl
import sys
import threading
import time
from http import HTTPStatus
from http.server import ThreadingHTTPServer
from socketserver import StreamRequestHandler
from typing import TYPE_CHECKING, Final, TypeAlias, cast

from tgforge._core.webhook import MAX_LINE, Endpoint, Head, Slots, response
from tgforge._core.webhook import logger as _logger

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

__all__: list[str] = []

# --- the built-in server of run_webhook (DEC-048, DEC-065, DEC-124) ------------------------------------------------


REQUEST_TIMEOUT: Final = 10.0
"""Seconds a client has to send a whole request (the TLS handshake included); then the connection is dropped."""

HEAD_TIMEOUT: Final = 5.0
"""Seconds a client has to send the request line and headers (the TLS handshake included), within
:data:`REQUEST_TIMEOUT`; then the connection is dropped (DEC-159)."""

_TICK: Final = 0.5
"""Seconds between checks for a stop (and for Ctrl+C on Windows) while ``Bot.run_webhook`` waits."""

LINGER: Final = 1.0
"""Seconds input is still read and thrown away after an answer, before the connection is closed: closing a socket
with unread input resets the connection, and the client could lose the answer (a 403 to a request whose body was not
read)."""


def _abort(connection: socket.socket) -> None:
    """End a connection from another thread: a read blocked on it fails at once (the ``ssl`` layer is bypassed, so a
    TLS socket is not changed under the thread that reads it).

    ``shutdown`` wakes a blocked read on Linux and macOS. On Windows it does not (only a read that starts after it
    fails), so the handle is also closed there, which cancels the read; the C-level ``close`` is used because
    ``socket.close`` waits for the handler's ``makefile`` files. Elsewhere the descriptor is left to its thread: closing
    it under a blocked read would not wake the read, and the number could be reused meanwhile.
    """
    with contextlib.suppress(OSError):
        socket.socket.shutdown(connection, socket.SHUT_RDWR)
    if sys.platform == "win32":
        with contextlib.suppress(OSError):
            _socket.socket.close(connection)


def linger(connection: socket.socket) -> None:
    """End the answer (``FIN``), then read and drop what the client still sends, for at most :data:`LINGER`
    seconds, so that closing does not reset the connection under an answer not yet read."""
    deadline = time.monotonic() + LINGER
    with contextlib.suppress(OSError):
        socket.socket.shutdown(connection, socket.SHUT_WR)
        while (left := deadline - time.monotonic()) > 0:
            connection.settimeout(left)
            if not connection.recv(65536):
                return


class _RequestHandler(StreamRequestHandler):
    """One connection of ``Bot.run_webhook``: one request, read within :data:`REQUEST_TIMEOUT`, then the answer."""

    timeout = REQUEST_TIMEOUT  # per socket operation; the deadline of handle() bounds the whole request

    @property
    def webhook_server(self) -> WebhookServer:
        """``self.server``, typed: the only server that makes these handlers."""
        return cast("WebhookServer", self.server)

    def handle(self) -> None:
        server, connection = self.webhook_server, self.connection
        if not server.start_reading(connection):
            return
        head_deadline = threading.Timer(HEAD_TIMEOUT, server.abort_reading, (connection,))
        deadline = threading.Timer(REQUEST_TIMEOUT, server.abort_reading, (connection,))
        for timer in (head_deadline, deadline):
            timer.daemon = True
            timer.start()

        def read() -> bool:
            head_deadline.cancel()
            deadline.cancel()
            return server.stop_reading(connection)

        try:
            if isinstance(connection, ssl.SSLSocket):
                connection.do_handshake()
            self.serve(read, head_deadline.cancel)
        except OSError as error:  # a timeout, a dropped connection, a failed TLS handshake
            _logger.debug("webhook: connection dropped (%s)", type(error).__name__)
        finally:
            read()

    def serve(self, read: Callable[[], bool], head_read: Callable[[], object] = lambda: None) -> None:
        """Read one request from ``rfile`` and answer it on ``wfile``. ``head_read()`` is called once the request line
        and headers have been read, ``read()`` once the whole request has been; ``False`` from it means the connection
        was cut off meanwhile (deadline, shutdown): the update is then not handed over, so no 200 is lost on a dead
        connection."""
        head = Head()
        while True:
            line = self.rfile.readline(MAX_LINE + 1)
            if not line.endswith(b"\n"):
                if len(line) <= MAX_LINE:  # the end of the stream inside the head: the client went away
                    return
                line = None
            if head.feed(line):
                break
        head_read()
        endpoint = self.webhook_server.endpoint
        status = head.status
        if not status:
            status, length = endpoint.check(head.method, head.target, head.headers)
            if not status:
                body = self.rfile.read(length)
                if len(body) < length or not read():  # the client went away, or the connection was cut off
                    return
                status = HTTPStatus.OK if self.webhook_server.accept(body) else HTTPStatus.SERVICE_UNAVAILABLE
        endpoint.log(head.method, head.target, status)
        self.wfile.write(response(status))
        self.wfile.flush()


_Request: TypeAlias = "socket.socket | tuple[bytes, socket.socket]"
"""A request of a ``socketserver`` server: a connection; a datagram server's is ``(data, socket)``."""


def _stream(request: _Request) -> socket.socket:
    """The connection of a request: a TCP server's requests are sockets."""
    if isinstance(request, tuple):
        raise TypeError("the webhook server takes TCP connections, not datagrams")
    return request


class WebhookServer(ThreadingHTTPServer):
    """``Bot.run_webhook``'s server: a daemon thread per connection, within the limits of :class:`Slots` (more are
    closed at once), waited for at :meth:`close`; connections still reading their request are dropped then (they
    would be answered 503 anyway, and Telegram sends again)."""

    daemon_threads = True
    block_on_close = False
    allow_reuse_address = sys.platform != "win32"  # on Windows SO_REUSEADDR lets a second server take the port

    def __init__(
        self,
        address: tuple[str, int],
        endpoint: Endpoint,
        accept: Callable[[bytes], bool],
        ssl_context: ssl.SSLContext | None,
    ) -> None:
        self.endpoint = endpoint
        self.accept = accept
        self.timeout = _TICK  # handle_request returns at least this often
        self._lock = threading.Lock()
        self._connection_slots = Slots()
        self._connection_threads: set[threading.Thread] = set()
        self._reading: set[socket.socket] = set()
        self._closing = False
        super().__init__(address, _RequestHandler)
        if ssl_context is not None:  # the handshake happens in the connection's thread, under its deadline
            self.socket = ssl_context.wrap_socket(self.socket, server_side=True, do_handshake_on_connect=False)

    def server_bind(self) -> None:
        # HTTPServer.server_bind looks up the host's FQDN, which can take seconds; nothing here needs it.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = str(self.server_address[0]), int(self.server_address[1])

    def process_request(self, request: _Request, client_address: object) -> None:
        if not self._connection_slots.take(client_address):  # too many connections: this one is closed at once
            self.close_request(request)
            return
        thread = threading.Thread(
            target=self._connection, args=(request, client_address), name="tgforge-webhook", daemon=True
        )
        with self._lock:
            self._connection_threads.add(thread)
        try:
            thread.start()
        except BaseException:  # no thread (can't start new thread): give everything back, close() must not join it
            with self._lock:
                self._connection_threads.discard(thread)
            self._connection_slots.give(client_address)
            self.close_request(request)
            raise

    def _connection(self, request: _Request, client_address: object) -> None:
        try:
            self.process_request_thread(request, client_address)
        finally:
            with self._lock:
                self._connection_threads.discard(threading.current_thread())
            self._connection_slots.give(client_address)

    def start_reading(self, connection: socket.socket) -> bool:
        """A connection starts reading its request; ``False`` once the server is closing."""
        with self._lock:
            if self._closing:
                return False
            self._reading.add(connection)
            return True

    def stop_reading(self, connection: socket.socket) -> bool:
        """A connection has read its request; ``False`` when it was cut off first (:meth:`abort_reading`)."""
        with self._lock:
            if connection not in self._reading:
                return False
            self._reading.discard(connection)
            return True

    def abort_reading(self, connection: socket.socket) -> None:
        """Cut off a connection that is still reading its request (its deadline, or a shutdown); one that has read it
        is left alone. Decided under the lock :meth:`stop_reading` takes, so a request is either cut off or handed
        over, never both."""
        with self._lock:
            if connection not in self._reading:
                return
            self._reading.discard(connection)
            _abort(connection)

    def shutdown_request(self, request: _Request) -> None:
        linger(_stream(request))
        super().shutdown_request(request)

    def handle_error(self, request: object, client_address: object) -> None:
        # The default prints a traceback to stderr; the handler already turns the usual failures into a record.
        _logger.debug("webhook: connection failed (%s)", type(sys.exc_info()[1]).__name__)

    def close(self) -> None:
        """Stop listening, drop the connections still reading, wait for the others to be answered."""
        self.server_close()
        with self._lock:
            self._closing = True
            reading = list(self._reading)
        for connection in reading:
            self.abort_reading(connection)
        while True:
            with self._lock:
                threads = list(self._connection_threads)
            if not threads:
                return
            for thread in threads:
                thread.join(_TICK)


class Connections:
    """``AsyncBot.run_webhook``'s connection tasks, and which of them are still reading their request (DEC-065)."""

    def __init__(self) -> None:
        self.tasks: dict[asyncio.Task[None], bool] = {}  # task -> still reading
        self.slots = Slots()
        self.closing = False

    async def close(self) -> None:
        """Cancel the connections still reading, wait for the others to be answered."""
        self.closing = True
        for task, reading in list(self.tasks.items()):
            if reading:
                task.cancel()
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)


async def _read_request(
    endpoint: Endpoint, reader: asyncio.StreamReader, head_read: Callable[[], object]
) -> tuple[str, str, int | bytes]:
    """``(method, target, status to answer or body)`` of one request read from ``reader``: the head through
    :class:`~tgforge._core.webhook.Head` (then ``head_read()`` is called), then a ``Content-Length`` body;
    ``IncompleteReadError`` when the stream ends early."""
    head = Head()
    while True:
        try:
            line: bytes | None = await reader.readuntil(b"\n")
        except asyncio.LimitOverrunError:  # longer than the reader's limit, MAX_LINE
            line = None
        if head.feed(line):
            break
    head_read()
    if head.status:
        return head.method, head.target, head.status
    status, length = endpoint.check(head.method, head.target, head.headers)
    if status:
        return head.method, head.target, status
    return head.method, head.target, await reader.readexactly(length)


async def async_linger(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """:func:`linger` for ``asyncio`` streams; the caller bounds it with :data:`LINGER`."""
    if writer.can_write_eof():  # not over TLS, which has no half-close
        writer.write_eof()
    while await reader.read(65536):
        pass


async def serve_connection(
    endpoint: Endpoint,
    accept: Callable[[bytes], Awaitable[bool]],
    connections: Connections,
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    """One connection of ``AsyncBot.run_webhook``: one request, its head read within :data:`HEAD_TIMEOUT` and the
    whole of it within :data:`REQUEST_TIMEOUT`, then the answer; the connection is closed either way."""
    task = asyncio.current_task()
    peer = writer.get_extra_info("peername")
    taken = False
    try:
        if connections.closing or task is None:
            return
        if not connections.slots.take(peer):  # too many connections: this one is closed at once
            return
        taken = True
        connections.tasks[task] = True
        start = asyncio.get_running_loop().time()
        try:
            async with asyncio.timeout_at(start + min(HEAD_TIMEOUT, REQUEST_TIMEOUT)) as limit:
                method, target, read = await _read_request(
                    endpoint, reader, lambda: limit.reschedule(start + REQUEST_TIMEOUT)
                )
        except (OSError, EOFError) as error:  # a timeout (TimeoutError), a dropped connection, a short body
            _logger.debug("webhook: connection dropped (%s)", type(error).__name__)
            return
        connections.tasks[task] = False
        if isinstance(read, bytes):
            status = HTTPStatus.OK if await accept(read) else HTTPStatus.SERVICE_UNAVAILABLE
        else:
            status = read
        endpoint.log(method, target, status)
        writer.write(response(status))
        with contextlib.suppress(OSError):  # a timeout included
            await asyncio.wait_for(writer.drain(), REQUEST_TIMEOUT)
            await asyncio.wait_for(async_linger(reader, writer), LINGER)
    finally:
        if task is not None:
            connections.tasks.pop(task, None)
        if taken:
            connections.slots.give(peer)
        writer.close()
        with contextlib.suppress(OSError):
            await asyncio.wait_for(writer.wait_closed(), REQUEST_TIMEOUT)
