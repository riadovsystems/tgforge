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
  official docs with a hand-written, tested example for every method, a
  [guide for agents writing bots](https://tgforge.riadov.app/for-ai-agents/) shipped in the package,
  [`llms.txt`](https://tgforge.riadov.app/llms.txt), an offline `python -m tgforge doc <name>` reference,
  [`MockBot`](https://tgforge.riadov.app/testing/) for tests without the network and
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) tested in CI.

## Install

```bash
pip install tgforge
```

Python 3.11 or newer. The only dependencies are `httpx` and `msgspec`; `pip install "tgforge[redis]"` adds `redis`
for the Redis storage of per-user state.

## A complete bot

`bot.py`:

```python
import os

from tgforge import Bot
from tgforge.types import Message

TOKEN = os.environ["BOT_TOKEN"]  # the token @BotFather gave you
bot = Bot(TOKEN)


@bot.on_message(commands="start")
def start(message: Message) -> None:
    bot.reply_to(message, "Hi! I am a tgforge bot.")


bot.run_polling()
```

Run it with your bot's token in `BOT_TOKEN` (`$env:BOT_TOKEN = "123456:ABC…"` in PowerShell), then send `/start` to
the bot in Telegram; Ctrl+C stops it:

```bash
BOT_TOKEN="123456:ABC…" python bot.py
```

## What's in it

- [Calling the API](https://tgforge.riadov.app/calling-the-api/): every Bot API method on `Bot` and `AsyncBot`, typed
  results and errors, file uploads.
- [Handling updates](https://tgforge.riadov.app/handling-updates/): handlers with filters, routers, middleware,
  errors, the context, per-user state, long polling and webhooks.
- [Conveniences](https://tgforge.riadov.app/conveniences/): bot-wide defaults, retries, HTML and keyboard helpers,
  long texts, albums, downloads, deep links, broadcasts, throttling, each with an off switch.
- [Testing](https://tgforge.riadov.app/testing/): `MockBot` and `AsyncMockBot`, a bot tested without the network.
- [For AI agents](https://tgforge.riadov.app/for-ai-agents/), [package layout](https://tgforge.riadov.app/package-layout/)
  and [versioning](https://tgforge.riadov.app/versioning/).

## Links

- [The docs site](https://tgforge.riadov.app/): every page above, also in Ukrainian, Russian and Polish.
- [The guide for agents writing bots](https://tgforge.riadov.app/guide/), also printed by `python -m tgforge agents`.
- [The reference](https://tgforge.riadov.app/reference/bot-api-methods/) of every method, type, error and helper,
  also offline: `python -m tgforge doc <name>`.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt), the docs for language models: a table of contents of small
  per-topic files.
- [Examples](https://tgforge.riadov.app/examples/): complete bots, each tested in CI.
- [The changelog](https://github.com/riadovsystems/tgforge/blob/main/CHANGELOG.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
