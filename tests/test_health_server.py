"""The health endpoint of ``run_polling(health_port=…)`` (DEC-152) on both bots, over real loopback sockets.

The server listens on ``127.0.0.1`` port ``0`` (the system picks a free one); the bot reads its address from the
private ``_health_address``, as the webhook tests read ``_webhook_address``. The ``no_network`` guard covers ``httpx``
and ``urllib`` only, so these loopback connections are allowed; Telegram is still a ``httpx.MockTransport``.

``Script`` answers each ``getUpdates`` with the next scripted step: before answering it sends the probe requests to the
health endpoint (a raw socket on ``Bot``, ``asyncio`` streams on ``AsyncBot``, whose server runs in the same loop) and
keeps the raw answers, then moves the fake clock of ``tgforge.health`` by the step's seconds. When the steps run out it
calls ``stop_polling()`` and answers an empty batch.
"""

from __future__ import annotations

import asyncio
import json
import socket
import sys
from collections.abc import Callable
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor

import tgforge._core.health
import tgforge._health_server
import tgforge.health
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import Conflict

WAIT = 10.0  # seconds a probe may take before the test fails

GET = b"GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n"

MESSAGE: dict[str, Any] = {
    "message_id": 1,
    "date": 0,
    "chat": {"id": 1, "type": "private"},
    "from": {"id": 1, "is_bot": False, "first_name": "A"},
    "text": "hi",
}


class Clock:
    """The fake clocks of ``tgforge.health`` (monotonic ``now``, wall time a fixed offset ahead)."""

    def __init__(self) -> None:
        self.now = 1000.0

    def monotonic(self) -> float:
        return self.now

    def wall(self) -> float:
        return 1_800_000_000.0 + self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    fake = Clock()
    monkeypatch.setattr(tgforge.health, "_monotonic", fake.monotonic)
    monkeypatch.setattr(tgforge.health, "_wall_clock", fake.wall)
    return fake


Answer = Callable[[httpx.Request], httpx.Response]


def empty(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"ok": True, "result": []})


def updates(*update_ids: int) -> Answer:
    result = [{"update_id": update_id, "message": MESSAGE} for update_id in update_ids]
    return lambda request: httpx.Response(200, json={"ok": True, "result": result})


