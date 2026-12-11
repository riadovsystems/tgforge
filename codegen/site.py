"""The docs site's pages (DEC-139): ``python -m codegen.site``, the fourth step of ``python -m codegen``.

Every file under ``docs/site/`` (the ``docs_dir`` of the hand-written ``mkdocs.yml``) is written here, from the README,
the guide, the site's own pages, the docstrings and ``examples/``; a file there that this step did not write is removed,
so a renamed page leaves nothing behind. The pages are committed and covered by the CI freshness check (DEC-120); the
``docs`` job of ``ci.yml`` builds them with Zensical's strict build (DEC-137, DEC-139) and publishes nothing.

The README is split at its ``##`` headings: the index holds its title, tagline, the note under it, "Why" and
"License"; every other section is a page of its own named after its heading (``## Testing`` → ``testing.md``), the
section's heading its title (each heading one level up). The guide (``src/tgforge/AGENTS.md``) is ``guide.md`` as it
is. The ``<!-- generated -->`` marker lines are dropped, the blocks kept. A README link to one of its headings
(``#long-texts``) points to the page that now holds it (``conveniences.md#long-texts``, or ``testing.md`` for a page's
own title), and a GitHub link to a file that is a page of the site (the guide) points to that page.

The site's own pages are the hand-written Markdown files of ``docs/pages/`` (:data:`PAGES_DIR`, :func:`site_pages`),
each a page of the same name at the site root (``docs/pages/about.md`` → ``about.md``, DEC-155): pages only the site
has, not the README's or the guide's (the publisher and the privacy note). Their links are rewritten as the guide's
(their own headings only).

The reference is one page per section of the ``# Reference`` of ``llms-full.txt`` (``reference/types.md``), with the
same entries (:func:`codegen.llms.reference_sections`, the names of ``python -m tgforge doc``): each a ``###`` heading
with the name as its explicit anchor (``{ #send_message }``), `doc`'s kind line and signature, the whole docstring as
Markdown (:func:`codegen.rest.markdown`, the conversion ``llms-full.txt`` uses too) with links between entries, the
hint of an error and the Bot API docs link.

The examples are ``examples/index.md``, listing every example with the first line of its docstring (as ``llms.txt``
does), and a page each (``examples/echo.md``; a directory example one page with each of its files, ``main.py``
first): the docstring as prose (:func:`codegen.rest.prose`), a link to the file on GitHub and its source byte for
byte in a ``python`` block.

``llms.txt`` and ``llms-full.txt`` are copied to the site root byte for byte (DEC-118: the site publishes the same
files, served as text at ``https://tgforge.riadov.app/llms.txt``); the root files, written by the step before, stay
the sources. The README's and the guide's GitHub links to them point to the site's copies (:data:`FILE_PAGES`).

The site is also translated (DEC-142, DEC-153): each translated language :data:`LANGUAGES` has its pages under
``docs/site/<lang>/``, built by its own ``mkdocs.<lang>.yml`` into ``build/site/<lang>/``. Only the hand-written pages
(the README pages, the guide and the site's own pages) are translated: a translation is ``docs/i18n/<lang>/<page>``,
written by hand, starting with the fingerprint line of its English source (:func:`source_pages`,
:func:`fingerprint_line`) and keeping the English ``<!-- generated -->`` markers with an empty body, which
:func:`translated_pages` fills with the English block. Every hand-written page has a translation in every language: a
missing one is an error naming the file and the command that starts it. A translated page gets the same link rewriting
as English and links an English-only page by its path on the site (:func:`english_link`, ``/llms.txt`` or
``/reference/types/#Message``), the one form the strict build of a language accepts for a page outside its ``docs_dir``.
``python -m codegen.site --source PAGE -o PATH`` writes a page's English source with its fingerprint line (UTF-8, no
BOM; without ``-o`` it prints them): the start of a translation. A translation file must be UTF-8 without a BOM
(:func:`translations`).

Anchors follow the engine's rule (:func:`anchors`, DEC-139), so the offline link checker of ``tests/test_site.py``
sees the same ids as the build.

The bytes are deterministic (no dates) and LF-terminated.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import inspect
import posixpath
import re
import sys
import unicodedata
from pathlib import Path
from typing import TYPE_CHECKING

from codegen.llms import (
    BLOB,
    EXAMPLES,
    GUIDE,
    RAW,
    README,
    REPOSITORY,
    SITE_URL,
    Example,
    LlmsError,
    Section,
    examples,
    hint,
    reference_sections,
    without_markers,
)
from codegen.rest import markdown, prose
from tgforge.__main__ import _site_link

if TYPE_CHECKING:
    from collections.abc import Callable

    from tgforge.__main__ import _Entry

__all__ = [
    "I18N_DIR",
    "LANGUAGES",
    "LLMS_FILES",
    "PAGES_DIR",
    "SITE_DIR",
    "SiteError",
    "anchors",
    "english_link",
    "example_page",
    "example_pages",
    "fingerprint_line",
    "guide_headings",
    "llms_files",
    "main",
    "map_links",
    "page_name",
    "readme_headings",
    "reference_page",
    "reference_pages",
    "render",
    "render_pages",
    "site_pages",
    "slugify",
    "source_pages",
    "translated_pages",
    "translation_body",
    "translations",
    "write",
]

ROOT = Path(__file__).resolve().parents[1]

SITE_DIR = "docs/site"
"""The engine's ``docs_dir``, relative to the repository root: every file in it is written by this step."""

