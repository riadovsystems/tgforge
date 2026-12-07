"""Tests for the generated ``types.py``: structs, tagged unions, union strategies and recorded update samples."""

from __future__ import annotations

import datetime
import inspect
import json
import typing
from pathlib import Path

import msgspec
import pytest
from codegen.generator import (
    HAND_WRITTEN_TYPES,
    LINE_LENGTH,
    UNION_STRATEGIES,
    GenerationError,
    display_width,
    docstring,
    member_tags,
    received_types,
    render,
    union_plans,
)
from codegen.spec import ArrayOf, Field, OneOf, Primitive, Spec, TypeDef, TypeName, decode

from tgforge._generated import enums
from tgforge._generated import types as t
from tgforge.input_file import InputFile

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
UPDATES = ROOT / "tests" / "fixtures" / "updates"
SAMPLES = sorted(path.name for path in UPDATES.glob("*.json"))

STRING = Primitive(name="String")
INTEGER = Primitive(name="Integer")


def _decode(data: bytes | str, type_: object = t.Update) -> typing.Any:
    return msgspec.json.decode(data, type=type_, dec_hook=t.dec_hook)


# --- the committed module against the spec -------------------------------------------------------------------------


def test_every_spec_type_is_generated() -> None:
    for typedef in SPEC.types:
        if typedef.name in HAND_WRITTEN_TYPES:
            continue
        assert typedef.name in t.__all__, typedef.name
        assert hasattr(t, typedef.name), typedef.name
    assert set(t.__all__) == {d.name for d in SPEC.types} - HAND_WRITTEN_TYPES | {"dec_hook"}


def test_structs_are_frozen_keyword_only_and_omit_defaults() -> None:
    for typedef in SPEC.types:
        if typedef.members or typedef.name in HAND_WRITTEN_TYPES:
            continue
        cls = getattr(t, typedef.name)
        config = cls.__struct_config__
        assert config.frozen and config.omit_defaults, typedef.name
        params = inspect.signature(cls).parameters.values()
        assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in params), typedef.name
        assert len(typing.get_type_hints(cls, vars(t))) == len(typedef.fields)  # tags are ClassVars


def test_every_received_type_has_a_decoder() -> None:
    """Every type Telegram sends (reachable from ``Update`` or a method result) decodes with ``dec_hook``."""
    received = received_types(SPEC)
    assert {"Update", "Message", "ChatMember", "MaybeInaccessibleMessage", "RichText", "File"} <= received
    assert not {"InlineQueryResult", "InputMessageContent", "InputMedia"} & received
    for name in sorted(received):
        msgspec.json.Decoder(getattr(t, name), dec_hook=t.dec_hook)


def test_union_strategies_are_used() -> None:
    plans = {plan.name: plan.strategy for plan in union_plans(SPEC)}
    for name, strategy in UNION_STRATEGIES.items():
        assert plans[name] == strategy
    assert plans["ChatMember"] == "tagged"
    assert sum(strategy == "tagged" for strategy in plans.values()) == len(plans) - len(UNION_STRATEGIES)


def test_enum_fields_use_aliases_or_str() -> None:
    hints = typing.get_type_hints(t.Chat, vars(t) | vars(enums))
    assert hints["type"] == enums.ChatType | str
    hints = typing.get_type_hints(t.MessageEntity, vars(t) | vars(enums))
    assert hints["type"] == enums.MessageEntityType | str


def test_wire_renames() -> None:
    fields = {f.name: f.encode_name for f in msgspec.structs.fields(t.Message)}
    assert fields["from_user"] == "from"
    assert fields["message_id"] == "message_id"


def test_input_file_placeholder_is_the_annotation() -> None:
    """At 10.5 only method parameters take files; a type field that does is annotated with the placeholder."""
    upload = OneOf(options=(TypeName(name="InputFile"), STRING))
    spec = _spec(
        TypeDef(name="InputFile", description=""),
        TypeDef(name="InputThing", description="", fields=(_field("media", ref=upload),)),
    )
    source = render(spec)["types.py"].decode()
    assert "from tgforge.input_file import InputFile\n" in source
    assert "    media: InputFile | str\n" in source
    assert "class InputFile" not in source
    assert InputFile.__module__ == "tgforge.input_file"


