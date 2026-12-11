"""The scripts of ``examples/`` run against ``MockBot`` (DEC-115, DEC-131).

Each example is imported as a module (its ``if __name__ == "__main__":`` block does not run, so no bot is built at
import); the harness gives its ``register(bot)`` a ``MockBot`` / ``AsyncMockBot``, the test then feeds updates and
checks ``bot.calls``. Every entry of ``examples/`` (a script, or a directory of modules run as ``main.py``) has a
``test_<name>`` here, and every entry point follows the shape of the guide's complete bot: the handlers in ``def
register(bot: Bot) -> None`` (``AsyncBot`` likewise), the bot built from ``BOT_TOKEN`` and run (polling or the webhook)
under ``__main__``, parameters named in full (DEC-081, DEC-121). pyright strict covers ``examples/``
(``tests/test_pyright.py``).
"""

from __future__ import annotations

import ast
import asyncio
import hashlib
import importlib.util
import inspect
import json
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any, Protocol

import pytest
from conftest import ROOT

import tgforge
import tgforge.testing
from tgforge import InputFile
from tgforge.errors import BotBlocked, MessageNotModified
from tgforge.state import SqliteStorage, Storage
from tgforge.testing import AsyncMockBot, Call, MockBot
from tgforge.types import InputMediaPhoto
from tgforge.webhook import SECRET_TOKEN_HEADER

EXAMPLES = ROOT / "examples"
USER_ID = 384719265


class Load(Protocol):
    def __call__(self, name: str, *, storage: Storage | None = None) -> ModuleType: ...


def entries() -> list[str]:
    """The examples: each ``*.py`` script and each package directory of ``examples/``."""
    return sorted(
        path.stem
        for path in EXAMPLES.iterdir()
        if (path.suffix == ".py" and path.is_file()) or (path.is_dir() and path.name != "__pycache__")
    )


def scripts() -> list[Path]:
    return sorted(path for path in EXAMPLES.rglob("*.py") if "__pycache__" not in path.parts)


def entry_point(name: str) -> Path:
    """The file a user runs: ``examples/<name>.py``, or ``examples/<name>/main.py`` for a directory of modules."""
    folder = EXAMPLES / name
    return folder / "main.py" if folder.is_dir() else EXAMPLES / f"{name}.py"


def forget_modules(folder: Path) -> None:
    """Drop the modules imported from ``folder`` (the modules of a directory example), so the next load imports them
    afresh and another test never sees them."""
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if file is not None and Path(file).parent == folder:
            del sys.modules[name]


