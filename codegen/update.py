"""``python -m codegen.update [--html FILE] [--error-sources DIR] [--body FILE]``: the local part of the daily update
job (DEC-143, DEC-146).

Fetches the Bot API docs page (:mod:`codegen.fetch_docs`) into a temporary file, or takes ``--html``, and parses it
(:mod:`codegen.parser`). Then it checks the pinned sources of the error catalogue (DEC-156, DEC-186): the newest
commit of tdlib/telegram-bot-api's default branch (:func:`codegen.fetch_errors.latest_commit`); when it is not the pin
of ``spec/error_sources.json``, the sources at that commit are fetched (:func:`codegen.fetch_errors.make_pin`) and the
catalogue re-extracted (:func:`codegen.errors_catalogue.extract`). ``--error-sources DIR`` takes what
``codegen/fetch_errors.py --newest --output DIR`` fetched instead (:func:`read_error_sources`): the daily job fetches
them in an earlier step, the one with the token for the GitHub REST API, so this one, which runs freshly generated
code, has none (DEC-147, DEC-199). Every network call is made before anything is written. Three outcomes:

- ``parser-failed``: the parser raised :class:`codegen.parser.DocsParseError` (the page layout changed); the error goes
  to the body file and nothing in the repository changes (the error sources neither);
- ``unchanged``: the new spec is byte for byte ``spec/bot_api.json`` and the pin is the newest commit; nothing
  changes (a page that changed without changing the spec is not committed);
- ``changed``: a changed spec writes the page to ``tests/fixtures/bot_api.html`` and the spec to
  ``spec/bot_api.json``; a new commit writes the pin and ``spec/bot_api_errors.json``; ``python -m codegen`` runs, the
  spec diff (DEC-144) and the catalogue's diff (:func:`errors_diff`) go into ``CHANGELOG.md`` under ``## Unreleased``
  as one ``### Bot API changes`` block, and the body file holds a title line, the same block and a placeholder for
  the checks (filled by ``scripts/update_pr.py``). A new error text without a hint, a hinted one that is gone and a
  new method without a hand-written example fail ``python -m codegen`` (DEC-185, DEC-196, DEC-198): the PR is a draft
  with that failing check.

On ``changed`` the positional part of every method (DEC-161) is compared between the committed and the new spec, with
the ``positional`` overrides of ``spec/overrides.yaml``: a method of both whose list of positional parameters differs
would silently rebind positional calls, so ``positional`` is ``failure`` and the body names each such method with its
old and new list (the maintainer pins the old list with an override in the update PR, ``docs/dev/UPDATING.md``).

``outcome``, ``version``, ``codegen`` (``success`` / ``failure``, or ``skipped`` when nothing was regenerated) and
``positional`` (likewise) are appended to ``$GITHUB_OUTPUT`` when it is set, else printed. A failed fetch (network)
or a failed fetch of the error sources prints ``error: ...`` and exits 1, so the scheduled run fails; the three
outcomes exit 0. The DEC-012 reference
fixture is never touched.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from codegen import fetch_docs, fetch_errors
from codegen.changelog import add_unreleased, spec_diff
from codegen.errors_catalogue import Entry, extract, read_catalogue, read_sources
from codegen.fetch_errors import NEWEST_PIN, Opener, Pin, PinError, download, load_pin, newest, write_pin
from codegen.generator import python_name, rule_positional
from codegen.overrides import Overrides
from codegen.overrides import load as overrides_load
from codegen.parser import DocsParseError, render_spec
from codegen.spec import Spec, decode

__all__ = [
    "BODY_CHECKS",
    "CHANGES_HEADING",
    "ErrorSources",
    "Outcome",
    "Result",
    "body_text",
    "change_count",
    "errors_diff",
    "fetch_error_sources",
    "main",
    "positional_changes",
    "read_error_sources",
    "update",
]

ROOT = Path(__file__).resolve().parents[1]
SPEC = Path("spec") / "bot_api.json"
OVERRIDES = Path("spec") / "overrides.yaml"
FIXTURE = Path("tests") / "fixtures" / "bot_api.html"
CHANGELOG = Path("CHANGELOG.md")
PIN = Path("spec") / "error_sources.json"
CATALOGUE = Path("spec") / "bot_api_errors.json"
CHANGES_HEADING = "### Bot API changes"
POSITIONAL_HEADING = "### Positional order changed"
BODY_CHECKS = "<!-- checks -->"
"""The line of the body that ``scripts/update_pr.py`` replaces with the result of each check."""

Outcome = Literal["changed", "unchanged", "parser-failed"]


@dataclass(frozen=True)
class Result:
    """What :func:`update` did: the outcome, the Bot API version (the new one, else the committed one), the codegen
    result, the text for the body file and the positional check (DEC-161)."""

    outcome: Outcome
    version: str
    codegen: Literal["success", "failure", "skipped"]
    body: str
    positional: Literal["success", "failure", "skipped"] = "skipped"


@dataclass(frozen=True)
class ErrorSources:
    """The error sources at a newer commit than the pin: the new pin and the catalogue extracted from them (JSON)."""

    pin: Pin
    catalogue: str


def fetch_error_sources(root: Path, opener: Opener, directory: Path) -> ErrorSources | None:
    """``None`` when the pin under ``root`` is the newest commit of telegram-bot-api; else that commit's sources,
    fetched into ``directory``, its pin and the catalogue extracted from them. Network only, nothing under ``root``
    is written."""
    newest(directory, root / PIN, opener)
    return read_error_sources(root, directory)


def _not_fetched(url: str) -> bytes:
    raise PinError(f"{url}: not among the fetched error sources")


def read_error_sources(root: Path, directory: Path) -> ErrorSources | None:
    """What :func:`codegen.fetch_errors.newest` left in ``directory``: ``None`` when it found the pin under ``root``
    the newest commit (no :data:`~codegen.fetch_errors.NEWEST_PIN` there); else the newer pin and the catalogue
    extracted from its sources, each checked against its SHA-256 first. No network; a missing ``directory`` (the
    fetch step did not run) fails."""
    if not directory.is_dir():
        raise PinError(f"{directory}: no fetched error sources (codegen/fetch_errors.py --newest --output DIR)")
    if not (directory / NEWEST_PIN).is_file():
        return None
    pin = load_pin(directory / NEWEST_PIN)
    if pin.commit == load_pin(root / PIN).commit:
        return None
    download(pin, directory, _not_fetched)
    data = json.loads(pin.to_json())
    _, text = extract(read_sources(directory, data), data)
    return ErrorSources(pin, text)


def _texts(entries: list[Entry]) -> set[tuple[int, str]]:
    return {(entry.error_code, text) for entry in entries for text in entry.texts}


def errors_diff(old_pin: Pin, new_pin: Pin, old: list[Entry], new: list[Entry]) -> str:
    """The catalogue's part of the ``### Bot API changes`` block, in the style of DEC-144: an ``Error sources:`` line
    with the old and new commits, then ``Added errors:`` and ``Removed errors:`` with one ``- `` line per error text
    as sent (by code and text), each section only when it has lines."""
    td = f"`{old_pin.td_commit[:7]}`"
    if new_pin.td_commit != old_pin.td_commit:
        td += f" → `{new_pin.td_commit[:7]}`"
    blocks = [f"Error sources: telegram-bot-api `{old_pin.commit[:7]}` → `{new_pin.commit[:7]}`, td {td}\n"]
    before, after = _texts(old), _texts(new)
    for title, texts in (("Added errors", after - before), ("Removed errors", before - after)):
        if texts:
            blocks.append(f"{title}:\n" + "".join(f"- {code} `{text}`\n" for code, text in sorted(texts)))
    return "\n".join(blocks)


def _positional(spec: Spec, overrides: Overrides) -> dict[str, tuple[str, ...]]:
    # Not codegen.generator.positional_parts: its checks of the overrides are codegen's to report, not this one's.
    return {
        method.name: tuple(overrides.positional.get(method.name, rule_positional(method))) for method in spec.methods
    }


def positional_changes(old: Spec, new: Spec, overrides: Overrides) -> str:
    """The methods of both specs whose positional parameters (DEC-161) differ, one ``- `` line each with the old and
    the new call; ``""`` when none does."""
    before, after = _positional(old, overrides), _positional(new, overrides)
    lines: list[str] = []
    for name, names in after.items():
        if name in before and before[name] != names:
            call = python_name(name)
            lines.append(f"- `{name}`: `{call}({', '.join(before[name])})` → `{call}({', '.join(names)})`")
    return "\n".join(lines)


def change_count(diff: str) -> int:
    """The changes of a DEC-144 text: its ``- `` lines plus each name on the ``Descriptions changed:`` line."""
    count = 0
    for line in diff.splitlines():
        if line.startswith("- "):
            count += 1
        elif line.startswith("Descriptions changed: "):
            count += line.count(", ") + 1
    return count


def body_text(version: str, block: str, positional: str = "") -> str:
    """The PR body: ``Bot API X.Y: <n> changes``, the changelog block byte for byte, the methods whose positional
    parameters changed (if any), then the checks placeholder."""
    count = change_count(block)
    title = f"Bot API {version}: {count} change{'' if count == 1 else 's'}"
    moved = ""
    if positional:
        moved = (
            f"{POSITIONAL_HEADING}\n\nPositional calls of these methods would bind to other parameters; pin the old "
            f"list with an override under `positional:` of spec/overrides.yaml (DEC-161):\n\n{positional}\n\n"
        )
    return f"{title}\n\n{block}\n{moved}### Checks\n\n{BODY_CHECKS}\n"


def update(root: Path, html: bytes, regenerate: Callable[[], int], errors: ErrorSources | None = None) -> Result:
    """Compare the spec parsed from ``html`` with the committed one under ``root`` and, when it changed or ``errors``
    (:func:`fetch_error_sources`) is given, write the page and the spec, the pin and the catalogue, and the changelog,
    and call ``regenerate`` (``python -m codegen``, its exit code) once."""
    spec_path = root / SPEC
    committed = spec_path.read_bytes()
    old = decode(committed)
    try:
        data = render_spec(html)
    except (DocsParseError, UnicodeDecodeError) as error:
        body = f"`codegen.parser` failed on the Bot API docs page:\n\n```text\n{error}\n```\n"
        return Result("parser-failed", old.version, "skipped", body)
    if data == committed and errors is None:
        return Result("unchanged", old.version, "skipped", "")
    new = decode(data)
    parts = [spec_diff(old, new)]
    if errors is not None:
        old_entries = read_catalogue((root / CATALOGUE).read_bytes())
        parts.append(errors_diff(load_pin(root / PIN), errors.pin, old_entries, read_catalogue(errors.catalogue)))
    block = f"{CHANGES_HEADING}\n\n" + "\n".join(part for part in parts if part)
    moved = positional_changes(old, new, overrides_load(root / OVERRIDES))
    if data != committed:
        (root / FIXTURE).write_bytes(html)
        spec_path.write_bytes(data)
    if errors is not None:
        write_pin(errors.pin, root / PIN)
        (root / CATALOGUE).write_bytes(errors.catalogue.encode())
    codegen = "success" if regenerate() == 0 else "failure"
    changelog = root / CHANGELOG
    changelog.write_bytes(add_unreleased(changelog.read_bytes().decode(), block).encode())
    positional = "failure" if moved else "success"
    return Result("changed", new.version, codegen, body_text(new.version, block, moved), positional)


def _run_codegen() -> int:
    from codegen.__main__ import main as regenerate_all  # noqa: PLC0415 - only the real run needs it

    return regenerate_all([])


def _write_outputs(result: Result) -> None:
    lines = (
        f"outcome={result.outcome}\nversion={result.version}\ncodegen={result.codegen}\n"
        f"positional={result.positional}\n"
    )
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with Path(target).open("a", encoding="utf-8", newline="\n") as file:
            file.write(lines)
    else:
        sys.stdout.write(lines)


def _fetch_to_file(fetch: Callable[[], bytes], directory: Path) -> Path:
    path = directory / "bot_api.html"
    path.write_bytes(fetch())
    return path


def main(
    argv: list[str] | None = None,
    *,
    root: Path = ROOT,
    fetch: Callable[[], bytes] = fetch_docs.fetch,
    opener: Opener = fetch_errors.fetch_url,
    regenerate: Callable[[], int] = _run_codegen,
) -> int:
    """CLI; the tests inject ``root``, ``fetch``, ``opener`` and ``regenerate`` (a temporary copy, no network, no
    codegen, or a codegen run of their own)."""
    cli = argparse.ArgumentParser(prog="codegen.update", description="The local part of the daily update (DEC-143).")
    cli.add_argument("--html", type=Path, metavar="FILE", help="a recorded docs page instead of fetching it")
    cli.add_argument(
        "--error-sources",
        type=Path,
        metavar="DIR",
        help="the error sources fetched by codegen/fetch_errors.py --newest --output DIR instead of fetching them",
    )
    cli.add_argument("--body", type=Path, metavar="FILE", help="write the PR body or the parser error to FILE")
    args = cli.parse_args(argv)
    with tempfile.TemporaryDirectory() as directory:
        try:
            page = args.html if args.html is not None else _fetch_to_file(fetch, Path(directory))
        except (OSError, http.client.HTTPException) as error:
            print(f"error: fetching the docs page failed: {error}", file=sys.stderr)
            return 1
        html = page.read_bytes()
        try:
            if args.error_sources is not None:
                errors = read_error_sources(root, args.error_sources)
            else:
                errors = fetch_error_sources(root, opener, Path(directory) / "error_sources")
        except (OSError, http.client.HTTPException, PinError, ValueError) as error:
            print(f"error: fetching the error sources failed: {error}", file=sys.stderr)
            return 1
        result = update(root, html, regenerate, errors)
    if args.body is not None and result.body:
        args.body.write_bytes(result.body.encode())
    _write_outputs(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
