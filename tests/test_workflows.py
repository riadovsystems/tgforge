"""The GitHub workflows (DEC-143): triggers, permissions, pinned actions and the daily update job, offline.

The YAML is parsed with pyyaml; nothing runs on GitHub. PyYAML reads the key ``on`` as the boolean ``True``, so
:func:`triggers` looks it up under both.
"""

from __future__ import annotations

import importlib.util
import re
import shlex
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
NAMES = ("ci.yml", "release.yml", "update.yml")
SHA_USES = re.compile(r"^\s*-?\s*uses:\s*([\w.-]+/[\w./-]+)@([0-9a-f]{40}) # v\d+\.\d+\.\d+\s*$")


def _load_script(name: str) -> ModuleType:
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"workflows_{name}", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[f"workflows_{name}"] = module
    spec.loader.exec_module(module)
    return module


def workflow(name: str) -> dict[Any, Any]:
    loaded: dict[Any, Any] = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    return loaded


def triggers(name: str) -> dict[str, Any]:
    loaded = workflow(name)
    found: dict[str, Any] | None = loaded.get("on", loaded.get(True))
    assert found is not None
    return found


def steps(name: str) -> list[dict[str, Any]]:
    return [step for job in workflow(name)["jobs"].values() for step in job["steps"]]


def update_steps() -> list[dict[str, Any]]:
    return workflow("update.yml")["jobs"]["update"]["steps"]


def test_the_workflow_files() -> None:
    assert sorted(path.name for path in WORKFLOWS.iterdir()) == sorted(NAMES)


def test_triggers() -> None:
    assert set(triggers("update.yml")) == {"schedule", "workflow_dispatch"}
    [schedule] = triggers("update.yml")["schedule"]
    minute, hour, *rest = schedule["cron"].split()
    assert minute.isdigit() and int(minute) not in (0, 30), "an off-the-hour minute"
    assert hour.isdigit() and rest == ["*", "*", "*"], "daily"
    assert "workflow_dispatch" in triggers("ci.yml")
    for name in NAMES:
        assert not {"pull_request_target", "workflow_run"} & set(triggers(name)), name


def test_update_runs_only_in_the_repository_one_job_not_cancelled() -> None:
    loaded = workflow("update.yml")
    assert list(loaded["jobs"]) == ["update"]
    assert loaded["jobs"]["update"]["if"] == "github.repository == 'riadovsystems/tgforge'"
    assert loaded["concurrency"]["cancel-in-progress"] is False
    assert loaded["concurrency"]["group"]


def test_permissions() -> None:
    update = workflow("update.yml")
    assert update["permissions"] == {}
    assert update["jobs"]["update"]["permissions"] == {
        "contents": "write",
        "pull-requests": "write",
        "issues": "write",
        "actions": "write",
    }
    for name in ("ci.yml", "release.yml"):
        loaded = workflow(name)
        assert loaded["permissions"] == {"contents": "read"}, name
        for job_name, job in loaded["jobs"].items():
            assert "actions" not in job.get("permissions", {}), (name, job_name)
            assert all(value != "write" for key, value in job.get("permissions", {}).items() if key != "id-token")
    assert workflow("release.yml")["jobs"]["publish"]["permissions"] == {"id-token": "write"}


@pytest.mark.parametrize("name", NAMES)
def test_no_secret_but_the_default_token(name: str) -> None:
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    assert "secrets." not in text
    for expression in re.findall(r"\$\{\{(.*?)\}\}", text):
        assert "token" not in expression or expression.strip() == "github.token", expression


def test_update_token() -> None:
    assert workflow("update.yml")["jobs"]["update"]["env"] == {"GH_TOKEN": "${{ github.token }}"}


@pytest.mark.parametrize("name", NAMES)
def test_every_action_pinned_to_a_commit(name: str) -> None:
    lines = [line for line in (WORKFLOWS / name).read_text(encoding="utf-8").splitlines() if "uses:" in line]
    assert lines
    for line in lines:
        assert SHA_USES.match(line), line
    assert len(lines) == sum("uses" in step for step in steps(name))


def test_same_action_same_pin() -> None:
    pins: dict[str, set[str]] = {}
    for name in NAMES:
        for line in (WORKFLOWS / name).read_text(encoding="utf-8").splitlines():
            if match := SHA_USES.match(line):
                pins.setdefault(match.group(1), set()).add(line.split("@", 1)[1])
    assert all(len(found) == 1 for found in pins.values()), pins


def test_no_expression_inside_a_run_script_of_update() -> None:
    for step in update_steps():
        assert "${{" not in step.get("run", ""), step.get("name")


def test_update_checkout_has_the_full_history() -> None:
    [checkout] = [step for step in update_steps() if step.get("uses", "").startswith("actions/checkout@")]
    assert checkout["with"]["fetch-depth"] == 0


def _commands(run: str) -> list[list[str]]:
    return [shlex.split(line) for line in run.splitlines() if line.strip().startswith("uv run ")]


def test_modules_and_scripts_named_in_run_exist() -> None:
    seen: list[str] = []
    for step in update_steps():
        for words in _commands(step.get("run", "")):
            for index, word in enumerate(words):
                if word == "-m":
                    module = words[index + 1]
                    assert importlib.util.find_spec(module) is not None, module
                    seen.append(module)
                elif word.startswith("scripts/"):
                    assert (ROOT / word).is_file(), word
                    seen.append(word)
    assert seen == ["codegen.update", "scripts/build_site.py", "scripts/update_pr.py"]


def test_the_check_steps_and_their_outcomes() -> None:
    by_id = {step["id"]: step for step in update_steps() if "id" in step}
    checks = {"format": "ruff format --check .", "pytest": "pytest -q", "pyright": "pyright", "site": "build_site.py"}
    for step_id, command in checks.items():
        step = by_id[step_id]
        assert step["continue-on-error"] is True and step["if"] == "steps.update.outputs.outcome == 'changed'"
        assert step["run"].endswith(command)
    last = update_steps()[-1]
    assert last["env"]["OUTCOME"] == "${{ steps.update.outputs.outcome }}"
    assert last["env"]["CODEGEN"] == "${{ steps.update.outputs.codegen }}"
    for variable, step_id in {"FORMAT": "format", "PYTEST": "pytest", "PYRIGHT": "pyright", "SITE": "site"}.items():
        assert last["env"][variable] == f"${{{{ steps.{step_id}.outcome }}}}"
        assert f'=${variable}"' in last["run"]
    body = '--body "$RUNNER_TEMP/update-body.md"'
    assert by_id["update"]["run"].endswith(body) and body in last["run"]


def test_site_build_equal_to_the_deploy_script() -> None:
    deploy_site = _load_script("deploy_site")
    [site] = [step for step in update_steps() if step.get("id") == "site"]
    assert tuple(shlex.split(site["run"])) == deploy_site.BUILD_COMMAND


def test_branch_labels_and_ci_workflow_equal_to_the_script() -> None:
    update_pr = _load_script("update_pr")
    assert (WORKFLOWS / update_pr.CI_WORKFLOW).is_file()
    assert "workflow_dispatch" in triggers(update_pr.CI_WORKFLOW)
    text = (WORKFLOWS / "update.yml").read_text(encoding="utf-8")
    assert update_pr.BRANCH in text and update_pr.CI_WORKFLOW in text
    assert set(update_pr.LABELS) == {"bot-api-update", "bot-api-parser"}
    assert update_pr.BRANCH == "auto/bot-api-update"
