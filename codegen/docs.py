"""Generated blocks of the hand-written docs (DEC-120): ``python -m codegen.docs``, a step of ``python -m codegen``.

Every list of the docs that can be derived from code or spec is a marked block, filled here; the prose around it stays
hand-written. A block is two lines of its own in a Markdown file, with what lies between them replaced::

    <!-- generated: bot-options -->
    <!-- /generated -->

The name says what goes in (:data:`BLOCKS`). An unknown name, a marker left open, a closing marker without an opening
one or a marker inside a block fails the command, naming the file and line. The step runs in a fresh process after the
generator (``python -m codegen`` does that), so it reads the regenerated package: the options of ``Bot(...)`` from the
signature and the ``Args:`` section of its docstring, the filters from ``KIND_FILTERS`` and the decorators'
docstrings, the named errors by hand from ``tgforge.errors`` (one row each; one line points to the errors reference for
the classes from the catalogue), the shortcuts from ``spec/overrides.yaml``.

A new derived list is one entry in :data:`BLOCKS`; a new document with blocks is one entry in :data:`DOCUMENTS`.

The translated site renders every block in its page's language (DEC-200): the fixed words of a block (its table's
headers, "required", "or", the errors' pointer line) come from :data:`BLOCK_TEXTS`, one :class:`BlockTexts` per
language, required for each; each description cell is passed through a ``describe(block, key, english)`` callback
(:data:`Describe`), which ``codegen.site`` backs with ``docs/i18n/<lang>/generated.yaml``. :func:`descriptions` lists
every translatable cell by block and row; names, defaults, Telegram's texts and code spans stay as they are.
"""

from __future__ import annotations

import argparse
import inspect
import re
import sys
import textwrap
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import NamedTuple

from codegen.generator import LINE_LENGTH, python_name
from codegen.overrides import OverridesError, Shortcut, targets
from codegen.overrides import load as load_overrides

__all__ = [
    "BLOCKS",
    "BLOCK_TEXTS",
    "DOCUMENTS",
    "ENGLISH",
    "PAGES_DIR",
    "TOPIC_PAGES",
    "BlockTexts",
    "Describe",
    "DocsError",
    "bot_options",
    "descriptions",
    "english",
    "fill",
    "main",
    "render_block",
]

ROOT = Path(__file__).resolve().parents[1]

PAGES_DIR = "docs/pages"
"""The site's own hand-written pages, relative to the repository root (DEC-155, DEC-163)."""

TOPIC_PAGES: tuple[str, ...] = (
    "calling-the-api.md",
    "handling-updates.md",
    "conveniences.md",
    "testing.md",
    "for-ai-agents.md",
    "package-layout.md",
    "versioning.md",
)
"""The topic pages of :data:`PAGES_DIR`, in reading order (DEC-163): the sections the README held before it became a
front page, each at its old site URL (``/testing/``). ``llms.txt`` and ``llms-full.txt`` follow this order."""

DOCUMENTS: tuple[str, ...] = ("README.md", "src/tgforge/AGENTS.md", *(f"{PAGES_DIR}/{name}" for name in TOPIC_PAGES))
"""The hand-written Markdown files that may hold generated blocks, relative to the repository root (the mention test
of every option and filter reads them all)."""

OPEN = re.compile(r"<!-- generated: ([a-z0-9-]+) -->")
CLOSE = "<!-- /generated -->"
_ANY_MARKER = re.compile(r"<!-- /?generated\b")

_DEC_REFERENCE = re.compile(r" \(DEC-\d+(?:, DEC-\d+)*\)")
_FILTER_LINE = re.compile(r"^- ([a-z_]+): Optional\. (.*)$")
_ARGS_ENTRY = re.compile(r"^([a-z_]+): (.*)$")


class DocsError(ValueError):
    """A document's markers are wrong, or a block cannot be rendered."""


class BlockTexts(NamedTuple):
    """The fixed words of the generated blocks in one language (DEC-200)."""

    headers: Mapping[str, tuple[str, ...]]
    """Block name → the header of its table, one cell per column (every block that is a table)."""
    required: str
    """The default cell of a required option."""
    or_: str
    """The word joining alternatives: the errors' texts, the shortcuts' types."""
    errors_pointer: str
    """The line after the errors' table, with ``{count}`` (the other named errors) and ``{link}`` (the errors
    reference)."""


