import datetime
import json
from functools import cache
from pathlib import Path

import pytest
from codegen.html_tree import parse_html, text
from codegen.parser import DocsParseError, classify, parse_docs, parse_header, parse_types, sections
from codegen.spec import ArrayOf, Field, OneOf, Primitive, Spec, TypeDef, TypeName, decode, encode

FIXTURE = Path(__file__).parent / "fixtures" / "bot_api.html"


@cache
def _spec() -> Spec:
    return parse_docs(FIXTURE.read_text(encoding="utf-8"))


def _type(name: str) -> TypeDef:
    return next(t for t in _spec().types if t.name == name)


def _field(type_name: str, field_name: str) -> Field:
    return next(f for f in _type(type_name).fields if f.name == field_name)


def _page(body: str) -> str:
    return f'<html><body><div id="dev_page_content">{body}</div><p>footer</p></body></html>'


def _h(level: int, title: str) -> str:
    anchor = title.lower().replace(" ", "-")
    link = f'<a class="anchor" name="{anchor}" href="#{anchor}"><i class="anchor-icon"></i></a>'
    return f"<h{level}>{link}{title}</h{level}>"


_HEADER = _h(3, "Recent changes") + _h(4, "August 15, 2025") + "<p><strong>Bot API 9.2</strong></p><p>Changes.</p>"


def _table(*rows: tuple[str, str, str], header: tuple[str, ...] = ("Field", "Type", "Description")) -> str:
    head = "".join(f"<th>{cell}</th>" for cell in header)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<table class="table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def _types(body: str) -> tuple[TypeDef, ...]:
    return parse_types(sections(parse_html(_page(_HEADER + _h(3, "Available types") + body))))


# --- the recorded docs -------------------------------------------------------------------------------------------


def test_fixture_header() -> None:
    assert _spec().version == "10.5"
    assert _spec().release_date == datetime.date(2026, 11, 22)


def test_fixture_type_count() -> None:
    names = [t.name for t in _spec().types]
    assert len(names) == 426
    assert names[:2] == ["Update", "WebhookInfo"]  # documented under "Getting updates", before "Available types"
    assert names[-1] == "GameHighScore"
    assert not any(t.name[0].islower() for t in _spec().types)  # methods are not types


def test_fixture_update() -> None:
    update = _type("Update")
    assert update.description == (
        "This object represents an incoming update.\n"
        "At most one of the optional fields can be present in any given update."
    )
    assert update.fields[0] == Field(
        name="update_id",
        type=Primitive(name="Integer"),
        required=True,
        description=update.fields[0].description,
    )
    assert update.fields[0].description.startswith("The update's unique identifier.")  # entity decoded
    message = update.fields[1]
    assert message == Field(
        name="message",
        type=TypeName(name="Message"),
        required=False,
        description="New incoming message of any kind - text, photo, sticker, etc.",
    )
    assert all(not f.required for f in update.fields[1:])
    assert update.members == ()


def test_fixture_message() -> None:
    message = _type("Message")
    assert message.description == "This object represents a message."
    assert [f.name for f in message.fields][:3] == ["message_id", "message_thread_id", "direct_messages_topic"]
    assert _field("Message", "from").type == TypeName(name="User")
    assert _field("Message", "photo").type == ArrayOf(item=TypeName(name="PhotoSize"))
    assert not _field("Message", "photo").required
    assert _field("Message", "chat").required
    assert _field("Message", "date").required


def test_fixture_chat_member_union() -> None:
    chat_member = _type("ChatMember")
    assert chat_member.fields == ()
    assert chat_member.members == (
        "ChatMemberOwner",
        "ChatMemberAdministrator",
        "ChatMemberMember",
        "ChatMemberRestricted",
        "ChatMemberLeft",
        "ChatMemberBanned",
    )
    assert chat_member.description.startswith("This object contains information about one member of a chat.")
    assert "ChatMemberOwner" not in chat_member.description  # the list became members
    assert _field("ChatMemberOwner", "status").type == Primitive(name="String")


def test_fixture_abstract_types() -> None:
    unions = {t.name: t.members for t in _spec().types if t.members}
    assert unions["MaybeInaccessibleMessage"] == ("Message", "InaccessibleMessage")
    assert len(unions["InlineQueryResult"]) == 20
    assert {"BotCommandScope", "MenuButton", "InputMedia", "ReactionType", "PassportElementError"} <= set(unions)
    assert all(not _type(name).fields for name in unions)


