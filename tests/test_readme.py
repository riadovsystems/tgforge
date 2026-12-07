"""The README examples run against the real API (stage 5 closure).

Every ``python`` block of ``README.md`` is executed in order in one namespace, like a doctest session, with ``TOKEN``,
``CHAT_ID`` and ``SECRET`` defined and ``tgforge.Bot`` / ``tgforge.AsyncBot`` replaced by subclasses over a fake Bot
API (``httpx.MockTransport``, recorded answers). ``getUpdates`` answers one batch that reaches the README's handlers,
then stops the bot, so ``run_polling()`` returns; ``run_webhook`` only records its arguments (no port is bound). A
wrong name, parameter or filter in the README fails here, and so does any error a handler logs.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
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
]


class FakeTelegram:
    """One bot's Bot API: the batch on the first ``getUpdates``, then ``stop_polling()`` and empty batches."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.polls = 0
        self.bot: Bot | AsyncBot | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "getUpdates":
            self.polls += 1
            if self.polls == 1:
                return httpx.Response(200, json={"ok": True, "result": BATCH})
            assert self.bot is not None
            self.bot.stop_polling()
            return httpx.Response(200, json={"ok": True, "result": []})
        body = json.loads(request.content) if request.headers.get("content-type") == "application/json" else {}
        self.calls.append((method, body))
        return httpx.Response(200, content=(RESPONSES / ANSWERS[method]).read_bytes())

    def texts(self) -> set[str]:
        return {body["text"] for method, body in self.calls if method in ("sendMessage", "editMessageText")}


fakes: list[FakeTelegram] = []
webhooks: list[tuple[str, dict[str, Any]]] = []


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


def test_readme_examples_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    monkeypatch.setattr(tgforge, "Bot", ReadmeBot)
    monkeypatch.setattr(tgforge, "AsyncBot", ReadmeAsyncBot)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "receipt.png").write_bytes(b"\x89PNG\r\n\x1a\n-not-really-a-png")
    fakes.clear()
    webhooks.clear()
    caplog.set_level(logging.INFO)

    namespace: dict[str, Any] = {"TOKEN": TOKEN, "CHAT_ID": CHAT_ID, "SECRET": SECRET, "__name__": "readme"}
    for index, block in enumerate(blocks()):
        exec(compile(block, f"README.md block {index + 1}", "exec"), namespace)  # noqa: S102 (our own README)
    try:
        view = namespace["telegram_view"]
        body = json.dumps(update("message_private.json", 7, text="hi")).encode()
        assert view({}, body) == 403
        assert view({"X-Telegram-Bot-Api-Secret-Token": "wrong"}, body) == 403
        assert view({"X-Telegram-Bot-Api-Secret-Token": SECRET}, body) == 200
    finally:
        namespace["bot"].close_client()
        for fake in fakes:
            if isinstance(fake.bot, AsyncBot):
                asyncio.run(fake.bot.close_client())

    errors = [record for record in caplog.records if record.levelno >= logging.WARNING]
    assert errors == []
    assert TOKEN not in caplog.text

    sync_calls, async_calls, sync_bot, async_bot = fakes  # in the order the README creates the bots
    assert [method for method, _ in sync_calls.calls] == ["sendMessage", "sendPhoto"]
    assert [method for method, _ in async_calls.calls] == ["getMe", "sendMessage"]
    assert sync_calls.polls == async_calls.polls == 0
    assert sync_bot.texts() == {
        "Hi! Send me an order number, like #17.",
        "Hello!",
        "Order #17 is ready",
        "Order #17 confirmed",
    }
    assert ("answerCallbackQuery", {"callback_query_id": "1652148720394872133", "text": "Confirmed"}) in sync_bot.calls
    assert sync_bot.polls == 2
    assert [body["text"] for method, body in sync_bot.calls if method == "sendMessage"][-1] == "Hello!"  # the view
    assert async_bot.texts() == {"Hi!", "Nice photo"}
    assert webhooks == [("https://bot.example.com/telegram", {"port": 8080})]
    assert any("took" in record.getMessage() for record in caplog.records)  # the middleware ran
