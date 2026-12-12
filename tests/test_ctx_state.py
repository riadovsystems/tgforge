"""``ctx.state``, ``ctx.data`` (the session, DEC-070, DEC-076) and ``bot.data`` on both bots.

Handlers and middleware are written once as plain functions and wrapped into the kind each bot takes; updates are
recorded samples. No request is sent.
"""

from __future__ import annotations

import asyncio
import inspect
from collections.abc import Callable, Iterator
from enum import StrEnum
from pathlib import Path
from typing import Any

import msgspec
import pytest
from conftest import BOT_ID, TOKEN, Flavor

from tgforge._generated.types import Update, dec_hook
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.state import DEFAULT_MAX_RECORD_SIZE, MemoryStorage, StateTooLarge

UPDATES = Path(__file__).resolve().parent / "fixtures" / "updates"

TARAS = 384719265
KEY = f"{BOT_ID}:{TARAS}:{TARAS}"
"""The storage key of the private message sample: Taras in his private chat."""


def sample(name: str, text: str | None = None) -> Update:
    update = msgspec.json.decode((UPDATES / name).read_bytes(), type=Update, dec_hook=dec_hook)
    if text is not None:
        assert update.message is not None
        update = msgspec.structs.replace(update, message=msgspec.structs.replace(update.message, text=text))
    return update


