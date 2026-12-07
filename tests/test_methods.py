"""Tests for the generated ``methods.py``: signatures against the spec, request building, and the generator rules."""

from __future__ import annotations

import asyncio
import inspect
import subprocess
import sys
import typing
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal

import pytest
from codegen.generator import (
    HEADER,
    METHODS_CLASS,
    GenerationError,
    docs_url,
    enum_aliases,
    parameter_annotation,
    python_name,
    python_names,
    render,
)
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeName, decode

from tgforge._generated import enums, methods
from tgforge._generated import types as t
from tgforge._generated.methods import Methods
from tgforge.input_file import InputFile

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
STRING = Primitive(name="String")
INTEGER = Primitive(name="Integer")


class Recorder(Methods):
    """A ``Methods`` subclass that records every ``_call`` and returns a canned result."""

    def __init__(self, result: object = None) -> None:
        self.calls: list[tuple[str, dict[str, Any], Any]] = []
        self.result = result

    async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        self.calls.append((method, params, return_type))
        return self.result


def _hints(name: str) -> dict[str, Any]:
    return typing.get_type_hints(getattr(Methods, name), vars(methods))


# --- the committed module against the spec -------------------------------------------------------------------------


def test_every_spec_method_is_an_async_method() -> None:
    names = {python_name(method.name) for method in SPEC.methods}
    public = {name for name in vars(Methods) if not name.startswith("_")}
    assert public == names
    assert methods.__all__ == [METHODS_CLASS]
    for name in names:
        assert inspect.iscoroutinefunction(getattr(Methods, name)), name


def test_signatures_follow_the_spec() -> None:
    """Required parameters first (positional or keyword) in docs order, the rest keyword-only defaulting to None."""
    for method in SPEC.methods:
        signature = inspect.signature(getattr(Methods, python_name(method.name)))
        params = list(signature.parameters.values())[1:]
        names = {wire: name for name, wire in python_names(method.parameters, method.name)}
        required = [names[item.name] for item in method.parameters if item.required]
        optional = [names[item.name] for item in method.parameters if not item.required]
        assert [p.name for p in params] == required + optional, method.name
        for param in params[: len(required)]:
            assert param.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD, (method.name, param.name)
            assert param.default is inspect.Parameter.empty
        for param in params[len(required) :]:
            assert param.kind is inspect.Parameter.KEYWORD_ONLY, (method.name, param.name)
            assert param.default is None
        hints = _hints(python_name(method.name))
        for param in params[len(required) :]:
            assert type(None) in typing.get_args(hints[param.name]), (method.name, param.name)


def test_enum_parameters_use_the_strict_alias() -> None:
    method_aliases = [alias for alias in enum_aliases(SPEC) if alias.owner[0].islower()]
    assert method_aliases
    for alias in method_aliases:
        hints = _hints(python_name(alias.owner))
        hint = hints[python_name(alias.field)]
        assert getattr(enums, alias.name) in typing.get_args(hint) or hint == getattr(enums, alias.name), alias
        assert str not in typing.get_args(hint), alias
    assert _hints("send_poll")["type"] == enums.SendPollType | None
    assert _hints("send_dice")["emoji"] == enums.SendDiceEmoji | None


def test_return_annotations() -> None:
    assert _hints("get_me")["return"] is t.BotFullInfo
    assert _hints("send_message")["return"] is t.Message
    assert _hints("send_media_group")["return"] == list[t.Message]
    assert _hints("edit_message_text")["return"] == t.Message | Literal[True]
    assert _hints("get_chat_member")["return"] == t.ChatMember
    assert _hints("delete_message")["return"] == Literal[True]


def test_array_parameters() -> None:
    """Arrays of structs and numbers are ``Sequence`` (covariant, tuples welcome); arrays of strings stay ``list``."""
    media = _hints("send_media_group")["media"]
    assert typing.get_origin(media) is Sequence
    assert typing.get_args(media)[0] == (
        t.InputMediaAudio | t.InputMediaDocument | t.InputMediaLivePhoto | t.InputMediaPhoto | t.InputMediaVideo
    )
    assert _hints("delete_messages")["message_ids"] == Sequence[int]
    assert _hints("get_updates")["allowed_updates"] == list[str] | None
    assert _hints("send_photo")["photo"] == InputFile | str


def test_docstrings() -> None:
    for method in SPEC.methods:
        doc = inspect.getdoc(getattr(Methods, python_name(method.name)))
        assert doc is not None and doc.endswith(docs_url(method.name)), method.name
        if method.parameters:
            assert "\nParameters:\n" in doc, method.name
    doc = inspect.getdoc(Methods.send_message) or ""
    assert doc.startswith("Use this method to send text messages.")
    assert "\n- text: Text of the message to be sent" in doc
    assert "\n- parse_mode: Optional. Mode for parsing entities" in doc


def test_call_is_abstract() -> None:
    with pytest.raises(NotImplementedError):
        asyncio.run(Methods().get_me())


# --- recorded calls --------------------------------------------------------------------------------------------------


def test_get_me_sends_no_parameters() -> None:
    bot = Recorder(result="me")
    assert asyncio.run(bot.get_me()) == "me"
    assert bot.calls == [("getMe", {}, t.BotFullInfo)]


