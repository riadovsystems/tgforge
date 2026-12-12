"""``BotCore``: the base of ``Bot`` / ``AsyncBot`` with everything they share that does no I/O (DEC-024, DEC-162):
the options and their checks, building a request (:mod:`~tgforge._core.requests`, :mod:`~tgforge._core.defaults`,
:mod:`~tgforge._core.splitting`), decoding the answer (:mod:`~tgforge._core.answers`), the retry decisions
(:mod:`~tgforge._core.retry`), the rate limiter's bookkeeping (:mod:`~tgforge._core.limiter`), the callback tracking
of the auto-answer (DEC-087, DEC-166), the state key of ``bot.state(...)`` (DEC-068) and the download URL (DEC-091).
What sends, reads or waits is written once in :mod:`tgforge._async.bot` and generated into :mod:`tgforge._sync.bot`
(DEC-162, DEC-180).
"""

from __future__ import annotations

import math
import threading
from typing import TYPE_CHECKING, Any, NoReturn

import httpx

from tgforge._checks import closest, is_instance, is_int, is_number
from tgforge._core import answers, retry
from tgforge._core.broadcast import is_broadcasting
from tgforge._core.context import payload_kind, payload_state_key_parts
from tgforge._core.defaults import NESTED_DEFAULTS, fill_nested, with_defaults
from tgforge._core.downloads import file_url
from tgforge._core.limiter import RateLimiter
from tgforge._core.requests import Attachments, Request, build_request
from tgforge._core.retry import Result, RetryAfter, RetryPolicy
from tgforge._core.splitting import split_requests
from tgforge._generated.methods import RATE_LIMITED_METHODS
from tgforge.state._record import state_key
from tgforge.transport import NetworkError, TimedOut, protect_token, redact_exception

if TYPE_CHECKING:
    from collections.abc import Callable

    import msgspec

    from tgforge._generated.errors import TelegramError, TooManyRequests
    from tgforge._generated.types import Update
    from tgforge.dispatcher import UndecodableUpdate
    from tgforge.transport import BadResponse

__all__ = ["BotCore", "bot_id"]


def bot_id(token: object) -> int:
    """The bot's numeric id: the part of ``token`` before the first ``:`` (public; part of every state key, DEC-082).

    Raises ``TypeError`` for a token that is not a ``str`` and ``ValueError`` for one without an integer id; the
    message never contains the token.
    """
    if not isinstance(token, str):
        raise TypeError(f"token must be a str, not {type(token).__name__}")
    number, colon, _ = token.partition(":")
    if not colon or not number.isascii() or not number.isdigit():
        raise ValueError(
            "token must be the bot token from @BotFather, '<bot id>:<secret>' with an integer bot id before the ':'"
        )
    return int(number)


