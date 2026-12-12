# Calling the API

Direct Bot API calls. `Bot` is the sync client; `AsyncBot` has the same methods and parameters, awaited.

The examples use `TOKEN`, your bot's token from @BotFather (read from the environment, as in [the complete
bot](https://tgforge.riadov.app/#a-complete-bot): `TOKEN = os.environ["BOT_TOKEN"]`), and `CHAT_ID`, the id of a chat
the bot may write to (a user who started it, or a group it is in).

```python
from tgforge import Bot, InputFile
from tgforge.errors import BotBlocked
from tgforge.types import InlineKeyboardButton, InlineKeyboardMarkup

with Bot(TOKEN) as bot:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Track", url="https://example.com")]])
    bot.send_message(CHAT_ID, "Your order is ready", reply_markup=keyboard)
    try:
        bot.send_photo(CHAT_ID, InputFile("receipt.png"), caption="Receipt")
    except BotBlocked:
        pass  # the user blocked the bot
```

```python
import asyncio

from tgforge import AsyncBot


async def main() -> None:
    async with AsyncBot(TOKEN) as bot:
        me = await bot.get_me()
        await bot.send_message(CHAT_ID, f"Hi, I am {me.first_name}")


asyncio.run(main())
```
