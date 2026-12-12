"""The state record format (DEC-069, DEC-074): what tgforge writes into every storage."""

from __future__ import annotations

from enum import IntEnum, StrEnum

import msgspec
import pytest

from tgforge.state import DEFAULT_MAX_RECORD_SIZE, MemoryStorage, StateHandle, StateTooLarge
from tgforge.state._record import RECORD_VERSION, Record, dump_record, load_record, state_key


class Step(StrEnum):
    NAME = "ask_name"


def test_key_is_bare_bot_chat_and_user() -> None:
    assert state_key(777, -1001234, 42) == "777:-1001234:42"
    assert state_key(777, 42, 42) == "777:42:42"


def test_encoded_record_is_compact_versioned_json() -> None:
    raw = dump_record(Record(state="a", data={"n": 1}), max_size=None)
    assert raw == b'{"v":1,"state":"a","data":{"n":1}}'
    assert RECORD_VERSION == 1


def test_empty_record_and_empty_state_mean_no_state() -> None:
    assert dump_record(Record(), max_size=None) == b'{"v":1,"state":null,"data":{}}'
    assert load_record(dump_record(Record(state=""), max_size=None)).state is None
    assert load_record(b'{"v":1,"state":"","data":{}}').state is None
    assert load_record(b'{"v":1}') == Record()


def test_str_enum_state_and_values_stored_as_plain_strings() -> None:
    raw = dump_record(Record(state=Step.NAME, data={"step": Step.NAME}), max_size=None)
    assert raw == b'{"v":1,"state":"ask_name","data":{"step":"ask_name"}}'
    record = load_record(raw)
    assert type(record.state) is str
    assert record.state == Step.NAME


def test_step_slot_written_only_when_set() -> None:
    assert b"step" not in dump_record(Record(state="a"), max_size=None)
    raw = dump_record(Record(state="a", step={"frame": 3}), max_size=None)
    assert msgspec.json.decode(raw)["step"] == {"frame": 3}
    assert load_record(raw).step == {"frame": 3}
    with pytest.raises(TypeError, match="step"):
        dump_record(Record(step={1, 2}), max_size=None)


def test_known_fields_win_over_stale_extras() -> None:
    record = Record(state="new", data={}, extra={"state": "old", "lang": "uk"})
    assert msgspec.json.decode(dump_record(record, max_size=None)) == {"v": 1, "state": "new", "data": {}, "lang": "uk"}


@pytest.mark.parametrize("bad_state", [1, b"a", ["a"]])
def test_non_string_state_rejected_at_write(bad_state: object) -> None:
    with pytest.raises(TypeError, match="state must be a str or None"):
        dump_record(Record(state=bad_state), max_size=None)  # type: ignore[arg-type]


def test_data_must_be_a_dict() -> None:
    with pytest.raises(TypeError, match="data must be a dict"):
        dump_record(Record(data=[1, 2]), max_size=None)  # type: ignore[arg-type]


def test_rejection_names_the_path() -> None:
    with pytest.raises(TypeError, match=r"data\['cart'\]\[1\] is a tuple"):
        dump_record(Record(data={"cart": [1, (2, 3)]}), max_size=None)


