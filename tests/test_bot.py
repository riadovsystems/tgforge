"""Tests for the ``Bot`` / ``AsyncBot`` core over a fake HTTP layer (``httpx.MockTransport``, recorded answers).

Every behaviour test runs against both classes through the ``flavor`` fixture (``conftest.py``).
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import httpx
import msgspec
import pytest
from conftest import TOKEN, Flavor

from tgforge._async.bot import AsyncBotBase
from tgforge._core.bot import BotCore
from tgforge._generated.methods import AsyncMethods, Methods
from tgforge._generated.types import (
    BotFullInfo,
    InaccessibleMessage,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from tgforge._generated.updates import UPDATE_KIND_TYPES
from tgforge._sync.bot import BotBase
from tgforge.bot import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, AsyncBot, Bot

PLAIN_MEMBERS = frozenset(
    {
        *(f"on_{kind}" for kind in UPDATE_KIND_TYPES),
        "health",
        "include",
        "middleware",
        "on_error",
        "on_throttled",
        "run_in_background",
        "state",
        "stop_polling",
        "stop_webhook",
    }
)
"""Members that do no I/O: plain methods on both bots (DEC-031, DEC-041, DEC-043, DEC-044, DEC-058, DEC-093); ``state``
returns a handle whose methods are awaited on ``AsyncBot`` (DEC-070)."""

TYPED_BY_KIND = frozenset({"broadcast", "run_in_background"})
"""Members whose parameter annotations name the bot's kind of function (``def`` / ``async def``, DEC-112, DEC-113):
their parameters match in name, kind and default only."""

PROPERTIES = frozenset({"data"})
"""Plain attributes of both bots (DEC-070): ``bot.data``."""

RESPONSES = Path(__file__).parent / "fixtures" / "responses"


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


def test_get_me(flavor: Flavor) -> None:
    fake = FakeTelegram("get_me.json")
    me = flavor.run_one(fake, lambda bot: bot.get_me())
    assert isinstance(me, BotFullInfo)
    assert me.username == "order_desk_bot"
    assert fake.request.method == "POST"
    assert str(fake.request.url) == f"https://api.telegram.org/bot{TOKEN}/getMe"
    assert fake.request.content == b"{}"
    assert fake.request.headers["content-type"] == "application/json"


def test_send_message_with_reply_markup(flavor: Flavor) -> None:
    fake = FakeTelegram("send_message.json")
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Track", url="https://example.com/orders/17"),
                InlineKeyboardButton(text="Repeat", callback_data="order:17:repeat"),
            ]
        ]
    )
    message = flavor.run_one(fake, lambda bot: bot.send_message(384719265, "Order #17 is ready", reply_markup=keyboard))
    assert str(fake.request.url) == f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    assert fake.request.content == (
        b'{"chat_id":384719265,"text":"Order #17 is ready","reply_markup":{"inline_keyboard":'
        b'[[{"text":"Track","url":"https://example.com/orders/17"},'
        b'{"text":"Repeat","callback_data":"order:17:repeat"}]]}}'
    )
    assert isinstance(message, Message)
    assert message.from_user is not None and message.from_user.username == "order_desk_bot"
    assert message.reply_markup == keyboard


def test_params_with_tuples_and_tagged_structs(flavor: Flavor) -> None:
    from tgforge._generated.types import BotCommand, BotCommandScopeAllPrivateChats

    fake = FakeTelegram("edit_message_text_true.json")
    commands = (BotCommand(command="start", description="Start"),)
    flavor.run_one(fake, lambda bot: bot.set_my_commands(commands, scope=BotCommandScopeAllPrivateChats()))
    assert json.loads(fake.request.content) == {
        "commands": [{"command": "start", "description": "Start"}],
        "scope": {"type": "all_private_chats"},
    }


@pytest.mark.parametrize(
    ("answer", "expected"),
    [("edit_message_text_message.json", Message), ("edit_message_text_true.json", bool)],
)
def test_edit_message_text_decodes_message_or_true(flavor: Flavor, answer: str, expected: type) -> None:
    fake = FakeTelegram(answer)
    text = "Order #17 is on its way"
    result = flavor.run_one(fake, lambda bot: bot.edit_message_text(chat_id=384719265, message_id=4108, text=text))
    assert isinstance(result, expected)
    if expected is bool:
        assert result is True
    else:
        assert isinstance(result, Message) and result.edit_date == 1765112460


def test_maybe_inaccessible_message_result_goes_through_dec_hook(flavor: Flavor) -> None:
    fake = FakeTelegram("get_updates_inaccessible_message.json")
    updates = flavor.run_one(fake, lambda bot: bot.get_updates())
    assert [update.update_id for update in updates] == [918273644, 918273645]
    first, second = (update.callback_query for update in updates)
    assert first is not None and isinstance(first.message, InaccessibleMessage)
    assert second is not None and isinstance(second.message, Message)
    assert second.message.text == "Order #17 is ready"


def test_base_url_for_a_local_server(flavor: Flavor) -> None:
    fake = FakeTelegram("get_me.json")
    flavor.run_one(fake, lambda bot: bot.get_me(), base_url="http://localhost:8081/")
    assert str(fake.request.url) == f"http://localhost:8081/bot{TOKEN}/getMe"


def test_get_updates_read_timeout_grows_by_long_polling_timeout(flavor: Flavor) -> None:
    fake = FakeTelegram("get_updates_inaccessible_message.json", getMe="get_me.json")
    flavor.run(
        fake,
        lambda bot: bot.get_updates(timeout=50),
        lambda bot: bot.get_updates(),
        lambda bot: bot.get_me(),
    )
    polling, short, other = (request.extensions["timeout"] for request in fake.requests)
    assert DEFAULT_TIMEOUT.read is not None
    assert polling == {**DEFAULT_TIMEOUT.as_dict(), "read": DEFAULT_TIMEOUT.read + 50}
    assert short == DEFAULT_TIMEOUT.as_dict()
    assert other == DEFAULT_TIMEOUT.as_dict()


def test_injected_client_is_used_and_left_open(flavor: Flavor) -> None:
    fake = FakeTelegram("get_updates_inaccessible_message.json")
    client = flavor.client(fake, timeout=httpx.Timeout(5.0))
    flavor.run(None, lambda bot: bot.get_updates(timeout=10), client=client)
    assert not client.is_closed
    flavor.close_client(client)
    assert fake.request.extensions["timeout"]["read"] == 15.0


def test_owned_client_is_closed(flavor: Flavor) -> None:
    bot = flavor.make(transport=httpx.MockTransport(FakeTelegram("get_me.json")))
    assert not bot._client.is_closed
    flavor.close(bot)
    assert bot._client.is_closed


def test_context_manager_closes_the_owned_client(flavor: Flavor) -> None:
    clients: list[httpx.AsyncClient | httpx.Client] = []
    flavor.run(FakeTelegram("get_me.json"), lambda bot: clients.append(bot._client) or bot.get_me())
    assert clients[0].is_closed


def test_client_and_transport_are_exclusive(flavor: Flavor) -> None:
    with pytest.raises(ValueError, match="either"):
        flavor.make(client=object(), transport=httpx.MockTransport(lambda request: httpx.Response(200)))


def test_defaults(flavor: Flavor) -> None:
    bot = flavor.make()
    assert isinstance(bot._client, httpx.AsyncClient if flavor.is_async else httpx.Client)
    assert bot._base_url == DEFAULT_BASE_URL
    assert bot._client.timeout == DEFAULT_TIMEOUT
    flavor.close(bot)


def test_token_not_in_repr(flavor: Flavor) -> None:
    bot = flavor.make(base_url="http://localhost:8081")
    assert TOKEN not in repr(bot)
    assert TOKEN.split(":")[1] not in repr(bot)
    assert repr(bot) == f"{flavor}(base_url='http://localhost:8081')"
    flavor.close(bot)


@pytest.mark.parametrize(("bot_class", "mixin"), [(Bot, Methods), (AsyncBot, AsyncMethods)])
def test_no_hand_written_attribute_shadows_a_method(bot_class: type[Bot] | type[AsyncBot], mixin: type) -> None:
    method_names = {name for name in vars(mixin) if not name.startswith("__")}
    bot = bot_class(TOKEN)
    hand_written_classes = [cls for cls in bot_class.__mro__ if cls not in (mixin, object)]
    hand_written = {name for cls in hand_written_classes for name in vars(cls) if not name.startswith("__")}
    hand_written |= set(vars(bot))
    Flavor(bot_class).close(bot)
    # _call is implemented by the bots; _safe_edits is set from safe_edits= (DEC-086)
    assert hand_written & method_names == {"_call", "_call_split", "_safe_edits"}
    assert "close" in method_names and "log_out" in method_names


def test_both_bots_share_the_core() -> None:
    # The request core, written once and generated for Bot (DEC-162), then the shared sans-IO core.
    assert Bot.__mro__[1:3] == (BotBase, BotCore) and AsyncBot.__mro__[1:3] == (AsyncBotBase, BotCore)
    assert issubclass(Bot, Methods) and issubclass(AsyncBot, AsyncMethods)
    assert not inspect.iscoroutinefunction(Bot._call) and inspect.iscoroutinefunction(AsyncBot._call)


def _public(cls: type) -> set[str]:
    return {name for name in dir(cls) if not name.startswith("_")}


def test_bot_and_async_bot_have_the_same_public_api() -> None:
    """Sync-first naming (DEC-031): the same public names and signatures on both bots; only ``await`` differs."""
    assert _public(Bot) == _public(AsyncBot)
    assert {"call", "close_client", "send_message", "close", "log_out"} <= _public(Bot)
    assert PLAIN_MEMBERS <= _public(Bot)
    for name in sorted(_public(Bot) - PROPERTIES):
        sync_member, async_member = getattr(Bot, name), getattr(AsyncBot, name)
        assert inspect.isfunction(sync_member) and not inspect.iscoroutinefunction(sync_member), name
        if name in PLAIN_MEMBERS:
            # Plain on both; the parameters are the same, the return types differ only in the handler kind.
            assert inspect.isfunction(async_member) and not inspect.iscoroutinefunction(async_member), name
            sync_params = inspect.signature(sync_member).parameters
            async_params = inspect.signature(async_member).parameters
            if name in TYPED_BY_KIND:
                assert [(p.name, p.kind, p.default) for p in sync_params.values()] == [
                    (p.name, p.kind, p.default) for p in async_params.values()
                ], name
            else:
                assert sync_params == async_params, name
            continue
        assert inspect.iscoroutinefunction(async_member), name
        if name in TYPED_BY_KIND:
            assert [(p.name, p.kind, p.default) for p in inspect.signature(sync_member).parameters.values()] == [
                (p.name, p.kind, p.default) for p in inspect.signature(async_member).parameters.values()
            ], name
            continue
        assert inspect.signature(sync_member) == inspect.signature(async_member), name
    for name in PROPERTIES:
        assert isinstance(getattr(Bot, name), property) and getattr(Bot, name) is getattr(AsyncBot, name), name
    # The context managers: `with Bot(...)` and `async with AsyncBot(...)`.
    assert hasattr(Bot, "__enter__") and hasattr(Bot, "__exit__") and not hasattr(Bot, "__aenter__")
    assert hasattr(AsyncBot, "__aenter__") and hasattr(AsyncBot, "__aexit__") and not hasattr(AsyncBot, "__enter__")
    # The constructors take the same parameters; only the httpx client and transport classes differ.
    sync_init, async_init = inspect.signature(Bot), inspect.signature(AsyncBot)
    assert [(p.name, p.kind, p.default) for p in sync_init.parameters.values()] == [
        (p.name, p.kind, p.default) for p in async_init.parameters.values()
    ]


def test_error_answer_raises(flavor: Flavor) -> None:
    def answer(request: httpx.Request) -> httpx.Response:
        body = {"ok": False, "error_code": 401, "description": "Unauthorized"}
        return httpx.Response(401, content=msgspec.json.encode(body))

    from tgforge._generated.errors import Unauthorized

    with pytest.raises(Unauthorized):
        flavor.run_one(answer, lambda bot: bot.get_me())
