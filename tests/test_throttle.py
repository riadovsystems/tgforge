"""``throttle=`` and ``@bot.on_throttled`` (DEC-093) on both bots and a router, with an injected clock.

Handlers are written once as plain functions and wrapped into the kind each bot takes; updates are recorded samples.
No request is sent except the scripted ones of the start-warning and callback-query tests.
"""

from __future__ import annotations

import asyncio
import inspect
import logging
from collections.abc import Callable, Iterator
from typing import Any

import httpx
import msgspec
import pytest
from conftest import Flavor, record_errors
from test_ctx_state import KEY, TARAS, dispatch, of_kind, sample
from test_polling import Script, poll
from test_run_webhook import FakeApi

import tgforge.filters
from tgforge._generated.handlers import KIND_FILTERS, USER_PATHS, AsyncHandlers, Handlers, RouterHandlers
from tgforge._generated.types import Update
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.filters import Throttle
from tgforge.router import Router


class Clock:
    """The clock of ``throttle=``, moved by hand."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    made = Clock()
    monkeypatch.setattr(tgforge.filters, "_throttle_clock", made)
    return made


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)
    yield made
    flavor.close(made)


def recorder(seen: list[Any], name: str) -> Callable[[Any], None]:
    def handler(payload: Any) -> None:
        seen.append(name)

    return handler


def text(value: str, user_id: int = TARAS) -> Update:
    """The private message sample with ``value`` as its text, from ``user_id`` (in the same chat)."""
    update = sample("message_private.json", value)
    assert update.message is not None and update.message.from_user is not None
    author = msgspec.structs.replace(update.message.from_user, id=user_id)
    return msgspec.structs.replace(update, message=msgspec.structs.replace(update.message, from_user=author))


def throttled_on(target: Bot | AsyncBot | Router, bot: Bot | AsyncBot, seen: list[Any], seconds: float = 5) -> None:
    """``/report`` throttled to one per ``seconds``, then a fallback handler for every message."""
    target.on_message(text="/report", throttle=seconds)(of_kind(bot, recorder(seen, "report")))
    target.on_message()(of_kind(bot, recorder(seen, "fallback")))


def notices_on(bot: Bot | AsyncBot, seen: list[Any]) -> None:
    bot.on_throttled(of_kind(bot, lambda message: seen.append(("throttled", message.text))))


# --- decorators ---------------------------------------------------------------------------------------------------


def test_throttle_is_offered_where_the_payload_has_an_author() -> None:
    for kind, names in KIND_FILTERS.items():
        assert ("throttle" in names) == (kind in USER_PATHS), kind
        if "throttle" in names:
            assert names[-2:] == ("func", "throttle"), kind
    for mixin in (Handlers, AsyncHandlers, RouterHandlers):
        parameter = inspect.signature(mixin.on_message).parameters["throttle"]
        assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
        assert parameter.annotation == "float | None"
        assert "throttle" not in inspect.signature(mixin.on_poll).parameters


@pytest.mark.parametrize(
    ("value", "error", "match"),
    [
        (0, ValueError, r"throttle= takes a positive number of seconds, not 0"),
        (-1.5, ValueError, r"positive number of seconds, not -1.5"),
        (float("nan"), ValueError, r"positive number"),
        (float("inf"), ValueError, r"positive number"),
        (True, TypeError, r"throttle= takes a number of seconds, not bool"),
        ("5", TypeError, r"not str"),
    ],
)
def test_an_invalid_value_is_rejected_at_decoration(flavor: Flavor, value: Any, error: type, match: str) -> None:
    bot = flavor.make()
    try:
        with pytest.raises(error, match=match):
            bot.on_message(throttle=value)
        with pytest.raises(error, match=match):
            Router().on_message(throttle=value)
    finally:
        flavor.close(bot)
    with pytest.raises(TypeError, match=r"on_poll takes no filter throttle="):
        Router()._register("poll", throttle=1)


def test_on_throttled_registration(flavor: Flavor) -> None:
    bot = flavor.make()
    try:
        with pytest.raises(TypeError, match="on_throttled decorates a function, not int"):
            bot.on_throttled(1)  # type: ignore[type-var]
        wrong = (lambda message: None) if flavor.is_async else _async_notice
        with pytest.raises(TypeError, match="throttled handler"):
            bot.on_throttled(wrong)
        with pytest.raises(TypeError, match="must take one positional argument, the payload, or two"):
            bot.on_throttled(of_kind(bot, lambda: None))
        notice = of_kind(bot, lambda message, ctx: None)
        assert bot.on_throttled(notice) is notice
        with pytest.raises(ValueError, match="already registered"):
            bot.on_throttled(of_kind(bot, lambda message: None))
    finally:
        flavor.close(bot)
    assert not hasattr(Router, "on_throttled")


async def _async_notice(message: Any) -> None:
    pass


# --- dispatch -----------------------------------------------------------------------------------------------------


def test_a_second_update_inside_the_window_is_skipped(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    throttled_on(bot, bot, seen)
    notices_on(bot, seen)
    assert dispatch(bot, text("/report"))
    clock.now += 1
    assert not dispatch(bot, text("/report"))  # throttled: not passed to the fallback either
    clock.now += 1
    assert not dispatch(bot, text("/report"))  # later in the window: dropped silently
    assert dispatch(bot, text("hello"))  # another text never reaches throttle=
    clock.now += 3  # 5 s after the run: a new window
    assert dispatch(bot, text("/report"))
    clock.now += 4.9
    assert not dispatch(bot, text("/report"))
    assert not dispatch(bot, text("/report"))
    assert seen == [
        "report",
        ("throttled", "/report"),
        "fallback",
        "report",
        ("throttled", "/report"),
    ]


def test_through_a_router(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    router = Router()
    throttled_on(router, bot, seen, seconds=2)
    bot.include(router)
    notices_on(bot, seen)
    for step in (0, 1, 0.5, 0.5, 1):
        clock.now += step
        dispatch(bot, text("/report"))
    assert seen == ["report", ("throttled", "/report"), "report", ("throttled", "/report")]


def test_two_users_are_independent(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    bot.on_message(throttle=10)(of_kind(bot, lambda message: seen.append(message.from_user.id)))
    for user in (1, 2, 1, 2, 3):
        dispatch(bot, text("hi", user))
    assert seen == [1, 2, 3]


def test_each_handler_has_its_own_window(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    bot.on_message(text="a", throttle=10)(of_kind(bot, recorder(seen, "a")))
    bot.on_message(text="b", throttle=10)(of_kind(bot, recorder(seen, "b")))
    for value in ("a", "b", "a", "b"):
        dispatch(bot, text(value))
    assert seen == ["a", "b"]


def test_only_updates_passing_the_other_filters_count(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    bot.on_message(throttle=10, func=lambda message: message.text == "go")(of_kind(bot, recorder(seen, "go")))
    dispatch(bot, text("wait"))  # func= failed: no window opened
    assert dispatch(bot, text("go"))
    assert seen == ["go"]


def test_without_on_throttled_updates_are_dropped_silently(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    throttled_on(bot, bot, seen)
    for _ in range(3):
        dispatch(bot, text("/report"))
    assert seen == ["report"]


def test_on_throttled_gets_ctx_when_declared(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    throttled_on(bot, bot, seen)

    def notice(message: Any, ctx: Context[Any]) -> None:
        seen.append((ctx.user.id if ctx.user else None, ctx.update.update_id))

    bot.on_throttled(of_kind(bot, notice))
    dispatch(bot, text("/report"))
    dispatch(bot, text("/report"))
    assert seen == ["report", (TARAS, text("/report").update_id)]


def test_an_error_of_on_throttled_goes_to_the_error_handler(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    throttled_on(bot, bot, seen)
    reported = record_errors(bot)

    def notice(message: Any) -> None:
        raise LookupError("no reply")

    bot.on_throttled(of_kind(bot, notice))
    dispatch(bot, text("/report"))
    assert not dispatch(bot, text("/report"))
    assert [type(error) for error, _ in reported] == [LookupError]


def test_an_update_without_an_author_is_not_throttled(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    bot.on_channel_post(throttle=10)(of_kind(bot, recorder(seen, "post")))
    for _ in range(3):
        assert dispatch(bot, sample("channel_post.json"))
    assert seen == ["post"] * 3


def test_an_album_is_one_hit(bot: Bot | AsyncBot, clock: Clock) -> None:
    seen: list[Any] = []
    bot.on_message(throttle=10)(of_kind(bot, lambda message, ctx: seen.append(len(ctx.album))))
    first = text("one")
    assert first.message is not None
    parts = [first.message, msgspec.structs.replace(first.message, message_id=first.message.message_id + 1)]

    def deliver() -> bool:
        if isinstance(bot, AsyncBot):
            return asyncio.run(bot._dispatch(first, parts))
        return bot._dispatch(first, parts)

    assert deliver()
    assert not deliver()
    assert seen == [2]


def test_a_throttled_callback_query_is_answered(flavor: Flavor, clock: Clock) -> None:
    methods: list[str] = []

    def api(request: httpx.Request) -> httpx.Response:
        methods.append(request.url.path.rsplit("/", 1)[-1])
        return httpx.Response(200, json={"ok": True, "result": True})

    bot = flavor.make(transport=httpx.MockTransport(api))
    try:
        seen: list[Any] = []
        bot.on_callback_query(throttle=3)(of_kind(bot, recorder(seen, "query")))
        for _ in range(3):
            dispatch(bot, sample("callback_query.json"))
    finally:
        flavor.close(bot)
    assert seen == ["query"]
    assert methods == ["answerCallbackQuery"] * 3  # the spinner stops for throttled queries too (DEC-087)


# --- the windows --------------------------------------------------------------------------------------------------


def test_stale_windows_are_dropped(clock: Clock) -> None:
    throttle = Throttle(5)
    for user in range(100):
        assert throttle.hit(f"1:{user}:{user}") == "run"
    assert len(throttle) == 100
    clock.now += 4
    assert throttle.hit("1:0:0") == "notify"
    assert throttle.hit("1:0:0") == "skip"
    assert len(throttle) == 100
    clock.now += 1
    assert throttle.hit(KEY) == "run"
    assert len(throttle) == 1  # every window that ended is gone


def test_windows_are_thread_safe(clock: Clock) -> None:
    import concurrent.futures

    throttle = Throttle(5)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        verdicts = list(pool.map(lambda _: throttle.hit(KEY), range(200)))
    assert sorted(set(verdicts)) == ["notify", "run", "skip"]
    assert verdicts.count("run") == 1
    assert verdicts.count("notify") == 1


# --- the start warning --------------------------------------------------------------------------------------------


WARNING = "no @bot.on_throttled handler: throttled updates are dropped silently"


def warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING and WARNING in r.getMessage()]


@pytest.mark.parametrize("with_notice", [False, True])
def test_run_polling_warns_once_without_on_throttled(
    flavor: Flavor, caplog: pytest.LogCaptureFixture, with_notice: bool
) -> None:
    def setup(bot: Bot | AsyncBot) -> None:
        bot.on_message(throttle=1)(of_kind(bot, lambda message: None))
        bot.on_message(text="x", throttle=1)(of_kind(bot, lambda message: None))
        if with_notice:
            bot.on_throttled(of_kind(bot, lambda message: None))

    poll(flavor, Script(), setup)
    found = warnings(caplog)
    assert len(found) == (0 if with_notice else 1)
    if found:
        assert "throttle= is used by " in found[0]


def test_run_webhook_warns_once_without_on_throttled(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    bot_ref: list[Any] = []

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        bot.on_message(throttle=1)(of_kind(bot, lambda message: None))
        return bot.run_webhook("https://example.com/hook", port=0)

    api = FakeApi(lambda address, secret: bot_ref[0].stop_webhook(), bot_ref)
    flavor.run(api, serve)
    assert api.failure == []
    assert len(warnings(caplog)) == 1
    assert api.bodies[0]["allowed_updates"] == ["message"]


def test_no_warning_without_throttle(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    poll(flavor, Script(), lambda bot: bot.on_message()(of_kind(bot, lambda message: None)))
    assert warnings(caplog) == []
