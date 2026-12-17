"""The translations of the docs site (DEC-142): ``docs/i18n/<lang>/<page>``, written by hand, checked offline.

Each hand-written page (the README, the guide and the site's own pages, DEC-163) has a translation per language of
:data:`codegen.site.LANGUAGES`; a missing one fails ``python -m codegen``. Its first line is the fingerprint of its
English source (:func:`codegen.site.source_pages`: the page before link rewriting, the bodies of
``<!-- generated -->`` blocks left out), so a changed English sentence makes it stale and a regenerated block does
not. Every heading carries an explicit anchor equal to
the English page's, in order (the engine's default slug drops Cyrillic), and every fenced code block is the English
one, in order. ``python -m codegen`` places a translation at ``docs/site/<lang>/<page>`` with the English links and
blocks (:func:`codegen.site.translated_pages`); nothing here calls a translation service or the network.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import warnings
from collections.abc import Callable
from pathlib import Path

import pytest
from codegen import site
from codegen.llms import BLOB, GUIDE, README, SITE_URL
from codegen.site import (
    I18N_DIR,
    LANGUAGES,
    PAGES_DIR,
    SITE_DIR,
    SiteError,
    anchors,
    fingerprint_line,
    render,
    render_pages,
    site_pages,
    source_pages,
    translated_pages,
    translation_body,
    translations,
)
from test_site import _copy_for_the_command, all_nav_problems, link_problems, site_files

ROOT = Path(__file__).resolve().parents[1]

README_TEXT = f"""\
# tgforge

**The tagline.**

## Why

