"""The built-in webhook server (DEC-048, DEC-065): ``run_webhook`` / ``stop_webhook`` on both bots.

The request handling of both servers is tested in memory: raw HTTP requests are fed to ``Bot``'s
``http.server`` handler (``BytesIO`` files) and to ``AsyncBot``'s ``asyncio`` connection handler (a ``StreamReader``
and a fake writer), and the answers are read back. One loopback smoke test per bot then runs ``run_webhook`` on
``127.0.0.1`` with an ephemeral port and talks to it with ``http.client``; the Bot API side stays
``httpx.MockTransport``. Nothing reaches the outside network.
"""

from __future__ import annotations

import asyncio
import http.client
import io
import json
import logging
import re
import socket
import ssl
import threading
import time
import tomllib
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor

import tgforge._webhook_server
from tgforge._generated.types import Message
from tgforge._webhook_server import (
    _MAX_BODY_SIZE,
    MAX_LINE,
    Connections,
    Endpoint,
    WebhookServer,
    _RequestHandler,
    serve_connection,
)
from tgforge.bot import AsyncBot, Bot
from tgforge.dispatcher import _AsyncWorkers, _WorkerPool
from tgforge.errors import BadRequest
from tgforge.webhook import SECRET_TOKEN_HEADER

ROOT = Path(__file__).parent.parent
FIXTURES = Path(__file__).parent / "fixtures"
BODY = (FIXTURES / "updates" / "message_private.json").read_bytes()
SECRET = "s3cret_Webhook-token"  # noqa: S105 (a test value)
PATH = "/telegram"
WRONG = "wrong"  # noqa: S105 (a test value)
WAIT = 10.0  # turns a hang into a failure; nothing waits this long when the code is right

Exchange = Callable[[bytes, Callable[[bytes], bool]], bytes]


def request(
    method: str = "POST",
    target: str = PATH,
    *,
    body: bytes = BODY,
    secret: str | None = SECRET,
    length: str | None = "auto",
    extra: tuple[str, ...] = (),
) -> bytes:
    """A raw HTTP/1.1 request; ``length="auto"`` sends the body's ``Content-Length``, ``None`` none."""
    lines = [f"{method} {target} HTTP/1.1", "Host: example.com"]
    if secret is not None:
        lines.append(f"{SECRET_TOKEN_HEADER}: {secret}")
    if length is not None:
        lines.append(f"Content-Length: {len(body) if length == 'auto' else length}")
    lines.extend(extra)
    return ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1") + body


def status_of(answer: bytes) -> int:
    first = answer.split(b"\r\n", 1)[0]
    assert first.startswith(b"HTTP/1.1 "), answer
    return int(first.split(b" ")[1])


def sync_exchange(raw: bytes, accept: Callable[[bytes], bool]) -> bytes:
    """Feeds ``raw`` to ``Bot``'s request handler in memory; the bytes it answers."""
    handler = _RequestHandler.__new__(_RequestHandler)
    handler.rfile = io.BytesIO(raw)
    handler.wfile = io.BytesIO()
    handler.server = SimpleNamespace(endpoint=Endpoint(PATH, SECRET, TOKEN), accept=accept)  # type: ignore[assignment]
    handler.client_address = ("127.0.0.1", 50000)
    handler.serve(lambda: True)
    return handler.wfile.getvalue()


class FakeWriter:
    def __init__(self) -> None:
        self.data = bytearray()
        self.closed = False
        self.eof = False

    def can_write_eof(self) -> bool:
        return True

    def write_eof(self) -> None:
        self.eof = True

    def write(self, data: bytes) -> None:
        self.data += data

    async def drain(self) -> None:
        pass

    def close(self) -> None:
        self.closed = True

    async def wait_closed(self) -> None:
        pass


def async_exchange(raw: bytes, accept: Callable[[bytes], bool]) -> bytes:
    """Feeds ``raw`` to ``AsyncBot``'s connection handler in memory; the bytes it answers."""

    async def main() -> bytes:
        reader = asyncio.StreamReader(limit=MAX_LINE)
        reader.feed_data(raw)
        reader.feed_eof()
        writer = FakeWriter()

        async def async_accept(body: bytes) -> bool:
            return accept(body)

        endpoint = Endpoint(PATH, SECRET, TOKEN)
        await serve_connection(endpoint, async_accept, Connections(), reader, writer)  # type: ignore[arg-type]
        assert writer.closed
        assert writer.eof or not writer.data
        return bytes(writer.data)

    return asyncio.run(main())


