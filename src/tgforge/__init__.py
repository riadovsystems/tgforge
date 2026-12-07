"""tgforge — Telegram Bot API for Python.

Early development: every Bot API method and type is generated and callable, with shortcuts and a dispatcher
(handlers with filters, routers, middleware, an error handler, long polling and webhooks)::

    from tgforge import Bot
    from tgforge.types import Message

    bot = Bot(token)

    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        bot.reply_to(message, "Hi!")

    bot.run_polling()

The top level holds only the clients and the version (DEC-033): :class:`Bot` (sync), :class:`AsyncBot` (the same
methods, awaited), :class:`InputFile` for uploads. Everything else lives in a public submodule: ``tgforge.types``,
``tgforge.errors``, ``tgforge.enums``, ``tgforge.updates``, ``tgforge.router`` (:class:`~tgforge.router.Router`,
reusable handler sets for ``bot.include(router)``, DEC-058), ``tgforge.webhook`` (the secret-token check for a webhook
served by a web framework, DEC-064), ``tgforge.context`` (:class:`~tgforge.context.Context`, the ``ctx`` a handler
gets when it declares a second positional parameter, DEC-067), ``tgforge.state`` (the state storages:
:class:`~tgforge.state.Storage` / :class:`~tgforge.state.AsyncStorage` and :class:`~tgforge.state.MemoryStorage`,
DEC-071).
See https://github.com/riadovsystems/tgforge for the roadmap.
"""

from tgforge import context as context
from tgforge import enums as enums
from tgforge import errors as errors
from tgforge import router as router
from tgforge import state as state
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
