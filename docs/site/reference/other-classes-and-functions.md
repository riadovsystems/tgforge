# Other classes and functions

The context of a handler, routers, storages, the webhook, the testing bots and the other public names.

### `AsyncBot` { #AsyncBot }

Class (tgforge).

```python
class AsyncBot
AsyncBot(
    token: str,
    *,
    base_url: str = 'https://api.telegram.org',
    client: httpx.AsyncClient | None = None,
    transport: httpx.AsyncBaseTransport | None = None,
    connect_retries: int = 3,
    connect_backoff: float = 0.5,
    flood_retries: int = 3,
    max_retry_after: float = 60.0,
    rate_limit: bool = False,
    safe_edits: bool = True,
    auto_answer_callbacks: bool = True,
    collect_albums: bool = True,
    storage: AsyncStorage | Storage | None = None,
    state_ttl: float | None = 2592000,
    max_state_size: int | None = 1048576,
    parse_mode: str | None = None,
    link_preview: bool | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    protect_content: bool | None = None,
    disable_notification: bool | None = None,
)
```

A Telegram bot for `asyncio`: every Bot API method as an `async` method.

The same names, parameters, answers and errors as [`Bot`](#Bot), awaited (`await bot.send_message(chat_id, "Hi")`), over an `httpx.AsyncClient`: `client=` takes your own `httpx.AsyncClient` (you close it), `transport=` an `httpx.AsyncBaseTransport` for the bot's own client.

A request that never left the bot is retried exactly as on [`Bot`](#Bot): only after `httpx.ConnectError`, `httpx.ConnectTimeout` or `httpx.PoolTimeout`, up to `connect_retries` times (`0` switches retries off), pausing `connect_backoff` seconds and twice as long before each next retry (at most 30 seconds, with `asyncio.sleep`). Read and write timeouts, a connection lost during the request, protocol errors and [`BadResponse`](errors.md#BadResponse) are never retried. A [`TooManyRequests`](errors.md#TooManyRequests) answer is sent again after exactly its `retry_after`, as on [`Bot`](#Bot) (`flood_retries=`, `max_retry_after=`; not `getUpdates`, never a [`ServerError`](errors.md#ServerError)), pausing with `asyncio.sleep`. `rate_limit=True` paces message sends exactly as on [`Bot`](#Bot), the waiting task sleeping with `asyncio.sleep` (other tasks run meanwhile). `safe_edits=` and `edit_text(..., fallback="send")` work as on [`Bot`](#Bot), and so does `auto_answer_callbacks=`, the answer awaited after the handler. `collect_albums=` collects albums as on [`Bot`](#Bot), the timer a task in the event loop.

`storage=` takes an [`AsyncStorage`](#AsyncStorage), called in the event loop, or a sync [`Storage`](#Storage), called in a worker thread (`asyncio.to_thread`) unless it declares itself non-blocking (`nonblocking = True`, as the default [`MemoryStorage`](#MemoryStorage) does), then called directly. `state_ttl=` and `max_state_size=` work as on [`Bot`](#Bot), with the same priority "explicit in the storage > on the bot > the default".

`parse_mode=`, `link_preview=` / `link_preview_options=`, `protect_content=` and `disable_notification=` are defaults for every call, exactly as on [`Bot`](#Bot).

Use it as an async context manager, or await [`close_client`](other-bot-members-and-decorators.md#close_client) when done:

```python
async with AsyncBot(token) as bot:
    me = await bot.get_me()
```

Args: token: The token from @BotFather. base_url: The Bot API server: a local Bot API server if you run one. client: Your own `httpx.AsyncClient` (proxies, limits, timeouts); you close it. transport: An `httpx.AsyncBaseTransport` for the bot's own client (`httpx.MockTransport` in tests). connect_retries: How many times a request that never left the bot is sent again (`0`: off). connect_backoff: Seconds before the first such retry, doubled before each next one (at most 30). flood_retries: How many times a call refused with [`TooManyRequests`](errors.md#TooManyRequests) is sent again (`0`: off). max_retry_after: A `retry_after` above this many seconds is raised at once instead of waited out. rate_limit: Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all. safe_edits: The `edit_*` shortcuts treat [`MessageNotModified`](errors.md#MessageNotModified) (nothing changed) as success. auto_answer_callbacks: Answer a callback query that a matched handler left unanswered. collect_albums: Dispatch an album once, its parts in `context.album`. storage: Where `bot.state(...)` keeps dialog state: an [`AsyncStorage`](#AsyncStorage) or a sync [`Storage`](#Storage). state_ttl: Seconds after its last write a state expires, unless the storage has `ttl=` (`None`: never). max_state_size: The largest encoded state record in bytes, unless the storage sets one (`None`: no limit). parse_mode: Default `parse_mode` of every call (`"HTML"`, `"MarkdownV2"`). link_preview: `False` turns link previews off in every call. link_preview_options: Default `link_preview_options` of every call (not together with `link_preview`). protect_content: Default `protect_content` of every call. disable_notification: Default `disable_notification` of every call.

### `Bot` { #Bot }

Class (tgforge).

```python
class Bot
Bot(
    token: str,
    *,
    base_url: str = 'https://api.telegram.org',
    client: httpx.Client | None = None,
    transport: httpx.BaseTransport | None = None,
    connect_retries: int = 3,
    connect_backoff: float = 0.5,
    flood_retries: int = 3,
    max_retry_after: float = 60.0,
    rate_limit: bool = False,
    safe_edits: bool = True,
    auto_answer_callbacks: bool = True,
    collect_albums: bool = True,
    storage: Storage | None = None,
    state_ttl: float | None = 2592000,
    max_state_size: int | None = 1048576,
    parse_mode: str | None = None,
    link_preview: bool | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    protect_content: bool | None = None,
    disable_notification: bool | None = None,
)
```

A Telegram bot: every Bot API method as a plain method (`bot.send_message(chat_id, "Hi")`).

`token` is the token from @BotFather (`ValueError` without an integer bot id before its `:`). `base_url` points to a local Bot API server if you run one. By default the bot creates its own `httpx.Client` and closes it in [`close_client`](other-bot-members-and-decorators.md#close_client); pass `client=` to use your own `httpx.Client` (proxies, limits, timeouts; you close it) or `transport=` to give the bot's client a custom `httpx.BaseTransport` (e.g. `httpx.MockTransport` in tests). With `asyncio`, use [`AsyncBot`](#AsyncBot): the same names and parameters, awaited.

A request that never left the bot is sent again, for every call: exactly when sending fails with `httpx.ConnectError` (connection refused or reset while connecting, DNS failure), `httpx.ConnectTimeout` or `httpx.PoolTimeout` (no free connection in the client's pool). Such a request did not reach Telegram, so sending it again cannot post a message twice. It is retried up to `connect_retries` times (`0` switches retries off), pausing `connect_backoff` seconds before the first retry and twice as long before each next one (at most 30 seconds); the same encoded request is sent again, so an [`InputFile`](types.md#InputFile) stream is not read twice. Nothing else is retried for it: not read or write timeouts, not a connection lost during the request, not protocol errors, not [`BadResponse`](errors.md#BadResponse). When the retries run out, the last failure raises the usual [`NetworkError`](errors.md#NetworkError) ([`TimedOut`](errors.md#TimedOut) for a timeout).

A call that Telegram refuses with [`TooManyRequests`](errors.md#TooManyRequests) (429, flood control: the request was not processed) is sent again, the same encoded request, after exactly its `retry_after` seconds, for every method, shortcuts and [`call`](other-bot-members-and-decorators.md#call) included, except `getUpdates` ([`run_polling`](other-bot-members-and-decorators.md#run_polling) retries it itself). At most `flood_retries` times (`0` switches this off); a 429 without `retry_after` or with a `retry_after` above `max_retry_after` seconds (60 by default) is raised at once, so a handler is never blocked for long. Each send gets its own connect retries. Each wait is a `WARNING` on the `tgforge.bot` logger. No other error answer is retried, [`ServerError`](errors.md#ServerError) (5xx) included: Telegram may have executed the call before the answer failed.

`rate_limit=True` (off by default) paces the calls that send a message into a chat (the methods named `send…`, `copy…` or `forward…` that take `chat_id`, except [`send_chat_action`](bot-api-methods.md#send_chat_action) and the message drafts) to stay under Telegram's limits: at most 1 message per second per chat, 20 in any minute per group or channel, 30 in any second across the bot; a backlog in one chat does not hold back the others. A call over a limit waits for its turn before it is sent (the caller's thread sleeps; other threads are not blocked); every other call is never delayed. The limiter is per bot object and in this process only: several processes or bots with one token are not coordinated. A 429 that gets through is still retried as above.

`safe_edits=True` (the default) makes the edit shortcuts [`edit_text`](shortcuts.md#edit_text), [`edit_caption`](shortcuts.md#edit_caption), [`edit_media`](shortcuts.md#edit_media) and [`edit_reply_markup`](shortcuts.md#edit_reply_markup) treat [`MessageNotModified`](errors.md#MessageNotModified) (a button pressed twice) as success: they return the message they were given (`True` for an [`InaccessibleMessage`](types.md#InaccessibleMessage)); `safe_edits=False` lets it through. `edit_text(message, text=..., fallback="send")` (off unless passed) sends the text as a new message into the same chat (topic and business connection as [`answer_to`](shortcuts.md#answer_to)) when the edit fails with [`MessageToEditNotFound`](errors.md#MessageToEditNotFound) or [`MessageCantBeEdited`](errors.md#MessageCantBeEdited), and returns it. The generated `edit_message_*` methods always raise.

`auto_answer_callbacks=True` (the default) stops the button's loading spinner for you: when a handler matched a callback query and finished (returned or raised, the error handler included) and nothing answered it during the update (a middleware, a filter, the handler or the error handler, by [`answer_callback`](shortcuts.md#answer_callback), [`answer_callback_query`](bot-api-methods.md#answer_callback_query) or [`call`](other-bot-members-and-decorators.md#call)), the bot sends an empty `answerCallbackQuery`. A handler that answers keeps its own `text=` / `show_alert=`; a callback query that no handler matched gets no answer. A failed automatic answer is a `WARNING` on the `tgforge.dispatcher` logger, never raised or sent to [`on_error`](other-bot-members-and-decorators.md#on_error). `auto_answer_callbacks=False` switches it off:

```python
@bot.on_callback_query(data="track")
def track(callback_query):
    bot.edit_text(callback_query.message, text="Tracking")  # answered after the handler
```

`collect_albums=True` (the default) handles an album once: Telegram sends each part of an album as an update of its own, and the bot holds the parts of a message, channel post, business or guest message that carry a `media_group_id` until 1 second passed after the last one arrived (or the tenth, Telegram's maximum, arrived, or polling or the webhook server stops), sorts them by `message_id` and dispatches them as one update: the first part's, through middleware and the first handler whose filters pass for every part. The handler gets the first part and, when it declares the context, all of them in `context.album` (`[message]` for a message outside an album). Edited messages are not collected. Parts that reach different processes (several webhook servers behind a load balancer) are collected apart; `collect_albums=False` dispatches every part on its own:

```python
@bot.on_message(content="photo")  # every part is a photo
def photos(message, context):
    bot.reply_to(message, f"{len(context.album)} photos")
```

`storage=` keeps the state of [`state`](other-bot-members-and-decorators.md#state) (a new [`MemoryStorage`](#MemoryStorage) by default); it takes a sync [`Storage`](#Storage) only, an [`AsyncStorage`](#AsyncStorage) is for [`AsyncBot`](#AsyncBot). `state_ttl=` (seconds; 30 days by default, `None` for no expiry) and `max_state_size=` (bytes; 1 MiB by default, `None` for no limit) are the limits of the state: a built-in storage takes them for the options it was not given, so the priority is "explicit in the storage > on the bot > the default", and bots sharing a storage must give the same values for its unset options (else a `ValueError` here). A storage of your own keeps its own expiry; `max_state_size` still applies to it, unless it has a `max_record_size` attribute. A larger record raises [`StateTooLarge`](#StateTooLarge) before anything is written.

Defaults for every call: `parse_mode=` (`"HTML"`, `"MarkdownV2"`), `link_preview=False` (no link previews; or `link_preview_options=` a [`LinkPreviewOptions`](types.md#LinkPreviewOptions), not both), `protect_content=` and `disable_notification=`. Each fills its parameter wherever a call leaves it out: every method that takes it, shortcuts and [`call`](other-bot-members-and-decorators.md#call) included, and the structs inside a call that have the field (the captions of a media group, inline query results, [`InputTextMessageContent`](types.md#InputTextMessageContent)). A value passed to the call wins; `parse_mode=""` sends one message as plain text, and `entities=` / `caption_entities=` given in a call or a struct keep the default `parse_mode` out of it:

```python
bot = Bot(token, parse_mode="HTML", link_preview=False)
bot.send_message(chat_id, "<b>bold</b>")  # sent with parse_mode="HTML"
```

Use it as a context manager, or call [`close_client`](other-bot-members-and-decorators.md#close_client) when done:

```python
with Bot(token) as bot:
    me = bot.get_me()
```

Args: token: The token from @BotFather. base_url: The Bot API server: a local Bot API server if you run one. client: Your own `httpx.Client` (proxies, limits, timeouts); you close it. transport: An `httpx.BaseTransport` for the bot's own client (`httpx.MockTransport` in tests). connect_retries: How many times a request that never left the bot is sent again (`0`: off). connect_backoff: Seconds before the first such retry, doubled before each next one (at most 30). flood_retries: How many times a call refused with [`TooManyRequests`](errors.md#TooManyRequests) is sent again (`0`: off). max_retry_after: A `retry_after` above this many seconds is raised at once instead of waited out. rate_limit: Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all. safe_edits: The `edit_*` shortcuts treat [`MessageNotModified`](errors.md#MessageNotModified) (nothing changed) as success. auto_answer_callbacks: Answer a callback query that a matched handler left unanswered. collect_albums: Dispatch an album once, its parts in `context.album`. storage: Where `bot.state(...)` keeps dialog state (a new [`MemoryStorage`](#MemoryStorage) by default). state_ttl: Seconds after its last write a state expires, unless the storage has `ttl=` (`None`: never). max_state_size: The largest encoded state record in bytes, unless the storage sets one (`None`: no limit). parse_mode: Default `parse_mode` of every call (`"HTML"`, `"MarkdownV2"`). link_preview: `False` turns link previews off in every call. link_preview_options: Default `link_preview_options` of every call (not together with `link_preview`). protect_content: Default `protect_content` of every call. disable_notification: Default `disable_notification` of every call.

### `Context` { #Context }

Class (tgforge.context).

```python
class Context
Context(bot: _BotT, update: Update, user: User | None, chat: Chat | None, album: list[Message] | None = None, /)
```

The context of one update, passed to handlers, middleware and the error handler that declare it.

Annotate it with the bot it comes from, `context: Context[Bot]` or `context: Context[AsyncBot]`, to type `bot`; an unannotated `context` works the same. Every attribute is read-only. Built by the bot for each update; user code does not construct it.

On [`AsyncBot`](#AsyncBot) declaring `context` serializes the updates of one author in one chat: the per-key state lock is awaited when the `context` is handed over, since `state` and `data` are attributes and cannot await a lock another task holds. Long work belongs in `bot.run_in_background(...)`, which holds no lock; a handler that needs only the user reads `message.from_user` (`callback_query.from_user`, …) and does not declare `context`. On [`Bot`](#Bot) the lock is taken only at the first state access.

### `HealthStatus` { #HealthStatus }

Class (tgforge.health).

```python
class HealthStatus
HealthStatus(*, running: bool, last_poll_at: datetime | None, age: float | None, healthy: bool)
```

The health of the bot's long polling at one moment, from `bot.health(window=…)`.

### `Router` { #Router }

Class (tgforge.router).

```python
class Router
Router()
```

A set of handlers for `bot.include(router)`, with the same `on_<kind>` decorators as the bots.

Handlers may be plain `def` (for [`Bot`](#Bot)) or `async def` (for [`AsyncBot`](#AsyncBot)); the bot checks their kind when it includes the router. A router can include other routers and be included into several bots, but only once into each; once included it takes no new handlers.

### `AsyncStorage` { #AsyncStorage }

Class (tgforge.state).

```python
class AsyncStorage
AsyncStorage(*args, **kwargs)
```

An async storage: the methods of [`Storage`](#Storage), awaited; usable by [`AsyncBot`](#AsyncBot) only.

### `StateTooLarge` { #StateTooLarge }

Class (tgforge.state).

```python
class StateTooLarge
```

A state record is larger than the storage's `max_record_size=`; raised before anything is written, so the stored record stays as it was.

### `Storage` { #Storage }

Class (tgforge.state).

```python
class Storage
Storage(*args, **kwargs)
```

A sync storage: three methods over opaque `bytes` records, usable by [`Bot`](#Bot) and [`AsyncBot`](#AsyncBot).

tgforge owns what is inside a record and builds the key (a bare string, no prefix); a storage only keeps the bytes it was given and returns them unchanged. `get` returns `None` for a missing (or expired) key, `delete` of a missing key does nothing. Expiry, when a storage supports it, is a constructor option (`ttl=`), never a `set()` argument; the bot's `state_ttl=` does not reach a storage of your own. The size of a record is checked by tgforge before `set()` is called: with a `max_record_size` attribute (bytes, or `None` for no limit) a storage sets its own limit, without one it gets the bot's `max_state_size=` (`DEFAULT_MAX_RECORD_SIZE` by default).

[`AsyncBot`](#AsyncBot) runs a sync storage's calls in a worker thread (`asyncio.to_thread`) unless the class declares itself non-blocking with a class attribute `nonblocking = True` (as [`MemoryStorage`](#MemoryStorage) does): then it calls it directly in the event loop's thread, so its methods must never wait on I/O. Without the attribute a sync storage counts as blocking.

### `MemoryStorage` { #MemoryStorage }

Class (tgforge.state).

```python
class MemoryStorage
MemoryStorage(
    *,
    ttl: float | None | Unset = <unset>,
    max_record_size: int | None | Unset = <unset>,
    clock: Callable[[], float] = <built-in function monotonic>,
)
```

A sync, non-blocking [`Storage`](#Storage) keeping records in memory; the default of both bots.

Safe across threads (one `threading.Lock`, held only for a dict operation) and called directly by [`AsyncBot`](#AsyncBot) (`nonblocking = True`). `ttl=` (seconds) makes a key expire that long after its last write: 30 days (`DEFAULT_STATE_TTL`) when not given, `ttl=None` keeps keys until they are deleted (state that must live forever). Expiry is checked on read, and expired keys nobody reads are swept from time to time on write, so abandoned dialogs do not pile up. `clock=` is the time source the expiry is measured with (`time.monotonic` by default; tests pass a fake one).

`max_record_size=` (bytes) is the largest encoded state record tgforge writes into it: 1 MiB (`DEFAULT_MAX_RECORD_SIZE`) when not given, `None` for no limit; a larger record raises [`StateTooLarge`](#StateTooLarge) before anything is written.

An option not given here is taken from the bot the storage is given to (`state_ttl=` / `max_state_size=` of [`Bot`](#Bot) / [`AsyncBot`](#AsyncBot)): a value given here wins over the bot's, the bot's over the default; bots sharing the storage must then give the same values (else a `ValueError` when the second one is created).

### `SqliteStorage` { #SqliteStorage }

Class (tgforge.state).

```python
class SqliteStorage
SqliteStorage(
    path: str | os.PathLike[str],
    *,
    ttl: float | None | Unset = <unset>,
    max_record_size: int | None | Unset = <unset>,
    clock: Callable[[], float] = <built-in function time>,
)
```

A sync, blocking [`Storage`](#Storage) keeping records in an SQLite database (standard `sqlite3`).

`path` is a database file (created when missing) or `":memory:"` (a database of this storage only, lost when it is closed). Nothing is opened until the first `get` / `set` / `delete`, which creates the table `tgforge_state` when the database has none, so the file may also hold the application's own tables. A second `SqliteStorage` on the same file (after a restart, or in another process) sees the same records.

Works with both bots: [`Bot`](#Bot) calls it in its worker threads, [`AsyncBot`](#AsyncBot) through `asyncio.to_thread` (it does not declare `nonblocking`), so the event loop never waits on the disk. One connection is shared by all threads, behind a lock held for one statement (or one write transaction).

`ttl=` (seconds) makes a key expire that long after its last write: 30 days (`DEFAULT_STATE_TTL`) when not given, `ttl=None` keeps keys until they are deleted (state that must live forever). The expiry time is stored with the row: an expired row reads as missing, and expired rows are removed on every write. `clock=` is the time source (`time.time` by default: wall-clock time, which, unlike `time.monotonic`, still means something to the next process; tests pass a fake one).

`max_record_size=` (bytes) is the largest encoded state record tgforge writes into it: 1 MiB (`DEFAULT_MAX_RECORD_SIZE`) when not given, `None` for no limit; a larger record raises [`StateTooLarge`](#StateTooLarge) before anything is written.

An option not given here is taken from the bot the storage is given to (`state_ttl=` / `max_state_size=` of [`Bot`](#Bot) / [`AsyncBot`](#AsyncBot)): a value given here wins over the bot's, the bot's over the default; bots sharing the storage must then give the same values (else a `ValueError` when the second one is created).

The storage is not closed by the bots: call `close` (or use it as a context manager) when the bot is done.

### `AsyncStateHandle` { #AsyncStateHandle }

Class (tgforge.state).

```python
class AsyncStateHandle
AsyncStateHandle(storage: AsyncStorage, key: str, max_size: int | None, /)
```

The state and data of one key (a user in a chat), returned by `bot.state(...)`.

Every method reads (and writes) the storage there and then; nothing is cached on the handle, so a second handle of the same key sees the values at once. A state is a `str` (a `StrEnum` member is stored as its value) or `None`; `""` is not a state, setting it clears the state. The data is a `dict` of what JSON can carry; anything else is a `TypeError` at write, and a record larger than the storage's `max_record_size` a [`StateTooLarge`](#StateTooLarge); either way the stored values stay as they were.

The handle takes no lock: a write through it races with the session of an update of the same key like a write from another process, and the session's record wins when the session saves afterwards.

On [`AsyncBot`](#AsyncBot) the methods are awaited, and the storage is called the way [`AsyncBot`](#AsyncBot) always calls it: an [`AsyncStorage`](#AsyncStorage) directly, a sync storage in a worker thread unless it declares `nonblocking = True` ([`MemoryStorage`](#MemoryStorage)).

### `StateHandle` { #StateHandle }

Class (tgforge.state).

```python
class StateHandle
StateHandle(storage: Storage, key: str, max_size: int | None, /)
```

The state and data of one key (a user in a chat), returned by `bot.state(...)`.

Every method reads (and writes) the storage there and then; nothing is cached on the handle, so a second handle of the same key sees the values at once. A state is a `str` (a `StrEnum` member is stored as its value) or `None`; `""` is not a state, setting it clears the state. The data is a `dict` of what JSON can carry; anything else is a `TypeError` at write, and a record larger than the storage's `max_record_size` a [`StateTooLarge`](#StateTooLarge); either way the stored values stay as they were.

The handle takes no lock: a write through it races with the session of an update of the same key like a write from another process, and the session's record wins when the session saves afterwards.

On [`AsyncBot`](#AsyncBot) the methods are awaited, and the storage is called the way [`AsyncBot`](#AsyncBot) always calls it: an [`AsyncStorage`](#AsyncStorage) directly, a sync storage in a worker thread unless it declares `nonblocking = True` ([`MemoryStorage`](#MemoryStorage)).

### `check_secret_token` { #check_secret_token }

Function (tgforge.webhook).

```python
check_secret_token(header: str | bytes | None, secret_token: str) -> bool
```

Whether a webhook request carries the expected secret: `header` is the value of the `SECRET_TOKEN_HEADER` header (`None` when the request has none), `secret_token` the one given to `setWebhook`.

Compared in constant time (`hmac.compare_digest`), so the time taken does not tell how much of a guess was right. A missing or empty header never matches. Answer 403 and do not call [`process_update`](other-bot-members-and-decorators.md#process_update) when this is `False`. Reading the header is the framework's job (most look header names up ignoring case); `bytes` are accepted for raw ASGI headers. A `secret_token` that `setWebhook` would reject (empty, longer than 256 characters, or with a character other than `A-Z`, `a-z`, `0-9`, `_`, `-`) is a `ValueError`: no webhook can have it.

### `AsyncMockBot` { #AsyncMockBot }

Class (tgforge.testing).

```python
class AsyncMockBot(AsyncBot)
AsyncMockBot(
    token: str | None = None,
    /,
    *,
    base_url: str = 'https://api.telegram.org',
    connect_retries: int = 3,
    connect_backoff: float = 0.5,
    flood_retries: int = 3,
    max_retry_after: float = 60.0,
    rate_limit: bool = False,
    safe_edits: bool = True,
    auto_answer_callbacks: bool = True,
    collect_albums: bool = True,
    storage: AsyncStorage | Storage | None = None,
    state_ttl: float | None = 2592000,
    max_state_size: int | None = 1048576,
    parse_mode: str | None = None,
    link_preview: bool | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    protect_content: bool | None = None,
    disable_notification: bool | None = None,
)
```

An [`AsyncBot`](#AsyncBot) that never leaves the process: [`MockBot`](#MockBot) for `asyncio`.

The same recording and answers as [`MockBot`](#MockBot) (`set_answer`, `set_error` and `set_file` are plain methods here too, an answer function a plain `def`); the bot's methods are awaited:

```python
bot = AsyncMockBot()
await bot.send_message(42, "Hi")
assert bot.calls[-1].method == "send_message"
```

### `Call` { #Call }

Class (tgforge.testing).

```python
class Call
Call(method: str, params: dict[str, Any])
```

One request a mock bot made, in `bot.calls`.

`method` is the snake_case name (`"send_message"`; a shortcut is recorded as the method it sends, `call()` as its docs name in snake_case); `params` are the parameters by their docs names, as sent: the bot defaults filled in, `None` left out, an [`InputFile`](types.md#InputFile) kept as the object.

### `MockBot` { #MockBot }

Class (tgforge.testing).

```python
class MockBot(Bot)
MockBot(
    token: str | None = None,
    /,
    *,
    base_url: str = 'https://api.telegram.org',
    connect_retries: int = 3,
    connect_backoff: float = 0.5,
    flood_retries: int = 3,
    max_retry_after: float = 60.0,
    rate_limit: bool = False,
    safe_edits: bool = True,
    auto_answer_callbacks: bool = True,
    collect_albums: bool = True,
    storage: Storage | None = None,
    state_ttl: float | None = 2592000,
    max_state_size: int | None = 1048576,
    parse_mode: str | None = None,
    link_preview: bool | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    protect_content: bool | None = None,
    disable_notification: bool | None = None,
)
```

A [`Bot`](#Bot) that never leaves the process: for tests.

Every method, shortcut, decorator and option of [`Bot`](#Bot), with a fixed fake token (a token passed first is ignored, so `MockBot(token)` replaces `Bot(token)`) and without `client=` / `transport=` (an in-process fake transport). Each request is recorded in `calls` and answered by `set_answer` / `set_error`, or by default: `True` for a method that returns `True`, a [`Message`](types.md#Message) for one that sends or edits a message (the chat and the text or caption from the params, an increasing `message_id`), a [`MessageId`](types.md#MessageId) for `copy_message`, the bot user `MockBot` for `get_me()`; any other method raises `LookupError` until an answer is set. `set_file` makes a file downloadable (`get_file` and `download()`). Updates reach the handlers through `feed_message`, `feed_callback_query` and `feed_update`, held albums through `flush_albums`:

```python
bot = MockBot()
bot.send_message(42, "Hi")
assert bot.calls[-1] == Call("send_message", {"chat_id": 42, "text": "Hi"})
```

### `update_kind_payload` { #update_kind_payload }

Function (tgforge.updates).

```python
update_kind_payload(update: Update) -> UpdateKindPayload | None
```

The kind of `update` and its payload: the first field set, in docs order.

`None` if no known field is set: an update of a kind added to the Bot API after this version decodes with only `update_id`, and the caller decides what to do with it.
