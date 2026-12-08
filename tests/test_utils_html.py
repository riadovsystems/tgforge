"""``tgforge.utils.html`` (DEC-095): one helper per tag of the Bot API's HTML style, escaping once."""

from __future__ import annotations

import html as stdlib_html
import json
import re
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest
from conftest import RESPONSES, TOKEN, FakeUpload

from tgforge import Bot, InputFile
from tgforge.utils import html
from tgforge.utils.html import Html

DOCS = Path(__file__).parent / "fixtures" / "bot_api.html"

# (helper call, expected markup): every helper, with text that needs escaping.
CASES: list[tuple[Callable[[], Html], str]] = [
    (lambda: html.bold("a<b"), "<b>a&lt;b</b>"),
    (lambda: html.italic("a>b"), "<i>a&gt;b</i>"),
    (lambda: html.underline("a&b"), "<u>a&amp;b</u>"),
    (lambda: html.strikethrough("x"), "<s>x</s>"),
    (lambda: html.spoiler("x"), "<tg-spoiler>x</tg-spoiler>"),
    (lambda: html.code("if a < b:"), "<code>if a &lt; b:</code>"),
    (lambda: html.pre("a<b"), "<pre>a&lt;b</pre>"),
    (lambda: html.pre("a<b", language="python"), '<pre><code class="language-python">a&lt;b</code></pre>'),
    (lambda: html.link("x", "http://www.example.com/"), '<a href="http://www.example.com/">x</a>'),
    (lambda: html.mention("Ann", 123456789), '<a href="tg://user?id=123456789">Ann</a>'),
    (lambda: html.blockquote("q\nr"), "<blockquote>q\nr</blockquote>"),
    (lambda: html.blockquote("q", expandable=True), "<blockquote expandable>q</blockquote>"),
    (
        lambda: html.custom_emoji("\N{THUMBS UP SIGN}", "5368324170671202286"),
        '<tg-emoji emoji-id="5368324170671202286">\N{THUMBS UP SIGN}</tg-emoji>',
    ),
    (lambda: html.escape("<a & b>"), "&lt;a &amp; b&gt;"),
    (lambda: html.join(["a<", html.bold("b"), "c"], " & "), "a&lt; &amp; <b>b</b> &amp; c"),
]


@pytest.mark.parametrize(("call", "expected"), CASES)
def test_helper_output(call: Callable[[], Html], expected: str) -> None:
    result = call()
    assert type(result) is Html
    assert result == expected


def _docs_tags() -> set[str]:
    """The tag names of the "HTML style" list in the recorded Bot API docs."""
    page = DOCS.read_text(encoding="utf-8")
    section = page[page.index('name="html-style"') :]
    block = section[section.index("<pre><code>") : section.index("</code></pre>")]
    return set(re.findall(r"&lt;([a-z-]+)", block))


# Docs tag → the helper producing it, or the alias the helper uses instead (one helper per entity).
DOCS_TAGS = {
    "b": "bold",
    "strong": "bold",
    "i": "italic",
    "em": "italic",
    "u": "underline",
    "ins": "underline",
    "s": "strikethrough",
    "strike": "strikethrough",
    "del": "strikethrough",
    "span": "spoiler",
    "tg-spoiler": "spoiler",
    "a": "link, mention",
    "tg-emoji": "custom_emoji",
    "code": "code, pre",
    "pre": "pre",
    "blockquote": "blockquote",
}
NOT_COVERED = {"tg-time"}  # added to the docs after the stage 7 helper list (DEC-095): not a helper yet


