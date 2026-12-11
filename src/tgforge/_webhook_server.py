"""The built-in server of ``run_webhook`` (DEC-065). Internal (DEC-124): the public names are in
:mod:`tgforge.webhook`."""

from __future__ import annotations

import _socket
import asyncio
import contextlib
import ipaddress
import logging
import re
import secrets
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
from urllib.parse import urlsplit

from tgforge._checks import is_instance, is_int
from tgforge.transport import redact_token
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Mapping

__all__: list[str] = []

# --- the built-in server of run_webhook (DEC-048, DEC-065, DEC-124) ------------------------------------------------

_logger: Final = logging.getLogger("tgforge.webhook")  # the public module's logger (DEC-065)

_MAX_BODY_SIZE: Final = 1 << 20
"""The largest request body ``run_webhook`` reads, in bytes (1 MiB; an update is a few KiB); a larger one is 413."""

REQUEST_TIMEOUT: Final = 10.0
"""Seconds a client has to send a whole request (the TLS handshake included); then the connection is dropped."""

HEAD_TIMEOUT: Final = 5.0
"""Seconds a client has to send the request line and headers (the TLS handshake included), within
:data:`REQUEST_TIMEOUT`; then the connection is dropped (DEC-159)."""

MAX_LINE: Final = 65536
"""The longest request line or header line read, in bytes (as :mod:`http.server`)."""

_MAX_HEADERS: Final = 100
"""The most header lines read (as :mod:`http.server`)."""

_MAX_CONNECTIONS: Final = 200
"""The most connections a ``run_webhook`` server keeps open at a time; more are closed at once (Telegram allows 40 by
default, ``max_connections`` up to 100)."""

_MAX_PER_ADDRESS: Final = 150
"""The most connections a ``run_webhook`` server keeps open from one client address (an IPv6 one counted by its
``/64``); headroom over Telegram's largest ``max_connections`` (100), as a slot is given back only after the linger,
and for what else a reverse proxy on one address forwards (DEC-159)."""

_FULL_WARNING_INTERVAL: Final = 60.0
"""Seconds between two ``WARNING`` records of a server whose connections are all taken."""

_TICK: Final = 0.5
"""Seconds between checks for a stop (and for Ctrl+C on Windows) while ``Bot.run_webhook`` waits."""

LINGER: Final = 1.0
"""Seconds input is still read and thrown away after an answer, before the connection is closed: closing a socket
with unread input resets the connection, and the client could lose the answer (a 403 to a request whose body was not
read)."""

# By number: Python 3.13 renamed these two members (the old names stay as deprecated aliases).
_CONTENT_TOO_LARGE: Final = HTTPStatus(413)
_URI_TOO_LONG: Final = HTTPStatus(414)


def _new_secret() -> str:
    """A ``secret_token`` for ``setWebhook``: 256 random bits as 43 characters of ``A-Za-z0-9_-``."""
    return secrets.token_urlsafe(32)


def webhook_options(
    url: str, path: str | None, host: str, port: int, secret_token: str | None, ssl_context: ssl.SSLContext | None
) -> tuple[str, str]:
    """Check ``run_webhook``'s server options; ``(path to serve, secret token)``: the path of ``url`` unless ``path``
    is given, the secret generated unless given (DEC-065)."""
    if not is_instance(url, str) or not url:
        raise TypeError(f"url must be the webhook URL as a non-empty str, not {type(url).__name__}")
    if path is None:
        path = urlsplit(url).path or "/"
    elif not is_instance(path, str) or not path.startswith("/"):
        raise ValueError("path must be a str that starts with '/'")
    if not is_instance(host, str):
        raise TypeError(f"host must be a str, not {type(host).__name__}")
    if not is_int(port) or not 0 <= port <= 65535:  # noqa: PLR2004
        raise ValueError(f"port must be an int from 0 to 65535, not {port!r}")
    if ssl_context is not None and not is_instance(ssl_context, ssl.SSLContext):
        raise TypeError(f"ssl_context must be an ssl.SSLContext or None, not {type(ssl_context).__name__}")
    if secret_token is None:
        return path, _new_secret()
    check_secret_token(None, secret_token)  # checks the secret itself (DEC-064); no header to compare
    return path, secret_token


