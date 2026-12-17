"""The GitHub workflows (DEC-143): triggers, permissions, pinned actions and the daily update job, offline.

The YAML is parsed with pyyaml; nothing runs on GitHub. PyYAML reads the key ``on`` as the boolean ``True``, so
:func:`triggers` looks it up under both.
"""

from __future__ import annotations

import ast
import importlib.util
import re
import shlex
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml
from codegen import changelog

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
            if (name, job_name) not in {("release.yml", "publish"), ("release.yml", "github-release")}:
                assert "permissions" not in job, (name, job_name)
    release = workflow("release.yml")["jobs"]
    assert release["publish"]["permissions"] == {"id-token": "write"}
    assert release["github-release"]["permissions"] == {"contents": "write"}


@pytest.mark.parametrize("name", NAMES)
def test_no_secret_but_the_default_token(name: str) -> None:
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    assert "secrets." not in text
    for expression in re.findall(r"\$\{\{(.*?)\}\}", text):
        assert "token" not in expression or expression.strip() == "github.token", expression


ERROR_SOURCES = '/usr/bin/python3 -I codegen/fetch_errors.py --newest --output "$RUNNER_TEMP/error_sources"'


def test_update_token_only_in_the_last_step_and_the_error_sources_fetch() -> None:
    job = workflow("update.yml")["jobs"]["update"]
    assert "env" not in job
    *earlier, last = job["steps"]
    assert last["env"]["GH_TOKEN"] == "${{ github.token }}"  # noqa: S105 - the expression, not a token
    assert last["env"]["GH_REPO"] == "${{ github.repository }}"  # not the remotes of the checkout
    # DEC-199: the REST API's limit; committed stdlib code, the system Python isolated, before anything is generated
    [fetch] = [step for step in earlier if "github.token" in str(step)]
    assert fetch["env"] == {"GITHUB_TOKEN": "${{ github.token }}"}
    assert fetch["run"] == ERROR_SOURCES
    runs = [step.get("run", "") for step in earlier]
    assert all("uv " not in run for run in runs[: earlier.index(fetch)])
    assert earlier.index(fetch) == [step.get("id") for step in earlier].index("update") - 1
    for step in earlier:
        assert "GH_TOKEN" not in step.get("env", {}), step.get("name")
    assert (WORKFLOWS / "update.yml").read_text(encoding="utf-8").count("github.token") == 2