class BotCore:
    """Request building and answer parsing shared by ``Bot`` and ``AsyncBot``; no I/O here (DEC-024).

    Holds the token, ``base_url`` and client ownership. A subclass creates its HTTP client, sends :meth:`_request`
    with it and passes the answer to :meth:`_decide` (or :meth:`_parse`), or an ``httpx.RequestError`` to
    :meth:`_retry_delay` and :meth:`_network_error`.
    """

    def __init__(
        self,
        token: str,
        base_url: str,
        *,
        client: object,
        transport: object,
        connect_retries: int,
        connect_backoff: float,
        flood_retries: int,
        max_retry_after: float,
        rate_limit: bool,
        safe_edits: bool,
        auto_answer_callbacks: bool,
        collect_albums: bool,
        defaults: dict[str, Any],
    ) -> None:
        if client is not None and transport is not None:
            raise ValueError("pass either client= or transport=, not both")
        if not is_int(connect_retries) or connect_retries < 0:
            raise ValueError(f"connect_retries must be an int >= 0 (0 switches retries off), not {connect_retries!r}")
        if not is_number(connect_backoff) or not math.isfinite(connect_backoff) or connect_backoff < 0:
            raise ValueError(f"connect_backoff must be a number of seconds >= 0, not {connect_backoff!r}")
        if not is_int(flood_retries) or flood_retries < 0:
            raise ValueError(f"flood_retries must be an int >= 0 (0 switches retries off), not {flood_retries!r}")
        if not is_number(max_retry_after) or not math.isfinite(max_retry_after) or max_retry_after < 0:
            raise ValueError(f"max_retry_after must be a number of seconds >= 0, not {max_retry_after!r}")
        if not is_instance(rate_limit, bool):
            raise TypeError(f"rate_limit= must be a bool, not {type(rate_limit).__name__}")
        if not is_instance(safe_edits, bool):
            raise TypeError(f"safe_edits= must be a bool, not {type(safe_edits).__name__}")
        if not is_instance(auto_answer_callbacks, bool):
            raise TypeError(f"auto_answer_callbacks= must be a bool, not {type(auto_answer_callbacks).__name__}")
        self._connect_retries = connect_retries
        self._connect_backoff = float(connect_backoff)
        self._flood_retries = flood_retries
        self._max_retry_after = float(max_retry_after)
        self._retry_policy = RetryPolicy(
            self._connect_retries, self._connect_backoff, self._flood_retries, self._max_retry_after
        )
        self._rate_limit = rate_limit
        self._rate_limiter = RateLimiter()
        self._safe_edits = safe_edits
        if not is_instance(collect_albums, bool):
            raise TypeError(f"collect_albums= must be a bool, not {type(collect_albums).__name__}")
        self._auto_answer_callbacks = auto_answer_callbacks
        self._collect_albums = collect_albums
        # callback query id -> answered, for the queries whose handler is running (DEC-087, DEC-103)
        self._pending_answers: dict[str, bool] = {}
        self._pending_answers_lock = threading.Lock()
        self._defaults = defaults
        self._nested_defaults = {name: value for name, value in defaults.items() if name in NESTED_DEFAULTS}
        self._bot_id = bot_id(token)
        self._token = token
        self._base_url = base_url.rstrip("/")
        self._owns_client = client is None
        self._data: dict[str, Any] = {}
        protect_token(token)
        super().__init__()  # the handler registry of the dispatcher next in the MRO

    def __repr__(self) -> str:
        return f"{type(self).__name__}(base_url={self._base_url!r})"

    if not TYPE_CHECKING:  # a type checker keeps reporting the misspelt name itself (DEC-127)

        def __getattr__(self, name: str) -> NoReturn:
            """Called only for a missing attribute: a misspelt public name gets the closest member in the message."""
            message = f"{type(self).__name__!r} object has no attribute {name!r}"
            if not name.startswith("_"):
                guess = closest(name, (member for member in dir(self) if not member.startswith("_")))
                if guess is not None:
                    error = AttributeError(f"{message}; did you mean bot.{guess}?")
                    # Python 3.12+ adds its own "Did you mean" to a printed traceback unless ``name`` and ``obj``
                    # are set; set (to ``None``), the hint is tgforge's alone, once (DEC-171)
                    error.name = None
                    error.obj = None
                    raise error
            raise AttributeError(message)

    def _expect_answer(self, query_id: str) -> None:
        """Track ``query_id`` while its update is dispatched: a successful ``answerCallbackQuery`` for it marks it
        answered (DEC-166)."""
        with self._pending_answers_lock:
            self._pending_answers[query_id] = False

    def _take_answer(self, query_id: str) -> bool:
        """Stop tracking ``query_id``; whether it was answered meanwhile (DEC-087)."""
        with self._pending_answers_lock:
            return self._pending_answers.pop(query_id, False)

    def _note_answer(self, method: str, params: dict[str, Any]) -> None:
        """Mark a tracked callback query answered after a successful ``answerCallbackQuery`` (any way of calling it)."""
        if method != "answerCallbackQuery" or not self._pending_answers:
            return
        query_id = params.get("callback_query_id")
        if isinstance(query_id, str):
            with self._pending_answers_lock:
                if query_id in self._pending_answers:
                    self._pending_answers[query_id] = True

    @property
    def data(self) -> dict[str, Any]:
        """A plain ``dict`` for objects the whole bot shares (a database pool, configuration), the same object for the
        bot's lifetime (DEC-070): kept in this process only, never written to the storage and not locked. Per-user
        dialog data is ``context.data``::

            bot.data["db"] = connect()

            @bot.on_message()
            def handle(message, context):
                context.bot.data["db"].save(message.text)
        """
        return self._data

    def _state_key(self, obj: object, user_id: int | None, chat_id: int | None) -> str:
        """The storage key ``bot.state(...)`` addresses: of the payload ``obj``, or of ``user_id`` in ``chat_id``
        (``user_id`` alone: the user's private chat) (DEC-068, DEC-073, DEC-075)."""
        if obj is not None:
            if user_id is not None or chat_id is not None:
                raise TypeError("bot.state() takes a payload or user_id= / chat_id=, not both")
            kind = payload_kind(obj)
            if kind is None:
                raise TypeError(
                    "bot.state() takes the payload of an update (a Message, a CallbackQuery, …) or "
                    f"user_id= / chat_id=, not {type(obj).__name__}"
                )
            parts = payload_state_key_parts(kind, obj)
            if parts is None:
                raise ValueError(
                    f"this {type(obj).__name__} has no state: it has no user, or it was sent on behalf of a chat "
                    "(sender_chat is set); state belongs to a user in a chat"
                )
            return state_key(self._bot_id, *parts)
        if user_id is None:
            if chat_id is not None:
                raise TypeError("bot.state(chat_id=…) needs user_id= too: state belongs to a user in a chat")
            raise TypeError("bot.state() takes the payload of an update or user_id= (and chat_id=)")
        for name, value in (("user_id", user_id), ("chat_id", chat_id)):
            if value is not None and not is_int(value):
                raise TypeError(f"bot.state() {name}= must be an int, not {type(value).__name__}")
        return state_key(self._bot_id, user_id if chat_id is None else chat_id, user_id)

    def _request(
        self, method: str, params: dict[str, Any], client_timeout: httpx.Timeout
    ) -> tuple[Request, Attachments | None]:
        """URL, body, headers and timeouts of a call of ``method`` with wire-named ``params``, the bot defaults filled
        in, and its files (:func:`~tgforge._core.requests.build_request`)."""
        protect_token(self._token)  # again: logging may have been reconfigured since the bot was created (DEC-032)
        params = self._with_defaults(method, params)
        return build_request(f"{self._base_url}/bot{self._token}/{method}", method, params, client_timeout)

    def _with_defaults(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        """``params`` with the bot defaults filled in where the call left the parameter out (DEC-084;
        :func:`~tgforge._core.defaults.with_defaults`)."""
        return with_defaults(self._defaults, self._nested_defaults, method, params)

    def _fill_nested(self, value: Any) -> Any:
        """``value``, or, if a default fills a field of a struct inside it, a copy as plain dicts and lists."""
        return fill_nested(self._nested_defaults, value)

    def _split_requests(self, method: str, params: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
        """The requests ``split=True`` turns a call of ``method`` into, in order (DEC-088;
        :func:`~tgforge._core.splitting.split_requests`)."""
        return split_requests(method, params, self._defaults.get("parse_mode"))

    def _parse(self, method: str, response: httpx.Response, return_type: Any) -> Any:
        """``result`` of a Bot API answer (:func:`~tgforge._core.answers.parse`)."""
        return answers.parse(method, response, return_type, self._token)

    def _decide(self, method: str, response: httpx.Response, return_type: Any, attempt: int) -> Result | RetryAfter:
        """The result of the answer to attempt number ``attempt`` of a call, the pause before sending it again, or the
        error raised (:func:`~tgforge._core.retry.decide`)."""
        return retry.decide(
            self._retry_policy,
            method,
            response,
            return_type,
            attempt,
            token=self._token,
            broadcasting=self._broadcasting(),
        )

    def _decode_updates(self, result: msgspec.Raw) -> list[Update]:
        """The updates of a ``getUpdates`` result, decoded one by one
        (:func:`~tgforge._core.answers.decode_updates`)."""
        return answers.decode_updates(result, self._token)

    def _decode_update(
        self, raw: bytes | msgspec.Raw, body: object, where: str, done: str
    ) -> tuple[Update | None, UndecodableUpdate | None]:
        """One update from its JSON ``raw`` (:func:`~tgforge._core.answers.decode_update`)."""
        return answers.decode_update(raw, body, where, done, self._token)

    def _undecodable_update(
        self, error: Exception, update_id: int | None, payload: Any, where: str, done: str
    ) -> tuple[Update | None, UndecodableUpdate]:
        """The kind-less update and the ``UndecodableUpdate`` of an update that failed to decode
        (:func:`~tgforge._core.answers.undecodable_update`)."""
        return answers.undecodable_update(error, update_id, payload, where, done, self._token)

    def _bad_response(self, method: str, response: httpx.Response, reason: str) -> BadResponse:
        return answers.bad_response(method, response, reason, self._token)

    def _file_url(self, file_path: str) -> str:
        """The download URL of ``file_path`` (from ``getFile``); it contains the token, so it never leaves the bot
        (DEC-032, DEC-091)."""
        return file_url(self._base_url, self._token, file_path)

    def _download_error(self, response: httpx.Response) -> TelegramError | BadResponse:
        """The error for a download answered with a status other than 2xx (body already read)
        (:func:`~tgforge._core.answers.download_error`, DEC-136)."""
        return answers.download_error(response, self._token)

    def _redact(self, exc: BaseException) -> None:
        """Remove the token from an exception raised while sending (an event hook's, a transport's), in place."""
        redact_exception(exc, self._token)

    def _retry_delay(self, method: str, exc: httpx.RequestError, attempt: int) -> float | None:
        """The pause before sending again after ``exc`` ended attempt number ``attempt``, or ``None`` to raise ``exc``
        (DEC-045; :func:`~tgforge._core.retry.connect_delay`)."""
        return retry.connect_delay(self._retry_policy, method, exc, attempt, self._token)

    def _rate_delay(self, method: str, params: dict[str, Any], clock: Callable[[], float]) -> float:
        """The pause before sending ``method``: booked in the rate limiter at the time of ``clock`` when the method
        sends a message into a chat (``RATE_LIMITED_METHODS``) and ``rate_limit=True`` or this bot's ``broadcast()``
        makes the call, else ``0`` (DEC-085, DEC-092)."""
        if method not in RATE_LIMITED_METHODS or not (self._rate_limit or self._broadcasting()):
            return 0.0
        return self._rate_limiter.reserve(params.get("chat_id"), clock)

    def _flood_delay(self, method: str, exc: TooManyRequests, retry_number: int) -> float | None:
        """The pause before sending again a request refused with ``exc``, as retry number ``retry_number``, or
        ``None`` to raise ``exc`` (DEC-085; :func:`~tgforge._core.retry.flood_delay`)."""
        return retry.flood_delay(self._retry_policy, method, exc, retry_number, broadcasting=self._broadcasting())

    def _broadcasting(self) -> bool:
        """This bot's ``broadcast()`` runs in the current context (DEC-113)."""
        return is_broadcasting(self)

    def _broadcast_delay(self, exc: TooManyRequests, retry_number: int) -> float | None:
        """The pause before ``broadcast()`` sends to the same chat again after ``exc``, or ``None`` when the chat goes
        to ``failed`` (DEC-092; :func:`~tgforge._core.retry.broadcast_delay`)."""
        return retry.broadcast_delay(self._retry_policy, exc, retry_number)

    def _network_error(self, method: str, exc: httpx.RequestError, attempts: int) -> NetworkError:
        """The ``NetworkError`` (``TimedOut`` for a timeout) for an ``httpx`` failure, with the token redacted.

        ``attempts`` is how many times the request was tried; more than one is said in the message.
        """
        redact_exception(exc, self._token)
        error_class = TimedOut if isinstance(exc, httpx.TimeoutException) else NetworkError
        reason = str(exc) or "no details"
        tries = f" (after {attempts} attempts)" if attempts > 1 else ""
        return error_class(method, f"{type(exc).__name__}: {reason}{tries}")
