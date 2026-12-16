"""Tests for ``codegen/overrides.py``: the ``spec/overrides.yaml`` schema and its validation errors."""

from __future__ import annotations

from pathlib import Path

import pytest
from codegen.generator import GenerationError, positional_parts
from codegen.overrides import (
    ErrorDef,
    FillSource,
    Overrides,
    OverridesError,
    PathFill,
    Shortcut,
    StructFill,
    decode,
    fills,
    load,
    targets,
)
from codegen.spec import decode as decode_spec

ROOT = Path(__file__).resolve().parents[1]
OVERRIDES = ROOT / "spec" / "overrides.yaml"


def _error(**changes: object) -> str:
    item = {"name": "ChatNotFound", "error_code": "400", "description": '"chat not found"', "hint": "Check it."}
    item.update({key: str(value) for key, value in changes.items()})
    lines = [f"    {key}: {value}" for key, value in item.items()]
    lines[0] = "  - " + lines[0].lstrip()
    return "\n".join(lines) + "\n"


def test_committed_file_decodes() -> None:
    overrides = load(OVERRIDES)
    assert overrides.errors
    names = [error.name for error in overrides.errors]
    assert {"ChatNotFound", "MessageNotModified", "BotBlocked"} <= set(names)


def test_minimal_file() -> None:
    assert decode(b"{}") == Overrides()
    assert decode("errors:\n" + _error()) == Overrides(
        errors=(ErrorDef(name="ChatNotFound", error_code=400, description="chat not found", hint="Check it."),)
    )


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("", "Expected `object`, got `null`"),
        ("errors: [", "did not find expected node content"),
        ("bogus: []\n", "unknown field `bogus`"),
        ("errors:\n" + _error(extra=1), "unknown field `extra` - at `$.errors[0]`"),
        ("errors:\n" + _error(error_code='"400"'), "Expected `int`, got `str` - at `$.errors[0].error_code`"),
        ("errors:\n  - name: ChatNotFound\n", "missing required field `error_code` - at `$.errors[0]`"),
        ("errors:\n" + _error(name="chat_not_found"), "errors[0] (chat_not_found): name must be a CamelCase"),
        ("errors:\n" + _error() + _error(), "errors[1] (ChatNotFound): duplicate name"),
        ("errors:\n" + _error(error_code=42), "error_code must be an HTTP status code, got 42"),
        ("errors:\n" + _error(description='"Chat not found"'), "description must be non-empty lower-case"),
        ("errors:\n" + _error(description='"chat  not found"'), "description must be non-empty lower-case"),
        ("errors:\n" + _error(description='""'), "description must be non-empty lower-case"),
        (
            "errors:\n" + _error() + _error(name="Other"),
            "errors[1] (Other): duplicate description 'chat not found' for error_code 400",
        ),
        ("errors:\n" + _error(also_descriptions='["Chat gone"]'), "description must be non-empty lower-case"),
        (
            "errors:\n" + _error(also_descriptions='["chat not found"]'),
            "errors[0] (ChatNotFound): duplicate description 'chat not found' for error_code 400",
        ),
        (
            "errors:\n" + _error() + _error(name="Other", description='"gone"', also_descriptions='["chat not found"]'),
            "errors[1] (Other): duplicate description 'chat not found' for error_code 400",
        ),
        ("errors:\n" + _error(hint='""'), "hint must be non-empty text on one line"),
        ("errors:\n" + _error(hint='"two\\nlines"'), "hint must be non-empty text on one line"),
    ],
)
def test_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode(content)
    assert message in str(caught.value)


def _hint(entry: str = '"animation must be non-empty"', **changes: object) -> str:
    item = {"entry": entry, "error_code": "400", "hint": "Pass the animation."}
    item.update({key: str(value) for key, value in changes.items()})
    lines = [f"    {key}: {value}" for key, value in item.items()]
    lines[0] = "  - " + lines[0].lstrip()
    return "\n".join(lines) + "\n"


