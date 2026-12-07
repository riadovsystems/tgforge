"""Bot defaults (DEC-084): ``parse_mode``, ``link_preview``, ``link_preview_options``, ``protect_content`` and
``disable_notification`` given once to the bot, checked in the request bodies of both bots."""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from codegen.generator import GenerationError, defaults_plan
from codegen.spec import Primitive, decode
from conftest import RESPONSES, TOKEN, FakeUpload, Flavor

from tgforge._generated import types as t
from tgforge._generated.methods import DEFAULTABLE, DEFAULTABLE_FIELDS, PARSE_MODE_ENTITIES
from tgforge.bot import AsyncBot, Bot
from tgforge.input_file import InputFile

SPEC = decode((Path(__file__).parents[1] / "spec" / "bot_api.json").read_bytes())
UPDATES = Path(__file__).parent / "fixtures" / "updates"
CHAT_ID = 384719265
BOLD = t.MessageEntity(type="bold", offset=0, length=5)
PREVIEW = t.LinkPreviewOptions(url="https://example.com/track/17", prefer_small_media=True)


class Recorder:
    """Answers every request with a recorded JSON file and keeps the JSON bodies."""

    def __init__(self, answer: str = "send_message.json") -> None:
        self.answer = answer
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        body = (RESPONSES / self.answer).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    def body(self, method: str) -> dict[str, Any]:
        assert len(self.requests) == 1
        request = self.requests[0]
        assert str(request.url) == f"https://api.telegram.org/bot{TOKEN}/{method}"
        assert request.headers["content-type"] == "application/json"
        return json.loads(request.content)


def _send(flavor: Flavor, call: Any, answer: str = "send_message.json", **defaults: Any) -> Recorder:
    recorder = Recorder(answer)
    flavor.run_one(recorder, call, **defaults)
    return recorder


def _message() -> t.Message:
    update = msgspec.json.decode((UPDATES / "message_private.json").read_bytes(), type=t.Update, dec_hook=t.dec_hook)
    assert update.message is not None
    return update.message


def _inline_query() -> t.InlineQuery:
    update = msgspec.json.decode((UPDATES / "inline_query.json").read_bytes(), type=t.Update, dec_hook=t.dec_hook)
    assert update.inline_query is not None
    return update.inline_query


# --- options ------------------------------------------------------------------------------------------------------

OPTIONS = ("parse_mode", "link_preview", "link_preview_options", "protect_content", "disable_notification")


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
def test_options_are_keyword_only_and_none_by_default(bot_class: type[Bot] | type[AsyncBot]) -> None:
    parameters = inspect.signature(bot_class.__init__).parameters
    for name in OPTIONS:
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY
        assert parameters[name].default is None


def test_link_preview_and_link_preview_options_together_rejected(flavor: Flavor) -> None:
    with pytest.raises(ValueError, match="either link_preview= or link_preview_options=, not both"):
        flavor.make(link_preview=False, link_preview_options=PREVIEW)


@pytest.mark.parametrize(
    ("option", "value"),
    [
        ("parse_mode", 1),
        ("link_preview", "no"),
        ("link_preview_options", {"is_disabled": True}),
        ("protect_content", 1),
        ("disable_notification", "yes"),
    ],
)
def test_wrong_option_types_rejected(flavor: Flavor, option: str, value: object) -> None:
    with pytest.raises(TypeError, match=f"{option}= must be"):
        flavor.make(**{option: value})


# --- top level ----------------------------------------------------------------------------------------------------

DEFAULTS = [
    ("parse_mode", "HTML", "parse_mode", "HTML"),
    ("link_preview_options", PREVIEW, "link_preview_options", {"url": PREVIEW.url, "prefer_small_media": True}),
    ("link_preview", False, "link_preview_options", {"is_disabled": True}),
    ("protect_content", True, "protect_content", True),
    ("disable_notification", True, "disable_notification", True),
    ("disable_notification", False, "disable_notification", False),
]


@pytest.mark.parametrize(("option", "value", "wire", "sent"), DEFAULTS)
def test_each_default_with_and_without_a_value(flavor: Flavor, option: str, value: Any, wire: str, sent: Any) -> None:
    def send(bot: Any) -> Any:
        return bot.send_message("Order #17 is <b>ready</b>", chat_id=CHAT_ID)

    without = _send(flavor, send).body("sendMessage")
    assert wire not in without
    with_default = _send(flavor, send, **{option: value}).body("sendMessage")
    assert with_default == {**without, wire: sent}


def test_link_preview_true_sets_nothing(flavor: Flavor) -> None:
    body = _send(flavor, lambda bot: bot.send_message("x", chat_id=CHAT_ID), link_preview=True).body("sendMessage")
    assert "link_preview_options" not in body


