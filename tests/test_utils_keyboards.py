"""``tgforge.utils.keyboards`` (DEC-095, DEC-107): keyboards from plain functions over the generated types."""

from __future__ import annotations

import inspect
import json

import httpx
import pytest
from conftest import RESPONSES, TOKEN

from tgforge import Bot
from tgforge.types import (
    CallbackGame,
    CopyTextButton,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from tgforge.utils import keyboards
from tgforge.utils.keyboards import button, inline_keyboard, reply_keyboard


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
    assert sorted(keyboards.__all__) == ["button", "inline_keyboard", "reply_keyboard"]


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
