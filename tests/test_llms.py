"""``llms.txt`` and ``llms-full.txt`` at the repository root (DEC-118, DEC-134).

Both are written by ``python -m codegen`` (its ``codegen.llms`` step) from the spec, ``overrides.yaml``, the README,
the guide, ``examples/`` and the package; the committed files must be exactly what it renders (the command itself is
run twice in ``tests/test_regenerate.py``). ``llms.txt`` is the llmstxt.org index; ``llms-full.txt`` has the guide,
every README section and a reference of every method, shortcut, type and named error.
"""

from __future__ import annotations

import re
from pathlib import Path

import msgspec
import pytest
import yaml
from codegen import llms
from codegen.generator import python_name
from codegen.llms import FULL_HEADER, FULL_URL, GUIDE, INDEX_HEADER, OUTPUTS, README, headings, slug
from codegen.spec import decode

from tgforge._generated.errors import NAMED_ERRORS

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
OVERRIDES = yaml.safe_load((ROOT / "spec" / "overrides.yaml").read_text(encoding="utf-8"))
SHORTCUTS = [item["name"] for item in OVERRIDES["shortcuts"]]
NOT_THE_SPEC = "not the raw Bot API spec: the full description of every parameter is `python -m tgforge doc <name>`"


def committed(name: str) -> str:
    return (ROOT / name).read_bytes().decode("utf-8")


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
    for name in ("spec/bot_api.json", "spec/overrides.yaml", README, GUIDE):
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
        llms._example_summaries(tmp_path)


def test_a_spec_method_missing_from_the_package_fails() -> None:
    spec = msgspec.structs.replace(SPEC, methods=(msgspec.structs.replace(SPEC.methods[0], name="noSuchMethod"),))
    with pytest.raises(llms.LlmsError, match="Bot API method 'no_such_method' is not a public name"):
        llms._reference(spec, [])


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
    assert sections == ["Docs", "Guide", "README", "Examples"]
    body = text.split("\n## ", 1)[1]
    for line in body.splitlines():
        assert not line or line.startswith(("## ", "- [", "  - [")) or line in sections, line


def test_index_links() -> None:
    text = committed("llms.txt")
    blob = "https://github.com/riadovsystems/tgforge/blob/main"
    assert f"({FULL_URL})" in text
    assert f"({blob}/src/tgforge/AGENTS.md)" in text
    assert f"({blob}/README.md)" in text
    assert "(https://github.com/riadovsystems/tgforge/tree/main/examples)" in text
    for level, title in headings(committed(README)):
        if level in (2, 3):
            assert f"[{title}]({blob}/README.md#" in text, title
    for level, title in headings(committed(GUIDE)):
        if level == 2:
            assert f"[{title}]({blob}/src/tgforge/AGENTS.md#{slug(title)})" in text, title
    for path in sorted((ROOT / "examples").glob("*.py")):
        assert f"[{path.name}]({blob}/examples/{path.name}): " in text
    assert "[routers/](https://github.com/riadovsystems/tgforge/tree/main/examples/routers): " in text


def test_index_summary_counts_come_from_the_spec() -> None:
    text = committed("llms.txt")
    assert f"all {len(SPEC.methods)} methods and {len(SPEC.types)} types of Bot API {SPEC.version}" in text


@pytest.mark.parametrize(
    ("title", "anchor"),
    [
        ("Bot options: defaults, retries, rate limit", "bot-options-defaults-retries-rate-limit"),
        ("Long texts, mass sends, albums, throttling", "long-texts-mass-sends-albums-throttling"),
        ("`MockBot` and AsyncBot", "mockbot-and-asyncbot"),
    ],
)
def test_slug_is_githubs_anchor(title: str, anchor: str) -> None:
    assert slug(title) == anchor


def test_section_links_number_repeated_headings() -> None:
    links = llms._section_links("## A\n### Notes\n## B\n### Notes\n```\n## not a heading\n```\n", "u")
    assert links == ["- [A](u#a)", "  - [Notes](u#notes)", "- [B](u#b)", "  - [Notes](u#notes-1)"]


# --- llms-full.txt ----------------------------------------------------------------------------------------------------


def test_full_has_the_guide_and_every_readme_section() -> None:
    full = committed("llms-full.txt")
    for name in (GUIDE, README):
        text = llms.without_markers(committed(name)).rstrip("\n")
        assert text in full, name
        for level, title in headings(committed(name)):
            assert f"{'#' * level} {title}\n" in full, title
    assert "<!-- generated" not in full
    assert "<!-- /generated" not in full
    order = [full.index(title) for title in ("# Writing Telegram bots", "\n# tgforge\n", "\n# Reference\n")]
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
    ],
)
def test_one_line(doc: str, line: str) -> None:
    assert llms._one_line(doc) == line


def test_no_dec_reference_outside_the_hand_written_docs() -> None:
    """The reference and the index never show a DEC number; the README / guide text is copied as written."""
    assert "DEC-" not in committed("llms.txt")
    full = committed("llms-full.txt")
    copied = sum(llms.without_markers(committed(name)).count("DEC-") for name in (GUIDE, README))
    assert full.count("DEC-") == copied
    assert "DEC-" not in full[full.index("\n# Reference\n") :]


# --- The guide links the file; not in the wheel -----------------------------------------------------------------------


def test_guide_links_llms_full() -> None:
    assert f"[`llms-full.txt`]({FULL_URL})" in committed(GUIDE)


def test_full_url_is_the_committed_file() -> None:
    assert FULL_URL == "https://raw.githubusercontent.com/riadovsystems/tgforge/main/llms-full.txt"
    assert all((ROOT / name).is_file() for name in OUTPUTS)
