"""The webhook server's logic that does no I/O (DEC-065, DEC-159, DEC-162): its options, the request head parsed a line
at a time, what a request must be to carry an update, the answers, the connection slots per client address, and the
server's deadlines. Serving a connection is written once in ``tgforge._async.webhook_server`` (generated into
``tgforge._sync.webhook_server``) over the sockets and tasks of the ``tgforge._io`` pair (DEC-183)."""

from __future__ import annotations

import ipaddress
import logging
import re
import secrets
import ssl
import threading
import time
from http import HTTPStatus
from typing import TYPE_CHECKING, Final, Protocol, cast
from urllib.parse import urlsplit

from tgforge._checks import is_instance, is_int
from tgforge.transport import redact_token
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token

if TYPE_CHECKING:
    from collections.abc import Mapping

__all__ = [
    "FULL_WARNING_INTERVAL",
    "HEAD_TIMEOUT",
    "LINGER",
    "MAX_BODY_SIZE",
    "MAX_CONNECTIONS",
    "MAX_HEADERS",
    "MAX_LINE",
    "MAX_PER_ADDRESS",
    "REQUEST_LINE",
    "REQUEST_TIMEOUT",
    "ConnectionSlots",
    "Endpoint",
    "Head",
    "Slots",
    "client_key",
    "response",
    "webhook_options",
]


logger: Final = logging.getLogger("tgforge.webhook")  # the public module's logger (DEC-065)

MAX_BODY_SIZE: Final = 1 << 20
"""The largest request body ``run_webhook`` reads, in bytes (1 MiB; an update is a few KiB); a larger one is 413."""

MAX_LINE: Final = 65536
"""The longest request line or header line read, in bytes (as :mod:`http.server`)."""

MAX_HEADERS: Final = 100
"""The most header lines read (as :mod:`http.server`)."""

MAX_CONNECTIONS: Final = 200
"""The most connections a ``run_webhook`` server keeps open at a time; more are closed at once (Telegram allows 40 by
default, ``max_connections`` up to 100)."""

MAX_PER_ADDRESS: Final = 150
"""The most connections a ``run_webhook`` server keeps open from one client address (an IPv6 one counted by its
``/64``); headroom over Telegram's largest ``max_connections`` (100), as a slot is given back only after the linger,
and for what else a reverse proxy on one address forwards (DEC-159)."""

FULL_WARNING_INTERVAL: Final = 60.0
"""Seconds between two ``WARNING`` records of a server whose connections are all taken."""

REQUEST_TIMEOUT: Final = 10.0
"""Seconds a client has to send a whole request (on ``Bot`` the TLS handshake included); then the connection is
dropped. Also the most an answer's write and the close may take. Read at each use, so tests replace it."""

HEAD_TIMEOUT: Final = 5.0
"""Seconds a client has to send the request line and headers (on ``Bot`` the TLS handshake included; ``AsyncBot``'s
handshake has a deadline of its own of this length), within :data:`REQUEST_TIMEOUT`; then the connection is dropped
(DEC-159). Read at each use, so tests replace it."""

LINGER: Final = 1.0
"""Seconds input is still read and thrown away after an answer, before the connection is closed: closing a socket
with unread input resets the connection, and the client could lose the answer (a 403 to a request whose body was not
read)."""

# By number: Python 3.13 renamed these two members (the old names stay as deprecated aliases).
CONTENT_TOO_LARGE: Final = HTTPStatus(413)
URI_TOO_LONG: Final = HTTPStatus(414)


def new_secret() -> str:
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
        return path, new_secret()
    check_secret_token(None, secret_token)  # checks the secret itself (DEC-064); no header to compare
    return path, secret_token


def response(status: int) -> bytes:
    """A complete answer without a body; the connection is closed after it (one request per connection)."""
    allow = "Allow: POST\r\n" if status == HTTPStatus.METHOD_NOT_ALLOWED else ""
    phrase = HTTPStatus(status).phrase
    return f"HTTP/1.1 {status} {phrase}\r\nContent-Length: 0\r\nConnection: close\r\n{allow}\r\n".encode("ascii")


