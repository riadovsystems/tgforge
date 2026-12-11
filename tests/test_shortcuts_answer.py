"""Request bodies of the query-answering shortcuts (DEC-039, DEC-049) over the fake HTTP layer, both bots."""

from __future__ import annotations

import inspect
import json
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import RESPONSES, TOKEN, Flavor

from tgforge._generated import types as t
from tgforge.bot import AsyncBot, Bot

UPDATES = Path(__file__).parent / "fixtures" / "updates"
USER = t.User(id=384719265, is_bot=False, first_name="Taras")


class FakeTelegram:
    """Answers every request with ``{"ok": true, "result": true}`` and keeps the requests."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        body = (RESPONSES / "answer_query_true.json").read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    def body(self, method: str) -> dict[str, Any]:
        assert len(self.requests) == 1
        request = self.requests[0]
        assert str(request.url) == f"https://api.telegram.org/bot{TOKEN}/{method}"
        assert request.headers["content-type"] == "application/json"
        return json.loads(request.content)


def _update(name: str) -> t.Update:
    return msgspec.json.decode((UPDATES / name).read_bytes(), type=t.Update, dec_hook=t.dec_hook)


def _callback_query() -> t.CallbackQuery:
    query = _update("callback_query.json").callback_query
    assert query is not None
    return query


def _inline_query() -> t.InlineQuery:
    query = _update("inline_query.json").inline_query
    assert query is not None
    return query


def _shipping_query() -> t.ShippingQuery:
    query = _update("shipping_query.json").shipping_query
    assert query is not None
    return query


def _pre_checkout_query() -> t.PreCheckoutQuery:
    query = _update("pre_checkout_query.json").pre_checkout_query
    assert query is not None
    return query


def _call(flavor: Flavor, call: Any) -> tuple[Any, FakeTelegram]:
    fake = FakeTelegram()
    return flavor.run_one(fake, call), fake


def test_answer_callback(flavor: Flavor) -> None:
    query = _callback_query()
    result, fake = _call(flavor, lambda bot: bot.answer_callback(query))
    assert fake.body("answerCallbackQuery") == {"callback_query_id": "1652148720394872133"}
    assert result is True


def test_answer_callback_with_text_and_alert(flavor: Flavor) -> None:
    query = _callback_query()
    _, fake = _call(flavor, lambda bot: bot.answer_callback(query, text="Done", show_alert=True))
    assert fake.body("answerCallbackQuery") == {
        "callback_query_id": "1652148720394872133",
        "text": "Done",
        "show_alert": True,
    }


def test_answer_callback_on_a_hand_built_query(flavor: Flavor) -> None:
    query = t.CallbackQuery(id="77", from_user=USER, chat_instance="-1", inline_message_id="AAAB", data="x")
    _, fake = _call(flavor, lambda bot: bot.answer_callback(query, url="https://t.me/tgforge_demo_bot?start=x"))
    assert fake.body("answerCallbackQuery") == {
        "callback_query_id": "77",
        "url": "https://t.me/tgforge_demo_bot?start=x",
    }


def test_answer_inline_with_two_results(flavor: Flavor) -> None:
    query = _inline_query()
    results = [
        t.InlineQueryResultArticle(
            id=str(number),
            title=f"Order #{number}",
            input_message_content=t.InputTextMessageContent(message_text=f"Order #{number}"),
        )
        for number in (42, 43)
    ]
    result, fake = _call(flavor, lambda bot: bot.answer_inline(query, results, cache_time=0, is_personal=True))
    assert fake.body("answerInlineQuery") == {
        "inline_query_id": "1652148720394879001",
        "results": [
            {
                "type": "article",
                "id": str(number),
                "title": f"Order #{number}",
                "input_message_content": {"message_text": f"Order #{number}"},
            }
            for number in (42, 43)
        ],
        "cache_time": 0,
        "is_personal": True,
    }
    assert result is True


def test_answer_inline_on_a_hand_built_query(flavor: Flavor) -> None:
    query = t.InlineQuery(id="9", from_user=USER, query="", offset="")
    _, fake = _call(flavor, lambda bot: bot.answer_inline(query, results=[], next_offset=""))
    assert fake.body("answerInlineQuery") == {"inline_query_id": "9", "results": [], "next_offset": ""}


def test_answer_shipping(flavor: Flavor) -> None:
    query = _shipping_query()
    option = t.ShippingOption(id="courier", title="Courier", prices=[t.LabeledPrice(label="Delivery", amount=500)])
    result, fake = _call(flavor, lambda bot: bot.answer_shipping(query, True, shipping_options=[option]))
    assert fake.body("answerShippingQuery") == {
        "shipping_query_id": "1652148720394879002",
        "ok": True,
        "shipping_options": [{"id": "courier", "title": "Courier", "prices": [{"label": "Delivery", "amount": 500}]}],
    }
    assert result is True


def test_answer_shipping_with_error_message(flavor: Flavor) -> None:
    query = _shipping_query()
    _, fake = _call(flavor, lambda bot: bot.answer_shipping(query, False, error_message="No delivery to Krakow"))
    assert fake.body("answerShippingQuery") == {
        "shipping_query_id": "1652148720394879002",
        "ok": False,
        "error_message": "No delivery to Krakow",
    }


def test_answer_pre_checkout(flavor: Flavor) -> None:
    query = _pre_checkout_query()
    result, fake = _call(flavor, lambda bot: bot.answer_pre_checkout(query, True))
    assert fake.body("answerPreCheckoutQuery") == {"pre_checkout_query_id": "1652148720394879003", "ok": True}
    assert result is True


def test_answer_pre_checkout_with_error_message(flavor: Flavor) -> None:
    query = t.PreCheckoutQuery(id="5", from_user=USER, currency="EUR", total_amount=1850, invoice_payload="order:42")
    _, fake = _call(flavor, lambda bot: bot.answer_pre_checkout(query, ok=False, error_message="Sold out"))
    assert fake.body("answerPreCheckoutQuery") == {
        "pre_checkout_query_id": "5",
        "ok": False,
        "error_message": "Sold out",
    }


def _widget_query() -> t.WidgetQuery:
    """A query from a widget in an inline message, decoded from Bot API JSON (no recorded sample exists yet)."""
    raw = {
        "id": "1652148720394879004",
        "from": {"id": 384719265, "is_bot": False, "first_name": "Taras"},
        "inline_message_id": "AAAB",
        "chat_instance": "-4519283746512",
        "chat_type": "sender",
        "type": {"type": "data"},
        "data": "refresh",
    }
    return msgspec.json.decode(json.dumps(raw).encode(), type=t.WidgetQuery, dec_hook=t.dec_hook)


def test_answer_widget(flavor: Flavor) -> None:
    query = _widget_query()
    result, fake = _call(flavor, lambda bot: bot.answer_widget(query))
    assert fake.body("answerWidgetQuery") == {"widget_query_id": "1652148720394879004"}
    assert result is True


def test_answer_widget_with_data(flavor: Flavor) -> None:
    query = _widget_query()
    _, fake = _call(flavor, lambda bot: bot.answer_widget(query, data='{"balance": 1850}'))
    assert fake.body("answerWidgetQuery") == {
        "widget_query_id": "1652148720394879004",
        "data": '{"balance": 1850}',
    }


def test_answer_widget_on_a_hand_built_query(flavor: Flavor) -> None:
    """The query's own ``data`` (what the widget sent) is never sent back as the answer's ``data``."""
    chat = t.Chat(id=384719265, type="private")
    query = t.WidgetQuery(
        id="8",
        from_user=USER,
        chat=chat,
        message_id=17,
        chat_instance="-1",
        type=t.WidgetQueryTypeData(),
        data="refresh",
    )
    _, fake = _call(flavor, lambda bot: bot.answer_widget(query))
    assert fake.body("answerWidgetQuery") == {"widget_query_id": "8"}


def test_answer_widget_on_a_shared_widget_query(flavor: Flavor) -> None:
    query = t.SharedWidgetQuery(
        id="1652148720394879005",
        from_user=USER,
        type=t.WidgetQueryTypeData(),
        data="refresh",
        widget_id="w42",
    )
    result, fake = _call(flavor, lambda bot: bot.answer_widget(query))
    assert fake.body("answerWidgetQuery") == {"widget_query_id": "1652148720394879005"}
    assert result is True


def test_answer_widget_on_a_shared_widget_query_with_data(flavor: Flavor) -> None:
    query = t.SharedWidgetQuery(id="6", from_user=USER, type=t.WidgetQueryTypeData(), data="refresh", widget_id="w42")
    _, fake = _call(flavor, lambda bot: bot.answer_widget(query, data="ok"))
    assert fake.body("answerWidgetQuery") == {"widget_query_id": "6", "data": "ok"}


def test_same_request_as_the_method(flavor: Flavor) -> None:
    query = _callback_query()
    via_shortcut = FakeTelegram()
    direct = FakeTelegram()
    flavor.run_one(via_shortcut, lambda bot: bot.answer_callback(query, text="Done", cache_time=5))
    flavor.run_one(direct, lambda bot: bot.answer_callback_query(query.id, text="Done", cache_time=5))
    assert via_shortcut.requests[0].content == direct.requests[0].content


SIGNATURES = {
    # shortcut: (object name, annotation, positional parameters after it)
    "answer_callback": ("callback_query", "CallbackQuery", ["text"]),
    "answer_inline": ("inline_query", "InlineQuery", ["results"]),
    "answer_shipping": ("shipping_query", "ShippingQuery", ["ok"]),
    "answer_pre_checkout": ("pre_checkout_query", "PreCheckoutQuery", ["ok"]),
    "answer_widget": ("widget_query", "WidgetQuery | SharedWidgetQuery", ["data"]),
}


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot])
@pytest.mark.parametrize("shortcut", list(SIGNATURES))
def test_signature(bot_class: type[Bot] | type[AsyncBot], shortcut: str) -> None:
    """The query positional-only, no ``*_query_id``, the content part positional (DEC-161, DEC-173), the rest
    keyword-only."""
    name, annotation, positional = SIGNATURES[shortcut]
    function = getattr(bot_class, shortcut)
    signature = inspect.signature(function)
    params = list(signature.parameters.values())
    assert (params[1].name, params[1].kind, params[1].annotation) == (
        name,
        inspect.Parameter.POSITIONAL_ONLY,
        annotation,
    )
    assert f"{name}_id" not in signature.parameters
    rest = params[2:]
    assert [p.name for p in rest[: len(positional)]] == positional
    assert all(p.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD for p in rest[: len(positional)])
    assert all(p.kind is inspect.Parameter.KEYWORD_ONLY for p in rest[len(positional) :])
    assert signature.return_annotation == "Literal[True]"
    assert inspect.iscoroutinefunction(function) is (bot_class is AsyncBot)