def test_an_entry_names_its_catalogue_entry_instead_of_a_pattern() -> None:
    overrides = decode("errors:\n" + _error() + _hint() + _hint(error_code=403))
    hint = ErrorDef(entry="animation must be non-empty", error_code=400, hint="Pass the animation.")
    assert overrides.errors[1] == hint
    assert (overrides.errors[1].name, overrides.errors[1].description) == ("", "")
    assert [error.error_code for error in overrides.errors[1:]] == [400, 403]


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_hint(description='"x"'), "errors[0] (animation must be non-empty): give either entry or description"),
        (_hint(also_descriptions='["x"]'), "give either entry or description, not both"),
        (_error(parent="CantParseEntities"), "errors[0] (ChatNotFound): parent is given with entry only"),
        (_error(inside="CantParseA"), "errors[0] (ChatNotFound): inside is given with entry only"),
        (_hint(inside="CantParseA", name="CantParseB"), "inside is given with entry only, without name or parent"),
        (_hint(inside="CantParseA", parent="CantParseA"), "inside is given with entry only, without name or parent"),
        (_hint(name="animation_empty"), "errors[0] (animation_empty): name must be a CamelCase class name"),
        (_error() + _hint(name="ChatNotFound"), "errors[1] (ChatNotFound): duplicate name"),
        ("  - {error_code: 400, hint: Check it.}\n", "errors[0] (): name must be a CamelCase class name"),
        (_hint('"Animation must be non-empty"'), "entry must be non-empty lower-case text with single spaces"),
        (_hint('"animation  must be non-empty"'), "entry must be non-empty lower-case text with single spaces"),
        (_hint() + _hint(), "errors[1] (animation must be non-empty): entry 'animation must be non-empty' given twice"),
        (_hint(error_code=42), "error_code must be an HTTP status code, got 42"),
        (_hint(hint='""'), "hint must be non-empty text on one line"),
    ],
)
def test_entry_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode("errors:\n" + content)
    assert message in str(caught.value)


def test_an_entry_carries_its_kept_class_name() -> None:
    overrides = decode("errors:\n" + _hint(name="AnimationMustBeNonEmpty"))
    assert overrides.errors[0].name == "AnimationMustBeNonEmpty"
    assert overrides.errors[0].entry == "animation must be non-empty"


def test_a_shortcut_cannot_name_an_entry_hint() -> None:
    shortcut = _shortcut(method="editMessageText", ignore="[AnimationMustBeNonEmpty]")
    with pytest.raises(OverridesError, match="is not a name of the errors section"):
        decode("errors:\n" + _hint(name="AnimationMustBeNonEmpty") + shortcut)


def test_same_description_under_another_code_is_allowed() -> None:
    overrides = decode("errors:\n" + _error() + _error(name="Other", error_code=403))
    assert [error.error_code for error in overrides.errors] == [400, 403]


REPLY = """\
shortcuts:
  - name: reply_to
    method: sendMessage
    target: Message
    fill:
      chat_id: chat.id
      message_thread_id: {path: message_thread_id, if: is_topic_message}
      reply_parameters: {struct: ReplyParameters, fields: {message_id: message_id}}
    doc: Reply to a message in its chat.
"""


def _shortcut(**changes: str) -> str:
    item = {
        "name": "reply_to",
        "method": "sendMessage",
        "target": "Message",
        "fill": "{chat_id: chat.id}",
        "doc": "Reply to a message.",
    }
    item.update(changes)
    lines = [f"    {key}: {value}" for key, value in item.items()]
    lines[0] = "  - " + lines[0].lstrip()
    return "shortcuts:\n" + "\n".join(lines) + "\n"


def test_committed_file_shortcuts() -> None:
    assert [shortcut.name for shortcut in load(OVERRIDES).shortcuts] == [
        "reply_to",
        "answer_to",
        "edit_text",
        "edit_caption",
        "edit_media",
        "edit_reply_markup",
        "delete",
        "answer_callback",
        "answer_inline",
        "answer_shipping",
        "answer_pre_checkout",
        "answer_widget",
        "forward",
        "copy",
        "pin",
        "unpin",
        "react",
    ]


def test_shortcut_decodes() -> None:
    (shortcut,) = decode(REPLY).shortcuts
    assert shortcut == Shortcut(
        name="reply_to",
        method="sendMessage",
        target="Message",
        fill={
            "chat_id": "chat.id",
            "message_thread_id": FillSource(path="message_thread_id", if_="is_topic_message"),
            "reply_parameters": FillSource(struct="ReplyParameters", fields={"message_id": "message_id"}),
        },
        doc="Reply to a message in its chat.",
    )
    assert targets(shortcut) == ("Message",)
    assert fills(shortcut) == [
        ("chat_id", PathFill(("chat", "id"))),
        ("message_thread_id", PathFill(("message_thread_id",), ("is_topic_message",))),
        ("reply_parameters", StructFill("ReplyParameters", (("message_id", ("message_id",)),))),
    ]


