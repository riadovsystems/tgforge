"""Long polling (DEC-046, DEC-062) on both bots: ``run_polling`` / ``stop_polling`` over a scripted ``getUpdates``.

``Script`` answers each ``getUpdates`` request with the next scripted step (a batch of updates, an error answer, a
failure) through ``httpx.MockTransport`` and keeps the request bodies; when the steps run out it calls
``bot.stop_polling()`` and answers an empty batch. The last ``getUpdates`` of a graceful shutdown (``limit=1``,
DEC-047) is kept apart, in ``confirmations``. ``poll`` runs with ``workers=1`` unless told otherwise, so these tests of
DEC-062 see one update after another; concurrency is tested in ``test_workers.py``. Backoff pauses are replaced by the
autouse ``retry_sleeps`` fixture (``tests/conftest.py``), so nothing waits and the delays are checked.
"""

from __future__ import annotations

import asyncio
import json
import logging
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor, record_errors

import tgforge._io.aio
import tgforge._io.sync
from tgforge._io.aio import pause as _async_polling_wait
from tgforge._io.sync import pause as _polling_wait
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import (
    BadRequest,
    BadResponse,
    Conflict,
    NetworkError,
    ServerError,
    TimedOut,
    TooManyRequests,
    Unauthorized,
    UndecodableUpdate,
)
from tgforge.router import Router

FIXTURES = Path(__file__).parent / "fixtures"
RESPONSES = FIXTURES / "responses"

MESSAGE: dict[str, Any] = json.loads((FIXTURES / "updates" / "message_private.json").read_bytes())["message"]

Step = Callable[[httpx.Request], httpx.Response]


def message(update_id: int, text: str = "hi") -> dict[str, Any]:
    return {"update_id": update_id, "message": {**MESSAGE, "text": text}}


def batch(*updates: dict[str, Any]) -> Step:
    return lambda request: httpx.Response(200, json={"ok": True, "result": list(updates)})


def error(status: int, description: str, **parameters: Any) -> Step:
    body: dict[str, Any] = {"ok": False, "error_code": status, "description": description}
    if parameters:
        body["parameters"] = parameters
    return lambda request: httpx.Response(status, json=body)


def recorded(name: str, status: int) -> Step:
    return lambda request: httpx.Response(status, content=(RESPONSES / name).read_bytes())


def raising(exception: type[httpx.RequestError]) -> Step:
    def step(request: httpx.Request) -> httpx.Response:
        raise exception("scripted failure", request=request)

    return step


class Script:
    """The fake Bot API: scripted ``getUpdates`` answers in order, then ``stop_polling()`` and an empty batch.

    A request after that stop fails the test, except the confirming ``getUpdates(limit=1)`` of the shutdown, which is
    kept in ``confirmations`` and answered with an empty batch.
    """

    def __init__(self, *steps: Step) -> None:
        self.steps = list(steps)
        self.bodies: list[dict[str, Any]] = []
        self.confirmations: list[dict[str, Any]] = []
        self.bot: Bot | AsyncBot | None = None
        self.stopped = False

    def __call__(self, request: httpx.Request) -> httpx.Response:
        assert request.url.path.endswith("/getUpdates"), request.url.path
        body = json.loads(request.content)
        if body.get("limit") == 1:
            self.confirmations.append(body)
            return httpx.Response(200, json={"ok": True, "result": []})
        self.bodies.append(body)
        if self.steps:
            return self.steps.pop(0)(request)
        assert self.bot is not None
        if self.stopped:
            raise AssertionError("polling did not stop")
        self.stopped = True
        self.bot.stop_polling()
        return httpx.Response(200, json={"ok": True, "result": []})


def poll(flavor: Flavor, script: Script, setup: Callable[[Any], None] = lambda bot: None, **options: Any) -> None:
    """A bot over ``script``: ``setup(bot)`` registers handlers, then ``run_polling(**options)`` until it returns.

    ``workers`` is 1 unless given.
    """
    options.setdefault("workers", 1)
    bot = flavor.make(transport=httpx.MockTransport(script), connect_retries=0)
    script.bot = bot
    try:
        setup(bot)
        if isinstance(bot, AsyncBot):
            asyncio.run(bot.run_polling(**options))
        else:
            bot.run_polling(**options)
    finally:
        flavor.close(bot)


