"""pyright strict over the package, the examples and the public typing contract (DEC-116, DEC-123, DEC-124, DEC-131,
DEC-135, DEC-138).

``src/`` (generated and hand-written code), the scripts of ``examples/``, the deploy script of ``scripts/``, the
snippets of ``tests/typecheck/`` and the stage 8 end-to-end test written as a user would
(``tests/test_agent_style_end_to_end.py``) type-check clean under the strict config. The snippets pin the public
types with ``assert_type``; an expected type error is a line with ``# pyright: ignore[<rule>]``, which fails as
unnecessary when the error goes away.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

from conftest import ROOT, run_pyright

TYPECHECK = ROOT / "tests" / "typecheck"
AGENT_STYLE = ROOT / "tests" / "test_agent_style_end_to_end.py"
STRICT = ["src", "examples", "scripts", "tests/typecheck", "tests/test_agent_style_end_to_end.py"]


def test_src_examples_and_typing_contract_are_strict_clean() -> None:
    result = run_pyright(ROOT / "src", ROOT / "examples", ROOT / "scripts", TYPECHECK, AGENT_STYLE)
    assert result.returncode == 0, result.stdout
    assert "0 errors, 0 warnings" in result.stdout, result.stdout


def test_pyright_config_is_strict_over_src_examples_and_the_contract() -> None:
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["pyright"]
    assert config["include"] == STRICT
    assert config["strict"] == STRICT
    assert config["pythonVersion"] == "3.11"
    # Only rule-named "# pyright: ignore[rule]" comments suppress, and one that suppresses nothing is an error.
    assert config["enableTypeIgnoreComments"] is False
    assert config["reportUnnecessaryTypeIgnoreComment"] == "error"


def test_no_blanket_ignores_in_the_package() -> None:
    """A suppression in ``src/`` names its pyright rule and says why (DEC-124); none in generated code (DEC-116).
    Any other ``# pyright:`` comment (a file-level ``# pyright: basic`` or ``# pyright: reportX=false``) fails."""
    for path in sorted((ROOT / "src").rglob("*.py")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            where = f"{path.relative_to(ROOT)}:{number}"
            assert "type: ignore" not in line, where
            for match in re.finditer(r"# *pyright:(.*)", line):
                assert re.fullmatch(r" ignore\[[A-Za-z, ]+\]  # .+", match.group(1)), f"{where}: {match.group(0)}"
                assert "_generated" not in path.parts, where


def test_a_broken_assertion_fails(tmp_path: Path) -> None:
    """The snippets are really checked: a wrong ``assert_type`` or a vanished expected error fails pyright."""
    source = (TYPECHECK / "handlers.py").read_text(encoding="utf-8")
    wrong_type = tmp_path / "wrong_type.py"
    wrong_type.write_text(
        source.replace("assert_type(start(message=message), int)", "assert_type(start(message=message), str)"),
        encoding="utf-8",
    )
    no_error = tmp_path / "no_error.py"
    no_error.write_text(
        source.replace("async_bot.on_message()(start)", "async_bot.on_message()(async_echo)"), encoding="utf-8"
    )
    result = run_pyright(wrong_type, no_error)
    assert result.returncode != 0
    assert "wrong_type.py" in result.stdout and "reportAssertTypeFailure" in result.stdout, result.stdout
    assert "no_error.py" in result.stdout and "reportUnnecessaryTypeIgnoreComment" in result.stdout, result.stdout
