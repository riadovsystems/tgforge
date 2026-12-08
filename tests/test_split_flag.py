"""``split=True`` on ``send_message``, the captioned ``send_<media>`` methods and ``reply_to`` / ``answer_to``
(DEC-088, DEC-106): the requests each call turns into, checked in the request bodies of both bots."""

from __future__ import annotations

import json
import re
import typing
from pathlib import Path
from typing import Any, Literal

import httpx
import msgspec
import pytest
from codegen.generator import SPLIT_PARAMETER, GenerationError, render, split_methods
from codegen.spec import Field, Primitive, decode
from conftest import RESPONSES, TOKEN, Flavor, run_pyright

from tgforge._generated import methods
from tgforge._generated import types as t
from tgforge._generated.errors import BotBlocked
from tgforge._generated.methods import SEND_MESSAGE_PARAMETERS, SPLITTABLE, AsyncMethods, Methods
from tgforge._split import utf16_length

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
UPDATES = Path(__file__).parent / "fixtures" / "updates"
CHAT_ID = 384719265
PHOTO = "AgACAgIAAxkDAAIQDWc0aX5v1Qp8sT2kHf3nYb7uRjLmAAJx5DEbQ2mJSZr0aQAC"
MARKUP = t.InlineKeyboardMarkup(inline_keyboard=[[t.InlineKeyboardButton(text="Track", callback_data="track:17")]])
REPLY = t.ReplyParameters(message_id=1024)

# Sentences of 50 characters with a space after each: paragraph-free text that cuts at sentence ends.
SENTENCE = "Order number seventeen was packed and handed over. "
HTML_SENTENCE = "Order <b>seventeen</b> was packed and handed over today. "


class Recorder:
    """Answers each request from the recorded fixture of its method (or a scripted answer) and keeps the bodies."""

    def __init__(self, *script: httpx.Response | None) -> None:
        self.script = list(script)
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        scripted = self.script.pop(0) if self.script else None
        if scripted is not None:
            return scripted
        name = "send_photo.json" if self.methods[-1] == "sendPhoto" else "send_message.json"
        return httpx.Response(200, content=(RESPONSES / name).read_bytes())

    @property
    def methods(self) -> list[str]:
        return [request.url.path.rsplit("/", 1)[-1] for request in self.requests]

    @property
    def bodies(self) -> list[dict[str, Any]]:
        return [json.loads(request.content) for request in self.requests]


def run(flavor: Flavor, call: Any, *script: httpx.Response | None, **bot_kwargs: Any) -> tuple[Any, Recorder]:
    recorder = Recorder(*script)
    result = flavor.run_one(recorder, call, **bot_kwargs)
    return result, recorder


def visible(markup: str) -> str:
    text = re.sub(r"<[^>]*>", "", markup)
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")


def balanced(markup: str) -> bool:
    stack: list[str] = []
    for slash, name in re.findall(r"<(/?)([a-z-]+)[^>]*>", markup):
        if not slash:
            stack.append(name)
        elif not stack or stack.pop() != name:
            return False
    return not stack


def _message(name: str = "message_private.json") -> t.Message:
    update = msgspec.json.decode((UPDATES / name).read_bytes(), type=t.Update, dec_hook=t.dec_hook)
    assert update.message is not None
    return update.message


# --- text ---------------------------------------------------------------------------------------------------------


def test_long_html_text_is_sent_in_three_balanced_parts(flavor: Flavor) -> None:
    text = HTML_SENTENCE * 180  # 9000 visible characters
    assert len(visible(text)) == 9000

    def call(bot: Any) -> Any:
        return bot.send_message(
            text, chat_id=CHAT_ID, parse_mode="HTML", reply_parameters=REPLY, reply_markup=MARKUP, split=True
        )

    result, recorder = run(flavor, call)
    assert recorder.methods == ["sendMessage"] * 3
    assert isinstance(result, list) and len(result) == 3
    assert all(isinstance(message, t.Message) for message in result)
    bodies = recorder.bodies
    for body in bodies:
        assert body["chat_id"] == CHAT_ID
        assert body["parse_mode"] == "HTML"
        assert balanced(body["text"])
        assert utf16_length(visible(body["text"])) <= 4096
    assert " ".join(visible(body["text"]) for body in bodies).split() == visible(text).split()
    assert [("reply_parameters" in body, "reply_markup" in body) for body in bodies] == [
        (True, False),
        (False, False),
        (False, True),
    ]
    assert bodies[0]["reply_parameters"] == {"message_id": 1024}


