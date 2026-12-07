"""Tests for ``codegen/overrides.py``: the ``spec/overrides.yaml`` schema and its validation errors."""

from __future__ import annotations

from pathlib import Path

import pytest
from codegen.overrides import ErrorDef, Overrides, OverridesError, decode, load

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
        ("shortcuts: []\n", "unknown field `shortcuts`"),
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
        ("errors:\n" + _error(hint='""'), "hint must be non-empty text on one line"),
        ("errors:\n" + _error(hint='"two\\nlines"'), "hint must be non-empty text on one line"),
    ],
)
def test_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode(content)
    assert message in str(caught.value)


def test_same_description_under_another_code_is_allowed() -> None:
    overrides = decode("errors:\n" + _error() + _error(name="Other", error_code=403))
    assert [error.error_code for error in overrides.errors] == [400, 403]