def on_message(flavor: Flavor, calls: list[Any], action: Callable[[Any, Any], None] = lambda bot, m: None) -> Any:
    """A ``setup`` registering an ``on_message`` handler of the bot's kind that records texts and runs ``action``."""

    def setup(bot: Any) -> None:
        if flavor.is_async:

            async def async_handler(message: Any) -> None:
                calls.append(message.text)
                action(bot, message)

            bot.on_message()(async_handler)
        else:

            def handler(message: Any) -> None:
                calls.append(message.text)
                action(bot, message)

            bot.on_message()(handler)

    return setup


@pytest.fixture
def logs(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    caplog.set_level(logging.DEBUG)
    yield caplog
    assert TOKEN not in caplog.text


# --- offsets and the request body ----------------------------------------------------------------------------------


def test_offsets_advance_and_updates_are_dispatched_in_order(flavor: Flavor, retry_sleeps: list[float]) -> None:
    calls: list[str] = []
    script = Script(batch(message(10, "a"), message(11, "b")), batch(), batch(message(14, "c")))
    poll(flavor, script, on_message(flavor, calls))
    assert calls == ["a", "b", "c"]
    assert [body.get("offset") for body in script.bodies] == [None, 12, 12, 15]
    assert all(body["timeout"] == 10 for body in script.bodies)
    assert retry_sleeps == []


def test_timeout_is_sent_as_given(flavor: Flavor) -> None:
    script = Script()
    poll(flavor, script, timeout=0)
    assert script.bodies == [{"timeout": 0, "allowed_updates": []}]


def test_allowed_updates_are_computed_from_handlers_and_routers(flavor: Flavor) -> None:
    def setup(bot: Any) -> None:
        router = Router()

        async def async_noop(payload: Any) -> None:
            pass

        def noop(payload: Any) -> None:
            pass

        function = async_noop if flavor.is_async else noop
        router.on_chat_member()(function)
        bot.on_callback_query()(function)
        bot.on_message()(function)
        bot.on_message(chat_type="group")(function)
        bot.include(router)

    script = Script()
    poll(flavor, script, setup)
    # The order of the Update fields, each kind once.
    assert script.bodies[0]["allowed_updates"] == ["message", "callback_query", "chat_member"]


def test_allowed_updates_without_handlers_is_the_default_set(flavor: Flavor) -> None:
    script = Script()
    poll(flavor, script)
    assert script.bodies[0]["allowed_updates"] == []


def test_explicit_allowed_updates_are_sent(flavor: Flavor) -> None:
    calls: list[str] = []
    script = Script()
    poll(flavor, script, on_message(flavor, calls), allowed_updates=("message", "message_reaction"))
    assert script.bodies[0]["allowed_updates"] == ["message", "message_reaction"]


def test_allowed_updates_from_a_generator(flavor: Flavor) -> None:
    script = Script()
    poll(flavor, script, allowed_updates=(kind for kind in ("message", "chat_member")))
    assert script.bodies[0]["allowed_updates"] == ["message", "chat_member"]


def test_allowed_updates_from_a_set(flavor: Flavor) -> None:
    script = Script()
    poll(flavor, script, allowed_updates={"message", "callback_query"})
    assert set(script.bodies[0]["allowed_updates"]) == {"message", "callback_query"}
    assert len(script.bodies[0]["allowed_updates"]) == 2


@pytest.mark.parametrize("value", ["message", [1], b"message", "generator"])
def test_allowed_updates_must_be_a_list_of_names(flavor: Flavor, value: Any) -> None:
    script = Script()
    if value == "generator":
        value = (kind for kind in ["message", 1])  # made per bot: a generator is read once
    with pytest.raises(TypeError, match="allowed_updates must be a list of update kinds"):
        poll(flavor, script, allowed_updates=value)
    assert script.bodies == []


@pytest.mark.parametrize("value", [-1, 1.5, True, "10", None])
def test_timeout_must_be_a_non_negative_int(flavor: Flavor, value: Any) -> None:
    script = Script()
    with pytest.raises(ValueError, match="timeout must be an int"):
        poll(flavor, script, timeout=value)
    assert script.bodies == []


# --- failures that are retried -------------------------------------------------------------------------------------

RETRIED = {
    "NetworkError": raising(httpx.ReadError),
    "TimedOut": raising(httpx.ReadTimeout),
    "ConnectError": raising(httpx.ConnectError),
    "BadResponse": recorded("bad_gateway.html", 502),
    "ServerError": recorded("error_bad_gateway.json", 502),
    "TooManyRequests without retry_after": error(429, "Too Many Requests"),
}


@pytest.mark.parametrize("failure", RETRIED.values(), ids=RETRIED.keys())
def test_retried_failure_then_recovery(
    flavor: Flavor, failure: Step, retry_sleeps: list[float], logs: pytest.LogCaptureFixture
) -> None:
    calls: list[str] = []
    script = Script(failure, failure, batch(message(5, "a")), failure, batch(message(6, "b")))
    poll(flavor, script, on_message(flavor, calls))
    assert calls == ["a", "b"]
    # 1 s, doubled per failure in a row, back to 1 s after a success.
    assert retry_sleeps == [1.0, 2.0, 1.0]
    assert [body.get("offset") for body in script.bodies] == [None, None, None, 6, 6, 7]
    warnings = [r.getMessage() for r in logs.records if r.name == "tgforge.dispatcher" and r.levelno == logging.WARNING]
    assert len(warnings) == 3
    assert all(w.startswith("getUpdates failed (") for w in warnings)
    assert [w.rsplit(" in ", 1)[1] for w in warnings] == ["1.0 s", "2.0 s", "1.0 s"]


def test_each_retried_failure_is_the_documented_error(flavor: Flavor) -> None:
    """The scripted failures above are the error classes DEC-046 names."""
    expected = {
        "NetworkError": NetworkError,
        "TimedOut": TimedOut,
        "ConnectError": NetworkError,
        "BadResponse": BadResponse,
        "ServerError": ServerError,
        "TooManyRequests without retry_after": TooManyRequests,
    }
    for name, step in RETRIED.items():
        bot = flavor.make(transport=httpx.MockTransport(step), connect_retries=0)
        try:
            with pytest.raises(expected[name]):
                if isinstance(bot, AsyncBot):
                    asyncio.run(bot.get_updates())
                else:
                    bot.get_updates()
        finally:
            flavor.close(bot)


def test_too_many_requests_waits_exactly_retry_after(flavor: Flavor, retry_sleeps: list[float]) -> None:
    calls: list[str] = []
    flood = recorded("error_too_many_requests.json", 429)  # retry_after 17
    script = Script(flood, flood, error(429, "Too Many Requests", retry_after=45), batch(message(1)))
    poll(flavor, script, on_message(flavor, calls))
    assert retry_sleeps == [17.0, 17.0, 45.0]
    assert calls == ["hi"]


def test_backoff_is_capped(flavor: Flavor, retry_sleeps: list[float]) -> None:
    failure = recorded("error_bad_gateway.json", 502)
    script = Script(*[failure] * 8)
    poll(flavor, script)
    assert retry_sleeps == [1.0, 2.0, 4.0, 8.0, 16.0, 30.0, 30.0, 30.0]


def test_connect_retries_come_before_the_polling_backoff(flavor: Flavor, retry_sleeps: list[float]) -> None:
    script = Script(*[raising(httpx.ConnectError)] * 3)
    bot = flavor.make(transport=httpx.MockTransport(script), connect_retries=2, connect_backoff=0.5)
    script.bot = bot
    try:
        if isinstance(bot, AsyncBot):
            asyncio.run(bot.run_polling())
        else:
            bot.run_polling()
    finally:
        flavor.close(bot)
    # One request: three attempts (two connect retries), then the polling pause after the NetworkError.
    assert retry_sleeps == [0.5, 1.0, 1.0]
    assert len(script.bodies) == 4


# --- failures that stop polling ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("step", "expected"),
    [
        (recorded("error_unauthorized.json", 401), Unauthorized),
        (error(409, "Conflict: terminated by other getUpdates request"), Conflict),
        (error(409, "Conflict: can't use getUpdates method while webhook is active"), Conflict),
        (error(400, "Bad Request: wrong allowed_updates"), BadRequest),
    ],
    ids=["401", "409-polling", "409-webhook", "400"],
)
def test_errors_that_time_does_not_heal_stop_polling(
    flavor: Flavor, step: Step, expected: type[Exception], retry_sleeps: list[float]
) -> None:
    calls: list[str] = []
    script = Script(batch(message(1)), step)
    with pytest.raises(expected) as raised:
        poll(flavor, script, on_message(flavor, calls))
    assert isinstance(raised.value, expected)
    assert TOKEN not in str(raised.value)
    assert calls == ["hi"]
    assert len(script.bodies) == 2
    assert retry_sleeps == []


