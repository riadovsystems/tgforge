import importlib
import importlib.util
import subprocess
import sys
import tomllib
import types
from pathlib import Path

import pytest

import tgforge
import tgforge.bot
import tgforge.input_file

ROOT = Path(__file__).resolve().parents[1]


def test_version_matches_pyproject() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert tgforge.__version__ == project["version"]


def test_bot_api_version_matches_package() -> None:
    """``tgforge.BOT_API_VERSION`` is the generated one, and ``X.Y`` of the package version (DEC-002, DEC-150)."""
    import tgforge._generated

    assert tgforge.BOT_API_VERSION == tgforge._generated.BOT_API_VERSION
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
    "tgforge.health": ["tgforge.health"],
    "tgforge.state": [
        "tgforge.state._storage",
        "tgforge.state._memory",
        "tgforge.state._sqlite",
        "tgforge.state._handle",
    ],
    "tgforge.utils.broadcast": ["tgforge.utils.broadcast"],
    "tgforge.utils.html": ["tgforge.utils.html"],
    "tgforge.utils.keyboards": ["tgforge.utils.keyboards"],
    "tgforge.testing": ["tgforge.testing"],
}


def test_top_level_exports_exactly_the_agreed_names() -> None:
    assert sorted(tgforge.__all__) == sorted(["Bot", "AsyncBot", "InputFile", "BOT_API_VERSION", "__version__"])
    assert tgforge.Bot is tgforge.bot.Bot
    assert tgforge.AsyncBot is tgforge.bot.AsyncBot
    assert tgforge.InputFile is tgforge.input_file.InputFile
    for name in ("types", "errors", "enums", "updates", "router", "webhook", "context", "health", "state", "utils"):
        assert getattr(tgforge, name) is importlib.import_module(f"tgforge.{name}")
    assert tgforge.utils.html is importlib.import_module("tgforge.utils.html")
    assert tgforge.utils.keyboards is importlib.import_module("tgforge.utils.keyboards")
    assert tgforge.utils.broadcast is importlib.import_module("tgforge.utils.broadcast")
    assert tgforge.utils.__all__ == []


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


def test_redis_storages_module_exports_only_the_storages() -> None:
    # tgforge.state.redis needs the extra (DEC-080), so it is checked apart from PUBLIC_SUBMODULES: imported with an
    # empty stand-in for redis-py when redis-py is missing, as tests/test_state_redis.py does.
    if "tgforge.state.redis" not in sys.modules and importlib.util.find_spec("redis") is None:
        sys.modules["redis"] = types.ModuleType("redis")
        try:
            module = importlib.import_module("tgforge.state.redis")
        finally:
            del sys.modules["redis"]
    else:
        module = importlib.import_module("tgforge.state.redis")
    assert sorted(module.__all__) == ["AsyncRedisStorage", "RedisStorage"]
    assert not set(module.__all__) & set(tgforge.state.__all__)
    assert tgforge.state.__doc__ is not None and "tgforge.state.redis" in tgforge.state.__doc__
    assert tgforge.__doc__ is not None and 'pip install "tgforge[redis]"' in tgforge.__doc__


def test_testing_module_is_public_but_not_imported_by_the_package() -> None:
    # tgforge.testing (DEC-115) is a public module with its own __all__ (in PUBLIC_SUBMODULES above), imported only by
    # name like tgforge.state.redis: a bot that never runs tests does not load it.
    import tgforge.testing

    assert sorted(tgforge.testing.__all__) == ["AsyncMockBot", "Call", "MockBot"]
    assert issubclass(tgforge.testing.MockBot, tgforge.Bot)
    assert issubclass(tgforge.testing.AsyncMockBot, tgforge.AsyncBot)
    assert not set(tgforge.testing.__all__) & set(tgforge.__all__)
    code = "import sys, tgforge; assert 'tgforge.testing' not in sys.modules; assert not hasattr(tgforge, 'testing')"
    subprocess.run([sys.executable, "-c", code], check=True)  # noqa: S603 - fixed arguments
    assert tgforge.__doc__ is not None and "``tgforge.testing``" in tgforge.__doc__
    layout = (ROOT / "docs" / "pages" / "package-layout.md").read_text(encoding="utf-8")
    assert "`tgforge.testing` (`MockBot`, `AsyncMockBot`)" in layout
