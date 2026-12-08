"""``tgforge.utils.keyboards`` (DEC-095, DEC-107): keyboards from plain functions over the generated types."""

from __future__ import annotations

import asyncio
import inspect
import json
from pathlib import Path

import httpx
import msgspec
import pytest
from conftest import RESPONSES, TOKEN, Flavor

from tgforge import Bot
from tgforge._generated.types import dec_hook
from tgforge.types import (
    CallbackGame,
    CallbackQuery,
    CopyTextButton,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)
from tgforge.utils import keyboards
from tgforge.utils.keyboards import button, inline_keyboard, page_of, pagination, reply_keyboard

UPDATES = Path(__file__).resolve().parent / "fixtures" / "updates"


def _buttons(count: int) -> list[InlineKeyboardButton]:
    return [button(str(n), data=f"n:{n}") for n in range(1, count + 1)]


def _texts(markup: InlineKeyboardMarkup) -> list[list[str]]:
    return [[b.text for b in row] for row in markup.inline_keyboard]


@pytest.mark.parametrize(
    ("columns", "expected"),
    [
        (1, [["1"], ["2"], ["3"], ["4"], ["5"]]),
        (2, [["1", "2"], ["3", "4"], ["5"]]),
        (3, [["1", "2", "3"], ["4", "5"]]),
    ],
)
def test_flat_list_is_cut_by_columns(columns: int, expected: list[list[str]]) -> None:
    markup = inline_keyboard(_buttons(5), columns=columns)
    assert type(markup) is InlineKeyboardMarkup
    assert _texts(markup) == expected


def test_nested_list_is_kept_as_rows() -> None:
    one, two, three = _buttons(3)
    markup = inline_keyboard([[one], (two, three)])
    assert markup.inline_keyboard == [[one], [two, three]]
    assert inline_keyboard([]).inline_keyboard == []
    assert inline_keyboard(iter(_buttons(2)), columns=2).inline_keyboard == [_buttons(2)]


@pytest.mark.parametrize(
    ("call", "error"),
    [
        (lambda: inline_keyboard([[button("a", data="a")]], columns=2), ValueError),
        (lambda: inline_keyboard(_buttons(2), columns=0), ValueError),
        (lambda: inline_keyboard(_buttons(2), columns=True), ValueError),
        (lambda: inline_keyboard([button("a", data="a"), [button("b", data="b")]]), TypeError),
        (lambda: inline_keyboard([[KeyboardButton(text="a")]]), TypeError),
        (lambda: inline_keyboard(["a"]), TypeError),
        (lambda: inline_keyboard("Yes"), TypeError),  # type: ignore[arg-type]
        (lambda: reply_keyboard("Yes"), TypeError),
        (lambda: reply_keyboard(b"Yes"), TypeError),  # type: ignore[arg-type]
        (lambda: reply_keyboard([[InlineKeyboardButton(text="a", url="https://a")]]), TypeError),
    ],
)
def test_bad_layouts_rejected(call, error: type[Exception]) -> None:
    with pytest.raises(error):
        call()


def test_bare_str_is_not_split_into_letters() -> None:
    with pytest.raises(TypeError, match="buttons must be a list, not a str"):
        reply_keyboard("Yes")
    with pytest.raises(TypeError, match="buttons must be a list, not a str"):
        inline_keyboard("Yes")  # type: ignore[arg-type]


def test_reply_keyboard() -> None:
    contact = KeyboardButton(text="Phone", request_contact=True)
    markup = reply_keyboard(["Yes", "No", contact], columns=2, resize_keyboard=True, one_time_keyboard=True)
    assert markup == ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Yes"), KeyboardButton(text="No")], [contact]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    rows = reply_keyboard([["A"], ["B", "C"]], input_field_placeholder="Pick")
    assert [[b.text for b in row] for row in rows.keyboard] == [["A"], ["B", "C"]]
    assert rows.input_field_placeholder == "Pick"
    assert rows.resize_keyboard is None


def test_reply_keyboard_options_are_the_bot_api_fields() -> None:
    options = [p for p in inspect.signature(reply_keyboard).parameters if p not in ("buttons", "columns")]
    assert options == [f for f in ReplyKeyboardMarkup.__struct_fields__ if f != "keyboard"]


def test_button_keywords_are_the_bot_api_fields() -> None:
    keywords = {"callback_data" if p == "data" else p for p in inspect.signature(button).parameters}
    assert keywords == set(InlineKeyboardButton.__struct_fields__)


