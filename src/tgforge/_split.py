"""Splitting a long text into parts Telegram accepts (DEC-088, DEC-105). Internal: pure functions, no I/O.

A part's length is measured as Telegram measures it: in UTF-16 code units of the text after entity parsing (the
visible text, never the HTML markup). Each part is cut at the last paragraph break that fits, else the last sentence
end, else the last space between words (never a non-breaking one), else between two characters (moved back so as
not to cut inside an emoji or a letter with its combining marks, :func:`_inside_cluster`), taking a break only
if it falls in the last half of the part when any break does (the fill floor); a word or character cut ends the part
with ``...`` and starts the next one with ``...`` (both counted in the limit). The whitespace at a cut is dropped.

- :func:`split_text` splits plain text;
- :func:`split_html` splits ``parse_mode="HTML"`` markup: tags open at a cut are closed at the end of the part and
  reopened (with their attributes) at the start of the next one, and the markup is rendered again from the parsed
  text, so no tag or character reference is ever cut;
- :func:`split_entities` splits a text with ``entities=``: each entity is clipped to the parts it covers and its
  offset made relative to the part.

A text that fits is returned unchanged as the only part.
"""

from __future__ import annotations

import re
import unicodedata
from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass

import msgspec

from tgforge._checks import is_int
from tgforge.types import MessageEntity

__all__ = ["MARKER", "MIN_LIMIT", "split_entities", "split_html", "split_text", "utf16_length"]

MARKER = "..."
"""Ends a part cut inside a sentence (at a word or a character) and starts the next one."""

MIN_LIMIT = 2 * len(MARKER) + 2
"""The smallest limit that always leaves room for one character (an astral one is two UTF-16 units) and both markers."""

_MARKER_LENGTH = len(MARKER)
# Whitespace a part may be cut at: any but the non-breaking spaces U+00A0, U+2007 and U+202F.
_WHITESPACE = re.compile("[^\\S   ]+")
_SENTENCE_ENDS = frozenset(".!?…。！？")
_CLOSERS = frozenset("\"')]»”’")

# A tag Telegram's HTML parser takes (`<b>`, `</b>`, `<a href="…">`, `<blockquote expandable>`) or a character
# reference it decodes: every numerical one and the four named ones of the Bot API docs. Anything else is text.
_HTML_TOKEN = re.compile(
    r"<(?P<slash>/?)(?P<name>[a-zA-Z][a-zA-Z0-9-]*)(?:\s(?:[^>\"']|\"[^\"]*\"|'[^']*')*)?>"
    r"|&(?:#(?P<decimal>[0-9]+)|#[xX](?P<hex>[0-9a-fA-F]+)|(?P<named>amp|lt|gt|quot));"
)
_NAMED_REFERENCES = {"amp": "&", "lt": "<", "gt": ">", "quot": '"'}

_ZWJ = "\u200d"


def _is_regional_indicator(char: str) -> bool:
    return "\U0001f1e6" <= char <= "\U0001f1ff"


def _inside_cluster(text: str, index: int, start: int) -> bool:
    """A cut before ``text[index]`` would fall inside a grapheme cluster (an emoji sequence, a letter and its marks).

    A simplified rule of the standard library only (DEC-167): never before a combining mark (category ``M*``), a
    variation selector, a skin-tone modifier, a ZWJ or a tag character, never after a ZWJ, and never between the two
    regional indicators of a flag. Regional indicators are counted back only to ``start`` (the part's start, already
    a cluster boundary), so a long run of flags stays linear.
    """
    char, previous = text[index], text[index - 1]
    if previous == _ZWJ or char == _ZWJ:
        return True
    if unicodedata.category(char).startswith("M") or "\ufe00" <= char <= "\ufe0f":
        return True
    if "\U0001f3fb" <= char <= "\U0001f3ff" or "\U000e0020" <= char <= "\U000e007f":
        return True
    if _is_regional_indicator(char) and _is_regional_indicator(previous):
        # Regional indicators pair from a boundary: the cut is inside a flag after an odd count since ``start``.
        run = 0
        while index - run - 1 >= start and _is_regional_indicator(text[index - run - 1]):
            run += 1
        return run % 2 == 1
    return False


def utf16_length(text: str) -> int:
    """The length of ``text`` in UTF-16 code units, the unit of Telegram's limits and entity offsets."""
    return len(text) + sum(1 for char in text if ord(char) > 0xFFFF)