Because. See [Testing]({SITE_URL}/testing/) and [a call]({SITE_URL}/calling-the-api/#a-call).

## License

MIT.
"""
PAGES_TEXT = {
    "calling-the-api.md": f"""\
# Calling the API

The calls, [the guide]({BLOB}/{GUIDE}), [the types]({SITE_URL}/reference/types/#Message).

## A call

```python
bot.send_message(CHAT_ID, "hi")
```

<!-- generated: errors -->

- `BotBlocked`: the user blocked the bot.

<!-- /generated -->
""",
    "testing.md": "# Testing\n\nUse `MockBot`.\n",
}
"""The site's own pages of the fixture (DEC-163)."""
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
[типи](https://tgforge.riadov.app/reference/types/#Message), [тестування](https://tgforge.riadov.app/testing/).

## Один виклик { #a-call }

```python
bot.send_message(CHAT_ID, "hi")
```

<!-- generated: errors -->
<!-- /generated -->
"""


def translation(page: str, body: str, pages: dict[str, str] = PAGES_TEXT) -> str:
    """A translation file of ``page``: the current fingerprint line of its English source, then ``body``."""
    return f"{fingerprint_line(page, source_pages(README_TEXT, GUIDE_TEXT, pages)[page])}\n\n{body}"


def every_translation(chosen: dict[str, str] | None = None) -> dict[str, str]:
    """A translation file of every hand-written page in every language: the English source as it is (what
    ``--source`` writes, a well-formed translation), or the file given in ``chosen`` (``uk/testing.md`` → text)."""
    files = {
        f"{language}/{page}": translation(page, source)
        for language in LANGUAGES
        for page, source in source_pages(README_TEXT, GUIDE_TEXT, PAGES_TEXT).items()
    }
    return {**files, **(chosen or {})}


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


def translation_problems(
    readme: str, guide: str, sources: dict[str, str], pages: dict[str, str] = PAGES_TEXT
) -> list[str]:
    """What is wrong with the translations ``sources`` (``uk/testing.md`` → the file) against the English pages
    (``pages``: the site's own, DEC-155)."""
    english = source_pages(readme, guide, pages)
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
    """``docs/i18n/`` holds a current, well-formed translation of every hand-written page in every language, and
    nothing else: a changed English page fails here until every translation and its fingerprint are updated."""
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    own = site_pages(ROOT)
    sources = translations(ROOT)
    english = source_pages(readme, guide, own)
    assert set(sources) == {f"{language}/{page}" for language in LANGUAGES for page in english}
    own_pages = {f"{language}/{page}" for language in LANGUAGES for page in ("about.md", "privacy.md")}
    assert own_pages <= set(sources)  # the site's own pages (DEC-155, DEC-164)
    assert translation_problems(readme, guide, sources, own) == []


# --- The source and its fingerprint -----------------------------------------------------------------------------------


def test_the_source_pages_leave_out_generated_bodies() -> None:
    sources = source_pages(README_TEXT, GUIDE_TEXT, PAGES_TEXT)
    assert list(sources) == ["index.md", "guide.md", "calling-the-api.md", "testing.md"]
    assert sources["calling-the-api.md"].endswith("<!-- generated: errors -->\n<!-- /generated -->\n")
    assert f"]({BLOB}/{GUIDE})" in sources["calling-the-api.md"]  # before link rewriting
    assert sources["index.md"] == README_TEXT  # the README as it is (DEC-163)
    assert sources["guide.md"].startswith("# Writing bots\n\n<!-- generated: shortcuts -->\n<!-- /generated -->\n")
    line = fingerprint_line("guide.md", sources["guide.md"])
    assert re.fullmatch(r"<!-- source: guide\.md sha256:[0-9a-f]{64} -->", line)


def test_a_changed_english_sentence_makes_a_translation_stale() -> None:
    sources = {"uk/calling-the-api.md": translation("calling-the-api.md", TRANSLATION)}
    assert translation_problems(README_TEXT, GUIDE_TEXT, sources) == []
    calls = PAGES_TEXT["calling-the-api.md"]
    changed = {**PAGES_TEXT, "calling-the-api.md": calls.replace("The calls,", "All the calls,")}
    expected = fingerprint_line(
        "calling-the-api.md", source_pages(README_TEXT, GUIDE_TEXT, changed)["calling-the-api.md"]
    )
    assert translation_problems(README_TEXT, GUIDE_TEXT, sources, changed) == [
        "uk/calling-the-api.md: stale, the English calling-the-api.md changed: translate the change, then make its "
        f"first line to {expected}"
    ]
    other_page = {**PAGES_TEXT, "testing.md": "# Testing\n\nUse `MockBot` in tests.\n"}
    assert translation_problems(README_TEXT, GUIDE_TEXT, sources, other_page) == []  # only its own page counts
    readme = README_TEXT.replace("Because.", "Because it is.")
    assert translation_problems(readme, GUIDE_TEXT, sources) == []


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
    calls = PAGES_TEXT["calling-the-api.md"]
    pages = {**PAGES_TEXT, "calling-the-api.md": calls.replace("blocked the bot.", "blocked the bot (403).")}
    guide = GUIDE_TEXT.replace("A list.", "A longer list.")
    assert translation_problems(README_TEXT, guide, sources, pages) == []
    placed = translated_pages(README_TEXT, guide, every_translation(sources), extra=EXTRA, pages=pages)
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
    sources = every_translation({"uk/calling-the-api.md": translation("calling-the-api.md", TRANSLATION)})
    placed = translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA, pages=PAGES_TEXT)
    assert placed["uk/calling-the-api.md"] == (
        "# Виклики API { #calling-the-api }\n\n"
        "Виклики, [посібник](guide.md),\n[типи](/reference/types/#Message), [тестування](testing.md).\n\n"
        '## Один виклик { #a-call }\n\n```python\nbot.send_message(CHAT_ID, "hi")\n```\n\n'
        "- `BotBlocked`: the user blocked the bot.\n"
    )
    assert set(placed) == {
        f"{language}/{name}" for language in LANGUAGES for name in source_pages(README_TEXT, GUIDE_TEXT, PAGES_TEXT)
    }
    english = render_pages(README_TEXT, GUIDE_TEXT, extra=EXTRA, pages=PAGES_TEXT)
    assert "[the types](/reference/types/#Message)" in placed["ru/calling-the-api.md"]  # English-only: site path
    assert "[the types](reference/types.md#Message)" in english["calling-the-api.md"]
    assert "[a call](calling-the-api.md#a-call)" in placed["ru/index.md"]  # a translated page: relative


def test_a_missing_translation_fails() -> None:
    """Every hand-written page is translated into every language (DEC-142): a missing one is an error naming every
    missing file and the command that starts one, not an English page in its place."""
    sources = every_translation()
    del sources["uk/testing.md"], sources["ru/guide.md"]
    with pytest.raises(SiteError) as error:
        translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA, pages=PAGES_TEXT)
    assert str(error.value) == (
        f"{I18N_DIR}/uk/testing.md, {I18N_DIR}/ru/guide.md: missing; every hand-written page is translated into "
        "every language, by hand (DEC-142): start one with python -m codegen.site --source testing.md -o "
        f"{I18N_DIR}/uk/testing.md"
    )
    with pytest.raises(SiteError, match="missing"):
        translated_pages(README_TEXT, GUIDE_TEXT, {}, extra=EXTRA, pages=PAGES_TEXT)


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
        translated_pages(README_TEXT, GUIDE_TEXT, every_translation({path: text}), extra=EXTRA, pages=PAGES_TEXT)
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
    sources = every_translation({"uk/calling-the-api.md": translation("calling-the-api.md", body)})
    with pytest.raises(SiteError, match="the generated blocks must be the English ones with an empty body: errors"):
        translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA, pages=PAGES_TEXT)


def test_a_translated_link_to_no_heading_fails() -> None:
    body = TRANSLATION.replace("[тестування]", "[тут](#nowhere) [тестування]")
    sources = every_translation({"uk/calling-the-api.md": translation("calling-the-api.md", body)})
    with pytest.raises(SiteError, match=r"docs/i18n/uk/calling-the-api\.md: .*#nowhere"):
        translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA, pages=PAGES_TEXT)


