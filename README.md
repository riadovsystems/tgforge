# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

> ⚠️ Early development, not released yet (PyPI holds a placeholder). What works now: every Bot API method and type,
> generated from the docs, on a sync `Bot` and an async `AsyncBot`, file uploads, typed errors and shortcuts such
> as `bot.reply_to(message, …)`. Not there yet: handlers and polling (the dispatcher), state, `MockBot`, `llms.txt`,
> the `doc` CLI and the daily auto-update.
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

Shortcuts are methods of the bot that take a received object and read the chat, message or query id from it, so
you pass only what you want to say. They have the same names on `Bot` and `AsyncBot` and call one generated method
(`reply_to` → `send_message`), so the remaining parameters of that method are there, and the optional ones are keyword-only:

```python
from tgforge import Bot
from tgforge.types import CallbackQuery, Message


def on_message(bot: Bot, message: Message) -> None:
    bot.reply_to(message, "Order #17 is ready", parse_mode="HTML")  # quotes the message, same chat and topic


def on_callback(bot: Bot, callback_query: CallbackQuery) -> None:
    bot.answer_callback(callback_query, text="Confirmed")
    if callback_query.message is not None:
        bot.edit_text(callback_query.message, text="Order #17 confirmed")
```

Also there: `answer_to` (same chat, no quote), `edit_caption`, `edit_media`, `edit_reply_markup`, `delete`,
`forward`, `copy`, `pin`, `unpin`, `react`, `answer_inline`, `answer_shipping`, `answer_pre_checkout` and
`answer_widget`. Until the dispatcher lands, the objects come from your own loop over `bot.get_updates()`.

The top level holds only `Bot`, `AsyncBot`, `InputFile` and the version; everything else is in `tgforge.types`,
`tgforge.errors`, `tgforge.enums` and `tgforge.updates`. A method that tgforge does not know yet is one call away:
`bot.call("newMethod", chat_id=CHAT_ID)` returns the plain decoded JSON.

## Versioning

Once the generated API lands, `tgforge X.Y.Z` follows **Telegram Bot API X.Y**; `Z` counts tgforge releases for that
Bot API version. `tgforge.BOT_API_VERSION` tells which one you have. Details: [DEC-002](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/DECISIONS.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
