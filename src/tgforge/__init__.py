"""tgforge — Telegram Bot API for Python.

Early development: every Bot API method and type is generated and callable, with no dispatcher yet::

    from tgforge import Bot, InputFile
    from tgforge.types import InlineKeyboardButton, InlineKeyboardMarkup

    with Bot(token) as bot:
        button = InlineKeyboardButton(text="Docs", url="https://core.telegram.org/bots/api")
        bot.send_message("Hi", chat_id=chat_id, reply_markup=InlineKeyboardMarkup(inline_keyboard=[[button]]))
        bot.send_photo(InputFile("cat.jpg"), chat_id=chat_id)

The top level holds only the clients and the version (DEC-033): :class:`Bot` (sync), :class:`AsyncBot` (the same
methods, awaited), :class:`InputFile` for uploads. Everything else lives in a public submodule: ``tgforge.types``,
``tgforge.errors``, ``tgforge.enums``, ``tgforge.updates``, ``tgforge.router`` (:class:`~tgforge.router.Router`,
reusable handler sets for ``bot.include(router)``, DEC-058), ``tgforge.webhook`` (the secret-token check for a webhook
served by a web framework, DEC-064).
See https://github.com/riadovsystems/tgforge for the roadmap.
"""

from tgforge import enums as enums
from tgforge import errors as errors
from tgforge import router as router
from tgforge import types as types
from tgforge import updates as updates
from tgforge import webhook as webhook
from tgforge.bot import AsyncBot, Bot
from tgforge.input_file import InputFile

__all__ = ["BOT_API_VERSION", "AsyncBot", "Bot", "InputFile", "__version__"]

__version__ = "0.0.1"

# Telegram Bot API version the generated code follows; None until the first generated release.
# From then on the package version is `<Bot API major>.<Bot API minor>.<patch>` (docs/dev/DECISIONS.md, DEC-002).
BOT_API_VERSION: str | None = None