@pytest.mark.parametrize(
    ("kwargs", "field", "value"),
    [
        ({"data": "a:1"}, "callback_data", "a:1"),
        ({"url": "https://example.com"}, "url", "https://example.com"),
        ({"switch_inline_query": ""}, "switch_inline_query", ""),
        ({"copy_text": CopyTextButton(text="x")}, "copy_text", CopyTextButton(text="x")),
        ({"callback_game": CallbackGame()}, "callback_game", CallbackGame()),
        ({"pay": True}, "pay", True),
    ],
)
def test_button_with_one_action(kwargs: dict, field: str, value: object) -> None:
    result = button("Go", style="success", **kwargs)
    assert type(result) is InlineKeyboardButton
    assert result == InlineKeyboardButton(text="Go", style="success", **{field: value})


@pytest.mark.parametrize("kwargs", [{}, {"pay": False}, {"data": "a", "url": "https://example.com"}])
def test_button_needs_exactly_one_action(kwargs: dict) -> None:
    with pytest.raises(ValueError, match="exactly one action") as info:
        button("Go", **kwargs)
    assert "'Go'" in str(info.value)
    if "url" in kwargs:
        assert "data, url" in str(info.value)


def test_data_limit_in_utf8_bytes() -> None:
    assert button("Ok", data="я" * 32).callback_data == "я" * 32  # 64 bytes
    with pytest.raises(ValueError, match="65 bytes") as info:
        button("Long", data="я" * 32 + "a")
    assert "'Long'" in str(info.value)
    assert "1-64" in str(info.value)
    with pytest.raises(ValueError, match="0 bytes"):
        button("Empty", data="")


def test_public_names() -> None:
    assert sorted(keyboards.__all__) == ["button", "inline_keyboard", "page_of", "pagination", "reply_keyboard"]


def test_built_keyboard_is_sent() -> None:
    requests: list[httpx.Request] = []

    def fake(request: httpx.Request) -> httpx.Response:
        request.read()
        requests.append(request)
        body = (RESPONSES / "send_message.json").read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    markup = inline_keyboard(
        [button("Да", data="vote:да"), button("Нет", data="vote:нет"), button("Site", url="https://example.com")],
        columns=2,
    )
    with Bot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
        bot.send_message("Vote", chat_id=1, reply_markup=markup)
        bot.send_message("Menu", chat_id=1, reply_markup=reply_keyboard(["A", "B"], resize_keyboard=True))
    assert json.loads(requests[0].content)["reply_markup"] == {
        "inline_keyboard": [
            [{"text": "Да", "callback_data": "vote:да"}, {"text": "Нет", "callback_data": "vote:нет"}],
            [{"text": "Site", "url": "https://example.com"}],
        ]
    }
    assert json.loads(requests[1].content)["reply_markup"] == {
        "keyboard": [[{"text": "A"}], [{"text": "B"}]],
        "resize_keyboard": True,
    }


# --- pagination ---------------------------------------------------------------------------------------------------


def _row(row: list[InlineKeyboardButton]) -> list[tuple[str, str | None]]:
    return [(b.text, b.callback_data) for b in row]


@pytest.mark.parametrize(
    ("page", "expected"),
    [
        (1, [("1/5", "p:1"), ("›", "p:2"), ("»", "p:5")]),
        (3, [("«", "p:1"), ("‹", "p:2"), ("3/5", "p:3"), ("›", "p:4"), ("»", "p:5")]),
        (5, [("«", "p:1"), ("‹", "p:4"), ("5/5", "p:5")]),
    ],
    ids=["first", "middle", "last"],
)
def test_pagination_row(page: int, expected: list[tuple[str, str]]) -> None:
    row = pagination(page, 5, prefix="p:")
    assert all(type(b) is InlineKeyboardButton for b in row)
    assert _row(row) == expected


def test_pagination_one_page_gives_no_row() -> None:
    assert pagination(1, 1, prefix="p:") == []


@pytest.mark.parametrize(
    ("call", "error"),
    [
        (lambda: pagination(0, 5, prefix="p:"), ValueError),
        (lambda: pagination(6, 5, prefix="p:"), ValueError),
        (lambda: pagination(1, 0, prefix="p:"), ValueError),
        (lambda: pagination(2, 1, prefix="p:"), ValueError),
        (lambda: pagination(1, 5, prefix=""), ValueError),
        (lambda: pagination(True, 5, prefix="p:"), TypeError),
        (lambda: pagination(1, 5.0, prefix="p:"), TypeError),
        (lambda: pagination(1, 9, prefix="я" * 32), ValueError),  # 64 bytes of prefix + one digit
    ],
)
def test_pagination_rejects(call, error: type[Exception]) -> None:
    with pytest.raises(error):
        call()


def test_pagination_data_up_to_64_bytes() -> None:
    row = pagination(1, 9, prefix="я" * 31 + "x")  # 63 bytes + one digit
    assert {len(b.callback_data.encode()) for b in row if b.callback_data} == {64}


