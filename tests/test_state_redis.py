"""``RedisStorage`` / ``AsyncRedisStorage``: the conformance suite over a hand-written in-memory fake client (sync and
async, with its own clock), as ``AsyncBot`` calls them, a dialog over both bots and their own guarantees (DEC-071,
DEC-080). No Redis server, no network, no ``fakeredis``; redis-py itself is not needed either (an empty stand-in
module is imported in its place when it is missing)."""

from __future__ import annotations

import asyncio
import importlib
import importlib.util
import subprocess
import sys
import tomllib
import types
from collections.abc import Callable
from pathlib import Path
from typing import Any

import msgspec
import pytest
from conftest import BOT_ID, OTHER_BOT_ID, OTHER_TOKEN, TOKEN, Flavor
from storage_contract import CASES, Case, FakeClock, run_async_case, run_sync_case

from tgforge._generated.types import Update, dec_hook
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.state._handle import _ThreadedStorage, async_storage
from tgforge.state._storage import DEFAULT_STATE_TTL

ROOT = Path(__file__).resolve().parent.parent
UPDATES = Path(__file__).resolve().parent / "fixtures" / "updates"
TARAS = 384719265
KEY = f"{BOT_ID}:{TARAS}:{TARAS}"


def _import_redis_storages() -> types.ModuleType:
    """``tgforge.state.redis``, with an empty stand-in for redis-py while it is imported when redis-py is missing."""
    if importlib.util.find_spec("redis") is not None:
        return importlib.import_module("tgforge.state.redis")
    sys.modules["redis"] = types.ModuleType("redis")
    try:
        return importlib.import_module("tgforge.state.redis")
    finally:
        del sys.modules["redis"]


redis_storages = _import_redis_storages()
RedisStorage = redis_storages.RedisStorage
AsyncRedisStorage = redis_storages.AsyncRedisStorage


# --- the fake clients -----------------------------------------------------------------------------------------------


class FakeRedis:
    """The few commands of a sync ``redis.Redis`` the storages use, in memory, expiring keys by its own ``clock``.

    Like Redis, a key expires only once the time is strictly past its expiry (``clock() > expires``). ``read_delay``
    (seconds) is how much later than ``clock()`` a ``GET`` reaches the server (see :data:`CONTRACT_READ_DELAY`)."""

    def __init__(self, *, clock: Callable[[], float] | None = None, read_delay: float = 0.0) -> None:
        self.clock = clock if clock is not None else FakeClock()
        self.read_delay = read_delay
        self.keys: dict[str, tuple[bytes, float | None]] = {}  # name -> (value, expiry time or None)
        self.calls: list[tuple[Any, ...]] = []

    def get(self, name: str) -> bytes | None:
        self.calls.append(("get", name))
        entry = self.keys.get(name)
        if entry is None:
            return None
        value, expires = entry
        if expires is not None and self.clock() + self.read_delay > expires:
            del self.keys[name]
            return None
        return value

    def set(self, name: str, value: bytes, ex: int | None = None, px: int | None = None) -> bool:
        self.calls.append(("set", name, value, {"ex": ex, "px": px}))
        assert isinstance(value, bytes)
        assert ex is None or px is None
        expires = None
        if ex is not None:
            expires = self.clock() + ex
        elif px is not None:
            assert isinstance(px, int) and px > 0
            expires = self.clock() + px / 1000
        self.keys[name] = (value, expires)
        return True

    def delete(self, *names: str) -> int:
        self.calls.append(("delete", *names))
        return sum(self.keys.pop(name, None) is not None for name in names)

    def execute_command(self, *args: Any, **options: Any) -> Any:
        raise NotImplementedError("the storages call get / set / delete only")


