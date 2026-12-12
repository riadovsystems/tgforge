from functools import cache
from pathlib import Path

import pytest
from codegen.html_tree import parse_html
from codegen.parser import DocsParseError, parse_docs, parse_methods, parse_returns, sections
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeName, TypeRef, decode, encode

FIXTURE = Path(__file__).parent / "fixtures" / "bot_api.html"


@cache
def _spec() -> Spec:
    return parse_docs(FIXTURE.read_text(encoding="utf-8"))


def _method(name: str) -> Method:
    return next(m for m in _spec().methods if m.name == name)


def _h(level: int, title: str) -> str:
    anchor = title.lower().replace(" ", "-")
    link = f'<a class="anchor" name="{anchor}" href="#{anchor}"><i class="anchor-icon"></i></a>'
    return f"<h{level}>{link}{title}</h{level}>"


_PARAMETER_HEADER = ("Parameter", "Type", "Required", "Description")


def _table(*rows: tuple[str, ...], header: tuple[str, ...] = _PARAMETER_HEADER) -> str:
    head = "".join(f"<th>{cell}</th>" for cell in header)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<table class="table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def _methods(body: str, known_types: set[str] | None = None) -> tuple[Method, ...]:
    page = f'<html><body><div id="dev_page_content">{_h(3, "Available methods")}{body}</div></body></html>'
    return parse_methods(sections(parse_html(page)), known_types)


# --- the recorded docs -------------------------------------------------------------------------------------------


def test_fixture_method_count() -> None:
    names = [m.name for m in _spec().methods]
    assert len(names) == 194
    assert names[0] == "getUpdates"  # documented under "Getting updates", before "Available methods"
    assert names[-1] == "getGameHighScores"
    assert all(name[0].islower() for name in names)
    assert len(set(names)) == len(names)


def test_fixture_every_method_has_a_known_return_type() -> None:
    known = {t.name for t in _spec().types}

    def names(ref: TypeRef) -> list[str]:
        if isinstance(ref, TypeName):
            return [ref.name]
        if isinstance(ref, ArrayOf):
            return names(ref.item)
        if isinstance(ref, OneOf):
            return [n for option in ref.options for n in names(option)]
        return []

    for method in _spec().methods:
        assert method.returns is not None
        assert set(names(method.returns)) <= known, method.name


def test_fixture_get_me() -> None:
    get_me = _method("getMe")
    assert get_me.parameters == ()
    assert get_me.returns == TypeName(name="BotFullInfo")
    assert get_me.description.startswith("A simple method for testing your bot's authentication token.")


def test_fixture_methods_without_parameters() -> None:
    assert {m.name for m in _spec().methods if not m.parameters} >= {"getMe", "logOut", "close", "getWebhookInfo"}


def test_fixture_send_message() -> None:
    send_message = _method("sendMessage")
    assert send_message.description == (
        "Use this method to send text messages. On success, the sent Message is returned."
    )
    assert send_message.returns == TypeName(name="Message")
    chat_id = next(p for p in send_message.parameters if p.name == "chat_id")
    assert chat_id.type == OneOf(options=(Primitive(name="Integer"), Primitive(name="String")))
    text = next(p for p in send_message.parameters if p.name == "text")
    assert text == Field(name="text", type=Primitive(name="String"), required=True, description=text.description)
    assert text.description.startswith("Text of the message to be sent")
    entities = next(p for p in send_message.parameters if p.name == "entities")
    assert entities.type == ArrayOf(item=TypeName(name="MessageEntity"))
    assert not entities.required
    assert [p.name for p in send_message.parameters if p.required] == ["text"]


def test_fixture_send_media_group() -> None:
    send_media_group = _method("sendMediaGroup")
    assert send_media_group.returns == ArrayOf(item=TypeName(name="Message"))
    media = next(p for p in send_media_group.parameters if p.name == "media")
    assert media.required
    assert isinstance(media.type, ArrayOf)
    assert isinstance(media.type.item, OneOf)
    assert TypeName(name="InputMediaPhoto") in media.type.item.options


