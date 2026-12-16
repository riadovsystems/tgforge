"""Tests for the generated ``errors.py``: hierarchy, named errors, the ``error_for`` lookup and generator checks."""

from __future__ import annotations

import json
import pickle
import re
import subprocess
import sys
import types
from pathlib import Path

import msgspec
import pytest
from codegen import generator
from codegen.error_names import MAX_NAME_LENGTH, NamingError, entry_names
from codegen.errors_catalogue import Entry, read_catalogue, read_pending
from codegen.generator import (
    BASE_ERRORS,
    GenerationError,
    Wrapper,
    _check_wrapped,  # pyright: ignore[reportPrivateUsage]
    error_parent,
    error_plan,
    main,
    named_errors,
    pattern_find,
    pattern_matches,
    render,
)
from codegen.overrides import ErrorDef, Overrides
from codegen.overrides import load as load_overrides
from codegen.spec import Field, Spec, decode

import tgforge._generated as generated
from tgforge._generated import errors as e
from tgforge._generated.types import ResponseParameters

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "bot_api.json"
SPEC = decode(SPEC_PATH.read_bytes())
OVERRIDES = load_overrides(ROOT / "spec" / "overrides.yaml")
HAND = [error for error in OVERRIDES.errors if not error.entry]  # the named errors by hand (DEC-185)
CATALOGUE = read_catalogue((ROOT / "spec" / "bot_api_errors.json").read_bytes())
TAKEN = set(generated.__all__) - set(e.__all__)  # the public names of the other generated modules
RESPONSE_PARAMETERS = next(typedef for typedef in SPEC.types if typedef.name == "ResponseParameters")


def _error(name: str, code: int, description: str, hint: str = "Do something.") -> ErrorDef:
    return ErrorDef(name=name, error_code=code, description=description, hint=hint)


def _small_spec(*extra_fields: Field, with_parameters: bool = True) -> Spec:
    typedefs = ()
    if with_parameters:
        typedefs = (msgspec.structs.replace(RESPONSE_PARAMETERS, fields=extra_fields or RESPONSE_PARAMETERS.fields),)
    return Spec(version="1.0", release_date=SPEC.release_date, types=typedefs, methods=())


def _module(*errors: ErrorDef, catalogue: tuple[Entry, ...] = ()) -> types.ModuleType:
    """Execute ``errors.py`` rendered for ``errors`` (it imports nothing from the package at runtime)."""
    source = render(_small_spec(), Overrides(errors=errors), catalogue)["errors.py"]
    module = types.ModuleType("errors_under_test")
    exec(compile(source, "errors.py", "exec"), module.__dict__)  # noqa: S102 - our own output
    return module


# --- the committed module ------------------------------------------------------------------------------------------


def test_hierarchy() -> None:
    for name in ("BadRequest", "Unauthorized", "Forbidden", "NotFound", "Conflict", "TooManyRequests", "ServerError"):
        assert getattr(e, name).__mro__[1] is e.TelegramError, name
    assert issubclass(e.TelegramError, Exception)
    assert e.ERROR_CLASSES == {
        400: e.BadRequest,
        401: e.Unauthorized,
        403: e.Forbidden,
        404: e.NotFound,
        409: e.Conflict,
        429: e.TooManyRequests,
    }


@pytest.mark.parametrize("error", HAND, ids=lambda error: error.name)
def test_named_errors_follow_overrides(error: ErrorDef) -> None:
    cls = getattr(e, error.name)
    assert cls.__bases__ == (e.ERROR_CLASSES[error.error_code],)
    assert cls.hint == error.hint
    assert error.hint in " ".join((cls.__doc__ or "").split())
    for pattern in (error.description, *error.also_descriptions):
        assert e.error_class(error.error_code, pattern) is cls
        assert f"“{pattern}”" in (cls.__doc__ or "")
    assert error.name in e.__all__


def test_lookup_table_order() -> None:
    table = [(code, pattern, cls.__name__) for code, pattern, cls in e.NAMED_ERRORS]
    assert table == named_errors(OVERRIDES, SPEC, CATALOGUE, TAKEN)
    # per code (DEC-187, DEC-189, DEC-192): the rows by hand in 10.5.0's order, a wrapper by hand's nested rows right
    # before its own; the wrappers from the catalogue and their nested rows; then the rest; longer patterns first
    plan = error_plan(OVERRIDES, SPEC, CATALOGUE, TAKEN)
    hand = {error.name for error in plan.hand}

    def family(row: tuple[int, str, str], by_hand: bool) -> bool:
        return any(
            w.by_hand is by_hand and (row[1] == w.pattern or row[1].startswith(f"{w.pattern}: ")) for w in plan.wrappers
        )

    def group(row: tuple[int, str, str]) -> int:
        return 0 if family(row, True) else 1 if row[2] in hand else 2 if family(row, False) else 3

    def anchor(row: tuple[int, str, str]) -> str:
        """A row by hand sorts by its own pattern, a wrapper by hand's nested row by the wrapper's (DEC-192)."""
        return next((w.pattern for w in plan.wrappers if w.by_hand and row[1].startswith(f"{w.pattern}: ")), row[1])

    def key(row: tuple[int, str, str]) -> tuple[int, int, int, str, bool, int, str]:
        if group(row) > 1:
            return (row[0], group(row), 0, "", False, -len(row[1]), row[1])
        return (row[0], 0, -len(anchor(row)), anchor(row), row[1] == anchor(row), -len(row[1]), row[1])

    assert table == sorted(table, key=key)
    # 10.5.0's order among the rows by hand: a longer one comes before "can't parse entities" and its nested rows
    patterns = [row[1] for row in table]
    assert patterns.index("group chat was upgraded to a supergroup chat") < patterns.index(
        "can't parse entities: unclosed start tag"
    )
    assert patterns.index("can't parse entities: unclosed start tag") < patterns.index("can't parse entities")
    assert patterns.index("can't parse entities") < patterns.index("message is too long")
    assert group((400, "can't parse entities", "CantParseEntities")) == 0
    assert group((400, "message text is empty", "MessageTextIsEmpty")) == 1
    assert (400, "invalid file http url specified: ", "InvalidFileHttpUrlSpecified") in table
    assert group((400, "can't parse sticker: ", "CantParseSticker")) == 2
    assert group((400, "can't parse sticker json object", "CantParseStickerJsonObject")) == 3
    # a nested class has two rows: inside the wrapper's text and alone (DEC-187); one whose own pattern starts with the
    # wrapper's ("wrong remote file identifier specified: can't unserialize it") has that one row
    wrapper_of = {w.name: w.pattern for w in error_plan(OVERRIDES, SPEC, CATALOGUE, TAKEN).wrappers}
    rows = sum(
        1
        + len(error.also_descriptions)
        + bool(error.parent and not error.entry.startswith(f"{wrapper_of[error.parent]}: "))
        for error in OVERRIDES.errors
        if not error.inside  # no class, no row (DEC-192)
    )
    assert len(table) == rows


def test_also_descriptions_add_rows_for_the_same_class() -> None:
    error = ErrorDef(
        name="ButtonUrlInvalid",
        error_code=400,
        description="button_url_invalid",
        also_descriptions=("inline keyboard button url",),
        hint="Fix the URL.",
    )
    module = _module(error)
    assert [(code, pattern, cls.__name__) for code, pattern, cls in module.NAMED_ERRORS] == [
        (400, "inline keyboard button url", "ButtonUrlInvalid"),
        (400, "button_url_invalid", "ButtonUrlInvalid"),
    ]
    assert "“button_url_invalid” or “inline keyboard button url”" in module.ButtonUrlInvalid.__doc__