@dataclass(frozen=True, slots=True)
class _Part:
    start: int
    """Code point index of the part's first character in the visible text."""
    end: int
    """Code point index just past the part's last character."""
    lead: bool
    """The part starts with :data:`MARKER` (the previous cut was at a word or a character)."""
    trail: bool
    """The part ends with :data:`MARKER` (this cut is at a word or a character)."""


def _check_limit(limit: int) -> None:
    if not is_int(limit):
        raise TypeError(f"limit must be an int, not {type(limit).__name__}")
    if limit < MIN_LIMIT:
        raise ValueError(f"limit must be at least {MIN_LIMIT}, got {limit}")


def _prefix(text: str) -> list[int]:
    """``prefix[i]`` is the UTF-16 length of ``text[:i]``."""
    prefix = [0] * (len(text) + 1)
    total = 0
    for index, char in enumerate(text):
        total += 2 if ord(char) > 0xFFFF else 1
        prefix[index + 1] = total
    return prefix


def _is_sentence_end(text: str, position: int) -> bool:
    """A sentence ends just before ``position``: at ``.``, ``!``, ``?`` or ``…``, maybe followed by closing quotes."""
    index = position - 1
    while index >= 0 and text[index] in _CLOSERS:
        index -= 1
    return index >= 0 and text[index] in _SENTENCE_ENDS


def _ends_sentence(text: str, run: tuple[int, int]) -> bool:
    """The whitespace ``run`` (start, end) holds a line break or follows the end of a sentence."""
    return "\n" in text[run[0] : run[1]] or _is_sentence_end(text, run[0])


def _plan(text: str, limit: int) -> list[_Part]:
    """Where to cut ``text`` (the visible text) so that every part, markers included, is at most ``limit`` long."""
    prefix = _prefix(text)
    runs = [(match.start(), match.end()) for match in _WHITESPACE.finditer(text)]
    run_starts = [start for start, _ in runs]
    size = len(text)
    parts: list[_Part] = []
    position, lead = 0, False
    while position < size:
        budget = limit - (_MARKER_LENGTH if lead else 0)
        if prefix[size] - prefix[position] <= budget:
            parts.append(_Part(position, size, lead, False))
            break
        # The last index the part may end at; a whitespace run starting there or earlier is a candidate cut.
        fits = bisect_right(prefix, prefix[position] + budget) - 1
        first = bisect_right(run_starts, position)
        candidates = runs[first : bisect_right(run_starts, fits)]
        paragraph = next((run for run in reversed(candidates) if text.count("\n", *run) >= 2), None)
        sentence = next((run for run in reversed(candidates) if _ends_sentence(text, run)), None)
        fits = bisect_right(prefix, prefix[position] + budget - _MARKER_LENGTH) - 1
        words = runs[first : bisect_right(run_starts, fits)]
        word = words[-1] if words else None
        breaks = ((paragraph, False), (sentence, False), (word, True))
        # Fill floor (DEC-105): a break in the last half of the window wins by kind; with none there, any break does.
        late = [(run, trail) for run, trail in breaks if run and 2 * (prefix[run[0]] - prefix[position]) >= budget]
        cut = next(iter(late), None) or next(((run, trail) for run, trail in breaks if run), None)
        if cut is not None:
            (start, end), trail = cut
            parts.append(_Part(position, start, lead, trail))
            position, lead = end, trail
            continue
        if fits <= position:  # pragma: no cover - MIN_LIMIT always leaves room for one character
            raise ValueError(f"limit {limit} leaves no room for a character")
        # Back to the start of the cluster; one longer than the part is still cut (it cannot fit).
        cut_at = fits
        while cut_at > position and _inside_cluster(text, cut_at, position):
            cut_at -= 1
        if cut_at > position:
            fits = cut_at
        parts.append(_Part(position, fits, lead, True))
        position, lead = fits, True
    return parts


def _with_markers(part: _Part, body: str) -> str:
    return (MARKER if part.lead else "") + body + (MARKER if part.trail else "")


def split_text(text: str, limit: int) -> list[str]:
    """``text`` (plain, no parse mode) cut into parts of at most ``limit`` UTF-16 code units."""
    _check_limit(limit)
    if utf16_length(text) <= limit:
        return [text]
    return [_with_markers(part, text[part.start : part.end]) for part in _plan(text, limit)]


