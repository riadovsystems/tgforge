"""Tests for the escape hatch ``call()`` of ``Bot`` and ``AsyncBot`` (DEC-028) over a fake HTTP layer."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import httpx
import pytest
from conftest import TOKEN, FakeUpload, Flavor

from tgforge._async.bot import AsyncBotBase
from tgforge._generated.errors import ChatNotFound
from tgforge._generated.methods import AsyncMethods, Methods
from tgforge._generated.types import InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto, Message
from tgforge._sync.bot import BotBase
from tgforge.bot import AsyncBot, Bot
from tgforge.input_file import InputFile

SPEC = Path(__file__).parents[1] / "spec" / "bot_api.json"
PHOTO = b"\x89PNG\r\n\x1a\n parcel photo \x00\xff"
FILE_ID = "AgACAgIAAxkDAAIQDWc0aX5v1Qp8sT2kHf3nYb7uRjLmAAJx5DEbQ2mJSZr0aQAB"
KEYBOARD = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Track", callback_data="track:17")]])


def test_method_not_in_the_spec(flavor: Flavor) -> None:
    fake = FakeUpload("call_new_method.json")
    result = flavor.run_one(
        fake,
        lambda bot: bot.call(
            "scheduleBroadcastDraft", chat_ids=[384719265, -1002233445566], text="Sale", reply_markup=KEYBOARD, at=None
        ),
    )
    assert result == {"draft_id": 52, "status": "scheduled", "chat_ids": [384719265, -1002233445566]}
    request = fake.requests[0]
    assert str(request.url) == f"https://api.telegram.org/bot{TOKEN}/scheduleBroadcastDraft"
    assert request.headers["content-type"] == "application/json"
    assert request.content == (
        b'{"chat_ids":[384719265,-1002233445566],"text":"Sale",'
        b'"reply_markup":{"inline_keyboard":[[{"text":"Track","callback_data":"track:17"}]]}}'
    )


def test_known_method_sends_the_same_request_as_its_generated_twin(flavor: Flavor) -> None:
    generated, raw = FakeUpload("send_message.json"), FakeUpload("send_message.json")
    message = flavor.run_one(generated, lambda bot: bot.send_message(384719265, "Order #17", reply_markup=KEYBOARD))
    result = flavor.run_one(
        raw,
        lambda bot: bot.call(
            "sendMessage", chat_id=384719265, text="Order #17", reply_markup=KEYBOARD, parse_mode=None
        ),
    )
    assert raw.requests[0].url == generated.requests[0].url
    assert raw.requests[0].headers["content-type"] == generated.requests[0].headers["content-type"]
    assert raw.requests[0].content == generated.requests[0].content
    assert isinstance(message, Message)
    assert isinstance(result, dict)
    assert result["message_id"] == message.message_id
    assert message.from_user is not None
    assert result["from"]["username"] == message.from_user.username


def test_top_level_upload(flavor: Flavor) -> None:
    generated, raw = FakeUpload("send_photo.json"), FakeUpload("send_photo.json")
    flavor.run_one(
        generated,
        lambda bot: bot.send_photo(384719265, InputFile(PHOTO, filename="parcel.png"), reply_markup=KEYBOARD),
    )
    flavor.run_one(
        raw,
        lambda bot: bot.call(
            "sendPhoto", chat_id=384719265, photo=InputFile(PHOTO, filename="parcel.png"), reply_markup=KEYBOARD
        ),
    )
    assert raw.parts == generated.parts
    assert raw.parts["photo"].content == PHOTO
    assert json.loads(raw.fields()["reply_markup"]) == {
        "inline_keyboard": [[{"text": "Track", "callback_data": "track:17"}]]
    }


def test_nested_upload_uses_attach(flavor: Flavor) -> None:
    fake = FakeUpload("send_media_group.json")
    result = flavor.run_one(
        fake,
        lambda bot: bot.call(
            "sendMediaGroup",
            chat_id=384719265,
            media=[InputMediaPhoto(media=InputFile(PHOTO, filename="front.png")), InputMediaPhoto(media=FILE_ID)],
        ),
    )
    assert isinstance(result, list)
    assert fake.parts["file1"].content == PHOTO
    assert json.loads(fake.fields()["media"]) == [
        {"type": "photo", "media": "attach://file1"},
        {"type": "photo", "media": FILE_ID},
    ]


def test_error_answer(flavor: Flavor) -> None:
    body = (Path(__file__).parent / "fixtures" / "responses" / "error_chat_not_found.json").read_bytes()

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, content=body, headers={"Content-Type": "application/json"})

    with pytest.raises(ChatNotFound) as info:
        flavor.run_one(answer, lambda bot: bot.call("sendMessage", chat_id=1, text="Hi"))
    assert TOKEN not in str(info.value)


def test_a_parameter_may_be_named_method(flavor: Flavor) -> None:
    fake = FakeUpload("call_new_method.json")
    flavor.run_one(fake, lambda bot: bot.call("setPaymentDefaults", method="card"))
    assert fake.requests[0].url.path.endswith("/setPaymentDefaults")
    assert fake.requests[0].content == b'{"method":"card"}'


@pytest.mark.parametrize(
    "name", ["", "send_message/../getMe", "getMe?offset=1", "get Me", "sendMessage\n", "ѕendMessage"]
)
def test_bad_method_name(flavor: Flavor, name: str) -> None:
    def no_request(request: httpx.Request) -> httpx.Response:
        raise AssertionError("nothing should be sent")

    with pytest.raises(ValueError, match="not a Bot API method name"):
        flavor.run_one(no_request, lambda bot: bot.call(name))


def test_call_does_not_shadow_a_bot_api_method() -> None:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    wire_names = {method["name"] for method in spec["methods"]}
    assert "call" not in wire_names
    assert "call" not in vars(AsyncMethods) and "call" not in vars(Methods)
    assert "call" in vars(AsyncBotBase) and "call" in vars(BotBase)  # the request core (DEC-180)
    assert inspect.iscoroutinefunction(AsyncBot.call) and not inspect.iscoroutinefunction(Bot.call)
    method_param = inspect.signature(AsyncBot.call).parameters["method"]
    assert method_param.kind is inspect.Parameter.POSITIONAL_ONLY
    assert inspect.signature(AsyncBot.call) == inspect.signature(Bot.call)
