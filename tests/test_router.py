"""``Router`` and ``include`` (DEC-041, DEC-058) on both bots: order, nesting, kind checks at include, closed routers.

Handlers and filters are made of the kind each bot takes by :func:`handler` and :func:`probe`; the one test that needs
the Bot API (``commands=`` naming the bot) answers ``getMe`` from a recorded response over ``httpx.MockTransport``.
"""

from __future__ import annotations

import asyncio
import inspect
import json
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import Flavor

import tgforge
from tgforge._generated.handlers import Handlers, RouterHandlers
from tgforge._generated.types import Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge.bot import AsyncBot, Bot
from tgforge.router import Router

FIXTURES = Path(__file__).parent / "fixtures"
GET_ME = (FIXTURES / "responses" / "get_me.json").read_bytes()  # username "order_desk_bot"

Calls = list[tuple[str, Any]]


def _sample(name: str) -> Update:
    return msgspec.json.decode((FIXTURES / "updates" / name).read_bytes(), type=Update, dec_hook=dec_hook)


MESSAGE = _sample("message_private.json")
CALLBACK = _sample("callback_query.json")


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
    """A handler of the given kind that records ``(label, payload)``."""
    if is_async:

        async def async_handler(payload: Any) -> None:
            calls.append((label, payload))

        return async_handler

    def sync_handler(payload: Any) -> None:
        calls.append((label, payload))

    return sync_handler


def probe(seen: list[str], label: str, result: bool = False) -> Callable[[Any], bool]:
    """A plain ``func=`` filter (accepted by both bots) that records ``label`` and returns ``result``."""

    def check(payload: Any) -> bool:
        seen.append(label)
        return result

    return check


def tried(flavor: Flavor, bot: Bot | AsyncBot, build: Callable[[Bot | AsyncBot, list[str]], None]) -> list[str]:
    """The labels of the ``func=`` probes in the order dispatch tries them, then the handler that ran."""
    seen: list[str] = []
    calls: Calls = []
    build(bot, seen)
    bot.on_message()(handler(flavor.is_async, calls, "last"))
    assert dispatch(bot, MESSAGE) is True
    return [*seen, *(label for label, _ in calls)]


# --- the decorators -----------------------------------------------------------------------------------------------


def test_router_has_the_bots_decorators() -> None:
    names = sorted(f"on_{kind}" for kind in UPDATE_KIND_TYPES)
    assert sorted(name for name in vars(RouterHandlers) if name.startswith("on_")) == names
    for name in names:
        member = getattr(Router, name)
        assert inspect.isfunction(member) and not inspect.iscoroutinefunction(member), name
        assert inspect.signature(member).parameters == inspect.signature(getattr(Handlers, name)).parameters, name


def test_router_is_public_in_its_own_submodule() -> None:
    assert tgforge.router.Router is Router
    assert tgforge.router.__all__ == ["Router"]
    assert "Router" not in tgforge.__all__  # DEC-033: the top level grows only by maintainer decision


@pytest.mark.parametrize("is_async", [False, True], ids=["def", "async def"])
def test_router_takes_both_kinds_and_returns_the_handler(is_async: bool) -> None:
    router = Router()
    original = handler(is_async, [], "h")
    assert router.on_message()(original) is original


def test_router_checks_filter_values_and_arity_at_decoration() -> None:
    router = Router()
    with pytest.raises(ValueError, match="privat"):
        router.on_message(chat_type="privat")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="empty list"):
        router.on_callback_query(data=[])
    with pytest.raises(TypeError, match="takes no filter data="):
        router._register("message", data="x")
    with pytest.raises(TypeError, match="func= must be a callable"):
        router.on_message(func="yes")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="must take one positional argument, the Message, or two"):
        router.on_message()(lambda message, ctx, extra: None)  # type: ignore[arg-type,misc]
    with pytest.raises(TypeError, match="decorates a function"):
        router.on_message()(42)  # type: ignore[arg-type,type-var]
    assert router._registrations == []


# --- order --------------------------------------------------------------------------------------------------------


