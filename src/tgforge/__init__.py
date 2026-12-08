"""tgforge — Telegram Bot API for Python.

Early development: every Bot API method and type is generated and callable, with shortcuts, a dispatcher (handlers
with filters, routers, middleware, an error handler, long polling and webhooks), ``ctx`` and per-user state kept in
memory, SQLite or Redis::

    from tgforge import Bot
    from tgforge.context import Context
    from tgforge.state import SqliteStorage
    from tgforge.types import Message

    bot = Bot(token, storage=SqliteStorage("state.sqlite3"))

    @bot.on_message(commands="start")
    def start(message: Message, ctx: Context[Bot]) -> None:
        ctx.state = "ask_name"
        bot.reply_to(message, "Hi! What is your name?")

    @bot.on_message(state="ask_name", content="text")
    def name(message: Message, ctx: Context[Bot]) -> None:
        ctx.data["name"] = message.text
        ctx.state = None
        bot.reply_to(message, f"Nice to meet you, {message.text}")

    bot.run_polling()

The top level holds only the clients and the version (DEC-033): :class:`Bot` (sync), :class:`AsyncBot` (the same
methods, awaited), :class:`InputFile` for uploads. Everything else lives in a public submodule: ``tgforge.types``,
``tgforge.errors``, ``tgforge.enums``, ``tgforge.updates``, ``tgforge.router`` (:class:`~tgforge.router.Router`,
reusable handler sets for ``bot.include(router)``, DEC-058), ``tgforge.webhook`` (the secret-token check for a webhook
served by a web framework, DEC-064), ``tgforge.context`` (:class:`~tgforge.context.Context`, the ``ctx`` a handler
gets when it declares a second positional parameter, with ``ctx.state`` / ``ctx.data``, DEC-067, DEC-070),
``tgforge.state`` (the storage protocols :class:`~tgforge.state.Storage` / :class:`~tgforge.state.AsyncStorage`,
:class:`~tgforge.state.MemoryStorage` and :class:`~tgforge.state.SqliteStorage`, and the handles ``bot.state(...)``
returns, DEC-071, DEC-075) and ``tgforge.state.redis`` (``RedisStorage`` / ``AsyncRedisStorage``, not imported by the
package: it needs ``pip install "tgforge[redis]"``, DEC-080) and ``tgforge.utils`` (``tgforge.utils.html``: markup for
``parse_mode="HTML"`` with escaping, DEC-095).
See https://github.com/riadovsystems/tgforge for the roadmap.
"""

from tgforge import context as context
from tgforge import enums as enums
from tgforge import errors as errors
from tgforge import router as router
from tgforge import state as state
from tgforge import types as types
from tgforge import updates as updates
from tgforge import utils as utils
from tgforge import webhook as webhook
from tgforge.bot import AsyncBot, Bot
from tgforge.input_file import InputFile

__all__ = ["BOT_API_VERSION", "AsyncBot", "Bot", "InputFile", "__version__"]

__version__ = "0.0.1"

# Telegram Bot API version the generated code follows; None until the first generated release.
# From then on the package version is `<Bot API major>.<Bot API minor>.<patch>` (docs/dev/DECISIONS.md, DEC-002).
BOT_API_VERSION: str | None = None