def _response(status: int) -> bytes:
    """A complete answer without a body; the connection is closed after it (one request per connection)."""
    allow = "Allow: POST\r\n" if status == HTTPStatus.METHOD_NOT_ALLOWED else ""
    phrase = HTTPStatus(status).phrase
    return f"HTTP/1.1 {status} {phrase}\r\nContent-Length: 0\r\nConnection: close\r\n{allow}\r\n".encode("ascii")


def client_key(peer: object) -> str:
    """The address a connection counts against for :data:`_MAX_PER_ADDRESS`: the client's IPv4 address (an
    IPv4-mapped IPv6 one included), the ``/64`` of an IPv6 one (one host usually holds a whole ``/64``), ``""`` for
    anything else."""
    host: object = cast("tuple[object, ...]", peer)[0] if isinstance(peer, tuple) and peer else None
    if not isinstance(host, str):
        return ""
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return host
    if isinstance(address, ipaddress.IPv6Address):
        if address.ipv4_mapped is not None:
            return str(address.ipv4_mapped)
        return str(ipaddress.IPv6Network((int(address) >> 64 << 64, 64)))
    return str(address)


class Slots:
    """The connections a ``run_webhook`` server keeps open (DEC-065, DEC-159): at most :data:`_MAX_CONNECTIONS` in
    all and :data:`_MAX_PER_ADDRESS` per client address; a connection over either is closed at once. A full server
    logs one ``WARNING`` per :data:`_FULL_WARNING_INTERVAL`. Thread-safe; shared by both servers."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._limit, self._per_address = _MAX_CONNECTIONS, _MAX_PER_ADDRESS  # read when the server is made
        self._total = 0
        self._by_address: dict[str, int] = {}
        self._warned: float | None = None  # time.monotonic() of the last WARNING

    def take(self, peer: object) -> bool:
        """A slot for a new connection from ``peer`` (a socket address); ``False`` when it must be closed at once."""
        key = client_key(peer)
        with self._lock:
            if self._total >= self._limit:
                now = time.monotonic()
                if self._warned is None or now - self._warned >= _FULL_WARNING_INTERVAL:
                    self._warned = now
                    _logger.warning(
                        "webhook: all %d connections are taken, new ones are closed; a port open to the internet"
                        " belongs behind a reverse proxy",
                        self._limit,
                    )
                else:
                    _logger.debug("webhook: %d connections open, one more closed", self._limit)
                return False
            count = self._by_address.get(key, 0)
            if count >= self._per_address:
                _logger.debug("webhook: %d connections open from one address, one more closed", count)
                return False
            self._total += 1
            self._by_address[key] = count + 1
            return True

    def give(self, peer: object) -> None:
        """Give back the slot :meth:`take` gave for ``peer``."""
        key = client_key(peer)
        with self._lock:
            self._total -= 1
            if (count := self._by_address[key] - 1) > 0:
                self._by_address[key] = count
            else:
                del self._by_address[key]


class Endpoint:
    """What a request must be to carry an update: ``POST`` to :attr:`path` with the secret header and a
    ``Content-Length`` of at most :data:`_MAX_BODY_SIZE` (DEC-065). Shared by both servers."""

    __slots__ = ("path", "secret_token", "token")

    def __init__(self, path: str, secret_token: str, token: str) -> None:
        self.path = path
        self.secret_token = secret_token
        self.token = token  # only to keep it out of log records (DEC-032)

    def check(self, method: str, target: str, headers: Mapping[str, list[str]]) -> tuple[int, int]:
        """``(0, body length)`` for a request to read and accept, otherwise ``(status to answer, 0)``; ``headers``
        maps lowercased names to their values in order."""
        if urlsplit(target).path != self.path:
            return HTTPStatus.NOT_FOUND, 0
        if method != "POST":
            return HTTPStatus.METHOD_NOT_ALLOWED, 0
        secret = headers.get(SECRET_TOKEN_HEADER.lower(), [])
        if len(secret) != 1 or not check_secret_token(secret[0], self.secret_token):
            return HTTPStatus.FORBIDDEN, 0
        if "transfer-encoding" in headers:  # chunked bodies are not read: Telegram sends Content-Length
            return HTTPStatus.LENGTH_REQUIRED, 0
        lengths = headers.get("content-length", [])
        if not lengths:
            return HTTPStatus.LENGTH_REQUIRED, 0
        if len(lengths) != 1 or not (lengths[0].isascii() and lengths[0].isdigit()):
            return HTTPStatus.BAD_REQUEST, 0
        length = int(lengths[0])
        if length > _MAX_BODY_SIZE:
            return _CONTENT_TOO_LARGE, 0
        return 0, length

    def log(self, method: str, target: str, status: int) -> None:
        """A ``DEBUG`` record of an answer; the target is redacted, as a path may hold the token (DEC-032)."""
        _logger.debug("webhook: %s %s answered %d", method, redact_token(target, self.token), status)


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


_TOKEN_CHARS: Final = r"!#$%&'*+\-.^_`|~0-9A-Za-z"  # noqa: S105 (the characters of an HTTP token, RFC 9110)
REQUEST_LINE: Final = re.compile(rf"([{_TOKEN_CHARS}]+) ([^\x00-\x20\x7f]+) HTTP/1\.[01]")
"""``METHOD target HTTP/1.1`` (or ``1.0``): a token, a target without spaces or control characters, the version."""

_HEADER_LINE: Final = re.compile(rf"([{_TOKEN_CHARS}]+):[ \t]*(.*?)[ \t]*")
"""``Name: value``: a token right before the colon (no space, so ``Transfer-Encoding : chunked`` and a folded line,
which starts with a space or tab, do not match)."""


class _Head:
    """The request line and headers of one request, fed a line at a time by either server (DEC-065): the same rules
    for both, so a request one server refuses is never accepted by the other."""

    __slots__ = ("headers", "method", "status", "target")

    def __init__(self) -> None:
        self.method = self.target = ""
        self.headers: dict[str, list[str]] = {}  # lowercased name -> values in order
        self.status = 0  # set when the head is refused

    def feed(self, line: bytes | None) -> bool:
        """Take the next line, with its ``\\n`` end, or ``None`` for a line longer than :data:`MAX_LINE`; ``True``
        once the head is complete (:attr:`status` 0) or refused (:attr:`status` the answer)."""
        first = not self.method
        if line is None:
            self.status = _URI_TOO_LONG if first else HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE
            return True
        line = line[:-2] if line.endswith(b"\r\n") else line[:-1]
        text = line.decode("latin-1")
        if "\r" in text or "\0" in text:
            self.status = HTTPStatus.BAD_REQUEST
            return True
        if first:
            match = REQUEST_LINE.fullmatch(text)
            if match is None:
                self.status = HTTPStatus.BAD_REQUEST
                return True
            self.method, self.target = match.group(1), match.group(2)
            return False
        if not text:
            return True
        if sum(map(len, self.headers.values())) >= _MAX_HEADERS:
            self.status = HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE
            return True
        match = _HEADER_LINE.fullmatch(text)
        if match is None:
            self.status = HTTPStatus.BAD_REQUEST
            return True
        self.headers.setdefault(match.group(1).lower(), []).append(match.group(2))
        return False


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
        head = _Head()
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
        self.wfile.write(_response(status))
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
    :class:`_Head` (then ``head_read()`` is called), then a ``Content-Length`` body; ``IncompleteReadError`` when the
    stream ends early."""
    head = _Head()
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
        writer.write(_response(status))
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
