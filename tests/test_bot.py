"""Tests for the async ``Bot`` core over a fake HTTP layer (``httpx.MockTransport``, recorded answers)."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any, TypeVar

import httpx
import msgspec
import pytest

from tgforge._generated.methods import Methods
from tgforge._generated.types import (
    BotFullInfo,
    InaccessibleMessage,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from tgforge.bot import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, Bot

RESPONSES = Path(__file__).parent / "fixtures" / "responses"
TOKEN = "123456789:AAH-secret-token-value_xyz"  # noqa: S105 (a fake token)
T = TypeVar("T")


class FakeTelegram:
    """Answers with recorded JSON files (one for every request, or one per method name) and keeps the requests."""

    def __init__(self, answer: str, **per_method: str) -> None:
        self.answer = answer
        self.per_method = per_method
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        name = self.per_method.get(request.url.path.rsplit("/", 1)[-1], self.answer)
        body = (RESPONSES / name).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    @property
    def request(self) -> httpx.Request:
        assert len(self.requests) == 1
        return self.requests[0]


def run(factory: Callable[[Bot], Coroutine[Any, Any, T]], fake: FakeTelegram, **kwargs: Any) -> T:
    async def main() -> T:
        async with Bot(TOKEN, transport=httpx.MockTransport(fake), **kwargs) as bot:
            return await factory(bot)

    return asyncio.run(main())


def test_get_me() -> None:
    fake = FakeTelegram("get_me.json")
    me = run(lambda bot: bot.get_me(), fake)
    assert isinstance(me, BotFullInfo)
    assert me.username == "order_desk_bot"
    assert fake.request.method == "POST"
    assert str(fake.request.url) == f"https://api.telegram.org/bot{TOKEN}/getMe"
    assert fake.request.content == b"{}"
    assert fake.request.headers["content-type"] == "application/json"


def test_send_message_with_reply_markup() -> None:
    fake = FakeTelegram("send_message.json")
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Track", url="https://example.com/orders/17"),
                InlineKeyboardButton(text="Repeat", callback_data="order:17:repeat"),
            ]
        ]
    )
    message = run(lambda bot: bot.send_message("Order #17 is ready", chat_id=384719265, reply_markup=keyboard), fake)
    assert str(fake.request.url) == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    assert fake.request.content == (
        b'{"chat_id":384719265,"text":"Order #17 is ready","reply_markup":{"inline_keyboard":'
        b'[[{"text":"Track","url":"https://example.com/orders/17"},'
        b'{"text":"Repeat","callback_data":"order:17:repeat"}]]}}'
    )
    assert isinstance(message, Message)
    assert message.from_user is not None and message.from_user.username == "order_desk_bot"
    assert message.reply_markup == keyboard


def test_params_with_tuples_and_tagged_structs() -> None:
    from tgforge._generated.types import BotCommand, BotCommandScopeAllPrivateChats

    fake = FakeTelegram("edit_message_text_true.json")
    commands = (BotCommand(command="start", description="Start"),)
    run(lambda bot: bot.set_my_commands(commands, scope=BotCommandScopeAllPrivateChats()), fake)
    assert json.loads(fake.request.content) == {
        "commands": [{"command": "start", "description": "Start"}],
        "scope": {"type": "all_private_chats"},
    }


@pytest.mark.parametrize(
    ("answer", "expected"),
    [("edit_message_text_message.json", Message), ("edit_message_text_true.json", bool)],
)
def test_edit_message_text_decodes_message_or_true(answer: str, expected: type) -> None:
    fake = FakeTelegram(answer)
    text = "Order #17 is on its way"
    result = run(lambda bot: bot.edit_message_text(chat_id=384719265, message_id=4108, text=text), fake)
    assert isinstance(result, expected)
    if expected is bool:
        assert result is True
    else:
        assert isinstance(result, Message) and result.edit_date == 1765112460


def test_maybe_inaccessible_message_result_goes_through_dec_hook() -> None:
    fake = FakeTelegram("get_updates_inaccessible_message.json")
    updates = run(lambda bot: bot.get_updates(), fake)
    assert [update.update_id for update in updates] == [918273644, 918273645]
    first, second = (update.callback_query for update in updates)
    assert first is not None and isinstance(first.message, InaccessibleMessage)
    assert second is not None and isinstance(second.message, Message)
    assert second.message.text == "Order #17 is ready"


def test_base_url_for_a_local_server() -> None:
    fake = FakeTelegram("get_me.json")
    run(lambda bot: bot.get_me(), fake, base_url="http://localhost:8081/")
    assert str(fake.request.url) == f"http://localhost:8081/bot{TOKEN}/getMe"


def test_get_updates_read_timeout_grows_by_long_polling_timeout() -> None:
    fake = FakeTelegram("get_updates_inaccessible_message.json", getMe="get_me.json")

    async def calls(bot: Bot) -> None:
        await bot.get_updates(timeout=50)
        await bot.get_updates()
        await bot.get_me()

    run(calls, fake)
    polling, short, other = (request.extensions["timeout"] for request in fake.requests)
    assert DEFAULT_TIMEOUT.read is not None
    assert polling == {**DEFAULT_TIMEOUT.as_dict(), "read": DEFAULT_TIMEOUT.read + 50}
    assert short == DEFAULT_TIMEOUT.as_dict()
    assert other == DEFAULT_TIMEOUT.as_dict()


def test_injected_client_is_used_and_left_open() -> None:
    fake = FakeTelegram("get_updates_inaccessible_message.json")

    async def main() -> httpx.AsyncClient:
        client = httpx.AsyncClient(transport=httpx.MockTransport(fake), timeout=httpx.Timeout(5.0))
        async with Bot(TOKEN, client=client) as bot:
            await bot.get_updates(timeout=10)
        assert not client.is_closed
        await client.aclose()
        return client

    asyncio.run(main())
    assert fake.request.extensions["timeout"]["read"] == 15.0


def test_owned_client_is_closed() -> None:
    async def main() -> Bot:
        async with Bot(TOKEN, transport=httpx.MockTransport(FakeTelegram("get_me.json"))) as bot:
            pass
        return bot

    bot = asyncio.run(main())
    assert bot._client.is_closed


def test_client_and_transport_are_exclusive() -> None:
    with pytest.raises(ValueError, match="either"):
        Bot(TOKEN, client=httpx.AsyncClient(), transport=httpx.MockTransport(lambda request: httpx.Response(200)))


def test_defaults() -> None:
    bot = Bot(TOKEN)
    assert bot._base_url == DEFAULT_BASE_URL
    assert bot._client.timeout == DEFAULT_TIMEOUT
    asyncio.run(bot.aclose())


def test_token_not_in_repr() -> None:
    bot = Bot(TOKEN, base_url="http://localhost:8081")
    assert TOKEN not in repr(bot)
    assert TOKEN.split(":")[1] not in repr(bot)
    assert repr(bot) == "Bot(base_url='http://localhost:8081')"
    asyncio.run(bot.aclose())


def test_no_hand_written_attribute_shadows_a_method() -> None:
    method_names = {name for name in vars(Methods) if not name.startswith("__")}
    bot = Bot(TOKEN)
    hand_written = {name for name in vars(Bot) if not name.startswith("__")} | set(vars(bot))
    asyncio.run(bot.aclose())
    assert hand_written & method_names == {"_call"}
    assert "close" in method_names and "log_out" in method_names


def test_error_answer_raises() -> None:
    def answer(request: httpx.Request) -> httpx.Response:
        body = {"ok": False, "error_code": 401, "description": "Unauthorized"}
        return httpx.Response(401, content=msgspec.json.encode(body))

    from tgforge._generated.errors import Unauthorized

    async def main() -> None:
        async with Bot(TOKEN, transport=httpx.MockTransport(answer)) as bot:
            await bot.get_me()

    with pytest.raises(Unauthorized):
        asyncio.run(main())