def test_union_target_and_unguarded_mapping() -> None:
    content = _shortcut(target="[Message, InaccessibleMessage]", fill="{message_id: {path: message_id}}")
    (shortcut,) = decode(content).shortcuts
    assert targets(shortcut) == ("Message", "InaccessibleMessage")
    assert fills(shortcut) == [("message_id", PathFill(("message_id",)))]
    assert shortcut.omit == ()


def test_omit_decodes() -> None:
    (shortcut,) = decode(_shortcut(method="editMessageText", omit="[inline_message_id]")).shortcuts
    assert shortcut.omit == ("inline_message_id",)


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_shortcut(extra="1"), "unknown field `extra` - at `$.shortcuts[0]`"),
        (_shortcut(fill="{chat_id: {path: chat.id, iff: x}}"), "unknown field `iff`"),
        (_shortcut(target="{a: 1}"), "at `$.shortcuts[0].target`"),
        (_shortcut(name="replyTo"), "shortcuts[0] (replyTo): name must be a snake_case identifier"),
        (_shortcut(name="_reply"), "name must be a snake_case identifier"),
        (_shortcut(name="__init__"), "name must be a snake_case identifier"),
        (_shortcut(name="import"), "name must be a snake_case identifier"),
        (_shortcut() + _shortcut().removeprefix("shortcuts:\n"), "shortcuts[1] (reply_to): duplicate name"),
        (_shortcut(method="send_message"), "method must be a Bot API method name as in the docs"),
        (_shortcut(target="[]"), "target must name at least one type"),
        (_shortcut(target="message"), "target 'message' is not a Bot API type name"),
        (_shortcut(target="[Message, Message]"), "target lists a type twice"),
        (_shortcut(fill="{}"), "fill must map at least one parameter"),
        (_shortcut(fill="{chatId: chat.id}"), "fill: 'chatId' is not a parameter name as in the docs"),
        (_shortcut(fill="{chat_id: Chat.Id}"), "fill.chat_id: 'Chat.Id' is not a dotted path"),
        (_shortcut(fill="{chat_id: chat..id}"), "fill.chat_id: 'chat..id' is not a dotted path"),
        (_shortcut(fill="{chat_id: {if: is_topic_message}}"), "fill.chat_id: a mapping needs path"),
        (_shortcut(fill="{chat_id: {path: chat.id, if: is-topic}}"), "fill.chat_id.if: 'is-topic' is not a dotted"),
        (
            _shortcut(fill="{reply_parameters: {struct: ReplyParameters, path: message_id}}"),
            "fill.reply_parameters: give either path (with an optional if) or struct with fields, not both",
        ),
        (_shortcut(fill="{reply_parameters: {fields: {message_id: message_id}}}"), "struct must be a Bot API type"),
        (_shortcut(fill="{reply_parameters: {struct: ReplyParameters, fields: {}}}"), "fields must map at least one"),
        (
            _shortcut(fill="{reply_parameters: {struct: ReplyParameters, fields: {message_id: Message_id}}}"),
            "fill.reply_parameters.fields.message_id: 'Message_id' is not a dotted path",
        ),
        (_shortcut(doc='""'), "doc must be non-empty text on one line"),
        (_shortcut(doc='"two\\nlines"'), "doc must be non-empty text on one line"),
        (_shortcut(fill="{chat_id: chat.id, chat_id: chat.username}"), "duplicate key 'chat_id' on line 5"),
        (_shortcut(omit="inline_message_id"), "at `$.shortcuts[0].omit`"),
        (_shortcut(omit="[inlineMessageId]"), "omit: 'inlineMessageId' is not a parameter name as in the docs"),
        (_shortcut(omit="[chat_id]"), "omit: 'chat_id' is also in fill"),
        (_shortcut(omit="[text, text]"), "omit lists a parameter twice"),
    ],
)
def test_shortcut_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode(content)
    assert message in str(caught.value)


