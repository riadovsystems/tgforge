"""The docs site's pages (DEC-139): ``python -m codegen.site``, the fourth step of ``python -m codegen``.

Every file under ``docs/site/`` (the ``docs_dir`` of the hand-written ``mkdocs.yml``) is written here, from the
README and the guide, later the docstrings and ``examples/``; a file there that this step did not write is removed,
so a renamed page leaves nothing behind. The pages are committed and covered by the CI freshness check (DEC-120);
the ``docs`` job of ``ci.yml`` builds them with Zensical's strict build (DEC-137, DEC-139) and publishes nothing.

The README is split at its ``##`` headings: the index holds its title, tagline, the note under it, "Why" and
"License"; every other section is a page of its own named after its heading (``## Testing`` → ``testing.md``), the
section's heading its title (each heading one level up). The guide (``src/tgforge/AGENTS.md``) is ``guide.md`` as it
is. The ``<!-- generated -->`` marker lines are dropped, the blocks kept. A README link to one of its headings
(``#long-texts``) points to the page that now holds it (``conveniences.md#long-texts``, or ``testing.md`` for a page's
own title), and a GitHub link to a file that is a page of the site (the guide) points to that page.

Anchors follow the engine's rule (:func:`anchors`, DEC-139), so the offline link checker of ``tests/test_site.py``
sees the same ids as the build.

The bytes are deterministic (no dates) and LF-terminated.
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path

from codegen.llms import BLOB, GUIDE, RAW, README, without_markers

__all__ = ["SITE_DIR", "SiteError", "anchors", "main", "page_name", "render", "render_pages", "slugify", "write"]

ROOT = Path(__file__).resolve().parents[1]

SITE_DIR = "docs/site"
"""The engine's ``docs_dir``, relative to the repository root: every file in it is written by this step."""

INDEX_SECTIONS = ("Why", "License")
"""The README sections that stay on the index, after its top (title, tagline, note)."""

GUIDE_PAGE = "guide.md"

FILE_PAGES = {
    f"{BLOB}/{GUIDE}": GUIDE_PAGE,
    f"{BLOB}/llms.txt": "llms.txt",
    f"{RAW}/llms-full.txt": "llms-full.txt",
}
"""A GitHub link to a repository file → the site file that replaces it, used once the site has that file."""

_FENCE = re.compile(r"^\s*(```|~~~)")
_SECTION = re.compile(r"^## (.+)$")
_HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")
_EXPLICIT = re.compile(r"\s*\{\s*#([^\s}]+)[^}]*\}$")
_LINK = re.compile(r"\]\(([^)\s]+)\)")


class SiteError(ValueError):
    """A source of the pages is missing or not shaped as expected."""


def _outside_fences(text: str) -> list[tuple[bool, str]]:
    """Each line of ``text`` with whether it is outside a fenced code block (fence lines count as inside)."""
    lines: list[tuple[bool, str]] = []
    fenced = False
    for line in text.split("\n"):
        if _FENCE.match(line):
            fenced = not fenced
            lines.append((False, line))
        else:
            lines.append((not fenced, line))
    return lines


def _sections(text: str) -> list[tuple[str | None, str]]:
    """``text`` split at its ``##`` headings outside code blocks: (title or ``None`` for the top, the lines)."""
    sections: list[tuple[str | None, list[str]]] = [(None, [])]
    for outside, line in _outside_fences(text):
        if outside and (match := _SECTION.match(line)):
            sections.append((match[1].strip(), []))
        sections[-1][1].append(line)
    return [(title, "\n".join(lines).strip("\n")) for title, lines in sections]


