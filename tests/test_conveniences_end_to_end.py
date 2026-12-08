"""Stage 7 closure: the conveniences together, through the public surface only (DEC-033).

``Bot`` and ``AsyncBot`` with defaults (``parse_mode="HTML"``, ``link_preview=False``) run ``run_polling`` over a fake
Bot API: one scripted ``getUpdates`` batch brings ``/catalog`` (a keyboard with pagination), a press of a page button
(an edit Telegram answers "message is not modified", ignored by the safe edit, and the query answered automatically),
the two parts of an album (one handler call with ``context.album``) and ``/terms`` (a long reply split into two
messages); the next ``getUpdates`` stops the bot.
"""

from __future__ import annotations

import asyncio
import json
import threading
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN

from tgforge import AsyncBot, Bot
from tgforge.context import Context
from tgforge.types import CallbackQuery, InlineKeyboardMarkup, Message
from tgforge.utils import html
from tgforge.utils.keyboards import button, inline_keyboard, pagination

UPDATES = Path(__file__).parent / "fixtures" / "updates"
QUERY_ID = "1652148720394872133"  # callback_query.json
QUERY_MESSAGE_ID = 5830
PAGE_TEXT = "Order #42: 2 items, 18.50 EUR"  # the text the query's message already has
TERMS = "\n\n".join(f"<b>{n}.</b> " + "Goods are delivered within two days of the order. " * 12 for n in range(1, 11))


def message(update_id: int, text: str) -> dict[str, Any]:
    data = json.loads((UPDATES / "message_private.json").read_bytes())
    entities = [{"type": "bot_command", "offset": 0, "length": len(text)}]
    data["message"] = {**data["message"], "message_id": 500 + update_id, "text": text, "entities": entities}
    return {**data, "update_id": update_id}


def page_button(update_id: int) -> dict[str, Any]:
    data = json.loads((UPDATES / "callback_query.json").read_bytes())
    data["callback_query"]["data"] = "page:2"
    return {**data, "update_id": update_id}


def album_part(update_id: int, message_id: int) -> dict[str, Any]:
    data = json.loads((UPDATES / "message_photo.json").read_bytes())
    data["message"] = {**data["message"], "message_id": message_id, "media_group_id": "13919837461"}
    return {**data, "update_id": update_id}


BATCH = [message(1, "/catalog"), page_button(2), album_part(3, 801), album_part(4, 802), message(5, "/terms")]


class FakeTelegram:
    """``getUpdates``: the batch, then ``stop_polling()`` and empty batches (the shutdown's confirming
    ``getUpdates(limit=1)`` kept apart); ``editMessageText``: "message is not modified"; the rest succeeds."""

    def __init__(self) -> None:
        self.batches = [BATCH]
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.confirmations: list[dict[str, Any]] = []
        self.lock = threading.Lock()
        self.bot: Bot | AsyncBot | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        body = json.loads(request.content) if request.content else {}
        if method == "getUpdates":
            if body.get("limit") == 1:
                self.confirmations.append(body)
                return httpx.Response(200, json={"ok": True, "result": []})
            if self.batches:
                return httpx.Response(200, json={"ok": True, "result": self.batches.pop(0)})
            assert self.bot is not None
            self.bot.stop_polling()
            return httpx.Response(200, json={"ok": True, "result": []})
        with self.lock:
            self.calls.append((method, body))
        if method == "editMessageText":
            return httpx.Response(400, content=(RESPONSES / "error_message_not_modified.json").read_bytes())
        if method == "sendMessage":
            return httpx.Response(200, content=(RESPONSES / "send_message.json").read_bytes())
        if method == "getMe":
            return httpx.Response(200, content=(RESPONSES / "get_me.json").read_bytes())
        assert method == "answerCallbackQuery", method
        return httpx.Response(200, json={"ok": True, "result": True})

    def sent(self) -> list[dict[str, Any]]:
        return [body for method, body in self.calls if method == "sendMessage"]


def catalog(page: int) -> InlineKeyboardMarkup:
    rows = [[button(f"Tea #{page}.{n}", data=f"tea:{page}.{n}")] for n in (1, 2)]
    return inline_keyboard([*rows, pagination(page, 3, prefix="page:")])


def sync_bot(fake: FakeTelegram, errors: list[Exception]) -> Bot:
    bot = Bot(TOKEN, transport=httpx.MockTransport(fake), parse_mode="HTML", link_preview=False)

    @bot.on_message(commands="catalog")
    def show_catalog(message: Message) -> None:
        bot.reply_to(message, html.join([html.bold("Catalog"), ", page 1"]), reply_markup=catalog(1))

    @bot.on_callback_query(prefix="page:")
    def turn_page(callback_query: CallbackQuery) -> None:
        page = int(str(callback_query.data).removeprefix("page:"))
        assert callback_query.message is not None
        bot.edit_text(callback_query.message, text=PAGE_TEXT, reply_markup=catalog(page))

    @bot.on_message(content="photo")
    def photos(message: Message, context: Context[Bot]) -> None:
        assert context.album is not None
        bot.reply_to(message, f"{len(context.album)} photos: {[part.message_id for part in context.album]}")

    @bot.on_message(commands="terms")
    def terms(message: Message) -> None:
        parts = bot.reply_to(message, TERMS, split=True)
        assert len(parts) == 2

    @bot.on_error
    def on_error(error: Exception, update: Any) -> None:
        errors.append(error)

    fake.bot = bot
    return bot


