"""``bot.state(...)``: the explicit state handle and the ``storage=`` option of both bots (DEC-068, DEC-070 … DEC-072,
DEC-075).

Payloads are recorded update samples; no request is sent. Every behaviour test runs on ``Bot`` and ``AsyncBot``
through the ``flavor`` fixture; :func:`run` hides the ``await`` of the async handle.
"""

from __future__ import annotations

import asyncio
import threading
from collections.abc import Iterator
from enum import StrEnum
from pathlib import Path
from typing import Any

import msgspec
import pytest
from conftest import BOT_ID, OTHER_BOT_ID, OTHER_TOKEN, TOKEN, Flavor

from tgforge._generated.handlers import CHAT_PATHS, SENDER_CHAT_PATHS, USER_PATHS
from tgforge._generated.types import Update, dec_hook
from tgforge._generated.updates import UPDATE_KIND_TYPES, update_kind_payload
from tgforge.bot import AsyncBot, Bot
from tgforge.state import AsyncStateHandle, MemoryStorage, StateHandle

UPDATES = Path(__file__).resolve().parent / "fixtures" / "updates"

TARAS = 384719265
"""The user of the private and group message samples and of the callback query on the private message."""
GROUP = -1002143658709


def payload(name: str) -> Any:
    update = msgspec.json.decode((UPDATES / name).read_bytes(), type=Update, dec_hook=dec_hook)
    found = update_kind_payload(update)
    assert found is not None
    return found[1]


def run(value: Any) -> Any:
    """``value``, or the result of awaiting it when it is a coroutine (an ``AsyncStateHandle`` method)."""
    if asyncio.iscoroutine(value):
        return asyncio.run(value)
    return value


@pytest.fixture
def storage() -> MemoryStorage:
    return MemoryStorage()


@pytest.fixture
def bot(flavor: Flavor, storage: MemoryStorage) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(storage=storage)
    yield made
    flavor.close(made)


class Step(StrEnum):
    ASK_NAME = "ask_name"


# --- the key ------------------------------------------------------------------------------------------------------


def test_a_message_its_callback_query_and_the_ids_address_one_key(bot: Bot | AsyncBot) -> None:
    message, callback = payload("message_private.json"), payload("callback_query.json")
    assert callback.message.chat.id == message.chat.id == TARAS
    run(bot.state(message).set("step"))
    for handle in (
        bot.state(callback),
        bot.state(user_id=TARAS),
        bot.state(user_id=TARAS, chat_id=TARAS),
    ):
        assert run(handle.get()) == "step"


def test_an_update_without_a_chat_uses_the_private_chat(bot: Bot | AsyncBot) -> None:
    run(bot.state(user_id=TARAS).set("private"))
    assert run(bot.state(payload("inline_query.json")).get()) == "private"
    assert run(bot.state(payload("callback_query_inline.json")).get()) == "private"


def test_a_group_and_a_private_chat_of_one_user_keep_separate_states(bot: Bot | AsyncBot) -> None:
    group, private = payload("message_with_from.json"), payload("message_private.json")
    assert group.from_user.id == private.from_user.id == TARAS and group.chat.id == GROUP
    run(bot.state(group).set("in_group"))
    run(bot.state(private).set("in_private"))
    assert run(bot.state(group).get()) == "in_group"
    assert run(bot.state(user_id=TARAS, chat_id=GROUP).get()) == "in_group"
    assert run(bot.state(private).get()) == "in_private"


def test_the_storage_key_is_bot_then_chat_then_user(bot: Bot | AsyncBot, storage: MemoryStorage) -> None:
    run(bot.state(payload("message_with_from.json")).set("x"))
    assert storage.get(f"{BOT_ID}:{GROUP}:{TARAS}") is not None


def test_bot_state_and_the_session_share_one_key(bot: Bot | AsyncBot, storage: MemoryStorage) -> None:
    def handle(message: Any, ctx: Any) -> None:
        ctx.state = "from_session"

    async def async_handle(message: Any, ctx: Any) -> None:
        handle(message, ctx)

    bot.on_message()(async_handle if isinstance(bot, AsyncBot) else handle)
    update = msgspec.json.decode((UPDATES / "message_with_from.json").read_bytes(), type=Update, dec_hook=dec_hook)
    run(bot._dispatch(update))
    assert list(storage._records) == [f"{BOT_ID}:{GROUP}:{TARAS}"]
    assert run(bot.state(payload("message_with_from.json")).get()) == "from_session"
    assert run(bot.state(user_id=TARAS, chat_id=GROUP).get()) == "from_session"