class AsyncFakeRedis:
    """The same commands, awaited, like ``redis.asyncio.Redis`` (over one :class:`FakeRedis`)."""

    def __init__(self, *, clock: Callable[[], float] | None = None, read_delay: float = 0.0) -> None:
        self.sync = FakeRedis(clock=clock, read_delay=read_delay)

    @property
    def calls(self) -> list[tuple[Any, ...]]:
        return self.sync.calls

    async def get(self, name: str) -> bytes | None:
        return self.sync.get(name)

    async def set(self, name: str, value: bytes, ex: int | None = None, px: int | None = None) -> bool:
        return self.sync.set(name, value, ex=ex, px=px)

    async def delete(self, *names: str) -> int:
        return self.sync.delete(*names)

    async def execute_command(self, *args: Any, **options: Any) -> Any:
        raise NotImplementedError("the storages call get / set / delete only")


# --- the conformance suite ------------------------------------------------------------------------------------------


CONTRACT_READ_DELAY = 0.001
"""The suite's reads reach the fake server one millisecond (Redis's expiry resolution) after the suite's instant.

The suite expects a key gone at exactly ``ttl`` after its write (``ttl_expires``), as the storages that measure time
themselves do (``>=``); Redis expires a key only once the time is strictly past its expiry, so a real server drops it
within the next millisecond. The fake stays faithful to Redis (``>``), and a read one tick later bridges the two."""


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_redis_storage_contract(case: Case) -> None:
    run_sync_case(
        case,
        lambda *, clock, **options: RedisStorage(FakeRedis(clock=clock, read_delay=CONTRACT_READ_DELAY), **options),
    )


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_async_redis_storage_contract(case: Case) -> None:
    def make(*, clock: Callable[[], float], **options: Any) -> Any:
        return AsyncRedisStorage(AsyncFakeRedis(clock=clock, read_delay=CONTRACT_READ_DELAY), **options)

    run_async_case(case, make)


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_redis_storage_contract_on_async_bot(case: Case) -> None:
    def make(*, clock: Callable[[], float], **options: Any) -> Any:
        adapted = async_storage(RedisStorage(FakeRedis(clock=clock, read_delay=CONTRACT_READ_DELAY), **options))
        assert isinstance(adapted, _ThreadedStorage)  # a blocking storage: called through asyncio.to_thread
        return adapted

    run_async_case(case, make)


# --- expiry and prefix ----------------------------------------------------------------------------------------------


def _sets(client: FakeRedis | AsyncFakeRedis) -> list[tuple[Any, ...]]:
    return [call for call in client.calls if call[0] == "set"]


@pytest.mark.parametrize(
    ("ttl", "px"), [(60, 60_000), (0.5, 500), (1.0005, 1001), (0.0001, 1), (7 * 24 * 3600, 604_800_000)]
)
def test_px_is_sent_for_a_ttl_rounded_up(ttl: float, px: int) -> None:
    sync_client = FakeRedis()
    RedisStorage(sync_client, ttl=ttl).set(KEY, b"x")
    async_client = AsyncFakeRedis()
    asyncio.run(AsyncRedisStorage(async_client, ttl=ttl).set(KEY, b"x"))
    for client in (sync_client, async_client):
        assert _sets(client) == [("set", f"tgforge:{KEY}", b"x", {"ex": None, "px": px})]


def test_a_default_write_expires_in_30_days() -> None:
    sync_client = FakeRedis()
    RedisStorage(sync_client).set(KEY, b"x")
    async_client = AsyncFakeRedis()
    asyncio.run(AsyncRedisStorage(async_client).set(KEY, b"x"))
    for client in (sync_client, async_client):
        assert _sets(client) == [("set", f"tgforge:{KEY}", b"x", {"ex": None, "px": 2_592_000_000})]


def test_no_expiry_argument_with_ttl_none() -> None:
    sync_client = FakeRedis()
    RedisStorage(sync_client, ttl=None).set(KEY, b"x")
    async_client = AsyncFakeRedis()
    asyncio.run(AsyncRedisStorage(async_client, ttl=None).set(KEY, b"x"))
    for client in (sync_client, async_client):
        assert _sets(client) == [("set", f"tgforge:{KEY}", b"x", {"ex": None, "px": None})]


def test_a_fractional_ttl_expires_on_time() -> None:
    clock = FakeClock()
    storage = RedisStorage(FakeRedis(clock=clock), ttl=1.5)
    storage.set(KEY, b"x")
    clock.advance(1.499)
    assert storage.get(KEY) == b"x"
    clock.advance(0.002)  # strictly past the expiry, as Redis requires
    assert storage.get(KEY) is None


