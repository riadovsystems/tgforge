"""The GitHub side of the update job, ``scripts/update_pr.py`` (DEC-143, DEC-147), offline.

A fake runner records every ``git`` / ``gh`` call and answers the ones the script reads (``gh pr list``, ``gh issue
list``, ``git ls-remote``, ``git log``). The branch rules run real ``git`` against a temporary bare repository as
``origin``, with ``gh`` still faked. Nothing touches GitHub.
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from types import ModuleType

import pytest
from codegen.update import BODY_CHECKS, body_text

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "update_pr.py"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("update_pr", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["update_pr"] = module
    spec.loader.exec_module(module)
    return module


update_pr = _load()
Completed = update_pr.Completed

BLOCK = "### Bot API changes\n\nBot API 10.5 → 10.6 (2027-01-15)\n\nAdded methods:\n- `sendX` → `bot.send_x`\n"
BODY = body_text("10.6", BLOCK)
TITLE = "Bot API 10.6: 1 change"
RUN_URL = "https://github.com/owner/repo/actions/runs/1"
PASSED = [("codegen", "success"), ("ruff format", "success"), ("pytest", "success")]
FAILED = [("codegen", "success"), ("ruff format", "success"), ("pytest", "failure")]


class FakeRunner:
    """Records calls; ``gh`` list commands answer from ``pr`` / ``issue``, ``git`` from the remote branch state."""

    def __init__(
        self, pr: int | None = None, issue: int | None = None, remote: str | None = None, authors: Sequence[str] = ()
    ) -> None:
        self.pr = pr
        self.issue = issue
        self.remote = remote
        self.authors = list(authors)
        self.calls: list[tuple[tuple[str, ...], str | None]] = []

    def __call__(self, args: Sequence[str], stdin: str | None) -> Completed:
        args = tuple(args)
        self.calls.append((args, stdin))
        if args[:3] == ("gh", "pr", "list"):
            return Completed(0, json.dumps([{"number": self.pr}] if self.pr else []))
        if args[:3] == ("gh", "issue", "list"):
            return Completed(0, json.dumps([{"number": self.issue}] if self.issue else []))
        if args[:2] == ("git", "ls-remote"):
            return Completed(0, f"{self.remote}\trefs/heads/{update_pr.BRANCH}\n" if self.remote else "")
        if args == ("git", "rev-parse", "HEAD"):
            return Completed(0, "base\n")
        if args == ("git", "rev-parse", "FETCH_HEAD"):
            return Completed(0, f"{self.remote}\n")
        if args[:2] == ("git", "log"):
            return Completed(0, "".join(f"{author}\n" for author in self.authors))
        return Completed(0)

    def commands(self, prefix: tuple[str, ...] = ()) -> list[tuple[str, ...]]:
        return [args for args, _ in self.calls if args[: len(prefix)] == prefix]

    def stdin_of(self, *prefix: str) -> str | None:
        [stdin] = [stdin for args, stdin in self.calls if args[: len(prefix)] == prefix]
        return stdin

    def gh(self) -> list[tuple[str, ...]]:
        return [args for args in self.commands(("gh",)) if args[2] != "list"]


def run(outcome: str, runner: FakeRunner, body: str | None = BODY, checks: Sequence[tuple[str, str]] = PASSED) -> None:
    update_pr.run(outcome, body, checks, runner, RUN_URL)


EXPECTED_BODY = f"{BLOCK}\n### Checks\n\n- `codegen`: success\n- `ruff format`: success\n- `pytest`: success\n"
DISPATCH = ("gh", "workflow", "run", "ci.yml", "--ref", "auto/bot-api-update")
PR_LABEL_CREATE = (
    "gh",
    "label",
    "create",
    "bot-api-update",
    "--force",
    "--color",
    "0e8a16",
    "--description",
    "The daily Bot API docs update (DEC-143)",
)


def test_constants_match_the_update_step() -> None:
    assert update_pr.CHECKS_PLACEHOLDER == BODY_CHECKS
    assert update_pr.BRANCH == "auto/bot-api-update"
    assert set(update_pr.LABELS) == {update_pr.PR_LABEL, update_pr.ISSUE_LABEL} == {"bot-api-update", "bot-api-parser"}


def test_split_body_takes_the_title_line_and_fills_the_checks() -> None:
    assert update_pr.split_body(BODY, PASSED) == (TITLE, EXPECTED_BODY)
    assert update_pr.split_body(BODY, [])[1].endswith("### Checks\n\n- none ran\n")
    with pytest.raises(update_pr.UpdateError, match="not the one of codegen.update"):
        update_pr.split_body("Title\n\nno placeholder\n", PASSED)


def test_changed_opens_a_new_pr() -> None:
    runner = FakeRunner()
    run("changed", runner)
    identity = ("-c", f"user.name={update_pr.BOT_NAME}", "-c", f"user.email={update_pr.BOT_EMAIL}")
    assert runner.commands(("git",)) == [
        ("git", "rev-parse", "HEAD"),
        ("git", "checkout", "--quiet", "-B", "auto/bot-api-update"),
        ("git", "add", "--all"),
        ("git", *identity, "commit", "--quiet", "-m", TITLE),
        ("git", "ls-remote", "--heads", "origin", "refs/heads/auto/bot-api-update"),
        (
            "git",
            "push",
            "--quiet",
            "--force-with-lease=refs/heads/auto/bot-api-update:",
            "origin",
            "HEAD:refs/heads/auto/bot-api-update",
        ),
    ]
    create = ("gh", "pr", "create", "--base", "main", "--head", "auto/bot-api-update", "--title", TITLE)
    assert runner.gh() == [PR_LABEL_CREATE, (*create, "--label", "bot-api-update", "--body-file", "-"), DISPATCH]
    assert runner.stdin_of("gh", "pr", "create") == EXPECTED_BODY


def test_changed_with_a_failed_check_opens_a_draft() -> None:
    runner = FakeRunner()
    run("changed", runner, checks=FAILED)
    [create] = runner.commands(("gh", "pr", "create"))
    assert create[-3:] == ("--draft", "--body-file", "-")
    assert "- `pytest`: failure\n" in str(runner.stdin_of("gh", "pr", "create"))


def test_changed_edits_the_open_pr_of_a_bot_only_branch() -> None:
    runner = FakeRunner(pr=7, remote="abc", authors=[update_pr.BOT_EMAIL, update_pr.BOT_EMAIL])
    run("changed", runner)
    assert ("git", "log", "--format=%ae", "base..abc") in runner.commands()
    [push] = runner.commands(("git", "push"))
    assert "--force-with-lease=refs/heads/auto/bot-api-update:abc" in push
    assert runner.gh() == [
        ("gh", "pr", "edit", "7", "--title", TITLE, "--body-file", "-"),
        ("gh", "pr", "ready", "7"),
        DISPATCH,
    ]
    assert runner.stdin_of("gh", "pr", "edit") == EXPECTED_BODY


def test_changed_edit_turns_the_open_pr_into_a_draft_on_a_failed_check() -> None:
    runner = FakeRunner(pr=7, remote="abc", authors=[update_pr.BOT_EMAIL])
    run("changed", runner, checks=FAILED)
    assert runner.gh()[-2:] == [("gh", "pr", "ready", "7", "--undo"), DISPATCH]


def test_changed_only_comments_when_someone_else_committed_on_the_pr_branch() -> None:
    runner = FakeRunner(pr=7, remote="abc", authors=[update_pr.BOT_EMAIL, "someone@example.com"])
    run("changed", runner)
    assert runner.commands(("git", "push")) == []
    assert runner.gh() == [("gh", "pr", "comment", "7", "--body-file", "-")]  # no CI dispatch: nothing was pushed
    comment = str(runner.stdin_of("gh", "pr", "comment"))
    assert TITLE in comment and RUN_URL in comment


def test_changed_overwrites_a_branch_without_an_open_pr() -> None:
    runner = FakeRunner(remote="abc", authors=["someone@example.com"])
    run("changed", runner)
    [push] = runner.commands(("git", "push"))
    assert "--force-with-lease=refs/heads/auto/bot-api-update:abc" in push
    assert runner.commands(("gh", "pr", "create"))
    assert runner.commands(("gh", "workflow")) == [DISPATCH]


def test_changed_closes_an_open_parser_issue() -> None:
    runner = FakeRunner(issue=3)
    run("changed", runner)
    assert runner.gh()[-3:] == [
        DISPATCH,
        ("gh", "issue", "comment", "3", "--body-file", "-"),
        ("gh", "issue", "close", "3"),
    ]


def test_parser_failed_creates_the_issue() -> None:
    runner = FakeRunner()
    run("parser-failed", runner, body="`codegen.parser` failed:\n\n```text\nboom\n```\n")
    assert runner.commands(("git",)) == []
    label = ("gh", "label", "create", "bot-api-parser", "--force", "--color", "d93f0b", "--description")
    create = ("gh", "issue", "create", "--title", update_pr.ISSUE_TITLE, "--label", "bot-api-parser")
    create = (*create, "--body-file", "-")
    assert runner.gh() == [(*label, update_pr.LABELS["bot-api-parser"][1]), create]
    expected = f"`codegen.parser` failed:\n\n```text\nboom\n```\n\nRun: {RUN_URL}\n"
    assert runner.stdin_of("gh", "issue", "create") == expected


def test_parser_failed_comments_on_the_open_issue() -> None:
    runner = FakeRunner(issue=3)
    run("parser-failed", runner, body="new error\n")
    assert runner.gh() == [("gh", "issue", "comment", "3", "--body-file", "-")]
    assert runner.stdin_of("gh", "issue", "comment") == f"new error\n\nRun: {RUN_URL}\n"


def test_unchanged_closes_the_open_issue() -> None:
    runner = FakeRunner(issue=3)
    run("unchanged", runner, body=None)
    assert runner.gh() == [("gh", "issue", "comment", "3", "--body-file", "-"), ("gh", "issue", "close", "3")]
    assert runner.stdin_of("gh", "issue", "comment") == f"The parser works again.\n\nRun: {RUN_URL}\n"


def test_unchanged_without_an_issue_does_nothing() -> None:
    runner = FakeRunner()
    run("unchanged", runner, body=None)
    listing = ("gh", "issue", "list", "--label", "bot-api-parser", "--state", "open", "--json", "number")
    assert runner.commands() == [(*listing, "--limit", "1")]


def test_a_failing_command_stops_the_run() -> None:
    def failing(args: Sequence[str], stdin: str | None) -> Completed:
        return Completed(1, "", "gh: not authenticated")

    with pytest.raises(update_pr.UpdateError, match="not authenticated"):
        update_pr.run("unchanged", None, [], failing)


def test_main_reads_the_body_and_checks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setenv("GITHUB_RUN_ID", "9")
    body = tmp_path / "body.md"
    body.write_bytes(BODY.encode())
    runner = FakeRunner()
    argv = ["--outcome", "changed", "--body", str(body), "--check", "codegen=success", "--check", "pytest=failure"]
    assert update_pr.main(argv, runner=runner) == 0
    assert "--draft" in runner.commands(("gh", "pr", "create"))[0]
    assert update_pr.main(["--outcome", "changed"], runner=FakeRunner()) == 1
    failing = FakeRunner(issue=3)
    assert update_pr.main(["--outcome", "unchanged"], runner=failing) == 0
    assert "https://github.com/o/r/actions/runs/9" in str(failing.stdin_of("gh", "issue", "comment"))


# The branch rules against real git: a temporary bare repository as origin, a clone as the job's checkout.

GIT_ENV = {
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}
BOT_ENV = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}  # the job's commit identity comes from -c


def git(repo: Path, *args: str, env: dict[str, str] = GIT_ENV) -> str:
    result = subprocess.run(  # noqa: S603 - fixed git subcommands in a temporary repository
        ["git", *args],  # noqa: S607
        cwd=repo,
        env={**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, **env},
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


class GitRunner(FakeRunner):
    """Real ``git`` in ``checkout``; ``gh`` faked as in :class:`FakeRunner`."""

    def __init__(self, checkout: Path, pr: int | None = None) -> None:
        super().__init__(pr=pr)
        self.checkout = checkout

    def __call__(self, args: Sequence[str], stdin: str | None) -> Completed:
        if args[0] != "git":
            return super().__call__(args, stdin)
        self.calls.append((tuple(args), stdin))
        env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, **BOT_ENV}
        result = subprocess.run(list(args), cwd=self.checkout, env=env, capture_output=True, text=True, check=False)  # noqa: S603
        return Completed(result.returncode, result.stdout, result.stderr)


@pytest.fixture
def repos(tmp_path: Path) -> tuple[Path, Path]:
    """``origin`` (bare, ``main`` with one commit) and the job's checkout of ``main`` with a changed spec."""
    work = tmp_path / "work"
    work.mkdir()
    git(work, "init", "--quiet", "-b", "main")
    (work / "spec.json").write_text("old\n")
    git(work, "add", "-A")
    git(work, "commit", "--quiet", "-m", "initial")
    origin = tmp_path / "origin.git"
    git(tmp_path, "clone", "--quiet", "--bare", str(work), str(origin))
    checkout = tmp_path / "checkout"
    git(tmp_path, "clone", "--quiet", str(origin), str(checkout))
    (checkout / "spec.json").write_text("new\n")
    return origin, checkout


