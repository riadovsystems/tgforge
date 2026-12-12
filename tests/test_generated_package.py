"""Completeness and reproducibility of the committed ``src/tgforge/_generated/`` package (DEC-021).

The whole regeneration command, the docs blocks included, is checked in ``tests/test_regenerate.py`` (DEC-120).

The committed package must be exactly what the generator writes for the committed spec and overrides, pass ruff as
is, contain every spec type and method, and re-export every public name from ``__init__.py``.
"""

from __future__ import annotations

import importlib
import inspect
import subprocess
import sys
from pathlib import Path

import pytest
from codegen.errors_catalogue import read_catalogue
from codegen.generator import (
    HAND_WRITTEN_TYPES,
    GenerationError,
    main,
    module_exports,
    python_name,
    render,
)
from codegen.overrides import ErrorDef, Overrides
from codegen.overrides import load as load_overrides
from codegen.spec import decode

import tgforge._generated as generated
from tgforge._generated import types
from tgforge._generated.methods import AsyncMethods, Methods

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "bot_api.json"
SPEC = decode(SPEC_PATH.read_bytes())
SHORTCUTS = {shortcut.name for shortcut in load_overrides(SPEC_PATH.with_name("overrides.yaml")).shortcuts}
GENERATED = ROOT / "src" / "tgforge" / "_generated"
MODULES = ("enums", "errors", "handlers", "methods", "types", "updates")


def _py_files(directory: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(directory.glob("*.py"))}


def test_regenerating_into_a_temp_dir_is_byte_identical(tmp_path: Path) -> None:
    out = tmp_path / "_generated"
    assert main(["--spec", str(SPEC_PATH), "--out", str(out)]) == 0
    fresh = _py_files(out)
    assert set(fresh) == {"__init__.py", *(f"{name}.py" for name in MODULES)}
    committed = _py_files(GENERATED)
    assert set(committed) == set(fresh), "rerun: uv run --group dev python -m codegen"
    for name, data in fresh.items():
        assert committed[name] == data, f"{name} is stale: rerun uv run --group dev python -m codegen"
    catalogue = read_catalogue(SPEC_PATH.with_name("bot_api_errors.json").read_bytes())
    assert fresh == render(SPEC, load_overrides(SPEC_PATH.with_name("overrides.yaml")), catalogue)


def _ruff(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed arguments, local ruff
        [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml"), str(GENERATED)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_committed_package_is_ruff_clean() -> None:
    check = _ruff("format", "--check", "--diff")
    assert check.returncode == 0, check.stdout + check.stderr
    lint = _ruff("check", "--no-cache")
    assert lint.returncode == 0, lint.stdout + lint.stderr


def test_every_spec_type_exists() -> None:
    for typedef in SPEC.types:
        if typedef.name in HAND_WRITTEN_TYPES:
            assert not hasattr(generated, typedef.name), typedef.name
            continue
        assert getattr(generated, typedef.name) is getattr(types, typedef.name), typedef.name


@pytest.mark.parametrize("mixin", [Methods, AsyncMethods], ids=lambda cls: cls.__name__)
def test_every_spec_method_exists(mixin: type) -> None:
    names = {python_name(method.name) for method in SPEC.methods}
    assert {name for name in vars(mixin) if not name.startswith("_")} == names | SHORTCUTS
    for name in names:
        assert inspect.isfunction(getattr(mixin, name)), name


def test_init_reexports_every_public_name() -> None:
    expected = {"BOT_API_VERSION"}
    for name in MODULES:
        module = importlib.import_module(f"tgforge._generated.{name}")
        for exported in module.__all__:
            assert getattr(generated, exported) is getattr(module, exported), f"{name}.{exported}"
        assert not expected & set(module.__all__), name
        expected |= set(module.__all__)
    assert generated.__all__ == sorted(expected)
    assert module_exports((GENERATED / "__init__.py").read_bytes()) == generated.__all__


def test_bot_api_version_is_the_spec_version() -> None:
    assert generated.BOT_API_VERSION == SPEC.version
    assert generated.__doc__ is not None
    assert generated.__doc__.startswith(f"Telegram Bot API {SPEC.version} ({SPEC.release_date.isoformat()})")


@pytest.mark.parametrize(("name", "other"), [("UpdateKind", "updates.py"), ("AsyncMethods", "methods.py")])
def test_a_name_exported_by_two_modules_fails_generation(name: str, other: str) -> None:
    error = ErrorDef(name=name, error_code=400, description="x", hint="Do something.")
    with pytest.raises(GenerationError, match=f"'{name}' is exported by both errors.py and {other}"):
        render(SPEC, Overrides(errors=(error,)))


def test_module_exports_requires_all() -> None:
    assert module_exports('__all__ = ["A", "b"]\n') == ["A", "b"]
    with pytest.raises(GenerationError, match="no __all__"):
        module_exports("X = 1\n")