Describe = Callable[[str, str, str], str]
"""A description cell in a language: ``describe(block, key, english)`` → the text to show, from the block name, the
row's key (:func:`descriptions`) and the English text."""


def english(block: str, key: str, text: str) -> str:  # noqa: ARG001 - the shape of Describe
    """The English description as it is: the :data:`Describe` of the English pages."""
    return text


ENGLISH = BlockTexts(
    headers={
        "bot-options": ("Option", "Default", "What it does"),
        "switches": ("Switch", "Default", "Off", "What it does"),
        "filter-kinds": ("Decorators", "Filters"),
        "errors": ("Error", "Base", "Telegram says", "What to do"),
        "shortcuts": ("Shortcut", "Calls", "Takes", "What it does"),
    },
    required="required",
    or_="or",
    errors_pointer="The other {count} named errors, from Telegram's error catalogue, are in the "
    "[errors reference]({link}), each with what to do.",
)
"""The fixed words of the English blocks."""

BLOCK_TEXTS: dict[str, BlockTexts] = {
    "uk": BlockTexts(
        headers={
            "bot-options": ("Параметр", "Типово", "Що робить"),
            "switches": ("Перемикач", "Типово", "Щоб вимкнути", "Що робить"),
            "filter-kinds": ("Декоратори", "Фільтри"),
            "errors": ("Помилка", "Базовий клас", "Що каже Telegram", "Що робити"),
            "shortcuts": ("Скорочення", "Викликає", "Приймає", "Що робить"),
        },
        required="обов'язковий",
        or_="або",
        errors_pointer="Решта іменованих помилок ({count}) з каталогу помилок Telegram — у "
        "[довіднику помилок]({link}), кожна з порадою, що робити.",
    ),
    "ru": BlockTexts(
        headers={
            "bot-options": ("Параметр", "По умолчанию", "Что делает"),
            "switches": ("Переключатель", "По умолчанию", "Чтобы отключить", "Что делает"),
            "filter-kinds": ("Декораторы", "Фильтры"),
            "errors": ("Ошибка", "Базовый класс", "Что говорит Telegram", "Что делать"),
            "shortcuts": ("Сокращение", "Вызывает", "Принимает", "Что делает"),
        },
        required="обязательный",
        or_="или",
        errors_pointer="Остальные именованные ошибки ({count}) из каталога ошибок Telegram — в [справочнике ошибок]"
        "({link}), каждая с советом, что делать.",
    ),
    "pl": BlockTexts(
        headers={
            "bot-options": ("Opcja", "Domyślnie", "Co robi"),
            "switches": ("Przełącznik", "Domyślnie", "Aby wyłączyć", "Co robi"),
            "filter-kinds": ("Dekoratory", "Filtry"),
            "errors": ("Błąd", "Klasa bazowa", "Co mówi Telegram", "Co zrobić"),
            "shortcuts": ("Skrót", "Wywołuje", "Przyjmuje", "Co robi"),
        },
        required="wymagana",
        or_="lub",
        errors_pointer="Pozostałe nazwane błędy ({count}) z katalogu błędów Telegrama są w "
        "[dokumentacji referencyjnej błędów]({link}), każdy ze wskazówką, co zrobić.",
    ),
}
"""Language → the fixed words of its blocks (DEC-200), written by hand; every translated language of the site has
one (``codegen.site`` fails without it), with a header for every table of :data:`ENGLISH`, as many cells each."""


def _markdown(text: str) -> str:
    """reST inline literals (````x````) as Markdown code spans; pipes escaped for tables."""
    return text.replace("``", "`").replace("|", "\\|")


