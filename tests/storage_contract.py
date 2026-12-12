"""The conformance suite every tgforge storage runs (DEC-071, DEC-074).

A storage's test module parametrizes over :data:`CASES` and runs each case with :func:`run_sync_case` (a
``tgforge.state.Storage``) or :func:`run_async_case` (an ``AsyncStorage``)::

    @pytest.mark.parametrize("case", CASES.values(), ids=CASES.keys())
    def test_contract(case):
        run_sync_case(case, lambda *, clock, **options: MemoryStorage(clock=clock, **options))

The factory takes ``clock=`` (a :class:`FakeClock`, so expiry is tested without waiting) and the options a case gives
(``ttl=``, ``max_record_size=``; one not given is not passed, so the storage's default is in force) and returns a
fresh, empty storage; a storage with a ``close()`` (plain or async) is closed after the case. A factory may return a
wrapper (as ``AsyncBot`` adapts a storage): :func:`built_in` finds the storage under it for the cases that read its
properties. Records go through the
real record codec (``tgforge.state._record``), so the cases check what the bots will rely on: the bytes come back
unchanged, keys are isolated, and the format's guarantees hold over the storage.
"""

from __future__ import annotations

import asyncio
import inspect
import math
from collections.abc import Awaitable, Callable
from typing import Any

import msgspec
import pytest

from tgforge.state import DEFAULT_MAX_RECORD_SIZE, DEFAULT_STATE_TTL
from tgforge.state._record import RECORD_VERSION, Record, dump_record, load_record, state_key

Factory = Callable[..., Any]  # make(*, clock: Callable[[], float], **options) -> Storage | AsyncStorage

_WRAPPED = ("inner", "sqlite", "_inner", "storage", "_storage")
"""Where a wrapper of the tests or of ``AsyncBot`` keeps the storage it calls."""


def built_in(storage: Any) -> Any:
    """The storage under the wrappers ``storage`` may be made of (the one with ``ttl`` / ``max_record_size``)."""
    while not hasattr(storage, "max_record_size"):
        storage = next(getattr(storage, name) for name in _WRAPPED if hasattr(storage, name))
    return storage


