"""tgforge — Telegram Bot API for Python.

Early development: every Bot API method and type is generated and callable, with shortcuts, a dispatcher (handlers
with filters, routers, middleware, an error handler, long polling and webhooks), the update's context and per-user
state kept in memory, SQLite or Redis, and the conveniences on top (bot-wide defaults, flood retry and an opt-in rate
limit, safe edits, auto-answered callback queries, ``split=True`` for long texts, albums, deep links, downloads,
background work, broadcasts, ``throttle=``), each automatic one with an off switch::

    from tgforge import Bot
    from tgforge.context import Context
    from tgforge.state import SqliteStorage
    from tgforge.types import Message
    from tgforge.utils import html

    bot = Bot(token, storage=SqliteStorage("state.sqlite3"), parse_mode="HTML")

    @bot.on_message(commands="start")
    def start(message: Message, context: Context[Bot]) -> None:
        context.state = "ask_name"
        bot.reply_to(message, "Hi! What is your name?")

    @bot.on_message(state="ask_name", content="text")
    def name(message: Message, context: Context[Bot]) -> None:
        context.data["name"] = message.text
        context.state = None
        bot.reply_to(message, html.join(["Nice to meet you, ", html.bold(message.text or "stranger")]))

    bot.run_polling()

The top level holds only the clients and the version (DEC-033): :class:`Bot` (sync), :class:`AsyncBot` (the same
methods, awaited), :class:`InputFile` for uploads. Everything else lives in a public submodule: ``tgforge.types``,
``tgforge.errors``, ``tgforge.enums``, ``tgforge.updates``, ``tgforge.router`` (:class:`~tgforge.router.Router`,
reusable handler sets for ``bot.include(router)``, DEC-058), ``tgforge.webhook`` (the secret-token check for a webhook
served by a web framework, DEC-064), ``tgforge.context`` (:class:`~tgforge.context.Context`, the context a handler
gets when it declares a second positional parameter, with ``context.state`` / ``context.data`` and
``context.album``, DEC-067, DEC-070, DEC-089), ``tgforge.health`` (:class:`~tgforge.health.HealthStatus`, what
``bot.health()`` returns, DEC-152), ``tgforge.state`` (the storage protocols
:class:`~tgforge.state.Storage` / :class:`~tgforge.state.AsyncStorage`, :class:`~tgforge.state.MemoryStorage` and
:class:`~tgforge.state.SqliteStorage`, and the handles ``bot.state(...)`` returns, DEC-071, DEC-075),
``tgforge.state.redis`` (``RedisStorage`` / ``AsyncRedisStorage``, not imported by the package: it needs
``pip install "tgforge[redis]"``, DEC-080) and ``tgforge.utils`` (DEC-095): ``tgforge.utils.html`` (markup for
``parse_mode="HTML"`` with escaping), ``tgforge.utils.keyboards`` (inline and reply keyboards, pagination) and
``tgforge.utils.broadcast`` (``BroadcastReport``, what ``bot.broadcast(...)`` returns). ``tgforge.testing``
(``MockBot`` / ``AsyncMockBot``, bots for tests that record their calls and never reach the network, DEC-115) is not
imported by the package either.

Offline help for the installed version (DEC-117, DEC-118): ``python -m tgforge agents`` prints the guide for AI agents
(and people) writing bots with tgforge, ``python -m tgforge doc <name>`` the signature, parameters, example and docs
link of a method, type, error, decorator or helper. The documentation site, https://tgforge.riadov.app (DEC-137), has
the guide, the README's topics, the reference of every name, the examples (complete bots tested with ``MockBot``) and
``llms.txt`` / ``llms-full.txt``, all the documentation for language models. See
https://github.com/riadovsystems/tgforge for the roadmap.
"""

from tgforge import context as context
from tgforge import enums as enums
from tgforge import errors as errors
from tgforge import health as health
from tgforge import router as router
from tgforge import state as state
from tgforge import types as types
from tgforge import updates as updates
from tgforge import utils as utils
from tgforge import webhook as webhook
from tgforge._generated import BOT_API_VERSION
from tgforge.bot import AsyncBot, Bot
from tgforge.input_file import InputFile

__all__ = ["BOT_API_VERSION", "AsyncBot", "Bot", "InputFile", "__version__"]

# `X.Y.Z` (DEC-002): `X.Y` is BOT_API_VERSION, the Telegram Bot API version the generated code follows; `Z` counts
# tgforge's releases for it. Written by `python -m codegen.changelog release X.Y.Z` with project.version (DEC-150).
__version__ = "10.5.0"