_PLAIN_ESCAPES = (("\\", "\\\\"), ("`", "\\`"), ("*", "\\*"), ("](", "]\\("))
_PLAIN_ENTITIES = (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"))


def _plain(text: str) -> str:
    """Plain text (an error's pattern or hint, which may quote HTML or Markdown: "<b>", "[text](url)") as Markdown
    that shows it as written: Markdown's marks escaped, HTML's as entities, pipes escaped for tables (DEC-187)."""
    for char, escaped in (*_PLAIN_ESCAPES, *_PLAIN_ENTITIES):
        text = text.replace(char, escaped)
    return text.replace("|", "\\|")


def _first_sentence(text: str) -> str:
    """Up to the first ``". "`` outside a code span (a whole one-sentence text unchanged)."""
    inside = False
    for index, char in enumerate(text):
        if char == "`":
            inside = not inside
        elif not inside and text.startswith(". ", index):
            return text[: index + 1]
    return text


def args_section(docstring: str) -> dict[str, str]:
    """The ``Args:`` section of a Google-style docstring: parameter name → its description on one line."""
    lines = inspect.cleandoc(docstring).splitlines()
    try:
        start = lines.index("Args:") + 1
    except ValueError:
        raise DocsError("the docstring has no 'Args:' section") from None
    entries: dict[str, str] = {}
    name = ""
    for line in lines[start:]:
        if not line.strip():
            break
        if line.startswith("        ") and name:
            entries[name] += " " + line.strip()
        elif match := _ARGS_ENTRY.match(line.removeprefix("    ")):
            name = match[1]
            if name in entries:
                raise DocsError(f"'Args:' documents {name!r} twice")
            entries[name] = match[2]
        else:
            raise DocsError(f"unexpected line in 'Args:': {line!r}")
    return entries


def _options(cls: type) -> dict[str, inspect.Parameter]:
    parameters = dict(inspect.signature(cls).parameters)
    documented = args_section(cls.__doc__ or "")
    if list(documented) != list(parameters):
        raise DocsError(
            f"{cls.__name__}: 'Args:' must document exactly the parameters of __init__ in order: "
            f"{list(parameters)}, not {list(documented)}"
        )
    return parameters


def _default(parameter: inspect.Parameter) -> str:
    if parameter.default is inspect.Parameter.empty:
        return ENGLISH.required
    return f"`{_literal(parameter.default)}`"


def _literal(value: object) -> str:
    """A value as Python source, strings in double quotes as ruff writes them."""
    return f'"{value}"' if isinstance(value, str) else repr(value)


def bot_options() -> dict[str, tuple[str, str]]:
    """Option of ``Bot(...)`` → (its default as Markdown, its one-line description); ``AsyncBot`` must match."""
    from tgforge import AsyncBot, Bot

    sync, async_ = _options(Bot), _options(AsyncBot)
    if [(p.name, p.kind, p.default) for p in sync.values()] != [(p.name, p.kind, p.default) for p in async_.values()]:
        raise DocsError("Bot and AsyncBot must take the same options with the same defaults")
    descriptions = args_section(Bot.__doc__ or "")
    return {name: (_default(parameter), descriptions[name]) for name, parameter in sync.items()}


def _table(header: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def _shown_default(default: str, texts: BlockTexts) -> str:
    return texts.required if default == ENGLISH.required else default


def _render_bot_options(texts: BlockTexts = ENGLISH, describe: Describe = english) -> str:
    rows = [
        (f"`{name}`", _shown_default(default, texts), _markdown(describe("bot-options", name, text)))
        for name, (default, text) in bot_options().items()
    ]
    return _table(texts.headers["bot-options"], rows)


def _render_switches(texts: BlockTexts = ENGLISH, describe: Describe = english) -> str:
    """The switches share the descriptions of ``bot-options`` (the same English text, translated once)."""
    from tgforge.bot import _OFF_SWITCHES

    options = bot_options()
    rows = []
    for name, off in _OFF_SWITCHES.items():
        default, text = options[name]
        cell = _markdown(describe("bot-options", name, text))
        rows.append((f"`{name}`", _shown_default(default, texts), f"`{_literal(off)}`", cell))
    return _table(texts.headers["switches"], rows)


def kind_filter_descriptions() -> dict[str, dict[str, str]]:
    """Update kind → filter argument → the first sentence of its description in that kind's ``on_<kind>`` docstring,
    DEC references dropped."""
    from tgforge._generated.handlers import KIND_FILTERS, Handlers

    found: dict[str, dict[str, str]] = {}
    for kind, names in KIND_FILTERS.items():
        doc = inspect.cleandoc(getattr(Handlers, f"on_{kind}").__doc__ or "")
        entries: dict[str, str] = {}
        name = ""
        for line in doc.splitlines():
            if match := _FILTER_LINE.match(line):
                name = match[1]
                entries[name] = match[2]
            elif name and line.startswith("  ") and line.strip():
                entries[name] += " " + line.strip()
            else:
                name = ""
        found[kind] = {}
        for filter_name in names:
            if filter_name not in entries:
                raise DocsError(f"on_{kind} does not describe its filter {filter_name!r}")
            found[kind][filter_name] = _first_sentence(_DEC_REFERENCE.sub("", entries[filter_name]))
    return found


def filter_descriptions() -> dict[str, str]:
    """Filter argument → the first sentence of its description, in ``KIND_FILTERS`` order of first use.

    The docs show one description per filter, so it must hold for every decorator that takes the filter: the first
    sentence must be the same in every ``on_<kind>`` docstring (kind-specific details go in later sentences).
    """
    found: dict[str, str] = {}
    first_kind: dict[str, str] = {}
    for kind, entries in kind_filter_descriptions().items():
        for name, text in entries.items():
            if name not in found:
                found[name], first_kind[name] = text, kind
            elif found[name] != text:
                raise DocsError(
                    f"the first sentence of filter {name!r} differs between on_{first_kind[name]} and on_{kind}: "
                    f"{found[name]!r} vs {text!r}"
                )
    return found


def _render_filters(texts: BlockTexts = ENGLISH, describe: Describe = english) -> str:  # noqa: ARG001 - no fixed words
    items = (
        f"- `{name}=` — {_markdown(describe('filters', name, text))}" for name, text in filter_descriptions().items()
    )
    return "\n".join(_wrap(item, "  ") for item in items)


def _wrap(text: str, indent: str) -> str:
    """``text`` wrapped at the line length of the repository, continuation lines indented by ``indent``."""
    return textwrap.fill(text, LINE_LENGTH, subsequent_indent=indent, break_long_words=False, break_on_hyphens=False)


def _render_filter_kinds(texts: BlockTexts = ENGLISH, describe: Describe = english) -> str:  # noqa: ARG001
    from tgforge._generated.handlers import KIND_FILTERS

    groups: dict[tuple[str, ...], list[str]] = {}
    for kind, names in KIND_FILTERS.items():
        groups.setdefault(names, []).append(f"`on_{kind}`")
    rows = [(", ".join(kinds), ", ".join(f"`{name}=`" for name in names)) for names, kinds in groups.items()]
    return _table(texts.headers["filter-kinds"], rows)


def _hand_named() -> frozenset[str]:
    """The names of the named errors by hand: the items of ``errors:`` in ``spec/overrides.yaml`` without ``entry``
    (DEC-185)."""
    try:
        errors = load_overrides(ROOT / "spec" / "overrides.yaml").errors
    except (OSError, OverridesError) as error:
        raise DocsError(str(error)) from error
    return frozenset(error.name for error in errors if not error.entry)


def _hand_named_errors() -> tuple[list[tuple[type, list[str], int]], int]:
    """The named errors by hand, in ``errors.py``'s order, each with its patterns and code; and how many other named
    errors there are (those from the catalogue)."""
    from tgforge._generated import errors

    hand = _hand_named()
    patterns: dict[type, list[str]] = {}
    codes: dict[type, int] = {}
    for code, pattern, cls in errors.NAMED_ERRORS:
        patterns.setdefault(cls, []).append(pattern)
        codes[cls] = code
    found = []
    others = 0
    for cls in (value for value in vars(errors).values() if isinstance(value, type) and value in patterns):
        if cls.__name__ in hand:
            found.append((cls, patterns[cls], codes[cls]))
        else:
            others += 1
    return found, others


def _render_errors(texts: BlockTexts = ENGLISH, describe: Describe = english) -> str:
    """One row per named error by hand, in ``errors.py``'s order, its patterns joined by "or"; then a line pointing to
    the errors reference for the classes from the catalogue, which would outgrow DEC-177's cap here (DEC-188)."""
    from tgforge.__main__ import _site_link

    found, others = _hand_named_errors()
    rows = []
    for cls, patterns, code in found:
        says = f" {texts.or_} ".join(f"“{_plain(pattern)}”" for pattern in patterns)
        base = f"`{cls.__mro__[1].__name__}` ({code})"
        hint = _plain(describe("errors", cls.__name__, getattr(cls, "hint", "")))
        rows.append((f"`{cls.__name__}`", base, says, hint))
    table = _table(texts.headers["errors"], rows)
    if not others:
        return table
    pointer = texts.errors_pointer.format(count=others, link=_site_link("reference/errors.md"))
    return f"{table}\n\n{_wrap(pointer, '')}"


def _shortcuts() -> tuple[Shortcut, ...]:
    try:
        return load_overrides(ROOT / "spec" / "overrides.yaml").shortcuts
    except (OSError, OverridesError) as error:
        raise DocsError(str(error)) from error


def _render_shortcuts(texts: BlockTexts = ENGLISH, describe: Describe = english) -> str:
    rows = [
        (
            f"`{shortcut.name}`",
            f"`{python_name(shortcut.method)}`",
            f" {texts.or_} ".join(f"`{target}`" for target in targets(shortcut)),
            _markdown(describe("shortcuts", shortcut.name, shortcut.doc)),
        )
        for shortcut in _shortcuts()
    ]
    return _table(texts.headers["shortcuts"], rows)


def descriptions() -> dict[str, dict[str, str]]:
    """Block name → row key → the English text of its description cell, for every block with such cells, in the
    order the blocks show them (DEC-200): the options of ``Bot(...)`` (the switches share them), the filters, the
    named errors by hand (their hints) and the shortcuts. The texts are as written in the code, before Markdown
    escaping; a translation is escaped the same way."""
    return {
        "bot-options": {name: text for name, (_, text) in bot_options().items()},
        "filters": filter_descriptions(),
        "errors": {cls.__name__: getattr(cls, "hint", "") for cls, _, _ in _hand_named_errors()[0]},
        "shortcuts": {shortcut.name: shortcut.doc for shortcut in _shortcuts()},
    }


BLOCKS: dict[str, Callable[..., str]] = {
    "bot-options": _render_bot_options,
    "switches": _render_switches,
    "filters": _render_filters,
    "filter-kinds": _render_filter_kinds,
    "errors": _render_errors,
    "shortcuts": _render_shortcuts,
}
"""Block name → a function rendering its Markdown (no surrounding blank lines): in English when called without
arguments, else with ``(texts, describe)`` (:func:`render_block`)."""


def render_block(name: str, texts: BlockTexts, describe: Describe) -> str:
    """The Markdown of block ``name`` with the fixed words ``texts`` and the descriptions ``describe`` (DEC-200)."""
    missing = [block for block in ENGLISH.headers if len(texts.headers.get(block, ())) != len(ENGLISH.headers[block])]
    if missing:
        raise DocsError(f"the block texts lack a header of {len(ENGLISH.headers[missing[0]])} cells for {missing[0]!r}")
    return BLOCKS[name](texts, describe)


def fill(text: str, where: str = "<text>", blocks: Mapping[str, Callable[[], str]] | None = None) -> str:
    """``text`` with every generated block re-rendered; markers and everything outside blocks are kept as they are."""
    blocks = BLOCKS if blocks is None else blocks
    lines = text.split("\n")
    out: list[str] = []
    opened = 0  # the line number of the open marker, 0 outside a block
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if match := OPEN.fullmatch(stripped):
            if opened:
                raise DocsError(f"{where}:{number}: a generated block opened inside the block of line {opened}")
            name = match[1]
            if name not in blocks:
                raise DocsError(f"{where}:{number}: unknown generated block {name!r}; known: {', '.join(blocks)}")
            out += [line, "", blocks[name](), ""]
            opened = number
        elif stripped == CLOSE:
            if not opened:
                raise DocsError(f"{where}:{number}: {CLOSE} without an open block")
            out.append(line)
            opened = 0
        elif _ANY_MARKER.search(line):
            raise DocsError(f"{where}:{number}: malformed generated marker: {line.strip()!r}")
        elif not opened:
            out.append(line)
    if opened:
        raise DocsError(f"{where}:{opened}: generated block not closed with {CLOSE}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.docs`` fills the blocks of every file in :data:`DOCUMENTS` in place.

    The files are those of the repository this ``codegen`` package belongs to (:data:`ROOT`).
    """
    cli = argparse.ArgumentParser(prog="codegen.docs", description="Fill the generated blocks of the docs.")
    cli.parse_args(argv)
    try:
        for name in DOCUMENTS:
            path = ROOT / name
            text = path.read_bytes().decode("utf-8")
            filled = fill(text, name)
            if filled != text:
                path.write_bytes(filled.encode("utf-8"))
    except (OSError, DocsError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
