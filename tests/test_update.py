"""``codegen.update``: the local part of the daily update job (DEC-143, DEC-146, DEC-186), on a temporary copy of the
files it touches, with the recorded docs page, the recorded error sources served by a fake GitHub and an injected
codegen run (or the generator itself); never the network."""

from __future__ import annotations

import dataclasses
import re
import shutil
from collections.abc import Callable
from pathlib import Path

import pytest
from codegen.errors_catalogue import read_catalogue
from codegen.fetch_errors import load_pin, newest
from codegen.generator import main as generate
from codegen.parser import render_spec
from codegen.spec import decode
from codegen.update import (
    BODY_CHECKS,
    CHANGES_HEADING,
    POSITIONAL_HEADING,
    body_text,
    change_count,
    errors_diff,
    main,
)
from fake_github import (
    CLIENT,
    LATEST,
    NEW,
    OLD,
    FakeGitHub,
    add_hints,
    catalogue_text,
    errors_repository,
    hint_yaml,
    make_pin,
    recorded_sources,
    with_text,
    without_message_identifiers,
)

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "tests" / "fixtures" / "bot_api.html"
FILES = (
    "spec/bot_api.json",
    "spec/overrides.yaml",
    "spec/error_sources.json",
    "spec/bot_api_errors.json",
    "tests/fixtures/bot_api.html",
    "CHANGELOG.md",
    "tests/fixtures/telegram-bot-api-spec/api.json",  # the DEC-012 reference: never touched
)
VERSION = decode((ROOT / "spec" / "bot_api.json").read_bytes()).version
PINNED = load_pin(ROOT / "spec" / "error_sources.json").commit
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


def _run(
    root: Path,
    tmp_path: Path,
    html: bytes,
    codegen: Callable[[], int],
    github: Callable[[str], bytes] | None = None,
) -> tuple[int, Path]:
    """``codegen.update --html``; the pin is the newest commit unless ``github`` says otherwise."""
    page = tmp_path / "page.html"
    page.write_bytes(html)
    body = tmp_path / "body.md"
    opener = FakeGitHub(PINNED) if github is None else github
    code = main(
        ["--html", str(page), "--body", str(body)], root=root, fetch=_no_fetch, opener=opener, regenerate=codegen
    )
    return code, body


@pytest.fixture(autouse=True)
def _no_github_output(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)