def network_failure(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("scripted failure", request=request)


def conflict(request: httpx.Request) -> httpx.Response:
    body = {"ok": False, "error_code": 409, "description": "Conflict: terminated by other getUpdates request"}
    return httpx.Response(409, json=body)


def probe(address: tuple[str, int], request: bytes) -> bytes:
    """Send ``request`` and read the answer up to the server's close."""
    with socket.create_connection(address, timeout=WAIT) as client:
        client.sendall(request)
        data = b""
        while chunk := client.recv(65536):
            data += chunk
    return data


async def async_probe(address: tuple[str, int], request: bytes) -> bytes:
    reader, writer = await asyncio.open_connection(*address)
    try:
        writer.write(request)
        await writer.drain()
        return await asyncio.wait_for(reader.read(), WAIT)
    finally:
        writer.close()
        await writer.wait_closed()


def parse(raw: bytes) -> tuple[int, dict[str, str], bytes]:
    """``(status, headers with lowercased names, body)`` of a raw answer."""
    head, _, body = raw.partition(b"\r\n\r\n")
    lines = head.decode("ascii").split("\r\n")
    assert lines[0].startswith("HTTP/1.1 "), lines[0]
    headers = {name.lower(): value.strip() for name, _, value in (line.partition(":") for line in lines[1:])}
    assert int(headers["content-length"]) == len(body)
    return int(lines[0].split()[1]), headers, body


class Script:
    """The fake Bot API: ``(seconds, answer)`` steps in order, the health endpoint probed before each answer."""

    def __init__(self, clock: Clock, *steps: tuple[float, Answer], probes: tuple[bytes, ...] = (GET,)) -> None:
        self.clock = clock
        self.steps = list(steps)
        self.probes = probes
        self.seen: list[list[bytes]] = []  # the raw answers of the probes, per getUpdates
        self.addresses: list[tuple[str, int] | None] = []
        self.requests = 0
        self.bot: Bot | AsyncBot | None = None

    def _address(self) -> tuple[str, int] | None:
        assert self.bot is not None
        address = self.bot._health_address  # noqa: SLF001 (where the endpoint listens, port 0 resolved)
        self.addresses.append(address)
        return address

    def _next(self, request: httpx.Request, answers: list[bytes]) -> httpx.Response:
        assert self.bot is not None
        self.seen.append(answers)
        if not self.steps:
            self.bot.stop_polling()
            return empty(request)
        seconds, answer = self.steps.pop(0)
        self.clock.now += seconds
        return answer(request)

    @staticmethod
    def _confirming(request: httpx.Request) -> bool:
        assert request.url.path.endswith("/getUpdates"), request.url.path
        return json.loads(request.content).get("limit") == 1

    def sync(self, request: httpx.Request) -> httpx.Response:
        self.requests += 1
        if self._confirming(request):
            return empty(request)
        address = self._address()
        return self._next(request, [] if address is None else [probe(address, sent) for sent in self.probes])

    async def asynchronous(self, request: httpx.Request) -> httpx.Response:
        self.requests += 1
        if self._confirming(request):
            return empty(request)
        address = self._address()
        answers = [] if address is None else [await async_probe(address, sent) for sent in self.probes]
        return self._next(request, answers)


def make(flavor: Flavor, script: Script) -> Bot | AsyncBot:
    """A bot over ``script`` with a no-op message handler."""
    transport = httpx.MockTransport(script.asynchronous if flavor.is_async else script.sync)
    bot = flavor.make(transport=transport, connect_retries=0)
    if isinstance(bot, AsyncBot):

        async def async_handler(message: Any) -> None:
            pass

        bot.on_message()(async_handler)
    else:

        def handler(message: Any) -> None:
            pass

        bot.on_message()(handler)
    script.bot = bot
    return bot


def poll(bot: Bot | AsyncBot, **options: Any) -> None:
    if isinstance(bot, AsyncBot):
        asyncio.run(bot.run_polling(workers=1, **options))
    else:
        bot.run_polling(workers=1, **options)


def run(flavor: Flavor, script: Script, **options: Any) -> Bot | AsyncBot:
    """A bot over ``script`` polled with the endpoint on ``127.0.0.1`` port ``0`` until it returns or raises."""
    bot = make(flavor, script)
    try:
        poll(bot, **{"health_port": 0, **options})
    finally:
        flavor.close(bot)
    return bot


def assert_gone(bot: Bot | AsyncBot, address: tuple[str, int] | None) -> None:
    """The endpoint no longer listens: the bot forgot it and its port can be bound again (``SO_REUSEADDR`` off
    Windows for the closed connections still in ``TIME_WAIT``; it never lets a bind take a listening port there)."""
    assert bot._health_address is None  # noqa: SLF001
    assert address is not None
    with socket.socket() as again:
        if sys.platform != "win32":
            again.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        again.bind(address)


def test_codes_and_bodies_follow_the_health_status(flavor: Flavor, clock: Clock) -> None:
    script = Script(clock, (0, empty), (30, network_failure), (60, network_failure), (0, updates(1)))
    run(flavor, script)
    answers = [parse(raw) for (raw,) in script.seen]
    assert [(status, body) for status, _, body in answers] == [
        (503, b"stale never\n"),  # before the first answered getUpdates
        (200, b"ok 0.0\n"),
        (200, b"ok 30.0\n"),  # a failed call: the age grows, within the default 80 s window
        (503, b"stale 90.0\n"),  # past the window
        (200, b"ok 0.0\n"),  # a full batch answered: the age reset
    ]
    for _, headers, _ in answers:
        assert headers["content-type"] == "text/plain; charset=utf-8"
        assert headers["cache-control"] == "no-store"
        assert headers["connection"] == "close"


def test_health_window_is_used(flavor: Flavor, clock: Clock) -> None:
    script = Script(clock, (0, empty), (5, network_failure), (10, network_failure))
    run(flavor, script, health_window=10)
    assert [parse(raw)[2] for (raw,) in script.seen] == [b"stale never\n", b"ok 0.0\n", b"ok 5.0\n", b"stale 15.0\n"]


def test_only_get_health_is_served(flavor: Flavor, clock: Clock) -> None:
    probes = {
        b"GET / HTTP/1.1\r\n\r\n": (404, {}),
        b"GET /healthz HTTP/1.1\r\n\r\n": (404, {}),
        b"GET /health/ HTTP/1.1\r\n\r\n": (404, {}),
        b"GET /bot" + TOKEN.encode() + b"/getMe HTTP/1.1\r\n\r\n": (404, {}),
        b"POST /health HTTP/1.1\r\nContent-Length: 2\r\n\r\n{}": (405, {"allow": "GET"}),
        b"HEAD /health HTTP/1.1\r\n\r\n": (405, {"allow": "GET"}),
        b"DELETE /health HTTP/1.0\r\n\r\n": (405, {"allow": "GET"}),
        b"not http\r\n\r\n": (400, {}),
        b"GET /health HTTP/1.1\r\nX: " + b"a" * 5000 + b"\r\n\r\n": (431, {}),
        b"GET /health?verbose=1 HTTP/1.0\n\n": (200, {}),  # the query is not part of the path
    }
    script = Script(clock, (0, empty), probes=tuple(probes))
    run(flavor, script)
    for (sent, (code, extra)), raw in zip(probes.items(), script.seen[1], strict=True):
        status, headers, body = parse(raw)
        assert status == code, sent
        assert extra.items() <= headers.items(), sent
        assert body == (b"ok 0.0\n" if code == 200 else b""), sent  # noqa: PLR2004


def test_no_token_in_any_answer(flavor: Flavor, clock: Clock) -> None:
    probes = (GET, b"GET /bot" + TOKEN.encode() + b"/x HTTP/1.1\r\n\r\n", b"POST /health HTTP/1.1\r\n\r\n")
    script = Script(clock, (0, updates(7)), (1, network_failure), probes=probes)
    run(flavor, script)
    everything = b"".join(raw for answers in script.seen for raw in answers)
    assert TOKEN.encode() not in everything
    assert TOKEN.split(":")[1].encode() not in everything
    assert b"hi" not in everything.replace(b"ok", b"")  # no update data either


def test_listens_on_loopback_by_default_and_is_gone_after_stop_polling(flavor: Flavor, clock: Clock) -> None:
    script = Script(clock, (0, empty))
    bot = run(flavor, script)
    address = script.addresses[0]
    assert address is not None
    assert address[0] == "127.0.0.1"
    assert address[1] > 0
    assert_gone(bot, address)


def test_gone_after_a_conflict(flavor: Flavor, clock: Clock) -> None:
    script = Script(clock, (0, empty), (0, conflict))
    bot = make(flavor, script)
    with pytest.raises(Conflict):
        poll(bot, health_port=0)
    flavor.close(bot)
    assert parse(script.seen[1][0])[0] == 200  # noqa: PLR2004 (served while polling ran)
    assert_gone(bot, script.addresses[0])


def test_off_by_default(flavor: Flavor, clock: Clock) -> None:
    script = Script(clock, (0, empty))
    bot = make(flavor, script)
    poll(bot)
    flavor.close(bot)
    assert script.addresses == [None, None]
    assert script.seen == [[], []]


def test_a_port_in_use_raises_before_polling(flavor: Flavor, clock: Clock) -> None:
    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen()
        port = taken.getsockname()[1]
        script = Script(clock)
        bot = make(flavor, script)
        with pytest.raises(OSError, match=f"health endpoint cannot listen on 127.0.0.1:{port}"):
            poll(bot, health_port=port)
        flavor.close(bot)
    assert script.requests == 0  # no getUpdates was sent
    assert bot._health_address is None  # noqa: SLF001
    assert not bot.health().running


@pytest.mark.parametrize(
    ("options", "error", "message"),
    [
        ({"health_port": -1}, ValueError, "health_port must be None or an int from 0 to 65535"),
        ({"health_port": 65536}, ValueError, "health_port must be None or an int"),
        ({"health_port": True}, ValueError, "health_port must be None or an int"),
        ({"health_port": "8080"}, ValueError, "health_port must be None or an int"),
        ({"health_port": 0, "health_host": ""}, ValueError, "pass '0.0.0.0'"),
        ({"health_port": 0, "health_host": 1}, TypeError, "health_host must be a str"),
        ({"health_port": 0, "health_window": 0}, ValueError, "health_window must be a number of seconds > 0"),
        ({"health_port": 0, "health_window": float("inf")}, ValueError, "health_window must be a number"),
        ({"health_port": 0, "health_window": "60"}, ValueError, "health_window must be a number"),
    ],
)
def test_options_are_checked_before_anything(
    flavor: Flavor, clock: Clock, options: dict[str, Any], error: type[Exception], message: str
) -> None:
    script = Script(clock)
    bot = make(flavor, script)
    with pytest.raises(error, match=message):
        poll(bot, **options)
    flavor.close(bot)
    assert script.requests == 0


def test_a_silent_client_is_dropped(flavor: Flavor, clock: Clock, monkeypatch: pytest.MonkeyPatch) -> None:
    """A client that sends nothing is closed after ``REQUEST_TIMEOUT`` without an answer; the next one is served."""
    monkeypatch.setattr(tgforge._health_server, "REQUEST_TIMEOUT", 0.1)
    script = Script(clock, (0, empty), probes=(b"", b"GET /hea", GET))
    run(flavor, script)
    silent, partial, served = script.seen[1]
    assert silent == b""
    assert partial == b""
    assert parse(served)[0] == 200  # noqa: PLR2004


def test_the_answer_without_a_socket() -> None:
    """``answer`` alone: the status is read only for ``GET /health``."""
    calls: list[int] = []

    def status() -> tgforge.health.HealthStatus:
        calls.append(1)
        return tgforge.health.HealthStatus(running=False, last_poll_at=None, age=12.345, healthy=False)

    assert tgforge._core.health.answer(b"GET /x HTTP/1.1\r\n\r\n", status).startswith(b"HTTP/1.1 404 Not Found\r\n")
    assert not calls
    raw = tgforge._core.health.answer(GET, status)
    assert raw.startswith(b"HTTP/1.1 503 Service Unavailable\r\n")
    assert raw.endswith(b"\r\n\r\nstale 12.3\n")  # not running: stale whatever the age
    assert calls == [1]
