"""One regeneration command and the generated blocks of the docs (DEC-120; DEC-021 generalised to every derived file).

``python -m codegen`` regenerates the package and then fills the marked blocks of the hand-written docs in a fresh
process. The committed derived files must be exactly what it writes, twice in a row; a stale block is rewritten; a bad
marker fails the command. Every public option of the bots and every filter argument must be mentioned in the docs, so
a new one cannot be forgotten.
"""

from __future__ import annotations

import inspect
import re
import shutil
import subprocess
import sys
from pathlib import Path

import codegen.__main__ as command
import pytest
import yaml
from codegen import docs
from codegen.docs import BLOCKS, CLOSE, DOCUMENTS, DocsError, args_section, bot_options, fill
from codegen.llms import LLMS_DIR, OUTPUTS
from codegen.site import SITE_DIR

from tgforge import AsyncBot, Bot
from tgforge._generated.handlers import KIND_FILTERS

ROOT = Path(__file__).resolve().parents[1]
HANDLING = "docs/pages/handling-updates.md"
"""A topic page with the ``shortcuts`` block (DEC-163)."""
PAGE = (ROOT / HANDLING).read_bytes().decode("utf-8")
CONVENIENCES = (ROOT / "docs" / "pages" / "conveniences.md").read_bytes().decode("utf-8")
STALE_BLOCK = "<!-- generated: shortcuts -->\n\nnothing here yet\n\n<!-- /generated -->"


def _block(text: str, name: str) -> re.Match[str]:
    match = re.search(rf"<!-- generated: {name} -->\n.*?\n{re.escape(CLOSE)}", text, re.S)
    assert match is not None, name
    return match


def _derived(root: Path) -> dict[str, bytes]:
    """Every file ``python -m codegen`` writes, by path relative to ``root``."""
    files = sorted((root / "src" / "tgforge" / "_generated").glob("*.py"))
    files += sorted((root / "src" / "tgforge" / "_sync").rglob("*.py"))
    files += [root / name for name in (*DOCUMENTS, *OUTPUTS)]
    files += sorted((root / LLMS_DIR).glob("*"))
    files += sorted(path for path in (root / SITE_DIR).rglob("*") if path.is_file())
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in files}


# --- The committed docs are current -----------------------------------------------------------------------------------


@pytest.mark.parametrize("name", DOCUMENTS)
def test_committed_docs_blocks_are_current(name: str) -> None:
    text = (ROOT / name).read_bytes().decode("utf-8")
    assert fill(text, name) == text, f"{name} is stale: rerun uv run --group dev python -m codegen"


def test_every_block_is_used() -> None:
    used = {match[1] for name in DOCUMENTS for match in docs.OPEN.finditer((ROOT / name).read_text(encoding="utf-8"))}
    assert used == set(BLOCKS)


def test_stale_block_is_rewritten() -> None:
    stale = PAGE.replace(_block(PAGE, "shortcuts")[0], STALE_BLOCK)
    assert stale != PAGE
    assert fill(stale) == PAGE


def test_fill_is_idempotent() -> None:
    assert fill(fill(PAGE)) == fill(PAGE)


def test_the_documents_are_the_readme_the_guide_and_the_topic_pages() -> None:
    assert DOCUMENTS[:2] == ("README.md", "src/tgforge/AGENTS.md")
    assert set(DOCUMENTS[2:]) == {f"docs/pages/{name}" for name in docs.TOPIC_PAGES}
    assert HANDLING in DOCUMENTS


# --- The command ------------------------------------------------------------------------------------------------------


def _copy_repository(destination: Path) -> Path:
    ignore = shutil.ignore_patterns("__pycache__", "*.egg-info")
    # The inputs of the site: the translations (DEC-142) and the site's own pages (DEC-155).
    site_inputs = [name for name in ("docs/i18n", "docs/pages") if (ROOT / name).is_dir()]
    for directory in ("codegen", "spec", "src", "examples", *site_inputs):
        shutil.copytree(ROOT / directory, destination / directory, ignore=ignore)
    for name in (*DOCUMENTS, "pyproject.toml"):  # pyproject.toml: the ruff settings of codegen.unasync (DEC-162)
        (destination / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, destination / name)
    return destination


