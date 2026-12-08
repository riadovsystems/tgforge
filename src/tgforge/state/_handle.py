"""``bot.state(...)``: the explicit handle on one state key, and how each bot calls its storage (DEC-070, DEC-071).

The handle reads and writes the storage directly on every call: no session, no cache and no per-key lock (DEC-072).
"""

from __future__ import annotations

import asyncio
import inspect
from typing import Any, TypeGuard, cast

from tgforge.state._record import Record, dump_record, load_record
from tgforge.state._storage import AsyncStorage, Storage

__all__ = ["AsyncStateHandle", "StateHandle"]

_METHODS = ("get", "set", "delete")


def check_state(state: object) -> None:
    if state is not None and not isinstance(state, str):
        raise TypeError(f"a state must be a str (a StrEnum member works) or None, not {type(state).__name__}")


def _check_data(data: object) -> None:
    if not isinstance(data, dict):
        raise TypeError(f"state data must be a dict, not {type(data).__name__}")


def is_empty(record: Record) -> bool:
    """Whether ``record`` holds nothing: it is deleted instead of written, so it reads back the same."""
    return not record.state and not record.data and record.step is None and not record.extra


class StateHandle:
    """The state and data of one key (a user in a chat, DEC-068), returned by ``Bot.state(...)``.

    Every method reads (and writes) the storage there and then; nothing is cached on the handle, so a second handle of
    the same key sees the values at once. A state is a ``str`` (a ``StrEnum`` member is stored as its value) or
    ``None``; ``""`` is not a state, setting it clears the state (DEC-069). The data is a ``dict`` of what JSON can
    carry; anything else is a ``TypeError`` at write, and the stored values stay as they were.

    The handle takes no lock (DEC-072): a write through it races with the session of an update of the same key like a
    write from another process, and the session's record wins when the session saves afterwards.
    """

    __slots__ = ("_key", "_storage")

    def __init__(self, storage: Storage, key: str, /) -> None:
        self._storage = storage
        self._key = key

    def __repr__(self) -> str:
        return f"{type(self).__name__}(key={self._key!r})"

    def _load(self) -> Record:
        raw = self._storage.get(self._key)
        return Record() if raw is None else load_record(raw)

    def _save(self, record: Record) -> None:
        if is_empty(record):
            self._storage.delete(self._key)
        else:
            self._storage.set(self._key, dump_record(record))

    def get(self) -> str | None:
        """The current state, ``None`` when no state is set."""
        return self._load().state

    def set(self, state: str | None, /) -> None:
        """Set the state (``None`` or ``""`` clears it); the data is kept."""
        check_state(state)
        record = self._load()
        record.state = state or None
        self._save(record)

    def clear(self) -> None:
        """Remove the state and the data."""
        self._storage.delete(self._key)

    def get_data(self) -> dict[str, Any]:
        """The data, a new ``dict`` each time: changing it changes nothing stored (use :meth:`set_data`)."""
        return self._load().data

    def set_data(self, data: dict[str, Any], /) -> None:
        """Replace the data with ``data``; the state is kept."""
        _check_data(data)
        record = self._load()
        record.data = data
        self._save(record)

    def update_data(self, **values: Any) -> None:
        """Set the keys ``values`` in the data, keeping the other keys and the state."""
        record = self._load()
        record.data.update(values)
        self._save(record)


class AsyncStateHandle:
    """The state and data of one key, returned by ``AsyncBot.state(...)``: :class:`StateHandle` with awaited methods.

    The storage is called the way ``AsyncBot`` calls it (DEC-071): an ``AsyncStorage`` directly, a sync storage in a
    worker thread unless it declares ``nonblocking = True`` (``MemoryStorage``).
    """

    __slots__ = ("_key", "_storage")

    def __init__(self, storage: AsyncStorage, key: str, /) -> None:
        self._storage = storage
        self._key = key

    def __repr__(self) -> str:
        return f"{type(self).__name__}(key={self._key!r})"

    async def _load(self) -> Record:
        raw = await self._storage.get(self._key)
        return Record() if raw is None else load_record(raw)

    async def _save(self, record: Record) -> None:
        if is_empty(record):
            await self._storage.delete(self._key)
        else:
            await self._storage.set(self._key, dump_record(record))

    async def get(self) -> str | None:
        """The current state, ``None`` when no state is set."""
        return (await self._load()).state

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
        return (await self._load()).data

    async def set_data(self, data: dict[str, Any], /) -> None:
        """Replace the data with ``data``; the state is kept."""
        _check_data(data)
        record = await self._load()
        record.data = data
        await self._save(record)

    async def update_data(self, **values: Any) -> None:
        """Set the keys ``values`` in the data, keeping the other keys and the state."""
        record = await self._load()
        record.data.update(values)
        await self._save(record)


def _is_async_storage(storage: object) -> TypeGuard[AsyncStorage]:
    """Whether ``storage`` is an ``AsyncStorage`` (coroutine methods) rather than a sync ``Storage``.

    ``TypeError`` for an object without the three methods, or with some of them coroutines and some not.
    """
    methods = [getattr(storage, name, None) for name in _METHODS]
    missing = [name for name, method in zip(_METHODS, methods, strict=True) if not callable(method)]
    if missing:
        raise TypeError(
            f"storage= takes a tgforge.state.Storage or AsyncStorage (get, set, delete); "
            f"{type(storage).__name__} has no {', '.join(missing)}"
        )
    coroutines = [inspect.iscoroutinefunction(method) for method in methods]
    if any(coroutines) and not all(coroutines):
        raise TypeError(f"storage {type(storage).__name__} mixes async and plain get / set / delete methods")
    return all(coroutines)


def sync_storage(storage: object) -> Storage:
    """``storage=`` of ``Bot``: a sync ``Storage``; an ``AsyncStorage`` is a ``TypeError`` (DEC-071)."""
    if _is_async_storage(storage):
        raise TypeError(
            f"Bot takes a sync storage, and {type(storage).__name__} is an AsyncStorage: use AsyncBot with it, "
            "or a sync storage with Bot"
        )
    return cast("Storage", storage)  # get, set and delete are there and are not coroutines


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


class _ThreadedStorage:
    """A blocking sync storage called in a worker thread (``asyncio.to_thread``), so the event loop never waits on
    it (DEC-071)."""

    __slots__ = ("_storage",)

    def __init__(self, storage: Storage) -> None:
        self._storage = storage

    async def get(self, key: str, /) -> bytes | None:
        return await asyncio.to_thread(self._storage.get, key)

    async def set(self, key: str, value: bytes, /) -> None:
        await asyncio.to_thread(self._storage.set, key, value)

    async def delete(self, key: str, /) -> None:
        await asyncio.to_thread(self._storage.delete, key)


def async_storage(storage: object) -> AsyncStorage:
    """``storage=`` of ``AsyncBot`` as an ``AsyncStorage``: itself, or a sync storage called directly when it declares
    ``nonblocking = True`` and in a worker thread otherwise (DEC-071)."""
    if _is_async_storage(storage):
        return storage
    sync = cast("Storage", storage)  # get, set and delete are there and are not coroutines
    if getattr(storage, "nonblocking", False):
        return DirectStorage(sync)
    return _ThreadedStorage(sync)
