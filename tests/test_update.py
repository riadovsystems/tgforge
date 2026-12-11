"""``codegen.update``: the local part of the daily update job (DEC-143, DEC-146), on a temporary copy of the files it
touches, with the recorded docs page and an injected codegen run; never the network."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import pytest
from codegen.parser import render_spec
from codegen.spec import decode
from codegen.update import BODY_CHECKS, CHANGES_HEADING, POSITIONAL_HEADING, body_text, change_count, main

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "tests" / "fixtures" / "bot_api.html"
FILES = (
    "spec/bot_api.json",
    "spec/overrides.yaml",
    "tests/fixtures/bot_api.html",
    "CHANGELOG.md",
    "tests/fixtures/telegram-bot-api-spec/api.json",  # the DEC-012 reference: never touched
)
VERSION = decode((ROOT / "spec" / "bot_api.json").read_bytes()).version
ANCHOR = '<h4><a class="anchor" name="sendmessage"'
NEW_METHOD = (
    '<h4><a class="anchor" name="pingbot" href="#pingbot"><i class="anchor-icon"></i></a>pingBot</h4>\n'
    "<p>Use this method to ping the bot. Returns <em>True</em> on success. Requires no parameters.</p>\n"
)


def _no_fetch() -> bytes:
    raise AssertionError("fetched although --html was given")


@pytest.fixture
def root(tmp_path: Path) -> Path:
    repository = tmp_path / "repo"
    for name in FILES:
        (repository / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, repository / name)
    return repository


def _snapshot(root: Path) -> dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


class Codegen:
    def __init__(self, code: int = 0) -> None:
        self.calls = 0
        self.code = code

    def __call__(self) -> int:
        self.calls += 1
        return self.code


def _run(root: Path, tmp_path: Path, html: bytes, codegen: Codegen) -> tuple[int, Path]:
    page = tmp_path / "page.html"
    page.write_bytes(html)
    body = tmp_path / "body.md"
    code = main(["--html", str(page), "--body", str(body)], root=root, fetch=_no_fetch, regenerate=codegen)
    return code, body


@pytest.fixture(autouse=True)
def _no_github_output(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)


def test_the_recorded_page_is_unchanged(root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = _snapshot(root)
    codegen = Codegen()
    code, body = _run(root, tmp_path, PAGE.read_bytes(), codegen)
    assert code == 0
    assert _snapshot(root) == before
    assert codegen.calls == 0
    assert not body.exists()
    assert capsys.readouterr().out == f"outcome=unchanged\nversion={VERSION}\ncodegen=skipped\npositional=skipped\n"


def test_an_added_method_is_changed(root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = _snapshot(root)
    page = PAGE.read_bytes().decode()
    assert page.count(ANCHOR) == 1
    html = page.replace(ANCHOR, NEW_METHOD + ANCHOR).encode()
    codegen = Codegen()
    code, body = _run(root, tmp_path, html, codegen)
    assert code == 0
    assert codegen.calls == 1
    after = _snapshot(root)
    assert after["tests/fixtures/bot_api.html"] == html
    assert after["spec/bot_api.json"] == render_spec(html)
    reference = "tests/fixtures/telegram-bot-api-spec/api.json"
    assert after[reference] == before[reference]
    assert set(after) == set(before)
    block = f"{CHANGES_HEADING}\n\nDocs revised, Bot API {VERSION}\n\nAdded methods:\n- `pingBot` → `bot.ping_bot`\n"
    changelog = after["CHANGELOG.md"].decode()
    head = re.split(r"^## \d", before["CHANGELOG.md"].decode(), maxsplit=1, flags=re.M)[0]  # up to the newest release
    assert changelog.startswith(head.rstrip("\n") + "\n\n" + block + "\n## ")
    assert body.read_bytes().decode() == f"Bot API {VERSION}: 1 change\n\n{block}\n### Checks\n\n{BODY_CHECKS}\n"
    assert block in changelog
    assert capsys.readouterr().out == f"outcome=changed\nversion={VERSION}\ncodegen=success\npositional=success\n"


DICE = '<h4><a class="anchor" name="senddice"'
DICE_CHAT = "<tr>\n<td>chat_id</td>\n"
DICE_USER = (
    "<tr>\n<td>user_id</td>\n<td>Integer</td>\n<td>Optional</td>\n<td>Unique identifier of the target user</td>\n"
    "</tr>\n"
)


def test_a_moved_positional_parameter_fails_the_check(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A new user_id in sendDice: by the rule (DEC-161) it joins the address part, so send_dice(chat_id) would become
    # send_dice(chat_id, user_id); the check names the method so the maintainer pins the old list.
    page = PAGE.read_bytes().decode()
    start = page.index(DICE)
    at = page.index(DICE_CHAT, start)
    html = (page[:at] + DICE_USER + page[at:]).encode()
    code, body = _run(root, tmp_path, html, Codegen())
    assert code == 0
    text = body.read_bytes().decode()
    assert f"{POSITIONAL_HEADING}\n" in text
    assert "- `sendDice`: `send_dice(chat_id)` → `send_dice(user_id, chat_id)`" in text
    assert text.count("\n- `") == 2  # the changelog line and the one method; no other method moved
    assert capsys.readouterr().out == f"outcome=changed\nversion={VERSION}\ncodegen=success\npositional=failure\n"


def test_a_failing_codegen_is_reported_not_fatal(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    html = PAGE.read_bytes().decode().replace(ANCHOR, NEW_METHOD + ANCHOR).encode()
    code, _ = _run(root, tmp_path, html, Codegen(code=1))
    assert code == 0
    assert capsys.readouterr().out.endswith(
        "outcome=changed\nversion=" + VERSION + "\ncodegen=failure\npositional=success\n"
    )


def test_a_page_without_content_is_parser_failed(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = _snapshot(root)
    codegen = Codegen()
    code, body = _run(root, tmp_path, b"<html><body><p>moved</p></body></html>", codegen)
    assert code == 0
    assert _snapshot(root) == before
    assert codegen.calls == 0
    assert "no <div id='dev_page_content'> on the page" in body.read_text(encoding="utf-8")
    assert capsys.readouterr().out == f"outcome=parser-failed\nversion={VERSION}\ncodegen=skipped\npositional=skipped\n"


def test_a_page_without_tables_is_parser_failed(root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = _snapshot(root)
    html = re.sub(r"<table\b.*?</table>", "", PAGE.read_bytes().decode(), flags=re.DOTALL).encode()
    assert b"<table" not in html
    codegen = Codegen()
    code, body = _run(root, tmp_path, html, codegen)
    assert code == 0
    assert _snapshot(root) == before
    assert codegen.calls == 0
    assert "has no field table, no list of subtypes" in body.read_text(encoding="utf-8")
    assert capsys.readouterr().out == f"outcome=parser-failed\nversion={VERSION}\ncodegen=skipped\npositional=skipped\n"


def test_outputs_go_to_github_output(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "github_output"
    output.write_bytes(b"earlier=1\n")
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    code, _ = _run(root, tmp_path, PAGE.read_bytes(), Codegen())
    assert code == 0
    assert (
        output.read_bytes()
        == f"earlier=1\noutcome=unchanged\nversion={VERSION}\ncodegen=skipped\npositional=skipped\n".encode()
    )
    assert capsys.readouterr().out == ""


def test_a_network_failure_fails_the_run(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = _snapshot(root)

    def offline() -> bytes:
        raise OSError("connection refused")

    assert main([], root=root, fetch=offline, regenerate=Codegen()) == 1
    assert _snapshot(root) == before
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error: fetching the docs page failed: connection refused" in captured.err


def test_the_fetched_page_is_parsed(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([], root=root, fetch=PAGE.read_bytes, regenerate=Codegen()) == 0
    assert capsys.readouterr().out.startswith("outcome=unchanged\n")


def test_the_default_fetch_is_the_network_one(root: Path, no_network: list[str]) -> None:
    with pytest.raises(RuntimeError, match="urlopen core.telegram.org"):
        main([], root=root, regenerate=Codegen())
    no_network.clear()  # the refused attempt was the point of this test


@pytest.mark.parametrize(
    ("diff", "count"),
    [
        ("Docs revised, Bot API 10.5\n\nDescriptions changed: `a`, `B`.\n", 2),
        ("Bot API 10.5 → 10.6 (2027-01-15)\n\nAdded types:\n- `A`\n- `B`\n\nDescriptions changed: `c`.\n", 3),
        ("", 0),
    ],
)
def test_change_count(diff: str, count: int) -> None:
    assert change_count(diff) == count


def test_body_title_plural() -> None:
    body = body_text("10.6", "### Bot API changes\n\nAdded types:\n- `A`\n- `B`\n")
    assert body.startswith("Bot API 10.6: 2 changes\n")
