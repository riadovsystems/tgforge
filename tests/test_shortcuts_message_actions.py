"""Request bodies of the forward, copy, pin, unpin and react shortcuts (DEC-040) over the fake HTTP layer, both bots."""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import RESPONSES, TOKEN, Flavor

from tgforge._generated import types as t
from tgforge.bot import AsyncBot, Bot

UPDATES = Path(__file__).parent / "fixtures" / "updates"
SUPPORT_CHAT = -1002387461920


class FakeTelegram:
    """Answers every request with a recorded JSON file and keeps the requests."""

    def __init__(self, answer: str) -> None:
        self.answer = answer
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        body = (RESPONSES / self.answer).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    def body(self, method: str) -> dict[str, Any]:
        assert len(self.requests) == 1
        request = self.requests[0]
        assert str(request.url) == f"https://api.telegram.org/bot{TOKEN}/{method}"
        assert request.headers["content-type"] == "application/json"
        return json.loads(request.content)


def _update(name: str) -> t.Update:
    return msgspec.json.decode((UPDATES / name).read_bytes(), type=t.Update, dec_hook=t.dec_hook)


def _message(name: str) -> t.Message:
    message = _update(name).message
    assert message is not None
    return message


def _business_message() -> t.Message:
    message = _update("business_message.json").business_message
    assert message is not None
    return message


def _inaccessible_message() -> t.InaccessibleMessage:
    callback_query = _update("inaccessible_message.json").callback_query
    assert callback_query is not None
    assert isinstance(callback_query.message, t.InaccessibleMessage)
    return callback_query.message


def _call(flavor: Flavor, answer: str, call: Any) -> tuple[Any, FakeTelegram]:
    fake = FakeTelegram(answer)
    return flavor.run_one(fake, call), fake


def test_forward_into_a_forum_topic(flavor: Flavor) -> None:
    """The source is the message; the destination chat is positional, its topic keyword-only (not taken from it)."""
    message = _message("message_private.json")
    result, fake = _call(
        flavor,
        "forward_message.json",
        lambda bot: bot.forward(message, SUPPORT_CHAT, message_thread_id=9021, disable_notification=True),
    )
    assert fake.body("forwardMessage") == {
        "chat_id": SUPPORT_CHAT,
        "from_chat_id": 384719265,
        "message_id": 412,
        "message_thread_id": 9021,
        "disable_notification": True,
    }
    assert isinstance(result, t.Message)
    assert isinstance(result.forward_origin, t.MessageOriginUser)


def test_forward_from_a_topic_does_not_carry_the_topic(flavor: Flavor) -> None:
    message = _message("message_forum_topic.json")
    _, fake = _call(flavor, "forward_message.json", lambda bot: bot.forward(message, "@tgforge_archive"))
    expected = {"chat_id": "@tgforge_archive", "from_chat_id": SUPPORT_CHAT, "message_id": 9137}
    assert fake.body("forwardMessage") == expected


def test_copy_with_a_new_caption_and_keyboard(flavor: Flavor) -> None:
    message = _message("message_private.json")
    markup = t.InlineKeyboardMarkup(inline_keyboard=[[t.InlineKeyboardButton(text="Answer", callback_data="ans:412")]])
    result, fake = _call(
        flavor,
        "copy_message.json",
        lambda bot: bot.copy(message, SUPPORT_CHAT, caption="<b>Taras</b>", parse_mode="HTML", reply_markup=markup),
    )
    assert fake.body("copyMessage") == {
        "chat_id": SUPPORT_CHAT,
        "from_chat_id": 384719265,
        "message_id": 412,
        "caption": "<b>Taras</b>",
        "parse_mode": "HTML",
        "reply_markup": {"inline_keyboard": [[{"text": "Answer", "callback_data": "ans:412"}]]},
    }
    assert result == t.MessageId(message_id=9153)


def test_copy_of_an_inaccessible_message(flavor: Flavor) -> None:
    message = _inaccessible_message()
    _, fake = _call(flavor, "copy_message.json", lambda bot: bot.copy(message, 384719265))
    assert fake.body("copyMessage") == {"chat_id": 384719265, "from_chat_id": 384719265, "message_id": 4107}


def test_pin(flavor: Flavor) -> None:
    message = _message("message_forum_topic.json")
    result, fake = _call(flavor, "true.json", lambda bot: bot.pin(message, disable_notification=True))
    assert fake.body("pinChatMessage") == {"chat_id": SUPPORT_CHAT, "message_id": 9137, "disable_notification": True}
    assert result is True


