"""The ``text=`` and ``regexp=`` filters (DEC-050, DEC-055) on both bots, over the recorded message samples. The bots
run over an ``httpx.MockTransport`` that fails the test on any request: these filters never call the API.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import re
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import Flavor

from tgforge._generated.handlers import KIND_FILTERS, AsyncHandlers, Handlers
from tgforge._generated.types import Message, Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge.bot import AsyncBot, Bot

UPDATES = Path(__file__).parent / "fixtures" / "updates"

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
    bot.on_message(**filters)(handler(flavor, calls, "h"))
    matched = dispatch(bot, update)
    bot._handlers.clear()
    assert matched == bool(calls)
    return matched


TEXT = _update(_sample("message_private.json"))  # private chat, text "Hi! What can you do?"
PHOTO = _update(_sample("message_photo.json"))  # supergroup, photo with caption "The new box design"


def _with_text(text: str, **extra: Any) -> Update:
    raw = _sample("message_private.json")
    raw["message"].update(text=text, **extra)
    return _update(raw)


def _sticker() -> Update:
    raw = _sample("message_private.json")
    del raw["message"]["text"]
    raw["message"]["sticker"] = {
        "file_id": "CAACAgIAAxkBAAIBc2c0",
        "file_unique_id": "AgADcQ",
        "type": "regular",
        "width": 512,
        "height": 512,
        "is_animated": False,
        "is_video": False,
    }
    return _update(raw)


# --- generated decorators -----------------------------------------------------------------------------------------


def test_only_on_message_payloads_before_func() -> None:
    for kind, names in KIND_FILTERS.items():
        for name in ("text", "regexp"):
            assert (name in names) == (UPDATE_KIND_TYPES[kind] is Message), (kind, name)
        if "text" in names:
            assert names.index("commands") < names.index("text") < names.index("regexp") < names.index("func")


@pytest.mark.parametrize("mixin", [Handlers, AsyncHandlers], ids=lambda cls: cls.__name__)
def test_parameters(mixin: type) -> None:
    parameters = inspect.signature(mixin.on_message).parameters  # type: ignore[attr-defined]
    assert parameters["text"].kind is inspect.Parameter.KEYWORD_ONLY
    assert parameters["regexp"].kind is inspect.Parameter.KEYWORD_ONLY
    assert parameters["text"].annotation == "str | Sequence[str] | None"
    assert parameters["regexp"].annotation == "str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None"
    for kind in ("callback_query", "inline_query", "poll", "chat_member", "message_reaction"):
        names = inspect.signature(getattr(mixin, f"on_{kind}")).parameters
        assert "text" not in names and "regexp" not in names, kind


def test_absent_filters_rejected(bot: Bot | AsyncBot) -> None:
    with pytest.raises(TypeError):
        bot.on_callback_query(text="hi")  # type: ignore[call-arg]
    with pytest.raises(TypeError, match="on_poll takes no filter regexp="):
        bot._register("poll", regexp="x")


# --- text= --------------------------------------------------------------------------------------------------------


def test_text_exact(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, TEXT, text="Hi! What can you do?")
    assert not matches(flavor, bot, TEXT, text="hi! what can you do?")  # case counts
    assert not matches(flavor, bot, TEXT, text="Hi! What can you do? ")  # whitespace counts
    assert not matches(flavor, bot, TEXT, text="Hi!")  # not a prefix match
    assert not matches(flavor, bot, _with_text("  Hi! What can you do?"), text="Hi! What can you do?")


def test_text_list_is_or(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    calls: Calls = []
    bot.on_message(text=["Yes", "No"])(handler(flavor, calls, "answer"))
    bot.on_message(text=("Hi! What can you do?",))(handler(flavor, calls, "greeting"))
    updates = [_with_text("No"), TEXT, _with_text("Yes"), _with_text("Maybe")]
    assert [dispatch(bot, u) for u in updates] == [True, True, True, False]
    assert [label for label, _ in calls] == ["answer", "greeting", "answer"]


# --- regexp= ------------------------------------------------------------------------------------------------------


def test_regexp_str_searches(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, TEXT, regexp="What can")  # re.search: anywhere in the text
    assert matches(flavor, bot, TEXT, regexp=r"^Hi\b")
    assert not matches(flavor, bot, TEXT, regexp="what can")  # a str pattern has no flags
    assert matches(flavor, bot, TEXT, regexp="(?i)what can")  # inline flags work


def test_regexp_compiled_keeps_its_flags(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, TEXT, regexp=re.compile("what CAN", re.IGNORECASE))
    assert not matches(flavor, bot, TEXT, regexp=re.compile("what CAN"))


def test_regexp_list_is_or(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, TEXT, regexp=["^bye", re.compile(r"do\?$")])
    assert not matches(flavor, bot, TEXT, regexp=["^bye", re.compile("^ok")])


# --- messages without text ----------------------------------------------------------------------------------------


def test_sticker_matches_neither(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    sticker = _sticker()
    assert sticker.message is not None and sticker.message.sticker is not None
    assert not matches(flavor, bot, sticker, regexp="")  # even a pattern that matches every text
    assert not matches(flavor, bot, sticker, regexp=".*")
    assert not matches(flavor, bot, sticker, text=["Hi! What can you do?", "sticker"])


def test_caption_is_not_matched(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert PHOTO.message is not None and PHOTO.message.caption == "The new box design"
    assert not matches(flavor, bot, PHOTO, text="The new box design")
    assert not matches(flavor, bot, PHOTO, regexp="box")
    assert matches(flavor, bot, PHOTO, func=lambda m: "box" in (m.caption or ""))  # the way to filter a caption


# --- AND with other filters ---------------------------------------------------------------------------------------


def test_and_with_chat_type_and_content(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, TEXT, text="Hi! What can you do?", chat_type="private", content="text")
    assert not matches(flavor, bot, TEXT, text="Hi! What can you do?", chat_type="group")
    assert not matches(flavor, bot, TEXT, regexp="Hi", text="Hi!")
    assert matches(flavor, bot, TEXT, regexp="Hi", text=["Hi!", "Hi! What can you do?"])


def test_and_with_commands(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    start = _with_text("/start ref_42", entities=[{"type": "bot_command", "offset": 0, "length": 6}])
    calls: Calls = []
    bot.on_message(commands="start", regexp=r"^/start ref_\d+$")(handler(flavor, calls, "referral"))
    bot.on_message(commands="start")(handler(flavor, calls, "start"))
    plain = _with_text("/start", entities=[{"type": "bot_command", "offset": 0, "length": 6}])
    assert dispatch(bot, start) and dispatch(bot, plain)
    assert not dispatch(bot, _with_text("ref_42"))
    assert [label for label, _ in calls] == ["referral", "start"]


def test_other_message_kinds(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    raw = _sample("message_private.json")
    raw["edited_message"] = raw.pop("message")
    calls: Calls = []
    bot.on_edited_message(text="Hi! What can you do?")(handler(flavor, calls, "edited"))
    edited = _update(raw)
    assert dispatch(bot, edited) is True
    assert calls == [("edited", edited.edited_message)]


# --- registration -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("filters", "error", "message"),
    [
        ({"text": []}, ValueError, "text= is an empty list, which matches nothing"),
        ({"text": ""}, ValueError, "text='' never matches"),
        ({"text": ["ok", ""]}, ValueError, "text='' never matches"),
        ({"text": 1}, TypeError, "text= takes a string or a list of strings, not int"),
        ({"text": {"ok"}}, TypeError, "not set"),
        ({"text": b"ok"}, TypeError, "not bytes"),
        ({"text": re.compile("ok")}, TypeError, "not Pattern"),
        ({"regexp": []}, ValueError, "regexp= is an empty list, which matches nothing"),
        ({"regexp": "("}, ValueError, "regexp='\\(' is not a valid regular expression"),
        ({"regexp": ["ok", "[a-"]}, ValueError, "is not a valid regular expression"),
        ({"regexp": b"ok"}, TypeError, "regexp= takes a pattern .* not bytes"),
        ({"regexp": re.compile(b"ok")}, TypeError, "is a bytes pattern"),
        ({"regexp": ["ok", 1]}, TypeError, "not a list with int"),
        ({"regexp": 1}, TypeError, "not int"),
    ],
)
def test_wrong_values_rejected_at_registration(
    bot: Bot | AsyncBot, filters: dict[str, Any], error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message):
        bot.on_message(**filters)
    assert bot._handlers == {}


def test_invalid_pattern_chains_re_error(bot: Bot | AsyncBot) -> None:
    with pytest.raises(ValueError) as caught:
        bot.on_message(regexp="(")
    assert isinstance(caught.value.__cause__, re.error)