INDEX_SECTIONS = ("Why", "License")
"""The README sections that stay on the index, after its top (title, tagline, note)."""

GUIDE_PAGE = "guide.md"

PAGES_DIR = "docs/pages"
"""The site's own hand-written pages, relative to the repository root: ``docs/pages/<page>.md`` is the page
``<page>.md`` (DEC-155), English, translated like the README pages and the guide."""

REFERENCE_DIR = "reference"
"""The directory of the reference pages, one per section of the reference (DEC-139)."""

EXAMPLES_DIR = "examples"
"""The directory of the examples pages: its ``index.md`` and a page per example (DEC-139)."""

LLMS_FILES = ("llms.txt", "llms-full.txt")
"""The repository-root files copied to the site root as they are (DEC-118, DEC-139)."""

BOT_API = "https://core.telegram.org/bots/api"

LANGUAGES = ("uk", "ru", "pl")
"""The translated languages (DEC-142), in the switcher's order after English: pages under ``docs/site/<lang>/``,
configuration ``mkdocs.<lang>.yml``, served at ``/<lang>/``. ``scripts/build_site.py`` and ``scripts/deploy_site.py``
keep a copy (stdlib scripts that cannot import this), checked equal by tests."""

I18N_DIR = "docs/i18n"
"""The translations, relative to the repository root: ``docs/i18n/<lang>/<page>``, one file per hand-written page and
language, written by hand (DEC-142); :func:`translated_pages` places them under ``docs/site/<lang>/``."""

FILE_PAGES = {
    f"{BLOB}/{GUIDE}": GUIDE_PAGE,
    f"{BLOB}/llms.txt": "llms.txt",
    f"{RAW}/llms-full.txt": "llms-full.txt",
}
"""A GitHub link to a repository file → the site file that replaces it (only if the site has that file)."""

_FENCE = re.compile(r"^\s*(```|~~~)")
_BLOCK = re.compile(r"^( *<!-- generated: ([a-z0-9-]+) -->)\n(.*?)^( *<!-- /generated -->)$", re.M | re.S)
_SOURCE_LINE = re.compile(r"<!-- source: (\S+) sha256:([0-9a-f]{64}) -->")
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


def _headings(text: str) -> list[tuple[int, str]]:
    """The headings of a page, in order, as the engine finds them: (level, Markdown title).

    Outside fenced code, after any blockquote ``>`` prefix: a line starting with ``#`` to ``######`` (trailing ``#``
    dropped), or a non-blank line followed by a line of ``=`` (level 1) or ``-`` (level 2) (setext).
    """
    found: list[tuple[int, str]] = []
    previous = ""
    for outside, line in _outside_fences(text):
        line = _QUOTE.sub("", line) if outside else ""
        if match := _ATX.match(line):
            found.append((len(line) - len(line.lstrip("#")), match[1].strip()))
            line = ""
        elif _SETEXT.match(line) and previous.strip() and not _ATX.match(previous):
            found.append((1 if line.startswith("=") else 2, previous.strip()))
            line = ""
        previous = line
    return found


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
    titles = [title for _, title in _headings(text)]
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


