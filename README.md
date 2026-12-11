# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

**Documentation:** [tgforge.riadov.app](https://tgforge.riadov.app): the guide, a page per topic, the reference of
every name and the examples; the guide and the topic pages are also in Ukrainian, Russian and Polish (the language
menu in the site's header).

> ⚠️ Early development (alpha): the hand-written layer (the names and behaviour of the dispatcher, the conveniences and
> the helpers) may still change between releases. The version is not a mark of maturity: `X.Y` is the Telegram Bot API
> version (`10.5.0` is Bot API 10.5, not a tenth release) and `Z` counts tgforge's releases for it. What works now: every Bot API
> method and type, generated from the docs, on a sync `Bot` and an async `AsyncBot`, file uploads, typed errors,
> shortcuts such as `bot.reply_to(message, …)`, the dispatcher (handlers with filters, routers, middleware, error
> handling, long polling and webhooks), the update's context and per-user state in memory, SQLite or Redis, and the
> conveniences (bot-wide defaults, flood retry, safe edits, auto-answered callbacks, long texts split, HTML and keyboard
> helpers, albums, deep links, downloads, background work, broadcasts, throttling), `MockBot` for tests, and the help
> for AI agents (a guide shipped in the package, `llms.txt`, the offline `doc` reference, tested examples), the docs
> site and the daily auto-update (a new Bot API version becomes a pull request the day it ships).
> Roadmap: [docs/dev/ROADMAP.md](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/ROADMAP.md).

## Why

- **The whole Bot API.** Every method and type is generated from the official documentation, so nothing is missing
  and nothing lags behind.
- **Same-day updates.** A daily job detects a new Bot API release, regenerates the code and opens a pull request.
- **Names you already know.** `sendMessage` → `bot.send_message`, parameters exactly as in the
  [official docs](https://core.telegram.org/bots/api). Conveniences live on top and never rename the base API.
- **Simple.** One `bot` object, sync or async with the same names, filters as decorator arguments, no magic.
- **Built for humans and AI agents.** Full type hints checked by pyright strict, `py.typed`, docstrings from the
  official docs with an example for every method, a
  [guide for agents writing bots](https://tgforge.riadov.app/for-ai-agents/) shipped in the package,
  [`llms.txt`](https://tgforge.riadov.app/llms.txt), an offline `python -m tgforge doc <name>` reference,
  [`MockBot`](https://tgforge.riadov.app/testing/) for tests without the network and
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) tested in CI.

## Calling the API

Direct Bot API calls. `Bot` is the sync client; `AsyncBot` has the same methods and parameters, awaited.

```python
from tgforge import Bot, InputFile
from tgforge.errors import BotBlocked
from tgforge.types import InlineKeyboardButton, InlineKeyboardMarkup

with Bot(TOKEN) as bot:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Track", url="https://example.com")]])
    bot.send_message(CHAT_ID, "Your order is ready", reply_markup=keyboard)
    try:
        bot.send_photo(CHAT_ID, InputFile("receipt.png"), caption="Receipt")
    except BotBlocked:
        pass  # the user blocked the bot
```

```python
import asyncio

from tgforge import AsyncBot


async def main() -> None:
    async with AsyncBot(TOKEN) as bot:
        me = await bot.get_me()
        await bot.send_message(CHAT_ID, f"Hi, I am {me.first_name}")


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

<!-- generated: filters -->

- `chat_type=` — The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat
  never matches.
- `content=` — The content of the message: the name of a `Message` field that is set (`"text"`, `"photo"`, ...).
- `commands=` — The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start
  payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text=` — The message text, matched exactly (case and whitespace count); the caption of a media message is not
  matched.
- `regexp=` — A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the
  message text; the caption of a media message is not matched.
- `state=` — The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no
  state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never
  matches.
- `admin_only=` — `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached);
  a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember`
  error propagates; `False` is the same as leaving it out.
- `func=` — A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value.
- `throttle=` — Seconds (a positive number): the handler runs at most once per that many seconds for each user in each
  chat.
- `data=` — The callback data of the button, matched exactly; a query without data (a game) never matches.
- `prefix=` — A string the callback data starts with (`"order:"` matches `"order:42:confirm"`); a query without data
  never matches.

<!-- /generated -->

Each decorator accepts only the filters that make sense for its kind (the table below), and a wrong value
(`chat_type="privat"`, an empty list) is an error when the decorator runs, not when an update arrives.

<!-- generated: filter-kinds -->

| Decorators | Filters |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

<!-- /generated -->

Shortcuts such as `bot.reply_to(message, …)` above are methods of the bot that take a received object and read the
chat, message or query id from it, so you pass only what you want to say. They have the same names on `Bot` and
`AsyncBot` and call one generated method (`reply_to` → `send_message`), so the remaining parameters of that method are
there: the shortcut's positional part is what the method's positional part leaves after the received object
(`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` with its optional text), the rest keyword-only. All of them:

<!-- generated: shortcuts -->

| Shortcut | Calls | Takes | What it does |
|---|---|---|---|
| `reply_to` | `send_message` | `Message` | Send a text message into the chat (and topic) of a message, as a reply to it. |
| `answer_to` | `send_message` | `Message` | Send a text message into the chat (and topic) of a message, without replying to it. |
| `edit_text` | `edit_message_text` | `Message` or `InaccessibleMessage` | Edit the text of a message. |
| `edit_caption` | `edit_message_caption` | `Message` or `InaccessibleMessage` | Edit the caption of a message. |
| `edit_media` | `edit_message_media` | `Message` or `InaccessibleMessage` | Replace the media of a message (or turn a text message into a media one). |
| `edit_reply_markup` | `edit_message_reply_markup` | `Message` or `InaccessibleMessage` | Edit the inline keyboard of a message. |
| `delete` | `delete_message` | `Message` or `InaccessibleMessage` | Delete a message. |
| `answer_callback` | `answer_callback_query` | `CallbackQuery` | Answer a callback query (a pressed inline keyboard button). |
| `answer_inline` | `answer_inline_query` | `InlineQuery` | Answer an inline query with a list of results. |
| `answer_shipping` | `answer_shipping_query` | `ShippingQuery` | Answer a shipping query (a flexible-price invoice asked for shipping options). |
| `answer_pre_checkout` | `answer_pre_checkout_query` | `PreCheckoutQuery` | Answer a pre-checkout query (confirm or reject the order before payment). |
| `answer_widget` | `answer_widget_query` | `WidgetQuery` or `SharedWidgetQuery` | Answer a query from a widget or a shared widget (optionally with data for the widget). |
| `forward` | `forward_message` | `Message` or `InaccessibleMessage` | Forward a message to another chat. |
| `copy` | `copy_message` | `Message` or `InaccessibleMessage` | Copy a message to another chat, without a link to the original. |
| `pin` | `pin_chat_message` | `Message` or `InaccessibleMessage` | Pin a message in its chat. |
| `unpin` | `unpin_chat_message` | `Message` or `InaccessibleMessage` | Unpin a message in its chat. |
| `react` | `set_message_reaction` | `Message` or `InaccessibleMessage` | Set (or, with no reaction, remove) the bot's reaction on a message. |

<!-- /generated -->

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

An error answer from Telegram raises a subclass of `TelegramError` for its code (`BadRequest`, `Forbidden`, …); the
answers bots meet most have a class of their own, and its message ends with what to do:

<!-- generated: errors -->

| Error | Base | Telegram says | What to do |
|---|---|---|---|
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile. |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted). |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” | An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage*: send a new message instead. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | The text is not valid for parse_mode: escape <, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_<media> with a caption, reply_to, answer_to), which sends several messages. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “button_url_invalid” | An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | The message_id is not a message of this chat: take message ids from updates of that same chat. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel. |
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Add the bot to the chat first (as an administrator to post in a channel), then retry. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | The user's account was deleted: remove them from your recipients. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook. |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs. |

<!-- /generated -->

Tell the failures of a call apart by class: `TelegramError`, Telegram refused and nothing was done; `NetworkError` /
`TimedOut` (`TransportError`), no answer arrived and the call may have been done; `BadResponse` (`TransportError`),
something other than the Bot API answered; `UndecodableResult`, the call was done but its result does not decode (a
Bot API addition newer than this release): never repeat it, `error.raw` holds the result as plain JSON, as
`bot.call(...)` returns it.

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

`bot.health()` tells whether polling is alive (`running`, `last_poll_at`, `age`, `healthy`: an answered `getUpdates`
within the last `2 * (timeout + 30)` seconds by default). `run_polling(health_port=8080)` also serves it at
`GET /health` (200 `ok <age>`, else 503 `stale <age>`; nothing else, no token) on `127.0.0.1`, enough for Docker's
`healthcheck`, which runs inside the container. Slim images have no `curl`; probe with Python:

```yaml
services:
  bot:
    build: .
    restart: always
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=5)"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Never publish the health port; `health_host="0.0.0.0"` only for a probe from another container on its network.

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

Keep an exposed port behind the proxy, also with `host="0.0.0.0"` or `ssl_context=`: the server's own limits (at most
150 connections per client address and 200 in all, 5 s for the request line and headers) make a flood of slow
connections cheaper to survive, not harmless. It logs a warning when all its connections are taken.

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
store_bot.send_message(CHAT_ID, "<b>Tea</b> is back in stock: https://example.com/tea")
store_bot.send_message(CHAT_ID, "Write <b> for bold", parse_mode="")  # this one is plain text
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

Every option of `Bot(...)`; `AsyncBot(...)` takes the same ones (`client=` an `httpx.AsyncClient`, `transport=` an
`httpx.AsyncBaseTransport`, `storage=` an `AsyncStorage` or a sync `Storage`):

<!-- generated: bot-options -->

| Option | Default | What it does |
|---|---|---|
| `token` | required | The token from @BotFather. |
| `base_url` | `"https://api.telegram.org"` | The Bot API server: a local Bot API server if you run one. |
| `client` | `None` | Your own `httpx.Client` (proxies, limits, timeouts); you close it. |
| `transport` | `None` | An `httpx.BaseTransport` for the bot's own client (`httpx.MockTransport` in tests). |
| `connect_retries` | `3` | How many times a request that never left the bot is sent again (`0`: off). |
| `connect_backoff` | `0.5` | Seconds before the first such retry, doubled before each next one (at most 30). |
| `flood_retries` | `3` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |
| `max_retry_after` | `60.0` | A `retry_after` above this many seconds is raised at once instead of waited out. |
| `rate_limit` | `False` | Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all. |
| `safe_edits` | `True` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | Dispatch an album once, its parts in `context.album`. |
| `storage` | `None` | Where `bot.state(...)` keeps dialog state (a new `MemoryStorage` by default). |
| `parse_mode` | `None` | Default `parse_mode` of every call (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` turns link previews off in every call. |
| `link_preview_options` | `None` | Default `link_preview_options` of every call (not together with `link_preview`). |
| `protect_content` | `None` | Default `protect_content` of every call. |
| `disable_notification` | `None` | Default `disable_notification` of every call. |

<!-- /generated -->

### Switching conveniences off

These automatic conveniences are on by default:

<!-- generated: switches -->

| Switch | Default | Off | What it does |
|---|---|---|---|
| `safe_edits` | `True` | `False` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | `False` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | `False` | Dispatch an album once, its parts in `context.album`. |
| `flood_retries` | `3` | `0` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |

<!-- /generated -->

With all of them off and no defaults, the bot sends exactly the requests the plain Bot API calls describe:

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
bot.send_message(CHAT_ID, receipt, parse_mode="HTML")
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
to a temporary file beside it and moved into place when complete. A `429` answer to the download is waited out and
the download started again, like any call (`flood_retries=`, `max_retry_after=`). The file URL contains the token, so
it is built and used inside the bot only: never returned, logged or put in an exception.

```python
from pathlib import Path

from tgforge.types import PhotoSize

PHOTOS = Path("photos")
PHOTOS.mkdir(exist_ok=True)


def save_photos(chat_id: int, photos: list[PhotoSize]) -> None:
    for photo in photos:
        bot.download(photo, save_to=PHOTOS / f"{photo.file_unique_id}.jpg")
    bot.send_message(chat_id, f"Saved {len(photos)} photos")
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
and `failed` `(chat_id, error)` pairs: other API and network errors. Any other exception (a bug in `send`, Ctrl+C) stops
it and propagates with the report so far as its `broadcast_report` attribute, so a second run can skip the chats in
`error.broadcast_report.sent`. A send that Telegram did but whose answer cannot be decoded (`UndecodableResult`) counts
as `sent`, with a warning. From a handler, start it with `bot.run_in_background(bot.broadcast, chat_ids, send)`.

```python
def send_news(chat_id: int) -> None:
    bot.send_message(chat_id, "Tea is 10% off today")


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
            await news_bot.send_message(chat_id, text)

        task = news_bot.run_in_background(news_bot.broadcast, subscribers, send)  # returns at once
        news = await task
        log.info("evening news: %d sent, %d blocked", len(news.sent), len(news.blocked))


asyncio.run(evening_news())
```

## Testing

`tgforge.testing.MockBot` is a `Bot` that never leaves the process: every call is recorded in `bot.calls` as
`Call(method, params)` and answered with a plausible result (`True`, a `Message` in the chat it was sent to, the bot
user `MockBot` for `get_me()`); `bot.set_answer(method, result)` and `bot.set_error(method, error)` choose the answer,
and `bot.set_file(file_id, data)` makes a file downloadable: `get_file` and `bot.download` of it work, with or without
`save_to=`.
`bot.feed_message(text, user_id=…)`, `bot.feed_callback_query(data, user_id=…)` and `bot.feed_update(data)` hand
it an update as Telegram would send it (a leading `/command` is a command): it goes through middleware, filters,
handlers and the conveniences, and the call returns when the handler is done. A handler that raises makes `feed_*`
raise, so the test fails, unless an `on_error` handler takes the error. Album parts are held as on a real bot, where
the album goes to the handler a second after its last part; `bot.flush_albums()` stands for that second and
dispatches every album held. Write the handlers in a function that takes the bot, and give it a `MockBot` in tests:

```python
from tgforge import Bot
from tgforge.context import Context
from tgforge.errors import BotBlocked
from tgforge.testing import MockBot
from tgforge.types import Message


def register(bot: Bot) -> None:
    @bot.on_message(commands="order")
    def order(message: Message, context: Context[Bot]) -> None:
        context.state = "ask_address"
        bot.reply_to(message, "Where should we deliver it?")

    @bot.on_message(state="ask_address")
    def address(message: Message, context: Context[Bot]) -> None:
        context.state = None
        bot.reply_to(message, f"Delivering to {message.text}")


def test_order_dialog() -> None:
    bot = MockBot()
    register(bot)
    bot.feed_message("/order", user_id=USER_ID)
    bot.feed_message("221B Baker Street", user_id=USER_ID)
    replies = [call.params["text"] for call in bot.calls]
    assert replies == ["Where should we deliver it?", "Delivering to 221B Baker Street"]
    assert bot.state(user_id=USER_ID).get() is None


def test_blocked_user() -> None:
    bot = MockBot()
    register(bot)
    bot.set_error("send_message", BotBlocked)
    try:
        bot.feed_message("/order", user_id=USER_ID)
    except BotBlocked:
        pass  # no on_error handler: the error leaves feed_message
    else:
        raise AssertionError("BotBlocked was not raised")


def test_receipt_album() -> None:
    bot = MockBot()

    @bot.on_message(content="photo")
    def receipts(message: Message, context: Context[Bot]) -> None:
        bot.reply_to(message, f"Got {len(context.album or [message])} receipts")

    for message_id in (101, 102, 103):
        photo = {"file_id": f"photo-{message_id}", "file_unique_id": f"u{message_id}", "width": 640, "height": 480}
        chat = {"id": USER_ID, "type": "private"}
        part = {"message_id": message_id, "date": 1, "chat": chat, "media_group_id": "r1", "photo": [photo]}
        bot.feed_update({"update_id": message_id, "message": part})
    assert bot.calls == []  # the parts are held
    bot.flush_albums()
    assert [call.params["text"] for call in bot.calls] == ["Got 3 receipts"]


def test_document_size() -> None:
    bot = MockBot()

    @bot.on_message(content="document")
    def size(message: Message) -> None:
        if message.document is not None:
            data = bot.download(message.document)
            bot.reply_to(message, f"{len(data)} bytes")

    bot.set_file("doc-1", b"%PDF-1.7 ...")  # get_file and bot.download of this file id now work
    document = {"file_id": "doc-1", "file_unique_id": "d1", "file_name": "invoice.pdf"}
    message = {"message_id": 1, "date": 1, "chat": {"id": USER_ID, "type": "private"}, "document": document}
    bot.feed_update({"update_id": 1, "message": message})
    assert [call.method for call in bot.calls] == ["get_file", "send_message"]
    assert bot.calls[-1].params["text"] == "12 bytes"
```

`AsyncMockBot` is the same for `AsyncBot`, its `feed_*` awaited:

```python
from tgforge import AsyncBot
from tgforge.testing import AsyncMockBot
from tgforge.types import CallbackQuery


def register_buttons(bot: AsyncBot) -> None:
    @bot.on_callback_query(prefix="cancel:")
    async def cancel(callback_query: CallbackQuery) -> None:
        if callback_query.message is not None:
            await bot.edit_text(callback_query.message, text="Order cancelled")


async def test_cancel_button() -> None:
    bot = AsyncMockBot()
    register_buttons(bot)
    await bot.feed_callback_query("cancel:17", user_id=USER_ID)
    assert [call.method for call in bot.calls] == ["edit_message_text", "answer_callback_query"]  # auto-answered
```

## For AI agents

An agent writing a bot (or a person new to tgforge) has everything offline, for the installed version:

- `python -m tgforge agents -o AGENTS.md` writes the guide for agents writing bots into a bot project
  ([the guide](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` in the package): the mental
  model, a complete bot, the accepted patterns and what not to do. `python -m tgforge agents` prints it.
- `python -m tgforge doc <name>` prints the signature, every parameter, an example and the Bot API docs link of a
  method (`send_message`, also `sendMessage`), shortcut, bot member, decorator, type, enum, error or helper; a typo
  gets the closest names.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) is the index of the docs (llmstxt.org);
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) is the guide, this
  README and the reference of every method, shortcut, type, error and convenience in one file.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) holds complete bots (commands and
  keyboards, dialogs with state, `AsyncBot`, routers, albums and downloads, webhooks, broadcasts, inline mode), each
  driven by a test with `MockBot` and type-checked by pyright strict in CI.
- An error answer says what to do (`ChatNotFound`: "The chat_id is wrong, or the bot is not in that chat; …"), and a
  misspelt member names the right one (`bot.sendMessage` → "did you mean bot.send_message?").

## Package layout

The top level holds only `Bot`, `AsyncBot`, `InputFile` and the version; everything else is in `tgforge.types`,
`tgforge.errors`, `tgforge.enums`, `tgforge.updates`, `tgforge.router`, `tgforge.webhook`, `tgforge.context`
(`Context`), `tgforge.state` (the storages and the `bot.state(...)` handles), `tgforge.state.redis` (with the
`redis` extra), `tgforge.utils.html`, `tgforge.utils.keyboards`, `tgforge.utils.broadcast` (`BroadcastReport`) and
`tgforge.testing` (`MockBot`, `AsyncMockBot`). A method that tgforge does not know yet is one call away: `bot.call("newMethod", chat_id=CHAT_ID)` returns the plain
decoded JSON.

## Versioning

`tgforge X.Y.Z` follows **Telegram Bot API X.Y**; `Z` counts tgforge releases for that Bot API version. `tgforge.BOT_API_VERSION` tells which one you have. Details: [DEC-002](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/DECISIONS.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
