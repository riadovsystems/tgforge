# `dialog_with_state.py`

A dialog in steps: `context.state` names the step, `context.data` keeps the answers.

`/signup` asks for a name, then an age, then confirms; `/cancel` stops at any step. State and data are kept in an SQLite file by `SqliteStorage`, so a restarted bot continues the dialogs where they stopped.

```text
BOT_TOKEN=123456:ABC... python examples/dialog_with_state.py
```

[`examples/dialog_with_state.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/dialog_with_state.py) on GitHub:

```python
"""A dialog in steps: `context.state` names the step, `context.data` keeps the answers.

`/signup` asks for a name, then an age, then confirms; `/cancel` stops at any step. State and data are kept in an
SQLite file by `SqliteStorage`, so a restarted bot continues the dialogs where they stopped.

    BOT_TOKEN=123456:ABC... python examples/dialog_with_state.py
"""

import os

from tgforge import Bot
from tgforge.context import Context
from tgforge.state import SqliteStorage
from tgforge.types import Message


def register(bot: Bot) -> None:
    @bot.on_message(commands="signup")
    def signup(message: Message, context: Context[Bot]) -> None:
        context.state = "name"
        bot.reply_to(message, "What is your name?")

    @bot.on_message(commands="cancel", state="*")
    def cancel(message: Message, context: Context[Bot]) -> None:
        context.state = None
        context.data.clear()
        bot.reply_to(message, "Cancelled. Send /signup to start again.")

    @bot.on_message(state="name", content="text")
    def ask_age(message: Message, context: Context[Bot]) -> None:
        context.data["name"] = message.text
        context.state = "age"
        bot.reply_to(message, f"Nice to meet you, {message.text}! How old are you?")

    @bot.on_message(state="age", content="text")
    def finish(message: Message, context: Context[Bot]) -> None:
        age = (message.text or "").strip()
        if not age.isdecimal():
            bot.reply_to(message, "Please send your age as a number, like 30.")
            return  # the state stays "age": the next message is another try
        context.data["age"] = int(age)
        context.state = None
        bot.reply_to(message, f"Signed up: {context.data['name']}, {age}.")


if __name__ == "__main__":
    storage = SqliteStorage("dialog_state.sqlite3")
    bot = Bot(os.environ["BOT_TOKEN"], storage=storage)
    register(bot)
    try:
        bot.run_polling()
    finally:
        storage.close()
```
