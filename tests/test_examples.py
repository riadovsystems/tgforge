"""The scripts of ``examples/`` run against ``MockBot`` (DEC-115, DEC-131).

Each example is imported as a module with ``tgforge.Bot`` / ``tgforge.AsyncBot`` replaced by ``MockBot`` /
``AsyncMockBot`` and ``BOT_TOKEN`` set, so its ``bot = Bot(os.environ["BOT_TOKEN"])`` builds a mock bot and its
``if __name__ == "__main__":`` block does not run; the test then feeds updates and checks ``bot.calls``. Every entry of
``examples/`` (a script, later a package directory) has a ``test_<name>`` here, and every script follows the shape a
user would write: the bot built from ``BOT_TOKEN`` at the top, polling under ``__main__`` at the end, parameters named
in full (DEC-081, DEC-121). pyright strict covers ``examples/`` (``tests/test_pyright.py``).
"""

from __future__ import annotations

import ast
import asyncio
import importlib.util
from collections.abc import Callable, Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from conftest import ROOT

import tgforge
from tgforge.errors import MessageNotModified
from tgforge.testing import AsyncMockBot, Call, MockBot

EXAMPLES = ROOT / "examples"
USER_ID = 384719265

Load = Callable[[str], ModuleType]


def entries() -> list[str]:
    """The examples: each ``*.py`` script and each package directory of ``examples/``."""
    return sorted(
        path.stem
        for path in EXAMPLES.iterdir()
        if (path.suffix == ".py" and path.is_file()) or (path.is_dir() and path.name != "__pycache__")
    )


def scripts() -> list[Path]:
    return sorted(path for path in EXAMPLES.rglob("*.py") if "__pycache__" not in path.parts)


@pytest.fixture
def load(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Load]:
    """Imports an example by name as a fresh module, its bot a mock bot; run in a temporary directory (files an
    example creates, such as an SQLite database, land there). Bots and storages are closed afterwards."""
    monkeypatch.setattr(tgforge, "Bot", MockBot)
    monkeypatch.setattr(tgforge, "AsyncBot", AsyncMockBot)
    monkeypatch.setenv("BOT_TOKEN", "123456:example-token")
    monkeypatch.chdir(tmp_path)
    loaded: list[ModuleType] = []

    def load_example(name: str) -> ModuleType:
        spec = importlib.util.spec_from_file_location(f"examples_{name}_{len(loaded)}", EXAMPLES / f"{name}.py")
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert isinstance(module.bot, MockBot | AsyncMockBot), name
        loaded.append(module)
        return module

    yield load_example
    for module in loaded:
        close(module)


def close(module: ModuleType) -> None:
    bot = module.bot
    if isinstance(bot, AsyncMockBot):
        asyncio.run(bot.close_client())
    else:
        bot.close_client()
    storage = getattr(module, "storage", None)
    if storage is not None:
        storage.close()


def texts(bot: MockBot) -> list[str]:
    return [call.params["text"] for call in bot.calls]


# The harness


def test_every_example_has_a_test() -> None:
    tests = {name for name, value in globals().items() if name.startswith("test_") and callable(value)}
    assert entries(), "examples/ is empty"
    missing = [name for name in entries() if f"test_{name}" not in tests]
    assert missing == []


def test_examples_have_the_shape_of_a_user_script() -> None:
    for path in scripts():
        where = path.relative_to(ROOT)
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        assert ast.get_docstring(tree), f"{where}: a module docstring says what the example shows"
        assert "type: ignore" not in source and "pyright:" not in source, f"{where}: examples type-check as written"
        if path.parent != EXAMPLES:
            continue  # the modules of a package example; its entry point is checked below when it exists
        assert 'Bot(os.environ["BOT_TOKEN"]' in source, f"{where}: the bot is built from BOT_TOKEN"
        last = tree.body[-1]
        assert isinstance(last, ast.If) and ast.unparse(last.test) == "__name__ == '__main__'", where
        assert "bot.run_polling()" in ast.unparse(last) or "bot.run_webhook(" in ast.unparse(last), where


def test_examples_name_handler_parameters_in_full() -> None:
    # DEC-081, DEC-121: message, callback_query, context; never msg, cb, query or ctx as a bare name or parameter
    short = {"ctx", "msg", "cb", "query"}
    for path in scripts():
        used = {
            node.id if isinstance(node, ast.Name) else node.arg
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if (isinstance(node, ast.Name) and node.id in short) or (isinstance(node, ast.arg) and node.arg in short)
        }
        assert used == set(), path.relative_to(ROOT)


