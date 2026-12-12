# Вызов API { #calling-the-api }

Прямые вызовы Bot API. `Bot` — синхронный клиент; у `AsyncBot` те же методы и параметры, только с `await`.

Примеры используют `TOKEN` — токен вашего бота от @BotFather (его читают из окружения, как в [полном
боте](index.md#a-complete-bot): `TOKEN = os.environ["BOT_TOKEN"]`), и `CHAT_ID` — id чата, в который
бот может писать (пользователь, который его запустил, или группа, где он есть).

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
