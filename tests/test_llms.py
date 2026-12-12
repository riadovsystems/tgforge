"""``llms.txt`` and ``llms-full.txt`` at the repository root (DEC-118, DEC-134).

Both are written by ``python -m codegen`` (its ``codegen.llms`` step) from the spec, ``overrides.yaml``, the README,
the topic pages of the site (DEC-163), the guide, ``examples/`` and the package; the committed files must be exactly
what it renders (the command itself is run twice in ``tests/test_regenerate.py``). ``llms.txt`` is the llmstxt.org
index; ``llms-full.txt`` has the guide, the README, every topic page and a reference of every method, shortcut, type
and named error.
"""

from __future__ import annotations

import re
from pathlib import Path

import msgspec
import pytest
import yaml
from codegen import llms
from codegen.docs import PAGES_DIR, TOPIC_PAGES
from codegen.generator import python_name
from codegen.llms import FULL_HEADER, FULL_URL, GUIDE, INDEX_HEADER, OUTPUTS, README, SITE_URL, headings
from codegen.spec import decode

from tgforge._generated.errors import NAMED_ERRORS

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
OVERRIDES = yaml.safe_load((ROOT / "spec" / "overrides.yaml").read_text(encoding="utf-8"))
SHORTCUTS = [item["name"] for item in OVERRIDES["shortcuts"]]
NOT_THE_SPEC = "not the raw Bot API spec: the full description of every parameter is `python -m tgforge doc <name>`"


def committed(name: str) -> str:
    return (ROOT / name).read_bytes().decode("utf-8")


def page(name: str) -> str:
    """A topic page of the site (DEC-163)."""
    return committed(f"{PAGES_DIR}/{name}")


@pytest.fixture(scope="module")
def rendered() -> dict[str, str]:
    return llms.render(ROOT)


@pytest.fixture(scope="module")
def reference() -> str:
    full = committed("llms-full.txt")
    return full[full.index("\n# Reference\n") :]


def reference_names(text: str) -> list[str]:
    return re.findall(r"^### `([^`]+)`$", text, re.M)


# --- Reproducible, current --------------------------------------------------------------------------------------------


def test_committed_files_are_current(rendered: dict[str, str]) -> None:
    assert set(rendered) == set(OUTPUTS)
    for name, text in rendered.items():
        assert committed(name) == text, f"{name} is stale: rerun uv run --group dev python -m codegen"


def test_rendering_is_deterministic(rendered: dict[str, str]) -> None:
    assert llms.render(ROOT) == rendered
    for text in rendered.values():
        assert "\r" not in text
        assert text.endswith("\n")
        assert not text.endswith("\n\n")


def test_main_writes_both_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rendered: dict[str, str]) -> None:
    for directory in ("spec", "examples", "src/tgforge"):
        (tmp_path / directory).mkdir(parents=True)
    (tmp_path / PAGES_DIR).mkdir(parents=True)
    for name in ("spec/bot_api.json", "spec/overrides.yaml", README, GUIDE, *(f"{PAGES_DIR}/{p}" for p in TOPIC_PAGES)):
        (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    for path in (ROOT / "examples").rglob("*.py"):
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    (tmp_path / "llms.txt").write_bytes(b"stale\n")
    monkeypatch.setattr(llms, "ROOT", tmp_path)
    assert llms.main([]) == 0
    for name, text in rendered.items():
        assert (tmp_path / name).read_bytes() == text.encode("utf-8")


def test_an_example_without_docstring_fails(tmp_path: Path) -> None:
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "bare.py").write_text("print('hi')\n", encoding="utf-8")
    with pytest.raises(llms.LlmsError, match=r"examples/bare\.py has no docstring"):
        llms.examples(tmp_path)


def test_a_spec_method_missing_from_the_package_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    spec = msgspec.structs.replace(SPEC, methods=(msgspec.structs.replace(SPEC.methods[0], name="noSuchMethod"),))
    monkeypatch.setattr(llms, "_load_spec", lambda root: spec)
    with pytest.raises(llms.LlmsError, match="Bot API method 'no_such_method' is not a public name"):
        llms.reference_sections(ROOT)


# --- Header lines -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("name", "header"), [("llms.txt", INDEX_HEADER), ("llms-full.txt", FULL_HEADER)])
def test_header_line_under_the_title(name: str, header: str) -> None:
    lines = committed(name).split("\n")
    assert lines[0].startswith("# tgforge")
    assert lines[1] == ""
    assert lines[2] == header
    assert NOT_THE_SPEC in header
    assert '"Full" means all docs' in header


# --- llms.txt ---------------------------------------------------------------------------------------------------------


def test_index_follows_llmstxt_format() -> None:
    text = committed("llms.txt")
    assert text.startswith("# tgforge\n\n> ")
    assert [title for level, title in headings(text) if level == 1] == ["tgforge"]
    sections = [title for level, title in headings(text) if level == 2]
    assert sections == ["Docs", "Guide", "Pages", "Examples"]
    body = text.split("\n## ", 1)[1]
    for line in body.splitlines():
        assert not line or line.startswith(("## ", "- [", "  - [")) or line in sections, line


