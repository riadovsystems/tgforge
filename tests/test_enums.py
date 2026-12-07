"""Tests for the generated ``enums.py``: alias naming, sharing, coverage of the spec and the committed module."""

from __future__ import annotations

import ast
import datetime
import importlib
import typing
from pathlib import Path

import pytest
from codegen.generator import GenerationError, alias_name, enum_aliases, render, tag_fields
from codegen.overrides import load as load_overrides
from codegen.spec import Field, Method, Primitive, Spec, TypeDef, decode

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec" / "bot_api.json"
GENERATED = ROOT / "src" / "tgforge" / "_generated"

STRING = Primitive(name="String")


def _field(name: str, *values: str) -> Field:
    return Field(name=name, type=STRING, required=True, description="", values=values)


def _spec(types: list[TypeDef], methods: list[Method] | None = None) -> Spec:
    return Spec(version="1.0", release_date=datetime.date(2026, 1, 1), types=tuple(types), methods=tuple(methods or ()))


ALIAS_NAMES: list[tuple[str, str, str]] = [
    ("Chat", "type", "ChatType"),
    ("ChatFullInfo", "type", "ChatFullInfoType"),
    ("sendPoll", "type", "SendPollType"),
    ("setMySettings", "callback_query_mode", "SetMySettingsCallbackQueryMode"),
    ("InlineQueryResultMpeg4Gif", "thumbnail_mime_type", "InlineQueryResultMpeg4GifThumbnailMimeType"),
    ("ReactionTypeEmoji", "emoji", "ReactionTypeEmojiEmoji"),
]


@pytest.mark.parametrize(("owner", "field", "expected"), ALIAS_NAMES)
def test_alias_name(owner: str, field: str, expected: str) -> None:
    assert alias_name(owner, field) == expected


def test_alias_name_rejects_bad_owner() -> None:
    with pytest.raises(GenerationError):
        alias_name("not a name", "type")


def test_sharing_tags_and_order() -> None:
    spec = _spec(
        [
            TypeDef(name="Poll", description="", fields=(_field("type", "regular", "quiz"), _field("id"))),
            TypeDef(name="Scope", description="", members=("ScopeA",), discriminator="type"),
            TypeDef(name="ScopeA", description="", fields=(_field("type", "a"),)),
            TypeDef(name="Lonely", description="", fields=(_field("type", "only"),)),
        ],
        [Method(name="sendPoll", description="", parameters=(_field("type", "quiz", "regular"),), returns=STRING)],
    )
    assert tag_fields(spec) == {("ScopeA", "type")}
    aliases = enum_aliases(spec)
    assert [(a.name, a.values, a.canonical) for a in aliases] == [
        ("PollType", ("regular", "quiz"), None),
        ("LonelyType", ("only",), None),
        ("SendPollType", ("quiz", "regular"), "PollType"),
    ]
    source = render(spec)["enums.py"].decode()
    assert 'PollType: TypeAlias = Literal["regular", "quiz"]\n' in source
    assert "SendPollType: TypeAlias = PollType\n" in source
    assert "ScopeA" not in source
    namespace: dict[str, object] = {}
    exec(compile(source, "enums.py", "exec"), namespace)  # noqa: S102 - our own output
    assert namespace["SendPollType"] is namespace["PollType"]
    assert namespace["__all__"] == ["LonelyType", "PollType", "SendPollType"]


def test_long_literal_is_one_value_per_line() -> None:
    values = tuple(f"value_number_{index}" for index in range(12))
    spec = _spec([TypeDef(name="Thing", description="", fields=(_field("kind", *values),))])
    source = render(spec)["enums.py"].decode()
    assert 'ThingKind: TypeAlias = Literal[\n    "value_number_0",\n' in source
    assert '    "value_number_11",\n]\n' in source


def test_alias_clashing_with_a_type_raises() -> None:
    spec = _spec(
        [
            TypeDef(name="Chat", description="", fields=(_field("type", "a", "b"),)),
            TypeDef(name="ChatType", description="", fields=()),
        ]
    )
    with pytest.raises(GenerationError, match="ChatType"):
        enum_aliases(spec)


def test_duplicate_alias_names_raise() -> None:
    spec = _spec(
        [TypeDef(name="SendPoll", description="", fields=(_field("type", "a", "b"),))],
        [Method(name="sendPoll", description="", parameters=(_field("type", "c", "d"),), returns=STRING)],
    )
    with pytest.raises(GenerationError, match="already used"):
        enum_aliases(spec)


def test_every_enum_field_of_the_spec_has_an_alias() -> None:
    """Every non-tag field and parameter with values is in the committed ``enums.py`` with exactly those values."""
    spec = decode(SPEC.read_bytes())
    enums = importlib.import_module("tgforge._generated.enums")
    tags = tag_fields(spec)
    owners = [(t.name, t.fields) for t in spec.types] + [(m.name, m.parameters) for m in spec.methods]
    expected = {
        alias_name(owner, item.name): set(item.values)
        for owner, fields in owners
        for item in fields
        if item.values and (owner, item.name) not in tags
    }
    assert len(expected) > 40
    assert set(enums.__all__) == set(expected)
    for name, values in expected.items():
        alias = getattr(enums, name)
        assert typing.get_origin(alias) is typing.Literal, name
        assert set(typing.get_args(alias)) == values, name
    assert set(typing.get_args(enums.ChatType)) == {"private", "group", "supergroup", "channel"}
    assert enums.ChatFullInfoType is enums.ChatType
    assert "❤‍🔥" in typing.get_args(enums.ReactionTypeEmojiEmoji)


def test_tag_fields_have_no_alias() -> None:
    enums = importlib.import_module("tgforge._generated.enums")
    for name in ("ChatMemberOwnerStatus", "BotCommandScopeChatType", "ReactionTypeEmojiType"):
        assert not hasattr(enums, name)


def test_committed_package_is_up_to_date() -> None:
    files = render(decode(SPEC.read_bytes()), load_overrides(SPEC.with_name("overrides.yaml")))
    for path, data in files.items():
        assert (GENERATED / path).read_bytes() == data, f"{path} is stale: rerun python -m codegen.generator"
    tree = ast.parse(files["enums.py"])
    assert ast.get_docstring(tree)
