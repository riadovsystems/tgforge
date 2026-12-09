"""``codegen.changelog``: the spec diff as changelog text (DEC-143, DEC-144)."""

import datetime
from pathlib import Path

import msgspec
import pytest
from codegen.changelog import main, spec_diff, type_text
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeDef, TypeName, TypeRef, decode, encode

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec" / "bot_api.json"

INT = Primitive(name="Integer")
STR = Primitive(name="String")
DATE = datetime.date(2026, 11, 22)


def _field(name: str, type_: TypeRef = STR, *, required: bool = True, values: tuple[str, ...] = ()) -> Field:
    return Field(name=name, type=type_, required=required, description=f"{name} doc", values=values)


def _spec(*, methods: tuple[Method, ...] = (), types: tuple[TypeDef, ...] = (), version: str = "10.5") -> Spec:
    return Spec(version=version, release_date=DATE, methods=methods, types=types)


SEND = Method(
    name="sendThing", description="Sends.", parameters=(_field("chat_id", INT),), returns=TypeName(name="Message")
)
THING = TypeDef(name="Thing", description="A thing.", fields=(_field("id", INT), _field("kind", values=("a", "b"))))
UNION = TypeDef(name="Union", description="One of.", members=("Thing", "Other"), discriminator="kind")
BASE = _spec(methods=(SEND,), types=(THING, UNION))


def _with_method(**changes: object) -> Spec:
    return msgspec.structs.replace(BASE, methods=(msgspec.structs.replace(SEND, **changes),))


def _with_thing(**changes: object) -> Spec:
    return msgspec.structs.replace(BASE, types=(msgspec.structs.replace(THING, **changes), UNION))


def _with_union(**changes: object) -> Spec:
    return msgspec.structs.replace(BASE, types=(THING, msgspec.structs.replace(UNION, **changes)))


HEAD = "Docs revised, Bot API 10.5\n\n"
CASES = {
    "method added": (
        msgspec.structs.replace(BASE, methods=(SEND, Method(name="getHTTPInfo", description="", returns=STR))),
        "Added methods:\n- `getHTTPInfo` → `bot.get_http_info`\n",
    ),
    "method removed": (
        msgspec.structs.replace(BASE, methods=()),
        "Removed methods:\n- `sendThing` (was `bot.send_thing`)\n",
    ),
    "parameter added": (
        _with_method(parameters=(*SEND.parameters, _field("text", required=False))),
        "Changed methods:\n- `sendThing`: parameter `text` added (`String`, optional)\n",
    ),
    "parameter removed": (
        _with_method(parameters=()),
        "Changed methods:\n- `sendThing`: parameter `chat_id` removed\n",
    ),
    "parameter required flag": (
        _with_method(parameters=(_field("chat_id", INT, required=False),)),
        "Changed methods:\n- `sendThing`: parameter `chat_id` now optional\n",
    ),
    "parameter type": (
        _with_method(parameters=(_field("chat_id", OneOf(options=(INT, STR))),)),
        "Changed methods:\n- `sendThing`: parameter `chat_id` type `Integer` → `Integer or String`\n",
    ),
    "return type": (
        _with_method(returns=ArrayOf(item=TypeName(name="Message"))),
        "Changed methods:\n- `sendThing`: returns `Message` → `Array of Message`\n",
    ),
    "type added": (
        msgspec.structs.replace(BASE, types=(THING, UNION, TypeDef(name="Other", description=""))),
        "Added types:\n- `Other`\n",
    ),
    "type removed": (msgspec.structs.replace(BASE, types=(UNION,)), "Removed types:\n- `Thing`\n"),
    "field added": (
        _with_thing(fields=(*THING.fields, _field("photo", ArrayOf(item=TypeName(name="PhotoSize")), required=False))),
        "Changed types:\n- `Thing`: field `photo` added (`Array of PhotoSize`, optional)\n",
    ),
    "field removed": (_with_thing(fields=THING.fields[1:]), "Changed types:\n- `Thing`: field `id` removed\n"),
    "field type": (
        _with_thing(fields=(_field("id", STR), THING.fields[1])),
        "Changed types:\n- `Thing`: field `id` type `Integer` → `String`\n",
    ),
    "union member": (
        _with_union(members=("Thing", "Third")),
        "Changed types:\n- `Union`: member `Third` added\n- `Union`: member `Other` removed\n",
    ),
    "discriminator": (
        _with_union(discriminator=None),
        "Changed types:\n- `Union`: discriminator `kind` → none\n",
    ),
    "values": (
        _with_thing(fields=(THING.fields[0], _field("kind", values=("a", "c")))),
        "Changed types:\n- `Thing`: field `kind` value `c` added\n- `Thing`: field `kind` value `b` removed\n",
    ),
    "descriptions": (
        msgspec.structs.replace(
            BASE,
            methods=(msgspec.structs.replace(SEND, description="Sends a thing."),),
            types=(THING, msgspec.structs.replace(UNION, description="Any of.")),
        ),
        "Descriptions changed: `sendThing`, `Union`.\n",
    ),
    "field description": (
        _with_thing(fields=(msgspec.structs.replace(THING.fields[0], description="Identifier."), THING.fields[1])),
        "Descriptions changed: `Thing`.\n",
    ),
}


