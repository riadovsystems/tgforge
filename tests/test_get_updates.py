"""``getUpdates`` survives undecodable updates (DEC-029): one bad update never fails the batch; the batch carries an
``UndecodableUpdate`` for each, which the dispatcher reports (DEC-044, tested in ``test_errors_dispatch.py``).

Every test runs against both ``Bot`` and ``AsyncBot`` through the ``flavor`` fixture (``conftest.py``).
"""

from __future__ import annotations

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
from tgforge.errors import UndecodableResult, UndecodableUpdate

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


def collected(updates: list[Update]) -> list[tuple[Any, BaseException | None]]:
    """``(raw, chained msgspec error)`` of the ``UndecodableUpdate`` entries a batch carries for the dispatcher."""
    return [(error.raw, error.__cause__) for error in getattr(updates, "undecodable", [])]


def recorded_result(name: str) -> list[Any]:
    result = json.loads((RESPONSES / name).read_bytes())["result"]
    assert isinstance(result, list)
    return result


def test_unknown_member_status_fails_one_update_not_the_batch(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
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

    (undecodable,) = updates.undecodable
    assert isinstance(undecodable, UndecodableUpdate)
    assert undecodable.raw == recorded_result("get_updates_unknown_member_status.json")[1]
    assert undecodable.update is middle
    assert isinstance(undecodable.__cause__, msgspec.ValidationError)
    assert "status" in str(undecodable.__cause__)
    assert str(undecodable).startswith("update 918273651 could not be decoded: Invalid value 'observer'")


def test_offset_advances_past_an_undecodable_update(flavor: Flavor) -> None:
    updates = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.get_updates())
    assert max(update.update_id for update in updates) + 1 == 918273653


def test_update_without_readable_update_id_is_skipped(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING, logger="tgforge.bot")
    updates = flavor.run_one(answer("get_updates_without_update_id.json"), lambda bot: bot.get_updates())

    assert [update.update_id for update in updates] == [918273660, 918273663]
    assert [update.message.text for update in updates] == ["first", "last"]

    messages = [record.getMessage() for record in caplog.records]
    assert len(messages) == 2
    assert all("without a readable update_id" in message for message in messages)
    assert TOKEN not in caplog.text

    entries = recorded_result("get_updates_without_update_id.json")
    assert [raw for raw, _ in collected(updates)] == [entries[1], entries[2]]
    assert all(isinstance(error, msgspec.ValidationError) for _, error in collected(updates))
    assert all(error.update is None for error in updates.undecodable)


def test_entry_that_is_not_an_object_is_skipped(flavor: Flavor) -> None:
    updates = flavor.run_one(answer_with([{"update_id": 1}, 17, None, {"update_id": 4}]), lambda bot: bot.get_updates())
    assert updates == [Update(update_id=1), Update(update_id=4)]
    assert [raw for raw, _ in collected(updates)] == [17, None]


def test_decodable_batch_collects_nothing(flavor: Flavor, caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING, logger="tgforge.bot")
    updates = flavor.run_one(answer("get_updates_inaccessible_message.json"), lambda bot: bot.get_updates())
    assert len(updates) == 2
    assert collected(updates) == []
    assert caplog.records == []


def test_result_that_is_not_an_array_still_raises(flavor: Flavor) -> None:
    with pytest.raises(UndecodableResult) as info:  # DEC-165
        flavor.run_one(answer_with({"update_id": 1}), lambda bot: bot.get_updates())
    assert info.value.raw == {"update_id": 1}
    assert isinstance(info.value.__cause__, msgspec.ValidationError)


def test_the_batch_is_still_a_list_of_updates(flavor: Flavor) -> None:
    updates = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.get_updates())
    assert isinstance(updates, list)
    assert updates == [updates[0], Update(update_id=918273651), updates[2]]


def test_call_get_updates_returns_plain_json(flavor: Flavor) -> None:
    result = flavor.run_one(answer("get_updates_unknown_member_status.json"), lambda bot: bot.call("getUpdates"))
    assert result == recorded_result("get_updates_unknown_member_status.json")
    assert collected(result) == []