def test_two_bots_on_one_memory_storage_never_see_each_others_state(flavor: Flavor, storage: MemoryStorage) -> None:
    first = flavor.make(storage=storage)
    second = flavor.bot_class(OTHER_TOKEN, storage=storage)
    run(first.state(user_id=TARAS).set("first"))
    run(first.state(user_id=TARAS).update_data(owner="first"))
    assert run(second.state(user_id=TARAS).get()) is None
    assert run(second.state(user_id=TARAS).get_data()) == {}
    run(second.state(user_id=TARAS).set("second"))
    run(second.state(user_id=TARAS).clear())
    assert run(first.state(user_id=TARAS).get()) == "first"
    assert run(first.state(user_id=TARAS).get_data()) == {"owner": "first"}
    run(second.state(user_id=TARAS).set("second"))
    assert sorted(storage._records) == [f"{BOT_ID}:{TARAS}:{TARAS}", f"{OTHER_BOT_ID}:{TARAS}:{TARAS}"]
    flavor.close(first)
    flavor.close(second)


@pytest.mark.parametrize(
    "token", ["", "AAH-x", ":AAH-x", "12a:AAH-x", "-12:AAH-x", "+12:AAH-x", " 12:AAH-x", "1.5:AAH-x", "١٢:AAH-x"]
)
def test_a_token_without_an_integer_bot_id_is_rejected(flavor: Flavor, token: str) -> None:
    with pytest.raises(ValueError, match="integer bot id before the ':'") as info:
        flavor.bot_class(token)
    if token:
        assert token not in str(info.value)  # the token never appears in an error (DEC-032)


def test_a_token_that_is_not_a_str_is_rejected(flavor: Flavor) -> None:
    with pytest.raises(TypeError, match="token must be a str, not bytes"):
        flavor.bot_class(TOKEN.encode())  # type: ignore[arg-type]


def test_a_token_without_a_secret_part_still_has_its_id(flavor: Flavor) -> None:
    bot = flavor.bot_class("42:")
    assert run(bot.state(user_id=TARAS).get()) is None  # constructed; the key is "42:…"
    flavor.close(bot)


@pytest.mark.parametrize(
    "name", ["channel_post.json", "message_anonymous_admin.json", "message_automatic_forward.json"]
)
def test_a_payload_without_a_real_user_has_no_state(bot: Bot | AsyncBot, name: str) -> None:
    with pytest.raises(ValueError, match="has no state"):
        bot.state(payload(name))


@pytest.mark.parametrize(
    ("args", "kwargs", "match"),
    [
        ((), {}, "takes the payload of an update or user_id="),
        ((), {"chat_id": GROUP}, "needs user_id= too"),
        (("message",), {"user_id": TARAS}, "not both"),
        (("message",), {"chat_id": GROUP}, "not both"),
        ((42,), {}, "not int"),
        (("user",), {}, "not User"),
        ((), {"user_id": True}, "user_id= must be an int, not bool"),
        ((), {"user_id": "384719265"}, "user_id= must be an int, not str"),
        ((), {"user_id": TARAS, "chat_id": 1.5}, "chat_id= must be an int, not float"),
    ],
)
def test_wrong_arguments_are_rejected(
    bot: Bot | AsyncBot, args: tuple[Any, ...], kwargs: dict[str, Any], match: str
) -> None:
    message = payload("message_private.json")
    objects = {"message": message, "user": message.from_user}
    with pytest.raises(TypeError, match=match):
        bot.state(*(objects.get(arg, arg) if isinstance(arg, str) else arg for arg in args), **kwargs)


def test_kinds_sharing_a_payload_type_share_the_key_paths() -> None:
    """``bot.state(payload)`` reads the paths of the first kind of the payload's type; the others must agree."""
    first: dict[type, str] = {}
    for kind, payload_type in UPDATE_KIND_TYPES.items():
        other = first.setdefault(payload_type, kind)
        for table in (USER_PATHS, CHAT_PATHS, SENDER_CHAT_PATHS):
            assert table.get(kind) == table.get(other), (kind, other)


# --- the handle ---------------------------------------------------------------------------------------------------


def test_the_handle_type_and_repr(flavor: Flavor, bot: Bot | AsyncBot) -> None:
    handle = bot.state(user_id=TARAS, chat_id=GROUP)
    assert type(handle) is (AsyncStateHandle if flavor.is_async else StateHandle)
    assert repr(handle) == f"{type(handle).__name__}(key='{BOT_ID}:{GROUP}:{TARAS}')"


