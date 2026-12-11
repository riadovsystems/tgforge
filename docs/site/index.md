# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

**Documentation:** [tgforge.riadov.app](index.md): the guide, a page per topic, the reference of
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
  [guide for agents writing bots](for-ai-agents.md) shipped in the package,
  [`llms.txt`](llms.txt), an offline `python -m tgforge doc <name>` reference,
  [`MockBot`](testing.md) for tests without the network and
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) tested in CI.

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
