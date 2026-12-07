import importlib
import tomllib
from pathlib import Path

import pytest

import tgforge
import tgforge.bot
import tgforge.input_file

ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_pyproject() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert tgforge.__version__ == project["version"]


def test_bot_api_version_is_unset_or_matches_package() -> None:
    if tgforge.BOT_API_VERSION is None:
        return
    major, minor = tgforge.__version__.split(".")[:2]
    assert tgforge.BOT_API_VERSION == f"{major}.{minor}"


# Package surface (DEC-033): the top level holds the clients and the version, the rest lives in public submodules.

PUBLIC_SUBMODULES = {
    "tgforge.types": ["tgforge._generated.types"],
    "tgforge.enums": ["tgforge._generated.enums"],
    "tgforge.updates": ["tgforge._generated.updates"],
    "tgforge.errors": ["tgforge._generated.errors", "tgforge.transport", "tgforge.dispatcher"],
    "tgforge.router": ["tgforge.router"],
    "tgforge.webhook": ["tgforge.webhook"],
    "tgforge.context": ["tgforge.context"],
    "tgforge.state": [
        "tgforge.state._storage",
        "tgforge.state._memory",
        "tgforge.state._sqlite",
        "tgforge.state._handle",
    ],
}


def test_top_level_exports_exactly_the_agreed_names() -> None:
    assert sorted(tgforge.__all__) == sorted(["Bot", "AsyncBot", "InputFile", "BOT_API_VERSION", "__version__"])
    assert tgforge.Bot is tgforge.bot.Bot
    assert tgforge.AsyncBot is tgforge.bot.AsyncBot
    assert tgforge.InputFile is tgforge.input_file.InputFile
    for name in ("types", "errors", "enums", "updates", "router", "webhook", "context", "state"):
        assert getattr(tgforge, name) is importlib.import_module(f"tgforge.{name}")


@pytest.mark.parametrize("module_name", sorted(PUBLIC_SUBMODULES))
def test_submodule_reexports_its_defining_modules(module_name: str) -> None:
    module = importlib.import_module(module_name)
    sources = [importlib.import_module(name) for name in PUBLIC_SUBMODULES[module_name]]
    expected = [name for source in sources for name in source.__all__]
    assert len(expected) == len(set(expected)), "a name is exported by two defining modules"
    assert sorted(module.__all__) == sorted(expected)
    namespace: dict[str, object] = {}
    exec(f"from {module_name} import *", namespace)  # noqa: S102 (a fixed module name)
    for name in module.__all__:
        owner = next(source for source in sources if name in source.__all__)
        assert namespace[name] is getattr(owner, name), name
        assert getattr(module, name) is getattr(owner, name), name


def test_errors_module_holds_both_error_families() -> None:
    from tgforge.errors import BotBlocked, TelegramError, TimedOut, TransportError

    assert issubclass(BotBlocked, TelegramError)
    assert issubclass(TimedOut, TransportError)
    assert not issubclass(TransportError, TelegramError)


def test_internal_names_stay_out_of_the_public_surface() -> None:
    internal = {"Methods", "AsyncMethods", "RouterHandlers", "redact_token", "protect_token", "REDACTED"}
    assert not internal & set(tgforge.__all__)
    for module_name in PUBLIC_SUBMODULES:
        assert not internal & set(importlib.import_module(module_name).__all__), module_name