# --- recorded samples ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", SAMPLES)
def test_sample_round_trip(name: str) -> None:
    """Decoding a sample, encoding it back and decoding again changes nothing, and the JSON is the original."""
    raw = (UPDATES / name).read_bytes()
    update = _decode(raw)
    encoded = msgspec.json.encode(update)
    assert json.loads(encoded) == json.loads(raw)
    assert _decode(encoded) == update


def test_samples_are_the_expected_ones() -> None:
    assert set(SAMPLES) >= {
        "message_with_from.json",
        "callback_query.json",
        "chat_member_updated.json",
        "inaccessible_message.json",
    }


def test_message_with_from() -> None:
    update = _decode((UPDATES / "message_with_from.json").read_bytes())
    message = update.message
    assert isinstance(message, t.Message)
    assert message.from_user == t.User(
        id=384719265,
        is_bot=False,
        first_name="Taras",
        last_name="Melnyk",
        username="taras_m",
        language_code="uk",
        is_premium=True,
    )
    assert message.chat.type == "supergroup"
    assert [entity.type for entity in message.entities] == ["bot_command", "url"]
    reply = message.reply_to_message
    assert isinstance(reply, t.Message) and reply.message_id == 5819
    origin = reply.forward_origin
    assert isinstance(origin, t.MessageOriginUser)
    assert origin.type == "user" and origin.sender_user.first_name == "Max"
    assert message.photo is None and update.callback_query is None


def test_callback_query_with_message() -> None:
    query = _decode((UPDATES / "callback_query.json").read_bytes()).callback_query
    assert isinstance(query, t.CallbackQuery)
    assert query.data == "order:42:confirm"
    assert isinstance(query.message, t.Message)
    assert isinstance(query.message, t.MaybeInaccessibleMessage)
    buttons = query.message.reply_markup.inline_keyboard[0]
    assert [(b.text, b.style, b.callback_data) for b in buttons] == [
        ("Confirm", "success", "order:42:confirm"),
        ("Cancel", "danger", "order:42:cancel"),
    ]


def test_chat_member_update_is_a_tagged_union() -> None:
    update = _decode((UPDATES / "chat_member_updated.json").read_bytes())
    change = update.chat_member
    assert isinstance(change.old_chat_member, t.ChatMemberMember)
    assert isinstance(change.new_chat_member, t.ChatMemberAdministrator)
    assert change.new_chat_member.status == "administrator"
    assert change.new_chat_member.custom_title == "moderator"
    assert change.from_user.first_name == "Anna"


def test_inaccessible_message_by_date_zero() -> None:
    query = _decode((UPDATES / "inaccessible_message.json").read_bytes()).callback_query
    message = query.message
    assert isinstance(message, t.InaccessibleMessage)
    assert isinstance(message, t.MaybeInaccessibleMessage)
    assert not isinstance(message, t.Message)
    assert (message.message_id, message.date, message.chat.id) == (4107, 0, 384719265)


# --- decoding rules ---------------------------------------------------------------------------------------------------


def test_unknown_enum_value_and_unknown_fields_decode() -> None:
    chat = _decode(b'{"id": 1, "type": "galaxy", "brand_new_field": [1, 2]}', t.Chat)
    assert chat == t.Chat(id=1, type="galaxy")


def test_unknown_tag_is_a_validation_error() -> None:
    with pytest.raises(msgspec.ValidationError, match="status"):
        _decode(b'{"status": "overlord", "user": {"id": 1, "is_bot": false, "first_name": "A"}}', t.ChatMember)


def test_tags_are_class_variables_and_are_encoded() -> None:
    owner = t.ChatMemberOwner(user=t.User(id=1, is_bot=False, first_name="A"), is_anonymous=False)
    assert owner.status == "creator" == t.ChatMemberOwner.status
    assert "status" not in t.ChatMemberOwner.__struct_fields__
    assert json.loads(msgspec.json.encode(owner)) == {
        "status": "creator",
        "user": {"id": 1, "is_bot": False, "first_name": "A"},
        "is_anonymous": False,
    }
    assert _decode(msgspec.json.encode(owner), t.ChatMember) == owner