def _relative(page: str, url: str, files: set[str]) -> str:
    """A ``SITE_URL`` link on ``page`` as the relative link to the site file it names (``…/testing/#x`` →
    ``testing.md#x``), so the strict build and the link checker check it; a link to no file of the site is an error."""
    path, _, anchor = url.removeprefix(SITE_URL).removeprefix("/").partition("#")
    if not path:
        candidates = ["index.md"]
    elif path.endswith("/"):
        candidates = [f"{path.removesuffix('/')}.md", f"{path}index.md"]
    else:
        candidates = [path]
    target = next((name for name in candidates if name in files), None)
    if target is None:
        raise SiteError(f"{README}: a link to {url}, which is no page of the site")
    if target == page:
        return f"#{anchor}" if anchor else posixpath.basename(page)
    relative = posixpath.relpath(target, posixpath.dirname(page) or ".")
    return relative + (f"#{anchor}" if anchor else "")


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
        elif url == SITE_URL or url.startswith(f"{SITE_URL}/"):
            url = _relative(page, url, files)
        return url

    return map_links(text, target)


def _readme_page(title: str | None) -> str:
    """The page that shows the README section ``title`` (``None``: the top)."""
    return "index.md" if title is None or title in INDEX_SECTIONS else page_name(title)


def _readme_pages(readme: str, markers: bool = False) -> dict[str, str]:
    """Page path → text for the pages from the README, before their links are rewritten (``markers``: with the
    ``<!-- generated -->`` marker lines kept)."""
    sections = _sections(readme if markers else without_markers(readme))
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
    return pages


def readme_headings(readme: str) -> list[tuple[int, str, str]]:
    """Every heading of the README, in order: its level in the README, its title and its URL on the site (DEC-139).

    A section's heading is its page (``https://tgforge.riadov.app/testing/``); any other heading is its page and
    anchor (``…/conveniences/#long-texts``, ``…/#why`` for a section the index keeps). ``llms.txt`` links these.
    """
    pages = _readme_pages(readme)
    shown = {name: iter(zip(_headings(text), anchors(text), strict=True)) for name, text in pages.items()}
    found: list[tuple[int, str, str]] = []
    for title, section in _sections(without_markers(readme)):
        page = _readme_page(title)
        promoted = page != "index.md"
        for position in range(len(_headings(section))):
            (level, heading), anchor = next(shown[page])
            url = _site_link(page) if promoted and position == 0 else _site_link(page, anchor)
            found.append((level + promoted, heading, url))
    return found


def guide_headings(guide: str) -> list[tuple[int, str, str]]:
    """Every heading of the guide, in order: its level, its title and its URL on the site (``…/guide/#anchor``)."""
    text = without_markers(guide)
    return [
        (level, title, _site_link(GUIDE_PAGE, anchor))
        for (level, title), anchor in zip(_headings(text), anchors(text), strict=True)
    ]


def _hand_written(readme: str, guide: str, pages: dict[str, str] | None = None) -> dict[str, str]:
    """Page path → text for the hand-written pages (the README pages, the guide, then the site's own ``pages``,
    :func:`site_pages`) with their ``<!-- generated -->`` marker lines and blocks, before their links are rewritten."""
    found = {**_readme_pages(readme, markers=True), GUIDE_PAGE: guide.rstrip("\n") + "\n"}
    for name, text in (pages or {}).items():
        if name in found:
            raise SiteError(f"{PAGES_DIR}/{name}: the page {name} is taken")
        found[name] = text.rstrip("\n") + "\n"
    return found


def site_pages(root: Path) -> dict[str, str]:
    """``about.md`` → text, for every ``*.md`` file of :data:`PAGES_DIR` of ``root``, by name (none when it is
    missing); a file must be UTF-8 without a BOM."""
    directory = root / PAGES_DIR
    found: dict[str, str] = {}
    for path in sorted(directory.glob("*.md")):
        data = path.read_bytes()
        try:
            if data.startswith(b"\xef\xbb\xbf"):
                raise UnicodeError
            found[path.name] = data.decode("utf-8")
        except UnicodeError:
            raise SiteError(f"{PAGES_DIR}/{path.name}: not UTF-8 without a BOM") from None
    return found


