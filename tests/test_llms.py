"""``llms.txt``, the per-topic files of ``llms/`` and ``llms-full.txt`` at the repository root (DEC-118, DEC-134,
DEC-163).

All are written by ``python -m codegen`` (its ``codegen.llms`` step) from the spec, ``overrides.yaml``, the README,
the topic pages of the site, the guide, ``examples/`` and the package; the committed files must be exactly what it
renders (the command itself is run twice in ``tests/test_regenerate.py``). ``llms.txt`` is the llmstxt.org table of
contents of the per-topic files, each at most 48 KB; ``llms-full.txt`` is their concatenation.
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
from codegen.llms import (
    CAP,
    FULL_HEADER,
    FULL_URL,
    GUIDE,
    INDEX_HEADER,
    LLMS_DIR,
    OUTPUTS,
    README,
    SITE_URL,
    headings,
    split_group,
)
from codegen.spec import decode

from tgforge.__main__ import _entries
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
def topics() -> list[llms.Topic]:
    return llms.topics(ROOT)


@pytest.fixture(scope="module")
def reference(topics: list[llms.Topic]) -> str:
    """The reference files in order, as in ``llms-full.txt``."""
    return "\n".join(topic.text for topic in topics if topic.part == "Reference")


def reference_names(text: str) -> list[str]:
    return re.findall(r"^## `([^`]+)`$", text, re.M)


def entry(reference: str, name: str) -> str:
    return reference.split(f"## `{name}`\n\n", 1)[1].split("\n## ", 1)[0]


# --- Reproducible, current --------------------------------------------------------------------------------------------


def test_committed_files_are_current(rendered: dict[str, str]) -> None:
    on_disk = {f"{LLMS_DIR}/{path.name}" for path in (ROOT / LLMS_DIR).iterdir()}
    assert set(rendered) == {*OUTPUTS, *on_disk}
    for name, text in rendered.items():
        assert committed(name) == text, f"{name} is stale: rerun uv run --group dev python -m codegen"


def test_rendering_is_deterministic(rendered: dict[str, str]) -> None:
    assert llms.render(ROOT) == rendered
    for text in rendered.values():
        assert "\r" not in text
        assert text.endswith("\n")
        assert not text.endswith("\n\n")


def test_main_writes_every_file_and_removes_a_stale_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rendered: dict[str, str]
) -> None:
    for directory in ("spec", "examples", "src/tgforge", LLMS_DIR):
        (tmp_path / directory).mkdir(parents=True)
    (tmp_path / PAGES_DIR).mkdir(parents=True)
    for name in (
        "spec/bot_api.json",
        "spec/bot_api_errors.json",
        "spec/overrides.yaml",
        README,
        GUIDE,
        *(f"{PAGES_DIR}/{p}" for p in TOPIC_PAGES),
    ):
        (tmp_path / name).write_bytes((ROOT / name).read_bytes())
    for path in (ROOT / "examples").rglob("*.py"):
        target = tmp_path / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    (tmp_path / "llms.txt").write_bytes(b"stale\n")
    (tmp_path / LLMS_DIR / "renamed-since.md").write_bytes(b"# Gone\n")
    monkeypatch.setattr(llms, "ROOT", tmp_path)
    assert llms.main([]) == 0
    for name, text in rendered.items():
        assert (tmp_path / name).read_bytes() == text.encode("utf-8")
    assert not (tmp_path / LLMS_DIR / "renamed-since.md").exists()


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


def test_a_guide_section_without_its_line_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delitem(llms.GUIDE_ABOUT, "State")
    with pytest.raises(llms.LlmsError, match="the section 'State' has no line in GUIDE_ABOUT"):
        llms.topics(ROOT)


# --- Header lines -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(("name", "header"), [("llms.txt", INDEX_HEADER), ("llms-full.txt", FULL_HEADER)])
def test_header_line_under_the_title(name: str, header: str) -> None:
    lines = committed(name).split("\n")
    assert lines[0].startswith("# tgforge")
    assert lines[1] == ""
    assert lines[2] == header
    assert NOT_THE_SPEC in header
    assert '"Full" means all docs' in header
    assert "48 KB" in header


def test_full_header_points_to_the_per_topic_files_first() -> None:
    assert f"[llms.txt]({SITE_URL}/llms.txt)" in FULL_HEADER
    assert "The per-topic files are the better start" in FULL_HEADER
    assert FULL_HEADER.index("llms.txt") < FULL_HEADER.index("the guide")


# --- The per-topic files ----------------------------------------------------------------------------------------------


def test_every_file_is_under_the_cap(rendered: dict[str, str]) -> None:
    files = {name: text for name, text in rendered.items() if name.startswith(f"{LLMS_DIR}/")}
    assert len(files) > 30
    for name, text in files.items():
        assert len(text.encode("utf-8")) <= CAP, name
        assert name.endswith(".md") and "/" not in name.removeprefix(f"{LLMS_DIR}/"), name
    assert CAP == 48 * 1024


def test_every_public_name_is_in_exactly_one_file(topics: list[llms.Topic]) -> None:
    found = [(name, topic.name) for topic in topics for name in reference_names(topic.text)]
    names = [name for name, _ in found]
    assert len(names) == len(set(names))
    assert set(names) == {entry.name for entry in _entries().values()}


def test_a_group_over_the_cap_is_split_in_order() -> None:
    entries = [f"## `name_{number}`\n\n{'x' * 400}\n" for number in range(10)]
    parts = split_group("Fake group", "The intro.", entries, cap=2600)
    assert [title for title, _ in parts] == ["Fake group", "Fake group (2)"]
    first, second = (text for _, text in parts)
    assert first.startswith("# Fake group\n\nThe intro.\n\n## `name_0`")
    assert second.startswith("# Fake group (2)\n\n## `name_")
    assert "The intro." not in second
    assert reference_names(first) + reference_names(second) == [f"name_{number}" for number in range(10)]
    assert all(len(text.encode()) + 1 <= 2600 for _, text in parts)
    assert split_group("Small", "Intro.", entries[:2]) == [
        ("Small", "# Small\n\nIntro.\n\n" + "\n".join(entries[:2]).rstrip("\n"))
    ]
    with pytest.raises(llms.LlmsError, match="Huge: an entry over the cap"):
        split_group("Huge", "", ["x" * 3000], cap=2600)


def test_a_page_over_the_cap_is_cut_at_its_sections() -> None:
    text = "# Page\n\nIntro.\n\n## One\n\n" + "a" * 300 + "\n\n## Two\n\n```\n## not a heading\n```\n\n## Three\n\nc\n"
    found = llms._hand_written("page.md", "Page", "about", "Pages", text, cap=330)
    assert [(topic.name, topic.title) for topic in found] == [("page.md", "Page"), ("page-2.md", "Page (2)")]
    assert found[0].text.endswith("a" * 300)
    assert found[1].text.startswith("## Two\n\n```\n## not a heading\n```\n\n## Three")
    assert "\n\n".join(topic.text for topic in found) == text.rstrip("\n")
    with pytest.raises(llms.LlmsError, match="page.md: a part of"):
        llms._hand_written("page.md", "Page", "about", "Pages", text, cap=100)


def test_the_guide_and_the_pages_are_copied_as_written(topics: list[llms.Topic]) -> None:
    guide = [topic for topic in topics if topic.part == "Guide"]
    sections = [title for level, title in headings(committed(GUIDE)) if level == 2]
    assert [topic.title for topic in guide] == sections
    assert [topic.name for topic in guide][:2] == ["guide-the-mental-model.md", "guide-a-complete-bot.md"]
    assert guide[0].text.startswith("# Writing Telegram bots")  # the title and introduction with the first section
    assert "\n\n".join(topic.text for topic in guide) == llms.without_markers(committed(GUIDE)).rstrip("\n")
    # a page over the cap is cut at its sections into "<page>.md", "<page>-2.md", … (handling-updates.md)
    pages: dict[str, list[str]] = {}
    for topic in (topic for topic in topics if topic.part == "Pages"):
        pages.setdefault(re.sub(r"-\d+\.md$", ".md", topic.name), []).append(topic.text)
    assert list(pages) == ["readme.md", *TOPIC_PAGES]
    assert "\n\n".join(pages["readme.md"]) == llms.without_markers(committed(README)).rstrip("\n")
    for name in TOPIC_PAGES:
        assert "\n\n".join(pages[name]) == llms.without_markers(page(name)).rstrip("\n"), name
    assert all("<!-- generated" not in topic.text for topic in topics)


def test_methods_by_their_docs_section(topics: list[llms.Topic], reference: str) -> None:
    by_name = {name: topic for topic in topics for name in reference_names(topic.text)}
    assert by_name["send_message"].name == "reference-methods-available-methods.md"
    assert by_name["get_updates"].name == "reference-methods-getting-updates.md"
    assert by_name["edit_message_text"].name == "reference-methods-updating-messages.md"
    assert by_name["send_sticker"].name == "reference-methods-stickers.md"
    assert by_name["answer_inline_query"].name == "reference-methods-inline-mode.md"
    assert by_name["send_invoice"].name == "reference-methods-payments.md"
    assert by_name["reply_to"].name == "reference-shortcuts.md"
    assert by_name["ChatNotFound"].name.startswith("reference-errors")  # its part moves as the classes grow
    assert by_name["html.bold"].name == "reference-conveniences.md"
    # The methods in spec order across their files, then the shortcuts in overrides.yaml order.
    names = reference_names(reference)
    methods = [python_name(method.name) for method in SPEC.methods]
    assert names[: len(methods)] == methods
    assert names[len(methods) : len(methods) + len(SHORTCUTS)] == SHORTCUTS
    split = [topic.title for topic in topics if topic.title.startswith("Bot API methods: Available methods")]
    assert split == ["Bot API methods: Available methods", "Bot API methods: Available methods (2)"]


def test_types_by_the_first_method_that_takes_or_returns_them(topics: list[llms.Topic]) -> None:
    groups = llms.type_groups(SPEC)
    assert groups["Update"] == "Getting updates"  # returned by getUpdates
    assert groups["Message"] == "Available methods"  # returned by sendMessage
    assert groups["ChatMemberOwner"] == groups["ChatMember"] == "Available methods"  # a union's member with it
    assert groups["StickerSet"] == "Stickers"
    assert "PhotoSize" not in groups  # a field of other types only
    by_name = {name: topic for topic in topics for name in reference_names(topic.text)}
    assert by_name["Update"].name == "reference-types-getting-updates.md"
    assert by_name["StickerSet"].name == "reference-types-stickers.md"
    other = [name for topic in topics if topic.title.startswith("Types: other") for name in reference_names(topic.text)]
    assert "PhotoSize" in other
    assert other == sorted(other)  # by name


# --- llms.txt ---------------------------------------------------------------------------------------------------------


def test_index_follows_llmstxt_format() -> None:
    text = committed("llms.txt")
    assert text.startswith("# tgforge\n\n> ")
    assert [title for level, title in headings(text) if level == 1] == ["tgforge"]
    sections = [title for level, title in headings(text) if level == 2]
    assert sections == ["Guide", "Pages", "Reference", "Examples", "Optional"]
    body = text.split("\n## ", 1)[1]
    paragraphs = [intro for intro in llms._PARTS.values()]
    for line in body.splitlines():
        assert not line or line.startswith(("## ", "- [")) or line in sections or line in paragraphs, line


def test_index_links_every_file_once_in_order(topics: list[llms.Topic]) -> None:
    text = committed("llms.txt")
    links = re.findall(r"\]\(([^)]+)\)", text)
    assert links and all(link.startswith(f"{SITE_URL}/") for link in links)
    files = [link for link in links if link.startswith(f"{SITE_URL}/{LLMS_DIR}/")]
    assert files == [f"{SITE_URL}/{LLMS_DIR}/{topic.name}" for topic in topics]
    on_disk = sorted(path.name for path in (ROOT / LLMS_DIR).iterdir())
    assert sorted(link.rsplit("/", 1)[1] for link in files) == on_disk
    for topic in topics:
        assert f"- [{topic.title}]({topic.url}): {topic.about}\n" in text
    assert f"[llms-full.txt]({FULL_URL})" in text
    assert f"[Examples]({SITE_URL}/examples/)" in text
    assert f"[echo.py]({SITE_URL}/examples/echo/): " in text
    assert f"[routers/]({SITE_URL}/examples/routers/): " in text
    assert f"- [Errors]({SITE_URL}/llms/reference-errors.md): every exception" in text
    assert (
        "`send_message`" in text.split(f"{SITE_URL}/llms/reference-methods-available-methods.md", 1)[1].split("\n")[0]
    )


def test_index_summary_counts_come_from_the_spec() -> None:
    text = committed("llms.txt")
    assert f"all {len(SPEC.methods)} methods and {len(SPEC.types)} types of Bot API {SPEC.version}" in text


# --- llms-full.txt ----------------------------------------------------------------------------------------------------


def test_full_is_the_concatenation_of_the_files(rendered: dict[str, str], topics: list[llms.Topic]) -> None:
    full = committed("llms-full.txt")
    head = f"# tgforge: all the documentation in one file\n\n{FULL_HEADER}\n\n"
    assert full == head + "\n".join(rendered[f"{LLMS_DIR}/{topic.name}"] for topic in topics)


def test_full_has_the_guide_the_readme_and_every_topic_page() -> None:
    full = committed("llms-full.txt")
    for name in (GUIDE, README, *(f"{PAGES_DIR}/{name}" for name in TOPIC_PAGES)):
        text = llms.without_markers(committed(name)).rstrip("\n")
        assert text in full, name
    assert "<!-- generated" not in full
    assert "<!-- /generated" not in full
    titles = ("# Writing Telegram bots", "\n# tgforge\n", "\n# Calling the API\n", "\n# Versioning\n")
    order = [full.index(title) for title in (*titles, "\n# Bot API methods: Getting updates\n")]
    assert order == sorted(order)


def test_full_has_every_method_shortcut_type_and_named_error(reference: str) -> None:
    names = reference_names(reference)
    assert len(names) == len(set(names))
    assert {typedef.name for typedef in SPEC.types} <= set(names)
    assert {cls.__name__ for _, _, cls in NAMED_ERRORS} <= set(names)
    for title in ("Shortcuts", "Types: other", "Errors", "Conveniences: options and helpers"):
        assert f"# {title}\n" in reference


def test_method_entry_has_signature_and_one_line_description(reference: str) -> None:
    description, rest = entry(reference, "send_message").split("\n\n", 1)
    assert description == "Bot API method sendMessage; awaited on AsyncBot. Use this method to send text messages."
    assert rest.startswith("```python\nbot.send_message(\n")
    assert "    text: str,\n" in rest


def test_type_entry_has_its_fields(reference: str) -> None:
    found = entry(reference, "User")
    assert "    id: int,\n" in found
    assert "    first_name: str,\n" in found


def test_named_error_entry_has_its_hint(reference: str) -> None:
    for _, _, cls in NAMED_ERRORS:
        found = entry(reference, cls.__name__)
        assert f"What to do: {cls.hint}" in found, cls.__name__
        assert f"class {cls.__name__}({cls.__mro__[1].__name__})" in found


def test_conveniences_with_their_options(topics: list[llms.Topic]) -> None:
    conveniences = next(topic.text for topic in topics if topic.name == "reference-conveniences.md")
    assert "| `safe_edits` | `True` |" in conveniences  # the switches with their off value
    assert "| `token` | required |" in conveniences  # every bot option
    assert "## `html.bold`" in conveniences


def test_reference_text_is_not_markdown_escaped(reference: str) -> None:
    assert entry(reference, "RichBlockParagraph").split("\n", 1)[0] == (
        "Type (tgforge.types). A text paragraph, corresponding to the HTML tag <p>."
    )


def test_no_dec_reference_outside_the_hand_written_docs(topics: list[llms.Topic]) -> None:
    """The reference and the index never show a DEC number; the README / guide / pages text is copied as written."""
    assert "DEC-" not in committed("llms.txt")
    full = committed("llms-full.txt")
    names = (GUIDE, README, *(f"{PAGES_DIR}/{name}" for name in TOPIC_PAGES))
    copied = sum(llms.without_markers(committed(name)).count("DEC-") for name in names)
    assert full.count("DEC-") == copied
    assert all("DEC-" not in topic.text for topic in topics if topic.part == "Reference")


# --- The guide links the files; not in the wheel ----------------------------------------------------------------------


def test_guide_links_llms_txt_and_llms_full() -> None:
    assert f"[`llms.txt`]({SITE_URL}/llms.txt)" in committed(GUIDE)
    assert f"[`llms-full.txt`]({FULL_URL})" in committed(GUIDE)


def test_full_url_is_the_file_on_the_site() -> None:
    assert FULL_URL == "https://tgforge.riadov.app/llms-full.txt"
    assert all((ROOT / name).is_file() for name in OUTPUTS)
