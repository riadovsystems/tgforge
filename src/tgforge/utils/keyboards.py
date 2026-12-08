"""Keyboards from plain functions over the generated Bot API types (DEC-095)::

    from tgforge.utils import keyboards

    markup = keyboards.inline_keyboard(
        [
            keyboards.button("Yes", data="vote:yes"),
            keyboards.button("No", data="vote:no"),
            keyboards.button("Results", url="https://example.com/results"),
        ],
        columns=2,
    )
    bot.send_message("Vote:", chat_id=chat_id, reply_markup=markup)

A list split into pages: the first page is sent, the page buttons edit that message, routed back by ``prefix=``::

    PER_PAGE = 5

    def render(number):
        pages = max(1, -(-len(ITEMS) // PER_PAGE))  # rounded up; one empty page for no items
        number = min(number, pages)  # a stale button after the list shrank
        shown = keyboards.page_of(ITEMS, number, per_page=PER_PAGE)
        rows = [[keyboards.button(item, data=f"item:{item}")] for item in shown]
        nav = keyboards.pagination(number, pages, prefix="page:")
        return f"Page {number} of {pages}", keyboards.inline_keyboard([*rows, nav] if nav else rows)

    text, markup = render(1)
    bot.send_message(text, chat_id=chat_id, reply_markup=markup)

    @bot.on_callback_query(prefix="page:")
    def turn(callback_query):
        text, markup = render(int(callback_query.data.removeprefix("page:")))
        bot.edit_text(callback_query.message, text=text, reply_markup=markup)

With ``safe_edits=True`` (the default) pressing the current-page button is an edit that changes nothing, returned as a
success rather than ``MessageNotModified``; the automatic answer (``auto_answer_callbacks=True``) clears the button's
spinner.

A flat list of buttons is cut into rows of ``columns`` buttons (the last row may be shorter); a list of lists is kept
as the rows you wrote. The results are the ordinary :class:`~tgforge.types.InlineKeyboardMarkup`,
:class:`~tgforge.types.ReplyKeyboardMarkup` and :class:`~tgforge.types.InlineKeyboardButton`, nothing to learn on top.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import TypeGuard, TypeVar, cast

from tgforge._checks import is_instance, is_int
from tgforge._generated.enums import InlineKeyboardButtonStyle
from tgforge._generated.types import (
    CallbackGame,
    CopyTextButton,
    DisabledButton,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    LoginUrl,
    ReplyKeyboardMarkup,
    SwitchInlineQueryChosenChat,
    WebAppInfo,
)

__all__ = ["button", "inline_keyboard", "page_of", "pagination", "reply_keyboard"]

_T = TypeVar("_T")
_B = TypeVar("_B")

_MAX_DATA_BYTES = 64
"""The Bot API's limit on ``callback_data``: 1-64 bytes."""


def button(
    text: str,
    *,
    data: str | None = None,
    url: str | None = None,
    web_app: WebAppInfo | None = None,
    login_url: LoginUrl | None = None,
    switch_inline_query: str | None = None,
    switch_inline_query_current_chat: str | None = None,
    switch_inline_query_chosen_chat: SwitchInlineQueryChosenChat | None = None,
    copy_text: CopyTextButton | None = None,
    callback_game: CallbackGame | None = None,
    pay: bool = False,
    disabled: DisabledButton | None = None,
    icon_custom_emoji_id: str | None = None,
    style: InlineKeyboardButtonStyle | str | None = None,
) -> InlineKeyboardButton:
    """An :class:`~tgforge.types.InlineKeyboardButton` with exactly one action.

    ``data`` is the button's ``callback_data``, read back as ``callback_query.data``; every other keyword is the Bot
    API field of the same name. Exactly one action must be given (``pay`` counts when ``True``), otherwise a
    ``ValueError``; so is ``data`` outside 1-64 bytes in UTF-8 (Telegram's limit: 64 bytes is 32 Cyrillic letters).
    """
    actions = {
        "callback_data": data,
        "url": url,
        "web_app": web_app,
        "login_url": login_url,
        "switch_inline_query": switch_inline_query,
        "switch_inline_query_current_chat": switch_inline_query_current_chat,
        "switch_inline_query_chosen_chat": switch_inline_query_chosen_chat,
        "copy_text": copy_text,
        "callback_game": callback_game,
        "pay": True if pay else None,
        "disabled": disabled,
    }
    given = {name: value for name, value in actions.items() if value is not None}
    if len(given) != 1:
        names = ", ".join("data" if name == "callback_data" else name for name in given) or "none"
        raise ValueError(f"button {text!r} needs exactly one action (data=, url=, …), got: {names}")
    if data is not None:
        size = len(data.encode("utf-8"))
        if not 1 <= size <= _MAX_DATA_BYTES:
            raise ValueError(
                f"button {text!r}: data is {size} bytes in UTF-8, Telegram allows 1-{_MAX_DATA_BYTES} bytes; "
                "put a short key into data= and keep the payload elsewhere (state, a database)"
            )
    return InlineKeyboardButton(
        text=text,
        icon_custom_emoji_id=icon_custom_emoji_id,
        style=style,
        callback_data=data,
        url=url,
        web_app=web_app,
        login_url=login_url,
        switch_inline_query=switch_inline_query,
        switch_inline_query_current_chat=switch_inline_query_current_chat,
        switch_inline_query_chosen_chat=switch_inline_query_chosen_chat,
        copy_text=copy_text,
        callback_game=callback_game,
        pay=True if pay else None,
        disabled=disabled,
    )


