"""The changelog tools (DEC-143): ``python -m codegen.changelog diff | notes | release``.

:func:`spec_diff` turns two :class:`codegen.spec.Spec` values into the Markdown block the update job adds to
``CHANGELOG.md`` and the PR body (DEC-144): one line per change, docs names in code spans, in fixed sections and in
docs order, so the same two specs always give the same bytes. No change gives an empty text.

``CHANGELOG.md`` (DEC-145) is the one source of the release notes: :func:`add_unreleased` appends a block under
``## Unreleased``, :func:`release_notes` reads the body of ``## X.Y.Z — DATE`` and :func:`release` turns
``Unreleased`` into that section, checking the DEC-002 numbering.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import TypeVar

import msgspec

from codegen.generator import python_name
from codegen.spec import ArrayOf, Field, Method, Primitive, Spec, TypeDef, TypeName, TypeRef, decode

__all__ = [
    "ChangelogError",
    "add_unreleased",
    "main",
    "release",
    "release_notes",
    "set_package_version",
    "set_project_version",
    "set_site_release",
    "spec_diff",
    "type_text",
]

ROOT = Path(__file__).resolve().parents[1]
UNRELEASED = "Unreleased"
_PART = r"(0|[1-9]\d*)"
"""One version number without leading zeros, so the version written is the one PyPI shows (``10.05.1`` refused)."""
_VERSION = re.compile(rf"{_PART}\.{_PART}\.{_PART}")
_RELEASE = re.compile(rf"{_VERSION.pattern} — (\d{{4}}-\d{{2}}-\d{{2}})")
_PROJECT_VERSION = re.compile(r'version = "[^"]*"')
_PACKAGE_VERSION = re.compile(r'__version__ = "[^"]*"')
_SITE_RELEASE = re.compile(r'(  released: )"[^"]*"(.*)')

_Item = TypeVar("_Item", Method, TypeDef)


def type_text(ref: TypeRef) -> str:
    """A type expression as the docs spell it: ``Integer``, ``Array of PhotoSize``, ``Integer or String``."""
    if isinstance(ref, Primitive | TypeName):
        return ref.name
    if isinstance(ref, ArrayOf):
        return f"Array of {type_text(ref.item)}"
    return " or ".join(type_text(option) for option in ref.options)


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


class ChangelogError(ValueError):
    """``CHANGELOG.md``, a version or ``pyproject.toml`` does not satisfy DEC-002 / DEC-145."""


def _sections(text: str) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """The lines before the first ``## `` heading, then each ``## `` heading's title and body lines, both stripped of
    leading and trailing blank lines."""
    preamble: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif sections:
            sections[-1][1].append(line)
        else:
            preamble.append(line)
    return _strip(preamble), [(title, _strip(body)) for title, body in sections]


def _strip(lines: list[str]) -> list[str]:
    start = 0
    while start < len(lines) and not lines[start].strip():
        start += 1
    end = len(lines)
    while end > start and not lines[end - 1].strip():
        end -= 1
    return lines[start:end]


def _render(preamble: list[str], sections: list[tuple[str, list[str]]]) -> str:
    """The file again: one blank line between blocks, LF, one final newline."""
    blocks = ["\n".join(preamble)] if preamble else []
    blocks.extend("\n".join([f"## {title}", *([""] + body if body else [])]) for title, body in sections)
    return "\n\n".join(blocks) + "\n"


def _unreleased(sections: list[tuple[str, list[str]]]) -> int:
    for index, (title, _) in enumerate(sections):
        if title == UNRELEASED:
            return index
    raise ChangelogError(f"no '## {UNRELEASED}' section")


def add_unreleased(changelog: str, block: str) -> str:
    """``changelog`` with ``block`` appended at the end of ``## Unreleased`` (after one blank line)."""
    preamble, sections = _sections(changelog)
    index = _unreleased(sections)
    title, body = sections[index]
    added = _strip(block.splitlines())
    sections[index] = (title, body + [""] + added if body and added else body + added)
    return _render(preamble, sections)


def _parse_version(version: str) -> tuple[int, int, int]:
    match = _VERSION.fullmatch(version)
    if match is None:
        raise ChangelogError(f"version {version!r} is not X.Y.Z (DEC-002)")
    major, minor, patch = (int(part) for part in match.groups())
    return major, minor, patch


