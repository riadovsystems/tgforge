<!-- source: calling-the-api.md sha256:6105b52795736f758504910919e3bfcb485ad1ba8af33f1fb57af0b1c19f22e9 -->

# Wywoływanie API { #calling-the-api }

Bezpośrednie wywołania Bot API. `Bot` to klient synchroniczny; `AsyncBot` ma te same metody i parametry, tylko
z `await`.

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
