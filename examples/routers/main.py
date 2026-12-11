"""A bot split into modules: each module holds a `Router`, this entry point builds the bot and includes them.

`bot.include(router)` adds a router's handlers at that point of the bot's order, so the catch-all handler registered
below, after the includes, only gets the messages no module took. Run this file; its directory is then on the import
path, so the modules next to it import by name:

    BOT_TOKEN=123456:ABC... python examples/routers/main.py
"""

import os

import catalog
import welcome

from tgforge import Bot
from tgforge.types import Message


def register(bot: Bot) -> None:
    bot.include(welcome.router)
    bot.include(catalog.router)

    @bot.on_message(content="text")
    def unknown(message: Message) -> None:
        bot.reply_to(message, "Sorry, I did not get that. Send /help to see what I can do.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