def _link_rewriter(
    english: dict[str, str], extra: frozenset[str], own: frozenset[str] = frozenset()
) -> Callable[[str, str], str]:
    """The link rewriting of the hand-written pages (``english``: their texts without markers), for a page name and
    a text of that page in any language: a README anchor link to the page that holds the heading, a GitHub file link
    to its site file, a ``SITE_URL`` link to the relative link (``extra``: the site's other files). The guide and the
    site's own pages (``own``) have their own anchors only."""
    alone = {GUIDE_PAGE: GUIDE, **{name: f"{PAGES_DIR}/{name}" for name in own}}
    owners: dict[str, tuple[str, bool]] = {}
    for name, text in english.items():
        if name not in alone:
            for position, anchor in enumerate(anchors(text)):
                owners.setdefault(anchor, (name, position == 0 and name != "index.md"))
    files = {*english, *extra}

    def rewrite(page: str, text: str) -> str:
        if page not in alone:
            return _rewrite_links(page, text, owners, files)
        page_owners = {anchor: (page, False) for anchor in anchors(english[page])}
        try:
            return _rewrite_links(page, text, page_owners, files)
        except SiteError as error:
            raise SiteError(str(error).replace(README, alone[page])) from None

    return rewrite


def render_pages(
    readme: str, guide: str, extra: frozenset[str] = frozenset(), pages: dict[str, str] | None = None
) -> dict[str, str]:
    """Page path → text for the pages from the README, the guide and the site's own ``pages`` (:func:`site_pages`;
    ``extra``: the site's other files)."""
    english = {name: without_markers(text) for name, text in _hand_written(readme, guide, pages).items()}
    rewrite = _link_rewriter(english, extra, frozenset(pages or {}))
    return {name: rewrite(name, text) for name, text in english.items()}


def _without_blocks(text: str) -> str:
    """``text`` with the body of every ``<!-- generated -->`` block removed: each marker pair two adjacent lines."""
    return _BLOCK.sub(lambda match: f"{match[1]}\n{match[4]}", text)


def source_pages(readme: str, guide: str, pages: dict[str, str] | None = None) -> dict[str, str]:
    """Page path → the English source of each hand-written page, the text a translation follows and fingerprints
    (DEC-142): the page as cut from the README (or the whole guide, or a site's own page of ``pages``) before link
    rewriting, its ``<!-- generated -->`` marker lines kept and their bodies left out, so a regenerated block never
    makes a translation stale."""
    return {name: _without_blocks(text) for name, text in _hand_written(readme, guide, pages).items()}


def fingerprint_line(page: str, source: str) -> str:
    """The first line of a translation of ``page``: the sha256 of its English ``source`` (:func:`source_pages`)
    as UTF-8 (``<!-- source: guide.md sha256:… -->``)."""
    return f"<!-- source: {page} sha256:{hashlib.sha256(source.encode('utf-8')).hexdigest()} -->"


def translation_body(path: str, text: str) -> tuple[str, str]:
    """A translation file (``path``: ``uk/guide.md``) split into its fingerprint line and the page after it (blank
    lines after the fingerprint dropped); a first line that is no fingerprint of that page is an error."""
    first, _, body = text.partition("\n")
    match = _SOURCE_LINE.fullmatch(first)
    page = path.partition("/")[2]
    if match is None or match[1] != page:
        raise SiteError(f"{I18N_DIR}/{path}: the first line must be the fingerprint of {page}: <!-- source: {page} …")
    return first, body.lstrip("\n")


def _filled(path: str, translation: str, english: str) -> str:
    """``translation`` with each ``<!-- generated -->`` block, kept with an empty body, filled with the English one
    (``english``: the page with its blocks), in order; other names or bodies are an error."""
    blocks = list(_BLOCK.finditer(english))
    found = list(_BLOCK.finditer(translation))
    if [block[2] for block in found] != [block[2] for block in blocks] or any(block[3] for block in found):
        names = ", ".join(block[2] for block in blocks) or "none"
        raise SiteError(f"{I18N_DIR}/{path}: the generated blocks must be the English ones with an empty body: {names}")
    filled = iter(blocks)
    return _BLOCK.sub(lambda _: next(filled)[0], translation)


