"""The requests ``split=True`` turns a call into (DEC-088, DEC-106): planned, and checked, before anything is sent."""

from __future__ import annotations

from typing import Any, Final

from tgforge._core.defaults import PARSE_MODE
from tgforge._generated.methods import SEND_MESSAGE_PARAMETERS, SPLITTABLE
from tgforge._split import split_entities, split_html, split_text

__all__ = ["PLAIN_PARSE_MODES", "SPLIT_FIRST_ONLY", "SPLIT_LAST_ONLY", "SPLIT_TEXT_METHOD", "split_requests"]


SPLIT_TEXT_METHOD: Final = "sendMessage"
"""Sends the parts after the first one of a split caption (DEC-088)."""

SPLIT_FIRST_ONLY: Final = frozenset({"reply_parameters", "message_effect_id", "suggested_post_parameters"})
"""Parameters that go on the first message of a split call only: the reply, the effect, the suggested post (DEC-106)."""

SPLIT_LAST_ONLY: Final = "reply_markup"
"""Goes on the last message of a split call only (DEC-088)."""

PLAIN_PARSE_MODES: Final = frozenset({"", "none"})
"""Parse modes (lower-cased, as the Bot API server reads them) that mean plain text (DEC-099)."""


def split_requests(method: str, params: dict[str, Any], default_parse_mode: Any) -> list[tuple[str, dict[str, Any]]]:
    """The requests ``split=True`` turns a call of ``method`` (a key of ``SPLITTABLE``) into, in order (DEC-088).

    The parse mode is resolved first: the call's ``parse_mode`` (``""`` = plain), else ``default_parse_mode``, the bot
    default (DEC-084); the entities parameter means entity splitting. Markdown modes are a ``ValueError``, before
    anything is sent. A text or caption that fits (or no caption) is one request with ``params`` unchanged. Otherwise
    the first request is ``method`` with the first part, and every next part is a ``sendMessage`` into the same chat
    and topic with the parameters of the call that ``sendMessage`` takes; ``reply_parameters``, ``message_effect_id``
    and ``suggested_post_parameters`` go on the first request only, ``reply_markup`` on the last only, and each part
    carries the resolved parse mode (or its own entities).
    """
    field, entities_field, limit = SPLITTABLE[method]
    entities = params.get(entities_field)
    parse_mode = params.get(PARSE_MODE)
    if entities is None and parse_mode is None:
        parse_mode = default_parse_mode
    mode = None if parse_mode is None else parse_mode.lower()
    if mode is not None and mode not in PLAIN_PARSE_MODES and mode != "html":
        raise ValueError(
            f"split=True splits plain text, HTML or {entities_field}=, not parse_mode={parse_mode!r}: send "
            "MarkdownV2 unsplit, or use parse_mode='HTML'"
        )
    if entities is not None and mode == "html":
        raise ValueError(f"split=True takes parse_mode='HTML' or {entities_field}=, not both")
    text = params.get(field)
    if text is None:
        return [(method, params)]
    if entities is not None:
        parts = split_entities(text, entities, limit)
    elif mode == "html":
        parts = [(part, None) for part in split_html(text, limit)]
    else:
        parts = [(part, None) for part in split_text(text, limit)]
    if len(parts) == 1:
        return [(method, params)]
    carried = {
        name: value
        for name, value in params.items()
        if name in SEND_MESSAGE_PARAMETERS
        and name not in SPLIT_FIRST_ONLY
        and name not in (SPLIT_LAST_ONLY, field, entities_field, "text", "entities", PARSE_MODE)
    }
    requests: list[tuple[str, dict[str, Any]]] = []
    for number, (part, part_entities) in enumerate(parts):
        if number == 0:
            request = {name: value for name, value in params.items() if name != SPLIT_LAST_ONLY}
            request_method, request_field, request_entities = method, field, entities_field
        else:
            request = dict(carried)
            request_method, request_field, request_entities = SPLIT_TEXT_METHOD, "text", "entities"
        request[request_field] = part
        if part_entities is not None:
            request[request_entities] = part_entities  # an empty list too: keeps a default parse_mode out
        elif parse_mode is not None:
            request[PARSE_MODE] = parse_mode
        if number == len(parts) - 1 and SPLIT_LAST_ONLY in params:
            request[SPLIT_LAST_ONLY] = params[SPLIT_LAST_ONLY]
        requests.append((request_method, request))
    return requests