def test_duplicate_key_anywhere_fails() -> None:
    with pytest.raises(OverridesError, match="duplicate key 'name' on line 6"):
        decode("errors:\n" + _error() + "    name: Other\n")


def test_committed_file_examples() -> None:
    examples = load(OVERRIDES).examples
    assert {"send_message", "send_media_group", "reply_to", "edit_text"} <= examples.keys()


def test_example_decodes() -> None:
    code = 'sent = bot.send_message(text="Hi", chat_id=1)\n\nbot.edit_message_text(text="Bye")\n'
    lines = code.split("\n")[:-1]
    content = "examples:\n  edit_message_text: |\n" + "".join(f"    {line}\n" if line else "\n" for line in lines)
    assert decode(content).examples == {"edit_message_text": code}


def _example(name: str, *lines: str) -> str:
    return f"examples:\n  {name}: |\n" + "".join(f"    {line}\n" for line in lines)


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_example("sendMessage", "bot.sendMessage()"), "examples.sendMessage: name must be a method or shortcut"),
        (_example("send_message", 'bot.send_photo(photo="x")'), "must call bot.send_message(...)"),
        (_example("send_message", 'send_message(text="x")'), "must call bot.send_message(...)"),
        (_example("send_message", "bot.send_message("), "examples.send_message: not valid Python"),
        (_example("send_message", "await bot.send_message()"), "write the sync code"),
        (_example("get_me", "name = bot.get_me().first_name"), "read the result of a bot call into a variable first"),
        (
            _example("get_updates", "first = bot.get_updates()[0]"),
            "read the result of a bot call into a variable first",
        ),
        ('examples:\n  send_message: "  bot.send_message()"\n', "the code must start on its first line, unindented"),
        ("examples:\n  send_message: ''\n", "the code must start on its first line, unindented"),
        (_example("send_message", "bot.send_message()  "), "no tabs and no trailing spaces"),
        ("examples:\n  send_message: [1]\n", "got `array` - at `$.examples[...]`"),
        ("examples:\n  send_message: a\n  send_message: b\n", "duplicate key 'send_message' on line 3"),
    ],
)
def test_example_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode(content)
    assert message in str(caught.value)


def test_committed_file_positional() -> None:
    positional = load(OVERRIDES).positional
    assert positional["sendLocation"] == ("chat_id", "latitude", "longitude")
    assert positional["sendMessageDraft"] == ("chat_id", "draft_id", "text")


def test_positional_decodes() -> None:
    content = "positional:\n  sendPoll: [chat_id, question, options]\n  getMe: []\n"
    assert decode(content).positional == {"sendPoll": ("chat_id", "question", "options"), "getMe": ()}


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("positional:\n  send_poll: [chat_id]\n", "positional.send_poll: a Bot API method name as in the docs"),
        ("positional:\n  sendPoll: [chatId]\n", "positional.sendPoll: 'chatId' is not a parameter name"),
        ("positional:\n  sendPoll: [chat_id, question, chat_id]\n", "positional.sendPoll: chat_id listed twice"),
        ("positional:\n  sendPoll: chat_id\n", "Expected `array`, got `str` - at `$.positional[...]`"),
        ("positional:\n  sendPoll: [a]\n  sendPoll: [b]\n", "duplicate key 'sendPoll' on line 3"),
    ],
)
def test_positional_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode(content)
    assert message in str(caught.value)


_SPEC = decode_spec(ROOT.joinpath("spec", "bot_api.json").read_bytes())


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("positional:\n  sendPigeon: [chat_id]\n", "positional.sendPigeon: unknown Bot API method sendPigeon"),
        (
            "positional:\n  sendPoll: [chat_id, question, answers, colour]\n",
            "positional.sendPoll: sendPoll has no parameter answers, colour",
        ),
        (
            "positional:\n  sendPhoto: [chat_id, photo]\n",
            "positional.sendPhoto: the rule already gives ['chat_id', 'photo']; remove the override",
        ),
        ("positional:\n  getMe: []\n", "positional.getMe: the rule already gives []"),
    ],
)
def test_positional_spec_errors(content: str, message: str) -> None:
    """The checks that need the spec run in the generator, on every regeneration."""
    with pytest.raises(GenerationError) as caught:
        positional_parts(_SPEC, decode(content))
    assert message in str(caught.value)