@pytest.fixture(params=[sync_exchange, async_exchange], ids=["Bot", "AsyncBot"])
def exchange(request: pytest.FixtureRequest) -> Exchange:
    return request.param  # type: ignore[no-any-return]


class Accepted:
    """The ``accept`` callback of a server: records the bodies, answers ``result``."""

    def __init__(self, result: bool = True) -> None:  # noqa: FBT001, FBT002
        self.result = result
        self.bodies: list[bytes] = []

    def __call__(self, body: bytes) -> bool:
        self.bodies.append(body)
        return self.result


# --- requests, in memory ---------------------------------------------------------------------------------------------


def test_update_accepted(exchange: Exchange) -> None:
    accepted = Accepted()
    answer = exchange(request(), accepted)
    assert status_of(answer) == 200
    assert b"Content-Length: 0\r\n" in answer
    assert b"Connection: close\r\n" in answer
    assert accepted.bodies == [BODY]


def test_query_string_and_header_case(exchange: Exchange) -> None:
    accepted = Accepted()
    raw = request(target=f"{PATH}?from=telegram").replace(
        SECRET_TOKEN_HEADER.encode(), b"x-telegram-bot-api-SECRET-token"
    )
    assert status_of(exchange(raw, accepted)) == 200
    assert accepted.bodies == [BODY]


def test_no_free_worker_at_shutdown_is_503(exchange: Exchange) -> None:
    accepted = Accepted(result=False)
    assert status_of(exchange(request(), accepted)) == 503
    assert accepted.bodies == [BODY]


@pytest.mark.parametrize(
    ("raw", "status"),
    [
        (request(target="/other"), 404),
        (request(target="/telegram/"), 404),
        (request("GET", body=b"", length=None), 405),
        (request("PUT"), 405),
        (request(secret=WRONG), 403),
        (request(secret=None), 403),
        (request(extra=(f"{SECRET_TOKEN_HEADER}: {SECRET}",)), 403),  # two secret headers
        (request(length=None), 411),
        (request(extra=("Transfer-Encoding: chunked",)), 411),
        (request(length="12abc"), 400),
        (request(length="-1"), 400),
        (request(extra=(f"Content-Length: {len(BODY)}",)), 400),  # two lengths
        (request(length=str(_MAX_BODY_SIZE + 1), body=b""), 413),
        (b"POST " + b"/x" * MAX_LINE + b" HTTP/1.1\r\n\r\n", 414),
        (b"NONSENSE\r\n\r\n", 400),
        (request(extra=("Transfer-Encoding : chunked",)), 400),
        (request(extra=("X-Note: a", " folded continuation")), 400),
        (request(extra=("\tTransfer-Encoding: chunked",)), 400),
        (request(extra=("Bad Name: value",)), 400),
        (request(extra=("Bad(name): value",)), 400),
        (request(extra=("no colon here",)), 400),
        (request(extra=("X-Note: a\rb",)), 400),
        (request(extra=tuple(f"X-{n}: {n}" for n in range(101))), 431),
        (request(extra=("X-Long: " + "a" * MAX_LINE,)), 431),
    ],
    ids=[
        "path",
        "path-slash",
        "get",
        "put",
        "secret-wrong",
        "secret-missing",
        "secret-twice",
        "no-length",
        "chunked",
        "length-garbage",
        "length-negative",
        "length-twice",
        "oversized",
        "line-too-long",
        "bad-request-line",
        "te-space",
        "folded",
        "folded-te",
        "name-space",
        "name-char",
        "no-colon",
        "value-cr",
        "too-many-headers",
        "header-too-long",
    ],
)
def test_rejected(exchange: Exchange, raw: bytes, status: int) -> None:
    accepted = Accepted()
    answer = exchange(raw, accepted)
    assert status_of(answer) == status
    assert accepted.bodies == []
    if status == 405:
        assert b"Allow: POST\r\n" in answer


def test_secret_checked_before_the_body_is_read(exchange: Exchange) -> None:
    # A wrong secret with a huge Content-Length is refused at once, the body is never waited for.
    accepted = Accepted()
    assert status_of(exchange(request(secret=WRONG, length=str(_MAX_BODY_SIZE), body=b""), accepted)) == 403