def test_the_harness_does_not_run_polling(load: Load, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(self: Any, **options: Any) -> None:
        raise AssertionError("run_polling() ran on import")

    monkeypatch.setattr(MockBot, "run_polling", refuse)
    bot = load("echo").bot
    assert bot.calls == []


# The examples


def test_echo(load: Load) -> None:
    bot = load("echo").bot
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_message("Hello there", user_id=USER_ID)
    bot.feed_message("Again", user_id=USER_ID, chat_id=-1001234567890, chat_type="supergroup")
    start, hello, again = bot.calls
    assert start.method == "send_message"
    assert start.params["text"] == "Hi! Send me any text and I will send it back."
    assert start.params["reply_parameters"].message_id > 0
    assert hello == Call("send_message", {"chat_id": USER_ID, "text": "Hello there"})
    assert again == Call("send_message", {"chat_id": -1001234567890, "text": "Again"})


def test_commands_and_keyboard(load: Load) -> None:
    bot = load("commands_and_keyboard").bot
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_message("/help", user_id=USER_ID)
    assert texts(bot) == [
        "Hi! I take drink orders.\n\n/menu - choose a drink\n/help - this list",
        "/menu - choose a drink\n/help - this list",
    ]

    bot.calls.clear()
    bot.feed_message("/menu", user_id=USER_ID)
    (menu,) = bot.calls
    assert menu.params["text"] == "What would you like?"
    rows = menu.params["reply_markup"].inline_keyboard
    keys = [[key.callback_data for key in row] for row in rows]
    assert keys == [["drink:Tea", "drink:Coffee", "drink:Cocoa"], ["close"]]

    # A drink edits the menu message, then the bot answers the query (auto-answer)
    sent = bot.send_message("What would you like?", chat_id=USER_ID)  # the menu message as the user sees it
    bot.calls.clear()
    bot.feed_callback_query("drink:Tea", message=sent, user_id=USER_ID)
    edit, answer = bot.calls
    assert edit.method == "edit_message_text"
    assert (edit.params["chat_id"], edit.params["message_id"]) == (USER_ID, sent.message_id)
    assert edit.params["text"] == "One Tea, coming up. Another?"
    assert answer.method == "answer_callback_query" and "text" not in answer.params

    # The same drink again: Telegram says "message is not modified", the safe edit ignores it
    bot.set_error("edit_message_text", MessageNotModified, once=True)
    bot.calls.clear()
    bot.feed_callback_query("drink:Tea", message=sent, user_id=USER_ID)
    assert [call.method for call in bot.calls] == ["edit_message_text", "answer_callback_query"]

    # Close: the handler answers with a text itself, so no second answer
    bot.calls.clear()
    bot.feed_callback_query("close", message=sent, user_id=USER_ID)
    answer, edit = bot.calls
    assert answer.method == "answer_callback_query" and answer.params["text"] == "Menu closed"
    assert edit.method == "edit_message_text" and edit.params["text"] == "Send /menu to order again."


def test_dialog_with_state(load: Load, tmp_path: Path) -> None:
    module = load("dialog_with_state")
    bot = module.bot
    bot.feed_message("/signup", user_id=USER_ID)
    bot.feed_message("Taras", user_id=USER_ID)
    bot.feed_message("thirty", user_id=USER_ID)
    assert texts(bot) == [
        "What is your name?",
        "Nice to meet you, Taras! How old are you?",
        "Please send your age as a number, like 30.",
    ]
    assert bot.state(user_id=USER_ID).get() == "age"
    assert (tmp_path / "dialog_state.sqlite3").is_file()

    # A restarted bot over the same file continues the dialog
    close(module)
    restarted = load("dialog_with_state").bot
    restarted.feed_message("30", user_id=USER_ID)
    assert texts(restarted) == ["Signed up: Taras, 30."]
    assert restarted.state(user_id=USER_ID).get() is None
    assert restarted.state(user_id=USER_ID).get_data() == {"name": "Taras", "age": 30}

    # /cancel works at any step and forgets the answers
    restarted.calls.clear()
    restarted.feed_message("/signup", user_id=USER_ID)
    restarted.feed_message("/cancel", user_id=USER_ID)
    assert texts(restarted) == ["What is your name?", "Cancelled. Send /signup to start again."]
    assert restarted.state(user_id=USER_ID).get() is None
    assert restarted.state(user_id=USER_ID).get_data() == {}

    # Another user has a dialog of their own
    restarted.calls.clear()
    restarted.feed_message("/signup", user_id=USER_ID + 1)
    restarted.feed_message("Olena", user_id=USER_ID + 1)
    assert restarted.state(user_id=USER_ID + 1).get() == "age"
    assert restarted.state(user_id=USER_ID).get() is None