def push_branch(tmp_path: Path, origin: Path, author_email: str) -> str:
    """A previous run's branch on ``origin``: one commit on ``main`` by ``author_email``."""
    other = tmp_path / "other"
    git(tmp_path, "clone", "--quiet", str(origin), str(other))
    git(other, "checkout", "--quiet", "-b", update_pr.BRANCH)
    (other / "spec.json").write_text("previous\n")
    git(other, "add", "-A")
    env = {**GIT_ENV, "GIT_AUTHOR_EMAIL": author_email, "GIT_COMMITTER_EMAIL": author_email}
    git(other, "commit", "--quiet", "-m", "previous", env=env)
    git(other, "push", "--quiet", "origin", update_pr.BRANCH)
    return git(other, "rev-parse", "HEAD")


def test_git_a_new_branch_is_pushed_as_the_bot(repos: tuple[Path, Path]) -> None:
    origin, checkout = repos
    runner = GitRunner(checkout)
    run("changed", runner)
    branch = f"refs/heads/{update_pr.BRANCH}"
    assert git(origin, "log", "--format=%an <%ae>|%cn|%s", branch).splitlines() == [
        f"{update_pr.BOT_NAME} <{update_pr.BOT_EMAIL}>|{update_pr.BOT_NAME}|{TITLE}",
        "test <test@example.com>|test|initial",
    ]
    assert git(origin, "show", f"{branch}:spec.json") == "new"
    assert runner.commands(("gh", "pr", "create"))
    assert runner.commands(("gh", "workflow")) == [DISPATCH]


