"""Return types of ``tgforge.utils`` (DEC-095, DEC-116): checked by pyright, never run."""

from __future__ import annotations

from collections.abc import Sequence
from typing import assert_type

from tgforge.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from tgforge.utils.broadcast import BroadcastReport
from tgforge.utils.html import Html, bold, escape, join, link, mention
from tgforge.utils.keyboards import button, inline_keyboard, page_of, pagination, reply_keyboard

assert_type(escape("<b>"), Html)
assert_type(bold("Hi"), Html)
assert_type(link("site", "https://example.com"), Html)
assert_type(mention("Taras", 1), Html)
assert_type(join([bold("a"), "b"], " "), Html)

assert_type(button("Yes", data="yes"), InlineKeyboardButton)
assert_type(inline_keyboard([button("Yes", data="yes")]), InlineKeyboardMarkup)
assert_type(inline_keyboard([[button("Yes", data="yes")], [button("No", data="no")]]), InlineKeyboardMarkup)
assert_type(reply_keyboard(["Yes", KeyboardButton(text="No")], columns=2), ReplyKeyboardMarkup)
assert_type(pagination(2, 5, prefix="page:"), list[InlineKeyboardButton])
assert_type(page_of([1, 2, 3], 1, per_page=2), Sequence[int])
assert_type(page_of("abc", 1, per_page=2), Sequence[str])


def report(result: BroadcastReport) -> None:
    assert_type(result.sent, list[int | str])
    assert_type(result.blocked, list[int | str])
