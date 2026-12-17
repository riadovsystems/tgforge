# Handling updates

Handlers are registered with `on_<kind>` decorators, one per update kind (`on_message`, `on_callback_query`,
`on_inline_query`, `on_chat_member`, …). A handler takes the payload of the update: the `Message`, the
`CallbackQuery`, and so on. Filters are keyword arguments of the decorator. Handlers of a kind are tried in
registration order; the first one whose filters all pass handles the update.

The examples use `TOKEN`, your bot's token from @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, as in [the complete
bot](https://tgforge.riadov.app/#a-complete-bot)), `CHAT_ID` and `USER_ID`, the ids of a chat and a user the bot knows,
and `SECRET`, the secret token of the webhook, a random string of your own.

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

## Routers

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

## Middleware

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

## Errors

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

An error answer from Telegram raises a subclass of `TelegramError` for its code (`BadRequest`, `Forbidden`, …). Every
error text found in the Bot API server's sources has a class of its own, whose message ends with what to do (any other
text raises the class for its code); the ones bots meet most:

<!-- generated: errors -->

| Error | Base | Telegram says | What to do |
|---|---|---|---|
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients. |
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage\*: send a new message instead. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_&lt;media&gt; with a caption, reply_to, answer_to), which sends several messages. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | The text is not valid for parse_mode: escape &lt;, &gt; and &amp; in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator. |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted). |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” or “button_url_invalid” | An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | The message_id is not a message of this chat: take message ids from updates of that same chat. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | forward_message can't forward the message: it has protected content (has_protected_content of the chat or the message; the chat-wide case says so in the text), is a service message or self-destructing media, or is content the bot may not send to chat_id (photos, polls, ... without that right there). forward_messages and copy_messages answer "Messages can't be forwarded" when none of the messages can be sent. A bot may still copy protected content with copy_message (MessageCantBeCopied lists what can't be copied); otherwise send the content anew with the matching send_\* method where one exists, or give the bot that right in chat_id. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Add the bot to the chat first (as an administrator to post in a channel), then retry. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | The user's account was deleted: remove them from your recipients. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending. |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook. |

The other 945 named errors, from Telegram's error catalogue, are in the [errors
reference](https://tgforge.riadov.app/reference/errors/), each with what to do.

<!-- /generated -->

Tell the failures of a call apart by class: `TelegramError`, Telegram refused and nothing was done; `NetworkError` /
`TimedOut` (`TransportError`), no answer arrived and the call may have been done; `BadResponse` (`TransportError`),
something other than the Bot API answered; `UndecodableResult`, the call was done but its result does not decode (a
Bot API addition newer than this release): never repeat it, `error.raw` holds the result as plain JSON, as
`bot.call(...)` returns it.

## Context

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

## State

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

## Storages

State lives in the bot's storage, `storage=` of `Bot(...)` / `AsyncBot(...)`. The default `MemoryStorage()` keeps it in
the process, lost on restart. `SqliteStorage` keeps it in an SQLite database file (standard library, no server), so a
restarted bot continues the dialogs; the file may hold your own tables too. Both work with both bots (`AsyncBot` runs
SQLite in a worker thread). The bots never close a storage: whoever made it does (`close()`, or a `with` block).

Expiry is on by default: every built-in storage forgets a key's state and data 30 days after its last write
(`DEFAULT_STATE_TTL`), so abandoned dialogs do not pile up. `ttl=` (seconds) sets another time, `ttl=None` turns expiry
off: state is dialog state, so keep what must live forever in your own database, or pass `ttl=None`. A state record is
at most 1 MiB once encoded (`DEFAULT_MAX_RECORD_SIZE`, `max_record_size=` on the storage, `None` for no limit); a
larger one raises `StateTooLarge` (from `tgforge.state`) before anything is written, so the stored record stays as it
was.

The bot has the same two limits, `state_ttl=` and `max_state_size=` of `Bot(...)` / `AsyncBot(...)`, with the same
defaults and `None` to turn each off. A value given to the storage wins over the bot's, the bot's over the default: the
bot hands its values to a built-in storage for the options the storage was not given (the `MemoryStorage` it makes by
default too). Bots sharing one storage must then give the same values, or the second one raises `ValueError` when it is
created. A storage of your own keeps its own expiry; `max_state_size=` still applies to it.

```python
from tgforge.state import SqliteStorage

storage = SqliteStorage("bot_state.sqlite3", ttl=7 * 24 * 3600)  # forget dialogs untouched for 7 days
shop_bot = Bot(TOKEN, storage=storage, max_state_size=64 * 1024)  # the storage's ttl=, the bot's size limit
```

Redis needs the extra, `pip install "tgforge[redis]"`, and lives in its own module: `RedisStorage` takes a
`redis.Redis` client (both bots; `AsyncBot` runs it in a worker thread), `AsyncRedisStorage` a `redis.asyncio.Redis`
client (`AsyncBot` only). Redis itself expires the keys (`SET … PX`).

```python
import redis
import redis.asyncio

from tgforge.state.redis import AsyncRedisStorage, RedisStorage

redis_bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(host="localhost"), ttl=24 * 3600))
async_redis_bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis(), prefix="shop:"))
```

Several bots may share one storage (one SQLite file, one Redis database): every key starts with the bot's id, the part
of the token before `:`, so their dialogs never mix. A token without an integer id there is a `ValueError` when the bot
is created. In Redis the key is `tgforge:<bot id>:<chat id>:<user id>`: the bot id comes from the token and never
changes, unlike the bot's username; `prefix=` replaces only `tgforge:`, the bot id stays.

Redis has no memory limit per key prefix: cap the memory of the whole server with `maxmemory`, and set
`maxmemory-policy noeviction`, so a full server refuses writes (a write raises) instead of silently dropping dialogs.
When the project's Redis user is restricted by an ACL key pattern, the pattern must cover the prefix, e.g.
`~tgforge:*` (or set `prefix=` to fit the pattern).

A storage of your own is three methods over bytes, `get(key)`, `set(key, value)` and `delete(key)` (`async def` for
`AsyncBot`): tgforge owns the record format and the key (`tgforge.state.Storage` / `AsyncStorage`).

## Long polling

```python
bot.run_polling()
```

`run_polling()` runs until `bot.stop_polling()` (from a handler or another thread) or Ctrl+C. It asks Telegram only for
the update kinds that have handlers (`allowed_updates=` to choose yourself), retries network failures and `429` / `5xx`
answers with backoff, and stops with the error on a wrong token (`Unauthorized`) or a second instance (`Conflict`).
Updates are handled by `workers=2` threads at a time (`workers=1` for one after another); stopping waits for the
handlers in flight and confirms the handled updates, so none is delivered twice. On Windows, Ctrl+C during the long-poll
request takes effect when the request returns, within the polling `timeout` (10 s by default); on Linux and macOS at
once.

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

## AsyncBot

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

## Webhook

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