def _check_bot_api(version: str, spec_version: str) -> None:
    major, minor, _ = _parse_version(version)
    if f"{major}.{minor}" != spec_version:
        raise ChangelogError(
            f"version {version}: X.Y must be the Bot API version of the spec, {spec_version} (DEC-002)"
        )


def release_notes(changelog: str, version: str, spec_version: str) -> str:
    """The body of ``## version — DATE``, ending in a newline: the GitHub Release notes.

    A missing or empty section is an error, and so is a version whose ``X.Y`` is not ``spec_version`` (DEC-002), except
    the ``0.0.x`` placeholders.
    """
    if not version.startswith("0.0."):
        _check_bot_api(version, spec_version)
    _, sections = _sections(changelog)
    for title, body in sections:
        if _RELEASE.fullmatch(title) is not None and title.split(" ", 1)[0] == version:
            if not body:
                raise ChangelogError(f"section '## {title}' is empty")
            return "\n".join(body) + "\n"
    raise ChangelogError(f"no '## {version} — DATE' section")


def release(changelog: str, version: str, date: datetime.date, spec_version: str) -> str:
    """``changelog`` with ``## Unreleased`` renamed to ``## version — date`` and a new empty one above it.

    DEC-002 numbering is checked: ``X.Y`` is ``spec_version``; ``Z`` is 0 when no release of that ``X.Y`` is in the
    file, else the previous ``Z`` + 1. An empty ``Unreleased`` is an error (a release always says what changed).
    """
    major, minor, patch = _parse_version(version)
    _check_bot_api(version, spec_version)
    preamble, sections = _sections(changelog)
    index = _unreleased(sections)
    if not sections[index][1]:
        raise ChangelogError(f"'## {UNRELEASED}' is empty: nothing to release")
    previous = [
        int(match.group(3))
        for title, _ in sections
        if (match := _RELEASE.fullmatch(title)) is not None and match.group(1, 2) == (str(major), str(minor))
    ]
    expected = max(previous) + 1 if previous else 0
    if patch != expected:
        raise ChangelogError(
            f"version {version}: the next {major}.{minor} release is {major}.{minor}.{expected} (DEC-002)"
        )
    sections[index] = (f"{version} — {date.isoformat()}", sections[index][1])
    sections.insert(index, (UNRELEASED, []))
    return _render(preamble, sections)


def set_project_version(pyproject: str, version: str) -> str:
    """``pyproject`` with its one ``version = "..."`` line replaced; no such line, or several, is an error."""
    lines = pyproject.split("\n")
    found = [index for index, line in enumerate(lines) if _PROJECT_VERSION.fullmatch(line)]
    if len(found) != 1:
        raise ChangelogError(f"pyproject.toml has {len(found)} 'version = \"...\"' lines, expected one")
    lines[found[0]] = f'version = "{version}"'
    return "\n".join(lines)


def set_package_version(init: str, version: str) -> str:
    """``init`` (``src/tgforge/__init__.py``) with its one ``__version__ = "..."`` line replaced, so
    ``tgforge.__version__`` follows ``project.version`` (DEC-150); none or several is an error."""
    lines = init.split("\n")
    found = [index for index, line in enumerate(lines) if _PACKAGE_VERSION.fullmatch(line)]
    if len(found) != 1:
        raise ChangelogError(f"__init__.py has {len(found)} '__version__ = \"...\"' lines, expected one")
    lines[found[0]] = f'__version__ = "{version}"'
    return "\n".join(lines)


def set_site_release(mkdocs: str, date: datetime.date) -> str:
    """``mkdocs`` (``mkdocs.yml``) with its one ``  released: "..."`` line (``extra.released``, the date the site's
    JSON-LD and footer show, DEC-200) set to ``date``, its comment kept; none or several is an error."""
    lines = mkdocs.split("\n")
    found = [(index, match) for index, line in enumerate(lines) if (match := _SITE_RELEASE.fullmatch(line))]
    if len(found) != 1:
        raise ChangelogError(f"mkdocs.yml has {len(found)} '  released: \"...\"' lines, expected one")
    index, match = found[0]
    lines[index] = f'{match.group(1)}"{date.isoformat()}"{match.group(2)}'
    return "\n".join(lines)


def _write_stdout(data: bytes) -> None:
    sys.stdout.flush()
    sys.stdout.buffer.write(data)
    sys.stdout.flush()


