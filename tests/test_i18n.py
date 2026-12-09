"""The translations of the docs site (DEC-142): ``docs/i18n/<lang>/<page>``, written by hand, checked offline.

Each hand-written page (the README pages and the guide) may have a translation per language of
:data:`codegen.site.LANGUAGES`. Its first line is the fingerprint of its English source (:func:`codegen.site.
source_pages`: the page before link rewriting, the bodies of ``<!-- generated -->`` blocks left out), so a changed
English sentence makes it stale and a regenerated block does not. Every heading carries an explicit anchor equal to
the English page's, in order (the engine's default slug drops Cyrillic), and every fenced code block is the English
one, in order. ``python -m codegen`` places a translation at ``docs/site/<lang>/<page>`` with the English links and
blocks (:func:`codegen.site.translated_pages`); nothing here calls a translation service or the network.
"""

from __future__ import annotations

import re
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
from codegen import site
from codegen.llms import BLOB, GUIDE, README
from codegen.site import (
    FALLBACK_NOTES,
    I18N_DIR,
    LANGUAGES,
    SiteError,
    anchors,
    fingerprint_line,
    render,
    render_pages,
    source_pages,
    translated_pages,
    translation_body,
    translations,
)
from test_site import all_nav_problems, link_problems

ROOT = Path(__file__).resolve().parents[1]

README_TEXT = f"""\
# tgforge

**The tagline.**

## Why

Because. See [Testing](#testing) and [a call](#a-call).

## Calling the API

The calls, [the guide]({BLOB}/{GUIDE}), [the types](https://tgforge.riadov.app/reference/types/#Message).

### A call

```python
bot.send_message(CHAT_ID, "hi")
```

<!-- generated: errors -->

- `BotBlocked`: the user blocked the bot.

<!-- /generated -->

## Testing

Use `MockBot`.

## License

MIT.
"""
GUIDE_TEXT = """\
# Writing bots

<!-- generated: shortcuts -->

A list.

<!-- /generated -->

## Testing

See [above](#writing-bots).
"""
EXTRA = frozenset({"reference/types.md", "llms.txt"})

TRANSLATION = """\
# Виклики API { #calling-the-api }

Виклики, [посібник](https://github.com/riadovsystems/tgforge/blob/main/src/tgforge/AGENTS.md),
[типи](https://tgforge.riadov.app/reference/types/#Message), [тестування](#testing).

## Один виклик { #a-call }

```python
bot.send_message(CHAT_ID, "hi")
```

<!-- generated: errors -->
<!-- /generated -->
"""


def translation(page: str, body: str, readme: str = README_TEXT, guide: str = GUIDE_TEXT) -> str:
    """A translation file of ``page``: the current fingerprint line of its English source, then ``body``."""
    return f"{fingerprint_line(page, source_pages(readme, guide)[page])}\n\n{body}"


_FENCE = re.compile(r"^\s*(```|~~~)")


def code_blocks(text: str) -> list[str]:
    """Every fenced code block of a page, fences included, in order."""
    blocks: list[str] = []
    current: list[str] | None = None
    for line in text.split("\n"):
        if _FENCE.match(line):
            if current is None:
                current = [line]
            else:
                blocks.append("\n".join([*current, line]))
                current = None
        elif current is not None:
            current.append(line)
    return blocks


def translation_problems(readme: str, guide: str, sources: dict[str, str]) -> list[str]:
    """What is wrong with the translations ``sources`` (``uk/testing.md`` → the file) against the English pages."""
    english = source_pages(readme, guide)
    problems: list[str] = []
    for path, text in sources.items():
        page = path.partition("/")[2]
        first, body = translation_body(path, text)
        source = english[page]
        if first != (expected := fingerprint_line(page, source)):
            problems.append(
                f"{path}: stale, the English {page} changed: translate the change, then make its first "
                f"line to {expected}"
            )
        problems += [
            f"{path}: the heading {title!r} has no explicit anchor {{ #… }}"
            for _, title in site._headings(body)
            if not site._EXPLICIT.search(title)
        ]
        if anchors(body) != anchors(source):
            problems.append(f"{path}: the anchors must be the English ones in order: {', '.join(anchors(source))}")
        if code_blocks(body) != code_blocks(source):
            problems.append(f"{path}: the code blocks must be the English ones in order")
    return problems