@pytest.mark.parametrize(
    ("name", "returns"),
    [
        ("getUpdates", ArrayOf(item=TypeName(name="Update"))),
        ("setWebhook", Primitive(name="True")),
        ("getWebhookInfo", TypeName(name="WebhookInfo")),
        ("forwardMessages", ArrayOf(item=TypeName(name="MessageId"))),
        ("copyMessage", TypeName(name="MessageId")),
        ("exportChatInviteLink", Primitive(name="String")),
        ("createChatInviteLink", TypeName(name="ChatInviteLink")),
        ("getChatMemberCount", Primitive(name="Integer")),
        ("createForumTopic", TypeName(name="ForumTopic")),
        ("answerCallbackQuery", Primitive(name="True")),
        ("getMyName", TypeName(name="BotName")),
        ("getAvailableGifts", TypeName(name="Gifts")),
        ("getBusinessAccountStarBalance", TypeName(name="StarAmount")),
        ("editMessageText", OneOf(options=(TypeName(name="Message"), Primitive(name="True")))),
        ("setGameScore", OneOf(options=(TypeName(name="Message"), Primitive(name="True")))),
        ("stopPoll", TypeName(name="Poll")),
        ("uploadStickerFile", TypeName(name="File")),
        ("getGameHighScores", ArrayOf(item=TypeName(name="GameHighScore"))),
    ],
)
def test_fixture_return_types(name: str, returns: TypeRef) -> None:
    assert _method(name).returns == returns


@pytest.mark.parametrize(
    ("name", "section"),
    [
        ("getUpdates", "Getting updates"),
        ("sendMessage", "Available methods"),
        ("editMessageText", "Updating messages"),
        ("sendSticker", "Stickers"),
        ("answerInlineQuery", "Inline mode"),
        ("sendInvoice", "Payments"),
        ("sendGame", "Games"),
    ],
)
def test_fixture_methods_record_their_docs_section(name: str, section: str) -> None:
    """The ``###`` section (``h3`` chapter) a method is documented in (DEC-163)."""
    assert _method(name).section == section


def test_every_fixture_method_has_a_docs_section() -> None:
    assert all(method.section for method in _spec().methods)


def test_fixture_methods_round_trip_through_spec_format() -> None:
    assert decode(encode(_spec())).methods == _spec().methods


# --- inline snippets ---------------------------------------------------------------------------------------------


def test_method_with_parameters() -> None:
    (method,) = _methods(
        _h(4, "sendThing")
        + "<p>Use this method to send a <em>thing</em>. On success, the sent <a href='#message'>Message</a> is"
        " returned.</p>"
        + _table(
            ("chat_id", "Integer or String", "Yes", "Target chat"),
            ("items", "Array of String", "Optional", "Items &amp; more"),
        )
    )
    assert method == Method(
        name="sendThing",
        description="Use this method to send a thing. On success, the sent Message is returned.",
        parameters=(
            Field(
                name="chat_id",
                type=OneOf(options=(Primitive(name="Integer"), Primitive(name="String"))),
                required=True,
                description="Target chat",
            ),
            Field(
                name="items", type=ArrayOf(item=Primitive(name="String")), required=False, description="Items & more"
            ),
        ),
        returns=TypeName(name="Message"),
        section="Available methods",
    )


def test_method_without_parameters() -> None:
    (method,) = _methods(_h(4, "logOut") + "<p>Requires no parameters. Returns <em>True</em> on success.</p>")
    assert method.parameters == ()
    assert method.returns == Primitive(name="True")


