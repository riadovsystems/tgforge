# `routers/`

A bot split into modules: each module holds a `Router`, this entry point builds the bot and includes them.

`bot.include(router)` adds a router's handlers at that point of the bot's order, so the catch-all handler registered below, after the includes, only gets the messages no module took. Run this file; its directory is then on the import path, so the modules next to it import by name:

```text
BOT_TOKEN=123456:ABC... python examples/routers/main.py
```

The files of [`examples/routers/`](https://github.com/riadovsystems/tgforge/tree/main/examples/routers) on GitHub, `main.py` first.

## `main.py`

[`examples/routers/main.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/routers/main.py) on GitHub:

```python
"""A bot split into modules: each module holds a `Router`, this entry point builds the bot and includes them.

`bot.include(router)` adds a router's handlers at that point of the bot's order, so the catch-all handler registered
below, after the includes, only gets the messages no module took. Run this file; its directory is then on the import
path, so the modules next to it import by name:

    BOT_TOKEN=123456:ABC... python examples/routers/main.py
"""

import os

import catalog
import welcome

from tgforge import Bot
from tgforge.types import Message


def register(bot: Bot) -> None:
    bot.include(welcome.router)
    bot.include(catalog.router)

    @bot.on_message(content="text")
    def unknown(message: Message) -> None:
        bot.reply_to(message, "Sorry, I did not get that. Send /help to see what I can do.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```

## `catalog.py`

[`examples/routers/catalog.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/routers/catalog.py) on GitHub:

```python
"""The catalog: `/catalog` sends a page of teas with page buttons; a tea button shows that tea.

Buttons carry short callback data (`catalog:2`, `tea:7`) read back with the `prefix=` filter. Turning to the page shown
already makes Telegram answer "message is not modified", which `edit_text` ignores (`safe_edits=True`), and every
pressed button is answered after its handler (`auto_answer_callbacks=True`).
"""

from tgforge import Bot
from tgforge.context import Context
from tgforge.router import Router
from tgforge.types import CallbackQuery, InlineKeyboardMarkup, Message
from tgforge.utils.keyboards import button, inline_keyboard, page_of, pagination

router = Router()

TEAS = ["Assam", "Darjeeling", "Earl Grey", "Genmaicha", "Jasmine", "Matcha", "Oolong", "Pu-erh", "Rooibos", "Sencha"]
PER_PAGE = 4
PAGES = (len(TEAS) + PER_PAGE - 1) // PER_PAGE


def catalog_page(page: int) -> InlineKeyboardMarkup:
    first = (page - 1) * PER_PAGE
    teas = page_of(TEAS, page, per_page=PER_PAGE)
    rows = [[button(tea, data=f"tea:{first + number}")] for number, tea in enumerate(teas)]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="catalog:")])


@router.on_message(commands="catalog")
def show_catalog(message: Message, context: Context[Bot]) -> None:
    context.bot.reply_to(message, "Our teas:", reply_markup=catalog_page(1))


@router.on_callback_query(prefix="catalog:")
def turn_page(callback_query: CallbackQuery, context: Context[Bot]) -> None:
    page = int((callback_query.data or "").removeprefix("catalog:"))
    if callback_query.message is not None:
        context.bot.edit_text(callback_query.message, text="Our teas:", reply_markup=catalog_page(page))


@router.on_callback_query(prefix="tea:")
def show_tea(callback_query: CallbackQuery, context: Context[Bot]) -> None:
    tea = TEAS[int((callback_query.data or "").removeprefix("tea:"))]
    context.bot.answer_callback(callback_query, text=f"{tea}: 100 g for 6 EUR")
```

## `welcome.py`

[`examples/routers/welcome.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/routers/welcome.py) on GitHub:

```python
"""`/start` and `/help`: a `Router` of its own, included by `main.py`.

A router's handlers reach the bot through `context.bot`, so this module never imports `main.py` (no import cycle) and
could go into another bot as it is.
"""

from tgforge import Bot
from tgforge.context import Context
from tgforge.router import Router
from tgforge.types import Message

router = Router()

HELP = "/catalog - browse the teas\n/help - this list"


@router.on_message(commands="start")
def start(message: Message, context: Context[Bot]) -> None:
    name = message.from_user.first_name if message.from_user is not None else "there"
    context.bot.reply_to(message, f"Hi, {name}! Welcome to the tea shop.\n\n{HELP}")


@router.on_message(commands="help")
def show_help(message: Message, context: Context[Bot]) -> None:
    context.bot.answer_to(message, HELP)
```
