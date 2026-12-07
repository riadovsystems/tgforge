"""A minimal HTML element tree on top of :mod:`html.parser`, enough for the Bot API docs page (DEC-008).

``parse_html`` builds :class:`Element` nodes (tag, attributes, children: elements and text strings). It is tolerant
the way the docs need: void elements (``br``, ``img``, ...) never take children, and an end tag closes the nearest
matching open element (stray end tags are ignored). ``text`` renders an element as plain text for descriptions.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from html.parser import HTMLParser

__all__ = ["Element", "parse_html", "text"]

_VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "wbr"})
_SPACE = re.compile(r"[ \t\r\n\f]+")


@dataclass(eq=False)
class Element:
    """An HTML element: lower-case ``tag``, ``attrs`` and ``children`` (elements and text, in document order)."""

    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list[Element | str] = field(default_factory=list)

    @property
    def elements(self) -> list[Element]:
        """Child elements, without text nodes."""
        return [child for child in self.children if isinstance(child, Element)]

    def iter(self, tag: str | None = None) -> Iterator[Element]:
        """This element and all descendants (depth-first, document order), optionally only those with ``tag``."""
        if tag is None or self.tag == tag:
            yield self
        for child in self.elements:
            yield from child.iter(tag)

    def find(self, tag: str, **attrs: str) -> Element | None:
        """The first descendant (or self) with ``tag`` and all of ``attrs``; ``None`` if there is none."""
        for element in self.iter(tag):
            if all(element.attrs.get(key) == value for key, value in attrs.items()):
                return element
        return None


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Element("#root")
        self._stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        element = Element(tag, {key: value or "" for key, value in attrs})
        self._stack[-1].children.append(element)
        if tag not in _VOID:
            self._stack.append(element)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._stack[-1].children.append(Element(tag, {key: value or "" for key, value in attrs}))

    def handle_endtag(self, tag: str) -> None:
        for depth in range(len(self._stack) - 1, 0, -1):
            if self._stack[depth].tag == tag:
                del self._stack[depth:]
                return

    def handle_data(self, data: str) -> None:
        self._stack[-1].children.append(data)


def parse_html(html: str) -> Element:
    """Parse ``html`` into a tree; the returned element is a synthetic ``#root`` holding the top-level nodes."""
    builder = _TreeBuilder()
    builder.feed(html)
    builder.close()
    return builder.root


def _inline(node: Element | str, out: list[str]) -> None:
    if isinstance(node, str):
        out.append(_SPACE.sub(" ", node))
    elif node.tag == "br":
        out.append("\n")
    elif node.tag == "img":
        if "emoji" in node.attrs.get("class", "").split():
            out.append(node.attrs.get("alt", ""))
    elif node.tag == "li":
        out.append("\n- ")
        for child in node.children:
            _inline(child, out)
        out.append("\n")
    elif node.tag in ("ul", "ol", "p", "blockquote", "pre", "table", "tr", "div"):
        out.append("\n")
        for child in node.children:
            _inline(child, out)
        out.append("\n")
    else:
        for child in node.children:
            _inline(child, out)


def text(node: Element | str) -> str:
    """Plain text of ``node`` (DEC-009): markup dropped, link and emphasis text kept, emoji
    images replaced by their ``alt`` (the emoji itself), other images dropped.

    Whitespace runs collapse to one space; ``br`` and block boundaries become line breaks; list items start with
    ``- ``. Each line is stripped and blank lines are removed, so the result has no leading or trailing whitespace.
    """
    out: list[str] = []
    _inline(node, out)
    lines = (line.strip() for line in "".join(out).split("\n"))
    return "\n".join(line for line in lines if line)
