"""The handler decorators (DEC-116): checked by pyright, never run.

A decorator returns the function unchanged, so the name keeps its own signature and return type; ``(message)`` and
``(message, context)`` are both accepted, a plain ``def`` on ``Bot`` and an ``async def`` on ``AsyncBot``.
"""

from __future__ import annotations

from typing import assert_type

from tgforge import AsyncBot, Bot
from tgforge.context import Context
from tgforge.router import Router
from tgforge.types import CallbackQuery, Message

bot = Bot("123:abc")
async_bot = AsyncBot("123:abc")
router = Router()


@bot.on_message(commands="start")
def start(message: Message) -> int:
    return message.message_id


@bot.on_message()
def echo(message: Message, context: Context[Bot]) -> str:
    return message.text or ""


@bot.on_callback_query(prefix="page:")
def page(callback_query: CallbackQuery) -> None: ...


@async_bot.on_message()
async def async_echo(message: Message, context: Context[AsyncBot]) -> int:
    return message.message_id


@router.on_message()
def routed(message: Message) -> bytes:
    return b""


def unchanged(message: Message, callback_query: CallbackQuery, context: Context[Bot]) -> None:
    # The decorated names keep their parameters (called by keyword) and their own return types.
    assert_type(start(message=message), int)
    assert_type(echo(message=message, context=context), str)
    assert_type(page(callback_query=callback_query), None)
    assert_type(routed(message=message), bytes)


async def unchanged_async(message: Message, context: Context[AsyncBot]) -> None:
    assert_type(await async_echo(message=message, context=context), int)


# A plain def on AsyncBot is a type error (its result is not awaitable); so is a handler of another payload type.
async_bot.on_message()(start)  # pyright: ignore[reportArgumentType]
bot.on_message()(page)  # pyright: ignore[reportArgumentType]
