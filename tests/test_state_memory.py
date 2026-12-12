"""``MemoryStorage``: the conformance suite (sync and, through a thin async wrapper, the async runner) and its own
guarantees (DEC-071, DEC-074)."""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

import pytest
from storage_contract import CASES, Case, FakeClock, run_async_case, run_sync_case

from tgforge.state import AsyncStorage, MemoryStorage, Storage


def make_memory(*, clock: Callable[[], float], **options: Any) -> MemoryStorage:
    return MemoryStorage(clock=clock, **options)


class AsyncMemory:
    """An ``AsyncStorage`` over ``MemoryStorage``: exercises the suite's async runner."""

    def __init__(self, *, clock: Callable[[], float], **options: Any) -> None:
        self._inner = MemoryStorage(clock=clock, **options)
        self.closed = False

    async def get(self, key: str, /) -> bytes | None:
        return self._inner.get(key)

    async def set(self, key: str, value: bytes, /) -> None:
        self._inner.set(key, value)

    async def delete(self, key: str, /) -> None:
        self._inner.delete(key)

    async def close(self) -> None:
        self.closed = True


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_memory_storage_contract(case: Case) -> None:
    run_sync_case(case, make_memory)


@pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
def test_async_runner_contract(case: Case) -> None:
    run_async_case(case, AsyncMemory)


def test_async_runner_closes_what_it_opened() -> None:
    opened: list[AsyncMemory] = []

    def make(*, clock: Callable[[], float], **options: Any) -> AsyncMemory:
        opened.append(AsyncMemory(clock=clock, **options))
        return opened[-1]

    run_async_case(CASES["set_get_delete"], make)
    assert opened and all(storage.closed for storage in opened)


def test_memory_storage_is_a_nonblocking_sync_storage() -> None:
    storage: Storage = MemoryStorage()  # structurally a Storage (checked by type checkers)
    assert MemoryStorage.nonblocking is True
    assert getattr(storage, "nonblocking", False) is True
    assert MemoryStorage().ttl == 30 * 24 * 3600
    assert MemoryStorage(ttl=None).ttl is None
    assert MemoryStorage(ttl=30).ttl == 30.0
    assert repr(MemoryStorage(ttl=30)) == "MemoryStorage(ttl=30.0, max_record_size=1048576)"
    assert repr(MemoryStorage()) == "MemoryStorage(ttl=2592000.0, max_record_size=1048576)"
    assert repr(MemoryStorage(ttl=None, max_record_size=None)) == "MemoryStorage(ttl=None, max_record_size=None)"


def test_protocols_are_importable_types() -> None:
    assert Storage.__name__ == "Storage"
    assert AsyncStorage.__name__ == "AsyncStorage"


def test_options_are_keyword_only() -> None:
    with pytest.raises(TypeError):
        MemoryStorage(60)  # type: ignore[misc]


def test_key_and_value_types_checked() -> None:
    storage = MemoryStorage()
    with pytest.raises(TypeError, match="key must be str"):
        storage.get(1)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="key must be str"):
        storage.delete(b"1:1")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="record must be bytes"):
        storage.set("1:1", "text")  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="record must be bytes"):
        storage.set("1:1", bytearray(b"x"))  # type: ignore[arg-type]


def test_expired_keys_nobody_reads_are_swept_on_write() -> None:
    clock = FakeClock()
    storage = MemoryStorage(ttl=10, clock=clock)
    for index in range(100):
        storage.set(f"old:{index}", b"x")
    clock.advance(10)
    for index in range(100):
        storage.set(f"new:{index}", b"y")
    keys = set(storage._records)
    assert not any(key.startswith("old:") for key in keys)
    assert {f"new:{index}" for index in range(100)} <= keys


def test_concurrent_writers_from_threads() -> None:
    storage = MemoryStorage(ttl=60)
    barrier = threading.Barrier(8)

    def writer(worker: int) -> None:
        barrier.wait()
        for index in range(200):
            key = f"{worker}:{index}"
            storage.set(key, key.encode())
            assert storage.get(key) == key.encode()
            if index % 2:
                storage.delete(key)

    threads = [threading.Thread(target=writer, args=(worker,)) for worker in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    for worker in range(8):
        for index in range(200):
            key = f"{worker}:{index}"
            assert storage.get(key) == (None if index % 2 else key.encode())
