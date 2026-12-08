"""Deep links (DEC-090, DEC-110): ``Message.start_payload`` (a property generated from ``overrides.yaml``) and
``bot.deep_link()`` on both bots, over a fake HTTP layer that answers ``getMe`` and counts requests.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
import msgspec
import pytest
from codegen.generator import GenerationError, property_plans, render
from codegen.overrides import OverridesError
from codegen.overrides import decode as decode_overrides
from codegen.overrides import load as load_overrides
from codegen.spec import Spec, decode
from conftest import Flavor

from tgforge import _properties
from tgforge._generated.types import Chat, Message, MessageEntity, Update, dec_hook

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
GET_ME = (FIXTURES / "responses" / "get_me.json").read_bytes()  # username "order_desk_bot"


def _message(text: str | None, *, command: str | None = None, offset: int = 0, caption: bool = False) -> Message:
    """A hand-built message; ``command`` is the text the ``bot_command`` entity covers (UTF-16 units)."""
    entities = None
    if command is not None:
        length = len(command.encode("utf-16-le")) // 2
        entities = [MessageEntity(type="bot_command", offset=offset, length=length)]
    chat = Chat(id=1, type="private")
    if caption:
        return Message(message_id=1, date=0, chat=chat, caption=text, caption_entities=entities)
    return Message(message_id=1, date=0, chat=chat, text=text, entities=entities)


# --- Message.start_payload ------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "command", "payload"),
    [
        ("/start abc", "/start", "abc"),
        ("/start", "/start", None),
        ("/start   ", "/start", None),
        ("/start@ThisBot abc", "/start@ThisBot", "abc"),
        ("/START ref_42", "/START", "ref_42"),
        ("/start hello world", "/start", "hello world"),
        ("/start \U0001f600x", "/start", "\U0001f600x"),
        ("/help abc", "/help", None),
        ("/starter abc", "/starter", None),
    ],
)
def test_start_payload(text: str, command: str, payload: str | None) -> None:
    assert _message(text, command=command).start_payload == payload


def test_start_payload_without_a_leading_command_entity() -> None:
    assert _message("start abc").start_payload is None
    assert _message("/start abc").start_payload is None  # Telegram did not mark it as a command
    assert _message("hi /start abc", command="/start", offset=3).start_payload is None
    assert _message("/start abc", command="/start", caption=True).start_payload is None
    assert _message(None).start_payload is None


def test_start_payload_of_a_decoded_message() -> None:
    body = json.loads((FIXTURES / "updates" / "message_private.json").read_bytes())
    body["message"]["text"] = "/start@order_desk_bot ref-7"
    body["message"]["entities"] = [{"type": "bot_command", "offset": 0, "length": 21}]
    update = msgspec.convert(body, Update, dec_hook=dec_hook)
    assert update.message is not None
    assert update.message.start_payload == "ref-7"


def test_start_payload_is_read_only_and_not_encoded() -> None:
    message = _message("/start abc", command="/start")
    with pytest.raises(AttributeError):
        message.start_payload = "x"  # type: ignore[misc]
    assert "start_payload" not in msgspec.json.decode(msgspec.json.encode(message))
    assert _properties.start_payload(message) == "abc"


# --- bot.deep_link() ------------------------------------------------------------------------------------------------


class FakeApi:
    def __init__(self) -> None:
        self.methods: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.methods.append(request.url.path.rsplit("/", 1)[-1])
        return httpx.Response(200, content=GET_ME, headers={"Content-Type": "application/json"})


def test_deep_link_calls_get_me_once(flavor: Flavor) -> None:
    api = FakeApi()
    links = flavor.run(
        api,
        lambda bot: bot.deep_link("ref_42"),
        lambda bot: bot.deep_link("A-z_0-9"),
        lambda bot: bot.deep_link(),
        lambda bot: bot.deep_link("grp", group=True),
        lambda bot: bot.deep_link(group=True),
    )
    assert links == [
        "https://t.me/order_desk_bot?start=ref_42",
        "https://t.me/order_desk_bot?start=A-z_0-9",
        "https://t.me/order_desk_bot",
        "https://t.me/order_desk_bot?startgroup=grp",
        "https://t.me/order_desk_bot?startgroup",
    ]
    assert api.methods == ["getMe"]


def test_deep_link_payload_of_64_characters(flavor: Flavor) -> None:
    payload = "a" * 64
    assert flavor.run_one(FakeApi(), lambda bot: bot.deep_link(payload)).endswith(f"?start={payload}")


@pytest.mark.parametrize("payload", ["", "a" * 65, "with space", "a.b", "ключ", "a=b", "a\n"])
def test_invalid_payload_is_rejected_before_any_request(flavor: Flavor, payload: str) -> None:
    api = FakeApi()
    bot = flavor.make(transport=httpx.MockTransport(api))
    try:
        with pytest.raises(ValueError, match="not a deep-link payload"):
            result: Any = bot.deep_link(payload)
            if flavor.is_async:
                asyncio.run(result)
    finally:
        flavor.close(bot)
    assert api.methods == []


def test_non_string_payload_is_a_type_error(flavor: Flavor) -> None:
    bot = flavor.make(transport=httpx.MockTransport(FakeApi()))
    try:
        with pytest.raises(TypeError, match="payload must be a str or None, not int"):
            result: Any = bot.deep_link(42)  # type: ignore[arg-type]
            if flavor.is_async:
                asyncio.run(result)
    finally:
        flavor.close(bot)


def test_deep_link_shares_get_me_with_commands(flavor: Flavor) -> None:
    """``deep_link`` and ``commands=`` read the same cached ``get_me()`` (DEC-054): one request for both."""
    api = FakeApi()

    async def async_usernames(bot: Any) -> frozenset[str]:
        return await bot._bot_usernames()

    usernames = async_usernames if flavor.is_async else (lambda bot: bot._bot_usernames())
    results = flavor.run(api, lambda bot: bot.deep_link("x"), usernames)
    assert "order_desk_bot" in results[1]
    assert api.methods == ["getMe"]


# --- the generator's properties section -----------------------------------------------------------------------------


@pytest.fixture(scope="module")
def spec() -> Spec:
    return decode((ROOT / "spec" / "bot_api.json").read_bytes())


def _properties_yaml(type_: str = "Message", name: str = "start_payload", returns: str = "str | None") -> str:
    return f"properties:\n  - type: {type_}\n    name: {name}\n    returns: {returns}\n    doc: A property.\n"


def test_property_is_rendered_on_its_type(spec: Spec) -> None:
    files = render(spec, decode_overrides(_properties_yaml()))
    types = files["types.py"].decode("utf-8")
    assert "from tgforge import _properties\n" in types
    assert (
        "    @property\n    def start_payload(self) -> str | None:\n"
        '        """A property."""\n        return _properties.start_payload(self)\n'
    ) in types
    assert "_properties" not in render(spec)["types.py"].decode("utf-8")


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_properties_yaml(type_="NoSuchType"), "no type NoSuchType in the spec"),
        (_properties_yaml(type_="MaybeInaccessibleMessage"), "is not a generated struct"),
        (_properties_yaml(type_="InputFile"), "is not a generated struct"),
        (_properties_yaml(name="text"), "Message has a field text"),
        (_properties_yaml(name="from_user"), "Message has a field from_user"),
    ],
)
def test_property_plan_errors(spec: Spec, content: str, message: str) -> None:
    with pytest.raises(GenerationError, match=message):
        property_plans(spec, decode_overrides(content))


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_properties_yaml(type_="message"), "type must be a Bot API type name"),
        (_properties_yaml(name="StartPayload"), "name must be a snake_case identifier"),
        (_properties_yaml(name="class"), "name must be a snake_case identifier"),
        (_properties_yaml() + _properties_yaml().removeprefix("properties:\n"), "duplicate property"),
        (_properties_yaml(returns="'str; import os'"), "is not a simple annotation"),
        (_properties_yaml().replace("A property.", "''"), "doc must be non-empty text on one line"),
    ],
)
def test_property_override_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError, match=message):
        decode_overrides(content)


def test_every_committed_property_has_its_function() -> None:
    for item in load_overrides(ROOT / "spec" / "overrides.yaml").properties:
        assert callable(getattr(_properties, item.name)), item.name
