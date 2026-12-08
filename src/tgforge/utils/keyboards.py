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

A flat list of buttons is cut into rows of ``columns`` buttons (the last row may be shorter); a list of lists is kept
as the rows you wrote. The results are the ordinary :class:`~tgforge.types.InlineKeyboardMarkup`,
:class:`~tgforge.types.ReplyKeyboardMarkup` and :class:`~tgforge.types.InlineKeyboardButton`, nothing to learn on top.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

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

__all__ = ["button", "inline_keyboard", "reply_keyboard"]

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
                f"button {text!r}: data is {size} bytes in UTF-8, Telegram allows 1-{_MAX_DATA_BYTES} bytes"
            )
    return InlineKeyboardButton(text=text, icon_custom_emoji_id=icon_custom_emoji_id, style=style, **given)


def inline_keyboard(
    buttons: Iterable[InlineKeyboardButton] | Iterable[Sequence[InlineKeyboardButton]], *, columns: int = 1
) -> InlineKeyboardMarkup:
    """An :class:`~tgforge.types.InlineKeyboardMarkup`: a flat list cut into rows of ``columns`` buttons, or a list
    of lists kept as the given rows (``columns`` is then not allowed)."""
    return InlineKeyboardMarkup(inline_keyboard=_rows(buttons, columns, InlineKeyboardButton))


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
    rows = _rows(buttons, columns, (KeyboardButton, str))
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b) if isinstance(b, str) else b for b in row] for row in rows],
        is_persistent=is_persistent,
        resize_keyboard=resize_keyboard,
        one_time_keyboard=one_time_keyboard,
        input_field_placeholder=input_field_placeholder,
        selective=selective,
        force_reply=force_reply,
    )


def _rows(buttons: Iterable[object], columns: int, kind: type | tuple[type, ...]) -> list[list]:
    """Rows of buttons: a flat list cut by ``columns`` or a list of rows kept; any other item is a ``TypeError``."""
    if isinstance(columns, bool) or not isinstance(columns, int) or columns < 1:
        raise ValueError(f"columns must be a positive int, not {columns!r}")
    if isinstance(buttons, (str, bytes)):
        raise TypeError(f"buttons must be a list, not a {type(buttons).__name__}")
    items = list(buttons)
    if all(isinstance(item, kind) for item in items):
        return [items[start : start + columns] for start in range(0, len(items), columns)]
    if not all(isinstance(item, (list, tuple)) for item in items):
        raise TypeError("buttons must be all buttons (one flat list) or all rows (a list of lists)")
    if columns != 1:
        raise ValueError("columns= applies to a flat list of buttons; a list of rows is kept as given")
    rows = [list(row) for row in items]
    for row in rows:
        for item in row:
            if not isinstance(item, kind):
                raise TypeError(f"a row holds {type(item).__name__}, not a button of this keyboard")
    return rows
