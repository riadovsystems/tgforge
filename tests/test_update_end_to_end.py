"""The daily update end to end on a copy of the repository (DEC-143, stage 10 closure, DEC-186), offline.

The recorded docs page with one added method and one added ``Message`` field goes through ``codegen.update --html …``
(the pin of the error sources the newest commit) with the real ``python -m codegen`` run in the copy: the spec,
``_generated/``, the docs blocks, ``llms*.txt`` and ``docs/site/`` follow, ``CHANGELOG.md`` gets the body's block byte
for byte, and a second ``python -m codegen`` changes nothing. A newer commit of the recorded error sources without a
hinted entry fails that ``python -m codegen``. Then ``scripts/update_pr.py`` runs on those outputs with a recording
runner (no ``git`` or ``gh`` is started): a PR, a draft when codegen failed.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from types import ModuleType

import pytest
from codegen.docs import DOCUMENTS
from codegen.fetch_errors import load_pin
from codegen.llms import OUTPUTS
from codegen.parser import render_spec
from codegen.site import SITE_DIR
from codegen.spec import decode
from codegen.update import BODY_CHECKS, CHANGES_HEADING
from codegen.update import main as update
from fake_github import NEW, FakeGitHub, errors_repository, hint_yaml, without_message_identifiers

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "tests" / "fixtures" / "bot_api.html"
VERSION = decode((ROOT / "spec" / "bot_api.json").read_bytes()).version
METHOD_ANCHOR = '<h4><a class="anchor" name="sendmessage"'
NEW_METHOD = (
    '<h4><a class="anchor" name="pingbot" href="#pingbot"><i class="anchor-icon"></i></a>pingBot</h4>\n'
    "<p>Use this method to ping the bot. Returns <em>True</em> on success. Requires no parameters.</p>\n"
)
FIELD_ANCHOR = "<tr>\n<td>direct_messages_topic</td>"
NEW_FIELD = "<tr>\n<td>test_note</td>\n<td>String</td>\n<td><em>Optional</em>. A note added for the test</td>\n</tr>\n"
BLOCK = (
    f"{CHANGES_HEADING}\n\nDocs revised, Bot API {VERSION}\n\n"
    "Added methods:\n- `pingBot` → `bot.ping_bot`\n\n"
    "Changed types:\n- `Message`: field `test_note` added (`String`, optional)\n"
)


def _load_update_pr() -> ModuleType:
    spec = importlib.util.spec_from_file_location("update_pr_end_to_end", ROOT / "scripts" / "update_pr.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


update_pr = _load_update_pr()


def _copy_repository(destination: Path) -> Path:
    """What ``codegen.update`` and ``python -m codegen`` read and write, with the committed derived files."""
    ignore = shutil.ignore_patterns("__pycache__", "*.egg-info")
    for directory in ("codegen", "spec", "src", "examples", "docs/i18n", "docs/pages", SITE_DIR):
        shutil.copytree(ROOT / directory, destination / directory, ignore=ignore)
    for name in (*DOCUMENTS, *OUTPUTS, "CHANGELOG.md", "pyproject.toml", "tests/fixtures/bot_api.html"):
        (destination / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, destination / name)
    return destination


def _snapshot(root: Path) -> dict[str, bytes]:
    skip = {"__pycache__"}
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and not skip.intersection(path.parts)
    }


def _python(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {key: value for key, value in os.environ.items() if key != "GITHUB_OUTPUT"}
    return subprocess.run(  # noqa: S603 - fixed arguments, the copied repository's modules
        [sys.executable, "-m", *args], cwd=root, env=env, capture_output=True, text=True, encoding="utf-8", check=False
    )


def _changed_page() -> bytes:
    page = PAGE.read_bytes().decode()
    assert page.count(METHOD_ANCHOR) == 1
    assert page.count(FIELD_ANCHOR) == 1
    page = page.replace(METHOD_ANCHOR, NEW_METHOD + METHOD_ANCHOR)
    return page.replace(FIELD_ANCHOR, NEW_FIELD + FIELD_ANCHOR).encode()


class RecordingRunner:
    """Stands for ``git`` / ``gh``: records the calls, answers as for a first run (no PR, issue or remote branch)."""

    def __init__(self) -> None:
        self.calls: list[tuple[tuple[str, ...], str | None]] = []

    def __call__(self, args: Sequence[str], stdin: str | None) -> object:
        self.calls.append((tuple(args), stdin))
        if tuple(args[:3]) in {("gh", "pr", "list"), ("gh", "issue", "list")}:
            return update_pr.Completed(0, "[]")
        if tuple(args) == ("git", "rev-parse", "HEAD"):
            return update_pr.Completed(0, "base\n")
        return update_pr.Completed(0)


def _update(root: Path, page: Path, body: Path, github: FakeGitHub) -> int:
    """``codegen.update`` on the copy, its ``python -m codegen`` the copy's own, run as the job runs it."""

    def regenerate() -> int:
        result = _python(root, "codegen")
        sys.stderr.write(result.stderr)
        return result.returncode

    return update(["--html", str(page), "--body", str(body)], root=root, opener=github, regenerate=regenerate)


