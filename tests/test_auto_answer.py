"""Auto-answered callback queries (DEC-087, DEC-103): ``auto_answer_callbacks=`` on both bots, over recorded callback
queries and a fake Bot API that keeps every request."""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor, record_errors

from tgforge.bot import AsyncBot, Bot
from tgforge.testing import AsyncMockBot, MockBot

UPDATES = Path(__file__).parent / "fixtures" / "updates"
QUERY = "1652148720394872133"  # callback_query.json
INLINE_QUERY = "1652148720394880417"  # callback_query_inline.json
WAIT = 5.0  # seconds before a barrier gives up: a failure instead of a hang, never reached when passing

Action = Callable[[Any, Any], Any]  # (bot, callback_query) -> a result, or a coroutine on AsyncBot


def _body(name: str) -> dict[str, Any]:
    return json.loads((UPDATES / name).read_bytes())


class FakeApi:
    """Answers ``answerCallbackQuery`` with ``true`` (or ``answer``), ``getUpdates`` from ``batches`` (then stops the
    bot), and keeps ``(method, body)`` of every request but ``getUpdates``."""

    def __init__(self, answer: httpx.Response | None = None, batches: list[list[dict[str, Any]]] | None = None) -> None:
        self.answer = answer
        self.batches = batches or []
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.lock = threading.Lock()
        self.bot: Bot | AsyncBot | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        body = json.loads(request.content) if request.content else {}
        if method == "getUpdates":
            if body.get("limit") == 1 or not self.batches:
                if body.get("limit") != 1:
                    assert self.bot is not None
                    self.bot.stop_polling()
                return httpx.Response(200, json={"ok": True, "result": []})
            return httpx.Response(200, json={"ok": True, "result": self.batches.pop(0)})
        with self.lock:
            self.calls.append((method, body))
        if method == "answerCallbackQuery" and self.answer is not None:
            return self.answer
        return httpx.Response(200, json={"ok": True, "result": True})


@pytest.fixture
def api() -> FakeApi:
    return FakeApi()


def make(flavor: Flavor, api: FakeApi, **options: Any) -> Bot | AsyncBot:
    bot = flavor.make(transport=httpx.MockTransport(api), connect_retries=0, flood_retries=0, **options)
    api.bot = bot
    return bot


def on_callback(bot: Bot | AsyncBot, flavor: Flavor, action: Action = lambda bot, query: None, **filters: Any) -> None:
    """Register a callback query handler of the bot's kind that runs ``action(bot, callback_query)``."""
    if flavor.is_async:

        async def async_handler(callback_query: Any) -> None:
            result = action(bot, callback_query)
            if inspect.isawaitable(result):
                await result

        bot.on_callback_query(**filters)(async_handler)
    else:

        def handler(callback_query: Any) -> None:
            action(bot, callback_query)

        bot.on_callback_query(**filters)(handler)


def process(flavor: Flavor, bot: Bot | AsyncBot, *names: str) -> None:
    """``process_update`` of the recorded updates, in order; the bot is closed afterwards."""
    if isinstance(bot, AsyncBot):

        async def main() -> None:
            async with bot:
                for name in names:
                    await bot.process_update(_body(name))

        asyncio.run(main())
        return
    with bot:
        for name in names:
            bot.process_update(_body(name))


Mock = Callable[[], "MockBot | AsyncMockBot"]


@pytest.fixture(params=[MockBot, AsyncMockBot], ids=["MockBot", "AsyncMockBot"])
def mock(request: pytest.FixtureRequest) -> Mock:
    """A factory of the ``MockBot`` / ``AsyncMockBot`` of the test, auto-answer on (its default)."""
    return request.param


def empty_answer(query_id: str) -> tuple[str, dict[str, Any]]:
    return ("answerCallbackQuery", {"callback_query_id": query_id})


# --- the option ----------------------------------------------------------------------------------------------------


