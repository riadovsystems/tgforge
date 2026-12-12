# Other classes and functions

The context of a handler, routers, storages, the webhook, the testing bots and the other public names.

## `AsyncBot`

Class (tgforge). A Telegram bot for `asyncio`: every Bot API method as an `async` method.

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

## `Bot`

Class (tgforge). A Telegram bot: every Bot API method as a plain method (`bot.send_message(chat_id, "Hi")`).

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

## `Context`

Class (tgforge.context). The context of one update, passed to handlers, middleware and the error handler that declare it.

```python
class Context
Context(bot: _BotT, update: Update, user: User | None, chat: Chat | None, album: list[Message] | None = None, /)
```

## `HealthStatus`

Class (tgforge.health). The health of the bot's long polling at one moment, from `bot.health(window=…)`.

```python
class HealthStatus
HealthStatus(*, running: bool, last_poll_at: datetime | None, age: float | None, healthy: bool)
```

## `Router`

Class (tgforge.router). A set of handlers for `bot.include(router)`, with the same `on_<kind>` decorators as the bots.

```python
class Router
Router()
```

## `AsyncStorage`

Class (tgforge.state). An async storage: the methods of `Storage`, awaited; usable by `AsyncBot` only.

```python
class AsyncStorage
AsyncStorage(*args, **kwargs)
```

## `StateTooLarge`

Class (tgforge.state). A state record is larger than the storage's `max_record_size=`; raised before anything is written, so the stored record stays as it was.

```python
class StateTooLarge
```

## `Storage`

Class (tgforge.state). A sync storage: three methods over opaque `bytes` records, usable by `Bot` and `AsyncBot`.

```python
class Storage
Storage(*args, **kwargs)
```

## `MemoryStorage`

Class (tgforge.state). A sync, non-blocking `Storage` keeping records in memory; the default of both bots.

```python
class MemoryStorage
MemoryStorage(
    *,
    ttl: float | None | Unset = <unset>,
    max_record_size: int | None | Unset = <unset>,
    clock: Callable[[], float] = <built-in function monotonic>,
)
```

## `SqliteStorage`

Class (tgforge.state). A sync, blocking `Storage` keeping records in an SQLite database (standard `sqlite3`).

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

## `AsyncStateHandle`

Class (tgforge.state). The state and data of one key (a user in a chat), returned by `bot.state(...)`.

```python
class AsyncStateHandle
AsyncStateHandle(storage: AsyncStorage, key: str, max_size: int | None, /)
```

## `StateHandle`

Class (tgforge.state). The state and data of one key (a user in a chat), returned by `bot.state(...)`.

```python
class StateHandle
StateHandle(storage: Storage, key: str, max_size: int | None, /)
```

## `check_secret_token`

Function (tgforge.webhook). Whether a webhook request carries the expected secret: `header` is the value of the `SECRET_TOKEN_HEADER` header (`None` when the request has none), `secret_token` the one given to `setWebhook`.

```python
check_secret_token(header: str | bytes | None, secret_token: str) -> bool
```

## `AsyncMockBot`

Class (tgforge.testing). An `AsyncBot` that never leaves the process: `MockBot` for `asyncio`.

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

## `Call`

Class (tgforge.testing). One request a mock bot made, in `bot.calls`.

```python
class Call
Call(method: str, params: dict[str, Any])
```

## `MockBot`

Class (tgforge.testing). A `Bot` that never leaves the process: for tests.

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

## `update_kind_payload`

Function (tgforge.updates). The kind of `update` and its payload: the first field set, in docs order.

```python
update_kind_payload(update: Update) -> UpdateKindPayload | None
```