def async_bot(fake: FakeTelegram, errors: list[Exception]) -> AsyncBot:
    bot = AsyncBot(TOKEN, transport=httpx.MockTransport(fake), parse_mode="HTML", link_preview=False)

    @bot.on_message(commands="catalog")
    async def show_catalog(message: Message) -> None:
        await bot.reply_to(message, html.join([html.bold("Catalog"), ", page 1"]), reply_markup=catalog(1))

    @bot.on_callback_query(prefix="page:")
    async def turn_page(callback_query: CallbackQuery) -> None:
        page = int(str(callback_query.data).removeprefix("page:"))
        assert callback_query.message is not None
        await bot.edit_text(callback_query.message, text=PAGE_TEXT, reply_markup=catalog(page))

    @bot.on_message(content="photo")
    async def photos(message: Message, context: Context[AsyncBot]) -> None:
        assert context.album is not None
        await bot.reply_to(message, f"{len(context.album)} photos: {[part.message_id for part in context.album]}")

    @bot.on_message(commands="terms")
    async def terms(message: Message) -> None:
        parts = await bot.reply_to(message, TERMS, split=True)
        assert len(parts) == 2

    @bot.on_error
    async def on_error(error: Exception, update: Any) -> None:
        errors.append(error)

    fake.bot = bot
    return bot


def check(fake: FakeTelegram, errors: list[Exception]) -> None:
    assert errors == []
    preview_off = {"is_disabled": True}
    sent = fake.sent()
    for body in sent:  # the bot defaults on every message
        assert body["parse_mode"] == "HTML"
        assert body["link_preview_options"] == preview_off

    # a keyboard with pagination
    (catalog_reply,) = [body for body in sent if body["text"] == "<b>Catalog</b>, page 1"]
    assert catalog_reply["reply_parameters"] == {"message_id": 501}
    assert catalog_reply["reply_markup"]["inline_keyboard"] == [
        [{"text": "Tea #1.1", "callback_data": "tea:1.1"}],
        [{"text": "Tea #1.2", "callback_data": "tea:1.2"}],
        [
            {"text": "1/3", "callback_data": "page:1"},
            {"text": "›", "callback_data": "page:2"},
            {"text": "»", "callback_data": "page:3"},
        ],
    ]

    # a safe edit ("not modified" ignored) and the query answered after the handler
    edits = [body for method, body in fake.calls if method == "editMessageText"]
    assert len(edits) == 1
    assert edits[0]["chat_id"] == 384719265
    assert edits[0]["message_id"] == QUERY_MESSAGE_ID
    assert edits[0]["text"] == PAGE_TEXT
    assert edits[0]["parse_mode"] == "HTML"
    assert edits[0]["reply_markup"]["inline_keyboard"][-1][0] == {"text": "«", "callback_data": "page:1"}
    assert [body for method, body in fake.calls if method == "answerCallbackQuery"] == [{"callback_query_id": QUERY_ID}]

    # an album: one handler call with both parts, replying to the first
    (album_reply,) = [body for body in sent if body["text"].endswith("photos: [801, 802]")]
    assert album_reply["text"] == "2 photos: [801, 802]"
    assert album_reply["reply_parameters"] == {"message_id": 801}

    # a split reply: two parts, the reply on the first, each within Telegram's limit
    parts = [body for body in sent if "Goods are delivered" in body["text"]]
    assert len(parts) == 2
    assert parts[0]["reply_parameters"] == {"message_id": 505}
    assert "reply_parameters" not in parts[1]
    assert all(len(part["text"]) <= 4096 for part in parts)
    assert len(sent) == 4


@pytest.mark.parametrize("workers", [1, 2])
def test_bot_conveniences_end_to_end(workers: int) -> None:
    fake = FakeTelegram()
    errors: list[Exception] = []
    bot = sync_bot(fake, errors)
    with bot:
        bot.run_polling(workers=workers)
    check(fake, errors)


@pytest.mark.parametrize("workers", [1, 2])
def test_async_bot_conveniences_end_to_end(workers: int) -> None:
    fake = FakeTelegram()
    errors: list[Exception] = []

    async def main() -> None:
        bot = async_bot(fake, errors)
        async with bot:
            await bot.run_polling(workers=workers)

    asyncio.run(main())
    check(fake, errors)
