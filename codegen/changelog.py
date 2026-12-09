"""The changelog tools (DEC-143): ``python -m codegen.changelog diff --old <spec> --new <spec> [-o FILE]``.

:func:`spec_diff` turns two :class:`codegen.spec.Spec` values into the Markdown block the update job adds to
``CHANGELOG.md`` and the PR body (DEC-144): one line per change, docs names in code spans, in fixed sections and in
docs order, so the same two specs always give the same bytes. No change gives an empty text.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import TypeVar

import msgspec

from codegen.generator import python_name
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeDef, TypeName, TypeRef, decode

__all__ = ["main", "spec_diff", "type_text"]

_Item = TypeVar("_Item", Method, TypeDef)


def type_text(ref: TypeRef) -> str:
    """A type expression as the docs spell it: ``Integer``, ``Array of PhotoSize``, ``Integer or String``."""
    if isinstance(ref, Primitive | TypeName):
        return ref.name
    if isinstance(ref, ArrayOf):
        return f"Array of {type_text(ref.item)}"
    if isinstance(ref, OneOf):
        return " or ".join(type_text(option) for option in ref.options)
    raise TypeError(f"not a type expression: {ref!r}")


def _code(text: str) -> str:
    return f"`{text}`"


def _version_line(old: Spec, new: Spec) -> str:
    if old.version != new.version:
        return f"Bot API {old.version} → {new.version} ({new.release_date.isoformat()})"
    if old.release_date != new.release_date:
        return f"Bot API {new.version} ({old.release_date.isoformat()} → {new.release_date.isoformat()})"
    return f"Docs revised, Bot API {new.version}"


def _optional(field: Field) -> str:
    return "required" if field.required else "optional"


def _field_changes(kind: str, old: Sequence[Field], new: Sequence[Field]) -> list[str]:
    """The changes of a field or parameter list: the new list in order, then the removed ones in the old order."""
    before = {field.name: field for field in old}
    after = {field.name for field in new}
    lines: list[str] = []
    for field in new:
        name = f"{kind} {_code(field.name)}"
        previous = before.get(field.name)
        if previous is None:
            lines.append(f"{name} added ({_code(type_text(field.type))}, {_optional(field)})")
            continue
        if previous.required != field.required:
            lines.append(f"{name} now {_optional(field)}")
        if previous.type != field.type:
            lines.append(f"{name} type {_code(type_text(previous.type))} → {_code(type_text(field.type))}")
        lines.extend(f"{name} value {_code(value)} added" for value in field.values if value not in previous.values)
        lines.extend(f"{name} value {_code(value)} removed" for value in previous.values if value not in field.values)
    lines.extend(f"{kind} {_code(field.name)} removed" for field in old if field.name not in after)
    return lines


def _method_changes(old: Method, new: Method) -> list[str]:
    lines = _field_changes("parameter", old.parameters, new.parameters)
    if old.returns != new.returns:
        lines.append(f"returns {_code(type_text(old.returns))} → {_code(type_text(new.returns))}")
    return lines


def _type_changes(old: TypeDef, new: TypeDef) -> list[str]:
    lines = _field_changes("field", old.fields, new.fields)
    lines.extend(f"member {_code(member)} added" for member in new.members if member not in old.members)
    lines.extend(f"member {_code(member)} removed" for member in old.members if member not in new.members)
    if old.discriminator != new.discriminator:
        before = _code(old.discriminator) if old.discriminator else "none"
        after = _code(new.discriminator) if new.discriminator else "none"
        lines.append(f"discriminator {before} → {after}")
    return lines


def _descriptions_changed(old: Method | TypeDef, new: Method | TypeDef) -> bool:
    if old.description != new.description:
        return True
    before = {field.name: field.description for field in _fields(old)}
    return any(before.get(field.name, field.description) != field.description for field in _fields(new))


def _fields(item: Method | TypeDef) -> tuple[Field, ...]:
    return item.parameters if isinstance(item, Method) else item.fields


def _compare(
    old: Iterable[_Item], new: Iterable[_Item], changes: Callable[[_Item, _Item], list[str]]
) -> tuple[list[_Item], list[_Item], list[str], list[str]]:
    """Added (new order), removed (old order), change lines (new order) and names with a changed description."""
    old_list, new_list = list(old), list(new)
    before = {item.name: item for item in old_list}
    after = {item.name for item in new_list}
    added = [item for item in new_list if item.name not in before]
    removed = [item for item in old_list if item.name not in after]
    changed: list[str] = []
    described: list[str] = []
    for item in new_list:
        previous = before.get(item.name)
        if previous is None:
            continue
        changed.extend(f"- {_code(item.name)}: {line}" for line in changes(previous, item))
        if _descriptions_changed(previous, item):
            described.append(_code(item.name))
    return added, removed, changed, described


def spec_diff(old: Spec, new: Spec) -> str:
    """The changes from ``old`` to ``new`` as a Markdown block ending in a newline; ``""`` when they are equal.

    The version line comes first, then the sections that have lines: added, removed and changed methods, added,
    removed and changed types, and a last line naming the methods and types whose descriptions (or the descriptions
    of their parameters or fields) changed, without the text.
    """
    if old == new:
        return ""
    added_m, removed_m, changed_m, described_m = _compare(old.methods, new.methods, _method_changes)
    added_t, removed_t, changed_t, described_t = _compare(old.types, new.types, _type_changes)
    sections = [
        ("Added methods", [f"- {_code(m.name)} → {_code('bot.' + python_name(m.name))}" for m in added_m]),
        ("Removed methods", [f"- {_code(m.name)} (was {_code('bot.' + python_name(m.name))})" for m in removed_m]),
        ("Changed methods", changed_m),
        ("Added types", [f"- {_code(t.name)}" for t in added_t]),
        ("Removed types", [f"- {_code(t.name)}" for t in removed_t]),
        ("Changed types", changed_t),
    ]
    blocks = [_version_line(old, new)]
    blocks.extend(f"{title}:\n" + "\n".join(lines) for title, lines in sections if lines)
    if described_m or described_t:
        blocks.append(f"Descriptions changed: {', '.join(described_m + described_t)}.")
    return "\n\n".join(blocks) + "\n"


def _diff(args: argparse.Namespace) -> int:
    try:
        old = decode(Path(args.old).read_bytes())
        new = decode(Path(args.new).read_bytes())
    except (OSError, msgspec.DecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    data = spec_diff(old, new).encode()
    if args.output is not None:
        Path(args.output).write_bytes(data)
    else:
        sys.stdout.flush()
        sys.stdout.buffer.write(data)
        sys.stdout.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.changelog diff --old <spec> --new <spec> [-o FILE]`` (bytes in, UTF-8 LF out)."""
    cli = argparse.ArgumentParser(prog="codegen.changelog", description="Changelog tools (DEC-143).")
    commands = cli.add_subparsers(dest="command", required=True)
    diff = commands.add_parser("diff", help="the changes between two bot_api.json files as Markdown (DEC-144)")
    diff.add_argument("--old", required=True, metavar="SPEC", help="the previous bot_api.json")
    diff.add_argument("--new", required=True, metavar="SPEC", help="the new bot_api.json")
    diff.add_argument(
        "-o", "--output", metavar="FILE", help="write the text to FILE (UTF-8, LF) instead of printing it"
    )
    args = cli.parse_args(argv)
    return _diff(args)


if __name__ == "__main__":
    raise SystemExit(main())
