"""Markup for ``parse_mode="HTML"`` with escaping (DEC-095)::

    from tgforge.utils import html

    text = html.join(["Hi, ", html.bold(name), "! Your order: ", html.code(order_id)])
    bot.send_message(text, chat_id=chat_id, parse_mode="HTML")

Every helper escapes the plain ``str`` it gets and returns :class:`Html`, a ``str`` subclass holding markup that the
helpers never escape again, so ``bold(italic("<x>"))`` escapes once and the result goes anywhere a ``str`` does. Text
is escaped the way the Bot API asks: ``&``, ``<`` and ``>`` become ``&amp;``, ``&lt;`` and ``&gt;``; an attribute value
(a URL, a language, an emoji id) also gets ``"`` as ``&quot;``. Nothing else is touched, so the length Telegram counts
after parsing is the length of the text.
"""

from __future__ import annotations

from collections.abc import Iterable

from tgforge._checks import is_instance, is_int

__all__ = [
    "Html",
    "blockquote",
    "bold",
    "code",
    "custom_emoji",
    "escape",
    "italic",
    "join",
    "link",
    "mention",
    "pre",
    "spoiler",
    "strikethrough",
    "underline",
]


class Html(str):
    """A ``str`` holding Telegram HTML markup: the helpers of this module pass it through without escaping it again.

    ``Html("<b>x</b>")`` marks text you wrote yourself as markup. Ordinary ``str`` operations (``+``, ``.format``, an
    f-string) return a plain ``str``; build combined markup with :func:`join` to keep it ``Html``.
    """

    __slots__ = ()

    def __repr__(self) -> str:
        return f"Html({str.__repr__(self)})"


def escape(text: str) -> Html:
    """``text`` with ``&``, ``<`` and ``>`` replaced by ``&amp;``, ``&lt;`` and ``&gt;``; an :class:`Html` unchanged."""
    if isinstance(text, Html):
        return text
    if not is_instance(text, str):
        raise TypeError(f"html helpers take text as a str, not {type(text).__name__}; convert it with str() first")
    return Html(text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _attribute(value: str) -> str:
    """An attribute value for ``"…"``: escaped like text, plus ``"`` as ``&quot;`` (an ``Html`` value too)."""
    if not is_instance(value, str):
        raise TypeError(f"html helpers take attribute values as a str, not {type(value).__name__}; use str()")
    return str.__str__(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _wrap(tag: str, text: str, attributes: str = "") -> Html:
    return Html(f"<{tag}{attributes}>{escape(text)}</{tag}>")


def bold(text: str) -> Html:
    """``<b>text</b>``."""
    return _wrap("b", text)


def italic(text: str) -> Html:
    """``<i>text</i>``."""
    return _wrap("i", text)


def underline(text: str) -> Html:
    """``<u>text</u>``."""
    return _wrap("u", text)


def strikethrough(text: str) -> Html:
    """``<s>text</s>``."""
    return _wrap("s", text)


def spoiler(text: str) -> Html:
    """``<tg-spoiler>text</tg-spoiler>``."""
    return _wrap("tg-spoiler", text)


def code(text: str) -> Html:
    """``<code>text</code>``: inline fixed-width text (no language: the Bot API takes one only in :func:`pre`)."""
    return _wrap("code", text)


def pre(text: str, *, language: str | None = None) -> Html:
    """``<pre>text</pre>``, or ``<pre><code class="language-…">text</code></pre>`` with a ``language``."""
    if language is None:
        return _wrap("pre", text)
    attributes = ' class="language-' + _attribute(language) + '"'
    return Html(f"<pre>{_wrap('code', text, attributes)}</pre>")


def link(text: str, url: str) -> Html:
    """``<a href="url">text</a>``."""
    return _wrap("a", text, f' href="{_attribute(url)}"')


def mention(text: str, user_id: int) -> Html:
    """``<a href="tg://user?id=user_id">text</a>``: an inline mention of a user."""
    if not is_int(user_id):
        raise TypeError(f"user_id must be an int, not {type(user_id).__name__}")
    return _wrap("a", text, f' href="tg://user?id={int(user_id)}"')


def blockquote(text: str, *, expandable: bool = False) -> Html:
    """``<blockquote>text</blockquote>``, or ``<blockquote expandable>`` (collapsed until tapped)."""
    return _wrap("blockquote", text, " expandable" if expandable else "")


def custom_emoji(text: str, emoji_id: str) -> Html:
    """``<tg-emoji emoji-id="emoji_id">text</tg-emoji>``; ``text`` is the emoji shown where custom ones cannot be."""
    return _wrap("tg-emoji", text, f' emoji-id="{_attribute(emoji_id)}"')


def join(parts: Iterable[str], separator: str = "") -> Html:
    """The ``parts`` joined with ``separator``, each plain ``str`` escaped and each :class:`Html` kept as it is."""
    if isinstance(parts, str):
        raise TypeError("join() takes an iterable of parts, not a single str")
    return Html(escape(separator).join(escape(part) for part in parts))