def test_index_links() -> None:
    """Every link of ``llms.txt`` is a page of the site (DEC-137); ``tests/test_site.py`` checks they resolve."""
    text = committed("llms.txt")
    assert f"({FULL_URL})" in text
    assert f"({SITE_URL}/guide/)" in text
    assert f"[README]({SITE_URL}/)" in text
    assert f"[Examples]({SITE_URL}/examples/)" in text
    links = re.findall(r"\]\(([^)]+)\)", text)
    assert links and all(link.startswith(f"{SITE_URL}/") for link in links)
    titles = re.findall(r"^ *- \[(.+?)\]\(", text.split("\n## Guide\n")[1], re.M)
    readme = [title for level, title in headings(committed(README)) if level in (2, 3)]
    pages = [title for name in TOPIC_PAGES for level, title in headings(page(name)) if level in (1, 2)]
    guide = [title for level, title in headings(committed(GUIDE)) if level in (2, 3)]
    assert titles == guide + readme + pages + [example.shown for example in llms.examples(ROOT)]
    assert f"[Testing]({SITE_URL}/testing/)" in text
    assert f"  - [Long texts]({SITE_URL}/conveniences/#long-texts)" in text
    assert f"[Why]({SITE_URL}/#why)" in text
    assert f"[A complete bot]({SITE_URL}/#a-complete-bot)" in text
    assert f"[Testing]({SITE_URL}/guide/#testing)" in text
    assert f"[echo.py]({SITE_URL}/examples/echo/): " in text
    assert f"[routers/]({SITE_URL}/examples/routers/): " in text


def test_index_summary_counts_come_from_the_spec() -> None:
    text = committed("llms.txt")
    assert f"all {len(SPEC.methods)} methods and {len(SPEC.types)} types of Bot API {SPEC.version}" in text


# --- llms-full.txt ----------------------------------------------------------------------------------------------------


def test_full_has_the_guide_the_readme_and_every_topic_page() -> None:
    full = committed("llms-full.txt")
    for name in (GUIDE, README, *(f"{PAGES_DIR}/{name}" for name in TOPIC_PAGES)):
        text = llms.without_markers(committed(name)).rstrip("\n")
        assert text in full, name
        for level, title in headings(committed(name)):
            assert f"{'#' * level} {title}\n" in full, title
    assert "<!-- generated" not in full
    assert "<!-- /generated" not in full
    titles = ("# Writing Telegram bots", "\n# tgforge\n", "\n# Calling the API\n", "\n# Versioning\n")
    order = [full.index(title) for title in (*titles, "\n# Reference\n")]
    assert order == sorted(order)


def test_full_has_every_method_shortcut_type_and_named_error(reference: str) -> None:
    names = reference_names(reference)
    assert len(names) == len(set(names))
    methods = [python_name(method.name) for method in SPEC.methods]
    assert names[: len(methods)] == methods  # in spec order, first
    assert names[len(methods) : len(methods) + len(SHORTCUTS)] == SHORTCUTS
    assert {typedef.name for typedef in SPEC.types} <= set(names)
    assert {cls.__name__ for _, _, cls in NAMED_ERRORS} <= set(names)
    for section in ("Bot API methods", "Shortcuts", "Types", "Errors", "Conveniences"):
        assert f"\n## {section}\n" in reference


def test_method_entry_has_signature_and_one_line_description(reference: str) -> None:
    entry = reference.split("### `send_message`\n\n", 1)[1].split("\n### ", 1)[0]
    description, rest = entry.split("\n\n", 1)
    assert description == "Bot API method sendMessage; awaited on AsyncBot. Use this method to send text messages."
    assert rest.startswith("```python\nbot.send_message(\n")
    assert "    text: str,\n" in rest


def test_type_entry_has_its_fields(reference: str) -> None:
    entry = reference.split("### `User`\n\n", 1)[1].split("\n### ", 1)[0]
    assert "    id: int,\n" in entry
    assert "    first_name: str,\n" in entry


def test_named_error_entry_has_its_hint(reference: str) -> None:
    for _, _, cls in NAMED_ERRORS:
        entry = reference.split(f"### `{cls.__name__}`\n\n", 1)[1].split("\n### ", 1)[0]
        assert f"What to do: {cls.hint}" in entry, cls.__name__
        assert f"class {cls.__name__}({cls.__mro__[1].__name__})" in entry


def test_conveniences_with_their_options(reference: str) -> None:
    conveniences = reference.split("\n## Conveniences\n", 1)[1].split("\n## ", 1)[0]
    assert "| `safe_edits` | `True` |" in conveniences  # the switches with their off value
    assert "| `token` | required |" in conveniences  # every bot option
    assert "### `html.bold`" in conveniences


def test_reference_text_is_not_markdown_escaped(reference: str) -> None:
    entry = reference.split("### `RichBlockParagraph`\n\n", 1)[1].split("\n", 1)[0]
    assert entry == "Type (tgforge.types). A text paragraph, corresponding to the HTML tag <p>."


def test_no_dec_reference_outside_the_hand_written_docs() -> None:
    """The reference and the index never show a DEC number; the README / guide / pages text is copied as written."""
    assert "DEC-" not in committed("llms.txt")
    full = committed("llms-full.txt")
    names = (GUIDE, README, *(f"{PAGES_DIR}/{name}" for name in TOPIC_PAGES))
    copied = sum(llms.without_markers(committed(name)).count("DEC-") for name in names)
    assert full.count("DEC-") == copied
    assert "DEC-" not in full[full.index("\n# Reference\n") :]


# --- The guide links the file; not in the wheel -----------------------------------------------------------------------


def test_guide_links_llms_full() -> None:
    assert f"[`llms-full.txt`]({FULL_URL})" in committed(GUIDE)


def test_full_url_is_the_file_on_the_site() -> None:
    assert FULL_URL == "https://tgforge.riadov.app/llms-full.txt"
    assert all((ROOT / name).is_file() for name in OUTPUTS)