def test_git_a_bot_only_branch_is_force_pushed(tmp_path: Path, repos: tuple[Path, Path]) -> None:
    origin, checkout = repos
    previous = push_branch(tmp_path, origin, update_pr.BOT_EMAIL)
    runner = GitRunner(checkout, pr=7)
    run("changed", runner)
    branch = f"refs/heads/{update_pr.BRANCH}"
    assert git(origin, "rev-parse", branch) != previous
    assert git(origin, "log", "--format=%s", branch).splitlines() == [TITLE, "initial"]
    assert runner.commands(("gh", "pr", "edit"))


def test_git_a_branch_with_another_authors_commit_is_left_alone(tmp_path: Path, repos: tuple[Path, Path]) -> None:
    origin, checkout = repos
    previous = push_branch(tmp_path, origin, "someone@example.com")
    runner = GitRunner(checkout, pr=7)
    run("changed", runner)
    assert git(origin, "rev-parse", f"refs/heads/{update_pr.BRANCH}") == previous
    assert runner.commands(("git", "push")) == []
    assert runner.gh() == [("gh", "pr", "comment", "7", "--body-file", "-")]
    assert runner.commands(("gh", "workflow")) == []


def test_git_a_shallow_checkout_after_main_advanced_still_sees_a_bot_only_branch(
    tmp_path: Path, repos: tuple[Path, Path]
) -> None:
    origin, _ = repos
    push_branch(tmp_path, origin, update_pr.BOT_EMAIL)  # the bot's branch on the old main
    work = tmp_path / "advance"
    git(tmp_path, "clone", "--quiet", str(origin), str(work))
    (work / "README.md").write_text("a human commit on main\n")
    git(work, "add", "-A")
    git(work, "commit", "--quiet", "-m", "human")
    git(work, "push", "--quiet", "origin", "main")
    checkout = tmp_path / "shallow"  # actions/checkout's default fetch-depth 1
    git(tmp_path, "clone", "--quiet", "--depth", "1", origin.as_uri(), str(checkout))
    assert git(checkout, "rev-parse", "--is-shallow-repository") == "true"
    (checkout / "spec.json").write_text("new\n")
    runner = GitRunner(checkout, pr=7)
    run("changed", runner)
    branch = f"refs/heads/{update_pr.BRANCH}"
    assert git(origin, "log", "--format=%s", branch).splitlines() == [TITLE, "human", "initial"]
    assert runner.commands(("gh", "pr", "edit"))
    assert not runner.commands(("gh", "pr", "comment"))


