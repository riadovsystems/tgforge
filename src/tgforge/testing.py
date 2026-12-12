"""Test bots without a network: :class:`MockBot` and :class:`AsyncMockBot` (DEC-115, DEC-125).

They are :class:`~tgforge.bot.Bot` and :class:`~tgforge.bot.AsyncBot` with every method, decorator and option, over an
in-process fake transport and a fixed fake token: no request ever leaves the process. Every request is recorded in
``bot.calls`` as a :class:`Call`, and answered by what the test set with ``bot.set_answer(method, result)`` /
``bot.set_error(method, error)``, or by a plausible default::

    from tgforge.testing import MockBot

    bot = MockBot(parse_mode="HTML")
    message = bot.send_message(42, "Hi")  # a synthesized Message in chat 42
    assert bot.calls[-1].method == "send_message"
    assert bot.calls[-1].params == {"chat_id": 42, "text": "Hi", "parse_mode": "HTML"}

    bot.set_error("send_message", ChatNotFound, once=True)  # the next send_message raises ChatNotFound
    bot.set_answer("get_chat", lambda params: ChatFullInfo(id=params["chat_id"], ...))
    bot.set_file(document.file_id, b"%PDF-1.7")  # get_file and download() of that file now work

Updates are fed with ``bot.feed_message(text, user_id=…)``, ``bot.feed_callback_query(data, user_id=…)`` and
``bot.feed_update(data)`` (DEC-126): dispatched through middleware, filters and handlers in the calling thread or task,
done when the call returns, a handler's exception raised out of it unless ``on_error`` takes it::

    @bot.on_message(commands="start")
    def start(message):
        bot.reply_to(message, "Hi")

    bot.feed_message("/start", user_id=1)
    assert bot.calls[-1].params["text"] == "Hi"

Not imported by ``import tgforge``: ``from tgforge.testing import MockBot``.
"""

from __future__ import annotations

import collections
import contextlib
import contextvars
import re
import threading
import time
from collections.abc import Callable, Generator
from typing import Any, Final, Literal, NamedTuple, NoReturn, cast

import httpx
import msgspec

from tgforge._checks import is_instance, is_int
from tgforge._core.updates import SeenUpdates
from tgforge._generated.errors import ERROR_CLASSES, NAMED_ERRORS, ServerError, TelegramError
from tgforge._generated.types import BotFullInfo, LinkPreviewOptions, Message, MessageId, Update
from tgforge.bot import (
    DEFAULT_BASE_URL,
    DEFAULT_CONNECT_BACKOFF,
    DEFAULT_CONNECT_RETRIES,
    DEFAULT_FLOOD_RETRIES,
    DEFAULT_MAX_RETRY_AFTER,
    AsyncBot,
    Bot,
)
from tgforge.state._storage import DEFAULT_MAX_RECORD_SIZE, DEFAULT_STATE_TTL, AsyncStorage, Storage
from tgforge.transport import UndecodableResult

__all__ = ["AsyncMockBot", "Call", "MockBot"]

_TOKEN: Final = "1234567890:MockBot-fake-token"  # noqa: S105 (a fake token; never sent anywhere)
"""The token of every mock bot: the bot id is ``1234567890``."""

_BOT_ID: Final = 1234567890

_FIRST_UPDATE_ID: Final = 1_000_000_000
"""The ``update_id`` of the first update ``feed_message`` / ``feed_callback_query`` make up: far from the small ids of
hand-written updates, which would otherwise be skipped as sent again (DEC-168)."""

_USERNAME: Final = "MockBot"
"""The username (and first name) of the bot user that ``get_me()`` answers."""

_BOT_USER: Final[dict[str, object]] = {"id": _BOT_ID, "is_bot": True, "first_name": _USERNAME, "username": _USERNAME}
"""``from`` of the synthesized messages: the bot itself."""

_ME: Final[dict[str, object]] = {
    **_BOT_USER,
    "can_join_groups": True,
    "can_read_all_group_messages": False,
    "supports_guest_queries": False,
    "supports_inline_queries": False,
    "needs_inline_query_location": False,
    "can_connect_to_business": False,
    "has_main_web_app": False,
    "has_topics_enabled": False,
    "allows_users_to_create_topics": False,
    "has_topic_sidebar": False,
    "can_manage_bots": False,
    "supports_join_request_queries": False,
}
"""The answer of ``get_me()`` unless one is set."""

_CHANNEL_ID: Final = -1001000000000
"""The chat id of a synthesized message sent to a ``chat_id="@username"``."""