def client_key(peer: object) -> str:
    """The address a connection counts against for :data:`MAX_PER_ADDRESS`: the client's IPv4 address (an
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


class ConnectionSlots(Protocol):
    """What a server of the ``tgforge._io`` pair counts its connections with: :class:`Slots` (``run_webhook``) or
    ``tgforge._core.health.HealthSlots`` (the health endpoint). Called from any thread."""

    def take(self, peer: object) -> bool:
        """A slot for a new connection from ``peer`` (a socket address); ``False`` when it must be closed at once."""
        ...

    def give(self, peer: object) -> None:
        """Give back the slot :meth:`take` gave for ``peer``."""
        ...


class Slots:
    """The connections a ``run_webhook`` server keeps open (DEC-065, DEC-159): at most :data:`MAX_CONNECTIONS` in
    all and :data:`MAX_PER_ADDRESS` per client address; a connection over either is closed at once. A full server
    logs one ``WARNING`` per :data:`FULL_WARNING_INTERVAL`. Thread-safe; shared by both servers."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._limit, self._per_address = MAX_CONNECTIONS, MAX_PER_ADDRESS  # read when the server is made
        self._total = 0
        self._by_address: dict[str, int] = {}
        self._warned: float | None = None  # time.monotonic() of the last WARNING

    def take(self, peer: object) -> bool:
        """A slot for a new connection from ``peer`` (a socket address); ``False`` when it must be closed at once."""
        key = client_key(peer)
        with self._lock:
            if self._total >= self._limit:
                now = time.monotonic()
                if self._warned is None or now - self._warned >= FULL_WARNING_INTERVAL:
                    self._warned = now
                    logger.warning(
                        "webhook: all %d connections are taken, new ones are closed; a port open to the internet"
                        " belongs behind a reverse proxy",
                        self._limit,
                    )
                else:
                    logger.debug("webhook: %d connections open, one more closed", self._limit)
                return False
            count = self._by_address.get(key, 0)
            if count >= self._per_address:
                logger.debug("webhook: %d connections open from one address, one more closed", count)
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
    ``Content-Length`` of at most :data:`MAX_BODY_SIZE` (DEC-065). Shared by both servers."""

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
        if length > MAX_BODY_SIZE:
            return CONTENT_TOO_LARGE, 0
        return 0, length

    def log(self, method: str, target: str, status: int) -> None:
        """A ``DEBUG`` record of an answer; the target is redacted, as a path may hold the token (DEC-032)."""
        logger.debug("webhook: %s %s answered %d", method, redact_token(target, self.token), status)


TOKEN_CHARS: Final = r"!#$%&'*+\-.^_`|~0-9A-Za-z"  # noqa: S105 (the characters of an HTTP token, RFC 9110)
REQUEST_LINE: Final = re.compile(rf"([{TOKEN_CHARS}]+) ([^\x00-\x20\x7f]+) HTTP/1\.[01]")
"""``METHOD target HTTP/1.1`` (or ``1.0``): a token, a target without spaces or control characters, the version."""

HEADER_LINE: Final = re.compile(rf"([{TOKEN_CHARS}]+):[ \t]*(.*?)[ \t]*")
"""``Name: value``: a token right before the colon (no space, so ``Transfer-Encoding : chunked`` and a folded line,
which starts with a space or tab, do not match)."""


class Head:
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
            self.status = URI_TOO_LONG if first else HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE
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
        if sum(map(len, self.headers.values())) >= MAX_HEADERS:
            self.status = HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE
            return True
        match = HEADER_LINE.fullmatch(text)
        if match is None:
            self.status = HTTPStatus.BAD_REQUEST
            return True
        self.headers.setdefault(match.group(1).lower(), []).append(match.group(2))
        return False
