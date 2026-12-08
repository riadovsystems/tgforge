"""Test bots without a network: :class:`MockBot` and :class:`AsyncMockBot` (DEC-115, DEC-125).

They are :class:`~tgforge.bot.Bot` and :class:`~tgforge.bot.AsyncBot` with every method, decorator and option, over an
in-process fake transport and a fixed fake token: no request ever leaves the process. Every request is recorded in
``bot.calls`` as a :class:`Call`, and answered by what the test set with ``bot.set_answer(method, result)`` /
``bot.set_error(method, error)``, or by a plausible default::

    from tgforge.testing import MockBot

    bot = MockBot(parse_mode="HTML")
    message = bot.send_message("Hi", chat_id=42)  # a synthesized Message in chat 42
    assert bot.calls[-1].method == "send_message"
    assert bot.calls[-1].params == {"chat_id": 42, "text": "Hi", "parse_mode": "HTML"}

    bot.set_error("send_message", ChatNotFound, once=True)  # the next send_message raises ChatNotFound
    bot.set_answer("get_chat", lambda params: ChatFullInfo(id=params["chat_id"], ...))

Not imported by ``import tgforge``: ``from tgforge.testing import MockBot``.
"""

from __future__ import annotations

import collections
import contextvars
import re
import threading
import time
from collections.abc import Callable
from typing import Any, Final, Literal, NamedTuple, NoReturn, cast

import httpx
import msgspec

from tgforge._generated.errors import ERROR_CLASSES, NAMED_ERRORS, ServerError, TelegramError
from tgforge._generated.types import BotFullInfo, LinkPreviewOptions, Message, MessageId
from tgforge.bot import (
    DEFAULT_BASE_URL,
    DEFAULT_CONNECT_BACKOFF,
    DEFAULT_CONNECT_RETRIES,
    DEFAULT_FLOOD_RETRIES,
    DEFAULT_MAX_RETRY_AFTER,
    AsyncBot,
    Bot,
)
from tgforge.state._storage import AsyncStorage, Storage

__all__ = ["AsyncMockBot", "Call", "MockBot"]

_TOKEN: Final = "1234567890:MockBot-fake-token"  # noqa: S105 (a fake token; never sent anywhere)
"""The token of every mock bot: the bot id is ``1234567890``."""

_BOT_ID: Final = 1234567890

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


def _enc_hook(obj: Any) -> object:
    if isinstance(obj, str):  # a str subclass msgspec does not encode itself, e.g. tgforge.utils.html.Html
        return str.__str__(obj)
    raise TypeError(f"Encoding objects of type {type(obj).__name__} is unsupported")


_ENCODER: Final = msgspec.json.Encoder(enc_hook=_enc_hook)


def _respond(request: httpx.Request) -> httpx.Response:
    """The fake transport: the answer the mock bot prepared for this request, as a Bot API envelope."""
    body = _answer_body.get()
    if body is None:
        raise LookupError(
            f"MockBot answers Bot API calls only; this {request.method} request (a file download?) has no answer"
        )
    return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})


class _Transport(httpx.BaseTransport):
    def handle_request(self, request: httpx.Request) -> httpx.Response:
        return _respond(request)


class _AsyncTransport(httpx.AsyncBaseTransport):
    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        return _respond(request)


class _MockCore:
    """What both mock bots add: the recorded calls and the answers (DEC-125)."""

    calls: list[Call]
    """Every request made, in order; a plain list (``bot.calls.clear()`` forgets them)."""

    def _setup_mock(self) -> None:
        self.calls = []
        self._mock_lock = threading.Lock()
        self._standing: dict[str, _Answer] = {}
        self._queued: dict[str, collections.deque[_Answer]] = {}
        self._last_message_id = 0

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
        if return_type == Literal[True]:
            return True
        if return_type is BotFullInfo:
            return _ME
        if return_type is MessageId:
            return {"message_id": self._next_message_id()}
        if return_type is Message or (return_type == _MESSAGE_OR_TRUE and "inline_message_id" not in params):
            return self._message(params)
        if return_type == _MESSAGE_OR_TRUE:
            return True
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


def _wrong_answer(method: str, return_type: Any, exc: msgspec.ValidationError) -> TypeError:
    name = _snake_case(method)
    return TypeError(f"the answer set for {name} is not what it returns ({_type_name(return_type)}): {exc}")


class MockBot(_MockCore, Bot):
    """A :class:`~tgforge.bot.Bot` that never leaves the process: for tests (DEC-115).

    Every method, shortcut, decorator and option of ``Bot``, with a fixed fake token (a token passed first is
    ignored, so ``MockBot(token)`` replaces ``Bot(token)``) and without
    ``client=`` / ``transport=`` (an in-process fake transport). Each request is recorded in :attr:`calls` and
    answered by :meth:`set_answer` / :meth:`set_error`, or by default: ``True`` for a method that returns ``True``, a
    ``Message`` for one that sends or edits a message (the chat and the text or caption from the params, an
    increasing ``message_id``), a ``MessageId`` for ``copy_message``, the bot user ``MockBot`` for ``get_me()``;
    any other method raises ``LookupError`` until an answer is set::

        bot = MockBot()
        bot.send_message("Hi", chat_id=42)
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
            transport=_Transport(),
            connect_retries=connect_retries,
            connect_backoff=connect_backoff,
            flood_retries=flood_retries,
            max_retry_after=max_retry_after,
            rate_limit=rate_limit,
            safe_edits=safe_edits,
            auto_answer_callbacks=auto_answer_callbacks,
            collect_albums=collect_albums,
            storage=storage,
            parse_mode=parse_mode,
            link_preview=link_preview,
            link_preview_options=link_preview_options,
            protect_content=protect_content,
            disable_notification=disable_notification,
        )

    def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        body = self._prepare(method, self._with_defaults(method, params), return_type)
        token = _answer_body.set(body)
        try:
            return super()._call(method, params, return_type)
        except msgspec.ValidationError as exc:  # only a set answer can fail to decode
            raise _wrong_answer(method, return_type, exc) from None
        finally:
            _answer_body.reset(token)


class AsyncMockBot(_MockCore, AsyncBot):
    """An :class:`~tgforge.bot.AsyncBot` that never leaves the process: :class:`MockBot` for ``asyncio``.

    The same recording and answers as :class:`MockBot` (:meth:`set_answer` and :meth:`set_error` are plain methods
    here too, an answer function a plain ``def``); the bot's methods are awaited::

        bot = AsyncMockBot()
        await bot.send_message("Hi", chat_id=42)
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
            transport=_AsyncTransport(),
            connect_retries=connect_retries,
            connect_backoff=connect_backoff,
            flood_retries=flood_retries,
            max_retry_after=max_retry_after,
            rate_limit=rate_limit,
            safe_edits=safe_edits,
            auto_answer_callbacks=auto_answer_callbacks,
            collect_albums=collect_albums,
            storage=storage,
            parse_mode=parse_mode,
            link_preview=link_preview,
            link_preview_options=link_preview_options,
            protect_content=protect_content,
            disable_notification=disable_notification,
        )

    async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        body = self._prepare(method, self._with_defaults(method, params), return_type)
        token = _answer_body.set(body)
        try:
            return await super()._call(method, params, return_type)
        except msgspec.ValidationError as exc:  # only a set answer can fail to decode
            raise _wrong_answer(method, return_type, exc) from None
        finally:
            _answer_body.reset(token)