def test_pin_of_a_business_message_goes_through_its_connection(flavor: Flavor) -> None:
    _, fake = _call(flavor, "true.json", lambda bot: bot.pin(_business_message()))
    assert fake.body("pinChatMessage") == {
        "business_connection_id": "AbCdEfGh1234_-xyz",
        "chat_id": 705148233,
        "message_id": 77,
    }


@pytest.mark.parametrize("business", [False, True])
def test_unpin_names_the_message(flavor: Flavor, business: bool) -> None:
    """``message_id`` is always sent, so the given message is unpinned, never just the latest pinned one."""
    message = _business_message() if business else _message("message_private.json")
    result, fake = _call(flavor, "true.json", lambda bot: bot.unpin(message))
    expected: dict[str, Any] = {"chat_id": message.chat.id, "message_id": message.message_id}
    if business:
        expected["business_connection_id"] = "AbCdEfGh1234_-xyz"
    assert fake.body("unpinChatMessage") == expected
    assert result is True


def test_unpin_of_an_inaccessible_message(flavor: Flavor) -> None:
    _, fake = _call(flavor, "true.json", lambda bot: bot.unpin(_inaccessible_message()))
    assert fake.body("unpinChatMessage") == {"chat_id": 384719265, "message_id": 4107}


def test_react(flavor: Flavor) -> None:
    message = _message("message_private.json")
    result, fake = _call(
        flavor, "true.json", lambda bot: bot.react(message, reaction=[t.ReactionTypeEmoji(emoji="👍")], is_big=True)
    )
    assert fake.body("setMessageReaction") == {
        "chat_id": 384719265,
        "message_id": 412,
        "reaction": [{"type": "emoji", "emoji": "👍"}],
        "is_big": True,
    }
    assert result is True


def test_react_without_a_reaction_removes_it(flavor: Flavor) -> None:
    _, fake = _call(flavor, "true.json", lambda bot: bot.react(_message("message_private.json"), reaction=[]))
    assert fake.body("setMessageReaction") == {"chat_id": 384719265, "message_id": 412, "reaction": []}


def test_same_request_as_the_method(flavor: Flavor) -> None:
    message = _message("message_forum_topic.json")
    via_shortcut = FakeTelegram("copy_message.json")
    direct = FakeTelegram("copy_message.json")
    flavor.run_one(via_shortcut, lambda bot: bot.copy(message, 384719265, protect_content=True))
    flavor.run_one(
        direct,
        lambda bot: bot.copy_message(
            chat_id=384719265, from_chat_id=message.chat.id, message_id=message.message_id, protect_content=True
        ),
    )
    assert via_shortcut.requests[0].content == direct.requests[0].content


RETURNS = {
    "forward": "Message",
    "copy": "MessageId",
    "pin": "Literal[True]",
    "unpin": "Literal[True]",
    "react": "Literal[True]",
}


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
@pytest.mark.parametrize("shortcut", list(RETURNS))
def test_signature(bot_class: type[Bot] | type[AsyncBot], shortcut: str) -> None:
    """The message positional-only; ``chat_id`` (the destination) positional for forward / copy, ``reaction`` for
    react; the rest keyword-only; no source ids or business connection."""
    function = getattr(bot_class, shortcut)
    signature = inspect.signature(function)
    params = signature.parameters
    message = params["message"]
    assert message.kind is inspect.Parameter.POSITIONAL_ONLY
    assert message.annotation == "Message | InaccessibleMessage"
    assert not {"from_chat_id", "message_id", "business_connection_id"} & set(params)
    rest = list(params.values())[2:]
    if shortcut in {"forward", "copy"}:
        assert (rest[0].name, rest[0].kind) == ("chat_id", inspect.Parameter.POSITIONAL_OR_KEYWORD)
        rest = rest[1:]
    else:
        assert "chat_id" not in params
    if shortcut == "react":  # the content part of setMessageReaction (DEC-161)
        assert (rest[0].name, rest[0].kind) == ("reaction", inspect.Parameter.POSITIONAL_OR_KEYWORD)
        rest = rest[1:]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in rest)
    assert signature.return_annotation == RETURNS[shortcut]
    assert inspect.iscoroutinefunction(function) is (bot_class is AsyncBot)
