"""An update's ``Context``, its author, its chat and its state key, from the generated tables (DEC-067, DEC-068)."""

from __future__ import annotations

from typing import Any

from tgforge._generated.handlers import CHAT_PATHS, SENDER_CHAT_PATHS, USER_PATHS
from tgforge._generated.types import Message, Update
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind, update_kind_payload
from tgforge.context import Context

__all__ = ["build_context", "first", "payload_kind", "payload_state_key_parts", "state_key_parts"]


def first(payload: object, paths: tuple[tuple[str, ...], ...]) -> Any:
    """The first value that is not ``None`` at one of ``paths`` (attribute names) from ``payload``, or ``None``."""
    for path in paths:
        value: Any = payload
        for name in path:
            value = getattr(value, name, None)
            if value is None:
                break
        if value is not None:
            return value
    return None


def build_context(bot: Any, update: Update, album: list[Message] | None = None) -> Context[Any]:
    """The :class:`~tgforge.context.Context` of ``update``: its author and chat from the generated tables (DEC-067);
    ``album`` the parts of a collected album, otherwise ``[message]`` for a message payload (DEC-089)."""
    found = update_kind_payload(update)
    if found is None:  # a kind this version does not know: nothing to read the author from
        return Context(bot, update, None, None, None)
    kind, payload = found
    if album is None and isinstance(payload, Message):
        album = [payload]
    return Context(
        bot, update, first(payload, USER_PATHS.get(kind, ())), first(payload, CHAT_PATHS.get(kind, ())), album
    )


def state_key_parts(update: Update) -> tuple[int, int] | None:
    """``(chat_id, user_id)`` of the state key of ``update`` (DEC-068, DEC-073), or ``None`` when it has no state.

    The author is the one of ``context.user`` (``USER_PATHS``); none, or a message sent on behalf of a chat
    (``SENDER_CHAT_PATHS`` set: an anonymous group admin, a channel, an automatic forward, whose ``from`` is
    Telegram's placeholder user), means no state. The chat is the one of ``context.chat`` (``CHAT_PATHS``), or the
    user's private chat (``chat_id = user_id``) when the update has none (an inline query, a callback from an inline
    message).
    """
    found = update_kind_payload(update)
    if found is None:
        return None
    return payload_state_key_parts(*found)


def payload_kind(payload: object) -> UpdateKind | None:
    """The first update kind (docs order) whose payload type ``payload`` is, or ``None`` for any other object.

    Kinds sharing a payload type (``message`` / ``edited_message`` / ``channel_post`` …) share their author, chat and
    sender-chat paths too, since the generator reads them off the type, so the first kind stands for all of them.
    """
    for kind, payload_type in UPDATE_KIND_TYPES.items():
        if isinstance(payload, payload_type):
            return kind
    return None


def payload_state_key_parts(kind: UpdateKind, payload: object) -> tuple[int, int] | None:
    """``(chat_id, user_id)`` of the state key of a ``kind`` update's ``payload``, or ``None`` (see
    :func:`state_key_parts`, which reads the kind and the payload off an update)."""
    if first(payload, SENDER_CHAT_PATHS.get(kind, ())) is not None:
        return None
    user = first(payload, USER_PATHS.get(kind, ()))
    if user is None:
        return None
    chat = first(payload, CHAT_PATHS.get(kind, ()))
    return (user.id if chat is None else chat.id), user.id