def test_client_gone_before_the_body_ends(exchange: Exchange) -> None:
    accepted = Accepted()
    assert exchange(request(length=str(len(BODY) + 10)), accepted) == b""
    assert accepted.bodies == []


def test_no_100_continue_before_the_checks(exchange: Exchange) -> None:
    # A client that waits for 100 Continue gets the refusal itself, never an invitation to send the body.
    raw = request(secret=WRONG, body=b"", extra=("Expect: 100-continue",))
    answer = exchange(raw, Accepted())
    assert status_of(answer) == 403
    assert b"100 Continue" not in answer


def test_sync_connection_cut_off_while_reading_is_not_handed_over() -> None:
    # The deadline (or a shutdown) cut the connection off just as the body was read: read() says so, the update is not
    # handed to a worker and no 200 is written (Telegram sends it again on a new connection).
    accepted = Accepted()
    handler = _RequestHandler.__new__(_RequestHandler)
    handler.rfile = io.BytesIO(request())
    handler.wfile = io.BytesIO()
    handler.server = SimpleNamespace(endpoint=Endpoint(PATH, SECRET, TOKEN), accept=accepted)  # type: ignore[assignment]
    handler.serve(lambda: False)
    assert accepted.bodies == []
    assert handler.wfile.getvalue() == b""


def test_sync_abort_or_hand_over_never_both() -> None:
    server = WebhookServer(("127.0.0.1", 0), Endpoint(PATH, SECRET, TOKEN), Accepted(), None)
    first, second = socket.socket(), socket.socket()
    try:
        # Cut off first: the late stop_reading reports it, so the request is not handed over.
        assert server.start_reading(first)
        server.abort_reading(first)
        assert not server.stop_reading(first)
        # Read first: the late deadline leaves the connection alone.
        assert server.start_reading(second)
        assert server.stop_reading(second)
        server.abort_reading(second)
        assert second.fileno() != -1
    finally:
        first.close()
        second.close()
        server.close()


def test_token_never_logged(exchange: Exchange, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    assert status_of(exchange(request(target=f"/bot{TOKEN}/hook"), Accepted())) == 404
    assert status_of(exchange(request(target=f"/{TOKEN}" * 7000), Accepted())) in (400, 414)
    assert caplog.records
    assert TOKEN not in caplog.text


# --- run_webhook options, no server ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("kwargs", "error"),
    [
        ({"url": b"https://example.com"}, TypeError),
        ({"path": "telegram"}, ValueError),
        ({"port": 70000}, ValueError),
        ({"port": True}, ValueError),
        ({"host": None}, TypeError),
        ({"workers": 0}, ValueError),
        ({"secret_token": "has space"}, ValueError),
        ({"secret_token": 12}, TypeError),
        ({"allowed_updates": "message"}, TypeError),
        ({"ssl_context": "cert.pem"}, TypeError),
    ],
)
def test_options_checked_before_anything(flavor: Flavor, kwargs: dict[str, Any], error: type[Exception]) -> None:
    requests: list[httpx.Request] = []
    arguments = {"url": "https://example.com/telegram", **kwargs}
    url = arguments.pop("url")
    with pytest.raises(error) as raised:
        flavor.run(requests.append, lambda bot: bot.run_webhook(url, **arguments))  # type: ignore[arg-type]
    assert requests == []
    assert "has space" not in str(raised.value)  # a secret is never echoed


def test_signature_keyword_only() -> None:
    import inspect

    for bot_class in (Bot, AsyncBot):
        parameters = list(inspect.signature(bot_class.run_webhook).parameters.values())[1:]
        assert parameters[0].name == "url"
        assert parameters[0].kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
        assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in parameters[1:])
        assert [p.name for p in parameters[1:]] == [
            "host",
            "port",
            "path",
            "secret_token",
            "allowed_updates",
            "workers",
            "ssl_context",
        ]


def test_not_while_polling_and_vice_versa(flavor: Flavor) -> None:
    bot = flavor.make()
    try:
        bot._polling = True
        with pytest.raises(RuntimeError, match="run_polling is already running"):
            flavor.run(None, lambda b: bot.run_webhook("https://example.com/telegram"))
        bot._polling = False
        bot._webhook = True
        with pytest.raises(RuntimeError, match="run_webhook is already running"):
            flavor.run(None, lambda b: bot.run_polling())
    finally:
        bot._polling = bot._webhook = False
        flavor.close(bot)