def test_the_recorded_page_is_unchanged(root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    before = _snapshot(root)
    codegen = Codegen()
    github = FakeGitHub(PINNED)
    code, body = _run(root, tmp_path, PAGE.read_bytes(), codegen, github)
    assert code == 0
    assert _snapshot(root) == before
    assert codegen.calls == 0
    assert not body.exists()
    assert github.urls == [LATEST]  # the pin is the newest commit: nothing fetched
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
    assert main([], root=root, fetch=PAGE.read_bytes, opener=FakeGitHub(PINNED), regenerate=Codegen()) == 0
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


# --- the error catalogue's sources (DEC-186) -----------------------------------------------------------------------


def _generator(root: Path, tmp_path: Path) -> Callable[[], int]:
    """The generator step of ``python -m codegen`` on the copy (its errors.py checks), into a scratch package."""
    return lambda: generate(["--spec", str(root / "spec" / "bot_api.json"), "--out", str(tmp_path / "package")])


GIFT = hint_yaml("gift not found", "GiftNotFound")
IDENTIFIERS = hint_yaml("message identifiers are not specified", "MessageIdentifiersAreNotSpecified")
SOURCES_LINE = f"Error sources: telegram-bot-api `{OLD[:7]}` → `{NEW[:7]}`, td `f10611e`\n"


def test_a_new_error_text_moves_the_pin_and_fails_codegen(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    errors_repository(root, GIFT)
    before = _snapshot(root)
    files = with_text("Bad Request: invoice payload is too long")
    code, body = _run(root, tmp_path, PAGE.read_bytes(), _generator(root, tmp_path), FakeGitHub(NEW, files))
    assert code == 0
    after = _snapshot(root)
    assert load_pin(root / "spec" / "error_sources.json") == make_pin(NEW, files)
    assert after["spec/bot_api_errors.json"].decode() == catalogue_text(make_pin(NEW, files), files)
    assert after["spec/bot_api.json"] == before["spec/bot_api.json"]  # the docs did not change
    assert after["tests/fixtures/bot_api.html"] == before["tests/fixtures/bot_api.html"]
    block = f"{CHANGES_HEADING}\n\n{SOURCES_LINE}\nAdded errors:\n- 400 `Bad Request: invoice payload is too long`\n"
    assert body.read_bytes().decode() == f"Bot API {VERSION}: 1 change\n\n{block}\n### Checks\n\n{BODY_CHECKS}\n"
    assert block in after["CHANGELOG.md"].decode()
    captured = capsys.readouterr()
    assert captured.out == f"outcome=changed\nversion={VERSION}\ncodegen=failure\npositional=success\n"
    # the generator names the new entry and the class name its hint is to give
    assert "1 catalogue entry without a hint: every new error text needs a hand-written hint" in captured.err
    assert "{entry: 'invoice payload is too long', error_code: 400, name: InvoicePayloadIsTooLong" in captured.err


def test_an_added_method_without_an_example_fails_codegen(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A new method needs a hand-written example: the generator names it with a draft to start from (DEC-198)."""
    html = PAGE.read_bytes().decode().replace(ANCHOR, NEW_METHOD + ANCHOR).encode()
    code, _ = _run(root, tmp_path, html, _generator(root, tmp_path))
    assert code == 0
    captured = capsys.readouterr()
    assert captured.out == f"outcome=changed\nversion={VERSION}\ncodegen=failure\npositional=success\n"
    assert "examples: 1 method or shortcut without a hand-written example" in captured.err
    assert captured.err.endswith(":\n  ping_bot: |\n    bot.ping_bot()\n")


def test_a_new_entry_colliding_with_a_hinted_class_leaves_its_name(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    errors_repository(root, GIFT)
    files = with_text("Bad Request: the gift not found")  # named GiftNotFound on its own, as the hinted entry
    code, _ = _run(root, tmp_path, PAGE.read_bytes(), _generator(root, tmp_path), FakeGitHub(NEW, files))
    assert code == 0
    captured = capsys.readouterr()
    assert captured.out.endswith("codegen=failure\npositional=success\n")
    assert "{entry: 'the gift not found', error_code: 400, name: TheGiftNotFound" in captured.err
    # with the newcomer's hint as the generator said, both classes exist, the kept one under its name
    add_hints(root, hint_yaml("the gift not found", "TheGiftNotFound"))
    assert _generator(root, tmp_path)() == 0
    errors = (tmp_path / "package" / "errors.py").read_text(encoding="utf-8")
    assert "class GiftNotFound(BadRequest):" in errors
    assert "class TheGiftNotFound(BadRequest):" in errors


def test_a_removed_hinted_entry_fails_codegen(root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    errors_repository(root, IDENTIFIERS)
    files = without_message_identifiers()
    code, body = _run(root, tmp_path, PAGE.read_bytes(), _generator(root, tmp_path), FakeGitHub(NEW, files))
    assert code == 0
    assert "Removed errors:\n- 400 `Bad Request: message identifiers are not specified`\n" in body.read_text("utf-8")
    captured = capsys.readouterr()
    assert captured.out.endswith("codegen=failure\npositional=success\n")
    assert "(class MessageIdentifiersAreNotSpecified): no such entry in bot_api_errors.json" in captured.err


def test_a_new_commit_without_new_texts_moves_the_pin(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    errors_repository(root, GIFT)
    files = recorded_sources()
    code, body = _run(root, tmp_path, PAGE.read_bytes(), _generator(root, tmp_path), FakeGitHub(NEW, files))
    assert code == 0
    assert load_pin(root / "spec" / "error_sources.json").commit == NEW
    block = f"{CHANGES_HEADING}\n\n{SOURCES_LINE}"
    assert body.read_bytes().decode() == f"Bot API {VERSION}: 0 changes\n\n{block}\n### Checks\n\n{BODY_CHECKS}\n"
    assert capsys.readouterr().out == f"outcome=changed\nversion={VERSION}\ncodegen=success\npositional=success\n"


def test_a_docs_change_and_new_error_texts_make_one_block(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    errors_repository(root)
    html = PAGE.read_bytes().decode().replace(ANCHOR, NEW_METHOD + ANCHOR).encode()
    files = with_text("Bad Request: invoice payload is too long")
    code, body = _run(root, tmp_path, html, Codegen(), FakeGitHub(NEW, files))
    assert code == 0
    block = (
        f"{CHANGES_HEADING}\n\nDocs revised, Bot API {VERSION}\n\nAdded methods:\n- `pingBot` → `bot.ping_bot`\n\n"
        f"{SOURCES_LINE}\nAdded errors:\n- 400 `Bad Request: invoice payload is too long`\n"
    )
    assert body.read_bytes().decode() == f"Bot API {VERSION}: 2 changes\n\n{block}\n### Checks\n\n{BODY_CHECKS}\n"
    assert _snapshot(root)["spec/bot_api.json"] == render_spec(html)
    assert capsys.readouterr().out.startswith("outcome=changed\n")


def test_a_failed_fetch_of_the_error_sources_fails_the_run(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = _snapshot(root)
    html = PAGE.read_bytes().decode().replace(ANCHOR, NEW_METHOD + ANCHOR).encode()

    def offline(url: str) -> bytes:
        raise OSError(f"no route to {url.split('/')[2]}")

    codegen = Codegen()
    code, body = _run(root, tmp_path, html, codegen, offline)
    assert code == 1
    assert _snapshot(root) == before  # nothing written, the docs change neither
    assert codegen.calls == 0
    assert not body.exists()
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "error: fetching the error sources failed: no route to api.github.com" in captured.err


def test_the_default_opener_is_the_network_one(root: Path, tmp_path: Path, no_network: list[str]) -> None:
    page = tmp_path / "page.html"
    page.write_bytes(PAGE.read_bytes())
    with pytest.raises(RuntimeError, match="urlopen api.github.com"):
        main(["--html", str(page)], root=root, fetch=_no_fetch, regenerate=Codegen())
    no_network.clear()  # the refused attempt was the point of this test


def test_errors_diff_names_a_moved_td_commit() -> None:
    files = recorded_sources()
    old, new = make_pin(OLD, files), make_pin(NEW, files)
    entries = read_catalogue(catalogue_text(old, files))
    moved = dataclasses.replace(new, td_commit="9" * 40)
    assert errors_diff(old, moved, entries, entries) == (
        f"Error sources: telegram-bot-api `{OLD[:7]}` → `{NEW[:7]}`, td `f10611e` → `9999999`\n"
    )
    removed = errors_diff(old, new, entries, entries[1:])
    assert removed == f"{SOURCES_LINE}\nRemoved errors:\n- 400 `{entries[0].texts[0]}`\n"


def _refuse(url: str) -> bytes:
    raise AssertionError(f"codegen.update --error-sources asked {url}")


def _run_fetched(root: Path, tmp_path: Path, sources: Path, codegen: Callable[[], int]) -> tuple[int, Path]:
    """``codegen.update --error-sources``, as the daily job runs it (DEC-199): no network for the error sources."""
    page = tmp_path / "page.html"
    page.write_bytes(PAGE.read_bytes())
    body = tmp_path / "body.md"
    argv = ["--html", str(page), "--error-sources", str(sources), "--body", str(body)]
    return main(argv, root=root, fetch=_no_fetch, opener=_refuse, regenerate=codegen), body


def test_error_sources_fetched_by_the_earlier_step_move_the_pin(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    errors_repository(root, GIFT)
    files = recorded_sources()
    sources = tmp_path / "error_sources"
    assert newest(sources, root / "spec" / "error_sources.json", FakeGitHub(NEW, files)) == make_pin(NEW, files)
    code, body = _run_fetched(root, tmp_path, sources, _generator(root, tmp_path))
    assert code == 0
    assert load_pin(root / "spec" / "error_sources.json") == make_pin(NEW, files)
    assert f"{CHANGES_HEADING}\n\n{SOURCES_LINE}" in body.read_text("utf-8")
    assert capsys.readouterr().out == f"outcome=changed\nversion={VERSION}\ncodegen=success\npositional=success\n"


def test_error_sources_found_newest_by_the_earlier_step(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = _snapshot(root)
    sources = tmp_path / "error_sources"
    opener = FakeGitHub(PINNED)
    assert newest(sources, root / "spec" / "error_sources.json", opener) is None
    assert opener.urls == [LATEST]
    codegen = Codegen()
    code, _ = _run_fetched(root, tmp_path, sources, codegen)
    assert code == 0
    assert _snapshot(root) == before
    assert codegen.calls == 0
    assert capsys.readouterr().out.startswith("outcome=unchanged\n")


def test_error_sources_not_fetched_or_changed_fail_the_run(
    root: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    errors_repository(root, GIFT)
    before = _snapshot(root)
    code, _ = _run_fetched(root, tmp_path, tmp_path / "missing", Codegen())
    assert code == 1
    assert "error: fetching the error sources failed: " in capsys.readouterr().err
    files = recorded_sources()
    sources = tmp_path / "error_sources"
    newest(sources, root / "spec" / "error_sources.json", FakeGitHub(NEW, files))
    (sources / CLIENT).write_bytes(b"changed after the fetch")
    code, _ = _run_fetched(root, tmp_path, sources, Codegen())
    assert code == 1
    assert "not among the fetched error sources" in capsys.readouterr().err  # changed after the fetch: refused
    assert _snapshot(root) == before
