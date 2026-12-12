"""The ``state=`` filter (DEC-069, DEC-077) on both bots and a router, over recorded samples. No request is sent."""

from __future__ import annotations

import asyncio
import inspect
from collections.abc import Callable, Iterator
from enum import StrEnum
from typing import Any

import pytest
from conftest import Flavor
from test_ctx_state import (
    KEY,
    TARAS,
    BlockingStorage,
    CountingAsyncStorage,
    CountingStorage,
    FailingAsyncStorage,
    FailingStorage,
    dispatch,
    of_kind,
    sample,
)

import tgforge._core.context
from tgforge._generated.handlers import KIND_FILTERS, USER_PATHS, AsyncHandlers, Handlers, RouterHandlers
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.filters import _BUILDERS
from tgforge.router import Router


@pytest.fixture
def storage() -> CountingStorage:
    return CountingStorage()


@pytest.fixture
def bot(flavor: Flavor, storage: CountingStorage) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(storage=storage, auto_answer_callbacks=False)  # no automatic answers (DEC-087)
    yield made
    flavor.close(made)


def set_state(bot: Bot | AsyncBot, state: str | None) -> None:
    result = bot.state(user_id=TARAS).set(state)
    if asyncio.iscoroutine(result):
        asyncio.run(result)


def get_state(bot: Bot | AsyncBot) -> Any:
    result = bot.state(user_id=TARAS).get()
    return asyncio.run(result) if asyncio.iscoroutine(result) else result


def handlers(target: Bot | AsyncBot | Router, bot: Bot | AsyncBot, seen: list[str], **by_name: dict[str, Any]) -> None:
    """One ``on_message`` handler per name with the given filters, recording its name when it runs."""
    for name, filters in by_name.items():
        target.on_message(**filters)(of_kind(bot, recorder(seen, name)))


def recorder(seen: list[str], name: str) -> Callable[[Any], None]:
    """A one-argument handler appending ``name`` to ``seen``."""

    def handler(payload: Any) -> None:
        seen.append(name)

    return handler


def dialog_on(target: Bot | AsyncBot | Router, bot: Bot | AsyncBot, seen: list[str]) -> None:
    """A dialog of three handlers chosen by state: a greeting, then a name, then an age."""

    def start(message: Any, ctx: Context[Any]) -> None:
        seen.append("start")
        ctx.state = "ask_name"

    def name(message: Any, ctx: Context[Any]) -> None:
        seen.append("name")
        ctx.data["name"] = message.text
        ctx.state = "ask_age"

    def age(message: Any, ctx: Context[Any]) -> None:
        seen.append("age")
        ctx.data["age"] = int(message.text)
        ctx.state = ""

    target.on_message(state="")(of_kind(bot, start))
    target.on_message(state="ask_name")(of_kind(bot, name))
    target.on_message(state="ask_age")(of_kind(bot, age))


# --- decorators ---------------------------------------------------------------------------------------------------


def test_state_is_offered_where_the_payload_has_an_author() -> None:
    for kind, names in KIND_FILTERS.items():
        assert ("state" in names) == (kind in USER_PATHS), kind
    assert "state" not in KIND_FILTERS["poll"]
    assert "state" in KIND_FILTERS["callback_query"]
    assert "state" in KIND_FILTERS["poll_answer"]
    order = list(_BUILDERS)
    assert order.index("prefix") < order.index("state") < order.index("admin_only") < order.index("func")


