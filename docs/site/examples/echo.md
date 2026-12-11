# `echo.py`

Echo bot: sends every text message back to its chat.

Run it with your bot's token from @BotFather:

```text
BOT_TOKEN=123456:ABC... python examples/echo.py
```

[`examples/echo.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/echo.py) on GitHub:

```python
"""Echo bot: sends every text message back to its chat.

Run it with your bot's token from @BotFather:

    BOT_TOKEN=123456:ABC... python examples/echo.py
"""

import os

from tgforge import Bot
from tgforge.types import Message


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        bot.reply_to(message, "Hi! Send me any text and I will send it back.")

    @bot.on_message(content="text")
    def echo(message: Message) -> None:
        if message.text is not None:
            bot.answer_to(message, message.text)


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```