def test_a_missing_key_has_no_state_and_empty_data(bot: Bot | AsyncBot, storage: MemoryStorage) -> None:
    handle = bot.state(user_id=TARAS)
    assert run(handle.get()) is None
    assert run(handle.get_data()) == {}
    assert storage.get(f"{BOT_ID}:{TARAS}:{TARAS}") is None  # reading writes nothing


def test_values_are_visible_through_a_second_handle(bot: Bot | AsyncBot) -> None:
    first = bot.state(user_id=TARAS)
    run(first.set("ask_age"))
    run(first.set_data({"name": "Taras"}))
    second = bot.state(payload("message_private.json"))
    assert run(second.get()) == "ask_age"
    assert run(second.get_data()) == {"name": "Taras"}
    run(second.update_data(age=31))
    assert run(first.get_data()) == {"name": "Taras", "age": 31}


def test_state_and_data_are_kept_by_each_other_s_writes(bot: Bot | AsyncBot) -> None:
    handle = bot.state(user_id=TARAS)
    run(handle.set_data({"a": 1}))
    run(handle.set("one"))
    assert run(handle.get_data()) == {"a": 1}
    run(handle.update_data(b=[1, 2], a=3))
    run(handle.set_data({"c": None}))
    assert run(handle.get()) == "one"
    assert run(handle.get_data()) == {"c": None}


def test_clear_removes_state_and_data(bot: Bot | AsyncBot, storage: MemoryStorage) -> None:
    handle = bot.state(user_id=TARAS)
    run(handle.set("one"))
    run(handle.update_data(a=1))
    run(handle.clear())
    assert run(handle.get()) is None
    assert run(handle.get_data()) == {}
    assert storage.get(f"{BOT_ID}:{TARAS}:{TARAS}") is None
    run(handle.clear())  # clearing a missing key is fine


@pytest.mark.parametrize("cleared", [None, ""])
def test_an_empty_state_clears_the_state_and_keeps_the_data(
    bot: Bot | AsyncBot, storage: MemoryStorage, cleared: str | None
) -> None:
    handle = bot.state(user_id=TARAS)
    run(handle.set("one"))
    run(handle.update_data(a=1))
    run(handle.set(cleared))
    assert run(handle.get()) is None
    assert run(handle.get_data()) == {"a": 1}
    run(handle.set_data({}))
    assert storage.get(f"{BOT_ID}:{TARAS}:{TARAS}") is None  # nothing left: the key is deleted, not written empty


def test_a_str_enum_state_is_stored_as_its_value(bot: Bot | AsyncBot, storage: MemoryStorage) -> None:
    handle = bot.state(user_id=TARAS)
    run(handle.set(Step.ASK_NAME))
    state = run(handle.get())
    assert state == "ask_name" and type(state) is str
    assert b'"state":"ask_name"' in (storage.get(f"{BOT_ID}:{TARAS}:{TARAS}") or b"")


def test_get_data_returns_a_copy(bot: Bot | AsyncBot) -> None:
    handle = bot.state(user_id=TARAS)
    run(handle.set_data({"items": [1]}))
    run(handle.get_data())["items"].append(2)
    assert run(handle.get_data()) == {"items": [1]}


@pytest.mark.parametrize("state", [1, b"step", ["step"]])
def test_a_state_that_is_not_a_str_is_rejected(bot: Bot | AsyncBot, state: Any) -> None:
    with pytest.raises(TypeError, match="a state must be a str"):
        run(bot.state(user_id=TARAS).set(state))


def test_data_json_cannot_carry_is_rejected_and_nothing_changes(bot: Bot | AsyncBot) -> None:
    handle = bot.state(user_id=TARAS)
    run(handle.set("one"))
    run(handle.set_data({"a": 1}))
    with pytest.raises(TypeError, match="state data must be a dict"):
        run(handle.set_data([("a", 1)]))  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="is a tuple"):
        run(handle.set_data({"a": (1, 2)}))
    with pytest.raises(TypeError, match="is a set"):
        run(handle.update_data(b={1}))
    assert run(handle.get()) == "one"
    assert run(handle.get_data()) == {"a": 1}


# --- storage= -----------------------------------------------------------------------------------------------------


class RecordingStorage:
    """A blocking sync storage (no ``nonblocking``) over a ``MemoryStorage``, keeping the thread of every call."""

    def __init__(self) -> None:
        self.records = MemoryStorage()
        self.threads: list[int] = []

    def get(self, key: str, /) -> bytes | None:
        self.threads.append(threading.get_ident())
        return self.records.get(key)

    def set(self, key: str, value: bytes, /) -> None:
        self.threads.append(threading.get_ident())
        self.records.set(key, value)

    def delete(self, key: str, /) -> None:
        self.threads.append(threading.get_ident())
        self.records.delete(key)


