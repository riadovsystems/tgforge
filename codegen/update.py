"""``python -m codegen.update [--html FILE] [--body FILE]``: the local part of the daily update job (DEC-143, DEC-146).

Fetches the Bot API docs page (:mod:`codegen.fetch_docs`, the one network call) into a temporary file, or takes
``--html``, and parses it (:mod:`codegen.parser`). Three outcomes:

- ``parser-failed``: the parser raised :class:`codegen.parser.DocsParseError` (the page layout changed); the error goes
  to the body file and nothing in the repository changes;
- ``unchanged``: the new spec is byte for byte ``spec/bot_api.json``; nothing changes (a page that changed without
  changing the spec is not committed);
- ``changed``: the page is written to ``tests/fixtures/bot_api.html``, the spec to ``spec/bot_api.json``,
  ``python -m codegen`` runs, the spec diff (DEC-144) goes into ``CHANGELOG.md`` under ``## Unreleased`` as a
  ``### Bot API changes`` block, and the body file holds a title line, the same block and a placeholder for the
  checks (filled by ``scripts/update_pr.py``).

On ``changed`` the positional part of every method (DEC-161) is compared between the committed and the new spec, with
the ``positional`` overrides of ``spec/overrides.yaml``: a method of both whose list of positional parameters differs
would silently rebind positional calls, so ``positional`` is ``failure`` and the body names each such method with its
old and new list (the maintainer pins the old list with an override in the update PR, ``docs/dev/UPDATING.md``).

``outcome``, ``version``, ``codegen`` (``success`` / ``failure``, or ``skipped`` when nothing was regenerated) and
``positional`` (likewise) are appended to ``$GITHUB_OUTPUT`` when it is set, else printed. A failed fetch (network)
prints ``error: ...`` and exits 1, so the scheduled run fails; the three outcomes exit 0. The DEC-012 reference
fixture is never touched.
"""

from __future__ import annotations

import argparse
import http.client
import os
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from codegen import fetch_docs
from codegen.changelog import add_unreleased, spec_diff
from codegen.generator import python_name, rule_positional
from codegen.overrides import Overrides
from codegen.overrides import load as overrides_load
from codegen.parser import DocsParseError, render_spec
from codegen.spec import Spec, decode

__all__ = [
    "BODY_CHECKS",
    "CHANGES_HEADING",
    "Outcome",
    "Result",
    "body_text",
    "change_count",
    "main",
    "positional_changes",
    "update",
]

ROOT = Path(__file__).resolve().parents[1]
SPEC = Path("spec") / "bot_api.json"
OVERRIDES = Path("spec") / "overrides.yaml"
FIXTURE = Path("tests") / "fixtures" / "bot_api.html"
CHANGELOG = Path("CHANGELOG.md")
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


def update(root: Path, html: bytes, regenerate: Callable[[], int]) -> Result:
    """Compare the spec parsed from ``html`` with the committed one under ``root`` and, when it changed, write the page,
    the spec and the changelog and call ``regenerate`` (``python -m codegen``, its exit code) once."""
    spec_path = root / SPEC
    committed = spec_path.read_bytes()
    old = decode(committed)
    try:
        data = render_spec(html)
    except (DocsParseError, UnicodeDecodeError) as error:
        body = f"`codegen.parser` failed on the Bot API docs page:\n\n```text\n{error}\n```\n"
        return Result("parser-failed", old.version, "skipped", body)
    if data == committed:
        return Result("unchanged", old.version, "skipped", "")
    new = decode(data)
    block = f"{CHANGES_HEADING}\n\n{spec_diff(old, new)}"
    moved = positional_changes(old, new, overrides_load(root / OVERRIDES))
    (root / FIXTURE).write_bytes(html)
    spec_path.write_bytes(data)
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
    regenerate: Callable[[], int] = _run_codegen,
) -> int:
    """CLI; the tests inject ``root``, ``fetch`` and ``regenerate`` (a temporary copy, no network, no codegen)."""
    cli = argparse.ArgumentParser(prog="codegen.update", description="The local part of the daily update (DEC-143).")
    cli.add_argument("--html", type=Path, metavar="FILE", help="a recorded docs page instead of fetching it")
    cli.add_argument("--body", type=Path, metavar="FILE", help="write the PR body or the parser error to FILE")
    args = cli.parse_args(argv)
    with tempfile.TemporaryDirectory() as directory:
        try:
            page = args.html if args.html is not None else _fetch_to_file(fetch, Path(directory))
        except (OSError, http.client.HTTPException) as error:
            print(f"error: fetching the docs page failed: {error}", file=sys.stderr)
            return 1
        html = page.read_bytes()
    result = update(root, html, regenerate)
    if args.body is not None and result.body:
        args.body.write_bytes(result.body.encode())
    _write_outputs(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
