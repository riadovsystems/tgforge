"""Table-driven tests for the docs type-expression parser (no HTML involved)."""

from __future__ import annotations

import pytest
from codegen.spec import ArrayOf, OneOf, Primitive, TypeName, TypeRef
from codegen.type_expr import TypeParseError, parse_type


def _p(name: str) -> TypeRef:
    return Primitive(name=name)  # type: ignore[arg-type]


def _t(name: str) -> TypeRef:
    return TypeName(name=name)


OK: list[tuple[str, TypeRef]] = [
    ("Integer", _p("Integer")),
    ("String", _p("String")),
    ("Boolean", _p("Boolean")),
    ("True", _p("True")),
    ("Float", _p("Float")),
    ("Float number", _p("Float")),
    ("Message", _t("Message")),
    ("InputFile", _t("InputFile")),
    ("  Message  ", _t("Message")),
    ("Integer or String", OneOf(options=(_p("Integer"), _p("String")))),
    ("InputFile or String", OneOf(options=(_t("InputFile"), _p("String")))),
    ("Array of String", ArrayOf(item=_p("String"))),
    ("Array of MessageEntity", ArrayOf(item=_t("MessageEntity"))),
    ("Array of Array of PhotoSize", ArrayOf(item=ArrayOf(item=_t("PhotoSize")))),
    ("Array of Float number", ArrayOf(item=_p("Float"))),
    (
        "InlineKeyboardMarkup or ReplyKeyboardMarkup or ReplyKeyboardRemove or ForceReply",
        OneOf(
            options=(
                _t("InlineKeyboardMarkup"),
                _t("ReplyKeyboardMarkup"),
                _t("ReplyKeyboardRemove"),
                _t("ForceReply"),
            )
        ),
    ),
    (
        "Array of InputMediaAudio, InputMediaDocument, InputMediaLivePhoto, InputMediaPhoto and InputMediaVideo",
        ArrayOf(
            item=OneOf(
                options=(
                    _t("InputMediaAudio"),
                    _t("InputMediaDocument"),
                    _t("InputMediaLivePhoto"),
                    _t("InputMediaPhoto"),
                    _t("InputMediaVideo"),
                )
            )
        ),
    ),
    ("A, B and C", OneOf(options=(_t("A"), _t("B"), _t("C")))),
    ("Integer or Array of String", OneOf(options=(_p("Integer"), ArrayOf(item=_p("String"))))),
    ("Array of Integer or String", ArrayOf(item=OneOf(options=(_p("Integer"), _p("String"))))),
]

BAD = [
    "",
    "   ",
    "or",
    "Integer or",
    "Integer or or String",
    "Integer, or String",
    "Array",
    "Array of",
    "Array String",
    "array of String",
    "integer",
    "Float numbers",
    "Message Chat",
    "Message,",
    "Array of Array of",
    "Integer | String",
    "Array<Message>",
    "Unknown type!",
]


@pytest.mark.parametrize(("text", "expected"), OK)
def test_parse_type(text: str, expected: TypeRef) -> None:
    assert parse_type(text) == expected


@pytest.mark.parametrize("text", BAD)
def test_parse_type_rejects_unknown_forms(text: str) -> None:
    with pytest.raises(TypeParseError):
        parse_type(text)


def test_error_names_the_expression() -> None:
    with pytest.raises(TypeParseError, match="Message Chat"):
        parse_type("Message Chat")
