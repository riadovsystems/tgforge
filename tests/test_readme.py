"""The README's bot and the topic pages' examples run against the real API (DEC-066, DEC-163).

The README's one ``python`` block, the complete bot, runs with ``BOT_TOKEN`` set, against a fake Bot API that sends it
``/start`` and then stops it. Every ``python`` block of the topic pages (``docs/pages/``, in the order of
:data:`codegen.docs.TOPIC_PAGES`, the README's sections before DEC-163) is executed in order in one namespace, like a
doctest session, with ``TOKEN``, ``CHAT_ID``, ``USER_ID`` and ``SECRET`` defined and ``tgforge.Bot`` /
``tgforge.AsyncBot`` replaced by subclasses over a fake Bot API (``httpx.MockTransport``, recorded answers).
``getUpdates`` answers one batch that reaches the pages' handlers; a sync bot then gets the second step of the pages'
dialog once the first step was answered (workers give no ordering otherwise), and the bot is stopped, so
``run_polling()`` returns; ``run_webhook`` only records its arguments (no port is bound). ``redis`` is replaced by an
in-memory stand-in (redis-py is not a dev dependency). The handlers of the "Conveniences" page, registered after polling
stopped, get their updates through ``bot.process_update``; an album is flushed by the bot's own timer (1 s). The
``test_*`` functions of the "Testing" page are called at the end, against ``MockBot`` / ``AsyncMockBot``. A wrong name,
parameter or filter in the docs fails here, and so does any error a handler logs.
"""

from __future__ import annotations

import ast
import asyncio
import inspect
import json
import logging
import re
import sys
import threading
import time
import types
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from codegen.docs import PAGES_DIR, TOPIC_PAGES
from conftest import RESPONSES, TOKEN

import tgforge
from tgforge import AsyncBot, Bot
from tgforge.types import Message, dec_hook

ROOT = Path(__file__).resolve().parents[1]
UPDATES = Path(__file__).parent / "fixtures" / "updates"
SECRET = "readme_secret"  # noqa: S105 (a fake secret)
CHAT_ID = 384719265
USER_ID = 384719265  # the author of the recorded private messages
ASK_ADDRESS = "Where should we deliver it?"
BLOCKED_ID = 610245873  # the subscriber of the pages' broadcast who blocked the bot
FILE_BYTES = b"\xff\xd8\xff-not-really-a-jpeg"
WAIT = 10.0  # seconds before waiting for the album gives up: a failure instead of a hang

ANSWERS = {
    "getMe": "get_me.json",
    "sendMessage": "send_message.json",
    "sendPhoto": "send_photo.json",
    "answerCallbackQuery": "true.json",
    "editMessageText": "edit_message_text_message.json",
    "getFile": "get_file.json",
}


PYTHON = re.compile(r"^```python\n(.*?)^```$", re.M | re.S)


def pages() -> dict[str, str]:
    """The topic pages that were the README's sections (DEC-163): file name → text, in reading order."""
    return {name: (ROOT / PAGES_DIR / name).read_text(encoding="utf-8") for name in TOPIC_PAGES}


def docs_text() -> str:
    return "\n".join(pages().values())


def page_blocks() -> list[tuple[str, str]]:
    """(page, code) of every ``python`` block of the topic pages, in order."""
    return [(name, block) for name, text in pages().items() for block in PYTHON.findall(text)]


def blocks() -> list[str]:
    return [block for _, block in page_blocks()]


def update(name: str, update_id: int, **message: Any) -> dict[str, Any]:
    data = json.loads((UPDATES / name).read_bytes())
    data["update_id"] = update_id
    if message:
        data["message"] = {**data["message"], **message}
    return data


def command(text: str) -> dict[str, Any]:
    return {"text": text, "entities": [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]}


BATCH = [
    update("message_private.json", 1, **command("/start")),
    update("message_private.json", 2, text="hello"),
    update("message_private.json", 3, text="where is order #17?"),
    update("message_private.json", 4, **command("/ban")),
    update("callback_query.json", 5),
    update("message_photo.json", 6),
    update("message_private.json", 7, **command("/order")),
]
DIALOG = [update("message_private.json", 8, text="221B Baker Street")]