@pytest.mark.parametrize("storage_class", [RedisStorage, AsyncRedisStorage])
def test_a_ttl_redis_cannot_take_is_rejected(storage_class: type[Any]) -> None:
    client = AsyncFakeRedis() if storage_class is AsyncRedisStorage else FakeRedis()
    largest = 2**62 / 1000
    assert storage_class(client, ttl=largest).ttl == largest
    for bad in (9.3e15, 1e300, 2**63):
        with pytest.raises(ValueError, match="ttl is too large for Redis"):
            storage_class(client, ttl=bad)


@pytest.mark.parametrize(("prefix", "stored"), [(None, f"tgforge:{KEY}"), ("bot1:", f"bot1:{KEY}"), ("", KEY)])
def test_stored_keys_carry_the_prefix(prefix: str | None, stored: str) -> None:
    options = {} if prefix is None else {"prefix": prefix}
    sync_client = FakeRedis()
    storage = RedisStorage(sync_client, **options)
    storage.set(KEY, b"x")
    assert list(sync_client.keys) == [stored]
    assert storage.get(KEY) == b"x"
    storage.delete(KEY)
    assert sync_client.keys == {}
    assert [call[1] for call in sync_client.calls] == [stored, stored, stored]

    async_client = AsyncFakeRedis()
    async_redis = AsyncRedisStorage(async_client, **options)

    async def main() -> None:
        await async_redis.set(KEY, b"x")
        assert list(async_client.sync.keys) == [stored]
        assert await async_redis.get(KEY) == b"x"
        await async_redis.delete(KEY)
        assert async_client.sync.keys == {}

    asyncio.run(main())
    assert [call[1] for call in async_client.calls] == [stored, stored, stored]


def test_two_prefixes_on_one_client_are_isolated() -> None:
    client = FakeRedis()
    one, two = RedisStorage(client, prefix="one:"), RedisStorage(client, prefix="two:")
    one.set(KEY, b"1")
    two.set(KEY, b"2")
    assert (one.get(KEY), two.get(KEY)) == (b"1", b"2")
    one.delete(KEY)
    assert (one.get(KEY), two.get(KEY)) == (None, b"2")


@pytest.mark.parametrize("prefix", [None, b"tgforge:", 1])
@pytest.mark.parametrize("storage_class", [RedisStorage, AsyncRedisStorage])
def test_a_prefix_that_is_not_a_str_is_rejected(storage_class: type[Any], prefix: Any) -> None:
    client = AsyncFakeRedis() if storage_class is AsyncRedisStorage else FakeRedis()
    with pytest.raises(TypeError, match="prefix must be str"):
        storage_class(client, prefix=prefix)


# --- client types ---------------------------------------------------------------------------------------------------


def test_the_wrong_client_type_is_rejected() -> None:
    with pytest.raises(TypeError, match=r"RedisStorage takes a sync redis client .*AsyncFakeRedis is an async one"):
        RedisStorage(AsyncFakeRedis())
    with pytest.raises(TypeError, match=r"AsyncRedisStorage takes an async redis client .*FakeRedis is a sync one"):
        AsyncRedisStorage(FakeRedis())


@pytest.mark.parametrize("storage_class", [RedisStorage, AsyncRedisStorage])
@pytest.mark.parametrize("client", [object(), {}, MemoryError(), "redis://localhost"], ids=repr)
def test_an_object_that_is_not_a_client_is_rejected(storage_class: type[Any], client: Any) -> None:
    with pytest.raises(TypeError, match="takes a redis-py client, and .* has no (get, )?set, delete, execute_command"):
        storage_class(client)


class DecodingFakeRedis(FakeRedis):
    """A client made with ``decode_responses=True``: it answers ``str``."""

    def get_connection_kwargs(self) -> dict[str, Any]:
        return {"decode_responses": True}

    def get(self, name: str) -> Any:
        value = super().get(name)
        return None if value is None else value.decode()


