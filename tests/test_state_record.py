"""The state record format (DEC-069, DEC-074): what tgforge writes into every storage."""

from __future__ import annotations

from enum import IntEnum, StrEnum

import msgspec
import pytest

from tgforge.state._record import RECORD_VERSION, Record, dump_record, load_record, state_key


class Step(StrEnum):
    NAME = "ask_name"


def test_key_is_bare_bot_chat_and_user() -> None:
    assert state_key(777, -1001234, 42) == "777:-1001234:42"
    assert state_key(777, 42, 42) == "777:42:42"


def test_encoded_record_is_compact_versioned_json() -> None:
    raw = dump_record(Record(state="a", data={"n": 1}))
    assert raw == b'{"v":1,"state":"a","data":{"n":1}}'
    assert RECORD_VERSION == 1


def test_empty_record_and_empty_state_mean_no_state() -> None:
    assert dump_record(Record()) == b'{"v":1,"state":null,"data":{}}'
    assert load_record(dump_record(Record(state=""))).state is None
    assert load_record(b'{"v":1,"state":"","data":{}}').state is None
    assert load_record(b'{"v":1}') == Record()


def test_str_enum_state_and_values_stored_as_plain_strings() -> None:
    raw = dump_record(Record(state=Step.NAME, data={"step": Step.NAME}))
    assert raw == b'{"v":1,"state":"ask_name","data":{"step":"ask_name"}}'
    record = load_record(raw)
    assert type(record.state) is str
    assert record.state == Step.NAME


def test_step_slot_written_only_when_set() -> None:
    assert b"step" not in dump_record(Record(state="a"))
    raw = dump_record(Record(state="a", step={"frame": 3}))
    assert msgspec.json.decode(raw)["step"] == {"frame": 3}
    assert load_record(raw).step == {"frame": 3}
    with pytest.raises(TypeError, match="step"):
        dump_record(Record(step={1, 2}))


def test_known_fields_win_over_stale_extras() -> None:
    record = Record(state="new", data={}, extra={"state": "old", "lang": "uk"})
    assert msgspec.json.decode(dump_record(record)) == {"v": 1, "state": "new", "data": {}, "lang": "uk"}


@pytest.mark.parametrize("bad_state", [1, b"a", ["a"]])
def test_non_string_state_rejected_at_write(bad_state: object) -> None:
    with pytest.raises(TypeError, match="state must be a str or None"):
        dump_record(Record(state=bad_state))  # type: ignore[arg-type]


def test_data_must_be_a_dict() -> None:
    with pytest.raises(TypeError, match="data must be a dict"):
        dump_record(Record(data=[1, 2]))  # type: ignore[arg-type]


def test_rejection_names_the_path() -> None:
    with pytest.raises(TypeError, match=r"data\['cart'\]\[1\] is a tuple"):
        dump_record(Record(data={"cart": [1, (2, 3)]}))


def test_container_that_contains_itself_rejected() -> None:
    data: dict[str, object] = {}
    data["self"] = data
    with pytest.raises(TypeError, match=r"data\['self'\] contains itself"):
        dump_record(Record(data=data))
    shared = [1]
    assert load_record(dump_record(Record(data={"a": shared, "b": shared}))).data == {"a": [1], "b": [1]}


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
        dump_record(Record(data={"p": [float("nan")]}))


@pytest.mark.parametrize("value", [Name("x"), Count(1), Price(1.5)])
def test_non_enum_subclasses_of_scalars_rejected_with_their_path(value: object) -> None:
    with pytest.raises(TypeError, match=rf"data\['a'\]\['b'\] is a {type(value).__name__}, which JSON cannot"):
        dump_record(Record(data={"a": {"b": value}}))
    with pytest.raises(TypeError, match=r"data has a Name key"):
        dump_record(Record(data={Name("k"): 1}))


def test_enum_members_written_as_plain_values() -> None:
    raw = dump_record(Record(data={Step.NAME: Size.BIG, "s": Step.NAME}))
    assert raw == b'{"v":1,"state":null,"data":{"ask_name":2,"s":"ask_name"}}'
