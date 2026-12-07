"""Cross-check ``spec/bot_api.json`` against an independent third-party spec of the same Bot API version.

The reference is ``tests/fixtures/telegram-bot-api-spec/api.json`` (source and license in the README next to it,
DEC-012). Its format: ``types`` / ``methods`` are name-keyed objects; fields and parameters have ``name``,
``types`` (a flat list of alternatives such as ``"Array of PhotoSize"``) and ``required``; abstract types list
``subtypes``; methods list ``returns`` alternatives.

Every difference must be listed below as intentional; anything else fails the test.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

import pytest
from codegen.spec import ArrayOf, Field, OneOf, Primitive, Spec, TypeName, TypeRef, decode

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec" / "bot_api.json"
REFERENCE = ROOT / "tests" / "fixtures" / "telegram-bot-api-spec" / "api.json"

# Intentional differences.
#
# 1. The reference spells the docs type ``True`` as ``Boolean``. We keep ``True`` (DEC-006: methods returning
#    ``True`` map to ``Literal[True]``), so our ``True`` is compared as ``Boolean``.
OUR_TRUE_AS = "Boolean"
# 2. ``RichText`` "can be either a String, an Array of RichText, or any of the following types". The reference puts
#    the prose alternatives into ``subtypes``; we list only the documented subtypes as members (DEC-008).
EXTRA_REFERENCE_MEMBERS: dict[str, tuple[str, ...]] = {"RichText": ("String", "Array of RichText")}


@pytest.fixture(scope="module")
def ours() -> Spec:
    return decode(SPEC.read_bytes())


@pytest.fixture(scope="module")
def reference() -> dict[str, Any]:
    return json.loads(REFERENCE.read_bytes())


def _render(ref: TypeRef) -> list[str]:
    """Our type ref as the reference's flat list of alternatives."""
    match ref:
        case Primitive(name="True"):
            return [OUR_TRUE_AS]
        case Primitive(name=name) | TypeName(name=name):
            return [name]
        case ArrayOf(item=item):
            return [f"Array of {option}" for option in _render(item)]
        case OneOf(options=options):
            return [option for item in options for option in _render(item)]
    raise AssertionError(ref)


def _compare_fields(owner: str, ours: tuple[Field, ...], theirs: list[dict[str, Any]]) -> list[str]:
    our_names = [field.name for field in ours]
    their_names = [field["name"] for field in theirs]
    if our_names != their_names:
        return [f"{owner}: names {our_names} != {their_names}"]
    problems = []
    for field, other in zip(ours, theirs, strict=True):
        if field.required != other["required"]:
            problems.append(f"{owner}.{field.name}: required {field.required} != {other['required']}")
        if _render(field.type) != other["types"]:
            problems.append(f"{owner}.{field.name}: type {_render(field.type)} != {other['types']}")
    return problems


def test_reference_is_the_same_bot_api_version(ours: Spec, reference: dict[str, Any]) -> None:
    assert reference["version"] == f"Bot API {ours.version}"
    released = datetime.datetime.strptime(reference["release_date"], "%B %d, %Y").date()
    assert released == ours.release_date


def test_reference_never_uses_true(reference: dict[str, Any]) -> None:
    """Guards intentional difference 1: if the reference starts spelling ``True``, compare it as is."""
    for section in ("types", "methods"):
        for item in reference[section].values():
            assert "True" not in item.get("returns", [])
            for field in item.get("fields", []):
                assert "True" not in field["types"], (item["name"], field["name"])


def test_same_type_and_method_names(ours: Spec, reference: dict[str, Any]) -> None:
    assert {t.name for t in ours.types} == set(reference["types"])
    assert {m.name for m in ours.methods} == set(reference["methods"])


def test_type_fields(ours: Spec, reference: dict[str, Any]) -> None:
    problems = []
    for type_def in ours.types:
        problems += _compare_fields(type_def.name, type_def.fields, reference["types"][type_def.name].get("fields", []))
    assert problems == []


def test_type_members(ours: Spec, reference: dict[str, Any]) -> None:
    problems = []
    for type_def in ours.types:
        theirs = tuple(reference["types"][type_def.name].get("subtypes", []))
        expected = EXTRA_REFERENCE_MEMBERS.get(type_def.name, ()) + type_def.members
        if theirs != expected:
            problems.append(f"{type_def.name}: members {expected} != {theirs}")
    assert problems == []


def test_subtype_of_matches_members(ours: Spec, reference: dict[str, Any]) -> None:
    parents: dict[str, set[str]] = {}
    for type_def in ours.types:
        for member in type_def.members:
            parents.setdefault(member, set()).add(type_def.name)
    theirs = {name: set(item["subtype_of"]) for name, item in reference["types"].items() if "subtype_of" in item}
    assert parents == theirs


def test_method_parameters(ours: Spec, reference: dict[str, Any]) -> None:
    problems = []
    for method in ours.methods:
        problems += _compare_fields(method.name, method.parameters, reference["methods"][method.name].get("fields", []))
    assert problems == []


def test_method_return_types(ours: Spec, reference: dict[str, Any]) -> None:
    problems = []
    for method in ours.methods:
        theirs = reference["methods"][method.name]["returns"]
        if _render(method.returns) != theirs:
            problems.append(f"{method.name}: returns {_render(method.returns)} != {theirs}")
    assert problems == []