class FakeClock:
    """A clock that moves only when told to."""

    def __init__(self, start: float = 1_000.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class Ops:
    """A storage seen through awaited calls, whatever its flavour."""

    def __init__(self, storage: Any, *, is_async: bool) -> None:
        self.storage = storage
        self._is_async = is_async

    async def get(self, key: str) -> bytes | None:
        result = self.storage.get(key)
        return await result if self._is_async else result

    async def set(self, key: str, value: bytes) -> None:
        result = self.storage.set(key, value)
        if self._is_async:
            await result

    async def delete(self, key: str) -> None:
        result = self.storage.delete(key)
        if self._is_async:
            await result

    async def load(self, key: str) -> Record | None:
        raw = await self.get(key)
        return None if raw is None else load_record(raw)

    async def save(self, key: str, record: Record) -> None:
        await self.set(key, dump_record(record, max_size=None))

    @property
    def built_in(self) -> Any:
        return built_in(self.storage)


class Harness:
    """What a case gets: ``open(ttl=...)`` for a fresh storage and the shared fake clock."""

    def __init__(self, make: Factory, *, is_async: bool) -> None:
        self.clock = FakeClock()
        self._make = make
        self._is_async = is_async
        self.opened: list[Any] = []

    def make(self, **options: Any) -> Any:
        """Construct a storage with ``options`` (construction-time checks raise from here)."""
        storage = self._make(clock=self.clock, **options)
        self.opened.append(storage)
        return storage

    def open(self, **options: Any) -> Ops:
        return Ops(self.make(**options), is_async=self._is_async)

    async def close_all(self) -> None:
        for storage in self.opened:
            close = getattr(storage, "close", None)
            if close is not None:
                result = close()
                if inspect.isawaitable(result):
                    await result


Case = Callable[[Harness], Awaitable[None]]


def run_sync_case(case: Case, make: Factory) -> None:
    """Run ``case`` on the sync storages ``make`` builds."""
    asyncio.run(_run(case, Harness(make, is_async=False)))


def run_async_case(case: Case, make: Factory) -> None:
    """Run ``case`` on the async storages ``make`` builds (called inside the case's event loop)."""
    asyncio.run(_run(case, Harness(make, is_async=True)))


async def _run(case: Case, harness: Harness) -> None:
    try:
        await case(harness)
    finally:
        await harness.close_all()


# --- the cases -----------------------------------------------------------------------------------------------------

KEY = state_key(1, 100, 7)


async def missing_key(h: Harness) -> None:
    s = h.open()
    assert await s.get(KEY) is None
    await s.delete(KEY)  # deleting a missing key is not an error
    assert await s.get(KEY) is None


async def set_get_delete(h: Harness) -> None:
    s = h.open()
    await s.set(KEY, b"first")
    assert await s.get(KEY) == b"first"
    await s.set(KEY, b"second")
    assert await s.get(KEY) == b"second"
    await s.delete(KEY)
    assert await s.get(KEY) is None
    opaque = bytes(range(256))  # any bytes come back unchanged
    await s.set(KEY, opaque)
    assert await s.get(KEY) == opaque


async def keys_isolated(h: Harness) -> None:
    s = h.open()
    keys = [state_key(1, 1, 2), state_key(1, 2, 1), state_key(1, 1, 1), state_key(1, -1001, 2), state_key(2, 1, 2)]
    assert len(set(keys)) == len(keys)
    for index, key in enumerate(keys):
        await s.set(key, f"value {index}".encode())
    await s.delete(keys[0])
    assert await s.get(keys[0]) is None
    for index, key in enumerate(keys[1:], start=1):
        assert await s.get(key) == f"value {index}".encode()


async def data_round_trips_as_json(h: Harness) -> None:
    s = h.open()
    data = {
        "name": "Олена 👋",
        "count": 3,
        "big": 2**62,
        "price": 9.75,
        "flags": [True, False, None],
        "nested": {"items": [{"id": 1}, {"id": 2}], "empty": {}},
    }
    await s.save(KEY, Record(state="ask_name", data=data))
    raw = await s.get(KEY)
    assert raw is not None
    decoded = msgspec.json.decode(raw)  # the stored record is plain JSON
    assert decoded["v"] == RECORD_VERSION
    record = await s.load(KEY)
    assert record == Record(state="ask_name", data=data)


async def data_json_cannot_carry_rejected_at_write(h: Harness) -> None:
    s = h.open()
    await s.save(KEY, Record(state="kept", data={"a": 1}))
    for bad in ({"when": object()}, {"ids": {1, 2}}, {"pair": (1, 2)}, {1: "int key"}, {"raw": b"x"}):
        with pytest.raises(TypeError):
            await s.save(KEY, Record(state="lost", data=bad))
    for bad in ({"x": math.nan}, {"x": [math.inf]}):
        with pytest.raises(TypeError, match="JSON cannot carry"):
            await s.save(KEY, Record(state="lost", data=bad))
    assert await s.load(KEY) == Record(state="kept", data={"a": 1})  # nothing was written


async def unknown_fields_kept(h: Harness) -> None:
    s = h.open()
    newer = {"v": RECORD_VERSION, "state": "a", "data": {"n": 1}, "lang": "uk", "meta": {"x": [1, 2]}}
    await s.set(KEY, msgspec.json.encode(newer))
    record = await s.load(KEY)
    assert record is not None
    assert (record.state, record.data) == ("a", {"n": 1})
    record.state = "b"
    record.data["n"] = 2
    await s.save(KEY, record)
    raw = await s.get(KEY)
    assert raw is not None
    assert msgspec.json.decode(raw) == {**newer, "state": "b", "data": {"n": 2}}


async def future_version_rejected(h: Harness) -> None:
    s = h.open()
    await s.set(KEY, msgspec.json.encode({"v": RECORD_VERSION + 1, "state": "a", "data": {}}))
    with pytest.raises(ValueError, match="newer tgforge.*upgrade tgforge"):
        await s.load(KEY)


async def default_ttl_is_30_days(h: Harness) -> None:
    assert DEFAULT_STATE_TTL == 30 * 24 * 3600
    s = h.open()  # no ttl= given
    assert s.built_in.ttl == DEFAULT_STATE_TTL
    assert f"ttl={float(DEFAULT_STATE_TTL)!r}" in repr(s.built_in)
    await s.set(KEY, b"dialog")
    h.clock.advance(DEFAULT_STATE_TTL - 1)
    assert await s.get(KEY) == b"dialog"
    await s.set(KEY, b"refreshed")  # a write restarts the 30 days
    h.clock.advance(DEFAULT_STATE_TTL - 1)
    assert await s.get(KEY) == b"refreshed"
    h.clock.advance(1)
    assert await s.get(KEY) is None


async def no_ttl_never_expires(h: Harness) -> None:
    s = h.open(ttl=None)  # explicit None: no expiry
    assert s.built_in.ttl is None
    assert "ttl=None" in repr(s.built_in)
    await s.set(KEY, b"forever")
    h.clock.advance(10 * 365 * 24 * 3600)
    assert await s.get(KEY) == b"forever"


async def ttl_expires(h: Harness) -> None:
    s = h.open(ttl=60)
    assert s.built_in.ttl == 60.0
    assert "ttl=60.0" in repr(s.built_in)
    await s.set(KEY, b"short")
    h.clock.advance(59)
    assert await s.get(KEY) == b"short"
    await s.set(KEY, b"refreshed")  # a write restarts the countdown
    h.clock.advance(59)
    assert await s.get(KEY) == b"refreshed"
    h.clock.advance(1)
    assert await s.get(KEY) is None
    await s.set(KEY, b"again")  # an expired key can be written again
    assert await s.get(KEY) == b"again"


async def invalid_ttl_rejected(h: Harness) -> None:
    for bad in (0, -1, -0.5, math.nan, math.inf):
        with pytest.raises(ValueError, match="ttl"):
            h.make(ttl=bad)
    for bad in (True, False, "60"):
        with pytest.raises(TypeError, match="ttl"):
            h.make(ttl=bad)
    assert h.make(ttl=0.5) is not None
    assert h.make(ttl=3600) is not None


async def max_record_size_option(h: Harness) -> None:
    assert DEFAULT_MAX_RECORD_SIZE == 1_048_576
    default = h.open().built_in
    assert default.max_record_size == DEFAULT_MAX_RECORD_SIZE
    assert f"max_record_size={DEFAULT_MAX_RECORD_SIZE}" in repr(default)
    assert h.open(max_record_size=10).built_in.max_record_size == 10
    off = h.open(max_record_size=None).built_in
    assert off.max_record_size is None
    assert "max_record_size=None" in repr(off)
    with pytest.raises(AttributeError):
        default.max_record_size = 5  # read-only
    for bad in (0, -1):
        with pytest.raises(ValueError, match="max_record_size"):
            h.make(max_record_size=bad)
    for bad in (True, 1.5, "1024"):
        with pytest.raises(TypeError, match="max_record_size"):
            h.make(max_record_size=bad)
    # the storage keeps any bytes it is given: the limit is the record encoder's (DEC-179)
    s = h.open(max_record_size=10)
    await s.set(KEY, b"x" * 100)
    assert await s.get(KEY) == b"x" * 100


CASES: dict[str, Case] = {
    case.__name__: case
    for case in (
        missing_key,
        set_get_delete,
        keys_isolated,
        data_round_trips_as_json,
        data_json_cannot_carry_rejected_at_write,
        unknown_fields_kept,
        future_version_rejected,
        default_ttl_is_30_days,
        no_ttl_never_expires,
        ttl_expires,
        invalid_ttl_rejected,
        max_record_size_option,
    )
}