def test_maybe_inaccessible_message_hook_rejects_garbage() -> None:
    with pytest.raises(msgspec.ValidationError):
        _decode(
            b'{"update_id": 1, "callback_query": {"id": "1", "from": {"id": 1, "is_bot": false, '
            b'"first_name": "A"}, "chat_instance": "1", "message": "not a message"}}'
        )


def test_rich_text_prose_alternatives() -> None:
    data = b'{"text": ["plain ", {"type": "bold", "text": ["very ", {"type": "italic", "text": "nested"}]}, [" deep"]]}'
    bold = _decode(data, t.RichTextUnderline)
    assert bold.text[0] == "plain "
    assert isinstance(bold.text[1], t.RichTextBold)
    assert isinstance(bold.text[1].text[1], t.RichTextItalic)
    assert bold.text[2] == [" deep"]
    assert isinstance(bold.text, t.RichText) and isinstance(bold.text[1], t.RichText)
    assert _decode(msgspec.json.encode(bold), t.RichTextUnderline) == bold
    assert _decode(b'"just a string"', t.RichText) == "just a string"
    with pytest.raises(msgspec.ValidationError):
        _decode(b'{"type": "blink", "text": "x"}', t.RichText)


def test_dec_hook_rejects_other_types() -> None:
    with pytest.raises(NotImplementedError):
        t.dec_hook(t.User, {})


# --- outgoing-only unions ---------------------------------------------------------------------------------------------


def test_outgoing_union_members_encode_their_tags() -> None:
    """``InlineQueryResultAudio`` and ``InlineQueryResultCachedAudio`` share the tag ``audio``; both still send it."""
    content = t.InputTextMessageContent(message_text="Hi")
    results: list[t.InlineQueryResult] = [
        t.InlineQueryResultAudio(id="1", audio_url="https://example.com/a.mp3", title="A"),
        t.InlineQueryResultCachedAudio(id="2", audio_file_id="AwAD", input_message_content=content),
    ]
    assert json.loads(msgspec.json.encode(results)) == [
        {"type": "audio", "id": "1", "audio_url": "https://example.com/a.mp3", "title": "A"},
        {"type": "audio", "id": "2", "audio_file_id": "AwAD", "input_message_content": {"message_text": "Hi"}},
    ]
    assert isinstance(content, typing.get_args(t.InputMessageContent))


# --- generator rules on small specs -----------------------------------------------------------------------------------


def _field(name: str, *values: str, ref: object = STRING, required: bool = True, description: str = "") -> Field:
    return Field(name=name, type=ref, required=required, description=description, values=values)  # type: ignore[arg-type]


def _spec(*types: TypeDef) -> Spec:
    return Spec(version="1.0", release_date=datetime.date(2026, 1, 1), types=types)


def _union(name: str, members: tuple[str, ...], discriminator: str | None = "type", description: str = "") -> TypeDef:
    return TypeDef(name=name, description=description, members=members, discriminator=discriminator)


def _member(name: str, tag: str | None, *fields: Field) -> TypeDef:
    tag_fields = (_field("type", tag),) if tag else ()
    return TypeDef(name=name, description="", fields=tag_fields + fields)


def _update(*fields: Field) -> TypeDef:
    return TypeDef(name="Update", description="", fields=(_field("update_id", ref=INTEGER), *fields))


def test_untagged_union_fails_generation() -> None:
    spec = _spec(_union("Shape", ("Circle", "Square"), None), _member("Circle", None), _member("Square", None))
    with pytest.raises(GenerationError, match="Shape: union without a discriminator"):
        render(spec)


def test_repeated_tags_fail_generation() -> None:
    spec = _spec(_union("Shape", ("Circle", "Disc")), _member("Circle", "round"), _member("Disc", "round"))
    with pytest.raises(GenerationError, match="Shape: union with repeated tags"):
        render(spec)