@pytest.mark.parametrize(
    ("code", "description", "expected"),
    [
        (400, "Bad Request: chat not found", "ChatNotFound"),
        (400, "Bad Request: user not found", "UserNotFound"),
        (
            400,
            "Bad Request: message is not modified: specified new message content and reply markup are exactly the "
            "same as a current content and reply markup of the message",
            "MessageNotModified",
        ),
        (400, "Bad Request: message to edit not found", "MessageToEditNotFound"),
        (400, "Bad Request: message can't be edited", "MessageCantBeEdited"),
        (400, "Bad Request: message to delete not found", "MessageToDeleteNotFound"),
        (400, "Bad Request: message can't be deleted", "MessageCantBeDeleted"),
        (400, "Bad Request: message to be replied not found", "ReplyMessageNotFound"),
        (400, "Bad Request: message text is empty", "MessageTextIsEmpty"),
        (400, "Bad Request: message is too long", "MessageIsTooLong"),
        (400, 'Bad Request: can\'t parse entities: Unsupported start tag "b1" at byte offset 0', "UnsupportedStartTag"),
        (400, "Bad Request: can't parse entities: Wrong Markdown version specified", "CantParseEntities"),
        (
            400,
            "Bad Request: query is too old and response timeout expired or query ID is invalid",
            "QueryIsTooOld",
        ),
        (400, "Bad Request: group chat was upgraded to a supergroup chat", "ChatMigrated"),
        (400, "Bad Request: wrong file identifier/HTTP URL specified", "WrongFileIdentifier"),
        (400, "Bad Request: BUTTON_DATA_INVALID", "ButtonDataInvalid"),
        (400, "Bad Request: not enough rights to restrict/unrestrict chat member", "NotEnoughRights"),
        (400, "Bad Request: not enough rights to send text messages to the chat", "NotEnoughRightsToSend"),
        (403, "Forbidden: bot was blocked by the user", "BotBlocked"),
        (403, "Forbidden: bot was kicked from the supergroup chat", "BotKicked"),
        (403, "Forbidden: bot was kicked from the group chat", "BotKicked"),
        (403, "Forbidden: bot is not a member of the channel chat", "BotNotMember"),
        (403, "Forbidden: bot can't initiate conversation with a user", "CantInitiateConversation"),
        (403, "Forbidden: user is deactivated", "UserDeactivated"),
        (
            409,
            "Conflict: terminated by other getUpdates request; make sure that only one bot instance is running",
            "TerminatedByOtherGetUpdates",
        ),
        (
            409,
            "Conflict: can't use getUpdates method while webhook is active; use deleteWebhook to delete the webhook "
            "first",
            "WebhookActive",
        ),
        # fallbacks: by code, 5xx, anything else
        (400, "Bad Request: something new", "BadRequest"),
        (401, "Unauthorized", "Unauthorized"),
        (403, "Forbidden: something new", "Forbidden"),
        (404, "Not Found", "NotFound"),
        (409, "Conflict: something new", "Conflict"),
        (429, "Too Many Requests: retry after 5", "TooManyRequests"),
        (500, "Internal Server Error", "ServerError"),
        (502, "Bad Gateway", "ServerError"),
        (599, "", "ServerError"),
        (418, "I'm a teapot", "TelegramError"),
        (600, "Bad Request: chat not found", "TelegramError"),
        # a known description under another code is not that named error
        (403, "Forbidden: chat not found", "Forbidden"),
        # case-insensitive
        (400, "BAD REQUEST: CHAT NOT FOUND", "ChatNotFound"),
    ],
)
def test_error_class(code: int, description: str, expected: str) -> None:
    assert e.error_class(code, description).__name__ == expected
    error = e.error_for(code, description)
    assert type(error).__name__ == expected
    assert (error.error_code, error.description, error.parameters) == (code, description, None)


def test_message_says_what_to_do() -> None:
    error = e.error_for(400, "Bad Request: chat not found")
    assert isinstance(error, e.ChatNotFound)
    assert isinstance(error, e.BadRequest)
    assert str(error) == f"Bad Request: chat not found (error_code 400). {e.ChatNotFound.hint}"
    assert str(e.error_for(418, "teapot")) == f"teapot (error_code 418). {e.TelegramError.hint}"


def test_response_parameters() -> None:
    flood = e.error_for(429, "Too Many Requests: retry after 7", ResponseParameters(retry_after=7))
    assert isinstance(flood, e.TooManyRequests)
    assert (flood.retry_after, flood.migrate_to_chat_id) == (7, None)
    migrated = e.error_for(
        400, "Bad Request: group chat was upgraded to a supergroup chat", ResponseParameters(migrate_to_chat_id=-1001)
    )
    assert isinstance(migrated, e.ChatMigrated)
    assert (migrated.retry_after, migrated.migrate_to_chat_id) == (None, -1001)
    plain = e.error_for(400, "Bad Request: chat not found")
    assert (plain.retry_after, plain.migrate_to_chat_id) == (None, None)


def test_errors_pickle() -> None:
    error = e.error_for(429, "Too Many Requests: retry after 7", ResponseParameters(retry_after=7))
    copy = pickle.loads(pickle.dumps(error))  # noqa: S301 - our own data
    assert type(copy) is e.TooManyRequests
    assert (copy.error_code, copy.description, copy.parameters, str(copy)) == (
        429,
        error.description,
        error.parameters,
        str(error),
    )


# --- generator rules -----------------------------------------------------------------------------------------------


def test_most_specific_pattern_wins_regardless_of_file_order() -> None:
    general = _error("MessageNotFound", 400, "message not found")
    specific = _error("ReplyMessageNotFound", 400, "reply message not found")
    for order in ((general, specific), (specific, general)):
        module = _module(*order)
        assert module.error_class(400, "Bad Request: reply message not found") is module.ReplyMessageNotFound
        assert module.error_class(400, "Bad Request: message not found") is module.MessageNotFound
        assert [row[2].__name__ for row in module.NAMED_ERRORS] == ["ReplyMessageNotFound", "MessageNotFound"]


def test_named_server_error_subclasses_server_error() -> None:
    module = _module(_error("GatewayTimeout", 504, "gateway timeout"))
    assert module.GatewayTimeout.__bases__ == (module.ServerError,)
    assert module.error_class(504, "Gateway Timeout") is module.GatewayTimeout
    assert module.error_class(502, "Gateway Timeout") is module.ServerError


def test_no_named_errors() -> None:
    module = _module()
    assert module.NAMED_ERRORS == ()
    assert module.error_class(400, "Bad Request: chat not found") is module.BadRequest


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (_error("BadRequest", 400, "x"), "error BadRequest: the name is used by errors.py itself"),
        (_error("TelegramError", 400, "x"), "error TelegramError: the name is used by errors.py itself"),
        (_error("NAMED_ERRORS", 400, "x"), "the name is used by errors.py itself"),
        (_error("Teapot", 418, "x"), "error_code 418 has no base class in errors.py"),
    ],
)
def test_bad_named_error_raises(error: ErrorDef, message: str) -> None:
    with pytest.raises(GenerationError, match=message):
        render(_small_spec(), Overrides(errors=(error,)))


@pytest.mark.parametrize("name", ["ChatMember", "Message"])
def test_named_error_clashing_with_a_spec_type_raises(name: str) -> None:
    with pytest.raises(GenerationError, match=f"error {name}: clashes with Bot API type {name}"):
        render(SPEC, Overrides(errors=(_error(name, 400, "x"),)))


def test_spec_without_response_parameters() -> None:
    assert "errors.py" not in render(_small_spec(with_parameters=False))
    with pytest.raises(GenerationError, match="the spec has no ResponseParameters type"):
        render(_small_spec(with_parameters=False), Overrides(errors=(_error("A", 400, "x"),)))


def test_response_parameters_must_have_the_copied_fields() -> None:
    only_retry = next(item for item in RESPONSE_PARAMETERS.fields if item.name == "retry_after")
    with pytest.raises(GenerationError, match=r"no field\(s\) \['migrate_to_chat_id'\]"):
        render(_small_spec(only_retry))


