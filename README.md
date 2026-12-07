# tgforge

**Telegram Bot API for Python — the whole API, fully typed, updated the day Telegram ships a new version.**

> ⚠️ Early development. The name is reserved on PyPI; the API below is the design target, not working code yet.
> Roadmap: [docs/dev/ROADMAP.md](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/ROADMAP.md).

## Why

- **The whole Bot API.** Every method and type is generated from the official documentation, so nothing is missing
  and nothing lags behind.
- **Same-day updates.** A daily job detects a new Bot API release, regenerates the code and opens a pull request.
- **Names you already know.** `sendMessage` → `bot.send_message`, parameters exactly as in the
  [official docs](https://core.telegram.org/bots/api). Conveniences live on top and never rename the base API.
- **Simple.** One `bot` object, filters as decorator arguments, no magic.
- **Built for humans and AI agents.** Full type hints, docstrings from the official docs, `py.typed`, `llms.txt`,
  an offline `python -m tgforge doc <method>` reference and a `MockBot` for tests.

## Design target

```python
from tgforge import Bot, CallbackQuery, Context, Message, btn, inline

bot = Bot(TOKEN)


@bot.on_message(commands=["start"])
async def start(msg: Message):
    await msg.reply("Hi! What's your name?", reply_markup=inline([[btn("Skip", data="skip")]]))
    await bot.state(msg).set("waiting_name")


@bot.on_message(state="waiting_name")
async def got_name(msg: Message, ctx: Context):  # ctx is optional: declare it only when you need it
    await ctx.state.clear()
    await bot.send_message(chat_id=msg.chat.id, text=f"Nice to meet you, {msg.text}")


@bot.on_callback(data="skip")
async def skip(cb: CallbackQuery):  # callback queries are answered automatically
    await bot.state(cb).clear()


bot.run_polling()
```

## Versioning

Once the generated API lands, `tgforge X.Y.Z` follows **Telegram Bot API X.Y**; `Z` counts tgforge releases for that
Bot API version. `tgforge.BOT_API_VERSION` tells which one you have. Details: [DEC-002](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/DECISIONS.md).

## License

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