def _localised(page: str, text: str, translated: set[str]) -> str:
    """``text`` of a translated ``page`` with each relative link to a page the language does not have (the
    reference, the examples, ``llms.txt``) pointing to the English one by its site path (:func:`english_link`)."""

    def target(url: str) -> str:
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|/|#", url):
            return url
        path, _, anchor = url.partition("#")
        name = posixpath.normpath(posixpath.join(posixpath.dirname(page), path))
        return url if name in translated else english_link(name, anchor)

    return map_links(text, target)


def translated_pages(
    readme: str,
    guide: str,
    sources: dict[str, str],
    extra: frozenset[str] = frozenset(),
    pages: dict[str, str] | None = None,
) -> dict[str, str]:
    """Page path → text of every hand-written page in every language of :data:`LANGUAGES` (``uk/testing.md``).

    ``sources``: the translations (:func:`translations`, ``uk/testing.md`` → the file); ``pages``: the site's own
    pages (:func:`site_pages`). A translation is placed
    without its fingerprint line, its generated blocks filled with the English ones and the marker lines dropped,
    with the links of the English page (:func:`render_pages`), English-only pages by their site path
    (:func:`_localised`). Every hand-written page must have a translation in every language (DEC-142): a missing one
    is an error naming the files and ``--source PAGE -o PATH``, the way to start one.
    """
    hand_written = _hand_written(readme, guide, pages)
    english = {name: without_markers(text) for name, text in hand_written.items()}
    rewrite = _link_rewriter(english, extra, frozenset(pages or {}))
    stray = [
        path for path in sources if path.partition("/")[0] not in LANGUAGES or path.partition("/")[2] not in english
    ]
    if stray:
        languages, names = ", ".join(LANGUAGES), ", ".join(english)
        raise SiteError(f"{I18N_DIR}/{stray[0]}: a translation is <language>/<page>, of {languages} and {names}")
    missing = [path for language in LANGUAGES for name in english if (path := f"{language}/{name}") not in sources]
    if missing:
        files = ", ".join(f"{I18N_DIR}/{path}" for path in missing)
        page = missing[0].partition("/")[2]
        raise SiteError(
            f"{files}: missing; every hand-written page is translated into every language, by hand (DEC-142): start "
            f"one with python -m codegen.site --source {page} -o {I18N_DIR}/{missing[0]}"
        )
    pages: dict[str, str] = {}
    for language in LANGUAGES:
        for name, text in hand_written.items():
            path = f"{language}/{name}"
            body = without_markers(_filled(path, translation_body(path, sources[path])[1], text))
            try:
                pages[path] = _localised(name, rewrite(name, body), set(english))
            except SiteError as error:
                raise SiteError(f"{I18N_DIR}/{path}: {error}") from None
    return pages


def translations(root: Path) -> dict[str, str]:
    """``uk/testing.md`` → text, for every file under :data:`I18N_DIR` of ``root`` (none when it is missing).

    A file must be UTF-8 without a BOM: one saved by a shell redirect in PowerShell (a BOM, or UTF-16) is an error
    naming the file and ``--source PAGE -o PATH``, the way to write one."""
    directory = root / I18N_DIR
    found: dict[str, str] = {}
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        name = path.relative_to(directory).as_posix()
        data = path.read_bytes()
        try:
            if data.startswith(b"\xef\xbb\xbf"):
                raise UnicodeError
            found[name] = data.decode("utf-8")
        except UnicodeError:
            raise SiteError(
                f"{I18N_DIR}/{name}: not UTF-8 without a BOM (a PowerShell redirect?); write the start of a "
                f"translation with python -m codegen.site --source <page> -o <path>"
            ) from None
    return found


def reference_page(title: str) -> str:
    """The page of a reference section (``Bot API methods`` → ``reference/bot-api-methods.md``)."""
    return f"{REFERENCE_DIR}/{page_name(title)}"


