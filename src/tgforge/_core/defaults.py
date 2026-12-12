"""The bot's defaults (``parse_mode=``, ``link_preview=``, …): checked once, filled into the parameters a call leaves
out, at the top level and in the structs inside it (DEC-084); and how ``msgspec`` lays out a struct class."""

from __future__ import annotations

import functools
from typing import Any, Final, NamedTuple, cast

import msgspec

from tgforge._generated import types as _types
from tgforge._generated.methods import DEFAULTABLE, DEFAULTABLE_FIELDS, PARSE_MODE_ENTITIES
from tgforge._generated.types import LinkPreviewOptions

__all__ = [
    "FIELD_DEFAULTS",
    "NESTED_DEFAULTS",
    "PARSE_MODE",
    "Layout",
    "bot_defaults",
    "fill_nested",
    "layout",
    "with_defaults",
]


PARSE_MODE: Final = "parse_mode"

FIELD_DEFAULTS: Final[dict[type, tuple[str, ...]]] = {
    getattr(_types, name): fields for name, fields in DEFAULTABLE_FIELDS.items()
}
"""``DEFAULTABLE_FIELDS`` by class: the sent structs whose fields take a bot default (DEC-084)."""

NESTED_DEFAULTS: Final = frozenset(name for fields in DEFAULTABLE_FIELDS.values() for name in fields)
"""The bot defaults that can fill a field of a nested struct (``parse_mode``, ``link_preview_options``)."""


class Layout(NamedTuple):
    """How ``msgspec`` encodes a struct class: its tag, if any, and its fields."""

    tag: tuple[str, Any] | None
    fields: tuple[tuple[str, str, Any], ...]
    """(attribute, wire name, default) of each field, in order."""


@functools.cache
def layout(cls: type[msgspec.Struct]) -> Layout:
    config = cls.__struct_config__
    tag = None if config.tag_field is None else (config.tag_field, config.tag)
    return Layout(tag, tuple((f.name, f.encode_name, f.default) for f in msgspec.structs.fields(cls)))


def bot_defaults(
    parse_mode: object,
    link_preview: object,
    link_preview_options: object,
    protect_content: object,
    disable_notification: object,
) -> dict[str, Any]:
    """The bot defaults that are set, by wire name, checked (DEC-084); ``link_preview=False`` becomes
    ``link_preview_options=LinkPreviewOptions(is_disabled=True)``, ``link_preview=True`` sets nothing."""
    if link_preview is not None and link_preview_options is not None:
        raise ValueError("pass either link_preview= or link_preview_options=, not both")
    expected: tuple[tuple[str, object, type, str], ...] = (
        ("parse_mode", parse_mode, str, "a str"),
        ("link_preview", link_preview, bool, "a bool"),
        ("link_preview_options", link_preview_options, LinkPreviewOptions, "a LinkPreviewOptions"),
        ("protect_content", protect_content, bool, "a bool"),
        ("disable_notification", disable_notification, bool, "a bool"),
    )
    for name, value, kind, shown in expected:
        if value is not None and not isinstance(value, kind):
            raise TypeError(f"{name}= must be {shown} or None, not {type(value).__name__}")
    if link_preview is False:
        link_preview_options = LinkPreviewOptions(is_disabled=True)
    defaults = {
        "parse_mode": parse_mode,
        "link_preview_options": link_preview_options,
        "protect_content": protect_content,
        "disable_notification": disable_notification,
    }
    return {name: value for name, value in defaults.items() if value is not None}


def with_defaults(
    defaults: dict[str, Any], nested: dict[str, Any], method: str, params: dict[str, Any]
) -> dict[str, Any]:
    """``params`` with the bot ``defaults`` filled in where the call left the parameter out (DEC-084); ``nested`` is
    the part of ``defaults`` that can fill a field of a nested struct (:data:`NESTED_DEFAULTS`).

    A top-level parameter of ``DEFAULTABLE`` that is not in ``params`` gets its default; ``parse_mode`` does not when
    the entities field that replaces it (``PARSE_MODE_ENTITIES``) is given. A struct of ``DEFAULTABLE_FIELDS`` nested
    in a parameter (a media group's ``InputMediaPhoto``, an inline result's ``InputTextMessageContent``) whose field is
    ``None`` is sent as a dict, encoded exactly like the struct, with the default in that field; the caller's struct is
    not changed. ``params`` itself is not changed either: a new dict is returned when anything was filled.
    """
    if not defaults:
        return params
    filled: dict[str, Any] | None = None
    for name in DEFAULTABLE.get(method, ()):
        if name in params or name not in defaults:
            continue
        if name == PARSE_MODE and PARSE_MODE_ENTITIES[method] in params:
            continue
        if filled is None:
            filled = dict(params)
        filled[name] = defaults[name]
    if nested:
        for name, value in params.items():
            new = fill_nested(nested, value)
            if new is not value:
                if filled is None:
                    filled = dict(params)
                filled[name] = new
    return params if filled is None else filled


def fill_nested(nested: dict[str, Any], value: Any) -> Any:
    """``value``, or, if a default of ``nested`` fills a field of a struct inside it, a copy as plain dicts and
    lists."""
    if isinstance(value, (list, tuple)):
        sequence = cast("list[Any] | tuple[Any, ...]", value)
        items = [fill_nested(nested, item) for item in sequence]
        changed = any(new is not old for new, old in zip(items, sequence, strict=True))
        return items if changed else sequence
    if not isinstance(value, msgspec.Struct):
        return value
    cls = type(value)
    struct = layout(cls)
    defaultable = FIELD_DEFAULTS.get(cls, ())
    encoded: dict[str, Any] = {} if struct.tag is None else {struct.tag[0]: struct.tag[1]}
    changed = False
    for name, wire, default in struct.fields:
        item = getattr(value, name)
        if item is None and name in defaultable and name in nested:
            if name != PARSE_MODE or getattr(value, PARSE_MODE_ENTITIES[cls.__name__]) is None:
                item = nested[name]
                changed = True
        else:
            new = fill_nested(nested, item)
            changed = changed or new is not item
            item = new
        if item is None and default is None:  # omit_defaults, as msgspec encodes the struct
            continue
        encoded[wire] = item
    return encoded if changed else value
