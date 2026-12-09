"""Docstrings to Markdown (DEC-139): the one conversion behind ``llms-full.txt`` and the site's reference pages.

The docstrings of tgforge are reST-flavoured plain text: double-backquoted literals, roles (``:meth:``, ``:class:``,
...), paragraphs, ``- name: text`` lists right under their label line (``Parameters:``, ``Filters (...):``), literal
blocks after a paragraph ending in ``::`` (``Example::``), bare URLs, and DEC references for the maintainers.
:func:`markdown` turns a whole docstring into Markdown blocks (``first_sentence=True``: only the first sentence of
its first paragraph, on one line, what ``llms-full.txt`` shows). :func:`prose` converts the docstrings of the
examples, which are Markdown: left as written, an indented block as code.
"""

from __future__ import annotations

import ast
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = ["markdown", "prose"]

_INLINE = re.compile(
    r"(?P<role>:\w+:`(?P<tilde>~)?(?P<target>[^`]+)`)"
    r"|``(?P<literal>.+?)``(?!`)"
    r"|`(?P<code>[^`]+)`"
    r"|(?P<url>https?://[^\s<>`]+[^\s<>`.,;:!?)'\"])"
)
_DEC_REFERENCE = re.compile(r" \(DEC-\d+(?:, DEC-\d+)*\)|,? DEC-\d+(?:, DEC-\d+)*(?=[);])")
_ABBREVIATIONS = ("e.g", "i.e", "etc")
_ITEM = re.compile(r"^- ")
_LEADING = re.compile(r"^(?:[#>+]|\d+(?=\. ))")
_NAMED_ITEM = re.compile(r"^(\w+): ")
_SPECIAL = re.compile(r"\\|\*|\[|\]|\{|\}|<|&(?=#?\w+;)|(?<![A-Za-z0-9])_|_(?![A-Za-z0-9])")
_ESCAPES = {"<": "&lt;", "&": "&amp;"}


def _block_start(text: str) -> str:
    """``text`` that cannot open a heading, a quote or a list when it starts a block (``#``, ``>``, ``+``, ``1.``)."""
    return _LEADING.sub(lambda match: match[0] + "\\" if match[0][0].isdigit() else "\\" + match[0], text)


