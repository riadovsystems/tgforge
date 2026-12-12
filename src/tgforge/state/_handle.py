"""``bot.state(...)``: the explicit handle on one state key, and how each bot calls its storage (DEC-070, DEC-071).

The handle reads and writes the storage directly on every call: no session, no cache and no per-key lock (DEC-072).
``StateHandle`` and ``AsyncStateHandle`` are written once in ``tgforge._async.state`` (DEC-162); this module exports
them and adapts a bot's ``storage=``.
"""

from __future__ import annotations

import asyncio
import inspect
from typing import TypeGuard, cast

from tgforge._async.state import AsyncStateHandle
from tgforge._sync.state import StateHandle
from tgforge.state._session import DirectStorage
from tgforge.state._storage import AsyncStorage, Storage

__all__ = ["AsyncStateHandle", "StateHandle"]

_METHODS = ("get", "set", "delete")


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