@pytest.mark.parametrize("name", list(CASES))
def test_one_change_of_each_kind(name: str) -> None:
    new, expected = CASES[name]
    assert spec_diff(BASE, new) == HEAD + expected


def test_field_made_required() -> None:
    old = _spec(types=(TypeDef(name="Thing", description="", fields=(_field("id", required=False),)),))
    new = _spec(types=(TypeDef(name="Thing", description="", fields=(_field("id"),)),))
    assert spec_diff(old, new) == HEAD + "Changed types:\n- `Thing`: field `id` now required\n"


def test_sections_in_fixed_order() -> None:
    old = BASE
    new = _spec(
        version="10.6",
        methods=(Method(name="getMe", description="", returns=STR),),
        types=(TypeDef(name="Other", description=""), msgspec.structs.replace(UNION, members=("Thing",))),
    )
    assert spec_diff(old, new) == (
        "Bot API 10.5 → 10.6 (2026-11-22)\n\n"
        "Added methods:\n- `getMe` → `bot.get_me`\n\n"
        "Removed methods:\n- `sendThing` (was `bot.send_thing`)\n\n"
        "Added types:\n- `Other`\n\n"
        "Removed types:\n- `Thing`\n\n"
        "Changed types:\n- `Union`: member `Other` removed\n"
    )


def test_version_only_change() -> None:
    new = msgspec.structs.replace(BASE, version="10.6", release_date=datetime.date(2027, 1, 15))
    assert spec_diff(BASE, new) == "Bot API 10.5 → 10.6 (2027-01-15)\n"


def test_date_only_change() -> None:
    new = msgspec.structs.replace(BASE, release_date=datetime.date(2026, 12, 1))
    assert spec_diff(BASE, new) == "Bot API 10.5 (2026-11-22 → 2026-12-01)\n"


def test_no_change_is_empty() -> None:
    assert spec_diff(BASE, BASE) == ""


def test_type_text() -> None:
    assert type_text(ArrayOf(item=ArrayOf(item=TypeName(name="PhotoSize")))) == "Array of Array of PhotoSize"
    assert type_text(OneOf(options=(TypeName(name="InputFile"), STR))) == "InputFile or String"


def _committed_with_additions() -> Spec:
    spec = decode(SPEC.read_bytes())
    method = Method(name="sendTest", description="Sends a test.", parameters=(_field("chat_id", INT),), returns=STR)
    types = tuple(
        msgspec.structs.replace(t, fields=(*t.fields, _field("test_note", required=False)))
        if t.name == "Message"
        else t
        for t in spec.types
    )
    return msgspec.structs.replace(spec, methods=(*spec.methods, method), types=types)


def test_committed_spec_against_itself_is_empty(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["diff", "--old", str(SPEC), "--new", str(SPEC)]) == 0
    assert capsys.readouterr().out == ""
    out = tmp_path / "diff.md"
    assert main(["diff", "--old", str(SPEC), "--new", str(SPEC), "-o", str(out)]) == 0
    assert out.read_bytes() == b""


def test_committed_spec_with_a_method_and_a_field(tmp_path: Path) -> None:
    new = tmp_path / "new.json"
    new.write_bytes(encode(_committed_with_additions()))
    first, second = tmp_path / "first.md", tmp_path / "second.md"
    assert main(["diff", "--old", str(SPEC), "--new", str(new), "-o", str(first)]) == 0
    assert main(["diff", "--old", str(SPEC), "--new", str(new), "-o", str(second)]) == 0
    version = decode(SPEC.read_bytes()).version
    expected = (
        f"Docs revised, Bot API {version}\n\n"
        "Added methods:\n- `sendTest` → `bot.send_test`\n\n"
        "Changed types:\n- `Message`: field `test_note` added (`String`, optional)\n"
    )
    assert first.read_bytes() == expected.encode()
    assert second.read_bytes() == first.read_bytes()
    assert b"\r" not in first.read_bytes()


def test_bad_spec_is_an_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "bad.json"
    bad.write_bytes(b"{}")
    assert main(["diff", "--old", str(SPEC), "--new", str(bad)]) == 1
    assert "error:" in capsys.readouterr().err