def test_polling_can_start_again_after_it_raised(flavor: Flavor) -> None:
    script = Script(error(409, "Conflict"))
    bot = flavor.make(transport=httpx.MockTransport(script))
    script.bot = bot
    try:
        for expected_error in (True, False):
            run: Any = bot.run_polling
            if expected_error:
                with pytest.raises(Conflict):
                    asyncio.run(run()) if isinstance(bot, AsyncBot) else run()
            else:
                asyncio.run(run()) if isinstance(bot, AsyncBot) else run()
    finally:
        flavor.close(bot)
    assert len(script.bodies) == 2


# --- stop_polling --------------------------------------------------------------------------------------------------


def test_stop_polling_from_a_handler_finishes_the_batch(flavor: Flavor) -> None:
    calls: list[str] = []
    script = Script(batch(message(1, "stop"), message(2, "after")), batch(message(3, "never")))

    def action(bot: Any, message: Any) -> None:
        if message.text == "stop":
            bot.stop_polling()

    poll(flavor, script, on_message(flavor, calls, action))
    assert calls == ["stop", "after"]
    assert len(script.bodies) == 1
    # The graceful shutdown confirms the batch (DEC-047).
    assert script.confirmations == [{"offset": 3, "limit": 1, "timeout": 0, "allowed_updates": ["message"]}]