def test_short_text_is_one_unchanged_request_in_a_list(flavor: Flavor) -> None:
    def plain(bot: Any) -> Any:
        return bot.send_message("Order #17 is ready", chat_id=CHAT_ID, reply_markup=MARKUP)

    def split(bot: Any) -> Any:
        return bot.send_message("Order #17 is ready", chat_id=CHAT_ID, reply_markup=MARKUP, split=True)

    single, without = run(flavor, plain)
    listed, with_split = run(flavor, split)
    assert isinstance(single, t.Message)
    assert listed == [single]
    assert with_split.requests[0].content == without.requests[0].content


def test_plain_text_parts_and_carried_parameters(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        return bot.send_message(
            SENTENCE * 100,
            chat_id=CHAT_ID,
            message_thread_id=7,
            disable_notification=True,
            message_effect_id="5104841245755180586",
            link_preview_options=t.LinkPreviewOptions(is_disabled=True),
            split=True,
        )

    result, recorder = run(flavor, call)
    assert len(result) == 2
    first, second = recorder.bodies
    for body in (first, second):
        assert body["message_thread_id"] == 7
        assert body["disable_notification"] is True
        assert body["link_preview_options"] == {"is_disabled": True}
        assert "parse_mode" not in body
    assert first["message_effect_id"] == "5104841245755180586"
    assert "message_effect_id" not in second
    assert (first["text"] + " " + second["text"]).split() == (SENTENCE * 100).split()


def test_bot_default_html_splits_as_html(flavor: Flavor) -> None:
    text = "<i>" + HTML_SENTENCE * 100 + "</i>"

    def call(bot: Any) -> Any:
        return bot.send_message(text, chat_id=CHAT_ID, split=True)

    _, recorder = run(flavor, call, parse_mode="HTML")
    assert len(recorder.requests) == 2
    for body in recorder.bodies:
        assert body["parse_mode"] == "HTML"
        assert body["text"].startswith("<i>") and body["text"].endswith("</i>")
        assert balanced(body["text"])


def test_per_call_empty_parse_mode_splits_plain_despite_a_markdown_default(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        return bot.send_message(SENTENCE * 100, chat_id=CHAT_ID, parse_mode="", split=True)

    _, recorder = run(flavor, call, parse_mode="MarkdownV2")
    assert [body["parse_mode"] for body in recorder.bodies] == ["", ""]


@pytest.mark.parametrize(
    ("bot_kwargs", "call_kwargs"),
    [
        ({"parse_mode": "MarkdownV2"}, {}),
        ({"parse_mode": "Markdown"}, {}),
        ({}, {"parse_mode": "MarkdownV2"}),
        ({"parse_mode": "HTML"}, {"parse_mode": "markdown"}),
    ],
)
def test_markdown_is_rejected_before_anything_is_sent(
    flavor: Flavor, bot_kwargs: dict[str, Any], call_kwargs: dict[str, Any]
) -> None:
    def call(bot: Any) -> Any:
        return bot.send_message("short", chat_id=CHAT_ID, split=True, **call_kwargs)

    recorder = Recorder()
    with pytest.raises(ValueError, match="split=True splits plain text, HTML or entities="):
        flavor.run_one(recorder, call, **bot_kwargs)
    assert recorder.requests == []


def test_markdown_without_split_is_unchanged(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        return bot.send_message("*short*", chat_id=CHAT_ID)

    _, recorder = run(flavor, call, parse_mode="MarkdownV2")
    assert recorder.bodies[0]["parse_mode"] == "MarkdownV2"


def test_html_with_entities_rejected(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        entities = [t.MessageEntity(type="bold", offset=0, length=5)]
        return bot.send_message("short", chat_id=CHAT_ID, parse_mode="HTML", entities=entities, split=True)

    recorder = Recorder()
    with pytest.raises(ValueError, match="not both"):
        flavor.run_one(recorder, call)
    assert recorder.requests == []


def test_entities_are_split_and_keep_a_default_parse_mode_out(flavor: Flavor) -> None:
    text = SENTENCE * 100
    entities = [
        t.MessageEntity(type="bold", offset=0, length=5),
        t.MessageEntity(type="italic", offset=4000, length=200),
    ]

    def call(bot: Any) -> Any:
        return bot.send_message(text, chat_id=CHAT_ID, entities=entities, split=True)

    _, recorder = run(flavor, call, parse_mode="HTML")
    first, second = recorder.bodies
    assert "parse_mode" not in first and "parse_mode" not in second
    assert first["entities"][0] == {"type": "bold", "offset": 0, "length": 5}
    cut = len(first["text"]) + 1  # the space at the cut is dropped
    italic_first = [e for e in first["entities"] if e["type"] == "italic"]
    assert italic_first == [{"type": "italic", "offset": 4000, "length": len(first["text"]) - 4000}]
    assert second["entities"] == [{"type": "italic", "offset": 0, "length": 4200 - cut}]


def test_part_without_entities_sends_an_empty_list(flavor: Flavor) -> None:
    entities = [t.MessageEntity(type="bold", offset=0, length=5)]

    def call(bot: Any) -> Any:
        return bot.send_message(SENTENCE * 100, chat_id=CHAT_ID, entities=entities, split=True)

    _, recorder = run(flavor, call, parse_mode="HTML")
    second = recorder.bodies[1]
    assert second["entities"] == []
    assert "parse_mode" not in second


# --- captions -----------------------------------------------------------------------------------------------------


def test_long_caption_sends_the_photo_then_texts(flavor: Flavor) -> None:
    caption = HTML_SENTENCE * 50  # 2500 visible characters

    def call(bot: Any) -> Any:
        return bot.send_photo(
            PHOTO,
            chat_id=CHAT_ID,
            message_thread_id=7,
            caption=caption,
            parse_mode="HTML",
            show_caption_above_media=True,
            has_spoiler=True,
            reply_parameters=REPLY,
            reply_markup=MARKUP,
            split=True,
        )

    result, recorder = run(flavor, call)
    assert recorder.methods == ["sendPhoto", "sendMessage", "sendMessage"]
    assert [type(message) for message in result] == [t.Message] * 3
    assert result[0].photo is not None
    photo, *texts = recorder.bodies
    assert photo["photo"] == PHOTO
    assert utf16_length(visible(photo["caption"])) <= 1024
    assert photo["show_caption_above_media"] is True and photo["has_spoiler"] is True
    assert photo["reply_parameters"] == {"message_id": 1024}
    assert "reply_markup" not in photo
    for body in texts:
        assert set(body) == {"chat_id", "message_thread_id", "text", "parse_mode"} | (
            {"reply_markup"} if body is texts[-1] else set()
        )
        assert body["parse_mode"] == "HTML"
        assert utf16_length(visible(body["text"])) <= 1024
    assert texts[-1]["reply_markup"] == {"inline_keyboard": [[{"text": "Track", "callback_data": "track:17"}]]}
    joined = " ".join(visible(part) for part in [photo["caption"], *(body["text"] for body in texts)])
    assert joined.split() == visible(caption).split()


def test_caption_entities_go_to_entities_of_the_texts(flavor: Flavor) -> None:
    caption = SENTENCE * 30  # 1500 characters
    entities = [t.MessageEntity(type="bold", offset=1100, length=10)]

    def call(bot: Any) -> Any:
        return bot.send_photo(PHOTO, chat_id=CHAT_ID, caption=caption, caption_entities=entities, split=True)

    _, recorder = run(flavor, call)
    photo, text = recorder.bodies
    assert photo["caption_entities"] == []
    assert "entities" not in photo
    assert text["entities"] == [{"type": "bold", "offset": 1100 - len(photo["caption"]) - 1, "length": 10}]
    assert "caption_entities" not in text


def test_media_without_caption_is_one_request(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        return bot.send_photo(PHOTO, chat_id=CHAT_ID, reply_markup=MARKUP, split=True)

    result, recorder = run(flavor, call)
    assert recorder.methods == ["sendPhoto"]
    assert len(result) == 1
    assert "reply_markup" in recorder.bodies[0]


# --- shortcuts ----------------------------------------------------------------------------------------------------


def test_reply_to_with_split(flavor: Flavor) -> None:
    message = _message("message_forum_topic.json")

    def call(bot: Any) -> Any:
        return bot.reply_to(message, SENTENCE * 100, split=True)

    result, recorder = run(flavor, call)
    assert len(result) == 2
    first, second = recorder.bodies
    assert first["reply_parameters"] == {"message_id": message.message_id}
    assert "reply_parameters" not in second
    for body in (first, second):
        assert body["chat_id"] == message.chat.id
        assert body["message_thread_id"] == message.message_thread_id


def test_answer_to_without_split_returns_a_message(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        return bot.answer_to(_message(), "Ready")

    result, _ = run(flavor, call)
    assert isinstance(result, t.Message)


# --- failures, retries, the limiter --------------------------------------------------------------------------------


def test_failing_second_part_raises_after_the_first_was_sent(flavor: Flavor) -> None:
    blocked = httpx.Response(403, content=(RESPONSES / "error_bot_blocked.json").read_bytes())

    def call(bot: Any) -> Any:
        return bot.send_message(SENTENCE * 200, chat_id=CHAT_ID, split=True)

    recorder = Recorder(None, blocked)
    with pytest.raises(BotBlocked):
        flavor.run_one(recorder, call)
    assert len(recorder.requests) == 2  # the first part stays sent, the third is never tried


def test_flood_retry_applies_to_each_part(flavor: Flavor, retry_sleeps: list[float]) -> None:
    flood = httpx.Response(
        429, json={"ok": False, "error_code": 429, "description": "Too Many Requests", "parameters": {"retry_after": 4}}
    )

    def call(bot: Any) -> Any:
        return bot.send_message(SENTENCE * 100, chat_id=CHAT_ID, split=True)

    result, recorder = run(flavor, call, None, flood)
    assert len(result) == 2
    assert len(recorder.requests) == 3
    assert recorder.requests[1].content == recorder.requests[2].content
    assert retry_sleeps == [4.0]


def test_rate_limiter_paces_each_part(flavor: Flavor, retry_sleeps: list[float]) -> None:
    def call(bot: Any) -> Any:
        return bot.send_message(SENTENCE * 100, chat_id=CHAT_ID, split=True)

    run(flavor, call, rate_limit=True)
    assert len(retry_sleeps) == 1
    assert 0.5 < retry_sleeps[0] <= 1.0  # the second message into one chat waits for the per-chat second


# --- types and generation -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("mixin", [Methods, AsyncMethods])
@pytest.mark.parametrize("name", ["send_message", "send_photo", "send_paid_media", "reply_to", "answer_to"])
def test_overloads_type_split(mixin: type, name: str) -> None:
    overloads = typing.get_overloads(getattr(mixin, name))
    assert len(overloads) == 3
    hints = [typing.get_type_hints(overload, vars(methods)) for overload in overloads]
    assert [(hint[SPLIT_PARAMETER], hint["return"]) for hint in hints] == [
        (Literal[False], t.Message),
        (Literal[True], list[t.Message]),
        (bool, t.Message | list[t.Message]),  # pyright's bool expansion stops at its limit (DEC-123)
    ]
    assert typing.get_type_hints(getattr(mixin, name), vars(methods))["return"] == t.Message | list[t.Message]


def test_splittable_table() -> None:
    assert SPLITTABLE["sendMessage"] == ("text", "entities", 4096)
    assert SPLITTABLE["sendPhoto"] == ("caption", "caption_entities", 1024)
    assert "sendMediaGroup" not in SPLITTABLE  # captions inside the media, not top-level
    assert "copyMessage" not in SPLITTABLE  # not send…
    assert "postStory" not in SPLITTABLE  # returns a Story
    assert {name for name in SPLITTABLE} == {plan.method for plan in split_methods(SPEC)}
    sendable = next(m for m in SPEC.methods if m.name == "sendMessage")
    assert {item.name for item in sendable.parameters} == SEND_MESSAGE_PARAMETERS


def _with_parameter(method: str, item: Field) -> Any:
    methods_ = [
        m if m.name != method else msgspec.structs.replace(m, parameters=(*m.parameters, item)) for m in SPEC.methods
    ]
    return msgspec.structs.replace(SPEC, methods=tuple(methods_))


def test_a_bot_api_parameter_named_split_fails_generation() -> None:
    spec = _with_parameter(
        "sendPhoto", Field(name="split", type=Primitive(name="Boolean"), required=False, description="")
    )
    with pytest.raises(GenerationError, match="sendPhoto: split=True clashes with the Bot API parameter 'split'"):
        split_methods(spec)


def test_a_changed_limit_fails_generation() -> None:
    def changed(method: Any) -> Any:
        if method.name != "sendVoice":
            return method
        params = tuple(
            msgspec.structs.replace(p, description=p.description.replace("0-1024", "0-2048"))
            if p.name == "caption"
            else p
            for p in method.parameters
        )
        return msgspec.structs.replace(method, parameters=params)

    spec = msgspec.structs.replace(SPEC, methods=tuple(changed(m) for m in SPEC.methods))
    with pytest.raises(GenerationError, match="sendVoice: split=True: the description of caption no longer states"):
        render(spec)


def test_pyright_sees_message_or_list(tmp_path: Path) -> None:
    source = tmp_path / "check.py"
    source.write_text(
        "from typing import assert_type\n"
        "from tgforge import Bot, types\n"
        "def check(bot: Bot, message: types.Message) -> None:\n"
        "    assert_type(bot.send_message('x', chat_id=1), types.Message)\n"
        "    assert_type(bot.send_message('x', chat_id=1, split=True), list[types.Message])\n"
        "    assert_type(bot.reply_to(message, 'x', split=True), list[types.Message])\n"
        "    assert_type(bot.send_photo('id', chat_id=1, split=False), types.Message)\n"
        # A plain ``bool`` with every optional parameter passed as ``X | None``: pyright's bool expansion stops at
        # its limit here, so this needs the third ``split: bool`` overload (DEC-123).
        "def check_bool(\n"
        "    bot: Bot,\n"
        "    split: bool,\n"
        "    text: str | None,\n"
        "    number: int | None,\n"
        "    flag: bool | None,\n"
        "    ephemeral: types.EphemeralMessageParameters | None,\n"
        "    entities: list[types.MessageEntity] | None,\n"
        "    preview: types.LinkPreviewOptions | None,\n"
        "    suggested: types.SuggestedPostParameters | None,\n"
        "    reply: types.ReplyParameters | None,\n"
        "    markup: types.InlineKeyboardMarkup | types.ReplyKeyboardMarkup | types.ReplyKeyboardRemove\n"
        "    | types.ForceReply | None,\n"
        ") -> None:\n"
        "    sent = bot.send_message(\n"
        "        'x',\n"
        "        business_connection_id=text,\n"
        "        chat_id=1,\n"
        "        message_thread_id=number,\n"
        "        direct_messages_topic_id=number,\n"
        "        ephemeral_message_parameters=ephemeral,\n"
        "        parse_mode=text,\n"
        "        entities=entities,\n"
        "        link_preview_options=preview,\n"
        "        disable_notification=flag,\n"
        "        protect_content=flag,\n"
        "        allow_paid_broadcast=flag,\n"
        "        message_effect_id=text,\n"
        "        suggested_post_parameters=suggested,\n"
        "        reply_parameters=reply,\n"
        "        reply_markup=markup,\n"
        "        split=split,\n"
        "    )\n"
        "    assert_type(sent, types.Message | list[types.Message])\n",
        encoding="utf-8",
    )
    result = run_pyright(source)
    assert result.returncode == 0, result.stdout


def test_token_never_in_split_errors(flavor: Flavor) -> None:
    def call(bot: Any) -> Any:
        return bot.send_message("short", chat_id=CHAT_ID, parse_mode="MarkdownV2", split=True)

    with pytest.raises(ValueError) as caught:
        flavor.run_one(Recorder(), call)
    assert TOKEN not in str(caught.value)