class RecordingMemoryStorage(MemoryStorage):
    """``MemoryStorage`` (non-blocking), keeping the thread of every call."""

    def __init__(self) -> None:
        super().__init__()
        self.threads: list[int] = []

    def get(self, key: str, /) -> bytes | None:
        self.threads.append(threading.get_ident())
        return super().get(key)

    def set(self, key: str, value: bytes, /) -> None:
        self.threads.append(threading.get_ident())
        super().set(key, value)

    def delete(self, key: str, /) -> None:
        self.threads.append(threading.get_ident())
        super().delete(key)


class RecordingAsyncStorage:
    """An ``AsyncStorage`` over a ``MemoryStorage``, keeping the thread of every call."""

    def __init__(self) -> None:
        self.records = MemoryStorage()
        self.threads: list[int] = []

    async def get(self, key: str, /) -> bytes | None:
        self.threads.append(threading.get_ident())
        return self.records.get(key)

    async def set(self, key: str, value: bytes, /) -> None:
        self.threads.append(threading.get_ident())
        self.records.set(key, value)

    async def delete(self, key: str, /) -> None:
        self.threads.append(threading.get_ident())
        self.records.delete(key)


def _use_async(storage: Any) -> int:
    """Set, read and clear a state through an ``AsyncBot`` over ``storage``; the event loop's thread."""

    async def main() -> int:
        async with AsyncBot("1:x", storage=storage) as bot:
            handle = bot.state(user_id=TARAS)
            await handle.set("one")
            assert await handle.get() == "one"
            await handle.update_data(a=1)
            assert await handle.get_data() == {"a": 1}
            await handle.clear()
            assert await handle.get() is None
        return threading.get_ident()

    return asyncio.run(main())


def test_async_bot_runs_a_blocking_sync_storage_in_a_worker_thread() -> None:
    storage = RecordingStorage()
    loop_thread = _use_async(storage)
    assert storage.threads and loop_thread not in storage.threads


@pytest.mark.parametrize("storage_class", [RecordingMemoryStorage, RecordingAsyncStorage])
def test_async_bot_calls_memory_and_async_storages_in_the_event_loop(storage_class: type[Any]) -> None:
    storage = storage_class()
    loop_thread = _use_async(storage)
    assert storage.threads and set(storage.threads) == {loop_thread}


def test_bot_calls_its_sync_storage_in_the_caller_s_thread() -> None:
    storage = RecordingStorage()
    with Bot("1:x", storage=storage) as bot:
        bot.state(user_id=TARAS).set("one")
        assert bot.state(user_id=TARAS).get() == "one"
    assert set(storage.threads) == {threading.get_ident()}


def test_bot_rejects_an_async_storage() -> None:
    with pytest.raises(TypeError, match="Bot takes a sync storage, and RecordingAsyncStorage is an AsyncStorage"):
        Bot("1:x", storage=RecordingAsyncStorage())  # type: ignore[arg-type]


class Mixed:
    def get(self, key: str, /) -> bytes | None:
        return None

    async def set(self, key: str, value: bytes, /) -> None:
        pass

    def delete(self, key: str, /) -> None:
        pass


class Incomplete:
    def get(self, key: str, /) -> bytes | None:
        return None


@pytest.mark.parametrize(
    ("storage", "match"),
    [(Mixed(), "mixes async and plain"), (Incomplete(), "has no set, delete"), ({}, "dict has no")],
)
def test_a_storage_that_is_neither_kind_is_rejected(flavor: Flavor, storage: Any, match: str) -> None:
    with pytest.raises(TypeError, match=match):
        flavor.make(storage=storage)


def test_each_bot_gets_its_own_memory_storage_by_default(flavor: Flavor) -> None:
    first, second = flavor.make(), flavor.make()
    try:
        run(first.state(user_id=TARAS).set("one"))
        assert run(second.state(user_id=TARAS).get()) is None
        assert run(first.state(user_id=TARAS).get()) == "one"
    finally:
        flavor.close(first)
        flavor.close(second)


def test_a_storage_shared_by_two_bots_shares_the_state(storage: MemoryStorage) -> None:
    with Bot("1:x", storage=storage) as bot:
        bot.state(user_id=TARAS).set("shared")

    async def read() -> str | None:
        async with AsyncBot("1:x", storage=storage) as bot:
            return await bot.state(user_id=TARAS).get()

    assert asyncio.run(read()) == "shared"
