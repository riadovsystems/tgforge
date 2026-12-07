"""The ``data=`` and ``prefix=`` filters (DEC-056) on both bots, over the recorded callback query samples. The bots
run over an ``httpx.MockTransport`` that fails the test on any request: these filters never call the API.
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
from codegen.generator import GenerationError, kind_filters
from codegen.spec import Primitive, decode
from conftest import Flavor

from tgforge._generated.handlers import KIND_FILTERS, AsyncHandlers, Handlers
from tgforge._generated.types import CallbackQuery, Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge.bot import AsyncBot, Bot

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
UPDATES = ROOT / "tests" / "fixtures" / "updates"

Calls = list[tuple[str, Any]]


def _sample(name: str) -> dict[str, Any]:
    return json.loads((UPDATES / name).read_bytes())


def _update(raw: dict[str, Any]) -> Update:
    return msgspec.convert(raw, Update, dec_hook=dec_hook)


def _no_requests(request: httpx.Request) -> httpx.Response:  # pragma: no cover - reached only on a bug
    raise AssertionError(f"unexpected request {request.url.path}")


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(transport=httpx.MockTransport(_no_requests))
    yield made
    flavor.close(made)


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    if isinstance(bot, AsyncBot):
        return asyncio.run(bot._dispatch(update))
    return bot._dispatch(update)


def handler(flavor: Flavor, calls: Calls, label: str) -> Callable[[Any], Any]:
    if flavor.is_async:

        async def async_handler(payload: Any) -> None:
            calls.append((label, payload))

        return async_handler

    def sync_handler(payload: Any) -> None:
        calls.append((label, payload))

    return sync_handler


def matches(flavor: Flavor, bot: Bot | AsyncBot, update: Update, **filters: Any) -> bool:
    calls: Calls = []
    bot.on_callback_query(**filters)(handler(flavor, calls, "h"))
    matched = dispatch(bot, update)
    bot._handlers.clear()
    assert matched == bool(calls)
    return matched


CONFIRM = _update(_sample("callback_query.json"))  # private chat, data "order:42:confirm"
REPEAT = _update(_sample("inaccessible_message.json"))  # inaccessible message, data "order:17:repeat"


def _with_data(data: str | None, **extra: Any) -> Update:
    raw = _sample("callback_query.json")
    if data is None:
        del raw["callback_query"]["data"]
    else:
        raw["callback_query"]["data"] = data
    raw["callback_query"].update(extra)
    return _update(raw)


def _game() -> Update:
    """A callback query from a game button: ``game_short_name`` and no ``data``."""
    return _with_data(None, game_short_name="box_stack")


def _inline(data: str) -> Update:
    """A callback query from a button of an inline message: no ``message``, so no chat."""
    raw = _sample("callback_query.json")
    del raw["callback_query"]["message"]
    raw["callback_query"].update(data=data, inline_message_id="AgAAAN4rAQBhvYMkx8b2")
    return _update(raw)


# --- generated decorators -----------------------------------------------------------------------------------------


def test_only_on_callback_query_payloads_before_func() -> None:
    for kind, names in KIND_FILTERS.items():
        for name in ("data", "prefix"):
            assert (name in names) == (UPDATE_KIND_TYPES[kind] is CallbackQuery), (kind, name)
    assert KIND_FILTERS["callback_query"] == ("chat_type", "data", "prefix", "state", "admin_only", "func")


@pytest.mark.parametrize(
    "change",
    [{"required": True}, {"name": "payload"}, {"type": Primitive(name="Integer")}],
    ids=["required", "renamed", "integer"],
)
def test_a_changed_callback_data_field_fails_generation(change: dict[str, Any]) -> None:
    def changed(t: Any) -> Any:
        if t.name != "CallbackQuery":
            return t
        fields = [msgspec.structs.replace(f, **change) if f.name == "data" else f for f in t.fields]
        return msgspec.structs.replace(t, fields=fields)

    spec = msgspec.structs.replace(SPEC, types=[changed(t) for t in SPEC.types])
    with pytest.raises(GenerationError, match="CallbackQuery.data: data= and prefix= expect an optional String field"):
        kind_filters(spec)


@pytest.mark.parametrize("mixin", [Handlers, AsyncHandlers], ids=lambda cls: cls.__name__)
def test_parameters(mixin: type) -> None:
    parameters = inspect.signature(mixin.on_callback_query).parameters  # type: ignore[attr-defined]
    for name in ("data", "prefix"):
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
        assert parameters[name].annotation == "str | Sequence[str] | None"
        assert parameters[name].default is None
    for kind in ("message", "widget_query", "shared_widget_query", "inline_query", "chosen_inline_result"):
        names = inspect.signature(getattr(mixin, f"on_{kind}")).parameters
        assert "data" not in names and "prefix" not in names, kind


def test_absent_filters_rejected(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError):
        bot.on_message(data="order:42:confirm")  # type: ignore[call-arg]
    with pytest.raises(TypeError, match="on_message takes no filter data="):
        bot._register("message", data="order:42:confirm")
    with pytest.raises(TypeError, match="on_widget_query takes no filter prefix="):
        bot._register("widget_query", prefix="order:")
    assert bot._handlers == {}


# --- data= --------------------------------------------------------------------------------------------------------


def test_data_exact(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, CONFIRM, data="order:42:confirm")
    assert not matches(flavor, bot, CONFIRM, data="order:42")  # not a prefix match
    assert not matches(flavor, bot, CONFIRM, data="Order:42:confirm")  # case counts
    assert not matches(flavor, bot, CONFIRM, data="order:42:confirm ")  # whitespace counts
    assert matches(flavor, bot, REPEAT, data="order:17:repeat")  # a query from an inaccessible message
    assert matches(flavor, bot, _inline("vote:up"), data="vote:up")  # a query from an inline message


def test_data_list_is_or(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_callback_query(data=["order:42:confirm", "order:42:cancel"])(handler(flavor, calls, "order 42"))
    bot.on_callback_query(data=("order:17:repeat",))(handler(flavor, calls, "repeat"))
    updates = [_with_data("order:42:cancel"), REPEAT, CONFIRM, _with_data("order:43:confirm")]
    assert [dispatch(bot, u) for u in updates] == [True, True, True, False]
    assert [label for label, _ in calls] == ["order 42", "repeat", "order 42"]
    assert calls[2][1] is CONFIRM.callback_query


# --- prefix= ------------------------------------------------------------------------------------------------------


def test_prefix(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, CONFIRM, prefix="order:")
    assert matches(flavor, bot, CONFIRM, prefix="order:42:confirm")  # the whole data is a prefix of itself
    assert not matches(flavor, bot, CONFIRM, prefix="42")  # starts with, not contains
    assert not matches(flavor, bot, CONFIRM, prefix="Order:")
    assert not matches(flavor, bot, CONFIRM, prefix="order:42:confirm:")


def test_prefix_list_is_or(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_callback_query(prefix=["vote:", "order:42:"])(handler(flavor, calls, "vote or 42"))
    bot.on_callback_query(prefix="order:")(handler(flavor, calls, "order"))
    updates = [CONFIRM, REPEAT, _inline("vote:down"), _with_data("cart:clear")]
    assert [dispatch(bot, u) for u in updates] == [True, True, True, False]
    assert [label for label, _ in calls] == ["vote or 42", "order", "vote or 42"]


# --- queries without data -----------------------------------------------------------------------------------------


def test_no_data_never_matches(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    game = _game()
    assert game.callback_query is not None and game.callback_query.data is None
    assert not matches(flavor, bot, game, data="box_stack")
    assert not matches(flavor, bot, game, prefix=["box", "order:"])
    assert matches(flavor, bot, game, func=lambda query: query.game_short_name == "box_stack")


# --- AND with other filters ---------------------------------------------------------------------------------------


def test_and_with_chat_type_and_func(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, CONFIRM, prefix="order:", data="order:42:confirm", chat_type="private")
    assert not matches(flavor, bot, CONFIRM, prefix="order:", chat_type="group")
    assert not matches(flavor, bot, CONFIRM, prefix="vote:", data="order:42:confirm")
    assert not matches(flavor, bot, _inline("order:1:confirm"), prefix="order:", chat_type="private")  # no chat
    assert matches(flavor, bot, CONFIRM, prefix="order:", func=lambda query: query.data.endswith(":confirm"))
    assert not matches(flavor, bot, CONFIRM, prefix="order:", func=lambda query: query.data.endswith(":cancel"))


def test_routing_by_prefix_and_data(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_callback_query(data="order:42:cancel")(handler(flavor, calls, "cancel 42"))
    bot.on_callback_query(prefix="order:")(handler(flavor, calls, "order"))
    bot.on_callback_query()(handler(flavor, calls, "fallback"))
    updates = [_with_data("order:42:cancel"), CONFIRM, _game(), _with_data("cart:clear")]
    assert [dispatch(bot, u) for u in updates] == [True, True, True, True]
    assert [label for label, _ in calls] == ["cancel 42", "order", "fallback", "fallback"]


# --- registration -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("filters", "error", "message"),
    [
        ({"data": []}, ValueError, "data= is an empty list, which matches nothing"),
        ({"prefix": ()}, ValueError, "prefix= is an empty list, which matches nothing"),
        ({"data": ""}, ValueError, "data='' would match nothing"),
        ({"prefix": ""}, ValueError, "prefix='' would match any callback data"),
        ({"prefix": ["order:", ""]}, ValueError, "prefix=''"),
        ({"data": "x" * 65}, ValueError, "longer than 64 bytes"),
        ({"prefix": "й" * 33}, ValueError, "longer than 64 bytes"),  # 66 bytes in UTF-8
        ({"data": 42}, TypeError, "data= takes a string or a list of strings, not int"),
        ({"data": b"order:42"}, TypeError, "not bytes"),
        ({"prefix": {"order:"}}, TypeError, "not set"),
        ({"prefix": ["order:", 1]}, TypeError, "not a list with int"),
    ],
)
def test_wrong_values_rejected_at_registration(
    bot: Bot | AsyncBot, filters: dict[str, Any], error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        bot.on_callback_query(**filters)
    assert bot._handlers == {}


def test_longest_values_accepted(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    data = "й" * 32  # 64 bytes in UTF-8
    assert matches(flavor, bot, _with_data(data), data=data, prefix=data)