class FakeTelegram:
    """One bot's Bot API: the batch on the first ``getUpdates``; on a sync bot the dialog's second step once the bot
    asked for the address; then ``stop_polling()`` and empty batches."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.polls = 0
        self.bot: Bot | AsyncBot | None = None
        self.asked = threading.Event()
        self.edits: list[dict[str, Any]] = []
        self.downloads: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "GET":  # bot.download: the file itself (the token is in the URL, never kept)
            self.downloads.append(request.url.path.rsplit("/", 2)[-2])
            return httpx.Response(200, content=FILE_BYTES)
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "getUpdates":
            self.polls += 1
            if self.polls == 1:
                return httpx.Response(200, json={"ok": True, "result": BATCH})
            if self.polls == 2 and isinstance(self.bot, Bot):  # the polling thread, not a handler's
                assert self.asked.wait(10), "the first step of the dialog was not answered"
                return httpx.Response(200, json={"ok": True, "result": DIALOG})
            assert self.bot is not None
            self.bot.stop_polling()
            return httpx.Response(200, json={"ok": True, "result": []})
        body = json.loads(request.content) if request.headers.get("content-type") == "application/json" else {}
        self.calls.append((method, body))
        if body.get("text") == ASK_ADDRESS:
            self.asked.set()
        if method == "sendMessage" and body["chat_id"] == BLOCKED_ID:
            return httpx.Response(403, content=(RESPONSES / "error_bot_blocked.json").read_bytes())
        if method == "editMessageText":
            if body in self.edits:  # the same text and keyboard again
                return httpx.Response(400, content=(RESPONSES / "error_message_not_modified.json").read_bytes())
            self.edits.append(body)
        return httpx.Response(200, content=(RESPONSES / ANSWERS[method]).read_bytes())

    def texts(self) -> set[str]:
        return {body["text"] for method, body in self.calls if method in ("sendMessage", "editMessageText")}

    def sent(self) -> list[dict[str, Any]]:
        return [body for method, body in self.calls if method == "sendMessage"]

    def wait_for(self, text: str) -> None:
        deadline = time.monotonic() + WAIT
        while text not in self.texts():
            assert time.monotonic() < deadline, f"{text!r} was not sent"
            time.sleep(0.01)


fakes: list[FakeTelegram] = []
webhooks: list[tuple[str, dict[str, Any]]] = []


class StandInRedis:
    """``redis.Redis`` for the pages: the commands the storage uses, in memory; nothing to connect to."""

    def __init__(self, **options: Any) -> None:
        self.options = options
        self.keys: dict[str, bytes] = {}

    def get(self, name: str) -> bytes | None:
        return self.keys.get(name)

    def set(self, name: str, value: bytes, px: int | None = None) -> bool:
        self.keys[name] = value
        return True

    def delete(self, *names: str) -> int:
        return sum(self.keys.pop(name, None) is not None for name in names)

    def execute_command(self, *args: Any, **options: Any) -> Any:
        raise NotImplementedError


class AsyncStandInRedis:
    """``redis.asyncio.Redis`` for the pages, over a :class:`StandInRedis`."""

    def __init__(self, **options: Any) -> None:
        self.sync = StandInRedis(**options)

    async def get(self, name: str) -> bytes | None:
        return self.sync.get(name)

    async def set(self, name: str, value: bytes, px: int | None = None) -> bool:
        return self.sync.set(name, value, px=px)

    async def delete(self, *names: str) -> int:
        return self.sync.delete(*names)

    async def execute_command(self, *args: Any, **options: Any) -> Any:
        raise NotImplementedError


def stand_in_redis(monkeypatch: pytest.MonkeyPatch) -> None:
    """``import redis`` / ``import redis.asyncio`` give the stand-ins while the pages run."""
    package = types.ModuleType("redis")
    package_asyncio = types.ModuleType("redis.asyncio")
    package.Redis = StandInRedis  # type: ignore[attr-defined]
    package_asyncio.Redis = AsyncStandInRedis  # type: ignore[attr-defined]
    package.asyncio = package_asyncio  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, "redis", package)
    monkeypatch.setitem(sys.modules, "redis.asyncio", package_asyncio)


class ReadmeBot(Bot):
    def __init__(self, token: str, **options: Any) -> None:
        fake = FakeTelegram()
        super().__init__(token, transport=httpx.MockTransport(fake), **options)
        fake.bot = self
        fakes.append(fake)

    def run_webhook(self, url: str, **options: Any) -> None:  # type: ignore[override]
        webhooks.append((url, options))


class ReadmeAsyncBot(AsyncBot):
    def __init__(self, token: str, **options: Any) -> None:
        fake = FakeTelegram()
        super().__init__(token, transport=httpx.MockTransport(fake), **options)
        fake.bot = self
        fakes.append(fake)


def test_readme_is_a_front_page() -> None:
    """The README is the front page (DEC-163): install, one complete bot, the links; under 200 lines, every other
    section on a page of the site."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert len(readme.splitlines()) < 200
    sections = re.findall(r"^## (.+)$", readme, re.M)
    assert sections == ["Why", "Install", "A complete bot", "What's in it", "Links", "License"]
    for words in ("pip install tgforge", "Python 3.11", 'pip install "tgforge[redis]"', "BOT_TOKEN"):
        assert words in readme, words
    [bot] = PYTHON.findall(readme)
    assert 'TOKEN = os.environ["BOT_TOKEN"]' in bot and "bot = Bot(TOKEN)" in bot
    assert bot.rstrip().endswith("bot.run_polling()")
    for name in TOPIC_PAGES:
        assert f"https://tgforge.riadov.app/{name.removesuffix('.md')}/" in readme, name


