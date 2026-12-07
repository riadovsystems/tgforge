"""Tests for ``codegen.generator.shortcut_plans``: ``shortcuts`` of ``overrides.yaml`` checked against the spec."""

from __future__ import annotations

from pathlib import Path

import pytest
from codegen.generator import (
    BOT_MEMBERS,
    GenerationError,
    ParamPlan,
    PathPlan,
    StructPlan,
    render,
    shortcut_plans,
)
from codegen.overrides import decode as decode_overrides
from codegen.overrides import load as load_overrides
from codegen.spec import Spec, decode

from tgforge._generated.handlers import AsyncHandlers, Handlers
from tgforge._generated.methods import AsyncMethods, Methods
from tgforge.bot import AsyncBot, Bot

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "bot_api.json"


@pytest.fixture(scope="module")
def spec() -> Spec:
    return decode(SPEC_PATH.read_bytes())


def _yaml(
    name: str = "reply_to", method: str = "sendMessage", target: str = "Message", fill: str = "", omit: str = ""
) -> str:
    fill = fill or "{chat_id: chat.id}"
    return (
        "shortcuts:\n"
        f"  - name: {name}\n"
        f"    method: {method}\n"
        f"    target: {target}\n"
        f"    fill: {fill}\n" + (f"    omit: {omit}\n" if omit else "") + "    doc: A shortcut.\n"
    )


def _plans(spec: Spec, content: str) -> list:
    return shortcut_plans(spec, decode_overrides(content))


def _error(spec: Spec, content: str) -> str:
    with pytest.raises(GenerationError) as caught:
        _plans(spec, content)
    return str(caught.value)


REPLY_FILL = (
    "{chat_id: chat.id, message_thread_id: {path: message_thread_id, if: is_topic_message},"
    " direct_messages_topic_id: direct_messages_topic.topic_id, business_connection_id: business_connection_id,"
    " reply_parameters: {struct: ReplyParameters, fields: {message_id: message_id}}}"
)


def test_committed_overrides_plan(spec: Spec) -> None:
    plans = shortcut_plans(spec, load_overrides(SPEC_PATH.with_name("overrides.yaml")))
    assert [(plan.name, plan.method.name) for plan in plans] == [
        ("reply_to", "sendMessage"),
        ("answer_to", "sendMessage"),
        ("edit_text", "editMessageText"),
        ("edit_caption", "editMessageCaption"),
        ("edit_media", "editMessageMedia"),
        ("edit_reply_markup", "editMessageReplyMarkup"),
        ("delete", "deleteMessage"),
        ("answer_callback", "answerCallbackQuery"),
        ("answer_inline", "answerInlineQuery"),
        ("answer_shipping", "answerShippingQuery"),
        ("answer_pre_checkout", "answerPreCheckoutQuery"),
        ("answer_widget", "answerWidgetQuery"),
        ("forward", "forwardMessage"),
        ("copy", "copyMessage"),
        ("pin", "pinChatMessage"),
        ("unpin", "unpinChatMessage"),
        ("react", "setMessageReaction"),
    ]
    edits = [plan for plan in plans if plan.name.startswith("edit_")]
    assert [plan.omitted for plan in edits] == [("inline_message_id",)] * 4


def test_reply_to_plan(spec: Spec) -> None:
    (plan,) = _plans(spec, _yaml(fill=REPLY_FILL))
    assert plan.name == "reply_to"
    assert plan.method.name == "sendMessage"
    assert plan.targets == ("Message",)
    assert plan.doc == "A shortcut."
    # Parameters come in the method's order, not the file's.
    assert [param.parameter.name for param in plan.params] == [
        "business_connection_id",
        "chat_id",
        "message_thread_id",
        "direct_messages_topic_id",
        "reply_parameters",
    ]
    by_name: dict[str, ParamPlan] = {param.python_name: param for param in plan.params}
    (chat,) = by_name["chat_id"].sources
    assert isinstance(chat, PathPlan)
    assert chat.path.steps == (("chat", False), ("id", False))
    assert not chat.optional
    (thread,) = by_name["message_thread_id"].sources
    assert isinstance(thread, PathPlan)
    assert thread.guard is not None
    assert thread.guard.steps == (("is_topic_message", True),)
    assert thread.optional
    (topic,) = by_name["direct_messages_topic_id"].sources
    assert isinstance(topic, PathPlan)
    assert topic.path.steps == (("direct_messages_topic", True), ("topic_id", False))
    assert topic.optional
    (reply,) = by_name["reply_parameters"].sources
    assert isinstance(reply, StructPlan)
    assert reply.struct == "ReplyParameters"
    assert [(name, path.steps) for name, path in reply.fields] == [("message_id", (("message_id", False),))]


def test_union_target_member_without_the_field(spec: Spec) -> None:
    content = _yaml(
        name="edit_text",
        method="editMessageText",
        target="[Message, InaccessibleMessage]",
        fill="{chat_id: chat.id, message_id: message_id, business_connection_id: business_connection_id}",
    )
    (plan,) = _plans(spec, content)
    assert plan.targets == ("Message", "InaccessibleMessage")
    by_name = {param.python_name: param for param in plan.params}
    message, inaccessible = by_name["business_connection_id"].sources
    assert isinstance(message, PathPlan)
    assert inaccessible is None
    assert all(source is not None for source in by_name["chat_id"].sources)
    assert plan.omitted == ()