def test_every_docs_tag_has_a_helper() -> None:
    assert _docs_tags() == set(DOCS_TAGS) | NOT_COVERED
    produced = {tag for call, _ in CASES for tag in re.findall(r"<([a-z-]+)", call())}
    # Each helper emits a tag the docs list; aliases (strong, em, …) map to the same helper.
    assert produced <= _docs_tags()
    for tag in produced:
        for name in DOCS_TAGS[tag].split(", "):
            assert name in html.__all__


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("<", "&lt;"),
        (">", "&gt;"),
        ("&", "&amp;"),
        ("&amp;", "&amp;amp;"),  # a plain str is text: an entity in it is shown literally
        ('"', '"'),  # quotes need no escaping in text: the length Telegram counts stays the text's
        ("'", "'"),
        ("plain тест \N{THUMBS UP SIGN}", "plain тест \N{THUMBS UP SIGN}"),
        ("", ""),
    ],
)
def test_escape(text: str, expected: str) -> None:
    assert html.escape(text) == expected
    assert stdlib_html.unescape(html.escape(text)) == text


@pytest.mark.parametrize(
    ("call", "expected"),
    [
        (
            lambda: html.link("x", 'http://e.com/?a=1&b="2"<>'),
            '<a href="http://e.com/?a=1&amp;b=&quot;2&quot;&lt;&gt;">x</a>',
        ),
        (
            lambda: html.pre("x", language='py" onclick="'),
            '<pre><code class="language-py&quot; onclick=&quot;">x</code></pre>',
        ),
        (lambda: html.custom_emoji("x", '1"2'), '<tg-emoji emoji-id="1&quot;2">x</tg-emoji>'),
        (lambda: html.link("x", Html('a"b')), '<a href="a&quot;b">x</a>'),  # an attribute is always escaped
    ],
)
def test_attribute_values_are_escaped_with_quotes(call: Callable[[], Html], expected: str) -> None:
    assert call() == expected


def test_nesting_escapes_once() -> None:
    assert html.bold(html.italic("<x>")) == "<b><i>&lt;x&gt;</i></b>"
    assert html.escape(html.escape("&")) == "&amp;"
    assert html.link(html.bold("a&b"), "u") == '<a href="u"><b>a&amp;b</b></a>'
    assert html.blockquote(html.join([html.bold("Q"), "\n", "a<b"])) == "<blockquote><b>Q</b>\na&lt;b</blockquote>"
    assert html.join([], ", ") == ""
    markup = Html("<b>mine</b>")
    assert html.italic(markup) == "<i><b>mine</b></i>"
    assert html.escape(markup) is markup


def test_html_is_a_str() -> None:
    value = html.bold("x")
    assert isinstance(value, str)
    assert repr(value) == "Html('<b>x</b>')"
    assert type(value + "y") is str  # plain str operations give plain str (documented)


@pytest.mark.parametrize(
    "call",
    [
        lambda: html.bold(1),  # type: ignore[arg-type]
        lambda: html.escape(None),  # type: ignore[arg-type]
        lambda: html.link("x", 1),  # type: ignore[arg-type]
        lambda: html.mention("x", "1"),  # type: ignore[arg-type]
        lambda: html.mention("x", True),
        lambda: html.join("abc"),
        lambda: html.join([1]),  # type: ignore[list-item]
    ],
)
def test_wrong_types_raise(call: Callable[[], object]) -> None:
    with pytest.raises(TypeError):
        call()


def test_html_is_sent_as_text() -> None:
    requests: list[httpx.Request] = []

    def fake(request: httpx.Request) -> httpx.Response:
        request.read()
        requests.append(request)
        answer = "send_message.json" if request.url.path.endswith("sendMessage") else "send_photo.json"
        body = (RESPONSES / answer).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    text = html.join(["Hi, ", html.bold("<Ann>")])
    with Bot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
        bot.send_message(text, chat_id=1, parse_mode="HTML")
        bot.send_photo(InputFile(b"img", filename="a.png"), chat_id=1, caption=html.italic("a&b"), parse_mode="HTML")
    assert json.loads(requests[0].content) == {"chat_id": 1, "text": "Hi, <b>&lt;Ann&gt;</b>", "parse_mode": "HTML"}
    upload = FakeUpload("send_photo.json")
    upload.requests.append(requests[1])
    assert upload.fields()["caption"] == "<i>a&amp;b</i>"
