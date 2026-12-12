"""Schema of ``spec/bot_api.json``: the machine-readable Bot API spec produced by the parser.

The format is described in DEC-006. The parser builds a :class:`Spec`; the generator reads one.
Every struct is frozen; collections are tuples kept in the order of the official docs.
"""

from __future__ import annotations

import datetime
from typing import Literal

import msgspec

__all__ = [
    "ArrayOf",
    "Field",
    "Method",
    "OneOf",
    "Primitive",
    "PrimitiveName",
    "Spec",
    "TypeDef",
    "TypeName",
    "TypeRef",
    "decode",
    "encode",
]

PrimitiveName = Literal["Integer", "Float", "String", "Boolean", "True"]
"""Scalar types as spelled in the docs. ``True`` is a separate type: the value is always ``true``."""


class _Base(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    pass


class _Ref(_Base, frozen=True, kw_only=True, tag_field="kind"):
    pass


class Primitive(_Ref, frozen=True, kw_only=True, tag="primitive"):
    """A scalar: ``Integer``, ``Float``, ``String``, ``Boolean`` or ``True``."""

    name: PrimitiveName


class TypeName(_Ref, frozen=True, kw_only=True, tag="type"):
    """A reference to a type documented in the spec (``Message``, ``InputFile``, ``ChatMember``, ...)."""

    name: str


class ArrayOf(_Ref, frozen=True, kw_only=True, tag="array"):
    """``Array of <item>``; nested arrays nest ``ArrayOf``."""

    item: TypeRef


class OneOf(_Ref, frozen=True, kw_only=True, tag="one_of"):
    """``A or B``: any of the options, in docs order. Never nested directly inside another ``OneOf``."""

    options: tuple[TypeRef, ...]


TypeRef = Primitive | TypeName | ArrayOf | OneOf
"""A structured type expression, encoded as an object tagged by ``kind``."""


class Field(_Base, frozen=True, kw_only=True):
    """A field of a type or a parameter of a method, with the name exactly as in the docs."""

    name: str
    type: TypeRef
    required: bool
    description: str
    values: tuple[str, ...] = ()
    """The closed list of values of a ``String`` field or parameter, as stated in its description (DEC-013):
    ``("private", "group", "supergroup", "channel")`` for ``Chat.type``; one value for a tag (``("creator",)`` for
    ``ChatMemberOwner.status``). Empty when the description states no closed list."""


class TypeDef(_Base, frozen=True, kw_only=True):
    """A Bot API type.

    A regular type has ``fields`` (possibly none, e.g. ``ForumTopicClosed``). An abstract type (``ChatMember``,
    ``BotCommandScope``, ...) has no fields and lists its concrete subtypes in ``members``.
    """

    name: str
    description: str
    fields: tuple[Field, ...] = ()
    members: tuple[str, ...] = ()
    discriminator: str | None = None
    """For an abstract type, the field that tells its members apart (``status`` for ``ChatMember``): every member
    has a ``String`` field of that name with exactly one value, its tag (DEC-013). ``None`` for regular types and
    for unions without a tag field (``MaybeInaccessibleMessage``, ``InputMessageContent``)."""
    section: str = ""
    """The ``###`` section of the docs it is documented in, the title of its ``h3`` chapter (``"Available methods"``,
    ``"Stickers"``, DEC-163); empty in a spec written before the field."""


class Method(_Base, frozen=True, kw_only=True):
    """A Bot API method; ``returns`` is extracted from the description by the parser."""

    name: str
    description: str
    parameters: tuple[Field, ...] = ()
    returns: TypeRef
    section: str = ""
    """The ``###`` section of the docs it is documented in, the title of its ``h3`` chapter (``"Available methods"``,
    ``"Stickers"``, DEC-163); empty in a spec written before the field."""


class Spec(_Base, frozen=True, kw_only=True):
    """The whole Bot API at one version."""

    version: str
    """Bot API version as published, e.g. ``"9.2"``."""
    release_date: datetime.date
    types: tuple[TypeDef, ...] = ()
    methods: tuple[Method, ...] = ()


_encoder = msgspec.json.Encoder()
_decoder = msgspec.json.Decoder(Spec)


def encode(spec: Spec) -> bytes:
    """Serialize ``spec`` to the canonical ``bot_api.json`` bytes: 2-space indent, trailing newline."""
    return msgspec.json.format(_encoder.encode(spec), indent=2) + b"\n"


def decode(data: bytes | str) -> Spec:
    """Parse and validate ``bot_api.json`` contents; raises ``msgspec.ValidationError`` on schema mismatch."""
    return _decoder.decode(data)
