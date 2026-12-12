# Generated from src/tgforge/_async/health_server.py by `python -m codegen` (codegen.unasync). Do not edit by hand.
"""The health endpoint of ``run_polling(health_port=…)`` (DEC-152, DEC-183). The public names are in
:mod:`tgforge.health` (DEC-124).

One route, ``GET /health``: 200 ``ok <age>`` while ``bot.health()`` is healthy, otherwise 503 ``stale <age>``
(``stale never`` before the first answered ``getUpdates``); any other path 404, any other method on it 405, a request
that is not HTTP 400. Nothing else is served: no token, no update data, no other route. One request per connection,
read within ``REQUEST_TIMEOUT`` and at most ``MAX_HEAD`` bytes (``tgforge._core.health``); no request is logged.

The listening socket, the connections' threads (``Bot``) or tasks (``AsyncBot``), the deadline and the linger are the
``tgforge._io`` pair's; what does no I/O (the options, the limits, the answer) is :mod:`tgforge._core.health`.

Written once for both bots (DEC-162): the docstrings here are ``Bot``'s, each saying what differs on ``AsyncBot``.
Private; names here may change at any release.
"""

from __future__ import annotations

import contextlib
import functools
import logging
from collections.abc import Callable
from typing import TYPE_CHECKING, Final

import tgforge._io.sync as primitives
from tgforge._core import health as health_core
from tgforge._core.health import HEALTH_PATH, MAX_HEAD, HealthSlots, answer, bind_failed, head_end

if TYPE_CHECKING:
    from tgforge.health import HealthStatus

__all__: list[str] = []

_logger: Final = logging.getLogger("tgforge.health")


class HealthServer:
    """The health endpoint of ``run_polling``, listening from :meth:`start` until :meth:`close`: on ``Bot`` served by a
    daemon thread, a daemon thread per connection; on ``AsyncBot`` by ``asyncio.start_server`` in the bot's loop, a
    task per connection; at most ``MAX_CONNECTIONS`` at a time."""

    __slots__ = ("_server",)

    def __init__(self, server: primitives.Server) -> None:
        self._server = server

    @property
    def address(self) -> tuple[str, int]:
        """The host and port it listens on (the port chosen by the system for ``health_port=0``)."""
        return self._server.address

    @classmethod
    def start(cls, host: str, port: int, status: Callable[[], HealthStatus]) -> HealthServer:
        """Listen on ``host``:``port`` and serve ``status()`` until :meth:`close`; an ``OSError`` naming them when the
        port cannot be bound."""
        try:
            server = primitives.listen(
                host,
                port,
                functools.partial(_serve, status),
                HealthSlots(),
                "health",
                timeout=health_core.REQUEST_TIMEOUT,
                line_limit=MAX_HEAD + 1,
                in_background=True,
            )
        except OSError as error:
            raise bind_failed(error, host, port) from error
        _logger.info("health endpoint on http://%s:%d%s", host, server.address[1], HEALTH_PATH)
        return cls(server)

    def close(self) -> None:
        """Stop serving and listening; on ``Bot`` the connections in progress end on their own (each within a few
        seconds), on ``AsyncBot`` they are ended."""
        self._server.close(finish=False)


def _serve(status: Callable[[], HealthStatus], connection: primitives.Connection) -> None:
    """One connection: its request head read within ``REQUEST_TIMEOUT``, then the answer; a client that goes away or
    runs out of time is closed without one."""
    try:
        with connection.reading(health_core.REQUEST_TIMEOUT, health_core.REQUEST_TIMEOUT):
            head = _read_head(connection)
    except (OSError, EOFError):  # a timeout or a dropped connection
        return
    if head is None or connection.cut_off:
        return
    with contextlib.suppress(OSError):  # the client went away meanwhile
        connection.answer(answer(head, status))


def _read_head(connection: primitives.Connection) -> bytes | None:
    """The request head (the whole of it, however slowly it comes), or ``None`` when the client went away; at most
    ``MAX_HEAD + 1`` bytes."""
    data = b""
    while not head_end(data) and len(data) <= MAX_HEAD:
        chunk = connection.read(MAX_HEAD + 1 - len(data))
        if not chunk:
            return None
        data += chunk
    return data
