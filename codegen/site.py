"""The docs site's pages (DEC-139): ``python -m codegen.site``, the fourth step of ``python -m codegen``.

Every file under ``docs/site/`` (the ``docs_dir`` of the hand-written ``mkdocs.yml``) is written here, from the
README and later the guide, the docstrings and ``examples/``; a file there that this step did not write is removed,
so a renamed page leaves nothing behind. The pages are committed and covered by the CI freshness check (DEC-120);
the ``docs`` job of ``ci.yml`` builds them with Zensical's strict build (DEC-137, DEC-139) and publishes nothing.

Today the site is its index: the README's title, tagline, the note under it and the "Why" section. Links to a README
heading (``#testing``) point to the README on GitHub until the README has pages of its own on the site.

The bytes are deterministic (no dates) and LF-terminated.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from codegen.llms import README, REPOSITORY, without_markers

__all__ = ["SITE_DIR", "SiteError", "main", "render", "render_index", "write"]

ROOT = Path(__file__).resolve().parents[1]

SITE_DIR = "docs/site"
"""The engine's ``docs_dir``, relative to the repository root: every file in it is written by this step."""

_FENCE = re.compile(r"^\s*(```|~~~)")
_SECTION = re.compile(r"^## (.+)$")
_INTERNAL_LINK = re.compile(r"\]\(#([^)\s]+)\)")


class SiteError(ValueError):
    """A source of the pages is missing or not shaped as expected."""


def _sections(text: str) -> list[tuple[str | None, str]]:
    """``text`` split at its ``##`` headings outside code blocks: (title or ``None`` for the top, the lines)."""
    sections: list[tuple[str | None, list[str]]] = [(None, [])]
    fenced = False
    for line in text.split("\n"):
        if _FENCE.match(line):
            fenced = not fenced
        elif not fenced and (match := _SECTION.match(line)):
            sections.append((match[1].strip(), []))
        sections[-1][1].append(line)
    return [(title, "\n".join(lines).strip("\n")) for title, lines in sections]


def render_index(readme: str) -> str:
    """The text of ``index.md``: the README's top (title, tagline, note) and its "Why" section."""
    sections = dict(_sections(without_markers(readme)))
    if "Why" not in sections:
        raise SiteError(f"{README}: no '## Why' section for the site's index")
    text = f"{sections[None]}\n\n{sections['Why']}\n"
    return _INTERNAL_LINK.sub(rf"]({REPOSITORY}#\1)", text)


def render(root: Path = ROOT) -> dict[str, str]:
    """Page path relative to :data:`SITE_DIR` → its text, for every file of the site."""
    readme = (root / README).read_bytes().decode("utf-8")
    return {"index.md": render_index(readme)}


def write(root: Path, files: dict[str, str]) -> None:
    """Write ``files`` under ``root / SITE_DIR`` (only those that changed) and remove every other file there."""
    site = root / SITE_DIR
    for name, text in files.items():
        path = site / name
        data = text.encode("utf-8")
        if not path.is_file() or path.read_bytes() != data:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    for path in sorted(site.rglob("*"), reverse=True):  # children before their directory
        if path.is_dir():
            if not any(path.iterdir()):
                path.rmdir()
        elif path.relative_to(site).as_posix() not in files:
            path.unlink()


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.site`` writes the pages into :data:`SITE_DIR` of the repository (:data:`ROOT`)."""
    cli = argparse.ArgumentParser(prog="codegen.site", description="Write the docs site's pages (DEC-139).")
    cli.parse_args(argv)
    try:
        write(ROOT, render(ROOT))
    except (OSError, SiteError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
