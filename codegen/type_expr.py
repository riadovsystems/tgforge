"""Parser for the type expressions in the "Type" column of the Bot API docs (DEC-006, DEC-007).

``parse_type("Array of Array of PhotoSize")`` returns structured :mod:`codegen.spec` type refs. Method return
phrases ("On success, a Message is returned") are not handled here. Unknown forms raise :class:`TypeParseError`.
"""

from __future__ import annotations

import re
from typing import cast, get_args

from codegen.spec import ArrayOf, OneOf, Primitive, PrimitiveName, TypeName, TypeRef

__all__ = ["TypeParseError", "parse_type"]

_PRIMITIVES: frozenset[str] = frozenset(get_args(PrimitiveName))
_TOKEN = re.compile(r"\s*(,|[^\s,]+)")
_NAME = re.compile(r"[A-Z][A-Za-z0-9]*")


class TypeParseError(ValueError):
    """The text is not a type expression this parser knows."""


def _tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    pos = 0
    text = text.strip()
    while pos < len(text):
        match = _TOKEN.match(text, pos)
        if match is None:  # pragma: no cover - the pattern matches any non-empty remainder
            raise TypeParseError(f"cannot tokenize type expression {text!r}")
        tokens.append(match.group(1))
        pos = match.end()
    return tokens


def _atom(word: str, text: str) -> TypeRef:
    if word in _PRIMITIVES:
        return Primitive(name=cast(PrimitiveName, word))
    if _NAME.fullmatch(word):
        return TypeName(name=word)
    raise TypeParseError(f"unknown type {word!r} in type expression {text!r}")


def _parse_list(tokens: list[str], start: int, text: str) -> tuple[TypeRef, int]:
    """Parse ``item (sep item)*`` from ``start`` to the end; ``Array of`` takes everything after it."""
    options: list[TypeRef] = []
    pos = start
    while True:
        if pos >= len(tokens):
            raise TypeParseError(f"unexpected end of type expression {text!r}")
        word = tokens[pos]
        if word == "Array":
            if pos + 1 >= len(tokens) or tokens[pos + 1] != "of":
                raise TypeParseError(f"expected 'of' after 'Array' in type expression {text!r}")
            item, pos = _parse_list(tokens, pos + 2, text)
            options.append(ArrayOf(item=item))
        elif word == "Float" and tokens[pos + 1 : pos + 2] == ["number"]:
            options.append(Primitive(name="Float"))
            pos += 2
        else:
            options.append(_atom(word, text))
            pos += 1
        if pos >= len(tokens):
            break
        sep = tokens[pos]
        if sep == ",":
            pos += 1
            if tokens[pos : pos + 1] in (["or"], ["and"]):  # "A, or B" is not a docs form
                raise TypeParseError(f"unexpected separator after ',' in type expression {text!r}")
        elif sep in ("or", "and"):
            pos += 1
        else:
            raise TypeParseError(f"unexpected {sep!r} in type expression {text!r}")
    if len(options) == 1:
        return options[0], pos
    return OneOf(options=tuple(options)), pos


def parse_type(text: str) -> TypeRef:
    """Parse a docs type string into a :data:`~codegen.spec.TypeRef`.

    Accepted: a scalar (``Integer``, ``Float``, ``String``, ``Boolean``, ``True``; ``Float number`` is ``Float``),
    a type name (``Message``), ``Array of <expr>``, and alternatives separated by ``or``, by commas, or by commas
    with a final ``and`` (``A or B``, ``A, B and C``), all giving a flat ``OneOf``. ``Array of`` applies to the whole
    rest of the expression, so ``Array of A, B and C`` is an array of ``OneOf(A, B, C)``.
    """
    tokens = _tokenize(text)
    if not tokens:
        raise TypeParseError("empty type expression")
    result, _ = _parse_list(tokens, 0, text)
    return result
