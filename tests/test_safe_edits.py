"""Safe edits (DEC-086): ``safe_edits=`` and ``edit_text(..., fallback="send")`` over scripted answers, both bots."""

from __future__ import annotations

import inspect
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import RESPONSES, TOKEN, Flavor

from tgforge._generated import types as t
from tgforge._generated.errors import (
    ChatNotFound,
    MessageCantBeEdited,
    MessageNotModified,
    MessageToEditNotFound,
)
from tgforge.bot import AsyncBot, Bot

UPDATES = Path(__file__).parent / "fixtures" / "updates"
NOT_MODIFIED = "error_message_not_modified.json"
NOT_FOUND = "error_message_to_edit_not_found.json"
CANT_BE_EDITED = "error_message_cant_be_edited.json"
MARKUP = t.InlineKeyboardMarkup(inline_keyboard=[[t.InlineKeyboardButton(text="Track", callback_data="track")]])

EDITS: dict[str, Callable[[Any, Any], Any]] = {
    "edit_text": lambda bot, message: bot.edit_text(message, text="Order #17 is on its way"),
    "edit_caption": lambda bot, message: bot.edit_caption(message, caption="Order #17: unboxing"),
    "edit_media": lambda bot, message: bot.edit_media(message, t.InputMediaPhoto(media="AgACAgIAAxkBAAIBY2")),
    "edit_reply_markup": lambda bot, message: bot.edit_reply_markup(message, reply_markup=MARKUP),
}


class Scripted:
    """Answers the requests with recorded JSON files, in order, and keeps the requests."""

    def __init__(self, *answers: str) -> None:
        self.answers = list(answers)
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        body = (RESPONSES / self.answers.pop(0)).read_bytes()
        status = json.loads(body).get("error_code", 200)
        return httpx.Response(status, content=body, headers={"Content-Type": "application/json"})

    def calls(self) -> list[tuple[str, dict[str, Any]]]:
        """``(method, body)`` per request."""
        prefix = f"https://api.telegram.org/bot{TOKEN}/"
        result: list[tuple[str, dict[str, Any]]] = []
        for request in self.requests:
            url = str(request.url)
            assert url.startswith(prefix)
            result.append((url.removeprefix(prefix), json.loads(request.content)))
        return result


def _update(name: str) -> t.Update:
    return msgspec.json.decode((UPDATES / name).read_bytes(), type=t.Update, dec_hook=t.dec_hook)


def _callback_message(name: str = "callback_query.json") -> t.Message | t.InaccessibleMessage:
    callback_query = _update(name).callback_query
    assert callback_query is not None and callback_query.message is not None
    return callback_query.message


def _topic_message() -> t.Message:
    message = _update("message_forum_topic.json").message
    assert message is not None
    return message


def _business_message() -> t.Message:
    message = _update("business_message.json").business_message
    assert message is not None
    return message


def _run(flavor: Flavor, fake: Scripted, call: Callable[[Any], Any], **bot_kwargs: Any) -> Any:
    return flavor.run_one(fake, call, **bot_kwargs)


# --- safe_edits ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("shortcut", list(EDITS))
def test_not_modified_returns_the_message(flavor: Flavor, shortcut: str) -> None:
    message = _callback_message()
    assert isinstance(message, t.Message)
    fake = Scripted(NOT_MODIFIED)
    result = _run(flavor, fake, lambda bot: EDITS[shortcut](bot, message))
    assert result is message
    assert len(fake.requests) == 1


@pytest.mark.parametrize("shortcut", list(EDITS))
def test_not_modified_on_an_inaccessible_message_returns_true(flavor: Flavor, shortcut: str) -> None:
    message = _callback_message("inaccessible_message.json")
    assert isinstance(message, t.InaccessibleMessage)
    result = _run(flavor, Scripted(NOT_MODIFIED), lambda bot: EDITS[shortcut](bot, message))
    assert result is True


@pytest.mark.parametrize("shortcut", list(EDITS))
def test_not_modified_raised_with_safe_edits_off(flavor: Flavor, shortcut: str) -> None:
    message = _callback_message()
    with pytest.raises(MessageNotModified):
        _run(flavor, Scripted(NOT_MODIFIED), lambda bot: EDITS[shortcut](bot, message), safe_edits=False)