# --- The committed translations ---------------------------------------------------------------------------------------


def test_the_committed_translations_follow_the_rules() -> None:
    """Every file under ``docs/i18n/`` is a current, well-formed translation (none yet is fine)."""
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    sources = translations(ROOT)
    assert {path.partition("/")[0] for path in sources} <= set(LANGUAGES)
    assert translation_problems(readme, guide, sources) == []
    assert set(FALLBACK_NOTES) == set(LANGUAGES)


# --- The source and its fingerprint -----------------------------------------------------------------------------------


def test_the_source_pages_leave_out_generated_bodies() -> None:
    sources = source_pages(README_TEXT, GUIDE_TEXT)
    assert list(sources) == ["index.md", "calling-the-api.md", "testing.md", "guide.md"]
    assert sources["calling-the-api.md"].endswith("<!-- generated: errors -->\n<!-- /generated -->\n")
    assert f"]({BLOB}/{GUIDE})" in sources["calling-the-api.md"]  # before link rewriting
    assert sources["index.md"] == (
        "# tgforge\n\n**The tagline.**\n\n## Why\n\nBecause. See [Testing](#testing) and [a call](#a-call).\n\n"
        "## License\n\nMIT.\n"
    )
    assert sources["guide.md"].startswith("# Writing bots\n\n<!-- generated: shortcuts -->\n<!-- /generated -->\n")
    line = fingerprint_line("guide.md", sources["guide.md"])
    assert re.fullmatch(r"<!-- source: guide\.md sha256:[0-9a-f]{64} -->", line)


def test_a_changed_english_sentence_makes_a_translation_stale() -> None:
    sources = {"uk/calling-the-api.md": translation("calling-the-api.md", TRANSLATION)}
    assert translation_problems(README_TEXT, GUIDE_TEXT, sources) == []
    changed = README_TEXT.replace("The calls,", "All the calls,")
    expected = fingerprint_line("calling-the-api.md", source_pages(changed, GUIDE_TEXT)["calling-the-api.md"])
    assert translation_problems(changed, GUIDE_TEXT, sources) == [
        "uk/calling-the-api.md: stale, the English calling-the-api.md changed: translate the change, then make its "
        f"first line to {expected}"
    ]
    other_page = README_TEXT.replace("Use `MockBot`.", "Use `MockBot` in tests.")
    assert translation_problems(other_page, GUIDE_TEXT, sources) == []  # only its own page counts


def test_a_changed_generated_block_keeps_a_translation_current() -> None:
    sources = {
        "uk/calling-the-api.md": translation("calling-the-api.md", TRANSLATION),
        "ru/guide.md": translation(
            "guide.md",
            GUIDE_TEXT.replace("Writing bots", "Пишем ботов { #writing-bots }")
            .replace("## Testing", "## Тесты { #testing }")
            .replace("\nA list.\n\n", ""),
        ),
    }
    assert translation_problems(README_TEXT, GUIDE_TEXT, sources) == []
    readme = README_TEXT.replace("the user blocked the bot.", "the user blocked the bot (403).")
    guide = GUIDE_TEXT.replace("A list.", "A longer list.")
    assert translation_problems(readme, guide, sources) == []
    placed = translated_pages(readme, guide, sources, extra=EXTRA)
    assert "the user blocked the bot (403)." in placed["uk/calling-the-api.md"]
    assert "A longer list." in placed["ru/guide.md"]


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (("{ #a-call }", ""), "the heading 'Один виклик' has no explicit anchor { #… }"),
        (("{ #a-call }", "{ #one-call }"), "the anchors must be the English ones in order: calling-the-api, a-call"),
        (
            ("# Виклики API { #calling-the-api }\n", "# Виклики API { #calling-the-api }\n\n## Зайве { #extra }\n"),
            "the anchors must be the English ones in order: calling-the-api, a-call",
        ),
        (('"hi"', '"привіт"'), "the code blocks must be the English ones in order"),
        (("```python\nbot", "```py\nbot"), "the code blocks must be the English ones in order"),
    ],
    ids=["missing-anchor", "different-anchor", "extra-heading", "changed-code", "changed-fence"],
)
def test_anchor_and_code_rules(change: tuple[str, str], problem: str) -> None:
    body = TRANSLATION.replace(*change)
    assert body != TRANSLATION
    sources = {"uk/calling-the-api.md": translation("calling-the-api.md", body)}
    problems = translation_problems(README_TEXT, GUIDE_TEXT, sources)
    assert f"uk/calling-the-api.md: {problem}" in problems
    assert len(problems) == (2 if "no explicit anchor" in problem else 1)  # a missing anchor also differs


