"""``SqliteStorage``: the conformance suite (directly and as ``AsyncBot`` calls it), a restart, a dialog over both
bots, concurrent writers and its own guarantees (DEC-071, DEC-079). Databases are files under ``tmp_path``."""

from __future__ import annotations

import asyncio
import itertools
import sqlite3
import threading
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import msgspec
import pytest
from conftest import BOT_ID, OTHER_BOT_ID, OTHER_TOKEN, Flavor
from storage_contract import CASES, Case, FakeClock, run_async_case, run_sync_case

from tgforge._generated.types import Update, dec_hook
from tgforge.bot import AsyncBot, Bot
from tgforge.context import Context
from tgforge.state import SqliteStorage, Storage
from tgforge.state._handle import _ThreadedStorage, async_storage

ROOT = Path(__file__).resolve().parent.parent
UPDATES = Path(__file__).resolve().parent / "fixtures" / "updates"
TARAS = 384719265
KEY = f"{BOT_ID}:{TARAS}:{TARAS}"


def files(tmp_path: Path) -> Callable[[], Path]:
    """A new database file name under ``tmp_path`` on each call."""
    counter = itertools.count()
    return lambda: tmp_path / f"state-{next(counter)}.db"


# --- the conformance suite ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_sqlite_storage_contract(case: Case, tmp_path: Path) -> None:
    new_file = files(tmp_path)
    run_sync_case(case, lambda *, clock, **options: SqliteStorage(new_file(), clock=clock, **options))


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_sqlite_storage_contract_in_memory(case: Case) -> None:
    run_sync_case(case, lambda *, clock, **options: SqliteStorage(":memory:", clock=clock, **options))


class AsAsyncBotCallsIt:
    """A ``SqliteStorage`` adapted the way ``AsyncBot`` adapts its ``storage=`` (DEC-071): through a worker thread."""

    def __init__(self, path: Path, *, clock: Callable[[], float], **options: Any) -> None:
        self.sqlite = SqliteStorage(path, clock=clock, **options)
        self.adapted = async_storage(self.sqlite)
        assert isinstance(self.adapted, _ThreadedStorage)

    async def get(self, key: str, /) -> bytes | None:
        return await self.adapted.get(key)

    async def set(self, key: str, value: bytes, /) -> None:
        await self.adapted.set(key, value)

    async def delete(self, key: str, /) -> None:
        await self.adapted.delete(key)

    def close(self) -> None:
        self.sqlite.close()


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_sqlite_storage_contract_on_async_bot(case: Case, tmp_path: Path) -> None:
    new_file = files(tmp_path)
    run_async_case(case, lambda *, clock, **options: AsAsyncBotCallsIt(new_file(), clock=clock, **options))


# --- restart, dialog, threads ---------------------------------------------------------------------------------------


