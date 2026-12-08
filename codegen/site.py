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
import html
import re
import sys
import unicodedata
from pathlib import Path
from typing import TYPE_CHECKING

from codegen.llms import BLOB, GUIDE, RAW, README, without_markers

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = [
    "SITE_DIR",
    "SiteError",
    "anchors",
    "main",
    "map_links",
    "page_name",
    "render",
    "render_pages",
    "slugify",
    "write",
]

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
_QUOTE = re.compile(r"^(?: {0,3}> ?)+")
_ATX = re.compile(r"^#{1,6}((?:\\.|[^\\])*?)#*\s*$")
_SETEXT = re.compile(r"^[=-]+ *$")
_ATTR_LIST = re.compile(r" +\{:? *([^}\n ][^\n]*?) *\} *$")
_EXPLICIT = re.compile(r" +\{:? *(?:[^}\n]* )?#([^\s}]+)[^}\n]*\} *$")
_IDCOUNT = re.compile(r"^(.*)_([0-9]+)$")
_CODE_SPAN = re.compile(r"(?<!\\)(`+)(.+?)(?<!`)\1(?!`)")
_INLINE_LINK = re.compile(r"""\]\(\s*<?(?P<url>[^)\s<>]+)>?(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)""")
_REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*<?(?P<url>[^\s<>]+)>?(?:\s+.*)?$")
_AUTOLINK = re.compile(  # <https://…>, or a path with an extension: <c.txt>, not an HTML tag
    r"(?<!\]\()<(?P<url>[a-zA-Z][a-zA-Z0-9+.-]*:[^\s<>]+|[\w.-]+(?:/[\w.-]+)*\.[A-Za-z0-9]+(?:#[^\s<>]*)?)>"
)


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


def _code_split(text: str) -> list[tuple[bool, str]]:
    """``text`` cut into (is a code span, the piece); a code span's piece is its content, without the backticks."""
    pieces: list[tuple[bool, str]] = []
    position = 0
    for match in _CODE_SPAN.finditer(text):
        pieces.append((False, text[position : match.start()]))
        pieces.append((True, match[2].strip()))
        position = match.end()
    pieces.append((False, text[position:]))
    return pieces


def _plain(text: str) -> str:
    """The text a Markdown piece outside code spans renders to: links, inline HTML, emphasis and escapes resolved."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("\\_", "\0")  # an escaped underscore is no emphasis
    text = re.sub(r"(?<!\w)(_{1,3})(?!_)(.+?)(?<!_)\1(?!\w)", r"\2", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", text).replace("\0", "_")
    return html.unescape(text)


def slugify(title: str) -> str:
    """The id the engine gives a heading (Python-Markdown's ``toc`` default, DEC-139), from its Markdown title.

    The title's rendered text (code spans' content as written; elsewhere links as their text, inline HTML tags,
    underscore emphasis and backslash escapes resolved, entities decoded), then: NFKD, ASCII only, every character
    but word characters, spaces and ``-`` dropped, lower case, runs of spaces and ``-`` one ``-``.
    """
    text = "".join(piece if code else _plain(piece) for code, piece in _code_split(title))
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", text)


def _headings(text: str) -> list[str]:
    """The Markdown titles of the headings of a page, in order, as the engine finds them.

    Outside fenced code, after any blockquote ``>`` prefix: a line starting with ``#`` to ``######`` (trailing ``#``
    dropped), or a non-blank line followed by a line of ``=`` or ``-`` (setext).
    """
    titles: list[str] = []
    previous = ""
    for outside, line in _outside_fences(text):
        line = _QUOTE.sub("", line) if outside else ""
        if match := _ATX.match(line):
            titles.append(match[1].strip())
            line = ""
        elif _SETEXT.match(line) and previous.strip() and not _ATX.match(previous):
            titles.append(previous.strip())
            line = ""
        previous = line
    return titles


def _unique(anchor: str, taken: set[str]) -> str:
    """Python-Markdown's ``toc.unique``: a taken or empty id gets the next free ``_n`` (``foo_1`` → ``foo_2``)."""
    if anchor in taken or not anchor:
        match = _IDCOUNT.match(anchor)
        base, count = (match[1], int(match[2])) if match else (anchor, 0)
        count += 1
        while f"{base}_{count}" in taken:
            count += 1
        anchor = f"{base}_{count}"
    taken.add(anchor)
    return anchor


def anchors(text: str) -> list[str]:
    """Every anchor of a page, in order: its headings' ids, as the engine gives them (DEC-139).

    A heading ending in an ``attr_list`` with ``#name`` (``{ #name }``) has the id ``name``; these are reserved
    first, then every other heading gets :func:`slugify` of its title, made unique by :func:`_unique`.
    """
    titles = _headings(text)
    explicit = [match[1] if (match := _EXPLICIT.search(title)) else None for title in titles]
    taken = {anchor for anchor in explicit if anchor}
    found: list[str] = []
    for title, anchor in zip(titles, explicit, strict=True):
        if anchor:
            found.append(anchor)
        else:
            found.append(_unique(slugify(_ATTR_LIST.sub("", title)), taken))
    return found


def page_name(title: str) -> str:
    """The page of a README section: its heading's id and ``.md`` (``Calling the API`` → ``calling-the-api.md``)."""
    return f"{slugify(title)}.md"


def _promoted(section: str) -> str:
    """A README section as a page: every heading outside code blocks one level up (``## Testing`` → ``# Testing``)."""
    lines = [line[1:] if outside and _ATX.match(line) else line for outside, line in _outside_fences(section)]
    return "\n".join(lines)


def map_links(text: str, change: Callable[[str], str]) -> str:
    """``text`` with ``change`` applied to every link target outside fenced code and code spans.

    The link forms: inline ``[x](url)`` / ``[x](url "title")`` / ``[x](<url>)`` (images too), a reference definition
    ``[r]: url``, and an angle-bracket link ``<url>`` (a URL with a scheme, or a path with an extension, ``<c.txt>``).
    The site step rewrites links with it and the link checker of ``tests/test_site.py`` reads them, so both see the
    same links.
    """

    def replace(match: re.Match[str]) -> str:
        start, end = match.span("url")
        return match[0][: start - match.start()] + change(match["url"]) + match[0][end - match.start() :]

    lines: list[str] = []
    for outside, line in _outside_fences(text):
        if outside:
            parts: list[str] = []
            position = 0
            for span in [*_CODE_SPAN.finditer(line), None]:
                piece = line[position : span.start() if span else len(line)]
                if position == 0:
                    piece = _REFERENCE.sub(replace, piece)
                parts.append(_AUTOLINK.sub(replace, _INLINE_LINK.sub(replace, piece)))
                if span:
                    parts.append(span[0])
                    position = span.end()
            line = "".join(parts)
        lines.append(line)
    return "\n".join(lines)


def _rewrite_links(page: str, text: str, owners: dict[str, tuple[str, bool]], files: set[str]) -> str:
    """``text`` of ``page`` with README anchor links pointing to their page and GitHub file links to site files."""

    def target(url: str) -> str:
        if url.startswith("#"):
            anchor = url[1:]
            if anchor not in owners:
                raise SiteError(f"{README}: a link to #{anchor}, which no heading has")
            owner, is_title = owners[anchor]
            if owner != page:
                url = owner if is_title else f"{owner}#{anchor}"
        elif FILE_PAGES.get(url) in files:
            url = FILE_PAGES[url]
        return url

    return map_links(text, target)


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
