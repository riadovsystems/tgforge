"""An update's ``Context``, its author, its chat and its state key, from the generated tables (DEC-067, DEC-068), and
the slot that holds an update's ``Context`` and session during its dispatch (DEC-076, DEC-077).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from tgforge._generated.handlers import CHAT_PATHS, SENDER_CHAT_PATHS, USER_PATHS
from tgforge._generated.types import Message, Update
from tgforge._generated.updates import UPDATE_KIND_TYPES, UpdateKind, update_kind_payload
from tgforge.context import Context
from tgforge.state._record import state_key

if TYPE_CHECKING:
    from tgforge._async.state import AsyncSession
    from tgforge._sync.state import SyncSession

__all__ = ["ContextSlot", "build_context", "first", "payload_kind", "payload_state_key_parts", "state_key_parts"]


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


class ContextSlot:
    """The ``Context`` of one update, built the first time a middleware, handler or error handler declares it and
    shared by all of them (DEC-067), with the session of its ``context.state`` / ``context.data`` (DEC-076).

    The session is made on its own when a ``state=`` filter needs it before any ``context`` (DEC-077); a ``Context``
    built later gets that same session, so the record is read once per update. Nothing here waits: on ``AsyncBot`` the
    dispatch chain (``tgforge._async.dispatch``) awaits the session's lock and read before handing either out."""

    __slots__ = (
        "_bot",
        "_context",
        "_session_class",
        "_update",
        "album",
        "answer_matched",
        "answer_query",
        "session",
    )

    def __init__(
        self,
        bot: Any,
        update: Update,
        session_class: type[SyncSession] | type[AsyncSession],
        album: list[Message] | None = None,
    ) -> None:
        self._bot = bot
        self._update = update
        # the parts of a collected album, the first one the update's payload (DEC-089); None for a single update
        self.album = album
        self._session_class = session_class
        self._context: Context[Any] | None = None
        # a SyncSession on Bot, an AsyncSession on AsyncBot: made by get_session(), for a state= check (DEC-077)
        # or with the Context
        self.session: Any = None
        # the id of the callback query tracked from the start of the dispatch, to auto-answer after the update when
        # a handler matched it and nothing answered it meanwhile (DEC-087, DEC-103, DEC-166)
        self.answer_query: str | None = None
        self.answer_matched = False

    def get_session(self) -> Any:
        """The update's session, made on first use (no storage access yet)."""
        if self.session is None:
            found = update_kind_payload(self._update)
            parts = None if found is None else payload_state_key_parts(*found)
            self.session = self._session_class(
                self._bot._storage,
                self._bot._state_locks,
                None if found is None else found[0],
                None if parts is None else state_key(self._bot._bot_id, *parts),
                self._bot._max_record_size,
            )
        return self.session

    def get(self) -> Context[Any]:
        """The update's ``Context``, built on first use with the update's session (nothing read yet)."""
        if self._context is None:
            context = build_context(self._bot, self._update, self.album)
            context._session = self.get_session()  # pyright: ignore[reportPrivateUsage]  # bot-only (DEC-076)
            self._context = context
        return self._context

    def release(self) -> None:
        """End of the update: release the lock of its state key if its session took it (DEC-072)."""
        if self.session is not None:
            self.session.release()
