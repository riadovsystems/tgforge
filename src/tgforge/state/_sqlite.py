"""``SqliteStorage``: records in an SQLite database file, kept across restarts (DEC-071, DEC-079)."""

from __future__ import annotations

import os
import sqlite3
import threading
import time
from collections.abc import Callable
from types import TracebackType
from typing import ClassVar, Self

from tgforge._checks import is_instance
from tgforge.state._storage import (
    UNSET,
    BotLimits,
    Unset,
    check_key,
    check_value,
    resolve_max_record_size,
    resolve_ttl,
    unset_options,
)

__all__ = ["SqliteStorage"]

_TABLE = "tgforge_state"
"""The one table tgforge keeps in the database; a database file may hold the application's own tables too."""

_COLUMNS = ["key", "value", "expires"]

_SCHEMA = (
    "CREATE TABLE tgforge_state (key TEXT PRIMARY KEY NOT NULL, value BLOB NOT NULL, expires REAL) WITHOUT ROWID",
    "CREATE INDEX tgforge_state_expires ON tgforge_state (expires) WHERE expires IS NOT NULL",
)
_SELECT = "SELECT value, expires FROM tgforge_state WHERE key = ?"
_REPLACE = "INSERT OR REPLACE INTO tgforge_state (key, value, expires) VALUES (?, ?, ?)"
_DELETE = "DELETE FROM tgforge_state WHERE key = ?"
_SWEEP = "DELETE FROM tgforge_state WHERE expires IS NOT NULL AND expires <= ?"
_COLUMNS_OF_TABLE = "PRAGMA table_info(tgforge_state)"