_MESSAGE_OR_TRUE: Final[Any] = Message | Literal[True]
"""The return type of the edit methods: ``True`` for an inline message, else the edited ``Message``."""

_STATUS: Final = {
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    409: "Conflict",
    429: "Too Many Requests",
    500: "Internal Server Error",
}
"""The start of an error ``description`` per ``error_code``, as Telegram writes it."""

_SNAKE_NAME: Final = re.compile(r"[a-z][a-z0-9_]*")

_COMMAND: Final = re.compile(r"/[A-Za-z0-9_]{1,32}(?:@[A-Za-z0-9_]{1,32})?")
"""A leading ``/command`` or ``/command@username``: a ``bot_command`` entity in a fed message."""

_USER_ID: Final = 42
"""The default author of fed updates (and so the id of their private chat)."""

_GROUP_CHATS: Final[dict[str, tuple[int, str]]] = {
    "group": (-123456789, "Group"),
    "supergroup": (-1001234567890, "Supergroup"),
}
"""The default id and the title of a fed group / supergroup chat."""

_ChatType = Literal["private", "group", "supergroup"]
"""The chats a fed update can come from; a channel post goes through ``feed_update``."""

_CHAT_TYPES: Final = ("private", "group", "supergroup")

_fed_errors: contextvars.ContextVar[list[Exception] | None] = contextvars.ContextVar("tgforge_mock_fed", default=None)
"""While a ``feed_*`` call runs in this thread / task: the errors that no error handler took, raised when it ends."""

_answer_body: contextvars.ContextVar[bytes | None] = contextvars.ContextVar("tgforge_mock_answer", default=None)
"""The encoded answer of the request being sent in this thread / task, read by the fake transport."""

_Answer = Callable[[dict[str, Any]], object]
"""A set answer: called with the call's params, returns the result or raises the error."""


class Call(NamedTuple):
    """One request a mock bot made, in ``bot.calls``.

    ``method`` is the snake_case name (``"send_message"``; a shortcut is recorded as the method it sends, ``call()`` as
    its docs name in snake_case); ``params`` are the parameters by their docs names, as sent: the bot defaults filled
    in, ``None`` left out, an :class:`~tgforge.input_file.InputFile` kept as the object.
    """

    method: str
    """The Bot API method in snake_case (``"send_message"``)."""
    params: dict[str, Any]
    """The parameters as sent, by their docs names (``{"chat_id": 42, "text": "Hi"}``)."""


def _snake_case(method: str) -> str:
    """``sendMessage`` → ``send_message``."""
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", method).lower()


def _check_method(function: str, method: object) -> str:
    """``method`` if it is a snake_case method name, else ``TypeError`` / ``ValueError`` naming the right form."""
    if not isinstance(method, str):
        kind = type(method).__name__
        raise TypeError(f"{function}() takes the method name as a str, e.g. 'send_message', not {kind}")
    if not _SNAKE_NAME.fullmatch(method):
        raise ValueError(f"{function}() takes the snake_case method name, e.g. {_snake_case(method)!r}, not {method!r}")
    return method


def _type_name(return_type: Any) -> str:
    return getattr(return_type, "__name__", None) or repr(return_type).removeprefix("typing.")


def _telegram_error(cls: type[TelegramError]) -> TelegramError:
    """``cls`` built as from a Telegram answer: its ``error_code`` and a description it is chosen for."""
    for base in cls.__mro__:
        for code, pattern, named in NAMED_ERRORS:
            if named is base:
                return cls(code, f"{_STATUS[code]}: {pattern}")
        for code, coded in ERROR_CLASSES.items():
            if coded is base:
                return cls(code, _STATUS[code])
        if base is ServerError:
            return cls(500, _STATUS[500])
    return cls(400, _STATUS[400])


def _raiser(given: type[Exception] | Exception) -> _Answer:
    """The answer that raises ``given``: an instance as it is, a class built anew for each call."""
    error = cast("object", given)  # checked: an untyped caller may pass anything
    if isinstance(error, Exception):
        instance = error

        def raise_instance(params: dict[str, Any]) -> NoReturn:
            raise instance

        return raise_instance
    if not (isinstance(error, type) and issubclass(error, Exception)):
        raise TypeError(f"set_error() takes an exception class or instance, e.g. ChatNotFound, not {error!r}")
    if issubclass(error, TelegramError):
        telegram_error = error

        def raise_telegram_error(params: dict[str, Any]) -> NoReturn:
            raise _telegram_error(telegram_error)

        return raise_telegram_error
    try:
        error()
    except TypeError:
        raise TypeError(
            f"set_error() cannot create {error.__name__} without arguments: "
            f"pass an instance, e.g. {error.__name__}(...)"
        ) from None
    other = error

    def raise_other(params: dict[str, Any]) -> NoReturn:
        raise other()

    return raise_other


