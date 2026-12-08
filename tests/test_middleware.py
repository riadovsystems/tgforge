"""Middleware (DEC-043, DEC-059) on both bots: order around a handler, skipping, kind-less and unmatched updates,
timing around ``call_next``, registration checks.

Middleware and handlers are made of the kind each bot takes by :func:`middleware` and :func:`handler`; no test needs the
Bot API.
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import msgspec
import pytest
from conftest import TOKEN, Flavor, record_errors

from tgforge._generated.types import Update, dec_hook
from tgforge.bot import AsyncBot, Bot
from tgforge.router import Router

FIXTURES = Path(__file__).parent / "fixtures"

Calls = list[str]


def _sample(name: str) -> Update:
    return msgspec.json.decode((FIXTURES / "updates" / name).read_bytes(), type=Update, dec_hook=dec_hook)


MESSAGE = _sample("message_private.json")
CALLBACK = _sample("callback_query.json")
KINDLESS = Update(update_id=77)


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)  # dispatch only: no automatic answers (DEC-087)
    yield made
    flavor.close(made)


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    if isinstance(bot, AsyncBot):
        return asyncio.run(bot._dispatch(update))
    return bot._dispatch(update)


def handler(is_async: bool, calls: Calls, label: str) -> Callable[[Any], Any]:
    """A handler of the given kind that records ``label``."""
    if is_async:

        async def async_handler(payload: Any) -> None:
            calls.append(label)

        return async_handler

    def sync_handler(payload: Any) -> None:
        calls.append(label)

    return sync_handler


def middleware(is_async: bool, calls: Calls, label: str, *, call: bool = True) -> Callable[[Update, Any], Any]:
    """A middleware of the given kind that records ``label:before`` / ``label:after`` around ``call_next`` and the
    ``update_id`` it saw; with ``call=False`` it skips the update."""
    if is_async:

        async def async_middleware(update: Update, call_next: Any) -> None:
            calls.append(f"{label}:before:{update.update_id}")
            if call:
                await call_next()
            calls.append(f"{label}:after")

        return async_middleware

    def sync_middleware(update: Update, call_next: Any) -> None:
        calls.append(f"{label}:before:{update.update_id}")
        if call:
            call_next()
        calls.append(f"{label}:after")

    return sync_middleware


# --- order and skipping -------------------------------------------------------------------------------------------


def test_two_middlewares_wrap_the_handler_first_outermost(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.middleware(middleware(flavor.is_async, calls, "outer"))
    bot.on_message()(handler(flavor.is_async, calls, "handler"))
    bot.middleware(middleware(flavor.is_async, calls, "inner"))  # registered after the handler: still runs
    assert dispatch(bot, MESSAGE) is True
    uid = MESSAGE.update_id
    assert calls == [f"outer:before:{uid}", f"inner:before:{uid}", "handler", "inner:after", "outer:after"]


def test_the_decorator_returns_the_middleware(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    function = middleware(flavor.is_async, [], "m")
    assert bot.middleware(function) is function


def test_a_middleware_that_does_not_call_next_skips_the_update(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.middleware(middleware(flavor.is_async, calls, "skip", call=False))
    bot.middleware(middleware(flavor.is_async, calls, "inner"))
    bot.on_message()(handler(flavor.is_async, calls, "handler"))
    assert dispatch(bot, MESSAGE) is False
    assert calls == [f"skip:before:{MESSAGE.update_id}", "skip:after"]


def test_middleware_can_skip_by_the_update(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    """A middleware that lets only callback queries through: a message is skipped, a callback query handled."""
    calls: Calls = []
    if flavor.is_async:

        async def only_callbacks(update: Update, call_next: Any) -> None:
            if update.callback_query is not None:
                await call_next()

    else:

        def only_callbacks(update: Update, call_next: Any) -> None:  # type: ignore[misc]
            if update.callback_query is not None:
                call_next()

    bot.middleware(only_callbacks)
    bot.on_message()(handler(flavor.is_async, calls, "message"))
    bot.on_callback_query()(handler(flavor.is_async, calls, "callback"))
    assert dispatch(bot, MESSAGE) is False
    assert dispatch(bot, CALLBACK) is True
    assert calls == ["callback"]


def test_without_middleware_dispatch_is_unchanged(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message()(handler(flavor.is_async, calls, "handler"))
    assert dispatch(bot, MESSAGE) is True
    assert calls == ["handler"]


# --- every update ---------------------------------------------------------------------------------------------------


def test_middleware_sees_a_kindless_update(
    flavor: Flavor, bot: Bot | AsyncBot, caplog: pytest.LogCaptureFixture
) -> None:
    calls: Calls = []
    bot.middleware(middleware(flavor.is_async, calls, "m"))
    bot.on_message()(handler(flavor.is_async, calls, "handler"))
    with caplog.at_level(logging.DEBUG, logger="tgforge.dispatcher"):
        assert dispatch(bot, KINDLESS) is False
    assert calls == ["m:before:77", "m:after"]
    assert "update 77 has no kind known to this version, skipped" in caplog.text


def test_middleware_sees_an_unmatched_update(
    flavor: Flavor, bot: Bot | AsyncBot, caplog: pytest.LogCaptureFixture
) -> None:
    calls: Calls = []
    bot.middleware(middleware(flavor.is_async, calls, "m"))
    bot.on_message()(handler(flavor.is_async, calls, "handler"))
    with caplog.at_level(logging.DEBUG, logger="tgforge.dispatcher"):
        assert dispatch(bot, CALLBACK) is False
    assert calls == [f"m:before:{CALLBACK.update_id}", "m:after"]
    assert f"update {CALLBACK.update_id} (callback_query) matched no handler, skipped" in caplog.text


def test_middleware_runs_with_no_handlers(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.middleware(middleware(flavor.is_async, calls, "m"))
    assert dispatch(bot, MESSAGE) is False
    assert calls == [f"m:before:{MESSAGE.update_id}", "m:after"]


# --- timing ---------------------------------------------------------------------------------------------------------


def test_middleware_times_around_call_next(
    flavor: Flavor, bot: Bot | AsyncBot, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The clock is read before and after ``call_next``, and the handler runs between the two readings."""
    clock = iter([10.0, 10.25])
    events: Calls = []
    durations: list[float] = []

    def fake_clock() -> float:
        events.append("clock")
        return next(clock)

    monkeypatch.setattr(time, "perf_counter", fake_clock)
    if flavor.is_async:

        async def timing(update: Update, call_next: Any) -> None:
            started = time.perf_counter()
            await call_next()
            durations.append(time.perf_counter() - started)

    else:

        def timing(update: Update, call_next: Any) -> None:  # type: ignore[misc]
            started = time.perf_counter()
            call_next()
            durations.append(time.perf_counter() - started)

    bot.middleware(timing)
    bot.on_message()(handler(flavor.is_async, events, "handler"))
    assert dispatch(bot, MESSAGE) is True
    assert events == ["clock", "handler", "clock"]
    assert durations == [0.25]


