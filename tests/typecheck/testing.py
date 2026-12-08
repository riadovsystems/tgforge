"""Types of ``tgforge.testing`` (DEC-115, DEC-125, DEC-136): checked by pyright, never run."""

from __future__ import annotations

from typing import Any, assert_type

from tgforge import AsyncBot, Bot
from tgforge.errors import ChatNotFound
from tgforge.testing import AsyncMockBot, Call, MockBot
from tgforge.types import Message


def takes_bot(bot: Bot) -> None: ...


async def mock_bots(message: Message) -> None:
    bot = MockBot(parse_mode="HTML")
    takes_bot(bot)  # a MockBot is a Bot
    assert_type(bot.send_message("Hi", chat_id=1), Message)
    assert_type(bot.calls, list[Call])
    assert_type(bot.calls[-1].method, str)
    assert_type(bot.calls[-1].params, dict[str, Any])
    assert_type(bot.set_answer("get_chat_member_count", 5), None)
    assert_type(bot.set_answer("send_message", lambda params: message, once=True), None)
    assert_type(bot.set_error("send_message", ChatNotFound), None)
    assert_type(bot.set_error("send_message", ChatNotFound(400, "Bad Request: chat not found"), once=True), None)
    bot.set_error("send_message", "chat not found")  # pyright: ignore[reportArgumentType]  # not an exception
    MockBot(client=None)  # pyright: ignore[reportCallIssue]  # no client=: nothing leaves the process
    takes_bot(MockBot("123:abc", parse_mode="HTML"))  # a token passed first is accepted and ignored
    assert_type(AsyncMockBot("123:abc").calls, list[Call])

    async_bot = AsyncMockBot()
    async_base: AsyncBot = async_bot
    assert_type(await async_base.send_message("Hi", chat_id=1), Message)
    assert_type(async_bot.calls, list[Call])
    assert_type(async_bot.set_answer("get_me", None), None)


async def feeding(message: Message) -> None:
    bot = MockBot()
    assert_type(bot.feed_message("/start", user_id=1), None)
    assert_type(bot.feed_message("hi", user_id=1, chat_id=-100, chat_type="group", username="taras"), None)
    assert_type(bot.feed_callback_query("order:42", message=message, user_id=1), None)
    assert_type(bot.feed_update(b"{}"), None)
    assert_type(bot.feed_update({"update_id": 1}), None)
    bot.feed_message("hi", chat_type="channel")  # pyright: ignore[reportArgumentType]  # a channel post: feed_update
    bot.feed_message("hi", "group")  # pyright: ignore[reportCallIssue]  # options are keyword-only

    async_bot = AsyncMockBot()
    assert_type(await async_bot.feed_message("/start", user_id=1), None)
    assert_type(await async_bot.feed_callback_query("order:42", user_id=1), None)
    assert_type(await async_bot.feed_update(b"{}"), None)
    assert_type(bot.flush_albums(), None)
    assert_type(await async_bot.flush_albums(), None)


async def files() -> None:
    bot = MockBot()
    assert_type(bot.set_file("doc-1", b"%PDF-1.7"), None)
    assert_type(bot.download("doc-1"), bytes)
    bot.set_file("doc-1", "text")  # pyright: ignore[reportArgumentType]  # bytes only: encode a str first
    async_bot = AsyncMockBot()
    assert_type(async_bot.set_file("doc-1", b"%PDF-1.7"), None)  # a plain method, like set_answer
    assert_type(await async_bot.download("doc-1"), bytes)
