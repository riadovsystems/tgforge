"""``llms.txt``, ``llms/`` and ``llms-full.txt`` (DEC-118, DEC-163): ``python -m codegen.llms``, a step of
``python -m codegen``.

The documentation is cut into small per-topic Markdown files, ``llms/<topic>.md`` (:func:`topics`), each at most
:data:`CAP` bytes, so a model reads only what it needs: one per ``##`` section of the guide (DEC-117; its title and
introduction go with the first), the README and one per topic page of the site (:data:`codegen.docs.TOPIC_PAGES`), the
hand-written text copied as written, then the reference by subject: the Bot API methods by the ``###`` section of the
docs they are in (``Method.section``), the shortcuts, the other bot members, the types by the group of the first method
that returns or takes them (a union's members with it) and the rest in "Types: other" by name, the enums, the errors,
the conveniences with their options and ``tgforge.utils``, the other public names. A group over the cap is split in
order into "… (2)" and so on; a hand-written page over it is cut at its ``##`` headings.

``llms.txt`` is the llmstxt.org index: the title, a header line, a one-paragraph summary and a table of contents of
those files (their site URLs, one line each saying what is in it), then the examples and ``llms-full.txt``.
``llms-full.txt`` is all the documentation in one file: every per-topic file in the table's order. "Full" means all
docs, not the raw spec: the full per-parameter descriptions are ``python -m tgforge doc <name>`` (DEC-130), and the
reference shows the same signature lines and one-line descriptions.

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
from codegen.errors_catalogue import read_catalogue
from codegen.generator import python_name
from codegen.overrides import OverridesError
from codegen.overrides import load as load_overrides
from codegen.rest import markdown
from codegen.spec import ArrayOf, OneOf, Spec, TypeName, TypeRef, decode
from tgforge.__main__ import SITE_URL, _site_link

if TYPE_CHECKING:
    from tgforge.__main__ import _Entry

__all__ = [
    "CAP",
    "FULL_HEADER",
    "FULL_URL",
    "GUIDE",
    "INDEX_HEADER",
    "LLMS_DIR",
    "REPOSITORY",
    "README",
    "SITE_URL",
    "Example",
    "LlmsError",
    "Section",
    "Topic",
    "examples",
    "headings",
    "hint",
    "inside_hints",
    "main",
    "reference_sections",
    "render",
    "split_group",
    "topics",
    "type_groups",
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
"""The single files this step writes, relative to the repository root; with them every file of :data:`LLMS_DIR`."""
LLMS_DIR = "llms"
"""The per-topic files (DEC-163): ``llms/<topic>.md`` at the repository root, at ``/llms/<topic>.md`` on the site; the
step writes every file there and removes any other."""
CAP = 48 * 1024
"""The most bytes of a per-topic file (UTF-8, about 12k tokens; DEC-163)."""
INDEX_URL = _site_link("llms.txt")

_NOT_THE_SPEC = (
    '"Full" means all docs, not the raw Bot API spec: the full description of every parameter is '
    "`python -m tgforge doc <name>`, offline, for the installed version."
)
INDEX_HEADER = (
    "> This is llms.txt of tgforge (llmstxt.org): a table of contents of small Markdown files, one per topic, each at "
    f"most {CAP // 1024} KB; read only the ones you need. All of them in one file is [llms-full.txt]({FULL_URL}). "
    + _NOT_THE_SPEC
)
"""The header line of ``llms.txt`` (DEC-118), right under the title."""
FULL_HEADER = (
    f"> This is llms-full.txt of tgforge: all the documentation in one file, the per-topic files of [llms.txt]"
    f"({INDEX_URL}) in its order: the guide for agents writing bots, the README, the topic pages, then the reference "
    "(every method and shortcut with its signature and one-line description, every type with its fields, every error "
    "with its hint, the conveniences with their options). The per-topic files are the better start: each is at most "
    f"{CAP // 1024} KB, so read only the ones you need. " + _NOT_THE_SPEC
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


def inside_hints(root: Path = ROOT) -> dict[str, list[tuple[str, str]]]:
    """Outer wrapper class → ``(text, hint)`` of the catalogue entries hinted with ``inside:`` (DEC-192), the texts
    without their code's prefix: they have no class of their own, so their hints go under the outer class's entry."""
    try:
        errors = load_overrides(root / "spec" / "overrides.yaml").errors
        catalogue = read_catalogue((root / "spec" / "bot_api_errors.json").read_bytes())
    except (OSError, OverridesError, ValueError) as error:
        raise LlmsError(str(error)) from error
    texts = {(entry.error_code, entry.pattern): entry.texts for entry in catalogue}
    found: dict[str, list[tuple[str, str]]] = {}
    for error in errors:
        if error.inside:
            if (error.error_code, error.entry) not in texts:
                raise LlmsError(f"errors: the hint for {error.error_code} {error.entry!r}: no such catalogue entry")
            for text in texts[(error.error_code, error.entry)]:
                head, sep, rest = text.partition(": ")
                shown = rest if sep and head in {"Bad Request", "Forbidden", "Not Found", "Conflict"} else text
                found.setdefault(error.inside, []).append((shown, error.hint))
    return found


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


# --- The reference ----------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Section:
    """A section of the reference: a page of the site (DEC-139); in ``llms/`` split further by subject (DEC-163)."""

    title: str
    intro: str
    """The Markdown before the entries."""
    entries: list[_Entry]


def hint(entry: _Entry) -> str:
    """The ``What to do`` hint of an error entry, else ``""``."""
    value = getattr(entry.obj, "hint", "") if inspect.isclass(entry.obj) else ""
    return value if isinstance(value, str) else ""


def _entry_text(entry: _Entry, inside: Iterable[tuple[str, str]] = ()) -> str:
    """An entry of the reference; ``inside``: the ``(text, hint)`` of the errors sent only inside this error's text,
    with no class of their own (DEC-192), shown under its hint."""
    from tgforge.__main__ import _docstring, _signature_text

    lines = [f"## `{entry.name}`", ""]
    description = markdown(_docstring(entry), first_sentence=True, escape=False)
    lines.append(f"{entry.kind[:1].upper()}{entry.kind[1:]}." + (f" {description}" if description else ""))
    if what := hint(entry):
        lines += ["", f"What to do: {what}"]
    for text, what in inside:
        lines += ["", f"Also sent only inside its text, with no class of its own: “{text}”. What to do: {what}"]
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


# --- The per-topic files ----------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Topic:
    """A per-topic file ``llms/<name>`` (DEC-163) and its line in the table of ``llms.txt``."""

    name: str
    """The file name: ``guide-state.md``, ``handling-updates.md``, ``reference-errors.md``."""
    title: str
    """Its title in the table: ``State``, ``Bot API methods: Stickers``, ``Types: other (2)``."""
    about: str
    """What is in it, one line."""
    text: str
    """The file, without its final newline."""
    part: str
    """The list of ``llms.txt`` it is in: ``Guide``, ``Pages`` or ``Reference``."""

    @property
    def url(self) -> str:
        """Its URL on the site, which serves it as it is (``https://tgforge.riadov.app/llms/guide-state.md``)."""
        return f"{SITE_URL}/{LLMS_DIR}/{self.name}"


GUIDE_ABOUT: dict[str, str] = {
    "The mental model": "the guide's title and introduction, then the mental model: one `bot` object, Bot API names "
    "in snake_case, handlers and their filters",
    "A complete bot": "a complete bot in the shape to follow: handlers in `register(bot)`, the bot built and run under "
    "`__main__`",
    "Handlers and filters": "the `on_<kind>` decorators, every filter of a handler, `func=`, optional fields",
    "State": "per-user state in a handler (`context.state`, `context.data`, the `state=` filter) and outside one",
    "Keyboards and HTML": "building keyboards and callback data, pagination, HTML text with `tgforge.utils.html`",
    "Errors": "the error classes of a Bot API answer and the table of named errors with what to do, `@bot.on_error`, "
    "network errors",
    "Shortcuts": "the table of shortcuts that take a received object (`reply_to`, `answer_to`, `answer_callback`, …)",
    "Long texts, mass sends, albums, throttling": "long texts split, mass sends with `bot.broadcast`, albums, "
    "throttling",
    "Bot options": "the table of the options of `Bot(...)` / `AsyncBot(...)` and the conveniences' switches",
    "AsyncBot and long work": "`AsyncBot`, never blocking the event loop, `bot.run_in_background` for long work",
    "Health check": "`bot.health()` and the HTTP health endpoint of long polling",
    "Testing": "testing a bot with `MockBot` / `AsyncMockBot`: feeding updates and checking the recorded calls",
    "What not to do": "the mistakes to avoid: idioms of other libraries, methods on received objects, blocking calls",
    "Where to look things up": "where the rest is: `python -m tgforge doc <name>`, these files, the examples",
}
"""The ``llms.txt`` line of each ``##`` section of the guide, by its title; a section without one fails the step."""

PAGE_ABOUT: dict[str, str] = {
    README: "the front page: what tgforge is, install, a complete bot in ten lines, what is in it and the links",
    "calling-the-api.md": "calling Bot API methods on `Bot` / `AsyncBot`: parameters, files, results, `bot.call` for a "
    "method tgforge does not know yet",
    "handling-updates.md": "handlers and their filters, routers, middleware, errors, the context, state and storages, "
    "long polling, `AsyncBot` and the webhook",
    "conveniences.md": "the bot options, switching conveniences off, HTML, long texts, keyboards and pagination, "
    "callback queries, downloads, background work, albums, deep links, broadcasts, throttling",
    "testing.md": "testing a bot with `MockBot` / `AsyncMockBot` and pytest",
    "for-ai-agents.md": "what an AI agent has offline: the guide, `python -m tgforge doc`, these files, the examples",
    "package-layout.md": "which module holds what",
    "versioning.md": "what a version `X.Y.Z` of tgforge means",
}
"""The ``llms.txt`` line of the README and of each topic page; a page without one fails the step."""


def _slug(title: str) -> str:
    """A file name part from a title: lower case, every run of other characters than letters and digits one ``-``."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def _numbered(text: str, number: int) -> str:
    return text if number == 1 else f"{text} ({number})"


def _cut(text: str) -> list[str]:
    """``text`` cut before each ``##`` heading outside code blocks; the pieces joined by ``\n`` are ``text``."""
    pieces: list[list[str]] = [[]]
    fenced = False
    for line in text.split("\n"):
        if _FENCE.match(line):
            fenced = not fenced
        elif not fenced and line.startswith("## ") and any(piece.strip() for piece in pieces[-1]):
            pieces.append([])
        pieces[-1].append(line)
    return ["\n".join(piece) for piece in pieces]


def _size(text: str) -> int:
    """The bytes of a file with this text (and its final newline)."""
    return len(text.encode("utf-8")) + 1


def _pack(pieces: list[str], cap: int, what: str) -> list[str]:
    """``pieces`` packed in order into as few texts (pieces joined by ``\n``) as fit the cap; a piece alone over it is
    an error naming ``what``."""
    parts: list[str] = []
    for piece in pieces:
        if _size(piece) > cap:
            raise LlmsError(f"{what}: a part of {_size(piece)} bytes, over the cap of {cap} bytes of an llms/ file")
        if parts and _size(f"{parts[-1]}\n{piece}") <= cap:
            parts[-1] = f"{parts[-1]}\n{piece}"
        else:
            parts.append(piece)
    return parts


def _hand_written(name: str, title: str, about: str, part: str, text: str, cap: int = CAP) -> list[Topic]:
    """The topics of a hand-written text as written: one file, or, over the cap, cut at its ``##`` headings into as
    few files as fit (``handling-updates.md``, ``handling-updates-2.md``)."""
    text = text.rstrip("\n")
    texts = [piece.rstrip("\n") for piece in _pack(_cut(text), cap, name)] if _size(text) > cap else [text]
    stem = name.removesuffix(".md")
    return [
        Topic(f"{stem}-{number}.md" if number > 1 else name, _numbered(title, number), about, piece, part)
        for number, piece in enumerate(texts, 1)
    ]


def split_group(title: str, intro: str, entries: list[str], cap: int = CAP) -> list[tuple[str, str]]:
    """A group of the reference as (title, text) parts, each at most ``cap`` bytes: ``# title``, the ``intro`` (in
    the first part) and the ``entries`` in order, as many as fit; the next part is ``# title (2)``, and so on."""
    parts: list[tuple[str, list[str]]] = []
    for entry in entries:
        if parts and _size("\n".join([*parts[-1][1], entry])) <= cap:
            parts[-1][1].append(entry)
            continue
        heading = f"# {_numbered(title, len(parts) + 1)}"
        start = [heading, "", intro, ""] if not parts else [heading, ""]
        if _size("\n".join([*start, entry])) > cap:
            raise LlmsError(f"{title}: an entry over the cap of {cap} bytes of an llms/ file")
        parts.append((heading[2:], [*start, entry]))
    return [(name, "\n".join(lines).rstrip("\n")) for name, lines in parts]


def _type_refs(ref: TypeRef) -> list[str]:
    """The names of the types a type expression names, in order."""
    if isinstance(ref, TypeName):
        return [ref.name]
    if isinstance(ref, ArrayOf):
        return _type_refs(ref.item)
    if isinstance(ref, OneOf):
        return [name for option in ref.options for name in _type_refs(option)]
    return []


def type_groups(spec: Spec) -> dict[str, str]:
    """Type name → the docs section (``Method.section``) of the first method, in spec order, that takes it as a
    parameter or returns it (its parameters first); the members of such a union go with it. A type no method names
    is not a key: it is in "Types: other"."""
    types = {typedef.name: typedef for typedef in spec.types}
    found: dict[str, str] = {}

    def place(name: str, section: str) -> None:
        if name in types and name not in found:
            found[name] = section
            for member in types[name].members:
                place(member, section)

    for method in spec.methods:
        for ref in [*(parameter.type for parameter in method.parameters), method.returns]:
            for name in _type_refs(ref):
                place(name, method.section)
    return found


def _names(entries: list[_Entry]) -> str:
    return ", ".join(f"`{entry.name}`" for entry in entries)


_TYPES = "as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`."


def _reference_topics(root: Path) -> list[Topic]:
    """The per-topic files of the reference (DEC-163): the sections of :func:`reference_sections` by subject, each a
    group of :func:`split_group` titled as in the table of ``llms.txt``."""
    spec = _load_spec(root)
    sections = {section.title: section for section in reference_sections(root)}
    method_section = {python_name(method.name): method.section for method in spec.methods}
    docs_sections = list(dict.fromkeys(method.section for method in spec.methods))
    groups = type_groups(spec)
    inside = inside_hints(root)
    listed: set[str] = set()
    found: list[Topic] = []

    def add(title: str, name: str, intro: str, entries: list[_Entry], about: str) -> None:
        listed.update(entry.name for entry in entries)
        parts = split_group(title, intro, [_entry_text(entry, inside.get(entry.name, ())) for entry in entries])
        start = 0
        for number, (shown, text) in enumerate(parts, 1):
            mine = entries[start : start + text.count("\n## `")]
            start += len(mine)
            file = f"reference-{name}" + (f"-{number}" if number > 1 else "") + ".md"
            found.append(Topic(file, shown, f"{about}: {_names(mine)}", text, "Reference"))

    methods = sections["Bot API methods"]
    for docs_section in docs_sections:
        add(
            f"Bot API methods: {docs_section}",
            f"methods-{_slug(docs_section)}",
            f'The Bot API methods of the section "{docs_section}" of the official docs, in their order, on `Bot`; on '
            "`AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in "
            "snake_case.",
            [entry for entry in methods.entries if method_section.get(entry.name) == docs_section],
            f'the Bot API methods of "{docs_section}" with their signatures',
        )
    for title, name, about in (
        ("Shortcuts", "shortcuts", "the shortcuts that take a received object"),
        ("Other bot members and decorators", "bot-members", "the handler decorators and the other members of the bot"),
    ):
        add(title, name, sections[title].intro, sections[title].entries, about)
    types = sections["Types"]
    for docs_section in docs_sections:
        if entries := [entry for entry in types.entries if groups.get(entry.name) == docs_section]:
            add(
                f"Types: {docs_section}",
                f"types-{_slug(docs_section)}",
                f'The types that a method of the section "{docs_section}" of the Bot API docs is the first to take or '
                f"return, with the members of such a union, in the order of the docs, {_TYPES}",
                entries,
                f'the types first taken or returned by a method of "{docs_section}", with their fields',
            )
    add(
        "Types: other",
        "types-other",
        f"The types that no method takes or returns itself (parts of other types) and any other public type, by name, "
        f"{_TYPES}",
        sorted((entry for entry in types.entries if entry.name not in groups), key=lambda entry: entry.name),
        "the other types, parts of other types, by name, with their fields",
    )
    for title, shown, name, about in (
        (
            "Enums and other type aliases",
            "Enums and other type aliases",
            "enums",
            "the values of enum fields and the update aliases",
        ),
        ("Errors", "Errors", "errors", "every exception, each named error with what to do"),
        (
            "Conveniences",
            "Conveniences: options and helpers",
            "conveniences",
            "the options of the bot, the conveniences' switches and the helpers of `tgforge.utils`",
        ),
        (
            "Other classes and functions",
            "Other classes and functions",
            "other",
            "the context, routers, storages, the webhook and the testing bots",
        ),
    ):
        add(shown, name, sections[title].intro, sections[title].entries, about)
    if missing := sorted(set(inside) - listed):
        raise LlmsError(f"errors sent only inside {missing}: no such entry in the reference (DEC-192)")
    return found


def topics(root: Path = ROOT) -> list[Topic]:
    """Every per-topic file in the order of the table of ``llms.txt``: the guide's sections, the README and the topic
    pages, then the reference (:func:`_reference_topics`). Each is at most :data:`CAP` bytes; a name repeated, or a
    guide section or page without its ``llms.txt`` line, is an error."""
    from codegen.site import site_pages, topic_pages

    found: list[Topic] = []
    guide = _cut(without_markers(_read(root, GUIDE)).rstrip("\n"))
    if len(guide) > 1:  # the title and introduction go with the first section
        guide[:2] = [f"{guide[0]}\n{guide[1]}"]
    for section in guide:
        title = next((title for level, title in headings(section) if level == 2), "")
        if title not in GUIDE_ABOUT:
            raise LlmsError(f"{GUIDE}: the section {title!r} has no line in GUIDE_ABOUT of codegen/llms.py")
        found += _hand_written(f"guide-{_slug(title)}.md", title, GUIDE_ABOUT[title], "Guide", section)
    pages = [(README, _read(root, README)), *topic_pages(site_pages(root))]
    for page, text in pages:
        if page not in PAGE_ABOUT:
            raise LlmsError(f"{page}: no line in PAGE_ABOUT of codegen/llms.py")
        title = next((title for level, title in headings(text) if level == 1), page)
        name = "readme.md" if page == README else page
        found += _hand_written(
            name, "README" if page == README else title, PAGE_ABOUT[page], "Pages", without_markers(text)
        )
    found += _reference_topics(root)
    names = [topic.name for topic in found]
    if len(set(names)) != len(names):
        raise LlmsError(f"llms/: a file name twice: {sorted({name for name in names if names.count(name) > 1})}")
    for topic in found:
        if _size(topic.text) > CAP:
            raise LlmsError(f"{LLMS_DIR}/{topic.name}: {_size(topic.text)} bytes, over the cap of {CAP}")
    return found


# --- llms.txt and llms-full.txt ---------------------------------------------------------------------------------------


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


_PARTS = {
    "Guide": "The guide for agents writing bots (`python -m tgforge agents` prints it for the installed version), a "
    "file per section; start here to write a bot.",
    "Pages": "The pages of the site: the README and the topic pages.",
    "Reference": "Every public name with its signature and one-line description, by subject; "
    "`python -m tgforge doc <name>` prints every parameter of one.",
}


def render_index(root: Path = ROOT, found: list[Topic] | None = None) -> str:
    """The text of ``llms.txt``: the table of contents of the per-topic files (``found``, else :func:`topics`)."""
    from codegen.site import example_page

    found = topics(root) if found is None else found
    lines = ["# tgforge", "", INDEX_HEADER, "", _summary(_load_spec(root)), ""]
    for part, intro in _PARTS.items():
        lines += [f"## {part}", "", intro, ""]
        lines += [f"- [{topic.title}]({topic.url}): {topic.about}" for topic in found if topic.part == part]
        lines.append("")
    lines += [
        "## Examples",
        "",
        *(f"- [{example.shown}]({_site_link(example_page(example))}): {example.summary}" for example in examples(root)),
        "",
        "## Optional",
        "",
        f"- [llms-full.txt]({FULL_URL}): every file above in one file, in this order.",
        f"- [Examples]({_site_link(f'{EXAMPLES}/index.md')}): the examples above on the site, each tested with "
        "`MockBot`.",
        "",
    ]
    return "\n".join(lines)


def render_full(root: Path = ROOT, found: list[Topic] | None = None) -> str:
    """The text of ``llms-full.txt``: the title, its header, then every per-topic file in the table's order."""
    found = topics(root) if found is None else found
    parts = ["# tgforge: all the documentation in one file", "", FULL_HEADER, ""]
    parts += [line for topic in found for line in (topic.text, "")]
    return "\n".join(parts)


def render(root: Path = ROOT) -> dict[str, str]:
    """File name (relative to the repository root) → its text: :data:`OUTPUTS` and every ``llms/<topic>.md``."""
    found = topics(root)
    files = {"llms.txt": render_index(root, found), "llms-full.txt": render_full(root, found)}
    files.update({f"{LLMS_DIR}/{topic.name}": f"{topic.text}\n" for topic in found})
    return files


def write(root: Path, files: dict[str, str]) -> None:
    """Write ``files`` under ``root`` (only those that changed) and remove every other file of :data:`LLMS_DIR`."""
    for name, text in files.items():
        path = root / name
        data = text.encode("utf-8")
        if not path.is_file() or path.read_bytes() != data:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    directory = root / LLMS_DIR
    if directory.is_dir():
        for path in sorted(directory.rglob("*"), reverse=True):  # children before their directory
            if path.is_dir():
                if not any(path.iterdir()):
                    path.rmdir()
            elif path.relative_to(root).as_posix() not in files:
                path.unlink()


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.llms`` writes :data:`OUTPUTS` and :data:`LLMS_DIR` into the repository root
    (:data:`ROOT`)."""
    cli = argparse.ArgumentParser(
        prog="codegen.llms", description="Write llms.txt, llms/ and llms-full.txt (DEC-118, DEC-163)."
    )
    cli.parse_args(argv)
    from codegen.site import SiteError

    try:
        write(ROOT, render(ROOT))
    except (OSError, LlmsError, SiteError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
