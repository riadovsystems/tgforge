"""Every automatic convenience of stage 7 can be switched off (ROADMAP requirement 7), and switched off the bot sends
exactly the requests of stage 6, where none of them existed.

One scenario on both bots, through ``process_update`` over a fake Bot API: a callback query whose handler edits the
message to the same text (Telegram answers "message is not modified") and does not answer the query, a send answered
with a 429, a plain send, and the two parts of an album. With ``safe_edits=False``, ``auto_answer_callbacks=False``,
``collect_albums=False``, ``flood_retries=0`` and no defaults, the requests are the handlers' own calls, one each, with
the bodies those calls describe, the errors reach the error handler, nothing waits, and each album part is its own
update. The same scenario with the conveniences on shows that it reaches each of them.
"""

from __future__ import annotations

import asyncio
import inspect
import json
import threading
from pathlib import Path
from typing import Any

import httpx
from conftest import RESPONSES, Flavor, record_errors

from tgforge import AsyncBot, Bot
from tgforge.bot import _OFF_SWITCHES
from tgforge.errors import MessageNotModified, TooManyRequests

UPDATES = Path(__file__).parent / "fixtures" / "updates"
CHAT_ID = 384719265  # message_private.json and callback_query.json
EDITED_TEXT = "Order #42: 2 items, 18.50 EUR"  # the text the query's message already has

OFF: dict[str, Any] = {
    "safe_edits": False,
    "auto_answer_callbacks": False,
    "collect_albums": False,
    "flood_retries": 0,
}
SWITCHES = {
    "safe_edits": True,
    "auto_answer_callbacks": True,
    "collect_albums": True,
    "flood_retries": 3,
    "rate_limit": False,
    "parse_mode": None,
    "link_preview": None,
    "link_preview_options": None,
    "protect_content": None,
    "disable_notification": None,
}


def load(name: str, update_id: int) -> dict[str, Any]:
    data = json.loads((UPDATES / name).read_bytes())
    data["update_id"] = update_id
    return data


def text_update(update_id: int, text: str) -> dict[str, Any]:
    data = load("message_private.json", update_id)
    data["message"] = {**data["message"], "message_id": 900 + update_id, "text": text}
    return data


def album_part(update_id: int, message_id: int) -> dict[str, Any]:
    data = load("message_photo.json", update_id)
    data["message"] = {**data["message"], "message_id": message_id, "media_group_id": "13919837461"}
    return data


CALLBACK = load("callback_query.json", 1)
UPDATES_WITHOUT_ALBUM = [CALLBACK, text_update(2, "flood"), text_update(3, "plain")]
ALBUM = [album_part(4, 801), album_part(5, 802)]


