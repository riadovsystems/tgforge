"""The internal long-text splitter ``tgforge._split`` (DEC-088, DEC-105)."""

from __future__ import annotations

import random
import re

import pytest

from tgforge._split import MARKER, MIN_LIMIT, split_entities, split_html, split_text, utf16_length
from tgforge.types import MessageEntity

EMOJI = "\U0001f600"  # two UTF-16 code units
LIMITS = [4096, 1024]


def visible(markup: str) -> str:
    """The text Telegram shows for ``markup`` (the splitter's own output: only ``&amp;``, ``&lt;``, ``&gt;``)."""
    text = re.sub(r"<[^>]*>", "", markup)
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&amp;", "&")


def unmark(part: str) -> str:
    part = part.removeprefix(MARKER)
    return part.removesuffix(MARKER)


def non_space(text: str) -> str:
    return re.sub(r"\s+", "", text)


def tag_stack_ok(markup: str) -> bool:
    stack: list[str] = []
    for slash, name in re.findall(r"<(/?)([a-zA-Z][a-zA-Z0-9-]*)[^>]*>", markup):
        if not slash:
            stack.append(name)
        elif not stack or stack.pop() != name:
            return False
    return not stack


# --- the cut levels -------------------------------------------------------------------------------------------------


def test_text_that_fits_is_returned_unchanged() -> None:
    assert split_text("short", 4096) == ["short"]
    assert split_text("x" * 4096, 4096) == ["x" * 4096]
    assert split_html("<b>a &amp; b</b>", 10) == ["<b>a &amp; b</b>"]


