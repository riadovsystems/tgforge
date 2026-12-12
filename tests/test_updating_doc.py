"""The maintainer runbook ``docs/dev/UPDATING.md`` (DEC-143) checked against the code, offline.

Every module, subcommand, script and workflow it names exists; the branch and labels are the constants of
``scripts/update_pr.py``; the deploy command is ``docs/dev/DEPLOY.md``'s; the prompt names every gate; the 60-day
section says how to re-enable the schedule.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType

import pytest
from codegen import changelog

ROOT = Path(__file__).resolve().parents[1]
RUNBOOK = ROOT / "docs" / "dev" / "UPDATING.md"
TEXT = RUNBOOK.read_text(encoding="utf-8")

# The gates of DEC-143: each must be named inside the prompt block.
GATES = (
    "git push",
    "gh pr ready",
    "gh pr merge --squash",
    "codegen.changelog release X.Y.Z",
    "uv lock",
    "tag vX.Y.Z",
    "site deploy",
    "release run is green",
    "explicit OK",
)


def _load_update_pr() -> ModuleType:
    path = ROOT / "scripts" / "update_pr.py"
    spec = importlib.util.spec_from_file_location("updating_doc_update_pr", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["updating_doc_update_pr"] = module
    spec.loader.exec_module(module)
    return module


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    assert match is not None, f"no '## {heading}' section"
    return match.group(1)


def _blocks(text: str, language: str) -> list[str]:
    return re.findall(rf"^```{language}\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)


def _prompt() -> str:
    blocks = _blocks(_section(TEXT, "The prompt for the auto PR"), "text")
    assert len(blocks) == 1
    return blocks[0]


def test_modules_exist() -> None:
    modules = set(re.findall(r"python -m (codegen(?:\.\w+)?)", TEXT))
    assert {"codegen", "codegen.update", "codegen.changelog", "codegen.site", "codegen.fetch_docs"} <= modules
    for module in modules:
        parts = module.split(".")
        path = ROOT.joinpath(*parts[:-1], f"{parts[-1]}.py") if len(parts) > 1 else ROOT / "codegen" / "__main__.py"
        assert path.is_file(), module


def test_changelog_subcommands_exist(capsys: pytest.CaptureFixture[str]) -> None:
    named = set(re.findall(r"codegen\.changelog (\w+)", TEXT))
    assert "release" in named
    for command in named:
        with pytest.raises(SystemExit) as exit_info:
            changelog.main([command, "--help"])
        assert exit_info.value.code == 0, command
    capsys.readouterr()


def test_scripts_exist() -> None:
    scripts = set(re.findall(r"scripts/(\w+\.py)", TEXT))
    assert {"update_pr.py", "deploy_site.py", "build_site.py"} <= scripts
    for script in scripts:
        assert (ROOT / "scripts" / script).is_file(), script


def test_workflows_exist() -> None:
    workflows = set(re.findall(r"\b([\w-]+\.yml)\b", TEXT))
    assert {"update.yml", "ci.yml", "release.yml"} <= workflows
    for name in workflows:
        assert (ROOT / ".github" / "workflows" / name).is_file(), name


def test_branch_and_labels_are_the_script_constants() -> None:
    update_pr = _load_update_pr()
    assert set(re.findall(r"\bauto/[\w-]+", TEXT)) == {update_pr.BRANCH}
    assert set(re.findall(r"\bbot-api-(?:update|parser)\b", TEXT)) == {update_pr.PR_LABEL, update_pr.ISSUE_LABEL}
    assert set(re.findall(r"`(bot-api-[\w-]+)`", TEXT)) <= set(update_pr.LABELS)
    assert update_pr.ISSUE_TITLE in TEXT
    assert f"gh workflow run {update_pr.CI_WORKFLOW} --ref {update_pr.BRANCH}" in TEXT


def test_deploy_command_is_deploy_md() -> None:
    deploy = (ROOT / "docs" / "dev" / "DEPLOY.md").read_text(encoding="utf-8")
    ours = [block for block in _blocks(TEXT, "sh") if "docker run" in block]
    theirs = [block for block in _blocks(deploy, "sh") if "docker run" in block]
    assert len(ours) == 1
    assert ours == theirs


def test_prompt_names_every_gate() -> None:
    prompt = _prompt()
    for gate in GATES:
        assert gate in prompt, gate
    assert "auto/bot-api-update" in prompt
    assert "no ARGS" in prompt


def test_prompt_names_the_checks() -> None:
    prompt = _prompt()
    for check in (
        "ruff check --fix .",
        "ruff format .",
        "pytest -q",
        "pyright",
        "python -m codegen` with no",
        "uv run --group docs python scripts/build_site.py",
    ):
        assert check in prompt, check


def test_spec_files_exist() -> None:
    files = set(re.findall(r"\bspec/[\w.]+\.(?:json|yaml|txt)\b", TEXT))
    assert {"spec/error_sources.json", "spec/bot_api_errors.json", "spec/error_hints_pending.txt"} <= files
    for name in files:
        assert (ROOT / name).is_file(), name


def test_prompt_asks_for_a_hint_per_new_error_and_an_example_per_new_method() -> None:
    prompt = " ".join(_prompt().split())
    assert 'Every new error text (the body\'s "Added errors") needs a hand-written hint' in prompt
    assert "every new method a hand-written example; the codegen check fails until the hint exists" in prompt
    assert '(and, once "Hand example for every method" is done, the example)' in prompt
    assert "`{entry, error_code, name, hint}`" in prompt
    assert '"Removed errors"' in prompt
    assert "DEC-185, DEC-186" in prompt


def test_the_daily_job_checks_the_error_sources() -> None:
    section = " ".join(_section(TEXT, "What the daily job does").split())
    assert "the newest commit of tdlib/telegram-bot-api's default branch" in section
    assert "the page or the error sources could not be fetched" in section
    assert "`python -m codegen` fails until it has one" in section


def test_sixty_day_section() -> None:
    section = _section(TEXT, "Keeping the schedule alive: the 60-day pause")
    assert "60 days" in section
    assert "gh workflow enable update.yml" in section


def test_who_does_what_table() -> None:
    section = _section(TEXT, "Who does what")
    assert "| Claude alone | Only after the maintainer's explicit OK |" in section
    assert "squash" in section


def test_agents_md_points_here() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    pointers = [line for line in agents.splitlines() if "docs/dev/UPDATING.md" in line]
    # The pointer line and the two exceptions it allows (the post-release deploy and the tag, DEC-143).
    assert len(pointers) == 3
    assert any("deploy" in line for line in pointers)
    assert any("tag is pushed" in line for line in pointers)
