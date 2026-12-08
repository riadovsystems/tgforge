"""``llms.txt`` and ``llms-full.txt`` (DEC-118): ``python -m codegen.llms``, a step of ``python -m codegen``.

``llms.txt`` is the llmstxt.org index: the title, a header line, a one-paragraph summary and lists of links (the guide
and its sections, the README sections, ``llms-full.txt``, ``examples/``). ``llms-full.txt`` is all the documentation in
one file: the guide (DEC-117), the README, then the reference: every Bot API method in spec order and every shortcut in
``overrides.yaml`` order with its signature and one-line description, the other bot members, every type with its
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
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from codegen.docs import BLOCKS
from codegen.generator import python_name
from codegen.overrides import OverridesError
from codegen.overrides import load as load_overrides
from codegen.spec import Spec, decode

if TYPE_CHECKING:
    from tgforge.__main__ import _Entry

__all__ = [
    "FULL_HEADER",
    "FULL_URL",
    "GUIDE",
    "INDEX_HEADER",
    "LlmsError",
    "README",
    "REPOSITORY",
    "headings",
    "main",
    "render",
    "slug",
]

ROOT = Path(__file__).resolve().parents[1]

REPOSITORY = "https://github.com/riadovsystems/tgforge"
"""Where the links point until the docs site (stage 9)."""
BLOB = f"{REPOSITORY}/blob/main"
RAW = "https://raw.githubusercontent.com/riadovsystems/tgforge/main"
FULL_URL = f"{RAW}/llms-full.txt"
"""The link to ``llms-full.txt``: the raw file, which an agent can fetch as text (the guide links it too)."""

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
    f"[llms-full.txt]({FULL_URL}): the guide for agents writing bots, the README and the reference. " + _NOT_THE_SPEC
)
"""The header line of ``llms.txt`` (DEC-118), right under the title."""
FULL_HEADER = (
    "> This is llms-full.txt of tgforge: all the documentation in one file, the guide for agents writing bots, the "
    "README, then the reference (every method and shortcut with its signature and one-line description, every type "
    "with its fields, every error with its hint, the conveniences with their options). " + _NOT_THE_SPEC
)
"""The header line of ``llms-full.txt`` (DEC-118), right under the title."""

_MARKER_OPEN = re.compile(r"<!-- generated: [a-z0-9-]+ -->\n\n")
_MARKER_CLOSE = "\n\n<!-- /generated -->"
_HEADING = re.compile(r"^(#{1,6}) (.+)$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_ROLE = re.compile(r":\w+:`(~)?([^`]+)`")
_DEC_REFERENCE = re.compile(r" \(DEC-\d+(?:, DEC-\d+)*\)|,? DEC-\d+(?=\))")
_ABBREVIATIONS = ("e.g", "i.e", "etc")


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


def slug(title: str) -> str:
    """GitHub's anchor of a heading: lower case, punctuation dropped, spaces as ``-``."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def _section_links(text: str, url: str) -> list[str]:
    """A link per ``##`` / ``###`` heading of a document (``###`` indented under its ``##``)."""
    seen: dict[str, int] = {}
    links: list[str] = []
    for level, title in headings(text):
        anchor = slug(title)
        count = seen.get(anchor, 0)
        seen[anchor] = count + 1
        if count:
            anchor = f"{anchor}-{count}"
        if level in (2, 3):
            indent = "  " * (level - 2)
            links.append(f"{indent}- [{title}]({url}#{anchor})")
    return links


def _example_summaries(root: Path) -> list[tuple[str, str, str]]:
    """Every example: (shown name, link, the first line of its docstring), in file name order; a directory example
    by its ``main.py`` (DEC-132)."""
    found: list[tuple[str, str, str]] = []
    directory = root / EXAMPLES
    for path in sorted(directory.iterdir(), key=lambda path: path.name):
        if path.is_dir() and (path / "main.py").is_file():
            source, shown, link = path / "main.py", f"{path.name}/", f"{REPOSITORY}/tree/main/{EXAMPLES}/{path.name}"
        elif path.suffix == ".py":
            source, shown, link = path, path.name, f"{BLOB}/{EXAMPLES}/{path.name}"
        else:
            continue
        docstring = ast.get_docstring(ast.parse(source.read_bytes().decode("utf-8"))) or ""
        if not docstring:
            raise LlmsError(f"{source.relative_to(root).as_posix()} has no docstring")
        found.append((shown, link, docstring.splitlines()[0]))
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
    spec = _load_spec(root)
    guide, readme = _read(root, GUIDE), _read(root, README)
    lines = [
        "# tgforge",
        "",
        INDEX_HEADER,
        "",
        _summary(spec),
        "",
        "## Docs",
        "",
        f"- [Guide for agents writing bots]({BLOB}/{GUIDE}): how to write a bot with tgforge, the conventions and "
        "what not to do; shipped in the package, `python -m tgforge agents -o AGENTS.md` writes it into a project.",
        f"- [llms-full.txt]({FULL_URL}): all the documentation in one file: the guide, the README and the reference "
        "of every method, shortcut, type, error and convenience.",
        f"- [README]({BLOB}/{README}): the overview with an example per feature.",
        f"- [Examples]({REPOSITORY}/tree/main/{EXAMPLES}): complete bots, each tested with `MockBot`.",
        "",
        "## Guide",
        "",
        *_section_links(guide, f"{BLOB}/{GUIDE}"),
        "",
        "## README",
        "",
        *_section_links(readme, f"{BLOB}/{README}"),
        "",
        "## Examples",
        "",
        *(f"- [{shown}]({link}): {summary}" for shown, link, summary in _example_summaries(root)),
        "",
    ]
    return "\n".join(lines)


