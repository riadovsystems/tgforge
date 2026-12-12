"""The state record format tgforge writes into storages: versioned JSON (DEC-069, DEC-071, DEC-074).

A storage sees only the key (``"<bot_id>:<chat_id>:<user_id>"``, no prefix, DEC-082) and the encoded bytes; everything
about the record lives here, so a custom storage stays three methods and a format change never touches a storage.

Encoded record (compact JSON object)::

    {"v": 1, "state": "step" | null, "data": {...}, "step": ...}

``v`` is the format version: it grows only for a change an older tgforge could not read correctly; a field added by a
newer tgforge keeps the version, and an older tgforge keeps such fields as they were (``Record.extra``) when it writes
the record back. ``step`` is reserved for the persisted dialog step of a later ``context.ask`` (ROADMAP "Later") and is
written only when set.
"""

from __future__ import annotations

import math
from enum import Enum
from typing import Any, cast

import msgspec

from tgforge._checks import is_instance
from tgforge.state._storage import StateTooLarge

RECORD_VERSION = 1
"""The newest record version this tgforge reads; the one it writes."""

_KNOWN_FIELDS = frozenset({"v", "state", "data", "step"})


class Record(msgspec.Struct, kw_only=True):
    """The decoded state record of one key."""

    state: str | None = None
    """The state name, ``None`` when no state is set (``""`` is written as ``None``, DEC-069)."""
    data: dict[str, Any] = msgspec.field(default_factory=dict[str, Any])
    """The key's data: what JSON carries (``dict`` with ``str`` keys, ``list``, ``str``, ``int``, ``float``, ``bool``,
    ``None``)."""
    step: Any = None
    """Reserved for the persisted dialog step of ``context.ask`` (ROADMAP "Later"); ``None`` today."""
    extra: dict[str, Any] = msgspec.field(default_factory=dict[str, Any])
    """Fields of the stored record this tgforge does not know (written by a newer one), written back unchanged."""


def state_key(bot_id: int, chat_id: int, user_id: int) -> str:
    """The storage key of ``(chat_id, user_id)`` of the bot ``bot_id`` (DEC-068, DEC-082):
    ``"<bot_id>:<chat_id>:<user_id>"``, with no prefix."""
    return f"{bot_id}:{chat_id}:{user_id}"


def dump_record(record: Record, *, max_size: int | None, key: str | None = None) -> bytes:
    """Encode ``record`` for a storage.

    Raises ``TypeError`` when the state is not a ``str`` / ``None`` or the data holds something JSON cannot carry
    back unchanged (a ``tuple``, a ``set``, ``bytes``, a ``datetime``, a non-``str`` key, a subclass of ``str`` /
    ``int`` / ``float`` other than an enum, ``nan`` / ``inf``, a container that contains itself, …) — at write, never
    at read (DEC-069). Raises :class:`~tgforge.state.StateTooLarge` when the encoded record is longer than
    ``max_size`` bytes (``None``: no limit; DEC-179); ``key`` is named in its message. Either way nothing has been
    written: the caller writes the bytes returned.
    """
    state = record.state
    if state is not None and not is_instance(state, str):
        raise TypeError(f"a state must be a str or None, not {type(state).__name__}")
    if not is_instance(record.data, dict):
        raise TypeError(f"state data must be a dict, not {type(record.data).__name__}")
    _check_json(record.data, "data", set())
    _check_json(record.step, "step", set())
    payload: dict[str, Any] = {"v": RECORD_VERSION, "state": str.__str__(state) if state else None, "data": record.data}
    if record.step is not None:
        payload["step"] = record.step
    for name, value in record.extra.items():
        payload.setdefault(name, value)
    raw = msgspec.json.encode(payload)
    check_record_size(raw, max_size=max_size, key=key)
    return raw


def check_record_size(raw: bytes, *, max_size: int | None, key: str | None = None) -> None:
    """Raise :class:`~tgforge.state.StateTooLarge` when the encoded record ``raw`` is longer than ``max_size`` bytes
    (``None``: no limit; DEC-179); ``key`` is named in the message."""
    if max_size is not None and len(raw) > max_size:
        of_key = "" if key is None else f" of the key {key!r}"
        raise StateTooLarge(
            f"the state record{of_key} is {len(raw)} bytes, over the limit of {max_size} bytes: keep less in the "
            "state data, or raise the limit with the bot's max_state_size= or the storage's max_record_size= (None "
            "for no limit)"
        )


def load_record(raw: bytes) -> Record:
    """Decode a record read from a storage.

    Raises ``ValueError`` for bytes that are not a tgforge state record and for a record of a newer, unknown version
    (with a hint to upgrade tgforge).
    """
    try:
        obj = msgspec.json.decode(raw)
    except msgspec.DecodeError as exc:
        raise ValueError(f"not a tgforge state record: {exc}") from None
    if not isinstance(obj, dict):
        raise ValueError("not a tgforge state record: not a JSON object")
    fields = cast("dict[str, Any]", obj)  # a JSON object: str keys, JSON values
    version = fields.get("v")
    if type(version) is not int or version < 1:
        raise ValueError(f"not a tgforge state record: bad version {version!r}")
    if version > RECORD_VERSION:
        raise ValueError(
            f"the state record was written by a newer tgforge (record version {version}; this tgforge reads version "
            f"{RECORD_VERSION} and older): upgrade tgforge to read it"
        )
    state = fields.get("state")
    if state is not None and not isinstance(state, str):
        raise ValueError(f"not a tgforge state record: the state is {type(state).__name__}")
    data = fields.get("data", {})
    if not isinstance(data, dict):
        raise ValueError(f"not a tgforge state record: the data is {type(data).__name__}")
    extra = {name: value for name, value in fields.items() if name not in _KNOWN_FIELDS}
    return Record(state=state or None, data=cast("dict[str, Any]", data), step=fields.get("step"), extra=extra)


def _check_json(value: object, path: str, seen: set[int]) -> None:
    """Raise unless ``value`` is made only of what JSON reads back as the same value."""
    kind = type(value)
    if value is None or kind is str or kind is bool or kind is int:
        return
    if kind is float:
        if not math.isfinite(cast("float", value)):
            raise TypeError(f"state {path} is {value!r}, which JSON cannot carry")
        return
    if isinstance(value, Enum) and isinstance(value, str | int | float):
        # StrEnum / IntEnum members are written as their plain values.
        _check_json(value.value, path, seen)
        return
    if isinstance(value, dict | list):
        container = cast("dict[object, object] | list[object]", value)
        if id(container) in seen:
            raise TypeError(f"state {path} contains itself, which JSON cannot carry")
        seen.add(id(container))
        if isinstance(container, dict):
            for key, item in container.items():
                if type(key) is not str and not (isinstance(key, Enum) and isinstance(key, str)):
                    raise TypeError(f"state {path} has a {type(key).__name__} key {key!r}; JSON keys are str")
                _check_json(item, f"{path}[{key!r}]", seen)
        else:
            for index, item in enumerate(container):
                _check_json(item, f"{path}[{index}]", seen)
        seen.discard(id(container))
        return
    raise TypeError(
        f"state {path} is a {type(value).__name__}, which JSON cannot carry back unchanged "
        "(use dict, list, str, int, float, bool or None)"
    )
