"""The ``commands=`` filter (DEC-042, DEC-054) on both bots, over the fake HTTP layer: ``getMe`` answers from a
recorded response and every request is counted. No request leaves the process.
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
from conftest import Flavor, record_errors

from tgforge._generated.handlers import KIND_FILTERS, AsyncHandlers, Handlers
from tgforge._generated.types import Message, Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge.bot import AsyncBot, Bot
from tgforge.errors import Unauthorized

FIXTURES = Path(__file__).parent / "fixtures"
GET_ME = (FIXTURES / "responses" / "get_me.json").read_bytes()  # username "order_desk_bot"
UNAUTHORIZED = (FIXTURES / "responses" / "error_unauthorized.json").read_bytes()
BASE = json.loads((FIXTURES / "updates" / "message_private.json").read_bytes())

Calls = list[tuple[str, Any]]


class FakeApi:
    """Answers ``getMe`` with the recorded bot (or ``answers`` in turn) and keeps the method names requested."""

    def __init__(self, *answers: tuple[int, bytes]) -> None:
        self.answers = list(answers)
        self.methods: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.methods.append(request.url.path.rsplit("/", 1)[-1])
        status, body = self.answers.pop(0) if self.answers else (200, GET_ME)
        return httpx.Response(status, content=body, headers={"Content-Type": "application/json"})


@pytest.fixture
def api() -> FakeApi:
    return FakeApi()


@pytest.fixture
def bot(flavor: Flavor, api: FakeApi) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(transport=httpx.MockTransport(api))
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


def _utf16(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def command_update(text: str, *, at: int = 0, chat_type: str = "private", caption: bool = False) -> Update:
    """A message whose text (or caption) has a ``bot_command`` entity over the word at character ``at``."""
    word = text[at:].split(" ", 1)[0]
    entity = {"type": "bot_command", "offset": _utf16(text[:at]), "length": _utf16(word)}
    message = {k: v for k, v in BASE["message"].items() if k != "text"}
    message["chat"] = {**message["chat"], "type": chat_type}
    if caption:
        message.update(photo=[{"file_id": "p", "file_unique_id": "u", "width": 1, "height": 1}])
        message.update(caption=text, caption_entities=[entity])
    else:
        message.update(text=text, entities=[entity])
    raw = {"update_id": 1, "message": message}
    return msgspec.json.decode(msgspec.json.encode(raw), type=Update, dec_hook=dec_hook)


def matches(flavor: Flavor, bot: Bot | AsyncBot, update: Update, **filters: Any) -> bool:
    calls: Calls = []
    bot.on_message(**filters)(handler(flavor, calls, "h"))
    matched = dispatch(bot, update)
    bot._handlers.clear()
    assert matched == bool(calls)
    return matched


# --- generated decorators -----------------------------------------------------------------------------------------


def test_commands_only_on_message_payloads() -> None:
    for kind, names in KIND_FILTERS.items():
        assert ("commands" in names) == (UPDATE_KIND_TYPES[kind] is Message), kind
        if "commands" in names:
            assert names.index("commands") < names.index("func")  # checked before the user's callable


@pytest.mark.parametrize("mixin", [Handlers, AsyncHandlers], ids=lambda cls: cls.__name__)
def test_commands_parameter(mixin: type) -> None:
    parameter = inspect.signature(mixin.on_message).parameters["commands"]  # type: ignore[attr-defined]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.annotation == "str | Sequence[str] | None"
    assert "commands" not in inspect.signature(mixin.on_callback_query).parameters  # type: ignore[attr-defined]


# --- matching -----------------------------------------------------------------------------------------------------


def test_start_and_start_with_payload(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert matches(flavor, bot, command_update("/start"), commands="start")
    assert matches(flavor, bot, command_update("/start ref_42"), commands="start")
    assert not matches(flavor, bot, command_update("/help"), commands="start")
    assert not matches(flavor, bot, command_update("/starter"), commands="start")
    assert api.methods == []  # no command named a bot: getMe never called


def test_start_for_this_bot(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    assert matches(flavor, bot, command_update("/start@order_desk_bot"), commands="start")
    assert matches(flavor, bot, command_update("/start@Order_Desk_Bot payload"), commands="start")
    assert matches(flavor, bot, command_update("/START"), commands="start")  # the text is matched ignoring case
    assert api.methods == ["getMe"]


def test_start_for_another_bot(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    calls: Calls = []
    bot.on_message(commands="start")(handler(flavor, calls, "start"))
    bot.on_message()(handler(flavor, calls, "fallback"))
    other = command_update("/start@OtherBot")
    assert dispatch(bot, other) is True
    assert calls == [("fallback", other.message)]
    assert api.methods == ["getMe"]


def test_command_not_at_offset_0(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    update = command_update("please /start", at=7)
    assert update.message is not None and update.message.entities is not None
    assert update.message.entities[0].offset == 7
    assert not matches(flavor, bot, update, commands="start")


def test_no_command_entity(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    plain = command_update("/start")
    raw = msgspec.to_builtins(plain)
    del raw["message"]["entities"]  # "/start" typed in a way Telegram did not mark as a command
    unmarked = msgspec.convert(raw, Update, dec_hook=dec_hook)
    assert not matches(flavor, bot, unmarked, commands="start")
    sticker = dict(BASE["message"], sticker=None)
    del sticker["text"]
    no_text = msgspec.convert({"update_id": 2, "message": sticker}, Update, dec_hook=dec_hook)
    assert not matches(flavor, bot, no_text, commands="start")


def test_caption_is_not_matched(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert not matches(flavor, bot, command_update("/start", caption=True), commands="start")


def test_text_after_a_non_ascii_command_payload(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, command_update("/start 😀 ok"), commands="start")


def test_a_list_of_commands(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    calls: Calls = []
    bot.on_message(commands=["start", "help"])(handler(flavor, calls, "start or help"))
    bot.on_message(commands=("settings",))(handler(flavor, calls, "settings"))
    updates = [command_update(t) for t in ("/help", "/settings@order_desk_bot", "/start", "/about")]
    assert [dispatch(bot, u) for u in updates] == [True, True, True, False]
    assert [label for label, _ in calls] == ["start or help", "settings", "start or help"]


def test_and_with_chat_type(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    assert matches(flavor, bot, command_update("/start"), commands="start", chat_type="private")
    assert not matches(flavor, bot, command_update("/start"), commands="start", chat_type="group")
    assert matches(flavor, bot, command_update("/start", chat_type="group"), commands="start", content="text")


def test_get_me_called_once(flavor: Flavor, bot: Bot | AsyncBot, api: FakeApi) -> None:
    bot.on_message(commands="start")(handler(flavor, [], "h"))
    bot.on_message(commands="help")(handler(flavor, [], "h2"))
    for text in ("/start@order_desk_bot", "/help@OtherBot", "/start@x_bot", "/help@ORDER_DESK_BOT", "/start"):
        dispatch(bot, command_update(text))
    assert api.methods == ["getMe"]


def test_active_usernames_are_this_bot(flavor: Flavor) -> None:
    answer = json.loads(GET_ME)
    answer["result"]["active_usernames"] = ["order_desk_bot", "OrderDesk"]
    api = FakeApi((200, json.dumps(answer).encode()))
    bot = flavor.make(transport=httpx.MockTransport(api))
    assert matches(flavor, bot, command_update("/start@orderdesk"), commands="start")
    assert not matches(flavor, bot, command_update("/start@other"), commands="start")
    flavor.close(bot)


def test_failed_get_me_is_not_cached(flavor: Flavor) -> None:
    api = FakeApi((401, UNAUTHORIZED))
    bot = flavor.make(transport=httpx.MockTransport(api))
    errors = record_errors(bot)
    bot.on_message(commands="start")(handler(flavor, [], "h"))
    assert dispatch(bot, command_update("/start@order_desk_bot")) is False
    assert [type(error) for error, _ in errors] == [Unauthorized]  # reaches on_error (DEC-044)
    assert dispatch(bot, command_update("/start@order_desk_bot")) is True
    assert api.methods == ["getMe", "getMe"]
    flavor.close(bot)


# --- registration -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "error", "message"),
    [
        ("/start", ValueError, "commands='/start': give the command without the leading /, as 'start'"),
        (["help", "/start"], ValueError, "without the leading /"),
        ("start@order_desk_bot", ValueError, "without @username"),
        ("Start", ValueError, "commands='Start' is not a bot command: 1-32 lowercase"),
        ("start now", ValueError, "is not a bot command"),
        ("x" * 33, ValueError, "is not a bot command"),
        ("", ValueError, "is not a bot command"),
        ([], ValueError, "commands= is an empty list, which matches nothing"),
        (1, TypeError, "commands= takes a string or a list of strings, not int"),
        ({"start"}, TypeError, "not set"),
        (["start", None], TypeError, "not a list with NoneType"),
    ],
)
def test_wrong_values_rejected_at_registration(
    bot: Bot | AsyncBot, api: FakeApi, value: Any, error: type[Exception], message: str
) -> None:
    with pytest.raises(error, match=message.replace("(", r"\(")):
        bot.on_message(commands=value)
    assert bot._handlers == {}
    assert api.methods == []