def _spec_version(path: str) -> str:
    return decode(Path(path).read_bytes()).version


def _read(path: str) -> str:
    return Path(path).read_bytes().decode()


def _notes(args: argparse.Namespace) -> int:
    _write_stdout(release_notes(_read(args.changelog), args.version, _spec_version(args.spec)).encode())
    return 0


def _write_all(files: dict[Path, bytes]) -> None:
    """Write every file or none (DEC-145): each to a temporary file next to it, then ``os.replace`` them in turn; a
    failure removes the temporary files and puts back the original bytes of the files already replaced."""
    originals = {path: path.read_bytes() for path in files}
    temporaries = {path: path.with_name(path.name + ".tmp") for path in files}
    replaced: list[Path] = []
    try:
        for path, data in files.items():
            temporaries[path].write_bytes(data)
        for path in files:
            os.replace(temporaries[path], path)
            replaced.append(path)
    except BaseException:
        for path in replaced:
            path.write_bytes(originals[path])
        for temporary in temporaries.values():
            temporary.unlink(missing_ok=True)
        raise


def _release(args: argparse.Namespace) -> int:
    date = datetime.date.fromisoformat(args.date) if args.date else datetime.date.today()
    changelog = release(_read(args.changelog), args.version, date, _spec_version(args.spec))
    pyproject = set_project_version(_read(args.pyproject), args.version)
    init = set_package_version(_read(args.init), args.version)
    mkdocs = set_site_release(_read(args.mkdocs), date)
    files = {Path(args.changelog): changelog, Path(args.pyproject): pyproject, Path(args.init): init}
    files[Path(args.mkdocs)] = mkdocs
    _write_all({path: text.encode() for path, text in files.items()})
    print(
        f"Released {args.version} in {args.changelog}, {args.pyproject}, {args.init} and {args.mkdocs}. Next: uv lock"
    )
    return 0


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
        _write_stdout(data)
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI: ``diff --old <spec> --new <spec> [-o FILE]``, ``notes VERSION``, ``release VERSION [--date D]``.

    ``notes`` and ``release`` read ``CHANGELOG.md``, ``spec/bot_api.json``, ``pyproject.toml``,
    ``src/tgforge/__init__.py`` and ``mkdocs.yml`` of the repository unless ``--changelog`` / ``--spec`` /
    ``--pyproject`` / ``--init`` / ``--mkdocs`` name other files; a failed check prints ``error: ...`` and exits 1
    with no file changed.
    """
    cli = argparse.ArgumentParser(prog="codegen.changelog", description="Changelog tools (DEC-143).")
    commands = cli.add_subparsers(dest="command", required=True)
    diff = commands.add_parser("diff", help="the changes between two bot_api.json files as Markdown (DEC-144)")
    diff.add_argument("--old", required=True, metavar="SPEC", help="the previous bot_api.json")
    diff.add_argument("--new", required=True, metavar="SPEC", help="the new bot_api.json")
    diff.add_argument(
        "-o", "--output", metavar="FILE", help="write the text to FILE (UTF-8, LF) instead of printing it"
    )
    notes = commands.add_parser("notes", help="print the CHANGELOG.md section of VERSION (the release notes)")
    release_cli = commands.add_parser(
        "release", help="turn '## Unreleased' into VERSION, set project.version, __version__ and the site's date"
    )
    for command in (notes, release_cli):
        command.add_argument("version", metavar="VERSION", help="X.Y.Z (DEC-002)")
        command.add_argument("--changelog", default=str(ROOT / "CHANGELOG.md"), metavar="FILE")
        command.add_argument("--spec", default=str(ROOT / "spec" / "bot_api.json"), metavar="SPEC")
    release_cli.add_argument("--pyproject", default=str(ROOT / "pyproject.toml"), metavar="FILE")
    release_cli.add_argument("--init", default=str(ROOT / "src" / "tgforge" / "__init__.py"), metavar="FILE")
    release_cli.add_argument("--mkdocs", default=str(ROOT / "mkdocs.yml"), metavar="FILE")
    release_cli.add_argument("--date", metavar="YYYY-MM-DD", help="the release date (default: today)")
    args = cli.parse_args(argv)
    if args.command == "diff":
        return _diff(args)
    try:
        return _notes(args) if args.command == "notes" else _release(args)
    except (ChangelogError, OSError, ValueError, msgspec.DecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
