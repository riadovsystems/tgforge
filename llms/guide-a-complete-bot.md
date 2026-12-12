## A complete bot

Put the handlers in a function that takes the bot; build the real bot under `__main__`. Tests then give the same
function a `MockBot` (see "Testing").

```python
"""Support bot: /start shows two buttons; "Ask a question" starts a one-step dialog."""

import os

from tgforge import Bot
from tgforge.context import Context
from tgforge.types import CallbackQuery, Message
from tgforge.utils.keyboards import button, inline_keyboard


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        keyboard = inline_keyboard([button("Ask a question", data="ask"), button("Opening hours", data="hours")])
        bot.reply_to(message, "Hi! How can I help?", reply_markup=keyboard)

    @bot.on_callback_query(data="hours")
    def hours(callback_query: CallbackQuery) -> None:
        bot.answer_callback(callback_query, text="Mon-Fri, 9:00-18:00", show_alert=True)

    @bot.on_callback_query(data="ask")
    def ask(callback_query: CallbackQuery, context: Context[Bot]) -> None:
        context.state = "question"
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text="Send your question in one message.")
        # no answer_callback(...): the bot answers the query after the handler

    @bot.on_message(commands="cancel", state="*")  # before `question`: the first match wins
    def cancel(message: Message, context: Context[Bot]) -> None:
        context.state = None
        bot.answer_to(message, "Cancelled.")

    @bot.on_message(state="question", content="text")
    def question(message: Message, context: Context[Bot]) -> None:
        context.state = None  # the dialog is over
        context.data["last_question"] = message.text
        bot.reply_to(message, "Thanks! We answer within a day.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```

`run_polling()` runs until Ctrl+C or `bot.stop_polling()` (on Windows, Ctrl+C during the long-poll request takes
effect when it returns, within the polling `timeout`, 10 s by default; on Linux and macOS at once); `run_webhook(url)`
serves a webhook behind a reverse proxy, and `bot.process_update(body)` hands one update from your own web framework to
the handlers. A big bot splits its
handlers into modules with `tgforge.router.Router` (same decorators) and `bot.include(router)`; a router's handlers
reach the bot as `context.bot`. Keep an exposed port of `run_webhook` behind the proxy: its own limits (150
connections per client address, 5 s for the request head) make a flood of slow connections cheaper, not harmless.