def _linker(
    entry: _Entry, page: str, keys: dict[str, _Entry], pages: dict[str, str]
) -> Callable[[str, bool], str | None]:
    """The links of ``entry``'s docstring on ``page``: a name → the URL of its entry, or ``None`` (DEC-139).

    A role (``:meth:`` and the like) names an entry by any name `doc` knows (``Bot.run_polling``,
    ``tgforge.types.Message``), a dotted ``tgforge.`` path also by its last part (``tgforge.bot.Bot``), and in a
    ``tgforge.utils`` helper by its module's short name too (``join`` in ``html.Html`` → ``html.join``). A reST
    literal links only when it is exactly such a name and reads as one: capitalised, dotted or with an underscore
    (``Message``, ``bot.send_message``; not ``data`` or ``close``, as often plain words). In the docstring of a class
    other than ``Bot`` / ``AsyncBot``, an undotted lower-case name is that class's own member (``close`` of
    ``SqliteStorage``, ``state`` of ``Context``), never a bot member. An entry never links to itself.
    """
    prefix = entry.name.rpartition(".")[0]
    own_members = inspect.isclass(entry.obj) and entry.name not in ("Bot", "AsyncBot")

    def link(name: str, role: bool) -> str | None:
        member = "." not in name and name[:1].islower()
        candidates = [] if member and own_members else [name]
        if role:
            if name.startswith("tgforge."):
                candidates.append(name.rpartition(".")[2])
            if prefix:
                candidates.append(f"{prefix}.{name}")
        elif not (name[:1].isupper() or "." in name or "_" in name):
            return None
        for candidate in candidates:
            target = keys.get(candidate)
            if target is not None and target.name in pages:
                if target.name == entry.name:
                    return None
                where = pages[target.name]
                return f"#{target.name}" if where == page else f"{posixpath.basename(where)}#{target.name}"
        return None

    return link


def _reference_entry(entry: _Entry, page: str, keys: dict[str, _Entry], pages: dict[str, str]) -> str:
    """One entry of a reference page: the heading with its explicit anchor, `doc`'s kind line and signature, the
    docstring as Markdown, the hint of an error and the Bot API docs link."""
    from tgforge.__main__ import _docstring, _signature_text

    link = _linker(entry, page, keys, pages)
    parts = [
        f"### `{entry.name}` {{ #{entry.name} }}",
        f"{entry.kind[:1].upper()}{entry.kind[1:]}.",
        f"```python\n{_signature_text(entry)}\n```",
    ]
    if doc := markdown(_docstring(entry), link=link):
        parts.append(doc)
    if what := hint(entry):
        parts.append(f"What to do: {markdown(what, link=link)}")
    if entry.link.startswith(BOT_API):
        parts.append(f"[Bot API docs]({entry.link})")
    return "\n\n".join(parts)


def reference_pages(sections: list[Section]) -> dict[str, str]:
    """Page path → text for the reference: one page per section of the ``# Reference`` of ``llms-full.txt``."""
    from tgforge.__main__ import _entries

    pages = {entry.name: reference_page(section.title) for section in sections for entry in section.entries}
    for section in sections:
        for entry in section.entries:
            if not entry.link.startswith(BOT_API) and entry.link != _site_link(pages[entry.name], entry.name):
                raise SiteError(f"{entry.name}: python -m tgforge doc links {entry.link}, not its reference entry")
    keys = {key: entry for key, entry in _entries().items() if entry.name in pages}
    texts: dict[str, str] = {}
    for section in sections:
        page = reference_page(section.title)
        entries = [_reference_entry(entry, page, keys, pages) for entry in section.entries]
        texts[page] = "\n\n".join([f"# {section.title}", section.intro, *entries]) + "\n"
    return texts


def example_page(example: Example) -> str:
    """The page of an example: ``examples/echo.md`` for ``echo.py``, ``examples/routers.md`` for ``routers/``."""
    return f"{EXAMPLES_DIR}/{example.name.removesuffix('.py')}.md"


def _source_block(path: str, source: str) -> str:
    """``source`` byte for byte in a ``python`` block; one that would end the block early, holds a tab (the engine
    expands tabs to spaces) or does not end in a newline is an error (the page could not show it as it is)."""
    if "\t" in source:
        raise SiteError(f"{path}: a tab in the source, which the engine turns into spaces; its page cannot show it")
    if not source.endswith("\n") or any(_FENCE.match(line) for line in source.split("\n")):
        raise SiteError(f"{path}: a fence line in the source, or no final newline; its page cannot show it as it is")
    return f"```python\n{source}```"