def test_container_that_contains_itself_rejected() -> None:
    data: dict[str, object] = {}
    data["self"] = data
    with pytest.raises(TypeError, match=r"data\['self'\] contains itself"):
        dump_record(Record(data=data), max_size=None)
    shared = [1]
    assert load_record(dump_record(Record(data={"a": shared, "b": shared}), max_size=None)).data == {"a": [1], "b": [1]}


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        (b"not json", "not a tgforge state record"),
        (b"[1, 2]", "not a JSON object"),
        (b'{"state": "a"}', "bad version None"),
        (b'{"v": 0}', "bad version 0"),
        (b'{"v": "1"}', "bad version '1'"),
        (b'{"v": true}', "bad version True"),
        (b'{"v": 1, "state": 5}', "the state is int"),
        (b'{"v": 1, "data": []}', "the data is list"),
    ],
)
def test_bytes_that_are_not_a_record_rejected(raw: bytes, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        load_record(raw)


class Size(IntEnum):
    BIG = 2


class Name(str):
    pass


class Count(int):
    pass


class Price(float):
    pass


def test_non_finite_float_rejected_with_its_path() -> None:
    with pytest.raises(TypeError, match=r"data\['p'\]\[0\] is nan, which JSON cannot carry"):
        dump_record(Record(data={"p": [float("nan")]}), max_size=None)


@pytest.mark.parametrize("value", [Name("x"), Count(1), Price(1.5)])
def test_non_enum_subclasses_of_scalars_rejected_with_their_path(value: object) -> None:
    with pytest.raises(TypeError, match=rf"data\['a'\]\['b'\] is a {type(value).__name__}, which JSON cannot"):
        dump_record(Record(data={"a": {"b": value}}), max_size=None)
    with pytest.raises(TypeError, match=r"data has a Name key"):
        dump_record(Record(data={Name("k"): 1}), max_size=None)


def test_enum_members_written_as_plain_values() -> None:
    raw = dump_record(Record(data={Step.NAME: Size.BIG, "s": Step.NAME}), max_size=None)
    assert raw == b'{"v":1,"state":null,"data":{"ask_name":2,"s":"ask_name"}}'


# --- the record size limit (DEC-179) --------------------------------------------------------------------------------


def _record_of_size(size: int) -> Record:
    """A record whose encoding is exactly ``size`` bytes."""
    padding = size - len(dump_record(Record(data={"s": ""}), max_size=None))
    record = Record(data={"s": "x" * padding})
    assert len(dump_record(record, max_size=None)) == size
    return record


class RecordingStorage(MemoryStorage):
    """A ``MemoryStorage`` that counts its writes."""

    def __init__(self, **options: object) -> None:
        super().__init__(**options)  # type: ignore[arg-type]
        self.writes = 0

    def set(self, key: str, value: bytes, /) -> None:
        self.writes += 1
        super().set(key, value)


def test_a_record_of_exactly_the_limit_is_written_one_byte_more_raises() -> None:
    limit = 200
    assert len(dump_record(_record_of_size(limit), max_size=limit)) == limit
    with pytest.raises(StateTooLarge) as error:
        dump_record(_record_of_size(limit + 1), max_size=limit, key="7:100:42")
    message = str(error.value)
    assert "'7:100:42'" in message
    assert f"{limit + 1} bytes" in message
    assert f"limit of {limit} bytes" in message
    assert "max_record_size=" in message
    assert isinstance(error.value, ValueError)


def test_the_default_limit_is_one_mebibyte() -> None:
    assert DEFAULT_MAX_RECORD_SIZE == 1_048_576
    dump_record(_record_of_size(DEFAULT_MAX_RECORD_SIZE), max_size=DEFAULT_MAX_RECORD_SIZE)
    with pytest.raises(StateTooLarge):
        dump_record(_record_of_size(DEFAULT_MAX_RECORD_SIZE + 1), max_size=DEFAULT_MAX_RECORD_SIZE)


def test_no_limit_writes_any_size() -> None:
    record = _record_of_size(3 * DEFAULT_MAX_RECORD_SIZE)
    assert len(dump_record(record, max_size=None)) == 3 * DEFAULT_MAX_RECORD_SIZE


def test_an_oversized_record_never_reaches_the_storage() -> None:
    limit = 200
    storage = RecordingStorage(max_record_size=limit)
    handle = StateHandle(storage, "7:100:42", storage.max_record_size)
    handle.set_data(_record_of_size(limit).data)
    assert storage.writes == 1
    stored = storage.get("7:100:42")
    with pytest.raises(StateTooLarge, match="'7:100:42'"):
        handle.set_data(_record_of_size(limit + 1).data)
    with pytest.raises(StateTooLarge):
        handle.update_data(more="y")
    assert storage.writes == 1  # nothing was written
    assert storage.get("7:100:42") == stored
    unlimited = RecordingStorage(max_record_size=None)
    StateHandle(unlimited, "7:100:42", None).set_data(_record_of_size(10 * limit).data)
    assert unlimited.writes == 1