class StopFromThread(Script):
    """Answers empty batches; each request also calls ``stop_polling()`` from a new thread."""

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.bodies.append(json.loads(request.content))
        assert self.bot is not None
        if len(self.bodies) > 20:
            raise AssertionError("polling did not stop")
        thread = threading.Thread(target=self.bot.stop_polling)
        thread.start()
        thread.join()
        return httpx.Response(200, json={"ok": True, "result": []})


def test_stop_polling_from_another_thread(flavor: Flavor) -> None:
    script = StopFromThread()
    poll(flavor, script)
    assert len(script.bodies) == 1


def test_stop_polling_when_not_polling_does_nothing(flavor: Flavor) -> None:
    script = Script()
    bot = flavor.make(transport=httpx.MockTransport(script))
    script.bot = bot
    try:
        bot.stop_polling()  # before: no effect on the next run
        if isinstance(bot, AsyncBot):
            asyncio.run(bot.run_polling())
        else:
            bot.run_polling()
        bot.stop_polling()  # after
    finally:
        flavor.close(bot)
    assert len(script.bodies) == 1


def test_run_polling_twice_at_a_time_is_an_error(flavor: Flavor) -> None:
    script = Script(batch(message(1)))
    errors: list[list[tuple[Exception, Any]]] = []

    def setup(bot: Any) -> None:
        if flavor.is_async:

            async def async_handler(message: Any) -> None:
                await bot.run_polling()

            bot.on_message()(async_handler)
        else:

            def handler(message: Any) -> None:
                bot.run_polling()

            bot.on_message()(handler)
        errors.append(record_errors(bot))

    poll(flavor, script, setup)
    ((error, _),) = errors[0]
    assert isinstance(error, RuntimeError)
    assert "already running" in str(error)
    assert len(script.bodies) == 2


# --- undecodable updates reach on_error ----------------------------------------------------------------------------