def test_an_explicit_value_wins(flavor: Flavor) -> None:
    other = t.LinkPreviewOptions(is_disabled=False, url="https://example.com")
    body = _send(
        flavor,
        lambda bot: bot.send_message(
            "*x*",
            chat_id=CHAT_ID,
            parse_mode="MarkdownV2",
            link_preview_options=other,
            protect_content=False,
            disable_notification=False,
        ),
        parse_mode="HTML",
        link_preview=False,
        protect_content=True,
        disable_notification=True,
    ).body("sendMessage")
    assert body["parse_mode"] == "MarkdownV2"
    assert body["link_preview_options"] == {"is_disabled": False, "url": "https://example.com"}
    assert body["protect_content"] is False
    assert body["disable_notification"] is False


def test_empty_parse_mode_is_the_per_call_opt_out(flavor: Flavor) -> None:
    body = _send(flavor, lambda bot: bot.send_message("<b>", chat_id=CHAT_ID, parse_mode=""), parse_mode="HTML").body(
        "sendMessage"
    )
    assert body["parse_mode"] == ""


def test_entities_keep_the_default_parse_mode_out(flavor: Flavor) -> None:
    recorder = Recorder()
    flavor.run(
        recorder,
        lambda bot: bot.send_message("Ready", chat_id=CHAT_ID, entities=[BOLD]),
        lambda bot: bot.copy_message(
            CHAT_ID, from_chat_id=CHAT_ID, message_id=7, caption="Ready", caption_entities=[BOLD]
        ),
        parse_mode="HTML",
        protect_content=True,
    )
    for request in recorder.requests:
        body = json.loads(request.content)
        assert "parse_mode" not in body
        assert body["protect_content"] is True


def test_defaults_only_where_the_method_takes_them(flavor: Flavor) -> None:
    recorder = Recorder("true.json")
    flavor.run(
        recorder,
        lambda bot: bot.pin_chat_message(CHAT_ID, 7),
        lambda bot: bot.delete_message(CHAT_ID, 7),
        parse_mode="HTML",
        link_preview=False,
        protect_content=True,
        disable_notification=True,
    )
    pin, delete = (json.loads(request.content) for request in recorder.requests)
    assert pin == {"chat_id": CHAT_ID, "message_id": 7, "disable_notification": True}
    assert delete == {"chat_id": CHAT_ID, "message_id": 7}


def test_caption_of_an_upload(flavor: Flavor) -> None:
    fake = FakeUpload("send_photo.json")
    flavor.run_one(
        fake,
        lambda bot: bot.send_photo(InputFile(b"\x89PNG", filename="p.png"), chat_id=CHAT_ID, caption="<b>Parcel</b>"),
        parse_mode="HTML",
        protect_content=True,
    )
    fields = fake.fields()
    assert fields["parse_mode"] == "HTML"
    assert fields["protect_content"] == "true"


# --- nested structs -----------------------------------------------------------------------------------------------


def test_send_media_group_captions(flavor: Flavor) -> None:
    first = t.InputMediaPhoto(media="AgACAgIAAxkDAAIQ", caption="<b>Front</b>", has_spoiler=True)
    second = t.InputMediaPhoto(media="AgACAgIAAxkDAAIR", caption="Back", caption_entities=[BOLD])
    body = _send(
        flavor,
        lambda bot: bot.send_media_group(CHAT_ID, [first, second]),
        "send_media_group.json",
        parse_mode="HTML",
        protect_content=True,
    ).body("sendMediaGroup")
    assert body["media"] == [
        {
            "type": "photo",
            "media": "AgACAgIAAxkDAAIQ",
            "caption": "<b>Front</b>",
            "parse_mode": "HTML",
            "has_spoiler": True,
        },
        {
            "type": "photo",
            "media": "AgACAgIAAxkDAAIR",
            "caption": "Back",
            "caption_entities": [{"type": "bold", "offset": 0, "length": 5}],
        },
    ]
    assert body["protect_content"] is True
    assert first.parse_mode is None  # the caller's struct is not changed


def test_media_group_without_defaults_is_unchanged(flavor: Flavor) -> None:
    media = [t.InputMediaPhoto(media="a", caption="x"), t.InputMediaPhoto(media="b")]
    plain = _send(flavor, lambda bot: bot.send_media_group(CHAT_ID, media), "send_media_group.json")
    defaulted = _send(
        flavor, lambda bot: bot.send_media_group(CHAT_ID, media), "send_media_group.json", protect_content=True
    )
    assert plain.requests[0].content == msgspec.json.encode({"chat_id": CHAT_ID, "media": media})
    assert json.loads(defaulted.requests[0].content) == {
        **json.loads(plain.requests[0].content),
        "protect_content": True,
    }


def test_nested_upload_keeps_its_attach_reference(flavor: Flavor) -> None:
    fake = FakeUpload("send_media_group.json")
    photo = InputFile(b"\x89PNG front", filename="front.png")
    flavor.run_one(
        fake,
        lambda bot: bot.send_media_group(CHAT_ID, [t.InputMediaPhoto(media=photo, caption="<i>a</i>")] * 2),
        parse_mode="HTML",
    )
    parts = fake.parts
    assert (
        json.loads(parts["media"].content)
        == [{"type": "photo", "media": "attach://file1", "caption": "<i>a</i>", "parse_mode": "HTML"}] * 2
    )
    assert parts["file1"].content == b"\x89PNG front"