def _code(text: str) -> str:
    """``text`` as a Markdown code span, fenced by more backticks than it holds in a row."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    padded = f" {text} " if text.startswith("`") or text.endswith("`") else text
    return f"{fence}{padded}{fence}"


def _escape(text: str, escape: bool = True) -> str:
    """Plain docstring text as Markdown that renders as written (no emphasis, HTML, links or attribute lists)."""
    if not escape:
        return text
    return _SPECIAL.sub(lambda match: _ESCAPES.get(match[0], "\\" + match[0]), text)


def _inline(text: str, link: Callable[[str, bool], str | None] | None, escape: bool = True) -> str:
    """One paragraph's text as Markdown: reST literals and roles as code spans (a role, or a literal naming an entry,
    as a link when ``link`` gives one), bare URLs as links, DEC references dropped, the rest escaped.

    ``link(name, is_role)`` gives the URL of the entry a name refers to, or ``None``.
    """
    text = _DEC_REFERENCE.sub("", text)
    parts: list[str] = []
    position = 0
    for match in _INLINE.finditer(text):
        parts.append(_escape(text[position : match.start()], escape))
        position = match.end()
        if match["url"]:
            parts.append(f"<{match['url']}>")
            continue
        if match["role"]:
            target = match["target"]
            shown = target.rpartition(".")[2] if match["tilde"] else target
            url = link(target, True) if link else None
        else:
            shown = match["literal"] or match["code"]
            url = link(shown, False) if link else None
        parts.append(f"[{_code(shown)}]({url})" if url else _code(shown))
    parts.append(_escape(text[position:], escape))
    return "".join(parts)


def _first_sentence(paragraph: str) -> str:
    """The first sentence of a converted paragraph: up to the first ``. `` outside code spans (not after ``e.g``)."""
    inside = False
    for index, char in enumerate(paragraph):
        if char == "`":
            inside = not inside
        elif not inside and paragraph.startswith(". ", index) and not paragraph[:index].endswith(_ABBREVIATIONS):
            return paragraph[: index + 1]
    return paragraph


def _literal(lines: list[str], *, python: bool) -> str:
    """An indented reST literal block as a fenced block: ``python`` for an example or code that parses."""
    indent = min(len(line) - len(line.lstrip()) for line in lines if line.strip())
    body = "\n".join(line[indent:] for line in lines).strip("\n")
    if not python:
        try:
            ast.parse(body)
        except SyntaxError:
            return f"```text\n{body}\n```"
    return f"```python\n{body}\n```"


def markdown(
    doc: str,
    *,
    link: Callable[[str, bool], str | None] | None = None,
    first_sentence: bool = False,
    escape: bool = True,
) -> str:
    """A docstring as Markdown.

    Paragraphs (their lines joined), ``- `` lists (an item's indented lines joined into it, a ``- name: text`` item's
    name as code), a paragraph ending in ``::`` as ``:`` (``Example::`` → ``Example:``) followed by its literal block
    as a fenced block (``python`` for ``Example::``), inline text by :func:`_inline`. With ``first_sentence``, only
    the first sentence of the first paragraph (a closing ``::`` as ``:``). The blocks are separated by a blank line,
    the items of a list are not. ``escape=False`` leaves plain text as written (``llms-full.txt`` is read raw).
    """
    lines = doc.strip("\n").splitlines()
    if first_sentence:
        paragraph = " ".join(line.strip() for line in "\n".join(lines).split("\n\n", 1)[0].splitlines())
        sentence = _first_sentence(_inline(paragraph, link, escape))
        return sentence[:-1] if sentence.endswith("::") else sentence
    blocks: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if _ITEM.match(line):
            items: list[str] = []
            while index < len(lines) and _ITEM.match(lines[index]):
                item = [lines[index][2:].strip()]
                index += 1
                while index < len(lines) and lines[index].startswith("  ") and lines[index].strip():
                    item.append(lines[index].strip())
                    index += 1
                text = " ".join(item)
                named = _NAMED_ITEM.match(text)
                converted = _inline(text[named.end() :] if named else text, link, escape)
                if named:
                    converted = f"{_code(named[1])}: {converted}"
                items.append(f"- {_block_start(converted)}")
            blocks.append("\n".join(items))
            continue
        indent = len(line) - len(line.lstrip())
        paragraph: list[str] = []
        while index < len(lines) and lines[index].strip() and not _ITEM.match(lines[index]):
            paragraph.append(lines[index].strip())
            index += 1
        text = " ".join(paragraph)
        literal = text.endswith("::")
        if literal:
            text = text[:-2].rstrip() if text == "::" or text.endswith(" ::") else text[:-1]
        if text:
            blocks.append(_block_start(_inline(text, link, escape)))
        if literal:
            block: list[str] = []
            while index < len(lines) and (
                not lines[index].strip() or len(lines[index]) - len(lines[index].lstrip()) > indent
            ):
                block.append(lines[index])
                index += 1
            if any(line.strip() for line in block):
                blocks.append(_literal(block, python=text == "Example:"))
    return "\n\n".join(blocks)


_MARKDOWN_ITEM = re.compile(r"^(?:[-*+]|\d+[.)]) ")
_KEPT_OR_URL = re.compile(
    r"(?P<kept>(`+).+?(?<!`)\2(?!`)|!?\[[^\]]*\]\([^)]*\)|<[^>\s]+>)"
    r"|(?P<url>https?://[^\s<>`]+[^\s<>`.,;:!?)'\"])"
)


def _markdown_paragraph(lines: list[str]) -> str:
    """A Markdown paragraph of an example's docstring as written: its lines joined, but every list item (``- ``,
    ``* ``, ``+ ``, ``1. ``) on a line of its own, and bare URLs (outside code spans, links and ``<…>``) as
    ``<url>``."""
    joined: list[str] = []
    for line in lines:
        if joined and not _MARKDOWN_ITEM.match(line.lstrip()):
            joined[-1] += " " + line.strip()
        else:
            joined.append(line.rstrip())
    text = "\n".join(joined)
    return _KEPT_OR_URL.sub(lambda match: match["kept"] or f"<{match['url']}>", text)


def prose(doc: str) -> str:
    """An example's module docstring as Markdown (DEC-139). The examples write it in Markdown, so it is left as written
    (links, emphasis, lists and code spans kept, nothing escaped): a paragraph's lines are joined (list items stay on
    their own lines), a bare URL becomes ``<url>``, and an indented block after a blank line is a fenced block
    (``python`` when it parses, else ``text``, as after ``::``)."""
    lines = doc.strip("\n").splitlines()
    blocks: list[str] = []
    index = 0
    while index < len(lines):
        if not lines[index].strip():
            index += 1
            continue
        block: list[str] = []
        if lines[index][:1].isspace():
            while index < len(lines) and (not lines[index].strip() or lines[index][:1].isspace()):
                block.append(lines[index])
                index += 1
            blocks.append(_literal(block, python=False))
        else:
            while index < len(lines) and lines[index].strip():
                block.append(lines[index])
                index += 1
            blocks.append(_markdown_paragraph(block))
    return "\n\n".join(blocks)
