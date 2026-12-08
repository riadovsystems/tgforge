"""``Context[Bot]`` / ``Context[AsyncBot]`` and ``bot.state(...)`` (DEC-067, DEC-068, DEC-116): checked by pyright,
never run."""

from __future__ import annotations

from typing import Any, assert_type

from tgforge import AsyncBot, Bot
from tgforge.context import Context
from tgforge.state import AsyncStateHandle, StateHandle
from tgforge.types import Chat, Message, Update, User

bot = Bot("123:abc")
async_bot = AsyncBot("123:abc")


@bot.on_message()
def handler(message: Message, context: Context[Bot]) -> None:
    assert_type(context.bot, Bot)
    assert_type(context.update, Update)
    assert_type(context.user, User | None)
    assert_type(context.chat, Chat | None)
    assert_type(context.album, list[Message] | None)
    assert_type(context.state, str | None)
    assert_type(context.data, dict[str, Any])
    context.state = "ask_name"
    context.state = None

    handle = bot.state(message)
    assert_type(handle, StateHandle)
    assert_type(handle.get(), str | None)
    assert_type(handle.get_data(), dict[str, Any])
    assert_type(bot.state(user_id=1, chat_id=2), StateHandle)


@async_bot.on_message()
async def async_handler(message: Message, context: Context[AsyncBot]) -> None:
    assert_type(context.bot, AsyncBot)
    handle = async_bot.state(message)
    assert_type(handle, AsyncStateHandle)
    assert_type(await handle.get(), str | None)
    assert_type(await handle.get_data(), dict[str, Any])