def _chat(chat_id: object) -> dict[str, object]:
    """The ``chat`` of a synthesized message sent to ``chat_id``."""
    if isinstance(chat_id, str):
        return {"id": _CHANNEL_ID, "type": "channel", "username": chat_id.removeprefix("@")}
    if not isinstance(chat_id, int):
        return {"id": 0, "type": "private"}
    if chat_id > 0:
        return {"id": chat_id, "type": "private"}
    return {"id": chat_id, "type": "supergroup" if str(chat_id).startswith("-100") else "group"}


def _fed_user(user_id: int, first_name: str, username: str | None) -> dict[str, object]:
    """``from`` of a fed update: a user, not a bot."""
    user: dict[str, object] = {"id": user_id, "is_bot": False, "first_name": first_name}
    if username is not None:
        user["username"] = username
    return user


def _fed_chat(
    function: str, chat_type: str, chat_id: int | None, user_id: int, first_name: str, username: str | None
) -> dict[str, object]:
    """The ``chat`` of a fed update: the user's private chat, or a group / supergroup (a default id unless given)."""
    if chat_type not in _CHAT_TYPES:
        raise ValueError(
            f"{function}() takes chat_type='private', 'group' or 'supergroup', not {chat_type!r}; "
            "feed a channel post with feed_update()"
        )
    if chat_type == "private":
        private_id = user_id if chat_id is None else chat_id
        if private_id <= 0:
            given = "user_id" if chat_id is None else "chat_id"
            raise ValueError(
                f"{function}() got {given}={private_id} for a private chat, whose id is the user's (positive); "
                "pass chat_type='group' or 'supergroup' for a negative chat id"
            )
        chat: dict[str, object] = {"id": private_id, "type": "private", "first_name": first_name}
        if username is not None:
            chat["username"] = username
        return chat
    default_id, title = _GROUP_CHATS[chat_type]
    if chat_id is not None and chat_id >= 0:
        raise ValueError(
            f"{function}() got chat_id={chat_id} for a {chat_type}, whose id is negative "
            f"(e.g. {default_id}); a positive id is a private chat"
        )
    return {"id": default_id if chat_id is None else chat_id, "type": chat_type, "title": title}


def _check_ids(function: str, user_id: int, chat_id: int | None) -> None:
    if not is_int(user_id):
        raise TypeError(f"{function}() takes user_id= as an int, not {type(user_id).__name__}")
    if chat_id is not None and not is_int(chat_id):
        raise TypeError(f"{function}() takes chat_id= as an int, not {type(chat_id).__name__}")


def _text_fields(text: str) -> dict[str, object]:
    """``text`` of a fed message, with the ``bot_command`` entity Telegram adds for a leading ``/command``."""
    if not is_instance(text, str):
        raise TypeError(f"feed_message() takes the message text as a str, not {type(text).__name__}")
    if not text:
        raise ValueError("feed_message() takes a non-empty text: Telegram never sends an empty message text")
    fields: dict[str, object] = {"text": text}
    command = _COMMAND.match(text)
    if command is not None:
        fields["entities"] = [{"type": "bot_command", "offset": 0, "length": command.end()}]
    return fields


@contextlib.contextmanager
def _feeding() -> Generator[None]:
    """The scope of a ``feed_*`` / ``flush_albums`` call: errors no error handler takes are collected, and the first
    one is raised when the dispatch is over (DEC-126)."""
    errors: list[Exception] = []
    token = _fed_errors.set(errors)
    try:
        yield
    finally:
        _fed_errors.reset(token)
    if errors:
        raise errors[0]


def _enc_hook(obj: Any) -> object:
    if isinstance(obj, str):  # a str subclass msgspec does not encode itself, e.g. tgforge.utils.html.Html
        return str.__str__(obj)
    raise TypeError(f"Encoding objects of type {type(obj).__name__} is unsupported")


_ENCODER: Final = msgspec.json.Encoder(enc_hook=_enc_hook)


_FILE_MARKER: Final = f"/file/bot{_TOKEN}/"
"""What precedes the ``file_path`` in the path of a file download of a mock bot (any ``base_url``)."""

_Files = Callable[[str], "bytes | None"]
"""The files a mock bot serves: the bytes set with ``set_file`` for a ``file_path``, else ``None``."""