def _ruff(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed arguments, local ruff
        [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml")],
        capture_output=True,
        text=True,
        check=False,
    )


def test_long_hints_stay_ruff_clean(tmp_path: Path) -> None:
    hints = [
        "Short.",
        "x" * 90 + " fits on its own line inside parentheses",
        " ".join(["A rather long hint that must be split over several string literals."] * 5),
    ]
    errors = tuple(_error(f"Error{index}", 400, f"pattern {index}", hint) for index, hint in enumerate(hints))
    path = tmp_path / "errors.py"
    path.write_bytes(render(_small_spec(), Overrides(errors=errors))["errors.py"])
    check = _ruff("format", "--check", "--diff", str(path))
    assert check.returncode == 0, check.stdout + check.stderr
    lint = _ruff("check", "--no-cache", str(path))
    assert lint.returncode == 0, lint.stdout + lint.stderr
    module = _module(*errors)
    assert [module.Error0.hint, module.Error1.hint, module.Error2.hint] == hints


def test_base_errors_are_the_documented_hierarchy() -> None:
    assert [base.name for base in BASE_ERRORS] == [
        "TelegramError",
        "BadRequest",
        "Unauthorized",
        "Forbidden",
        "NotFound",
        "Conflict",
        "TooManyRequests",
        "ServerError",
    ]


# --- CLI -----------------------------------------------------------------------------------------------------------


def test_cli_reports_bad_overrides(tmp_path: Path, capsys) -> None:
    bad = tmp_path / "overrides.yaml"
    bad.write_bytes(b"errors:\n  - name: ChatNotFound\n    oops: 1\n")
    out = tmp_path / "out"
    assert main(["--spec", str(SPEC_PATH), "--out", str(out), "--overrides", str(bad)]) == 1
    assert "unknown field `oops`" in capsys.readouterr().err
    assert not out.exists()


def test_cli_overrides_default_to_the_spec_directory(tmp_path: Path, capsys) -> None:
    spec = tmp_path / "bot_api.json"
    spec.write_bytes(SPEC_PATH.read_bytes())
    out = tmp_path / "out"
    assert main(["--spec", str(spec), "--out", str(out)]) == 1  # no overrides.yaml next to it
    assert "overrides.yaml" in capsys.readouterr().err
    (tmp_path / "overrides.yaml").write_bytes(b"errors:\n  - {name: A, error_code: 400, description: a, hint: B.}\n")
    assert main(["--spec", str(spec), "--out", str(out)]) == 1  # no bot_api_errors.json next to it
    assert "bot_api_errors.json" in capsys.readouterr().err
    (tmp_path / "bot_api_errors.json").write_bytes(b'{"errors": []}\n')
    assert main(["--spec", str(spec), "--out", str(out)]) == 0
    assert b"class A(BadRequest):" in (out / "errors.py").read_bytes()
    assert capsys.readouterr().err == (
        "errors.py: 1 named errors by hand (matching 0 catalogue entries), 0 named from the catalogue, 0 catalogue "
        "entries without a hint (no class yet)\n"
    )


def test_cli_counts_the_committed_catalogue(tmp_path: Path, capsys) -> None:
    assert main(["--spec", str(SPEC_PATH), "--out", str(tmp_path / "out")]) == 0
    plan = error_plan(OVERRIDES, SPEC, CATALOGUE, TAKEN)
    out = capsys.readouterr().err
    assert out.startswith(f"errors.py: {len(HAND)} named errors by hand (matching {len(plan.covered)} catalogue")
    assert f"{len(plan.without_hint)} catalogue entries without a hint (no class yet)" in out
    assert len(plan.covered) + len(plan.catalogue) + len(plan.absorbed) + len(plan.without_hint) == len(CATALOGUE)


# --- named errors from the error catalogue (DEC-185) --------------------------------------------------------------

_PREFIXES = {400: "Bad Request", 403: "Forbidden", 404: "Not Found", 409: "Conflict"}


def _entry(code: int, pattern: str, *texts: str, mtproto: bool = False) -> Entry:
    sent = texts or (f"{_PREFIXES[code]}: {pattern.upper() if mtproto else pattern}",)
    return Entry(code, pattern, sent, ("telegram-bot-api/Client.cpp:1",), "messages", mtproto)


def _names(*entries: Entry, taken: tuple[str, ...] = ()) -> list[str]:
    names = entry_names(entries, taken, error_parent)
    return [names[entry] for entry in entries]


@pytest.mark.parametrize(
    ("entry", "name"),
    [
        # an MTProto code: its parts, never shortened
        (_entry(400, "reply_markup_invalid", mtproto=True), "ReplyMarkupInvalid"),
        (_entry(400, "user_is_bot", mtproto=True), "UserIsBot"),
        # the words of the text as sent: one-case words capitalized, mixed-case words keep their capitals
        (
            _entry(400, "anchor name must be encoded in utf-8", "Bad Request: anchor name must be encoded in UTF-8"),
            "AnchorNameMustBeEncodedInUtf8",
        ),
        (
            _entry(400, "botcommandscope must be an object", "Bad Request: botCommandScope must be an Object"),
            "BotCommandScopeMustBeObject",
        ),
        (_entry(400, "can't parse botcommand", "Bad Request: can't parse BotCommand: …"), "CantParseBotCommand"),
        # articles dropped, "'s" dropped, the placeholder never part of the pattern
        (
            _entry(
                400,
                "animated sticker must be uploaded as an inputfile",
                "Bad Request: animated sticker must be uploaded as an InputFile",
            ),
            "AnimatedStickerMustBeUploadedAsInputFile",
        ),
        (_entry(400, "can't use the bot's username"), "CantUseBotUsername"),
        # the length cap: the first clause, then whole words up to MAX_NAME_LENGTH
        (
            _entry(400, "can't restrict members in the chat; users must be banned in the corresponding channel chat"),
            "CantRestrictMembersInChat",
        ),
        (
            _entry(
                400,
                "text contains invalid unicode characters after decoding html entities, check for unmatched "
                "surrogate code units",
            ),
            "TextContainsInvalidUnicodeCharactersAfterDecoding",
        ),
        # a leading digit
        (_entry(400, "2fa password must be set"), "Error2faPasswordMustBeSet"),
    ],
    ids=lambda value: value.pattern if isinstance(value, Entry) else value,
)
def test_entry_name(entry: Entry, name: str) -> None:
    assert _names(entry) == [name]
    assert len(name) <= MAX_NAME_LENGTH
    assert name.isidentifier()


def test_colliding_names_take_more_words() -> None:
    base = _entry(400, "wrong remote file identifier specified")
    longer = _entry(400, "wrong remote file identifier specified: can't unserialize it")
    longest = _entry(400, "wrong remote file identifier specified: can't unserialize it. wrong last symbol")
    assert _names(base, longer, longest) == [
        "WrongRemoteFileIdentifierSpecified",
        "WrongRemoteFileIdentifierSpecifiedCantUnserializeIt",
        "WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong",
    ]


def test_colliding_names_of_other_codes_take_their_class_name() -> None:
    assert _names(_entry(400, "user is gone"), _entry(403, "user is gone"), _entry(409, "user is gone")) == [
        "UserIsGone",
        "UserIsGoneForbidden",
        "UserIsGoneConflict",
    ]


def test_colliding_names_of_one_code_take_their_stopwords_then_need_a_hand_name() -> None:
    assert _names(_entry(400, "chat is not a forum"), _entry(400, "the chat is not a forum")) == [
        "ChatIsNotAForum",
        "TheChatIsNotAForum",
    ]
    spaced = _entry(400, "can't parse keyboard button", "Bad Request: can't parse keyboard button: …")
    joined = _entry(400, "can't parse keyboardbutton", "Bad Request: can't parse KeyboardButton: …")
    # never a number (DEC-191): the generator fails, naming the entries that need a hand name in their hints
    message = (
        'are all named CantParseKeyboardButton by the rules: give "can\'t parse keyboard button", "can\'t parse '
        'keyboardbutton" a hint with a hand name'
    )
    with pytest.raises(NamingError, match=re.escape(message)):
        _names(joined, spaced)
    fixed = {spaced: "CantParsePreparedKeyboardButton", joined: "CantParseReplyKeyboardButton"}
    assert entry_names((joined, spaced), (), error_parent, fixed) == fixed


def test_taken_names_get_the_suffix_and_the_hand_names_win() -> None:
    entries = (_entry(400, "inline keyboard button", "Bad Request: inline keyboard button …"), _entry(400, "chat gone"))
    assert _names(*entries, taken=("InlineKeyboardButton", "ChatGone")) == [
        "InlineKeyboardButtonError",
        "ChatGoneError",
    ]
    with pytest.raises(NamingError, match="'chat gone' is named ChatGoneError, which is taken"):
        _names(*entries, taken=("ChatGone", "ChatGoneError"))
    with pytest.raises(NamingError, match="are all named ChatGoneError"):
        _names(_entry(400, "chat gone"), _entry(400, "chat gone error"), taken=("ChatGone",))


def test_names_never_depend_on_the_order() -> None:
    entries = [
        _entry(400, "chat is not a forum"),
        _entry(400, "the chat is not a forum"),
        _entry(403, "chat is not a forum"),
    ]
    names = entry_names(entries, (), error_parent)
    assert entry_names(list(reversed(entries)), (), error_parent) == names
    assert sorted(names.values()) == ["ChatIsNotAForum", "ChatIsNotForumForbidden", "TheChatIsNotAForum"]


def test_every_entry_of_the_committed_catalogue_has_a_name() -> None:
    plan = error_plan(OVERRIDES, SPEC, CATALOGUE, TAKEN)
    names = list(plan.names.values())
    assert len(names) == len(set(names)) == len(CATALOGUE) - len(plan.covered)
    assert all(name.isidentifier() and name[0].isupper() for name in names)
    hinted = {error.name for error in plan.catalogue}  # the entries with a hint are classes of errors.py
    assert hinted <= set(names)
    assert not set(names) & (TAKEN | (set(e.__all__) - hinted))
    by_pattern = {entry.pattern: name for entry, name in plan.names.items()}
    assert by_pattern["boosts_required"] == "BoostsRequired"
    assert by_pattern["inline keyboard button"] == "InlineKeyboardButtonError"  # a Bot API type
    assert by_pattern["menu button web app"] == "MenuButtonWebAppError"
    assert by_pattern["can't parse keyboardbutton"] == "CantParseReplyKeyboardButton"  # hand names (DEC-191)
    assert by_pattern["can't parse keyboard button"] == "CantParsePreparedKeyboardButton"
    numbered = [
        name for entry, name in plan.names.items() if (m := re.search(r"\d+$", name)) and m[0] not in entry.pattern
    ]
    assert numbered == []  # no number a collision gave (DEC-191); Utf8, And32 are the texts' own
    assert by_pattern["the chat is not a forum"] == "TheChatIsNotAForum"
    assert by_pattern["not enough rights to change the user's emoji status"] == "NotEnoughRightsToChangeUserEmojiStatus"


def test_a_hint_never_renames_another_entry() -> None:
    # Every entry has a hint since batch 10f: three hints are taken away, as entries arriving without one.
    away = {
        "expected an array of botcommand",
        "expected an array of inputmedia",
        "can't parse user identifier as a number",
    }
    without = msgspec.structs.replace(
        OVERRIDES, errors=tuple(error for error in OVERRIDES.errors if error.entry not in away)
    )
    plan = error_plan(without, SPEC, CATALOGUE, TAKEN)
    open_entries = list(plan.without_hint)
    assert sorted(entry.pattern for entry in open_entries) == sorted(away)
    hints = tuple(
        ErrorDef(entry=entry.pattern, error_code=entry.error_code, name=plan.names[entry], hint="Fix it.")
        for entry in open_entries
    )
    hinted = error_plan(Overrides(errors=(*without.errors, *hints)), SPEC, CATALOGUE, TAKEN)
    assert hinted.names == plan.names
    assert [error.name for error in hinted.catalogue if error.entry in open_entries] == [
        plan.names[entry] for entry in open_entries
    ]
    assert hinted.without_hint == ()


SMALL_CATALOGUE = (
    _entry(400, "chat not found"),
    _entry(400, "private chat not found"),
    _entry(400, "animation must be non-empty"),
    _entry(400, "media_empty", mtproto=True),
    _entry(
        400, "file of size", "Bad Request: file of size … bytes is too big", "Bad Request: file of size … is too big"
    ),
    _entry(403, "the group chat was deleted"),
)
CHAT_NOT_FOUND = _error("ChatNotFound", 400, "chat not found")


def _hint(pattern: str, code: int = 400, hint: str = "Do this.", name: str | None = None) -> ErrorDef:
    """A hint for a catalogue entry, with the name its entry gets on its own unless ``name`` is given."""
    name = _names(_entry(code, pattern))[0] if name is None else name
    return ErrorDef(entry=pattern, error_code=code, name=name, hint=hint)


def test_an_entry_with_a_hint_becomes_a_class() -> None:
    errors = (
        CHAT_NOT_FOUND,
        _hint("file of size", hint="Send a smaller file."),
        _hint("the group chat was deleted", 403),
    )
    module = _module(*errors, catalogue=SMALL_CATALOGUE)
    cls = module.FileOfSize
    assert cls.__bases__ == (module.BadRequest,)
    assert cls.hint == "Send a smaller file."
    doc = " ".join((cls.__doc__ or "").split())
    assert "containing “file of size”: Telegram sends “Bad Request: file of size … bytes is too big” or" in doc
    assert module.GroupChatWasDeleted.__bases__ == (module.Forbidden,)
    assert {"FileOfSize", "GroupChatWasDeleted", "ChatNotFound"} <= set(module.__all__)
    assert [(code, pattern, cls.__name__) for code, pattern, cls in module.NAMED_ERRORS] == [
        (400, "chat not found", "ChatNotFound"),
        (400, "file of size", "FileOfSize"),
        (403, "the group chat was deleted", "GroupChatWasDeleted"),
    ]
    for entry, expected in zip(SMALL_CATALOGUE[4:], (module.FileOfSize, module.GroupChatWasDeleted), strict=True):
        for text in entry.texts:  # every source text raises its class
            assert type(module.error_for(entry.error_code, text)) is expected
    error = module.error_for(400, "Bad Request: file of size 99 bytes is too big")
    assert str(error) == "Bad Request: file of size 99 bytes is too big (error_code 400). Send a smaller file."
    # the entries without a hint: no class, the class of their code
    assert type(module.error_for(400, "Bad Request: animation must be non-empty")) is module.BadRequest
    assert type(module.error_for(400, "Bad Request: MEDIA_EMPTY")) is module.BadRequest
    assert "AnimationMustBeNonEmpty" not in module.__all__


def test_the_report_counts_the_catalogue() -> None:
    report: list[str] = []
    render(_small_spec(), Overrides(errors=(CHAT_NOT_FOUND, _hint("media_empty"))), SMALL_CATALOGUE, report=report)
    assert report == [
        "errors.py: 1 named errors by hand (matching 2 catalogue entries), 1 named from the catalogue, 3 catalogue "
        "entries without a hint (no class yet)"
    ]


@pytest.mark.parametrize(
    ("errors", "message"),
    [
        (
            (_hint("animation is gone"),),
            "the hint for 400 'animation is gone' \\(class AnimationIsGone\\): no such entry in bot_api_errors.json; "
            "the Bot API server no longer sends it. A class is never renamed or dropped silently: remove the hint",
        ),
        (
            (_hint("animation must be non-empty", 403),),
            "the hint for 403 'animation must be non-empty' .*no such entry",
        ),
        (
            (CHAT_NOT_FOUND, _hint("private chat not found")),
            "'private chat not found': the entry is named ChatNotFound",
        ),
        (
            (ErrorDef(entry="animation must be non-empty", error_code=400, hint="Do."),),
            r"needs its class name: add `name: AnimationMustBeNonEmpty` \(kept from then on",
        ),
    ],
)
def test_bad_hint_raises(errors: tuple[ErrorDef, ...], message: str) -> None:
    with pytest.raises(GenerationError, match=message):
        render(_small_spec(), Overrides(errors=errors), SMALL_CATALOGUE)


def test_a_hint_may_not_take_a_text_from_another_named_error() -> None:
    catalogue = (
        _entry(400, "message not found, try later"),  # matched by the hand pattern "not found"
        _entry(400, "found, try later"),  # its own pattern is longer and also in the text above
        _entry(400, "message foo", "Bad Request: message foo bar baz qux"),
        _entry(400, "foo bar baz qux"),  # longer than "message foo" and in its text
    )
    hand = _error("NotFoundHere", 400, "not found")
    # a row by hand comes before every row from the catalogue (DEC-189): the longer hinted pattern can't take its text
    module = _module(hand, _hint("found, try later"), catalogue=catalogue)
    assert type(module.error_for(400, "Bad Request: message not found, try later")) is module.NotFoundHere
    assert type(module.error_for(400, "Bad Request: found, try later")) is module.FoundTryLater
    with pytest.raises(GenerationError, match="would raise FooBarBazQux, not MessageFoo"):
        render(_small_spec(), Overrides(errors=(_hint("message foo"), _hint("foo bar baz qux"))), catalogue)
    render(_small_spec(), Overrides(errors=(hand, _hint("message foo"))), catalogue)  # no conflict


# --- nested errors: a class whose text wraps another error's text (DEC-187) ---------------------------------------

WRAPPER_CATALOGUE = (
    _entry(400, "can't parse entities", "Bad Request: can't parse entities: …"),  # the wrapper's own entry
    _entry(400, "unclosed start tag at byte offset", "Bad Request: unclosed start tag at byte offset …"),
    _entry(400, "is reserved and must be escaped", "Bad Request: character '…' is reserved and must be escaped"),
    _entry(400, "invalid price for paid messages specified"),  # never wrapped, longer than the wrapper's pattern
)
PARSE = _error("CantParseEntities", 400, "can't parse entities")


def _nested(pattern: str, name: str, hint: str, parent: str = "CantParseEntities") -> ErrorDef:
    return ErrorDef(entry=pattern, error_code=400, name=name, parent=parent, hint=hint)


def test_a_nested_error_subclasses_its_wrapper_and_matches_inside_its_text() -> None:
    module = _module(
        PARSE,
        _nested("unclosed start tag at byte offset", "UnclosedStartTagAtByteOffset", "Close the tag."),
        _nested("is reserved and must be escaped", "IsReservedAndMustBeEscaped", "Escape it."),
        _hint("invalid price for paid messages specified", hint="Pay less."),
        catalogue=WRAPPER_CATALOGUE,
    )
    cls = module.UnclosedStartTagAtByteOffset
    assert cls.__bases__ == (module.CantParseEntities,)
    error = module.error_for(400, "Bad Request: can't parse entities: Unclosed start tag at byte offset 3")
    assert type(error) is cls
    assert isinstance(error, module.CantParseEntities)
    assert str(error).endswith("Close the tag.")
    # a pattern whose texts do not start with it: "…" stands for the text before it
    escaped = module.error_for(400, "Bad Request: can't parse entities: Character '.' is reserved and must be escaped")
    assert type(escaped) is module.IsReservedAndMustBeEscaped
    assert (400, "can't parse entities: …is reserved and must be escaped", escaped.__class__) in module.NAMED_ERRORS
    # an unknown inner text, and a longer pattern of a class not nested under it, leave the wrapper's class
    for inner in ("something unknown", "Invalid price for paid messages specified"):
        assert type(module.error_for(400, f"Bad Request: can't parse entities: {inner}")) is module.CantParseEntities
    assert type(module.error_for(400, "Bad Request: invalid price for paid messages specified")) is (
        module.InvalidPriceForPaidMessagesSpecified
    )
    # the nested class takes its text alone as well
    assert type(module.error_for(400, "Bad Request: Unclosed start tag at byte offset 3")) is cls
    # the wrapper and the classes nested under it come first among the rows of their code
    rows = [(pattern, cls.__name__) for code, pattern, cls in module.NAMED_ERRORS if code == 400]
    assert rows[:3] == [
        ("can't parse entities: unclosed start tag at byte offset", "UnclosedStartTagAtByteOffset"),
        ("can't parse entities: …is reserved and must be escaped", "IsReservedAndMustBeEscaped"),
        ("can't parse entities", "CantParseEntities"),
    ]


@pytest.mark.parametrize(
    ("errors", "message"),
    [
        (
            (PARSE, _nested("unclosed start tag at byte offset", "UnclosedStartTagAtByteOffset", "X.", "ChatNotFound")),
            r"parent ChatNotFound is not a named error of error_code 400 whose text wraps another",
        ),
        (
            (_nested("unclosed start tag at byte offset", "UnclosedStartTagAtByteOffset", "X."),),
            "parent CantParseEntities is not a named error",
        ),
    ],
)
def test_a_parent_must_be_a_wrapper(errors: tuple[ErrorDef, ...], message: str) -> None:
    with pytest.raises(GenerationError, match=message):
        render(_small_spec(), Overrides(errors=(CHAT_NOT_FOUND, *errors)), WRAPPER_CATALOGUE)


def test_a_wrapper_is_found_from_the_catalogue() -> None:
    plan = error_plan(OVERRIDES, SPEC, CATALOGUE, TAKEN)
    found = {(w.name, w.pattern) for w in plan.wrappers}
    earlier = {
        ("CantParseEntities", "can't parse entities"),
        ("CantParseJsonEncodedInlineQueryResults", "can't parse json encoded inline query results"),  # batch 10a
        ("FailedToParseInputPollMedia", "failed to parse inputpollmedia"),  # batch 10a
        ("InvalidFileHttpUrlSpecified", "invalid file http url specified"),  # batch 2a
        ("WrongRemoteFileIdentifierSpecified", "wrong remote file identifier specified"),  # batch 2b
    }
    assert earlier <= found
    # batch 10b: the 32 "Can't parse <X>: …" of Client.cpp's request parsing, 5 of them with no class (DEC-192)
    assert len(found - earlier) == 27
    assert all(pattern.startswith("can't parse ") for _, pattern in found - earlier)
    assert ("CantParseSticker", "can't parse sticker") in found
    assert [w.name for w in plan.wrappers if w.by_hand] == ["CantParseEntities"]
    wrapper = next(w for w in plan.wrappers if w.name == "CantParseEntities")
    assert wrapper.wrap("Unclosed start tag") == ["Bad Request: can't parse entities: Unclosed start tag"]


def test_a_text_a_wrapper_wraps_never_raises_another_class() -> None:
    # without the wrapper's rows first, "foo bar baz qux" (longer) would take the wrapped text from FooWrapper
    catalogue = (_entry(400, "foo wrap", "Bad Request: foo wrap: …"), _entry(400, "foo bar baz qux"))
    module = _module(_error("FooWrapper", 400, "foo wrap"), _hint("foo bar baz qux"), catalogue=catalogue)
    assert type(module.error_for(400, "Bad Request: foo wrap: foo bar baz qux")) is module.FooWrapper


def test_a_nested_entry_whose_own_text_is_wrapped_keeps_its_pattern() -> None:
    """An entry whose pattern already starts with "<wrapper pattern>: " (td sends it whole, e.g. "Wrong remote file
    identifier specified: can't unserialize it") nests with its own pattern as its one row, never the wrapper's prefix
    twice. A wrapper by hand (CantParseEntities) keeps every text it caught, either way round (DEC-189)."""
    catalogue = (
        *WRAPPER_CATALOGUE,
        _entry(400, "wrong id specified", "Bad Request: wrong id specified: …"),
        _entry(400, "wrong id specified: can't unserialize it, really"),
    )
    module = _module(
        PARSE,
        _hint("wrong id specified", name="WrongIdSpecified"),
        _nested("wrong id specified: can't unserialize it, really", "Unserialize", "Do it.", "WrongIdSpecified"),
        catalogue=catalogue,
    )
    rows = [(pattern, cls.__name__) for _, pattern, cls in module.NAMED_ERRORS]
    assert ("wrong id specified: can't unserialize it, really", "Unserialize") in rows
    assert [name for _, name in rows].count("Unserialize") == 1
    assert module.Unserialize.__bases__ == (module.WrongIdSpecified,)
    assert type(module.error_for(400, "Bad Request: wrong id specified: can't unserialize it, really")) is (
        module.Unserialize
    )
    assert type(module.error_for(400, "Bad Request: wrong id specified: bad length")) is module.WrongIdSpecified
    # a wrapper by hand keeps every text it caught (DEC-189): inside a wrapper from the catalogue, its text is its own
    inside = "Bad Request: wrong id specified: can't parse entities: x"
    assert type(module.error_for(400, inside)) is module.CantParseEntities
    # and a wrapper from the catalogue inside it, nested class or not, is still its text
    wrapped = "Bad Request: can't parse entities: wrong id specified: can't unserialize it, really"
    assert type(module.error_for(400, wrapped)) is module.CantParseEntities


def test_a_class_nested_under_another_wrapper_never_takes_a_text_without_that_wrapper() -> None:
    """A class nested under wrapper B takes a text inside wrapper A's only when B's text is there too: its rows start
    where B's text does, after A's, so A, the outermost, wins (DEC-187, DEC-191), even where B's text ("remote id: ")
    is the end of A's ("wrong remote id: ")."""
    catalogue = (
        *WRAPPER_CATALOGUE,
        _entry(400, "wrong remote id", "Bad Request: wrong remote id: …"),
        _entry(400, "remote id", "Bad Request: remote id: …"),
        _entry(400, "unserialize data now", "Bad Request: remote id: can't unserialize data now"),
        _entry(400, "unserialize data now extra"),
    )
    errors = (
        PARSE,
        _hint("wrong remote id", name="WrongRemoteId"),
        _hint("remote id", name="RemoteId"),
        _nested("unserialize data now", "Unser", "Do it.", "RemoteId"),
    )
    module = _module(*errors, catalogue=catalogue)
    for text, name in (
        ("wrong remote id: unserialize data now extra", "WrongRemoteId"),
        ("wrong remote id: remote id: can't unserialize data now", "WrongRemoteId"),
        ("remote id: can't unserialize data now", "Unser"),
        ("remote id: wrong remote id: x", "RemoteId"),
        ("unserialize data now", "Unser"),
    ):
        assert type(module.error_for(400, f"Bad Request: {text}")).__name__ == name, text


def test_the_outermost_wrapper_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    """DEC-191: the wrapper whose text comes first in the description wins, whatever the patterns' lengths; a class
    nested under it on its own text; a row by hand before any of them (DEC-189). The generator checks it: with the
    longer pattern winning instead (no rows found by position), generation fails."""
    catalogue = (
        *WRAPPER_CATALOGUE,
        _entry(400, "can't parse a", "Bad Request: can't parse A: …"),
        _entry(400, "can't parse a much longer b", "Bad Request: can't parse a much longer B: …"),
        _entry(400, "b gone", "Bad Request: can't parse a much longer B: b gone"),
    )
    errors = (
        PARSE,
        _hint("can't parse a", name="CantParseA"),
        _hint("can't parse a much longer b", name="CantParseB"),
        _nested("b gone", "BGone", "Do it.", "CantParseB"),
    )
    module = _module(*errors, catalogue=catalogue)
    assert "can't parse a: " in {pattern for _, pattern in module._OUTERMOST}
    for text, name in (
        ("can't parse A: can't parse a much longer B: x", "CantParseA"),
        ("can't parse A: can't parse a much longer B: b gone", "CantParseA"),
        ("can't parse a much longer B: can't parse A: x", "CantParseB"),
        ("can't parse a much longer B: b gone", "BGone"),
        ("can't parse A: can't parse entities: x", "CantParseEntities"),  # by hand first
        ("can't parse A: unclosed start tag at byte offset 3", "CantParseA"),
    ):
        assert type(module.error_for(400, f"Bad Request: {text}")).__name__ == name, text
    monkeypatch.setattr(generator, "outermost_rows", lambda *args: frozenset())
    with pytest.raises(
        GenerationError, match="would raise (CantParseB|BGone), not CantParseA: .*the outermost wrapper"
    ):
        render(_small_spec(), Overrides(errors=errors), catalogue)


def test_a_long_outermost_row_stays_ruff_clean(tmp_path: Path) -> None:
    long = "can't parse " + "very " * 22 + "long object"
    catalogue = (_entry(400, long, f"Bad Request: {long}: …"),)
    path = tmp_path / "errors.py"
    path.write_bytes(
        render(_small_spec(), Overrides(errors=(_hint(long, name="CantParseLong"),)), catalogue)["errors.py"]
    )
    check = _ruff("format", "--check", "--diff", str(path))
    assert check.returncode == 0, check.stdout + check.stderr
    module = _module(_hint(long, name="CantParseLong"), catalogue=catalogue)
    assert module._OUTERMOST == frozenset({(400, f"{long}: ")})
    assert type(module.error_for(400, f"Bad Request: {long}: x")).__name__ == "CantParseLong"


def test_pattern_find() -> None:
    assert pattern_find("abc", "xxabcxxabc") == 2
    assert pattern_find("a: …is b", "x a: character 'x' is b") == 2
    assert pattern_find("a: …is b", "is b a: x") == -1
    assert pattern_find("b", "abc") == 1


def test_pattern_matches() -> None:
    assert pattern_matches("abc", "xxabcxx")
    assert pattern_matches("a: …is b", "a: character 'x' is b")
    assert not pattern_matches("a: …is b", "is b a: x")
    assert not pattern_matches("abc", "ab c")


def test_long_patterns_stay_ruff_clean(tmp_path: Path) -> None:
    long = (
        "text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code "
        "units, and then some more words to pass the line"
    )
    catalogue = (_entry(400, long), _entry(400, "word " * 21 + "end"))
    errors = (_hint(long), _hint("word " * 21 + "end"))
    path = tmp_path / "errors.py"
    path.write_bytes(render(_small_spec(), Overrides(errors=errors), catalogue)["errors.py"])
    check = _ruff("format", "--check", "--diff", str(path))
    assert check.returncode == 0, check.stdout + check.stderr
    lint = _ruff("check", "--no-cache", str(path))
    assert lint.returncode == 0, lint.stdout + lint.stderr
    module = _module(*errors, catalogue=catalogue)
    assert [row[1] for row in module.NAMED_ERRORS] == [long, "word " * 21 + "end"]
    assert module.error_class(400, "Bad Request: " + long) is module.TextContainsInvalidUnicodeCharactersAfterDecoding


# --- names that exist never change (DEC-185, rule 6) --------------------------------------------------------------


def _plan(catalogue: tuple[Entry, ...], *hints: ErrorDef, spec: Spec | None = None) -> dict[str, str]:
    """Pattern → name of every open entry, the hinted ones with their kept names."""
    plan = error_plan(Overrides(errors=hints), spec or _small_spec(), catalogue)
    return {entry.pattern: name for entry, name in plan.names.items()}


SPACED = _entry(400, "can't parse keyboard button", "Bad Request: can't parse keyboard button: …")
JOINED = _entry(400, "can't parse keyboardbutton", "Bad Request: can't parse KeyboardButton: …")
DASHED = _entry(400, "can't parse keyboard-button", "Bad Request: can't parse keyboard-button: …")
KEPT = (
    _hint("can't parse keyboard button", name="CantParsePreparedKeyboardButton"),
    _hint("can't parse keyboardbutton", name="CantParseReplyKeyboardButton"),
)


def test_colliding_entries_keep_their_hand_names() -> None:
    """DEC-191: a pair the rules leave alike gets hand names in its hints, kept like any other name (rule 6)."""
    assert _plan((SPACED, JOINED), *KEPT) == {
        "can't parse keyboard button": "CantParsePreparedKeyboardButton",
        "can't parse keyboardbutton": "CantParseReplyKeyboardButton",
    }
    # a newcomer alike to no kept name takes the rules' name
    assert _plan((SPACED, JOINED, DASHED), *KEPT)["can't parse keyboard-button"] == "CantParseKeyboardButton"


def test_a_new_colliding_entry_without_a_hand_name_fails() -> None:
    """DEC-191: a newcomer alike to a kept name after rule 4's steps fails generation instead of taking a number;
    its hint with a hand name resolves it."""
    one = _hint("can't parse keyboard button", name="CantParseKeyboardButton")
    with pytest.raises(GenerationError, match=re.escape('give "can\'t parse keyboardbutton" a hint with a hand name')):
        _plan((SPACED, JOINED), one)
    names = _plan((SPACED, JOINED), one, _hint("can't parse keyboardbutton", name="CantParseReplyKeyboardButton"))
    assert names[JOINED.pattern] == "CantParseReplyKeyboardButton"
    # two newcomers alike to each other both need one
    with pytest.raises(
        GenerationError, match=re.escape('give "can\'t parse keyboard button", "can\'t parse keyboard-button" a')
    ):
        _plan((SPACED, JOINED, DASHED), _hint("can't parse keyboardbutton", name="CantParseReplyKeyboardButton"))


def test_a_newcomer_sorting_first_does_not_take_the_bare_name() -> None:
    kept = _hint("can't parse keyboardbutton", name="CantParseKeyboardButton")  # hinted while it was alone
    assert SPACED.pattern < JOINED.pattern
    with pytest.raises(GenerationError, match=re.escape('give "can\'t parse keyboard button" a hint')):
        _plan((SPACED, JOINED), kept)  # the newcomer neither takes the bare name nor a number: it needs a hand name
    named = _hint("can't parse keyboard button", name="CantParsePreparedKeyboardButton")
    assert _plan((SPACED, JOINED), kept, named) == {
        JOINED.pattern: "CantParseKeyboardButton",
        SPACED.pattern: "CantParsePreparedKeyboardButton",
    }


def test_a_newcomer_with_more_words_lengthens_itself_only() -> None:
    base = _entry(400, "wrong remote file identifier specified")
    longer = _entry(400, "wrong remote file identifier specified: can't unserialize it")
    kept = _hint(
        "wrong remote file identifier specified: can't unserialize it", name="WrongRemoteFileIdentifierSpecified"
    )
    # the newcomer has no more words to take: a hand name, never a number (DEC-191)
    with pytest.raises(GenerationError, match="give 'wrong remote file identifier specified' a hint"):
        _plan((base, longer), kept)
    names = _plan((base, longer), kept, _hint(base.pattern, name="WrongRemoteFileId"))
    assert names[longer.pattern] == "WrongRemoteFileIdentifierSpecified"  # kept, though the rules now give it more
    assert names[base.pattern] == "WrongRemoteFileId"


def test_a_newcomer_of_a_lower_code_takes_its_class_name() -> None:
    kept = _hint("user is gone", 403, name="UserIsGone")
    plan = error_plan(
        Overrides(errors=(kept,)), _small_spec(), (_entry(403, "user is gone"), _entry(400, "user is gone"))
    )
    by_code = {entry.error_code: name for entry, name in plan.names.items()}
    assert by_code == {403: "UserIsGone", 400: "UserIsGoneBadRequest"}
    assert [error.name for error in plan.catalogue] == ["UserIsGone"]


def test_a_newcomer_with_stopwords_or_a_removed_neighbour_leaves_a_kept_name() -> None:
    plain = _entry(400, "chat is not a forum")
    the = _entry(400, "the chat is not a forum")
    kept = _hint("the chat is not a forum", name="ChatIsNotForum")  # given when it was alone
    names = _plan((plain, the), kept)
    assert names == {"the chat is not a forum": "ChatIsNotForum", "chat is not a forum": "ChatIsNotAForum"}
    assert _plan((the,), kept) == {"the chat is not a forum": "ChatIsNotForum"}  # its neighbour removed


def test_a_new_bot_api_type_of_a_kept_name_fails_generation() -> None:
    kept = _hint("inline keyboard button", name="InlineKeyboardButton")
    catalogue = (_entry(400, "inline keyboard button"),)
    assert _plan(catalogue, kept) == {"inline keyboard button": "InlineKeyboardButton"}
    with pytest.raises(GenerationError, match="the class InlineKeyboardButton of .* is now taken; a class name never"):
        error_plan(Overrides(errors=(kept,)), SPEC, catalogue)
    # without a hint, the open entry just takes the suffix
    assert error_plan(Overrides(), SPEC, catalogue).names == {catalogue[0]: "InlineKeyboardButtonError"}


def test_a_kept_name_is_used_as_written() -> None:
    module = _module(_hint("animation must be non-empty", name="EmptyAnimation"), catalogue=SMALL_CATALOGUE)
    assert type(module.error_for(400, "Bad Request: animation must be non-empty")) is module.EmptyAnimation


# --- the entries still waiting for their hint (DEC-186) ------------------------------------------------------------

PENDING_PATH = ROOT / "spec" / "error_hints_pending.txt"


def test_the_pending_list_is_the_committed_entries_without_a_hint() -> None:
    pending = read_pending(PENDING_PATH.read_text(encoding="utf-8"))
    plan = error_plan(OVERRIDES, SPEC, CATALOGUE, TAKEN, pending)
    assert pending == sorted((entry.error_code, entry.pattern) for entry in plan.without_hint)


def test_an_entry_without_a_hint_or_a_pending_line_fails_naming_its_class() -> None:
    pending = [(400, "animation must be non-empty"), (400, "file of size")]
    every = [*pending, (400, "media_empty"), (403, "the group chat was deleted")]
    error_plan(Overrides(errors=(CHAT_NOT_FOUND,)), _small_spec(), SMALL_CATALOGUE, pending=every)  # all waiting
    with pytest.raises(GenerationError) as failure:
        error_plan(Overrides(errors=(CHAT_NOT_FOUND,)), _small_spec(), SMALL_CATALOGUE, pending=pending)
    assert str(failure.value) == (
        "errors: 2 catalogue entries without a hint: every new error text needs a hand-written hint under errors: of "
        "spec/overrides.yaml, with the class name it gets (DEC-186):\n"
        "  - {entry: 'media_empty', error_code: 400, name: MediaEmpty, hint: ...}\n"
        "  - {entry: 'the group chat was deleted', error_code: 403, name: GroupChatWasDeleted, hint: ...}"
    )
    # a hint instead of the pending line, as the update PR adds it
    hints = (CHAT_NOT_FOUND, _hint("media_empty"), _hint("the group chat was deleted", 403))
    assert len(error_plan(Overrides(errors=hints), _small_spec(), SMALL_CATALOGUE, pending=pending).catalogue) == 2
    # no pending list: no check (the unit tests' default)
    assert error_plan(Overrides(errors=(CHAT_NOT_FOUND,)), _small_spec(), SMALL_CATALOGUE).catalogue == ()


@pytest.mark.parametrize(
    "line",
    [
        (400, "animation is gone"),  # no such entry
        (400, "chat not found"),  # covered by a hand-named error
        (400, "media_empty"),  # has a hint
    ],
)
def test_a_pending_line_of_no_waiting_entry_fails(line: tuple[int, str]) -> None:
    waiting = [(400, "animation must be non-empty"), (400, "file of size"), (403, "the group chat was deleted")]
    errors = (CHAT_NOT_FOUND, _hint("media_empty"))
    error_plan(Overrides(errors=errors), _small_spec(), SMALL_CATALOGUE, pending=waiting)
    with pytest.raises(GenerationError, match=f"error_hints_pending.txt: {line[0]} '{line[1]}': .*remove the line"):
        error_plan(Overrides(errors=errors), _small_spec(), SMALL_CATALOGUE, pending=[*waiting, line])


def test_read_pending() -> None:
    assert read_pending("# a comment\n\n400 chat not found\n403 bot was blocked by the user\n") == [
        (400, "chat not found"),
        (403, "bot was blocked by the user"),
    ]
    for text, message in (
        ("400\n", "line 1: expected '<error_code> <pattern>'"),
        ("abc chat\n", "line 1: expected"),
        ("400  chat\n", "line 1: expected"),
        ("400 chat\n400 chat\n", "line 2: '400 chat' is given twice"),
    ):
        with pytest.raises(ValueError, match=message):
            read_pending(text)


def test_cli_reads_the_pending_list_next_to_the_spec(tmp_path: Path, capsys) -> None:
    spec = tmp_path / "bot_api.json"
    spec.write_bytes(SPEC_PATH.read_bytes())
    (tmp_path / "overrides.yaml").write_bytes((ROOT / "spec" / "overrides.yaml").read_bytes())
    # Every committed entry has a hint since batch 10f: one entry without a hint is added to the copy.
    catalogue = json.loads((ROOT / "spec" / "bot_api_errors.json").read_bytes())
    catalogue["errors"].append(
        {
            "area": "other",
            "error_code": 400,
            "pattern": "simulated new text",
            "sources": [],
            "texts": ["Bad Request: simulated new text"],
        }
    )
    (tmp_path / "bot_api_errors.json").write_text(json.dumps(catalogue), encoding="utf-8")
    out = tmp_path / "out"
    assert main(["--spec", str(spec), "--out", str(out)]) == 1  # no pending list: every entry needs a hint
    assert "1 catalogue entry without a hint" in capsys.readouterr().err
    pending = tmp_path / "error_hints_pending.txt"
    pending.write_text("400 x\n400 x\n", encoding="utf-8")
    assert main(["--spec", str(spec), "--out", str(out)]) == 1
    assert f"error: {pending}: line 2: '400 x' is given twice" in capsys.readouterr().err
    pending.write_text(PENDING_PATH.read_text(encoding="utf-8") + "400 simulated new text\n", encoding="utf-8")
    assert main(["--spec", str(spec), "--out", str(out)]) == 0


# --- wrappers from the catalogue: "<pattern>: ", and the rows by hand first (DEC-189) -------------------------------

FOO_CATALOGUE = (
    *WRAPPER_CATALOGUE,
    _entry(400, "can't parse foo", "Bad Request: can't parse foo: …"),  # a wrapper once hinted
    _entry(400, "can't parse foo json object"),  # longer, and starts with the wrapper's pattern
    _entry(400, "can't parse foobar", "Bad Request: can't parse foobar: …"),  # another wrapper it is the start of
    _entry(400, "bar not found"),  # sent only inside "can't parse foo: …"
)
MESSAGE_TEXT_IS_EMPTY = _error("MessageTextIsEmpty", 400, "message text is empty")


def test_a_wrapper_from_the_catalogue_matches_its_pattern_and_a_colon() -> None:
    """Its bare pattern is often the start of a longer class's text ("can't parse sticker" of "Can't parse sticker JSON
    object"): first among its code's rows, it would take that text, and the generator refused the pair; matched with
    ": " it takes only the texts it wraps (DEC-189)."""
    module = _module(
        PARSE,
        _hint("can't parse foo", name="CantParseFoo"),
        _hint("can't parse foo json object", name="CantParseFooJsonObject"),
        _hint("can't parse foobar", name="CantParseFoobar"),
        catalogue=FOO_CATALOGUE,
    )
    rows = [(pattern, cls.__name__) for _, pattern, cls in module.NAMED_ERRORS]
    assert ("can't parse foo: ", "CantParseFoo") in rows
    assert ("can't parse foo", "CantParseFoo") not in rows
    assert ("can't parse entities", "CantParseEntities") in rows  # a wrapper by hand keeps its pattern
    assert type(module.error_for(400, "Bad Request: can't parse foo JSON object")) is module.CantParseFooJsonObject
    assert type(module.error_for(400, "Bad Request: can't parse foo: bar not found")) is module.CantParseFoo
    assert type(module.error_for(400, "Bad Request: can't parse foobar: x")) is module.CantParseFoobar
    # never sent without the colon: the wrapper does not take it
    assert type(module.error_for(400, "Bad Request: can't parse foo")) is module.BadRequest
    assert "“can't parse foo: ”" in (module.CantParseFoo.__doc__ or "")


def test_a_nested_entry_of_a_wrapper_from_the_catalogue_keeps_its_rows() -> None:
    """A class nested under a wrapper from the catalogue takes its text anywhere inside the wrapper's, also behind an
    inner wrapper's text (Client.cpp's parsers nest, DEC-194); the outermost wrapper still wins (DEC-191)."""
    module = _module(
        PARSE,
        _hint("can't parse foo", name="CantParseFoo"),
        _hint("can't parse foo json object", name="CantParseFooJsonObject"),
        _hint("can't parse foobar", name="CantParseFoobar"),
        _nested("bar not found", "BarNotFound", "Pass a bar.", "CantParseFoo"),
        catalogue=FOO_CATALOGUE,
    )
    rows = [(pattern, cls.__name__) for _, pattern, cls in module.NAMED_ERRORS]
    assert ("can't parse foo: …bar not found", "BarNotFound") in rows
    assert ("bar not found", "BarNotFound") in rows
    error = module.error_for(400, "Bad Request: can't parse foo: bar not found")
    assert type(error) is module.BarNotFound
    assert isinstance(error, module.CantParseFoo)
    assert type(module.error_for(400, "Bad Request: can't parse foo JSON object")) is module.CantParseFooJsonObject
    deeper = module.error_for(400, "Bad Request: can't parse foo: can't parse foobar: bar not found")
    assert type(deeper) is module.BarNotFound
    outer = module.error_for(400, "Bad Request: can't parse foobar: can't parse foo: bar not found")
    assert type(outer) is module.CantParseFoobar
    assert type(module.error_for(400, "Bad Request: can't parse foo: x")) is module.CantParseFoo
    assert "(directly or inside another text it wraps, DEC-194)" in (module.BarNotFound.__doc__ or "")


def test_a_text_by_hand_inside_a_wrapper_from_the_catalogue_keeps_its_class() -> None:
    """A named error by hand keeps every text it caught (DEC-185): "Can't parse InlineQueryResult: Message text is
    empty" and "Can't parse InputMedia: Can't parse entities: …" raised MessageTextIsEmpty and CantParseEntities before
    their wrappers had a class, and still do (DEC-189); any other text the wrapper wraps is its own."""
    module = _module(
        PARSE,
        MESSAGE_TEXT_IS_EMPTY,
        _nested("unclosed start tag at byte offset", "UnclosedStartTagAtByteOffset", "Close it."),
        _hint("can't parse foo", name="CantParseFoo"),
        catalogue=(*FOO_CATALOGUE, _entry(400, "message text is empty")),
    )
    empty = module.error_for(400, "Bad Request: can't parse foo: Message text is empty")
    assert type(empty) is module.MessageTextIsEmpty
    entities = module.error_for(400, "Bad Request: can't parse foo: can't parse entities: bad thing")
    assert type(entities) is module.CantParseEntities
    tag = module.error_for(
        400, "Bad Request: can't parse foo: can't parse entities: unclosed start tag at byte offset 4"
    )
    assert type(tag) is module.UnclosedStartTagAtByteOffset
    other = module.error_for(400, "Bad Request: can't parse foo: unclosed start tag at byte offset 4")
    assert type(other) is module.CantParseFoo


def test_the_check_fails_when_a_wrapper_takes_a_text_by_hand() -> None:
    """The negative case of the check behind the order above: a table where a wrapper from the catalogue comes before
    a row by hand fails generation, naming the class by hand that would lose its text."""
    foo = Wrapper("CantParseFoo", 400, "can't parse foo", ("Bad Request: can't parse foo: …",))
    hand_rows = [(400, "message text is empty", "MessageTextIsEmpty")]
    entries = (_entry(400, "message text is empty"), _entry(400, "can't parse foo", "Bad Request: can't parse foo: …"))
    wrong = [(400, "can't parse foo: ", "CantParseFoo"), *hand_rows]
    with pytest.raises(GenerationError, match="would raise CantParseFoo, not MessageTextIsEmpty"):
        _check_wrapped(wrong, entries, (), (foo,), hand_rows)
    _check_wrapped([*hand_rows, (400, "can't parse foo: ", "CantParseFoo")], entries, (), (foo,), hand_rows)


INSIDE_CATALOGUE = (
    *WRAPPER_CATALOGUE,
    _entry(400, "can't parse a", "Bad Request: can't parse A: …"),
    _entry(400, "can't parse b", "Bad Request: can't parse B: …"),
)


def _inside(outer: str, pattern: str = "can't parse b") -> ErrorDef:
    return ErrorDef(entry=pattern, error_code=400, inside=outer, hint="B is read only inside A: fix B.")


def test_an_entry_inside_another_wrapper_gets_no_class() -> None:
    """DEC-192: ``inside:`` gives a hinted entry no class; its hint goes into the outer class's docstring, its text
    inside the outer one raises that one, alone its code's class; it counts as hinted, not pending."""
    errors = (PARSE, _hint("can't parse a", name="CantParseA"), _inside("CantParseA"))
    module = _module(*errors, catalogue=INSIDE_CATALOGUE)
    assert not hasattr(module, "CantParseB")
    assert "“can't parse B: …” only inside this text" in " ".join(module.CantParseA.__doc__.split())
    assert "B is read only inside A: fix B." in module.CantParseA.__doc__
    assert type(module.error_for(400, "Bad Request: can't parse A: can't parse B: x")) is module.CantParseA
    assert type(module.error_for(400, "Bad Request: can't parse B: x")) is module.BadRequest
    plan = error_plan(Overrides(errors=errors), _small_spec(), INSIDE_CATALOGUE)
    assert [(entry.pattern, outer) for entry, outer, _ in plan.absorbed] == [("can't parse b", "CantParseA")]
    assert all(entry.pattern != "can't parse b" for entry in plan.without_hint)


@pytest.mark.parametrize(
    ("errors", "message"),
    [
        ((_inside("CantParseA"),), "inside CantParseA is not a wrapper from the catalogue"),
        ((_hint("can't parse a", name="CantParseA"), _inside("CantParseEntities")), "is not a wrapper from the"),
        (
            (_hint("can't parse a", name="CantParseA"), _inside("CantParseA", "unclosed start tag at byte offset")),
            "inside: is for a text that wraps another",
        ),
        (
            (
                _hint("can't parse a", name="CantParseA"),
                _hint("parse b", name="ParseB"),
                _inside("CantParseA"),
            ),
            "would raise ParseB on its own",
        ),
    ],
)
def test_inside_must_name_a_wrapper_from_the_catalogue(errors: tuple[ErrorDef, ...], message: str) -> None:
    catalogue = (*INSIDE_CATALOGUE, _entry(400, "parse b"))
    with pytest.raises(GenerationError, match=message):
        render(_small_spec(), Overrides(errors=(PARSE, *errors)), catalogue)
