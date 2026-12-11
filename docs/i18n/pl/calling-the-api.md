<!-- source: calling-the-api.md sha256:5b9bccee9c63b7a33e5a65a779a28e198ceee6b57a978ffecc1adab6b269e376 -->

# Wywoływanie API { #calling-the-api }

Bezpośrednie wywołania Bot API. `Bot` to klient synchroniczny; `AsyncBot` ma te same metody i parametry, tylko
z `await`.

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
