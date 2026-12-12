"""The session behind ``context.state`` / ``context.data``: one record per update, saved once after it (DEC-070,
DEC-076); its part that does no I/O, and the checks the handles share.

The dispatcher makes a session together with the update's ``Context`` and saves it after the middleware chain and the
handler returned; nothing is saved when they raise. A session that was never read is never saved, and a record that
reads back unchanged is not written.

An update holds the per-key lock of its key (DEC-072, DEC-078) from the session's first read to the end of its
dispatch, write-back included: on ``Bot`` taken by that read, on ``AsyncBot`` awaited before a ``context`` or the
session is handed to a function (a property cannot await). The dispatcher calls :meth:`Session.release` at the end;
from then on the session is finished and ``context.state`` / ``context.data`` raise ``RuntimeError`` (DEC-078): nothing
would be saved, and a read would take a lock nobody releases.

The sessions of the two bots (``SyncSession``, ``AsyncSession``), the handles and the per-key locks are written once in
``tgforge._async.state`` and generated into ``tgforge._sync.state`` (DEC-162).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Protocol

from tgforge.state._record import Record, check_record_size, dump_record, load_record

if TYPE_CHECKING:
    from tgforge.state._storage import AsyncStorage, Storage

__all__: list[str] = []


def check_state(state: object) -> None:
    if state is not None and not isinstance(state, str):
        raise TypeError(f"a state must be a str (a StrEnum member works) or None, not {type(state).__name__}")


def check_data(data: object) -> None:
    if not isinstance(data, dict):
        raise TypeError(f"state data must be a dict, not {type(data).__name__}")


def is_empty(record: Record) -> bool:
    """Whether ``record`` holds nothing: it is deleted instead of written, so it reads back the same."""
    return not record.state and not record.data and record.step is None and not record.extra


class DirectStorage:
    """A non-blocking sync storage called in the event loop's thread (DEC-071)."""

    __slots__ = ("storage",)

    def __init__(self, storage: Storage) -> None:
        self.storage = storage
        """The sync storage it calls (a session reads it directly, DEC-076)."""

    async def get(self, key: str, /) -> bytes | None:
        return self.storage.get(key)

    async def set(self, key: str, value: bytes, /) -> None:
        self.storage.set(key, value)

    async def delete(self, key: str, /) -> None:
        self.storage.delete(key)


def async_direct_storage(storage: AsyncStorage) -> Storage | None:
    """The sync storage an ``AsyncBot`` session may read in a property, without awaiting: the one under a
    :class:`DirectStorage`; ``None`` for any other, read by an awaited ``load()`` (DEC-076)."""
    return storage.storage if isinstance(storage, DirectStorage) else None


def sync_direct_storage(storage: Storage) -> Storage | None:
    """The sync storage a ``Bot`` session reads in a property: its own, always (``Bot`` calls it directly)."""
    return storage


class KeyLocks(Protocol):
    """What the base session uses of a bot's per-key locks: releasing a key, which never waits."""

    def release(self, key: str) -> None: ...


class Session:
    """The state record of one update's author (DEC-068), loaded at most once; ``key`` is ``None`` without one."""

    __slots__ = ("_before", "_done", "_locked", "_locks", "_max_size", "_record", "key", "kind")

    def __init__(self, locks: KeyLocks, kind: str | None, key: str | None, max_size: int | None) -> None:
        self.kind = kind
        self.key = key
        self._max_size = max_size  # the storage's record size limit (DEC-179)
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

    def _loaded(self, raw: bytes | None) -> Record:
        record = self._record = Record() if raw is None else load_record(raw)
        self._before = dump_record(record, max_size=None)  # as stored: whatever its size
        return record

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
        check_state(value)
        self._get("state").state = value or None

    @property
    def data(self) -> dict[str, Any]:
        return self._get("data").data

    def _write(self) -> tuple[str, bytes | None] | None:
        """``(key, record)`` to store, ``(key, None)`` to delete, ``None`` when nothing changed.

        ``TypeError`` for data JSON cannot carry (DEC-074), ``StateTooLarge`` for a record over the storage's size
        limit (DEC-179): the stored record stays as it was.
        """
        record, key = self._record, self.key
        if record is None or key is None:  # never read: nothing to save
            return None
        after = dump_record(record, max_size=None)
        if after == self._before:  # unchanged: never refused, even if stored before a limit was lowered (DEC-179)
            return None
        check_record_size(after, max_size=self._max_size, key=key)
        self._before = after
        return key, (None if is_empty(record) else after)