# --- Placement --------------------------------------------------------------------------------------------------------


def test_a_translation_is_placed_with_its_links_rewritten_and_its_block_filled() -> None:
    sources = {"uk/calling-the-api.md": translation("calling-the-api.md", TRANSLATION)}
    placed = translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA)
    assert placed["uk/calling-the-api.md"] == (
        "# Виклики API { #calling-the-api }\n\n"
        "Виклики, [посібник](guide.md),\n[типи](/reference/types/#Message), [тестування](testing.md).\n\n"
        '## Один виклик { #a-call }\n\n```python\nbot.send_message(CHAT_ID, "hi")\n```\n\n'
        "- `BotBlocked`: the user blocked the bot.\n"
    )
    assert set(placed) == {
        f"{language}/{name}" for language in LANGUAGES for name in source_pages(README_TEXT, GUIDE_TEXT)
    }


def test_a_page_with_no_translation_is_the_english_page_with_a_note() -> None:
    placed = translated_pages(README_TEXT, GUIDE_TEXT, {}, extra=EXTRA)
    english = render_pages(README_TEXT, GUIDE_TEXT, extra=EXTRA)
    for language in LANGUAGES:
        title, _, rest = english["testing.md"].partition("\n")
        assert placed[f"{language}/testing.md"] == f"{title}\n\n*{FALLBACK_NOTES[language]}*\n{rest}"
    assert placed["uk/index.md"].startswith(
        "# tgforge\n\n*Цю сторінку ще не перекладено українською, тож нижче — англійський оригінал.*\n\n"
    )
    assert "[the types](/reference/types/#Message)" in placed["ru/calling-the-api.md"]  # English-only: site path
    assert "[the types](reference/types.md#Message)" in english["calling-the-api.md"]
    assert "[a call](calling-the-api.md#a-call)" in placed["ru/index.md"]  # a translated page: relative


@pytest.mark.parametrize(
    ("path", "text", "message"),
    [
        ("uk/calling-the-api.md", TRANSLATION, "the first line must be the fingerprint of calling-the-api.md"),
        ("uk/testing.md", "<!-- source: guide.md sha256:" + "0" * 64 + " -->\n\n# T\n", "fingerprint of testing.md"),
        ("de/testing.md", "# Test\n", "a translation is <language>/<page>"),
        ("uk/missing.md", "# Missing\n", "a translation is <language>/<page>"),
    ],
    ids=["no-fingerprint", "other-page", "unknown-language", "unknown-page"],
)
def test_a_malformed_translation_fails(path: str, text: str, message: str) -> None:
    with pytest.raises(SiteError, match=re.escape(message)) as error:
        translated_pages(README_TEXT, GUIDE_TEXT, {path: text}, extra=EXTRA)
    assert str(error.value).startswith(f"{I18N_DIR}/{path}")


@pytest.mark.parametrize(
    "body",
    [
        TRANSLATION.replace("<!-- generated: errors -->\n<!-- /generated -->\n", ""),
        TRANSLATION.replace("<!-- /generated -->", "Перекладений список.\n<!-- /generated -->"),
        TRANSLATION.replace("generated: errors", "generated: shortcuts"),
    ],
    ids=["missing", "with-a-body", "other-name"],
)
def test_the_generated_blocks_must_be_the_english_ones_with_an_empty_body(body: str) -> None:
    sources = {"uk/calling-the-api.md": translation("calling-the-api.md", body)}
    with pytest.raises(SiteError, match="the generated blocks must be the English ones with an empty body: errors"):
        translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA)


def test_a_translated_link_to_no_heading_fails() -> None:
    body = TRANSLATION.replace("(#testing)", "(#nowhere)")
    sources = {"uk/calling-the-api.md": translation("calling-the-api.md", body)}
    with pytest.raises(SiteError, match=r"docs/i18n/uk/calling-the-api\.md: .*#nowhere"):
        translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA)