def test_answer_inline_with_input_text_message_content(flavor: Flavor) -> None:
    query = _inline_query()
    article = t.InlineQueryResultArticle(
        id="1", title="Order #17", input_message_content=t.InputTextMessageContent(message_text="<b>#17</b>")
    )
    photo = t.InlineQueryResultPhoto(id="2", photo_url="https://e.com/p.jpg", thumbnail_url="https://e.com/t.jpg")
    body = _send(
        flavor,
        lambda bot: bot.answer_inline(query, [article, photo]),
        "true.json",
        parse_mode="HTML",
        link_preview=False,
    ).body("answerInlineQuery")
    assert body["results"] == [
        {
            "type": "article",
            "id": "1",
            "title": "Order #17",
            "input_message_content": {
                "message_text": "<b>#17</b>",
                "parse_mode": "HTML",
                "link_preview_options": {"is_disabled": True},
            },
        },
        {
            "type": "photo",
            "id": "2",
            "photo_url": "https://e.com/p.jpg",
            "thumbnail_url": "https://e.com/t.jpg",
            "parse_mode": "HTML",
        },
    ]
    assert article.input_message_content == t.InputTextMessageContent(message_text="<b>#17</b>")


# --- shortcuts and call() -----------------------------------------------------------------------------------------


def test_edit_text_shortcut(flavor: Flavor) -> None:
    message = _message()
    body = _send(
        flavor,
        lambda bot: bot.edit_text(message, text="<b>Shipped</b>"),
        "edit_message_text_message.json",
        parse_mode="HTML",
        link_preview=False,
        protect_content=True,
    ).body("editMessageText")
    assert body == {
        "chat_id": message.chat.id,
        "message_id": message.message_id,
        "text": "<b>Shipped</b>",
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }


def test_call_gets_the_defaults(flavor: Flavor) -> None:
    recorder = Recorder()
    flavor.run(
        recorder,
        lambda bot: bot.call("sendMessage", chat_id=CHAT_ID, text="<b>Hi</b>"),
        lambda bot: bot.call(
            "sendMessage", chat_id=CHAT_ID, text="Hi", entities=[{"type": "bold", "offset": 0, "length": 2}]
        ),
        lambda bot: bot.call("scheduleBroadcastDraft", chat_ids=[CHAT_ID], text="Sale"),
        parse_mode="HTML",
        disable_notification=True,
    )
    first, second, unknown = (json.loads(request.content) for request in recorder.requests)
    assert first == {"chat_id": CHAT_ID, "text": "<b>Hi</b>", "parse_mode": "HTML", "disable_notification": True}
    assert "parse_mode" not in second
    assert second["disable_notification"] is True
    assert unknown == {"chat_ids": [CHAT_ID], "text": "Sale"}


# --- generated tables ---------------------------------------------------------------------------------------------


def test_tables_follow_the_spec() -> None:
    assert DEFAULTABLE["sendMessage"] == (
        "parse_mode",
        "link_preview_options",
        "disable_notification",
        "protect_content",
    )
    assert DEFAULTABLE["pinChatMessage"] == ("disable_notification",)
    assert "deleteMessage" not in DEFAULTABLE
    assert DEFAULTABLE_FIELDS["InputTextMessageContent"] == ("parse_mode", "link_preview_options")
    assert DEFAULTABLE_FIELDS["InputMediaPhoto"] == ("parse_mode",)
    assert "Message" not in DEFAULTABLE_FIELDS  # received, never sent
    assert PARSE_MODE_ENTITIES["sendMessage"] == "entities"
    assert PARSE_MODE_ENTITIES["InputMediaPhoto"] == "caption_entities"
    assert PARSE_MODE_ENTITIES["InputChecklist"] == "title_entities"
    for name in DEFAULTABLE_FIELDS:
        assert isinstance(getattr(t, name), type)


def _without(method: str, parameter: str, replacement: Any = None) -> Any:
    def changed(m: Any) -> Any:
        if m.name != method:
            return m
        params = [
            msgspec.structs.replace(p, type=replacement) if replacement is not None and p.name == parameter else p
            for p in m.parameters
            if replacement is not None or p.name != parameter
        ]
        return msgspec.structs.replace(m, parameters=params)

    return msgspec.structs.replace(SPEC, methods=[changed(m) for m in SPEC.methods])


@pytest.mark.parametrize("parameter", ["parse_mode", "link_preview_options", "protect_content", "disable_notification"])
def test_a_renamed_parameter_fails_generation(parameter: str) -> None:
    with pytest.raises(GenerationError, match=f"sendMessage.{parameter}: the bot default"):
        defaults_plan(_without("sendMessage", parameter))


def test_a_wrong_type_fails_generation() -> None:
    with pytest.raises(GenerationError, match="sendPhoto.protect_content: a bot default expects"):
        defaults_plan(_without("sendPhoto", "protect_content", Primitive(name="String")))


def test_parse_mode_without_its_entities_field_fails_generation() -> None:
    with pytest.raises(GenerationError, match="sendPhoto: parse_mode needs exactly one entities field"):
        defaults_plan(_without("sendPhoto", "caption_entities"))