def _site_of(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root / site.SITE_DIR).as_posix(): path.read_bytes().decode("utf-8")
        for path in (root / site.SITE_DIR).rglob("*")
        if path.is_file()
    }


def test_main_places_the_translations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """``python -m codegen.site`` reads ``docs/i18n/`` of the repository and places every translation, links checked
    over every language; with a translation missing it fails naming the files, and writes nothing."""
    root = tmp_path / "repo"
    for name in (README, GUIDE, "llms.txt", "llms-full.txt"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes((ROOT / name).read_bytes())
    for directory in ("examples", "spec", I18N_DIR, PAGES_DIR, "llms"):
        shutil.copytree(ROOT / directory, root / directory, ignore=shutil.ignore_patterns("__pycache__"))
    monkeypatch.setattr(site, "ROOT", root)
    assert site.main([]) == 0
    files = _site_of(root)
    assert files == render(root) == render(ROOT)
    assert files["uk/versioning.md"].startswith("# Версіонування { #versioning }\n")  # the translation
    assert anchors(files["uk/versioning.md"]) == anchors(files["versioning.md"])
    assert link_problems(files) == []
    assert all_nav_problems({name for name in files if name.endswith(".md")}) == []
    (root / I18N_DIR / "uk" / "versioning.md").unlink()
    (root / I18N_DIR / "ru" / "guide.md").unlink()
    assert site.main([]) == 1
    assert (
        f"error: {I18N_DIR}/uk/versioning.md, {I18N_DIR}/ru/guide.md: missing; every hand-written page is translated"
        in capsys.readouterr().err
    )
    assert _site_of(root) == files


def test_a_changed_page_sentence_end_to_end(tmp_path: Path) -> None:
    """End to end on a copy of the repository (DEC-142): a changed sentence of a topic page (once the README's,
    DEC-163) makes every translation of its page stale until each is updated; then ``python -m codegen`` restores a
    deleted translated page, writes the change, and the link checker is green over every language."""
    root = _copy_for_the_command(tmp_path / "repo")
    readme = (root / README).read_bytes().decode("utf-8")
    guide = (root / GUIDE).read_bytes().decode("utf-8")
    page = root / PAGES_DIR / "testing.md"
    text = page.read_bytes().decode("utf-8")
    sentence = next(line for line in text.split("\n") if line[:1].isalpha() and text.count(line) == 1)
    page.write_bytes(text.replace(sentence, f"{sentence} Changed.").encode())
    sources = translations(root)
    stale = sorted(f"{language}/testing.md" for language in LANGUAGES)
    assert [
        problem.partition(":")[0] for problem in translation_problems(readme, guide, sources, site_pages(root))
    ] == stale
    new_line = fingerprint_line("testing.md", source_pages(readme, guide, site_pages(root))["testing.md"])
    for language in LANGUAGES:  # the translator's update: the change translated, the first line renewed
        path = root / I18N_DIR / language / "testing.md"
        _, body = translation_body(f"{language}/testing.md", path.read_bytes().decode("utf-8"))
        path.write_bytes(f"{new_line}\n\n{body}".encode())
        remaining = translation_problems(readme, guide, translations(root), site_pages(root))
        stale.remove(f"{language}/testing.md")
        assert [problem.partition(":")[0] for problem in remaining] == stale
    deleted = root / SITE_DIR / "uk" / "testing.md"
    deleted.unlink()
    result = subprocess.run(  # noqa: S603 - fixed arguments, the copied repository's codegen
        [sys.executable, "-m", "codegen"], cwd=root, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    files = site_files(root)
    assert deleted.is_file()
    assert files == render(root)
    assert f"{sentence} Changed." in files["testing.md"]
    assert link_problems(files) == []
    assert all_nav_problems({name for name in files if name.endswith(".md")}) == []


def test_source_cli_prints_the_start_of_a_translation(capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    source = source_pages(readme, guide, site_pages(ROOT))["testing.md"]
    assert site.main(["--source", "testing.md"]) == 0
    assert capsysbinary.readouterr().out.decode("utf-8") == f"{fingerprint_line('testing.md', source)}\n\n{source}"
    assert site.main(["--source", "reference/types.md"]) == 1
    assert "no hand-written page" in capsysbinary.readouterr().err.decode("utf-8")


def test_source_cli_writes_utf8_without_bom(tmp_path: Path, capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    """``--source PAGE -o PATH`` writes the start of a translation as UTF-8, no BOM, LF: what ``translations`` reads
    (a PowerShell redirect would add a BOM or write UTF-16)."""
    readme = (ROOT / README).read_bytes().decode("utf-8")
    guide = (ROOT / GUIDE).read_bytes().decode("utf-8")
    source = source_pages(readme, guide, site_pages(ROOT))["index.md"]  # holds non-ASCII text (the warning sign)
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
    source = source_pages(readme, guide, site_pages(ROOT))["testing.md"]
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


# --- The generated blocks in each language (DEC-200) ------------------------------------------------------------------

ENGLISH_ROWS = {
    "bot-options": {"token": "The token from @BotFather.", "parse_mode": "The default ``parse_mode``."},
    "errors": {"ChatNotFound": "Check the chat_id."},
}


def _entry(text: str, english: str) -> site.GeneratedEntry:
    return site.GeneratedEntry(site.generated_fingerprint(english), text)


def test_a_description_is_looked_up_by_block_row_and_fingerprint() -> None:
    """Present: the translation; missing, empty or stale: the English cell, never an error; a row added in English
    is missing until translated."""
    entries = {
        "bot-options": {
            "token": _entry("Токен від @BotFather.", "The token from @BotFather."),
            "parse_mode": _entry("Типовий ``parse_mode``.", "The old default."),  # stale
        },
        "errors": {"ChatNotFound": _entry("", "Check the chat_id.")},  # not translated yet
        "shortcuts": {"gone": _entry("Зникле.", "Gone.")},  # no such row any more
    }
    describe = site.generated_describe(entries)
    assert describe("bot-options", "token", "The token from @BotFather.") == "Токен від @BotFather."
    assert describe("bot-options", "parse_mode", "The default ``parse_mode``.") == "The default ``parse_mode``."
    assert describe("errors", "ChatNotFound", "Check the chat_id.") == "Check the chat_id."
    assert describe("bot-options", "new_option", "A new option.") == "A new option."  # added in English
    assert describe("bot-options", "token", "The token, changed.") == "The token, changed."  # English changed
    report = site.generated_problems("uk", entries, ENGLISH_ROWS)
    assert report == site.GeneratedReport(
        missing=["uk: errors: ChatNotFound"], stale=["uk: bot-options: parse_mode"], unused=["uk: shortcuts: gone"]
    )
    added = {**ENGLISH_ROWS, "bot-options": {**ENGLISH_ROWS["bot-options"], "new_option": "A new option."}}
    assert site.generated_problems("uk", entries, added).missing == [
        "uk: bot-options: new_option",
        "uk: errors: ChatNotFound",
    ]
    assert site.generated_fingerprint("x") == "2d711642b726"  # sha256, the first 12 hex digits


def test_the_stub_lists_the_entries_to_translate_and_round_trips() -> None:
    entries = {"bot-options": {"token": _entry("Токен.", "The token from @BotFather.")}}
    assert site.generated_stub("uk", {}, {}) == ""
    stub = site.generated_stub("uk", entries, ENGLISH_ROWS)
    assert stub.startswith("# For docs/i18n/uk/generated.yaml: translate each text by hand")
    fingerprint = site.generated_fingerprint("The default ``parse_mode``.")
    assert f'  parse_mode:\n    # en: The default ``parse_mode``.\n    sha256: {fingerprint}\n    text: ""\n' in stub
    assert "token" not in stub  # current
    stale = {"bot-options": {"token": _entry("Старий текст.", "The old token text.")}}
    assert 'text: "Старий текст."' in site.generated_stub("uk", stale, ENGLISH_ROWS)  # the old one, to update
    filled = stub.replace('text: ""', 'text: "Переклад: з двокрапкою."')
    parsed = site.generated_entries("uk/generated.yaml", filled)
    assert site.generated_problems(
        "uk", {**parsed, "bot-options": {**parsed["bot-options"], **entries["bot-options"]}}, ENGLISH_ROWS
    ) == site.GeneratedReport([], [], [])
    assert parsed["errors"]["ChatNotFound"].text == "Переклад: з двокрапкою."
    odd = site.generated_stub("uk", {}, {"filters": {"on": "A word YAML 1.1 reads as true."}})
    assert '  "on":' in odd
    assert list(site.generated_entries("uk/generated.yaml", odd)["filters"]) == ["on"]


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("- a list\n", "a mapping of block names is expected"),
        ("bot-options: text\n", "bot-options: a mapping of row keys is expected"),
        ("bot-options:\n  token:\n    text: T\n", "bot-options: token: an entry is a mapping of sha256 and text"),
        ("bot-options:\n  token:\n    sha256: 0123\n    text: T\n", "sha256 must be 12 hex digits"),
        ("bot-options:\n  token:\n    sha256: 0123456789ab\n    text: [T]\n", "sha256 must be 12 hex digits"),
        (
            "bot-options:\n  token:\n    sha256: 0123456789ab\n    text: A\n  token:\n    sha256: 0123456789ab\n"
            "    text: B\n",
            "the key 'token' twice",
        ),
        ("bot-options: [\n", "not valid YAML"),
    ],
    ids=["not-a-mapping", "rows-not-a-mapping", "no-sha256", "short-sha256", "text-not-a-string", "twice", "syntax"],
)
def test_a_malformed_generated_file_fails(text: str, message: str) -> None:
    with pytest.raises(SiteError, match=re.escape(message)) as error:
        site.generated_entries("uk/generated.yaml", text)
    assert str(error.value).startswith(f"{I18N_DIR}/uk/generated.yaml: ")


def test_an_empty_generated_file_has_no_entries() -> None:
    assert site.generated_entries("uk/generated.yaml", "") == {}
    assert site.generated_entries("uk/generated.yaml", "# Only a comment.\n") == {}


def test_every_language_has_its_generated_file(tmp_path: Path) -> None:
    for language in LANGUAGES:
        (tmp_path / I18N_DIR / language).mkdir(parents=True)
        (tmp_path / I18N_DIR / language / site.GENERATED).write_bytes(b"# Empty.\n")
    assert site.generated_translations(tmp_path) == {language: {} for language in LANGUAGES}
    assert translations(tmp_path) == {}  # not a page
    (tmp_path / I18N_DIR / "ru" / site.GENERATED).write_bytes(b"\xef\xbb\xbf# Empty.\n")
    with pytest.raises(SiteError, match=re.escape(f"{I18N_DIR}/ru/generated.yaml: not UTF-8 without a BOM")):
        site.generated_translations(tmp_path)
    (tmp_path / I18N_DIR / "ru" / site.GENERATED).unlink()
    with pytest.raises(SiteError, match=re.escape("ru/generated.yaml: missing; every language has one")):
        site.generated_translations(tmp_path)


def test_the_block_texts_cover_every_language_and_block() -> None:
    """The fixed words of the blocks are written for every translated language (DEC-200): a header per table, as
    many cells as the English one, the pointer line with its count and link."""
    from codegen.docs import BLOCK_TEXTS, ENGLISH

    assert set(BLOCK_TEXTS) == set(LANGUAGES)
    for texts in BLOCK_TEXTS.values():
        assert set(texts.headers) == set(ENGLISH.headers)
        assert all(len(texts.headers[name]) == len(header) for name, header in ENGLISH.headers.items())
        assert all(cell and "|" not in cell for header in texts.headers.values() for cell in header)
        assert "{count}" in texts.errors_pointer
        assert "]({link})" in texts.errors_pointer
        assert texts.required
        assert texts.or_


def test_a_block_is_rendered_in_a_language() -> None:
    """The headers and fixed words of the language, the translated descriptions escaped like the English ones;
    names, defaults and Telegram's texts as they are; a language without a header fails."""
    from codegen.docs import BLOCK_TEXTS, ENGLISH, DocsError, english, render_block

    entries = {
        "bot-options": {"token": _entry("Токен | від @BotFather.", "The token from @BotFather.")},
        "errors": {},
    }
    options = render_block("bot-options", BLOCK_TEXTS["uk"], site.generated_describe(entries))
    assert options.startswith("| Параметр | Типово | Що робить |\n|---|---|---|\n")
    assert "| `token` | обов'язковий | Токен \\| від @BotFather. |" in options
    assert "| `parse_mode` | `None` |" in options
    switches = render_block("switches", BLOCK_TEXTS["ru"], site.generated_describe(entries))
    assert switches.startswith("| Переключатель | По умолчанию | Чтобы отключить | Что делает |\n")
    errors = render_block("errors", BLOCK_TEXTS["pl"], english)
    assert errors.startswith("| Błąd | Klasa bazowa | Co mówi Telegram | Co zrobić |\n")
    assert "“chat not found”" in errors
    assert "[dokumentacji referencyjnej\nbłędów](https://tgforge.riadov.app/reference/errors/)" in errors
    assert render_block("filters", BLOCK_TEXTS["uk"], english) == render_block("filters", ENGLISH, english)
    no_header = BLOCK_TEXTS["uk"]._replace(headers={**BLOCK_TEXTS["uk"].headers, "errors": ("Помилка",)})
    with pytest.raises(DocsError, match="a header of 4 cells for 'errors'"):
        render_block("bot-options", no_header, english)


def test_a_translation_is_placed_with_its_blocks_in_its_language() -> None:
    sources = every_translation({"uk/calling-the-api.md": translation("calling-the-api.md", TRANSLATION)})
    blocks = {"uk": {"errors": "| Помилка |\n|---|\n| `BotBlocked` |"}}
    placed = translated_pages(README_TEXT, GUIDE_TEXT, sources, extra=EXTRA, pages=PAGES_TEXT, blocks=blocks)
    assert placed["uk/calling-the-api.md"].endswith("```\n\n| Помилка |\n|---|\n| `BotBlocked` |\n")
    assert placed["ru/calling-the-api.md"].endswith("- `BotBlocked`: the user blocked the bot.\n")  # English
    assert placed["uk/guide.md"].count("A list.") == 1  # a block not given: English


def test_the_committed_generated_translations() -> None:
    """``docs/i18n/<lang>/generated.yaml`` against the current English cells (DEC-200): a stale entry (its English
    changed) fails; a missing entry or an unused one is only listed, as a warning, since it shows the English cell
    and the daily auto-update must stay translation-free."""
    from codegen.docs import descriptions

    english = descriptions()
    stale: list[str] = []
    listed: list[str] = []
    for language, entries in site.generated_translations(ROOT).items():
        report = site.generated_problems(language, entries, english)
        stale += report.stale
        listed += [f"missing: {row}" for row in report.missing] + [f"unused: {row}" for row in report.unused]
    if listed:
        warnings.warn(
            f"{len(listed)} generated-block descriptions shown in English or unused (python -m codegen.site "
            "--generated-stub <lang>):\n" + "\n".join(listed),
            stacklevel=1,
        )
    assert stale == [], "stale, the English changed: translate the change and take the new sha256 from the stub"


def test_the_committed_translated_pages_show_translated_headers() -> None:
    """The committed ``docs/site/<lang>/`` pages hold the blocks in their language (DEC-200)."""
    from codegen.docs import BLOCK_TEXTS

    for language in LANGUAGES:
        headers = BLOCK_TEXTS[language].headers
        conveniences = (ROOT / SITE_DIR / language / "conveniences.md").read_bytes().decode("utf-8")
        guide = (ROOT / SITE_DIR / language / "guide.md").read_bytes().decode("utf-8")
        for name in ("bot-options", "switches"):
            assert "| " + " | ".join(headers[name]) + " |" in conveniences
        for name in headers:
            assert "| " + " | ".join(headers[name]) + " |" in guide
        assert "| Option | Default |" not in conveniences + guide
