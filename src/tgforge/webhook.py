"""Webhook building blocks (DEC-048, DEC-064): plug a bot into any web framework.

Telegram sends each update as a ``POST`` with a JSON body and, when the webhook was set with ``secret_token``, the
header :data:`SECRET_TOKEN_HEADER`. A view checks the header with :func:`check_secret_token` and hands the body to
``bot.process_update`` (awaited on ``AsyncBot``)::

    from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token

    bot.set_webhook("https://example.com/telegram", secret_token=SECRET)

    @app.post("/telegram")
    def telegram():
        if not check_secret_token(request.headers.get(SECRET_TOKEN_HEADER), SECRET):
            return "", 403
        bot.process_update(request.get_data())
        return "", 200

Without a web framework, ``bot.run_webhook(url)`` (DEC-065) serves the webhook itself with the standard library; its
private server code lives here too.
"""

from __future__ import annotations

import _socket
import asyncio
import contextlib
import hmac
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
from typing import TYPE_CHECKING, Final
from urllib.parse import urlsplit

from tgforge.transport import redact_token

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Mapping

__all__ = ["SECRET_TOKEN_HEADER", "check_secret_token"]

SECRET_TOKEN_HEADER: Final = "X-Telegram-Bot-Api-Secret-Token"  # noqa: S105 (a header name, not a secret)
"""The header that carries the webhook's ``secret_token`` in every request from Telegram (``setWebhook``)."""

_SECRET_TOKEN: Final = re.compile(r"[A-Za-z0-9_-]{1,256}")
"""What ``setWebhook`` accepts as ``secret_token``: 1-256 characters ``A-Z``, ``a-z``, ``0-9``, ``_`` and ``-``."""


def check_secret_token(header: str | bytes | None, secret_token: str) -> bool:
    """Whether a webhook request carries the expected secret: ``header`` is the value of the
    :data:`SECRET_TOKEN_HEADER` header (``None`` when the request has none), ``secret_token`` the one given to
    ``setWebhook``.

    Compared in constant time (:func:`hmac.compare_digest`), so the time taken does not tell how much of a guess was
    right. A missing or empty header never matches. Answer 403 and do not call ``process_update`` when this is
    ``False``. Reading the header is the framework's job (most look header names up ignoring case); ``bytes`` are
    accepted for raw ASGI headers. A ``secret_token`` that ``setWebhook`` would reject (empty, longer than 256
    characters, or with a character other than ``A-Z``, ``a-z``, ``0-9``, ``_``, ``-``) is a ``ValueError``: no
    webhook can have it.
    """
    _check_secret(secret_token)
    if header is None:
        return False
    if isinstance(header, str):
        header = header.encode("utf-8", "surrogatepass")
    elif not isinstance(header, bytes):
        raise TypeError(f"header must be the header value as str or bytes, or None, not {type(header).__name__}")
    return hmac.compare_digest(header, secret_token.encode("ascii"))


def _check_secret(secret_token: str) -> None:
    """``secret_token`` is one ``setWebhook`` accepts: a ``TypeError`` / ``ValueError`` otherwise, without the value."""
    if not isinstance(secret_token, str):
        raise TypeError(f"secret_token must be a str, not {type(secret_token).__name__}")
    if _SECRET_TOKEN.fullmatch(secret_token) is None:
        # The value itself stays out of the message: it is a secret.
        raise ValueError("secret_token must be the setWebhook secret: 1-256 characters A-Z, a-z, 0-9, _ and -")


# --- the built-in server of run_webhook (DEC-048, DEC-065) ------------------------------------------------------------

_logger: Final = logging.getLogger(__name__)

_MAX_BODY_SIZE: Final = 1 << 20
"""The largest request body ``run_webhook`` reads, in bytes (1 MiB; an update is a few KiB); a larger one is 413."""

_REQUEST_TIMEOUT: Final = 10.0
"""Seconds a client has to send a whole request (the TLS handshake included); then the connection is dropped."""

_MAX_LINE: Final = 65536
"""The longest request line or header line read, in bytes (as :mod:`http.server`)."""

_MAX_HEADERS: Final = 100
"""The most header lines read (as :mod:`http.server`)."""

_MAX_CONNECTIONS: Final = 200
"""The most connections a ``run_webhook`` server keeps open at a time; more are closed at once (Telegram allows 40 by
default, ``max_connections`` up to 100)."""

_TICK: Final = 0.5
"""Seconds between checks for a stop (and for Ctrl+C on Windows) while ``Bot.run_webhook`` waits."""

_LINGER: Final = 1.0
"""Seconds input is still read and thrown away after an answer, before the connection is closed: closing a socket
with unread input resets the connection, and the client could lose the answer (a 403 to a request whose body was not
read)."""

# By number: Python 3.13 renamed these two members (the old names stay as deprecated aliases).
_CONTENT_TOO_LARGE: Final = HTTPStatus(413)
_URI_TOO_LONG: Final = HTTPStatus(414)