def _example_text(root: Path, example: Example) -> str:
    """The page of one example: its title, its docstring as prose, then each file's GitHub link and source."""
    parts = [f"# `{example.shown}`", prose(example.docstring)]
    sources = {path: (root / path).read_bytes().decode("utf-8") for path in example.files}
    if len(example.files) == 1:
        [(path, source)] = sources.items()
        parts += [f"[`{path}`]({example.link}) on GitHub:", _source_block(path, source)]
    else:
        parts.append(f"The files of [`{EXAMPLES}/{example.shown}`]({example.link}) on GitHub, `main.py` first.")
        for path, source in sources.items():
            name = posixpath.basename(path)
            parts += [f"## `{name}`", f"[`{path}`]({BLOB}/{path}) on GitHub:", _source_block(path, source)]
    return "\n\n".join(parts) + "\n"


def example_pages(root: Path) -> dict[str, str]:
    """Page path → text for the examples: ``examples/index.md`` and one page per example (:func:`example_page`)."""
    found = examples(root)
    index = [
        "# Examples",
        "Complete bots, each a script you run with your bot's token and each tested in CI with `MockBot`. Their "
        f"sources are in [`{EXAMPLES}/`]({REPOSITORY}/tree/main/{EXAMPLES}) on GitHub.",
        "\n".join(
            f"- [`{example.shown}`]({posixpath.basename(example_page(example))}): {prose(example.summary)}"
            for example in found
        ),
    ]
    pages = {f"{EXAMPLES_DIR}/index.md": "\n\n".join(index) + "\n"}
    for example in found:
        page = example_page(example)
        if page in pages:
            raise SiteError(f"{EXAMPLES}/{example.shown}: its page {page} is taken")
        pages[page] = _example_text(root, example)
    return pages


def english_link(page: str, anchor: str = "") -> str:
    """The link from a translated page to the English ``page`` (a file of :data:`SITE_DIR`): its path on the site,
    ``/`` for ``index.md``, ``/reference/types/#Message`` (DEC-142).

    A relative link out of a language's ``docs_dir`` (``../reference/types.md``) fails that language's strict build,
    and ``../index.md`` is even taken as the language's own home; a path from the site root is left alone by the
    build, works on any host serving ``build/site/``, and is checked by the offline link checker instead.
    """
    return _site_link(page, anchor).removeprefix(SITE_URL)


def llms_files(root: Path) -> dict[str, str]:
    """File name → text for :data:`LLMS_FILES`, read from the repository root as they are (DEC-118)."""
    files: dict[str, str] = {}
    for name in LLMS_FILES:
        if not (root / name).is_file():
            raise SiteError(f"{name}: missing at the repository root; run python -m codegen.llms first")
        files[name] = (root / name).read_bytes().decode("utf-8")
    return files


def render(root: Path = ROOT) -> dict[str, str]:
    """Path relative to :data:`SITE_DIR` → its text, for every file of the site."""
    readme = (root / README).read_bytes().decode("utf-8")
    guide = (root / GUIDE).read_bytes().decode("utf-8")
    own = site_pages(root)
    others = {**reference_pages(reference_sections(root)), **example_pages(root), **llms_files(root)}
    extra = frozenset(others)
    translated = translated_pages(readme, guide, translations(root), extra=extra, pages=own)
    return {**render_pages(readme, guide, extra=extra, pages=own), **others, **translated}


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
    cli.add_argument(
        "--source",
        metavar="PAGE",
        help="print the English source of a hand-written page (guide.md) with its fingerprint line, the start of a "
        "translation (DEC-142), and write nothing else",
    )
    cli.add_argument(
        "-o",
        "--output",
        metavar="PATH",
        help="with --source: write it to PATH (UTF-8, no BOM, LF) instead of printing it; use this rather than a shell "
        "redirect, which in PowerShell adds a BOM or writes UTF-16",
    )
    args = cli.parse_args(argv)
    if args.output is not None and args.source is None:
        cli.error("-o/--output needs --source")
    try:
        if args.source is not None:
            readme = (ROOT / README).read_bytes().decode("utf-8")
            sources = source_pages(readme, (ROOT / GUIDE).read_bytes().decode("utf-8"), site_pages(ROOT))
            if args.source not in sources:
                raise SiteError(f"{args.source}: no hand-written page; one of {', '.join(sources)}")
            data = f"{fingerprint_line(args.source, sources[args.source])}\n\n{sources[args.source]}".encode()
            if args.output is not None:
                Path(args.output).write_bytes(data)
            else:
                sys.stdout.flush()
                sys.stdout.buffer.write(data)
                sys.stdout.flush()
            return 0
        write(ROOT, render(ROOT))
    except (OSError, SiteError, LlmsError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
