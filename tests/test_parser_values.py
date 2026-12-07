"""Discriminators of unions and closed value lists of String fields and parameters (DEC-013)."""

from functools import cache
from pathlib import Path

import pytest
from codegen.html_tree import parse_html
from codegen.parser import DocsParseError, parse_docs, parse_methods, parse_types, parse_values, sections
from codegen.spec import Field, Method, Primitive, Spec, TypeDef

FIXTURE = Path(__file__).parent / "fixtures" / "bot_api.html"


@cache
def _spec() -> Spec:
    return parse_docs(FIXTURE.read_text(encoding="utf-8"))


def _type(name: str) -> TypeDef:
    return next(t for t in _spec().types if t.name == name)


def _method(name: str) -> Method:
    return next(m for m in _spec().methods if m.name == name)


def _field(type_name: str, field_name: str) -> Field:
    return next(f for f in _type(type_name).fields if f.name == field_name)


def _h4(title: str) -> str:
    return f'<h4><a class="anchor" name="{title.lower()}" href="#{title.lower()}"></a>{title}</h4>'


def _table(*rows: tuple[str, ...], header: tuple[str, ...] = ("Field", "Type", "Description")) -> str:
    head = "".join(f"<th>{cell}</th>" for cell in header)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _union(name: str, *members: str) -> str:
    items = "".join(f'<li><a href="#{m.lower()}">{m}</a></li>' for m in members)
    return _h4(name) + f"<p>One of:</p><ul>{items}</ul>"


def _member(name: str, *rows: tuple[str, str, str]) -> str:
    return _h4(name) + "<p>A member.</p>" + _table(*rows)


def _types(body: str) -> tuple[TypeDef, ...]:
    page = f'<html><body><div id="dev_page_content"><h3>Available types</h3>{body}</div></body></html>'
    return parse_types(sections(parse_html(page)))


# --- the recorded docs -------------------------------------------------------------------------------------------


def test_fixture_chat_member_status() -> None:
    assert _type("ChatMember").discriminator == "status"
    tags = {member: _field(member, "status").values for member in _type("ChatMember").members}
    assert tags == {
        "ChatMemberOwner": ("creator",),
        "ChatMemberAdministrator": ("administrator",),
        "ChatMemberMember": ("member",),
        "ChatMemberRestricted": ("restricted",),
        "ChatMemberLeft": ("left",),
        "ChatMemberBanned": ("kicked",),
    }


def test_fixture_bot_command_scope_type() -> None:
    scope = _type("BotCommandScope")
    assert scope.discriminator == "type"
    assert _field("BotCommandScopeDefault", "type").values == ("default",)  # "Scope type, must be default"
    assert _field("BotCommandScopeChatMember", "type").values == ("chat_member",)


def test_fixture_chat_type_values() -> None:
    expected = ("private", "group", "supergroup", "channel")
    assert _field("Chat", "type").values == expected
    assert _field("ChatFullInfo", "type").values == expected


def test_fixture_discriminators() -> None:
    discriminators = {t.name: t.discriminator for t in _spec().types if t.members}
    assert discriminators["ChatBoostSource"] == "source"
    assert discriminators["PassportElementError"] == "source"  # its members also have a non-tag "type" list
    assert discriminators["MessageOrigin"] == "type"
    assert discriminators["InlineQueryResult"] == "type"
    # Untagged unions; the generator gives them an explicit strategy (stage 2, types.py).
    assert {name for name, tag in discriminators.items() if tag is None} == {
        "MaybeInaccessibleMessage",
        "InputMessageContent",
    }
    assert all(t.discriminator is None for t in _spec().types if not t.members)


def test_fixture_every_union_member_has_one_tag_value() -> None:
    by_name = {t.name: t for t in _spec().types}
    for union in _spec().types:
        if union.discriminator is None:
            continue
        for member in union.members:
            tag = next(f for f in by_name[member].fields if f.name == union.discriminator)
            assert tag.type == Primitive(name="String")
            assert len(tag.values) == 1, (union.name, member)


def test_fixture_inline_query_result_tags_repeat() -> None:
    # Cached and non-cached results share tags; the docs tell them apart by other fields (noted in DEC-013).
    assert _field("InlineQueryResultAudio", "type").values == _field("InlineQueryResultCachedAudio", "type").values


def test_fixture_value_lists() -> None:
    assert _field("MessageEntity", "type").values[:3] == ("mention", "hashtag", "cashtag")
    assert len(_field("MessageEntity", "type").values) == 22
    assert _field("Poll", "type").values == ("regular", "quiz")
    assert _field("Sticker", "type").values == ("regular", "mask", "custom_emoji")
    assert _field("KeyboardButton", "style").values == ("danger", "success", "primary")
    assert _field("RichBlockListItem", "type").values == ("a", "A", "i", "I", "1")
    assert _field("InlineQueryResultDocument", "mime_type").values == ("application/pdf", "application/zip")
    assert _field("PassportElementErrorReverseSide", "type").values == ("driver_license", "identity_card")
    assert _field("RefundedPayment", "currency").values == ("XTR",)  # "Currently, always “XTR”."
    assert _field("InputMediaVoiceNote", "type").values == ("voice_note",)  # not a union member, still one value
    assert _field("ReactionTypeEmoji", "emoji").values[:2] == ("❤", "👍")  # straight quotes in the docs