def test_omitted_parameters_in_method_order(spec: Spec) -> None:
    content = _yaml(
        method="editMessageText",
        fill="{chat_id: chat.id, message_id: message_id}",
        omit="[reply_markup, inline_message_id]",
    )
    (plan,) = _plans(spec, content)
    assert plan.omitted == ("inline_message_id", "reply_markup")


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_yaml(name="send_message"), "shortcut send_message: the name clashes with Bot API method sendMessage"),
        (_yaml(name="get_me"), "the name clashes with Bot API method getMe"),
        (_yaml(name="call"), "shortcut call: the name is a hand-written member of Bot / AsyncBot"),
        (_yaml(name="close_client"), "the name is a hand-written member of Bot / AsyncBot"),
        (_yaml(name="params"), "shortcut params: the name is used by generated method bodies"),
        (_yaml(method="sendMesage"), "shortcut reply_to: unknown Bot API method sendMesage"),
        (_yaml(target="Mesage"), "unknown Bot API type Mesage"),
        (
            _yaml(target="MaybeInaccessibleMessage"),
            "target MaybeInaccessibleMessage has no fields; list its members ['Message', 'InaccessibleMessage']",
        ),
        (_yaml(fill="{chatid: chat.id}"), "fill.chatid: sendMessage has no parameter 'chatid'"),
        (_yaml(fill="{chat_id: chat.idd}"), "fill.chat_id: Chat has no field 'idd'"),
        (_yaml(fill="{chat_id: chat.id.x}"), "Chat.id is int, not a type with fields"),
        (
            _yaml(fill="{chat_id: chat.is_forum}"),
            "fill.chat_id: Message.chat.is_forum is Literal[True], not assignable to chat_id: int | str",
        ),
        (_yaml(fill="{chat_id: from}"), "Message.from is User, not assignable to chat_id: int | str"),
        (_yaml(fill="{text: date}"), "Message.date is int, not assignable to text: str"),
        (
            _yaml(method="sendPoll", fill="{type: chat.type}"),
            "Message.chat.type is str, not assignable to type: str (it takes only ['quiz', 'regular'])",
        ),
        (
            _yaml(target="[Message, InaccessibleMessage]", fill="{chat_id: chat.idd}"),
            "fill.chat_id: Chat has no field 'idd'; Chat has no field 'idd'",
        ),
        (
            _yaml(target="[Message, InaccessibleMessage]", fill="{business_connection_id: no_such_field}"),
            "Message has no field 'no_such_field'; InaccessibleMessage has no field 'no_such_field'",
        ),
        (
            _yaml(target="[Message, InaccessibleMessage]", fill="{text: text}"),
            "fill.text: InaccessibleMessage has no field 'text', and text is a required parameter",
        ),
        (_yaml(fill="{text: caption}"), "fill.text: the value may be None, but text is a required parameter"),
        (
            _yaml(fill="{message_thread_id: {path: message_thread_id, if: chat.id}}"),
            "guard Message.chat.id is int, not a Boolean field",
        ),
        (
            _yaml(fill="{reply_parameters: {struct: Mesage, fields: {message_id: message_id}}}"),
            "struct Mesage is not a Bot API type with fields",
        ),
        (
            _yaml(fill="{reply_parameters: {struct: LinkPreviewOptions, fields: {url: text}}}"),
            "LinkPreviewOptions is not assignable to reply_parameters: ReplyParameters",
        ),
        (
            _yaml(fill="{reply_parameters: {struct: ReplyParameters, fields: {message_idd: message_id}}}"),
            "ReplyParameters has no field 'message_idd'",
        ),
        (
            _yaml(fill="{reply_parameters: {struct: ReplyParameters, fields: {message_id: text}}}"),
            "Message.text is str, not assignable to ReplyParameters.message_id: int",
        ),
        (
            _yaml(method="sendChecklist", fill="{checklist: {struct: InputChecklist, fields: {title: text}}}"),
            "Message.text may be None, but InputChecklist.title is required",
        ),
        (_yaml(omit="[inline_message_id]"), "omit: sendMessage has no parameter 'inline_message_id'"),
        (_yaml(omit="[text]"), "shortcut reply_to: omit: text is a required parameter of sendMessage"),
    ],
)
def test_plan_errors(spec: Spec, content: str, message: str) -> None:
    assert message in _error(spec, content)


def test_doubly_filled_parameter_fails() -> None:
    # A YAML mapping keeps one value per key, so a parameter given twice is caught while decoding.
    with pytest.raises(Exception, match="duplicate key 'chat_id' on line 5"):
        decode_overrides(_yaml(fill="{chat_id: chat.id, chat_id: chat.username}"))


def test_render_checks_shortcuts(spec: Spec) -> None:
    with pytest.raises(GenerationError, match="clashes with Bot API method sendMessage"):
        render(spec, decode_overrides(_yaml(name="send_message")))


def test_shortcut_named_like_a_decorator_fails(spec: Spec) -> None:
    assert "handler decorator" in _error(spec, _yaml(name="on_message"))


def test_bot_members_match_the_bots() -> None:
    """:data:`BOT_MEMBERS` lists every public member the bots define by hand, so no shortcut can shadow one."""
    for bot, mixins in ((Bot, (Methods, Handlers)), (AsyncBot, (AsyncMethods, AsyncHandlers))):
        generated = {name for mixin in mixins for name in dir(mixin)}
        hand_written = {name for name in dir(bot) if not name.startswith("_")} - generated
        assert hand_written == BOT_MEMBERS, bot.__name__