@pytest.fixture(autouse=True)
def _no_github_output(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)


def test_a_docs_change_goes_through_the_update_to_the_pr(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = _copy_repository(tmp_path / "repo")
    overrides = root / "spec" / "overrides.yaml"  # the new method's hand-written example (DEC-198)
    text = overrides.read_text(encoding="utf-8").replace(
        "\nexamples:\n", "\nexamples:\n  ping_bot: |\n    bot.ping_bot()\n", 1
    )
    overrides.write_text(text, encoding="utf-8", newline="\n")
    before = _snapshot(root)
    html = _changed_page()
    page, body = tmp_path / "page.html", tmp_path / "body.md"
    page.write_bytes(html)

    pinned = load_pin(root / "spec" / "error_sources.json").commit
    assert _update(root, page, body, FakeGitHub(pinned)) == 0
    captured = capsys.readouterr()
    assert captured.out == f"outcome=changed\nversion={VERSION}\ncodegen=success\npositional=success\n", captured.err

    after = _snapshot(root)
    assert after["tests/fixtures/bot_api.html"] == html
    assert after["spec/bot_api.json"] == render_spec(html) != before["spec/bot_api.json"]
    changed = {name for name in after if after[name] != before.get(name)}
    assert "src/tgforge/_generated/methods.py" in changed
    assert "def ping_bot(" in after["src/tgforge/_generated/methods.py"].decode()
    assert "test_note" in after["src/tgforge/_generated/types.py"].decode()
    assert {"llms-full.txt", "CHANGELOG.md"} <= changed
    site = {name for name in changed if name.startswith(f"{SITE_DIR}/")}
    assert any("ping_bot" in after[name].decode() for name in site)
    assert any("test_note" in after[name].decode() for name in site)

    text = body.read_bytes().decode()
    assert text == f"Bot API {VERSION}: 2 changes\n\n{BLOCK}\n### Checks\n\n{BODY_CHECKS}\n"
    changelog = after["CHANGELOG.md"].decode()
    assert changelog.count(BLOCK) == 1
    assert changelog.index("## Unreleased") < changelog.index(BLOCK) < changelog.index(f"## {VERSION}.0")

    again = _python(root, "codegen")
    assert again.returncode == 0, again.stderr
    assert _snapshot(root) == after

    runner = RecordingRunner()
    update_pr.run("changed", text, [("codegen", "success"), ("pytest", "success")], runner, None)
    [(create, stdin)] = [(args, stdin) for args, stdin in runner.calls if args[:3] == ("gh", "pr", "create")]
    assert create[create.index("--title") + 1] == f"Bot API {VERSION}: 2 changes"
    assert "--draft" not in create
    assert stdin == f"{BLOCK}\n### Checks\n\n- `codegen`: success\n- `pytest`: success\n"
    assert ("git", "add", "--all") in [args for args, _ in runner.calls]


def test_a_removed_hinted_error_opens_a_draft_pr(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = _copy_repository(tmp_path / "repo")
    errors_repository(root, hint_yaml("message identifiers are not specified", "MessageIdentifiersAreNotSpecified"))
    page, body = tmp_path / "page.html", tmp_path / "body.md"
    page.write_bytes(PAGE.read_bytes())

    assert _update(root, page, body, FakeGitHub(NEW, without_message_identifiers())) == 0
    captured = capsys.readouterr()
    assert captured.out == f"outcome=changed\nversion={VERSION}\ncodegen=failure\npositional=success\n"
    assert "(class MessageIdentifiersAreNotSpecified): no such entry in bot_api_errors.json" in captured.err
    assert load_pin(root / "spec" / "error_sources.json").commit == NEW
    text = body.read_bytes().decode()
    assert "Removed errors:\n- 400 `Bad Request: message identifiers are not specified`\n" in text

    runner = RecordingRunner()
    update_pr.run("changed", text, [("codegen", "failure"), ("pytest", "success")], runner, None)
    [(create, stdin)] = [(args, stdin) for args, stdin in runner.calls if args[:3] == ("gh", "pr", "create")]
    assert create[create.index("--title") + 1] == f"Bot API {VERSION}: 1 change"
    assert "--draft" in create
    assert stdin is not None and stdin.endswith("### Checks\n\n- `codegen`: failure\n- `pytest`: success\n")