def test_stop_webhook_when_not_serving_does_nothing(flavor: Flavor) -> None:
    bot = flavor.make()
    bot.stop_webhook()
    flavor.close(bot)


def test_runtime_dependencies_unchanged() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["dependencies"] == ["httpx>=0.27", "msgspec>=0.19"]


# --- workers: a request waiting for a free worker gives up at shutdown -----------------------------------------------


def test_worker_pool_offer() -> None:
    stop, release, started = threading.Event(), threading.Event(), threading.Event()
    pool = _WorkerPool(1, stop.set)
    ran: list[str] = []
    try:
        assert pool.offer(lambda: (started.set(), release.wait(WAIT), ran.append("first")), stop)
        assert started.wait(WAIT)
        timer = threading.Timer(0.1, stop.set)
        timer.start()
        assert not pool.offer(lambda: ran.append("second"), stop)  # busy, then stopped
        timer.join()
    finally:
        release.set()
        pool.join()
    assert ran == ["first"]


def test_async_workers_offer() -> None:
    async def main() -> list[str]:
        stop, release = asyncio.Event(), asyncio.Event()
        pool = _AsyncWorkers(1, stop.set)
        ran: list[str] = []

        async def first() -> None:
            await release.wait()
            ran.append("first")

        async def second() -> None:
            ran.append("second")

        assert await pool.offer(first, stop)
        asyncio.get_running_loop().call_later(0.01, stop.set)
        assert not await pool.offer(second, stop)  # busy, then stopped
        release.set()
        await pool.join()
        stop.clear()
        assert await pool.offer(second, stop)  # free again
        await pool.join()
        return ran

    assert asyncio.run(main()) == ["first", "second"]


# --- loopback smoke tests --------------------------------------------------------------------------------------------


class FakeApi:
    """The Bot API: answers ``setWebhook`` (recording its body) and, once it was called, starts ``client`` in a
    thread with the address the bot listens on and the secret it set."""

    def __init__(self, client: Callable[[tuple[str, int], str], None], bot_ref: list[Any]) -> None:
        self.client = client
        self.bot_ref = bot_ref
        self.bodies: list[dict[str, Any]] = []
        self.thread: threading.Thread | None = None
        self.failure: list[BaseException] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/setWebhook"), request.url.path
        body = json.loads(request.content)
        self.bodies.append(body)
        address = self.bot_ref[0]._webhook_address

        def run() -> None:
            try:
                self.client(address, body["secret_token"])
            except BaseException as error:
                self.failure.append(error)
                self.bot_ref[0].stop_webhook()

        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()
        return httpx.Response(200, json={"ok": True, "result": True})


def call_http(address: tuple[str, int], method: str, target: str, body: bytes = b"", **headers: str) -> int:
    connection = http.client.HTTPConnection(*address, timeout=WAIT)
    try:
        connection.request(method, target, body=body, headers=headers)
        return connection.getresponse().status
    finally:
        connection.close()


def secret_header(secret: str) -> dict[str, str]:
    return {"X-Telegram-Bot-Api-Secret-Token": secret}


