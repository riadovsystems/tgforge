# Writing Telegram bots with tgforge

A guide for AI agents (and people) writing a bot **with** tgforge. It ships inside the package, so it matches the
installed version: `python -m tgforge agents` prints it, `python -m tgforge agents -o AGENTS.md` writes it into a bot
project (as shipped, in UTF-8; a shell's `>` may re-encode it, as Windows PowerShell 5.1 does). Every list below is
generated from the installed code; the code blocks are run by tgforge's own tests.

## The mental model

- **One `bot` object.** `Bot` is sync: handlers are plain `def` and run in worker threads. `AsyncBot` is async: handlers
  are `async def` and every call is awaited. Both have the same names and parameters; pick one per bot.
- **Names are the Bot API's, in snake_case.** `sendMessage` → `bot.send_message`, parameters exactly as in the
  [Bot API docs](https://core.telegram.org/bots/api); only Python clashes are renamed (`from` → `from_user`). The
  target comes first, then the content, both positional; everything else is keyword-only:
  `bot.send_message(42, "Hi", disable_notification=True)`, `bot.ban_chat_member(chat_id, user_id)`. A method that
  takes an `inline_message_id` has the content first: `bot.edit_message_text("New", chat_id, message_id)` or
  `bot.edit_message_text("New", inline_message_id=id)`; an answer is positional too:
  `bot.answer_callback_query(callback_query.id, "Done")`.
- **Received objects are plain typed data.** `Message`, `CallbackQuery` and the rest have fields, no methods. To act
  on one, call the bot: a **shortcut** takes the received object and reads the chat, message or query id from it
  (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, text="Done")`, `bot.edit_text(message, text=…)`).
- **Handlers are decorators with filters as keyword arguments.** `@bot.on_message(commands="start")`,
  `@bot.on_callback_query(prefix="order:")`. Handlers of a kind are tried in registration order; the first whose
  filters all pass handles the update. A handler takes the payload (`message`, `callback_query`, …) and optionally a
  second positional parameter, `context` (`context.state`, `context.data`, `context.user`, `context.chat`,
  `context.bot`).
- **Conveniences are on by default**, each with an off switch: callback queries answered after the handler, "message
  is not modified" ignored by the edit shortcuts, albums delivered as one update, flood waits retried.

## A complete bot

Put the handlers in a function that takes the bot; build the real bot under `__main__`. Tests then give the same
function a `MockBot` (see "Testing").

```python
"""Support bot: /start shows two buttons; "Ask a question" starts a one-step dialog."""

import os

from tgforge import Bot
from tgforge.context import Context
from tgforge.types import CallbackQuery, Message
from tgforge.utils.keyboards import button, inline_keyboard


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        keyboard = inline_keyboard([button("Ask a question", data="ask"), button("Opening hours", data="hours")])
        bot.reply_to(message, "Hi! How can I help?", reply_markup=keyboard)

    @bot.on_callback_query(data="hours")
    def hours(callback_query: CallbackQuery) -> None:
        bot.answer_callback(callback_query, text="Mon-Fri, 9:00-18:00", show_alert=True)

    @bot.on_callback_query(data="ask")
    def ask(callback_query: CallbackQuery, context: Context[Bot]) -> None:
        context.state = "question"
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text="Send your question in one message.")
        # no answer_callback(...): the bot answers the query after the handler

    @bot.on_message(commands="cancel", state="*")  # before `question`: the first match wins
    def cancel(message: Message, context: Context[Bot]) -> None:
        context.state = None
        bot.answer_to(message, "Cancelled.")

    @bot.on_message(state="question", content="text")
    def question(message: Message, context: Context[Bot]) -> None:
        context.state = None  # the dialog is over
        context.data["last_question"] = message.text
        bot.reply_to(message, "Thanks! We answer within a day.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```

`run_polling()` runs until Ctrl+C or `bot.stop_polling()` (on Windows, Ctrl+C during the long-poll request takes
effect when it returns, within the polling `timeout`, 10 s by default; on Linux and macOS at once); `run_webhook(url)`
serves a webhook behind a reverse proxy, and `bot.process_update(body)` hands one update from your own web framework to
the handlers. A big bot splits its
handlers into modules with `tgforge.router.Router` (same decorators) and `bot.include(router)`; a router's handlers
reach the bot as `context.bot`. Keep an exposed port of `run_webhook` behind the proxy: its own limits (150
connections per client address, 5 s for the request head) make a flood of slow connections cheaper, not harmless.

## Handlers and filters

All given filters must pass; a list means any of its values. A wrong value (`chat_type="privat"`) fails when the
decorator runs, not when an update arrives. For a condition no filter covers, use `func=`.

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

Each decorator takes only the filters that make sense for its kind:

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

Optional fields are `None` when absent: `message.text` for a photo, `message.from_user` in a channel,
`callback_query.message` for an old message. Check before use; the types say which fields can be `None`.

## State

`context.state` (a `str` or `None`) and `context.data` (a `dict`) belong to the update's user in that chat, are saved
after the handler returns (not when it raises), and are matched by the `state=` filter: a name, a list of names, `""`
for no state, `"*"` for any. Outside a handler, `bot.state(user_id=…)` (`.get()`, `.set(...)`, `.clear()`,
`.get_data()`, `.update_data(...)`) reads and writes the storage directly. State lives in memory by default;
`storage=SqliteStorage("bot.sqlite3")` (from `tgforge.state`) keeps dialogs across restarts. A key expires 30 days
after its last write and a record is at most 1 MiB (a larger one raises `StateTooLarge`): `state_ttl=` /
`max_state_size=` of the bot change that, `ttl=` / `max_record_size=` of the storage win over them, `None` turns each
off. `RedisStorage` (`tgforge.state.redis`) keys are `tgforge:<bot id>:<chat id>:<user id>`; cap Redis memory with the
server's `maxmemory` and `maxmemory-policy noeviction`. `bot.data` is a plain `dict` for bot-wide objects
(configuration, a database pool), never stored.

## Keyboards and HTML

`tgforge.utils.keyboards` builds keyboards: `button(text, data=…)` (or `url=`, …), `inline_keyboard(buttons,
columns=…)`, `reply_keyboard(...)`, `pagination(page, pages, prefix=…)` and `page_of(items, page, per_page=…)`.
Callback `data` is at most 64 bytes: keep ids in it (`"order:42"`) and read them back with `prefix=`.
`tgforge.utils.html` escapes user text and builds markup for `parse_mode="HTML"`.

```python
from tgforge.types import InlineKeyboardMarkup
from tgforge.utils import html
from tgforge.utils.keyboards import page_of, pagination

ORDERS = list(range(1, 12))  # order numbers, from your database
PER_PAGE = 4
PAGES = (len(ORDERS) + PER_PAGE - 1) // PER_PAGE


def orders_page(page: int) -> InlineKeyboardMarkup:
    numbers = page_of(ORDERS, page, per_page=PER_PAGE)
    rows = [[button(f"Order #{number}", data=f"order:{number}")] for number in numbers]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="orders:")])


def register_orders(bot: Bot) -> None:
    @bot.on_message(commands="orders")
    def orders(message: Message) -> None:
        name = message.from_user.first_name if message.from_user else "there"
        text = html.join(["Hi, ", html.bold(name), "! Your orders:"])  # the name is escaped
        bot.reply_to(message, text, parse_mode="HTML", reply_markup=orders_page(1))

    @bot.on_callback_query(prefix="orders:")
    def turn_page(callback_query: CallbackQuery) -> None:
        page = int((callback_query.data or "orders:1").removeprefix("orders:"))
        if callback_query.message is not None:  # the same page again: "not modified", ignored
            bot.edit_text(callback_query.message, text=f"Page {page}", reply_markup=orders_page(page))
```

## Errors

An error answer from Telegram raises a subclass of `TelegramError` (`tgforge.errors`) for its code (`BadRequest`,
`Forbidden`, …). Every error text found in the Bot API server's sources has a named class, a subclass of that one,
whose message ends with what to do (any other text raises the class for its code): the table below lists the ones bots
meet most, the errors reference all of them. Catch the class, never match the message text. An exception in a handler goes to `@bot.on_error` (`(error, update)` or
`(error, update, context)`) and dispatching goes on; without one it is logged.

```python
import logging

from tgforge.errors import BotBlocked, ChatNotFound
from tgforge.types import Update

log = logging.getLogger("support_bot")


def notify(bot: Bot, chat_id: int, text: str) -> bool:
    """Tell one customer that their order changed; False when the chat can no longer get messages.

    For many chats at once, use bot.broadcast(...) (see "Long texts, mass sends, albums, throttling").
    """
    try:
        bot.send_message(chat_id, text)
    except (BotBlocked, ChatNotFound):
        return False  # drop this subscriber
    return True


def register_errors(bot: Bot) -> None:
    @bot.on_error
    def on_error(error: Exception, update: Update | None) -> None:
        if isinstance(error, BotBlocked):
            return  # the user blocked the bot: nothing to tell them
        log.error("update %s failed", update.update_id if update else None, exc_info=error)
```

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

## Shortcuts

Methods of the bot that take a received object; the other parameters are those of the method they call.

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

## Long texts, mass sends, albums, throttling

- **Long texts:** `split=True` on `send_message`, on the `send_<media>` methods with a caption and on `reply_to` /
  `answer_to` sends a text over 4096 characters (a caption over 1024) as several messages, cut at paragraphs, HTML
  tags closed and reopened, and returns the list of them.
- **Mass sends:** `bot.broadcast(chat_ids, send)` calls `send(chat_id)` for each chat, or `bot.broadcast(chat_ids,
  copy=message)` copies one prepared message; it is paced under Telegram's limits, waits out `429`s, goes on past
  failures and returns a report (`sent`, `blocked`, `failed`). Start it from a handler with `bot.run_in_background`.
  `rate_limit=True` paces every other send of the bot too (off by default; most bots never need it).
- **Albums:** with `collect_albums=True` (the default) photos and videos sent together reach `on_message` once, the
  first part as `message` and every part in `context.album`.
- **Throttling:** `throttle=N` on a decorator runs the handler at most once per `N` seconds per user in a chat; the
  first update dropped in each window goes to `@bot.on_throttled`.

```python
TERMS = "\n\n".join(f"{number}. " + "Orders ship within two days of payment. " * 30 for number in range(1, 6))
STAFF = {1001}  # user ids allowed to announce
SUBSCRIBERS = [1001, 1002, 1003]  # from your database


def from_staff(message: Message) -> bool:
    return message.from_user is not None and message.from_user.id in STAFF


def send_announcement(bot: Bot, text: str) -> None:
    report = bot.broadcast(SUBSCRIBERS, lambda chat_id: bot.send_message(chat_id, text))
    log.info("announcement: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))


def register_more(bot: Bot) -> None:
    @bot.on_message(commands="terms")
    def terms(message: Message) -> None:
        bot.reply_to(message, TERMS, split=True)  # several messages, the reply on the first

    @bot.on_message(commands="announce", func=from_staff, throttle=60)
    def announce(message: Message) -> None:
        text = (message.text or "").removeprefix("/announce").strip()
        bot.run_in_background(send_announcement, bot, text)  # returns at once

    @bot.on_throttled
    def slow_down(message: Message) -> None:
        bot.answer_to(message, "One announcement a minute, please.")

    @bot.on_message(content="photo")
    def photos(message: Message, context: Context[Bot]) -> None:
        album = context.album or [message]
        bot.reply_to(message, f"Got {len(album)} photos")
```

## Bot options

Given once to `Bot(...)` / `AsyncBot(...)`; defaults such as `parse_mode` fill every call that leaves them out, an
explicit argument wins.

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
| `state_ttl` | `2592000` | Seconds after its last write a state expires, unless the storage has `ttl=` (`None`: never). |
| `max_state_size` | `1048576` | The largest encoded state record in bytes, unless the storage sets one (`None`: no limit). |
| `parse_mode` | `None` | Default `parse_mode` of every call (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` turns link previews off in every call. |
| `link_preview_options` | `None` | Default `link_preview_options` of every call (not together with `link_preview`). |
| `protect_content` | `None` | Default `protect_content` of every call. |
| `disable_notification` | `None` | Default `disable_notification` of every call. |

<!-- /generated -->

The conveniences on by default, and how to switch each off:

<!-- generated: switches -->

| Switch | Default | Off | What it does |
|---|---|---|---|
| `safe_edits` | `True` | `False` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | `False` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | `False` | Dispatch an album once, its parts in `context.album`. |
| `flood_retries` | `3` | `0` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |

<!-- /generated -->

## AsyncBot and long work

On `AsyncBot` every handler is `async def` and every call is awaited; never block the event loop (no `time.sleep`, no
`requests`, no sync database driver in a handler): await an async library or `asyncio.to_thread(...)`. Work that takes
long (a report, a big download, an external API) goes to `bot.run_in_background(function, *args)` on both bots: it
returns at once (not awaited), runs a plain `def` in a thread on `Bot` and an `async def` as a task on `AsyncBot`, gets
no `context` (pass it what it needs) and sends its exception to `on_error` with `update=None`. Updates of one user in
one chat that use state run one at a time, under a lock held to the end of the update (error handler included): on
`Bot` from the first read of `context.state` / `context.data` or a `state=` check; on `AsyncBot` as soon as the
handler declares `context` or a `state=` check runs. Long work under that lock stalls the user's next update, another
reason to move it out.

```python
import asyncio

from tgforge import AsyncBot


async def build_report(bot: AsyncBot, chat_id: int) -> None:
    await asyncio.sleep(0)  # the slow part, awaited
    await bot.send_message(chat_id, "Report: 3 orders today")


def register_reports(bot: AsyncBot) -> None:
    @bot.on_message(commands="report")
    async def report(message: Message) -> None:
        await bot.reply_to(message, "Building the report...")
        bot.run_in_background(build_report, bot, message.chat.id)


async def main() -> None:
    async with AsyncBot(os.environ["BOT_TOKEN"]) as bot:
        register_reports(bot)
        await bot.run_polling()


if __name__ == "__main__":
    asyncio.run(main())
```

## Health check

`bot.health()` tells whether long polling is alive, on both bots a plain method (never awaited) callable from any
thread. It returns a frozen `tgforge.health.HealthStatus`: `running` (`run_polling` is in its loop), `last_poll_at`
(the UTC time of the last answered `getUpdates`, `None` before the first), `age` (seconds since it) and `healthy`
(`running` and `age` within the window). Every answered `getUpdates` counts, an empty one too; a failed or retried one
does not. The default window is `2 * (timeout + 30)` seconds, 80 with the default long poll, so a network hiccup with
a backoff pause or two never flaps; `bot.health(window=…)` takes another. Webhooks have no health status.

`run_polling(health_port=8080)` also serves it over HTTP while polling runs (off by default): `GET /health` answers
200 `ok <age>` when healthy, otherwise 503 `stale <age>` (`stale never` before the first answer); any other path is
404, any other method 405, and nothing else is served (no token, no update). `health_window=` sets its window. It
listens on `127.0.0.1`, which is enough for Docker's `healthcheck`: it runs inside the container. Slim images have no
`curl`, so probe with Python, whose `urlopen` fails on the 503:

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

Docker then shows the container as unhealthy but does not restart it by itself; `restart: always` restarts a process
that exits, as one does when `run_polling` raises `Unauthorized` or `Conflict`. Never publish the health port (no
`ports:` entry, no firewall opening): nothing outside the container needs it. Pass `health_host="0.0.0.0"` only for a
probe from another container on the same Docker network; it binds every interface of the container, and the answer
says to anyone who reaches it whether the bot polls.

## Testing

`tgforge.testing.MockBot` (`AsyncMockBot` for `AsyncBot`) is the real bot over a fake Bot API: no request leaves the
process. Every call is recorded in `bot.calls` as `Call(method, params)` (`method` in snake_case, a shortcut recorded
as the method it calls) and gets a plausible answer; `bot.set_answer(method, result)` and `bot.set_error(method,
error)` choose one; `bot.set_file(file_id, data)` makes a file downloadable (`get_file` and `bot.download`).
`feed_message(text, user_id=…)`, `feed_callback_query(data, user_id=…)` and `feed_update(data)` dispatch an update
through middleware, filters, handlers and conveniences and return when the handler is done (awaited on
`AsyncMockBot`); a handler's exception is raised out of `feed_*` unless `on_error` takes it. `flush_albums()`
dispatches the album parts held. As on a webhook, an update whose `update_id` was fed before is skipped: give each
hand-written update its own id (those `feed_message` and `feed_callback_query` make start at 1 000 000 000). With pytest, these are ordinary test functions:

```python
import io

from tgforge.testing import AsyncMockBot, MockBot

USER_ID = 1001


def test_question_dialog() -> None:
    bot = MockBot()
    register(bot)
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_callback_query("ask", user_id=USER_ID)
    bot.feed_message("Do you deliver on Sundays?", user_id=USER_ID)
    assert [call.method for call in bot.calls] == [
        "send_message",
        "edit_message_text",
        "answer_callback_query",  # the auto-answer
        "send_message",
    ]
    assert bot.calls[-1].params["text"] == "Thanks! We answer within a day."
    assert bot.state(user_id=USER_ID).get() is None


def test_blocked_user_is_dropped() -> None:
    bot = MockBot()
    bot.set_error("send_message", BotBlocked)
    assert notify(bot, USER_ID, "Your order shipped") is False


def test_errors_reach_on_error() -> None:
    bot = MockBot()
    register(bot)
    register_errors(bot)
    bot.set_error("send_message", BotBlocked)
    bot.feed_message("/start", user_id=USER_ID)  # does not raise: on_error took it


async def test_report_in_background() -> None:
    bot = AsyncMockBot()
    register_reports(bot)
    await bot.feed_message("/report", user_id=USER_ID)
    await bot.close_client()  # waits for the background work
    assert [call.params["text"] for call in bot.calls] == ["Building the report...", "Report: 3 orders today"]


def test_downloaded_file() -> None:
    bot = MockBot()
    bot.set_file("doc-1", b"name,qty\nsoap,3\n")  # get_file("doc-1") and bot.download of it now work
    assert bot.download("doc-1") == b"name,qty\nsoap,3\n"
    saved = io.BytesIO()
    bot.download("doc-1", save_to=saved)  # a path works too
    assert saved.getvalue() == b"name,qty\nsoap,3\n"
```

## What not to do

- No methods on received objects: not `message.reply(...)`, `message.answer(...)`, `callback_query.answer()`, but
  `bot.reply_to(message, ...)`, `bot.answer_to(message, ...)`, `bot.answer_callback(callback_query, ...)`.
- No aiogram or pyTelegramBotAPI idioms: no `Dispatcher`, `@dp.message(...)`, `@bot.message_handler(...)`, `F`
  filters (`F.text == "hi"`), filter objects or `types.Message` imports from other libraries. Filters are keyword
  arguments (`text="hi"`); anything else is `func=`.
- No content before the target where the target is positional, and nothing past a method's positional part by
  position: `bot.send_message(text, chat_id=chat_id)` is an error; write `bot.send_message(chat_id, text)`, the rest by
  keyword. Check the signature: `python -m tgforge doc <name>`.
- No camelCase (`bot.sendMessage`, `message.from`): snake_case, `message.from_user`.
- No short names: not `ctx`, `msg`, `cb`, `query` as parameters or variables, but `message`, `callback_query`,
  `inline_query`, `update`, `error`, `context`.
- No `async def` handler on `Bot` and no plain `def` handler on `AsyncBot` (a `TypeError` at decoration).
- No blocking work in an `AsyncBot` handler and no long work in any handler: `bot.run_in_background(...)`.
- No splitting long texts by hand (and no catching `MessageIsTooLong` to retry shorter): `split=True`.
- No hand-written loop sending to many chats (`for chat_id in subscribers: bot.send_message(...)`): it hits flood
  limits and stops at the first blocked user; `bot.broadcast(...)`.
- No token in code, logs, messages or exceptions: read it from the environment (`os.environ["BOT_TOKEN"]`) or a
  secret store; tgforge never logs it.
- No answering a callback query only to stop the spinner, and no catching `MessageNotModified` around `edit_text`: the
  conveniences do both. Parse no `/command` by hand: `commands=`, and `message.start_payload` for deep links.
- No `bot.call("sendMessage", ...)` for a method tgforge has; `bot.call` is for a method newer than the installed
  version. No imports from `tgforge._generated` or other private modules.
- No second polling process for the same token (`TerminatedByOtherGetUpdates`): one process polls, or use a webhook.

## Where to look things up

- `python -m tgforge doc <name>`: the signature, every parameter, a hand-written example and the docs link of a
  method (`send_message`, also `sendMessage`), shortcut (`reply_to`), bot member (`run_polling`), decorator
  (`on_message`), type (`Message`), enum (`ChatType`), error (`ChatNotFound`) or helper (`html.bold`), offline, for
  the installed version.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt): a table of contents of small per-topic files (a section of this
  guide, a page of the site, a part of the reference), each at most 48 KB;
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) is all of them in one file.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): complete bots (commands and keyboards,
  dialogs with state, `AsyncBot`, routers, albums and downloads, webhooks, broadcasts, inline mode), each tested with
  `MockBot`. They build `bot` at module level to stay short (their tests patch `tgforge.Bot`); in a project, put the
  handlers in `register(bot)` as above.