def test_router_handlers_go_where_include_is_called(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    def build(bot: Bot | AsyncBot, seen: list[str]) -> None:
        router = Router()
        router.on_message(func=probe(seen, "router 1"))(handler(flavor.is_async, [], "never"))
        router.on_callback_query()(handler(flavor.is_async, [], "other kind"))
        router.on_message(func=probe(seen, "router 2"))(handler(flavor.is_async, [], "never"))
        bot.on_message(func=probe(seen, "bot before"))(handler(flavor.is_async, [], "never"))
        bot.include(router)
        bot.on_message(func=probe(seen, "bot after"))(handler(flavor.is_async, [], "never"))

    assert tried(flavor, bot, build) == ["bot before", "router 1", "router 2", "bot after", "last"]


def test_first_match_across_bot_and_router(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    router = Router()
    router.on_message()(handler(flavor.is_async, calls, "router"))
    bot.include(router)
    bot.on_message()(handler(flavor.is_async, calls, "bot"))
    assert dispatch(bot, MESSAGE) is True
    assert calls == [("router", MESSAGE.message)]


def test_nested_routers_keep_one_order(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    def build(bot: Bot | AsyncBot, seen: list[str]) -> None:
        inner, middle, outer = Router(), Router(), Router()
        inner.on_message(func=probe(seen, "inner"))(handler(flavor.is_async, [], "never"))
        middle.on_message(func=probe(seen, "middle 1"))(handler(flavor.is_async, [], "never"))
        middle.include(inner)
        middle.on_message(func=probe(seen, "middle 2"))(handler(flavor.is_async, [], "never"))
        outer.on_message(func=probe(seen, "outer 1"))(handler(flavor.is_async, [], "never"))
        outer.include(middle)
        outer.on_message(func=probe(seen, "outer 2"))(handler(flavor.is_async, [], "never"))
        bot.include(outer)

    assert tried(flavor, bot, build) == ["outer 1", "middle 1", "inner", "middle 2", "outer 2", "last"]


def test_router_filters_run_on_the_bot(flavor: Flavor) -> None:
    """``commands=`` of a router asks the bot that included it for its username (one ``getMe``)."""
    requests: list[str] = []

    def api(request: httpx.Request) -> httpx.Response:
        requests.append(request.url.path.rsplit("/", 1)[-1])
        return httpx.Response(200, content=GET_ME, headers={"Content-Type": "application/json"})

    raw = json.loads((FIXTURES / "updates" / "message_private.json").read_bytes())
    text = "/start@order_desk_bot"
    raw["message"].update(text=text, entities=[{"type": "bot_command", "offset": 0, "length": len(text)}])
    update = msgspec.json.decode(json.dumps(raw), type=Update, dec_hook=dec_hook)
    calls: Calls = []
    router = Router()
    router.on_message(commands="start", chat_type="private")(handler(flavor.is_async, calls, "start"))
    bot = flavor.make(transport=httpx.MockTransport(api))
    try:
        bot.include(router)
        assert dispatch(bot, update) is True
    finally:
        flavor.close(bot)
    assert calls == [("start", update.message)]
    assert requests == ["getMe"]


# --- kinds checked at include -------------------------------------------------------------------------------------


def test_handler_of_the_wrong_kind_is_rejected_at_include(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    router = Router()
    router.on_message()(handler(flavor.is_async, [], "right"))
    router.on_callback_query()(handler(not flavor.is_async, [], "wrong"))  # registration accepts either kind
    expected = "is a plain def, but AsyncBot" if flavor.is_async else "is an async def, but Bot"
    with pytest.raises(TypeError, match=expected) as raised:
        bot.include(router)
    assert "handler" in str(raised.value) and "included from <Router with 2 handlers>" in str(raised.value)
    # All or nothing: the right handler was not added either, and the router stays open.
    assert dispatch(bot, MESSAGE) is False
    assert bot._routers == set()
    router.on_message()(handler(flavor.is_async, [], "still open"))


def test_sync_router_into_async_bot_and_the_reverse(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    other = Router()
    other.on_message()(handler(not flavor.is_async, [], "other kind"))
    with pytest.raises(TypeError, match="handler"):
        bot.include(other)
    own = Router()
    calls: Calls = []
    own.on_message()(handler(flavor.is_async, calls, "own kind"))
    bot.include(own)
    assert dispatch(bot, MESSAGE) is True
    assert calls == [("own kind", MESSAGE.message)]


def test_async_func_is_checked_at_include(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    async def is_order(message: Any) -> bool:
        return True

    calls: Calls = []
    router = Router()
    router.on_message(func=is_order)(handler(flavor.is_async, calls, "order"))  # accepted by the router
    if not flavor.is_async:
        with pytest.raises(TypeError, match="func=.*is_order is an async def, but Bot takes plain def filters"):
            bot.include(router)
        return
    bot.include(router)
    assert dispatch(bot, MESSAGE) is True
    assert calls == [("order", MESSAGE.message)]


# --- the same router twice, cycles, closed routers ----------------------------------------------------------------


def test_the_same_router_into_two_bots(flavor: Flavor) -> None:
    calls: Calls = []
    router = Router()
    router.on_message()(handler(flavor.is_async, calls, "shared"))
    first, second = flavor.make(), flavor.make()
    try:
        first.include(router)
        second.include(router)
        assert dispatch(first, MESSAGE) is True
        assert dispatch(second, MESSAGE) is True
    finally:
        flavor.close(first)
        flavor.close(second)
    assert calls == [("shared", MESSAGE.message), ("shared", MESSAGE.message)]


def test_a_router_twice_into_one_bot_raises(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    inner, outer = Router(), Router()
    inner.on_message()(handler(flavor.is_async, calls, "inner"))
    bot.include(inner)
    with pytest.raises(ValueError, match="already included into this bot"):
        bot.include(inner)
    outer.include(inner)  # an included router may still go into another router ...
    with pytest.raises(ValueError, match="already included into this bot"):
        bot.include(outer)  # ... but not into a bot that has it already
    assert dispatch(bot, MESSAGE) is True
    assert calls == [("inner", MESSAGE.message)]  # once, not twice


def test_a_router_twice_into_one_router_raises() -> None:
    shared, left, right, top = Router(), Router(), Router(), Router()
    left.include(shared)
    right.include(shared)
    top.include(left)
    with pytest.raises(ValueError, match="already included into"):
        top.include(right)
    with pytest.raises(ValueError, match="already included into"):
        top.include(shared)


def test_cycles_raise() -> None:
    first, second = Router(), Router()
    with pytest.raises(ValueError, match="cycle"):
        first.include(first)
    second.include(first)
    with pytest.raises(ValueError, match="cycle"):
        first.include(second)


def test_an_included_router_takes_no_new_handlers(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    router, late = Router(), Router()
    decorator = router.on_message()  # taken before the include, applied after it
    bot.include(router)
    with pytest.raises(RuntimeError, match="already included and takes no new handlers"):
        router.on_message()
    with pytest.raises(RuntimeError, match="already included"):
        decorator(handler(flavor.is_async, [], "late"))
    with pytest.raises(RuntimeError, match="already included"):
        router.include(late)
    assert dispatch(bot, MESSAGE) is False


def test_include_takes_a_router(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError, match="include takes a Router, not Handlers"):
        bot.include(Handlers())  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="include takes a Router, not str"):
        Router().include("router")  # type: ignore[arg-type]


def test_callback_query_router(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    """A router's handlers of another kind go to that kind; data= is built for the bot at include."""
    calls: Calls = []
    router = Router()
    assert CALLBACK.callback_query is not None and CALLBACK.callback_query.data is not None
    router.on_callback_query(data=CALLBACK.callback_query.data)(handler(flavor.is_async, calls, "button"))
    bot.include(router)
    assert dispatch(bot, MESSAGE) is False
    assert dispatch(bot, CALLBACK) is True
    assert calls == [("button", CALLBACK.callback_query)]
