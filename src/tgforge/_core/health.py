"""The health endpoint's logic that does no I/O (DEC-152, DEC-162): its options, its limits, the end of a request head
and the answer to it. The server is written once in ``tgforge._async.health_server`` (generated into
``tgforge._sync.health_server``) over the sockets and tasks of the ``tgforge._io`` pair (DEC-183)."""

from __future__ import annotations

import threading
from http import HTTPStatus
from typing import TYPE_CHECKING, Final
from urllib.parse import urlsplit

from tgforge._checks import is_instance, is_int
from tgforge._core.webhook import REQUEST_LINE

if TYPE_CHECKING:
    from collections.abc import Callable

    from tgforge.health import HealthStatus

__all__ = [
    "HEALTH_HOST",
    "HEALTH_PATH",
    "MAX_CONNECTIONS",
    "MAX_HEAD",
    "REQUEST_TIMEOUT",
    "HealthSlots",
    "answer",
    "answer_bytes",
    "bind_failed",
    "check_health_options",
    "head_end",
]


HEALTH_HOST: Final = "127.0.0.1"
"""Where the health endpoint listens by default: this machine only (DEC-152)."""

HEALTH_PATH: Final = "/health"
"""The one path served."""

MAX_HEAD: Final = 4096
"""The largest request head read, in bytes (a probe sends well under 200); a larger one is 431."""

REQUEST_TIMEOUT: Final = 2.0
"""Seconds a client has to send its whole request head; then the connection is closed without an answer. Also the
most the answer's write and the close may take. Read at each use, so tests replace it."""

MAX_CONNECTIONS: Final = 16
"""The most connections served at a time; more are closed at once (a probe makes one every few seconds)."""


class HealthSlots:
    """The connections the health endpoint serves: at most :data:`MAX_CONNECTIONS` at a time, whatever their address;
    a connection over it is closed at once. Thread-safe."""

    __slots__ = ("_free", "_lock")

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._free = MAX_CONNECTIONS

    def take(self, peer: object) -> bool:
        """A slot for a new connection; ``False`` when it must be closed at once."""
        with self._lock:
            if self._free <= 0:
                return False
            self._free -= 1
            return True

    def give(self, peer: object) -> None:
        """Give back a slot :meth:`take` gave."""
        with self._lock:
            self._free += 1


def check_health_options(port: int | None, host: str) -> None:
    """Check ``run_polling``'s ``health_port`` and ``health_host`` (``health_window`` is checked as ``health()``'s)."""
    if port is not None and (not is_int(port) or not 0 <= port <= 65535):  # noqa: PLR2004
        raise ValueError(f"health_port must be None or an int from 0 to 65535, not {port!r}")
    if not is_instance(host, str):
        raise TypeError(f"health_host must be a str, not {type(host).__name__}")
    if not host:  # "" would bind every interface: that must be said as "0.0.0.0" or "::"
        raise ValueError("health_host must not be empty; pass '0.0.0.0' (or '::') to listen on every interface")


def head_end(data: bytes) -> bool:
    """Whether ``data`` holds a whole request head (up to its empty line)."""
    return b"\r\n\r\n" in data or b"\n\n" in data


def answer_bytes(status: int, body: str = "") -> bytes:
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
    if not head_end(head):
        return answer_bytes(HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE)
    line = head.split(b"\n", 1)[0].removesuffix(b"\r").decode("latin-1")
    match = REQUEST_LINE.fullmatch(line)
    if match is None:
        return answer_bytes(HTTPStatus.BAD_REQUEST)
    method, target = match.group(1), match.group(2)
    try:
        path = urlsplit(target).path
    except ValueError:
        return answer_bytes(HTTPStatus.BAD_REQUEST)
    if path != HEALTH_PATH:
        return answer_bytes(HTTPStatus.NOT_FOUND)
    if method != "GET":
        return answer_bytes(HTTPStatus.METHOD_NOT_ALLOWED)
    now = status()
    age = "never" if now.age is None else f"{now.age:.1f}"
    if now.healthy:
        return answer_bytes(HTTPStatus.OK, f"ok {age}\n")
    return answer_bytes(HTTPStatus.SERVICE_UNAVAILABLE, f"stale {age}\n")


def bind_failed(error: OSError, host: str, port: int) -> OSError:
    """The error of a port that cannot be bound, naming it (``run_polling`` raises it before polling starts)."""
    reason = error.strerror or str(error)
    return OSError(error.errno, f"the health endpoint cannot listen on {host}:{port}: {reason}")