def _new_secret() -> str:
    """A ``secret_token`` for ``setWebhook``: 256 random bits as 43 characters of ``A-Za-z0-9_-``."""
    return secrets.token_urlsafe(32)


def _webhook_options(
    url: str, path: str | None, host: str, port: int, secret_token: str | None, ssl_context: ssl.SSLContext | None
) -> tuple[str, str]:
    """Check ``run_webhook``'s server options; ``(path to serve, secret token)``: the path of ``url`` unless ``path``
    is given, the secret generated unless given (DEC-065)."""
    if not isinstance(url, str) or not url:
        raise TypeError(f"url must be the webhook URL as a non-empty str, not {type(url).__name__}")
    if path is None:
        path = urlsplit(url).path or "/"
    elif not isinstance(path, str) or not path.startswith("/"):
        raise ValueError("path must be a str that starts with '/'")
    if not isinstance(host, str):
        raise TypeError(f"host must be a str, not {type(host).__name__}")
    if isinstance(port, bool) or not isinstance(port, int) or not 0 <= port <= 65535:  # noqa: PLR2004
        raise ValueError(f"port must be an int from 0 to 65535, not {port!r}")
    if ssl_context is not None and not isinstance(ssl_context, ssl.SSLContext):
        raise TypeError(f"ssl_context must be an ssl.SSLContext or None, not {type(ssl_context).__name__}")
    if secret_token is None:
        return path, _new_secret()
    _check_secret(secret_token)
    return path, secret_token


def _response(status: int) -> bytes:
    """A complete answer without a body; the connection is closed after it (one request per connection)."""
    allow = "Allow: POST\r\n" if status == HTTPStatus.METHOD_NOT_ALLOWED else ""
    phrase = HTTPStatus(status).phrase
    return f"HTTP/1.1 {status} {phrase}\r\nContent-Length: 0\r\nConnection: close\r\n{allow}\r\n".encode("ascii")


class _Endpoint:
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


def _linger(connection: socket.socket) -> None:
    """End the answer (``FIN``), then read and drop what the client still sends, for at most :data:`_LINGER`
    seconds, so that closing does not reset the connection under an answer not yet read."""
    deadline = time.monotonic() + _LINGER
    with contextlib.suppress(OSError):
        socket.socket.shutdown(connection, socket.SHUT_WR)
        while (left := deadline - time.monotonic()) > 0:
            connection.settimeout(left)
            if not connection.recv(65536):
                return


