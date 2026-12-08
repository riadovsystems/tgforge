# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

> ⚠️ Early development, not released yet (PyPI holds a placeholder). What works now: every Bot API method and type,
> generated from the docs, on a sync `Bot` and an async `AsyncBot`, file uploads, typed errors, shortcuts such as
> `bot.reply_to(message, …)`, the dispatcher (handlers with filters, routers, middleware, error handling, long polling
> and webhooks), the update's context and per-user state in memory, SQLite or Redis, and the conveniences (bot-wide
> defaults, flood retry, safe edits, auto-answered callbacks, long texts split, HTML and keyboard helpers, albums,
> deep links, downloads, background work, broadcasts, throttling). Not there yet: `MockBot`, `llms.txt`, the `doc` CLI
> and the daily auto-update.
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
- `state=` — the step of the user's dialog ([State](#state)); `throttle=` — at most one run per N seconds per user
  ([Throttling](#throttling)).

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
with `update` (and `context`) `None`: it ran outside any update.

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

A handler, a middleware or the error handler that declares one more positional parameter gets the context of the
update (named `context` here; any name works, it is passed by position): `context.bot`, `context.update` (the whole
`Update`), and its author, `context.user` and `context.chat` (`None` where the update has none: a channel post has no
user, an inline query no chat). Nothing is built for functions that do not declare it, and the middleware, the handler
and the error handler of one update get the same object. Annotate it as `Context[Bot]` or `Context[AsyncBot]` to type
`context.bot`.

```python
from tgforge.context import Context


@bot.middleware
def audit(update: Update, call_next, context: Context[Bot]) -> None:
    if context.user is not None and context.chat is not None:
        log.info("update %s from user %s in chat %s", update.update_id, context.user.id, context.chat.id)
    call_next()
```

### State

State belongs to a user in a chat: the same user keeps one dialog in private and another in a group.
`context.state` is that user's state in that chat (a `str`, or `None` when none is set) and `context.data` a `dict` of
their data; both are plain attribute and `dict` operations, the same on `Bot` and `AsyncBot`, saved once after the
handler returns and not saved when it raises. The `state=` filter picks the handler for the step: a name, a list of
names, `""` for no state or `"*"` for any state.

```python
@bot.on_message(commands="order")
def new_order(message: Message, context: Context[Bot]) -> None:
    context.state = "address"
    context.data["items"] = bot.data["menu"][:1]
    bot.reply_to(message, "Where should we deliver it?")


@bot.on_message(state="address", content="text")
def address(message: Message, context: Context[Bot]) -> None:
    context.data["address"] = message.text
    context.state = None  # the dialog is over; the data stays for the next order
    discount = context.data.get("discount", 0)
    bot.reply_to(message, f"{', '.join(context.data['items'])} to {message.text}, {discount}% off")


@bot.on_message(commands="cancel", state="*")
def cancel(message: Message, context: Context[Bot]) -> None:
    context.state = None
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
included), while other users stay concurrent. On `Bot` the lock is taken at the first state read (`context.state`,
`context.data` or a `state=` check); on `AsyncBot` as soon as `context` is handed to a middleware, the handler or the
error handler, or a `state=` check runs, so there declaring `context` alone counts as using state and serializes the
updates of one user in one chat (`context.state` is an attribute and cannot await a lock another update holds). Long
work belongs in `bot.run_in_background(...)`, which holds no lock, and a handler that needs only the user reads
`message.from_user` (`callback_query.from_user`, …) instead of declaring `context`.
`bot.state(...)` takes no lock (a handler may call it for its own user): its writes go straight to the storage, and if
an update of that user is being handled and changes `context.state` / `context.data`, its save wins. Between processes
sharing one storage the last write wins too.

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

## Conveniences

A layer on top of the Bot API that never renames it: the generated methods keep their names and parameters, and every
automatic convenience has an off switch. Each works the same on `AsyncBot`, awaited where the call is.

### Bot options: defaults, retries, rate limit

Defaults given once to `Bot(...)` / `AsyncBot(...)` fill the parameter wherever a call leaves it out: `parse_mode`,
`link_preview` (`False` turns link previews off; `link_preview_options=` for full control), `protect_content` and
`disable_notification`. They reach the methods, the shortcuts and `bot.call(...)`, and the structures sent inside a
call (the captions of a media group, the texts of inline results). An explicit value wins; `parse_mode=""` sends one
call as plain text, and a call with `entities=` gets no default `parse_mode`.

```python
store_bot = Bot(TOKEN, parse_mode="HTML", link_preview=False, disable_notification=True, rate_limit=True)
store_bot.send_message("<b>Tea</b> is back in stock: https://example.com/tea", chat_id=CHAT_ID)
store_bot.send_message("Write <b> for bold", chat_id=CHAT_ID, parse_mode="")  # this one is plain text
```

A `429 Too Many Requests` answer means Telegram did not process the request, so the bot sends it again after exactly
the `retry_after` it names, logging a warning: up to `flood_retries=3` times, and a `retry_after` above
`max_retry_after=60` seconds is raised at once, so a handler never hangs for an hour. Nothing else is repeated: a
`5xx` answer may come after Telegram executed the call, so it is raised (only a request that never left the bot is
retried, `connect_retries=`).

`rate_limit=True` (off by default) paces the calls that send a message into a chat before they leave: at most 1 per
second per chat, 20 per minute per group or channel and 30 in any second across the bot. The limits are strict, never
above Telegram's (no extra burst), and in-process: several processes of one bot do not coordinate. Most bots never
need it; `bot.broadcast(...)` paces itself anyway.

### Switching conveniences off

`safe_edits`, `auto_answer_callbacks` and `collect_albums` are on by default, the flood retry too; with all of them off
and no defaults, the bot sends exactly the requests the plain Bot API calls describe:

```python
plain_bot = Bot(TOKEN, safe_edits=False, auto_answer_callbacks=False, collect_albums=False, flood_retries=0)
```

### HTML

`tgforge.utils.html` writes markup for `parse_mode="HTML"`: `bold`, `italic`, `underline`, `strikethrough`,
`spoiler`, `code`, `pre`, `link`, `mention`, `blockquote`, `custom_emoji`, `escape` and `join`. Plain `str` arguments
are escaped (a customer's `<name>` stays text), and the results are an `Html` string that is not escaped again, so
helpers nest. `+` and f-strings give a plain `str`: combine with `html.join(...)`.

```python
from tgforge.utils import html

customer = "Taras <the tea lover>"
receipt = html.join([html.bold("Order #17"), " for ", customer, "\n", html.link("Track it", "https://example.com/17")])
bot.send_message(receipt, chat_id=CHAT_ID, parse_mode="HTML")
```

### Long texts

`split=True` on `send_message`, on the `send_<media>` methods with a caption, and on `reply_to` / `answer_to` sends a
text over 4096 characters (a caption over 1024) as several messages and returns the list of them. It cuts at a
paragraph, else a sentence, else a word (marked with `...`), and in HTML closes the tags open at a cut and reopens them
in the next part. The reply goes on the first message, `reply_markup` on the last; each part is one request, with the
defaults, retries and rate limit. Plain text, HTML and `entities=` are split; Markdown is a `ValueError`. If a part
fails, the parts before it stay sent.

```python
TERMS = "\n\n".join(f"<b>{n}.</b> " + "Goods are delivered within two days of the order. " * 12 for n in range(1, 11))


@bot.on_message(commands="terms")
def terms(message: Message) -> None:
    parts = bot.reply_to(message, TERMS, parse_mode="HTML", split=True)  # a list of the messages sent
    log.info("terms sent in %d messages", len(parts))
```

### Keyboards and pagination

`tgforge.utils.keyboards` builds the generated keyboard types: `button(text, data=…)` (or `url=`, …: exactly one
action; `data` over Telegram's 64 bytes is a `ValueError` naming the button), `inline_keyboard(buttons, columns=…)`
and `reply_keyboard(buttons, columns=…, resize_keyboard=…)` from a flat list cut into rows or from rows as given.
`pagination(page, pages, prefix=…)` is a row `«` `‹` `2/5` `›` `»` whose data `f"{prefix}{page}"` the `prefix=`
filter reads back, and `page_of(items, page, per_page=…)` slices the items of a page (pages count from 1).

```python
from tgforge.types import CallbackQuery, InlineKeyboardMarkup
from tgforge.utils.keyboards import button, inline_keyboard, page_of, pagination, reply_keyboard

TEAS = [f"Tea #{n}" for n in range(1, 24)]
PER_PAGE = 5
PAGES = (len(TEAS) + PER_PAGE - 1) // PER_PAGE


def catalog(page: int) -> InlineKeyboardMarkup:
    rows = [[button(tea, data=f"tea:{tea}")] for tea in page_of(TEAS, page, per_page=PER_PAGE)]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="catalog:")])