@pytest.mark.parametrize("shortcut", list(EDITS))
@pytest.mark.parametrize(
    ("answer", "error"), [(NOT_FOUND, MessageToEditNotFound), ("error_chat_not_found.json", ChatNotFound)]
)
def test_other_errors_are_raised(flavor: Flavor, shortcut: str, answer: str, error: type[Exception]) -> None:
    message = _callback_message()
    fake = Scripted(answer)
    with pytest.raises(error):
        _run(flavor, fake, lambda bot: EDITS[shortcut](bot, message))
    assert len(fake.requests) == 1


def test_generated_method_always_raises(flavor: Flavor) -> None:
    """API rule 1: ``edit_message_text`` is the Bot API method as it is, ``safe_edits`` or not."""
    with pytest.raises(MessageNotModified):
        _run(flavor, Scripted(NOT_MODIFIED), lambda bot: bot.edit_message_text(chat_id=1, message_id=2, text="Hi"))


def test_success_is_unchanged(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted("edit_message_text_message.json")
    result = _run(flavor, fake, lambda bot: bot.edit_text(message, text="Order #17 is on its way"))
    assert isinstance(result, t.Message) and result is not message
    assert fake.calls() == [
        ("editMessageText", {"chat_id": 384719265, "message_id": 5830, "text": "Order #17 is on its way"})
    ]


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
@pytest.mark.parametrize("value", [1, None, "yes"])
def test_safe_edits_must_be_a_bool(bot_class: type[Bot] | type[AsyncBot], value: object) -> None:
    with pytest.raises(TypeError, match="safe_edits= must be a bool"):
        bot_class(TOKEN, safe_edits=value)  # type: ignore[arg-type]


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
def test_safe_edits_is_keyword_only_and_on_by_default(bot_class: type[Bot] | type[AsyncBot]) -> None:
    param = inspect.signature(bot_class).parameters["safe_edits"]
    assert param.kind is inspect.Parameter.KEYWORD_ONLY
    assert param.default is True


# --- fallback="send" ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("answer", [NOT_FOUND, CANT_BE_EDITED])
def test_fallback_sends_once(flavor: Flavor, answer: str) -> None:
    message = _callback_message()
    fake = Scripted(answer, "send_message.json")
    result = _run(
        flavor,
        fake,
        lambda bot: bot.edit_text(
            message, text="<b>Order #17</b> is ready", parse_mode="HTML", reply_markup=MARKUP, fallback="send"
        ),
    )
    markup = {"inline_keyboard": [[{"text": "Track", "callback_data": "track"}]]}
    assert fake.calls() == [
        (
            "editMessageText",
            {
                "chat_id": 384719265,
                "message_id": 5830,
                "text": "<b>Order #17</b> is ready",
                "parse_mode": "HTML",
                "reply_markup": markup,
            },
        ),
        (
            "sendMessage",
            {"chat_id": 384719265, "text": "<b>Order #17</b> is ready", "parse_mode": "HTML", "reply_markup": markup},
        ),
    ]
    assert isinstance(result, t.Message)
    assert result.message_id == 4108


def test_fallback_carries_every_text_parameter(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted(NOT_FOUND, "send_message.json")
    entities = [t.MessageEntity(type="bold", offset=0, length=5)]
    preview = t.LinkPreviewOptions(is_disabled=True)
    _run(
        flavor,
        fake,
        lambda bot: bot.edit_text(
            message, text="Order", entities=entities, link_preview_options=preview, fallback="send"
        ),
    )
    edit, send = fake.calls()
    assert send == ("sendMessage", {**{k: v for k, v in edit[1].items() if k != "message_id"}})
    assert send[1]["entities"] == [{"type": "bold", "offset": 0, "length": 5}]
    assert send[1]["link_preview_options"] == {"is_disabled": True}


def test_fallback_into_the_same_topic(flavor: Flavor) -> None:
    message = _topic_message()
    fake = Scripted(CANT_BE_EDITED, "send_message.json")
    _run(flavor, fake, lambda bot: bot.edit_text(message, text="Fixed in 0.2", fallback="send"))
    assert fake.calls()[1] == (
        "sendMessage",
        {"chat_id": -1002387461920, "message_thread_id": 9021, "text": "Fixed in 0.2"},
    )


def test_fallback_through_the_business_connection(flavor: Flavor) -> None:
    message = _business_message()
    assert message.business_connection_id is not None
    fake = Scripted(NOT_FOUND, "send_message.json")
    _run(flavor, fake, lambda bot: bot.edit_text(message, text="Hi", fallback="send"))
    edit, send = fake.calls()
    assert edit[1]["business_connection_id"] == message.business_connection_id
    assert send == (
        "sendMessage",
        {"business_connection_id": message.business_connection_id, "chat_id": message.chat.id, "text": "Hi"},
    )


def test_fallback_on_an_inaccessible_message(flavor: Flavor) -> None:
    message = _callback_message("inaccessible_message.json")
    fake = Scripted(NOT_FOUND, "send_message.json")
    result = _run(flavor, fake, lambda bot: bot.edit_text(message, text="Expired", fallback="send"))
    assert fake.calls()[1] == ("sendMessage", {"chat_id": 384719265, "text": "Expired"})
    assert isinstance(result, t.Message)


def test_fallback_gets_the_bot_defaults(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted(NOT_FOUND, "send_message.json")
    _run(flavor, fake, lambda bot: bot.edit_text(message, text="<b>Hi</b>", fallback="send"), parse_mode="HTML")
    assert fake.calls()[1] == ("sendMessage", {"chat_id": 384719265, "text": "<b>Hi</b>", "parse_mode": "HTML"})


@pytest.mark.parametrize("answer", [NOT_FOUND, CANT_BE_EDITED])
def test_no_fallback_without_the_argument(flavor: Flavor, answer: str) -> None:
    message = _callback_message()
    fake = Scripted(answer)
    with pytest.raises((MessageToEditNotFound, MessageCantBeEdited)):
        _run(flavor, fake, lambda bot: bot.edit_text(message, text="Hi"))
    assert len(fake.requests) == 1


def test_fallback_not_for_other_errors(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted("error_chat_not_found.json")
    with pytest.raises(ChatNotFound):
        _run(flavor, fake, lambda bot: bot.edit_text(message, text="Hi", fallback="send"))
    assert len(fake.requests) == 1


def test_fallback_with_not_modified_still_returns_the_message(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted(NOT_MODIFIED)
    assert _run(flavor, fake, lambda bot: bot.edit_text(message, text="Hi", fallback="send")) is message
    assert len(fake.requests) == 1


def test_fallback_works_with_safe_edits_off(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted(NOT_FOUND, "send_message.json")
    result = _run(flavor, fake, lambda bot: bot.edit_text(message, text="Hi", fallback="send"), safe_edits=False)
    assert isinstance(result, t.Message)
    assert [method for method, _ in fake.calls()] == ["editMessageText", "sendMessage"]


def test_fallback_error_is_raised(flavor: Flavor) -> None:
    message = _callback_message()
    fake = Scripted(NOT_FOUND, "error_chat_not_found.json")
    with pytest.raises(ChatNotFound):
        _run(flavor, fake, lambda bot: bot.edit_text(message, text="Hi", fallback="send"))
    assert len(fake.requests) == 2


@pytest.mark.parametrize(
    ("kwargs", "match"),
    [
        ({"text": "Hi", "fallback": "reply"}, "fallback must be 'send' or None, not 'reply'"),
        ({"text": "Hi", "fallback": True}, "fallback must be 'send' or None, not True"),
        ({"rich_message": object(), "fallback": "send"}, "fallback='send' needs text"),
        ({"text": "Hi", "rich_message": object(), "fallback": "send"}, "cannot pass rich_message to send_message"),
    ],
)
def test_fallback_arguments_checked_before_sending(flavor: Flavor, kwargs: dict[str, Any], match: str) -> None:
    message = _callback_message()
    fake = Scripted()
    with pytest.raises(ValueError, match=match):
        _run(flavor, fake, lambda bot: bot.edit_text(message, **kwargs))
    assert fake.requests == []


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
@pytest.mark.parametrize("shortcut", ["edit_caption", "edit_media", "edit_reply_markup"])
def test_fallback_only_on_edit_text(bot_class: type[Bot] | type[AsyncBot], shortcut: str) -> None:
    assert "fallback" not in inspect.signature(getattr(bot_class, shortcut)).parameters
    assert "fallback" in inspect.signature(bot_class.edit_text).parameters