def test_send_message_drops_none_and_uses_wire_names() -> None:
    bot = Recorder()
    markup = t.InlineKeyboardMarkup(inline_keyboard=[[t.InlineKeyboardButton(text="Hi", callback_data="hi")]])
    asyncio.run(bot.send_message("Hello", chat_id=42, parse_mode="HTML", reply_markup=markup))
    asyncio.run(bot.send_message(text="Bye", chat_id="@channel", disable_notification=False))
    assert bot.calls == [
        ("sendMessage", {"chat_id": 42, "text": "Hello", "parse_mode": "HTML", "reply_markup": markup}, t.Message),
        ("sendMessage", {"chat_id": "@channel", "text": "Bye", "disable_notification": False}, t.Message),
    ]
    assert list(bot.calls[0][1]) == ["chat_id", "text", "parse_mode", "reply_markup"]  # docs order


def test_send_media_group_passes_the_sequence_as_given() -> None:
    bot = Recorder()
    media = (t.InputMediaPhoto(media="file-id-1"), t.InputMediaPhoto(media="file-id-2", caption="Two"))
    asyncio.run(bot.send_media_group(-100123, media, protect_content=True))
    assert bot.calls == [
        ("sendMediaGroup", {"chat_id": -100123, "media": media, "protect_content": True}, list[t.Message])
    ]


def test_edit_message_text_returns_message_or_true() -> None:
    bot = Recorder(result=True)
    assert asyncio.run(bot.edit_message_text(inline_message_id="abc", text="New")) is True
    ((method, params, return_type),) = bot.calls
    assert (method, params) == ("editMessageText", {"inline_message_id": "abc", "text": "New"})
    assert return_type == t.Message | Literal[True]


def test_keyword_only_parameters_reject_positional_use() -> None:
    with pytest.raises(TypeError):
        asyncio.run(Recorder().send_media_group(1, [], "business-id"))  # type: ignore[misc]


# --- generator rules -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("ref", "alias", "expected"),
    [
        (STRING, None, "str"),
        (STRING, "SendPollType", "SendPollType"),
        (ArrayOf(item=STRING), "Tags", "list[Tags]"),
        (ArrayOf(item=STRING), None, "list[str]"),
        (ArrayOf(item=INTEGER), None, "Sequence[int]"),
        (ArrayOf(item=TypeName(name="MessageEntity")), None, "Sequence[MessageEntity]"),
        (ArrayOf(item=ArrayOf(item=TypeName(name="KeyboardButton"))), None, "Sequence[Sequence[KeyboardButton]]"),
        (ArrayOf(item=ArrayOf(item=STRING)), None, "Sequence[list[str]]"),
        (OneOf(options=(TypeName(name="InputFile"), STRING)), None, "InputFile | str"),
        (
            ArrayOf(item=OneOf(options=(TypeName(name="InputMediaPhoto"), TypeName(name="InputMediaVideo")))),
            None,
            "Sequence[InputMediaPhoto | InputMediaVideo]",
        ),
    ],
)
def test_parameter_annotation(ref: Any, alias: str | None, expected: str) -> None:
    assert parameter_annotation(ref, alias) == expected


def test_values_on_a_non_string_parameter_raise() -> None:
    with pytest.raises(GenerationError, match="values on a parameter"):
        parameter_annotation(INTEGER, "Alias")


def _spec(*methods_: Method) -> Spec:
    return Spec(version="1.0", release_date=SPEC.release_date, types=SPEC.types, methods=methods_)


def _method(name: str, *params: Field) -> Method:
    return Method(name=name, description="Does things.", parameters=params, returns=Primitive(name="True"))


def test_parameter_named_like_a_body_local_raises() -> None:
    bad = _method("doThing", Field(name="params", type=STRING, required=True, description="x"))
    with pytest.raises(GenerationError, match="used by the method body"):
        render(_spec(bad))


def _ruff(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed arguments
        [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml")],
        capture_output=True,
        text=True,
        check=False,
    )


def test_signature_layouts_are_ruff_clean(tmp_path: Path) -> None:
    """One-line, parameters-on-one-line and one-per-line signatures, keyword renames and a long params dict."""
    word = Field(name="value_with_a_rather_long_name", type=STRING, required=False, description="A value.")
    methods_ = (
        _method("ping"),
        _method("shortOne", Field(name="chat_id", type=INTEGER, required=True, description="Chat.")),
        _method(
            "mediumLengthMethodName",
            *(
                Field(name=f"{name}_with_a_rather_long_name", type=INTEGER, required=False, description="x")
                for name in ("first", "second")
            ),
        ),
        _method(
            "longOne",
            Field(name="from", type=INTEGER, required=True, description="Sender."),
            *(Field(name=f"{word.name}_{n}", type=word.type, required=False, description="x") for n in range(6)),
        ),
    )
    source = render(_spec(*methods_))["methods.py"]
    assert source.startswith(HEADER.encode())
    text = source.decode()
    assert "    async def ping(self) -> Literal[True]:\n" in text
    assert "    async def medium_length_method_name(\n        self, *, first_with" in text
    assert "        from_user: int,\n        *,\n" in text
    assert '"from": from_user' in text
    path = tmp_path / "methods.py"
    path.write_bytes(source)
    check = _ruff("format", "--check", "--diff", str(path))
    assert check.returncode == 0, check.stdout + check.stderr
    lint = _ruff("check", "--no-cache", str(path))
    assert lint.returncode == 0, lint.stdout + lint.stderr