@pytest.mark.parametrize("mixin", [Handlers, AsyncHandlers, RouterHandlers], ids=lambda cls: cls.__name__)
def test_decorator_parameters(mixin: type) -> None:
    poll = inspect.signature(mixin.on_poll)  # type: ignore[attr-defined]
    assert "state" not in poll.parameters
    message = inspect.signature(mixin.on_message)  # type: ignore[attr-defined]
    parameter = message.parameters["state"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default is None
    assert parameter.annotation == "str | Sequence[str] | None"


def test_on_poll_takes_no_state(flavor: Flavor) -> None:
    bot = flavor.make()
    with pytest.raises(TypeError, match="state"):
        bot.on_poll(state="x")  # type: ignore[call-arg]
    with pytest.raises(TypeError, match=r"on_poll takes no filter state="):
        bot._register("poll", state="x")
    with pytest.raises(TypeError, match=r"on_poll takes no filter state="):
        Router()._register("poll", state="x")
    flavor.close(bot)


@pytest.mark.parametrize("target", ["bot", "router"])
@pytest.mark.parametrize(
    ("value", "error", "message"),
    [
        ([], ValueError, r"state= is an empty list"),
        ((), ValueError, r"state= is an empty list"),
        (1, TypeError, r"state= takes a string or a list of strings, not int"),
        (b"step", TypeError, r"not bytes"),
        ({"step"}, TypeError, r"not set"),
        (["step", 2], TypeError, r"not a list with int"),
        (True, TypeError, r"not bool"),
    ],
)
def test_bad_values_are_rejected_at_decoration_time(
    flavor: Flavor, target: str, value: Any, error: type[Exception], message: str
) -> None:
    bot = flavor.make()
    owner = bot if target == "bot" else Router()
    with pytest.raises(error, match=message):
        owner.on_message(state=value)
    flavor.close(bot)


# --- matching -----------------------------------------------------------------------------------------------------


def test_a_dialog_of_three_handlers_chosen_by_state(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[str] = []
    dialog_on(bot, bot, seen)
    dispatch(bot, sample("message_private.json", "/start"))
    assert get_state(bot) == "ask_name"
    dispatch(bot, sample("message_private.json", "/start"))  # in ask_name, any text is a name
    assert get_state(bot) == "ask_age"
    dispatch(bot, sample("message_private.json", "33"))
    assert seen == ["start", "name", "age"]
    # state="" cleared the state and kept the answers (DEC-075)
    assert storage.peek() == {"v": 1, "state": None, "data": {"name": "/start", "age": 33}}


def test_a_dialog_through_a_router(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[str] = []
    router = Router()
    dialog_on(router, bot, seen)
    bot.include(router)
    for text in ("/start", "Taras", "33"):
        dispatch(bot, sample("message_private.json", text))
    assert seen == ["start", "name", "age"]
    assert storage.peek() == {"v": 1, "state": None, "data": {"name": "Taras", "age": 33}}


def test_a_handler_without_state_matches_in_any_state(bot: Bot | AsyncBot) -> None:
    seen: list[str] = []
    handlers(bot, bot, seen, only=dict(state="only"), any=dict())
    for state in (None, "only", "other"):
        set_state(bot, state)
        dispatch(bot, sample("message_private.json"))
    assert seen == ["any", "only", "any"]


def test_no_state_and_any_state(bot: Bot | AsyncBot) -> None:
    seen: list[str] = []
    handlers(bot, bot, seen, none=dict(state=""), set=dict(state="*"))
    for state in (None, "step", "other", ""):
        set_state(bot, state)
        dispatch(bot, sample("message_private.json"))
    assert seen == ["none", "set", "set", "none"]


def test_a_list_is_any_of_its_states(bot: Bot | AsyncBot) -> None:
    seen: list[str] = []
    handlers(bot, bot, seen, either=dict(state=["a", "b"]), unset_or_c=dict(state=("", "c")))
    for state in ("a", "b", "c", None, "d"):
        set_state(bot, state)
        dispatch(bot, sample("message_private.json"))
    assert seen == ["either", "either", "unset_or_c", "unset_or_c"]


class Step(StrEnum):
    ASK_NAME = "ask_name"
    ASK_AGE = "ask_age"


def test_str_enum_values_match_plain_states(bot: Bot | AsyncBot) -> None:
    seen: list[str] = []
    handlers(bot, bot, seen, name=dict(state=Step.ASK_NAME), age=dict(state=[Step.ASK_AGE]))
    set_state(bot, "ask_name")
    dispatch(bot, sample("message_private.json"))
    set_state(bot, Step.ASK_AGE)
    dispatch(bot, sample("message_private.json"))
    assert seen == ["name", "age"]


def test_a_callback_query_matches_the_state_of_its_presser(bot: Bot | AsyncBot) -> None:
    """The callback sample is Taras pressing a button in his private chat: the key of the private message sample."""
    seen: list[str] = []
    bot.on_callback_query(state="confirm")(of_kind(bot, lambda query: seen.append("confirm")))
    bot.on_callback_query()(of_kind(bot, lambda query: seen.append("other")))
    dispatch(bot, sample("callback_query.json"))
    set_state(bot, "confirm")
    dispatch(bot, sample("callback_query.json"))
    assert seen == ["other", "confirm"]


@pytest.mark.parametrize(
    ("name", "kind"),
    [
        ("channel_post.json", "channel_post"),
        ("message_anonymous_admin.json", "message"),
        ("message_automatic_forward.json", "message"),
    ],
)
def test_an_update_without_a_state_key_matches_no_state(
    bot: Bot | AsyncBot, storage: CountingStorage, name: str, kind: str
) -> None:
    seen: list[str] = []
    register = getattr(bot, f"on_{kind}")
    for value in ("", "*", "step", ["", "*"]):
        register(state=value)(of_kind(bot, recorder(seen, repr(value))))
    register()(of_kind(bot, recorder(seen, "fallback")))
    assert dispatch(bot, sample(name))
    assert seen == ["fallback"]
    assert storage.calls == []  # no key: nothing read


# --- the session --------------------------------------------------------------------------------------------------


def test_one_read_per_update_shared_with_ctx_state(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[Any] = []

    def handler(message: Any, ctx: Context[Any]) -> None:
        seen.append(ctx.state)
        ctx.state = "c"

    handlers(bot, bot, seen, a=dict(state="a"), b=dict(state=["b", "x"]))
    bot.on_message(state="*")(of_kind(bot, handler))
    set_state(bot, "z")
    storage.calls.clear()
    dispatch(bot, sample("message_private.json"))
    assert seen == ["z"]
    assert storage.calls == ["get", "set"]  # three state= checks and ctx.state: one read; one write
    assert storage.peek() == {"v": 1, "state": "c", "data": {}}


def test_a_filter_read_without_ctx_builds_no_context_and_writes_nothing(
    bot: Bot | AsyncBot, storage: CountingStorage, monkeypatch: pytest.MonkeyPatch
) -> None:
    built: list[Any] = []
    real = tgforge._core.context.build_context
    monkeypatch.setattr(tgforge._core.context, "build_context", lambda *args: built.append(args) or real(*args))
    seen: list[str] = []
    bot.on_message(state="*")(of_kind(bot, lambda message: seen.append("set")))
    bot.on_message()(of_kind(bot, lambda message: seen.append("unset")))
    dispatch(bot, sample("message_private.json"))
    set_state(bot, "step")
    storage.calls.clear()
    dispatch(bot, sample("message_private.json"))
    assert seen == ["unset", "set"]
    assert storage.calls == ["get"]
    assert built == []


def test_cheap_filters_are_checked_before_the_state_read(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[str] = []
    bot.on_message(commands="help", state="*")(of_kind(bot, lambda message: seen.append("help")))
    bot.on_message(content="photo", state="*")(of_kind(bot, lambda message: seen.append("photo")))
    dispatch(bot, sample("message_private.json", "hello"))
    assert seen == []
    assert storage.calls == []


def test_state_is_checked_before_func(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    called: list[str] = []
    bot.on_message(state="step", func=lambda message: called.append("func") or True)(
        of_kind(bot, lambda message: called.append("handler"))
    )
    dispatch(bot, sample("message_private.json"))
    assert called == []
    set_state(bot, "step")
    dispatch(bot, sample("message_private.json"))
    assert called == ["func", "handler"]


def test_a_middleware_changing_ctx_state_steers_the_filter(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[str] = []

    def reset(update: Any, call_next: Callable[[], Any], ctx: Context[Any]) -> Any:
        ctx.state = "menu"
        return call_next()

    bot.middleware(of_kind(bot, reset))
    handlers(bot, bot, seen, none=dict(state=""), menu=dict(state="menu"))
    dispatch(bot, sample("message_private.json"))
    assert seen == ["menu"]
    assert storage.calls == ["get", "set"]


@pytest.mark.parametrize("make_storage", [CountingAsyncStorage, BlockingStorage])
def test_async_bot_over_an_awaited_storage(make_storage: type[Any]) -> None:
    """An ``AsyncStorage`` or a threaded one is read (awaited) before the first ``state=`` check, once per update."""
    storage = make_storage()
    bot = AsyncBot("1:A", storage=storage)
    seen: list[str] = []
    dialog_on(bot, bot, seen)
    for text in ("/start", "Taras", "33"):
        dispatch(bot, sample("message_private.json", text))
    assert seen == ["start", "name", "age"]
    assert storage.inner.calls == ["get", "set"] * 3
    storage.inner.calls.clear()
    dispatch(bot, sample("channel_post.json"))  # no key: no read
    assert storage.inner.calls == []
    asyncio.run(bot.close_client())


@pytest.mark.parametrize(
    ("bot_class", "make_storage"),
    [(Bot, FailingStorage), (AsyncBot, FailingStorage), (AsyncBot, FailingAsyncStorage)],
)
def test_a_failed_read_reaches_the_error_handler(bot_class: type[Any], make_storage: type[Any]) -> None:
    storage = make_storage()
    bot = bot_class("1:A", storage=storage)
    reported: list[Any] = []
    seen: list[str] = []

    def report(error: Exception, update: Any, ctx: Context[Any]) -> None:
        with pytest.raises((RuntimeError, ConnectionError)):
            _ = ctx.state
        reported.append(error)

    bot.on_message(state="*")(of_kind(bot, lambda message: seen.append("set")))
    bot.on_message()(of_kind(bot, lambda message: seen.append("fallback")))
    bot.on_error(of_kind(bot, report))
    assert not dispatch(bot, sample("message_private.json"))
    ((error,),) = [reported]
    assert isinstance(error, ConnectionError)
    assert seen == []  # no handler runs after a filter raised, the fallback included
    if make_storage is FailingAsyncStorage:
        assert storage.inner.calls == ["get"]  # not read again for the error handler
    if bot_class is AsyncBot:
        asyncio.run(bot.close_client())
    else:
        bot.close_client()


def test_the_key_is_the_storage_key_of_the_author(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[str] = []
    handlers(bot, bot, seen, set=dict(state="*"), unset=dict())
    storage.set(KEY, b'{"v":1,"state":"x","data":{}}')
    dispatch(bot, sample("message_private.json"))
    storage.set(KEY, b'{"v":1,"state":null,"data":{"a":1}}')
    dispatch(bot, sample("message_private.json"))
    assert seen == ["set", "unset"]