def test_smoke(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    """``run_webhook`` on 127.0.0.1: ``setWebhook``, rejected requests, an update dispatched, a clean shutdown that
    waits for the handler in flight; the token in the URL path is in no log record."""
    caplog.set_level(logging.DEBUG)
    path = f"/hook/{TOKEN}"
    url = f"https://example.com{path}"
    handled: list[str] = []
    go = threading.Event()
    statuses: list[int] = []
    bot_ref: list[Any] = []

    def client(address: tuple[str, int], secret: str) -> None:
        header = secret_header(secret)
        statuses.append(call_http(address, "POST", path, BODY, **secret_header("wrong")))
        statuses.append(call_http(address, "POST", "/elsewhere", BODY, **header))
        statuses.append(call_http(address, "GET", path, **header))
        # Too large: refused from the header alone, the body is never sent.
        connection = http.client.HTTPConnection(*address, timeout=WAIT)
        connection.putrequest("POST", path)
        connection.putheader(SECRET_TOKEN_HEADER, secret)
        connection.putheader("Content-Length", str(_MAX_BODY_SIZE + 1))
        connection.endheaders()
        statuses.append(connection.getresponse().status)
        connection.close()
        statuses.append(call_http(address, "POST", path, BODY, **header))
        go.set()  # the handler, already stopping the server, may finish now

    def on_text(message: Message) -> None:
        bot_ref[0].stop_webhook()
        assert go.wait(WAIT)
        handled.append(message.text or "")

    async def async_on_text(message: Message) -> None:
        bot_ref[0].stop_webhook()
        await asyncio.to_thread(go.wait, WAIT)
        handled.append(message.text or "")

    api = FakeApi(client, bot_ref)

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        bot.on_message()(async_on_text if flavor.is_async else on_text)
        return bot.run_webhook(url, port=0)

    flavor.run(api, serve)

    assert api.failure == []
    assert statuses == [403, 404, 405, 413, 200]
    assert handled == ["Hi! What can you do?"]  # run_webhook returned after the handler in flight
    (body,) = api.bodies
    assert body["url"] == url
    assert body["allowed_updates"] == ["message"]
    assert re.fullmatch(r"[A-Za-z0-9_-]{43}", body["secret_token"])
    assert bot_ref[0]._webhook is False
    assert bot_ref[0]._webhook_address is None
    assert api.thread is not None
    api.thread.join(WAIT)
    assert not [t for t in threading.enumerate() if t.name.startswith(("tgforge-webhook", "tgforge-worker"))]
    assert TOKEN not in caplog.text


def test_stop_from_another_thread_with_a_given_secret(flavor: Flavor) -> None:
    bot_ref: list[Any] = []
    seen: list[str] = []

    def client(address: tuple[str, int], secret: str) -> None:
        seen.append(secret)
        bot_ref[0].stop_webhook()

    api = FakeApi(client, bot_ref)

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        return bot.run_webhook(
            "https://example.com/a",
            port=0,
            path="/b",
            secret_token=SECRET,
            allowed_updates=["callback_query"],
            workers=1,
        )

    flavor.run(api, serve)
    assert api.thread is not None
    api.thread.join(WAIT)
    assert seen == [SECRET]
    assert api.bodies[0]["allowed_updates"] == ["callback_query"]
    assert api.bodies[0]["url"] == "https://example.com/a"


def test_port_in_use_raises_before_set_webhook(flavor: Flavor) -> None:
    taken = socket.socket()
    taken.bind(("127.0.0.1", 0))
    taken.listen()
    requests: list[httpx.Request] = []
    try:
        with pytest.raises(OSError):  # noqa: PT011 (the platform's "address in use")
            flavor.run(
                requests.append,  # type: ignore[arg-type]
                lambda bot: bot.run_webhook("https://example.com/t", port=taken.getsockname()[1]),
            )
    finally:
        taken.close()
    assert requests == []


def test_set_webhook_error_raised_and_server_closed(flavor: Flavor) -> None:
    bot_ref: list[Any] = []
    addresses: list[tuple[str, int]] = []

    def answer(request: httpx.Request) -> httpx.Response:
        addresses.append(bot_ref[0]._webhook_address)
        body = {"ok": False, "error_code": 400, "description": "Bad Request: bad webhook: HTTPS url must be provided"}
        return httpx.Response(400, json=body)

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        return bot.run_webhook("http://example.com/t", port=0)

    with pytest.raises(BadRequest):
        flavor.run(answer, serve)
    assert bot_ref[0]._webhook is False
    # The port is free again: it can be bound at once.
    again = socket.socket()
    try:
        again.bind(addresses[0])
    finally:
        again.close()


class RecordingContext(ssl.SSLContext):
    """Records how the server wraps its socket; returns it unwrapped (no certificate needed)."""

    calls: list[dict[str, Any]]

    def wrap_socket(self, sock: socket.socket, **kwargs: Any) -> socket.socket:  # type: ignore[override]
        self.calls.append(kwargs)
        return sock


def test_sync_ssl_context_wraps_the_listening_socket() -> None:
    context = RecordingContext(ssl.PROTOCOL_TLS_SERVER)
    context.calls = []
    server = WebhookServer(("127.0.0.1", 0), Endpoint(PATH, SECRET, TOKEN), Accepted(), context)
    try:
        assert context.calls == [{"server_side": True, "do_handshake_on_connect": False}]
    finally:
        server.close()


def test_async_ssl_context_passed_to_the_server(monkeypatch: pytest.MonkeyPatch) -> None:
    start_server = asyncio.start_server
    seen: list[dict[str, Any]] = []

    async def recording(*args: Any, **kwargs: Any) -> asyncio.Server:
        seen.append(dict(kwargs))
        kwargs.update(ssl=None, ssl_handshake_timeout=None)
        return await start_server(*args, **kwargs)

    monkeypatch.setattr(asyncio, "start_server", recording)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    bot_ref: list[Any] = []

    def answer(request: httpx.Request) -> httpx.Response:
        bot_ref[0].stop_webhook()
        return httpx.Response(200, json={"ok": True, "result": True})

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        return bot.run_webhook("https://example.com/t", port=0, ssl_context=context)

    Flavor(AsyncBot).run(answer, serve)
    assert seen[0]["ssl"] is context
    assert seen[0]["ssl_handshake_timeout"] == 10.0


# --- slow clients and shutdown while a request is being read ---------------------------------------------------------

PARTIAL = b"POST /telegram HTTP/1.1\r\n"  # a request that never ends


def _dropped(client: socket.socket) -> bool:
    """The server closed the connection without an answer."""
    try:
        return client.recv(1024) == b""
    except ConnectionError:
        return True


@pytest.mark.parametrize("trigger", ["deadline", "close"])
def test_sync_connection_dropped_while_reading(monkeypatch: pytest.MonkeyPatch, trigger: str) -> None:
    if trigger == "deadline":
        monkeypatch.setattr(tgforge._webhook_server, "REQUEST_TIMEOUT", 0.1)
    accepted = Accepted()
    server = WebhookServer(("127.0.0.1", 0), Endpoint(PATH, SECRET, TOKEN), accepted, None)
    closed = False
    try:
        with socket.create_connection(server.server_address[:2], timeout=WAIT) as client:
            client.sendall(PARTIAL)
            started = time.monotonic()
            server.handle_request()  # accepts it and starts its thread
            if trigger == "close":
                deadline = time.monotonic() + WAIT
                while not server._reading and time.monotonic() < deadline:
                    time.sleep(0.01)
                time.sleep(0.2)  # the thread is blocked in its read by now
                server.close()  # drops it at once, without waiting for the request deadline
                closed = True
            assert _dropped(client)
            # Long before the 10 s timeout of a single read: a blocked read is cut off (Windows included).
            assert time.monotonic() - started < WAIT / 2
    finally:
        if not closed:
            server.close()
    assert accepted.bodies == []


def test_async_slow_client_dropped(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tgforge._webhook_server, "REQUEST_TIMEOUT", 0.05)

    async def main() -> FakeWriter:
        reader = asyncio.StreamReader()
        reader.feed_data(PARTIAL)  # and no end of stream
        writer = FakeWriter()
        await serve_connection(Endpoint(PATH, SECRET, TOKEN), never, Connections(), reader, writer)  # type: ignore[arg-type]
        return writer

    writer = asyncio.run(main())
    assert writer.closed
    assert writer.data == b""


async def never(body: bytes) -> bool:
    raise AssertionError("no body should be accepted")


def test_async_close_cancels_connections_still_reading() -> None:
    async def main() -> FakeWriter:
        reader = asyncio.StreamReader()
        reader.feed_data(PARTIAL)
        writer = FakeWriter()
        connections = Connections()
        task = asyncio.ensure_future(
            serve_connection(Endpoint(PATH, SECRET, TOKEN), never, connections, reader, writer)  # type: ignore[arg-type]
        )
        while not connections.tasks:
            await asyncio.sleep(0)
        await asyncio.wait_for(connections.close(), WAIT)
        assert task.cancelled()
        # A connection that arrives after the close is closed at once.
        late = FakeWriter()
        await serve_connection(Endpoint(PATH, SECRET, TOKEN), never, connections, reader, late)  # type: ignore[arg-type]
        assert late.closed
        return writer

    writer = asyncio.run(main())
    assert writer.closed
    assert writer.data == b""


# --- the connection limit --------------------------------------------------------------------------------------------


def _wait_until(condition: Callable[[], bool]) -> None:
    deadline = time.monotonic() + WAIT
    while not condition():
        assert time.monotonic() < deadline, "timed out"
        time.sleep(0.01)


def _served(server: WebhookServer, accepted: Accepted) -> int:
    """Sends a whole valid request to ``server``, lets it handle the connection; the answer's status."""
    with socket.create_connection(server.server_address[:2], timeout=WAIT) as client:
        client.sendall(request())
        server.handle_request()
        answer = b""
        while chunk := client.recv(4096):
            answer += chunk
    return status_of(answer)


def test_sync_connection_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tgforge._webhook_server, "_MAX_CONNECTIONS", 1)  # read when the server (its semaphore) is made
    accepted = Accepted()
    server = WebhookServer(("127.0.0.1", 0), Endpoint(PATH, SECRET, TOKEN), accepted, None)
    try:
        first = socket.create_connection(server.server_address[:2], timeout=WAIT)
        try:
            first.sendall(PARTIAL)
            server.handle_request()  # the first connection takes the one slot and keeps reading
            with socket.create_connection(server.server_address[:2], timeout=WAIT) as second:
                server.handle_request()  # one too many: closed at once, no thread, no answer
                started = time.monotonic()
                assert second.recv(1024) == b""
                assert time.monotonic() - started < WAIT / 2
            assert len(server._connection_threads) == 1
        finally:
            first.close()  # its thread reads the end of the stream and gives the slot back
        _wait_until(lambda: not server._connection_threads)
        assert _served(server, accepted) == 200  # the slot is free again: a new connection is served
        assert accepted.bodies == [BODY]
    finally:
        server.close()


