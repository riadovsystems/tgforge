"""The session behind ``context.state`` / ``context.data``: one record per update, saved once after it (DEC-070,
DEC-076).

The dispatcher makes a session together with the update's ``Context`` and saves it after the middleware chain and the
handler returned; nothing is saved when they raise. A session that was never read is never saved, and a record that
reads back unchanged is not written.

An update holds the per-key lock of its key (DEC-072, DEC-078) from the session's first read to the end of its
dispatch, write-back included: on ``Bot`` taken by that read, on ``AsyncBot`` awaited before a ``context`` or the
session is handed to a function (a property cannot await). The dispatcher calls :meth:`_Session.release` at the end;
from then on the session is finished and ``context.state`` / ``context.data`` raise ``RuntimeError`` (DEC-078): nothing
would be saved, and a read would take a lock nobody releases.
"""

from __future__ import annotations

import threading
from typing import Any

from tgforge.state._handle import _check_state, _DirectStorage, _is_empty
from tgforge.state._lock import AsyncKeyLocks, SyncKeyLocks
from tgforge.state._record import Record, dump_record, load_record
from tgforge.state._storage import AsyncStorage, Storage

__all__: list[str] = []


class _Session:
    """The state record of one update's author (DEC-068), loaded at most once; ``key`` is ``None`` without one."""

    __slots__ = ("_before", "_done", "_locked", "_locks", "_record", "key", "kind")

    def __init__(self, locks: SyncKeyLocks | AsyncKeyLocks, kind: str | None, key: str | None) -> None:
        self.kind = kind
        self.key = key
        self._record: Record | None = None
        self._before = b""  # the record as loaded, encoded: a save compares with it
        self._locks = locks
        self._locked = False  # this update holds the lock of its key (DEC-072)
        self._done = False  # the update was handled: no more reads (DEC-078)

    def release(self) -> None:
        """End of the update: the session is finished, and the lock of its key, if taken, lets the next update go on."""
        self._done = True
        if self._locked and self.key is not None:
            self._locked = False
            self._locks.release(self.key)

    def _check_live(self, name: str) -> None:
        """``RuntimeError`` once the update was handled: ``context`` kept past it has no state (DEC-078)."""
        if self._done:
            raise RuntimeError(
                f"ctx.{name} used after the update was handled: nothing would be saved; use bot.state(...) outside the "
                "handling of an update"
            )

    def _loaded(self, raw: bytes | None) -> None:
        self._record = Record() if raw is None else load_record(raw)
        self._before = dump_record(self._record)

    def _require_key(self, name: str) -> str:
        """The key, or a ``RuntimeError`` naming the update's kind when it has none (DEC-070)."""
        if self.key is None:
            kind = "a kind this version does not know" if self.kind is None else self.kind
            raise RuntimeError(
                f"ctx.{name} is not available for this update ({kind}): state belongs to a user in a chat, and this "
                "update has no user or was sent on behalf of a chat"
            )
        return self.key

    def _get(self, name: str) -> Record:
        raise NotImplementedError

    @property
    def state(self) -> str | None:
        return self._get("state").state

    @state.setter
    def state(self, value: str | None) -> None:
        _check_state(value)
        self._get("state").state = value or None

    @property
    def data(self) -> dict[str, Any]:
        return self._get("data").data

    def _write(self) -> tuple[str, bytes | None] | None:
        """``(key, record)`` to store, ``(key, None)`` to delete, ``None`` when nothing changed.

        ``TypeError`` for data JSON cannot carry (DEC-074): the stored record stays as it was.
        """
        record, key = self._record, self.key
        if record is None or key is None:  # never read: nothing to save
            return None
        after = dump_record(record)
        if after == self._before:
            return None
        self._before = after
        return key, (None if _is_empty(record) else after)


class SyncSession(_Session):
    """The session of a ``Bot`` update: read from the storage the first time ``context.state`` / ``context.data`` is
    used."""

    __slots__ = ("_guard", "_storage", "_sync_locks")

    def __init__(self, storage: Storage, locks: SyncKeyLocks, kind: str | None, key: str | None) -> None:
        super().__init__(locks, kind, key)
        self._storage = storage
        self._sync_locks = locks
        # a kept context may be read from another thread while the dispatch releases: taking the key's lock and
        # finishing the session must not interleave, or the lock would be taken after the release and never let go
        self._guard = threading.Lock()

    def release(self) -> None:
        with self._guard:
            super().release()

    def _get(self, name: str) -> Record:
        self._check_live(name)
        record = self._record
        if record is None:
            with self._guard:
                self._check_live(name)
                if self._record is None:
                    key = self._require_key(name)
                    if not self._locked:  # a failed read keeps the lock: trying again must not wait for itself
                        self._locked = True  # before the wait: an interrupt after it is released by release()
                        try:
                            self._sync_locks.acquire(key)
                        except BaseException:
                            self._locked = False  # acquire() left nothing held
                            raise
                    self._loaded(self._storage.get(key))
                record = self._record
        return record  # type: ignore[return-value]

    def save(self) -> None:
        write = self._write()
        if write is None:
            return
        key, value = write
        if value is None:
            self._storage.delete(key)
        else:
            self._storage.set(key, value)


class AsyncSession(_Session):
    """The session of an ``AsyncBot`` update (DEC-076).

    Over a non-blocking sync storage (``MemoryStorage``, ``nonblocking = True``) it is read lazily, like on ``Bot``, the
    first time ``context.state`` / ``context.data`` is used. Over an ``AsyncStorage`` or a blocking sync storage (run in
    a worker thread) reading ``context.state`` cannot await, so :meth:`load` is awaited before a ``context`` is handed
    to a function.

    :meth:`lock` is awaited before a ``context`` or the session is handed to a function, whatever the storage: a lazy
    read in a property could not wait for the lock either (DEC-078).
    """

    __slots__ = ("_async_locks", "_direct", "_read", "_storage")

    def __init__(self, storage: AsyncStorage, locks: AsyncKeyLocks, kind: str | None, key: str | None) -> None:
        super().__init__(locks, kind, key)
        self._async_locks = locks
        self._storage = storage
        self._direct = storage._storage if isinstance(storage, _DirectStorage) else None
        self._read = False  # load() was tried: a failed read is not repeated for the error handler

    async def lock(self) -> None:
        """Hold the lock of this update's key (DEC-072), once; nothing for an update without a key."""
        self._check_live("state")
        if self._locked or self.key is None:
            return
        self._locked = True  # before the wait: a cancellation after it is released by release()
        try:
            await self._async_locks.acquire(self.key)
        except BaseException:
            self._locked = False  # acquire() left nothing held
            raise

    async def load(self) -> None:
        """Read the record before ``context`` is handed over, unless the storage can be read lazily."""
        if self._read or self.key is None or self._direct is not None:
            return
        self._read = True
        self._loaded(await self._storage.get(self.key))

    def _get(self, name: str) -> Record:
        self._check_live(name)
        record = self._record
        if record is None:
            key = self._require_key(name)
            if self._direct is None:
                raise RuntimeError(
                    f"ctx.{name} is not available: the state of this update could not be read from the storage "
                    "(or ctx is used outside the handling of its update)"
                )
            self._loaded(self._direct.get(key))
            record = self._record
        return record  # type: ignore[return-value]

    async def save(self) -> None:
        write = self._write()
        if write is None:
            return
        key, value = write
        if value is None:
            await self._storage.delete(key)
        else:
            await self._storage.set(key, value)
