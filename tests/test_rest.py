"""Docstrings to Markdown (DEC-139): ``codegen.rest.markdown``, the one conversion of ``llms-full.txt``'s one-line
descriptions and of the site's reference pages."""

from __future__ import annotations

import pytest
from codegen.rest import markdown


def link(name: str, role: bool) -> str | None:
    """A fake linker: ``Message`` (also by its module path) and ``send_message`` are entries; ``stop`` only as a
    role."""
    pages = {
        "Message": "types.md#Message",
        "tgforge.types.Message": "types.md#Message",
        "send_message": "#send_message",
    }
    if role and name == "stop":
        return "#stop"
    return pages.get(name)


@pytest.mark.parametrize(
    ("doc", "line"),
    [
        ("Send it. Then more.", "Send it."),
        ("Call it, e.g. a new one. More.", "Call it, e.g. a new one."),
        ("Use ``x.y`` and :meth:`stop` (DEC-046). More.", "Use `x.y` and `stop`."),
        ("The link::\n\n    code", "The link:"),
        ("One\nparagraph. Two.\n\nOther.", "One paragraph."),
        ("Keep ``a. b`` whole. Next.", "Keep `a. b` whole."),
        ("A :class:`~tgforge.types.Message` or :class:`tgforge.Bot`.", "A `Message` or `tgforge.Bot`."),
        ("One key (a user in a chat, DEC-068), returned.", "One key (a user in a chat), returned."),
        ("Retried (``flood_retries=``, DEC-085; not ``getUpdates``).", "Retried (`flood_retries=`; not `getUpdates`)."),
        ("The HTML tag <p>. More.", "The HTML tag &lt;p>."),
        ("Calls __init__ here.", "Calls \\_\\_init\\_\\_ here."),
    ],
)
def test_first_sentence(doc: str, line: str) -> None:
    assert markdown(doc, first_sentence=True) == line


@pytest.mark.parametrize(
    ("doc", "converted"),
    [
        ("One\nparagraph.\n\nTwo.", "One paragraph.\n\nTwo."),
        ("A ``literal`` and `code`.", "A `literal` and `code`."),
        ("A ``literal with ` inside``.", "A ``literal with ` inside``."),
        (":meth:`stop`, :class:`~tgforge.types.Message`.", "[`stop`](#stop), [`Message`](types.md#Message)."),
        (":attr:`Message.text` is not an entry.", "`Message.text` is not an entry."),
        ("``Message`` and ``send_message``.", "[`Message`](types.md#Message) and [`send_message`](#send_message)."),
        ("``stop`` is a literal.", "`stop` is a literal."),
        (
            "Docs: https://core.telegram.org/bots/api#sendmessage.",
            "Docs: <https://core.telegram.org/bots/api#sendmessage>.",
        ),
        ("Kept (DEC-001) out, (a, DEC-002, DEC-003) too.", "Kept out, (a) too."),
        (
            "No *emphasis*, _this_ or snake_case [x](y) {: #id} <b> &amp; a\\b.",
            "No \\*emphasis\\*, \\_this\\_ or snake_case \\[x\\](y) \\{: #id\\} &lt;b> &amp;amp; a\\\\b.",
        ),
        (
            "# not a heading\n\n> not a quote\n\n1. not a list",
            "\\# not a heading\n\n\\> not a quote\n\n1\\. not a list",
        ),
        (
            "Parameters:\n- text: The text,\n  on two lines\n- chat_id: Optional. ``int``\n\nAfter.",
            "Parameters:\n\n- `text`: The text, on two lines\n- `chat_id`: Optional. `int`\n\nAfter.",
        ),
        ("- A plain item: not a name\n- ``x``: a literal", "- A plain item: not a name\n- `x`: a literal"),
        (
            "Send it.\n\nExample::\n\n    bot.send_message(text='hi')\n\n    if x:\n        y()\n\nAfter.",
            "Send it.\n\nExample:\n\n```python\nbot.send_message(text='hi')\n\nif x:\n    y()\n```\n\nAfter.",
        ),
        ("Like this::\n\n    x = 1", "Like this:\n\n```python\nx = 1\n```"),
        ("Like this ::\n\n    x = 1", "Like this\n\n```python\nx = 1\n```"),
        ("A shell line::\n\n    $ uv run bot", "A shell line:\n\n```text\n$ uv run bot\n```"),
        ("::\n\n    x = 1", "```python\nx = 1\n```"),
    ],
)
def test_markdown(doc: str, converted: str) -> None:
    assert markdown(doc, link=link) == converted


def test_without_a_linker_roles_and_literals_are_code() -> None:
    assert markdown(":meth:`stop` and ``Message``") == "`stop` and `Message`"


def test_without_escaping_plain_text_stays_as_written() -> None:
    assert markdown("The HTML tag <p> and *x*. More.", first_sentence=True, escape=False) == "The HTML tag <p> and *x*."


def test_a_dunder_renders_without_emphasis() -> None:
    renderer = pytest.importorskip("markdown", reason="Python-Markdown comes with the docs group")
    html = renderer.markdown(markdown("Calls __init__ here, and _this_ too, snake_case kept."))
    assert "<em>" not in html and "<strong>" not in html
    assert "__init__" in html and "snake_case" in html
