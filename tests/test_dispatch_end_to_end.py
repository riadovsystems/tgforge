"""Stage 5 closure: the dispatcher end to end through the public surface only (DEC-033).

``Bot`` and ``AsyncBot`` each get a router, a middleware, filters (``commands=``, ``text=``, ``regexp=``, ``prefix=``)
and an error handler, then ``run_polling`` over a fake Bot API: scripted ``getUpdates`` batches, recorded answers for
every other method. After the last batch the fake calls ``stop_polling()``; the replies the handlers sent are checked
in the request bodies, in order (``workers=1``), and again with the default workers, where only the order changes.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import RESPONSES, TOKEN

from tgforge import AsyncBot, Bot
from tgforge.router import Router
from tgforge.types import CallbackQuery, Message, Update

UPDATES = Path(__file__).parent / "fixtures" / "updates"
MESSAGE: dict[str, Any] = json.loads((UPDATES / "message_private.json").read_bytes())["message"]
CALLBACK: dict[str, Any] = json.loads((UPDATES / "callback_query.json").read_bytes())["callback_query"]
CHAT_ID = MESSAGE["chat"]["id"]

ANSWERS = {
    "getMe": "get_me.json",
    "sendMessage": "send_message.json",
    "answerCallbackQuery": "true.json",
    "editMessageText": "edit_message_text_message.json",
}


def message(update_id: int, text: str) -> dict[str, Any]:
    payload = {**MESSAGE, "message_id": 400 + update_id, "text": text}
    if text.startswith("/"):
        payload["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
    return {"update_id": update_id, "message": payload}


BATCHES: list[list[dict[str, Any]]] = [
    [message(1, "/start@order_desk_bot"), message(2, "ping"), message(3, "boom now")],
    [{"update_id": 4, "callback_query": CALLBACK}, message(5, "nobody handles this")],
]


class FakeTelegram:
    """The fake Bot API: ``getUpdates`` answers the batches in order, then stops the bot and answers an empty batch;
    the confirming ``getUpdates(limit=1)`` of the shutdown (DEC-047) is kept apart. Other methods get their recorded
    answer and are kept as ``(method, body)``."""

    def __init__(self) -> None:
        self.batches = [list(batch) for batch in BATCHES]
        self.polls: list[dict[str, Any]] = []
        self.confirmations: list[dict[str, Any]] = []
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.bot: Bot | AsyncBot | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        assert request.url.path.startswith(f"/bot{TOKEN}/")
        method = request.url.path.rsplit("/", 1)[-1]
        body = json.loads(request.content) if request.content else {}
        if method == "getUpdates":
            if body.get("limit") == 1:
                self.confirmations.append(body)
                return httpx.Response(200, json={"ok": True, "result": []})
            self.polls.append(body)
            if self.batches:
                return httpx.Response(200, json={"ok": True, "result": self.batches.pop(0)})
            assert self.bot is not None
            self.bot.stop_polling()
            return httpx.Response(200, json={"ok": True, "result": []})
        self.calls.append((method, body))
        return httpx.Response(200, content=(RESPONSES / ANSWERS[method]).read_bytes())


class Seen:
    """What the middleware and the error handler saw."""

    def __init__(self) -> None:
        self.middleware: list[tuple[str, int]] = []
        self.errors: list[tuple[str, int]] = []


def sync_bot(fake: FakeTelegram, seen: Seen) -> Bot:
    bot = Bot(TOKEN, transport=httpx.MockTransport(fake))
    orders = Router()

    @orders.on_message(commands="start")
    def start(message: Message) -> None:
        bot.reply_to(message, "Welcome")

    @orders.on_callback_query(prefix="order:")
    def order_button(callback_query: CallbackQuery) -> None:
        bot.answer_callback(callback_query, text="Confirmed")
        assert isinstance(callback_query.message, Message)
        bot.edit_text(callback_query.message, text="Order #42 confirmed")

    @bot.on_message(text=["ping", "PING"])
    def ping(message: Message) -> None:
        bot.answer_to(message, "pong")

    bot.include(orders)

    @bot.on_message(regexp=r"^boom")
    def boom(message: Message) -> None:
        raise RuntimeError("boom")

    @bot.middleware
    def record(update: Update, call_next: Any) -> None:
        seen.middleware.append(("before", update.update_id))
        call_next()
        seen.middleware.append(("after", update.update_id))

    @bot.on_error
    def on_error(error: Exception, update: Update | None) -> None:
        assert update is not None
        assert update.message is not None
        seen.errors.append((str(error), update.update_id))
        bot.answer_to(update.message, "Sorry, something went wrong")

    return bot


def async_bot(fake: FakeTelegram, seen: Seen) -> AsyncBot:
    bot = AsyncBot(TOKEN, transport=httpx.MockTransport(fake))
    orders = Router()

    @orders.on_message(commands="start")
    async def start(message: Message) -> None:
        await bot.reply_to(message, "Welcome")

    @orders.on_callback_query(prefix="order:")
    async def order_button(callback_query: CallbackQuery) -> None:
        await bot.answer_callback(callback_query, text="Confirmed")
        assert isinstance(callback_query.message, Message)
        await bot.edit_text(callback_query.message, text="Order #42 confirmed")

    @bot.on_message(text=["ping", "PING"])
    async def ping(message: Message) -> None:
        await bot.answer_to(message, "pong")

    bot.include(orders)

    @bot.on_message(regexp=r"^boom")
    async def boom(message: Message) -> None:
        raise RuntimeError("boom")

    @bot.middleware
    async def record(update: Update, call_next: Any) -> None:
        seen.middleware.append(("before", update.update_id))
        await call_next()
        seen.middleware.append(("after", update.update_id))

    @bot.on_error
    async def on_error(error: Exception, update: Update | None) -> None:
        assert update is not None
        assert update.message is not None
        seen.errors.append((str(error), update.update_id))
        await bot.answer_to(update.message, "Sorry, something went wrong")

    return bot


def run(bot_class: type[Bot] | type[AsyncBot], **options: Any) -> tuple[FakeTelegram, Seen]:
    fake, seen = FakeTelegram(), Seen()
    if bot_class is AsyncBot:

        async def main() -> None:
            bot = async_bot(fake, seen)
            fake.bot = bot
            async with bot:
                await bot.run_polling(**options)

        asyncio.run(main())
    else:
        bot = sync_bot(fake, seen)
        fake.bot = bot
        with bot:
            bot.run_polling(**options)
    return fake, seen


def reply(update_id: int, text: str, *, quote: bool) -> tuple[str, dict[str, Any]]:
    body: dict[str, Any] = {"chat_id": CHAT_ID, "text": text}
    if quote:
        body["reply_parameters"] = {"message_id": 400 + update_id}
    return "sendMessage", body


EXPECTED_CALLS = [
    ("getMe", {}),  # commands= reads the bot username for /start@order_desk_bot (DEC-054)
    reply(1, "Welcome", quote=True),
    reply(2, "pong", quote=False),
    reply(3, "Sorry, something went wrong", quote=False),
    ("answerCallbackQuery", {"callback_query_id": CALLBACK["id"], "text": "Confirmed"}),
    (
        "editMessageText",
        {"chat_id": CHAT_ID, "message_id": CALLBACK["message"]["message_id"], "text": "Order #42 confirmed"},
    ),
]

MIDDLEWARE = [(when, i) for i in range(1, 6) for when in ("before", "after") if (when, i) != ("after", 3)]


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot], ids=["Bot", "AsyncBot"])
def test_polling_through_router_middleware_filters_and_on_error(bot_class: type[Bot] | type[AsyncBot]) -> None:
    fake, seen = run(bot_class, workers=1)

    assert fake.calls == EXPECTED_CALLS
    assert seen.errors == [("boom", 3)]
    # The handler's exception goes up through call_next, so the middleware does not get past it for update 3.
    assert seen.middleware == MIDDLEWARE

    assert [poll.get("offset") for poll in fake.polls] == [None, 4, 6]
    for poll in fake.polls:
        assert sorted(poll["allowed_updates"]) == ["callback_query", "message"]
    assert fake.confirmations == []  # the last getUpdates already carried offset 6: nothing left to confirm


@pytest.mark.parametrize("bot_class", [Bot, AsyncBot], ids=["Bot", "AsyncBot"])
def test_default_workers_send_the_same_replies(bot_class: type[Bot] | type[AsyncBot]) -> None:
    fake, seen = run(bot_class)

    def key(call: tuple[str, dict[str, Any]]) -> str:
        return json.dumps(call, sort_keys=True)

    assert sorted(fake.calls, key=key) == sorted(EXPECTED_CALLS, key=key)
    assert seen.errors == [("boom", 3)]
    assert sorted(seen.middleware) == sorted(MIDDLEWARE)