@pytest.mark.parametrize("limit", LIMITS)
def test_paragraph_cut(limit: int) -> None:
    first = ("Sentence one. " * (limit // 20)).strip()
    second = "Second paragraph. Still second."
    parts = split_text(f"{first}\n\n{second} {'More text. ' * (limit // 20)}".strip(), limit)
    assert parts[0] == first
    assert parts[1].startswith(second)
    assert all(not part.startswith(MARKER) for part in parts)


@pytest.mark.parametrize("limit", LIMITS)
def test_sentence_cut_when_no_paragraph_fits(limit: int) -> None:
    sentence = "This is a sentence, with words! "
    text = sentence * (2 * limit // len(sentence))
    parts = split_text(text.strip(), limit)
    assert len(parts) >= 2
    for part in parts:
        assert part.endswith("!")
        assert MARKER not in part
        assert utf16_length(part) <= limit


def test_sentence_ends_with_closing_quote_and_line_breaks() -> None:
    assert split_text('He said "stop." And left', 16) == ['He said "stop."', "And left"]
    assert split_text("line one\nline two", 12) == ["line one", "line two"]


def test_paragraph_in_the_last_half_is_preferred_over_a_later_sentence() -> None:
    assert split_text("One two three.\n\nFour. Five. Six.", 20) == ["One two three.", "Four. Five. Six."]


def test_fill_floor_skips_an_early_paragraph_break() -> None:
    sentences = "This is a sentence. " * 400
    parts = split_text("Title\n\n" + sentences.strip(), 4096)
    assert len(parts) == 2
    assert parts[0].startswith("Title\n\nThis is a sentence.")
    assert parts[0].endswith("sentence.")
    assert all(utf16_length(part) <= 4096 for part in parts)


def test_fill_floor_prefers_a_late_word_over_an_early_sentence() -> None:
    assert split_text("Hi. abcdefgh ijklmnop qrstuvwx", 24) == ["Hi. abcdefgh ijklmnop...", "...qrstuvwx"]


def test_early_break_is_taken_when_none_falls_in_the_last_half() -> None:
    assert split_text("Hi.\n\n" + "x" * 40, 20) == ["Hi.", "x" * 17 + "...", "..." + "x" * 14 + "...", "..." + "x" * 9]


def test_non_breaking_spaces_are_never_cut() -> None:
    for space in "   ":
        assert split_text(f"aaaa{space}bbbb cccc{space}dddd", 13) == [f"aaaa{space}bbbb...", f"...cccc{space}dddd"]
    assert split_text("aaaa bbbb cccc", 10) == ["aaaa bb...", "...bb cccc"]


@pytest.mark.parametrize("limit", LIMITS)
def test_word_cut_adds_markers(limit: int) -> None:
    text = "word " * limit
    parts = split_text(text.strip(), limit)
    assert parts[0].endswith("word" + MARKER)
    assert parts[1].startswith(MARKER + "word")
    assert all(utf16_length(part) <= limit for part in parts)
    assert parts[-1].endswith("word") and not parts[-1].endswith(MARKER)


def test_word_longer_than_a_part_is_cut_at_a_character() -> None:
    parts = split_text("a " + "x" * 30 + " b", 12)
    assert parts == ["a...", "...xxxxxx...", "...xxxxxx...", "...xxxxxx...", "...xxxxxx...", "...xxxxxx b"]


def test_character_cut_never_splits_a_surrogate_pair() -> None:
    parts = split_text(EMOJI * 10, 10)
    for part in parts:
        assert utf16_length(part) <= 10
        part.encode("utf-16-le")  # a lone surrogate would not encode
    assert "".join(unmark(part) for part in parts) == EMOJI * 10


CLUSTERS = {
    "zwj family": "\U0001f468\u200d\U0001f469\u200d\U0001f467\u200d\U0001f466",
    "flag": "\U0001f1fa\U0001f1e6",
    "skin tone": "\U0001f44d\U0001f3fd",
    "heart with fe0f": "\u2764\ufe0f",
    "subdivision flag": "\U0001f3f4\U000e0067\U000e0062\U000e0073\U000e0063\U000e0074\U000e007f",
    "combining accent": "e\u0301",
}
HEAD = "x" * 20


def cluster_cuts() -> list[tuple[str, int]]:
    """Each cluster with every limit that makes the plain character cut fall inside it, after ``HEAD``."""
    cases: list[tuple[str, int]] = []
    for name, cluster in CLUSTERS.items():
        for inside in range(1, len(cluster)):
            # The character cut leaves room for the end marker: it lands before ``cluster[inside]``.
            cases.append((name, len(HEAD) + utf16_length(cluster[:inside]) + len(MARKER)))
    return cases


def split_three_ways(text: str, limit: int) -> list[list[str]]:
    """``text`` split as plain text, as HTML (all bold) and with an entity over all of it, as visible parts."""
    plain = split_text(text, limit)
    html = [visible(part) for part in split_html(f"<b>{text}</b>", limit)]
    entity = MessageEntity(type="bold", offset=0, length=utf16_length(text))
    entities = [part for part, _ in split_entities(text, [entity], limit)]
    return [plain, html, entities]


@pytest.mark.parametrize(("name", "limit"), cluster_cuts())
def test_character_cut_never_falls_inside_a_cluster(name: str, limit: int) -> None:
    cluster = CLUSTERS[name]
    text = HEAD + cluster + "y" * 40
    for parts in split_three_ways(text, limit):
        assert all(utf16_length(part) <= limit for part in parts)
        assert parts[0] == HEAD + MARKER
        assert unmark(parts[1]).startswith(cluster)
        assert "".join(unmark(part) for part in parts) == text


def test_cut_between_two_flags_is_allowed() -> None:
    flags = "\U0001f1fa\U0001f1e6\U0001f1f5\U0001f1f1"  # two flags: the cut after the first is a boundary
    limit = len(HEAD) + 4 + len(MARKER)
    for parts in split_three_ways(HEAD + flags + "y" * 40, limit):
        assert parts[0] == HEAD + flags[:2] + MARKER
        assert unmark(parts[1]).startswith(flags[2:])


def test_long_run_of_flags_stays_paired_and_linear() -> None:
    flags = "\U0001f1fa\U0001f1e6" * 50_000  # 100,000 regional indicators, no break anywhere
    for limit in (4096, 4095, 1023):
        parts = split_text(flags, limit)  # quadratic before the scan stopped at the part start: seconds, not ms
        for part in parts:
            body = unmark(part)
            assert utf16_length(part) <= limit
            assert len(body) % 2 == 0 and body[:2] == flags[:2]  # whole flags only
        assert "".join(unmark(part) for part in parts) == flags


def test_cluster_longer_than_a_part_is_still_cut() -> None:
    text = "e" + "\u0301" * 30
    for parts in split_three_ways(text, 12):
        assert all(utf16_length(part) <= 12 for part in parts)
        assert "".join(unmark(part) for part in parts) == text


@pytest.mark.parametrize("limit", LIMITS)
def test_limits_count_utf16_code_units(limit: int) -> None:
    text = (EMOJI + "ab ") * limit
    parts = split_text(text, limit)
    assert all(utf16_length(part) <= limit for part in parts)
    assert any(utf16_length(part) > limit - 8 for part in parts)  # filled, not cut by code points too early
    assert len(text) // limit < len(parts)  # more parts than counting code points would give


def test_limit_checked() -> None:
    with pytest.raises(ValueError, match=str(MIN_LIMIT)):
        split_text("x" * 100, MIN_LIMIT - 1)
    with pytest.raises(TypeError):
        split_text("x", True)  # type: ignore[arg-type]
    assert all(utf16_length(part) <= MIN_LIMIT for part in split_text(EMOJI * 20, MIN_LIMIT))


# --- HTML -----------------------------------------------------------------------------------------------------------


def test_nested_tags_across_a_cut_are_closed_and_reopened() -> None:
    parts = split_html('<b>bold <a href="https://x.y/?a=1&amp;b=2">link <i>it</i> word</a> end</b>', 13)
    assert parts == [
        '<b>bold <a href="https://x.y/?a=1&amp;b=2">link</a></b>...',
        '...<b><a href="https://x.y/?a=1&amp;b=2"><i>it</i> word</a></b>...',
        "...<b>end</b>",
    ]


def test_pre_block_with_language_is_reopened() -> None:
    code = "\n".join(f"line_{n} = {n}" for n in range(20))
    parts = split_html(f'Intro.\n\n<pre><code class="language-python">{code}</code></pre>', 64)
    assert parts[0].startswith('Intro.\n\n<pre><code class="language-python">line_0 = 0\n')
    for part in parts[1:]:
        assert part.startswith('<pre><code class="language-python">')
    for part in parts:
        assert part.endswith("</code></pre>")
        assert len(visible(part)) <= 64
    assert "\n".join(visible(part) for part in parts) == "Intro.\n\n" + code


def test_inline_code_cut_at_a_word() -> None:
    assert split_html("<code>aaa bbb ccc</code>", 9) == [
        "<code>aaa</code>...",
        "...<code>bbb</code>...",
        "...<code>ccc</code>",
    ]


def test_character_references_are_never_cut_and_count_as_one_character() -> None:
    markup = "&amp;&lt;&gt;&quot;&#38;&#x1F600;" * 4
    parts = split_html(markup, 10)
    for part in parts:
        assert utf16_length(visible(part)) <= 10
        assert re.search(r"&(?![a-z]+;|#)", part) is None
    assert "".join(unmark(visible(part)) for part in parts) == ('&<>"&' + EMOJI) * 4


def test_quoted_attribute_with_a_raw_greater_than_sign() -> None:
    parts = split_html('<b>one two <a href="https://x.y/?a>b">link text here</a></b>', 12)
    assert parts == [
        "<b>one two</b>...",
        '...<b><a href="https://x.y/?a>b">link</a></b>...',
        '...<b><a href="https://x.y/?a>b">text here</a></b>',
    ]
    assert split_html("<a href='q>r'>x</a> " + "y " * 10, 12)[0] == "<a href='q>r'>x</a> y y y y..."


def test_text_outside_tags_is_escaped_again() -> None:
    assert split_html("a < b and c > d, e", 11) == ["a &lt; b...", "...and c...", "...&gt; d, e"]


def test_tag_without_text_in_a_part_is_left_out() -> None:
    assert split_html("one two<b></b> three", 10) == ["one two...", "...three"]


@pytest.mark.parametrize(
    "markup",
    ["<b>never closed", "closed</b>", "<b><i>crossed</b></i>", "bad &#xD800; ref", "huge &#1114112; ref"],
)
def test_broken_html_is_rejected(markup: str) -> None:
    with pytest.raises(ValueError):
        split_html(markup, 4096)


def test_tags_are_case_insensitive_and_aliases_kept() -> None:
    parts = split_html('<STRONG>one two</strong> <span class="tg-spoiler">three four</span>', 11)
    assert parts == [
        "<STRONG>one two</strong>...",
        '...<span class="tg-spoiler">three</span>...',
        '...<span class="tg-spoiler">four</span>',
    ]


# --- entities -------------------------------------------------------------------------------------------------------


def test_entity_spanning_a_cut_is_clipped_into_both_parts() -> None:
    text = f"Hello {EMOJI} world. Next sentence here."
    bold = MessageEntity(type="bold", offset=0, length=utf16_length(text))
    link = MessageEntity(type="text_link", offset=9, length=5, url="https://x.y")  # "world"
    parts = split_entities(text, [bold, link], 20)
    assert [part for part, _ in parts] == [f"Hello {EMOJI} world.", "Next sentence here."]
    first, second = parts[0][1], parts[1][1]
    assert first == [
        MessageEntity(type="bold", offset=0, length=utf16_length(parts[0][0])),
        MessageEntity(type="text_link", offset=9, length=5, url="https://x.y"),
    ]
    assert second == [MessageEntity(type="bold", offset=0, length=19)]


def test_entity_offsets_shift_past_the_leading_marker() -> None:
    text = "aaaa bbbb cccc"
    entity = MessageEntity(type="code", offset=5, length=9, language=None)  # "bbbb cccc"
    parts = split_entities(text, [entity], 10)
    assert [part for part, _ in parts] == ["aaaa...", "...bbbb...", "...cccc"]
    assert parts[1][1] == [MessageEntity(type="code", offset=3, length=4)]
    assert parts[2][1] == [MessageEntity(type="code", offset=3, length=4)]
    assert parts[0][1] == []


def test_entities_of_a_short_text_are_kept() -> None:
    entity = MessageEntity(type="bold", offset=0, length=2)
    assert split_entities("hi", (entity,), 4096) == [("hi", [entity])]


# --- properties over random texts ---------------------------------------------------------------------------------

WORDS = ["a", "word", "longerword", "Привіт", EMOJI, "x" * 40, "<", "&", "end.", "why?", "yes!", "“quote.”"]
SEPARATORS = [" ", " ", " ", "\n", "\n\n", "  "]
TAGS = ["b", "i", "u", "s", "tg-spoiler", "code"]


def random_text(rng: random.Random, words: int) -> str:
    pieces = [rng.choice(WORDS) for _ in range(words)]
    return "".join(piece + rng.choice(SEPARATORS) for piece in pieces).strip()


def random_html(rng: random.Random, words: int) -> tuple[str, str]:
    """Markup with random nested tags and the visible text it stands for."""
    markup: list[str] = []
    text: list[str] = []
    stack: list[str] = []
    for _ in range(words):
        roll = rng.random()
        if roll < 0.15:
            tag = rng.choice(TAGS)
            markup.append(f"<{tag}>")
            stack.append(tag)
        elif roll < 0.3 and stack:
            markup.append(f"</{stack.pop()}>")
        word = rng.choice(WORDS) + rng.choice(SEPARATORS)
        markup.append(word.replace("&", "&amp;").replace("<", "&lt;"))
        text.append(word)
    markup.extend(f"</{tag}>" for tag in reversed(stack))
    return "".join(markup), "".join(text)


@pytest.mark.parametrize("seed", range(40))
def test_plain_parts_fit_and_keep_the_content(seed: int) -> None:
    rng = random.Random(seed)  # noqa: S311 - reproducible test data
    text = random_text(rng, rng.randint(1, 400))
    limit = rng.choice([MIN_LIMIT, 13, 50, 100, 1024])
    parts = split_text(text, limit)
    assert all(utf16_length(part) <= limit for part in parts)
    assert all(part.strip() for part in parts)
    assert non_space("".join(unmark(part) for part in parts)) == non_space(text)


@pytest.mark.parametrize("seed", range(40))
def test_html_parts_fit_balance_and_keep_the_content(seed: int) -> None:
    rng = random.Random(seed)  # noqa: S311 - reproducible test data
    markup, text = random_html(rng, rng.randint(1, 400))
    limit = rng.choice([MIN_LIMIT, 20, 64, 300, 1024])
    parts = split_html(markup, limit)
    for part in parts:
        assert utf16_length(visible(part)) <= limit
        assert tag_stack_ok(part), part
    assert non_space("".join(unmark(visible(part)) for part in parts)) == non_space(text)


@pytest.mark.parametrize("seed", range(40))
def test_entity_parts_fit_and_cover_the_same_characters(seed: int) -> None:
    rng = random.Random(seed)  # noqa: S311 - reproducible test data
    text = random_text(rng, rng.randint(1, 300))
    entities = []
    for number in range(rng.randint(0, 8)):  # on code point boundaries, as Telegram's entities are
        first = rng.randrange(len(text))
        last = rng.randint(first + 1, len(text))
        offset, length = utf16_length(text[:first]), utf16_length(text[first:last])
        entities.append(MessageEntity(type="text_link", offset=offset, length=length, url=str(number)))
    limit = rng.choice([MIN_LIMIT, 30, 200])
    parts = split_entities(text, entities, limit)
    pieces: dict[str, list[str]] = {entity.url or "": [] for entity in entities}
    for part, part_entities in parts:
        assert utf16_length(part) <= limit
        units = part.encode("utf-16-le")
        for entity in part_entities:
            assert entity.offset >= 0 and entity.offset + entity.length <= utf16_length(part)
            piece = units[2 * entity.offset : 2 * (entity.offset + entity.length)].decode("utf-16-le")
            assert MARKER not in piece
            pieces[entity.url or ""].append(piece)
    units = text.encode("utf-16-le")
    for entity in entities:
        original = units[2 * entity.offset : 2 * (entity.offset + entity.length)].decode("utf-16-le")
        # Each entity's text is found again across the parts, the whitespace dropped at the cuts aside.
        assert non_space("".join(pieces[entity.url or ""])) == non_space(original)