# --- llms-full.txt ----------------------------------------------------------------------------------------------------


def _role(match: re.Match[str]) -> str:
    """A reST role as a code span; with ``~`` only the last dotted part, as Sphinx shows it."""
    return f"`{match[2].rpartition('.')[2] if match[1] else match[2]}`"


def _one_line(doc: str) -> str:
    """The first sentence of a docstring's first paragraph, on one line, reST roles and DEC references dropped."""
    paragraph = " ".join(line.strip() for line in doc.strip().split("\n\n", 1)[0].splitlines())
    paragraph = _DEC_REFERENCE.sub("", _ROLE.sub(_role, paragraph)).replace("``", "`")
    inside = False
    for index, char in enumerate(paragraph):
        if char == "`":
            inside = not inside
        elif not inside and paragraph.startswith(". ", index) and not paragraph[:index].endswith(_ABBREVIATIONS):
            paragraph = paragraph[: index + 1]
            break
    # A paragraph introducing a reST literal block ends in "::"; in plain text one colon reads right.
    if paragraph.endswith("::"):
        return paragraph[:-1]
    return paragraph


def _entry_text(entry: _Entry) -> str:
    from tgforge.__main__ import _signature_text

    doc = entry.doc or inspect.getdoc(entry.obj) or ""
    lines = [f"### `{entry.name}`", ""]
    description = _one_line(doc)
    lines.append(f"{entry.kind[:1].upper()}{entry.kind[1:]}." + (f" {description}" if description else ""))
    hint = getattr(entry.obj, "hint", "") if inspect.isclass(entry.obj) else ""
    if isinstance(hint, str) and hint:
        lines += ["", f"What to do: {hint}"]
    lines += ["", "```python", _signature_text(entry), "```", ""]
    return "\n".join(lines)


def _reference(spec: Spec, shortcuts: list[str]) -> str:
    from tgforge.__main__ import _entries

    entries = {entry.name: entry for entry in _entries().values()}  # first key of each entry: its own name
    done: set[str] = set()

    def take(names: Iterable[str], what: str) -> list[str]:
        texts = []
        for name in names:
            if name not in entries:
                raise LlmsError(f"{what} {name!r} is not a public name of tgforge (python -m tgforge doc {name})")
            if name not in done:
                done.add(name)
                texts.append(_entry_text(entries[name]))
        return texts

    def rest(accept: Iterable[str] | None = None, *, kinds: tuple[str, ...] = ()) -> list[str]:
        names = [
            name
            for name, entry in entries.items()
            if name not in done and (entry.kind.startswith(kinds) if kinds else name in (accept or ()))
        ]
        return take(names, "name")

    bot_members = [name for name, entry in entries.items() if entry.shown_as.startswith("bot.")]
    sections: list[tuple[str, str, list[str]]] = [
        (
            "Bot API methods",
            "Every method of the Bot API in the order of the official docs, on `Bot`; on `AsyncBot` the same methods "
            "take the same parameters and are awaited. Each is the Bot API name in snake_case.",
            take((python_name(method.name) for method in spec.methods), "Bot API method"),
        ),
        (
            "Shortcuts",
            "Methods that take a received object (a `Message`, a `CallbackQuery`, …) and call one Bot API method with "
            "the chat, message or query read from it.",
            take(shortcuts, "shortcut"),
        ),
        (
            "Other bot members and decorators",
            "The handler decorators, running the bot, routers, state and the conveniences on `Bot` / `AsyncBot`.",
            rest(bot_members),
        ),
        (
            "Types",
            "Every type of the Bot API in the order of the official docs, as its constructor: the fields with their "
            "types (`from` is `from_user`). Import them from `tgforge.types`.",
            take((typedef.name for typedef in spec.types), "type") + rest(kinds=("type (",)),
        ),
        (
            "Enums and other type aliases",
            "The `Literal` values of enum fields (`tgforge.enums`) and the update aliases (`tgforge.updates`).",
            rest(kinds=("type alias (",)),
        ),
        (
            "Errors",
            "Every exception of `tgforge.errors`; a Bot API error answer is raised as the most specific one.",
            rest(kinds=("error (", "function (tgforge.errors)")),
        ),
    ]
    utils = rest(kinds=("function (tgforge.utils.", "class (tgforge.utils."))
    other = rest(kinds=("",))
    lines = ["# Reference", ""]
    for title, intro, texts in sections:
        lines += [f"## {title}", "", intro, "", *texts]
    lines += [
        "## Conveniences",
        "",
        "The options of `Bot(...)` / `AsyncBot(...)`:",
        "",
        BLOCKS["bot-options"](),
        "",
        "The conveniences that are on by default and the value of the option that switches each off:",
        "",
        BLOCKS["switches"](),
        "",
        "The helpers of `tgforge.utils` (`from tgforge.utils import html, keyboards`):",
        "",
        *utils,
        "## Other classes and functions",
        "",
        "The context of a handler, routers, storages, the webhook, the testing bots and the other public names.",
        "",
        *other,
    ]
    return "\n".join(lines)


def render_full(root: Path = ROOT) -> str:
    """The text of ``llms-full.txt``."""
    spec = _load_spec(root)
    parts = [
        "# tgforge: all the documentation in one file",
        "",
        FULL_HEADER,
        "",
        without_markers(_read(root, GUIDE)).rstrip("\n"),
        "",
        without_markers(_read(root, README)).rstrip("\n"),
        "",
        _reference(spec, _shortcut_names(root)).rstrip("\n"),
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
    try:
        files = render(ROOT)
        for name, text in files.items():
            path = ROOT / name
            data = text.encode("utf-8")
            if not path.is_file() or path.read_bytes() != data:
                path.write_bytes(data)
    except (OSError, LlmsError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
