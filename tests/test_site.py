"""The docs site (DEC-137, DEC-139): its pages written by ``python -m codegen.site``, ``mkdocs.yml`` and its build.

Every file under ``docs/site/`` is rendered by the step, and the committed pages must be exactly that (the command
itself is run twice in ``tests/test_regenerate.py``). ``mkdocs.yml`` is the only hand-written site file: its ``nav``
lists every page and nothing else, because the strict build of the pinned Zensical checks neither (DEC-139). The
reference pages show the entries of ``python -m tgforge doc`` in the sections of the reference (``llms-full.txt``
holds the same entries). The offline link checker here (:func:`link_problems`) checks every relative link of the
site, by the anchor rule of :func:`codegen.site.anchors`. The site is also in Ukrainian and Russian (DEC-142): each
language has its pages under ``docs/site/<lang>/`` and its configuration ``mkdocs.<lang>.yml``, with a ``nav`` of its
own, and one command builds them all (``scripts/build_site.py``). The engine is pinned in the ``docs`` dependency
group, which the ``dev`` group includes (DEC-193): the tests that run it skip only in an environment without it.
"""

from __future__ import annotations

import importlib.util
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tarfile
import textwrap
import tomllib
import zipfile
from collections import Counter
from dataclasses import replace
from html import unescape
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml
from codegen import site
from codegen.generator import python_name
from codegen.llms import (
    BLOB,
    GUIDE,
    LLMS_DIR,
    RAW,
    REPOSITORY,
    SITE_URL,
    examples,
    headings,
    hint,
    reference_sections,
)
from codegen.overrides import load as load_overrides
from codegen.rest import markdown, prose
from codegen.site import (
    EXAMPLES_DIR,
    I18N_DIR,
    LANGUAGES,
    LLMS_FILES,
    PAGES_DIR,
    REFERENCE_DIR,
    ROBOTS,
    SITE_DIR,
    SiteError,
    anchors,
    example_pages,
    fingerprint_line,
    llms_files,
    map_links,
    page_name,
    reference_pages,
    render,
    render_pages,
    robots_txt,
    site_pages,
    slugify,
    source_pages,
    translated_pages,
    write,
)
from codegen.spec import decode

from tgforge.__main__ import _docstring, _entries, _signature_text
from tgforge._generated.errors import NAMED_ERRORS

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
MKDOCS = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
OVERRIDES = ROOT / "docs" / "overrides"
"""The hand-written theme override shared by every language (`theme.custom_dir`): the switcher's partial, the logo
partial (the book in the colours of the Ukrainian flag, DEC-151) and ``main.html`` (the chosen language, DEC-154)."""
LANGUAGE_KEY = "tgforge.language"
"""The ``localStorage`` key of the language picked in the switcher (DEC-154)."""
LOGO = '<svg class="tg-logo" viewBox="0 0 24 24" aria-hidden="true" focusable="false"'
"""The opening of the two-coloured logo, in the header and in the drawer of every built page (DEC-151)."""
BOOK = (
    "M12 5v16M20.001 19A2 2 0 0 0 22 17V5a2 2 0 0 0-1.999-2L16 3.002A5 5 0 0 0 12 5a5 5 0 0 0-4-2H4a2 2 0 0 0-2 2v12"
    "a2 2 0 0 0 1.999 2H8a5 5 0 0 1 4 2 5 5 0 0 1 4-2z"
)
"""The path of the theme's ``lucide/book-open`` icon (the logo's book)."""
FAVICON = OVERRIDES / "assets" / "images" / "favicon.svg"
"""The tab icon (DEC-151), copied into the build of every language."""
BUILD = "uv run --locked --group docs python scripts/build_site.py"
"""The one strict build command of every language (DEC-142), used by the ``docs`` job and the deploy script."""
CONFIGS = {"en": "mkdocs.yml", **{language: f"mkdocs.{language}.yml" for language in LANGUAGES}}
"""Each language's configuration; the translated ones inherit ``mkdocs.yml`` (``INHERIT``)."""
ENGINE_TESTS = "uv run --locked --group dev --group docs pytest -q tests/test_site.py"
"""How the ``docs`` job runs this file with the engine installed, so the engine's findings are checked in CI."""
REQUIRE_ENGINE = "TGFORGE_REQUIRE_ZENSICAL"
"""Set to ``1`` (by the ``docs`` job): the engine tests fail instead of skipping when Zensical is missing."""

FIXTURE_README = f"""\
# tgforge

**The tagline.**

> ⚠️ A note, see [Testing]({SITE_URL}/testing/).

## Why

- **One.** A [guide]({SITE_URL}/for-ai-agents/), [the docs](https://core.telegram.org/bots/api) and [why](#why).

```python
## not a heading
```

<!-- generated: errors -->

A generated block.

<!-- /generated -->

## License

[MIT]({BLOB}/LICENSE)
"""
FIXTURE_GUIDE = """\
# Writing bots

<!-- generated: shortcuts -->

A list.

<!-- /generated -->

## Testing

See [above](#writing-bots).
"""
FIXTURE_OWN = {
    "calling-the-api.md": f"""\
# Calling the API

See [long texts]({SITE_URL}/conveniences/#long-texts), [why]({SITE_URL}/#why) and [below](#a-call).

## A call

```python
bot.send_message(CHAT_ID, "[not](#a-link)")
```
""",
    "conveniences.md": f"""\
# Conveniences

## Long texts

Split. Back to [a call]({SITE_URL}/calling-the-api/#a-call), [here](#long-texts).
""",
    "for-ai-agents.md": f"""\
# For AI agents

The [`AGENTS.md`]({BLOB}/{GUIDE}) and [`llms.txt`]({BLOB}/llms.txt).
""",
    "testing.md": "# Testing\n\nNeither.\n",
}
"""The site's own pages of the fixture, ``docs/pages/`` (DEC-155, DEC-163)."""
FIXTURE_PAGES = {
    "index.md": f"""\
# tgforge

**The tagline.**

> ⚠️ A note, see [Testing](testing.md).

## Why

- **One.** A [guide](for-ai-agents.md), [the docs](https://core.telegram.org/bots/api) and [why](#why).

```python
## not a heading
```

A generated block.

## License

[MIT]({BLOB}/LICENSE)
""",
    "calling-the-api.md": """\
# Calling the API

See [long texts](conveniences.md#long-texts), [why](index.md#why) and [below](#a-call).

## A call

```python
bot.send_message(CHAT_ID, "[not](#a-link)")
```
""",
    "conveniences.md": """\
# Conveniences

## Long texts

Split. Back to [a call](calling-the-api.md#a-call), [here](#long-texts).
""",
    "for-ai-agents.md": f"""\
# For AI agents

The [`AGENTS.md`](guide.md) and [`llms.txt`]({BLOB}/llms.txt).
""",
    "testing.md": "# Testing\n\nNeither.\n",
    "guide.md": "# Writing bots\n\nA list.\n\n## Testing\n\nSee [above](#writing-bots).\n",
}


def fixture_own(testing: str = "Neither.") -> dict[str, str]:
    """:data:`FIXTURE_OWN` with the text of ``testing.md`` replaced."""
    return {**FIXTURE_OWN, "testing.md": f"# Testing\n\n{testing}\n"}


def is_page(name: str) -> bool:
    """A Markdown page of the site, built into HTML: not a per-topic file of ``llms/``, which ``mkdocs.yml`` excludes
    and the build copies as it is (DEC-163)."""
    return name.endswith(".md") and not name.startswith(f"{LLMS_DIR}/")


