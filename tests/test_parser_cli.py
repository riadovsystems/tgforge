from pathlib import Path

from codegen.parser import main, render_spec
from codegen.spec import decode

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "bot_api.html"
SPEC = ROOT / "spec" / "bot_api.json"


def test_parsing_twice_gives_identical_bytes() -> None:
    html = FIXTURE.read_bytes()
    assert render_spec(html) == render_spec(html)


def test_committed_spec_is_current() -> None:
    assert SPEC.read_bytes() == render_spec(FIXTURE.read_bytes()), (
        "spec/bot_api.json is stale: run python -m codegen.parser "
        "--html tests/fixtures/bot_api.html --out spec/bot_api.json"
    )


def test_committed_spec_format() -> None:
    data = SPEC.read_bytes()
    assert data.endswith(b"}\n") and not data.endswith(b"\n\n")
    assert b"\r" not in data
    assert decode(data).methods


def test_cli_writes_the_spec(tmp_path: Path) -> None:
    out = tmp_path / "nested" / "bot_api.json"
    assert main(["--html", str(FIXTURE), "--out", str(out)]) == 0
    assert out.read_bytes() == SPEC.read_bytes()


def test_cli_reports_parse_errors(tmp_path: Path, capsys) -> None:
    html = tmp_path / "bad.html"
    html.write_bytes(b"<html><body>nothing</body></html>")
    out = tmp_path / "out.json"
    assert main(["--html", str(html), "--out", str(out)]) == 1
    assert "error:" in capsys.readouterr().err
    assert not out.exists()
