"""Stage 4 closure: shortcuts through the public surface only (DEC-033, DEC-034), and the shortcut set of
``overrides.yaml`` on both bots with the same signatures apart from ``async`` (DEC-031, DEC-036)."""

from __future__ import annotations

import asyncio
import inspect
import json
import typing
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from codegen.generator import python_name
from codegen.overrides import load as load_overrides
from codegen.spec import decode as decode_spec
from conftest import RESPONSES, TOKEN, awaited_alike, split_example

from tgforge import AsyncBot, Bot
from tgforge.types import CallbackQuery, InaccessibleMessage, Message, Update, dec_hook

ROOT = Path(__file__).resolve().parents[1]
UPDATES = Path(__file__).parent / "fixtures" / "updates"
OVERRIDES = load_overrides(ROOT / "spec" / "overrides.yaml")
SHORTCUTS = [shortcut.name for shortcut in OVERRIDES.shortcuts]

ANSWERS = {
    "sendMessage": "send_message.json",
    "answerCallbackQuery": "answer_query_true.json",
    "editMessageText": "edit_message_text_message.json",
}


class FakeTelegram:
    """Answers each method with its recorded JSON and keeps the requests."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        body = (RESPONSES / ANSWERS[request.url.path.rsplit("/", 1)[-1]]).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})


def _updates() -> tuple[Message, CallbackQuery]:
    message = msgspec.json.decode((UPDATES / "message_private.json").read_bytes(), type=Update, dec_hook=dec_hook)
    callback = msgspec.json.decode((UPDATES / "callback_query.json").read_bytes(), type=Update, dec_hook=dec_hook)
    assert message.message is not None
    assert callback.callback_query is not None
    return message.message, callback.callback_query


def _check(fake: FakeTelegram, results: list[Any]) -> None:
    calls = [(r.url.path.rsplit("/", 1)[-1], json.loads(r.content)) for r in fake.requests]
    assert calls == [
        (
            "sendMessage",
            {
                "chat_id": 384719265,
                "text": "Order #17 is ready",
                "parse_mode": "HTML",
                "reply_parameters": {"message_id": 412},
            },
        ),
        ("answerCallbackQuery", {"callback_query_id": "1652148720394872133", "text": "Confirmed"}),
        ("editMessageText", {"chat_id": 384719265, "message_id": 5830, "text": "Order #42 confirmed"}),
    ]
    assert all(r.url.path.startswith(f"/bot{TOKEN}/") for r in fake.requests)
    sent, answered, edited = results
    assert isinstance(sent, Message)
    assert answered is True
    assert isinstance(edited, Message)
    assert edited.edit_date is not None


def test_sync_bot_shortcuts_end_to_end() -> None:
    message, callback = _updates()
    assert isinstance(callback.message, Message | InaccessibleMessage)
    fake = FakeTelegram()
    with Bot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
        results = [
            bot.reply_to(message, "Order #17 is ready", parse_mode="HTML"),
            bot.answer_callback(callback, text="Confirmed"),
            bot.edit_text(callback.message, text="Order #42 confirmed"),
        ]
    _check(fake, results)


def test_async_bot_shortcuts_end_to_end() -> None:
    message, callback = _updates()
    assert isinstance(callback.message, Message | InaccessibleMessage)
    fake = FakeTelegram()

    async def main() -> list[Any]:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
            return [
                await bot.reply_to(message, "Order #17 is ready", parse_mode="HTML"),
                await bot.answer_callback(callback, text="Confirmed"),
                await bot.edit_text(callback.message, text="Order #42 confirmed"),
            ]

    _check(fake, asyncio.run(main()))


# --- the shortcut set ------------------------------------------------------------------------------------------------


def test_overrides_declare_shortcuts() -> None:
    assert len(SHORTCUTS) == len(set(SHORTCUTS)) > 0


@pytest.mark.parametrize("name", SHORTCUTS)
def test_shortcut_is_on_both_bots_alike(name: str) -> None:
    """Same signature, annotations and docstring on ``Bot`` and ``AsyncBot``; only ``async`` differs."""
    sync_method, async_method = getattr(Bot, name), getattr(AsyncBot, name)
    assert not inspect.iscoroutinefunction(sync_method)
    assert inspect.iscoroutinefunction(async_method)
    assert inspect.signature(sync_method) == inspect.signature(async_method)
    sync_doc, sync_example = split_example(sync_method.__doc__)
    async_doc, async_example = split_example(async_method.__doc__)
    assert sync_doc == async_doc
    assert awaited_alike(sync_example, async_example)
    namespace = vars(inspect.getmodule(sync_method))
    assert typing.get_type_hints(sync_method, namespace) == typing.get_type_hints(async_method, namespace)
    first = list(inspect.signature(sync_method).parameters.values())[1]
    assert first.kind is inspect.Parameter.POSITIONAL_ONLY


def test_no_shortcut_is_a_spec_method() -> None:
    spec = decode_spec((ROOT / "spec" / "bot_api.json").read_bytes())
    methods = {python_name(method.name) for method in spec.methods}
    assert not methods & set(SHORTCUTS)