class CountingStorage(MemoryStorage):
    """``MemoryStorage`` counting its calls by method name."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list[str] = []

    def get(self, key: str, /) -> bytes | None:
        self.calls.append("get")
        return super().get(key)

    def set(self, key: str, value: bytes, /) -> None:
        self.calls.append("set")
        super().set(key, value)

    def delete(self, key: str, /) -> None:
        self.calls.append("delete")
        super().delete(key)

    def peek(self, key: str = KEY) -> Any:
        """The stored record of ``key`` as JSON, without counting a call."""
        raw = MemoryStorage.get(self, key)
        return None if raw is None else msgspec.json.decode(raw)


class CountingAsyncStorage:
    """An ``AsyncStorage`` over a ``CountingStorage``."""

    def __init__(self) -> None:
        self.inner = CountingStorage()

    async def get(self, key: str, /) -> bytes | None:
        return self.inner.get(key)

    async def set(self, key: str, value: bytes, /) -> None:
        self.inner.set(key, value)

    async def delete(self, key: str, /) -> None:
        self.inner.delete(key)


class BlockingStorage:
    """A blocking sync storage (no ``nonblocking``): ``AsyncBot`` calls it in a worker thread."""

    def __init__(self) -> None:
        self.inner = CountingStorage()

    def get(self, key: str, /) -> bytes | None:
        return self.inner.get(key)

    def set(self, key: str, value: bytes, /) -> None:
        self.inner.set(key, value)

    def delete(self, key: str, /) -> None:
        self.inner.delete(key)


@pytest.fixture
def storage() -> CountingStorage:
    return CountingStorage()


@pytest.fixture
def bot(flavor: Flavor, storage: CountingStorage) -> Iterator[Bot | AsyncBot]:
    made = flavor.make(storage=storage)
    yield made
    flavor.close(made)


def of_kind(bot: Bot | AsyncBot, function: Callable[..., Any]) -> Callable[..., Any]:
    """``function`` as the kind ``bot`` takes, with the same signature; an awaitable result is awaited (async)."""
    if not isinstance(bot, AsyncBot):
        return function

    async def wrapper(*args: Any) -> Any:
        result = function(*args)
        return await result if inspect.isawaitable(result) else result

    wrapper.__signature__ = inspect.signature(function)  # type: ignore[attr-defined]
    wrapper.__qualname__ = function.__qualname__
    return wrapper


def on_message(bot: Bot | AsyncBot, handler: Callable[..., Any]) -> None:
    bot.on_message()(of_kind(bot, handler))


def middleware(bot: Bot | AsyncBot, function: Callable[..., Any]) -> None:
    bot.middleware(of_kind(bot, function))


def dispatch(bot: Bot | AsyncBot, update: Update) -> bool:
    if isinstance(bot, AsyncBot):
        return asyncio.run(bot._dispatch(update))
    return bot._dispatch(update)


def errors_of(bot: Bot | AsyncBot) -> list[Exception]:
    seen: list[Exception] = []
    bot.on_error(of_kind(bot, lambda error, update: seen.append(error)))
    return seen


def dialog(message: Any, ctx: Context[Any]) -> None:
    """Asks for a name, then for an age, then forgets both: the state picks the step."""
    if ctx.state is None:
        ctx.state = "ask_name"
    elif ctx.state == "ask_name":
        ctx.data["name"] = message.text
        ctx.state = "ask_age"
    elif ctx.state == "ask_age":
        ctx.data["age"] = int(message.text)
        ctx.state = "done"


# --- the session --------------------------------------------------------------------------------------------------


def test_a_two_step_dialog(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    on_message(bot, dialog)
    dispatch(bot, sample("message_private.json", "/start"))
    assert storage.peek() == {"v": 1, "state": "ask_name", "data": {}}
    dispatch(bot, sample("message_private.json", "Taras"))
    assert storage.peek() == {"v": 1, "state": "ask_age", "data": {"name": "Taras"}}
    dispatch(bot, sample("message_private.json", "33"))
    assert storage.peek() == {"v": 1, "state": "done", "data": {"name": "Taras", "age": 33}}
    assert run_state(bot) == "done"


def run_state(bot: Bot | AsyncBot) -> Any:
    value = bot.state(user_id=TARAS).get()
    return asyncio.run(value) if asyncio.iscoroutine(value) else value


@pytest.mark.parametrize("make_storage", [CountingAsyncStorage, BlockingStorage])
def test_a_dialog_on_async_bot_over_an_async_and_a_blocking_storage(make_storage: type[Any]) -> None:
    storage = make_storage()
    bot = AsyncBot(TOKEN, storage=storage)
    on_message(bot, dialog)
    dispatch(bot, sample("message_private.json", "/start"))
    dispatch(bot, sample("message_private.json", "Taras"))
    assert storage.inner.peek() == {"v": 1, "state": "ask_age", "data": {"name": "Taras"}}
    assert storage.inner.calls == ["get", "set", "get", "set"]
    asyncio.run(bot.close_client())


def test_a_handler_without_ctx_never_touches_the_storage(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    handled: list[Any] = []
    middleware(bot, lambda update, call_next: call_next())
    on_message(bot, lambda message: handled.append(message))
    dispatch(bot, sample("message_private.json"))
    assert handled and storage.calls == []


def test_a_ctx_not_used_for_state(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    """A non-blocking storage is read lazily on both bots (DEC-076): a ``ctx`` not used for state reads nothing."""
    seen: list[Any] = []
    on_message(bot, lambda message, ctx: seen.append(ctx.user.id))
    dispatch(bot, sample("message_private.json"))
    assert seen == [TARAS]
    assert storage.calls == []


@pytest.mark.parametrize("make_storage", [CountingAsyncStorage, BlockingStorage])
def test_a_ctx_not_used_for_state_on_async_bot_over_an_awaited_storage(make_storage: type[Any]) -> None:
    """An ``AsyncStorage`` or a threaded one cannot be read in a property: read once before ``ctx`` is handed over."""
    storage = make_storage()
    bot = AsyncBot(TOKEN, storage=storage)
    on_message(bot, lambda message, ctx: None)
    dispatch(bot, sample("message_private.json"))
    assert storage.inner.calls == ["get"]
    asyncio.run(bot.close_client())


class FailingStorage(CountingStorage):
    """A storage whose ``get`` fails, as a storage that lost its connection would."""

    def get(self, key: str, /) -> bytes | None:
        super().get(key)
        raise ConnectionError("storage down")


class FailingAsyncStorage(CountingAsyncStorage):
    def __init__(self) -> None:
        self.inner = FailingStorage()


@pytest.mark.parametrize(
    ("bot_class", "make_storage"),
    [(Bot, FailingStorage), (AsyncBot, FailingStorage), (AsyncBot, FailingAsyncStorage)],
)
def test_a_failed_read_reaches_the_error_handler_with_ctx(bot_class: type[Any], make_storage: type[Any]) -> None:
    storage = make_storage()
    bot = bot_class("1:A", storage=storage)
    reported: list[Any] = []

    def report(error: Exception, update: Any, ctx: Context[Any]) -> None:
        with pytest.raises((RuntimeError, ConnectionError)):
            _ = ctx.state
        reported.append((error, ctx.user.id))

    on_message(bot, lambda message, ctx: ctx.state)
    bot.on_error(of_kind(bot, report))
    dispatch(bot, sample("message_private.json"))
    ((error, user),) = reported
    assert isinstance(error, ConnectionError) and user == TARAS
    if bot_class is AsyncBot and make_storage is FailingAsyncStorage:
        assert storage.inner.calls == ["get"]  # not read again for the error handler
    if bot_class is AsyncBot:
        asyncio.run(bot.close_client())
    else:
        bot.close_client()


def test_one_read_and_one_write_per_update(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    def outer(update: Any, call_next: Any, ctx: Context[Any]) -> Any:
        ctx.data["seen"] = ctx.state
        result = call_next()
        ctx.data["after"] = True
        return result

    def handler(message: Any, ctx: Context[Any]) -> None:
        for step in ("a", "b", "c"):
            ctx.state = step
            assert ctx.state == step
        ctx.data["count"] = ctx.data.get("count", 0) + 1

    middleware(bot, outer)
    on_message(bot, handler)
    dispatch(bot, sample("message_private.json"))
    assert storage.calls == ["get", "set"]
    dispatch(bot, sample("message_private.json"))
    assert storage.calls == ["get", "set", "get", "set"]
    assert storage.peek() == {"v": 1, "state": "c", "data": {"seen": "c", "after": True, "count": 2}}


def test_nothing_is_written_when_nothing_changed(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    def handler(message: Any, ctx: Context[Any]) -> None:
        ctx.state = ctx.state  # the same value: no change
        ctx.data.update(ctx.data)

    run_state_set = bot.state(user_id=TARAS).update_data(name="Taras")
    if asyncio.iscoroutine(run_state_set):
        asyncio.run(run_state_set)
    storage.calls.clear()
    on_message(bot, handler)
    dispatch(bot, sample("message_private.json"))
    assert storage.calls == ["get"]


def test_a_session_emptied_deletes_the_key(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    def handler(message: Any, ctx: Context[Any]) -> None:
        if ctx.state is None:
            ctx.state = "step"
            ctx.data["x"] = 1
        else:
            ctx.state = ""
            ctx.data.clear()

    on_message(bot, handler)
    dispatch(bot, sample("message_private.json"))
    dispatch(bot, sample("message_private.json"))
    assert storage.calls == ["get", "set", "get", "delete"]
    assert storage.peek() is None


def test_nothing_is_written_after_a_raising_handler(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    in_error_handler: list[Any] = []

    def handler(message: Any, ctx: Context[Any]) -> None:
        ctx.state = "half_way"
        ctx.data["x"] = 1
        raise ZeroDivisionError

    on_message(bot, handler)
    bot.on_error(of_kind(bot, lambda error, update, ctx: in_error_handler.append((error, ctx.state))))
    dispatch(bot, sample("message_private.json"))
    assert [(type(error), state) for error, state in in_error_handler] == [(ZeroDivisionError, "half_way")]
    assert storage.calls == ["get"]
    assert storage.peek() is None


def test_nothing_is_written_after_a_middleware_raises_after_the_handler(
    bot: Bot | AsyncBot, storage: CountingStorage
) -> None:
    errors = errors_of(bot)

    def outer(update: Any, call_next: Any) -> Any:
        result = call_next()
        if not isinstance(bot, AsyncBot):
            raise KeyError("late")

        async def late() -> None:
            await result
            raise KeyError("late")

        return late()

    middleware(bot, outer)
    on_message(bot, lambda message, ctx: setattr(ctx, "state", "step"))
    dispatch(bot, sample("message_private.json"))
    assert [type(error) for error in errors] == [KeyError]
    assert storage.peek() is None


def test_a_middleware_setting_ctx_data_is_seen_by_the_handler(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    seen: list[Any] = []

    def outer(update: Any, call_next: Any, ctx: Context[Any]) -> Any:
        ctx.data["lang"] = "uk"
        return call_next()

    middleware(bot, outer)
    on_message(bot, lambda message, ctx: seen.append(dict(ctx.data)))
    dispatch(bot, sample("message_private.json"))
    assert seen == [{"lang": "uk"}]
    assert storage.peek() == {"v": 1, "state": None, "data": {"lang": "uk"}}


class Step(StrEnum):
    ASK = "ask"


def test_a_str_enum_state_is_stored_as_its_value(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    on_message(bot, lambda message, ctx: setattr(ctx, "state", Step.ASK))
    dispatch(bot, sample("message_private.json"))
    assert storage.peek() == {"v": 1, "state": "ask", "data": {}}


@pytest.mark.parametrize("state", [1, b"step", ["step"]])
def test_a_state_that_is_not_a_str_is_rejected(bot: Bot | AsyncBot, storage: CountingStorage, state: Any) -> None:
    errors = errors_of(bot)
    on_message(bot, lambda message, ctx: setattr(ctx, "state", state))
    dispatch(bot, sample("message_private.json"))
    assert [type(error) for error in errors] == [TypeError]
    assert "a state must be a str" in str(errors[0])
    assert storage.peek() is None


def test_data_json_cannot_carry_is_reported_and_nothing_is_written(
    bot: Bot | AsyncBot, storage: CountingStorage
) -> None:
    errors = errors_of(bot)

    def handler(message: Any, ctx: Context[Any]) -> None:
        ctx.state = "step"
        ctx.data["cart"] = ("tea",)

    on_message(bot, handler)
    dispatch(bot, sample("message_private.json"))
    assert [type(error) for error in errors] == [TypeError]
    assert "data['cart'] is a tuple" in str(errors[0])
    assert storage.calls == ["get"]


def test_the_session_and_bot_state_address_one_key(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    on_message(bot, lambda message, ctx: setattr(ctx, "state", "from_ctx"))
    dispatch(bot, sample("message_private.json"))
    assert run_state(bot) == "from_ctx"


# --- updates without state ----------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "kind"),
    [("channel_post.json", "channel_post"), ("message_anonymous_admin.json", "message")],
)
@pytest.mark.parametrize("attribute", ["state", "data"])
def test_an_update_without_a_key_has_no_state(
    bot: Bot | AsyncBot, storage: CountingStorage, name: str, kind: str, attribute: str
) -> None:
    errors = errors_of(bot)
    getattr(bot, f"on_{kind}")()(of_kind(bot, lambda payload, ctx: getattr(ctx, attribute)))
    dispatch(bot, sample(name))
    assert [type(error) for error in errors] == [RuntimeError]
    assert f"ctx.{attribute} is not available for this update ({kind})" in str(errors[0])
    assert storage.calls == []


def test_a_context_built_by_hand_has_no_state() -> None:
    ctx = Context(object(), sample("message_private.json"), None, None)  # type: ignore[type-var]
    with pytest.raises(RuntimeError, match="this Context has no state"):
        _ = ctx.state
    with pytest.raises(RuntimeError, match="this Context has no state"):
        ctx.state = "step"


# --- bot.data -----------------------------------------------------------------------------------------------------


def test_bot_data_is_shared_and_never_stored(bot: Bot | AsyncBot, storage: CountingStorage) -> None:
    assert bot.data == {} and bot.data is bot.data
    bot.data["pool"] = pool = object()  # not serializable: never stored
    seen: list[Any] = []

    def outer(update: Any, call_next: Any, ctx: Context[Any]) -> Any:
        ctx.bot.data["calls"] = ctx.bot.data.get("calls", 0) + 1
        return call_next()

    def handler(message: Any, ctx: Context[Any]) -> None:
        seen.append((ctx.bot.data["pool"], ctx.bot.data["calls"]))

    middleware(bot, outer)
    on_message(bot, handler)
    dispatch(bot, sample("message_private.json"))
    dispatch(bot, sample("message_private.json"))
    assert seen == [(pool, 1), (pool, 2)]
    assert storage.calls == []
    assert storage.peek() is None


def test_bot_data_is_per_bot_and_cannot_be_replaced(flavor: Flavor) -> None:
    first, second = flavor.make(), flavor.make()
    assert first.data is not second.data
    with pytest.raises(AttributeError):
        first.data = {}  # type: ignore[misc]
    flavor.close(first)
    flavor.close(second)


# --- the record size limit (DEC-179) --------------------------------------------------------------------------------


class SmallStorage(CountingStorage):
    """A ``CountingStorage`` taking records of at most 100 bytes."""

    def __init__(self) -> None:
        MemoryStorage.__init__(self, max_record_size=100)
        self.calls = []


def _run(value: Any) -> Any:
    return asyncio.run(value) if inspect.isawaitable(value) else value


def test_an_oversized_session_record_reaches_on_error_and_nothing_is_written(flavor: Flavor) -> None:
    storage = SmallStorage()
    bot = flavor.make(storage=storage)
    try:
        _run(bot.state(user_id=TARAS).set("step"))
        before = storage.peek()
        storage.calls.clear()
        errors = errors_of(bot)

        def handler(message: Any, ctx: Context[Any]) -> None:
            ctx.state = "next"
            ctx.data["text"] = "x" * 200

        on_message(bot, handler)
        dispatch(bot, sample("message_private.json"))
        assert [type(error) for error in errors] == [StateTooLarge]
        assert f"'{KEY}'" in str(errors[0]) and "limit of 100 bytes" in str(errors[0])
        assert storage.calls == ["get"]  # read, never written
        assert storage.peek() == before
    finally:
        flavor.close(bot)


def test_an_oversized_bot_state_write_raises_and_nothing_is_written(flavor: Flavor) -> None:
    storage = SmallStorage()
    bot = flavor.make(storage=storage)
    try:
        handle = bot.state(user_id=TARAS)
        _run(handle.update_data(lang="uk"))
        before = storage.peek()
        with pytest.raises(StateTooLarge, match="max_record_size="):
            _run(handle.update_data(text="x" * 200))
        with pytest.raises(StateTooLarge):
            _run(handle.set_data({"text": "x" * 200}))
        assert storage.peek() == before
        assert storage.calls.count("set") == 1
    finally:
        flavor.close(bot)


def test_a_storage_of_your_own_gets_the_default_limit(flavor: Flavor) -> None:
    storage = BlockingStorage()  # no max_record_size attribute
    bot = flavor.make(storage=storage)
    try:
        assert bot._max_record_size == DEFAULT_MAX_RECORD_SIZE
        handle = bot.state(user_id=TARAS)
        with pytest.raises(StateTooLarge):
            _run(handle.set_data({"text": "x" * DEFAULT_MAX_RECORD_SIZE}))
        assert "set" not in storage.inner.calls
    finally:
        flavor.close(bot)


def test_a_storage_with_no_limit_writes_any_size(flavor: Flavor) -> None:
    storage = MemoryStorage(max_record_size=None)
    bot = flavor.make(storage=storage)
    try:
        _run(bot.state(user_id=TARAS).set_data({"text": "x" * (2 * DEFAULT_MAX_RECORD_SIZE)}))
        assert len(storage.get(KEY) or b"") > 2 * DEFAULT_MAX_RECORD_SIZE
    finally:
        flavor.close(bot)


def test_an_unchanged_oversized_record_is_read_without_error_and_never_written(flavor: Flavor) -> None:
    storage = SmallStorage()
    big = {"v": 1, "state": "step", "data": {"text": "x" * 200}}  # stored before the limit (an older tgforge)
    MemoryStorage.set(storage, KEY, msgspec.json.encode(big))
    bot = flavor.make(storage=storage)
    try:
        errors = errors_of(bot)
        seen: list[Any] = []
        on_message(bot, lambda message, ctx: seen.append((ctx.state, len(ctx.data["text"]))))
        dispatch(bot, sample("message_private.json"))
        assert errors == []
        assert seen == [("step", 200)]
        assert storage.calls == ["get"]  # read, nothing written
        assert storage.peek() == big
    finally:
        flavor.close(bot)


def test_a_changed_oversized_record_is_refused(flavor: Flavor) -> None:
    storage = SmallStorage()
    big = {"v": 1, "state": "step", "data": {"text": "x" * 200}}
    MemoryStorage.set(storage, KEY, msgspec.json.encode(big))
    bot = flavor.make(storage=storage)
    try:
        errors = errors_of(bot)
        on_message(bot, lambda message, ctx: setattr(ctx, "state", "next"))
        dispatch(bot, sample("message_private.json"))
        assert [type(error) for error in errors] == [StateTooLarge]
        assert storage.calls == ["get"]
        assert storage.peek() == big
    finally:
        flavor.close(bot)