def test_auto_answer_callbacks_is_keyword_only_and_on_by_default(flavor: Flavor) -> None:
    parameter = inspect.signature(flavor.bot_class).parameters["auto_answer_callbacks"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default is True


@pytest.mark.parametrize("value", [1, "yes", None])
def test_auto_answer_callbacks_must_be_a_bool(flavor: Flavor, value: Any) -> None:
    with pytest.raises(TypeError, match="auto_answer_callbacks= must be a bool"):
        flavor.make(auto_answer_callbacks=value)


# --- when an answer is sent ----------------------------------------------------------------------------------------


SAMPLES = [("callback_query.json", QUERY), ("callback_query_inline.json", INLINE_QUERY)]


@pytest.mark.parametrize("name, query_id", SAMPLES)
def test_a_handler_that_does_not_answer_gets_one_empty_answer(
    flavor: Flavor, api: FakeApi, name: str, query_id: str
) -> None:
    bot = make(flavor, api)
    on_callback(bot, flavor)
    process(flavor, bot, name)
    assert api.calls == [empty_answer(query_id)]


ANSWERS: dict[str, Action] = {
    "answer_callback": lambda bot, query: bot.answer_callback(query, text="Added to cart"),
    "answer_callback_query": lambda bot, query: bot.answer_callback_query(query.id, text="Added to cart"),
    "call": lambda bot, query: bot.call("answerCallbackQuery", callback_query_id=query.id, text="Added to cart"),
}


@pytest.mark.parametrize("way", ANSWERS)
def test_a_handler_that_answers_gets_no_second_answer(flavor: Flavor, api: FakeApi, way: str) -> None:
    bot = make(flavor, api)
    on_callback(bot, flavor, ANSWERS[way])
    process(flavor, bot, "callback_query.json")
    assert api.calls == [("answerCallbackQuery", {"callback_query_id": QUERY, "text": "Added to cart"})]


def test_an_answer_to_another_query_does_not_count(flavor: Flavor, api: FakeApi) -> None:
    bot = make(flavor, api)
    on_callback(bot, flavor, lambda bot, query: bot.answer_callback_query("777", text="elsewhere"))
    process(flavor, bot, "callback_query.json")
    other = ("answerCallbackQuery", {"callback_query_id": "777", "text": "elsewhere"})
    assert api.calls == [other, empty_answer(QUERY)]


def test_a_failed_answer_of_the_handler_does_not_count(flavor: Flavor) -> None:
    """Only an answer Telegram accepted marks the query answered: the handler's failed one is followed by ours."""
    api = FakeApi(httpx.Response(400, json={"ok": False, "error_code": 400, "description": "Bad Request: oops"}))
    bot = make(flavor, api)
    on_callback(bot, flavor, ANSWERS["answer_callback"])
    errors = record_errors(bot)
    process(flavor, bot, "callback_query.json")
    assert [method for method, _ in api.calls] == ["answerCallbackQuery", "answerCallbackQuery"]
    assert api.calls[1] == empty_answer(QUERY)
    assert len(errors) == 1  # the handler's error; the auto-answer's own failure is only logged


def test_an_answer_with_an_undecodable_result_counts(flavor: Flavor) -> None:
    """Telegram accepted the answer, only its result is unreadable: the query counts as answered (DEC-165)."""
    api = FakeApi(httpx.Response(200, json={"ok": True, "result": "yes"}))
    bot = make(flavor, api)
    on_callback(bot, flavor, ANSWERS["answer_callback"])
    errors = record_errors(bot)
    process(flavor, bot, "callback_query.json")
    assert api.calls == [("answerCallbackQuery", {"callback_query_id": QUERY, "text": "Added to cart"})]
    assert [type(error).__name__ for error, _ in errors] == ["UndecodableResult"]


def test_a_raising_handler_is_answered_after_the_error_handler(flavor: Flavor, api: FakeApi) -> None:
    def fail(bot: Any, query: Any) -> None:
        raise ValueError("no such order")

    bot = make(flavor, api)
    on_callback(bot, flavor, fail)
    seen: list[int] = []
    if flavor.is_async:

        async def async_on_error(error: Exception, update: Any) -> None:
            seen.append(len(api.calls))

        bot.on_error(async_on_error)
    else:

        def on_error(error: Exception, update: Any) -> None:
            seen.append(len(api.calls))

        bot.on_error(on_error)
    process(flavor, bot, "callback_query.json")
    assert seen == [0]  # the error handler ran first and could answer itself
    assert api.calls == [empty_answer(QUERY)]


def test_an_error_handler_that_answers_gets_no_second_answer(flavor: Flavor, api: FakeApi) -> None:
    def fail(bot: Any, query: Any) -> None:
        raise ValueError("no such order")

    bot = make(flavor, api)
    on_callback(bot, flavor, fail)
    if flavor.is_async:

        async def async_on_error(error: Exception, update: Any) -> None:
            await bot.answer_callback(update.callback_query, text="Sorry", show_alert=True)  # type: ignore[misc]

        bot.on_error(async_on_error)
    else:

        def on_error(error: Exception, update: Any) -> None:
            bot.answer_callback(update.callback_query, text="Sorry", show_alert=True)

        bot.on_error(on_error)
    process(flavor, bot, "callback_query.json")
    assert api.calls == [("answerCallbackQuery", {"callback_query_id": QUERY, "text": "Sorry", "show_alert": True})]


# --- when nothing is sent ------------------------------------------------------------------------------------------


def test_no_matching_handler_sends_nothing(flavor: Flavor, api: FakeApi) -> None:
    bot = make(flavor, api)
    on_callback(bot, flavor, data="no-such-button")
    process(flavor, bot, "callback_query.json")
    assert api.calls == []


def test_no_callback_query_handler_at_all_sends_nothing(flavor: Flavor, api: FakeApi) -> None:
    bot = make(flavor, api)
    process(flavor, bot, "callback_query.json")
    assert api.calls == []


def test_a_middleware_that_skips_the_update_sends_nothing(flavor: Flavor, api: FakeApi) -> None:
    bot = make(flavor, api)
    on_callback(bot, flavor)
    if flavor.is_async:

        async def async_skip(update: Any, call_next: Any) -> None:
            return None

        bot.middleware(async_skip)
    else:

        def skip(update: Any, call_next: Any) -> None:
            return None

        bot.middleware(skip)
    process(flavor, bot, "callback_query.json")
    assert api.calls == []


def test_switched_off_sends_nothing(flavor: Flavor, api: FakeApi) -> None:
    bot = make(flavor, api, auto_answer_callbacks=False)
    on_callback(bot, flavor)
    process(flavor, bot, "callback_query.json")
    assert api.calls == []


def test_other_kinds_are_never_answered(flavor: Flavor, api: FakeApi) -> None:
    bot = make(flavor, api)
    if flavor.is_async:

        async def async_message(message: Any) -> None:
            return None

        bot.on_message()(async_message)
    else:

        def on_message(message: Any) -> None:
            return None

        bot.on_message()(on_message)
    process(flavor, bot, "message_private.json")
    assert api.calls == []


# --- a failing auto-answer -----------------------------------------------------------------------------------------


@pytest.fixture
def logs(caplog: pytest.LogCaptureFixture) -> Iterator[pytest.LogCaptureFixture]:
    caplog.set_level(logging.DEBUG, logger="tgforge")
    yield caplog


def test_a_failing_auto_answer_is_a_warning_and_dispatch_continues(
    flavor: Flavor, logs: pytest.LogCaptureFixture
) -> None:
    api = FakeApi(
        httpx.Response(
            400,
            json={
                "ok": False,
                "error_code": 400,
                "description": "Bad Request: query is too old and response timeout expired or query ID is invalid",
            },
        )
    )
    bot = make(flavor, api)
    pressed: list[str] = []
    on_callback(bot, flavor, lambda bot, query: pressed.append(query.id))
    errors = record_errors(bot)
    process(flavor, bot, "callback_query.json", "callback_query_inline.json")
    assert pressed == [QUERY, INLINE_QUERY]
    assert api.calls == [empty_answer(QUERY), empty_answer(INLINE_QUERY)]
    assert errors == []  # never sent to on_error
    warnings = [record for record in logs.records if record.levelno == logging.WARNING]
    assert [record.name for record in warnings] == ["tgforge.dispatcher"] * 2
    assert f"auto-answer of callback query {QUERY} of update 918273642 failed with" in warnings[0].getMessage()
    assert all(TOKEN not in record.getMessage() for record in logs.records)


def test_a_transport_failure_of_the_auto_answer_is_contained(flavor: Flavor, logs: pytest.LogCaptureFixture) -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    bot = flavor.make(transport=httpx.MockTransport(refuse), connect_retries=0)
    on_callback(bot, flavor)
    errors = record_errors(bot)
    process(flavor, bot, "callback_query.json")
    assert errors == []
    [warning] = [record for record in logs.records if record.levelno == logging.WARNING]
    assert "failed with TimedOut" in warning.getMessage()
    assert TOKEN not in warning.getMessage()


# --- polling: concurrent queries -----------------------------------------------------------------------------------


def test_two_concurrent_queries_with_two_workers(flavor: Flavor) -> None:
    """Both handlers run at once; the one that answers itself gets no second answer, the other one exactly one."""
    api = FakeApi(batches=[[_body("callback_query.json"), _body("callback_query_inline.json")]])
    bot = make(flavor, api)
    barrier = threading.Barrier(2, timeout=WAIT)
    async_barrier: list[asyncio.Barrier] = []

    if flavor.is_async:

        async def async_handler(callback_query: Any) -> None:
            if not async_barrier:
                async_barrier.append(asyncio.Barrier(2))
            async with asyncio.timeout(WAIT):
                await async_barrier[0].wait()
            if callback_query.id == QUERY:
                await bot.answer_callback(callback_query, text="Mine")  # type: ignore[misc]

        bot.on_callback_query()(async_handler)
    else:

        def handler(callback_query: Any) -> None:
            barrier.wait()
            if callback_query.id == QUERY:
                bot.answer_callback(callback_query, text="Mine")

        bot.on_callback_query()(handler)
    try:
        if isinstance(bot, AsyncBot):
            asyncio.run(bot.run_polling(workers=2))
        else:
            bot.run_polling(workers=2)
    finally:
        flavor.close(bot)
    assert sorted(api.calls, key=lambda call: (call[1]["callback_query_id"], len(call[1]))) == [
        ("answerCallbackQuery", {"callback_query_id": QUERY, "text": "Mine"}),
        empty_answer(INLINE_QUERY),
    ]
    assert bot._pending_answers == {}  # cleared per update


# --- answered once: tracked from the start of the dispatch (DEC-166) ----------------------------------------------


def _answers(bot: MockBot | AsyncMockBot) -> list[dict[str, Any]]:
    return [call.params for call in bot.calls if call.method == "answer_callback_query"]


def _press(bot: MockBot | AsyncMockBot, data: str = "go") -> None:
    if isinstance(bot, AsyncMockBot):

        async def main() -> None:
            async with bot:
                await bot.feed_callback_query(data)

        asyncio.run(main())
        return
    with bot:
        bot.feed_callback_query(data)


def test_mock_a_middleware_answering_before_call_next_gets_one_answer(mock: Mock) -> None:
    bot = mock()
    handled: list[str] = []
    if isinstance(bot, AsyncMockBot):

        async def async_answering(update: Any, call_next: Any) -> None:
            await bot.answer_callback(update.callback_query, text="Busy")
            await call_next()

        async def async_handler(callback_query: Any) -> None:
            handled.append(callback_query.data)

        bot.middleware(async_answering)
        bot.on_callback_query(data="go")(async_handler)
    else:

        def answering(update: Any, call_next: Any) -> None:
            bot.answer_callback(update.callback_query, text="Busy")
            call_next()

        def handler(callback_query: Any) -> None:
            handled.append(callback_query.data)

        bot.middleware(answering)
        bot.on_callback_query(data="go")(handler)
    _press(bot)
    assert handled == ["go"]
    assert [params.get("text") for params in _answers(bot)] == ["Busy"]


def test_mock_a_filter_that_answers_gets_one_answer(mock: Mock) -> None:
    bot = mock()
    if isinstance(bot, AsyncMockBot):

        async def async_answering_filter(callback_query: Any) -> bool:
            await bot.answer_callback(callback_query, text="Checked")
            return True

        async def async_handler(callback_query: Any) -> None:
            return None

        bot.on_callback_query(func=async_answering_filter)(async_handler)
    else:

        def answering_filter(callback_query: Any) -> bool:
            bot.answer_callback(callback_query, text="Checked")
            return True

        def handler(callback_query: Any) -> None:
            return None

        bot.on_callback_query(func=answering_filter)(handler)
    _press(bot)
    assert [params.get("text") for params in _answers(bot)] == ["Checked"]


def test_mock_a_handler_that_answers_gets_one_answer(mock: Mock) -> None:
    bot = mock()
    if isinstance(bot, AsyncMockBot):

        async def async_handler(callback_query: Any) -> None:
            await bot.answer_callback(callback_query, text="Done")

        bot.on_callback_query()(async_handler)
    else:

        def handler(callback_query: Any) -> None:
            bot.answer_callback(callback_query, text="Done")

        bot.on_callback_query()(handler)
    _press(bot)
    assert [params.get("text") for params in _answers(bot)] == ["Done"]


def test_mock_nobody_answering_gets_the_auto_answer(mock: Mock) -> None:
    bot = mock()
    if isinstance(bot, AsyncMockBot):

        async def async_handler(callback_query: Any) -> None:
            return None

        bot.on_callback_query()(async_handler)
    else:

        def handler(callback_query: Any) -> None:
            return None

        bot.on_callback_query()(handler)
    _press(bot)
    answers = _answers(bot)
    assert len(answers) == 1
    assert set(answers[0]) == {"callback_query_id"}  # the empty auto-answer
    assert bot._pending_answers == {}


def test_mock_an_update_no_handler_matches_gets_none_and_is_not_left_tracked(mock: Mock) -> None:
    bot = mock()
    if isinstance(bot, AsyncMockBot):

        async def async_handler(callback_query: Any) -> None:
            return None

        bot.on_callback_query(data="other")(async_handler)
    else:

        def handler(callback_query: Any) -> None:
            return None

        bot.on_callback_query(data="other")(handler)
    _press(bot)
    assert _answers(bot) == []
    assert bot._pending_answers == {}
