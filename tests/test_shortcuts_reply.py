"""Request bodies of the ``reply_to`` / ``answer_to`` shortcuts (DEC-037) over the fake HTTP layer, both bots."""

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


class FakeTelegram:
    """Answers every request with the recorded ``sendMessage`` result and keeps the requests."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        body = (RESPONSES / "send_message.json").read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    @property
    def body(self) -> dict[str, Any]:
        assert len(self.requests) == 1
        request = self.requests[0]
        assert str(request.url) == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        assert request.headers["content-type"] == "application/json"
        return json.loads(request.content)


def _message(name: str) -> t.Message:
    update = msgspec.json.decode((UPDATES / name).read_bytes(), type=t.Update, dec_hook=t.dec_hook)
    message = update.message or update.business_message
    assert isinstance(message, t.Message)
    return message


def _send(flavor: Flavor, shortcut: str, message: t.Message, *args: Any, **kwargs: Any) -> dict[str, Any]:
    fake = FakeTelegram()
    sent = flavor.run_one(fake, lambda bot: getattr(bot, shortcut)(message, *args, **kwargs))
    assert isinstance(sent, t.Message)
    assert sent.message_id == 4108
    return fake.body


def _expected(shortcut: str, message_id: int, **params: Any) -> dict[str, Any]:
    """``params`` plus ``reply_parameters`` quoting ``message_id`` for ``reply_to``."""
    if shortcut == "reply_to":
        params["reply_parameters"] = {"message_id": message_id}
    return params


SHORTCUTS = ["reply_to", "answer_to"]


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_private_chat(flavor: Flavor, shortcut: str) -> None:
    body = _send(flavor, shortcut, _message("message_private.json"), "Hello!")
    assert body == _expected(shortcut, 412, chat_id=384719265, text="Hello!")


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_forum_topic_message_stays_in_its_topic(flavor: Flavor, shortcut: str) -> None:
    message = _message("message_forum_topic.json")
    assert message.is_topic_message
    body = _send(flavor, shortcut, message, "Looking into it")
    assert body == _expected(shortcut, 9137, chat_id=-1002387461920, message_thread_id=9021, text="Looking into it")


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_reply_thread_of_a_non_forum_group_is_not_sent_as_a_topic(flavor: Flavor, shortcut: str) -> None:
    message = _message("message_reply_thread.json")
    assert message.message_thread_id == 5819
    assert message.is_topic_message is None
    body = _send(flavor, shortcut, message, "Thanks")
    assert body == _expected(shortcut, 5840, chat_id=-1002143658709, text="Thanks")
    assert "message_thread_id" not in body


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_business_message_goes_out_through_its_connection(flavor: Flavor, shortcut: str) -> None:
    body = _send(flavor, shortcut, _message("business_message.json"), "Yes, 10:00-16:00")
    assert body == _expected(
        shortcut, 77, business_connection_id="AbCdEfGh1234_-xyz", chat_id=705148233, text="Yes, 10:00-16:00"
    )


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_channel_direct_messages_topic(flavor: Flavor, shortcut: str) -> None:
    body = _send(flavor, shortcut, _message("message_direct_messages_topic.json"), "On Friday")
    assert body == _expected(
        shortcut, 318, chat_id=-1002594817362, direct_messages_topic_id=384719265, text="On Friday"
    )


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_hand_built_message(flavor: Flavor, shortcut: str) -> None:
    message = t.Message(message_id=5, date=0, chat=t.Chat(id=-100500, type="group"))
    body = _send(flavor, shortcut, message, text="Built by hand")
    assert body == _expected(shortcut, 5, chat_id=-100500, text="Built by hand")


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_parse_mode_and_reply_markup_pass_through(flavor: Flavor, shortcut: str) -> None:
    markup = t.InlineKeyboardMarkup(
        inline_keyboard=[[t.InlineKeyboardButton(text="Track", url="https://example.com/orders/17")]]
    )
    body = _send(
        flavor, shortcut, _message("message_private.json"), "<b>Order #17</b>", parse_mode="HTML", reply_markup=markup
    )
    assert body == _expected(
        shortcut,
        412,
        chat_id=384719265,
        text="<b>Order #17</b>",
        parse_mode="HTML",
        reply_markup={"inline_keyboard": [[{"text": "Track", "url": "https://example.com/orders/17"}]]},
    )


@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_same_request_as_send_message(flavor: Flavor, shortcut: str) -> None:
    """The shortcut sends the bytes of the equivalent direct ``send_message`` call."""
    message = _message("message_forum_topic.json")
    extra: dict[str, Any] = {}
    if shortcut == "reply_to":
        extra["reply_parameters"] = t.ReplyParameters(message_id=message.message_id)
    via_shortcut, direct = FakeTelegram(), FakeTelegram()
    flavor.run_one(via_shortcut, lambda bot: getattr(bot, shortcut)(message, "Hi", disable_notification=True))
    flavor.run_one(
        direct,
        lambda bot: bot.send_message(
            chat_id=message.chat.id,
            message_thread_id=message.message_thread_id,
            text="Hi",
            disable_notification=True,
            **extra,
        ),
    )
    assert via_shortcut.requests[0].content == direct.requests[0].content


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
@pytest.mark.parametrize("shortcut", SHORTCUTS)
def test_signature(bot_class: type[Bot] | type[AsyncBot], shortcut: str) -> None:
    """The message positional-only, ``text`` as in ``send_message``, the rest keyword-only; filled ones are gone."""
    params = inspect.signature(getattr(bot_class, shortcut)).parameters
    assert [(name, p.kind) for name, p in list(params.items())[:3]] == [
        ("self", inspect.Parameter.POSITIONAL_ONLY),
        ("message", inspect.Parameter.POSITIONAL_ONLY),
        ("text", inspect.Parameter.POSITIONAL_OR_KEYWORD),
    ]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in list(params.values())[3:])
    filled = {"chat_id", "message_thread_id", "direct_messages_topic_id", "business_connection_id"}
    assert not filled & set(params)
    assert ("reply_parameters" in params) is (shortcut == "answer_to")
    assert inspect.iscoroutinefunction(getattr(bot_class, shortcut)) is (bot_class is AsyncBot)
