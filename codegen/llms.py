"""``llms.txt`` and ``llms-full.txt`` (DEC-118): ``python -m codegen.llms``, a step of ``python -m codegen``.

``llms.txt`` is the llmstxt.org index: the title, a header line, a one-paragraph summary and lists of links (the guide
and its sections, the README and the topic pages with their sections, ``llms-full.txt``, ``examples/``).
``llms-full.txt`` is all the documentation in one file: the guide (DEC-117), the README, the topic pages of the site
(:data:`codegen.docs.TOPIC_PAGES`, DEC-163), then the reference: every Bot API method in spec order and every shortcut
in ``overrides.yaml`` order with its signature and one-line description, the other bot members, every type with its
fields (its constructor), the enums and other type aliases, every error with its hint, the conveniences with their
options, and the other public classes and functions. "Full" means all docs, not the raw spec: the full per-parameter
descriptions are ``python -m tgforge doc <name>`` (DEC-130), and the reference shows the same signature lines.

The step runs in a fresh process after the generator and the docs blocks (``python -m codegen`` does that), so it reads
the regenerated package and the filled documents; the names and signatures are those of ``tgforge.__main__``, so the
reference and ``doc`` never disagree. The bytes are deterministic (sorted file lists, no dates) and LF-terminated.
"""

from __future__ import annotations

import argparse
import ast
import inspect
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from codegen.docs import BLOCKS
from codegen.generator import python_name
from codegen.overrides import OverridesError
from codegen.overrides import load as load_overrides
from codegen.rest import markdown
from codegen.spec import Spec, decode
from tgforge.__main__ import SITE_URL, _site_link

if TYPE_CHECKING:
    from tgforge.__main__ import _Entry

__all__ = [
    "FULL_HEADER",
    "FULL_URL",
    "GUIDE",
    "INDEX_HEADER",
    "Example",
    "LlmsError",
    "README",
    "Section",
    "REPOSITORY",
    "SITE_URL",
    "examples",
    "headings",
    "hint",
    "main",
    "reference_sections",
    "render",
]

ROOT = Path(__file__).resolve().parents[1]

REPOSITORY = "https://github.com/riadovsystems/tgforge"
"""The repository: the links to source files (``examples/``) point to it; the docs links to the site (DEC-137)."""
BLOB = f"{REPOSITORY}/blob/main"
RAW = "https://raw.githubusercontent.com/riadovsystems/tgforge/main"
FULL_URL = _site_link("llms-full.txt")
"""The link to ``llms-full.txt``: the site serves it as text at its root (the guide and the README link it too)."""

README = "README.md"
GUIDE = "src/tgforge/AGENTS.md"
EXAMPLES = "examples"
OUTPUTS = ("llms.txt", "llms-full.txt")
"""The files this step writes, relative to the repository root."""

_NOT_THE_SPEC = (
    '"Full" means all docs, not the raw Bot API spec: the full description of every parameter is '
    "`python -m tgforge doc <name>`, offline, for the installed version."
)
INDEX_HEADER = (
    "> This is llms.txt of tgforge (llmstxt.org), an index of links. All the documentation in one file is "
    f"[llms-full.txt]({FULL_URL}): the guide for agents writing bots, the README, the topic pages and the "
    "reference. " + _NOT_THE_SPEC
)
"""The header line of ``llms.txt`` (DEC-118), right under the title."""
FULL_HEADER = (
    "> This is llms-full.txt of tgforge: all the documentation in one file, the guide for agents writing bots, the "
    "README, the topic pages, then the reference (every method and shortcut with its signature and one-line "
    "description, every type with its fields, every error with its hint, the conveniences with their options). "
    + _NOT_THE_SPEC
)
"""The header line of ``llms-full.txt`` (DEC-118), right under the title."""

_MARKER_OPEN = re.compile(r"<!-- generated: [a-z0-9-]+ -->\n\n")
_MARKER_CLOSE = "\n\n<!-- /generated -->"
_HEADING = re.compile(r"^(#{1,6}) (.+)$")
_FENCE = re.compile(r"^\s*(```|~~~)")


class LlmsError(ValueError):
    """A source of the files is missing or does not match the code."""


# --- Sources ----------------------------------------------------------------------------------------------------------