def _respond(request: httpx.Request, files: _Files) -> httpx.Response:
    """The fake transport: the answer the mock bot prepared for this request, as a Bot API envelope, or the bytes of a
    file set with ``set_file`` for a file download (DEC-136)."""
    body = _answer_body.get()
    if body is not None:
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})
    _, marker, file_path = request.url.path.partition(_FILE_MARKER)
    data = files(file_path) if request.method == "GET" and marker else None
    if data is None:
        raise LookupError(
            f"MockBot answers Bot API calls and the files set with bot.set_file(file_id, data) only; this "
            f"{request.method} request (a file download?) has no answer"
        )
    return httpx.Response(200, content=data)


class _Transport(httpx.BaseTransport):
    def __init__(self, files: _Files) -> None:
        self._files = files

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        return _respond(request, self._files)


class _AsyncTransport(httpx.AsyncBaseTransport):
    def __init__(self, files: _Files) -> None:
        self._files = files

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        return _respond(request, self._files)


class _MockCore:
    """What both mock bots add: the recorded calls and the answers (DEC-125)."""

    calls: list[Call]
    """Every request made, in order; a plain list (``bot.calls.clear()`` forgets them)."""
    _seen_updates: SeenUpdates  # set by the bot's dispatcher (DEC-168)

    def _setup_mock(self) -> None:
        self.calls = []
        self._mock_lock = threading.Lock()
        self._standing: dict[str, _Answer] = {}
        self._queued: dict[str, collections.deque[_Answer]] = {}
        self._last_message_id = 0
        self._last_update_id = _FIRST_UPDATE_ID - 1
        self._last_query_id = 0
        self._file_paths: dict[str, str] = {}  # file_id -> its fake file_path
        self._file_data: dict[str, bytes] = {}  # file_path -> the bytes served

    def set_file(self, file_id: str, data: bytes) -> None:
        """Make the file ``file_id`` downloadable (DEC-136): ``get_file(file_id)`` answers a ``File`` (``file_size``
        ``len(data)``, a fake ``file_path``) and ``download()`` of that file id, its ``File`` or a received object
        with it (``PhotoSize``, ``Document``, …) returns ``data``, or writes it to ``save_to=``, through the real
        download path::

            bot.set_file("BQACAgIAAxkBAAIC", b"%PDF-1.7")
            assert bot.download("BQACAgIAAxkBAAIC") == b"%PDF-1.7"

        Setting a file id again replaces its bytes. An answer set for ``get_file`` with :meth:`set_answer` /
        :meth:`set_error` comes first; ``get_file`` of a file id nobody set still raises ``LookupError``. The
        ``get_file`` call is recorded in :attr:`calls`; the file request itself is not a Bot API call and is not.
        """
        if not is_instance(file_id, str) or not file_id:
            raise TypeError(f"set_file() takes the file_id as a non-empty str, not {file_id!r}")
        if not is_instance(data, bytes):
            given = type(data).__name__
            raise TypeError(f"set_file() takes the file contents as bytes (b'...', text.encode()), not {given}")
        with self._mock_lock:
            file_path = self._file_paths.setdefault(file_id, f"mock_files/file_{len(self._file_paths) + 1}")
            self._file_data[file_path] = data

    def _served_file(self, file_path: str) -> bytes | None:
        """The bytes set with :meth:`set_file` for ``file_path``, else ``None`` (the fake transport asks)."""
        with self._mock_lock:
            return self._file_data.get(file_path)

    def _set_file_answer(self, params: dict[str, Any]) -> dict[str, object] | None:
        """The ``get_file`` answer for a file id set with :meth:`set_file`, else ``None``."""
        file_id = params.get("file_id")
        with self._mock_lock:
            file_path = self._file_paths.get(file_id) if isinstance(file_id, str) else None
            if file_path is None:
                return None
            size = len(self._file_data[file_path])
        unique_id = file_path.rsplit("/", 1)[-1]
        return {"file_id": file_id, "file_unique_id": unique_id, "file_size": size, "file_path": file_path}

    def set_answer(
        self, method: str, result: Callable[[dict[str, Any]], object] | object, *, once: bool = False
    ) -> None:
        """Answer calls of ``method`` (snake_case, ``"get_chat"``) with ``result``, or with ``result(params)`` when it
        is a function of the call's params (a ``dict`` by docs names, as in :attr:`calls`).

        By default it holds for every later call; ``once=True`` queues it for the next call only. Queued answers
        (results and errors) are used first, in order, then the standing one, then the default. The result is sent
        through JSON and decoded into the method's return type, as Telegram's answer would be: a typed object, or
        a ``dict`` of the same JSON. A result that is not the return type raises ``TypeError`` at the call::

            bot.set_answer("get_chat_member", ChatMemberAdministrator(...))
            bot.set_answer("send_dice", lambda params: Message(...), once=True)
        """
        name = _check_method("set_answer", method)
        if callable(result):
            function: Callable[..., object] = result

            def answer(params: dict[str, Any]) -> object:
                return function(params)
        else:

            def answer(params: dict[str, Any]) -> object:
                return result

        self._add_answer(name, answer, once)

    def set_error(self, method: str, error: type[Exception] | Exception, *, once: bool = False) -> None:
        """Make calls of ``method`` (snake_case) raise ``error``: an exception class or instance.

        A ``TelegramError`` class is built as from a Telegram answer: ``set_error("send_message", ChatNotFound)``
        raises ``ChatNotFound`` with ``error_code`` 400, the description ``"Bad Request: chat not found"`` and its
        hint. Any other class is created without arguments; an instance is raised as it is. The error is raised as
        the call's answer, never retried. ``once=`` works as on :meth:`set_answer`::

            bot.set_error("send_message", BotBlocked, once=True)
        """
        self._add_answer(_check_method("set_error", method), _raiser(error), once)

    def _add_answer(self, method: str, answer: _Answer, once: bool) -> None:
        with self._mock_lock:
            if once:
                self._queued.setdefault(method, collections.deque()).append(answer)
            else:
                self._standing[method] = answer

    def _prepare(self, method: str, params: dict[str, Any], return_type: Any) -> bytes:
        """Record a call of ``method`` (docs name) with the params as sent and return its encoded answer envelope."""
        name = _snake_case(method)
        params = dict(params)  # a copy: the dict of the generated method is not kept
        with self._mock_lock:
            self.calls.append(Call(name, params))
            queue = self._queued.get(name)
            answer = queue.popleft() if queue else self._standing.get(name)
        result = self._default(name, params, return_type) if answer is None else answer(params)
        try:
            return _ENCODER.encode({"ok": True, "result": result})
        except TypeError as exc:
            raise TypeError(f"the answer set for {name} cannot be sent as JSON: {exc}") from None

    def _default(self, name: str, params: dict[str, Any], return_type: Any) -> object:
        """The answer of a call nothing was set for (DEC-125)."""
        if return_type == Literal[True] or return_type is bool:  # bool: the auto-answer's own call (DEC-126)
            return True
        if return_type is BotFullInfo:
            return _ME
        if return_type is MessageId:
            return {"message_id": self._next_message_id()}
        if return_type is Message or (return_type == _MESSAGE_OR_TRUE and "inline_message_id" not in params):
            return self._message(params)
        if return_type == _MESSAGE_OR_TRUE:
            return True
        if name == "get_file" and (file := self._set_file_answer(params)) is not None:
            return file
        raise LookupError(
            f"MockBot has no answer for {name} (it returns {_type_name(return_type)}): "
            f"call bot.set_answer({name!r}, result) before it"
        )

    def _message(self, params: dict[str, Any]) -> dict[str, object]:
        """A plausible ``Message`` for a call that sends or edits one: chat, text / caption and thread from params."""
        message_id = params.get("message_id")
        message: dict[str, object] = {
            "message_id": message_id if isinstance(message_id, int) else self._next_message_id(),
            "from": _BOT_USER,
            "date": int(time.time()),
            "chat": _chat(params.get("chat_id")),
        }
        for field in ("message_thread_id", "text", "caption"):
            if field in params:
                message[field] = params[field]
        return message

    def _next_message_id(self) -> int:
        with self._mock_lock:
            self._last_message_id += 1
            return self._last_message_id

    def _next_update_id(self) -> int:
        """The next id of a made-up update: from :data:`_FIRST_UPDATE_ID` on, an id already fed skipped (DEC-168)."""
        with self._mock_lock:
            self._last_update_id += 1
            while self._last_update_id in self._seen_updates:
                self._last_update_id += 1
            return self._last_update_id

    def _message_update(
        self, text: str, user_id: int, chat_id: int | None, chat_type: str, first_name: str, username: str | None
    ) -> dict[str, object]:
        """The update of ``feed_message`` (DEC-126)."""
        fields = _text_fields(text)
        _check_ids("feed_message", user_id, chat_id)
        chat = _fed_chat("feed_message", chat_type, chat_id, user_id, first_name, username)
        message: dict[str, object] = {
            "message_id": self._next_message_id(),
            "from": _fed_user(user_id, first_name, username),
            "date": int(time.time()),
            "chat": chat,
            **fields,
        }
        return {"update_id": self._next_update_id(), "message": message}

    def _callback_query_update(
        self,
        data: str,
        message: Message | None,
        user_id: int,
        chat_id: int | None,
        chat_type: str,
        first_name: str,
        username: str | None,
    ) -> dict[str, object]:
        """The update of ``feed_callback_query`` (DEC-126)."""
        if not is_instance(data, str):
            raise TypeError(f"feed_callback_query() takes the callback data as a str, not {type(data).__name__}")
        _check_ids("feed_callback_query", user_id, chat_id)
        if message is None:
            chat = _fed_chat("feed_callback_query", chat_type, chat_id, user_id, first_name, username)
            shown: object = {
                "message_id": self._next_message_id(),
                "from": _BOT_USER,
                "date": int(time.time()),
                "chat": chat,
                "reply_markup": {"inline_keyboard": [[{"text": data, "callback_data": data}]]},
            }
            chat_instance = chat["id"]
        elif is_instance(message, Message):
            shown = msgspec.to_builtins(message)
            chat_instance = message.chat.id
        else:
            kind = type(message).__name__
            raise TypeError(f"feed_callback_query() takes message= as a Message (e.g. one the bot sent), not {kind}")
        with self._mock_lock:
            self._last_query_id += 1
            query_id = str(self._last_query_id)
        query: dict[str, object] = {
            "id": query_id,
            "from": _fed_user(user_id, first_name, username),
            "message": shown,
            "chat_instance": str(chat_instance),
            "data": data,
        }
        return {"update_id": self._next_update_id(), "callback_query": query}