def test_fetch_errors_runs_as_a_standard_library_script() -> None:
    """The fetch step runs ``codegen/fetch_errors.py`` by path with ``-I``: it may import nothing of the checkout."""
    tree = ast.parse((ROOT / "codegen" / "fetch_errors.py").read_text(encoding="utf-8"))
    imported = {
        alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names
    } | {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
    assert imported <= sys.stdlib_module_names | {"__future__"}, imported


def test_update_reads_the_fetched_error_sources() -> None:
    [update] = [step for step in update_steps() if step.get("id") == "update"]
    assert '--error-sources "$RUNNER_TEMP/error_sources"' in update["run"]
    assert "env" not in update


def test_update_checkout_keeps_no_credentials() -> None:
    checkouts = [step for step in update_steps() if step.get("uses", "").startswith("actions/checkout@")]
    assert checkouts
    for checkout in checkouts:
        assert checkout["with"]["persist-credentials"] is False


def test_update_runs_the_copy_of_the_script_made_before_the_update() -> None:
    names = [step.get("id") or step.get("run", "") for step in update_steps()]
    copy = 'cp scripts/update_pr.py "$RUNNER_TEMP/update_pr.py"'
    assert names.index(copy) < names.index("update")
    last = update_steps()[-1]["run"]
    # The system interpreter, isolated; not uv, which picks the checkout's .venv (its .pth files run even with -I).
    assert '/usr/bin/python3 -I "$RUNNER_TEMP/update_pr.py" "$@"' in last.splitlines()[-1]
    assert "uv " not in last and ".venv" not in last
    assert "scripts/" not in last
    assert "git " not in last and "gh " not in last  # nothing but the copy talks to GitHub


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
    return [shlex.split(line) for line in run.splitlines() if line.strip().startswith(("uv run ", "/usr/bin/python3 "))]


def test_modules_and_scripts_named_in_run_exist() -> None:
    seen: list[str] = []
    for step in update_steps():
        for words in _commands(step.get("run", "")):
            for index, word in enumerate(words):
                if word == "-m":
                    module = words[index + 1]
                    assert importlib.util.find_spec(module) is not None, module
                    seen.append(module)
                elif word.startswith(("scripts/", "codegen/")):
                    assert (ROOT / word).is_file(), word
                    seen.append(word)
                elif word.startswith("$RUNNER_TEMP/") and word.endswith(".py"):
                    assert (ROOT / "scripts" / word.removeprefix("$RUNNER_TEMP/")).is_file(), word
                    seen.append(word)
    assert seen == [
        "codegen/fetch_errors.py",
        "codegen.update",
        "scripts/build_site.py",
        "$RUNNER_TEMP/update_pr.py",
    ]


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
    assert last["env"]["POSITIONAL"] == "${{ steps.update.outputs.positional }}"  # DEC-161
    assert '--check "positional order=$POSITIONAL"' in last["run"]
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


def release_steps(job: str) -> list[dict[str, Any]]:
    return workflow("release.yml")["jobs"][job]["steps"]


def test_release_job_order() -> None:
    jobs = workflow("release.yml")["jobs"]
    assert list(jobs) == ["build", "publish", "github-release"]
    assert "needs" not in jobs["build"]
    assert jobs["publish"]["needs"] == "build"
    assert jobs["github-release"]["needs"] == "publish"
    assert jobs["publish"]["environment"] == "pypi"
    assert jobs["github-release"]["env"] == {"GH_TOKEN": "${{ github.token }}", "GH_REPO": "${{ github.repository }}"}


def test_no_expression_inside_a_run_script_of_release() -> None:
    for job in workflow("release.yml")["jobs"]:
        for step in release_steps(job):
            assert "${{" not in step.get("run", ""), step.get("name")


def _run_line(job: str, start: str) -> str:
    [line] = [
        line.strip()
        for step in release_steps(job)
        for line in step.get("run", "").splitlines()
        if line.strip().startswith(start)
    ]
    return line


def test_release_notes_command_matches_the_cli(tmp_path: Path, capsysbinary: pytest.CaptureFixture[bytes]) -> None:
    line = _run_line("build", "uv run --locked --group dev python -m codegen.changelog")
    command, redirect = line.split(" > ")
    assert redirect == "notes/notes.md"
    words = shlex.split(command)
    assert words[:7] == ["uv", "run", "--locked", "--group", "dev", "python", "-m"]
    assert words[7:] == ["codegen.changelog", "notes", "${GITHUB_REF_NAME#v}"]
    # The tag v0.0.1 with its `v` stripped, as the shell does, against a fixture changelog.
    fixture = tmp_path / "CHANGELOG.md"
    fixture.write_text("# Changelog\n\n## Unreleased\n\n## 0.0.1 — 2026-12-07\n\nThe placeholder.\n", encoding="utf-8")
    argv = [word.replace("${GITHUB_REF_NAME#v}", "v0.0.1".removeprefix("v")) for word in words[8:]]
    assert changelog.main([*argv, "--changelog", str(fixture)]) == 0
    assert capsysbinary.readouterr().out == b"The placeholder.\n"
    assert changelog.main(["notes", "0.0.2", "--changelog", str(fixture)]) == 1


@pytest.mark.parametrize("name", NAMES)
def test_every_project_uv_run_resolves_from_the_lock(name: str) -> None:
    """DEC-158: ``uv run`` of the project carries ``--locked``; ``--no-project`` and ``uvx`` calls do not."""
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    assert "UV_LOCKED" not in text, "one form everywhere: the flag"
    found = 0
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            continue
        for command in re.findall(r"uv run [^|)`]*", line.replace("$(", "")):
            found += 1
            words = command.split()
            assert "--no-project" in words or "--locked" in words, line
    assert found


def test_release_build_checks_and_artifacts() -> None:
    assert _run_line("build", "uvx ") == "uvx twine==7.0.0 check --strict dist/*"
    build = release_steps("build")
    runs = [step.get("run", "") for step in build]
    order = [
        next(index for index, run in enumerate(runs) if text in run)
        for text in ("GITHUB_REF_NAME}", "codegen.changelog notes", "pytest -q", "uv build", "twine")
    ]
    assert order == sorted(order), "the tag and the notes are checked before the tests and the build"
    uploads = [step["with"] for step in build if step.get("uses", "").startswith("actions/upload-artifact@")]
    assert uploads == [{"name": "dist", "path": "dist/"}, {"name": "notes", "path": "notes/"}]
    [publish_download] = [step for step in release_steps("publish") if "with" in step]
    assert publish_download["with"] == {"name": "dist", "path": "dist/"}, "notes.md never reaches PyPI"
    downloads = [step["with"] for step in release_steps("github-release") if "with" in step]
    assert downloads == [{"name": "dist", "path": "dist/"}, {"name": "notes", "path": "notes/"}]


def test_github_release_command() -> None:
    line = _run_line("github-release", "gh ")
    assert shlex.split(line) == [
        "gh",
        "release",
        "create",
        "$GITHUB_REF_NAME",
        "--verify-tag",
        "--notes-file",
        "notes/notes.md",
        "dist/*",
    ]
