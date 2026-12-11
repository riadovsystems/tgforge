"""The health endpoint of ``run_polling(health_port=…)`` (DEC-152). Internal (DEC-124): the public names are in
:mod:`tgforge.health`.

One route, ``GET /health``: 200 ``ok <age>`` while ``bot.health()`` is healthy, otherwise 503 ``stale <age>``
(``stale never`` before the first answered ``getUpdates``); any other path 404, any other method on it 405, a request
that is not HTTP 400. Nothing else is served: no token, no update data, no other route. One request per connection,
read within :data:`REQUEST_TIMEOUT` and at most :data:`MAX_HEAD` bytes; no request is logged.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import socket
import socketserver
import sys
import threading
import time
from http import HTTPStatus
from http.server import ThreadingHTTPServer
from typing import TYPE_CHECKING, Final, TypeAlias
from urllib.parse import urlsplit

from tgforge._checks import is_instance, is_int
from tgforge._webhook_server import LINGER, REQUEST_LINE, async_linger, linger

if TYPE_CHECKING:
    from collections.abc import Callable

    from tgforge.health import HealthStatus

__all__: list[str] = []

_Request: TypeAlias = "socket.socket | tuple[bytes, socket.socket]"
"""A request of a ``socketserver`` server: a connection (a datagram server's would be ``(data, socket)``)."""

_logger: Final = logging.getLogger("tgforge.health")

HEALTH_HOST: Final = "127.0.0.1"
"""Where the health endpoint listens by default: this machine only (DEC-152)."""

HEALTH_PATH: Final = "/health"
"""The one path served."""

REQUEST_TIMEOUT: Final = 2.0
"""Seconds a client has to send its whole request head; then the connection is closed without an answer."""

MAX_HEAD: Final = 4096
"""The largest request head read, in bytes (a probe sends well under 200); a larger one is 431."""

MAX_CONNECTIONS: Final = 16
"""The most connections served at a time; more are closed at once (a probe makes one every few seconds)."""

_TICK: Final = 0.5
"""Seconds between checks for a shutdown in the server thread of ``Bot``."""


def check_health_options(port: int | None, host: str) -> None:
    """Check ``run_polling``'s ``health_port`` and ``health_host`` (``health_window`` is checked as ``health()``'s)."""
    if port is not None and (not is_int(port) or not 0 <= port <= 65535):  # noqa: PLR2004
        raise ValueError(f"health_port must be None or an int from 0 to 65535, not {port!r}")
    if not is_instance(host, str):
        raise TypeError(f"health_host must be a str, not {type(host).__name__}")
    if not host:  # "" would bind every interface: that must be said as "0.0.0.0" or "::"
        raise ValueError("health_host must not be empty; pass '0.0.0.0' (or '::') to listen on every interface")


def _head_end(data: bytes) -> bool:
    """Whether ``data`` holds a whole request head (up to its empty line)."""
    return b"\r\n\r\n" in data or b"\n\n" in data


def _answer_bytes(status: int, body: str = "") -> bytes:
    """A complete answer; the connection is closed after it."""
    allow = "Allow: GET\r\n" if status == HTTPStatus.METHOD_NOT_ALLOWED else ""
    content = body.encode("ascii")
    kind = "Content-Type: text/plain; charset=utf-8\r\n" if content else ""
    head = (
        f"HTTP/1.1 {status} {HTTPStatus(status).phrase}\r\n{kind}Content-Length: {len(content)}\r\n"
        f"Cache-Control: no-store\r\nConnection: close\r\n{allow}\r\n"
    )
    return head.encode("ascii") + content


def answer(head: bytes, status: Callable[[], HealthStatus]) -> bytes:
    """The answer to a request whose head (the bytes read, up to :data:`MAX_HEAD`) is ``head``; ``status()`` is
    called only for ``GET /health``."""
    if not _head_end(head):
        return _answer_bytes(HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE)
    line = head.split(b"\n", 1)[0].removesuffix(b"\r").decode("latin-1")
    match = REQUEST_LINE.fullmatch(line)
    if match is None:
        return _answer_bytes(HTTPStatus.BAD_REQUEST)
    method, target = match.group(1), match.group(2)
    try:
        path = urlsplit(target).path
    except ValueError:
        return _answer_bytes(HTTPStatus.BAD_REQUEST)
    if path != HEALTH_PATH:
        return _answer_bytes(HTTPStatus.NOT_FOUND)
    if method != "GET":
        return _answer_bytes(HTTPStatus.METHOD_NOT_ALLOWED)
    now = status()
    age = "never" if now.age is None else f"{now.age:.1f}"
    if now.healthy:
        return _answer_bytes(HTTPStatus.OK, f"ok {age}\n")
    return _answer_bytes(HTTPStatus.SERVICE_UNAVAILABLE, f"stale {age}\n")


def _bind_failed(error: OSError, host: str, port: int) -> OSError:
    """The error of a port that cannot be bound, naming it (``run_polling`` raises it before polling starts)."""
    reason = error.strerror or str(error)
    return OSError(error.errno, f"the health endpoint cannot listen on {host}:{port}: {reason}")


# --- Bot: a ThreadingHTTPServer in a daemon thread -----------------------------------------------------------------


def _read_head(connection: socket.socket) -> bytes | None:
    """The request head read from ``connection`` within :data:`REQUEST_TIMEOUT` (the whole of it, however slowly it
    comes), or ``None`` when the client went away or ran out of time; at most ``MAX_HEAD + 1`` bytes."""
    deadline = time.monotonic() + REQUEST_TIMEOUT
    data = b""
    while not _head_end(data) and len(data) <= MAX_HEAD:
        left = deadline - time.monotonic()
        if left <= 0:
            return None
        connection.settimeout(left)
        try:
            chunk = connection.recv(MAX_HEAD + 1 - len(data))
        except OSError:  # a timeout or a dropped connection
            return None
        if not chunk:
            return None
        data += chunk
    return data


class _Handler(socketserver.BaseRequestHandler):
    """One connection of the health server of ``Bot``: one request, then the answer."""

    def handle(self) -> None:
        connection = self.request
        if not isinstance(connection, socket.socket):  # a TCP server's requests are sockets
            return
        head = _read_head(connection)
        if head is None:
            return
        server = self.server
        if not isinstance(server, HealthServer):
            return
        with contextlib.suppress(OSError):
            connection.settimeout(REQUEST_TIMEOUT)
            connection.sendall(answer(head, server.status))


class HealthServer(ThreadingHTTPServer):
    """The health endpoint of ``Bot.run_polling``: served by a daemon thread (:meth:`start`) until :meth:`close`,
    a daemon thread per connection, at most :data:`MAX_CONNECTIONS` at a time."""

    daemon_threads = True
    block_on_close = False
    allow_reuse_address = sys.platform != "win32"  # on Windows SO_REUSEADDR lets a second server take the port

    def __init__(self, host: str, port: int, status: Callable[[], HealthStatus]) -> None:
        self.status = status
        self._slots = threading.Semaphore(MAX_CONNECTIONS)
        self._thread: threading.Thread | None = None
        try:
            super().__init__((host, port), _Handler)
        except OSError as error:
            raise _bind_failed(error, host, port) from error
        _logger.info("health endpoint on http://%s:%d%s", host, self.address[1], HEALTH_PATH)

    @property
    def address(self) -> tuple[str, int]:
        """The host and port it listens on (the port chosen by the system for ``health_port=0``)."""
        return str(self.server_address[0]), int(self.server_address[1])

    def server_bind(self) -> None:
        # HTTPServer.server_bind looks up the host's FQDN, which can take seconds; nothing here needs it.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = str(self.server_address[0]), int(self.server_address[1])

    def process_request(self, request: _Request, client_address: object) -> None:
        if not self._slots.acquire(blocking=False):  # too many connections: this one is closed at once
            self.close_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:  # no thread: give the slot back
            self._slots.release()
            self.close_request(request)
            raise

    def process_request_thread(self, request: _Request, client_address: object) -> None:
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._slots.release()

    def shutdown_request(self, request: _Request) -> None:
        if isinstance(request, socket.socket):
            linger(request)
        super().shutdown_request(request)

    def handle_error(self, request: object, client_address: object) -> None:
        # The default prints a traceback to stderr; nothing of a probe's connection is worth it.
        _logger.debug("health: connection failed (%s)", type(sys.exc_info()[1]).__name__)

    def start(self) -> None:
        """Serve in a daemon thread."""
        self._thread = threading.Thread(
            target=self.serve_forever, kwargs={"poll_interval": _TICK}, name="tgforge-health", daemon=True
        )
        self._thread.start()

    def close(self) -> None:
        """Stop serving and listening; connections in progress end on their own (each within a few seconds)."""
        if self._thread is not None:
            self.shutdown()
            self._thread.join()
        self.server_close()


# --- AsyncBot: asyncio.start_server in the bot's loop --------------------------------------------------------------


async def _async_read_head(reader: asyncio.StreamReader) -> bytes | None:
    """:func:`_read_head` for ``asyncio`` streams; the caller bounds it with :data:`REQUEST_TIMEOUT`."""
    data = b""
    while not _head_end(data) and len(data) <= MAX_HEAD:
        chunk = await reader.read(MAX_HEAD + 1 - len(data))
        if not chunk:
            return None
        data += chunk
    return data


class AsyncHealthServer:
    """The health endpoint of ``AsyncBot.run_polling``: ``asyncio.start_server`` in the bot's loop, a task per
    connection, at most :data:`MAX_CONNECTIONS` at a time."""

    def __init__(self, server: asyncio.Server, status: Callable[[], HealthStatus]) -> None:
        self._server = server
        self._status = status
        self._tasks: set[asyncio.Task[None]] = set()
        name = server.sockets[0].getsockname()
        self.address: tuple[str, int] = (str(name[0]), int(name[1]))
        """The host and port it listens on."""

    @classmethod
    async def start(cls, host: str, port: int, status: Callable[[], HealthStatus]) -> AsyncHealthServer:
        """Listen on ``host``:``port`` and serve until :meth:`close`."""
        holder: list[AsyncHealthServer] = []

        async def connected(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
            await holder[0]._serve(reader, writer)  # noqa: SLF001 (the server's own method)

        try:
            server = await asyncio.start_server(connected, host, port, limit=MAX_HEAD + 1)
        except OSError as error:
            raise _bind_failed(error, host, port) from error
        holder.append(cls(server, status))
        _logger.info("health endpoint on http://%s:%d%s", host, holder[0].address[1], HEALTH_PATH)
        return holder[0]

    async def _serve(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        task = asyncio.current_task()
        try:
            if task is None or len(self._tasks) >= MAX_CONNECTIONS:  # too many connections: closed at once
                return
            self._tasks.add(task)
            try:
                head = await asyncio.wait_for(_async_read_head(reader), REQUEST_TIMEOUT)
            except (OSError, EOFError):  # a timeout (TimeoutError) or a dropped connection
                return
            if head is None:
                return
            writer.write(answer(head, self._status))
            with contextlib.suppress(OSError):  # a timeout included
                await asyncio.wait_for(writer.drain(), REQUEST_TIMEOUT)
                await asyncio.wait_for(async_linger(reader, writer), LINGER)
        finally:
            if task is not None:
                self._tasks.discard(task)
            writer.close()
            with contextlib.suppress(OSError):
                await asyncio.wait_for(writer.wait_closed(), REQUEST_TIMEOUT)

    async def close(self) -> None:
        """Stop listening and end the connections in progress."""
        self._server.close()
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
