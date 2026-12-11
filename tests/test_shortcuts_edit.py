"""Request bodies of the edit and delete shortcuts (DEC-038) over the fake HTTP layer, both bots."""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import RESPONSES, TOKEN, FakeUpload, Flavor, Part

from tgforge._generated import types as t
from tgforge.bot import AsyncBot, Bot
from tgforge.input_file import InputFile

UPDATES = Path(__file__).parent / "fixtures" / "updates"
VIDEO = b"\x00\x00\x00\x18ftypmp42 fake unboxing video"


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


def _callback_message(name: str) -> t.Message | t.InaccessibleMessage:
    """``callback_query.message`` of a recorded update, as the handler gets it (``MaybeInaccessibleMessage``)."""
    callback_query = _update(name).callback_query
    assert callback_query is not None and callback_query.message is not None
    return callback_query.message


def _business_message() -> t.Message:
    message = _update("business_message.json").business_message
    assert message is not None
    return message


def _call(flavor: Flavor, answer: str, call: Any) -> tuple[Any, FakeTelegram]:
    fake = FakeTelegram(answer)
    return flavor.run_one(fake, call), fake


def test_edit_text_on_a_callback_message(flavor: Flavor) -> None:
    message = _callback_message("callback_query.json")
    assert isinstance(message, t.Message)
    result, fake = _call(
        flavor, "edit_message_text_message.json", lambda bot: bot.edit_text(message, text="Order #17 is on its way")
    )
    assert fake.body("editMessageText") == {"chat_id": 384719265, "message_id": 5830, "text": "Order #17 is on its way"}
    assert isinstance(result, t.Message)
    assert result.text == "Order #17 is on its way"


def test_edit_text_on_an_inaccessible_callback_message(flavor: Flavor) -> None:
    message = _callback_message("inaccessible_message.json")
    assert isinstance(message, t.InaccessibleMessage)
    result, fake = _call(
        flavor, "edit_message_text_true.json", lambda bot: bot.edit_text(message, text="Expired", parse_mode="HTML")
    )
    assert fake.body("editMessageText") == {
        "chat_id": 384719265,
        "message_id": 4107,
        "text": "Expired",
        "parse_mode": "HTML",
    }
    assert result is True


def test_edit_caption(flavor: Flavor) -> None:
    message = _callback_message("callback_query.json")
    result, fake = _call(
        flavor, "edit_message_media.json", lambda bot: bot.edit_caption(message, caption="Order #17: unboxing")
    )
    expected = {"chat_id": 384719265, "message_id": 5830, "caption": "Order #17: unboxing"}
    assert fake.body("editMessageCaption") == expected
    assert isinstance(result, t.Message)


def test_edit_reply_markup_with_an_inline_keyboard(flavor: Flavor) -> None:
    message = _callback_message("callback_query.json")
    markup = t.InlineKeyboardMarkup(
        inline_keyboard=[[t.InlineKeyboardButton(text="Track", url="https://example.com/orders/42")]]
    )
    result, fake = _call(
        flavor, "edit_message_text_message.json", lambda bot: bot.edit_reply_markup(message, reply_markup=markup)
    )
    assert fake.body("editMessageReplyMarkup") == {
        "chat_id": 384719265,
        "message_id": 5830,
        "reply_markup": {"inline_keyboard": [[{"text": "Track", "url": "https://example.com/orders/42"}]]},
    }
    assert isinstance(result, t.Message)


def test_edit_media_with_a_local_file(flavor: Flavor, tmp_path: Path) -> None:
    video = tmp_path / "unboxing.mp4"
    video.write_bytes(VIDEO)
    message = _callback_message("callback_query.json")
    fake = FakeUpload("edit_message_media.json")
    result = flavor.run_one(
        fake,
        lambda bot: bot.edit_media(message, t.InputMediaVideo(media=InputFile(video), caption="Order #17: unboxing")),
    )
    assert isinstance(result, t.Message)
    assert str(fake.requests[0].url) == f"https://api.telegram.org/bot{TOKEN}/editMessageMedia"
    assert fake.parts["file1"] == Part("unboxing.mp4", "video/mp4", VIDEO)
    fields = fake.fields()
    assert fields.keys() == {"chat_id", "message_id", "media"}
    assert (fields["chat_id"], fields["message_id"]) == ("384719265", "5830")
    assert json.loads(fields["media"]) == {"type": "video", "media": "attach://file1", "caption": "Order #17: unboxing"}