@bot.on_message(commands="catalog")
def show_catalog(message: Message) -> None:
    bot.reply_to(message, "Catalog, page 1", reply_markup=catalog(1))


@bot.on_message(commands="delivery")
def ask_delivery(message: Message) -> None:
    days = reply_keyboard(["Today", "Tomorrow", "Pick a date"], columns=2, resize_keyboard=True)
    bot.reply_to(message, "When should we deliver?", reply_markup=days)
```

### Callback queries: auto-answer and safe edits

Telegram shows a spinner on a pressed button until the bot answers the callback query. With
`auto_answer_callbacks=True` (the default), when a handler matched the query and did not answer it, the bot sends an
empty answer after the handler (and after the error handler, if it raised); a handler that answers itself, with a
text or an alert, is left alone. A query no handler matches is not answered.

The edit shortcuts (`edit_text`, `edit_caption`, `edit_media`, `edit_reply_markup`) with `safe_edits=True` (the
default) treat Telegram's "message is not modified" as success, which is what a button pressed twice gets.
`edit_text(..., fallback="send")` sends the text as a new message when the message is gone or can no longer be edited.
The generated `edit_message_*` methods are never changed.

```python
@bot.on_callback_query(prefix="catalog:")
def turn_page(callback_query: CallbackQuery) -> None:
    page = int(str(callback_query.data).removeprefix("catalog:"))
    if callback_query.message is not None:  # the middle button shows the same page again: "not modified", ignored
        bot.edit_text(callback_query.message, text=f"Catalog, page {page}", reply_markup=catalog(page), fallback="send")
    # no answer_callback(...) here: the bot answers after the handler
