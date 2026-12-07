"""The README examples run against the real API (stage 5 and stage 6 closure, DEC-066).

Every ``python`` block of ``README.md`` is executed in order in one namespace, like a doctest session, with ``TOKEN``,
``CHAT_ID``, ``USER_ID`` and ``SECRET`` defined and ``tgforge.Bot`` / ``tgforge.AsyncBot`` replaced by subclasses over
a fake Bot API (``httpx.MockTransport``, recorded answers). ``getUpdates`` answers one batch that reaches the README's
handlers; a sync bot then gets the second step of the README's dialog once the first step was answered (workers give
no ordering otherwise), and the bot is stopped, so ``run_polling()`` returns; ``run_webhook`` only records its
arguments (no port is bound). ``redis`` is replaced by an in-memory stand-in (redis-py is not a dev dependency). A
wrong name, parameter or filter in the README fails here, and so does any error a handler logs.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import sys
import threading
import types
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN

import tgforge
from tgforge import AsyncBot, Bot

ROOT = Path(__file__).resolve().parents[1]
UPDATES = Path(__file__).parent / "fixtures" / "updates"
SECRET = "readme_secret"  # noqa: S105 (a fake secret)
CHAT_ID = 384719265
USER_ID = 384719265  # the author of the recorded private messages
ASK_ADDRESS = "Where should we deliver it?"

ANSWERS = {
    "getMe": "get_me.json",
    "sendMessage": "send_message.json",
    "sendPhoto": "send_photo.json",
    "answerCallbackQuery": "true.json",
    "editMessageText": "edit_message_text_message.json",
}


def blocks() -> list[str]:
    return re.findall(r"^```python\n(.*?)^```$", (ROOT / "README.md").read_text(encoding="utf-8"), re.M | re.S)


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

    def __call__(self, request: httpx.Request) -> httpx.Response:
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
        return httpx.Response(200, content=(RESPONSES / ANSWERS[method]).read_bytes())

    def texts(self) -> set[str]:
        return {body["text"] for method, body in self.calls if method in ("sendMessage", "editMessageText")}


fakes: list[FakeTelegram] = []
webhooks: list[tuple[str, dict[str, Any]]] = []


class StandInRedis:
    """``redis.Redis`` for the README: the commands the storage uses, in memory; nothing to connect to."""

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
    """``redis.asyncio.Redis`` for the README, over a :class:`StandInRedis`."""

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
    """``import redis`` / ``import redis.asyncio`` give the stand-ins while the README runs."""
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


def test_readme_has_the_dispatcher_examples() -> None:
    code = "\n".join(blocks())
    for name in ("@bot.on_message(", "Router()", "@bot.middleware", "@bot.on_error", "run_polling(", "run_webhook("):
        assert name in code, name
    for name in ("text=", "regexp=", "commands=", "prefix=", "process_update(", "check_secret_token("):
        assert name in code, name


def test_readme_has_the_state_examples() -> None:
    code = "\n".join(blocks())
    for name in ("ctx: Context[Bot]", "ctx.user", "ctx.chat", "ctx.state =", "ctx.data[", "state=", 'state="*"'):
        assert name in code, name
    for name in ("bot.state(", "bot.data[", "SqliteStorage(", "ttl=", "RedisStorage(", "AsyncRedisStorage("):
        assert name in code, name
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for words in ('pip install "tgforge[redis]"', "Expiry is off by default", "takes no lock", "last write wins"):
        assert words in text, words
    assert "declaring `ctx` alone counts as using state" in text  # the AsyncBot lock rule (DEC-078)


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
    for index, block in enumerate(blocks()):
        exec(compile(block, f"README.md block {index + 1}", "exec"), namespace)  # noqa: S102 (our own README)
    try:
        view = namespace["telegram_view"]
        body = json.dumps(update("message_private.json", 9, text="hi")).encode()
        assert view({}, body) == 403
        assert view({"X-Telegram-Bot-Api-Secret-Token": "wrong"}, body) == 403
        assert view({"X-Telegram-Bot-Api-Secret-Token": SECRET}, body) == 200

        bot = namespace["bot"]
        assert bot.state(user_id=USER_ID).get() is None  # the dialog finished
        assert bot.state(user_id=USER_ID).get_data() == {
            "discount": 10,
            "items": ["tea"],
            "address": "221B Baker Street",
        }
        assert bot.data == {"menu": ["tea", "coffee"]}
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

    # in the order the README creates the bots
    sync_calls, async_calls, sync_bot, shop_bot, redis_bot, async_redis_bot, async_bot = fakes
    assert [method for method, _ in sync_calls.calls] == ["sendMessage", "sendPhoto"]
    assert [method for method, _ in async_calls.calls] == ["getMe", "sendMessage"]
    for idle in (sync_calls, async_calls, shop_bot, redis_bot, async_redis_bot):
        assert idle.polls == 0
    for idle in (shop_bot, redis_bot, async_redis_bot):
        assert idle.calls == []
    assert sync_bot.texts() == {
        "Hi! Send me an order number, like #17.",
        "Hello!",
        "Order #17 is ready",
        "Order #17 confirmed",
        ASK_ADDRESS,
        "tea to 221B Baker Street, 10% off",
    }
    assert ("answerCallbackQuery", {"callback_query_id": "1652148720394872133", "text": "Confirmed"}) in sync_bot.calls
    assert sync_bot.polls == 3
    assert [body["text"] for method, body in sync_bot.calls if method == "sendMessage"][-1] == "Hello!"  # the view
    assert async_bot.texts() == {"Hi!", "Nice photo"}
    assert webhooks == [("https://bot.example.com/telegram", {"port": 8080})]
    assert any("took" in record.getMessage() for record in caplog.records)  # the middleware ran
    assert any(f"from user {USER_ID} in chat {CHAT_ID}" in record.getMessage() for record in caplog.records)
