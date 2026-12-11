# `async_bot.py`

A dialog on `AsyncBot`: `async def` handlers, every call awaited, `context.state` / `context.data` as on `Bot`.

`/book` asks how many guests, then the time, then confirms the table; `/cancel` stops at any step. The state lives in the default `MemoryStorage` (lost on restart); pass `storage=SqliteStorage(...)` or `AsyncRedisStorage(...)` to keep it. Two updates of one user in one chat that use `context` are handled one after the other, so a dialog never races.

```text
BOT_TOKEN=123456:ABC... python examples/async_bot.py
```

[`examples/async_bot.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/async_bot.py) on GitHub:

```python
"""A dialog on `AsyncBot`: `async def` handlers, every call awaited, `context.state` / `context.data` as on `Bot`.

`/book` asks how many guests, then the time, then confirms the table; `/cancel` stops at any step. The state lives in
the default `MemoryStorage` (lost on restart); pass `storage=SqliteStorage(...)` or `AsyncRedisStorage(...)` to keep
it. Two updates of one user in one chat that use `context` are handled one after the other, so a dialog never races.

    BOT_TOKEN=123456:ABC... python examples/async_bot.py
"""

import asyncio
import os
import re

from tgforge import AsyncBot
from tgforge.context import Context
from tgforge.types import Message

MAX_GUESTS = 8
TIME = re.compile(r"([01]?\d|2[0-3]):([0-5]\d)")


def register(bot: AsyncBot) -> None:
    @bot.on_message(commands="start")
    async def start(message: Message) -> None:
        await bot.reply_to(message, "Hi! Send /book to book a table.")

    @bot.on_message(commands="book")
    async def book(message: Message, context: Context[AsyncBot]) -> None:
        context.state = "guests"
        await bot.reply_to(message, f"For how many guests? (1-{MAX_GUESTS})")

    @bot.on_message(commands="cancel", state="*")
    async def cancel(message: Message, context: Context[AsyncBot]) -> None:
        context.state = None
        context.data.clear()
        await bot.reply_to(message, "Booking cancelled. Send /book to start again.")

    @bot.on_message(state="guests", content="text")
    async def ask_time(message: Message, context: Context[AsyncBot]) -> None:
        guests = (message.text or "").strip()
        if not guests.isdecimal() or not 1 <= int(guests) <= MAX_GUESTS:
            await bot.reply_to(message, f"Please send a number from 1 to {MAX_GUESTS}.")
            return  # the state stays "guests": the next message is another try
        context.data["guests"] = int(guests)
        context.state = "time"
        await bot.reply_to(message, "What time? For example 19:30.")

    @bot.on_message(state="time", content="text")
    async def confirm(message: Message, context: Context[AsyncBot]) -> None:
        match = TIME.fullmatch((message.text or "").strip())
        if match is None:
            await bot.reply_to(message, "Please send the time as HH:MM, for example 19:30.")
            return
        hour, minute = int(match[1]), int(match[2])
        context.data["time"] = f"{hour:02d}:{minute:02d}"
        context.state = None
        await bot.reply_to(message, f"Booked: a table for {context.data['guests']} at {context.data['time']}.")


if __name__ == "__main__":
    bot = AsyncBot(os.environ["BOT_TOKEN"])
    register(bot)
    asyncio.run(bot.run_polling())
```