class FakeTelegram:
    """``editMessageText``: "message is not modified"; the first ``sendMessage`` of "Flood": a 429 (``retry_after``
    17), later ones succeed; everything else succeeds. Keeps ``(method, body)`` of every request."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.lock = threading.Lock()

    def __call__(self, request: httpx.Request) -> httpx.Response:
        method = request.url.path.rsplit("/", 1)[-1]
        body = json.loads(request.content) if request.content else {}
        with self.lock:
            self.calls.append((method, body))
            floods = sum(1 for name, sent in self.calls if name == "sendMessage" and sent["text"] == "Flood")
        if method == "editMessageText":
            return httpx.Response(400, content=(RESPONSES / "error_message_not_modified.json").read_bytes())
        if method == "sendMessage" and body["text"] == "Flood" and floods == 1:
            return httpx.Response(429, content=(RESPONSES / "error_too_many_requests.json").read_bytes())
        if method == "sendMessage":
            return httpx.Response(200, content=(RESPONSES / "send_message.json").read_bytes())
        return httpx.Response(200, json={"ok": True, "result": True})


def scenario(flavor: Flavor, updates: list[dict[str, Any]], **options: Any) -> tuple[FakeTelegram, list[Any], list]:
    """Runs ``updates`` through ``process_update`` of a new bot; returns the fake, the errors reported and the
    ``(message_id, album message ids)`` each photo handler call saw."""
    fake = FakeTelegram()
    bot = flavor.make(transport=httpx.MockTransport(fake), **options)
    errors = record_errors(bot)
    photos: list[tuple[int, list[int] | None]] = []

    def seen(message: Any, context: Any) -> None:
        album = None if context.album is None else [part.message_id for part in context.album]
        photos.append((message.message_id, album))

    if isinstance(bot, AsyncBot):

        @bot.on_callback_query(prefix="order:")
        async def async_edit(callback_query: Any) -> None:
            await bot.edit_text(callback_query.message, text=EDITED_TEXT)

        @bot.on_message(text="flood")
        async def async_flood(message: Any) -> None:
            await bot.send_message("Flood", chat_id=message.chat.id)

        @bot.on_message(text="plain")
        async def async_plain(message: Any) -> None:
            await bot.send_message("Plain", chat_id=message.chat.id)

        @bot.on_message(content="photo")
        async def async_photo(message: Any, context: Any) -> None:
            seen(message, context)

        async def main() -> None:
            async with bot:
                for update in updates:
                    await bot.process_update(update)

        asyncio.run(main())
    else:
        assert isinstance(bot, Bot)

        @bot.on_callback_query(prefix="order:")
        def edit(callback_query: Any) -> None:
            bot.edit_text(callback_query.message, text=EDITED_TEXT)

        @bot.on_message(text="flood")
        def flood(message: Any) -> None:
            bot.send_message("Flood", chat_id=message.chat.id)

        @bot.on_message(text="plain")
        def plain(message: Any) -> None:
            bot.send_message("Plain", chat_id=message.chat.id)

        @bot.on_message(content="photo")
        def photo(message: Any, context: Any) -> None:
            seen(message, context)

        with bot:
            for update in updates:
                bot.process_update(update)
    return fake, [error for error, _ in errors], photos


def test_every_automatic_convenience_has_an_off_switch(flavor: Flavor) -> None:
    parameters = inspect.signature(flavor.bot_class).parameters
    assert OFF == _OFF_SWITCHES  # the list the docs are generated from (DEC-120)
    for name, default in SWITCHES.items():
        assert parameters[name].kind is inspect.Parameter.KEYWORD_ONLY, name
        assert parameters[name].default == default, name
    bot = flavor.make(**OFF)
    flavor.close(bot)
    assert (bot._safe_edits, bot._auto_answer_callbacks, bot._collect_albums, bot._flood_retries) == (
        False,
        False,
        False,
        0,
    )
    assert not bot._rate_limit
    assert bot._defaults == {}


def test_switched_off_the_requests_are_stage_6s(flavor: Flavor, retry_sleeps: list[float]) -> None:
    fake, errors, photos = scenario(flavor, [*UPDATES_WITHOUT_ALBUM, *ALBUM], **OFF)

    assert fake.calls == [
        ("editMessageText", {"chat_id": CHAT_ID, "message_id": 5830, "text": EDITED_TEXT}),
        ("sendMessage", {"chat_id": CHAT_ID, "text": "Flood"}),
        ("sendMessage", {"chat_id": CHAT_ID, "text": "Plain"}),
    ]
    assert [type(error) for error in errors] == [MessageNotModified, TooManyRequests]
    assert retry_sleeps == []  # no flood retry, no rate limit
    assert photos == [(801, [801]), (802, [802])]  # each part on its own


def test_switched_on_the_same_scenario_reaches_each_convenience(flavor: Flavor, retry_sleeps: list[float]) -> None:
    fake, errors, _ = scenario(flavor, UPDATES_WITHOUT_ALBUM, parse_mode="HTML")

    assert fake.calls == [
        ("editMessageText", {"chat_id": CHAT_ID, "message_id": 5830, "text": EDITED_TEXT, "parse_mode": "HTML"}),
        ("answerCallbackQuery", {"callback_query_id": CALLBACK["callback_query"]["id"]}),
        ("sendMessage", {"chat_id": CHAT_ID, "text": "Flood", "parse_mode": "HTML"}),
        ("sendMessage", {"chat_id": CHAT_ID, "text": "Flood", "parse_mode": "HTML"}),
        ("sendMessage", {"chat_id": CHAT_ID, "text": "Plain", "parse_mode": "HTML"}),
    ]
    assert errors == []  # "not modified" ignored, the 429 waited out
    assert retry_sleeps == [17]
