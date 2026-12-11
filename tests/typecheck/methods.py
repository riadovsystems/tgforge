"""Return types of the bots' methods (DEC-088, DEC-106, DEC-111, DEC-116, DEC-123, DEC-127): checked by pyright,
never run."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Literal, assert_type

from tgforge import AsyncBot, Bot
from tgforge.health import HealthStatus
from tgforge.types import BotFullInfo, File, Message, PhotoSize
from tgforge.utils.broadcast import BroadcastReport


def sync_bot(bot: Bot, message: Message, photo: PhotoSize, file: File, split: bool) -> None:
    assert_type(bot.get_me(), BotFullInfo)
    assert_type(bot.send_message(1, "Hi"), Message)
    assert_type(bot.send_message(1, "Hi", split=False), Message)
    assert_type(bot.send_message(1, "Hi", split=True), list[Message])
    assert_type(bot.send_message(1, "Hi", split=split), Message | list[Message])
    assert_type(bot.reply_to(message, "Hi"), Message)
    assert_type(bot.reply_to(message, "Hi", split=True), list[Message])
    assert_type(bot.answer_to(message, "Hi", split=split), Message | list[Message])

    assert_type(bot.download(photo), bytes)
    assert_type(bot.download(file), bytes)
    assert_type(bot.download("file-id"), bytes)
    assert_type(bot.download(photo, save_to="photo.jpg"), None)
    assert_type(bot.download(photo, save_to=Path("photo.jpg")), None)
    assert_type(bot.download(photo, save_to=io.BytesIO()), None)

    assert_type(bot.call("newMethod", chat_id=1), Any)
    assert_type(bot.health(), HealthStatus)
    assert_type(bot.health(window=60), HealthStatus)
    assert_type(bot.run_polling(health_port=8081, health_host="0.0.0.0", health_window=120), None)  # noqa: S104


async def async_bot(bot: AsyncBot, message: Message, photo: PhotoSize, split: bool) -> None:
    assert_type(await bot.get_me(), BotFullInfo)
    assert_type(await bot.send_message(1, "Hi"), Message)
    assert_type(await bot.send_message(1, "Hi", split=True), list[Message])
    assert_type(await bot.reply_to(message, "Hi", split=split), Message | list[Message])
    assert_type(bot.health(window=1.5), HealthStatus)  # a plain method, never awaited
    assert_type(await bot.run_polling(health_port=8081), None)

    assert_type(await bot.download(photo), bytes)
    assert_type(await bot.download(photo, save_to="photo.jpg"), None)

    assert_type(await bot.call("newMethod", chat_id=1), Any)


async def broadcasts(bot: Bot, async_bot: AsyncBot, user_ids: list[int], post: Message) -> None:
    def send(chat_id: int) -> None:
        bot.send_message(chat_id, "New in stock")

    async def async_send(chat_id: int) -> None:
        await async_bot.send_message(chat_id, "New in stock")

    assert_type(bot.broadcast(user_ids, send), BroadcastReport)
    assert_type(bot.broadcast(user_ids, copy=post), BroadcastReport)
    assert_type(await async_bot.broadcast(user_ids, async_send), BroadcastReport)
    bot.broadcast(["@channel"], send)  # pyright: ignore[reportArgumentType]  # send takes int ids only


def misspelt_names(bot: Bot, async_bot: AsyncBot) -> None:
    # The runtime __getattr__ that suggests the closest name stays invisible to pyright (DEC-127).
    bot.sendMessage("Hi", chat_id=1)  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]
    bot.reply(1)  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]
    async_bot.answerCallbackQuery("1")  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]


async def argument_order(bot: Bot, async_bot: AsyncBot) -> None:
    # DEC-161, DEC-173: the target first, then the content; inline_message_id by keyword; the rest keyword-only.
    assert_type(bot.send_message(123, "hi"), Message)
    assert_type(await async_bot.send_message(123, "hi"), Message)
    assert_type(bot.edit_message_text("x", 1, 2), Message | Literal[True])
    assert_type(bot.edit_message_text("x", inline_message_id="i"), Message | Literal[True])
    assert_type(bot.edit_message_text(inline_message_id="i", text="x"), Message | Literal[True])
    assert_type(bot.ban_chat_member(1, 2), Literal[True])
    assert_type(bot.forward_message(1, 2, 3), Message)
    bot.send_message("hi", chat_id=1)  # pyright: ignore[reportCallIssue]  # the old order: chat_id given twice