def test_fixture_parameter_value_lists() -> None:
    def parameter(method: str, name: str) -> Field:
        return next(p for p in _method(method).parameters if p.name == name)

    assert parameter("sendPoll", "type").values == ("quiz", "regular")
    assert parameter("sendDice", "emoji").values == ("🎲", "🎯", "🏀", "⚽", "🎳", "🎰")
    assert parameter("createNewStickerSet", "sticker_type").values == ("regular", "mask", "custom_emoji")
    assert parameter("setMySettings", "callback_query_mode").values == ("default", "auto", "inline")
    assert parameter("sendInvoice", "currency").values == ()  # "Pass “XTR” for payments in Telegram Stars."
    assert parameter("sendMessage", "parse_mode").values == ()


def test_fixture_examples_and_non_strings_have_no_values() -> None:
    assert _field("VideoQuality", "codec").values == ()  # "for example, “h264”, “h265”, or “av01”"
    assert _field("Venue", "foursquare_type").values == ()
    assert _field("Invoice", "currency").values == ()
    assert next(p for p in _method("createForumTopic").parameters if p.name == "icon_color").values == ()
    every = [f for t in _spec().types for f in t.fields] + [p for m in _spec().methods for p in m.parameters]
    assert all(f.type == Primitive(name="String") for f in every if f.values)


# --- value phrasings ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("description", "values"),
    [
        ("Type of the chat, can be either “private”, “group” or “channel”", ("private", "group", "channel")),
        (
            "Type of the entity. Currently, can be “mention” (@username), or “url” (https://telegram.org).",
            ("mention", "url"),
        ),
        ("Poll type, currently can be “regular” or “quiz”", ("regular", "quiz")),
        ("The state. Currently, it can be one of “a” if x happened, “b” if y, or “c” if z.", ("a", "b", "c")),
        ("Currency. Currently, one of “XTR” for Telegram Stars or “TON” for TON grams.", ("XTR", "TON")),
        ("Currency. Currently, must be one of “XTR” for Stars or “TON” for grams.", ("XTR", "TON")),
        (
            "Style. Must be one of “danger” (red), “success” (green) or “primary” (blue). Else default.",
            ("danger", "success", "primary"),
        ),
        (
            "Chat type. Can be either “sender” for a private chat, “private”, or “group”.",
            ("sender", "private", "group"),
        ),
        ("Origin. Currently, either “upgrade” for upgrades, or “offer” for offers.", ("upgrade", "offer")),
        (
            "Type of the sticker, currently one of “regular”, “mask”, “custom_emoji”. More text.",
            ("regular", "mask", "custom_emoji"),
        ),
        ("The part of the face. One of “forehead”, “eyes”, “mouth”, or “chin”.", ("forehead", "eyes", "mouth", "chin")),
        ("Format, must be one of “static” for a .WEBP or .PNG image, “video” for a .WEBM video", ("static", "video")),
        ("For ordered lists, the label; must be one of “a” for letters, or “1” for numbers", ("a", "1")),
        ("The section, one of “passport”, “driver_license”", ("passport", "driver_license")),
        (
            "MIME type of the content, either “application/pdf” or “application/zip”",
            ("application/pdf", "application/zip"),
        ),
        ("MIME type of the content of the video URL, “text/html” or “video/mp4”", ("text/html", "video/mp4")),
        ("Poll type, “quiz” or “regular”, defaults to “regular”", ("quiz", "regular")),
        (
            "Type of stickers in the set, pass “regular”, “mask”, or “custom_emoji”. By default, regular.",
            ("regular", "mask", "custom_emoji"),
        ),
        (
            "Result. Must be either “approve” to allow it, “decline” to refuse it, or “queue” to wait.",
            ("approve", "decline", "queue"),
        ),
        ('Reaction emoji. Currently, it can be one of "❤", "👍", "👎".', ("❤", "👍", "👎")),
        ("Currency code, or “XTR” for Stars. Currently, always “XTR”.", ("XTR",)),
        ("Type of the origin, always “user”", ("user",)),
        ("Scope type, must be all_private_chats", ("all_private_chats",)),
    ],
)
def test_value_forms(description: str, values: tuple[str, ...]) -> None:
    assert parse_values(description, "T.f") == values


