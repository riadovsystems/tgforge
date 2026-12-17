"""``codegen.fetch_errors`` (DEC-156, DEC-199): the pin file, downloads checked against it, moving the pin, the daily
job's ``--newest``, the token sent to the REST API only. A fake opener serves the trimmed sources of
``tests/fixtures/error_sources/`` and the GitHub API answers; nothing touches the network."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path

import pytest
from codegen import fetch_errors
from codegen.fetch_errors import Pin, PinError, download, latest_commit, load_pin, make_pin, raw_url

FIXTURES = Path(__file__).parent / "fixtures" / "error_sources"
SOURCES = sorted(p.relative_to(FIXTURES).as_posix() for p in [*FIXTURES.rglob("*.cpp"), *FIXTURES.rglob("*.h")])
COMMIT = "5df614c91dab8662cfbb24a501ec89949fdcfebb"
TD_COMMIT = "f10611ee1f03f91ddae8185483a1ccfd3d664668"
RAW = "https://raw.githubusercontent.com"
API = "https://api.github.com/repos"


def digest(path: str) -> str:
    return hashlib.sha256((FIXTURES / path).read_bytes()).hexdigest()


def fixture_pin(**changes: str) -> Pin:
    files = {path: digest(path) for path in SOURCES} | changes
    return Pin("tdlib/telegram-bot-api", COMMIT, "tdlib/td", TD_COMMIT, files)


def raw_files() -> dict[str, bytes]:
    """The fixture sources by their raw.githubusercontent.com URL at the pinned commits."""
    pin = fixture_pin()
    return {raw_url(pin, path): (FIXTURES / path).read_bytes() for path in SOURCES}


class FakeOpener:
    def __init__(self, answers: dict[str, bytes]) -> None:
        self.answers = answers
        self.urls: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.urls.append(url)
        return self.answers[url]


def test_the_sources_cover_both_repositories() -> None:
    assert "telegram-bot-api/Client.cpp" in SOURCES
    assert any(path.startswith("td/td/telegram/") for path in SOURCES)


def test_raw_urls_by_commit() -> None:
    pin = fixture_pin()
    client = f"{RAW}/tdlib/telegram-bot-api/{COMMIT}/telegram-bot-api/Client.cpp"
    assert raw_url(pin, "telegram-bot-api/Client.cpp") == client
    dialogs = f"{RAW}/tdlib/td/{TD_COMMIT}/td/telegram/DialogManager.cpp"
    assert raw_url(pin, "td/td/telegram/DialogManager.cpp") == dialogs


def test_download_checks_every_file(tmp_path: Path) -> None:
    opener = FakeOpener(raw_files())
    paths = download(fixture_pin(), tmp_path, opener)
    assert [p.relative_to(tmp_path).as_posix() for p in paths] == SOURCES
    for path in SOURCES:
        assert (tmp_path / path).read_bytes() == (FIXTURES / path).read_bytes()
    assert len(opener.urls) == len(SOURCES)
    # a second run finds every file in place with the pinned digest: no download
    again = FakeOpener({})
    download(fixture_pin(), tmp_path, again)
    assert again.urls == []


def test_a_mismatch_fails_and_writes_nothing(tmp_path: Path) -> None:
    wrong = "0" * 64
    with pytest.raises(PinError, match=r"td/td/telegram/DialogManager\.cpp: SHA-256 .* does not match the pinned 0+"):
        download(fixture_pin(**{"td/td/telegram/DialogManager.cpp": wrong}), tmp_path, FakeOpener(raw_files()))
    assert not (tmp_path / "td" / "td" / "telegram" / "DialogManager.cpp").exists()


def test_a_changed_local_file_is_downloaded_again(tmp_path: Path) -> None:
    download(fixture_pin(), tmp_path, FakeOpener(raw_files()))
    (tmp_path / "telegram-bot-api" / "Client.cpp").write_text("edited", encoding="utf-8")
    opener = FakeOpener(raw_files())
    download(fixture_pin(), tmp_path, opener)
    assert opener.urls == [f"{RAW}/tdlib/telegram-bot-api/{COMMIT}/telegram-bot-api/Client.cpp"]


def api_answers() -> dict[str, bytes]:
    """The GitHub API answers for moving the pin: the submodule entry and the td tree, one level at a time."""
    top = [p.rsplit("/", 1)[1] for p in SOURCES if p.startswith("td/td/telegram/") and p.count("/") == 3]
    files = [p.rsplit("/", 1)[1] for p in SOURCES if p.startswith("td/td/telegram/files/")]
    assert top and files
    telegram = [{"path": name, "type": "blob", "sha": "1" * 40} for name in [*top, "MessagesManager.h"]]
    telegram += [{"path": "files", "type": "tree", "sha": "c" * 40}, {"path": "net", "type": "tree", "sha": "d" * 40}]
    answers = {
        f"{API}/tdlib/telegram-bot-api/contents/td?ref={COMMIT}": {"type": "submodule", "sha": TD_COMMIT},
        f"{API}/tdlib/td/git/trees/{TD_COMMIT}": {"tree": [{"path": "td", "type": "tree", "sha": "a" * 40}]},
        f"{API}/tdlib/td/git/trees/{'a' * 40}": {"tree": [{"path": "telegram", "type": "tree", "sha": "b" * 40}]},
        f"{API}/tdlib/td/git/trees/{'b' * 40}": {"tree": telegram, "truncated": False},
        f"{API}/tdlib/td/git/trees/{'c' * 40}": {"tree": [{"path": n, "type": "blob", "sha": "1" * 40} for n in files]},
    }
    return {url: json.dumps(answer).encode() for url, answer in answers.items()}


def test_a_truncated_listing_fails(tmp_path: Path) -> None:
    answers = api_answers()
    answers[f"{API}/tdlib/td/git/trees/{'b' * 40}"] = json.dumps({"tree": [], "truncated": True}).encode()
    with pytest.raises(PinError, match="td/telegram could not be listed in full"):
        make_pin(COMMIT, tmp_path, FakeOpener(answers))


def test_a_missing_submodule_fails(tmp_path: Path) -> None:
    answers = api_answers()
    answers[f"{API}/tdlib/telegram-bot-api/contents/td?ref={COMMIT}"] = json.dumps({"type": "dir"}).encode()
    with pytest.raises(PinError, match="'td' is not a submodule"):
        make_pin(COMMIT, tmp_path, FakeOpener(answers))


def test_make_pin_resolves_the_submodule_and_hashes_the_files(tmp_path: Path) -> None:
    pin = make_pin(COMMIT, tmp_path, FakeOpener(api_answers() | raw_files()))
    assert pin == fixture_pin()
    # Client.cpp and Client.h; *.cpp of td/telegram and files/ only: no td header, nothing under net/
    assert sorted(pin.files) == SOURCES
    for path in SOURCES:
        assert (tmp_path / path).read_bytes() == (FIXTURES / path).read_bytes()


LATEST = f"{API}/tdlib/telegram-bot-api/commits?per_page=1"


def test_latest_commit_is_the_newest_of_the_default_branch() -> None:
    opener = FakeOpener({LATEST: json.dumps([{"sha": COMMIT, "commit": {"message": "Update version."}}]).encode()})
    assert latest_commit(opener) == COMMIT
    assert opener.urls == [LATEST]


@pytest.mark.parametrize("answer", [[], {"sha": COMMIT}, [{"sha": "master"}], [{}], ["x"]])
def test_latest_commit_refuses_a_malformed_answer(answer: object) -> None:
    with pytest.raises(PinError, match="telegram-bot-api: the newest commit"):
        latest_commit(FakeOpener({LATEST: json.dumps(answer).encode()}))


def test_make_pin_takes_a_full_commit_only(tmp_path: Path) -> None:
    with pytest.raises(PinError, match="full 40-character commit hash"):
        make_pin("master", tmp_path, FakeOpener({}))


def test_the_pin_file_round_trips(tmp_path: Path) -> None:
    path = tmp_path / "error_sources.json"
    fetch_errors.write_pin(fixture_pin(), path)
    assert load_pin(path) == fixture_pin()
    assert path.read_text(encoding="utf-8") == fixture_pin().to_json()


def test_the_committed_pin() -> None:
    pin = load_pin()
    assert pin.repository == "tdlib/telegram-bot-api"
    assert pin.td_repository == "tdlib/td"
    assert "telegram-bot-api/Client.cpp" in pin.files
    assert "telegram-bot-api/Client.h" in pin.files  # its defaults name fields (DEC-157)
    td = [path for path in pin.files if path.startswith("td/")]
    assert td and all(path.endswith(".cpp") for path in td)
    assert {path.rsplit("/", 1)[0] for path in td} == {"td/td/telegram", "td/td/telegram/files"}
    assert fetch_errors.PIN_PATH.read_text(encoding="utf-8") == pin.to_json()  # sorted, stable


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"commit": "abc"}, "full 40-character commit hash"),
        ({"files": {}}, "non-empty object"),
        ({"files": {"../x.cpp": "0" * 64}}, "not a plain relative path"),
        ({"files": {"x.cpp": "XYZ"}}, "SHA-256 hex digest"),
        ({"submodules": {}}, "exactly 'td'"),
        ({"extra": 1}, "expected the keys"),
    ],
)
def test_a_malformed_pin_is_refused(tmp_path: Path, change: dict[str, object], message: str) -> None:
    data = json.loads(fixture_pin().to_json()) | change
    path = tmp_path / "error_sources.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(PinError, match=message):
        load_pin(path)


def test_cli_download_and_mismatch(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    pin_file = tmp_path / "pin.json"
    fetch_errors.write_pin(fixture_pin(), pin_file)
    args = ["--pin-file", str(pin_file), "--output", str(tmp_path / "out")]
    assert fetch_errors.main(args, FakeOpener(raw_files())) == 0
    assert f"{len(SOURCES)} files of tdlib/telegram-bot-api@{COMMIT}" in capsys.readouterr().out
    fetch_errors.write_pin(fixture_pin(**{"telegram-bot-api/Client.cpp": "f" * 64}), pin_file)
    assert fetch_errors.main(args, FakeOpener(raw_files())) == 1
    assert "error: telegram-bot-api/Client.cpp: SHA-256" in capsys.readouterr().err


def test_cli_moves_the_pin(tmp_path: Path) -> None:
    pin_file = tmp_path / "pin.json"
    args = ["--pin", COMMIT, "--pin-file", str(pin_file), "--output", str(tmp_path / "out")]
    assert fetch_errors.main(args, FakeOpener(api_answers() | raw_files())) == 0
    assert load_pin(pin_file) == fixture_pin()


@pytest.mark.parametrize("url", ["http://raw.githubusercontent.com/x", "https://example.com/x", "file:///etc/passwd"])
def test_fetch_url_takes_github_https_only(url: str) -> None:
    with pytest.raises(ValueError, match="only https URLs"):
        fetch_errors.fetch_url(url)


class _Answer:
    def __enter__(self) -> _Answer:
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    def read(self) -> bytes:
        return b"[]"


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[urllib.request.Request]:
    """The requests ``fetch_url`` hands to ``urlopen`` (stood in for, no network), with no token in the environment."""
    requests: list[urllib.request.Request] = []

    def urlopen(request: urllib.request.Request, timeout: float) -> _Answer:
        requests.append(request)
        return _Answer()

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    for name in fetch_errors.TOKEN_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    return requests


def _authorization(request: urllib.request.Request) -> str | None:
    # Every header of the request, the unredirected ones too (DEC-199: the token stays with api.github.com).
    return dict(request.header_items()).get("Authorization")


@pytest.mark.parametrize("variable", fetch_errors.TOKEN_VARIABLES)
def test_the_token_goes_to_the_rest_api_only(
    sent: list[urllib.request.Request], monkeypatch: pytest.MonkeyPatch, variable: str
) -> None:
    monkeypatch.setenv(variable, "t0ken")
    fetch_errors.fetch_url(LATEST)
    fetch_errors.fetch_url(f"{RAW}/tdlib/telegram-bot-api/{COMMIT}/telegram-bot-api/Client.cpp")
    api, raw = sent
    assert _authorization(api) == "Bearer t0ken"
    assert "Authorization" in api.unredirected_hdrs and "Authorization" not in api.headers  # not copied on a redirect
    assert _authorization(raw) is None


def test_github_token_first_and_a_blank_one_is_none(
    sent: list[urllib.request.Request], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "first")
    monkeypatch.setenv("GH_TOKEN", "second")
    fetch_errors.fetch_url(LATEST)
    monkeypatch.setenv("GITHUB_TOKEN", " ")
    monkeypatch.delenv("GH_TOKEN")
    fetch_errors.fetch_url(LATEST)
    assert [_authorization(request) for request in sent] == ["Bearer first", None]


def test_no_token_no_header(sent: list[urllib.request.Request]) -> None:
    fetch_errors.fetch_url(LATEST)
    fetch_errors.fetch_url(f"{RAW}/tdlib/telegram-bot-api/{COMMIT}/telegram-bot-api/Client.cpp")
    assert [_authorization(request) for request in sent] == [None, None]
    assert all(request.get_header("User-agent") == "tgforge-codegen" for request in sent)


def test_the_token_is_never_printed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def refused(request: urllib.request.Request, timeout: float) -> bytes:
        raise urllib.error.HTTPError(request.full_url, 403, "rate limit exceeded", Message(), None)

    monkeypatch.setattr(urllib.request, "urlopen", refused)
    monkeypatch.setenv("GITHUB_TOKEN", "t0ken")
    assert fetch_errors.main(["--newest", "--output", str(tmp_path)]) == 1
    captured = capsys.readouterr()
    assert captured.err == "error: HTTP Error 403: rate limit exceeded\n"
    assert "t0ken" not in captured.out + captured.err


def _newer(commit: str) -> dict[str, bytes]:
    """The API and raw answers as if ``commit`` were the newest commit, with the fixture sources."""
    pin = dataclasses.replace(fixture_pin(), commit=commit)
    answers = {raw_url(pin, path): (FIXTURES / path).read_bytes() for path in SOURCES}
    answers |= {url.replace(COMMIT, commit): data for url, data in api_answers().items()}  # contents/td?ref=
    return answers | {LATEST: json.dumps([{"sha": commit}]).encode()}


def test_newest_when_the_pin_is_newest(tmp_path: Path) -> None:
    pin_file = tmp_path / "pin.json"
    fetch_errors.write_pin(fixture_pin(), pin_file)
    output = tmp_path / "out"
    output.mkdir()
    (output / fetch_errors.NEWEST_PIN).write_text("stale", encoding="utf-8")
    opener = FakeOpener({LATEST: json.dumps([{"sha": COMMIT}]).encode()})
    assert fetch_errors.newest(output, pin_file, opener) is None
    assert opener.urls == [LATEST]  # one REST API call
    assert list(output.iterdir()) == []  # the stale pin removed


def test_newest_fetches_a_newer_commit_beside_its_pin(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    pin_file = tmp_path / "pin.json"
    fetch_errors.write_pin(fixture_pin(), pin_file)
    newer = "0123456789abcdef0123456789abcdef01234567"
    output = tmp_path / "out"
    args = ["--newest", "--pin-file", str(pin_file), "--output", str(output)]
    assert fetch_errors.main(args, FakeOpener(_newer(newer))) == 0
    assert load_pin(output / fetch_errors.NEWEST_PIN) == dataclasses.replace(fixture_pin(), commit=newer)
    assert load_pin(pin_file) == fixture_pin()  # the committed pin is not touched
    assert (output / SOURCES[0]).read_bytes() == (FIXTURES / SOURCES[0]).read_bytes()
    assert capsys.readouterr().out.startswith(f"newer tdlib/telegram-bot-api@{newer} (td {TD_COMMIT}), ")
