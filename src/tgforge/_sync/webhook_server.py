# Generated from src/tgforge/_async/webhook_server.py by `python -m codegen` (codegen.unasync). Do not edit by hand.
"""The built-in server of ``run_webhook`` (DEC-048, DEC-065, DEC-159, DEC-183): one connection, one request, read
within its deadlines and answered.

The listening socket, the connections' threads (``Bot``) or tasks (``AsyncBot``), the deadlines, TLS and the linger
are the ``tgforge._io`` pair's (``listen``, ``Server``, ``Connection``); what does no I/O (the head parsing, the
endpoint check, the answers, the connection slots, the timeouts) is :mod:`tgforge._core.webhook`. The public names are
in :mod:`tgforge.webhook` (DEC-124).

Written once for both bots (DEC-162): the docstrings here are ``Bot``'s, each saying what differs on ``AsyncBot``.
Private; names here may change at any release.
"""

from __future__ import annotations

import functools
import ssl
from collections.abc import Callable
from http import HTTPStatus

import tgforge._io.sync as primitives
from tgforge._core import webhook as webhook_core
from tgforge._core.webhook import MAX_LINE, Endpoint, Head, Slots, logger, response

__all__: list[str] = []


def listen_webhook(
    host: str,
    port: int,
    endpoint: Endpoint,
    accept: Callable[[bytes], bool],
    ssl_context: ssl.SSLContext | None,
) -> primitives.Server:
    """``run_webhook``'s server, listening on ``host``:``port`` (``OSError`` when it cannot): each connection served
    by :func:`serve_connection`, within the limits of :class:`~tgforge._core.webhook.Slots` (DEC-159); TLS with
    ``ssl_context``. ``Bot`` accepts connections in ``serve_until``'s thread, a daemon thread per connection;
    ``AsyncBot`` serves them in the running loop, a task per connection, the TLS handshake within the head deadline."""
    return primitives.listen(
        host,
        port,
        functools.partial(serve_connection, endpoint, accept),
        Slots(),
        "webhook",
        timeout=webhook_core.REQUEST_TIMEOUT,
        line_limit=MAX_LINE,
        ssl_context=ssl_context,
        handshake_timeout=webhook_core.HEAD_TIMEOUT if ssl_context is not None else None,
    )


def serve_connection(endpoint: Endpoint, accept: Callable[[bytes], bool], connection: primitives.Connection) -> None:
    """One connection of ``run_webhook``: one request, its head read within ``HEAD_TIMEOUT`` and the whole of it
    within ``REQUEST_TIMEOUT`` (``tgforge._core.webhook``), then the answer. ``accept(body)`` hands the update over:
    200 when it was taken, 503 when not (no free worker at a shutdown). A connection cut off while reading (its
    deadline, a shutdown) is dropped without an answer and its update is not handed over, so no 200 is lost on a dead
    connection; the server closes the connection either way."""
    try:
        with connection.reading(
            min(webhook_core.HEAD_TIMEOUT, webhook_core.REQUEST_TIMEOUT), webhook_core.REQUEST_TIMEOUT
        ):
            request = _read_request(endpoint, connection)
        if request is None or connection.cut_off:  # the client went away, or the connection was cut off meanwhile
            return
        method, target, read = request
        if isinstance(read, bytes):
            status = HTTPStatus.OK if accept(read) else HTTPStatus.SERVICE_UNAVAILABLE
        else:
            status = read
        endpoint.log(method, target, status)
        connection.answer(response(status))
    except (OSError, EOFError) as error:  # a timeout, a dropped connection, a failed TLS handshake, a short body
        logger.debug("webhook: connection dropped (%s)", type(error).__name__)


def _read_request(endpoint: Endpoint, connection: primitives.Connection) -> tuple[str, str, int | bytes] | None:
    """``(method, target, status to answer or body)`` of one request read from ``connection``: the head through
    :class:`~tgforge._core.webhook.Head` (then the head deadline gives way to the request one), then a
    ``Content-Length`` body. ``None`` when the stream ends early on ``Bot``; ``AsyncBot`` raises
    ``IncompleteReadError`` (an ``EOFError``)."""
    head = Head()
    while True:
        line = connection.read_line()
        if line is not None and not line.endswith(b"\n"):  # the end of the stream inside the head
            return None
        if head.feed(line):
            break
    connection.head_read()
    if head.status:
        return head.method, head.target, head.status
    status, length = endpoint.check(head.method, head.target, head.headers)
    if status:
        return head.method, head.target, status
    body = connection.read_exactly(length)
    if len(body) < length:  # the client went away
        return None
    return head.method, head.target, body
