# `inline_mode.py`

Inline mode: type `@your_bot green` in any chat and pick a tea card to send there.

Turn inline mode on for the bot in @BotFather (`/setinline`) first. Each query is answered with `bot.answer_inline(...)`: articles whose message is an HTML card built with `tgforge.utils.html` (plain text in it escaped), a page at a time (`next_offset` asks Telegram for the next page when the user scrolls), and a button above the results that opens the private chat with `/start inline_help`.

```text
BOT_TOKEN=123456:ABC... python examples/inline_mode.py
```

[`examples/inline_mode.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/inline_mode.py) on GitHub:

```python
"""Inline mode: type `@your_bot green` in any chat and pick a tea card to send there.

Turn inline mode on for the bot in @BotFather (`/setinline`) first. Each query is answered with
`bot.answer_inline(...)`: articles whose message is an HTML card built with `tgforge.utils.html` (plain text in it
escaped), a page at a time (`next_offset` asks Telegram for the next page when the user scrolls), and a button above
the results that opens the private chat with `/start inline_help`.

    BOT_TOKEN=123456:ABC... python examples/inline_mode.py
"""

import os

from tgforge import Bot
from tgforge.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InlineQueryResultsButton,
    InputTextMessageContent,
    Message,
)
from tgforge.utils import html

TEAS = {
    "assam": ("Assam", "Black tea from India, malty and strong"),
    "darjeeling": ("Darjeeling", "Black tea from India, light and floral"),
    "earl-grey": ("Earl Grey", "Black tea with bergamot"),
    "genmaicha": ("Genmaicha", "Green tea with roasted brown rice"),
    "gunpowder": ("Gunpowder", "Green tea rolled into pellets"),
    "jasmine": ("Jasmine", "Green tea scented with jasmine blossoms"),
    "matcha": ("Matcha", "Powdered green tea, whisked"),
    "oolong": ("Oolong", "Half-oxidised tea from Taiwan"),
    "pu-erh": ("Pu-erh", "Fermented tea from Yunnan"),
    "rooibos": ("Rooibos", "Red bush from South Africa, no caffeine"),
    "sencha": ("Sencha", "Steamed green tea from Japan"),
    "white-peony": ("White Peony", "White tea, buds and young leaves"),
}
PER_PAGE = 10  # up to 50 results per answer


def tea_card(tea_id: str) -> InlineQueryResultArticle:
    name, description = TEAS[tea_id]
    card = html.join([html.bold(name), "\n", description, "\n\n", html.link("Order", f"https://example.com/{tea_id}")])
    return InlineQueryResultArticle(
        id=tea_id,  # 1-64 bytes, unique within the answer
        title=name,
        description=description,
        input_message_content=InputTextMessageContent(message_text=card, parse_mode="HTML"),
    )


def register(bot: Bot) -> None:
    @bot.on_inline_query()
    def search(inline_query: InlineQuery) -> None:
        words = inline_query.query.lower().split()
        found = [
            tea_id
            for tea_id, (name, description) in TEAS.items()
            if all(word in f"{name} {description}".lower() for word in words)
        ]
        start = int(inline_query.offset) if inline_query.offset.isdecimal() else 0
        page = found[start : start + PER_PAGE]
        more = start + PER_PAGE < len(found)
        bot.answer_inline(
            inline_query,
            results=[tea_card(tea_id) for tea_id in page],
            cache_time=300,  # the same query from anyone gets these results for 5 minutes
            next_offset=str(start + PER_PAGE) if more else "",
            button=InlineQueryResultsButton(text="How does this work?", start_parameter="inline_help"),
        )

    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        if message.start_payload == "inline_help":
            bot.reply_to(message, "In any chat, type @ and my username, then a word such as 'green', and tap a tea.")
        else:
            bot.reply_to(message, "Hi! I work inline: type my username and a tea in any chat.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```
