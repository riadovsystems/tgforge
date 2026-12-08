# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

> ⚠️ Early development, not released yet (PyPI holds a placeholder). What works now: every Bot API method and type,
> generated from the docs, on a sync `Bot` and an async `AsyncBot`, file uploads, typed errors, shortcuts such as
> `bot.reply_to(message, …)`, the dispatcher (handlers with filters, routers, middleware, error handling, long polling
> and webhooks), `ctx` and per-user state in memory, SQLite or Redis. Not there yet: the conveniences of stage 7
> (auto-answered callbacks, keyboards, …), `MockBot`, `llms.txt`, the `doc` CLI and the daily auto-update.
> Roadmap: [docs/dev/ROADMAP.md](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/ROADMAP.md).

## Why

- **The whole Bot API.** Every method and type is generated from the official documentation, so nothing is missing
  and nothing lags behind.
- **Same-day updates.** A daily job detects a new Bot API release, regenerates the code and opens a pull request.
- **Names you already know.** `sendMessage` → `bot.send_message`, parameters exactly as in the
  [official docs](https://core.telegram.org/bots/api). Conveniences live on top and never rename the base API.
- **Simple.** One `bot` object, sync or async with the same names, filters as decorator arguments, no magic.
- **Built for humans and AI agents.** Full type hints, docstrings from the official docs, `py.typed`, `llms.txt`,
  an offline `python -m tgforge doc <method>` reference and a `MockBot` for tests.

## Calling the API

Direct Bot API calls. `Bot` is the sync client; `AsyncBot` has the same methods and parameters, awaited.

```python
from tgforge import Bot, InputFile
from tgforge.errors import BotBlocked
from tgforge.types import InlineKeyboardButton, InlineKeyboardMarkup

with Bot(TOKEN) as bot:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Track", url="https://example.com")]])
    bot.send_message("Your order is ready", chat_id=CHAT_ID, reply_markup=keyboard)
    try:
        bot.send_photo(InputFile("receipt.png"), chat_id=CHAT_ID, caption="Receipt")
    except BotBlocked:
        pass  # the user blocked the bot
```

```python
import asyncio

from tgforge import AsyncBot


async def main() -> None:
    async with AsyncBot(TOKEN) as bot:
        me = await bot.get_me()
        await bot.send_message(f"Hi, I am {me.first_name}", chat_id=CHAT_ID)


asyncio.run(main())
```

## Handling updates

Handlers are registered with `on_<kind>` decorators, one per update kind (`on_message`, `on_callback_query`,
`on_inline_query`, `on_chat_member`, …). A handler takes the payload of the update: the `Message`, the
`CallbackQuery`, and so on. Filters are keyword arguments of the decorator. Handlers of a kind are tried in
registration order; the first one whose filters all pass handles the update.

```python
from tgforge import Bot
from tgforge.types import Message

bot = Bot(TOKEN)


@bot.on_message(commands="start")
def start(message: Message) -> None:
    bot.reply_to(message, "Hi! Send me an order number, like #17.")


@bot.on_message(text=["hi", "hello"], chat_type="private")
def greet(message: Message) -> None:
    bot.answer_to(message, "Hello!")


@bot.on_message(regexp=r"#\d+")
def order(message: Message) -> None:
    bot.reply_to(message, "Order #17 is ready", parse_mode="HTML")


@bot.on_message(commands="ban", chat_type=["group", "supergroup"], admin_only=True)
def ban(message: Message) -> None:
    bot.answer_to(message, "Only admins get here")
```

Filters (all given ones must pass; a list means any of its values):

- `chat_type=` — `"private"`, `"group"`, `"supergroup"`, `"channel"`.
- `content=` — the kind of message: `"text"`, `"photo"`, `"document"`, … (the `Message` field that is set).
- `commands=` — `"start"` matches `/start`, `/start payload` and `/start@your_bot`, not `/start@another_bot`.
- `text=` — the exact message text; `regexp=` — a pattern (`str` or `re.Pattern`) searched in the text.
- `data=` / `prefix=` on `on_callback_query` — the exact callback data, or its beginning.
- `admin_only=True` — only the chat's creator and administrators (one `getChatMember` call per check).
- `func=` — any callable taking the payload; the handler runs if it returns a true value.

Each decorator accepts only the filters that make sense for its kind, and a wrong value (`chat_type="privat"`, an
empty list) is an error when the decorator runs, not when an update arrives.

Shortcuts such as `bot.reply_to(message, …)` above are methods of the bot that take a received object and read the
chat, message or query id from it, so you pass only what you want to say. They have the same names on `Bot` and
`AsyncBot` and call one generated method (`reply_to` → `send_message`), so the remaining parameters of that method are
there, and the optional ones are keyword-only. Also there: `answer_to` (same chat, no quote), `edit_text`,
`edit_caption`, `edit_media`, `edit_reply_markup`, `delete`, `forward`, `copy`, `pin`, `unpin`, `react`,
`answer_callback`, `answer_inline`, `answer_shipping`, `answer_pre_checkout` and `answer_widget`.

### Routers

A `Router` has the same decorators and filters; `bot.include(router)` adds its handlers at that point of the order.
Routers do not care whether they go into a `Bot` or an `AsyncBot`, so a module of handlers can be reused.

```python
from tgforge.router import Router
from tgforge.types import CallbackQuery

orders = Router()


@orders.on_callback_query(prefix="order:")
def order_button(callback_query: CallbackQuery) -> None:
    bot.answer_callback(callback_query, text="Confirmed")
    if callback_query.message is not None:
        bot.edit_text(callback_query.message, text="Order #17 confirmed")


bot.include(orders)
```

### Middleware

A middleware wraps the handling of every update, also of those no handler matches. It gets the `Update` and
`call_next`; not calling `call_next()` skips the update. The first registered middleware is the outermost.

```python
import logging
import time

from tgforge.types import Update

log = logging.getLogger("orders_bot")


@bot.middleware
def timing(update: Update, call_next) -> None:
    started = time.monotonic()
    call_next()
    log.info("update %s took %.3f s", update.update_id, time.monotonic() - started)
```

### Errors

An exception from a handler, a filter or a middleware goes to the error handler with the update, and dispatching goes
on. Without one it is logged with its traceback (the token never appears in logs). An update this version cannot
decode arrives as `UndecodableUpdate`, with the raw data. An exception from `bot.run_in_background(...)` work arrives
with `update` (and `ctx`) `None`: it ran outside any update.

```python
from tgforge.errors import BotBlocked, UndecodableUpdate


@bot.on_error
def on_error(error: Exception, update: Update | None) -> None:
    if isinstance(error, BotBlocked):
        return  # the user blocked the bot
    if isinstance(error, UndecodableUpdate):
        log.warning("skipped an update tgforge cannot read yet: %r", error.raw)
        return
    log.error("update failed: %s", update, exc_info=error)
```

### Context

A handler, a middleware or the error handler that declares one more positional parameter gets `ctx`, the context of
the update: `ctx.bot`, `ctx.update` (the whole `Update`), and its author, `ctx.user` and `ctx.chat` (`None` where the
update has none: a channel post has no user, an inline query no chat). Nothing is built for functions that do not
declare it, and the middleware, the handler and the error handler of one update get the same object. Annotate it as
`Context[Bot]` or `Context[AsyncBot]` to type `ctx.bot`.

```python
from tgforge.context import Context


@bot.middleware
def audit(update: Update, call_next, ctx: Context[Bot]) -> None:
    if ctx.user is not None and ctx.chat is not None:
        log.info("update %s from user %s in chat %s", update.update_id, ctx.user.id, ctx.chat.id)
    call_next()
```

### State

State belongs to a user in a chat: the same user keeps one dialog in private and another in a group. `ctx.state` is
that user's state in that chat (a `str`, or `None` when none is set) and `ctx.data` a `dict` of their data; both are
plain attribute and `dict` operations, the same on `Bot` and `AsyncBot`, saved once after the handler returns and not
saved when it raises. The `state=` filter picks the handler for the step: a name, a list of names, `""` for no state
or `"*"` for any state.

```python
@bot.on_message(commands="order")
def new_order(message: Message, ctx: Context[Bot]) -> None:
    ctx.state = "address"
    ctx.data["items"] = bot.data["menu"][:1]
    bot.reply_to(message, "Where should we deliver it?")


@bot.on_message(state="address", content="text")
def address(message: Message, ctx: Context[Bot]) -> None:
    ctx.data["address"] = message.text
    ctx.state = None  # the dialog is over; the data stays for the next order
    discount = ctx.data.get("discount", 0)
    bot.reply_to(message, f"{', '.join(ctx.data['items'])} to {message.text}, {discount}% off")


@bot.on_message(commands="cancel", state="*")
def cancel(message: Message, ctx: Context[Bot]) -> None:
    ctx.state = None
    bot.answer_to(message, "Cancelled")
```

`bot.state(...)` reaches a user's state where there is no update in hand: an admin tool, a scheduled job, another
thread. Pass a received object (`bot.state(message)`, `bot.state(callback_query)`) or the ids (`user_id=` alone is the
user's private chat, add `chat_id=` for a group). Its methods, `get()`, `set(state)`, `clear()`, `get_data()`,
`set_data(data)` and `update_data(**values)`, read and write the storage there and then; on `AsyncBot` they are
awaited.

```python
def give_discount(user_id: int, percent: int) -> None:
    """Called by an admin command or a scheduler."""
    bot.state(user_id=user_id).update_data(discount=percent)


give_discount(USER_ID, 10)
```

`bot.data` is a plain `dict` shared by every handler and middleware of the bot, kept in memory and never stored: the
place for configuration, database pools and other objects that are not per user.

```python
bot.data["menu"] = ["tea", "coffee"]
```

With `workers=` above 1, two updates of the same user in the same chat that use state never run at the same time:
each holds an in-process lock for that key until it has been handled (the save and, after an error, the error handler
included), while other users stay concurrent. On `Bot` the lock is taken at the first state read (`ctx.state`,
`ctx.data` or a `state=` check); on `AsyncBot` as soon as `ctx` is handed to a middleware, the handler or the error
handler, or a `state=` check runs, so there declaring `ctx` alone counts as using state and serializes the updates of
one user in one chat (`ctx.state` is an attribute and cannot await a lock another update holds). Long work belongs in
`bot.run_in_background(...)`, which holds no lock, and a handler that needs only the user reads
`message.from_user` (`query.from_user`, …) instead of declaring `ctx`.
`bot.state(...)` takes no lock (a handler may call it for its own user): its writes go straight to the storage, and if
an update of that user is being handled and changes `ctx.state` / `ctx.data`, its save wins. Between processes sharing
one storage the last write wins too.

### Storages

State lives in the bot's storage, `storage=` of `Bot(...)` / `AsyncBot(...)`. The default `MemoryStorage()` keeps it in
the process, lost on restart. `SqliteStorage` keeps it in an SQLite database file (standard library, no server), so a
restarted bot continues the dialogs; the file may hold your own tables too. Both work with both bots (`AsyncBot` runs
SQLite in a worker thread). The bots never close a storage: whoever made it does (`close()`, or a `with` block).

```python
from tgforge.state import SqliteStorage

storage = SqliteStorage("bot_state.sqlite3", ttl=30 * 24 * 3600)  # forget dialogs untouched for 30 days
shop_bot = Bot(TOKEN, storage=storage)
```

Expiry is off by default: `ttl=` (seconds, on every built-in storage) makes a key's state and data expire that long after its
last write. Redis needs the extra, `pip install "tgforge[redis]"`, and lives in its own module: `RedisStorage` takes a
`redis.Redis` client (both bots; `AsyncBot` runs it in a worker thread), `AsyncRedisStorage` a `redis.asyncio.Redis`
client (`AsyncBot` only). Their keys start with `prefix=` (`"tgforge:"` by default), and Redis itself expires them.

```python
import redis
import redis.asyncio

from tgforge.state.redis import AsyncRedisStorage, RedisStorage

redis_bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(host="localhost"), ttl=24 * 3600))
async_redis_bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis(), prefix="shop:"))
```

Several bots may share one storage (one SQLite file, one Redis database): every key starts with the bot's id, the part
of the token before `:`, so their dialogs never mix (`tgforge:<bot id>:<chat id>:<user id>` in Redis). A token without
an integer id there is a `ValueError` when the bot is created.

A storage of your own is three methods over bytes, `get(key)`, `set(key, value)` and `delete(key)` (`async def` for
`AsyncBot`): tgforge owns the record format and the key (`tgforge.state.Storage` / `AsyncStorage`).

### Long polling

```python
bot.run_polling()
```

`run_polling()` runs until `bot.stop_polling()` (from a handler or another thread) or Ctrl+C. It asks Telegram only
for the update kinds that have handlers (`allowed_updates=` to choose yourself), retries network failures and
`429` / `5xx` answers with backoff, and stops with the error on a wrong token (`Unauthorized`) or a second instance
(`Conflict`). Updates are handled by `workers=2` threads at a time (`workers=1` for one after another); stopping waits
for the handlers in flight and confirms the handled updates, so none is delivered twice.

### AsyncBot

The same with `async def` handlers, middleware and error handler, and `await`; `workers` are tasks.

```python
import asyncio

from tgforge import AsyncBot
from tgforge.types import Message


async def main() -> None:
    async with AsyncBot(TOKEN) as bot:

        @bot.on_message(commands="start")
        async def start(message: Message) -> None:
            await bot.reply_to(message, "Hi!")

        @bot.on_message(content="photo")
        async def photo(message: Message) -> None:
            await bot.answer_to(message, "Nice photo", disable_notification=True)

        await bot.run_polling(workers=8)


asyncio.run(main())
```

### Webhook

`run_webhook(url)` serves the webhook with the standard library, meant to run behind a reverse proxy (nginx, Caddy)
that terminates HTTPS: it listens on `127.0.0.1:8080` by default, calls `setWebhook` with a random secret token and
the update kinds that have handlers, and rejects requests without that secret. `stop_webhook()` stops it the same
graceful way as polling. On `AsyncBot` it is awaited.

```python
bot.run_webhook("https://bot.example.com/telegram", port=8080)
```

With a web framework, check the secret header and hand the body to `process_update` (awaited on `AsyncBot`), which
runs middleware, handlers and the error handler for that update:

```python
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token


def telegram_view(headers: dict[str, str], body: bytes) -> int:
    """The view of POST /telegram in your framework; returns the HTTP status."""
    if not check_secret_token(headers.get(SECRET_TOKEN_HEADER), SECRET):
        return 403
    bot.process_update(body)
    return 200
```

Set the webhook once with `bot.set_webhook(url, secret_token=SECRET)`.

## Package layout

The top level holds only `Bot`, `AsyncBot`, `InputFile` and the version; everything else is in `tgforge.types`,
`tgforge.errors`, `tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context`
(`Context`), `tgforge.state` (the storages and the `bot.state(...)` handles) and `tgforge.state.redis` (with the
`redis` extra). A method that tgforge
does not know yet is one call away: `bot.call("newMethod", chat_id=CHAT_ID)` returns the plain decoded JSON.

## Versioning

Once the generated API lands, `tgforge X.Y.Z` follows **Telegram Bot API X.Y**; `Z` counts tgforge releases for that
Bot API version. `tgforge.BOT_API_VERSION` tells which one you have. Details: [DEC-002](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/DECISIONS.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