def test_readme_bot_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    """The README's complete bot, as a file run with ``BOT_TOKEN`` set: it answers ``/start`` and polling ends."""
    calls: list[tuple[str, dict[str, Any]]] = []
    bots: list[Bot] = []

    def telegram(request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "getUpdates":
            polls = sum(name == "getUpdates" for name, _ in calls)
            calls.append((method, {}))
            if polls == 0:
                return httpx.Response(200, json={"ok": True, "result": [BATCH[0]]})
            bots[0].stop_polling()
            return httpx.Response(200, json={"ok": True, "result": []})
        calls.append((method, json.loads(request.content)))
        return httpx.Response(200, content=(RESPONSES / ANSWERS[method]).read_bytes())

    class FrontPageBot(Bot):
        def __init__(self, token: str, **options: Any) -> None:
            assert token == TOKEN
            super().__init__(token, transport=httpx.MockTransport(telegram), **options)
            bots.append(self)

    monkeypatch.setenv("BOT_TOKEN", TOKEN)
    monkeypatch.setattr(tgforge, "Bot", FrontPageBot)
    [bot] = PYTHON.findall((ROOT / "README.md").read_text(encoding="utf-8"))
    exec(compile(bot, "README.md bot.py", "exec"), {"__name__": "__main__"})  # noqa: S102 (our own README)
    bots[0].close_client()
    sent = [body for method, body in calls if method == "sendMessage"]
    assert [body["text"] for body in sent] == ["Hi! I am a tgforge bot."]
    assert sent[0]["chat_id"] == CHAT_ID


def test_every_page_says_where_its_names_come_from() -> None:
    """Each topic page with examples says once where ``TOKEN`` and ``CHAT_ID`` come from (DEC-163)."""
    for name, text in pages().items():
        code = "\n".join(PYTHON.findall(text))
        prose = PYTHON.sub("", text)
        for value in ("TOKEN", "CHAT_ID"):
            if re.search(rf"\b{value}\b", code):
                assert prose.count(f"`{value}`, ") + prose.count(f"`{value}` and") >= 1, (name, value)
        if "TOKEN" in code:
            assert 'os.environ["BOT_TOKEN"]' in prose, name


def test_pages_have_the_guides_healthcheck() -> None:
    readme = (ROOT / PAGES_DIR / "handling-updates.md").read_text(encoding="utf-8")
    guide = (ROOT / "src" / "tgforge" / "AGENTS.md").read_text(encoding="utf-8")
    block = re.compile(r"^```yaml\n.*?^```$", re.M | re.S)
    assert block.findall(readme) == block.findall(guide)
    assert len(block.findall(readme)) == 1
    for words in ("bot.health()", "run_polling(health_port=8080)", 'health_host="0.0.0.0"', "Never publish"):
        assert words in readme, words


def test_readme_has_the_dispatcher_examples() -> None:
    code = "\n".join(blocks())
    for name in ("@bot.on_message(", "Router()", "@bot.middleware", "@bot.on_error", "run_polling(", "run_webhook("):
        assert name in code, name
    for name in ("text=", "regexp=", "commands=", "prefix=", "process_update(", "check_secret_token("):
        assert name in code, name


def test_readme_has_the_state_examples() -> None:
    code = "\n".join(blocks())
    for name in ("context: Context[Bot]", "context.user", "context.chat", "context.state =", "context.data["):
        assert name in code, name
    for name in ("state=", 'state="*"'):
        assert name in code, name
    for name in ("bot.state(", "bot.data[", "SqliteStorage(", "ttl=", "RedisStorage(", "AsyncRedisStorage("):
        assert name in code, name
    text = docs_text()
    for words in ('pip install "tgforge[redis]"', "Expiry is on by default", "takes no lock", "last write wins"):
        assert words in text, words
    for name in ("max_state_size=",):
        assert name in code, name
    for words in (  # the limits and Redis (DEC-179)
        "`state_ttl=`",
        "`StateTooLarge`",
        "A value given to the storage wins over the bot's, the bot's over the default",
        "`tgforge:<bot id>:<chat id>:<user id>`",
        "`maxmemory-policy noeviction`",
        "`~tgforge:*`",
    ):
        assert words in text, words
    assert "declaring `context` alone counts as using state" in text  # the AsyncBot lock rule (DEC-078, DEC-097)


def test_readme_names_handler_parameters_in_full() -> None:
    # DEC-081, DEC-121: message, callback_query, context; never msg, cb, query or ctx as a bare name or parameter
    # (attributes and keywords such as ``inline_query.query`` and ``query=`` are Bot API names and stay allowed)
    code = "\n".join(blocks())
    short = {"ctx", "msg", "cb", "query"}
    used = {
        node.id if isinstance(node, ast.Name) else node.arg
        for block in blocks()
        for node in ast.walk(ast.parse(block))
        if (isinstance(node, ast.Name) and node.id in short) or (isinstance(node, ast.arg) and node.arg in short)
    }
    assert used == set()
    assert "callback_query: CallbackQuery" in code


def test_readme_has_the_convenience_examples() -> None:
    code = "\n".join(blocks())
    for name in ("parse_mode=", "link_preview=", "disable_notification=", "rate_limit=True", 'parse_mode=""'):
        assert name in code, name
    for name in ("safe_edits=False", "auto_answer_callbacks=False", "collect_albums=False", "flood_retries=0"):
        assert name in code, name
    for name in ("split=True", "html.bold(", "html.join(", "html.link(", "inline_keyboard(", "reply_keyboard("):
        assert name in code, name
    for name in ("pagination(", "page_of(", "button(", 'fallback="send"', "context.album", "bot.download("):
        assert name in code, name
    for name in ("bot.run_in_background(", ".deep_link(", "start_payload", ".broadcast(", "throttle=", "on_throttled"):
        assert name in code, name
    text = docs_text()
    for words in (
        "needs a long-lived process",  # albums (DEC-109)
        "`broadcast_report`",  # the report of a stopped broadcast (DEC-113)
        "off by default",  # rate_limit is opt-in (DEC-101)
        "The limits are strict",  # and never above Telegram's
        "log a warning at start",  # throttle= without on_throttled (DEC-114)
        "never returned, logged or put in an exception",  # download keeps the token URL inside (DEC-091)
        "holds that lock to its end",  # AsyncBot, context and run_in_background (DEC-097)
    ):
        assert words in text, words


def test_readme_examples_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    monkeypatch.setattr(tgforge, "Bot", ReadmeBot)
    monkeypatch.setattr(tgforge, "AsyncBot", ReadmeAsyncBot)
    stand_in_redis(monkeypatch)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "receipt.png").write_bytes(b"\x89PNG\r\n\x1a\n-not-really-a-png")
    fakes.clear()
    webhooks.clear()
    caplog.set_level(logging.INFO)

    namespace: dict[str, Any] = {
        "TOKEN": TOKEN,
        "CHAT_ID": CHAT_ID,
        "USER_ID": USER_ID,
        "SECRET": SECRET,
        "__name__": "readme",
    }
    for index, (name, block) in enumerate(page_blocks()):
        exec(compile(block, f"{PAGES_DIR}/{name} block {index + 1}", "exec"), namespace)  # noqa: S102 (our own docs)
    # in the order the pages create the bots
    sync_calls, async_calls, sync_bot, shop_bot, redis_bot, async_redis_bot, async_bot, store_bot, plain_bot, news = (
        fakes
    )
    try:
        before_view = len(sync_bot.calls)
        view = namespace["telegram_view"]
        body = json.dumps(update("message_private.json", 9, text="hi")).encode()
        assert view({}, body) == 403
        assert view({"X-Telegram-Bot-Api-Secret-Token": "wrong"}, body) == 403
        assert view({"X-Telegram-Bot-Api-Secret-Token": SECRET}, body) == 200
        assert sync_bot.calls[before_view:] == [("sendMessage", {"chat_id": CHAT_ID, "text": "Hello!"})]

        bot = namespace["bot"]
        assert bot.state(user_id=USER_ID).get() is None  # the dialog finished
        assert bot.state(user_id=USER_ID).get_data() == {
            "discount": 10,
            "items": ["tea"],
            "address": "221B Baker Street",
        }
        assert bot.data == {"menu": ["tea", "coffee"]}
        run_conveniences(namespace, sync_bot)
        run_tests(namespace)
    finally:
        namespace["storage"].close()
        for fake in fakes:
            if isinstance(fake.bot, AsyncBot):
                asyncio.run(fake.bot.close_client())
            elif fake.bot is not None:
                fake.bot.close_client()

    errors = [record for record in caplog.records if record.levelno >= logging.WARNING]
    assert errors == []
    assert TOKEN not in caplog.text

    assert [method for method, _ in sync_calls.calls] == ["sendMessage", "sendPhoto"]
    assert [method for method, _ in async_calls.calls] == ["getMe", "sendMessage"]
    for idle in (sync_calls, async_calls, shop_bot, redis_bot, async_redis_bot, store_bot, plain_bot, news):
        assert idle.polls == 0
    for idle in (shop_bot, redis_bot, async_redis_bot, plain_bot):
        assert idle.calls == []
    assert {
        "Hi! Send me an order number, like #17.",
        "Hello!",
        "Order #17 is ready",
        "Order #17 confirmed",
        ASK_ADDRESS,
        "tea to 221B Baker Street, 10% off",
    } <= sync_bot.texts()
    assert ("answerCallbackQuery", {"callback_query_id": "1652148720394872133", "text": "Confirmed"}) in sync_bot.calls
    assert sync_bot.polls == 3
    assert async_bot.texts() == {"Hi!", "Nice photo"}
    assert webhooks == [("https://bot.example.com/telegram", {"port": 8080})]
    assert any("took" in record.getMessage() for record in caplog.records)  # the middleware ran
    assert any(f"from user {USER_ID} in chat {CHAT_ID}" in record.getMessage() for record in caplog.records)

    # Bot options: the defaults on every call that leaves them out, parse_mode="" winning
    assert store_bot.calls == [
        (
            "sendMessage",
            {
                "chat_id": CHAT_ID,
                "text": "<b>Tea</b> is back in stock: https://example.com/tea",
                "parse_mode": "HTML",
                "link_preview_options": {"is_disabled": True},
                "disable_notification": True,
            },
        ),
        (
            "sendMessage",
            {
                "chat_id": CHAT_ID,
                "text": "Write <b> for bold",
                "parse_mode": "",
                "link_preview_options": {"is_disabled": True},
                "disable_notification": True,
            },
        ),
    ]
    # On AsyncBot: a deep link, then a broadcast in the background with the bot defaults
    news_text = (
        '<b>Evening news</b>\nTea is 10% off. <a href="https://t.me/order_desk_bot?start=news">Tell a friend</a>'
    )
    news_body = {"text": news_text, "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}}
    assert news.calls == [("getMe", {})] + [
        ("sendMessage", {"chat_id": chat_id, **news_body}) for chat_id in (384719265, 528193746, BLOCKED_ID)
    ]
    assert any("evening news: 2 sent, 1 blocked" in record.getMessage() for record in caplog.records)


def test_readme_has_the_testing_examples() -> None:
    code = "\n".join(blocks())
    names = (".feed_message(", ".feed_callback_query(", ".flush_albums(", "bot.calls", ".set_error(", ".set_file(")
    for name in ("MockBot()", "AsyncMockBot()", *names):
        assert name in code, name


def run_tests(namespace: dict[str, Any]) -> None:
    """Runs the ``test_*`` functions of the "Testing" page (``async def`` ones in their own loop)."""
    tests = {name: value for name, value in namespace.items() if name.startswith("test_") and callable(value)}
    assert sorted(tests) == [
        "test_blocked_user",
        "test_cancel_button",
        "test_document_size",
        "test_order_dialog",
        "test_receipt_album",
    ]
    for test in tests.values():
        result = test()
        if inspect.iscoroutine(result):
            asyncio.run(result)


def message_update(update_id: int, text: str) -> dict[str, Any]:
    return update("message_private.json", update_id, message_id=600 + update_id, **command(text))


def run_conveniences(namespace: dict[str, Any], fake: FakeTelegram) -> None:
    """Drives the handlers of the "Conveniences" page through ``bot.process_update`` and checks what the
    module-level examples sent."""
    bot = namespace["bot"]
    sent = fake.sent()

    # HTML: escaped plain text, nested helpers
    receipt = '<b>Order #17</b> for Taras &lt;the tea lover&gt;\n<a href="https://example.com/17">Track it</a>'
    assert {"chat_id": CHAT_ID, "text": receipt, "parse_mode": "HTML"} in sent

    # Broadcasts: one send per subscriber, the blocked one in the report
    assert [body["chat_id"] for body in sent if body["text"] == "Tea is 10% off today"] == [
        384719265,
        528193746,
        BLOCKED_ID,
    ]
    report = namespace["report"]
    assert (report.sent, report.blocked, report.failed) == ([384719265, 528193746], [BLOCKED_ID], [])

    # Long texts: two parts, the reply on the first, HTML on both
    start = len(fake.calls)
    bot.process_update(message_update(20, "/terms"))
    parts = fake.sent()[len(sent) :]
    sent = fake.sent()
    assert len(parts) == 2
    assert all(part["parse_mode"] == "HTML" and len(part["text"]) <= 4096 for part in parts)
    assert parts[0]["reply_parameters"] == {"message_id": 620}
    assert "reply_parameters" not in parts[1]
    assert parts[0]["text"].startswith("<b>1.</b> Goods are delivered")

    # Keyboards and pagination
    bot.process_update(message_update(21, "/catalog"))
    catalog = fake.sent()[-1]
    rows = catalog["reply_markup"]["inline_keyboard"]
    assert rows[0] == [{"text": "Tea #1", "callback_data": "tea:Tea #1"}]
    assert rows[-1] == [
        {"text": "1/5", "callback_data": "catalog:1"},
        {"text": "›", "callback_data": "catalog:2"},
        {"text": "»", "callback_data": "catalog:5"},
    ]
    bot.process_update(message_update(22, "/delivery"))
    assert fake.sent()[-1]["reply_markup"] == {
        "keyboard": [[{"text": "Today"}, {"text": "Tomorrow"}], [{"text": "Pick a date"}]],
        "resize_keyboard": True,
    }

    # Callback queries: page 2 twice, the second edit "not modified" and ignored; each query answered empty
    for update_id in (23, 24):
        query = update("callback_query.json", update_id)
        query["callback_query"]["data"] = "catalog:2"
        bot.process_update(query)
    calls = fake.calls[start:]
    edits = [body for method, body in calls if method == "editMessageText"]
    assert len(edits) == 2 and edits[0] == edits[1]
    assert edits[0]["text"] == "Catalog, page 2"
    assert [body for method, body in calls if method == "answerCallbackQuery"] == [
        {"callback_query_id": "1652148720394872133"}
    ] * 2

    # Deep links
    bot.process_update(message_update(25, "/invite"))
    assert fake.sent()[-1]["text"] == f"Send this link to a friend: https://t.me/order_desk_bot?start=ref_{CHAT_ID}"
    referrer = namespace["referrer"]
    from_link = msgspec.convert(message_update(26, f"/start ref_{CHAT_ID}")["message"], Message, dec_hook=dec_hook)
    plain = msgspec.convert(message_update(27, "/start")["message"], Message, dec_hook=dec_hook)
    assert (referrer(from_link), referrer(plain)) == (CHAT_ID, None)

    # Throttling: the second /report inside 30 s goes to on_throttled
    bot.process_update(message_update(28, "/report"))
    bot.process_update(message_update(29, "/report"))
    assert [body["text"] for body in fake.sent()[-2:]] == [
        "Today: 3 orders, 2 delivered",
        "One report per 30 seconds, please",
    ]

    # Albums, downloads and background work: two photos sent together, one handler call, saved in the background
    for update_id, (message_id, unique_id) in enumerate([(701, "AQADalbum1"), (702, "AQADalbum2")], start=30):
        part = update("message_photo.json", update_id, message_id=message_id, media_group_id="13919837461")
        part["message"]["photo"][-1]["file_unique_id"] = unique_id
        bot.process_update(part)
    fake.wait_for("Saved 2 photos")
    assert "Saving 2 photos" in fake.texts()
    assert sorted(path.name for path in Path("photos").iterdir()) == ["AQADalbum1.jpg", "AQADalbum2.jpg"]
    assert (Path("photos") / "AQADalbum1.jpg").read_bytes() == FILE_BYTES
    assert fake.downloads == ["photos", "photos"]  # the file path's folder; the URL itself is not kept
