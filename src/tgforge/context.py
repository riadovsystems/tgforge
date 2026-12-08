"""``Context``: what a handler, a middleware and the error handler know about the update in hand (DEC-067).

``context`` is passed by signature, never by name: a function that declares one more positional parameter than it needs
gets it, the others do not::

    @bot.on_message(commands="start")
    def start(message):  # no context
        bot.reply_to(message, "Hi!")

    @bot.on_callback_query(prefix="order:")
    def order(callback_query, context):  # context: the Context of this update
        bot.answer_callback(callback_query, text=f"Hi, {context.user.first_name}")

    @bot.middleware
    def log(update, call_next, context): ...

    @bot.on_error
    def report(error, update, context): ...  # context is None for an update that could not be read at all

One ``Context`` is built per update, and only when something declared it; the middleware, the handler and the error
handler of one update get the same object. It holds the bot, the update and the update's author: :attr:`Context.user`
and :attr:`Context.chat`, ``None`` where the update has none (an inline query has no chat, a channel post no user).

``context.state`` and ``context.data`` are the state and the data of that user in that chat (DEC-070), plain attribute
and ``dict`` operations on both bots, saved once after the handler returns (not when it raises)::

    @bot.on_message(commands="order")
    def order(message, context):
        context.state = "ask_address"
        context.data["items"] = ["tea"]
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Generic, TypeVar

if TYPE_CHECKING:
    from tgforge._generated.types import Chat, Message, Update, User
    from tgforge.bot import AsyncBot, Bot
    from tgforge.state._session import _Session

__all__ = ["Context"]

_BotT = TypeVar("_BotT", bound="Bot | AsyncBot")


class Context(Generic[_BotT]):
    """The context of one update, passed to handlers, middleware and the error handler that declare it (DEC-067).

    Annotate it with the bot it comes from, ``context: Context[Bot]`` or ``context: Context[AsyncBot]``, to type
    :attr:`bot`; an unannotated ``context`` works the same. Every attribute is read-only. Built by the bot for each
    update; user code does not construct it.

    On ``AsyncBot`` declaring ``context`` serializes the updates of one author in one chat: the per-key state lock is
    awaited when the ``context`` is handed over, since :attr:`state` and :attr:`data` are attributes and cannot await a
    lock another task holds (DEC-078, DEC-097). Long work belongs in ``bot.run_in_background(...)`` (DEC-094),
    which holds no lock; a handler that needs only the user reads ``message.from_user`` (``callback_query.from_user``,
    …) and does not declare ``context``. On ``Bot`` the lock is taken only at the first state access.
    """

    __slots__ = ("_album", "_bot", "_chat", "_session", "_update", "_user")

    def __init__(
        self,
        bot: _BotT,
        update: Update,
        user: User | None,
        chat: Chat | None,
        album: list[Message] | None = None,
        /,
    ) -> None:
        self._bot = bot
        self._update = update
        self._user = user
        self._chat = chat
        self._album = album
        self._session: _Session | None = None  # set by the dispatcher (DEC-076)

    @property
    def bot(self) -> _BotT:
        """The bot that received the update."""
        return self._bot

    @property
    def update(self) -> Update:
        """The whole update, as the middleware gets it (a handler gets its payload)."""
        return self._update

    @property
    def user(self) -> User | None:
        """The author of the update: ``from_user`` of a message, a callback or inline query and most other kinds,
        ``user`` of a reaction or a poll answer; ``None`` when the update has none (a channel post, a poll, an update of
        a kind this version does not know). It mirrors the field as it is: for a message sent on behalf of a chat
        (``sender_chat`` set: an anonymous group admin, an automatic forward) it is Telegram's placeholder user."""
        return self._user

    @property
    def chat(self) -> Chat | None:
        """The chat the update belongs to: ``chat`` of the payload, or of the message a callback query came from;
        ``None`` when it has none (an inline query, a callback query from an inline message, a poll answer)."""
        return self._chat

    @property
    def album(self) -> list[Message] | None:
        """The messages this update stands for (DEC-089): every part of an album, sorted by ``message_id``, when the
        bot collected one (``collect_albums=True``, the default), the handler's payload being the first part;
        ``[message]`` for any other message; ``None`` for an update that is not a message (a callback query, a poll).

        Telegram sends each part of an album (a media group) as an update of its own. The bot holds the parts of a
        ``message``, ``channel_post``, ``business_message`` or ``guest_message`` with a ``media_group_id`` until 1 s
        passed after the last one (or 10 arrived) and dispatches them once::

            @bot.on_message(content=["photo", "video"])
            def album(message, context):
                bot.reply_to(message, f"{len(context.album)} files received")
        """
        return self._album

    @property
    def state(self) -> str | None:
        """The state of the update's author in its chat (DEC-068, DEC-070): a ``str``, or ``None`` when none is set.

        Assign it to move the dialog on (``context.state = "ask_name"``; ``None`` or ``""`` clears it, a ``StrEnum``
        member is kept as its value). The change is saved once, after the handler returns, and not saved when the
        handler (or a middleware) raises. ``RuntimeError`` for an update without a user, or sent on behalf of a chat,
        and on a ``context`` kept past the handling of its update (use ``bot.state(...)`` there).

        The record is read from the bot's storage at most once per update, the first time ``context.state`` or
        :attr:`data` is used. On ``AsyncBot`` with an ``AsyncStorage`` or a blocking sync storage (run in a worker
        thread) an attribute cannot await, so there it is read before ``context`` is handed to the middleware, handler
        or error handler that declared it (DEC-076).

        From that first read to the save, another update of the same user in the same chat that uses state waits
        (DEC-072); on ``AsyncBot`` the wait starts when ``context`` is handed over, whatever the storage (DEC-078,
        DEC-097).
        ``bot.state(...)`` never waits, and what it writes meanwhile is overwritten if this session changes anything.
        """
        return self._require_session().state

    @state.setter
    def state(self, value: str | None) -> None:
        self._require_session().state = value

    @property
    def data(self) -> dict[str, Any]:
        """The data of the update's author in its chat: a plain ``dict``, changed in place (``context.data["name"] =
        …``) and saved with :attr:`state`. Its values must be what JSON can carry (``dict``, ``list``, ``str``, ``int``,
        ``float``, ``bool``, ``None``); anything else is a ``TypeError`` at the save."""
        return self._require_session().data

    def _require_session(self) -> _Session:
        if self._session is None:
            raise RuntimeError("this Context has no state: only a Context the bot passes to a handler has one")
        return self._session

    def __repr__(self) -> str:
        user = None if self._user is None else self._user.id
        chat = None if self._chat is None else self._chat.id
        return f"<Context of update {self._update.update_id}, user={user}, chat={chat}>"