```

### Downloads

`bot.download(file)` returns the bytes of a received file: a `file_id`, a `File` or any object with a `file_id`
(`PhotoSize`, `Document`, …). `save_to=` (a path or a binary file object) streams it there instead; a path is written
to a temporary file beside it and moved into place when complete. The file URL contains the token, so it is built and
used inside the bot only: never returned, logged or put in an exception.

```python
from pathlib import Path

from tgforge.types import PhotoSize

PHOTOS = Path("photos")
PHOTOS.mkdir(exist_ok=True)


def save_photos(chat_id: int, photos: list[PhotoSize]) -> None:
    for photo in photos:
        bot.download(photo, save_to=PHOTOS / f"{photo.file_unique_id}.jpg")
    bot.send_message(f"Saved {len(photos)} photos", chat_id=chat_id)
```

### Background work

`bot.run_in_background(function, *args)` starts slow work (a download, a report, an external API) outside the update
and returns at once: a `concurrent.futures.Future` on `Bot` (a plain `def`, in a thread of its own), an `asyncio.Task`
on `AsyncBot` (an `async def`). The handler returns, its worker takes the next update and the user's state lock is
released: on `AsyncBot` a handler that declares `context` holds that lock to its end, so long work there belongs here.
The work gets no `context`; pass it what it needs. Its exception goes to the error handler with `update=None`.
Stopping polling or the webhook, and `close_client()`, wait for it.

### Albums

With `collect_albums=True` (the default), the photos and videos a user sends together arrive as one update: the parts
are held until 1 s after the last one (or the tenth), then `on_message` runs once, with the first part as `message`
and every part, in order, in `context.album` (`[message]` for a message outside an album). A handler takes the album
only when every part passes its filters (`content="photo"` and a video inside: the next handler is tried). The timer
needs a long-lived process: with `process_update` in a short-lived event loop per request, a due album waits for the
next update. Stopping polling or the webhook dispatches the albums held. Behind a load balancer, each process sees only
its own parts of an album.

```python
@bot.on_message(content="photo")
def photos(message: Message, context: Context[Bot]) -> None:
    parts = context.album or [message]
    biggest = [part.photo[-1] for part in parts if part.photo]
    bot.reply_to(message, f"Saving {len(biggest)} photos")
    bot.run_in_background(save_photos, message.chat.id, biggest)
