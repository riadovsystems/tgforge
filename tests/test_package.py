import tomllib
from pathlib import Path

import tgforge

ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_pyproject() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert tgforge.__version__ == project["version"]


def test_bot_api_version_is_unset_or_matches_package() -> None:
    if tgforge.BOT_API_VERSION is None:
        return
    major, minor = tgforge.__version__.split(".")[:2]
    assert tgforge.BOT_API_VERSION == f"{major}.{minor}"
