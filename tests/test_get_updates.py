"""``getUpdates`` survives undecodable updates (DEC-029): one bad update never fails the batch.

Every test runs against both ``Bot`` and ``AsyncBot`` through the ``flavor`` fixture (``conftest.py``).
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from conftest import TOKEN, Flavor

from tgforge._generated.types import CallbackQuery, Message, Update
from tgforge._generated.updates import update_kind_payload

RESPONSES = Path(__file__).parent / "fixtures" / "responses"


def answer(name: str) -> Any:
    """A handler answering every request with the recorded JSON file ``name``."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=(RESPONSES / name).read_bytes())

    return handler


def answer_with(result: Any) -> Any:
    """A handler answering every request with ``{"ok": true, "result": result}``."""
    body = json.dumps({"ok": True, "result": result}).encode()
    return lambda request: httpx.Response(200, content=body)


@pytest.fixture
def hook_calls(flavor: Flavor, monkeypatch: pytest.MonkeyPatch) -> list[tuple[Any, Exception]]:
    """Records the calls of the bot class's ``_on_undecodable_update`` hook."""
    calls: list[tuple[Any, Exception]] = []

    def record(self: object, raw: Any, error: Exception) -> None:
        calls.append((raw, error))

    monkeypatch.setattr(flavor.bot_class, "_on_undecodable_update", record)
    return calls


def recorded_result(name: str) -> list[Any]:
    result = json.loads((RESPONSES / name).read_bytes())["result"]
    assert isinstance(result, list)
    return result


def test_unknown_member_status_fails_one_update_not_the_batch(
    flavor: Flavor, hook_calls: list[tuple[Any, Exception]], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger="tgforge.bot")
    updates = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.get_updates())

    assert [update.update_id for update in updates] == [918273650, 918273651, 918273652]
    first, middle, last = updates
    assert isinstance(first.message, Message)
    assert first.message.text == "/orders"
    assert middle == Update(update_id=918273651)
    assert update_kind_payload(middle) is None
    assert isinstance(last.callback_query, CallbackQuery)
    assert last.callback_query.data == "order:17:track"

    assert len(caplog.records) == 1
    record = caplog.records[0]
    assert record.levelno == logging.WARNING
    assert "918273651" in record.getMessage()
    assert "status" in record.getMessage()
    assert TOKEN not in caplog.text

    assert len(hook_calls) == 1
    raw, error = hook_calls[0]
    assert raw == recorded_result("get_updates_unknown_member_status.json")[1]
    assert isinstance(error, msgspec.ValidationError)
    assert "status" in str(error)


def test_offset_advances_past_an_undecodable_update(flavor: Flavor, hook_calls: list[tuple[Any, Exception]]) -> None:
    updates = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.get_updates())
    assert max(update.update_id for update in updates) + 1 == 918273653


def test_update_without_readable_update_id_is_skipped(
    flavor: Flavor, hook_calls: list[tuple[Any, Exception]], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger="tgforge.bot")
    updates = flavor.run_one(answer("get_updates_without_update_id.json"), lambda bot: bot.get_updates())

    assert [update.update_id for update in updates] == [918273660, 918273663]
    assert [update.message.text for update in updates] == ["first", "last"]

    messages = [record.getMessage() for record in caplog.records]
    assert len(messages) == 2
    assert all("without a readable update_id" in message for message in messages)
    assert TOKEN not in caplog.text

    entries = recorded_result("get_updates_without_update_id.json")
    assert [raw for raw, _ in hook_calls] == [entries[1], entries[2]]
    assert all(isinstance(error, msgspec.ValidationError) for _, error in hook_calls)


def test_entry_that_is_not_an_object_is_skipped(flavor: Flavor, hook_calls: list[tuple[Any, Exception]]) -> None:
    updates = flavor.run_one(answer_with([{"update_id": 1}, 17, None, {"update_id": 4}]), lambda bot: bot.get_updates())
    assert updates == [Update(update_id=1), Update(update_id=4)]
    assert [raw for raw, _ in hook_calls] == [17, None]


def test_decodable_batch_does_not_call_the_hook(
    flavor: Flavor, hook_calls: list[tuple[Any, Exception]], caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger="tgforge.bot")
    updates = flavor.run_one(answer("get_updates_inaccessible_message.json"), lambda bot: bot.get_updates())
    assert len(updates) == 2
    assert hook_calls == []
    assert caplog.records == []


def test_result_that_is_not_an_array_still_raises(flavor: Flavor) -> None:
    with pytest.raises(msgspec.ValidationError):
        flavor.run_one(answer_with({"update_id": 1}), lambda bot: bot.get_updates())


def test_default_hook_does_nothing(flavor: Flavor) -> None:
    updates = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.get_updates())
    assert len(updates) == 3


def test_call_get_updates_returns_plain_json(flavor: Flavor, hook_calls: list[tuple[Any, Exception]]) -> None:
    result = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.call("getUpdates"))
    assert result == recorded_result("get_updates_unknown_member_status.json")
    assert hook_calls == []


def test_hook_exception_is_logged_and_the_batch_returned(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    def failing_hook(self: object, raw: Any, error: Exception) -> None:
        raise RuntimeError("hook failed")

    bot_class = type("FailingHookBot", (flavor.bot_class,), {"_on_undecodable_update": failing_hook})
    transport_class = httpx.MockTransport
    bot = bot_class(TOKEN, transport=transport_class(answer("get_updates_unknown_member_status.json")))
    caplog.set_level(logging.WARNING, logger="tgforge.bot")
    if flavor.is_async:

        async def main() -> list[Update]:
            async with bot:
                return await bot.get_updates()

        updates = asyncio.run(main())
    else:
        with bot:
            updates = bot.get_updates()

    assert [update.update_id for update in updates] == [918273650, 918273651, 918273652]
    assert updates[1] == Update(update_id=918273651)
    errors = [record for record in caplog.records if record.levelno == logging.ERROR]
    assert len(errors) == 1
    assert "_on_undecodable_update failed" in errors[0].getMessage()
    assert errors[0].exc_info is not None
    assert isinstance(errors[0].exc_info[1], RuntimeError)