class SqliteStorage(BotLimits):
    """A sync, blocking :class:`~tgforge.state.Storage` keeping records in an SQLite database (standard ``sqlite3``).

    ``path`` is a database file (created when missing) or ``":memory:"`` (a database of this storage only, lost when it
    is closed). Nothing is opened until the first ``get`` / ``set`` / ``delete``, which creates the table
    ``tgforge_state`` when the database has none, so the file may also hold the application's own tables. A second
    ``SqliteStorage`` on the same file (after a restart, or in another process) sees the same records.

    Works with both bots: ``Bot`` calls it in its worker threads, ``AsyncBot`` through ``asyncio.to_thread`` (it does
    not declare ``nonblocking``), so the event loop never waits on the disk. One connection is shared by all threads,
    behind a lock held for one statement (or one write transaction).

    ``ttl=`` (seconds) makes a key expire that long after its last write: 30 days (``DEFAULT_STATE_TTL``) when not
    given, ``ttl=None`` keeps keys until they are deleted (state that must live forever). The expiry time is stored
    with the row: an expired row reads as missing, and expired rows are removed on every write. ``clock=`` is the time
    source (``time.time`` by default: wall-clock time, which, unlike ``time.monotonic``, still means something to the
    next process; tests pass a fake one).

    ``max_record_size=`` (bytes) is the largest encoded state record tgforge writes into it: 1 MiB
    (``DEFAULT_MAX_RECORD_SIZE``) when not given, ``None`` for no limit; a larger record raises ``StateTooLarge``
    before anything is written.

    An option not given here is taken from the bot the storage is given to (``state_ttl=`` / ``max_state_size=`` of
    ``Bot`` / ``AsyncBot``): a value given here wins over the bot's, the bot's over the default; bots sharing the
    storage must then give the same values (else a ``ValueError`` when the second one is created).

    The storage is not closed by the bots: call :meth:`close` (or use it as a context manager) when the bot is done.
    """

    nonblocking: ClassVar[bool] = False

    def __init__(
        self,
        path: str | os.PathLike[str],
        *,
        ttl: float | None | Unset = UNSET,
        max_record_size: int | None | Unset = UNSET,
        clock: Callable[[], float] = time.time,
    ) -> None:
        fspath = os.fspath(path) if isinstance(path, os.PathLike) else path
        if not is_instance(fspath, str):
            raise TypeError(f"path must be a str or an os.PathLike of str, not {type(path).__name__}")
        self._path = fspath
        self._ttl = resolve_ttl(ttl)
        self._max_record_size = resolve_max_record_size(max_record_size)
        self._unset = unset_options(ttl=ttl, max_record_size=max_record_size)  # left to the default
        self._clock = clock
        self._lock = threading.Lock()
        self._connection: sqlite3.Connection | None = None
        self._closed = False

    @property
    def ttl(self) -> float | None:
        """Seconds after the last write a key expires, or ``None`` (no expiry)."""
        return self._ttl

    @property
    def max_record_size(self) -> int | None:
        """The largest encoded state record in bytes tgforge writes into this storage, or ``None`` (no limit)."""
        return self._max_record_size

    def get(self, key: str, /) -> bytes | None:
        """Return the record under ``key``, or ``None`` when it is missing or expired."""
        check_key(key)
        with self._lock:
            row = self._connect().execute(_SELECT, (key,)).fetchone()
            if row is None:
                return None
            value, expires = row
            if expires is not None and self._clock() >= expires:
                return None  # removed by the next write
            return bytes(value)

    def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``; with ``ttl`` the key expires ``ttl`` seconds from now."""
        check_key(key)
        check_value(value)
        with self._lock:
            now = self._clock()
            expires = None if self._ttl is None else now + self._ttl
            self._write(now, _REPLACE, (key, value, expires))

    def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        check_key(key)
        with self._lock:
            self._write(self._clock(), _DELETE, (key,))

    def close(self) -> None:
        """Close the database; using the storage afterwards is a ``RuntimeError``. Closing twice does nothing."""
        with self._lock:
            self._closed = True
            if self._connection is not None:
                self._connection.close()
                self._connection = None

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, traceback: TracebackType | None
    ) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"SqliteStorage({self._path!r}, ttl={self._ttl!r}, max_record_size={self._max_record_size!r})"

    # --- under self._lock ------------------------------------------------------------------------------------------

    def _write(self, now: float, statement: str, parameters: tuple[object, ...]) -> None:
        """Run ``statement`` and remove the rows expired at ``now``, in one transaction."""
        connection = self._connect()
        with _transaction(connection):
            connection.execute(statement, parameters)
            connection.execute(_SWEEP, (now,))

    def _connect(self) -> sqlite3.Connection:
        """The connection, opened (and the table created) on first use."""
        if self._connection is not None:
            return self._connection
        if self._closed:
            raise RuntimeError(f"{self!r} is closed")
        # One connection for every thread: check_same_thread=False, every use is behind self._lock.
        # isolation_level=None: no implicit transactions; writes open their own (_transaction).
        connection = sqlite3.connect(self._path, check_same_thread=False, isolation_level=None)
        try:
            with _transaction(connection):
                _prepare(connection)
        except BaseException:
            connection.close()
            raise
        self._connection = connection
        return connection


def _prepare(connection: sqlite3.Connection) -> None:
    """Create the table in a database that has none; check the columns of one that has it."""
    columns = [row[1] for row in connection.execute(_COLUMNS_OF_TABLE)]
    if not columns:
        for statement in _SCHEMA:
            connection.execute(statement)
    elif columns != _COLUMNS:
        raise RuntimeError(
            f"the table {_TABLE!r} of this database has the columns {columns}, not {_COLUMNS}: it was made by another "
            "tgforge version or another program; use another database file, or a tgforge version that matches it"
        )


class _transaction:
    """``BEGIN IMMEDIATE`` … ``COMMIT``, or ``ROLLBACK`` on any exception (the write lock is taken at once, so two
    processes creating the table or writing never deadlock on an upgrade from a read lock).

    The transaction never outlives the block: a failed ``COMMIT`` (``database is locked`` while another process keeps
    reading past the busy timeout) leaves it open in SQLite, so it is rolled back before the error is raised; and a
    ``ROLLBACK`` is issued only while a transaction is open, since SQLite rolls some errors back itself and a second
    ``ROLLBACK`` would replace the original error with "no transaction is active"."""

    __slots__ = ("_connection",)

    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def __enter__(self) -> None:
        self._connection.execute("BEGIN IMMEDIATE")

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, traceback: TracebackType | None
    ) -> None:
        if exc_type is None:
            try:
                self._connection.execute("COMMIT")
            except BaseException:
                self._rollback()
                raise
        else:
            self._rollback()

    def _rollback(self) -> None:
        if self._connection.in_transaction:
            self._connection.execute("ROLLBACK")