def test_fixture_rich_text_lists_only_type_members() -> None:
    # The docs say RichText may also be a String or an Array of RichText; that stays in the description (DEC-008).
    rich_text = _type("RichText")
    assert rich_text.members[0] == "RichTextBold"
    assert "String for plain text" in rich_text.description


def test_fixture_types_without_fields() -> None:
    for name in ("InputFile", "CallbackGame", "ForumTopicClosed"):
        assert _type(name).fields == ()
        assert _type(name).members == ()
        assert _type(name).description


def test_fixture_descriptions_are_plain_text() -> None:
    assert "<" not in _type("LoginUrl").description  # the image block contributes nothing
    assert "TITLE" not in _type("LoginUrl").description
    for type_def in _spec().types:
        assert type_def.description == type_def.description.strip()
        for f in type_def.fields:
            assert not f.description.startswith("Optional")
            assert "<td>" not in f.description


def test_fixture_last_type_ignores_page_sign_off() -> None:
    assert _type("GameHighScore").description == "This object represents one row of the high scores table for a game."


def test_fixture_round_trips_through_spec_format() -> None:
    assert decode(encode(_spec())) == _spec()


def test_fixture_types_record_their_docs_section() -> None:
    """The ``###`` section (``h3`` chapter) a type is documented in (DEC-163)."""
    assert _type("Update").section == "Getting updates"
    assert _type("Message").section == "Available types"
    assert _type("StickerSet").section == "Stickers"
    assert _type("InlineQueryResultArticle").section == "Inline mode"
    assert _type("LabeledPrice").section == "Payments"
    assert all(type_def.section for type_def in _spec().types)


def test_a_spec_without_sections_still_decodes() -> None:
    """``section`` is a field with a default (DEC-006): a spec written before it decodes with ``""``."""
    raw = json.loads(encode(_spec()))
    for item in (*raw["types"], *raw["methods"]):
        del item["section"]
    data = json.dumps(raw)
    assert decode(data).types[0].section == decode(data).methods[0].section == ""


# --- sections and classification ---------------------------------------------------------------------------------


def test_sections_and_classify() -> None:
    page = _page(
        "<p>intro</p>"
        + _HEADER
        + _h(3, "Formatting options")
        + _h(4, "Sending files")
        + _h(4, "Message")
        + _h(4, "sendMessage")
    )
    found = sections(parse_html(page))
    assert [(s.level, s.title, s.chapter) for s in found] == [
        (3, "Recent changes", "recent-changes"),
        (4, "August 15, 2025", "recent-changes"),
        (3, "Formatting options", "formatting-options"),
        (4, "Sending files", "formatting-options"),
        (4, "Message", "formatting-options"),
        (4, "sendMessage", "formatting-options"),
    ]
    assert [classify(s) for s in found] == [None, None, None, None, "type", "method"]


def test_sections_stop_at_hr() -> None:
    found = sections(parse_html(_page(_h(4, "Game") + "<p>A game.</p><hr><p>Sign-off.</p>")))
    assert [text(block) for block in found[0].blocks] == ["A game."]


def test_missing_content_div() -> None:
    with pytest.raises(DocsParseError, match="dev_page_content"):
        sections(parse_html("<html><body></body></html>"))


# --- header ------------------------------------------------------------------------------------------------------


def test_header_from_snippet() -> None:
    assert parse_header(sections(parse_html(_page(_HEADER)))) == ("9.2", datetime.date(2025, 8, 15))


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (_h(3, "Recent changes"), "no dated entry"),
        (_h(3, "Recent changes") + _h(4, "Someday") + "<p>Bot API 9.2</p>", "not a date"),
        (_h(3, "Recent changes") + _h(4, "Smarch 1, 2025") + "<p>Bot API 9.2</p>", "not a date"),
        (_h(3, "Recent changes") + _h(4, "August 15, 2025") + "<p>No version.</p>", "no 'Bot API X.Y'"),
    ],
)
def test_header_errors(body: str, message: str) -> None:
    with pytest.raises(DocsParseError, match=message):
        parse_header(sections(parse_html(_page(body))))


# --- types from snippets -----------------------------------------------------------------------------------------


