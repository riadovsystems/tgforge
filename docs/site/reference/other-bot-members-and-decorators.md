# Other bot members and decorators

The handler decorators, running the bot, routers, state and the conveniences on `Bot` / `AsyncBot`.

### `broadcast` { #broadcast }

Bot member; awaited on AsyncBot.

```python
bot.broadcast(
    chat_ids: Iterable[_ChatIdT],
    send: Callable[[_ChatIdT], object] | None = None,
    /,
    *,
    copy: Message | None = None,
) -> BroadcastReport
```

Send to many chats, one after another, and report who got it:

```python
report = bot.broadcast(user_ids, copy=post)  # post: a Message, copied with its media and buttons

def send(chat_id):
    bot.send_photo(chat_id, photo, caption="New in stock")

report = bot.broadcast(user_ids, send)
forget(report.blocked)
```

Pass exactly one of `send`, a plain `def` called with each chat id that makes any send, and `copy=`, a [`Message`](types.md#Message) sent to each chat with [`copy_message`](bot-api-methods.md#copy_message) (media, caption and buttons kept). The messages are paced by the bot's rate limiter (1 per second per chat, 20 per minute per group, 30 per second in all) whether or not `rate_limit=` is on. A [`TooManyRequests`](errors.md#TooManyRequests) waits its full `retry_after` (no `max_retry_after` cap: a broadcast is a background job) and the chat is tried again, up to `flood_retries` times; then it goes to `failed`. These are the only flood retries: the calls the broadcast makes, `send`'s included, skip the bot's usual ones. A retry calls `send` again from the start, so a `send` of several messages may repeat the ones before the refused one.

A chat whose user blocked the bot or is gone, or where the bot cannot write ([`BotBlocked`](errors.md#BotBlocked), [`UserDeactivated`](errors.md#UserDeactivated), [`BotKicked`](errors.md#BotKicked), [`ChatNotFound`](errors.md#ChatNotFound), [`CantInitiateConversation`](errors.md#CantInitiateConversation)), goes to `blocked`; any other [`TelegramError`](errors.md#TelegramError) or [`TransportError`](errors.md#TransportError) to `failed` with the error; either way the broadcast goes on. With `copy=`, [`ChatNotFound`](errors.md#ChatNotFound) goes to `failed`: it may mean the bot lost the source chat, not the recipient's. An [`UndecodableResult`](errors.md#UndecodableResult) (the send was done, only its answer is unreadable) counts the chat as `sent`, with a warning. Returns a [`BroadcastReport`](conveniences.md#broadcast.BroadcastReport).

Any other exception (a bug in `send`, Ctrl+C, a cancellation) stops it and is raised with the report so far as its `broadcast_report` attribute, so a retry can skip chats that already got the message:

```python
try:
    report = bot.broadcast(user_ids, copy=post)
except Exception as error:
    done = set(error.broadcast_report.sent)
```

A broadcast to many chats takes minutes (1 000 chats: at least 34 s). From a handler, run it with `bot.run_in_background(bot.broadcast, user_ids, copy=post)` so the handler returns at once.

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) it is awaited (`report = await bot.broadcast(user_ids, copy=post)`) and `send` is an `async def` (`await bot.send_photo(chat_id, photo)` inside); [`run_in_background`](#run_in_background) runs it as a task of its own.

### `call` { #call }

Bot member; awaited on AsyncBot.

```python
bot.call(method: str, /, **params: Any) -> Any
```

Call any Bot API method by its name from the docs, e.g. one added to Telegram after this release.

`method` is the docs name (`"sendMessage"`, not [`send_message`](bot-api-methods.md#send_message)); `params` are passed by their docs names, and those left at `None` are dropped. Encoding, uploads ([`InputFile`](types.md#InputFile) at the top level or nested in structs) and errors are the same as for the generated methods. The result is the plain decoded JSON of `result` (`dict`, `list`, `str`, `int`, `bool`…), not a typed object:

```python
result = bot.call("sendMessage", chat_id=chat_id, text="Hi")
result["message_id"]
```

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) it is awaited: `result = await bot.call("sendMessage", chat_id=chat_id, text="Hi")`.

### `close_client` { #close_client }

Bot member; awaited on AsyncBot.

```python
bot.close_client() -> None
```

Close the HTTP client if the bot created it; a client passed as `client=` is left open.

Waits first until the work of [`run_in_background`](#run_in_background) is done: its threads on [`Bot`](other-classes-and-functions.md#Bot), its tasks on [`AsyncBot`](other-classes-and-functions.md#AsyncBot), where it is awaited. Not named `close`: `close` and [`log_out`](bot-api-methods.md#log_out) are Bot API methods (`bot.close()` closes the bot instance on the Bot API server).

### `data` { #data }

Bot member.

```python
bot.data: dict[str, Any]
```

A plain `dict` for objects the whole bot shares (a database pool, configuration), the same object for the bot's lifetime: kept in this process only, never written to the storage and not locked. Per-user dialog data is `context.data`:

```python
bot.data["db"] = connect()

@bot.on_message()
def handle(message, context):
    context.bot.data["db"].save(message.text)
```

### `deep_link` { #deep_link }

Bot member; awaited on AsyncBot.

```python
bot.deep_link(payload: str | None = None, *, group: bool = False) -> str
```

The `t.me` link that opens this bot with `/start <payload>`:

```python
link = bot.deep_link("ref_42")  # https://t.me/<username>?start=ref_42

@bot.on_message(commands="start")
def start(message):
    if message.start_payload == "ref_42":
        ...
```

`group=True` makes a link that adds the bot to a group (`?startgroup=`); the group then gets `/start@<username> <payload>`. Without `payload` the link opens the bot (or, with `group=True`, picks a group) with no payload. `payload` is 1-64 characters of `A-Z`, `a-z`, `0-9`, `_` and `-` (`ValueError` otherwise). The username comes from one `get_me()`, made on the first call that needs it and cached for the bot's lifetime (the same one `commands=` uses). Awaited on [`AsyncBot`](other-classes-and-functions.md#AsyncBot) (`link = await bot.deep_link("ref_42")`), as its first call may make that `get_me()`.

### `download` { #download }

Bot member; awaited on AsyncBot.

```python
bot.download(
    file: str | File | _HasFileId,
    /,
    *,
    save_to: str | os.PathLike[str] | IO[bytes] | None = None,
) -> bytes | None
```

Download a file the bot received: its bytes, or, with `save_to=`, nothing, the file streamed there in chunks:

```python
data = bot.download(message.photo[-1])
bot.download(message.document, save_to="report.pdf")
```

`file` is a `file_id`, a [`File`](types.md#File) from [`get_file`](bot-api-methods.md#get_file) (its `file_path` is used, no second [`get_file`](bot-api-methods.md#get_file)) or any received object with a `file_id` ([`PhotoSize`](types.md#PhotoSize), [`Document`](types.md#Document), [`Voice`](types.md#Voice), [`Sticker`](types.md#Sticker), …); for the others one [`get_file`](bot-api-methods.md#get_file) is made first. `save_to` is a path or a binary file object opened for writing (`open(path, "wb")`, `io.BytesIO()`). A path is written to a `.part` file beside it and moved over it only when the whole file arrived, so a failed download leaves nothing at the path; a file object gets the chunks as they arrive, so after a failure it may hold part of the file.

The download URL contains the token, so it is never returned, logged or put in an exception. A request that never left the bot is retried like any call (`connect_retries=`), and a [`TooManyRequests`](errors.md#TooManyRequests) answer to the download is waited out and the download started again, as for any call (`flood_retries=`, `max_retry_after=`; `retry_after` from the answer or its `Retry-After` header); nothing else is retried. Failures raise [`TransportError`](errors.md#TransportError) (`method="download"`) or the [`TelegramError`](errors.md#TelegramError) of the answer ([`NotFound`](errors.md#NotFound) for a 404). Telegram serves files of up to 20 MB this way. With a local Bot API server started with `--local`, [`get_file`](bot-api-methods.md#get_file) gives a path on that server's disk: that is a `ValueError` here, read the file from the disk.

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) it is awaited (`data = await bot.download(message.photo[-1])`); file writes run in a worker thread (`asyncio.to_thread`), except into an `io.BytesIO`, so the event loop is not blocked, and a cancelled download removes its `.part` file like a failed one.

### `health` { #health }

Bot member.

```python
bot.health(*, window: float | None = None) -> HealthStatus
```

The health of long polling now: a plain method on both bots, never awaited, callable from any thread (a health check, a watchdog, a handler):

```python
status = bot.health()
if not status.healthy:
    print("stale for", status.age, "s; polling:", status.running)
```

`running` is true while [`run_polling`](#run_polling) is in its loop, false after [`stop_polling`](#stop_polling) or once polling ends on an error ([`Unauthorized`](errors.md#Unauthorized), [`Conflict`](errors.md#Conflict)); `last_poll_at` (UTC) and `age` (seconds, monotonic) are those of the last `getUpdates` it got an answer to, an empty batch too, `None` before the first; a failed or retried one does not count. `healthy` is `running` and `age` at most `window` seconds. The default window is twice the long-poll `timeout` plus the 30 s backoff cap (80 s with `timeout=10`), so a flaky network that heals within a couple of backoff pauses never reports unhealthy; a window shorter than `timeout` plus 30 s would flap. Fetching waits while every worker is busy, so handlers holding all of them make the bot unhealthy too, as it takes no updates then.

### `include` { #include }

Bot member.

```python
bot.include(router: Router, /) -> None
```

Add the handlers of `router` (and of the routers it includes) here, in their order.

They are tried as if they were registered at this point: after the bot's handlers registered before the call, before those registered after it. Each handler and `func=` must be of the kind this bot takes (a `TypeError` naming it otherwise, and nothing is added); a router that is already in this bot, directly or inside another router, is a `ValueError`. The same router may be included into several bots. Once included, the router takes no new handlers.

### `middleware` { #middleware }

Decorator.

```python
bot.middleware(middleware: _Middleware, /) -> _Middleware
```

Register a middleware that wraps the handling of every update; use as `@bot.middleware`.

It is called with `(update, call_next)` for every update, those of a kind this version does not know and those no handler matches included. `call_next()` runs the next middleware or, after the last one, the first matching handler; it takes no arguments and returns `None`, and calling it a second time for the same update is a `RuntimeError`. Not calling it skips the update. The first registered middleware is the outermost. A middleware that declares a third positional parameter gets `context`, the [`Context`](other-classes-and-functions.md#Context) of the update, the same object the handler and the error handler get. On [`Bot`](other-classes-and-functions.md#Bot) it is a plain `def`; on [`AsyncBot`](other-classes-and-functions.md#AsyncBot) an `async def` that does `await call_next()`. The wrong kind, or a function that does not take two or three positional arguments (the third without a default), is a `TypeError` here. Returns the middleware unchanged.

### `on_business_connection` { #on_business_connection }

Decorator.

```python
bot.on_business_connection(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[BusinessConnection], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_BusinessConnectionHandler], _BusinessConnectionHandler]
```

Register a handler of `business_connection` updates: The bot was connected to or disconnected from a business account, or a user edited an existing connection with the bot

The handler is a plain `def` taking the [`BusinessConnection`](types.md#BusinessConnection), the value of `Update.business_connection`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`BusinessConnection`](types.md#BusinessConnection); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_business_message` { #on_business_message }

Decorator.

```python
bot.on_business_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `business_message` updates: New message from a connected business account

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.business_message`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_callback_query` { #on_callback_query }

Decorator.

```python
bot.on_callback_query(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    data: str | Sequence[str] | None = None,
    prefix: str | Sequence[str] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[CallbackQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_CallbackQueryHandler], _CallbackQueryHandler]
```

Register a handler of `callback_query` updates: New incoming callback query

The handler is a plain `def` taking the [`CallbackQuery`](types.md#CallbackQuery), the value of `Update.callback_query`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `data`: Optional. The callback data of the button, matched exactly; a query without data (a game) never matches.
- `prefix`: Optional. A string the callback data starts with (`"order:"` matches `"order:42:confirm"`); a query without data never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`CallbackQuery`](types.md#CallbackQuery); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_channel_post` { #on_channel_post }

Decorator.

```python
bot.on_channel_post(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `channel_post` updates: New incoming channel post of any kind - text, photo, sticker, etc.

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.channel_post`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_chat_boost` { #on_chat_boost }

Decorator.

```python
bot.on_chat_boost(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[ChatBoostUpdated], object] | None = None,
) -> Callable[[_ChatBoostUpdatedHandler], _ChatBoostUpdatedHandler]
```

Register a handler of `chat_boost` updates: A chat boost was added or changed. The bot must be an administrator in the chat to receive these updates.

The handler is a plain `def` taking the [`ChatBoostUpdated`](types.md#ChatBoostUpdated), the value of `Update.chat_boost`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ChatBoostUpdated`](types.md#ChatBoostUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_chat_join_request` { #on_chat_join_request }

Decorator.

```python
bot.on_chat_join_request(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChatJoinRequest], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChatJoinRequestHandler], _ChatJoinRequestHandler]
```

Register a handler of `chat_join_request` updates: A request to join the chat has been sent. The bot must have the can_invite_users administrator right in the chat to receive these updates.

The handler is a plain `def` taking the [`ChatJoinRequest`](types.md#ChatJoinRequest), the value of `Update.chat_join_request`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ChatJoinRequest`](types.md#ChatJoinRequest); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_chat_member` { #on_chat_member }

Decorator.

```python
bot.on_chat_member(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChatMemberUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChatMemberUpdatedHandler], _ChatMemberUpdatedHandler]
```

Register a handler of `chat_member` updates: A chat member's status was updated in a chat. The bot must be an administrator in the chat and must explicitly specify "chat_member" in the list of allowed_updates to receive these updates.

The handler is a plain `def` taking the [`ChatMemberUpdated`](types.md#ChatMemberUpdated), the value of `Update.chat_member`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ChatMemberUpdated`](types.md#ChatMemberUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_chosen_inline_result` { #on_chosen_inline_result }

Decorator.

```python
bot.on_chosen_inline_result(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChosenInlineResult], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChosenInlineResultHandler], _ChosenInlineResultHandler]
```

Register a handler of `chosen_inline_result` updates: The result of an inline query that was chosen by a user and sent to their chat partner. Please see our documentation on the feedback collecting for details on how to enable these updates for your bot. The updates can also be enabled using the parameter inline_feedback_share_denominator of the method setMySettings.

The handler is a plain `def` taking the [`ChosenInlineResult`](types.md#ChosenInlineResult), the value of `Update.chosen_inline_result`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ChosenInlineResult`](types.md#ChosenInlineResult); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_deleted_business_messages` { #on_deleted_business_messages }

Decorator.

```python
bot.on_deleted_business_messages(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[BusinessMessagesDeleted], object] | None = None,
) -> Callable[[_BusinessMessagesDeletedHandler], _BusinessMessagesDeletedHandler]
```

Register a handler of `deleted_business_messages` updates: Messages were deleted from a connected business account

The handler is a plain `def` taking the [`BusinessMessagesDeleted`](types.md#BusinessMessagesDeleted), the value of `Update.deleted_business_messages`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`BusinessMessagesDeleted`](types.md#BusinessMessagesDeleted); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_edited_business_message` { #on_edited_business_message }

Decorator.

```python
bot.on_edited_business_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `edited_business_message` updates: New version of a message from a connected business account

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.edited_business_message`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_edited_channel_post` { #on_edited_channel_post }

Decorator.

```python
bot.on_edited_channel_post(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `edited_channel_post` updates: New version of a channel post that is known to the bot and was edited. This update may at times be triggered by changes to message fields that are either unavailable or not actively used by your bot.

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.edited_channel_post`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_edited_message` { #on_edited_message }

Decorator.

```python
bot.on_edited_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `edited_message` updates: New version of a message that is known to the bot and was edited. This update may at times be triggered by changes to message fields that are either unavailable or not actively used by your bot.

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.edited_message`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_error` { #on_error }

Decorator.

```python
bot.on_error(handler: _ErrorHandler, /) -> _ErrorHandler
```

Register the error handler; use as `@bot.on_error`.

It is called with `(error, update)` for an `Exception` escaping a middleware, a filter (such as the `get_me()` of `commands=` or the `get_chat_member()` of `admin_only=`) or a handler, and with an [`UndecodableUpdate`](errors.md#UndecodableUpdate) for an update that could not be decoded (`update` is then the kind-less `Update(update_id=…)`, or `None` when its `update_id` could not be read either), and with `update=None` for an `Exception` raised by work of [`run_in_background`](#run_in_background). Dispatching continues with the next update afterwards. Without an error handler, the error is logged with its traceback on the `tgforge.dispatcher` logger. An exception the error handler raises is logged and contained. `KeyboardInterrupt` and other `BaseException` that are not an `Exception` are never caught.

A third positional parameter gets `context`, the [`Context`](other-classes-and-functions.md#Context) of the update (the one its middleware and handler got), or `None` when there is no update, background work included.

On [`Bot`](other-classes-and-functions.md#Bot) it is a plain `def`, on [`AsyncBot`](other-classes-and-functions.md#AsyncBot) an `async def`. The wrong kind, a function that does not take two or three positional arguments (the third without a default), or a second error handler on the same bot is an error here. Returns the handler unchanged.

### `on_guest_message` { #on_guest_message }

Decorator.

```python
bot.on_guest_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `guest_message` updates: New guest message. The bot can use the field Message.guest_query_id and the method answerGuestQuery to send a message in response.

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.guest_message`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_inline_query` { #on_inline_query }

Decorator.

```python
bot.on_inline_query(
    *,
    chat_type: InlineQueryChatType | Sequence[InlineQueryChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[InlineQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_InlineQueryHandler], _InlineQueryHandler]
```

Register a handler of `inline_query` updates: New incoming inline query

The handler is a plain `def` taking the [`InlineQuery`](types.md#InlineQuery), the value of `Update.inline_query`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`InlineQuery`](types.md#InlineQuery); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_managed_bot` { #on_managed_bot }

Decorator.

```python
bot.on_managed_bot(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[ManagedBotUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ManagedBotUpdatedHandler], _ManagedBotUpdatedHandler]
```

Register a handler of `managed_bot` updates: A new bot was created to be managed by the bot, or the token or owner of a managed bot was changed

The handler is a plain `def` taking the [`ManagedBotUpdated`](types.md#ManagedBotUpdated), the value of `Update.managed_bot`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ManagedBotUpdated`](types.md#ManagedBotUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_message` { #on_message }

Decorator.

```python
bot.on_message(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    content: MessageContent | Sequence[MessageContent] | None = None,
    commands: str | Sequence[str] | None = None,
    text: str | Sequence[str] | None = None,
    regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None = None,
    state: str | Sequence[str] | None = None,
    admin_only: bool | None = None,
    func: Callable[[Message], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageHandler], _MessageHandler]
```

Register a handler of `message` updates: New incoming message of any kind - text, photo, sticker, etc.

The handler is a plain `def` taking the [`Message`](types.md#Message), the value of `Update.message`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `content`: Optional. The content of the message: the name of a [`Message`](types.md#Message) field that is set (`"text"`, `"photo"`, ...).
- `commands`: Optional. The bot command the message text starts with, without the `/` (`"start"` matches `/start`, `/start payload` and `/start@<this bot>`, not `/start@<another bot>`).
- `text`: Optional. The message text, matched exactly (case and whitespace count); the caption of a media message is not matched.
- `regexp`: Optional. A pattern (a `str`, compiled with no flags, or a compiled `re.Pattern`) that `re.search` finds in the message text; the caption of a media message is not matched.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `admin_only`: Optional. `True`: only the chat's creator and administrators, by a `getChatMember` call per check (not cached); a message sent on behalf of the chat itself counts as theirs, a private chat never matches, and a `getChatMember` error propagates; `False` is the same as leaving it out.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Message`](types.md#Message); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_message_reaction` { #on_message_reaction }

Decorator.

```python
bot.on_message_reaction(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[MessageReactionUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_MessageReactionUpdatedHandler], _MessageReactionUpdatedHandler]
```

Register a handler of `message_reaction` updates: A reaction to a message was changed by a user. The bot must be an administrator in the chat and must explicitly specify "message_reaction" in the list of allowed_updates to receive these updates. The update isn't received for reactions set by bots.

The handler is a plain `def` taking the [`MessageReactionUpdated`](types.md#MessageReactionUpdated), the value of `Update.message_reaction`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`MessageReactionUpdated`](types.md#MessageReactionUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_message_reaction_count` { #on_message_reaction_count }

Decorator.

```python
bot.on_message_reaction_count(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[MessageReactionCountUpdated], object] | None = None,
) -> Callable[[_MessageReactionCountUpdatedHandler], _MessageReactionCountUpdatedHandler]
```

Register a handler of `message_reaction_count` updates: Reactions to a message with anonymous reactions were changed. The bot must be an administrator in the chat and must explicitly specify "message_reaction_count" in the list of allowed_updates to receive these updates. The updates are grouped and can be sent with a delay of up to a few minutes.

The handler is a plain `def` taking the [`MessageReactionCountUpdated`](types.md#MessageReactionCountUpdated), the value of `Update.message_reaction_count`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`MessageReactionCountUpdated`](types.md#MessageReactionCountUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_my_chat_member` { #on_my_chat_member }

Decorator.

```python
bot.on_my_chat_member(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[ChatMemberUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ChatMemberUpdatedHandler], _ChatMemberUpdatedHandler]
```

Register a handler of `my_chat_member` updates: The bot's chat member status was updated in a chat. For private chats, this update is received only when the bot is blocked or unblocked by the user.

The handler is a plain `def` taking the [`ChatMemberUpdated`](types.md#ChatMemberUpdated), the value of `Update.my_chat_member`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ChatMemberUpdated`](types.md#ChatMemberUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_poll` { #on_poll }

Decorator.

```python
bot.on_poll(*, func: Callable[[Poll], object] | None = None) -> Callable[[_PollHandler], _PollHandler]
```

Register a handler of `poll` updates: New poll state. Bots receive only updates about manually stopped polls and polls which are sent by the bot.

The handler is a plain `def` taking the [`Poll`](types.md#Poll), the value of `Update.poll`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`Poll`](types.md#Poll); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_poll_answer` { #on_poll_answer }

Decorator.

```python
bot.on_poll_answer(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[PollAnswer], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_PollAnswerHandler], _PollAnswerHandler]
```

Register a handler of `poll_answer` updates: A user changed their answer in a non-anonymous poll. Bots receive new votes only in polls that were sent by the bot itself.

The handler is a plain `def` taking the [`PollAnswer`](types.md#PollAnswer), the value of `Update.poll_answer`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`PollAnswer`](types.md#PollAnswer); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_pre_checkout_query` { #on_pre_checkout_query }

Decorator.

```python
bot.on_pre_checkout_query(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[PreCheckoutQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_PreCheckoutQueryHandler], _PreCheckoutQueryHandler]
```

Register a handler of `pre_checkout_query` updates: New incoming pre-checkout query. Contains full information about checkout.

The handler is a plain `def` taking the [`PreCheckoutQuery`](types.md#PreCheckoutQuery), the value of `Update.pre_checkout_query`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`PreCheckoutQuery`](types.md#PreCheckoutQuery); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_purchased_paid_media` { #on_purchased_paid_media }

Decorator.

```python
bot.on_purchased_paid_media(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[PaidMediaPurchased], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_PaidMediaPurchasedHandler], _PaidMediaPurchasedHandler]
```

Register a handler of `purchased_paid_media` updates: A user purchased paid media with a non-empty payload sent by the bot in a non-channel chat

The handler is a plain `def` taking the [`PaidMediaPurchased`](types.md#PaidMediaPurchased), the value of `Update.purchased_paid_media`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`PaidMediaPurchased`](types.md#PaidMediaPurchased); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_removed_chat_boost` { #on_removed_chat_boost }

Decorator.

```python
bot.on_removed_chat_boost(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[ChatBoostRemoved], object] | None = None,
) -> Callable[[_ChatBoostRemovedHandler], _ChatBoostRemovedHandler]
```

Register a handler of `removed_chat_boost` updates: A boost was removed from a chat. The bot must be an administrator in the chat to receive these updates.

The handler is a plain `def` taking the [`ChatBoostRemoved`](types.md#ChatBoostRemoved), the value of `Update.removed_chat_boost`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ChatBoostRemoved`](types.md#ChatBoostRemoved); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_shared_widget_query` { #on_shared_widget_query }

Decorator.

```python
bot.on_shared_widget_query(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[SharedWidgetQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_SharedWidgetQueryHandler], _SharedWidgetQueryHandler]
```

Register a handler of `shared_widget_query` updates: New incoming query from a forwarded message with a shared widget

The handler is a plain `def` taking the [`SharedWidgetQuery`](types.md#SharedWidgetQuery), the value of `Update.shared_widget_query`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`SharedWidgetQuery`](types.md#SharedWidgetQuery); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_shipping_query` { #on_shipping_query }

Decorator.

```python
bot.on_shipping_query(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[ShippingQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_ShippingQueryHandler], _ShippingQueryHandler]
```

Register a handler of `shipping_query` updates: New incoming shipping query. Only for invoices with flexible price.

The handler is a plain `def` taking the [`ShippingQuery`](types.md#ShippingQuery), the value of `Update.shipping_query`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`ShippingQuery`](types.md#ShippingQuery); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_stopped_message_generation` { #on_stopped_message_generation }

Decorator.

```python
bot.on_stopped_message_generation(
    *,
    chat_type: ChatType | Sequence[ChatType] | None = None,
    func: Callable[[MessageGenerationStopped], object] | None = None,
) -> Callable[[_MessageGenerationStoppedHandler], _MessageGenerationStoppedHandler]
```

Register a handler of `stopped_message_generation` updates: A user asked the bot to stop the generation of a message

The handler is a plain `def` taking the [`MessageGenerationStopped`](types.md#MessageGenerationStopped), the value of `Update.stopped_message_generation`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`MessageGenerationStopped`](types.md#MessageGenerationStopped); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_subscription` { #on_subscription }

Decorator.

```python
bot.on_subscription(
    *,
    state: str | Sequence[str] | None = None,
    func: Callable[[BotSubscriptionUpdated], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_BotSubscriptionUpdatedHandler], _BotSubscriptionUpdatedHandler]
```

Register a handler of `subscription` updates: User payment subscription has changed

The handler is a plain `def` taking the [`BotSubscriptionUpdated`](types.md#BotSubscriptionUpdated), the value of `Update.subscription`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`BotSubscriptionUpdated`](types.md#BotSubscriptionUpdated); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `on_throttled` { #on_throttled }

Decorator.

```python
bot.on_throttled(handler: _ThrottledHandler, /) -> _ThrottledHandler
```

Register the handler of throttled updates; use as `@bot.on_throttled`.

A handler with `throttle=N` runs at most once per `N` seconds for each user in each chat; an update that passed its other filters inside that window is skipped, and no other handler is tried. The first such update of each window is passed here, like to a handler: the payload (a [`Message`](types.md#Message), a [`CallbackQuery`](types.md#CallbackQuery), ...) and, when a second positional parameter is declared, `context`; later ones in that window are dropped silently, so a "slow down" reply is sent once, not for every message. An exception it raises goes to the error handler. Without it, throttled updates are dropped silently and [`run_polling`](#run_polling) / [`run_webhook`](#run_webhook) log a warning at start:

```python
@bot.on_message(commands="report", throttle=30)
def report(message): ...

@bot.on_throttled
def slow_down(message):
    bot.reply_to(message, "Not so fast, try again in a moment")
```

One per bot, for every handler and kind (a router has none). On [`Bot`](other-classes-and-functions.md#Bot) it is a plain `def`, on [`AsyncBot`](other-classes-and-functions.md#AsyncBot) an `async def`. The wrong kind, a function that does not take one or two positional arguments (the second without a default), or a second one on the same bot is an error here. Returns the handler unchanged.

### `on_widget_query` { #on_widget_query }

Decorator.

```python
bot.on_widget_query(
    *,
    chat_type: WidgetQueryChatType | Sequence[WidgetQueryChatType] | None = None,
    state: str | Sequence[str] | None = None,
    func: Callable[[WidgetQuery], object] | None = None,
    throttle: float | None = None,
) -> Callable[[_WidgetQueryHandler], _WidgetQueryHandler]
```

Register a handler of `widget_query` updates: New incoming query from a widget in a message sent by the bot or via the bot

The handler is a plain `def` taking the [`WidgetQuery`](types.md#WidgetQuery), the value of `Update.widget_query`, and optionally a second positional argument, the [`tgforge.context.Context`](other-classes-and-functions.md#Context) of the update (`context`), passed only when declared. Handlers of a kind are tried in registration order; the first whose filters all pass handles the update and no other handler is tried. The decorator returns the handler unchanged; a handler of the wrong kind or one that does not take one or two positional arguments (the second without a default) raises `TypeError` here, not when an update arrives.

Filters (all given ones must pass; a list value means any of its values, an empty list is a `ValueError`):

- `chat_type`: Optional. The type of the chat the update belongs to (`"private"`, `"group"`, ...); an update without a chat never matches.
- `state`: Optional. The state of the update's author in its chat (`context.state`): a name matches that state, `""` only no state, `"*"` any state that is set; an update without a state key (no user, or sent on behalf of a chat) never matches. Read from the bot's storage at most once per update and shared with `context.state`.
- `func`: Optional. A callable taking the handler's payload (never `context`); the handler runs only if it returns a true value. Here it takes the [`WidgetQuery`](types.md#WidgetQuery); it is a plain `def` (an `async def` is rejected: its result would always be true), and runs after the other filters.
- `throttle`: Optional. Seconds (a positive number): the handler runs at most once per that many seconds for each user in each chat. An update that passed every other filter within the window is skipped, and no other handler is tried; the first one of each window goes to `@bot.on_throttled` when the bot has one.

[Bot API docs](https://core.telegram.org/bots/api#update)

### `process_update` { #process_update }

Bot member; awaited on AsyncBot.

```python
bot.process_update(data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None
```

Dispatch one update received by a webhook; for a web framework's view.

`data` is the request body as it came (`bytes` or `str`), the body decoded as JSON (a `dict`), or an [`Update`](types.md#Update). The update goes through middleware, the first matching handler and the error handler, as with [`run_polling`](#run_polling), but right here, in the calling thread: no workers (the web server has its own), and this returns when the handler is done. A body that cannot be decoded (not JSON, or not an update this version knows how to read, or a `dict` that cannot be encoded as JSON) is logged as a warning and reaches the error handler as an [`UndecodableUpdate`](errors.md#UndecodableUpdate); when its `update_id` can be read, the kind-less `Update(update_id=…)` goes through middleware first. Exceptions of handlers do not leave here, so the view can always answer 200 and Telegram does not send the update again. Any other type of `data` is a `TypeError`. An update Telegram sends again all the same (its 200 lost on the way) is skipped with a `DEBUG` record: the `update_id` of the last 10 000 updates taken are remembered.

An album part (`collect_albums=True`) is held and this returns at once; the call that brings the tenth part dispatches the album here, otherwise it is dispatched 1 s after its last part in a thread of its own (or by the workers of [`run_webhook`](#run_webhook)). Parts that reach other processes are not seen here. The timer needs a long-lived process to flush on time; an album whose second is up is also dispatched by the next call, whatever update it brings, and one still held when the process exits is lost.

Check the `X-Telegram-Bot-Api-Secret-Token` header with [`tgforge.webhook.check_secret_token`](other-classes-and-functions.md#check_secret_token) before calling this:

```python
if not check_secret_token(request.headers.get(SECRET_TOKEN_HEADER), SECRET):
    return Response(status=403)
bot.process_update(request.get_data())
return Response(status=200)
```

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) it is awaited (`await bot.process_update(await request.body())`) and dispatches in the calling task; the album timer is a task of the running loop, so it needs a long-lived event loop: with a loop per request (`asyncio.run` per call) it dies with the loop, and an overdue album is dispatched by the next call instead.

### `run_in_background` { #run_in_background }

Bot member.

```python
bot.run_in_background(function: Callable[_P, _T], /, *args: _P.args, **kwargs: _P.kwargs) -> Future[_T]
```

Run `function(*args, **kwargs)` in a daemon thread of its own and return its `Future` at once; a plain method, callable from a handler or anywhere.

For slow work (a report, a big download, an external API): the handler returns right away, its worker takes the next update and the state lock of the update is released, since the work runs outside the update, with no `context`. Pass it what it needs, such as the chat id:

```python
@bot.on_message(commands="report")
def report(message):
    bot.run_in_background(build_report, message.chat.id)
```

An `Exception` it raises goes to the error handler (`@bot.on_error`) with `update=None` (logged without one) and is also the future's exception. The graceful shutdown of [`run_polling`](#run_polling) / [`run_webhook`](#run_webhook) and `close_client()` wait until every piece of background work is done, work started meanwhile included. The thread is a daemon: a second Ctrl+C ends the process even while the work runs. `function` is a plain `def`; an `async def` is a `TypeError` (use [`AsyncBot`](other-classes-and-functions.md#AsyncBot)).

### `run_polling` { #run_polling }

Bot member; awaited on AsyncBot.

```python
bot.run_polling(
    *,
    timeout: int = 10,
    allowed_updates: Sequence[str] | None = None,
    workers: int = 2,
    health_port: int | None = None,
    health_host: str = '127.0.0.1',
    health_window: float | None = None,
) -> None
```

Receive updates with long polling and dispatch them until [`stop_polling`](#stop_polling) is called.

Loops `getUpdates` with the long-poll `timeout` (seconds Telegram holds the request open while there is nothing new, 10 by default) and the offset after the last update received, so each update is fetched once. Each update goes through middleware, the first matching handler and the error handler (`@bot.on_error`), which also gets the updates that could not be decoded. `allowed_updates` is computed from the kinds that have handlers, those of included routers too (with no handler at all, `[]`: Telegram's default kinds), so opt-in kinds such as `chat_member` arrive as soon as they have a handler; pass a list to choose yourself.

Updates are handled in a pool of `workers` threads (2 by default): at most `workers` at a time, and fetching waits while all of them are busy. With more than one worker, two updates of one chat may be handled at the same time and finish in any order; `workers=1` handles one update after another. Handlers share the bot, so state they change needs a lock of its own. `context.state` / `context.data` have one: two updates of one user in one chat that use them (or `state=`) run their state part one after the other, from the first read of `context.state` / `context.data` to the save; `bot.state(...)` takes no lock, and between processes the last write wins.

A failure that time heals is retried forever: a network failure or timeout ([`NetworkError`](errors.md#NetworkError), [`TimedOut`](errors.md#TimedOut)), an answer that is not a Bot API envelope ([`BadResponse`](errors.md#BadResponse)), [`ServerError`](errors.md#ServerError) (5xx) and [`TooManyRequests`](errors.md#TooManyRequests). The pause is exactly `retry_after` when Telegram gives one, otherwise 1 s, doubled after each failure in a row up to 30 s, and back to 1 s after a successful call; each retry is logged as a warning. Any other error is raised from here and ends polling once the handlers in flight are done: [`Unauthorized`](errors.md#Unauthorized) (the token is wrong or revoked), [`Conflict`](errors.md#Conflict) (another instance is polling, or a webhook is set) and other error answers.

Album parts are held and each album is handed to the workers once (`collect_albums=True`).

Graceful shutdown: after [`stop_polling`](#stop_polling) the batch in hand is handed out, a `getUpdates` in progress is waited for (at most `timeout` seconds; what it brings is left for the next run), the handlers in flight and the albums still held run to completion, and a last `getUpdates(timeout=0)` confirms the handled updates so they are not delivered again; then this returns. `KeyboardInterrupt` (Ctrl+C) does the same without handing out the rest of the batch and is raised afterwards; a second one stops the waiting. On Windows a Ctrl+C during the long-poll request is seen when that request returns, within `timeout` (10 s by default); on Linux and macOS at once. A `KeyboardInterrupt` or `SystemExit` raised by a handler stops polling the same way and is raised here. Running it twice at a time on one bot is a `RuntimeError`.

`health_port` (off by default) serves [`health`](#health) over HTTP while polling runs: `GET /health` answers 200 `ok <age>` when healthy within `health_window` (the default window of [`health`](#health)), otherwise 503 `stale <age>` (`stale never` before the first answer); any other path is 404, any other method 405. It listens on `health_host`, `127.0.0.1` by default (this machine only, enough for a Docker `healthcheck`, which runs inside the container); pass `"0.0.0.0"` only for a probe from another container of its network, and never publish the port. The server starts before the first `getUpdates` (a port in use raises `OSError` naming it, before polling starts) and stops when this returns or raises. Nothing else is served: no token, no update, no other route.

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) it is awaited: each update is handled in a task of its own, at most `workers` at a time, and two updates of one user in one chat that use `context` or `state=` run one after the other from the point their `context` or `state=` check is handed over; the pauses use `asyncio`; [`stop_polling`](#stop_polling) also interrupts a `getUpdates` in progress (what it would have brought is left for the next run). Cancelling the task that runs it (`asyncio.run` does so on Ctrl+C, then raises `KeyboardInterrupt`) is the `KeyboardInterrupt` above and re-raises the cancellation; a second cancellation cancels the handlers in flight. The health endpoint is served by `asyncio.start_server` in the bot's loop.

### `run_webhook` { #run_webhook }

Bot member; awaited on AsyncBot.

```python
bot.run_webhook(
    url: str,
    *,
    host: str = '127.0.0.1',
    port: int = 8080,
    path: str | None = None,
    secret_token: str | None = None,
    allowed_updates: Sequence[str] | None = None,
    workers: int = 2,
    ssl_context: ssl.SSLContext | None = None,
) -> None
```

Receive updates with a webhook served by a built-in HTTP server until [`stop_webhook`](#stop_webhook) is called; standard library only, meant to run behind a reverse proxy that terminates HTTPS.

Listens on `host`:`port` (`127.0.0.1:8080` by default: only the proxy on the same machine reaches it; `"0.0.0.0"` listens everywhere), then calls `setWebhook` with `url` (the public HTTPS address Telegram posts to), `secret_token` (a random one when not given) and `allowed_updates` (computed from the kinds that have handlers unless given, as in [`run_polling`](#run_polling)). The server answers `POST` requests to `path` (the path of `url` unless given, for a proxy that rewrites it) that carry the secret header and a body of at most 1 MiB with `Content-Length`; others get 404 (another path), 405 (another method), 403 (a wrong or missing secret), 411, 413 or 400. A client has 10 seconds to send its request. Pass `ssl_context` (a server-side `ssl.SSLContext` with the certificate loaded) to serve HTTPS directly.

Each update is handed to one of `workers` threads (2 by default) and answered 200 right away, before its handler runs; while all workers are busy the request waits for a free one, so Telegram slows down instead of updates piling up. Handlers go through middleware and the error handler as with [`process_update`](#process_update); a body that cannot be decoded reaches the error handler as [`UndecodableUpdate`](errors.md#UndecodableUpdate).

Graceful shutdown: after [`stop_webhook`](#stop_webhook) the server stops listening, requests still being read are dropped and requests waiting for a worker are answered 503 (Telegram sends them again), the handlers in flight and the albums still held run to completion; then this returns. `KeyboardInterrupt` (Ctrl+C) does the same and is raised afterwards; a `KeyboardInterrupt` or `SystemExit` raised by a handler stops the server the same way and is raised here. The webhook is not deleted: Telegram keeps the updates until the server is back; call `delete_webhook()` to switch to polling. Errors of `setWebhook` and of binding the port are raised. Running it while [`run_polling`](#run_polling) or another `run_webhook` runs on the bot is a `RuntimeError`.

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) it is awaited and the server is `asyncio` streams in the bot's loop: each update is handled in a task of its own, at most `workers` at a time. Cancelling the task that runs it (`asyncio.run` does so on Ctrl+C) is the `KeyboardInterrupt` above and re-raises the cancellation; a second cancellation cancels the handlers in flight.

### `state` { #state }

Bot member.

```python
bot.state(obj: object = None, /, *, user_id: int | None = None, chat_id: int | None = None) -> StateHandle
```

The state and data of one user in one chat: a handle whose methods read and write the bot's storage directly, usable anywhere (handlers, admin tools, schedulers, other threads).

Pass the payload of an update with an author (`bot.state(message)`, `bot.state(callback_query)`: its user in its chat; the user's private chat for an update without a chat, such as an inline query), or the ids (`bot.state(user_id=…, chat_id=…)`; `user_id` alone means the user's private chat). A payload without a user, or a message sent on behalf of a chat (`sender_chat` set), has no state: `ValueError`:

```python
bot.state(message).set("ask_name")
bot.state(message).update_data(name="Taras")
bot.state(user_id=user_id).clear()
```

The handle takes no lock, so a handler may call it for its own user without waiting for itself: what it writes goes straight to the storage and may be overwritten by the session of an update of the same user in the same chat being handled at that moment, if that session changed `context.state` / `context.data` (the last write wins, as between processes); a session that changed nothing writes nothing and leaves it.

On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) `bot.state(...)` itself is a plain call and returns an [`AsyncStateHandle`](other-classes-and-functions.md#AsyncStateHandle), whose methods are coroutines:

```python
await bot.state(message).set("ask_name")
name = (await bot.state(message).get_data())["name"]
```

### `stop_polling` { #stop_polling }

Bot member.

```python
bot.stop_polling() -> None
```

Make a running [`run_polling`](#run_polling) return; a plain method on both bots, callable from a handler, another thread or (on [`AsyncBot`](other-classes-and-functions.md#AsyncBot)) another task.

No update is taken after the batch in hand; a backoff pause ends at once. [`run_polling`](#run_polling) returns once the handlers in flight are done and the handled updates are confirmed. Does nothing when the bot is not polling. On [`AsyncBot`](other-classes-and-functions.md#AsyncBot) a `getUpdates` in progress is interrupted too.

### `stop_webhook` { #stop_webhook }

Bot member.

```python
bot.stop_webhook() -> None
```

Make a running [`run_webhook`](#run_webhook) return; a plain method on both bots, callable from a handler, another thread or (on [`AsyncBot`](other-classes-and-functions.md#AsyncBot)) another task.

The server stops taking updates (on [`Bot`](other-classes-and-functions.md#Bot) at most half a second later) and [`run_webhook`](#run_webhook) returns once the handlers in flight are done. The webhook stays set. Does nothing when the bot is not serving a webhook.