@pytest.mark.parametrize(
    ("items", "number", "expected"),
    [
        (list(range(1, 8)), 1, [1, 2, 3]),
        (list(range(1, 8)), 3, [7]),
        (list(range(1, 8)), 4, []),
        ((1, 2, 3), 1, (1, 2, 3)),
        ("abcdef", 2, "def"),
    ],
)
def test_page_of(items, number: int, expected) -> None:
    assert page_of(items, number, per_page=3) == expected


@pytest.mark.parametrize(
    ("number", "per_page", "error"),
    [(0, 3, ValueError), (1, 0, ValueError), (True, 3, TypeError), (1, 2.5, TypeError)],
)
def test_page_of_rejects(number, per_page, error: type[Exception]) -> None:
    with pytest.raises(error):
        page_of([1, 2, 3], number, per_page=per_page)


def test_pagination_dispatch_reaches_prefix_handler(flavor: Flavor) -> None:
    def no_requests(request: httpx.Request) -> httpx.Response:  # pragma: no cover - reached only on a bug
        raise AssertionError(f"unexpected request {request.url.path}")

    pages: list[int] = []

    def record(callback_query: CallbackQuery) -> None:
        pages.append(int(callback_query.data.removeprefix("page:")))

    bot = flavor.make(transport=httpx.MockTransport(no_requests))
    try:
        if flavor.is_async:

            async def turn(callback_query: CallbackQuery) -> None:
                record(callback_query)

            bot.on_callback_query(prefix="page:")(turn)
        else:
            bot.on_callback_query(prefix="page:")(record)
        for nav in pagination(3, 7, prefix="page:"):
            raw = json.loads((UPDATES / "callback_query.json").read_bytes())
            raw["callback_query"]["data"] = nav.callback_data
            update = msgspec.convert(raw, Update, dec_hook=dec_hook)
            matched = asyncio.run(bot._dispatch(update)) if flavor.is_async else bot._dispatch(update)
            assert matched
    finally:
        flavor.close(bot)
    assert pages == [1, 2, 3, 4, 7]


def test_module_example_flow_edits_the_message(flavor: Flavor) -> None:
    """The module docstring's flow: send page 1, press next (an edit), press the current page (a no-op edit that
    ``safe_edits`` turns into a success); each press is auto-answered."""
    answers = {
        "sendMessage": ["send_message.json"],
        "editMessageText": ["edit_message_text_message.json", "error_message_not_modified.json"],
        "answerCallbackQuery": ["answer_query_true.json", "answer_query_true.json"],
    }
    calls: list[tuple[str, dict]] = []

    def fake(request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        calls.append((method, json.loads(request.read())))
        body = (RESPONSES / answers[method].pop(0)).read_bytes()
        status = json.loads(body).get("error_code", 200)
        return httpx.Response(status, content=body, headers={"Content-Type": "application/json"})

    items = [f"item {n}" for n in range(1, 8)]

    def render(number: int) -> tuple[str, InlineKeyboardMarkup]:
        pages = max(1, -(-len(items) // 3))
        number = min(number, pages)
        rows = [[button(item, data=f"item:{n}")] for n, item in enumerate(page_of(items, number, per_page=3))]
        nav = pagination(number, pages, prefix="page:")
        return f"Page {number} of {pages}", inline_keyboard([*rows, nav] if nav else rows)

    bot = flavor.make(transport=httpx.MockTransport(fake))
    try:
        if flavor.is_async:

            async def turn(callback_query: CallbackQuery) -> None:
                text, markup = render(int(callback_query.data.removeprefix("page:")))
                await bot.edit_text(callback_query.message, text=text, reply_markup=markup)

            text, markup = render(1)
            asyncio.run(bot.send_message(text, chat_id=1, reply_markup=markup))
        else:

            def turn(callback_query: CallbackQuery) -> None:
                text, markup = render(int(callback_query.data.removeprefix("page:")))
                bot.edit_text(callback_query.message, text=text, reply_markup=markup)

            text, markup = render(1)
            bot.send_message(text, chat_id=1, reply_markup=markup)
        bot.on_callback_query(prefix="page:")(turn)
        next_button, current_button = markup.inline_keyboard[-1][1], markup.inline_keyboard[-1][0]
        assert (next_button.text, current_button.text) == ("›", "1/3")
        for pressed in (next_button, current_button):
            raw = json.loads((UPDATES / "callback_query.json").read_bytes())
            raw["callback_query"]["data"] = pressed.callback_data
            update = msgspec.convert(raw, Update, dec_hook=dec_hook)
            assert asyncio.run(bot._dispatch(update)) if flavor.is_async else bot._dispatch(update)
    finally:
        flavor.close(bot)
    assert [method for method, _ in calls] == [
        "sendMessage",
        "editMessageText",
        "answerCallbackQuery",
        "editMessageText",
        "answerCallbackQuery",
    ]
    assert calls[1][1]["text"] == "Page 2 of 3"
    assert calls[3][1]["text"] == "Page 1 of 3"
    assert all(not answers[method] for method in answers)