def _read(root: Path, name: str) -> str:
    return (root / name).read_bytes().decode("utf-8")


def _load_spec(root: Path) -> Spec:
    try:
        return decode((root / "spec" / "bot_api.json").read_bytes())
    except (OSError, msgspec.DecodeError) as error:
        raise LlmsError(f"spec/bot_api.json: {error}") from error


def _shortcut_names(root: Path) -> list[str]:
    try:
        return [shortcut.name for shortcut in load_overrides(root / "spec" / "overrides.yaml").shortcuts]
    except (OSError, OverridesError) as error:
        raise LlmsError(str(error)) from error


def without_markers(text: str) -> str:
    """A filled document without its ``<!-- generated -->`` marker lines (the blocks stay)."""
    return _MARKER_OPEN.sub("", text).replace(_MARKER_CLOSE, "")


def headings(text: str) -> list[tuple[int, str]]:
    """The Markdown headings of ``text`` outside code blocks: (level, title)."""
    found: list[tuple[int, str]] = []
    fenced = False
    for line in text.splitlines():
        if _FENCE.match(line):
            fenced = not fenced
        elif not fenced and (match := _HEADING.match(line)):
            found.append((len(match[1]), match[2].strip()))
    return found


def _section_links(found: list[tuple[int, str, str]]) -> list[str]:
    """A link per ``##`` / ``###`` heading (level, title, URL) of a document, ``###`` indented under its ``##``."""
    return [f"{'  ' * (level - 2)}- [{title}]({url})" for level, title, url in found if level in (2, 3)]


def _page_links(page: str, text: str) -> list[str]:
    """A link per heading of the README or a topic page down to ``###`` (``##`` for the README), each level under its
    parent (DEC-163): a topic page's title first, its ``##`` sections indented under it."""
    from codegen.site import INDEX_PAGE, page_headings

    shift = 1 if page == INDEX_PAGE else 0
    found = [(level + 1 - shift, title, url) for level, title, url in page_headings(page, text) if level > shift]
    return _section_links(found)


@dataclass(frozen=True)
class Example:
    """An entry of ``examples/``: a script, or a directory run by its ``main.py`` (DEC-131, DEC-132)."""

    name: str
    """The file or directory name: ``echo.py``, ``routers``."""
    link: str
    """Its page on GitHub (a directory's tree)."""
    files: list[str]
    """Its Python files relative to the repository root, the entry point first (a directory's others by name)."""
    docstring: str
    """The entry point's module docstring."""

    @property
    def shown(self) -> str:
        """The name as listed: ``echo.py``, a directory with a slash (``routers/``)."""
        return self.name if self.name.endswith(".py") else f"{self.name}/"

    @property
    def summary(self) -> str:
        """The first line of the docstring."""
        return self.docstring.splitlines()[0]


def examples(root: Path) -> list[Example]:
    """Every example, in file name order: each ``*.py`` file of ``examples/``, and each directory with a ``main.py``
    as one example of its ``*.py`` files, ``main.py`` first (DEC-132). An entry point without a docstring is an
    error."""
    found: list[Example] = []
    directory = root / EXAMPLES
    for path in sorted(directory.iterdir(), key=lambda path: path.name):
        if path.is_dir() and (path / "main.py").is_file():
            others = sorted(file.name for file in path.glob("*.py") if file.name != "main.py")
            files = [f"{EXAMPLES}/{path.name}/{name}" for name in ["main.py", *others]]
            link = f"{REPOSITORY}/tree/main/{EXAMPLES}/{path.name}"
        elif path.suffix == ".py":
            files, link = [f"{EXAMPLES}/{path.name}"], f"{BLOB}/{EXAMPLES}/{path.name}"
        else:
            continue
        docstring = ast.get_docstring(ast.parse((root / files[0]).read_bytes().decode("utf-8"))) or ""
        if not docstring:
            raise LlmsError(f"{files[0]} has no docstring")
        found.append(Example(path.name, link, files, docstring))
    return found


# --- llms.txt ---------------------------------------------------------------------------------------------------------