@pytest.mark.parametrize(
    ("sentence", "returns"),
    [
        ("Returns True on success.", Primitive(name="True")),
        ("Returns Integer on success.", Primitive(name="Integer")),
        ("Returns a ChatFullInfo object on success.", TypeName(name="ChatFullInfo")),
        ("Returns an Array of Update objects.", ArrayOf(item=TypeName(name="Update"))),
        ("Returns a Gifts object.", TypeName(name="Gifts")),
        ("Returns Story on success.", TypeName(name="Story")),
        ("Returns the uploaded File on success.", TypeName(name="File")),
        ("Returns the MessageId of the sent message on success.", TypeName(name="MessageId")),
        ("Returns the new invite link as String on success.", Primitive(name="String")),
        ("Returns the edited invite link as a ChatInviteLink object.", TypeName(name="ChatInviteLink")),
        ("Returns information about the bot in the form of a BotFullInfo object.", TypeName(name="BotFullInfo")),
        ("Returns information about the created topic as a ForumTopic object.", TypeName(name="ForumTopic")),
        ("On success, True is returned.", Primitive(name="True")),
        ("On success, the stopped Poll is returned.", TypeName(name="Poll")),
        ("On success, a File object is returned.", TypeName(name="File")),
        ("On success, an Array of Message objects that were sent is returned.", ArrayOf(item=TypeName(name="Message"))),
        (
            "On success, an Array of MessageId of the sent messages is returned.",
            ArrayOf(item=TypeName(name="MessageId")),
        ),
        ("On success, returns a WebhookInfo object.", TypeName(name="WebhookInfo")),
        (
            "On success, if the edited message is not an inline message, the edited Message is returned; otherwise, "
            "True is returned.",
            OneOf(options=(TypeName(name="Message"), Primitive(name="True"))),
        ),
        (
            "On success, if the message is not an inline message, the Message is returned; "
            "otherwise, True is returned.",
            OneOf(options=(TypeName(name="Message"), Primitive(name="True"))),
        ),
    ],
)
def test_return_sentence_forms(sentence: str, returns: TypeRef) -> None:
    assert parse_returns(f"Use this method to do it. {sentence} Notes follow.", "m") == returns


def test_return_distractor_sentences_are_ignored() -> None:
    description = (
        "Returns the gifts owned by a chat. The method will return error 429 sometimes. "
        "Returns OwnedGifts on success. Returns an error if the score is too low. "
        "If commands aren't set, an empty list is returned."
    )
    assert parse_returns(description, "m") == TypeName(name="OwnedGifts")


@pytest.mark.parametrize(
    ("description", "message"),
    [
        ("Use this method to do it.", r"no known return-type sentence in method 'm'; sentences: \[\]"),
        ("Returns whatever the server feels like.", "no known return-type sentence in method 'm'"),
        ("On success, a Message or a Story is returned.", "no known return-type sentence"),
        ("Returns True on success. On success, a Message is returned.", "several return-type sentences in method 'm'"),
    ],
)
def test_return_errors(description: str, message: str) -> None:
    with pytest.raises(DocsParseError, match=message):
        parse_returns(description, "m")


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (
            _h(4, "doIt") + "<p>Returns True on success.</p>" + _table() + _table(),
            "method 'doIt' has 2 tables",
        ),
        (
            _h(4, "doIt") + "<p>Returns True on success.</p>" + _table(header=("Field", "Type", "Description")),
            "method 'doIt' has table header",
        ),
        (
            _h(4, "doIt") + "<p>Returns True on success.</p>" + _table(("a", "Integer", "Maybe", "x")),
            "parameter 'a' of 'doIt' has Required 'Maybe'",
        ),
        (
            _h(4, "doIt") + "<p>Returns True on success.</p>" + _table(("a", "integer", "Yes", "x")),
            "parameter 'a' of 'doIt'",
        ),
        (
            _h(4, "doIt")
            + "<p>Returns True on success. Requires no parameters.</p>"
            + _h(4, "doIt")
            + "<p>Returns True on success. Requires no parameters.</p>",
            r"methods documented more than once: \['doIt'\]",
        ),
        (
            _h(4, "doIt") + "<p>Does it. Requires no parameters.</p>",
            "no known return-type sentence in method 'doIt'",
        ),
        (
            _h(4, "doIt") + "<p>Returns True on success.</p>",
            "method 'doIt' has no parameter table and no 'Requires no parameters' sentence",
        ),
    ],
)
def test_method_errors(body: str, message: str) -> None:
    with pytest.raises(DocsParseError, match=message):
        _methods(body)


def test_return_type_must_be_documented_when_types_are_known() -> None:
    body = _h(4, "getThing") + "<p>Returns a Thing object. Requires no parameters.</p>"
    assert _methods(body)[0].returns == TypeName(name="Thing")
    with pytest.raises(DocsParseError, match=r"method 'getThing' returns undocumented types \['Thing'\]"):
        _methods(body, known_types={"Message"})