def test_main_places_the_translations(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """``python -m codegen.site`` reads ``docs/i18n/`` of the repository: a translation of the real README replaces
    the fallback page, links checked over every language."""
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    english = source_pages(readme, guide)["versioning.md"]
    assert english.startswith("# Versioning\n\n")
    assert anchors(english) == ["versioning"]
    body = english.replace("# Versioning\n", "# Версії { #versioning }\n", 1)
    root = tmp_path / "repo"
    for name in (README, GUIDE, "llms.txt", "llms-full.txt"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes((ROOT / name).read_bytes())
    for directory in ("examples", "spec"):
        shutil.copytree(ROOT / directory, root / directory, ignore=shutil.ignore_patterns("__pycache__"))
    (root / I18N_DIR / "uk").mkdir(parents=True)
    (root / I18N_DIR / "uk" / "versioning.md").write_bytes(
        f"{fingerprint_line('versioning.md', english)}\n\n{body}".encode()
    )
    monkeypatch.setattr(site, "ROOT", root)
    assert site.main([]) == 0
    files = {
        path.relative_to(root / site.SITE_DIR).as_posix(): path.read_bytes().decode("utf-8")
        for path in (root / site.SITE_DIR).rglob("*")
        if path.is_file()
    }
    assert files == render(root)
    assert FALLBACK_NOTES["uk"] not in files["uk/versioning.md"]
    assert FALLBACK_NOTES["ru"] in files["ru/versioning.md"]
    assert anchors(files["uk/versioning.md"]) == anchors(files["versioning.md"])
    assert link_problems(files) == []
    assert all_nav_problems({name for name in files if name.endswith(".md")}) == []
    assert translation_problems(readme, guide, translations(root)) == []


def test_source_cli_prints_the_start_of_a_translation(capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    source = source_pages(readme, guide)["testing.md"]
    assert site.main(["--source", "testing.md"]) == 0
    assert capsysbinary.readouterr().out.decode("utf-8") == f"{fingerprint_line('testing.md', source)}\n\n{source}"
    assert site.main(["--source", "reference/types.md"]) == 1
    assert "no hand-written page" in capsysbinary.readouterr().err.decode("utf-8")


def test_source_cli_writes_utf8_without_bom(tmp_path: Path, capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    """``--source PAGE -o PATH`` writes the start of a translation as UTF-8, no BOM, LF: what ``translations`` reads
    (a PowerShell redirect would add a BOM or write UTF-16)."""
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    source = source_pages(readme, guide)["index.md"]  # holds non-ASCII text (the warning sign)
    assert not source.isascii()
    output = tmp_path / "index.md"
    assert site.main(["--source", "index.md", "-o", str(output)]) == 0
    assert capsysbinary.readouterr().out == b""
    data = output.read_bytes()
    assert data == f"{fingerprint_line('index.md', source)}\n\n{source}".encode()
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" not in data
    with pytest.raises(SystemExit):
        site.main(["-o", str(tmp_path / "other.md")])  # -o needs --source
    assert not (tmp_path / "other.md").exists()


@pytest.mark.parametrize(
    "encode",
    [lambda text: b"\xef\xbb\xbf" + text.encode(), lambda text: text.encode("utf-16")],
    ids=["utf-8-bom", "utf-16"],
)
def test_a_translation_not_in_utf8_without_bom_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsysbinary: pytest.CaptureFixture[bytes],
    encode: Callable[[str], bytes],
) -> None:
    """A translation saved by a PowerShell redirect: a clear error naming the file and ``-o``, from
    :func:`translations` and from ``python -m codegen.site``, nothing written."""
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    source = source_pages(readme, guide)["testing.md"]
    (tmp_path / I18N_DIR / "uk").mkdir(parents=True)
    (tmp_path / I18N_DIR / "uk" / "testing.md").write_bytes(
        encode(f"{fingerprint_line('testing.md', source)}\n\n# T\n")
    )
    message = f"{I18N_DIR}/uk/testing.md: not UTF-8 without a BOM"
    with pytest.raises(SiteError, match=re.escape(message)):
        translations(tmp_path)
    monkeypatch.setattr(site, "ROOT", tmp_path)
    monkeypatch.setattr(site, "render", lambda root: {**translations(root)})  # the error comes from reading
    assert site.main([]) == 1
    err = capsysbinary.readouterr().err.decode("utf-8")
    assert message in err
    assert "--source <page> -o <path>" in err
    assert not (tmp_path / site.SITE_DIR).exists()