def test_sync_thread_start_failure_gives_the_slot_back(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tgforge._webhook_server, "_MAX_CONNECTIONS", 1)
    start = threading.Thread.start
    failures: list[str] = []

    def failing_start(self: threading.Thread) -> None:
        if self.name == "tgforge-webhook" and not failures:
            failures.append(self.name)
            raise RuntimeError("can't start new thread")
        start(self)

    monkeypatch.setattr(threading.Thread, "start", failing_start)
    accepted = Accepted()
    server = WebhookServer(("127.0.0.1", 0), Endpoint(PATH, SECRET, TOKEN), accepted, None)
    try:
        with socket.create_connection(server.server_address[:2], timeout=WAIT) as client:
            client.sendall(request())
            server.handle_request()  # process_request raises; socketserver logs it and closes the connection
            assert _dropped(client)
        assert failures == ["tgforge-webhook"]
        assert not server._connection_threads  # close() must not join a thread that never started
        assert _served(server, accepted) == 200  # the one slot was given back
        assert accepted.bodies == [BODY]
    finally:
        started = time.monotonic()
        server.close()
        assert time.monotonic() - started < WAIT / 2


def test_async_connection_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tgforge._webhook_server, "_MAX_CONNECTIONS", 1)
    accepted = Accepted()

    async def accept(body: bytes) -> bool:
        return accepted(body)

    async def main() -> None:
        endpoint = Endpoint(PATH, SECRET, TOKEN)
        connections = Connections()
        first_reader, first_writer = asyncio.StreamReader(), FakeWriter()
        first_reader.feed_data(PARTIAL)  # and keeps reading
        first = asyncio.ensure_future(
            serve_connection(endpoint, accept, connections, first_reader, first_writer)  # type: ignore[arg-type]
        )
        while not connections.tasks:
            await asyncio.sleep(0)
        # One too many: closed at once, without an answer, the request never read.
        second_reader, second = asyncio.StreamReader(), FakeWriter()
        second_reader.feed_data(request())
        await asyncio.wait_for(serve_connection(endpoint, accept, connections, second_reader, second), WAIT)  # type: ignore[arg-type]
        assert second.closed
        assert second.data == b""
        # The first client goes away: its task ends and the slot is free again.
        first_reader.feed_eof()
        await asyncio.wait_for(first, WAIT)
        assert first_writer.data == b""
        assert not connections.tasks
        third_reader, third = asyncio.StreamReader(), FakeWriter()
        third_reader.feed_data(request())
        third_reader.feed_eof()
        await asyncio.wait_for(serve_connection(endpoint, accept, connections, third_reader, third), WAIT)  # type: ignore[arg-type]
        assert status_of(bytes(third.data)) == 200

    asyncio.run(main())
    assert accepted.bodies == [BODY]
