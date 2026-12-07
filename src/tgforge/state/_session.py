"""The session behind ``ctx.state`` / ``ctx.data``: one record per update, saved once after it (DEC-070, DEC-076).

The dispatcher makes a session together with the update's ``Context`` and saves it after the middleware chain and the
handler returned; nothing is saved when they raise. A session that was never read is never saved, and a record that
reads back unchanged is not written.
"""

from __future__ import annotations

from typing import Any

from tgforge.state._handle import _check_state, _is_empty
from tgforge.state._record import Record, dump_record, load_record
from tgforge.state._storage import AsyncStorage, Storage

__all__: list[str] = []


class _Session:
    """The state record of one update's author (DEC-068), loaded at most once; ``key`` is ``None`` without one."""

    __slots__ = ("_before", "_record", "key", "kind")

    def __init__(self, kind: str | None, key: str | None) -> None:
        self.kind = kind
        self.key = key
        self._record: Record | None = None
        self._before = b""  # the record as loaded, encoded: a save compares with it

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
    """The session of a ``Bot`` update: read from the storage the first time ``ctx.state`` / ``ctx.data`` is used."""

    __slots__ = ("_storage",)

    def __init__(self, storage: Storage, kind: str | None, key: str | None) -> None:
        super().__init__(kind, key)
        self._storage = storage

    def _get(self, name: str) -> Record:
        record = self._record
        if record is None:
            key = self._require_key(name)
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
    """The session of an ``AsyncBot`` update: :meth:`load` is awaited before a ``ctx`` is handed to a function, since
    reading ``ctx.state`` cannot await (DEC-076)."""

    __slots__ = ("_storage",)

    def __init__(self, storage: AsyncStorage, kind: str | None, key: str | None) -> None:
        super().__init__(kind, key)
        self._storage = storage

    async def load(self) -> None:
        if self._record is None and self.key is not None:
            self._loaded(await self._storage.get(self.key))

    def _get(self, name: str) -> Record:
        if self._record is None:
            self._require_key(name)
            raise RuntimeError(f"ctx.{name} is read outside the handling of its update")
        return self._record

    async def save(self) -> None:
        write = self._write()
        if write is None:
            return
        key, value = write
        if value is None:
            await self._storage.delete(key)
        else:
            await self._storage.set(key, value)