@pytest.mark.parametrize("update", ["callback_query.json", "inaccessible_message.json"])
def test_delete(flavor: Flavor, update: str) -> None:
    message = _callback_message(update)
    result, fake = _call(flavor, "edit_message_text_true.json", lambda bot: bot.delete(message))
    assert fake.body("deleteMessage") == {"chat_id": 384719265, "message_id": message.message_id}
    assert result is True


def test_business_message_edits_through_its_connection(flavor: Flavor) -> None:
    message = _business_message()
    _, fake = _call(flavor, "edit_message_text_message.json", lambda bot: bot.edit_text(message, text="Updated"))
    assert fake.body("editMessageText") == {
        "business_connection_id": "AbCdEfGh1234_-xyz",
        "chat_id": 705148233,
        "message_id": 77,
        "text": "Updated",
    }


def test_delete_of_a_business_message_has_no_connection(flavor: Flavor) -> None:
    """``deleteMessage`` takes no ``business_connection_id`` (business messages: ``deleteBusinessMessages``)."""
    _, fake = _call(flavor, "edit_message_text_true.json", lambda bot: bot.delete(_business_message()))
    assert fake.body("deleteMessage") == {"chat_id": 705148233, "message_id": 77}


def test_same_request_as_the_method(flavor: Flavor) -> None:
    message = _business_message()
    via_shortcut = FakeTelegram("edit_message_text_message.json")
    direct = FakeTelegram("edit_message_text_message.json")
    flavor.run_one(via_shortcut, lambda bot: bot.edit_text(message, text="Hi", parse_mode="HTML"))
    flavor.run_one(
        direct,
        lambda bot: bot.edit_message_text(
            business_connection_id=message.business_connection_id,
            chat_id=message.chat.id,
            message_id=message.message_id,
            text="Hi",
            parse_mode="HTML",
        ),
    )
    assert via_shortcut.requests[0].content == direct.requests[0].content


EDITS = ["edit_text", "edit_caption", "edit_media", "edit_reply_markup"]


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
@pytest.mark.parametrize("shortcut", [*EDITS, "delete"])
def test_signature(bot_class: type[Bot] | type[AsyncBot], shortcut: str) -> None:
    """The message positional-only (``Message | InaccessibleMessage``); no chat / message ids, no inline_message_id;
    the content part positional as in the method (``media``, ``text``, ``caption``, ``reply_markup``; DEC-161,
    DEC-173), the rest keyword-only."""
    function = getattr(bot_class, shortcut)
    params = inspect.signature(function).parameters
    message = params["message"]
    assert message.kind is inspect.Parameter.POSITIONAL_ONLY
    assert message.annotation == "Message | InaccessibleMessage"
    assert not {"chat_id", "message_id", "inline_message_id", "business_connection_id"} & set(params)
    rest = list(params.values())[2:]
    content = {
        "edit_text": "text",
        "edit_caption": "caption",
        "edit_media": "media",
        "edit_reply_markup": "reply_markup",
    }
    if shortcut in content:
        assert (rest[0].name, rest[0].kind) == (content[shortcut], inspect.Parameter.POSITIONAL_OR_KEYWORD)
        rest = rest[1:]
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in rest)
    if shortcut == "edit_text":
        # DEC-086: the last parameter, off unless passed
        assert rest[-1].name == "fallback"
        assert (rest[-1].annotation.replace("'", '"'), rest[-1].default) == ('Literal["send"] | None', None)
    else:
        assert "fallback" not in params
    returns = "Literal[True]" if shortcut == "delete" else "Message | Literal[True]"
    assert inspect.signature(function).return_annotation == returns
    assert inspect.iscoroutinefunction(function) is (bot_class is AsyncBot)
