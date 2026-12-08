"""Tests for the generated ``errors.py``: hierarchy, named errors, the ``error_for`` lookup and generator checks."""

from __future__ import annotations

import pickle
import subprocess
import sys
import types
from pathlib import Path

import msgspec
import pytest
from codegen.generator import BASE_ERRORS, GenerationError, main, named_errors, render
from codegen.overrides import ErrorDef, Overrides
from codegen.overrides import load as load_overrides
from codegen.spec import Field, Spec, decode

from tgforge._generated import errors as e
from tgforge._generated.types import ResponseParameters

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "bot_api.json"
SPEC = decode(SPEC_PATH.read_bytes())
OVERRIDES = load_overrides(ROOT / "spec" / "overrides.yaml")
RESPONSE_PARAMETERS = next(typedef for typedef in SPEC.types if typedef.name == "ResponseParameters")


def _error(name: str, code: int, description: str, hint: str = "Do something.") -> ErrorDef:
    return ErrorDef(name=name, error_code=code, description=description, hint=hint)


def _small_spec(*extra_fields: Field, with_parameters: bool = True) -> Spec:
    typedefs = ()
    if with_parameters:
        typedefs = (msgspec.structs.replace(RESPONSE_PARAMETERS, fields=extra_fields or RESPONSE_PARAMETERS.fields),)
    return Spec(version="1.0", release_date=SPEC.release_date, types=typedefs, methods=())


def _module(*errors: ErrorDef) -> types.ModuleType:
    """Execute ``errors.py`` rendered for ``errors`` (it imports nothing from the package at runtime)."""
    source = render(_small_spec(), Overrides(errors=errors))["errors.py"]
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


@pytest.mark.parametrize("error", OVERRIDES.errors, ids=lambda error: error.name)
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
    assert table == named_errors(OVERRIDES, SPEC)
    assert table == sorted(table, key=lambda row: (row[0], -len(row[1]), row[1]))
    assert len(table) == sum(1 + len(error.also_descriptions) for error in OVERRIDES.errors)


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
        (400, 'Bad Request: can\'t parse entities: Unsupported start tag "b1" at byte offset 0', "CantParseEntities"),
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
    assert main(["--spec", str(spec), "--out", str(out)]) == 0
    assert b"class A(BadRequest):" in (out / "errors.py").read_bytes()
