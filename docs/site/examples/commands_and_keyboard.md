# `commands_and_keyboard.py`

Commands, an inline keyboard and callback queries.

`/start` greets, `/help` lists the commands, `/menu` sends a message with buttons. Pressing a drink edits that message in place; pressing the same drink twice would make Telegram answer "message is not modified", which the `edit_text` shortcut ignores (`safe_edits=True`, the default). A pressed button gets its spinner stopped by the bot after the handler (`auto_answer_callbacks=True`) unless the handler answers itself, as `close_menu` does.

```text
BOT_TOKEN=123456:ABC... python examples/commands_and_keyboard.py
```

[`examples/commands_and_keyboard.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/commands_and_keyboard.py) on GitHub:

```python
"""Commands, an inline keyboard and callback queries.

`/start` greets, `/help` lists the commands, `/menu` sends a message with buttons. Pressing a drink edits that message
in place; pressing the same drink twice would make Telegram answer "message is not modified", which the `edit_text`
shortcut ignores (`safe_edits=True`, the default). A pressed button gets its spinner stopped by the bot after the
handler (`auto_answer_callbacks=True`) unless the handler answers itself, as `close_menu` does.

    BOT_TOKEN=123456:ABC... python examples/commands_and_keyboard.py
"""

import os

from tgforge import Bot
from tgforge.types import CallbackQuery, InlineKeyboardMarkup, Message
from tgforge.utils.keyboards import button, inline_keyboard

DRINKS = ["Tea", "Coffee", "Cocoa"]
HELP = "/menu - choose a drink\n/help - this list"


def drinks_menu() -> InlineKeyboardMarkup:
    drinks = [button(drink, data=f"drink:{drink}") for drink in DRINKS]
    return inline_keyboard([drinks, [button("Close", data="close")]])


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        bot.reply_to(message, f"Hi! I take drink orders.\n\n{HELP}")

    @bot.on_message(commands="help")
    def show_help(message: Message) -> None:
        bot.answer_to(message, HELP)

    @bot.on_message(commands="menu")
    def show_menu(message: Message) -> None:
        bot.answer_to(message, "What would you like?", reply_markup=drinks_menu())

    @bot.on_callback_query(prefix="drink:")
    def choose_drink(callback_query: CallbackQuery) -> None:
        drink = (callback_query.data or "").removeprefix("drink:")
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text=f"One {drink}, coming up. Another?", reply_markup=drinks_menu())
        # no answer_callback(...) here: the bot answers the query after the handler

    @bot.on_callback_query(data="close")
    def close_menu(callback_query: CallbackQuery) -> None:
        bot.answer_callback(callback_query, text="Menu closed")
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text="Send /menu to order again.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```