def test_a_restart_sees_the_first_storages_records(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    clock = FakeClock()
    with SqliteStorage(path, ttl=60, clock=clock) as first:
        first.set("1:1", b"kept")
        first.set("1:2", b"short")
    clock.advance(30)
    with SqliteStorage(path, ttl=60, clock=clock) as second:
        assert second.get("1:1") == b"kept"
        second.set("1:1", b"rewritten")  # restarts its countdown
        clock.advance(30)
        assert second.get("1:2") is None  # the expiry time was stored with the row
        assert second.get("1:1") == b"rewritten"
    with SqliteStorage(path, clock=clock) as third:  # the stored expiry holds whatever ttl the reader has
        assert third.get("1:1") == b"rewritten"


def test_two_open_storages_on_one_file_see_each_others_writes(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    with SqliteStorage(path) as one, SqliteStorage(path) as two:
        one.set("1:1", b"a")
        assert two.get("1:1") == b"a"
        two.delete("1:1")
        assert one.get("1:1") is None


def sample(text: str) -> Update:
    update = msgspec.json.decode((UPDATES / "message_private.json").read_bytes(), type=Update, dec_hook=dec_hook)
    assert update.message is not None
    return msgspec.structs.replace(update, message=msgspec.structs.replace(update.message, text=text))


def make_dialog_bot(flavor: Flavor, storage: SqliteStorage) -> Bot | AsyncBot:
    def dialog(message: Any, ctx: Context[Any]) -> None:
        if ctx.state is None:
            ctx.state = "ask_name"
        elif ctx.state == "ask_name":
            ctx.data["name"] = message.text
            ctx.state = "ask_age"
        elif ctx.state == "ask_age":
            ctx.data["age"] = int(message.text)
            ctx.state = "done"

    bot = flavor.make(storage=storage)
    if isinstance(bot, AsyncBot):

        async def async_dialog(message: Any, ctx: Context[Any]) -> None:
            dialog(message, ctx)

        bot.on_message()(async_dialog)
    else:
        bot.on_message()(dialog)
    return bot


def dispatch(bot: Bot | AsyncBot, update: Update) -> None:
    if isinstance(bot, AsyncBot):
        asyncio.run(bot._dispatch(update))
    else:
        bot._dispatch(update)


def test_a_dialog_survives_a_new_bot_on_the_same_file(flavor: Flavor, tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    with SqliteStorage(path) as storage:
        bot = make_dialog_bot(flavor, storage)
        dispatch(bot, sample("/start"))
        dispatch(bot, sample("Taras"))
        flavor.close(bot)
    with SqliteStorage(path) as storage:
        bot = make_dialog_bot(flavor, storage)
        dispatch(bot, sample("33"))
        state = bot.state(user_id=TARAS)
        if isinstance(bot, AsyncBot):
            assert asyncio.run(state.get()) == "done"  # type: ignore[arg-type]
            assert asyncio.run(state.get_data()) == {"name": "Taras", "age": 33}  # type: ignore[arg-type]
        else:
            assert state.get() == "done"
            assert state.get_data() == {"name": "Taras", "age": 33}
        flavor.close(bot)
        raw = storage.get(KEY)
    assert raw is not None
    assert msgspec.json.decode(raw) == {"v": 1, "state": "done", "data": {"name": "Taras", "age": 33}}


def test_two_bots_on_one_file_never_see_each_others_state(flavor: Flavor, tmp_path: Path) -> None:
    path = tmp_path / "shared.db"
    with SqliteStorage(path) as first_storage, SqliteStorage(path) as second_storage:
        first = make_dialog_bot(flavor, first_storage)
        second = flavor.bot_class(OTHER_TOKEN, storage=second_storage)
        second.on_message()(_second_handler(second))
        for text in ("/start", "Taras", "33"):
            dispatch(first, sample(text))
        assert _value(second.state(user_id=TARAS).get()) is None  # the first bot's dialog is not the second's
        dispatch(second, sample("/start"))
        assert _value(first.state(user_id=TARAS).get()) == "done"
        assert _value(second.state(user_id=TARAS).get()) == "second:/start"
        flavor.close(first)
        flavor.close(second)
    assert sorted(row[0] for row in rows(path)) == [f"{BOT_ID}:{TARAS}:{TARAS}", f"{OTHER_BOT_ID}:{TARAS}:{TARAS}"]


def _second_handler(bot: Bot | AsyncBot) -> Callable[..., Any]:
    def handle(message: Any, ctx: Context[Any]) -> None:
        assert ctx.state is None and ctx.data == {}
        ctx.state = f"second:{message.text}"

    if isinstance(bot, AsyncBot):

        async def async_handle(message: Any, ctx: Context[Any]) -> None:
            handle(message, ctx)

        return async_handle
    return handle


def _value(value: Any) -> Any:
    return asyncio.run(value) if asyncio.iscoroutine(value) else value


def test_concurrent_writers_from_threads(tmp_path: Path) -> None:
    storage = SqliteStorage(tmp_path / "bot.db", ttl=60)
    barrier = threading.Barrier(8)
    failures: list[BaseException] = []

    def writer(worker: int) -> None:
        try:
            barrier.wait()
            for index in range(100):
                key = f"{worker}:{index}"
                storage.set(key, key.encode())
                assert storage.get(key) == key.encode()
                if index % 2:
                    storage.delete(key)
        except BaseException as error:  # reported by the main thread
            failures.append(error)

    threads = [threading.Thread(target=writer, args=(worker,)) for worker in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert failures == []
    with storage:
        for worker in range(8):
            for index in range(100):
                key = f"{worker}:{index}"
                assert storage.get(key) == (None if index % 2 else key.encode())


def test_runtime_dependencies_unchanged() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["dependencies"] == ["httpx>=0.27", "msgspec>=0.19"]


# --- its own guarantees ---------------------------------------------------------------------------------------------


def rows(path: Path) -> list[tuple[Any, ...]]:
    with sqlite3.connect(path) as connection:
        result = connection.execute("SELECT key, value, expires FROM tgforge_state ORDER BY key").fetchall()
    connection.close()
    return result


def test_a_blocking_sync_storage() -> None:
    storage: Storage = SqliteStorage(":memory:")  # structurally a Storage (checked by type checkers)
    assert SqliteStorage.nonblocking is False
    assert isinstance(async_storage(storage), _ThreadedStorage)


def test_options_are_keyword_only_and_shown(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        SqliteStorage(":memory:", 60)  # type: ignore[misc]
    with pytest.raises(TypeError):
        SqliteStorage(":memory:", 60, 1024)  # type: ignore[misc]
    assert SqliteStorage(":memory:").ttl == 30 * 24 * 3600
    assert SqliteStorage(":memory:", ttl=None).ttl is None
    assert SqliteStorage(":memory:", ttl=30).ttl == 30.0
    assert repr(SqliteStorage(":memory:", ttl=30)) == "SqliteStorage(':memory:', ttl=30.0, max_record_size=1048576)"
    path = tmp_path / "bot.db"
    assert repr(SqliteStorage(path, ttl=None, max_record_size=2048)) == (
        f"SqliteStorage({str(path)!r}, ttl=None, max_record_size=2048)"
    )
    assert repr(SqliteStorage(path)) == f"SqliteStorage({str(path)!r}, ttl=2592000.0, max_record_size=1048576)"


def test_path_types(tmp_path: Path) -> None:
    with (
        SqliteStorage(str(tmp_path / "a.db"), ttl=None) as by_str,
        SqliteStorage(tmp_path / "b.db", ttl=None) as by_path,
    ):
        by_str.set("1:1", b"x")
        by_path.set("1:1", b"y")
    assert rows(tmp_path / "a.db") == [("1:1", b"x", None)]
    assert rows(tmp_path / "b.db") == [("1:1", b"y", None)]
    for bad in (b"bot.db", 1, None):
        with pytest.raises(TypeError, match="path must be"):
            SqliteStorage(bad)  # type: ignore[arg-type]


def test_nothing_is_opened_before_the_first_use(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    storage = SqliteStorage(path)
    assert not path.exists()
    assert storage.get("1:1") is None
    assert path.exists()
    storage.close()
    with sqlite3.connect(path) as connection:
        columns = [row[1:3] for row in connection.execute("PRAGMA table_info(tgforge_state)")]
    connection.close()
    assert columns == [("key", "TEXT"), ("value", "BLOB"), ("expires", "REAL")]


def test_the_applications_own_tables_are_left_alone(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, item TEXT)")
        connection.execute("INSERT INTO orders (item) VALUES ('tea')")
    connection.close()
    with SqliteStorage(path, ttl=None) as storage:
        storage.set("1:1", b"x")
    with sqlite3.connect(path) as connection:
        assert connection.execute("SELECT item FROM orders").fetchall() == [("tea",)]
    connection.close()
    assert rows(path) == [("1:1", b"x", None)]


def test_a_table_of_another_shape_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE tgforge_state (key TEXT PRIMARY KEY, data TEXT)")
    connection.close()
    storage = SqliteStorage(path)
    with pytest.raises(RuntimeError, match="another tgforge version"):
        storage.get("1:1")
    with pytest.raises(RuntimeError, match="another tgforge version"):  # nothing half-open is kept
        storage.set("1:1", b"x")
    storage.close()


def test_expired_rows_are_removed_on_write(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    clock = FakeClock(start=100.0)
    with SqliteStorage(path, ttl=10, clock=clock) as storage:
        storage.set("1:1", b"old")
        storage.set("1:2", b"old")
        clock.advance(10)
        assert storage.get("1:1") is None  # ignored on read ...
        assert [row[0] for row in rows(path)] == ["1:1", "1:2"]  # ... but still stored
        storage.set("1:3", b"new")
        assert rows(path) == [("1:3", b"new", 120.0)]
        clock.advance(10)
        storage.delete("missing")  # a delete is a write too
        assert rows(path) == []


def test_close_and_context_manager(tmp_path: Path) -> None:
    storage = SqliteStorage(tmp_path / "bot.db")
    with storage as entered:
        assert entered is storage
        storage.set("1:1", b"x")
    for use in (lambda: storage.get("1:1"), lambda: storage.set("1:1", b"y"), lambda: storage.delete("1:1")):
        with pytest.raises(RuntimeError, match="is closed"):
            use()
    storage.close()  # closing twice does nothing
    never_opened = SqliteStorage(tmp_path / "never.db")
    never_opened.close()
    with pytest.raises(RuntimeError, match="is closed"):
        never_opened.get("1:1")
    assert not (tmp_path / "never.db").exists()


def test_key_and_value_types_checked() -> None:
    with SqliteStorage(":memory:") as storage:
        with pytest.raises(TypeError, match="key must be str"):
            storage.get(1)  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="key must be str"):
            storage.delete(b"1:1")  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="record must be bytes"):
            storage.set("1:1", "text")  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="record must be bytes"):
            storage.set("1:1", bytearray(b"x"))  # type: ignore[arg-type]


def test_a_write_and_its_sweep_are_one_transaction(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    clock = FakeClock()
    with SqliteStorage(path, ttl=10, clock=clock) as storage:
        storage.set("1:1", b"kept")
        storage.set("9:9", b"expiring")
        with sqlite3.connect(path) as connection:  # the sweep of "9:9" will fail
            connection.execute(
                "CREATE TRIGGER no_sweep BEFORE DELETE ON tgforge_state WHEN old.key = '9:9' "
                "BEGIN SELECT RAISE(ABORT, 'sweep refused'); END"
            )
        connection.close()
        clock.advance(10)
        with pytest.raises(sqlite3.IntegrityError, match="sweep refused"):
            storage.set("1:1", b"lost")
        assert rows(path)[0] == ("1:1", b"kept", 1010.0)  # the replace was rolled back with the sweep


def test_a_failed_commit_leaves_no_transaction_open(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    with SqliteStorage(path, ttl=None) as storage:
        storage.set("1:1", b"before")
        storage._connect().execute("PRAGMA busy_timeout = 50")
        reader = sqlite3.connect(path, isolation_level=None)
        reader.execute("BEGIN")
        assert reader.execute("SELECT value FROM tgforge_state").fetchall() == [(b"before",)]  # holds a read lock
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            storage.set("1:1", b"blocked")  # COMMIT cannot get the exclusive lock
        assert not storage._connect().in_transaction
        reader.execute("COMMIT")
        reader.close()
        assert storage.get("1:1") == b"before"  # the failed write was rolled back
        storage.set("1:1", b"after")
        storage.delete("1:2")
        assert storage.get("1:1") == b"after"
    assert rows(path) == [("1:1", b"after", None)]


def test_an_error_sqlite_rolled_back_itself_is_raised_unchanged(tmp_path: Path) -> None:
    path = tmp_path / "bot.db"
    with SqliteStorage(path) as storage:
        storage.set("1:1", b"kept")
        with sqlite3.connect(path) as connection:  # RAISE(ROLLBACK) ends the transaction inside SQLite
            connection.execute(
                "CREATE TRIGGER refuse BEFORE INSERT ON tgforge_state WHEN new.key = '9:9' "
                "BEGIN SELECT RAISE(ROLLBACK, 'insert refused'); END"
            )
        connection.close()
        with pytest.raises(sqlite3.IntegrityError, match="insert refused"):
            storage.set("9:9", b"x")
        assert not storage._connect().in_transaction
        storage.set("1:1", b"still usable")
        assert storage.get("1:1") == b"still usable"
        assert storage.get("9:9") is None