def test_type_with_fields() -> None:
    (type_def,) = _types(
        _h(4, "Thing")
        + '<p>This <a href="#x">object</a> is a <strong>thing</strong>.<br>Second line &amp; more.</p>'
        + _table(
            ("id", "Integer", "Unique id"),
            ("tags", 'Array of <a href="#tag">Tag</a>', "<em>Optional</em>. Tags, if any"),
            ("value", "Integer or String", "<em>Optional</em>.Value without a space"),
        )
        + "<p>Note after the table.</p>"
    )
    assert type_def == TypeDef(
        name="Thing",
        description="This object is a thing.\nSecond line & more.\n\nNote after the table.",
        fields=(
            Field(name="id", type=Primitive(name="Integer"), required=True, description="Unique id"),
            Field(name="tags", type=ArrayOf(item=TypeName(name="Tag")), required=False, description="Tags, if any"),
            Field(
                name="value",
                type=OneOf(options=(Primitive(name="Integer"), Primitive(name="String"))),
                required=False,
                description="Value without a space",
            ),
        ),
        section="Available types",
    )


def test_abstract_type() -> None:
    types = _types(
        _h(4, "Shape")
        + "<p>It can be one of</p>"
        + '<ul>\n<li><a href="#circle">Circle</a></li>\n<li><a href="#square">Square</a></li>\n</ul>'
        + _h(4, "Circle")
        + "<p>A circle. Holds no information.</p>"
        + _h(4, "Square")
        + "<p>A square. Holds no information.</p>"
    )
    assert types[0] == TypeDef(
        name="Shape", description="It can be one of", members=("Circle", "Square"), section="Available types"
    )


def test_list_that_is_not_a_union_stays_in_description() -> None:
    (type_def,) = _types(
        _h(4, "Note") + "<p>Rules:</p><ul><li>one <em>thing</em></li><li>another</li></ul><p>Holds no information.</p>"
    )
    assert type_def.members == ()
    assert type_def.description == "Rules:\n\n- one thing\n- another\n\nHolds no information."


def test_emoji_images_keep_alt_other_images_dropped() -> None:
    (type_def,) = _types(
        _h(4, "Dice")
        + '<p>Shows <img class="emoji" src="x.png" alt="\U0001f3b2"/> dice. Holds no information.</p>'
        + '<div class="blog_image_wrap"><a href="#"><img src="y.png" alt="TITLE"/></a></div>'
    )
    assert type_def.description == "Shows \U0001f3b2 dice. Holds no information."


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (_h(4, "Bad") + _table(("x", "Integer", "X"), header=("Parameter", "Type", "Description")), "table header"),
        (_h(4, "Bad") + _table(("x", "Integer", "X")) + _table(("y", "Integer", "Y")), "2 tables"),
        (_h(4, "Bad") + _table(("x", "integer", "X")), "field 'x' of 'Bad'"),
        (_h(4, "Bad") + '<ul><li><a href="#gone">Gone</a></li></ul>', "undocumented subtypes"),
        (
            _h(4, "Twice") + "<p>Holds no information.</p>" + _h(4, "Twice") + "<p>Holds no information.</p>",
            "more than once",
        ),
        (_h(4, "Bad") + "<p>A thing.</p>", "type 'Bad' has no field table, no list of subtypes"),
        (
            _h(4, "Bad")
            + "<table><thead><tr><th>Field</th><th>Type</th><th>Description</th></tr></thead>"
            + "<tbody><tr><td>x</td><td>Integer</td></tr></tbody></table>",
            "row with 2 cells",
        ),
        (_h(4, "Bad") + "<table><tr><td>x</td></tr></table>", "without <thead>"),
        (
            _h(4, "Bad") + _table(("x", "Integer", "X")) + '<ul><li><a href="#bad">Bad</a></li></ul>',
            "both a field table and a list",
        ),
    ],
)
def test_type_errors(body: str, message: str) -> None:
    with pytest.raises(DocsParseError, match=message):
        _types(body)


# --- html tree ---------------------------------------------------------------------------------------------------


def test_html_tree_tolerates_stray_and_unclosed_tags() -> None:
    root = parse_html("<div><p>a<br>b</span></p><p>c<img src='x'></div>")
    div = root.find("div")
    assert div is not None
    assert [e.tag for e in div.elements] == ["p", "p"]
    assert text(div) == "a\nb\nc"
    assert root.find("p", id="missing") is None