# --- errors ---------------------------------------------------------------------------------------------------------


def test_exceptions_propagate_through_middleware(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    """A middleware can catch around ``call_next``; until DEC-044's item, an uncaught error propagates."""
    caught: list[BaseException] = []
    if flavor.is_async:

        async def catching(update: Update, call_next: Any) -> None:
            try:
                await call_next()
            except ValueError as error:
                caught.append(error)

        async def failing(message: Any) -> None:
            raise ValueError("boom")

    else:

        def catching(update: Update, call_next: Any) -> None:  # type: ignore[misc]
            try:
                call_next()
            except ValueError as error:
                caught.append(error)

        def failing(message: Any) -> None:  # type: ignore[misc]
            raise ValueError("boom")

    bot.on_message()(failing)
    bot.middleware(catching)
    dispatch(bot, MESSAGE)
    assert [str(error) for error in caught] == ["boom"]


def test_call_next_twice_raises(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    if flavor.is_async:

        async def twice(update: Update, call_next: Any) -> None:
            await call_next()
            await call_next()

    else:

        def twice(update: Update, call_next: Any) -> None:  # type: ignore[misc]
            call_next()
            call_next()

    errors = record_errors(bot)
    bot.middleware(twice)
    bot.on_message()(handler(flavor.is_async, calls, "handler"))
    dispatch(bot, MESSAGE)
    ((error, _),) = errors
    assert isinstance(error, RuntimeError)
    assert re.search(r"call_next of middleware .*twice was called twice for one update", str(error))
    assert calls == ["handler"]


def test_sync_middleware_returning_a_coroutine_raises() -> None:
    """``Bot`` never awaits: a plain middleware returning a coroutine fails at dispatch, like a handler (DEC-052)."""

    async def later(update: Update, call_next: Any) -> None:
        call_next()

    with Bot(TOKEN) as bot:
        errors = record_errors(bot)
        bot.middleware(lambda update, call_next: later(update, call_next))
        bot._dispatch(MESSAGE)
    ((error, _),) = errors
    assert isinstance(error, TypeError)
    assert re.search(r"middleware .*<lambda> returned an awaitable", str(error))


# --- registration checks --------------------------------------------------------------------------------------------


def test_a_middleware_of_the_wrong_kind_is_rejected(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    wrong = middleware(not flavor.is_async, [], "m")
    if flavor.is_async:
        message = r"middleware .*sync_middleware is a plain def, but AsyncBot takes async def middlewares"
    else:
        message = r"middleware .*async_middleware is an async def, but Bot takes plain def middlewares"
    with pytest.raises(TypeError, match=message):
        bot.middleware(wrong)
    assert bot._middlewares == []


@pytest.mark.parametrize(
    "signature",
    [
        "(update)",
        "(update, call_next, ctx, extra)",
        "(update, call_next, ctx=None)",
        "(*args)",
        "(update, call_next, *, required)",
    ],
)
def test_a_middleware_of_the_wrong_arity_is_rejected(flavor: Flavor, bot: Bot | AsyncBot, signature: str) -> None:
    namespace: dict[str, Any] = {}
    exec(f"{'async ' if flavor.is_async else ''}def m{signature}: pass", namespace)  # noqa: S102 (test-only source)
    with pytest.raises(TypeError, match=r"middleware m must take two positional arguments, update and call_next, or"):
        bot.middleware(namespace["m"])


def test_optional_keywords_are_accepted(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    namespace: dict[str, Any] = {}
    prefix = "async " if flavor.is_async else ""
    exec(f"{prefix}def m(update, call_next, /, *, option=None): pass", namespace)  # noqa: S102 (test-only source)
    bot.middleware(namespace["m"])
    assert [wrapper.callback for wrapper in bot._middlewares] == [namespace["m"]]


def test_a_middleware_must_be_callable(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError, match="middleware decorates a function, not int"):
        bot.middleware(42)  # type: ignore[type-var]


def test_routers_have_no_middleware() -> None:
    """DEC-043: middleware is bot-level; routers carry handlers only in stage 5."""
    assert not hasattr(Router, "middleware")
