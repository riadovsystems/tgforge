"""Parser of the Bot API docs page (``core.telegram.org/bots/api``) into a :class:`codegen.spec.Spec`.

Pipeline (DEC-008): :func:`codegen.html_tree.parse_html` → :func:`sections` cuts the page content into ``h3``/``h4``
sections → :func:`classify` tells types from methods by the docs' naming convention (``Message`` vs ``sendMessage``)
→ one parser per kind. Descriptions are plain text (DEC-009). Anything unexpected raises :class:`DocsParseError`
naming the section, so a docs change fails loudly instead of being guessed.
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import msgspec

from codegen.html_tree import Element, parse_html, text
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeDef, TypeName, TypeRef, encode
from codegen.type_expr import TypeParseError, parse_type

__all__ = [
    "DocsParseError",
    "Section",
    "classify",
    "parse_docs",
    "parse_header",
    "parse_method_section",
    "parse_methods",
    "parse_returns",
    "parse_type_section",
    "parse_types",
    "parse_values",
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
_METHOD_TABLE_HEADER = ["Parameter", "Type", "Required", "Description"]
_REQUIRED = {"Yes": True, "Optional": False}
_NO_PARAMETERS = "Requires no parameters"
"""The sentence of a method without a parameter table (``getMe``); a table-less method without it is a layout change."""
_NO_FIELDS = re.compile(r"\bholds no information\b", re.IGNORECASE)
"""The phrase of a type without fields (``ForumTopicClosed``, ``CallbackGame``)."""
_FIELDLESS_TYPES = frozenset({"InputFile"})
"""Types without a field table or the phrase: ``InputFile`` is the file upload itself."""

# Return-type sentences (DEC-010). A pattern must match a whole sentence; its ``type`` group (and ``other`` for the
# "Message, otherwise True" form) is a type expression handed to ``parse_type``.
_RETURN_TYPE = r"(?:Array of )*[A-Z][A-Za-z0-9]*"
_T = rf"(?P<type>{_RETURN_TYPE})"
_OBJ = r"(?: objects?)?"
_RETURN_PATTERNS = tuple(
    re.compile(pattern)
    for pattern in (
        # "Returns True on success." / "Returns an Array of Update objects." / "Returns a Gifts object."
        rf"Returns (?:an? )?{_T}{_OBJ}(?: on success)?\.",
        # "Returns the uploaded File on success." / "Returns the MessageId of the sent message on success."
        rf"Returns the (?:[a-z]+ )?{_T}(?: of the sent message)? on success\.",
        # "Returns the new invite link as a ChatInviteLink object." / "Returns the token as String on success." /
        # "Returns information about the bot in the form of a BotFullInfo object."
        rf"Returns (?:the|information about the) [a-z ]+? (?:as|in the form of) (?:an? )?{_T}{_OBJ}"
        r"(?: on success)?\.",
        # "On success, the sent Message is returned." / "On success, an Array of MessageId of the sent messages is
        # returned." / "On success, an Array of Message objects that were sent is returned."
        rf"On success, (?:an? |the (?:[a-z]+ )?)?{_T}{_OBJ}(?: of the sent messages| that were sent)? is returned\.",
        # "On success, returns a WebhookInfo object."
        rf"On success, returns (?:an? )?{_T}{_OBJ}\.",
        # "On success, if the edited message is not an inline message, the edited Message is returned; otherwise,
        # True is returned."
        rf"On success, if the (?:edited )?message is not an inline message, the (?:edited )?{_T} is returned; "
        rf"otherwise, (?P<other>{_RETURN_TYPE}) is returned\.",
    )
)
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_MENTIONS_RETURN = re.compile(r"\breturn", re.IGNORECASE)

# Value lists of String fields and parameters (DEC-013). A list is quoted values (“x” or "x"), each optionally
# followed by an explanation — `(…)` or `for …` / `if …` / `to …` up to the next value — joined by `, `, `or`, `and`.
_QUOTED = re.compile(r"“([^“”]+)”|\"([^\"]+)\"")
_ITEM = r"(?:“[^“”]+”|\"[^\"]+\")(?: \([^()“”\"]*\)| (?:for|if|to) [^“”\"]+?)?"
_LIST = rf"(?P<list>{_ITEM}(?:(?:, or |, and | or | and |, ){_ITEM})*)"
_DEFAULTS = r"(?:, defaults to “[^“”]+”)?"
_VALUE_PATTERNS = tuple(
    re.compile(pattern)
    for pattern in (
        # "Type of the chat, can be either “private”, “group”, “supergroup” or “channel”" / "Currently, can be …" /
        # "Currently, it can be one of …" / "Must be one of “danger” (red), …" / "Poll type, currently can be …" /
        # "Must be either “approve” to allow …, or “queue” to leave …"
        rf"(?:[^“”\"]+?[,;] )?(?:[Cc]urrently,? )?(?:it )?(?:[Cc]an|[Mm]ust) be (?:either |one of )?{_LIST}\.?",
        # "One of “forehead”, …" / "…, one of “passport”, …" / "Currently, one of “XTR” for …" /
        # "Type of the sticker, currently one of …" / "Currently, either “upgrade” for …" / "…, either “a” or “b”"
        rf"(?:[^“”\"]+?[,;] )?(?:[Cc]urrently,? )?(?:[Oo]ne of|either) {_LIST}\.?",
        # "Type of stickers in the set, pass “regular”, “mask”, or “custom_emoji”."
        rf"[^“”\"]+?, pass {_LIST}\.?",
        # "MIME type of the content of the video URL, “text/html” or “video/mp4”" / "Poll type, “quiz” or “regular”,
        # defaults to “regular”" — a bare list after a prefix without commas.
        rf"[^“”\",;.]+, {_LIST}{_DEFAULTS}\.?",
        # "Currently, always “XTR”." / "Type of the chat member status, always “creator”" — exactly one value.
        r"(?:[^“”\"]+?, )?(?:[Cc]urrently, )?always (?P<always>“[^“”]+”)\.?",
    )
)
# A union member's tag: the whole description is "<what>, always “x”" or "<what>, must be x" (DEC-013).
_TAG = re.compile(r"[^“”\",;.]+, (?:always “(?P<quoted>[a-z][a-z0-9_]*)”|must be (?P<bare>[a-z][a-z0-9_]*))")
_EXAMPLE = re.compile(r"\b(?:for example|e\.g\.)", re.IGNORECASE)
_TAG_NAMES = ("type", "status", "source")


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
    chapter_title: str = ""
    """Title of the enclosing ``h3`` chapter (its own title for an ``h3``): the ``section`` of a type or method."""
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
    chapter = chapter_title = ""
    closed = True
    for element in _content(root).elements:
        if element.tag in ("h3", "h4"):
            anchor = element.find("a", **{"class": "anchor"})
            name = anchor.attrs.get("name", "") if anchor is not None else ""
            level = int(element.tag[1])
            title = text(element)
            if level == 3:
                chapter, chapter_title = name, title
            result.append(Section(level=level, anchor=name, title=title, chapter=chapter, chapter_title=chapter_title))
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


def parse_values(description: str, owner: str) -> tuple[str, ...]:
    """The closed list of values stated in a ``String`` field or parameter description (DEC-013), or ``()``.

    A description that is exactly a tag (``Scope type, must be default``) gives that one value. Otherwise the text is
    split into sentences and a sentence must fully match one of the known list phrasings; sentences giving examples
    (``for example``, ``e.g.``) never count. A list needs at least two values, except after ``always``. Several
    matching sentences raise :class:`DocsParseError` naming ``owner`` (``Chat.type``).
    """
    tag = _TAG.fullmatch(description)
    if tag is not None:
        return (tag.group("quoted") or tag.group("bare"),)
    found: list[tuple[str, tuple[str, ...]]] = []
    for sentence in _SENTENCE_END.split(description):
        if _EXAMPLE.search(sentence):
            continue
        for pattern in _VALUE_PATTERNS:
            match = pattern.fullmatch(sentence)
            if match is None:
                continue
            groups = match.groupdict()
            listed = groups.get("list") or groups["always"]
            values = tuple(a or b for a, b in _QUOTED.findall(listed))
            if len(values) >= 2 or groups.get("always"):
                found.append((sentence, values))
                break
    if len(found) > 1:
        raise DocsParseError(f"several value-list sentences in {owner!r}: {[s for s, _ in found]}")
    return found[0][1] if found else ()


def _values(name: str, type_ref: TypeRef, description: str, section: Section) -> tuple[str, ...]:
    if type_ref != Primitive(name="String"):
        return ()
    return parse_values(description, f"{section.title}.{name}")


def _field(cells: list[Element], section: Section) -> Field:
    name, type_text, description = (text(cell) for cell in cells)
    try:
        type_ref = parse_type(type_text)
    except TypeParseError as error:
        raise DocsParseError(f"field {name!r} of {section.title!r}: {error}") from error
    optional = _OPTIONAL.match(description)
    if optional:
        description = description[optional.end() :]
    return Field(
        name=name,
        type=type_ref,
        required=optional is None,
        description=description,
        values=_values(name, type_ref, description, section),
    )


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
    from a list of links when the type is abstract (``ChatMember``), or neither (``InputFile``, ``CallbackGame``):
    then the description must say it "holds no information" (or the type is ``InputFile``), else a missing table is
    a layout change and raises :class:`DocsParseError`.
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
    if not tables and not member_lists and section.title not in _FIELDLESS_TYPES and not _NO_FIELDS.search(description):
        raise DocsParseError(
            f"type {section.title!r} has no field table, no list of subtypes and no 'holds no information' sentence"
        )
    return TypeDef(
        name=section.title,
        description=description,
        fields=fields,
        members=members,
        section=section.chapter_title,
    )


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
    by_name = {t.name: t for t in types}
    types = tuple(
        msgspec.structs.replace(t, discriminator=_discriminator(t, by_name)) if t.members else t for t in types
    )
    tags: dict[str, tuple[str, str | None]] = {}
    for union in types:
        for member in union.members if union.discriminator is not None else ():
            seen = tags.setdefault(member, (union.name, union.discriminator))
            if seen[1] != union.discriminator:
                raise DocsParseError(
                    f"type {member!r} is tagged by {seen[1]!r} in {seen[0]!r} but by {union.discriminator!r} "
                    f"in {union.name!r}"
                )
    return types


def _tag_fields(type_def: TypeDef) -> list[str]:
    """Names of the fields of ``type_def`` whose whole description is a tag (``<what>, always “x”``)."""
    return [f.name for f in type_def.fields if f.type == Primitive(name="String") and _TAG.fullmatch(f.description)]


def _discriminator(union: TypeDef, by_name: dict[str, TypeDef]) -> str | None:
    """The tag field shared by every member of ``union`` (DEC-013), or ``None`` if no member has a tag field.

    Raises if only some members have one, if they disagree on it, or if a member of an untagged union has a field
    named like a tag (``type``/``status``/``source``) in a phrasing this parser does not know.
    """
    candidates = {member: _tag_fields(by_name[member]) for member in union.members}
    if not any(candidates.values()):
        for member in union.members:
            for f in by_name[member].fields:
                if f.name in _TAG_NAMES:
                    raise DocsParseError(
                        f"member {member!r} of {union.name!r}: unknown tag phrasing in field {f.name!r}: "
                        f"{f.description!r}"
                    )
        return None
    common = set.intersection(*(set(names) for names in candidates.values()))
    if len(common) > 1:
        raise DocsParseError(f"members of {union.name!r} share several tag fields {sorted(common)}")
    if common:
        return common.pop()
    # The first tagged member (docs order) sets the expected field; name the first member without it.
    expected = next(names for names in candidates.values() if names)[0]
    member = next(member for member, names in candidates.items() if expected not in names)
    field_def = next((f for f in by_name[member].fields if f.name == expected), None)
    detail = f"{expected!r} reads {field_def.description!r}" if field_def else f"no {expected!r} field"
    raise DocsParseError(f"member {member!r} of {union.name!r}: unknown tag phrasing, {detail}")


def parse_returns(description: str, method: str) -> TypeRef:
    """The return type stated in a method description (DEC-010).

    The description is split into sentences; exactly one must match one of the known return phrasings as a whole
    sentence. Zero or several matches raise :class:`DocsParseError` naming the method and its "return" sentences.
    """
    found: list[tuple[str, TypeRef]] = []
    for sentence in _SENTENCE_END.split(description):
        for pattern in _RETURN_PATTERNS:
            match = pattern.fullmatch(sentence)
            if match is None:
                continue
            expression = match.group("type")
            if (other := match.groupdict().get("other")) is not None:
                expression = f"{expression} or {other}"
            found.append((sentence, parse_type(expression)))  # the patterns only capture valid expressions
            break
    if len(found) == 1:
        return found[0][1]
    if not found:
        candidates = [s for s in _SENTENCE_END.split(description) if _MENTIONS_RETURN.search(s)]
        raise DocsParseError(f"no known return-type sentence in method {method!r}; sentences: {candidates}")
    raise DocsParseError(f"several return-type sentences in method {method!r}: {[s for s, _ in found]}")


def _parameter(cells: list[Element], section: Section) -> Field:
    name, type_text, required_text, description = (text(cell) for cell in cells)
    try:
        type_ref = parse_type(type_text)
    except TypeParseError as error:
        raise DocsParseError(f"parameter {name!r} of {section.title!r}: {error}") from error
    if required_text not in _REQUIRED:
        raise DocsParseError(
            f"parameter {name!r} of {section.title!r} has Required {required_text!r}, expected 'Yes' or 'Optional'"
        )
    return Field(
        name=name,
        type=type_ref,
        required=_REQUIRED[required_text],
        description=description,
        values=_values(name, type_ref, description, section),
    )


def parse_method_section(section: Section) -> Method:
    """A :class:`Method` from a method section: parameters from its ``Parameter/Type/Required/Description`` table
    (none when there is no table and the text says "Requires no parameters", e.g. ``getMe``; a table-less method
    without that sentence raises :class:`DocsParseError`) and the return type from the description prose.
    """
    tables = [block for block in section.blocks if block.tag == "table"]
    if len(tables) > 1:
        raise DocsParseError(f"method {section.title!r} has {len(tables)} tables")
    parameters: tuple[Field, ...] = ()
    if tables:
        header, rows = _table_rows(tables[0], section)
        if header != _METHOD_TABLE_HEADER:
            raise DocsParseError(f"method {section.title!r} has table header {header}, expected {_METHOD_TABLE_HEADER}")
        parameters = tuple(_parameter(row, section) for row in rows)
    description = _description([block for block in section.blocks if block.tag != "table"])
    if not tables and _NO_PARAMETERS not in description:
        raise DocsParseError(f"method {section.title!r} has no parameter table and no {_NO_PARAMETERS!r} sentence")
    returns = parse_returns(description, section.title)
    return Method(
        name=section.title,
        description=description,
        parameters=parameters,
        returns=returns,
        section=section.chapter_title,
    )


def _type_names(ref: TypeRef) -> list[str]:
    if isinstance(ref, TypeName):
        return [ref.name]
    if isinstance(ref, ArrayOf):
        return _type_names(ref.item)
    if isinstance(ref, OneOf):
        return [name for option in ref.options for name in _type_names(option)]
    return []


def parse_methods(all_sections: list[Section], known_types: set[str] | None = None) -> tuple[Method, ...]:
    """Every method section in docs order; raises if a name repeats or, when ``known_types`` is given, a return
    type names an undocumented type (a sign the return sentence was misread).
    """
    methods = tuple(parse_method_section(s) for s in all_sections if classify(s) == "method")
    names = [m.name for m in methods]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise DocsParseError(f"methods documented more than once: {duplicates}")
    if known_types is not None:
        for method in methods:
            unknown = [name for name in _type_names(method.returns) if name not in known_types]
            if unknown:
                raise DocsParseError(f"method {method.name!r} returns undocumented types {unknown}")
    return methods


def parse_docs(html: str) -> Spec:
    """Parse the whole docs page: header, types and methods."""
    all_sections = sections(parse_html(html))
    version, release_date = parse_header(all_sections)
    types = parse_types(all_sections)
    methods = parse_methods(all_sections, {t.name for t in types})
    return Spec(version=version, release_date=release_date, types=types, methods=methods)


def render_spec(html: bytes) -> bytes:
    """The canonical ``bot_api.json`` bytes for a recorded docs page (UTF-8, LF, trailing newline)."""
    return encode(parse_docs(html.decode("utf-8")))


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.parser --html <file> --out <file>``; bytes are written as is, so no CRLF on Windows."""
    cli = argparse.ArgumentParser(prog="codegen.parser", description="Parse the Bot API docs into bot_api.json.")
    cli.add_argument("--html", type=Path, required=True, help="recorded docs page")
    cli.add_argument("--out", type=Path, required=True, help="spec file to write")
    args = cli.parse_args(argv)
    try:
        data = render_spec(args.html.read_bytes())
    except (OSError, UnicodeDecodeError, DocsParseError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
