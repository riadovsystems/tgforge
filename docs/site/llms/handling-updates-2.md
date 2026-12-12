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