def _summary(spec: Spec) -> str:
    return (
        f"tgforge is a Python library for the Telegram Bot API: all {len(spec.methods)} methods and "
        f"{len(spec.types)} types of Bot API {spec.version}, generated from the official docs and fully typed, on a "
        "sync `Bot` and an async `AsyncBot` with the same names as the docs in snake_case (`sendMessage` → "
        "`bot.send_message`). Handlers take their filters as decorator arguments (`@bot.on_message(commands=...)`); "
        "routers, middleware, per-user state in memory, SQLite or Redis, long polling and webhooks are built in, and "
        "so are conveniences that are on by default (flood retry, safe edits, auto-answered callbacks, long texts "
        "split, HTML and keyboard helpers, albums, deep links, downloads, broadcasts, throttling). `MockBot` tests a "
        "bot without the network. `python -m tgforge agents` prints the guide for agents writing bots and "
        "`python -m tgforge doc <name>` the reference of a name, both for the installed version."
    )


def render_index(root: Path = ROOT) -> str:
    """The text of ``llms.txt``."""
    from codegen.site import (
        GUIDE_PAGE,
        INDEX_PAGE,
        example_page,
        guide_headings,
        site_pages,
        topic_pages,
    )

    spec = _load_spec(root)
    guide, readme = _read(root, GUIDE), _read(root, README)
    pages = [(INDEX_PAGE, readme), *topic_pages(site_pages(root))]
    lines = [
        "# tgforge",
        "",
        INDEX_HEADER,
        "",
        _summary(spec),
        "",
        "## Docs",
        "",
        f"- [Guide for agents writing bots]({_site_link(GUIDE_PAGE)}): how to write a bot with tgforge, the "
        "conventions and what not to do; shipped in the package, `python -m tgforge agents -o AGENTS.md` writes it "
        "into a project.",
        f"- [llms-full.txt]({FULL_URL}): all the documentation in one file: the guide, the README, the topic pages "
        "and the reference of every method, shortcut, type, error and convenience.",
        f"- [README]({_site_link(INDEX_PAGE)}): the front page: install, a complete bot and the links.",
        f"- [Examples]({_site_link(f'{EXAMPLES}/index.md')}): complete bots, each tested with `MockBot`.",
        "",
        "## Guide",
        "",
        *_section_links(guide_headings(guide)),
        "",
        "## Pages",
        "",
        *(link for page, text in pages for link in _page_links(page, text)),
        "",
        "## Examples",
        "",
        *(f"- [{example.shown}]({_site_link(example_page(example))}): {example.summary}" for example in examples(root)),
        "",
    ]
    return "\n".join(lines)


# --- llms-full.txt ----------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Section:
    """A section of the reference: ``## title`` in ``llms-full.txt``, a page of the site (DEC-139)."""

    title: str
    intro: str
    """The Markdown before the entries."""
    entries: list[_Entry]


def hint(entry: _Entry) -> str:
    """The ``What to do`` hint of an error entry, else ``""``."""
    value = getattr(entry.obj, "hint", "") if inspect.isclass(entry.obj) else ""
    return value if isinstance(value, str) else ""


def _entry_text(entry: _Entry) -> str:
    from tgforge.__main__ import _docstring, _signature_text

    lines = [f"### `{entry.name}`", ""]
    description = markdown(_docstring(entry), first_sentence=True, escape=False)
    lines.append(f"{entry.kind[:1].upper()}{entry.kind[1:]}." + (f" {description}" if description else ""))
    if what := hint(entry):
        lines += ["", f"What to do: {what}"]
    lines += ["", "```python", _signature_text(entry), "```", ""]
    return "\n".join(lines)


