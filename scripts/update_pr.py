#!/usr/bin/env python3
"""The GitHub side of the daily update job (DEC-143, DEC-147), after ``python -m codegen.update`` (DEC-146).

Run in the repository checkout (the current directory), on ``main``, with the working tree as ``codegen.update``
left it::

    python scripts/update_pr.py --outcome OUTCOME [--body FILE] [--check NAME=RESULT ...]

``update.yml`` runs a copy made before any generated code ran (``$RUNNER_TEMP/update_pr.py``), and every real ``git``
call carries :data:`GIT_OPTIONS`: no hook or credential helper of the checkout runs, only ``gh``'s (DEC-147).

- ``changed``: the working tree is committed as ``github-actions[bot]`` on :data:`BRANCH`, rebuilt from ``main``, and
  force-pushed when the remote branch is absent, holds only the bot's commits since ``main``, or has no open PR; when
  someone else has committed on the branch of the open PR, the PR only gets a comment that a newer docs change exists
  and nothing is pushed. Then the PR is opened (label :data:`PR_LABEL`, a draft when a check did not succeed) or its
  title, body and draft state are updated. The title is the body file's first line, the body the rest, with the
  ``<!-- checks -->`` line replaced by one line per ``--check``. After a push, :data:`CI_WORKFLOW` is dispatched on
  the branch (``gh workflow run``), since a PR opened with the default token starts no ``pull_request`` run.
- ``parser-failed``: one open issue with label :data:`ISSUE_LABEL` is created, or commented with the new error.
- ``unchanged`` (and ``changed``, a good run too): an open parser issue gets a comment and is closed.

Every ``git`` and ``gh`` call goes through one injected :data:`Runner`, so the tests record them or run ``git`` in a
temporary repository. Labels are created idempotently (``gh label create --force``). Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

BRANCH = "auto/bot-api-update"
BASE = "main"
PR_LABEL = "bot-api-update"
ISSUE_LABEL = "bot-api-parser"
LABELS: dict[str, tuple[str, str]] = {  # name -> (colour, description)
    PR_LABEL: ("0e8a16", "The daily Bot API docs update (DEC-143)"),
    ISSUE_LABEL: ("d93f0b", "codegen.parser failed on the Bot API docs page (DEC-143)"),
}
ISSUE_TITLE = "The Bot API docs parser failed"
CI_WORKFLOW = "ci.yml"  # dispatched on BRANCH after a push: a PR opened with the default token starts no CI
BOT_NAME = "github-actions[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
CHECKS_PLACEHOLDER = "<!-- checks -->"  # codegen.update.BODY_CHECKS (DEC-146)
OUTCOMES = ("changed", "unchanged", "parser-failed")
GIT_OPTIONS = (  # before every real git subcommand: the checkout's config and hooks may be the generated code's
    "-c",
    "core.hooksPath=/dev/null",  # no hook of the checkout (pre-commit, pre-push, ...) runs
    "-c",
    "core.fsmonitor=false",  # no fsmonitor command on git add / status
    "-c",
    "credential.helper=",  # an empty value drops every helper configured so far, the checkout's included
    "-c",
    "credential.helper=!gh auth git-credential",  # the push authenticates with the step's GH_TOKEN, nothing else
)


@dataclass(frozen=True)
class Completed:
    """The result of one command: exit code and captured output."""

    returncode: int
    stdout: str = ""
    stderr: str = ""


Runner = Callable[[Sequence[str], "str | None"], Completed]
"""Runs a command (``("git", ...)`` or ``("gh", ...)``) with optional standard input text."""


class UpdateError(Exception):
    """A failed command or a bad input: the message is printed and the script exits 1."""


def subprocess_runner(cwd: Path) -> Runner:
    """The real runner: the command in ``cwd``, text in and out, never raising on a non-zero exit.

    A ``git`` command gets :data:`GIT_OPTIONS` right after ``git``.
    """

    def run(args: Sequence[str], stdin: str | None) -> Completed:
        command = ["git", *GIT_OPTIONS, *args[1:]] if args[0] == "git" else list(args)
        result = subprocess.run(  # noqa: S603 - fixed git / gh subcommands
            command, cwd=cwd, input=stdin, capture_output=True, text=True, encoding="utf-8", check=False
        )
        return Completed(result.returncode, result.stdout, result.stderr)

    return run


class Job:
    """One run: the runner, the run link for comments, and helpers that fail on a non-zero exit."""

    def __init__(self, runner: Runner, run_url: str | None) -> None:
        self.runner = runner
        self.run_url = run_url

    def call(self, *args: str, stdin: str | None = None) -> str:
        result = self.runner(args, stdin)
        if result.returncode != 0:
            command = " ".join(args[:3])
            raise UpdateError(f"{command} ... failed (exit code {result.returncode}):\n{result.stderr.strip()}")
        return result.stdout

    def link(self) -> str:
        return f"\n\nRun: {self.run_url}" if self.run_url else ""

    def ensure_label(self, name: str) -> None:
        colour, description = LABELS[name]
        self.call("gh", "label", "create", name, "--force", "--color", colour, "--description", description)

    def first_number(self, kind: str, *args: str) -> int | None:
        """The number of the first open PR or issue matching ``args``, or ``None``."""
        listed = self.call("gh", kind, "list", *args, "--state", "open", "--json", "number", "--limit", "1")
        found: list[dict[str, object]] = json.loads(listed)
        number = found[0].get("number") if found else None
        if number is not None and not isinstance(number, int):
            raise UpdateError(f"unexpected gh {kind} list output: {listed.strip()}")
        return number

    def open_pr(self) -> int | None:
        return self.first_number("pr", "--head", BRANCH, "--base", BASE)

    def open_issue(self) -> int | None:
        return self.first_number("issue", "--label", ISSUE_LABEL)


def checks_text(checks: Sequence[tuple[str, str]]) -> str:
    """One ``- `name`: result`` line per check, in the given order."""
    return "\n".join(f"- `{name}`: {result}" for name, result in checks) or "- none ran"


def split_body(body: str, checks: Sequence[tuple[str, str]]) -> tuple[str, str]:
    """The PR title (the body file's first line) and body (the rest, the checks placeholder filled)."""
    title, _, rest = body.partition("\n")
    if not title.strip() or CHECKS_PLACEHOLDER not in rest:
        raise UpdateError(f"the body file is not the one of codegen.update (a title line and {CHECKS_PLACEHOLDER})")
    return title.strip(), rest.lstrip("\n").replace(CHECKS_PLACEHOLDER, checks_text(checks))


def _foreign_commits(job: Job, base: str) -> tuple[str | None, bool]:
    """The remote branch's commit (``None`` when absent) and whether a commit since ``base`` is not the bot's."""
    listed = job.call("git", "ls-remote", "--heads", "origin", f"refs/heads/{BRANCH}").split()
    if not listed:
        return None, False
    # In a shallow clone ``base`` has no parents, so ``base..head`` would list old commits of main as the branch's.
    if job.call("git", "rev-parse", "--is-shallow-repository").strip() == "true":
        job.call("git", "fetch", "--unshallow", "--no-tags", "--quiet", "origin")
    job.call("git", "fetch", "--no-tags", "--quiet", "origin", f"refs/heads/{BRANCH}")
    head = job.call("git", "rev-parse", "FETCH_HEAD").strip()
    authors = job.call("git", "log", "--format=%ae", f"{base}..{head}").split()
    return head, any(author != BOT_EMAIL for author in authors)


def close_parser_issue(job: Job) -> None:
    """A good run: the open parser issue, if any, gets a comment and is closed."""
    issue = job.open_issue()
    if issue is None:
        return
    job.call("gh", "issue", "comment", str(issue), "--body-file", "-", stdin=f"The parser works again.{job.link()}\n")
    job.call("gh", "issue", "close", str(issue))


def parser_failed(job: Job, body: str) -> None:
    """One open parser issue: created with the error, or commented with the new one."""
    text = f"{body.rstrip()}{job.link()}\n"
    issue = job.open_issue()
    if issue is not None:
        job.call("gh", "issue", "comment", str(issue), "--body-file", "-", stdin=text)
        return
    job.ensure_label(ISSUE_LABEL)
    job.call("gh", "issue", "create", "--title", ISSUE_TITLE, "--label", ISSUE_LABEL, "--body-file", "-", stdin=text)


def changed(job: Job, body: str, checks: Sequence[tuple[str, str]]) -> bool:
    """Commit, push and open or update the PR; ``False`` when someone else's commits kept the branch as it is."""
    title, text = split_body(body, checks)
    draft = any(result != "success" for _, result in checks)
    base = job.call("git", "rev-parse", "HEAD").strip()
    job.call("git", "checkout", "--quiet", "-B", BRANCH)
    job.call("git", "add", "--all")
    identity = ("-c", f"user.name={BOT_NAME}", "-c", f"user.email={BOT_EMAIL}")
    job.call("git", *identity, "commit", "--quiet", "-m", title)
    pr = job.open_pr()
    remote, foreign = _foreign_commits(job, base)
    if foreign and pr is not None:
        job.call(
            "gh",
            "pr",
            "comment",
            str(pr),
            "--body-file",
            "-",
            stdin=f"A newer Bot API docs change exists ({title}). This branch has commits by someone else, so the "
            f"job pushed nothing: merge or close this PR and the next run opens a new one.{job.link()}\n",
        )
        return False
    lease = f"refs/heads/{BRANCH}:{remote or ''}"
    job.call("git", "push", "--quiet", f"--force-with-lease={lease}", "origin", f"HEAD:refs/heads/{BRANCH}")
    if pr is None:
        job.ensure_label(PR_LABEL)
        create = ["gh", "pr", "create", "--base", BASE, "--head", BRANCH, "--title", title, "--label", PR_LABEL]
        job.call(*create, *(["--draft"] if draft else []), "--body-file", "-", stdin=text)
    else:
        job.call("gh", "pr", "edit", str(pr), "--title", title, "--body-file", "-", stdin=text)
        job.call("gh", "pr", "ready", str(pr), *(["--undo"] if draft else []))
    job.call("gh", "workflow", "run", CI_WORKFLOW, "--ref", BRANCH)
    return True


def run(
    outcome: str, body: str | None, checks: Sequence[tuple[str, str]], runner: Runner, run_url: str | None = None
) -> None:
    """The whole GitHub side for one ``codegen.update`` outcome."""
    job = Job(runner, run_url)
    if outcome == "parser-failed":
        if body is None:
            raise UpdateError("parser-failed needs --body (the parser error from codegen.update)")
        parser_failed(job, body)
    elif outcome == "changed":
        if body is None:
            raise UpdateError("changed needs --body (the PR body from codegen.update)")
        changed(job, body, checks)
        close_parser_issue(job)
    elif outcome == "unchanged":
        close_parser_issue(job)
    else:
        raise UpdateError(f"unknown outcome {outcome!r}; expected one of {', '.join(OUTCOMES)}")


def _check(value: str) -> tuple[str, str]:
    name, sep, result = value.partition("=")
    if not sep or not name:
        raise argparse.ArgumentTypeError(f"expected NAME=RESULT, got {value!r}")
    return name, result or "skipped"


def _run_url() -> str | None:
    keys = ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID")
    server, repository, run_id = (os.environ.get(key) for key in keys)
    return f"{server}/{repository}/actions/runs/{run_id}" if server and repository and run_id else None


def main(argv: list[str] | None = None, *, runner: Runner | None = None) -> int:
    cli = argparse.ArgumentParser(prog="update_pr.py", description="The GitHub side of the daily update (DEC-143).")
    cli.add_argument("--outcome", required=True, choices=OUTCOMES, help="the outcome of python -m codegen.update")
    cli.add_argument("--body", type=Path, metavar="FILE", help="the body file of codegen.update (outside the checkout)")
    cli.add_argument("--check", type=_check, action="append", default=[], metavar="NAME=RESULT", help="a check result")
    args = cli.parse_args(argv)
    body = args.body.read_bytes().decode() if args.body is not None else None
    try:
        run(args.outcome, body, args.check, runner or subprocess_runner(Path.cwd()), _run_url())
    except UpdateError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
