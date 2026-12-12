<!-- source: calling-the-api.md sha256:0c74a5447e16d31f76d91facbdf8c0a805d41abdafe7ff777b3fd971df7d0764 -->

# Виклик API { #calling-the-api }

Прямі виклики Bot API. `Bot` — синхронний клієнт; `AsyncBot` має ті самі методи й параметри, лише з `await`.

Приклади використовують `TOKEN` — токен вашого бота від @BotFather (його читають із середовища, як у [повному
боті](https://tgforge.riadov.app/#a-complete-bot): `TOKEN = os.environ["BOT_TOKEN"]`), і `CHAT_ID` — id чату, у який бот
може писати (користувач, який його запустив, або група, де він є).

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