class PlainFakeRedis(FakeRedis):
    def get_connection_kwargs(self) -> dict[str, Any]:
        return {"decode_responses": False}


def test_a_decoding_client_is_rejected() -> None:
    with pytest.raises(TypeError, match="returns bytes: create it without decode_responses=True"):
        RedisStorage(DecodingFakeRedis())
    assert RedisStorage(PlainFakeRedis()) is not None


def test_a_text_reply_is_rejected_at_read() -> None:
    client = FakeRedis()
    storage = RedisStorage(client)
    client.keys[f"tgforge:{KEY}"] = ("text", None)  # type: ignore[assignment]
    with pytest.raises(TypeError, match="returned str, not bytes"):
        storage.get(KEY)


def test_the_dev_group_carries_redis_py() -> None:
    """The client test below runs, not skips, in the dev group (DEC-193): it includes the project's redis extra."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "tgforge[redis]" in project["dependency-groups"]["dev"]


def test_real_redis_py_clients_are_told_apart() -> None:
    redis = pytest.importorskip("redis")  # a narrower environment than the dev group may lack it
    redis_asyncio = importlib.import_module("redis.asyncio")
    sync_client, async_client = redis.Redis(), redis_asyncio.Redis()  # nothing is connected at construction
    assert RedisStorage(sync_client).ttl == DEFAULT_STATE_TTL  # 30 days when not given
    assert AsyncRedisStorage(async_client).ttl == DEFAULT_STATE_TTL
    with pytest.raises(TypeError, match="redis.asyncio.client.Redis is an async one"):
        RedisStorage(async_client)
    with pytest.raises(TypeError, match="redis.client.Redis is a sync one"):
        AsyncRedisStorage(sync_client)
    with pytest.raises(TypeError, match="decode_responses"):
        RedisStorage(redis.Redis(decode_responses=True))


# --- the bots -------------------------------------------------------------------------------------------------------


def test_redis_storage_is_a_blocking_sync_storage() -> None:
    assert RedisStorage.nonblocking is False
    assert isinstance(async_storage(RedisStorage(FakeRedis())), _ThreadedStorage)


def test_bot_rejects_the_async_redis_storage() -> None:
    with pytest.raises(TypeError, match="Bot takes a sync storage, and AsyncRedisStorage is an AsyncStorage"):
        Bot("1:x", storage=AsyncRedisStorage(AsyncFakeRedis()))


def test_async_bot_calls_the_async_redis_storage_directly() -> None:
    storage = AsyncRedisStorage(AsyncFakeRedis())
    assert async_storage(storage) is storage


def sample(text: str) -> Update:
    update = msgspec.json.decode((UPDATES / "message_private.json").read_bytes(), type=Update, dec_hook=dec_hook)
    assert update.message is not None
    return msgspec.structs.replace(update, message=msgspec.structs.replace(update.message, text=text))


def dialog(message: Any, ctx: Context[Any]) -> None:
    if ctx.state is None:
        ctx.state = "ask_name"
    elif ctx.state == "ask_name":
        ctx.data["name"] = message.text
        ctx.state = "done"


async def async_dialog(message: Any, ctx: Context[Any]) -> None:
    dialog(message, ctx)


def run_dialog(bot: Bot | AsyncBot) -> None:
    if isinstance(bot, AsyncBot):
        bot.on_message()(async_dialog)
        for text in ("/start", "Taras"):
            asyncio.run(bot._dispatch(sample(text)))
        asyncio.run(bot.close_client())
    else:
        bot.on_message()(dialog)
        for text in ("/start", "Taras"):
            bot._dispatch(sample(text))
        bot.close_client()


def test_a_dialog_over_the_redis_storage(flavor: Flavor) -> None:
    client = FakeRedis()
    run_dialog(flavor.make(storage=RedisStorage(client, prefix="dialog:")))
    assert list(client.keys) == [f"dialog:{KEY}"]
    raw, expires = client.keys[f"dialog:{KEY}"]
    assert expires == client.clock() + 30 * 24 * 3600  # expiry on by default (DEC-179)
    assert msgspec.json.decode(raw) == {"v": 1, "state": "done", "data": {"name": "Taras"}}


def test_a_dialog_over_the_async_redis_storage() -> None:
    client = AsyncFakeRedis()
    run_dialog(AsyncBot(TOKEN, storage=AsyncRedisStorage(client, ttl=3600)))
    raw, expires = client.sync.keys[f"tgforge:{KEY}"]
    assert expires is not None
    assert msgspec.json.decode(raw) == {"v": 1, "state": "done", "data": {"name": "Taras"}}


def test_two_bots_on_one_redis_never_see_each_others_state(flavor: Flavor) -> None:
    client = FakeRedis()
    run_dialog(flavor.make(storage=RedisStorage(client)))
    other = flavor.bot_class(OTHER_TOKEN, storage=RedisStorage(client))
    assert _run(other.state(user_id=TARAS).get()) is None
    other.on_message()(async_dialog if isinstance(other, AsyncBot) else dialog)
    _dispatch(other, sample("/start"))
    flavor.close(other)
    states = {name: msgspec.json.decode(raw)["state"] for name, (raw, _) in client.keys.items()}
    assert states == {
        f"tgforge:{BOT_ID}:{TARAS}:{TARAS}": "done",
        f"tgforge:{OTHER_BOT_ID}:{TARAS}:{TARAS}": "ask_name",
    }


def test_two_async_bots_on_one_async_redis_never_see_each_others_state() -> None:
    client = AsyncFakeRedis()
    run_dialog(AsyncBot(TOKEN, storage=AsyncRedisStorage(client, prefix="shop:")))
    other = AsyncBot(OTHER_TOKEN, storage=AsyncRedisStorage(client, prefix="shop:"))
    assert asyncio.run(other.state(user_id=TARAS).get()) is None
    other.on_message()(async_dialog)
    asyncio.run(other._dispatch(sample("/start")))
    asyncio.run(other.close_client())
    states = {name: msgspec.json.decode(raw)["state"] for name, (raw, _) in client.sync.keys.items()}
    assert states == {f"shop:{BOT_ID}:{TARAS}:{TARAS}": "done", f"shop:{OTHER_BOT_ID}:{TARAS}:{TARAS}": "ask_name"}


@pytest.mark.parametrize(
    ("storage_options", "bot_options", "px"),
    [
        ({}, {}, 2_592_000_000),  # the default: 30 days
        ({}, {"state_ttl": 3600}, 3_600_000),  # the bot's state_ttl
        ({}, {"state_ttl": None}, None),  # a plain SET
        ({"ttl": 60}, {"state_ttl": 3600}, 60_000),  # the storage's own ttl wins
        ({"prefix": "shop:"}, {"state_ttl": 3600}, 3_600_000),
    ],
)
def test_a_bot_s_write_carries_its_bot_id_and_its_state_ttl(
    flavor: Flavor, storage_options: dict[str, Any], bot_options: dict[str, Any], px: int | None
) -> None:
    client = FakeRedis()
    bot = flavor.make(storage=RedisStorage(client, **storage_options), **bot_options)
    try:
        _run(bot.state(user_id=TARAS).set("step"))
    finally:
        flavor.close(bot)
    prefix = storage_options.get("prefix", "tgforge:")
    assert [call[1] for call in _sets(client)] == [f"{prefix}{BOT_ID}:{TARAS}:{TARAS}"]
    assert _sets(client)[0][3] == {"ex": None, "px": px}


def test_an_async_bot_s_write_to_the_async_storage_carries_its_state_ttl() -> None:
    client = AsyncFakeRedis()
    bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(client), state_ttl=3600)
    asyncio.run(bot.state(user_id=TARAS).set("step"))
    asyncio.run(bot.close_client())
    assert _sets(client) == [("set", f"tgforge:{KEY}", _sets(client)[0][2], {"ex": None, "px": 3_600_000})]


def test_a_bot_s_state_ttl_redis_cannot_take_is_refused_and_nothing_changes() -> None:
    storage = RedisStorage(FakeRedis())
    with pytest.raises(ValueError, match="ttl is too large for Redis"):
        Bot(TOKEN, storage=storage, state_ttl=1e300)
    assert storage.ttl == 2_592_000.0
    storage.set(KEY, b"x")
    assert _sets(storage._client)[-1][3] == {"ex": None, "px": 2_592_000_000}


def _run(value: Any) -> Any:
    return asyncio.run(value) if asyncio.iscoroutine(value) else value


def _dispatch(bot: Bot | AsyncBot, update: Update) -> None:
    _run(bot._dispatch(update))


# --- options, import, packaging -------------------------------------------------------------------------------------


@pytest.mark.parametrize("storage_class", [RedisStorage, AsyncRedisStorage])
def test_options_are_keyword_only_and_shown(storage_class: type[Any]) -> None:
    client = AsyncFakeRedis() if storage_class is AsyncRedisStorage else FakeRedis()
    name = storage_class.__name__
    with pytest.raises(TypeError):
        storage_class(client, "p:")
    with pytest.raises(TypeError):
        storage_class(client, prefix="p:", ttl=None, clock=FakeClock())  # the client keeps the time, not the storage
    storage = storage_class(client)
    assert (storage.prefix, storage.ttl, storage.max_record_size) == ("tgforge:", 30 * 24 * 3600, 1_048_576)
    storage = storage_class(client, prefix="p:", ttl=30, max_record_size=None)
    assert (storage.prefix, storage.ttl, storage.max_record_size) == ("p:", 30.0, None)
    client_name = f"{type(client).__module__}.{type(client).__qualname__}"
    assert repr(storage) == f"{name}(<{client_name}>, prefix='p:', ttl=30.0, max_record_size=None)"


def test_key_and_value_types_checked() -> None:
    storage = RedisStorage(FakeRedis())
    with pytest.raises(TypeError, match="key must be str"):
        storage.get(1)
    with pytest.raises(TypeError, match="record must be bytes"):
        storage.set(KEY, "text")
    async_redis = AsyncRedisStorage(AsyncFakeRedis())
    with pytest.raises(TypeError, match="key must be str"):
        asyncio.run(async_redis.delete(b"1:1"))
    with pytest.raises(TypeError, match="record must be bytes"):
        asyncio.run(async_redis.set(KEY, bytearray(b"x")))


def test_the_import_hint_with_the_library_hidden(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "redis", None)  # import redis -> ImportError
    monkeypatch.delitem(sys.modules, "tgforge.state.redis")
    with pytest.raises(ImportError, match=r'pip install "tgforge\[redis\]"') as error:
        importlib.import_module("tgforge.state.redis")
    assert isinstance(error.value.__cause__, ImportError)


def test_tgforge_and_tgforge_state_import_without_redis() -> None:
    code = (
        "import sys; sys.modules['redis'] = None; "
        "import tgforge, tgforge.state, tgforge.bot; "
        "assert 'tgforge.state.redis' not in sys.modules; "
        "tgforge.Bot('1:x').close_client(); print('ok')"
    )
    result = subprocess.run(  # noqa: S603 (a fixed command)
        [sys.executable, "-c", code], capture_output=True, text=True, check=False, cwd=ROOT, timeout=60
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"


def test_runtime_dependencies_unchanged_and_redis_is_an_extra() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["dependencies"] == ["httpx>=0.27", "msgspec>=0.19"]
    assert project["optional-dependencies"] == {"redis": ["redis>=5"]}


def test_a_bot_that_fails_to_build_leaves_the_redis_storage_unchanged(flavor: Flavor) -> None:
    client = FakeRedis()
    storage = RedisStorage(client)
    with pytest.raises(ValueError):
        flavor.bot_class("not-a-token", storage=storage, state_ttl=60)
    assert (storage.ttl, storage._px, dict(storage._from_bot)) == (2_592_000.0, 2_592_000_000, {})
    bot = flavor.make(storage=storage, state_ttl=120)
    try:
        _run(bot.state(user_id=TARAS).set("step"))
    finally:
        flavor.close(bot)
    assert _sets(client)[-1][3] == {"ex": None, "px": 120_000}