def test_undecodable_updates_reach_on_error(flavor: Flavor) -> None:
    script = Script(recorded("get_updates_unknown_member_status.json", 200))
    errors: list[list[tuple[Exception, Any]]] = []
    poll(flavor, script, lambda bot: errors.append(record_errors(bot)))
    ((error, update),) = errors[0]
    assert isinstance(error, UndecodableUpdate)
    assert update is not None and update is error.update
    # The offset confirms the whole batch, the kind-less update included.
    raw = json.loads((RESPONSES / "get_updates_unknown_member_status.json").read_bytes())["result"]
    assert script.bodies[1]["offset"] == max(entry["update_id"] for entry in raw) + 1


def test_a_batch_that_does_not_move_the_offset_is_backed_off(
    flavor: Flavor, retry_sleeps: list[float], logs: pytest.LogCaptureFixture
) -> None:
    """Only updates without a readable ``update_id``: the offset cannot move, so polling pauses instead of spinning."""
    calls: list[str] = []
    without_id = batch({"update_id": "not a number", "message": MESSAGE})
    errors: list[list[tuple[Exception, Any]]] = []

    def setup(bot: Any) -> None:
        on_message(flavor, calls)(bot)
        errors.append(record_errors(bot))

    script = Script(batch(message(7)), without_id, without_id, batch(message(8)), without_id)
    poll(flavor, script, setup)
    assert calls == ["hi", "hi"]
    assert [body.get("offset") for body in script.bodies] == [None, 8, 8, 8, 9, 9]
    # Failures in a row double the pause; a batch that moves the offset resets it.
    assert retry_sleeps == [1.0, 2.0, 1.0]
    assert len(errors[0]) == 3 and all(isinstance(e, UndecodableUpdate) for e, _ in errors[0])
    assert sum("without a readable update_id; polling again" in r.getMessage() for r in logs.records) == 3


# --- the real pauses -----------------------------------------------------------------------------------------------


def test_backoff_pause_ends_when_stopped() -> None:
    stop = threading.Event()
    stop.set()
    _polling_wait(stop, 3600)  # returns at once

    async def main() -> None:
        event = asyncio.Event()
        event.set()
        await _async_polling_wait(event, 3600)
        await _async_polling_wait(asyncio.Event(), 0)  # times out quietly

    asyncio.run(main())


class TickEvent(threading.Event):
    """The stop event of ``_polling_wait``, faked: records each wait, never blocks, and counts as set (a stop) after
    ``set_after`` waits."""

    def __init__(self, set_after: int | None = None) -> None:
        super().__init__()
        self.waits: list[float] = []
        self.set_after = set_after

    def wait(self, timeout: float | None = None) -> bool:
        assert timeout is not None
        self.waits.append(timeout)
        return self.set_after is not None and len(self.waits) >= self.set_after


def test_backoff_pause_waits_in_ticks() -> None:
    """DEC-169: the pause is split into waits of at most ``_TICK``, so Ctrl+C is seen on Windows between two."""
    event = TickEvent()
    _polling_wait(event, 1.2)
    assert event.waits == pytest.approx([0.5, 0.5, 0.2])
    assert all(wait <= tgforge._io.sync._TICK for wait in event.waits)
    event = TickEvent()
    _polling_wait(event, 30)
    assert len(event.waits) == 60
    event = TickEvent()
    _polling_wait(event, 0)
    assert event.waits == []


def test_a_stop_ends_a_ticked_backoff_pause_early() -> None:
    """DEC-169: a stop set during the second tick of an hour-long pause ends it there, no third wait."""
    event = TickEvent(set_after=2)
    _polling_wait(event, 3600)
    assert event.waits == [0.5, 0.5]


def test_stop_polling_ends_a_backoff_pause(flavor: Flavor, monkeypatch: pytest.MonkeyPatch) -> None:
    """With the real pause functions, a stop before an hour-long ``retry_after`` pause ends it at once."""
    monkeypatch.setattr(tgforge._io.sync, "pause", _polling_wait)
    monkeypatch.setattr(tgforge._io.aio, "pause", _async_polling_wait)
    script = Script()

    def flood_then_stop(request: httpx.Request) -> httpx.Response:
        assert script.bot is not None
        script.bot.stop_polling()
        return error(429, "Too Many Requests: retry after 3600", retry_after=3600)(request)

    script.steps = [flood_then_stop]
    poll(flavor, script)
    assert len(script.bodies) == 1