def slugify(title: str) -> str:
    """The id the engine gives a heading (Python-Markdown's ``toc`` default, DEC-139), from its Markdown title.

    The title's text is taken without code-span backticks and link targets, then: NFKD, ASCII only, every character
    but word characters, spaces and ``-`` dropped, lower case, runs of spaces and ``-`` one ``-``.
    """
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title).replace("`", "")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def anchors(text: str) -> list[str]:
    """Every anchor of a page, in order: its headings' ids, a repeated id suffixed ``_1``, ``_2``… as the engine does.

    A heading ending in an explicit ``{ #name }`` (``attr_list``) has the id ``name``.
    """
    found: list[str] = []
    for outside, line in _outside_fences(text):
        if not outside or not (match := _HEADING.match(line)):
            continue
        if explicit := _EXPLICIT.search(match[2]):
            found.append(explicit[1])
            continue
        anchor = base = slugify(match[2])
        count = 0
        while anchor in found:
            count += 1
            anchor = f"{base}_{count}"
        found.append(anchor)
    return found


def page_name(title: str) -> str:
    """The page of a README section: its heading's id and ``.md`` (``Calling the API`` → ``calling-the-api.md``)."""
    return f"{slugify(title)}.md"


def _promoted(section: str) -> str:
    """A README section as a page: every heading outside code blocks one level up (``## Testing`` → ``# Testing``)."""
    lines = [line[1:] if outside and _HEADING.match(line) else line for outside, line in _outside_fences(section)]
    return "\n".join(lines)


def _rewrite_links(page: str, text: str, owners: dict[str, tuple[str, bool]], files: set[str]) -> str:
    """``text`` of ``page`` with README anchor links pointing to their page and GitHub file links to site files."""

    def target(match: re.Match[str]) -> str:
        url = match[1]
        if url.startswith("#"):
            anchor = url[1:]
            if anchor not in owners:
                raise SiteError(f"{README}: a link to #{anchor}, which no heading has")
            owner, is_title = owners[anchor]
            if owner != page:
                url = owner if is_title else f"{owner}#{anchor}"
        elif FILE_PAGES.get(url) in files:
            url = FILE_PAGES[url]
        return f"]({url})"

    lines = [_LINK.sub(target, line) if outside else line for outside, line in _outside_fences(text)]
    return "\n".join(lines)


def render_pages(readme: str, guide: str, extra: frozenset[str] = frozenset()) -> dict[str, str]:
    """Page path → text for the pages from the README and the guide (``extra``: the site's other files)."""
    sections = _sections(without_markers(readme))
    named = dict(sections)
    if "Why" not in named:
        raise SiteError(f"{README}: no '## Why' section for the site's index")
    top = [named[None]] + [named[title] for title in INDEX_SECTIONS if title in named]
    pages = {"index.md": "\n\n".join(top) + "\n"}
    for title, section in sections:
        if title is None or title in INDEX_SECTIONS:
            continue
        name = page_name(title)
        if name in pages or name == GUIDE_PAGE:
            raise SiteError(f"{README}: the section '## {title}' would be the page {name}, which is taken")
        pages[name] = _promoted(section) + "\n"
    owners: dict[str, tuple[str, bool]] = {}
    for name, text in pages.items():
        for position, anchor in enumerate(anchors(text)):
            owners.setdefault(anchor, (name, position == 0 and name != "index.md"))
    guide_text = without_markers(guide).rstrip("\n") + "\n"
    files = {*pages, GUIDE_PAGE, *extra}
    pages = {name: _rewrite_links(name, text, owners, files) for name, text in pages.items()}
    guide_owners = {anchor: (GUIDE_PAGE, False) for anchor in anchors(guide_text)}
    try:
        pages[GUIDE_PAGE] = _rewrite_links(GUIDE_PAGE, guide_text, guide_owners, files)
    except SiteError as error:
        raise SiteError(str(error).replace(README, GUIDE)) from None
    return pages


def render(root: Path = ROOT) -> dict[str, str]:
    """Page path relative to :data:`SITE_DIR` → its text, for every file of the site."""
    readme = (root / README).read_bytes().decode("utf-8")
    guide = (root / GUIDE).read_bytes().decode("utf-8")
    return render_pages(readme, guide)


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
