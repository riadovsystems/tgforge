"""The filter engine and the payload filters ``chat_type=`` and ``content=`` (DEC-041, DEC-042, DEC-053).

Matcher tests call ``tgforge.filters`` directly; dispatch tests run recorded update samples through both ``Bot`` and
``AsyncBot`` (the ``flavor`` fixture). No request is sent.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import typing
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import msgspec
import pytest
from codegen.generator import (
    NOT_CONTENT_FIELDS,
    GenerationError,
    chat_type_plans,
    kind_filters,
    message_content_fields,
    render,
)
from codegen.spec import Spec, decode
from conftest import Flavor

from tgforge import enums
from tgforge._generated.handlers import (
    CHAT_TYPE_PATHS,
    CHAT_TYPE_VALUES,
    KIND_FILTERS,
    USER_PATHS,
    AsyncHandlers,
    Handlers,
    RouterHandlers,
)
from tgforge._generated.types import Message, Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge.bot import AsyncBot, Bot
from tgforge.filters import _BUILDERS, build_checks, string_values

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "bot_api.json"
SPEC = decode(SPEC_PATH.read_bytes())
UPDATES = ROOT / "tests" / "fixtures" / "updates"

Calls = list[tuple[str, Any]]


def _raw(name: str) -> dict[str, Any]:
    return json.loads((UPDATES / name).read_bytes())


def _update(raw: dict[str, Any]) -> Update:
    return msgspec.json.decode(msgspec.json.encode(raw), type=Update, dec_hook=dec_hook)


def _sample(name: str) -> Update:
    return _update(_raw(name))


@pytest.fixture
def bot(flavor: Flavor) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(auto_answer_callbacks=False)  # dispatch only: no automatic answers (DEC-087)
    yield made
    flavor.close(made)


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    if isinstance(bot, AsyncBot):
        return asyncio.run(bot._dispatch(update))
    return bot._dispatch(update)


def handler(flavor: Flavor, calls: Calls, label: str) -> Callable[[Any], Any]:
    """A handler of the kind the bot takes that records ``(label, payload)``."""
    if flavor.is_async:

        async def async_handler(payload: Any) -> None:
            calls.append((label, payload))

        return async_handler

    def sync_handler(payload: Any) -> None:
        calls.append((label, payload))

    return sync_handler


class _Owner:
    def __init__(self, is_async: bool) -> None:
        self._is_async = is_async


def _passes(kind: str, payload: object, **filters: Any) -> bool:
    """All checks built for ``filters`` pass on ``payload`` (sync checks only)."""
    return all(check.test(payload) for check in build_checks(_Owner(False), kind, filters))  # type: ignore[arg-type]


# --- generated tables ---------------------------------------------------------------------------------------------


def test_generated_tables_match_the_generator() -> None:
    assert {kind: list(names) for kind, names in KIND_FILTERS.items()} == kind_filters(SPEC)
    plans = chat_type_plans(SPEC)
    assert {kind: plan.paths for kind, plan in plans.items()} == CHAT_TYPE_PATHS
    for kind, plan in plans.items():
        assert CHAT_TYPE_VALUES[kind] == typing.get_args(getattr(enums, plan.alias)), kind  # type: ignore[index]
    assert list(KIND_FILTERS) == list(UPDATE_KIND_TYPES)


def test_every_filter_of_the_table_has_a_builder_in_check_order() -> None:
    used = {name for names in KIND_FILTERS.values() for name in names}
    assert used <= set(_BUILDERS)
    # the user's callable runs after the payload filters; throttle= counts only what passed them all (DEC-093)
    assert list(_BUILDERS)[-2:] == ["func", "throttle"]
    for kind, names in KIND_FILTERS.items():
        assert names[-1] == ("throttle" if kind in USER_PATHS else "func"), kind
        assert [n for n in _BUILDERS if n in names] == list(names)  # signature order is check order


def test_chat_type_sources_per_kind() -> None:
    assert CHAT_TYPE_PATHS["message"] == (("chat", "type"),)
    assert CHAT_TYPE_PATHS["callback_query"] == (("message", "chat", "type"),)
    assert CHAT_TYPE_PATHS["inline_query"] == (("chat_type",),)
    assert CHAT_TYPE_PATHS["widget_query"] == (("chat", "type"), ("chat_type",))
    for kind in ("poll", "poll_answer", "chosen_inline_result", "shipping_query", "business_connection"):
        assert kind not in CHAT_TYPE_PATHS, kind
        assert "chat_type" not in KIND_FILTERS[kind], kind  # type: ignore[index]
    assert set(CHAT_TYPE_VALUES["inline_query"]) == {"sender", "private", "group", "supergroup", "channel"}
    assert set(CHAT_TYPE_VALUES["message"]) == {"private", "group", "supergroup", "channel"}


def test_content_only_on_message_payloads() -> None:
    for kind, names in KIND_FILTERS.items():
        assert ("content" in names) == (UPDATE_KIND_TYPES[kind] is Message), kind


def test_message_content_values() -> None:
    values = typing.get_args(enums.MessageContent)
    assert values == tuple(message_content_fields(SPEC))
    assert values[0] == "text"
    assert {"photo", "sticker", "video", "voice", "location", "new_chat_members", "pinned_message"} <= set(values)
    assert not set(values) & (NOT_CONTENT_FIELDS | {"message_id", "chat", "from", "date", "reply_to_message"})
    fields = set(Message.__struct_fields__)
    assert set(values) <= fields


@pytest.mark.parametrize("mixin", [Handlers, AsyncHandlers, RouterHandlers], ids=lambda cls: cls.__name__)
def test_decorator_annotations(mixin: type) -> None:
    poll = inspect.signature(mixin.on_poll)  # type: ignore[attr-defined]
    assert list(poll.parameters) == ["self", "func"]
    message = inspect.signature(mixin.on_message)  # type: ignore[attr-defined]
    assert message.parameters["chat_type"].annotation == "ChatType | Sequence[ChatType] | None"
    assert message.parameters["content"].annotation == "MessageContent | Sequence[MessageContent] | None"
    inline = inspect.signature(mixin.on_inline_query)  # type: ignore[attr-defined]
    assert inline.parameters["chat_type"].annotation == "InlineQueryChatType | Sequence[InlineQueryChatType] | None"
    callback = inspect.signature(mixin.on_callback_query)  # type: ignore[attr-defined]
    assert list(callback.parameters) == [
        "self",
        "chat_type",
        "data",
        "prefix",
        "state",
        "admin_only",
        "func",
        "throttle",
    ]


# --- matcher ------------------------------------------------------------------------------------------------------


def test_one_value_and_a_list_or() -> None:
    private = _sample("message_private.json").message
    assert _passes("message", private, chat_type="private")
    assert not _passes("message", private, chat_type="group")
    assert _passes("message", private, chat_type=["group", "private"])
    assert _passes("message", private, chat_type=("channel", "private"))
    assert not _passes("message", private, chat_type=["group", "supergroup"])


def test_filters_combine_with_and() -> None:
    photo = _sample("message_photo.json").message
    assert _passes("message", photo, chat_type="supergroup", content="photo")
    assert not _passes("message", photo, chat_type="private", content="photo")
    assert not _passes("message", photo, chat_type="supergroup", content="text")
    assert _passes("message", photo, chat_type="supergroup", content=["text", "photo"])
    assert not _passes("message", photo, chat_type="supergroup", content="photo", func=lambda m: False)


def test_no_filters_pass_everything() -> None:
    assert build_checks(_Owner(False), "message", {"chat_type": None, "content": None, "func": None}) == ()  # type: ignore[arg-type]


@pytest.mark.parametrize("name", ["chat_type", "content"])
@pytest.mark.parametrize("empty", [[], ()])
def test_empty_list_is_rejected(name: str, empty: Any) -> None:
    with pytest.raises(ValueError, match=f"{name}= is an empty list, which matches nothing"):
        build_checks(_Owner(False), "message", {name: empty})  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("filters", "error", "message"),
    [
        ({"chat_type": "privat"}, ValueError, "chat_type='privat' is not one of: private, group, supergroup, channel"),
        ({"chat_type": ["private", "sender"]}, ValueError, "chat_type='sender' is not one of"),
        ({"content": "caption"}, ValueError, "content='caption' is not one of the values of tgforge.enums.MessageC"),
        ({"chat_type": 1}, TypeError, "chat_type= takes a string or a list of strings, not int"),
        ({"chat_type": {"private"}}, TypeError, "chat_type= takes a string or a list of strings, not set"),
        ({"content": b"text"}, TypeError, "content= takes a string or a list of strings, not bytes"),
        ({"content": ["text", 1]}, TypeError, "not a list with int"),
    ],
)
def test_wrong_values_are_rejected(filters: dict[str, Any], error: type[Exception], message: str) -> None:
    with pytest.raises(error, match=message.replace("(", r"\(")):
        build_checks(_Owner(False), "message", filters)  # type: ignore[arg-type]


def test_filter_the_kind_does_not_take_is_rejected() -> None:
    with pytest.raises(TypeError, match=r"on_poll takes no filter chat_type=, content="):
        build_checks(_Owner(False), "poll", {"chat_type": "private", "content": "text"})  # type: ignore[arg-type]


def test_string_values_with_a_short_list() -> None:
    assert string_values("x", ["a", "b", "a"], ("a", "b")) == frozenset({"a", "b"})


# --- dispatch over recorded samples, both bots --------------------------------------------------------------------


def test_private_vs_group(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message(chat_type="private")(handler(flavor, calls, "private"))
    bot.on_message(chat_type=["group", "supergroup"])(handler(flavor, calls, "group"))
    private = _sample("message_private.json")
    group = _sample("message_with_from.json")
    assert dispatch(bot, private) and dispatch(bot, group)
    assert calls == [("private", private.message), ("group", group.message)]


def test_photo_vs_text(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message(content="text")(handler(flavor, calls, "text"))
    bot.on_message(content=["photo", "video"])(handler(flavor, calls, "media"))
    text = _sample("message_private.json")
    photo = _sample("message_photo.json")
    assert dispatch(bot, photo) and dispatch(bot, text)
    assert calls == [("media", photo.message), ("text", text.message)]


def test_and_falls_through_to_the_next_handler(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message(chat_type="private", content="photo")(handler(flavor, calls, "private photo"))
    bot.on_message(chat_type="supergroup", content="photo")(handler(flavor, calls, "group photo"))
    photo = _sample("message_photo.json")
    assert dispatch(bot, photo) is True
    assert calls == [("group photo", photo.message)]
    assert dispatch(bot, _sample("message_private.json")) is False  # text: neither handler


def test_func_runs_only_after_the_payload_filters_pass(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    seen: list[Any] = []

    def record(message: Any) -> bool:
        seen.append(message)
        return True

    bot.on_message(chat_type="private", func=record)(handler(flavor, calls, "private"))
    group = _sample("message_with_from.json")
    private = _sample("message_private.json")
    assert dispatch(bot, group) is False
    assert seen == []
    assert dispatch(bot, private) is True
    assert seen == [private.message]


def test_async_func_with_chat_type_on_async_bot() -> None:
    flavor = Flavor(AsyncBot)
    bot = flavor.make()
    calls: Calls = []

    async def has_text(message: Any) -> bool:
        await asyncio.sleep(0)
        return message.text is not None

    bot.on_message(chat_type="private", func=has_text)(handler(flavor, calls, "h"))
    update = _sample("message_private.json")
    assert dispatch(bot, update) is True
    assert calls == [("h", update.message)]
    flavor.close(bot)


def test_callback_query_from_an_inaccessible_message(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_callback_query(chat_type="group")(handler(flavor, calls, "group"))
    bot.on_callback_query(chat_type="private")(handler(flavor, calls, "private"))
    update = _sample("inaccessible_message.json")
    assert update.callback_query is not None and update.callback_query.message is not None
    assert update.callback_query.message.date == 0  # an InaccessibleMessage still carries its chat
    assert dispatch(bot, update) is True
    assert calls == [("private", update.callback_query)]


def test_inline_callback_query_has_no_chat(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_callback_query(chat_type=["private", "group", "supergroup", "channel"])(handler(flavor, calls, "any chat"))
    bot.on_callback_query()(handler(flavor, calls, "fallback"))
    raw = _raw("callback_query.json")
    del raw["callback_query"]["message"]
    raw["callback_query"]["inline_message_id"] = "AAAAAKy5DQAAAAAAiNmYbyfaQ4Y"
    update = _update(raw)
    assert dispatch(bot, update) is True
    assert calls == [("fallback", update.callback_query)]


def test_inline_query_chat_type(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_inline_query(chat_type="private")(handler(flavor, calls, "private"))
    bot.on_inline_query(chat_type="sender")(handler(flavor, calls, "sender"))
    update = _sample("inline_query.json")
    assert dispatch(bot, update) is True
    assert calls == [("sender", update.inline_query)]


def test_widget_query_chat_then_chat_type(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_widget_query(chat_type="group")(handler(flavor, calls, "group"))
    bot.on_widget_query(chat_type="sender")(handler(flavor, calls, "sender"))
    user = {"id": 384719265, "is_bot": False, "first_name": "Taras"}
    base = {"id": "77", "from": user, "chat_instance": "-396472", "type": {"type": "data"}, "data": "x"}
    in_chat = _update(
        {"update_id": 1, "widget_query": {**base, "chat": {"id": -100, "type": "group", "title": "t"}, "message_id": 5}}
    )
    inline = _update({"update_id": 2, "widget_query": {**base, "inline_message_id": "AAAA", "chat_type": "sender"}})
    assert dispatch(bot, in_chat) and dispatch(bot, inline)
    assert calls == [("group", in_chat.widget_query), ("sender", inline.widget_query)]


def test_chat_type_on_other_kinds(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_chat_member(chat_type="private")(handler(flavor, calls, "private"))
    bot.on_chat_member(chat_type="supergroup")(handler(flavor, calls, "supergroup"))
    bot.on_business_message(chat_type="private", content="text")(handler(flavor, calls, "business"))
    member = _sample("chat_member_updated.json")
    business = _sample("business_message.json")
    assert dispatch(bot, member) and dispatch(bot, business)
    assert calls == [("supergroup", member.chat_member), ("business", business.business_message)]


def test_on_poll_has_no_chat_type(bot: Bot | AsyncBot) -> None:
    assert "chat_type" not in inspect.signature(bot.on_poll).parameters
    with pytest.raises(TypeError, match="chat_type"):
        bot.on_poll(chat_type="private")  # type: ignore[call-arg]
    with pytest.raises(TypeError, match="content"):
        bot.on_callback_query(content="text")  # type: ignore[call-arg]


def test_registration_errors_through_the_decorator(bot: Bot | AsyncBot) -> None:
    with pytest.raises(ValueError, match="empty list"):
        bot.on_message(chat_type=[])
    with pytest.raises(ValueError, match="'privat'"):
        bot.on_message(chat_type="privat")  # type: ignore[arg-type]
    assert bot._handlers == {}


# --- generator rules ----------------------------------------------------------------------------------------------


def _without_message_field(spec: Spec, name: str) -> Spec:
    types = [
        msgspec.structs.replace(t, fields=[f for f in t.fields if f.name != name]) if t.name == "Message" else t
        for t in spec.types
    ]
    return msgspec.structs.replace(spec, types=types)


def test_stale_not_content_list_fails_generation() -> None:
    with pytest.raises(
        GenerationError, match=r"NOT_CONTENT_FIELDS names fields Message does not have: \['effect_id'\]"
    ):
        message_content_fields(_without_message_field(SPEC, "effect_id"))


def test_a_new_message_field_becomes_a_content() -> None:
    message = next(t for t in SPEC.types if t.name == "Message")
    new = msgspec.structs.replace(message.fields[-2], name="hologram", description="Message is a hologram")
    fields = [*message.fields[:-1], new, message.fields[-1]]
    spec = msgspec.structs.replace(
        SPEC, types=[msgspec.structs.replace(t, fields=fields) if t is message else t for t in SPEC.types]
    )
    assert message_content_fields(spec)[-1] == "hologram"
    assert b'"hologram",' in render(spec)["enums.py"]


def test_chat_type_sources_without_a_common_alias_fail() -> None:
    def narrowed(t: Any) -> Any:
        if t.name != "WidgetQuery":
            return t
        fields = [msgspec.structs.replace(f, values=["sender"]) if f.name == "chat_type" else f for f in t.fields]
        return msgspec.structs.replace(t, fields=fields)

    spec = msgspec.structs.replace(SPEC, types=[narrowed(t) for t in SPEC.types])
    with pytest.raises(GenerationError, match="no alias covers the values of every chat type source"):
        chat_type_plans(spec)
