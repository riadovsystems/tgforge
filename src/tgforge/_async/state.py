"""The state runtime of a bot (DEC-070 … DEC-078): the per-key locks, the ``bot.state(...)`` handle and the session of
an update; the part of ``tgforge.state`` that waits.

Per-key locks: updates of one state key are not interleaved. A lock exists only while an update holds it or waits for
it: it is made by the first ``acquire`` of its key and dropped by the last ``release``, so the table does not grow with
the number of users. ``bot.state(...)`` never takes one.

The handle reads and writes the storage directly on every call: no session, no cache and no per-key lock (DEC-072).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from tgforge._io.aio import Lock, Mutex, wait_in_property
from tgforge.state._record import Record, dump_record, load_record
from tgforge.state._session import Session, async_direct_storage, check_data, check_state, is_empty

if TYPE_CHECKING:
    from tgforge.state._storage import AsyncStorage

__all__: list[str] = []


class _Held:
    """A key's lock and the number of updates holding it or waiting for it."""

    __slots__ = ("lock", "users")

    def __init__(self) -> None:
        self.lock = Lock()
        self.users = 0


class AsyncKeyLocks:
    """A bot's per-key locks: a lock per key, the table itself behind a mutex held for a moment."""

    __slots__ = ("_locks", "_mutex")

    def __init__(self) -> None:
        self._mutex = Mutex()
        self._locks: dict[str, _Held] = {}

    async def acquire(self, key: str) -> None:
        """Wait until no other update holds ``key``, then hold it; an interrupted wait leaves nothing behind."""
        with self._mutex:
            held = self._locks.get(key)
            if held is None:
                held = self._locks[key] = _Held()
            held.users += 1
        acquired = False
        try:
            acquired = await held.lock.acquire()
        except BaseException:
            with self._mutex:
                if acquired:
                    held.lock.release()
                self._leave(key, held)
            raise

    def release(self, key: str) -> None:
        with self._mutex:
            held = self._locks[key]
            held.lock.release()
            self._leave(key, held)

    def _leave(self, key: str, held: _Held) -> None:
        held.users -= 1
        if not held.users:
            del self._locks[key]


class AsyncStateHandle:
    """The state and data of one key (a user in a chat, DEC-068), returned by ``bot.state(...)``.

    Every method reads (and writes) the storage there and then; nothing is cached on the handle, so a second handle of
    the same key sees the values at once. A state is a ``str`` (a ``StrEnum`` member is stored as its value) or
    ``None``; ``""`` is not a state, setting it clears the state (DEC-069). The data is a ``dict`` of what JSON can
    carry; anything else is a ``TypeError`` at write, and a record larger than the storage's ``max_record_size`` a
    ``StateTooLarge`` (DEC-179); either way the stored values stay as they were.

    The handle takes no lock (DEC-072): a write through it races with the session of an update of the same key like a
    write from another process, and the session's record wins when the session saves afterwards.

    On ``AsyncBot`` the methods are awaited, and the storage is called the way ``AsyncBot`` always calls it (DEC-071):
    an ``AsyncStorage`` directly, a sync storage in a worker thread unless it declares ``nonblocking = True``
    (``MemoryStorage``).
    """

    __slots__ = ("_key", "_max_size", "_storage")

    def __init__(self, storage: AsyncStorage, key: str, max_size: int | None, /) -> None:
        self._storage = storage
        self._key = key
        self._max_size = max_size  # the storage's record size limit (DEC-179)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(key={self._key!r})"

    async def _load(self) -> Record:
        raw = await self._storage.get(self._key)
        return Record() if raw is None else load_record(raw)

    async def _save(self, record: Record) -> None:
        if is_empty(record):
            await self._storage.delete(self._key)
        else:
            await self._storage.set(self._key, dump_record(record, max_size=self._max_size, key=self._key))

    async def get(self) -> str | None:
        """The current state, ``None`` when no state is set."""
        record = await self._load()
        return record.state

    async def set(self, state: str | None, /) -> None:
        """Set the state (``None`` or ``""`` clears it); the data is kept."""
        check_state(state)
        record = await self._load()
        record.state = state or None
        await self._save(record)

    async def clear(self) -> None:
        """Remove the state and the data."""
        await self._storage.delete(self._key)

    async def get_data(self) -> dict[str, Any]:
        """The data, a new ``dict`` each time: changing it changes nothing stored (use :meth:`set_data`)."""
        record = await self._load()
        return record.data

    async def set_data(self, data: dict[str, Any], /) -> None:
        """Replace the data with ``data``; the state is kept."""
        check_data(data)
        record = await self._load()
        record.data = data
        await self._save(record)

    async def update_data(self, **values: Any) -> None:
        """Set the keys ``values`` in the data, keeping the other keys and the state."""
        record = await self._load()
        record.data.update(values)
        await self._save(record)


class AsyncSession(Session):
    """The session of an update (DEC-076): read from the storage at most once, the lock of its key held from then to the
    end of the update (DEC-078).

    ``Bot`` takes the lock and reads the record the first time ``context.state`` / ``context.data`` is used. A property
    cannot await, so on ``AsyncBot`` :meth:`lock` is awaited before a ``context`` or the session is handed to a
    function, whatever the storage, and so is :meth:`load` over an ``AsyncStorage`` or a blocking sync storage (run in
    a worker thread); over a non-blocking sync storage (``MemoryStorage``, ``nonblocking = True``) the record is read
    the first time it is used, as on ``Bot``.
    """

    __slots__ = ("_direct", "_guard", "_key_locks", "_read", "_storage")

    def __init__(
        self, storage: AsyncStorage, locks: AsyncKeyLocks, kind: str | None, key: str | None, max_size: int | None
    ) -> None:
        super().__init__(locks, kind, key, max_size)
        self._storage = storage
        self._key_locks = locks
        self._direct = async_direct_storage(storage)  # the storage a property can read, if any
        # a kept context may be read from another thread while the dispatch releases: taking the key's lock and
        # finishing the session must not interleave, or the lock would be taken after the release and never let go
        self._guard = Mutex()
        self._read = False  # load() was tried: a failed read is not repeated for the error handler

    def release(self) -> None:
        with self._guard:
            super().release()

    async def lock(self) -> None:
        """Hold the lock of this update's key (DEC-072), once; nothing for an update without a key."""
        self._check_live("state")
        if self._locked or self.key is None:  # a failed read keeps the lock: trying again must not wait for itself
            return
        self._locked = True  # before the wait: an interrupt or a cancellation after it is released by release()
        try:
            await self._key_locks.acquire(self.key)
        except BaseException:
            self._locked = False  # acquire() left nothing held
            raise

    async def load(self) -> None:
        """Read the record before ``context`` is handed over, unless the storage can be read in a property."""
        if self._read or self.key is None or self._direct is not None:
            return
        self._read = True
        self._loaded(await self._storage.get(self.key))

    def _get(self, name: str) -> Record:
        self._check_live(name)
        record = self._record
        if record is None:
            with self._guard:
                self._check_live(name)
                record = self._record
                if record is None:
                    key = self._require_key(name)
                    wait_in_property(self.lock)
                    if self._direct is None:
                        raise RuntimeError(
                            f"ctx.{name} is not available: the state of this update could not be read from the "
                            "storage (or ctx is used outside the handling of its update)"
                        )
                    record = self._loaded(self._direct.get(key))
        return record

    async def save(self) -> None:
        write = self._write()
        if write is None:
            return
        key, value = write
        if value is None:
            await self._storage.delete(key)
        else:
            await self._storage.set(key, value)
