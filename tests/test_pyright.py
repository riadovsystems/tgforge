"""pyright strict over the generated package (DEC-116, DEC-123): the generator's output type-checks clean."""

from __future__ import annotations

import tomllib

from conftest import ROOT, run_pyright


def test_generated_package_is_strict_clean() -> None:
    result = run_pyright(ROOT / "src" / "tgforge" / "_generated")
    assert result.returncode == 0, result.stdout
    assert "0 errors, 0 warnings" in result.stdout, result.stdout


def test_pyright_config_is_strict_over_src() -> None:
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["pyright"]
    assert config["strict"] == ["src"]
    assert config["pythonVersion"] == "3.11"
