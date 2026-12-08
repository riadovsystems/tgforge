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