def _run_command(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed arguments, the copied repository's codegen
        [sys.executable, "-m", "codegen"], cwd=root, capture_output=True, text=True, check=False
    )


def test_command_regenerates_every_derived_file_twice_identically(tmp_path: Path) -> None:
    root = _copy_repository(tmp_path / "repo")
    committed = _derived(ROOT)
    # Make the copy stale: a docs block, a generated module edited and one deleted, llms-full.txt missing, a site
    # page renamed since (docs/site/ is not copied: the command writes all of it and removes the rest, DEC-139).
    page = root / HANDLING
    page.write_bytes(page.read_bytes().replace(_block(PAGE, "shortcuts")[0].encode(), STALE_BLOCK.encode()))
    (root / "src" / "tgforge" / "_generated" / "enums.py").write_text("# edited by hand\n", encoding="utf-8")
    (root / "src" / "tgforge" / "_generated" / "errors.py").unlink()
    (root / "src" / "tgforge" / "_sync" / "state.py").write_text("# edited by hand\n", encoding="utf-8")
    (root / "src" / "tgforge" / "_sync" / "stale.py").write_text("x = 1\n", encoding="utf-8")
    (root / "llms.txt").write_bytes(b"stale\n")
    (root / LLMS_DIR).mkdir()
    (root / LLMS_DIR / "renamed-since.md").write_bytes(b"# A topic renamed since\n")
    (root / SITE_DIR / "renamed").mkdir(parents=True)
    (root / SITE_DIR / "renamed" / "page.md").write_bytes(b"# A page renamed since\n")
    first = _run_command(root)
    assert first.returncode == 0, first.stderr
    after_first = _derived(root)
    second = _run_command(root)
    assert second.returncode == 0, second.stderr
    assert _derived(root) == after_first
    assert after_first == committed, "the committed derived files are stale: rerun uv run --group dev python -m codegen"
    assert f"{SITE_DIR}/index.md" in committed
    assert not (root / SITE_DIR / "renamed").exists()
    assert not (root / LLMS_DIR / "renamed-since.md").exists()
    assert any(name.startswith(f"{LLMS_DIR}/") for name in committed)


def test_command_stops_at_a_failing_step(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(command, "STEPS", (("codegen.no_such_step",), ("codegen.docs",)))
    assert command.main([]) != 0
    assert "codegen.no_such_step failed" in capsys.readouterr().err


def test_steps_generate_first_then_docs_then_llms_then_site() -> None:
    # the sync runtime before the docs steps, which import the package (DEC-162)
    assert [step[0] for step in command.STEPS] == [
        "codegen.generator",
        "codegen.unasync",
        "codegen.docs",
        "codegen.llms",
        "codegen.site",
    ]


def test_docs_step_fails_on_an_unknown_block(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    text = b"# Title\n\n<!-- generated: no-such-list -->\n<!-- /generated -->\n"
    (tmp_path / "README.md").write_bytes(text)
    monkeypatch.setattr(docs, "ROOT", tmp_path)
    assert docs.main([]) == 1
    error = capsys.readouterr().err
    assert "README.md:3: unknown generated block 'no-such-list'" in error
    assert (tmp_path / "README.md").read_bytes() == text


# --- Markers ----------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("a\n<!-- generated: errors -->\nb\n", "doc.md:2: generated block not closed"),
        ("a\n<!-- /generated -->\n", "doc.md:2: <!-- /generated --> without an open block"),
        (
            "<!-- generated: errors -->\n<!-- generated: shortcuts -->\n<!-- /generated -->\n",
            "doc.md:2: a generated block opened inside the block of line 1",
        ),
        ("<!-- generated: Errors -->\n<!-- /generated -->\n", "doc.md:1: malformed generated marker"),
        ("<!-- generated:errors -->\n<!-- /generated -->\n", "doc.md:1: malformed generated marker"),
        ("<!-- generated: nope -->\n<!-- /generated -->\n", "doc.md:1: unknown generated block 'nope'"),
    ],
)
def test_bad_markers_fail(text: str, message: str) -> None:
    with pytest.raises(DocsError, match=re.escape(message)):
        fill(text, "doc.md")