def _wrong_answer(method: str, return_type: Any, exc: UndecodableResult) -> TypeError:
    name = _snake_case(method)
    return TypeError(f"the answer set for {name} is not what it returns ({_type_name(return_type)}): {exc.reason}")


class MockBot(_MockCore, Bot):
    """A :class:`~tgforge.bot.Bot` that never leaves the process: for tests (DEC-115).

    Every method, shortcut, decorator and option of ``Bot``, with a fixed fake token (a token passed first is
    ignored, so ``MockBot(token)`` replaces ``Bot(token)``) and without
    ``client=`` / ``transport=`` (an in-process fake transport). Each request is recorded in :attr:`calls` and
    answered by :meth:`set_answer` / :meth:`set_error`, or by default: ``True`` for a method that returns ``True``, a
    ``Message`` for one that sends or edits a message (the chat and the text or caption from the params, an
    increasing ``message_id``), a ``MessageId`` for ``copy_message``, the bot user ``MockBot`` for ``get_me()``;
    any other method raises ``LookupError`` until an answer is set. :meth:`set_file` makes a file downloadable
    (``get_file`` and ``download()``). Updates reach the handlers through
    :meth:`feed_message`, :meth:`feed_callback_query` and :meth:`feed_update`, held albums through
    :meth:`flush_albums`::

        bot = MockBot()
        bot.send_message(42, "Hi")
        assert bot.calls[-1] == Call("send_message", {"chat_id": 42, "text": "Hi"})
    """

    def __init__(
        self,
        token: str | None = None,
        /,
        *,
        base_url: str = DEFAULT_BASE_URL,
        connect_retries: int = DEFAULT_CONNECT_RETRIES,
        connect_backoff: float = DEFAULT_CONNECT_BACKOFF,
        flood_retries: int = DEFAULT_FLOOD_RETRIES,
        max_retry_after: float = DEFAULT_MAX_RETRY_AFTER,
        rate_limit: bool = False,
        safe_edits: bool = True,
        auto_answer_callbacks: bool = True,
        collect_albums: bool = True,
        storage: Storage | None = None,
        state_ttl: float | None = DEFAULT_STATE_TTL,
        max_state_size: int | None = DEFAULT_MAX_RECORD_SIZE,
        parse_mode: str | None = None,
        link_preview: bool | None = None,
        link_preview_options: LinkPreviewOptions | None = None,
        protect_content: bool | None = None,
        disable_notification: bool | None = None,
    ) -> None:
        self._setup_mock()
        super().__init__(
            _TOKEN,
            base_url=base_url,
            transport=_Transport(self._served_file),
            connect_retries=connect_retries,
            connect_backoff=connect_backoff,
            flood_retries=flood_retries,
            max_retry_after=max_retry_after,
            rate_limit=rate_limit,
            safe_edits=safe_edits,
            auto_answer_callbacks=auto_answer_callbacks,
            collect_albums=collect_albums,
            storage=storage,
            state_ttl=state_ttl,
            max_state_size=max_state_size,
            parse_mode=parse_mode,
            link_preview=link_preview,
            link_preview_options=link_preview_options,
            protect_content=protect_content,
            disable_notification=disable_notification,
        )

    def feed_message(
        self,
        text: str,
        *,
        user_id: int = _USER_ID,
        chat_id: int | None = None,
        chat_type: _ChatType = "private",
        first_name: str = "User",
        username: str | None = None,
    ) -> None:
        """Dispatch a ``message`` update with ``text`` from the user ``user_id``, as Telegram would send it (DEC-126).

        The chat is the user's private chat by default; ``chat_type="group"`` / ``"supergroup"`` puts the message in a
        group (``chat_id=`` sets its id). A leading ``/command`` (``/start``, ``/start@MockBot``) gets the
        ``bot_command`` entity Telegram adds, so ``commands=`` matches. The update goes through middleware, filters,
        the handler and the conveniences right here, and this returns when the handler is done; an exception of a
        handler is raised out of here unless ``on_error`` takes it::

            bot.feed_message("/start", user_id=1)
            assert bot.calls[-1].method == "send_message"
        """
        self.feed_update(self._message_update(text, user_id, chat_id, chat_type, first_name, username))

    def feed_callback_query(
        self,
        data: str,
        *,
        message: Message | None = None,
        user_id: int = _USER_ID,
        chat_id: int | None = None,
        chat_type: _ChatType = "private",
        first_name: str = "User",
        username: str | None = None,
    ) -> None:
        """Dispatch a ``callback_query`` update: the user ``user_id`` pressed a button with callback ``data``
        (DEC-126).

        ``message`` is the message with the button (one the bot sent, e.g. returned by ``bot.send_message``); without
        it, a message of the bot in the chat of ``chat_id`` / ``chat_type`` (as on :meth:`feed_message`) holding that
        one button. Dispatched like :meth:`feed_message`; a matched handler that does not answer the query gets the
        auto-answer (``auto_answer_callbacks=True``), recorded as ``answer_callback_query``::

            bot.feed_callback_query("order:42:confirm", user_id=1)
        """
        update = self._callback_query_update(data, message, user_id, chat_id, chat_type, first_name, username)
        self.feed_update(update)

    def feed_update(self, data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None:
        """Dispatch any update: what :meth:`~tgforge.bot.Bot.process_update` takes (the JSON as ``bytes`` / ``str``,
        a ``dict``, or an :class:`~tgforge.types.Update`), in the calling thread (DEC-126).

        Unlike ``process_update``, an exception no error handler takes is raised out of here, so a failing handler
        fails the test; a body that cannot be decoded raises its :class:`~tgforge.errors.UndecodableUpdate` the same
        way. An album part is held (``collect_albums=True``): its album is dispatched by the ``feed_*`` call that
        brings its tenth part, or by :meth:`flush_albums`; nothing runs in the background. An update whose
        ``update_id`` was fed before is skipped, as Telegram's resend is by ``process_update`` (DEC-168); the updates
        :meth:`feed_message` and :meth:`feed_callback_query` make have ids from 1 000 000 000 up, apart from the
        small ids of hand-written updates.
        """
        with _feeding():
            self.process_update(data)

    def flush_albums(self) -> None:
        """Dispatch every album held now, oldest first, in the calling thread (DEC-126).

        Fed album parts (``collect_albums=True``) wait like on a real bot, where an album goes to the handler 1 s
        after its last part; this stands for that second passing. Each album reaches the handler once, as its first
        part with ``context.album`` holding the parts in order; errors are raised as by :meth:`feed_update`::

            for part in parts:
                bot.feed_update(part)
            bot.flush_albums()
        """
        with _feeding():
            for parts in self._albums.drain():
                self._dispatch_parts(parts)

    def _report(self, error: Exception, update: Update | None, slot: Any = None, source: str | None = None) -> None:
        errors = _fed_errors.get()
        if errors is not None and source is None and self._error_handler is None:
            errors.append(error)  # raised by the feed_* call when the dispatch is over (DEC-126)
            return
        super()._report(error, update, slot, source)

    def _ensure_album_timer(self) -> None:
        if _fed_errors.get() is None:  # a fed album waits for flush_albums() or its tenth part (DEC-126)
            super()._ensure_album_timer()

    def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        body = self._prepare(method, self._with_defaults(method, params), return_type)
        token = _answer_body.set(body)
        try:
            return super()._call(method, params, return_type)
        except UndecodableResult as exc:  # only a set answer can fail to decode (DEC-165)
            raise _wrong_answer(method, return_type, exc) from None
        finally:
            _answer_body.reset(token)


class AsyncMockBot(_MockCore, AsyncBot):
    """An :class:`~tgforge.bot.AsyncBot` that never leaves the process: :class:`MockBot` for ``asyncio``.

    The same recording and answers as :class:`MockBot` (:meth:`set_answer`, :meth:`set_error` and :meth:`set_file` are
    plain methods here too, an answer function a plain ``def``); the bot's methods are awaited::

        bot = AsyncMockBot()
        await bot.send_message(42, "Hi")
        assert bot.calls[-1].method == "send_message"
    """

    def __init__(
        self,
        token: str | None = None,
        /,
        *,
        base_url: str = DEFAULT_BASE_URL,
        connect_retries: int = DEFAULT_CONNECT_RETRIES,
        connect_backoff: float = DEFAULT_CONNECT_BACKOFF,
        flood_retries: int = DEFAULT_FLOOD_RETRIES,
        max_retry_after: float = DEFAULT_MAX_RETRY_AFTER,
        rate_limit: bool = False,
        safe_edits: bool = True,
        auto_answer_callbacks: bool = True,
        collect_albums: bool = True,
        storage: AsyncStorage | Storage | None = None,
        state_ttl: float | None = DEFAULT_STATE_TTL,
        max_state_size: int | None = DEFAULT_MAX_RECORD_SIZE,
        parse_mode: str | None = None,
        link_preview: bool | None = None,
        link_preview_options: LinkPreviewOptions | None = None,
        protect_content: bool | None = None,
        disable_notification: bool | None = None,
    ) -> None:
        self._setup_mock()
        super().__init__(
            _TOKEN,
            base_url=base_url,
            transport=_AsyncTransport(self._served_file),
            connect_retries=connect_retries,
            connect_backoff=connect_backoff,
            flood_retries=flood_retries,
            max_retry_after=max_retry_after,
            rate_limit=rate_limit,
            safe_edits=safe_edits,
            auto_answer_callbacks=auto_answer_callbacks,
            collect_albums=collect_albums,
            storage=storage,
            state_ttl=state_ttl,
            max_state_size=max_state_size,
            parse_mode=parse_mode,
            link_preview=link_preview,
            link_preview_options=link_preview_options,
            protect_content=protect_content,
            disable_notification=disable_notification,
        )

    async def feed_message(
        self,
        text: str,
        *,
        user_id: int = _USER_ID,
        chat_id: int | None = None,
        chat_type: _ChatType = "private",
        first_name: str = "User",
        username: str | None = None,
    ) -> None:
        """:meth:`MockBot.feed_message`, awaited: returns when the handler is done (DEC-126)."""
        await self.feed_update(self._message_update(text, user_id, chat_id, chat_type, first_name, username))

    async def feed_callback_query(
        self,
        data: str,
        *,
        message: Message | None = None,
        user_id: int = _USER_ID,
        chat_id: int | None = None,
        chat_type: _ChatType = "private",
        first_name: str = "User",
        username: str | None = None,
    ) -> None:
        """:meth:`MockBot.feed_callback_query`, awaited: returns when the handler is done (DEC-126)."""
        update = self._callback_query_update(data, message, user_id, chat_id, chat_type, first_name, username)
        await self.feed_update(update)

    async def feed_update(self, data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None:
        """:meth:`MockBot.feed_update`, awaited: dispatched in the calling task (DEC-126)."""
        with _feeding():
            await self.process_update(data)

    async def flush_albums(self) -> None:
        """:meth:`MockBot.flush_albums`, awaited: every album held is dispatched in the calling task (DEC-126)."""
        with _feeding():
            for parts in self._albums.drain():
                await self._dispatch_parts(parts)

    async def _report(
        self, error: Exception, update: Update | None, slot: Any = None, source: str | None = None
    ) -> None:
        errors = _fed_errors.get()
        if errors is not None and source is None and self._error_handler is None:
            errors.append(error)  # raised by the feed_* call when the dispatch is over (DEC-126)
            return
        await super()._report(error, update, slot, source)

    def _ensure_album_timer(self) -> None:
        if _fed_errors.get() is None:  # a fed album waits for flush_albums() or its tenth part (DEC-126)
            super()._ensure_album_timer()

    async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        body = self._prepare(method, self._with_defaults(method, params), return_type)
        token = _answer_body.set(body)
        try:
            return await super()._call(method, params, return_type)
        except UndecodableResult as exc:  # only a set answer can fail to decode (DEC-165)
            raise _wrong_answer(method, return_type, exc) from None
        finally:
            _answer_body.reset(token)