def inline_keyboard(
    buttons: Iterable[InlineKeyboardButton] | Iterable[Sequence[InlineKeyboardButton]], *, columns: int = 1
) -> InlineKeyboardMarkup:
    """An :class:`~tgforge.types.InlineKeyboardMarkup`: a flat list cut into rows of ``columns`` buttons, or a list
    of lists kept as the given rows (``columns`` is then not allowed)."""
    return InlineKeyboardMarkup(inline_keyboard=_rows(buttons, columns, _is_inline_button))


def reply_keyboard(
    buttons: Iterable[KeyboardButton | str] | Iterable[Sequence[KeyboardButton | str]],
    *,
    columns: int = 1,
    is_persistent: bool | None = None,
    resize_keyboard: bool | None = None,
    one_time_keyboard: bool | None = None,
    input_field_placeholder: str | None = None,
    selective: bool | None = None,
    force_reply: bool | None = None,
) -> ReplyKeyboardMarkup:
    """A :class:`~tgforge.types.ReplyKeyboardMarkup`, rows as in :func:`inline_keyboard`.

    A button is a :class:`~tgforge.types.KeyboardButton` or a ``str``, its text (a plain text button, as the Bot API
    allows). The keywords are the Bot API options of the markup; ``None`` leaves an option out (Telegram's default).
    """
    rows = _rows(buttons, columns, _is_reply_button)
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b) if isinstance(b, str) else b for b in row] for row in rows],
        is_persistent=is_persistent,
        resize_keyboard=resize_keyboard,
        one_time_keyboard=one_time_keyboard,
        input_field_placeholder=input_field_placeholder,
        selective=selective,
        force_reply=force_reply,
    )


def _is_inline_button(item: object) -> TypeGuard[InlineKeyboardButton]:
    return isinstance(item, InlineKeyboardButton)


def _is_reply_button(item: object) -> TypeGuard[KeyboardButton | str]:
    return isinstance(item, KeyboardButton | str)


def _rows(buttons: Iterable[object], columns: int, is_button: Callable[[object], TypeGuard[_B]]) -> list[list[_B]]:
    """Rows of buttons: a flat list cut by ``columns`` or a list of rows kept; any other item is a ``TypeError``."""
    if not is_int(columns) or columns < 1:
        raise ValueError(f"columns must be a positive int, not {columns!r}")
    if isinstance(buttons, (str, bytes)):
        raise TypeError(f"buttons must be a list, not a {type(buttons).__name__}")
    items = list(buttons)
    flat = [item for item in items if is_button(item)]
    if len(flat) == len(items):
        return [flat[start : start + columns] for start in range(0, len(flat), columns)]
    if not all(isinstance(item, (list, tuple)) for item in items):
        raise TypeError("buttons must be all buttons (one flat list) or all rows (a list of lists)")
    if columns != 1:
        raise ValueError("columns= applies to a flat list of buttons; a list of rows is kept as given")
    rows: list[list[_B]] = []
    for row in items:
        kept: list[_B] = []
        for item in cast("Sequence[object]", row):  # a list or a tuple, checked above
            if not is_button(item):
                raise TypeError(
                    f"a row holds {type(item).__name__}, not a button of this keyboard "
                    "(inline_keyboard takes button(...), reply_keyboard a KeyboardButton or a str)"
                )
            kept.append(item)
        rows.append(kept)
    return rows


def pagination(page: int, pages: int, *, prefix: str) -> list[InlineKeyboardButton]:
    """A row of page buttons: ``«`` first, ``‹`` previous, ``page/pages``, ``›`` next, ``»`` last.

    Pages count from 1. Each button's ``data`` is ``f"{prefix}{n}"``, the page it leads to (the middle button: the
    current page), read back with the ``prefix=`` filter. Buttons leading nowhere are left out: no first and previous
    on the first page, no next and last on the last one; one page only gives an empty row (``[]``), which you leave
    out of the keyboard. ``page`` outside ``1..pages``, ``pages`` below 1, an empty ``prefix`` or data over 64 bytes
    is a ``ValueError``.
    """
    for name, value in (("page", page), ("pages", pages)):
        if not is_int(value):
            raise TypeError(f"{name} must be an int, not {value!r}")
    if pages < 1:
        raise ValueError(f"pages must be at least 1, not {pages}")
    if not 1 <= page <= pages:
        raise ValueError(f"page {page} is outside 1..{pages}")
    if not is_instance(prefix, str) or not prefix:
        raise ValueError("prefix must be a non-empty str (the prefix= filter routes the buttons by it)")
    if pages == 1:
        return []
    targets: list[tuple[str, int]] = []
    if page > 1:
        targets += [("«", 1), ("‹", page - 1)]
    targets.append((f"{page}/{pages}", page))
    if page < pages:
        targets += [("›", page + 1), ("»", pages)]
    return [button(text, data=f"{prefix}{n}") for text, n in targets]


def page_of(items: Sequence[_T], number: int, *, per_page: int) -> Sequence[_T]:
    """Page ``number`` (from 1) of ``items``, ``per_page`` items a page: a slice of the same type (a list gives a list).

    A page past the end is empty (a stale button after the list shrank); ``number`` or ``per_page`` below 1 is a
    ``ValueError``.
    """
    for name, value in (("number", number), ("per_page", per_page)):
        if not is_int(value):
            raise TypeError(f"{name} must be an int, not {value!r}")
        if value < 1:
            raise ValueError(f"{name} must be at least 1, not {value}")
    start = (number - 1) * per_page
    return items[start : start + per_page]