def test_text_outside_blocks_is_kept() -> None:
    text = "before\n<!-- generated: x -->\nold\n<!-- /generated -->\nafter"
    filled = fill(text, blocks={"x": lambda: "new"})
    assert filled == "before\n<!-- generated: x -->\n\nnew\n\n<!-- /generated -->\nafter"


# --- Sources of the blocks --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("cls", [Bot, AsyncBot], ids=lambda cls: cls.__name__)
def test_args_section_documents_every_option_in_order(cls: type) -> None:
    assert list(args_section(cls.__doc__ or "")) == list(inspect.signature(cls).parameters)


def test_args_section_errors() -> None:
    with pytest.raises(DocsError, match="no 'Args:' section"):
        args_section("Summary.")
    with pytest.raises(DocsError, match="documents 'a' twice"):
        args_section("Summary.\n\nArgs:\n    a: one.\n    a: two.\n")
    assert args_section("Summary.\n\nArgs:\n    a: one\n        more.\n    b: two.\n\nAfter.") == {
        "a": "one more.",
        "b": "two.",
    }


def test_each_filter_description_holds_for_every_decorator_taking_it() -> None:
    per_kind = docs.kind_filter_descriptions()
    assert set(per_kind) == set(KIND_FILTERS)
    shown = docs.filter_descriptions()
    for kind, entries in per_kind.items():
        assert set(entries) == set(KIND_FILTERS[kind]), kind
        for name, text in entries.items():
            assert text == shown[name], (kind, name)
    assert shown["func"].startswith("A callable taking the handler's payload")
    assert not any(f"`{payload}`" in shown["func"] for payload in ("Message", "CallbackQuery", "Poll"))


def test_a_kind_specific_first_sentence_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        docs,
        "kind_filter_descriptions",
        lambda: {"message": {"func": "Takes the Message."}, "poll": {"func": "Takes the Poll."}},
    )
    with pytest.raises(DocsError, match="filter 'func' differs between on_message and on_poll"):
        docs.filter_descriptions()


def test_bot_options_have_defaults_and_descriptions() -> None:
    options = bot_options()
    assert options["token"] == ("required", "The token from @BotFather.")
    assert options["base_url"][0] == '`"https://api.telegram.org"`'
    assert options["safe_edits"][0] == "`True`"


# --- Every option and filter is documented ----------------------------------------------------------------------------


def _documented_names() -> set[str]:
    names = {
        parameter.name
        for cls in (Bot, AsyncBot)
        for parameter in inspect.signature(cls).parameters.values()
        if parameter.kind is inspect.Parameter.KEYWORD_ONLY
    }
    return names | {name for filters in KIND_FILTERS.values() for name in filters}


def missing_mentions(text: str) -> set[str]:
    """The public bot options and filter arguments ``text`` never mentions as `` `name=`` or `` `name` ``."""
    return {name for name in _documented_names() if not re.search(rf"`{re.escape(name)}[=`]", text)}


def test_every_option_and_filter_is_mentioned_in_the_docs() -> None:
    text = "\n".join((ROOT / name).read_text(encoding="utf-8") for name in DOCUMENTS)
    assert missing_mentions(text) == set()


def test_mention_check_fails_for_a_removed_option() -> None:
    assert {"rate_limit", "prefix"} <= _documented_names()
    fixture = (PAGE + CONVENIENCES).replace("rate_limit", "rate_lim").replace("`prefix", "`pre")
    assert missing_mentions(fixture) == {"rate_limit", "prefix"}


# --- CI ---------------------------------------------------------------------------------------------------------------


def test_ci_regenerates_and_fails_on_any_diff() -> None:
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    runs = "\n".join(step.get("run", "") for step in workflow["jobs"]["lint"]["steps"])
    assert "uv run --locked --group dev python -m codegen\n" in runs
    assert "git diff --exit-code\n" in runs  # the whole repository, no path
    assert "git ls-files --others --exclude-standard)" in runs
    assert "codegen.generator" not in runs
    assert "publish" not in (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
