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
