"""The ``admin_only=`` filter (DEC-042, DEC-057) on both bots, over the fake HTTP layer: ``getChatMember`` answers come
from recorded responses (creator, administrator, member, left, an error) and every request is kept. No request leaves
the process.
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
from codegen.spec import decode
from conftest import Flavor, record_errors

from tgforge._generated.handlers import KIND_FILTERS, AsyncHandlers, Handlers, RouterHandlers
from tgforge._generated.types import CallbackQuery, InaccessibleMessage, Message, Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import ChatNotFound

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
FIXTURES = ROOT / "tests" / "fixtures"
GROUP = -1002143658709  # the supergroup of message_with_from.json
USER = 384719265  # its author, and the user of every recorded ChatMember answer


def response(name: str) -> tuple[int, bytes]:
    body = (FIXTURES / "responses" / name).read_bytes()
    return json.loads(body).get("error_code", 200), body


CREATOR = response("get_chat_member_creator.json")
ADMINISTRATOR = response("get_chat_member_administrator.json")
MEMBER = response("get_chat_member_member.json")
LEFT = response("get_chat_member_left.json")
CHAT_NOT_FOUND = response("error_chat_not_found.json")

Calls = list[tuple[str, Any]]


class FakeApi:
    """Answers each request with the next of ``answers`` and keeps ``(method, body)`` of every request."""

    def __init__(self) -> None:
        self.answers: list[tuple[int, bytes]] = []
        self.requests: list[tuple[str, Any]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append((request.url.path.rsplit("/", 1)[-1], json.loads(request.content or b"{}")))
        status, body = self.answers.pop(0)
        return httpx.Response(status, content=body, headers={"Content-Type": "application/json"})


@pytest.fixture
def api() -> FakeApi:
    return FakeApi()


@pytest.fixture
def bot(flavor: Flavor, api: FakeApi) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(transport=httpx.MockTransport(api), auto_answer_callbacks=False)  # DEC-087 off here
    yield made
    flavor.close(made)


def sample(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES / "updates" / name).read_bytes())


def to_update(raw: dict[str, Any]) -> Update:
    return msgspec.convert(raw, Update, dec_hook=dec_hook)


def group_message(**changes: Any) -> Update:
    """``message_with_from.json`` (a supergroup message from a user) with message fields changed (``None`` drops
    one)."""
    raw = sample("message_with_from.json")
    raw["message"].update(changes)
    raw["message"] = {key: value for key, value in raw["message"].items() if value is not None}
    return to_update(raw)


def callback_in(chat_type: str | None) -> Update:
    """``callback_query.json`` with its message in a chat of ``chat_type``; ``None``: from an inline message."""
    raw = sample("callback_query.json")
    query = raw["callback_query"]
    if chat_type is None:
        del query["message"]
        query["inline_message_id"] = "AgAAAN4kAABQ1n4A"
    elif chat_type != "private":
        query["message"]["chat"] = {"id": GROUP, "type": chat_type, "title": "tgforge testers"}
    return to_update(raw)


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


def matches(flavor: Flavor, bot: Bot | AsyncBot, update: Update, kind: str = "message", **filters: Any) -> bool:
    calls: Calls = []
    getattr(bot, f"on_{kind}")(**filters)(handler(flavor, calls, "h"))
    matched = dispatch(bot, update)
    bot._handlers.clear()
    assert matched == bool(calls)
    return matched


# --- generated decorators -----------------------------------------------------------------------------------------


def test_admin_only_on_message_and_callback_query_payloads() -> None:
    for kind, names in KIND_FILTERS.items():
        assert ("admin_only" in names) == (UPDATE_KIND_TYPES[kind] in (Message, CallbackQuery)), kind
        if "admin_only" in names:
            # the one request: after every cheap filter, before func= (and throttle=, asked last, DEC-093)
            assert names[-3:] == ("admin_only", "func", "throttle")
    assert KIND_FILTERS["callback_query"] == (
        "chat_type",
        "data",
        "prefix",
        "state",
        "admin_only",
        "func",
        "throttle",
    )


@pytest.mark.parametrize("mixin", [Handlers, AsyncHandlers, RouterHandlers], ids=lambda cls: cls.__name__)
def test_admin_only_parameter(mixin: type) -> None:
    for name in ("on_message", "on_channel_post", "on_callback_query"):
        parameter = inspect.signature(getattr(mixin, name)).parameters["admin_only"]
        assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
        assert parameter.annotation == "bool | None"
        assert parameter.default is None
    for name in ("on_inline_query", "on_poll", "on_chat_member"):
        assert "admin_only" not in inspect.signature(getattr(mixin, name)).parameters


@pytest.mark.parametrize(("type_name", "field"), [("Message", "sender_chat"), ("CallbackQuery", "message")])
def test_a_missing_field_fails_generation(type_name: str, field: str) -> None:
    def changed(t: Any) -> Any:
        if t.name != type_name:
            return t
        return msgspec.structs.replace(t, fields=[f for f in t.fields if f.name != field])

    spec = msgspec.structs.replace(SPEC, types=[changed(t) for t in SPEC.types])
    with pytest.raises(GenerationError, match=f"{type_name}.{field}: admin_only= expects a field"):
        kind_filters(spec)


# --- values -------------------------------------------------------------------------------------------------------


def test_wrong_values_and_kinds_rejected(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError, match="admin_only= takes True or False, not str"):
        bot.on_message(admin_only="yes")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="admin_only= takes True or False, not int"):
        bot.on_message(admin_only=1)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="on_inline_query takes no filter admin_only="):
        bot._register("inline_query", admin_only=True)


def test_false_filters_nothing(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert matches(flavor, bot, group_message(), admin_only=False)
    assert api.requests == []


# --- getChatMember answers ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("answer", "expected"),
    [(CREATOR, True), (ADMINISTRATOR, True), (MEMBER, False), (LEFT, False)],
    ids=["creator", "administrator", "member", "left"],
)
def test_group_message_by_status(
    flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi, answer: tuple[int, bytes], expected: bool
) -> None:
    api.answers = [answer]
    assert matches(flavor, bot, group_message(), admin_only=True) is expected
    assert api.requests == [("getChatMember", {"chat_id": GROUP, "user_id": USER})]


def test_non_admin_falls_through(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    calls: Calls = []
    bot.on_message(admin_only=True)(handler(flavor, calls, "admin"))
    bot.on_message()(handler(flavor, calls, "everyone"))
    update = group_message()
    api.answers = [MEMBER]
    assert dispatch(bot, update) is True
    assert calls == [("everyone", update.message)]


def test_not_cached(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    calls: Calls = []
    bot.on_message(admin_only=True)(handler(flavor, calls, "admin"))
    api.answers = [ADMINISTRATOR, MEMBER]  # demoted between two messages
    assert dispatch(bot, group_message()) is True
    assert dispatch(bot, group_message()) is False
    assert [method for method, _ in api.requests] == ["getChatMember", "getChatMember"]
    assert len(calls) == 1


def test_error_propagates(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    calls: Calls = []
    errors = record_errors(bot)
    bot.on_message(admin_only=True)(handler(flavor, calls, "admin"))
    bot.on_message()(handler(flavor, calls, "everyone"))
    api.answers = [CHAT_NOT_FOUND]
    update = group_message()
    assert dispatch(bot, update) is False
    ((error, reported),) = errors
    assert isinstance(error, ChatNotFound)  # reaches on_error (DEC-044)
    assert reported is update
    assert calls == []  # no handler ran, the fallback included
    assert [method for method, _ in api.requests] == ["getChatMember"]


# --- decided without a request ------------------------------------------------------------------------------------


def test_private_chat_never_matches(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert not matches(flavor, bot, to_update(sample("message_private.json")), admin_only=True)
    assert not matches(flavor, bot, callback_in("private"), "callback_query", admin_only=True)
    assert api.requests == []


def test_anonymous_group_admin(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    anonymous = {"id": 1087968824, "is_bot": True, "first_name": "Group", "username": "GroupAnonymousBot"}
    group = {"id": GROUP, "type": "supergroup", "title": "tgforge testers", "username": "tgforge_testers"}
    assert matches(flavor, bot, group_message(**{"from": anonymous}, sender_chat=group), admin_only=True)
    assert api.requests == []


def test_message_on_behalf_of_another_chat(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    channel = {"id": -1001987654321, "type": "channel", "title": "tgforge news"}
    channel_bot = {"id": 136817688, "is_bot": True, "first_name": "Channel", "username": "Channel_Bot"}
    update = group_message(**{"from": channel_bot}, sender_chat=channel, is_automatic_forward=True)
    assert not matches(flavor, bot, update, admin_only=True)
    assert api.requests == []


def test_channel_post(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    channel = {"id": -1001987654321, "type": "channel", "title": "tgforge news"}
    raw = sample("message_with_from.json")
    post = {k: v for k, v in raw["message"].items() if k not in ("from", "reply_to_message")}
    post.update(chat=channel, sender_chat=channel, text="Release 0.1", entities=None)
    post = {k: v for k, v in post.items() if v is not None}
    for kind in ("channel_post", "edited_channel_post"):
        assert matches(flavor, bot, to_update({"update_id": 1, kind: post}), kind, admin_only=True)
    assert api.requests == []


def test_message_without_author(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert not matches(flavor, bot, group_message(**{"from": None}), admin_only=True)
    assert api.requests == []


# --- callback queries ---------------------------------------------------------------------------------------------


def test_callback_query_in_a_group(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    api.answers = [ADMINISTRATOR, LEFT]
    assert matches(flavor, bot, callback_in("supergroup"), "callback_query", admin_only=True)
    assert not matches(flavor, bot, callback_in("group"), "callback_query", admin_only=True)
    assert api.requests == [("getChatMember", {"chat_id": GROUP, "user_id": USER})] * 2


def test_callback_query_from_an_inline_message(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert not matches(flavor, bot, callback_in(None), "callback_query", admin_only=True)
    assert api.requests == []


# --- combination --------------------------------------------------------------------------------------------------


def test_cheap_filters_first(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    seen: list[Any] = []

    def sync_func(message: Message) -> bool:
        seen.append(message)
        return True

    async def async_func(message: Message) -> bool:
        return sync_func(message)

    func = async_func if flavor.is_async else sync_func
    assert not matches(flavor, bot, group_message(), regexp="^/start", admin_only=True, func=func)
    assert api.requests == []  # regexp= failed: no getChatMember
    api.answers = [MEMBER]
    assert not matches(flavor, bot, group_message(), regexp="^/help", admin_only=True, func=func)
    assert seen == []  # admin_only= failed: func= not called
    api.answers = [CREATOR]
    assert matches(flavor, bot, group_message(), regexp="^/help", admin_only=True, func=func)
    assert len(seen) == 1


def inaccessible_callback_in(chat_type: str) -> Update:
    """``callback_query.json`` whose message is an ``InaccessibleMessage`` (``date`` 0) in a chat of ``chat_type``."""
    raw = sample("callback_query.json")
    chat_id = USER if chat_type == "private" else GROUP
    raw["callback_query"]["message"] = {"chat": {"id": chat_id, "type": chat_type}, "message_id": 5, "date": 0}
    update = to_update(raw)
    assert update.callback_query is not None
    assert isinstance(update.callback_query.message, InaccessibleMessage)
    return update


def test_callback_query_from_an_inaccessible_message(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert not matches(flavor, bot, inaccessible_callback_in("private"), "callback_query", admin_only=True)
    assert api.requests == []
    api.answers = [CREATOR]
    assert matches(flavor, bot, inaccessible_callback_in("supergroup"), "callback_query", admin_only=True)
    assert api.requests == [("getChatMember", {"chat_id": GROUP, "user_id": USER})]
