"""Offline end-to-end test through the public surface only (DEC-033): a message with an inline keyboard and a photo
upload, with ``with Bot(...)`` and ``async with AsyncBot(...)`` over the fake HTTP layer."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import httpx
from conftest import RESPONSES, TOKEN, FakeUpload

from tgforge import AsyncBot, Bot, InputFile
from tgforge.errors import ChatNotFound
from tgforge.types import InlineKeyboardButton, InlineKeyboardMarkup, Message

PHOTO = b"\x89PNG\r\n\x1a\n-not-really-a-png"

KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="Track", url="https://example.com/orders/17"),
            InlineKeyboardButton(text="Repeat", callback_data="order:17:repeat"),
        ]
    ]
)


class FakeTelegram:
    """Answers each method with its recorded JSON (``send_message.json``, ``send_photo.json``) and keeps requests."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        method = request.url.path.rsplit("/", 1)[-1]
        if method == "sendMessage" and json.loads(request.content)["chat_id"] == -1:
            body = (RESPONSES / "error_chat_not_found.json").read_bytes()
            return httpx.Response(400, content=body, headers={"Content-Type": "application/json"})
        answer = {"sendMessage": "send_message.json", "sendPhoto": "send_photo.json"}[method]
        body = (RESPONSES / answer).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})


def _check(fake: FakeTelegram, sent: Message, photo: Message, error: ChatNotFound | None) -> None:
    assert [r.url.path for r in fake.requests] == [
        f"/bot{TOKEN}/sendMessage",
        f"/bot{TOKEN}/sendPhoto",
        f"/bot{TOKEN}/sendMessage",
    ]
    assert json.loads(fake.requests[0].content) == {
        "chat_id": 384719265,
        "text": "Order #17 is ready",
        "reply_markup": {
            "inline_keyboard": [
                [
                    {"text": "Track", "url": "https://example.com/orders/17"},
                    {"text": "Repeat", "callback_data": "order:17:repeat"},
                ]
            ]
        },
    }
    assert isinstance(sent, Message)
    assert sent.reply_markup == KEYBOARD

    upload = FakeUpload("send_photo.json")
    upload.requests.append(fake.requests[1])
    parts = upload.parts
    assert upload.fields() == {"chat_id": "384719265", "caption": "Order #17"}
    assert parts["photo"].filename == "order.png"
    assert parts["photo"].content_type == "image/png"
    assert parts["photo"].content == PHOTO
    assert isinstance(photo, Message)
    assert photo.photo

    assert isinstance(error, ChatNotFound)
    assert TOKEN not in str(error)


def test_sync_bot_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "order.png"
    path.write_bytes(PHOTO)
    fake = FakeTelegram()
    error = None
    with Bot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
        sent = bot.send_message("Order #17 is ready", chat_id=384719265, reply_markup=KEYBOARD)
        photo = bot.send_photo(InputFile(path), chat_id=384719265, caption="Order #17")
        try:
            bot.send_message("nobody", chat_id=-1)
        except ChatNotFound as exc:
            error = exc
    _check(fake, sent, photo, error)


def test_async_bot_end_to_end(tmp_path: Path) -> None:
    path = tmp_path / "order.png"
    path.write_bytes(PHOTO)
    fake = FakeTelegram()

    async def main() -> tuple[Message, Message, ChatNotFound | None]:
        error = None
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
            sent = await bot.send_message("Order #17 is ready", chat_id=384719265, reply_markup=KEYBOARD)
            photo = await bot.send_photo(InputFile(path), chat_id=384719265, caption="Order #17")
            try:
                await bot.send_message("nobody", chat_id=-1)
            except ChatNotFound as exc:
                error = exc
        return sent, photo, error

    _check(fake, *asyncio.run(main()))