def site_files(root: Path) -> dict[str, str]:
    """Every file under ``docs/site/`` of ``root``: path relative to it → text."""
    directory = root / SITE_DIR
    return {
        path.relative_to(directory).as_posix(): path.read_bytes().decode("utf-8")
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


def _source(name: str) -> str:
    return (ROOT / name).read_bytes().decode("utf-8")


def _script(name: str) -> ModuleType:
    """A stdlib script of ``scripts/`` as a module (``scripts/`` is no package)."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --- The pages --------------------------------------------------------------------------------------------------------


def test_committed_pages_are_current() -> None:
    assert site_files(ROOT) == render(ROOT), "docs/site/ is stale: rerun uv run --group dev python -m codegen"


def test_rendering_is_deterministic() -> None:
    assert render(ROOT) == render(ROOT)


def test_pages_from_a_fixture_readme_and_guide() -> None:
    assert render_pages(FIXTURE_README, FIXTURE_GUIDE, pages=FIXTURE_OWN) == FIXTURE_PAGES


def test_a_github_file_link_becomes_a_site_link_once_the_site_has_the_file() -> None:
    pages = render_pages(FIXTURE_README, FIXTURE_GUIDE, extra=frozenset({"llms.txt"}), pages=FIXTURE_OWN)
    assert pages["for-ai-agents.md"] == "# For AI agents\n\nThe [`AGENTS.md`](guide.md) and [`llms.txt`](llms.txt).\n"


def test_a_site_link_becomes_a_relative_link() -> None:
    """A ``SITE_URL`` link in the README or the guide (shown as is on GitHub and PyPI) is the relative link on the
    site, so the strict build and the link checker check it (DEC-137)."""
    links = (
        f"[why]({SITE_URL}/#why), [long]({SITE_URL}/conveniences/#long-texts), [it]({SITE_URL}/testing/), "
        f"[guide]({SITE_URL}/guide/#testing), [llms]({SITE_URL}/llms.txt), [home]({SITE_URL}/)"
    )
    pages = render_pages(FIXTURE_README, FIXTURE_GUIDE, extra=frozenset({"llms.txt"}), pages=fixture_own(links))
    assert pages["testing.md"] == (
        "# Testing\n\n[why](index.md#why), [long](conveniences.md#long-texts), [it](testing.md), "
        "[guide](guide.md#testing), [llms](llms.txt), [home](index.md)\n"
    )
    files = {"index.md", "reference/types.md", "reference/errors.md", "examples/index.md", "llms.txt"}
    assert site._relative("reference/types.md", f"{SITE_URL}/reference/errors/#X", files) == "errors.md#X"
    assert site._relative("reference/types.md", f"{SITE_URL}/reference/types/#Y", files) == "#Y"
    assert site._relative("reference/types.md", f"{SITE_URL}/examples/", files) == "../examples/index.md"
    assert site._relative("reference/types.md", f"{SITE_URL}/llms.txt", files) == "../llms.txt"
    for url in (f"{SITE_URL}/nowhere/", f"{SITE_URL}/llms-full.txt", f"{SITE_URL}/reference/types"):
        with pytest.raises(SiteError, match="which is no page of the site"):
            site._relative("index.md", url, files)
    with pytest.raises(SiteError, match="AGENTS.md: a link to https://tgforge.riadov.app/gone/"):
        render_pages(FIXTURE_README, FIXTURE_GUIDE + f"\n[x]({SITE_URL}/gone/)\n", pages=FIXTURE_OWN)
    with pytest.raises(SiteError, match="docs/pages/testing.md: a link to https://tgforge.riadov.app/gone/"):
        render_pages(FIXTURE_README, FIXTURE_GUIDE, pages=fixture_own(f"[x]({SITE_URL}/gone/)"))


def served_file(path: str, files: dict[str, str] | set[str]) -> str | None:
    """The file of the site served at the site path ``path`` (without its leading ``/``), or ``None``: ``a/b.md`` and
    ``a/b/index.md`` are served at ``a/b/``, ``index.md`` at the empty path, any other file at its path."""
    if not path:
        candidates = ["index.md"]
    elif path.endswith("/"):
        candidates = [f"{path[:-1]}.md", f"{path}index.md"]
    else:
        candidates = [path]
    return next((name for name in candidates if name in files), None)


def site_link_problems(urls: list[str], files: dict[str, str]) -> list[str]:
    """Every ``SITE_URL`` link of ``urls`` that names no file of the site (``files``: path under ``docs/site/`` →
    text), or an anchor its Markdown page does not have. The site serves ``a/b.md`` and ``a/b/index.md`` at
    ``/a/b/``, ``index.md`` at ``/`` and any other file at its path."""
    problems: list[str] = []
    for url in urls:
        if not url.startswith(f"{SITE_URL}/"):
            problems.append(f"{url}: not on the site")
            continue
        path, _, anchor = url.removeprefix(f"{SITE_URL}/").partition("#")
        target = served_file(path, files)
        if target is None:
            problems.append(f"{url}: no such page")
        elif anchor and (not target.endswith(".md") or anchor not in anchors(files[target])):
            problems.append(f"{url}: no such anchor")
    return problems


def test_every_site_link_of_doc_and_llms_txt_resolves() -> None:
    """``python -m tgforge doc`` links a name outside the Bot API to its entry on the site, ``llms.txt`` links the
    site's pages (DEC-130, DEC-134, DEC-137): each names a generated page and one of its anchors."""
    files = site_files(ROOT)
    doc_links = sorted({entry.link for entry in _entries().values() if not entry.link.startswith(site.BOT_API)})
    assert len(doc_links) > 100
    assert site_link_problems(doc_links, files) == []
    index_links = link_targets(files["llms.txt"])
    assert len(index_links) > 50
    assert site_link_problems(index_links, files) == []
    broken = [f"{SITE_URL}/reference/types/#Nope", f"{SITE_URL}/nowhere/", f"{SITE_URL}/llms.txt#x", REPOSITORY]
    assert site_link_problems(broken, files) == [
        f"{SITE_URL}/reference/types/#Nope: no such anchor",
        f"{SITE_URL}/nowhere/: no such page",
        f"{SITE_URL}/llms.txt#x: no such anchor",
        f"{REPOSITORY}: not on the site",
    ]


def test_a_doc_link_that_is_not_its_entry_fails() -> None:
    sections = reference_sections(ROOT)
    errors = next(section for section in sections if section.title == "Errors")
    entry = errors.entries[0]
    errors.entries[0] = replace(entry, link=f"{SITE_URL}/reference/types/#{entry.name}")
    with pytest.raises(SiteError, match=f"{entry.name}: python -m tgforge doc links .*, not its reference entry"):
        reference_pages(sections)


def test_llms_files_are_copied_to_the_site() -> None:
    """``llms.txt`` and ``llms-full.txt`` at the site root, every per-topic file at ``llms/`` (DEC-118, DEC-163)."""
    assert LLMS_FILES == ("llms.txt", "llms-full.txt")
    topics = sorted(f"{LLMS_DIR}/{path.name}" for path in (ROOT / LLMS_DIR).iterdir())
    assert len(topics) > 30
    pages = render(ROOT)
    for name in (*LLMS_FILES, *topics):
        assert (ROOT / SITE_DIR / name).read_bytes() == (ROOT / name).read_bytes(), name
        assert pages[name] == _source(name)
    assert llms_files(ROOT) == {name: _source(name) for name in (*LLMS_FILES, *topics)}
    assert sorted(name for name in pages if name.startswith(f"{LLMS_DIR}/")) == topics
    assert MKDOCS["exclude_docs"].split()[-1] == f"/{LLMS_DIR}/"  # not pages: the build copies them as they are


def test_a_missing_llms_file_fails(tmp_path: Path) -> None:
    (tmp_path / "llms.txt").write_bytes(b"# tgforge\n")
    with pytest.raises(SiteError, match="llms-full.txt: missing at the repository root"):
        llms_files(tmp_path)
    (tmp_path / "llms-full.txt").write_bytes(b"# tgforge\n")
    with pytest.raises(SiteError, match="llms/: no per-topic file at the repository root"):
        llms_files(tmp_path)


def hand_written_pages() -> dict[str, str]:
    """The hand-written pages: from the README, the guide and ``docs/pages/`` (every page but the reference and the
    examples), the pages every language has."""
    other = (f"{REFERENCE_DIR}/", f"{EXAMPLES_DIR}/", *(f"{language}/" for language in LANGUAGES))
    return {
        name: text
        for name, text in render(ROOT).items()
        if not name.startswith((*other, f"{LLMS_DIR}/")) and name not in (*LLMS_FILES, ROBOTS)
    }


TOPIC_PAGES = (
    "calling-the-api.md",
    "handling-updates.md",
    "conveniences.md",
    "testing.md",
    "for-ai-agents.md",
    "package-layout.md",
    "versioning.md",
)
"""The topic pages, the README's sections before it became a front page (DEC-163), in reading order."""


def test_the_hand_written_pages() -> None:
    """The README is the index as it is, the guide ``guide.md``, and each file of ``docs/pages/`` a page of its name
    (DEC-163): the topic pages under the names they had as the README's sections, the page about the site and the
    privacy policy (DEC-164)."""
    pages = hand_written_pages()
    assert set(pages) == {"index.md", "guide.md", "about.md", "privacy.md", *TOPIC_PAGES}
    assert site.TOPIC_PAGES == TOPIC_PAGES
    assert set(site_pages(ROOT)) == {"about.md", "privacy.md", *TOPIC_PAGES}
    index = pages["index.md"]
    assert index.startswith("# tgforge\n\n**Telegram Bot API for Python")
    assert "> ⚠️ Early development" in index
    sections = [line for line in index.splitlines() if line.startswith("## ")]
    assert sections == ["## Why", "## Install", "## A complete bot", "## What's in it", "## Links", "## License"]
    assert index.endswith("/LICENSE)\n")
    assert pages["guide.md"].startswith("# Writing Telegram bots with tgforge\n")
    for name, text in pages.items():
        assert "<!-- generated" not in text and "<!-- /generated" not in text, name
        assert text.endswith("\n") and not text.endswith("\n\n"), name
        if name in TOPIC_PAGES:
            assert page_name(text.split("\n", 1)[0].removeprefix("# ")) == name


PAGES_OF_10_5_0 = [
    "index.md",
    "calling-the-api.md",
    "handling-updates.md",
    "conveniences.md",
    "testing.md",
    "for-ai-agents.md",
    "guide.md",
    "package-layout.md",
    "versioning.md",
]
"""The hand-written pages of the site as released in 10.5.0 (English, Ukrainian and Russian then)."""


def test_every_page_url_of_10_5_0_is_still_built() -> None:
    """Moving the README's sections to ``docs/pages/`` keeps every URL (DEC-163): each hand-written page of 10.5.0 is
    built under the same name in every language, with the same title anchor."""
    pages = render(ROOT)
    for language in ("", *(f"{language}/" for language in LANGUAGES)):
        for name in PAGES_OF_10_5_0:
            assert f"{language}{name}" in pages, (language, name)
            if name not in ("index.md", "guide.md"):
                assert anchors(pages[f"{language}{name}"])[0] == name.removesuffix(".md"), (language, name)


def test_a_page_whose_name_is_taken_or_a_missing_topic_page_fails() -> None:
    for name in ("index.md", "guide.md"):
        with pytest.raises(SiteError, match=f"docs/pages/{name}: the page {name} is taken"):
            render_pages(FIXTURE_README, FIXTURE_GUIDE, pages={**FIXTURE_OWN, name: "# Taken\n"})
    assert [name for name, _ in site.topic_pages(site_pages(ROOT))] == list(TOPIC_PAGES)
    with pytest.raises(SiteError, match="docs/pages/handling-updates.md: missing, a topic page of the site"):
        site.topic_pages(FIXTURE_OWN)


def test_every_heading_and_python_block_appears_once() -> None:
    pages = hand_written_pages()
    names = ["README.md", GUIDE, *(f"{PAGES_DIR}/{name}" for name in sorted(site_pages(ROOT)))]
    sources = "\n".join(_source(name) for name in names)
    assert Counter(title for text in pages.values() for _, title in headings(text)) == Counter(
        title for _, title in headings(sources)
    )
    python_blocks = re.compile(r"^```python\n.*?^```$", re.M | re.S)
    blocks = Counter(python_blocks.findall(sources))
    assert blocks and Counter(block for text in pages.values() for block in python_blocks.findall(text)) == blocks


def test_readme_links_point_to_the_site() -> None:
    pages = render(ROOT)
    assert "[guide for agents writing bots](for-ai-agents.md) shipped in the package" in pages["index.md"]
    assert "[`MockBot`](testing.md)" in pages["index.md"]
    assert "([the guide](guide.md), `src/tgforge/AGENTS.md` in the package)" in pages["for-ai-agents.md"]
    assert "[`llms.txt`](llms.txt)" in pages["index.md"]
    assert "[`llms-full.txt`](llms-full.txt)" in pages["for-ai-agents.md"]
    assert "[`llms-full.txt`](llms-full.txt)" in pages["guide.md"]
    text = "\n".join(text for name, text in pages.items() if is_page(name))
    assert "](#" not in pages["index.md"]
    assert f"{BLOB}/{GUIDE}" not in text
    assert f"{BLOB}/llms.txt" not in text
    assert f"{RAW}/llms-full.txt" not in text
    assert f"{REPOSITORY}#" not in text
    assert SITE_URL not in text  # every site link of the README and the guide is relative on the site


def test_an_unknown_readme_anchor_fails() -> None:
    with pytest.raises(SiteError, match="README.md: a link to #nowhere, which no heading has"):
        render_pages(FIXTURE_README + "\n[x](#nowhere)\n", FIXTURE_GUIDE, pages=FIXTURE_OWN)
    with pytest.raises(SiteError, match="AGENTS.md: a link to #testing-1"):
        render_pages(FIXTURE_README, FIXTURE_GUIDE + "\n[x](#testing-1)\n", pages=FIXTURE_OWN)
    with pytest.raises(SiteError, match="docs/pages/testing.md: a link to #long-texts, which no heading has"):
        render_pages(FIXTURE_README, FIXTURE_GUIDE, pages=fixture_own("[x](#long-texts)"))  # another page's anchor


@pytest.mark.parametrize(
    ("title", "anchor"),
    [
        ("Calling the API", "calling-the-api"),
        ("Bot options: defaults, retries, rate limit", "bot-options-defaults-retries-rate-limit"),
        ("Callback queries: auto-answer and safe edits", "callback-queries-auto-answer-and-safe-edits"),
        ("`AsyncBot` and long work", "asyncbot-and-long-work"),
        ("`send_message` — the call", "send_message-the-call"),
        ("A [link](https://example.com) here", "a-link-here"),
        ("Ünïcode  spaces -- and dashes", "unicode-spaces-and-dashes"),
    ],
)
def test_slugify_is_the_engines_rule(title: str, anchor: str) -> None:
    assert slugify(title) == anchor


def test_anchors_number_repeats_and_take_explicit_ones() -> None:
    text = "# State\n\n## State\n\n```python\n# State\n```\n\n## State\n\n### `send_message` { #send_message }\n"
    assert anchors(text) == ["state", "state_1", "state_2", "send_message"]


def test_write_removes_files_it_did_not_write(tmp_path: Path) -> None:
    directory = tmp_path / SITE_DIR
    (directory / "old" / "deeper").mkdir(parents=True)
    (directory / "old" / "deeper" / "renamed.md").write_bytes(b"# Renamed\n")
    (directory / "stray.md").write_bytes(b"# Stray\n")
    write(tmp_path, {"index.md": "# Index\n", "guide/page.md": "# Page\n"})
    assert site_files(tmp_path) == {"index.md": "# Index\n", "guide/page.md": "# Page\n"}
    assert not (directory / "old").exists()
    assert (directory / "index.md").read_bytes() == b"# Index\n"  # LF, no BOM


def _fixture_repository(root: Path, readme: str) -> None:
    (root / "README.md").write_bytes(readme.encode())
    (root / "spec").mkdir()
    for name in ("spec/bot_api.json", "spec/overrides.yaml"):
        (root / name).write_bytes((ROOT / name).read_bytes())
    (root / GUIDE).parent.mkdir(parents=True)
    (root / GUIDE).write_bytes(FIXTURE_GUIDE.encode())
    (root / "examples").mkdir()
    (root / "examples" / "echo.py").write_bytes(FIXTURE_EXAMPLE.encode())
    for name in (*LLMS_FILES, f"{LLMS_DIR}/topic.md"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(f"# {name}\n".encode())
    (root / PAGES_DIR).mkdir(parents=True)
    for name, text in FIXTURE_OWN.items():
        (root / PAGES_DIR / name).write_bytes(text.encode())
    for path, text in fixture_translations(readme).items():
        (root / I18N_DIR / path).parent.mkdir(parents=True, exist_ok=True)
        (root / I18N_DIR / path).write_bytes(text.encode())
    for language in LANGUAGES:  # no description translated (DEC-200)
        (root / I18N_DIR / language / site.GENERATED).write_bytes(b"# Empty.\n")


def fixture_translations(readme: str = FIXTURE_README) -> dict[str, str]:
    """A translation file of every hand-written page of ``readme`` and the fixture guide in every language: the
    English source with its fingerprint line, what ``--source`` writes."""
    sources = source_pages(readme, FIXTURE_GUIDE, FIXTURE_OWN)
    return {
        f"{language}/{page}": f"{fingerprint_line(page, source)}\n\n{source}"
        for language in LANGUAGES
        for page, source in sources.items()
    }


FIXTURE_EXAMPLE = '"""Echo bot: sends every text back.\n\nRun it:\n\n    python examples/echo.py\n"""\n\nprint("hi")\n'


def test_main_writes_the_pages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _fixture_repository(tmp_path, FIXTURE_README)
    monkeypatch.setattr(site, "ROOT", tmp_path)
    assert site.main([]) == 0
    pages = render_pages(FIXTURE_README, FIXTURE_GUIDE, extra=frozenset(LLMS_FILES), pages=FIXTURE_OWN)
    agents = FIXTURE_PAGES["for-ai-agents.md"].replace(f"{BLOB}/llms.txt", "llms.txt")
    assert pages == {**FIXTURE_PAGES, "for-ai-agents.md": agents}
    others = {
        **reference_pages(reference_sections(ROOT)),
        **example_pages(tmp_path),
        "llms.txt": "# llms.txt\n",
        "llms-full.txt": "# llms-full.txt\n",
        f"{LLMS_DIR}/topic.md": f"# {LLMS_DIR}/topic.md\n",
        ROBOTS: robots_txt(),
    }
    blocks = site.translated_blocks({language: {} for language in LANGUAGES})  # the blocks in each language
    translated = translated_pages(
        FIXTURE_README, FIXTURE_GUIDE, fixture_translations(), extra=frozenset(others), pages=FIXTURE_OWN, blocks=blocks
    )
    assert "| Скорочення | Викликає | Приймає | Що робить |" in translated["uk/guide.md"]
    assert site_files(tmp_path) == {**pages, **others, **translated}
    assert set(translated) == {f"{language}/{name}" for language in LANGUAGES for name in pages}
    assert set(example_pages(tmp_path)) == {"examples/index.md", "examples/echo.md"}


def test_main_fails_on_a_bad_readme(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _fixture_repository(tmp_path, "# tgforge\n\n[x](#nowhere)\n")
    monkeypatch.setattr(site, "ROOT", tmp_path)
    assert site.main([]) == 1
    assert "README.md: a link to #nowhere, which no heading has" in capsys.readouterr().err
    assert not (tmp_path / SITE_DIR).exists()


# --- The link checker -------------------------------------------------------------------------------------------------


def link_targets(text: str) -> list[str]:
    """Every link target of a page, read as the site step rewrites them (:func:`codegen.site.map_links`)."""
    targets: list[str] = []

    def record(url: str) -> str:
        targets.append(url)
        return url

    map_links(text, record)
    return targets


def link_problems(files: dict[str, str]) -> list[str]:
    """Every broken relative link of the site's Markdown pages (DEC-139).

    A relative link (no scheme) must name an existing file of the site, relative to its page; its ``#anchor`` (also
    on the same page) must be one of :func:`codegen.site.anchors` of the target page. Links in code are not links.
    A link starting with ``/`` is a path on the site (:func:`served_file`), the form a translated page links an
    English page with (DEC-142); a relative link of a translated page must stay in its language's directory, since
    each language is built from its own ``docs_dir`` (the engine takes ``../index.md`` as the language's own home).
    """
    problems: list[str] = []
    ids: dict[str, set[str]] = {}  # each page's anchors, computed once
    for name, text in files.items():
        if not name.endswith(".md"):
            continue
        language = name.split("/", 1)[0] if name.split("/", 1)[0] in LANGUAGES else None
        for url in link_targets(text):
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//", url):
                continue
            path, _, anchor = url.partition("#")
            if path.startswith("/"):
                target = served_file(path[1:], files) or path
            else:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
                if language and not target.startswith(f"{language}/"):
                    problems.append(f"{name}: {url}: leaves {language}/; link an English page by its site path")
                    continue
            if target not in files:
                problems.append(f"{name}: {url}: no such file")
            elif anchor and (
                not target.endswith(".md") or anchor not in ids.setdefault(target, set(anchors(files[target])))
            ):
                problems.append(f"{name}: {url}: no such anchor")
    return problems


def test_every_link_of_the_site_resolves() -> None:
    pages = render(ROOT)
    assert link_problems(pages) == []
    assert sum(len(link_targets(text)) for text in pages.values()) > 10


def test_link_checker_fails() -> None:
    files = {
        "index.md": "# Home\n\n## Why `this`\n\n[a](#why-this) [b](#gone) [c](page.md#top) [d](page.md#nope)\n",
        "sub/page.md": "# Top\n\n[e](../index.md#why-this) [f](../missing.md) [g](../llms.txt) [h](notes.txt#x)\n",
        "page.md": "# Top\n\n`[i](#in-code)` [j](https://example.com/#x) [k](mailto:a@b.c)\n\n```\n[l](#fenced)\n```\n",
        "forms.md": (
            "# Forms\n\n[n](b.txt \"a title\") [o](<c.txt>) ![p](d.png) [q](llms.txt 'ok')\n\n"
            "<e.txt> <https://example.com> <llms.txt> [y][r] `<f.txt>`\n\n"
            '[r]: missing.txt\n[s]: <index.md#why-this> "title"\n   [t]: #forms\n'
        ),
        "llms.txt": "[m](#not-markdown)\n",
    }
    assert link_problems(files) == [
        "index.md: #gone: no such anchor",
        "index.md: page.md#nope: no such anchor",
        "sub/page.md: ../missing.md: no such file",
        "sub/page.md: notes.txt#x: no such file",
        "forms.md: b.txt: no such file",
        "forms.md: c.txt: no such file",
        "forms.md: d.png: no such file",
        "forms.md: e.txt: no such file",
        "forms.md: missing.txt: no such file",
    ]


def test_link_checker_over_the_languages() -> None:
    """A translated page links English pages by their site path and stays in its directory otherwise (DEC-142)."""
    files = {
        "index.md": "# Home\n\n## Why\n",
        "reference/types.md": "# Types\n\n### `Message` { #Message }\n",
        "uk/index.md": (
            "# Головна { #home }\n\n[a](/) [b](/reference/types/#Message) [c](/#why) [d](page.md) [e](#home)\n\n"
            "[f](/reference/types/#Nope) [g](/nowhere/) [h](../index.md) [i](../reference/types.md#Message)\n"
        ),
        "uk/page.md": "# Page\n\n[j](index.md#home) [k](/uk/#home) [l](index.md#gone)\n",
    }
    assert link_problems(files) == [
        "uk/index.md: /reference/types/#Nope: no such anchor",
        "uk/index.md: /nowhere/: no such file",
        "uk/index.md: ../index.md: leaves uk/; link an English page by its site path",
        "uk/index.md: ../reference/types.md#Message: leaves uk/; link an English page by its site path",
        "uk/page.md: index.md#gone: no such anchor",
    ]


def test_map_links_changes_only_link_targets() -> None:
    text = (
        '[a](x.md "t") `[b](x.md)` ``[c](x.md) ` `` <x.md> [d](<x.md>)\n[r]: x.md\n`[s]: x.md`\n\n```\n[e](x.md)\n```\n'
    )
    assert map_links(text, lambda url: url.replace("x", "y")) == (
        '[a](y.md "t") `[b](x.md)` ``[c](x.md) ` `` <y.md> [d](<y.md>)\n[r]: y.md\n`[s]: x.md`\n\n```\n[e](x.md)\n```\n'
    )


def test_links_in_code_spans_are_not_rewritten() -> None:
    own = fixture_own(f"Neither `[x](#why)` nor ``[y]({SITE_URL}/#why)``, but [z]({SITE_URL}/#why).")
    assert render_pages(FIXTURE_README, FIXTURE_GUIDE, pages=own)["testing.md"] == (
        f"# Testing\n\nNeither `[x](#why)` nor ``[y]({SITE_URL}/#why)``, but [z](index.md#why).\n"
    )


# --- The reference ----------------------------------------------------------------------------------------------------

ENTRY_HEADING = re.compile(r"^### `([^`]+)` \{ #([^ }]+) \}$", re.M)


def reference() -> dict[str, str]:
    """The reference pages: page path → text."""
    return {name: text for name, text in render(ROOT).items() if name.startswith(f"{REFERENCE_DIR}/")}


def reference_entries() -> dict[str, str]:
    """Every entry of the reference pages: its name → its text (the heading to the next entry)."""
    found: dict[str, str] = {}
    for text in reference().values():
        parts = ENTRY_HEADING.split(text)
        for name, anchor, body in zip(parts[1::3], parts[2::3], parts[3::3], strict=True):
            assert anchor == name and name not in found, name
            found[name] = body
    return found


def test_reference_pages_are_the_sections_of_the_reference() -> None:
    """A page per section of :func:`codegen.llms.reference_sections`, with the entries ``llms-full.txt`` holds."""
    sections = [section.title for section in reference_sections(ROOT)]
    assert list(reference()) == [f"{REFERENCE_DIR}/{page_name(title)}" for title in sections]
    assert nav_pages(MKDOCS["nav"])[-len(sections) :] == list(reference())
    names = [entry.name for section in reference_sections(ROOT) for entry in section.entries]
    assert [name for text in reference().values() for name in ENTRY_HEADING.findall(text)] == [
        (name, name) for name in names
    ]
    in_full = re.findall(r"^## `([^`]+)`$", _source("llms-full.txt"), re.M)
    assert len(in_full) == len(names) and set(in_full) == set(names)


def test_every_name_has_exactly_one_entry() -> None:
    entries = _entries()
    headings_found = [name for text in reference().values() for name, _ in ENTRY_HEADING.findall(text)]
    assert sorted(headings_found) == sorted({entry.name for entry in entries.values()})
    assert len(headings_found) == len(set(headings_found))
    names = set(headings_found)
    assert {python_name(method.name) for method in SPEC.methods} <= names
    assert {typedef.name for typedef in SPEC.types} <= names
    assert {shortcut.name for shortcut in load_overrides(ROOT / "spec" / "overrides.yaml").shortcuts} <= names
    assert {cls.__name__ for _, _, cls in NAMED_ERRORS} <= names


def test_reference_anchors_are_the_names_unique_over_the_site() -> None:
    explicit = Counter()
    for name, text in render(ROOT).items():
        if is_page(name):
            page_anchors = anchors(text)
            explicit.update(anchor for _, anchor in ENTRY_HEADING.findall(text))
            if name.startswith(f"{REFERENCE_DIR}/"):
                assert page_anchors == [
                    slugify(text.split("\n", 1)[0][2:]),
                    *(a for _, a in ENTRY_HEADING.findall(text)),
                ]
    assert explicit and max(explicit.values()) == 1


def test_an_entry_shows_what_doc_shows() -> None:
    found = reference_entries()
    for entry in {entry.name: entry for entry in _entries().values()}.values():
        body = found[entry.name]
        kind, signature = body.strip("\n").split("\n\n", 2)[:2]
        assert kind == f"{entry.kind[:1].upper()}{entry.kind[1:]}.", entry.name
        assert signature == f"```python\n{_signature_text(entry)}\n```", entry.name
        link = f"[Bot API docs]({entry.link})"
        assert (link in body) is entry.link.startswith("https://core.telegram.org/bots/api#"), entry.name
        if hint(entry):
            assert "\n\nWhat to do: " in body, entry.name
        assert "DEC-" not in body, entry.name


def test_send_message_entry() -> None:
    body = reference_entries()["send_message"]
    assert body.startswith("\n\nBot API method sendMessage; awaited on AsyncBot.\n\n```python\nbot.send_message(\n")
    assert "\n\nUse this method to send text messages." in body
    assert "\n\nParameters:\n\n- `chat_id`: Optional. Unique identifier" in body
    assert "\n- `text`: Text of the message to be sent" in body
    assert "\n- `split`: `True` returns the list of messages sent" in body
    assert body.endswith("\n\n[Bot API docs](https://core.telegram.org/bots/api#sendmessage)\n\n")


def test_named_error_entry_has_its_hint() -> None:
    found = reference_entries()
    for _, _, cls in NAMED_ERRORS:
        assert f"\n\nWhat to do: {markdown(cls.hint)}\n" in found[cls.__name__], cls.__name__


def test_every_example_is_the_python_block_of_its_entry() -> None:
    found = reference_entries()
    examples = 0
    for entry in {entry.name: entry for entry in _entries().values()}.values():
        doc = _docstring(entry)
        for match in re.finditer(r"^Example::\n\n((?:(?: {4}.*)?\n)+)", doc + "\n", re.M):
            block = textwrap.dedent(match[1]).strip("\n")
            assert f"\n\nExample:\n\n```python\n{block}\n```" in found[entry.name], entry.name
            examples += 1
    assert examples > 100


def test_roles_and_names_link_their_entries() -> None:
    found = reference_entries()
    assert "Calls [`send_message`](bot-api-methods.md#send_message) (sendMessage)" in found["reply_to"]
    assert "[`Message`](types.md#Message)" in found["broadcast"]
    assert "[`TooManyRequests`](errors.md#TooManyRequests)" in found["broadcast"]
    assert "[`call`](other-bot-members-and-decorators.md#call)" in found["Bot"]  # Bot's members are the bot's
    assert "[`join`](#html.join)" in found["html.Html"]  # a helper's module
    assert "`close`" in found["SqliteStorage"] and "[`close`]" not in found["SqliteStorage"]  # its own member
    assert "`state`" in found["Context"] and "[`state`]" not in found["Context"]
    assert "](#send_message)" not in found["send_message"]  # never to itself
    links = [url for text in reference().values() for url in link_targets(text) if "://" not in url]
    assert len(links) > 500


@pytest.mark.parametrize(
    ("owner", "name", "role", "url"),
    [
        ("reply_to", "send_message", True, "bot-api-methods.md#send_message"),
        ("reply_to", "Bot.send_message", True, "bot-api-methods.md#send_message"),
        ("reply_to", "tgforge.bot.Bot", True, "other-classes-and-functions.md#Bot"),
        ("reply_to", "tgforge.types.Message", False, "types.md#Message"),
        ("reply_to", "Message", False, "types.md#Message"),
        ("reply_to", "bot.send_message", False, "bot-api-methods.md#send_message"),
        ("reply_to", "data", False, None),  # a plain word as a literal
        ("reply_to", "data", True, "other-bot-members-and-decorators.md#data"),
        ("reply_to", "reply_to", True, None),  # itself
        ("reply_to", "Message.text", True, None),  # not an entry
        ("Context", "state", True, None),  # its own member
        ("Context", "Message", True, "types.md#Message"),
        ("html.Html", "join", True, "#html.join"),
        ("Bot", "call", True, "other-bot-members-and-decorators.md#call"),
    ],
)
def test_linker(owner: str, name: str, role: bool, url: str | None) -> None:
    entries = _entries()
    pages = {
        entry.name: f"{REFERENCE_DIR}/{page_name(section.title)}"
        for section in reference_sections(ROOT)
        for entry in section.entries
    }
    link = site._linker(entries[owner], pages[owner], entries, pages)
    assert link(name, role) == url


def test_every_link_of_the_reference_resolves() -> None:
    pages = render(ROOT)
    assert link_problems(pages) == []
    broken = {**pages, "reference/shortcuts.md": pages["reference/shortcuts.md"] + "\n[x](types.md#NoSuchType)\n"}
    assert link_problems(broken) == ["reference/shortcuts.md: types.md#NoSuchType: no such anchor"]


# --- The examples -----------------------------------------------------------------------------------------------------

SOURCE_BLOCK = re.compile(r"^```python\n(.*?)^```$", re.M | re.S)


def example_files(root: Path) -> list[Path]:
    """Every file of ``examples/`` (Python's caches aside)."""
    directory = root / "examples"
    return sorted(path for path in directory.rglob("*") if path.is_file() and "__pycache__" not in path.parts)


def test_every_example_file_is_on_its_page_with_its_exact_source() -> None:
    pages = render(ROOT)
    files = example_files(ROOT)
    assert len(files) >= 10
    for path in files:
        relative = path.relative_to(ROOT / "examples")
        page = pages[f"{EXAMPLES_DIR}/{relative.parts[0].removesuffix('.py')}.md"]
        source = path.read_bytes().decode("utf-8")
        assert SOURCE_BLOCK.findall(page).count(source) == 1, relative
        assert f"[`examples/{relative.as_posix()}`]({BLOB}/examples/{relative.as_posix()}) on GitHub:" in page


def test_the_examples_index_lists_every_example() -> None:
    pages = render(ROOT)
    llms_lines = _source("llms.txt").split("## Examples\n\n", 1)[1].split("\n\n", 1)[0].splitlines()
    index = pages[f"{EXAMPLES_DIR}/index.md"]
    items = [line for line in index.splitlines() if line.startswith("- ")]
    assert len(items) == len(examples(ROOT)) == len(llms_lines)
    for item, example, llms_line in zip(items, examples(ROOT), llms_lines, strict=True):
        page = f"{example.name.removesuffix('.py')}.md"
        assert item == f"- [`{example.shown}`]({page}): {prose(example.summary)}"
        assert llms_line.endswith(f": {example.summary}")  # the same first line as llms.txt
        assert pages[f"{EXAMPLES_DIR}/{page}"].startswith(f"# `{example.shown}`\n\n{prose(example.docstring)}\n\n")


def test_a_directory_example_is_one_page_main_first() -> None:
    page = render(ROOT)[f"{EXAMPLES_DIR}/routers.md"]
    assert [line for line in page.splitlines() if line.startswith("## ")] == [
        "## `main.py`",
        "## `catalog.py`",
        "## `welcome.py`",
    ]
    assert f"[`examples/routers/`]({REPOSITORY}/tree/main/examples/routers) on GitHub" in page


def test_a_new_example_gets_a_page_and_must_be_listed_in_nav(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "examples", tmp_path / "examples", ignore=shutil.ignore_patterns("__pycache__"))
    new = '"""A new bot: says hi.\n\nIt shows `Bot`."""\n\nprint("hi")\n'
    (tmp_path / "examples" / "new_bot.py").write_bytes(new.encode())
    (tmp_path / "examples" / "shop").mkdir()
    (tmp_path / "examples" / "shop" / "main.py").write_bytes(b'"""A shop: its main."""\n')
    (tmp_path / "examples" / "shop" / "cart.py").write_bytes(b'"""The cart."""\n')
    pages = example_pages(tmp_path)
    assert pages["examples/new_bot.md"] == (
        "# `new_bot.py`\n\nA new bot: says hi.\n\nIt shows `Bot`.\n\n"
        f"[`examples/new_bot.py`]({BLOB}/examples/new_bot.py) on GitHub:\n\n```python\n{new}```\n"
    )
    assert "- [`new_bot.py`](new_bot.md): A new bot: says hi." in pages["examples/index.md"]
    assert re.findall(r"^## `(.+)`$", pages["examples/shop.md"], re.M) == ["main.py", "cart.py"]
    site_pages = {name for name in {**render(ROOT), **pages} if is_page(name)}
    assert all_nav_problems(site_pages) == [
        "examples/new_bot.md: a page outside nav",
        "examples/shop.md: a page outside nav",
    ]


@pytest.mark.parametrize(
    ("name", "source", "message"),
    [
        ("index.py", '"""Taken."""\n', "its page examples/index.md is taken"),
        ("fence.py", '"""Fence."""\nX = """\n```\n"""\n', "a fence line in the source"),
        ("no_newline.py", '"""No newline."""', "no final newline"),
        ("tab.py", '"""Tab."""\nif True:\n\tpass\n', "a tab in the source"),
    ],
)
def test_an_example_the_site_cannot_show_fails(tmp_path: Path, name: str, source: str, message: str) -> None:
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / name).write_bytes(source.encode())
    with pytest.raises(SiteError, match=message):
        example_pages(tmp_path)


@pytest.mark.parametrize(
    ("doc", "converted"),
    [
        ("One line with `code`.", "One line with `code`."),
        ("Joined\nlines *here* and _there_.", "Joined lines *here* and _there_."),
        ("See [a link](https://example.com).", "See [a link](https://example.com)."),
        ("At https://example.com/x, or <https://a.b>.", "At <https://example.com/x>, or <https://a.b>."),
        ("Not `https://in.code` nor ![i](https://i.png).", "Not `https://in.code` nor ![i](https://i.png)."),
        ("Steps:\n1. first\n2. second\n   more", "Steps:\n1. first\n2. second more"),
        ("Kinds:\n\n- one\n- two\n  wrapped\n* three", "Kinds:\n\n- one\n- two wrapped\n* three"),
        ("Run it:\n\n    BOT_TOKEN=x python a.py", "Run it:\n\n```text\nBOT_TOKEN=x python a.py\n```"),
        (
            "Flask:\n\n    @app.post('/')\n    def view():\n\n        return ''",
            ("Flask:\n\n```python\n@app.post('/')\ndef view():\n\n    return ''\n```"),
        ),
        ("A:\n\n    a \\\n        b\n\nThen.", "A:\n\n```text\na \\\n    b\n```\n\nThen."),
    ],
)
def test_prose(doc: str, converted: str) -> None:
    assert prose(doc) == converted


# --- mkdocs.yml -------------------------------------------------------------------------------------------------------


def nav_pages(nav: list[Any]) -> list[str]:
    """Every page path of a ``nav``, in order (sections flattened, external links skipped)."""
    pages: list[str] = []
    for entry in nav:
        value = next(iter(entry.values())) if isinstance(entry, dict) else entry
        if isinstance(value, list):
            pages += nav_pages(value)
        elif "://" not in value:
            pages.append(value)
    return pages


def nav_problems(nav: list[Any], pages: set[str]) -> list[str]:
    """What is wrong between a ``nav`` and the Markdown pages of the site."""
    listed = nav_pages(nav)
    problems = [f"{page}: in nav, no such page" for page in listed if page not in pages]
    problems += [f"{page}: listed twice in nav" for page in sorted({page for page in listed if listed.count(page) > 1})]
    problems += [f"{page}: a page outside nav" for page in sorted(pages - set(listed))]
    return problems


def load_config(name: str, root: Path = ROOT) -> dict[str, Any]:
    """A configuration as the engine reads it: an ``INHERIT``-ed parent merged under it, mappings merged and lists
    and scalars replaced (``zensical.config._merge_inherited``)."""
    config: dict[str, Any] = yaml.safe_load((root / name).read_text(encoding="utf-8"))
    if "INHERIT" not in config:
        return config

    def merged(parent: dict[str, Any], child: dict[str, Any]) -> dict[str, Any]:
        result = dict(parent)
        for key, value in child.items():
            both = isinstance(result.get(key), dict) and isinstance(value, dict)
            result[key] = merged(result[key], value) if both else value
        return result

    parent = posixpath.normpath(posixpath.join(posixpath.dirname(name), config.pop("INHERIT")))
    return merged(load_config(parent, root), config)


def language_pages(pages: set[str], language: str) -> set[str]:
    """The pages of one language's ``docs_dir``: English the pages outside every ``<lang>/``, a translated language
    its own, relative to its directory."""
    if language == "en":
        return {page for page in pages if page.split("/", 1)[0] not in LANGUAGES}
    return {page.removeprefix(f"{language}/") for page in pages if page.startswith(f"{language}/")}


def all_nav_problems(pages: set[str]) -> list[str]:
    """:func:`nav_problems` of every language's configuration against its pages, a translated page with its
    language's directory."""
    problems: list[str] = []
    pages = {page for page in pages if is_page(page)}
    for language, name in CONFIGS.items():
        prefix = "" if language == "en" else f"{language}/"
        found = nav_problems(load_config(name)["nav"], language_pages(pages, language))
        problems += [f"{prefix}{problem}" for problem in found]
    return problems


def test_nav_lists_every_page_once() -> None:
    pages = {name for name in render(ROOT) if is_page(name)}
    assert all_nav_problems(pages) == []
    assert nav_problems(MKDOCS["nav"], language_pages(pages, "en")) == []
    for name in CONFIGS.values():
        assert nav_pages(load_config(name)["nav"])[0] == "index.md", name
    assert all_nav_problems({*pages, "uk/new.md", "ru/index.md"}) == ["uk/new.md: a page outside nav"]


def test_every_language_has_every_hand_written_page() -> None:
    """Each language has the hand-written pages (the README, the guide, docs/pages/), and only those (DEC-142), each
    from its translation in ``docs/i18n/`` (a missing one fails the step, ``tests/test_i18n.py``): no page of a language
    is English."""
    pages = render(ROOT)
    hand_written = set(hand_written_pages())  # with the guide and the site's own pages
    assert LANGUAGES == ("uk", "ru", "pl")
    assert {name for name in pages if name.split("/", 1)[0] in LANGUAGES} == {
        f"{language}/{name}" for language in LANGUAGES for name in hand_written
    }
    assert set(site.translations(ROOT)) == {f"{language}/{name}" for language in LANGUAGES for name in hand_written}
    for language in LANGUAGES:
        for name in hand_written:
            assert pages[f"{language}/{name}"].partition("\n")[0] != pages[name].partition("\n")[0], (language, name)
    assert "](llms.txt)" in pages["for-ai-agents.md"]
    assert "](/llms.txt)" in pages["uk/for-ai-agents.md"]  # an English-only file by its site path
    assert site.english_link("index.md") == "/"
    assert site.english_link("reference/types.md", "Message") == "/reference/types/#Message"
    assert site.english_link("examples/index.md") == "/examples/"


PUBLISHER = [
    "Riadov Systems Vladyslav Riadov<br>",
    "ul. Jana Ostroroga 1a/28<br>",
    "64-100 Leszno<br>",
    "Polska",
    "NIP: 6972395549<br>",
    "REGON: 526790012<br>",
]
"""The publisher's legal details (from riadov.systems), on the page about the site in every language (DEC-155)."""
EMAIL = "support@riadov.systems"


PRIVACY_LABELS = {"en": "Privacy", "uk": "Конфіденційність", "ru": "Конфиденциальность", "pl": "Prywatność"}
"""The footer label of the privacy policy in every language (DEC-164)."""


def copyright_line(language: str, label: str) -> str:
    """The footer line of ``language`` (``copyright``, DEC-155, DEC-164): the publisher, the email, the page about the
    site by its site path, ``label`` its title in that language's ``nav``, and the privacy policy."""
    prefix = "" if language == "en" else f"/{language}"
    return (
        f'© Riadov Systems Vladyslav Riadov · <a href="mailto:{EMAIL}">{EMAIL}</a>'
        f' · <a href="{prefix}/about/">{label}</a> · <a href="{prefix}/privacy/">{PRIVACY_LABELS[language]}</a>'
    )


def about_label(config: dict[str, Any]) -> str:
    """The title of the page about the site in a language's ``nav`` (a top-level entry)."""
    [label] = [next(iter(entry)) for entry in config["nav"] if list(entry.values()) == ["about.md"]]
    return label


def test_the_page_about_the_site() -> None:
    """The publisher and the privacy note (DEC-155): ``docs/pages/about.md``, a page of every language, after
    "Versioning" in every ``nav`` (the reference stays last in English), linked from the footer line of every language;
    the legal details the same in every language."""
    assert "about.md" in site_pages(ROOT)
    pages = render(ROOT)
    for language, name in CONFIGS.items():
        prefix = "" if language == "en" else f"{language}/"
        text = pages[f"{prefix}about.md"]
        assert all(line in text.splitlines() for line in PUBLISHER), language
        assert f"[{EMAIL}](mailto:{EMAIL})" in text, language
        assert "(privacy.md)" in text, language  # the short summary links to the policy (DEC-164)
        assert anchors(text) == ["about-this-site", "publisher", "privacy"], language
        config = load_config(name)
        label = about_label(config)
        assert nav_pages(config["nav"])[nav_pages(config["nav"]).index("versioning.md") + 1] == "about.md", name
        assert config["copyright"] == copyright_line(language, label), name
    english = pages["about.md"]
    for statement in ("No cookies", "no analytics", "no requests to third parties", "access logs for 30 days"):
        assert statement in english
    assert "http" not in english  # nothing to load, no link out but the email


PRIVACY_ANCHORS = [
    "privacy-policy",
    "controller",
    "what-is-processed",
    "stored-in-your-browser",
    "purpose-and-legal-basis",
    "retention",
    "recipients-and-processors",
    "transfers-outside-the-eea",
    "your-rights",
    "contact",
    "version",
]
"""The sections of the privacy policy, the notice of Art. 13 GDPR (DEC-164), in every language."""


def test_the_privacy_policy() -> None:
    """The privacy policy (DEC-164): ``docs/pages/privacy.md``, a page of every language right after the page about
    the site in every ``nav``, with the controller's details of the page about the site, the facts of the site as
    built (the access log, 30 days, Art. 6(1)(f), Cloudflare and Contabo, the stored keys, the complaint to the Prezes
    UODO) and the same anchors in every language."""
    assert "privacy.md" in site_pages(ROOT)
    pages = render(ROOT)
    for language, name in CONFIGS.items():
        prefix = "" if language == "en" else f"{language}/"
        text = pages[f"{prefix}privacy.md"]
        assert all(line in text.splitlines() for line in PUBLISHER), language
        assert f"[{EMAIL}](mailto:{EMAIL})" in text, language
        assert anchors(text) == PRIVACY_ANCHORS, language
        for fact in (
            "nginx",
            "fail2ban",
            "31",
            "**",  # the right to object, presented separately (Art. 21(4))
            "21(1)" if language != "pl" else "art. 21 ust. 1",
            "77",
            "6(1)(f)" if language != "pl" else "art. 6 ust. 1 lit. f",
            "Cloudflare, Inc.",
            "Contabo GmbH",
            "`localStorage`",
            "`tgforge.language`",
            "`X-Forwarded-For`",
            "Urzędu Ochrony Danych Osobowych",  # the Prezes UODO, declined in Polish
            "ul. Stawki 2, 00-193 Warszawa",
            "https://www.cloudflare.com/cloudflare-customer-dpa/",
            "2026",
        ):
            assert fact in text, (language, fact)
        config = load_config(name)
        nav = nav_pages(config["nav"])
        assert nav[nav.index("about.md") + 1] == "privacy.md", name
    english = " ".join(pages["privacy.md"].split())
    statements = (
        "No cookies are set, neither by the site nor by Cloudflare",
        "no analytics",
        "no requests to third parties",
        "Art. 13",
        "about 30 days",
        # the maintainer's answers (2026-12-12): the server's location and the processor's agreement
        "in a data centre in Germany",
        "under a data processing agreement (Art. 28 GDPR)",
        "The server and its logs are in Germany.",
    )
    for statement in (*statements, "**Right to object.**"):
        assert statement in english, statement


def test_the_sites_own_pages(tmp_path: Path) -> None:
    """A page of ``docs/pages/`` is a hand-written page of the site root (DEC-155, DEC-163): its links are its own
    anchors only, translated like the others, its name must be free, its file UTF-8 without a BOM."""
    own = {
        **FIXTURE_OWN,
        "about.md": "# About\n\n## Privacy\n\n[p](#privacy) [t](https://tgforge.riadov.app/testing/)\n",
    }
    pages = render_pages(FIXTURE_README, FIXTURE_GUIDE, pages=own)
    assert pages["about.md"] == "# About\n\n## Privacy\n\n[p](#privacy) [t](testing.md)\n"
    assert set(source_pages(FIXTURE_README, FIXTURE_GUIDE, own)) == {*FIXTURE_PAGES, "about.md"}
    with pytest.raises(SiteError, match=r"^docs/pages/about\.md: a link to #why, which no heading has"):
        render_pages(FIXTURE_README, FIXTURE_GUIDE, pages={**FIXTURE_OWN, "about.md": "# About\n\n[w](#why)\n"})
    with pytest.raises(SiteError, match=r"^docs/pages/guide\.md: the page guide\.md is taken"):
        render_pages(FIXTURE_README, FIXTURE_GUIDE, pages={"guide.md": "# Guide\n"})
    sources = {
        f"{language}/{page}": f"{fingerprint_line(page, source)}\n\n{source}"
        for language in LANGUAGES
        for page, source in source_pages(FIXTURE_README, FIXTURE_GUIDE, own).items()
    }
    translated = translated_pages(FIXTURE_README, FIXTURE_GUIDE, sources, pages=own)
    assert translated["uk/about.md"] == "# About\n\n## Privacy\n\n[p](#privacy) [t](testing.md)\n"
    del sources["pl/about.md"]
    with pytest.raises(SiteError, match="pl/about.md: missing"):
        translated_pages(FIXTURE_README, FIXTURE_GUIDE, sources, pages=own)
    assert site_pages(tmp_path) == {}
    (tmp_path / PAGES_DIR).mkdir(parents=True)
    (tmp_path / PAGES_DIR / "about.md").write_bytes(b"# About\n")
    (tmp_path / PAGES_DIR / "notes.txt").write_bytes(b"not a page")
    assert site_pages(tmp_path) == {"about.md": "# About\n"}
    (tmp_path / PAGES_DIR / "about.md").write_bytes(b"\xef\xbb\xbf# About\n")
    with pytest.raises(SiteError, match=r"docs/pages/about\.md: not UTF-8 without a BOM"):
        site_pages(tmp_path)


def test_write_removes_a_stray_translated_page(tmp_path: Path) -> None:
    (tmp_path / SITE_DIR / "uk").mkdir(parents=True)
    (tmp_path / SITE_DIR / "uk" / "stray.md").write_bytes(b"# Stray\n")
    pages = {"index.md": "# Index\n", "uk/index.md": "# Головна\n", "ru/index.md": "# Главная\n"}
    write(tmp_path, pages)
    assert site_files(tmp_path) == pages


def test_language_configs() -> None:
    """Each translated language: its own ``docs_dir``, ``site_dir`` and ``site_url`` under ``/<lang>/``, its theme
    language, the English theme otherwise (``INHERIT``), and the same switcher in every language (DEC-142)."""
    alternate = [
        {"name": "English", "link": "/", "lang": "en"},
        {"name": "Українська", "link": "/uk/", "lang": "uk"},
        {"name": "Русский", "link": "/ru/", "lang": "ru"},
        {"name": "Polski", "link": "/pl/", "lang": "pl"},
    ]
    assert MKDOCS["extra"]["alternate"] == alternate
    assert [entry["lang"] for entry in alternate] == list(CONFIGS)
    assert MKDOCS["exclude_docs"].split() == [*(f"/{language}/" for language in LANGUAGES), f"/{LLMS_DIR}/"]
    assert MKDOCS["theme"]["custom_dir"] == "docs/overrides"  # the switcher's partial, outside docs/site/
    assert sorted(path.relative_to(OVERRIDES).as_posix() for path in OVERRIDES.rglob("*")) == [
        "assets",
        "assets/images",
        "assets/images/favicon.svg",
        "assets/images/logo.png",
        "assets/images/og.png",
        "main.html",
        "partials",
        "partials/alternate.html",
        "partials/copyright.html",
        "partials/logo.html",
    ]
    switcher = (OVERRIDES / "partials" / "alternate.html").read_text(encoding="utf-8")
    assert not re.search(r"https?:|//|url\(|@import|<script", switcher)  # no third-party request (DEC-139)
    assert "config.extra.english_only" in switcher
    for language in LANGUAGES:
        name = CONFIGS[language]
        own = yaml.safe_load((ROOT / name).read_text(encoding="utf-8"))
        assert own["INHERIT"] == "mkdocs.yml"
        assert "extra" not in own, name  # the switcher is inherited, so it cannot differ
        config = load_config(name)
        assert config["extra"]["alternate"] == alternate
        assert config["site_url"] == f"{SITE_URL}/{language}/"
        assert config["docs_dir"] == f"{SITE_DIR}/{language}"
        assert config["site_dir"] == f"build/site/{language}"
        assert config["theme"]["language"] == language
        assert config["theme"]["font"] is False
        assert config["theme"]["custom_dir"] == MKDOCS["theme"]["custom_dir"]
        english, translated = MKDOCS["theme"]["palette"], config["theme"]["palette"]
        assert [{**entry, "toggle": entry["toggle"]["icon"]} for entry in translated] == [
            {**entry, "toggle": entry["toggle"]["icon"]} for entry in english
        ]
        assert all(t["toggle"]["name"] != e["toggle"]["name"] for t, e in zip(translated, english, strict=True))
        assert config["extra"]["social"] == MKDOCS["extra"]["social"]
        assert not {"repo_url", "google_analytics", "plugins", "extra_javascript", "extra_css"} & set(config)


def test_the_override_requests_nothing() -> None:
    """No file of the theme override makes the browser fetch anything (DEC-139): no URL, ``url(`` or ``@import`` but
    a ``data:`` one, no script but the one inline script of ``main.html`` (DEC-154) and its JSON-LD block, data the
    browser never runs (DEC-200)."""
    for path in OVERRIDES.rglob("*.html"):
        text = path.read_text(encoding="utf-8")
        if path == OVERRIDES / "main.html":
            assert text.count("<script") == 2 and "<script>(function () {" in text
            text = text.replace("<script>", "")
            (data,) = re.findall(r'^ *<script type="application/ld\+json">.*</script>\n', text, re.M)
            assert data.strip() == JSON_LD
            text = text.replace(data, "")
            text = re.sub(r'"https://schema\.org"|og:url', "", text)
        assert not re.search(r"https?:|//|@import|<script|\bsrc=\"(?!\{\{)", text), path
        assert re.findall(r"url\(\s*['\"]?(?!data:)", text) == [], path


def test_the_logo_in_the_colours_of_the_flag() -> None:
    """The logo (DEC-151): the theme's icon inlined twice as groups, the top half blue and the bottom half yellow,
    each clipped by CSS; no nested ``<svg>`` (the theme's ``.md-logo svg`` rules would size it), no SVG ``id`` (the
    partial is rendered twice per page) and no stylesheet of its own."""
    logo = (OVERRIDES / "partials" / "logo.html").read_text(encoding="utf-8")
    assert '{% include ".icons/" ~ icon ~ ".svg" %}' in logo  # the theme's own icon
    assert '| replace("<svg ", "<g ") | replace("</svg>", "</g>")' in logo
    assert LOGO in logo
    assert '<g style="color: #0057B7; clip-path: inset(0 0 50% 0)">{{ shape }}</g>' in logo
    assert '<g style="color: #FFD700; clip-path: inset(50% 0 0 0)">{{ shape }}</g>' in logo
    assert " id=" not in logo


def test_the_remembered_language() -> None:
    """``main.html`` (DEC-154): one inline script at the end of the head's first block, before the stylesheets; it
    keeps the switcher's pick in ``localStorage`` (English removes it) and redirects only an English page outside
    ``extra.english_only`` with a canonical URL (not the 404 page), to the switcher's own per-page link; no cookie, no
    URL, no request, no use of the browser's language."""
    text = (OVERRIDES / "main.html").read_text(encoding="utf-8")
    assert '{% extends "base.html" %}' in text
    assert re.findall(r"\{% block (\w+) %\}", text) == ["site_meta", "htmltitle"]
    assert "{{ super() }}" not in text  # the theme's site_meta written out, its relative hreflang links left out
    script = text.split("<script>", 1)[1].split("</script>", 1)[0]
    assert f'var key = "{LANGUAGE_KEY}";' in script
    assert "a.md-select__link[hreflang]" in script  # a click on the switcher, nothing else
    assert 'if (language === "en") localStorage.removeItem(key);' in script
    assert "else localStorage.setItem(key, language);" in script
    assert "location.replace(pages[stored] + location.hash);" in script  # no history entry, so Back does not loop
    assert "Object.prototype.hasOwnProperty.call(pages, stored)" in script
    assert not re.search(r"cookie|navigator|fetch|XMLHttpRequest|sendBeacon|sessionStorage|import|https?:", script)
    assert 'config.theme.language == "en" and page and page.canonical_url and not english_only' in text
    assert "config.extra.english_only" in text and "alt.link ~ here" in text  # the switcher's per-page links


def redirect_targets(html: str) -> dict[str, str]:
    """The pages a built page redirects to, by stored language (DEC-154)."""
    found = re.findall(r"^\s*var pages = (\{.*\});$", html, re.MULTILINE)
    assert len(found) == 1
    return json.loads(found[0])


def test_the_favicon_is_the_book_in_the_colours_of_the_flag() -> None:
    """The tab icon (DEC-151): the logo's book path, the top half blue and the bottom half yellow, each half a group
    clipped by a ``<rect>``; no URL (DEC-139); named by ``theme.favicon``, which the language configs inherit."""
    assert MKDOCS["theme"]["favicon"] == "assets/images/favicon.svg"
    assert all(load_config(name)["theme"]["favicon"] == MKDOCS["theme"]["favicon"] for name in CONFIGS.values())
    svg = (OVERRIDES / "assets" / "images" / "favicon.svg").read_text(encoding="utf-8")
    assert f' d="{BOOK}"' in svg  # the path of the theme's lucide/book-open icon, which the logo draws
    assert re.search(r'<g clip-path="url\(#top\)" stroke="#0057B7"><use href="#book"/></g>', svg)
    assert re.search(r'<g clip-path="url\(#bottom\)" stroke="#FFD700"><use href="#book"/></g>', svg)
    assert '<rect x="0" y="0" width="24" height="12"/>' in svg
    assert '<rect x="0" y="12" width="24" height="12"/>' in svg
    assert not re.search(r"https?://(?!www\.w3\.org/2000/svg)|<script|@import|url\((?!#)", svg)
    assert svg.count("<svg") == 1 and svg.rstrip().endswith("</svg>")


@pytest.mark.parametrize(
    ("name", "target"),
    [
        ("index.md", "index.md"),
        ("testing.md", "testing/index.md"),
        ("examples/index.md", "examples/index.md"),
        ("examples/routers.md", "examples/routers/index.md"),
        ("reference/types.md", "reference/types/index.md"),
    ],
)
def test_markdown_target(name: str, target: str) -> None:
    """Where the build writes a page's Markdown (DEC-201): beside its ``index.html``, the engine's directory URL."""
    assert _script("build_site").markdown_target(name) == target


def test_a_page_markdown_without_its_page_fails(tmp_path: Path) -> None:
    """A source page whose ``index.html`` the build did not write is a problem, not a stray ``index.md``."""
    build_site = _script("build_site")
    (tmp_path / SITE_DIR / "uk").mkdir(parents=True)
    (tmp_path / SITE_DIR / "index.md").write_bytes(b"# Home\n")
    (tmp_path / SITE_DIR / "gone.md").write_bytes(b"# Gone\n")
    (tmp_path / SITE_DIR / "uk" / "index.md").write_bytes(b"# Uk\n")
    for language in LANGUAGES:
        (tmp_path / "build" / "site" / language).mkdir(parents=True)
    (tmp_path / "build" / "site" / "index.html").write_bytes(b"<html>")
    (tmp_path / "build" / "site" / "uk" / "index.html").write_bytes(b"<html>")
    assert build_site.write_markdown(tmp_path) == ["build/site/gone/index.md: no index.html beside it"]
    assert (tmp_path / "build" / "site" / "index.md").read_bytes() == b"# Home\n"
    assert (tmp_path / "build" / "site" / "uk" / "index.md").read_bytes() == b"# Uk\n"
    assert not (tmp_path / "build" / "site" / "gone").exists()


def test_the_build_script_builds_every_language_english_first() -> None:
    build_site = _script("build_site")
    assert build_site.LANGUAGES == LANGUAGES
    assert build_site.config_files() == list(CONFIGS.values())


def test_nav_check_fails() -> None:
    nav = [{"Home": "index.md"}, {"Section": [{"A": "a.md"}, "gone.md", {"GitHub": "https://github.com"}]}, "a.md"]
    assert nav_problems(nav, {"index.md", "a.md", "new.md"}) == [
        "gone.md: in nav, no such page",
        "a.md: listed twice in nav",
        "new.md: a page outside nav",
    ]


def test_site_settings() -> None:
    assert MKDOCS["site_url"] == "https://tgforge.riadov.app/"
    assert MKDOCS["site_url"] == f"{SITE_URL}/"  # one address (DEC-137): SITE_URL is what doc and llms.txt link
    assert MKDOCS["docs_dir"] == SITE_DIR
    assert MKDOCS["site_dir"] == "build/site"
    theme = MKDOCS["theme"]
    assert theme["language"] == "en"
    assert theme["font"] is False  # the default loads Google Fonts
    assert [entry["scheme"] for entry in theme["palette"]] == ["default", "slate"]
    assert all(entry["toggle"]["name"] for entry in theme["palette"])
    # No third-party requests (DEC-139): repo_url's widget fetches stars and forks from api.github.com.
    assert not {"repo_url", "google_analytics", "plugins", "extra_javascript", "extra_css"} & set(MKDOCS)
    assert "analytics" not in MKDOCS["extra"]
    assert [entry["link"] for entry in MKDOCS["extra"]["social"]] == [REPOSITORY]
    assert "build/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


JSON_LD = (
    '<script type="application/ld+json">{{ {"@context": "https://schema.org", "@graph": graph} | tojson }}</script>'
)
"""The one JSON-LD block of ``main.html`` (DEC-200): ``tojson`` escapes ``<``, ``>`` and ``&``, so no text of a config
value can close the script element."""


def newest_release_date() -> str:
    """The date of the newest release of ``CHANGELOG.md`` (``## X.Y.Z — YYYY-MM-DD``)."""
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    return re.findall(r"^## \S+ — (\d{4}-\d{2}-\d{2})$", changelog, re.M)[0]


def test_the_metadata_settings() -> None:
    """``extra`` of ``mkdocs.yml`` for the page metadata (DEC-200): the publisher Riadov Systems with its own profiles,
    the package's links, and the date of the newest release, which ``codegen.changelog release`` keeps equal."""
    extra = MKDOCS["extra"]
    assert extra["publisher"] == {
        "name": "Riadov Systems",
        "url": "https://riadov.systems/",
        "same_as": ["https://riadov.app/", "https://github.com/riadovsystems"],
    }
    assert extra["package"]["repository"] == REPOSITORY
    assert extra["package"]["pypi"] == "https://pypi.org/project/tgforge/"
    assert extra["released"] == newest_release_date()
    assert MKDOCS["copyright"].startswith(f"© {extra['publisher']['name']} ")
    for path, size in (
        (OVERRIDES / "assets" / "images" / "og.png", (1200, 630)),
        (OVERRIDES / "assets" / "images" / "logo.png", (512, 512)),
    ):
        data = path.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR", path
        assert (int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")) == size, path
    copyright_partial = (OVERRIDES / "partials" / "copyright.html").read_text(encoding="utf-8")
    assert '<time datetime="{{ config.extra.released }}">' in copyright_partial


def test_robots_txt() -> None:
    """``robots.txt`` at the site root (DEC-200): one group for every crawler, the Content Signals (AI training
    allowed, the maintainer's choice) and the English sitemap."""
    assert render(ROOT)[ROBOTS] == robots_txt()
    lines = robots_txt().splitlines()
    assert lines[:3] == ["User-agent: *", "Content-Signal: search=yes, ai-input=yes, ai-train=yes", "Allow: /"]
    assert lines[-1] == f"Sitemap: {MKDOCS['site_url']}sitemap.xml"
    assert "Disallow" not in robots_txt()


def page_metadata(html: str) -> tuple[dict[str, str], list[tuple[str, str]], list[dict[str, Any]]]:
    """A built page's OpenGraph properties, its hreflang links (language, URL) and the nodes of its JSON-LD."""
    og = dict(re.findall(r'<meta property="(og:[a-z:_]+)" content="([^"]*)">', html))
    hreflang = re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', html)
    (data,) = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html)
    document = json.loads(data)
    assert document["@context"] == "https://schema.org"
    return og, hreflang, document["@graph"]


def json_strings(value: Any) -> list[str]:
    if isinstance(value, dict):
        return [text for item in value.values() for text in json_strings(item)]
    if isinstance(value, list):
        return [text for item in value for text in json_strings(item)]
    return [value] if isinstance(value, str) else []


def test_zensical_is_pinned_in_its_own_group() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    groups = project["dependency-groups"]
    assert [re.fullmatch(r"zensical==[\d.]+", item) is not None for item in groups["docs"]] == [True]
    # The dev group runs the site tests too (DEC-193): it includes the docs group, never pins the engine again.
    assert {"include-group": "docs"} in groups["dev"]
    assert not any(isinstance(item, str) and "zensical" in item for item in groups["dev"])
    version = groups["docs"][0].removeprefix("zensical==")
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    assert f'name = "zensical"\nversion = "{version}"\n' in lock
    assert '{ name = "zensical", specifier = "==' + version + '" }' in lock


def test_ci_builds_the_site_and_publishes_nothing() -> None:
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    workflow = yaml.safe_load(text)
    docs = workflow["jobs"]["docs"]
    runs = [step.get("run", "") for step in docs["steps"]]
    assert BUILD in runs
    indexes = ["build/site/index.html", *(f"build/site/{language}/index.html" for language in LANGUAGES)]
    assert " && ".join(f"test -f {index}" for index in indexes) in runs
    assert (
        " && ".join(f"grep -q '<html lang=\"{language}\"' build/site/{language}/index.html" for language in LANGUAGES)
        in runs
    )
    assert " && ".join(f"grep -q 'class=\"tg-logo\"' {index}" for index in indexes) in runs
    assert runs.index(BUILD) < runs.index(ENGINE_TESTS)
    assert (
        "cmp llms.txt build/site/llms.txt && cmp llms-full.txt build/site/llms-full.txt && diff -r llms build/site/llms"
        in runs
    )
    engine_steps = [step for step in docs["steps"] if step.get("run") == ENGINE_TESTS]
    assert [step.get("env") for step in engine_steps] == [{REQUIRE_ENGINE: "1"}]
    assert "matrix" not in docs.get("strategy", {})
    assert "--group docs" not in "\n".join(
        step.get("run", "") for name, job in workflow["jobs"].items() if name != "docs" for step in job["steps"]
    )
    actions = [step["uses"].split("@")[0] for step in docs["steps"] if "uses" in step]  # pinned: test_workflows.py
    assert actions == ["actions/checkout", "astral-sh/setup-uv"]
    assert workflow["permissions"] == {"contents": "read"}
    assert not re.search(r"deploy|publish|pages", text, re.I)


# --- The build (where the docs group is installed: dev, DEC-193) ------------------------------------------------------


ENGINE_ENV = {**{k: v for k, v in os.environ.items() if k != "FORCE_COLOR"}, "NO_COLOR": "1"}


def build(root: Path, config: str = "mkdocs.yml") -> subprocess.CompletedProcess[str]:
    """Zensical's strict build of one language's ``config`` in ``root`` (what :data:`BUILD` runs per language)."""
    return subprocess.run(  # noqa: S603 - fixed arguments
        [sys.executable, "-m", "zensical", "build", "--strict", "--config-file", config],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=ENGINE_ENV,
        check=False,
    )


def build_all(root: Path) -> subprocess.CompletedProcess[str]:
    """The one build command of every language in ``root`` (:data:`BUILD`: ``scripts/build_site.py``)."""
    return subprocess.run(  # noqa: S603 - fixed arguments
        [sys.executable, "scripts/build_site.py"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=ENGINE_ENV,
        check=False,
    )


@pytest.fixture
def project(tmp_path: Path) -> Path:
    if os.environ.get(REQUIRE_ENGINE) != "1":  # the docs job sets it: there a missing engine fails, never skips
        pytest.importorskip("zensical", reason="the docs group is not installed (uv sync --group docs)")
    for name in CONFIGS.values():
        shutil.copyfile(ROOT / name, tmp_path / name)
    (tmp_path / "scripts").mkdir()
    shutil.copyfile(ROOT / "scripts" / "build_site.py", tmp_path / "scripts" / "build_site.py")
    shutil.copytree(ROOT / SITE_DIR, tmp_path / SITE_DIR)
    shutil.copytree(OVERRIDES, tmp_path / "docs" / "overrides")
    return tmp_path


def test_strict_build_of_the_site(project: Path) -> None:
    result = build(project)
    assert result.returncode == 0, result.stdout + result.stderr
    output = project / "build" / "site"
    assert (output / "index.html").is_file()
    assert (output / "search.json").is_file()
    html = (output / "index.html").read_text(encoding="utf-8")
    loaded = re.findall(r'<(?:link|script|img|iframe)[^>]+(?:src|href)="((?:https?:)?//[^"]*)"', html)
    assert [url for url in loaded if not url.startswith(MKDOCS["site_url"])] == [], "a third-party request"
    for name in LLMS_FILES:  # served as they are at the site root (DEC-118), not turned into pages
        assert (output / name).read_bytes() == (ROOT / name).read_bytes(), name
        assert not (output / name.removesuffix(".txt")).exists(), name


@pytest.mark.parametrize(
    "link", ["[a](missing.md)", "[a](#no-such-anchor)", "[a](index.md#no-such-anchor)"], ids=["page", "anchor", "both"]
)
def test_strict_build_fails_on_a_broken_link(project: Path, link: str) -> None:
    page = project / SITE_DIR / "index.md"
    page.write_bytes(page.read_bytes() + f"\n{link}\n".encode())
    result = build(project)
    assert result.returncode != 0
    assert "does not exist" in result.stdout + result.stderr


def test_what_strict_build_does_not_catch(project: Path) -> None:
    """Pinned findings of DEC-139: these pass the strict build, so ``nav_problems`` and the link checker guard them."""
    (project / SITE_DIR / "outside.md").write_bytes(b"# Outside nav\n\n[file](missing.txt)\n")
    config = project / "mkdocs.yml"
    config.write_bytes(config.read_bytes() + b"  - Gone: gone.md\n")
    result = build(project)
    assert result.returncode == 0, result.stdout + result.stderr


TRICKY_PAGE = r"""# Tricky

## State

## State

## Later { #state }

## `AsyncBot` and long work

## Callback queries: auto-answer and safe edits

## A [link](index.md) — Ünïcode

### `send_message` { #send_message }

## Привіт

## — —

## foo_1

## foo_1

## _Emphasis_ and *star* and **bold** and snake_case_name

## <span>Inline</span> HTML

## Escaped a\_b \*c\* and \_d\_

## Fish &amp; chips

## `a <b> &amp;` code

## Closed ##

Setext one
==========

Setext two
----------

> ## Quoted

> Quoted setext
> -------------

```python
# not a heading
```

    # not a heading either, indented code
"""

TRICKY_ANCHORS = [
    "state_1",  # the explicit { #state } below is reserved first
    "state_2",
    "state",
    "asyncbot-and-long-work",
    "callback-queries-auto-answer-and-safe-edits",
    "a-link-unicode",
    "send_message",
    "_1",  # no ASCII word character left
    "_2",
    "foo_1",
    "foo_2",  # a repeated foo_1 counts on, not foo_1_1
    "emphasis-and-star-and-bold-and-snake_case_name",
    "inline-html",
    "escaped-a_b-c-and-_d_",
    "fish-chips",
    "a-b-amp-code",
    "closed",
    "setext-one",
    "setext-two",
    "quoted",
    "quoted-setext",
]


def test_anchors_are_the_engines_ids(project: Path) -> None:
    """:func:`codegen.site.anchors` gives exactly the heading ids of the built pages (the link checker's rule)."""
    (project / SITE_DIR / "tricky.md").write_bytes(TRICKY_PAGE.encode())
    result = build_all(project)
    assert result.returncode == 0, result.stdout + result.stderr
    pages = {**render(ROOT), "tricky.md": TRICKY_PAGE}
    for name, text in pages.items():
        if not is_page(name):
            continue
        stem = name.removesuffix(".md")
        html_path = f"{stem}.html" if stem == "index" or stem.endswith("/index") else f"{stem}/index.html"
        html = (project / "build" / "site" / html_path).read_text(encoding="utf-8")
        assert re.findall(r'<h[1-6] id="([^"]+)"', html) == anchors(text), name
    assert anchors(TRICKY_PAGE)[1:] == TRICKY_ANCHORS


def built_pages(output: Path) -> list[Path]:
    """Every page of a build (its sitemap's pages: no 404 page, no asset)."""
    return sorted(path for path in output.rglob("index.html") if "assets" not in path.parts)


def page_url(name: str) -> str:
    """The URL of a page of a language's ``docs_dir`` relative to that language's root (``testing/``, ``""``)."""
    return site.english_link(name).removeprefix("/")


def switcher_links(path: str) -> list[tuple[str, str]]:
    """The switcher's (link, language) on the built page at ``path`` (``uk/testing/``, ``reference/types/``): the
    same page in every language where every language has it, a language's home on a page only English has, English
    always by its plain path (``docs/overrides/partials/alternate.html``, DEC-142)."""
    first = path.split("/", 1)[0]
    here = path.split("/", 1)[1] if first in LANGUAGES else path
    english_only = here.split("/", 1)[0] in MKDOCS["extra"]["english_only"]
    return [
        (entry["link"] if english_only and entry["lang"] != "en" else entry["link"] + here, entry["lang"])
        for entry in MKDOCS["extra"]["alternate"]
    ]


def test_switcher_links() -> None:
    homes = [("/uk/", "uk"), ("/ru/", "ru"), ("/pl/", "pl")]
    assert switcher_links("testing/") == [
        ("/testing/", "en"),
        ("/uk/testing/", "uk"),
        ("/ru/testing/", "ru"),
        ("/pl/testing/", "pl"),
    ]
    assert switcher_links("pl/guide/") == [
        ("/guide/", "en"),
        ("/uk/guide/", "uk"),
        ("/ru/guide/", "ru"),
        ("/pl/guide/", "pl"),
    ]
    assert switcher_links("uk/") == switcher_links("") == [("/", "en"), *homes]
    assert switcher_links("reference/types/") == [("/reference/types/", "en"), *homes]
    assert switcher_links("examples/echo/") == [("/examples/echo/", "en"), *homes]
    # The English-only directories are exactly the top-level directories of English pages no language has.
    pages = render(ROOT)
    english_only = {name.split("/", 1)[0] for name in pages if is_page(name) and "/" in name}
    assert sorted(english_only - set(LANGUAGES)) == sorted(MKDOCS["extra"]["english_only"])
    assert {name for name in pages if name.startswith("uk/")} == {f"uk/{name}" for name in hand_written_pages()}


def test_every_page_outside_english_only_is_in_every_language() -> None:
    """The switcher links ``/<lang>/<page>`` for every English page outside ``extra.english_only``, so each such page
    must be a hand-written page, which every language has: a new English-only page (``faq.md``, or one in a new
    directory) fails here until its directory is listed in ``english_only`` (DEC-142)."""
    english_only = tuple(f"{directory}/" for directory in MKDOCS["extra"]["english_only"])
    translated = tuple(f"{language}/" for language in LANGUAGES)

    def unlisted(pages: set[str]) -> set[str]:
        shared = {name for name in pages if is_page(name) and not name.startswith((*english_only, *translated))}
        return shared - set(hand_written_pages())

    assert unlisted(set(render(ROOT))) == set()
    assert unlisted({*render(ROOT), "faq.md", "recipes/index.md", "reference/new.md"}) == {"faq.md", "recipes/index.md"}


def test_the_one_build_command_builds_every_language(project: Path) -> None:
    """English at ``build/site/``, each translated language at ``build/site/<lang>/`` in its own language, the
    switcher on every page, each language's search and sitemap its own pages only (DEC-142)."""
    result = build_all(project)
    assert result.returncode == 0, result.stdout + result.stderr
    output = project / "build" / "site"
    pages = built_pages(output)
    assert len(pages) > 20
    hand_written = sorted(f"{page_url(name)}index.html" for name in hand_written_pages())
    for page in pages:
        html = page.read_text(encoding="utf-8")
        relative = page.relative_to(output).as_posix()
        language = relative.split("/", 1)[0] if relative.split("/", 1)[0] in LANGUAGES else "en"
        assert f'<html lang="{language}"' in html, relative
        found = re.findall(r'<a href="([^"]*)" hreflang="([^"]*)" class="md-select__link">', html)
        assert found == switcher_links(relative.removesuffix("index.html")), relative
        # The two-coloured logo, in the header and in the drawer, the theme's icon inlined with no nested <svg>
        # (DEC-151).
        assert html.count(LOGO) == 2, relative
        # The tab icon, the same book (DEC-151): one icon link, to the file of this language's build.
        depth = relative.removeprefix(f"{language}/").count("/") if language != "en" else relative.count("/")
        assert re.findall(r'<link rel="icon" href="([^"]*)">', html) == [
            ("../" * depth or "./") + "assets/images/favicon.svg"
        ], relative
        # The remembered language (DEC-154): the one script, before the stylesheets; an English page every language
        # has redirects to the switcher's links of the other languages, any other page never.
        key = f'var key = "{LANGUAGE_KEY}";'
        assert html.count(key) == 1 and html.index(key) < html.index('rel="stylesheet"'), relative
        assert "document.cookie" not in html, relative
        # The footer line (DEC-155, DEC-164): the publisher, this language's page about the site and privacy policy.
        label = about_label(load_config(CONFIGS[language]))
        assert html.count(copyright_line(language, label)) == 1, relative
        links = switcher_links(relative.removesuffix("index.html"))
        shared = language == "en" and all(link.endswith(links[0][0]) for link, _ in links)
        assert redirect_targets(html) == ({lang: link for link, lang in links[1:]} if shared else {}), relative
        logo = html.split(LOGO, 1)[1].split("</svg>", 1)[0]
        assert "<svg" not in logo and logo.count("<path") == 2, relative
        # The metadata (DEC-200): absolute hreflang links to this page in every language, itself and x-default on a
        # page every language has, none on a page only English has; OpenGraph; the JSON-LD of the publisher.
        here = relative.removesuffix("index.html")
        canonical = f"{SITE_URL}/{here}"
        assert re.findall(r'<link rel="canonical" href="([^"]*)">', html) == [canonical], relative
        og, hreflang, graph = page_metadata(html)
        own = here.removeprefix(f"{language}/") if language != "en" else here  # the page's path in every language
        english_only = own.split("/", 1)[0] in MKDOCS["extra"]["english_only"]
        expected = [(lang, f"{SITE_URL}{link}") for link, lang in links] + [("x-default", f"{SITE_URL}/{own}")]
        assert hreflang == ([] if english_only else expected), relative
        assert og["og:url"] == canonical and og["og:site_name"] == "tgforge", relative
        assert og["og:image"] == f"{SITE_URL}/assets/images/og.png", relative
        home = here in ("", f"{language}/")
        title = re.findall(r"<title>([^<]*)</title>", html)
        assert title == [unescape(og["og:title"])] and (title == ["tgforge"]) == home, relative
        types = [node["@type"] for node in graph]
        assert types == (["Organization", "WebSite", "SoftwareSourceCode"] if home else ["Organization", "WebSite"])
        organization = graph[0]
        assert organization["name"] == MKDOCS["extra"]["publisher"]["name"]
        assert organization["sameAs"] == MKDOCS["extra"]["publisher"]["same_as"]
        assert graph[1]["publisher"] == {"@id": organization["@id"]}
        if home:
            assert graph[2]["dateModified"] == MKDOCS["extra"]["released"] == newest_release_date()
            assert graph[2]["codeRepository"] == REPOSITORY
        assert all(
            text.startswith("https://") for node in graph for key, text in node.items() if key in {"@id", "url", "logo"}
        )
        assert all(not text.startswith(("/", "./", "../")) for text in json_strings(graph)), relative
        assert f'<time datetime="{MKDOCS["extra"]["released"]}">' in html, relative
    for built in (output, *(output / language for language in LANGUAGES)):
        assert (built / "assets" / "images" / "favicon.svg").read_bytes() == FAVICON.read_bytes()
    assert (output / "assets" / "images" / "og.png").is_file() and (output / "assets" / "images" / "logo.png").is_file()
    assert (output / ROBOTS).read_text(encoding="utf-8") == robots_txt()
    # Markdown for agents (DEC-201): beside every page of every language its source, as index.md.
    build_site = _script("build_site")
    for language_root in ("", *(f"{language}/" for language in LANGUAGES)):
        sources = project / SITE_DIR / language_root
        names = [
            path.relative_to(sources).as_posix()
            for path in sources.rglob("*.md")
            if language_root or path.relative_to(sources).parts[0] not in {LLMS_DIR, *LANGUAGES}
        ]
        built = sorted(build_site.markdown_target(name) for name in names)
        pages_here = [page for page in pages if page.relative_to(output).as_posix().startswith(language_root)]
        if not language_root:
            pages_here = [page for page in pages_here if page.relative_to(output).parts[0] not in LANGUAGES]
        assert built == sorted(
            page.with_name("index.md").relative_to(output / language_root).as_posix() for page in pages_here
        )
        for name in names:
            target = output / language_root / build_site.markdown_target(name)
            assert target.read_bytes() == (sources / name).read_bytes(), name
    not_found = (output / "404.html").read_text(encoding="utf-8")
    assert "canonical" not in not_found and page_metadata(not_found)[1] == []
    for language in LANGUAGES:
        built = output / language
        assert sorted(page.relative_to(built).as_posix() for page in built_pages(built)) == hand_written
        html = (built / "for-ai-agents" / "index.html").read_text(encoding="utf-8")
        assert '<a href="/llms.txt">' in html  # an English-only file by its site path, as written (DEC-142)
        name = load_config(CONFIGS[language])["nav"][0]
        assert next(iter(name)) in html  # the translated nav label
        search = (built / "search.json").read_text(encoding="utf-8")
        assert search.startswith(f'{{"config":{{"lang":["{language}"]')
        assert f"<loc>{SITE_URL}/{language}/</loc>" in (built / "sitemap.xml").read_text(encoding="utf-8")
    # The per-topic files of llms/ served as they are (DEC-163), no pages of them.
    topics = sorted(path.name for path in (project / SITE_DIR / LLMS_DIR).iterdir())
    assert len(topics) > 30
    assert sorted(path.name for path in (output / LLMS_DIR).iterdir()) == topics
    for name in topics:
        assert (output / LLMS_DIR / name).read_bytes() == (ROOT / LLMS_DIR / name).read_bytes(), name
    sitemap = (output / "sitemap.xml").read_text(encoding="utf-8")
    assert f"<loc>{SITE_URL}/testing/</loc>" in sitemap
    assert f"{SITE_URL}/{LLMS_DIR}/" not in sitemap
    assert not any(f"{SITE_URL}/{language}/" in sitemap for language in LANGUAGES)  # exclude_docs
    assert '"lang":["en"]' in (output / "search.json").read_text(encoding="utf-8")
    assert "Українськ" not in (output / "search.json").read_text(encoding="utf-8")


def test_a_broken_link_in_a_translated_page_fails_the_build(project: Path) -> None:
    """The one command stops at the first failing language: ``uk`` fails, ``ru`` is not built."""
    page = project / SITE_DIR / "uk" / "index.md"
    page.write_bytes(page.read_bytes() + b"\n[a](missing.md)\n")
    result = build_all(project)
    assert result.returncode != 0
    assert "does not exist" in result.stdout + result.stderr
    assert "the strict build of mkdocs.uk.yml failed" in result.stderr
    assert (project / "build" / "site" / "index.html").is_file()
    assert not (project / "build" / "site" / "ru").exists()


@pytest.mark.parametrize(
    ("link", "passes"),
    [
        ("/reference/types/#Message", True),  # a site path: left alone by the build, checked by link_problems
        (f"{SITE_URL}/reference/types/#Message", True),
        ("../reference/types.md#Message", False),  # outside the language's docs_dir
        ("../index.md#no-such-anchor", False),  # taken as the language's own home, its anchors checked there
    ],
)
def test_how_a_translated_page_can_link_an_english_page(project: Path, link: str, passes: bool) -> None:
    """Pinned findings of DEC-142: only a site path or an absolute link reaches an English page from a translated
    one; the site uses the site path (:func:`codegen.site.english_link`)."""
    assert build(project).returncode == 0
    page = project / SITE_DIR / "uk" / "index.md"
    page.write_bytes(page.read_bytes() + f"\n[a]({link})\n".encode())
    result = build(project, CONFIGS["uk"])
    assert (result.returncode == 0) is passes, result.stdout + result.stderr


# --- Stage closure: the README, the packages, the command end to end --------------------------------------------------


def test_readme_links_the_site_near_the_top() -> None:
    """The README (GitHub, PyPI) links the site before its first section; its note lists nothing as missing since
    stage 10 (the daily auto-update works). On the site the same line is the index's link to itself."""
    readme = _source("README.md")
    top = readme.split("\n## ", 1)[0]
    assert f"**Documentation:** [tgforge.riadov.app]({SITE_URL})" in top
    note = " ".join(line.removeprefix("> ") for line in top.splitlines() if line.startswith(">"))
    assert "and the daily auto-update" in note
    assert "Not there yet" not in note
    assert "**Documentation:** [tgforge.riadov.app](index.md)" in render(ROOT)["index.md"]


SDIST_INCLUDE = ["src/tgforge", "codegen", "spec", "tests", "examples", "README.md", "LICENSE", "CHANGELOG.md"]
"""The sdist's ``include`` of ``pyproject.toml``, unchanged by the site (``docs/site/``, ``mkdocs.yml``, the deploy
script are not in the sdist)."""


def test_the_packages_hold_no_site_file(tmp_path: Path) -> None:
    """The wheel ships the package only and the sdist the sources the tests need; no site page, ``mkdocs.yml`` or deploy
    script in either (DEC-139: the site is built from the repository, not from a package)."""
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    sdist = pyproject["tool"]["hatch"]["build"]["targets"]["sdist"]
    assert sdist["include"] == SDIST_INCLUDE
    assert sdist["exclude"] == ["/docs"]  # "examples" of the include also matches docs/site/examples/ (DEC-141)
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")
    result = subprocess.run(  # noqa: S603 - fixed arguments, the repository's own build
        [uv, "build", "--offline", "--no-progress", "--out-dir", str(tmp_path), str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    (wheel,) = tmp_path.glob("*.whl")
    (sdist,) = tmp_path.glob("*.tar.gz")
    with zipfile.ZipFile(wheel) as archive:
        wheel_names = archive.namelist()
    with tarfile.open(sdist) as archive:
        sdist_names = [name.split("/", 1)[1] for name in archive.getnames() if "/" in name]
    assert "tgforge/AGENTS.md" in wheel_names and {"README.md", "CHANGELOG.md"} <= set(sdist_names)
    for names in (wheel_names, sdist_names):
        site_files_in = [
            name
            for name in names
            if name.startswith(("docs/", "scripts/", "build/")) or name in {"mkdocs.yml", "llms.txt", "llms-full.txt"}
        ]
        assert site_files_in == []


def _copy_for_the_command(destination: Path) -> Path:
    """What ``python -m codegen`` reads and writes, with the committed ``docs/site/``."""
    ignore = shutil.ignore_patterns("__pycache__", "*.egg-info")
    for directory in (
        "codegen",
        "spec",
        "src",
        "examples",
        SITE_DIR,
        I18N_DIR,
        PAGES_DIR,
    ):
        shutil.copytree(ROOT / directory, destination / directory, ignore=ignore)
    for name in ("README.md", "llms.txt", "llms-full.txt", "mkdocs.yml", "pyproject.toml"):
        shutil.copyfile(ROOT / name, destination / name)
    return destination


def test_the_command_restores_the_site_and_every_link_resolves(tmp_path: Path) -> None:
    """End to end on a copy of the repository: a stale reference page and a deleted examples page are restored by
    ``python -m codegen``, the site equals the committed one, and the link checker is green over all of it."""
    root = _copy_for_the_command(tmp_path / "repo")
    stale = root / SITE_DIR / REFERENCE_DIR / "types.md"
    stale.write_bytes(stale.read_bytes().replace(b"### `Message`", b"### `Message` (stale)", 1))
    deleted = root / SITE_DIR / EXAMPLES_DIR / "echo.md"
    deleted.unlink()
    assert site_files(root) != site_files(ROOT)
    result = subprocess.run(  # noqa: S603 - fixed arguments, the copied repository's codegen
        [sys.executable, "-m", "codegen"], cwd=root, capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr
    files = site_files(root)
    assert files == site_files(ROOT)
    assert deleted.is_file()
    assert link_problems(files) == []
    assert all_nav_problems({name for name in files if is_page(name)}) == []