def split_entities(text: str, entities: Sequence[MessageEntity], limit: int) -> list[tuple[str, list[MessageEntity]]]:
    """``text`` with its ``entities`` cut into parts of at most ``limit`` UTF-16 code units.

    Each part comes with the entities that cover some of it, clipped to the part and with offsets counted from the
    part's start (after a leading :data:`MARKER`); an entity spanning a cut appears in both parts.
    """
    _check_limit(limit)
    if utf16_length(text) <= limit:
        return [(text, list(entities))]
    prefix = _prefix(text)
    result: list[tuple[str, list[MessageEntity]]] = []
    for part in _plan(text, limit):
        low, high = prefix[part.start], prefix[part.end]
        shift = _MARKER_LENGTH if part.lead else 0
        clipped: list[MessageEntity] = []
        for entity in entities:
            start, end = max(entity.offset, low), min(entity.offset + entity.length, high)
            if start < end:
                clipped.append(msgspec.structs.replace(entity, offset=start - low + shift, length=end - start))
        result.append((_with_markers(part, text[part.start : part.end]), clipped))
    return result


@dataclass(slots=True)
class _Tag:
    index: int
    """Order of the opening tag in the markup: of two tags covering the same text, the first is the outer one."""
    name: str
    opening: str
    """The opening tag as written, attributes included, reused when the tag is reopened."""
    start: int
    end: int = -1


def _parse_html(markup: str) -> tuple[str, list[_Tag]]:
    """The visible text of ``markup`` and its tags as ranges of code point indices; unbalanced tags are a ValueError."""
    pieces: list[str] = []
    length = 0
    tags: list[_Tag] = []
    stack: list[_Tag] = []
    previous = 0
    for match in _HTML_TOKEN.finditer(markup):
        literal = markup[previous : match.start()]
        pieces.append(literal)
        length += len(literal)
        previous = match.end()
        name = match.group("name")
        if name is not None:
            name = name.lower()
            if not match.group("slash"):
                tag = _Tag(len(tags), name, match.group(0), length)
                tags.append(tag)
                stack.append(tag)
            elif not stack or stack[-1].name != name:
                raise ValueError(f"unmatched closing tag </{name}> at position {match.start()} of the HTML text")
            else:
                stack.pop().end = length
            continue
        if match.group("named") is not None:
            char = _NAMED_REFERENCES[match.group("named")]
        else:
            decimal = match.group("decimal")
            code = int(decimal) if decimal is not None else int(match.group("hex"), 16)
            if code > 0x10FFFF or 0xD800 <= code <= 0xDFFF:
                raise ValueError(f"invalid character reference {match.group(0)} in the HTML text")
            char = chr(code)
        pieces.append(char)
        length += 1
    pieces.append(markup[previous:])
    if stack:
        raise ValueError(f"tag <{stack[-1].name}> is never closed in the HTML text")
    return "".join(pieces), tags


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _render(text: str, tags: list[_Tag], start: int, end: int) -> str:
    """``text[start:end]`` as HTML, with every tag covering some of it clipped to it (outer tags outside)."""
    clipped = [(max(tag.start, start), min(tag.end, end), tag) for tag in tags]
    clipped = [item for item in clipped if item[0] < item[1]]
    boundaries = sorted({start, end, *(item[0] for item in clipped), *(item[1] for item in clipped)})
    pieces: list[str] = []
    for here, following in zip(boundaries, [*boundaries[1:], end], strict=True):
        closing = sorted((item for item in clipped if item[1] == here), key=lambda item: (-item[0], -item[2].index))
        pieces.extend(f"</{item[2].name}>" for item in closing)
        opening = sorted((item for item in clipped if item[0] == here), key=lambda item: (-item[1], item[2].index))
        pieces.extend(item[2].opening for item in opening)
        pieces.append(_escape(text[here:following]))
    return "".join(pieces)


def split_html(markup: str, limit: int) -> list[str]:
    """``parse_mode="HTML"`` ``markup`` cut into parts whose visible text is at most ``limit`` UTF-16 code units.

    Each part is valid HTML on its own: tags open at a cut are closed at its end and reopened at the start of the
    next part; the :data:`MARKER` of a word or character cut stays outside every tag. Parts are rendered again from
    the parsed text, so they escape exactly ``&``, ``<`` and ``>``, and a tag with no text in a part is left out.
    """
    _check_limit(limit)
    text, tags = _parse_html(markup)
    if utf16_length(text) <= limit:
        return [markup]
    return [_with_markers(part, _render(text, tags, part.start, part.end)) for part in _plan(text, limit)]