@pytest.mark.parametrize(
    "description",
    [
        "Codec that was used, for example, “h264”, “h265”, or “av01”",
        "Foursquare type. (For example, “arts/default” or “food/icecream”.)",
        "Currency code. Pass “XTR” for payments in Telegram Stars.",  # one value without "always"
        "Payload. Can be available only for “invoice_payment” transactions.",
        "Data; available only for “passport” and “address” types.",
        "Entities other than “bold”, “italic”, and “code” are ignored.",
        "The username can also end with “ai”, or “app”; in this case, it is secondary.",
        "New score, must be non-negative",
        "Text of the button",
    ],
)
def test_value_distractors(description: str) -> None:
    assert parse_values(description, "T.f") == ()


def test_several_value_sentences_raise() -> None:
    with pytest.raises(DocsParseError, match=r"several value-list sentences in 'T\.f'"):
        parse_values("One of “a” or “b”. Currently, one of “c” or “d”.", "T.f")


def test_values_only_for_string_fields() -> None:
    types = _types(
        _member("Thing", ("kind", "Integer", "Kind, one of “1” or “2”"), ("name", "String", "One of “a” or “b”."))
    )
    assert [f.values for f in types[0].fields] == [(), ("a", "b")]


def test_parameter_values() -> None:
    table = _table(
        ("mode", "String", "Optional", "Mode, must be one of “x” or “y”"),
        header=("Parameter", "Type", "Required", "Description"),
    )
    body = f"<h3>Available methods</h3>{_h4('doIt')}<p>Returns True on success.</p>{table}"
    page = f'<html><body><div id="dev_page_content">{body}</div></body></html>'
    assert parse_methods(sections(parse_html(page)))[0].parameters[0].values == ("x", "y")


# --- union discriminators ----------------------------------------------------------------------------------------


def test_tagged_union_from_snippet() -> None:
    types = _types(
        _union("Scope", "ScopeA", "ScopeB")
        + _member("ScopeA", ("type", "String", "Scope type, must be a"))
        + _member("ScopeB", ("type", "String", "Scope type, must be b"), ("chat_id", "Integer", "Chat"))
    )
    assert types[0].discriminator == "type"
    assert [t.fields[0].values for t in types[1:]] == [("a",), ("b",)]
    assert all(t.discriminator is None for t in types[1:])


def test_untagged_union_from_snippet() -> None:
    types = _types(
        _union("Content", "Text", "Place")
        + _member("Text", ("text", "String", "Text"))
        + _member("Place", ("latitude", "Float", "Latitude"))
    )
    assert types[0].discriminator is None


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (
            _union("Scope", "ScopeA", "ScopeB")
            + _member("ScopeA", ("type", "String", "Scope type, must be a"))
            + _member("ScopeB", ("type", "String", "Scope type, should be b")),
            r"member 'ScopeB' of 'Scope': unknown tag phrasing, 'type' reads 'Scope type, should be b'",
        ),
        (
            _union("Scope", "ScopeA", "ScopeB")
            + _member("ScopeA", ("type", "String", "Scope type, must be a"))
            + _member("ScopeB", ("chat_id", "Integer", "Chat")),
            r"member 'ScopeB' of 'Scope': unknown tag phrasing, no 'type' field",
        ),
        (
            _union("Scope", "ScopeA", "ScopeB")
            + _member("ScopeA", ("type", "String", "Scope type, always “a”"))
            + _member("ScopeB", ("status", "String", "Scope status, always “b”")),
            r"member 'ScopeB' of 'Scope': unknown tag phrasing, no 'type' field",
        ),
        (
            _union("Scope", "ScopeA", "ScopeB")
            + _member("ScopeA", ("status", "String", "The status, which is a"))
            + _member("ScopeB", ("status", "String", "The status, which is b")),
            r"member 'ScopeA' of 'Scope': unknown tag phrasing in field 'status'",
        ),
        (
            _union("Scope", "ScopeA")
            + _member("ScopeA", ("type", "String", "Type, must be a"), ("source", "String", "Source, must be s")),
            r"members of 'Scope' share several tag fields \['source', 'type'\]",
        ),
        (
            _union("One", "Both")
            + _union("Two", "Both", "Other")
            + _member("Both", ("type", "String", "Type, must be a"), ("source", "String", "Source, always “s”"))
            + _member("Other", ("source", "String", "Source, always “o”")),
            "members of 'One' share several tag fields",
        ),
    ],
)
def test_union_tag_errors(body: str, message: str) -> None:
    with pytest.raises(DocsParseError, match=message):
        _types(body)


def test_member_tagged_differently_in_two_unions_raises() -> None:
    body = (
        _union("One", "Both", "First")
        + _union("Two", "Both", "Second")
        + _member("Both", ("type", "String", "Type, must be a"), ("source", "String", "Source, always “s”"))
        + _member("First", ("type", "String", "Type, must be f"))
        + _member("Second", ("source", "String", "Source, always “t”"))
    )
    with pytest.raises(DocsParseError, match=r"type 'Both' is tagged by 'type' in 'One' but by 'source' in 'Two'"):
        _types(body)