def test_outgoing_strategy_on_a_received_union_fails() -> None:
    spec = _spec(
        _update(_field("result", ref=TypeName(name="InlineQueryResult"), required=False)),
        _union("InlineQueryResult", ("InlineQueryResultA", "InlineQueryResultB")),
        _member("InlineQueryResultA", "a"),
        _member("InlineQueryResultB", "a"),
    )
    with pytest.raises(GenerationError, match="listed as outgoing, but Telegram sends it"):
        render(spec)


def test_received_inline_union_of_untagged_types_fails() -> None:
    either = OneOf(options=(TypeName(name="Circle"), TypeName(name="Square")))
    spec = _spec(_update(_field("shape", ref=ArrayOf(item=either))), _member("Circle", None), _member("Square", None))
    with pytest.raises(GenerationError, match=r"Update\.shape: received inline union"):
        render(spec)


def test_inaccessible_date_strategy_needs_the_date_field() -> None:
    spec = _spec(
        _union("MaybeInaccessibleMessage", ("Message", "InaccessibleMessage"), None),
        _member("Message", None, _field("date", ref=INTEGER, description="Date the message was sent")),
        _member("InaccessibleMessage", None, _field("date", ref=INTEGER, description="Unix time")),
    )
    with pytest.raises(GenerationError, match="date that is always 0"):
        render(spec)


def test_prose_alternatives_must_still_be_documented() -> None:
    spec = _spec(_union("RichText", ("RichTextBold",), description="Any of:"), _member("RichTextBold", "bold"))
    with pytest.raises(GenerationError, match="no longer allow a String"):
        render(spec)


def test_member_tags_must_agree_across_unions() -> None:
    spec = _spec(
        _union("A", ("Shared",)),
        _union("B", ("Shared",), "kind"),
        TypeDef(name="Shared", description="", fields=(_field("type", "x"), _field("kind", "y"))),
    )
    with pytest.raises(GenerationError, match="Shared: tagged as"):
        member_tags(spec)


def test_small_spec_renders() -> None:
    spec = _spec(
        TypeDef(
            name="Envelope",
            description="",
            fields=(_field("from", ref=TypeName(name="User"), required=False, description="Sender"),),
        ),
        TypeDef(name="User", description="A user.", fields=(_field("id", ref=INTEGER), _field("kind", "a", "b"))),
        _union("Shape", ("Circle", "Square"), description="A shape. It can be one of"),
        _member("Circle", "circle", _field("radius", ref=INTEGER)),
        _member("Square", "square"),
    )
    source = render(spec)["types.py"].decode()
    assert '    from_user: User | None = msgspec.field(default=None, name="from")\n' in source
    assert '    """Optional. Sender"""\n' in source
    assert "    kind: UserKind | str\n" in source
    assert "Shape: TypeAlias = Circle | Square\n" in source
    assert "- ``Circle``\n" in source
    assert "if TYPE_CHECKING" not in source


def test_display_width_counts_wide_characters() -> None:
    assert display_width("abc") == 3
    assert display_width("“quoted”") == 8
    assert display_width("🎲⚽") == 4
    assert display_width("❤\u200d🔥") == 4
    text = "Emoji list " + ", ".join(["🎲"] * 80)
    lines = docstring(text, indent=4).splitlines()
    assert len(lines) > 2
    assert all(display_width(line) <= LINE_LENGTH for line in lines)


def test_hook_errors_keep_the_outer_path() -> None:
    raw = json.loads((UPDATES / "inaccessible_message.json").read_bytes())
    raw["callback_query"]["message"]["date"] = "x"
    with pytest.raises(msgspec.ValidationError, match=r"\$\.date.*\$\.callback_query\.message"):
        _decode(json.dumps(raw))
    with pytest.raises(msgspec.ValidationError, match=r"got `int` - at `\$\.text` - at `\$\[1\]` - at `\$\.text`"):
        _decode(b'{"text": ["a", {"type": "bold", "text": 5}]}', t.RichTextUnderline)