def reference_sections(root: Path = ROOT) -> list[Section]:
    """The sections of the reference, each with its entries in order: the names of ``python -m tgforge doc`` (the
    order from the spec and ``overrides.yaml`` of ``root``)."""
    from tgforge.__main__ import _entries

    spec, shortcuts = _load_spec(root), _shortcut_names(root)
    entries = {entry.name: entry for entry in _entries().values()}  # first key of each entry: its own name
    done: set[str] = set()

    def take(names: Iterable[str], what: str) -> list[_Entry]:
        taken = []
        for name in names:
            if name not in entries:
                raise LlmsError(f"{what} {name!r} is not a public name of tgforge (python -m tgforge doc {name})")
            if name not in done:
                done.add(name)
                taken.append(entries[name])
        return taken

    def rest(accept: Iterable[str] | None = None, *, kinds: tuple[str, ...] = ()) -> list[_Entry]:
        names = [
            name
            for name, entry in entries.items()
            if name not in done and (entry.kind.startswith(kinds) if kinds else name in (accept or ()))
        ]
        return take(names, "name")

    bot_members = [name for name, entry in entries.items() if entry.shown_as.startswith("bot.")]
    sections = [
        Section(
            "Bot API methods",
            "Every method of the Bot API in the order of the official docs, on `Bot`; on `AsyncBot` the same methods "
            "take the same parameters and are awaited. Each is the Bot API name in snake_case.",
            take((python_name(method.name) for method in spec.methods), "Bot API method"),
        ),
        Section(
            "Shortcuts",
            "Methods that take a received object (a `Message`, a `CallbackQuery`, …) and call one Bot API method with "
            "the chat, message or query read from it.",
            take(shortcuts, "shortcut"),
        ),
        Section(
            "Other bot members and decorators",
            "The handler decorators, running the bot, routers, state and the conveniences on `Bot` / `AsyncBot`.",
            rest(bot_members),
        ),
        Section(
            "Types",
            "Every type of the Bot API in the order of the official docs, as its constructor: the fields with their "
            "types (`from` is `from_user`). Import them from `tgforge.types`.",
            take((typedef.name for typedef in spec.types), "type") + rest(kinds=("type (",)),
        ),
        Section(
            "Enums and other type aliases",
            "The `Literal` values of enum fields (`tgforge.enums`) and the update aliases (`tgforge.updates`).",
            rest(kinds=("type alias (",)),
        ),
        Section(
            "Errors",
            "Every exception of `tgforge.errors`; a Bot API error answer is raised as the most specific one.",
            rest(kinds=("error (", "function (tgforge.errors)")),
        ),
    ]
    utils = rest(kinds=("function (tgforge.utils.", "class (tgforge.utils."))
    conveniences = "\n".join(
        [
            "The options of `Bot(...)` / `AsyncBot(...)`:",
            "",
            BLOCKS["bot-options"](),
            "",
            "The conveniences that are on by default and the value of the option that switches each off:",
            "",
            BLOCKS["switches"](),
            "",
            "The helpers of `tgforge.utils` (`from tgforge.utils import html, keyboards`):",
        ]
    )
    other = "The context of a handler, routers, storages, the webhook, the testing bots and the other public names."
    sections.append(Section("Conveniences", conveniences, utils))
    sections.append(Section("Other classes and functions", other, rest(kinds=("",))))
    return sections


def _reference(root: Path) -> str:
    lines = ["# Reference", ""]
    for section in reference_sections(root):
        lines += [f"## {section.title}", "", section.intro, "", *(_entry_text(entry) for entry in section.entries)]
    return "\n".join(lines)


def render_full(root: Path = ROOT) -> str:
    """The text of ``llms-full.txt``."""
    from codegen.site import site_pages, topic_pages

    reference = _reference(root)
    pages = [without_markers(text).rstrip("\n") for _, text in topic_pages(site_pages(root))]
    parts = [
        "# tgforge: all the documentation in one file",
        "",
        FULL_HEADER,
        "",
        without_markers(_read(root, GUIDE)).rstrip("\n"),
        "",
        without_markers(_read(root, README)).rstrip("\n"),
        "",
        *(line for text in pages for line in (text, "")),
        reference.rstrip("\n"),
        "",
    ]
    return "\n".join(parts)


def render(root: Path = ROOT) -> dict[str, str]:
    """File name → its text, for every file of :data:`OUTPUTS`."""
    return {"llms.txt": render_index(root), "llms-full.txt": render_full(root)}


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.llms`` writes :data:`OUTPUTS` into the repository root (:data:`ROOT`)."""
    cli = argparse.ArgumentParser(prog="codegen.llms", description="Write llms.txt and llms-full.txt (DEC-118).")
    cli.parse_args(argv)
    from codegen.site import SiteError

    try:
        files = render(ROOT)
        for name, text in files.items():
            path = ROOT / name
            data = text.encode("utf-8")
            if not path.is_file() or path.read_bytes() != data:
                path.write_bytes(data)
    except (OSError, LlmsError, SiteError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
