"""Tests for the generated ``updates.py``: update kinds, payload types and ``update_kind_payload``."""

from __future__ import annotations

import datetime
import json
import typing
from pathlib import Path
from typing import Literal

import msgspec
import pytest
from codegen.generator import GenerationError, UpdateKindPlan, render, update_kinds
from codegen.spec import ArrayOf, Field, OneOf, Primitive, Spec, TypeDef, TypeName, decode

from tgforge._generated import types as t
from tgforge._generated import updates as u

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
UPDATES = ROOT / "tests" / "fixtures" / "updates"
SAMPLES = sorted(path.name for path in UPDATES.glob("*.json"))
UPDATE = next(typedef for typedef in SPEC.types if typedef.name == "Update")
KINDS = [item.name for item in UPDATE.fields if not item.required]


def _decode(data: bytes | str) -> t.Update:
    return msgspec.json.decode(data, type=t.Update, dec_hook=t.dec_hook)


# --- the committed module against the spec -------------------------------------------------------------------------


def test_committed_module_matches_the_generator() -> None:
    assert render(SPEC)["updates.py"] == (ROOT / "src" / "tgforge" / "_generated" / "updates.py").read_bytes()


def test_kinds_are_the_optional_update_fields_in_docs_order() -> None:
    assert list(typing.get_args(u.UpdateKind)) == KINDS
    assert list(u.UPDATE_KIND_TYPES) == KINDS
    assert set(t.Update.__struct_fields__) == {"update_id", *KINDS}
    assert [plan.name for plan in update_kinds(SPEC)] == KINDS


def test_kind_types_are_the_update_field_types() -> None:
    hints = typing.get_type_hints(t.Update)
    for kind in KINDS:
        assert hints[kind] == u.UPDATE_KIND_TYPES[kind] | None, kind
        spec_field = next(item for item in UPDATE.fields if item.name == kind)
        assert spec_field.type == TypeName(name=u.UPDATE_KIND_TYPES[kind].__name__), kind


def test_payload_union_pairs_each_kind_with_its_type() -> None:
    expected = [tuple[Literal[kind], u.UPDATE_KIND_TYPES[kind]] for kind in KINDS]  # type: ignore[valid-type]
    assert list(typing.get_args(u.UpdateKindPayload)) == expected


@pytest.mark.parametrize("kind", KINDS)
def test_every_kind_is_found(kind: str) -> None:
    payload = object()
    update = t.Update(update_id=1, **{kind: payload})  # msgspec does not validate on construction
    assert u.update_kind_payload(update) == (kind, payload)


def test_first_kind_in_docs_order_wins() -> None:
    update = t.Update(update_id=1, **{KINDS[-1]: "last", KINDS[0]: "first"})
    assert u.update_kind_payload(update) == (KINDS[0], "first")


def test_unknown_kind_returns_none() -> None:
    update = _decode(b'{"update_id": 7, "kind_from_the_future": {"id": 1}}')
    assert update == t.Update(update_id=7)
    assert u.update_kind_payload(update) is None


@pytest.mark.parametrize("name", SAMPLES)
def test_recorded_samples(name: str) -> None:
    raw = (UPDATES / name).read_bytes()
    (kind,) = set(json.loads(raw)) - {"update_id"}
    update = _decode(raw)
    result = u.update_kind_payload(update)
    assert result is not None
    assert result[0] == kind
    assert result[1] is getattr(update, kind)
    assert isinstance(result[1], u.UPDATE_KIND_TYPES[kind])


def test_samples_cover_several_kinds() -> None:
    kinds = {next(iter(set(json.loads((UPDATES / name).read_bytes())) - {"update_id"})) for name in SAMPLES}
    assert {"message", "callback_query", "chat_member"} <= kinds


def test_match_narrows_by_kind() -> None:
    update = _decode((UPDATES / "callback_query.json").read_bytes())
    match u.update_kind_payload(update):
        case ("callback_query", query):
            assert query.data == "order:42:confirm"
        case _:  # pragma: no cover
            pytest.fail("callback_query sample not recognised")


# --- generator rules on small specs --------------------------------------------------------------------------------

INTEGER = Primitive(name="Integer")


def _field(name: str, ref: object, required: bool = False) -> Field:
    return Field(name=name, type=ref, required=required, description="")  # type: ignore[arg-type]


def _spec(*kinds: Field, extra: tuple[TypeDef, ...] = ()) -> Spec:
    update = TypeDef(name="Update", description="", fields=(_field("update_id", INTEGER, True), *kinds))
    thing = TypeDef(name="Thing", description="", fields=(_field("id", INTEGER, True),))
    return Spec(version="1.0", release_date=datetime.date(2026, 1, 1), types=(update, thing, *extra))


def test_small_spec_renders_and_imports() -> None:
    spec = _spec(_field("thing", TypeName(name="Thing")), _field("other_thing", TypeName(name="Thing")))
    assert update_kinds(spec) == [UpdateKindPlan("thing", "Thing"), UpdateKindPlan("other_thing", "Thing")]
    source = render(spec)["updates.py"].decode()
    assert 'UpdateKind: TypeAlias = Literal["thing", "other_thing"]\n' in source
    assert '    if update.other_thing is not None:\n        return "other_thing", update.other_thing\n' in source


def test_spec_without_update_has_no_updates_module() -> None:
    spec = Spec(version="1.0", release_date=datetime.date(2026, 1, 1), types=())
    assert "updates.py" not in render(spec)
    with pytest.raises(GenerationError, match="no Update type"):
        update_kinds(spec)


@pytest.mark.parametrize(
    ("ref", "message"),
    [
        (ArrayOf(item=TypeName(name="Thing")), "single documented type"),
        (INTEGER, "single documented type"),
        (OneOf(options=(TypeName(name="Thing"), INTEGER)), "single documented type"),
        (TypeName(name="Unknown"), "single documented type"),
        (TypeName(name="Shape"), "must carry a struct, not Shape"),
    ],
)
def test_kind_must_carry_one_struct(ref: object, message: str) -> None:
    shape = TypeDef(name="Shape", description="", members=("Thing",), discriminator=None)
    with pytest.raises(GenerationError, match=message):
        update_kinds(_spec(_field("thing", ref), extra=(shape,)))


def test_kind_name_must_be_a_python_name() -> None:
    with pytest.raises(GenerationError, match="Update.newThing: an update kind must be a valid snake_case"):
        update_kinds(_spec(_field("newThing", TypeName(name="Thing"))))


def test_update_without_kinds_fails() -> None:
    with pytest.raises(GenerationError, match="no optional fields"):
        update_kinds(_spec())


def test_type_named_like_a_module_name_fails() -> None:
    clash = TypeDef(name="UpdateKind", description="", fields=(_field("id", INTEGER, True),))
    with pytest.raises(GenerationError, match="clash with names used by updates.py"):
        render(_spec(_field("thing", TypeName(name="Thing")), extra=(clash,)))


def test_kind_named_like_a_hand_written_bot_member_fails() -> None:
    """A kind ``error`` would generate ``on_error``, the error handler's name (DEC-044)."""
    with pytest.raises(GenerationError, match="decorator on_error clashes with a hand-written member of Bot"):
        render(_spec(_field("error", TypeName(name="Thing"))))
