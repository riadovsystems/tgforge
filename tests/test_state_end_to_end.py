"""Stage 6 closure: a dialog that survives a restart, through the public surface only (DEC-033).

A two-step dialog (``/order``, then the address) on ``Bot`` and on ``AsyncBot``, run by ``run_polling`` over a fake
Bot API (scripted ``getUpdates`` answers, recorded answers for every other method) with a ``SqliteStorage`` in
``tmp_path``. The first bot gets ``/order`` and is stopped before the address arrives; a new bot with a new storage on
the same file gets the address and finishes the dialog from the stored state and data.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN

from tgforge import AsyncBot, Bot
from tgforge.context import Context
from tgforge.state import SqliteStorage
from tgforge.types import Message

UPDATES = Path(__file__).parent / "fixtures" / "updates"
MESSAGE: dict[str, Any] = json.loads((UPDATES / "message_private.json").read_bytes())["message"]
USER_ID = MESSAGE["from"]["id"]
CHAT_ID = MESSAGE["chat"]["id"]

ASK = "Where should we deliver it?"
NOT_STARTED = "Send /order first"


def message(update_id: int, text: str) -> dict[str, Any]:
    payload = {**MESSAGE, "message_id": 500 + update_id, "text": text}
    if text.startswith("/"):
        payload["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
    return {"update_id": update_id, "message": payload}


class FakeTelegram:
    """``getUpdates`` answers the scripted batches, then stops the bot and answers an empty batch; the shutdown's
    confirming ``getUpdates(limit=1)`` is kept apart. ``sendMessage`` gets its recorded answer and is kept."""

    def __init__(self, *batches: list[dict[str, Any]]) -> None:
        self.batches = list(batches)
        self.polls: list[dict[str, Any]] = []
        self.confirmations: list[dict[str, Any]] = []
        self.sent: list[str] = []
        self.bot: Bot | AsyncBot | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        body = json.loads(request.content) if request.content else {}
        if method == "getUpdates":
            if body.get("limit") == 1:
                self.confirmations.append(body)
                return httpx.Response(200, json={"ok": True, "result": []})
            self.polls.append(body)
            if self.batches:
                return httpx.Response(200, json={"ok": True, "result": self.batches.pop(0)})
            assert self.bot is not None
            self.bot.stop_polling()
            return httpx.Response(200, json={"ok": True, "result": []})
        if method == "getMe":
            return httpx.Response(200, content=(RESPONSES / "get_me.json").read_bytes())
        assert method == "sendMessage", method
        assert body["chat_id"] == CHAT_ID
        self.sent.append(body["text"])
        return httpx.Response(200, content=(RESPONSES / "send_message.json").read_bytes())


def sync_bot(fake: FakeTelegram, storage: SqliteStorage) -> Bot:
    bot = Bot(TOKEN, transport=httpx.MockTransport(fake), storage=storage)

    @bot.on_message(commands="order")
    def new_order(message: Message, ctx: Context[Bot]) -> None:
        ctx.state = "address"
        ctx.data["items"] = ["tea"]
        bot.reply_to(message, ASK)

    @bot.on_message(state="address", content="text")
    def address(message: Message, ctx: Context[Bot]) -> None:
        ctx.data["address"] = message.text
        ctx.state = None
        bot.reply_to(message, f"{', '.join(ctx.data['items'])} to {message.text}")

    @bot.on_message(state="", content="text")
    def not_started(message: Message) -> None:
        bot.reply_to(message, NOT_STARTED)

    return bot


def async_bot(fake: FakeTelegram, storage: SqliteStorage) -> AsyncBot:
    bot = AsyncBot(TOKEN, transport=httpx.MockTransport(fake), storage=storage)

    @bot.on_message(commands="order")
    async def new_order(message: Message, ctx: Context[AsyncBot]) -> None:
        ctx.state = "address"
        ctx.data["items"] = ["tea"]
        await bot.reply_to(message, ASK)

    @bot.on_message(state="address", content="text")
    async def address(message: Message, ctx: Context[AsyncBot]) -> None:
        ctx.data["address"] = message.text
        ctx.state = None
        await bot.reply_to(message, f"{', '.join(ctx.data['items'])} to {message.text}")

    @bot.on_message(state="", content="text")
    async def not_started(message: Message) -> None:
        await bot.reply_to(message, NOT_STARTED)

    return bot


def run(bot_class: type[Bot] | type[AsyncBot], path: Path, *batches: list[dict[str, Any]]) -> FakeTelegram:
    """One bot process: a new storage on ``path``, ``run_polling`` until the batches are used up, then closed."""
    fake = FakeTelegram(*batches)
    with SqliteStorage(path) as storage:
        if bot_class is AsyncBot:

            async def main() -> None:
                bot = async_bot(fake, storage)
                fake.bot = bot
                async with bot:
                    await bot.run_polling()

            asyncio.run(main())
        else:
            bot = sync_bot(fake, storage)
            fake.bot = bot
            with bot:
                bot.run_polling()
    return fake


def stored(path: Path) -> tuple[str | None, dict[str, Any]]:
    """The user's state and data as another bot on the file sees them."""
    transport = httpx.MockTransport(FakeTelegram())
    with SqliteStorage(path) as storage, Bot(TOKEN, transport=transport, storage=storage) as bot:
        state = bot.state(user_id=USER_ID)
        return state.get(), state.get_data()


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot], ids=["Bot", "AsyncBot"])
def test_a_dialog_continues_after_a_restart(bot_class: type[Bot] | type[AsyncBot], tmp_path: Path) -> None:
    path = tmp_path / "state.sqlite3"

    first = run(bot_class, path, [message(1, "/order")])
    assert first.sent == [ASK]
    assert [poll.get("offset") for poll in first.polls] == [None, 2]  # /order is confirmed before the stop

    assert stored(path) == ("address", {"items": ["tea"]})  # stopped mid-dialog: the step and the data are in the file

    second = run(bot_class, path, [message(2, "221B Baker Street")])
    assert second.sent == ["tea to 221B Baker Street"]  # not NOT_STARTED: the new bot read the stored step

    third = run(bot_class, path, [message(3, "and again?")])
    assert third.sent == [NOT_STARTED]  # the dialog was finished, and that was saved too
    assert stored(path) == (None, {"items": ["tea"], "address": "221B Baker Street"})
