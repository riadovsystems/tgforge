"""Parser of the Bot API docs page (``core.telegram.org/bots/api``) into a :class:`codegen.spec.Spec`.

Pipeline (DEC-008): :func:`codegen.html_tree.parse_html` → :func:`sections` cuts the page content into ``h3``/``h4``
sections → :func:`classify` tells types from methods by the docs' naming convention (``Message`` vs ``sendMessage``)
→ one parser per kind. Descriptions are plain text (DEC-009). Anything unexpected raises :class:`DocsParseError`
naming the section, so a docs change fails loudly instead of being guessed.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass, field
from typing import Literal

from codegen.html_tree import Element, parse_html, text
from codegen.spec import Field, Spec, TypeDef
from codegen.type_expr import TypeParseError, parse_type

__all__ = [
    "DocsParseError",
    "Section",
    "classify",
    "parse_docs",
    "parse_header",
    "parse_type_section",
    "parse_types",
    "sections",
]

_TYPE_NAME = re.compile(r"[A-Z][A-Za-z0-9]*")
_METHOD_NAME = re.compile(r"[a-z][A-Za-z0-9]*")
_VERSION = re.compile(r"\bBot API (\d+\.\d+(?:\.\d+)?)\b")
_DATE = re.compile(r"([A-Z][a-z]+) (\d{1,2}), (\d{4})")
_MONTHS = {
    name: number
    for number, name in enumerate(
        (
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ),
        start=1,
    )
}
_OPTIONAL = re.compile(r"Optional\.\s*")
_TYPE_TABLE_HEADER = ["Field", "Type", "Description"]


class DocsParseError(ValueError):
    """The docs page does not have the structure this parser knows."""


@dataclass(eq=False)
class Section:
    """An ``h3`` (``level=3``, a chapter) or ``h4`` (``level=4``) heading and the elements up to the next heading."""

    level: int
    anchor: str
    title: str
    chapter: str
    """Anchor of the enclosing ``h3`` chapter (its own anchor for an ``h3``)."""
    blocks: list[Element] = field(default_factory=list)


def _content(root: Element) -> Element:
    content = root.find("div", id="dev_page_content")
    if content is None:
        raise DocsParseError("no <div id='dev_page_content'> on the page")
    return content


def sections(root: Element) -> list[Section]:
    """Cut the page content into ``h3``/``h4`` sections in docs order.

    Content before the first heading is dropped, and so is content after an ``<hr>`` up to the next heading (the
    page closes with ``<hr>`` and a sign-off paragraph that belongs to no section).
    """
    result: list[Section] = []
    chapter = ""
    closed = True
    for element in _content(root).elements:
        if element.tag in ("h3", "h4"):
            anchor = element.find("a", **{"class": "anchor"})
            name = anchor.attrs.get("name", "") if anchor is not None else ""
            level = int(element.tag[1])
            if level == 3:
                chapter = name
            result.append(Section(level=level, anchor=name, title=text(element), chapter=chapter))
            closed = False
        elif element.tag == "hr":
            closed = True
        elif not closed:
            result[-1].blocks.append(element)
    return result


def classify(section: Section) -> Literal["type", "method"] | None:
    """``"type"`` for an ``h4`` titled like ``Message``, ``"method"`` for ``sendMessage``, else ``None``.

    Prose headings (``Formatting options``, dates in "Recent changes") contain spaces and are neither.
    """
    if section.level != 4:
        return None
    if _TYPE_NAME.fullmatch(section.title):
        return "type"
    if _METHOD_NAME.fullmatch(section.title):
        return "method"
    return None


def parse_header(all_sections: list[Section]) -> tuple[str, datetime.date]:
    """Bot API version and release date from the newest entry of "Recent changes" (its first ``h4``)."""
    entry = next((s for s in all_sections if s.chapter == "recent-changes" and s.level == 4), None)
    if entry is None:
        raise DocsParseError("no dated entry in the 'Recent changes' section")
    date_match = _DATE.fullmatch(entry.title)
    if date_match is None or date_match.group(1) not in _MONTHS:
        raise DocsParseError(f"'Recent changes' entry {entry.title!r} is not a date like 'August 15, 2025'")
    month, day, year = date_match.groups()
    release_date = datetime.date(int(year), _MONTHS[month], int(day))
    for block in entry.blocks:
        version_match = _VERSION.search(text(block))
        if version_match:
            return version_match.group(1), release_date
    raise DocsParseError(f"no 'Bot API X.Y' line in the 'Recent changes' entry {entry.title!r}")


def _cells(row: Element, cell: str) -> list[Element]:
    return [child for child in row.elements if child.tag == cell]


def _table_rows(table: Element, section: Section) -> tuple[list[str], list[list[Element]]]:
    header_row = table.find("thead")
    body = table.find("tbody")
    if header_row is None or body is None:
        raise DocsParseError(f"table without <thead>/<tbody> in section {section.title!r}")
    header = [text(cell) for row in header_row.iter("tr") for cell in _cells(row, "th")]
    rows = [_cells(row, "td") for row in body.iter("tr")]
    for row in rows:
        if len(row) != len(header):
            raise DocsParseError(f"row with {len(row)} cells under header {header} in section {section.title!r}")
    return header, rows


def _field(cells: list[Element], section: Section) -> Field:
    name, type_text, description = (text(cell) for cell in cells)
    try:
        type_ref = parse_type(type_text)
    except TypeParseError as error:
        raise DocsParseError(f"field {name!r} of {section.title!r}: {error}") from error
    optional = _OPTIONAL.match(description)
    if optional:
        description = description[optional.end() :]
    return Field(name=name, type=type_ref, required=optional is None, description=description)


def _members(block: Element) -> tuple[str, ...] | None:
    """Type names if ``block`` is a list whose every item is exactly one link to a docs anchor, else ``None``."""
    if block.tag != "ul":
        return None
    names: list[str] = []
    for item in block.elements:
        links = item.elements
        if (
            item.tag != "li"
            or len(links) != 1
            or links[0].tag != "a"
            or not links[0].attrs.get("href", "").startswith("#")
            or any(isinstance(child, str) and child.strip() for child in item.children)
            or not _TYPE_NAME.fullmatch(name := text(links[0]))
        ):
            return None
        names.append(name)
    return tuple(names) or None


def _description(blocks: list[Element]) -> str:
    return "\n\n".join(paragraph for paragraph in (text(block) for block in blocks) if paragraph)


def parse_type_section(section: Section) -> TypeDef:
    """A :class:`TypeDef` from a type section: fields from its ``Field/Type/Description`` table, or ``members``
    from a list of links when the type is abstract (``ChatMember``), or neither (``InputFile``, ``CallbackGame``).
    """
    tables = [block for block in section.blocks if block.tag == "table"]
    member_lists = [(block, names) for block in section.blocks if (names := _members(block)) is not None]
    if len(tables) > 1:
        raise DocsParseError(f"type {section.title!r} has {len(tables)} tables")
    if tables and member_lists:
        raise DocsParseError(f"type {section.title!r} has both a field table and a list of subtypes")
    if len(member_lists) > 1:
        raise DocsParseError(f"type {section.title!r} has {len(member_lists)} lists of subtypes")
    fields: tuple[Field, ...] = ()
    members: tuple[str, ...] = ()
    skip: Element | None = None
    if tables:
        skip = tables[0]
        header, rows = _table_rows(skip, section)
        if header != _TYPE_TABLE_HEADER:
            raise DocsParseError(f"type {section.title!r} has table header {header}, expected {_TYPE_TABLE_HEADER}")
        fields = tuple(_field(row, section) for row in rows)
    elif member_lists:
        skip, members = member_lists[0]
    description = _description([block for block in section.blocks if block is not skip])
    return TypeDef(name=section.title, description=description, fields=fields, members=members)


def parse_types(all_sections: list[Section]) -> tuple[TypeDef, ...]:
    """Every type section in docs order; raises if a name repeats or a subtype of an abstract type is undocumented."""
    types = tuple(parse_type_section(s) for s in all_sections if classify(s) == "type")
    names = [t.name for t in types]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise DocsParseError(f"types documented more than once: {duplicates}")
    known = set(names)
    for type_def in types:
        unknown = [member for member in type_def.members if member not in known]
        if unknown:
            raise DocsParseError(f"abstract type {type_def.name!r} lists undocumented subtypes {unknown}")
    return types


def parse_docs(html: str) -> Spec:
    """Parse the whole docs page. Methods are not parsed yet, so ``methods`` is empty."""
    all_sections = sections(parse_html(html))
    version, release_date = parse_header(all_sections)
    return Spec(version=version, release_date=release_date, types=parse_types(all_sections))
