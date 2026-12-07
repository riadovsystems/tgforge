# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

> ⚠️ Early development, not released yet (PyPI holds a placeholder). What works now: every Bot API method and type,
> generated from the docs, on a sync `Bot` and an async `AsyncBot`, file uploads and typed errors. Not there yet:
> handlers and polling (the dispatcher), shortcuts such as `bot.reply_to(message, …)`, state, `MockBot`,
> `llms.txt`, the `doc` CLI and the daily auto-update.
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

## What works now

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

The top level holds only `Bot`, `AsyncBot`, `InputFile` and the version; everything else is in `tgforge.types`,
`tgforge.errors`, `tgforge.enums` and `tgforge.updates`. A method that tgforge does not know yet is one call away:
`bot.call("newMethod", chat_id=CHAT_ID)` returns the plain decoded JSON.

## Versioning

Once the generated API lands, `tgforge X.Y.Z` follows **Telegram Bot API X.Y**; `Z` counts tgforge releases for that
Bot API version. `tgforge.BOT_API_VERSION` tells which one you have. Details: [DEC-002](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/DECISIONS.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