# The real runner (DEC-147): the checkout's hooks, fsmonitor and credential helpers never run in the token's step.


def test_the_real_runner_puts_the_options_before_every_git_command(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[list[str]] = []

    def fake_run(command: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        seen.append(command)
        return subprocess.CompletedProcess(command, 0, "out", "")

    monkeypatch.setattr(update_pr.subprocess, "run", fake_run)
    runner = update_pr.subprocess_runner(Path.cwd())
    assert runner(("git", "push", "origin"), None) == Completed(0, "out", "")
    runner(("gh", "pr", "list"), None)
    assert seen == [["git", *update_pr.GIT_OPTIONS, "push", "origin"], ["gh", "pr", "list"]]
    options = update_pr.GIT_OPTIONS
    assert [options[i] for i in range(0, len(options), 2)] == ["-c"] * (len(options) // 2)
    assert "core.hooksPath=/dev/null" in options
    assert options[-4:] == ("-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential")


class RealGitRunner(FakeRunner):
    """``git`` through the script's own :func:`subprocess_runner` in ``checkout``; ``gh`` faked."""

    def __init__(self, checkout: Path) -> None:
        super().__init__()
        self.real = update_pr.subprocess_runner(checkout)

    def __call__(self, args: Sequence[str], stdin: str | None) -> Completed:
        if args[0] != "git":
            return super().__call__(args, stdin)
        self.calls.append((tuple(args), stdin))
        return self.real(args, stdin)


def test_git_hooks_of_the_checkout_never_run(repos: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch) -> None:
    origin, checkout = repos
    for key in [key for key in os.environ if key.startswith("GIT_")]:
        monkeypatch.delenv(key)
    for key, value in BOT_ENV.items():
        monkeypatch.setenv(key, value)
    hooks = checkout / ".git" / "hooks"
    marker = checkout.parent / "hook-ran"
    for hook in ("pre-commit", "commit-msg", "post-commit", "pre-push", "reference-transaction"):
        (hooks / hook).write_bytes(f"#!/bin/sh\necho {hook} >> '{marker.as_posix()}'\nexit 1\n".encode())
        (hooks / hook).chmod(0o755)
    with pytest.raises(subprocess.CalledProcessError):  # the hooks are live: a plain push fails
        git(checkout, "push", "--quiet", "origin", "HEAD:refs/heads/probe")
    marker.unlink()
    runner = RealGitRunner(checkout)
    run("changed", runner)
    assert not marker.exists()
    branch = f"refs/heads/{update_pr.BRANCH}"
    assert git(origin, "log", "--format=%s", branch).splitlines() == [TITLE, "initial"]
    assert runner.commands(("gh", "workflow")) == [DISPATCH]


def test_git_credentials_come_only_from_gh(
    tmp_path: Path, repos: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    _, checkout = repos
    for key in [key for key in os.environ if key.startswith("GIT_")]:
        monkeypatch.delenv(key)
    for key, value in {**BOT_ENV, "GIT_TERMINAL_PROMPT": "0"}.items():
        monkeypatch.setenv(key, value)
    bin_dir = tmp_path / "bin"  # a fake gh first on PATH: git runs the helper through its own sh, on Windows too
    bin_dir.mkdir()
    (bin_dir / "gh").write_bytes(b"#!/bin/sh\nprintf 'username=x\\npassword=from-gh\\n'\n")
    (bin_dir / "gh").chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    marker = tmp_path / "helper-ran"
    git(checkout, "config", "credential.helper", f"!echo helper >> '{marker.as_posix()}'; false")
    query = "protocol=https\nhost=github.com\n\n"
    plain = subprocess.run(  # noqa: S603 - the checkout's own helper is live without the options
        ["git", "credential", "fill"],  # noqa: S607
        cwd=checkout,
        input=query,
        capture_output=True,
        text=True,
        check=False,
    )
    assert plain.returncode != 0 and marker.exists()
    marker.unlink()
    result = update_pr.subprocess_runner(checkout)(("git", "credential", "fill"), query)
    assert result.returncode == 0, result.stderr
    assert "username=x\n" in result.stdout and "password=from-gh\n" in result.stdout
    assert not marker.exists()