```

### Deep links

`bot.deep_link(payload)` is a `https://t.me/<bot username>?start=<payload>` link (`group=True`: add the bot to a
group); the payload is 1-64 characters of `A-Z`, `a-z`, `0-9`, `_` and `-`. Whoever opens it sends `/start <payload>`,
read back as `message.start_payload` (`None` for any other message).

```python
@bot.on_message(commands="invite")
def invite(message: Message) -> None:
    bot.reply_to(message, f"Send this link to a friend: {bot.deep_link(f'ref_{message.chat.id}')}")


def referrer(message: Message) -> int | None:
    """The chat that invited the author of a /start message."""
    payload = message.start_payload  # "ref_384719265" for "/start ref_384719265", None for a plain /start
    if payload is None or not payload.startswith("ref_"):
        return None
    return int(payload.removeprefix("ref_"))
```

### Broadcasts

`bot.broadcast(chat_ids, send)` calls `send(chat_id)` for each chat, one after another; `bot.broadcast(chat_ids,
copy=message)` copies a prepared message (media and buttons kept) instead. It is paced by the rate limiter whatever
`rate_limit=` says, waits out a `429` in full and retries that chat up to `flood_retries` times, and goes on past
failures. The returned report lists `sent` and `blocked` chat ids (the bot was blocked, the user deleted, the bot
kicked, the chat not found; with `copy=` a chat not found is a failure, since the source chat may be the one missing)
and `failed` `(chat_id, error)` pairs: other API and network errors. Any other exception (a bug in `send`, Ctrl+C)
stops it and propagates with the report so far as its `broadcast_report` attribute, so a second run can skip the
chats in `error.broadcast_report.sent`. From a handler, start it with `bot.run_in_background(bot.broadcast, chat_ids, send)`.

```python
def send_news(chat_id: int) -> None:
    bot.send_message("Tea is 10% off today", chat_id=chat_id)


subscribers = [384719265, 528193746, 610245873]  # from your database
report = bot.broadcast(subscribers, send_news)
log.info("news: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))
```

### Throttling

`throttle=N` lets a handler run at most once per `N` seconds for each user in each chat. An update inside that window
is dropped (no other handler is tried); the first one of each window goes to `@bot.on_throttled`, so the user hears
"slow down" once, not for every message. Without an `on_throttled`, throttled updates are dropped silently and
`run_polling` / `run_webhook` log a warning at start saying so. The windows are kept in the process.

```python
@bot.on_message(commands="report", throttle=30)
def daily_report(message: Message) -> None:
    bot.reply_to(message, "Today: 3 orders, 2 delivered")


@bot.on_throttled
def slow_down(message: Message) -> None:
    bot.answer_to(message, "One report per 30 seconds, please")
```

### On AsyncBot

The same names, awaited where the call is (`download`, `deep_link`, `broadcast`, the sends); `run_in_background` takes
an `async def` and is not awaited, and `send` of a broadcast is an `async def`.

```python
async def evening_news() -> None:
    async with AsyncBot(TOKEN, parse_mode="HTML", link_preview=False) as news_bot:
        link = await news_bot.deep_link("news")

        async def send(chat_id: int) -> None:
            text = html.join([html.bold("Evening news"), "\nTea is 10% off. ", html.link("Tell a friend", link)])
            await news_bot.send_message(text, chat_id=chat_id)

        task = news_bot.run_in_background(news_bot.broadcast, subscribers, send)  # returns at once
        news = await task
        log.info("evening news: %d sent, %d blocked", len(news.sent), len(news.blocked))


asyncio.run(evening_news())
```

## Package layout

The top level holds only `Bot`, `AsyncBot`, `InputFile` and the version; everything else is in `tgforge.types`,
`tgforge.errors`, `tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context`
(`Context`), `tgforge.state` (the storages and the `bot.state(...)` handles), `tgforge.state.redis` (with the
`redis` extra), `tgforge.utils.html`, `tgforge.utils.keyboards` and `tgforge.utils.broadcast` (`BroadcastReport`). A
method that tgforge does not know yet is one call away: `bot.call("newMethod", chat_id=CHAT_ID)` returns the plain
decoded JSON.

## Versioning

Once the generated API lands, `tgforge X.Y.Z` follows **Telegram Bot API X.Y**; `Z` counts tgforge releases for that
Bot API version. `tgforge.BOT_API_VERSION` tells which one you have. Details: [DEC-002](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/DECISIONS.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