@pytest.fixture
def load(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[Load]:
    """Imports an example by name as a fresh module and gives its ``register`` a mock bot, kept as ``module.bot``
    (with the ``storage`` the test passes, kept as ``module.storage``); run in a temporary directory (files an example
    creates land there). A directory example runs its ``main.py`` with the directory on ``sys.path``, as ``python
    examples/<name>/main.py`` does. Bots and storages are closed afterwards."""
    monkeypatch.setenv("BOT_TOKEN", "123456:example-token")
    monkeypatch.chdir(tmp_path)
    loaded: list[ModuleType] = []

    def load_example(name: str, *, storage: Storage | None = None) -> ModuleType:
        path = entry_point(name)
        if path.parent != EXAMPLES:
            monkeypatch.syspath_prepend(str(path.parent))
            forget_modules(path.parent)
        spec = importlib.util.spec_from_file_location(f"examples_{name}_{len(loaded)}", path)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert not hasattr(module, "bot"), f"{name}: no bot is built at import"
        register = module.register
        annotation = inspect.signature(register).parameters["bot"].annotation
        mock: MockBot | AsyncMockBot
        if annotation is tgforge.AsyncBot:
            mock = AsyncMockBot("123456:example-token", storage=storage)
        else:
            assert annotation is tgforge.Bot, name
            mock = MockBot("123456:example-token", storage=storage)
        register(mock)
        module.bot = mock
        module.storage = storage
        loaded.append(module)
        return module

    yield load_example
    for module in loaded:
        close(module)
    for folder in EXAMPLES.iterdir():
        if folder.is_dir():
            forget_modules(folder)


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
    """The texts the bot sent with send_message, in order."""
    return [call.params["text"] for call in bot.calls if call.method == "send_message"]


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
        if path.parent != EXAMPLES and path.name != "main.py":
            continue  # a module of a directory example; its main.py is the entry point
        last = tree.body[-1]
        assert isinstance(last, ast.If) and ast.unparse(last.test) == "__name__ == '__main__'", where
        main = ast.unparse(last)
        assert 'Bot(os.environ["BOT_TOKEN"]' in main.replace("'", '"'), f"{where}: the bot is built under __main__"
        assert "register(bot)" in main, f"{where}: __main__ gives the bot to register"
        assert "bot.run_polling()" in main or "bot.run_webhook(" in main, where
        registers = [
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name == "register"
        ]
        assert len(registers) == 1, f"{where}: the handlers are built in one `register(bot)`"
        (register,) = registers
        bot_class = "AsyncBot" if isinstance(register, ast.AsyncFunctionDef) or "AsyncBot(" in main else "Bot"
        assert [arg.arg for arg in register.args.args] == ["bot"], where
        assert ast.unparse(register.args.args[0].annotation or ast.Constant(None)) == bot_class, where
        assert ast.unparse(register.returns or ast.Constant(0)) == "None", where
        for node in tree.body[:-1]:  # nothing at the top level creates a bot
            assert "Bot(" not in ast.unparse(node).replace("MockBot(", ""), f"{where}: the bot is created at import"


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
    sent = bot.send_message(USER_ID, "What would you like?")  # the menu message as the user sees it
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
    database = tmp_path / "dialog_state.sqlite3"
    module = load("dialog_with_state", storage=SqliteStorage(database))
    bot = module.bot
    bot.feed_message("/signup", user_id=USER_ID)
    bot.feed_message("Taras", user_id=USER_ID)
    bot.feed_message("thirty", user_id=USER_ID)
    bot.feed_message("²", user_id=USER_ID)  # "²" is a digit to str.isdigit(), but int() refuses it
    assert texts(bot) == [
        "What is your name?",
        "Nice to meet you, Taras! How old are you?",
        "Please send your age as a number, like 30.",
        "Please send your age as a number, like 30.",
    ]
    assert bot.state(user_id=USER_ID).get() == "age"
    assert database.is_file()

    # A restarted bot over the same file continues the dialog
    close(module)
    restarted = load("dialog_with_state", storage=SqliteStorage(database)).bot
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


def test_async_bot(load: Load) -> None:
    bot = load("async_bot").bot
    assert isinstance(bot, AsyncMockBot)

    async def dialog() -> None:
        await bot.feed_message("/book", user_id=USER_ID)
        await bot.feed_message("twelve", user_id=USER_ID)
        await bot.feed_message("²", user_id=USER_ID)  # "²" is a digit to str.isdigit(), but int() refuses it
        await bot.feed_message("4", user_id=USER_ID)
        assert await bot.state(user_id=USER_ID).get() == "time"
        await bot.feed_message("7pm", user_id=USER_ID)
        await bot.feed_message("9:05", user_id=USER_ID)
        assert await bot.state(user_id=USER_ID).get() is None
        assert await bot.state(user_id=USER_ID).get_data() == {"guests": 4, "time": "09:05"}

        # /cancel at any step forgets the answers
        await bot.feed_message("/book", user_id=USER_ID + 1)
        await bot.feed_message("/cancel", user_id=USER_ID + 1)
        assert await bot.state(user_id=USER_ID + 1).get() is None

    asyncio.run(dialog())
    assert texts(bot) == [
        "For how many guests? (1-8)",
        "Please send a number from 1 to 8.",
        "Please send a number from 1 to 8.",
        "What time? For example 19:30.",
        "Please send the time as HH:MM, for example 19:30.",
        "Booked: a table for 4 at 09:05.",
        "For how many guests? (1-8)",
        "Booking cancelled. Send /book to start again.",
    ]


def test_routers(load: Load) -> None:
    bot = load("routers").bot
    bot.feed_message("/start", user_id=USER_ID, first_name="Olena")
    bot.feed_message("/help", user_id=USER_ID)
    bot.feed_message("Do you sell coffee?", user_id=USER_ID)  # no module takes it: the catch-all after the includes
    help_text = "/catalog - browse the teas\n/help - this list"
    assert texts(bot) == [
        f"Hi, Olena! Welcome to the tea shop.\n\n{help_text}",
        help_text,
        "Sorry, I did not get that. Send /help to see what I can do.",
    ]

    def keyboard(call: Call) -> list[list[str]]:
        return [[key.callback_data for key in row] for row in call.params["reply_markup"].inline_keyboard]

    bot.calls.clear()
    bot.feed_message("/catalog", user_id=USER_ID)
    (catalog,) = bot.calls
    assert keyboard(catalog) == [["tea:0"], ["tea:1"], ["tea:2"], ["tea:3"], ["catalog:1", "catalog:2", "catalog:3"]]

    sent = bot.send_message(USER_ID, "Our teas:")
    bot.calls.clear()
    bot.feed_callback_query("catalog:2", message=sent, user_id=USER_ID)
    edit, answer = bot.calls
    assert edit.method == "edit_message_text" and edit.params["message_id"] == sent.message_id
    assert keyboard(edit) == [
        ["tea:4"],
        ["tea:5"],
        ["tea:6"],
        ["tea:7"],
        ["catalog:1", "catalog:1", "catalog:2", "catalog:3", "catalog:3"],
    ]
    assert answer.method == "answer_callback_query"

    bot.calls.clear()
    bot.feed_callback_query("tea:7", message=sent, user_id=USER_ID)
    (answer,) = bot.calls  # the handler answered with a text: no second, automatic answer
    assert answer.params["text"] == "Pu-erh: 100 g for 6 EUR"


PHOTO_CHAT = 528193746


def photo_update(
    update_id: int, file_id: str, *, chat_id: int = PHOTO_CHAT, album: str | None = None
) -> dict[str, Any]:
    sizes = [
        {"file_id": f"{file_id}-small", "file_unique_id": f"{file_id}-s", "width": 90, "height": 60},
        {"file_id": file_id, "file_unique_id": f"{file_id}-u", "width": 1280, "height": 853},
    ]
    message: dict[str, Any] = {
        "message_id": update_id,
        "date": 1,
        "chat": {"id": chat_id, "type": "private"},
        "photo": sizes,
    }
    if album is not None:
        message["media_group_id"] = album
    return {"update_id": update_id, "message": message}


def video_update(update_id: int, file_id: str, file_size: int, *, album: str) -> dict[str, Any]:
    video = {
        "file_id": file_id,
        "file_unique_id": f"{file_id}-u",
        "width": 1280,
        "height": 720,
        "duration": 5,
        "file_size": file_size,
    }
    message = {
        "message_id": update_id,
        "date": 1,
        "chat": {"id": PHOTO_CHAT, "type": "private"},
        "media_group_id": album,
        "video": video,
    }
    return {"update_id": update_id, "message": message}


def file_contents(file_id: str) -> bytes:
    return f"contents of {file_id}".encode()


def test_media_and_albums(load: Load, tmp_path: Path) -> None:
    bot = load("media_and_albums").bot
    for file_id in ("p1", "p2", "p3", "p4", "p5", "v1", "doc1", "p9"):  # get_file and download() of these (DEC-136)
        bot.set_file(file_id, file_contents(file_id))
    inbox = tmp_path / "inbox" / str(PHOTO_CHAT)

    # One photo: its largest size saved
    bot.feed_update(photo_update(1, "p1"))
    assert texts(bot) == ["Saved 1 photo(s) and 0 video(s). Send /inbox to get the photos back."]
    assert [call.params["file_id"] for call in bot.calls if call.method == "get_file"] == ["p1"]
    assert (inbox / "p1-u.jpg").read_bytes() == file_contents("p1")

    # An album: held, then handled once with every part
    bot.calls.clear()
    for update_id, file_id in ((2, "p2"), (3, "p3"), (4, "p4")):
        bot.feed_update(photo_update(update_id, file_id, album="a1"))
    assert bot.calls == []
    bot.flush_albums()
    assert [call.params["file_id"] for call in bot.calls if call.method == "get_file"] == ["p2", "p3", "p4"]
    assert texts(bot)[-1:] == ["Saved 3 photo(s) and 0 video(s). Send /inbox to get the photos back."]
    assert sorted(path.name for path in inbox.iterdir()) == ["p1-u.jpg", "p2-u.jpg", "p3-u.jpg", "p4-u.jpg"]

    # A mixed album: the photo and the small video saved, the video over 20 MB skipped without a download
    bot.calls.clear()
    bot.feed_update(photo_update(5, "p5", album="a2"))
    bot.feed_update(video_update(6, "v1", 2048, album="a2"))
    bot.feed_update(video_update(7, "v2", 50 * 1024 * 1024, album="a2"))
    bot.flush_albums()
    assert [call.params["file_id"] for call in bot.calls if call.method == "get_file"] == ["p5", "v1"]
    assert texts(bot) == [
        "Saved 1 photo(s) and 1 video(s). 1 video(s) over 20 MB skipped: bots cannot download them from Telegram. "
        "Send /inbox to get the photos back."
    ]
    assert (inbox / "v1-u.mp4").read_bytes() == file_contents("v1")

    # /inbox uploads them back as one album, the caption on the first item
    bot.set_answer(
        "send_media_group",
        lambda params: [
            {"message_id": 100 + n, "date": 1, "chat": {"id": PHOTO_CHAT, "type": "private"}}
            for n in range(len(params["media"]))
        ],
    )
    bot.calls.clear()
    bot.feed_message("/inbox", user_id=PHOTO_CHAT)
    (album,) = bot.calls
    assert album.method == "send_media_group" and album.params["chat_id"] == PHOTO_CHAT
    media = album.params["media"]
    assert len(media) == 5 and all(isinstance(item, InputMediaPhoto) for item in media)
    assert all(isinstance(item.media, InputFile) for item in media)
    assert media[0].caption == "Your last 5 photos" and media[1].caption is None

    # /export: a CSV document built in memory
    bot.calls.clear()
    bot.feed_message("/export", user_id=PHOTO_CHAT)
    (export,) = bot.calls
    assert export.method == "send_document"
    document = export.params["document"]
    assert isinstance(document, InputFile) and document.filename == "inbox.csv"
    rows = document._read().decode().splitlines()
    assert rows[0] == "file,bytes" and len(rows) == 7  # five photos and a video
    assert f"p1-u.jpg,{len(file_contents('p1'))}" in rows

    # A document: downloaded into memory and checked; one over 20 MB is refused without a download
    document_message = {"message_id": 10, "date": 1, "chat": {"id": PHOTO_CHAT, "type": "private"}}
    receipt = {"file_id": "doc1", "file_unique_id": "d1", "file_name": "receipt.pdf", "file_size": 15}
    bot.calls.clear()
    bot.feed_update({"update_id": 10, "message": {**document_message, "document": receipt}})
    digest = hashlib.sha256(file_contents("doc1")).hexdigest()
    assert texts(bot)[-1] == f"receipt.pdf: {len(file_contents('doc1'))} bytes, SHA-256 {digest}"
    video = {"file_id": "doc2", "file_unique_id": "d2", "file_name": "film.mkv", "file_size": 700 * 1024 * 1024}
    bot.calls.clear()
    bot.feed_update({"update_id": 11, "message": {**document_message, "message_id": 11, "document": video}})
    assert [call.method for call in bot.calls] == ["send_message"]
    assert texts(bot) == ["This file is over 20 MB: bots cannot download it from Telegram."]

    # Another chat: one photo comes back with send_photo, none gives a hint
    bot.calls.clear()
    bot.feed_message("/inbox", user_id=USER_ID)
    assert texts(bot) == ["The inbox is empty: send me some photos first."]
    bot.feed_update(photo_update(20, "p9", chat_id=USER_ID))
    bot.calls.clear()
    bot.feed_message("/inbox", user_id=USER_ID)
    (photo,) = bot.calls
    assert photo.method == "send_photo" and photo.params["caption"] == "Your only photo"
    assert isinstance(photo.params["photo"], InputFile) and photo.params["photo"].filename == "p9-u.jpg"


def update_body(update_id: int, text: str) -> bytes:
    message = {"message_id": update_id, "date": 1, "chat": {"id": USER_ID, "type": "private"}, "text": text}
    return json.dumps({"update_id": update_id, "message": message}).encode()


def test_webhook(load: Load, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WEBHOOK_SECRET", "s3cr3t-T0ken")
    module = load("webhook")
    bot = module.bot

    assert module.telegram_view(bot, {SECRET_TOKEN_HEADER: "s3cr3t-T0ken"}, update_body(1, "Hello")) == 200
    assert bot.calls == [Call("send_message", {"chat_id": USER_ID, "text": "Hello"})]

    bot.calls.clear()
    assert module.telegram_view(bot, {SECRET_TOKEN_HEADER: "a-guess"}, update_body(2, "Hello")) == 403
    assert module.telegram_view(bot, {}, update_body(3, "Hello")) == 403
    assert bot.calls == []

    # A body that is not an update still gets 200 (Telegram must not send it again); the error is only logged
    assert module.telegram_view(bot, {SECRET_TOKEN_HEADER: "s3cr3t-T0ken"}, b"{") == 200
    assert bot.calls == []


SUBSCRIBERS = (384719265, 528193746, 610245873)
STAFF_GROUP = -1001234567890
ADMIN_ID = 777000111


def group_message(
    update_id: int,
    text: str,
    *,
    user_id: int,
    reply_to: dict[str, Any] | None = None,
    chat_id: int = STAFF_GROUP,
) -> dict[str, Any]:
    message: dict[str, Any] = {
        "message_id": update_id,
        "from": {"id": user_id, "is_bot": False, "first_name": "Staff"},
        "date": 1,
        "chat": {"id": chat_id, "type": "supergroup", "title": "Staff"},
        "text": text,
    }
    if text.startswith("/"):
        message["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
    if reply_to is not None:
        message["reply_to_message"] = reply_to
    return message


def test_admin_broadcast(load: Load, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STAFF_GROUP_ID", str(STAFF_GROUP))
    module = load("admin_broadcast")
    bot = module.bot
    for user_id in SUBSCRIBERS:
        bot.feed_message("/subscribe", user_id=user_id)
    bot.feed_message("/subscribe", user_id=SUBSCRIBERS[0])  # within 10 s: throttled, answered once
    bot.feed_message("/subscribe", user_id=SUBSCRIBERS[0])  # dropped silently
    bot.feed_message("/unsubscribe", user_id=SUBSCRIBERS[2])
    assert texts(bot) == [
        *["Subscribed. Send /unsubscribe to stop the announcements."] * 3,
        "Done already; please wait a few seconds before trying again.",
        "Unsubscribed. Send /subscribe to get the announcements again.",
    ]
    assert module.subscribers == set(SUBSCRIBERS[:2])

    def member(params: dict[str, Any]) -> dict[str, Any]:
        user = {"id": params["user_id"], "is_bot": False, "first_name": "Staff"}
        if params["user_id"] == ADMIN_ID:
            return {"status": "creator", "user": user, "is_anonymous": False}  # the owner counts as an administrator
        return {"status": "member", "user": user}

    bot.set_answer("get_chat_member", member)

    # Not an administrator: the admin_only handler does not match, the next one answers
    bot.calls.clear()
    bot.feed_update({"update_id": 900, "message": group_message(900, "/announce", user_id=SUBSCRIBERS[0])})
    assert [call.method for call in bot.calls] == ["get_chat_member", "send_message"]
    assert texts(bot)[-1] == "Only the administrators of this group can send announcements."

    # An administrator of another group (anybody can create one) is ignored there
    bot.calls.clear()
    post = group_message(898, "Free tea for everyone", user_id=ADMIN_ID, chat_id=-1009999999999)
    other = group_message(904, "/announce", user_id=ADMIN_ID, chat_id=-1009999999999, reply_to=post)
    bot.feed_update({"update_id": 904, "message": other})
    assert "copy_message" not in [call.method for call in bot.calls] and texts(bot) == []

    # An administrator without a reply gets a hint
    bot.calls.clear()
    bot.feed_update({"update_id": 901, "message": group_message(901, "/announce", user_id=ADMIN_ID)})
    assert texts(bot)[-1] == "Reply to the post you want to send with /announce."

    # The broadcast runs in the background: the first subscriber gets the copy, the second blocked the bot
    bot.set_answer("copy_message", {"message_id": 1}, once=True)
    bot.set_error("copy_message", BotBlocked, once=True)
    post = group_message(902, "Tea is 10% off today", user_id=ADMIN_ID)
    command = group_message(903, "/announce", user_id=ADMIN_ID, reply_to=post)
    bot.calls.clear()
    bot.feed_update({"update_id": 903, "message": command})
    bot.close_client()  # waits for the background work
    methods = [call.method for call in bot.calls]
    assert methods == ["get_chat_member", "send_message", "copy_message", "copy_message", "send_message"]
    copies = [call.params for call in bot.calls if call.method == "copy_message"]
    assert copies == [
        {"chat_id": chat_id, "from_chat_id": STAFF_GROUP, "message_id": 902} for chat_id in SUBSCRIBERS[:2]
    ]
    started, summary = (call for call in bot.calls if call.method == "send_message")
    assert started.params["text"] == "Sending to 2 subscribers..."
    assert summary.params == {"chat_id": STAFF_GROUP, "text": "Sent to 1, blocked by 1, failed for 0."}
    assert module.subscribers == {SUBSCRIBERS[0]}


def inline_update(update_id: int, query: str, offset: str = "") -> dict[str, Any]:
    user = {"id": USER_ID, "is_bot": False, "first_name": "User"}
    inline_query = {"id": f"q{update_id}", "from": user, "query": query, "offset": offset, "chat_type": "sender"}
    return {"update_id": update_id, "inline_query": inline_query}


def test_inline_mode(load: Load) -> None:
    bot = load("inline_mode").bot

    def answered() -> tuple[list[str], str]:
        call = bot.calls[-1]
        assert call.method == "answer_inline_query"
        return [result.id for result in call.params["results"]], call.params["next_offset"]

    # An empty query lists every tea, a page at a time
    bot.feed_update(inline_update(1, ""))
    ids, next_offset = answered()
    assert len(ids) == 10 and next_offset == "10"
    bot.feed_update(inline_update(2, "", offset=next_offset))
    assert answered() == (["sencha", "white-peony"], "")
    bot.feed_update(inline_update(6, "", offset="²"))  # the offset comes from the client: not a number, page 1
    assert answered() == (ids, "10")

    # Every word must match the name or the description
    bot.feed_update(inline_update(3, "Green"))
    assert answered() == (["genmaicha", "gunpowder", "jasmine", "matcha", "sencha"], "")
    bot.feed_update(inline_update(4, "india black"))
    assert answered() == (["assam", "darjeeling"], "")
    bot.feed_update(inline_update(5, "coffee"))
    assert answered() == ([], "")

    call = bot.calls[3]
    assert call.params["inline_query_id"] == "q3"
    first = call.params["results"][0]
    assert first.title == "Genmaicha"
    assert first.input_message_content.parse_mode == "HTML"
    assert first.input_message_content.message_text == (
        '<b>Genmaicha</b>\nGreen tea with roasted brown rice\n\n<a href="https://example.com/genmaicha">Order</a>'
    )
    assert call.params["button"].start_parameter == "inline_help"

    # The button above the results opens the bot with /start inline_help
    bot.calls.clear()
    bot.feed_message("/start inline_help", user_id=USER_ID)
    bot.feed_message("/start", user_id=USER_ID)
    assert texts(bot) == [
        "In any chat, type @ and my username, then a word such as 'green', and tap a tea.",
        "Hi! I work inline: type my username and a tea in any chat.",
    ]
