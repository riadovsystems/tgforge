"""An update Telegram sends again to a webhook is not dispatched again (DEC-168), on both bots.

``process_update`` (and so ``run_webhook``, whose workers call it) remembers the ``update_id`` of the last updates it
took in a bounded window and skips one seen again with a ``DEBUG`` record. Albums: ``test_albums.py``.
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

import pytest
from conftest import Flavor
from test_run_webhook import FakeApi, call_http, secret_header

import tgforge._core.updates
from tgforge.bot import AsyncBot, Bot

BODY = (Path(__file__).parent / "fixtures" / "updates" / "message_private.json").read_bytes()


def message(update_id: int) -> dict[str, Any]:
    update = json.loads(BODY)
    update["update_id"] = update_id
    return update


def counting(flavor: Flavor, bot: Bot | AsyncBot) -> list[int]:
    """Register a message handler recording each update id it ran for."""
    ran: list[int] = []
    if flavor.is_async:

        async def async_handler(message: Any, ctx: Any) -> None:
            ran.append(ctx.update.update_id)

        bot.on_message()(async_handler)
    else:

        def handler(message: Any, ctx: Any) -> None:
            ran.append(ctx.update.update_id)

        bot.on_message()(handler)
    return ran


def feed(flavor: Flavor, bot: Bot | AsyncBot, *bodies: Any) -> None:
    """``process_update`` of each body in turn, then close the bot."""
    if isinstance(bot, AsyncBot):

        async def main() -> None:
            for body in bodies:
                await bot.process_update(body)
            await bot.close_client()

        asyncio.run(main())
    else:
        for body in bodies:
            bot.process_update(body)
        bot.close_client()


def test_the_same_body_twice_runs_the_handler_once(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    bot = flavor.make(auto_answer_callbacks=False)
    ran = counting(flavor, bot)
    update_id = json.loads(BODY)["update_id"]
    with caplog.at_level(logging.DEBUG, logger="tgforge"):
        feed(flavor, bot, BODY, BODY, BODY.decode(), json.loads(BODY))
    assert ran == [update_id]
    skipped = [r for r in caplog.records if "received before" in r.getMessage()]
    assert [(r.levelno, r.getMessage()) for r in skipped] == [
        (logging.DEBUG, f"update {update_id} was received before, skipped (sent again)")
    ] * 3


def test_other_updates_still_dispatched(flavor: Flavor) -> None:
    bot = flavor.make(auto_answer_callbacks=False)
    ran = counting(flavor, bot)
    feed(flavor, bot, message(5), message(3), message(5), message(4), message(3))
    assert ran == [5, 3, 4]  # out of order is fine: a window of ids, not a highest id


def test_the_window_is_bounded_the_oldest_id_forgotten(flavor: Flavor) -> None:
    bot = flavor.make(auto_answer_callbacks=False)
    bot._seen_updates = tgforge._core.updates.SeenUpdates(3)
    ran = counting(flavor, bot)
    feed(flavor, bot, message(1), message(2), message(3), message(4), message(4), message(2), message(1))
    assert ran == [1, 2, 3, 4, 1]  # 1 was the oldest of four: forgotten; 2 and 4 still in the window
    assert len(bot._seen_updates._order) == len(bot._seen_updates._ids) == 3


def test_the_window_size() -> None:
    assert tgforge._core.updates.SEEN_UPDATES == 10_000
    window = tgforge._core.updates.SeenUpdates()
    assert all(window.take(n) for n in range(10_001))
    assert 0 not in window and 1 in window and 10_000 in window


def test_an_undecodable_body_sent_again_is_reported_once(flavor: Flavor) -> None:
    """A body whose ``update_id`` can be read but whose update cannot be decoded: one ``UndecodableUpdate``."""
    reported: list[Any] = []
    bot = flavor.make(auto_answer_callbacks=False)
    if flavor.is_async:

        async def async_on_error(error: Exception, update: Any) -> None:
            reported.append(update)

        bot.on_error(async_on_error)
    else:

        def on_error(error: Exception, update: Any) -> None:
            reported.append(update)

        bot.on_error(on_error)
    body = {"update_id": 77, "message": {"message_id": "not a number"}}
    feed(flavor, bot, body, body)
    assert [update.update_id for update in reported] == [77]


def test_without_a_readable_update_id_never_skipped(flavor: Flavor) -> None:
    reported: list[Any] = []
    bot = flavor.make(auto_answer_callbacks=False)
    if flavor.is_async:

        async def async_on_error(error: Exception, update: Any) -> None:
            reported.append(update)

        bot.on_error(async_on_error)
    else:

        def on_error(error: Exception, update: Any) -> None:
            reported.append(update)

        bot.on_error(on_error)
    feed(flavor, bot, b"not json", b"not json")
    assert reported == [None, None]


def test_run_webhook_skips_a_body_posted_again(flavor: Flavor) -> None:
    """Both posts are answered 200; the handler runs once."""
    bot_ref: list[Any] = []
    ran: list[list[int]] = []

    def client(address: tuple[str, int], secret: str) -> None:
        for _ in range(2):
            assert call_http(address, "POST", "/hook", BODY, **secret_header(secret)) == 200
        bot_ref[0].stop_webhook()

    api = FakeApi(client, bot_ref)

    def serve(bot: Any) -> Any:
        bot_ref.append(bot)
        ran.append(counting(flavor, bot))
        return bot.run_webhook("https://example.com/hook", port=0, workers=1)

    flavor.run(api, serve, auto_answer_callbacks=False)
    assert api.failure == []
    assert ran == [[json.loads(BODY)["update_id"]]]