_TOKEN_CHARS: Final = r"!#$%&'*+\-.^_`|~0-9A-Za-z"  # noqa: S105 (the characters of an HTTP token, RFC 9110)
_REQUEST_LINE: Final = re.compile(rf"([{_TOKEN_CHARS}]+) ([^\x00-\x20\x7f]+) HTTP/1\.[01]")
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
        """Take the next line, with its ``\\n`` end, or ``None`` for a line longer than :data:`_MAX_LINE`; ``True``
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
            match = _REQUEST_LINE.fullmatch(text)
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
    """One connection of ``Bot.run_webhook``: one request, read within :data:`_REQUEST_TIMEOUT`, then the answer."""

    timeout = _REQUEST_TIMEOUT  # per socket operation; the deadline of handle() bounds the whole request
    server: _WebhookServer

    def handle(self) -> None:
        server, connection = self.server, self.connection
        if not server.start_reading(connection):
            return
        deadline = threading.Timer(_REQUEST_TIMEOUT, server.abort_reading, (connection,))
        deadline.daemon = True
        deadline.start()

        def read() -> bool:
            deadline.cancel()
            return server.stop_reading(connection)

        try:
            if isinstance(connection, ssl.SSLSocket):
                connection.do_handshake()
            self.serve(read)
        except OSError as error:  # a timeout, a dropped connection, a failed TLS handshake
            _logger.debug("webhook: connection dropped (%s)", type(error).__name__)
        finally:
            read()

    def serve(self, read: Callable[[], bool]) -> None:
        """Read one request from ``rfile`` and answer it on ``wfile``. ``read()`` is called once the whole request has
        been read; ``False`` means the connection was cut off meanwhile (deadline, shutdown): the update is then not
        handed over, so no 200 is lost on a dead connection."""
        head = _Head()
        while True:
            line = self.rfile.readline(_MAX_LINE + 1)
            if not line.endswith(b"\n"):
                if len(line) <= _MAX_LINE:  # the end of the stream inside the head: the client went away
                    return
                line = None
            if head.feed(line):
                break
        endpoint = self.server.endpoint
        status = head.status
        if not status:
            status, length = endpoint.check(head.method, head.target, head.headers)
            if not status:
                body = self.rfile.read(length)
                if len(body) < length or not read():  # the client went away, or the connection was cut off
                    return
                status = HTTPStatus.OK if self.server.accept(body) else HTTPStatus.SERVICE_UNAVAILABLE
        endpoint.log(head.method, head.target, status)
        self.wfile.write(_response(status))
        self.wfile.flush()


class _WebhookServer(ThreadingHTTPServer):
    """``Bot.run_webhook``'s server: a daemon thread per connection, at most :data:`_MAX_CONNECTIONS` at a time (more
    are closed at once), waited for at :meth:`close`; connections still reading their request are dropped then (they
    would be answered 503 anyway, and Telegram sends again)."""

    daemon_threads = True
    block_on_close = False
    allow_reuse_address = sys.platform != "win32"  # on Windows SO_REUSEADDR lets a second server take the port

    def __init__(
        self,
        address: tuple[str, int],
        endpoint: _Endpoint,
        accept: Callable[[bytes], bool],
        ssl_context: ssl.SSLContext | None,
    ) -> None:
        self.endpoint = endpoint
        self.accept = accept
        self.timeout = _TICK  # handle_request returns at least this often
        self._lock = threading.Lock()
        self._connection_slots = threading.Semaphore(_MAX_CONNECTIONS)
        self._connection_threads: set[threading.Thread] = set()
        self._reading: set[socket.socket] = set()
        self._closing = False
        super().__init__(address, _RequestHandler)  # type: ignore[arg-type]
        if ssl_context is not None:  # the handshake happens in the connection's thread, under its deadline
            self.socket = ssl_context.wrap_socket(self.socket, server_side=True, do_handshake_on_connect=False)

    def server_bind(self) -> None:
        # HTTPServer.server_bind looks up the host's FQDN, which can take seconds; nothing here needs it.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = str(self.server_address[0]), int(self.server_address[1])

    def process_request(self, request: socket.socket, client_address: object) -> None:  # type: ignore[override]
        if not self._connection_slots.acquire(blocking=False):  # too many connections: this one is closed at once
            _logger.debug("webhook: %d connections open, one more closed", _MAX_CONNECTIONS)
            self.close_request(request)  # type: ignore[arg-type]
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
            self._connection_slots.release()
            self.close_request(request)  # type: ignore[arg-type]
            raise

    def _connection(self, request: socket.socket, client_address: object) -> None:
        try:
            self.process_request_thread(request, client_address)  # type: ignore[arg-type]
        finally:
            with self._lock:
                self._connection_threads.discard(threading.current_thread())
            self._connection_slots.release()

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

    def shutdown_request(self, request: socket.socket) -> None:  # type: ignore[override]
        _linger(request)
        super().shutdown_request(request)

    def handle_error(self, request: object, client_address: object) -> None:  # type: ignore[override]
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


class _Connections:
    """``AsyncBot.run_webhook``'s connection tasks, and which of them are still reading their request (DEC-065)."""

    def __init__(self) -> None:
        self.tasks: dict[asyncio.Task[None], bool] = {}  # task -> still reading
        self.closing = False

    async def close(self) -> None:
        """Cancel the connections still reading, wait for the others to be answered."""
        self.closing = True
        for task, reading in list(self.tasks.items()):
            if reading:
                task.cancel()
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)


async def _read_request(endpoint: _Endpoint, reader: asyncio.StreamReader) -> tuple[str, str, int | bytes]:
    """``(method, target, status to answer or body)`` of one request read from ``reader``: the head through
    :class:`_Head`, then a ``Content-Length`` body; ``IncompleteReadError`` when the stream ends early."""
    head = _Head()
    while True:
        try:
            line: bytes | None = await reader.readuntil(b"\n")
        except asyncio.LimitOverrunError:  # longer than the reader's limit, _MAX_LINE
            line = None
        if head.feed(line):
            break
    if head.status:
        return head.method, head.target, head.status
    status, length = endpoint.check(head.method, head.target, head.headers)
    if status:
        return head.method, head.target, status
    return head.method, head.target, await reader.readexactly(length)


async def _async_linger(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    """:func:`_linger` for ``asyncio`` streams; the caller bounds it with :data:`_LINGER`."""
    if writer.can_write_eof():  # not over TLS, which has no half-close
        writer.write_eof()
    while await reader.read(65536):
        pass


async def _serve_connection(
    endpoint: _Endpoint,
    accept: Callable[[bytes], Awaitable[bool]],
    connections: _Connections,
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    """One connection of ``AsyncBot.run_webhook``: one request, read within :data:`_REQUEST_TIMEOUT`, then the answer;
    the connection is closed either way."""
    task = asyncio.current_task()
    try:
        if connections.closing or task is None:
            return
        if len(connections.tasks) >= _MAX_CONNECTIONS:  # too many connections: this one is closed at once
            _logger.debug("webhook: %d connections open, one more closed", _MAX_CONNECTIONS)
            return
        connections.tasks[task] = True
        try:
            method, target, read = await asyncio.wait_for(_read_request(endpoint, reader), _REQUEST_TIMEOUT)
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
            await asyncio.wait_for(writer.drain(), _REQUEST_TIMEOUT)
            await asyncio.wait_for(_async_linger(reader, writer), _LINGER)
    finally:
        if task is not None:
            connections.tasks.pop(task, None)
        writer.close()
        with contextlib.suppress(OSError):
            await asyncio.wait_for(writer.wait_closed(), _REQUEST_TIMEOUT)
