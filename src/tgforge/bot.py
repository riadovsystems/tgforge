"""``Bot`` and ``AsyncBot``: the transport behind the generated ``Methods`` / ``AsyncMethods`` (DEC-017, DEC-031).

Every generated method builds its wire-named parameters and calls ``_call``, which encodes them as a JSON body with
``msgspec`` (``multipart/form-data`` when a parameter is an :class:`~tgforge.input_file.InputFile`, DEC-025, or holds
one nested in a struct, sent as ``attach://<name>``, DEC-027),
POSTs them to ``<base_url>/bot<token>/<method>``, reads the ``{"ok": …, "result": …}`` envelope and decodes
``result`` into the method's return type with :func:`tgforge._generated.types.dec_hook` (DEC-016, DEC-022).
Both bots share that code in ``_BotCore``; only the HTTP call differs (DEC-024).

Shortcuts such as ``bot.reply_to(message, "text")`` or ``bot.answer_callback(callback_query, text="Done")`` are
generated into the same mixins from ``spec/overrides.yaml``: each reads its target (chat, message, query id) from the
object passed first and calls one generated method by keyword, under the same name and signature on both bots
(DEC-034, DEC-036).

:meth:`Bot.call` / :meth:`AsyncBot.call` send any method by its docs name through the same ``_call`` (DEC-028).

The bot's defaults (``Bot(token, parse_mode="HTML", link_preview=False, …)``) fill the parameters a call leaves out,
at the top level and in the structs inside it, while the request is built; the tables of where they apply are generated
(``DEFAULTABLE``, ``DEFAULTABLE_FIELDS``, ``PARSE_MODE_ENTITIES``, DEC-084).

Handlers are registered with the generated ``on_<kind>`` decorators (``@bot.on_message()``), plain methods on both bots:
``Bot`` takes plain ``def`` handlers, ``AsyncBot`` ``async def`` ones (DEC-041, DEC-052); :mod:`tgforge.dispatcher`
keeps the registry and runs the first matching handler of an update. ``bot.include(router)`` adds the handlers of a
:class:`tgforge.router.Router` at that point, checking their kind (DEC-058).

``getUpdates`` results are decoded one update at a time: an update that fails to decode does not fail the batch, it
becomes a kind-less ``Update(update_id=…)`` and is logged (DEC-029), and the dispatcher reports it to the error
handler (``@bot.on_error``) as an :class:`~tgforge.errors.UndecodableUpdate` after the batch (DEC-044). Exceptions
from handlers, filters and middleware go to the same error handler, or are logged; dispatching continues.

``bot.run_polling()`` (awaited on ``AsyncBot``) receives updates with long polling and dispatches them until
``bot.stop_polling()``; ``allowed_updates`` follows the registered handlers, failures that time heals are retried with
backoff, ``Unauthorized`` and ``Conflict`` end it (DEC-046, DEC-062). Updates are handled by ``workers=2`` threads
(``Bot``) or tasks (``AsyncBot``) at a time; stopping, Ctrl+C included, waits for the handlers in flight and confirms
the handled updates (DEC-047, DEC-063).

For a webhook served by a web framework, ``bot.process_update(body)`` (awaited on ``AsyncBot``) dispatches one update
from the request body (bytes, ``str``, a decoded ``dict`` or an ``Update``) in the caller's thread or task, and
:func:`tgforge.webhook.check_secret_token` checks the ``X-Telegram-Bot-Api-Secret-Token`` header (DEC-048, DEC-064).
Without one, ``bot.run_webhook(url)`` (awaited on ``AsyncBot``) serves the webhook itself with the standard library
until ``bot.stop_webhook()``, with the same workers and graceful shutdown (DEC-065).

State lives in the bot's ``storage=`` (:class:`~tgforge.state.MemoryStorage` by default): ``bot.state(message)`` or
``bot.state(user_id=…, chat_id=…)`` returns a handle on one user's state and data in one chat (DEC-068, DEC-070,
DEC-075). Inside a handler that declares the context (``def handler(message, context)``), ``context.state`` and
``context.data`` are the same values of the update's author, read once and saved after the handler returns (DEC-070,
DEC-076); two updates of one author using them do not interleave (a per-key lock, DEC-072, DEC-078), while
``bot.state(...)`` takes no lock. On ``AsyncBot`` declaring the context alone takes that lock, so the updates of one
author are handled one after another there; slow work goes to ``bot.run_in_background(...)`` (DEC-097). ``bot.data``
is a plain ``dict`` for objects the whole bot shares, never stored.

An error answer raises the ``TelegramError`` subclass from ``error_for`` (DEC-020); a network failure, a timeout or an
answer that is not an envelope raises a :class:`tgforge.transport.TransportError` (DEC-023); an ``ok`` answer whose
result does not decode into the return type raises :class:`~tgforge.errors.UndecodableResult` (the call was done, the
answer is unreadable; never retried, DEC-165). Only a request that never
left the bot is retried (``connect_retries=``, DEC-045): ``httpx.ConnectError`` (connection refused or reset while
connecting, DNS failure), ``httpx.ConnectTimeout`` and ``httpx.PoolTimeout``. Nothing else is: not a read or write
timeout, not a connection lost during the request, not a protocol error, not ``BadResponse``. Of the error answers
only ``TooManyRequests`` (429, flood control: Telegram did not process the request) is sent again, after exactly its
``retry_after`` (``flood_retries=``, ``max_retry_after=``, DEC-085); never on ``getUpdates``, which polling retries
itself. A ``ServerError`` (5xx) is never retried: Telegram may have executed the call before the answer failed.

``rate_limit=True`` (off by default) paces the calls that send a message into a chat (``RATE_LIMITED_METHODS``) with
an in-process limiter: at most 1 message per second per chat, 20 per minute per group or channel and 30 in any
second across the bot (DEC-085, DEC-101). It does not coordinate several processes.

``safe_edits=True`` (the default) makes the edit shortcuts (``edit_text``, ``edit_caption``, ``edit_media``,
``edit_reply_markup``) return the message they were given instead of raising ``MessageNotModified``;
``edit_text(..., fallback="send")`` sends the text as a new message when the message is gone or cannot be edited
(DEC-086). The generated ``edit_message_*`` methods are never changed.

``split=True`` on ``send_message``, the captioned ``send_<media>`` methods (``SPLITTABLE``) and ``reply_to`` /
``answer_to`` sends a text over 4096 characters (a caption over 1024) as several messages and returns them as a list:
cut by :mod:`tgforge._split` in the effective parse mode (the call's, else the bot default; HTML, plain text or
entities), each part one call with the defaults, limiter and retries (DEC-088, DEC-106).

``auto_answer_callbacks=True`` (the default) sends an empty ``answerCallbackQuery`` after a matched handler of a
callback query that did not answer it; no matching handler, nothing is sent (DEC-087).

``collect_albums=True`` (the default) holds the parts of an album (messages with a ``media_group_id``) and dispatches
them once, the first part as the payload and all of them in ``context.album`` (DEC-089, :mod:`tgforge.dispatcher`).

The token is in every request URL, so it is kept out of what leaves the bot: exception messages and the ``request`` of
chained ``httpx`` errors, and the ``httpx`` / ``httpcore`` log records (:func:`tgforge.transport.protect_token`). The
library never returns or logs a URL that contains the token (DEC-032).

``bot.deep_link(payload)`` (awaited on ``AsyncBot``) builds a ``https://t.me/<username>?start=<payload>`` link from the
cached ``get_me()``; the payload comes back as ``message.start_payload`` of the ``/start`` message (DEC-090, DEC-110).

``bot.download(file)`` (awaited on ``AsyncBot``) returns the bytes of a received file; ``save_to=`` streams it to a path
or a binary file object instead. The file URL, which contains the token, is built and used inside the bot only
(DEC-091, DEC-111).

``bot.broadcast(chat_ids, send)`` or ``bot.broadcast(chat_ids, copy=message)`` (awaited on ``AsyncBot``) sends to
many chats one after another, paced by the rate limiter whatever ``rate_limit=`` says, waits out each 429 in full and
retries that chat, and returns a :class:`~tgforge.utils.broadcast.BroadcastReport` of the chats sent to, blocked and
failed (DEC-092, DEC-113). An exception that is not an API or transport error stops it and carries the report so far
as its ``broadcast_report`` attribute.

``bot.run_in_background(function, *args)`` (a plain method on both bots) runs slow work outside the update: a plain
``def`` in a thread of its own on ``Bot`` (a ``Future`` back), an ``async def`` as a task on ``AsyncBot``; it holds no
state lock, its exception goes to the error handler with ``update=None``, and shutdown and ``close_client()`` wait for
it (DEC-094, DEC-112). ``throttle=N`` on a decorator and ``@bot.on_throttled`` are in :mod:`tgforge.dispatcher`
(DEC-093, DEC-114); markup and keyboard helpers in :mod:`tgforge.utils` (DEC-095).

Every automatic convenience has an off switch (ROADMAP requirement 7): ``safe_edits=False``,
``auto_answer_callbacks=False``, ``collect_albums=False``, ``flood_retries=0`` and no defaults give exactly the requests
of the plain Bot API calls; ``rate_limit=`` is off unless asked for.
"""

from __future__ import annotations

import asyncio
import bisect
import contextlib
import contextvars
import functools
import io
import logging
import math
import os
import re
import secrets
import threading
import time
from collections.abc import Awaitable, Callable, Iterable
from pathlib import PureWindowsPath
from types import TracebackType
from typing import IO, TYPE_CHECKING, Any, Final, NamedTuple, NoReturn, Protocol, TypeVar, cast, overload
from urllib.parse import quote

import httpx
import msgspec

from tgforge._checks import closest, is_instance, is_int, is_number
from tgforge._generated import types as _types
from tgforge._generated.errors import (
    BotBlocked,
    BotKicked,
    CantInitiateConversation,
    ChatNotFound,
    TelegramError,
    TooManyRequests,
    UserDeactivated,
    error_for,
)
from tgforge._generated.handlers import AsyncHandlers, Handlers
from tgforge._generated.methods import (
    DEFAULTABLE,
    DEFAULTABLE_FIELDS,
    PARSE_MODE_ENTITIES,
    RATE_LIMITED_METHODS,
    SEND_MESSAGE_PARAMETERS,
    SPLITTABLE,
    AsyncMethods,
    Methods,
    drop_none,
)
from tgforge._generated.types import File, LinkPreviewOptions, Message, ResponseParameters, Update, dec_hook
from tgforge._split import split_entities, split_html, split_text
from tgforge.dispatcher import (
    AsyncDispatcher,
    SyncDispatcher,
    UndecodableUpdate,
    payload_kind,
    payload_state_key_parts,
    sync_result,
)
from tgforge.filters import qualified_name
from tgforge.input_file import InputFile
from tgforge.state._handle import AsyncStateHandle, StateHandle, async_storage, sync_storage
from tgforge.state._memory import MemoryStorage
from tgforge.state._record import state_key
from tgforge.state._storage import AsyncStorage, Storage
from tgforge.transport import (
    BadResponse,
    NetworkError,
    TimedOut,
    TransportError,
    UndecodableResult,
    protect_token,
    redact_exception,
    redact_token,
)
from tgforge.utils.broadcast import BroadcastReport

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_CONNECT_BACKOFF",
    "DEFAULT_CONNECT_RETRIES",
    "DEFAULT_FLOOD_RETRIES",
    "DEFAULT_MAX_RETRY_AFTER",
    "DEFAULT_TIMEOUT",
    "AsyncBot",
    "Bot",
]

_ChatIdT = TypeVar("_ChatIdT", bound=int | str)
"""The chat ids of a broadcast: ``send`` takes what ``chat_ids`` holds (``int`` ids, ``@channel`` names or both)."""

DEFAULT_BASE_URL: Final = "https://api.telegram.org"
"""The public Bot API server. Pass ``base_url=`` to use a local Bot API server instead."""

DEFAULT_TIMEOUT: Final = httpx.Timeout(30.0, connect=10.0)
"""Timeouts of the HTTP client the bot creates; ``getUpdates`` adds its own long-polling ``timeout`` to ``read``."""

DEFAULT_CONNECT_RETRIES: Final = 3
"""How many times a request that never left the bot is sent again (``connect_retries=``, DEC-045)."""

DEFAULT_CONNECT_BACKOFF: Final = 0.5
"""Seconds before the first such retry, doubled before each next one (``connect_backoff=``, DEC-045)."""

DEFAULT_FLOOD_RETRIES: Final = 3
"""How many times a call refused with ``TooManyRequests`` is sent again (``flood_retries=``, DEC-085)."""

DEFAULT_MAX_RETRY_AFTER: Final = 60.0
"""The longest ``retry_after`` (seconds) the bot waits out; a longer one is raised at once (``max_retry_after=``)."""

_OFF_SWITCHES: Final[dict[str, object]] = {
    "safe_edits": False,
    "auto_answer_callbacks": False,
    "collect_albums": False,
    "flood_retries": 0,
}
"""The automatic conveniences that are on by default and the option value that switches each off (ROADMAP
requirement 7); the docs list them from here (DEC-120)."""

_NOT_FLOOD_RETRIED: Final = frozenset({"getUpdates"})
"""Methods whose ``TooManyRequests`` is raised at once: polling retries ``getUpdates`` itself (DEC-062, DEC-085)."""

_GONE: Final = (BotBlocked, UserDeactivated, BotKicked, ChatNotFound, CantInitiateConversation)
"""Errors that put a chat in ``BroadcastReport.blocked``: the user blocked the bot or is gone, or the bot cannot write
there (DEC-092). With ``copy=``, ``ChatNotFound`` goes to ``failed`` instead: it may name the source chat (DEC-113)."""


class _BroadcastScope:
    """One running ``broadcast()``: its bot, and whether it still runs (cleared when it ends, DEC-113)."""

    __slots__ = ("active", "bot")

    def __init__(self, bot: object) -> None:
        self.bot = bot
        self.active = True


_broadcasting: contextvars.ContextVar[_BroadcastScope | None] = contextvars.ContextVar(
    "tgforge_broadcasting", default=None
)
"""The ``broadcast()`` running in this context: while its scope is active, the bot's requests are paced and skip the
flood retry of ``_call`` (DEC-092, DEC-113). A context variable, so the ``send`` function's own calls are covered and
nothing else is; work that copied the context (``run_in_background``) and outlives the broadcast sees the scope
inactive."""

_MAX_CONNECT_DELAY: Final = 30.0
"""The longest pause before a retry of a request that never left the bot."""

_UNSENT_ERRORS: Final = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
"""``httpx`` errors raised before the request was sent: the only ones that are retried (DEC-045)."""

# The pauses before retries, looked up at call time: tests replace them so that nothing really waits.
_sleep = time.sleep
_async_sleep = asyncio.sleep
# The rate limiter's clock, looked up at call time: tests replace it with a fake one.
_monotonic = time.monotonic


class _Limit(NamedTuple):
    """A GCRA limit of the rate limiter: one message every ``interval`` seconds, ``burst`` of them at once.

    In any window of ``W`` seconds it lets through at most ``burst - 1 + W / interval`` messages (DEC-101).
    """

    interval: float
    burst: int


_CHAT_LIMIT: Final = _Limit(1.0, 1)
"""Messages into one chat: 1 per second, no burst (at most 1 in any second, DEC-101)."""

_GROUP_LIMIT: Final = _Limit(60.0 / 18.0, 3)
"""Messages into one group or channel (a negative or ``@username`` ``chat_id``): 3 at once, then one every 60/18 s,
so at most 3 - 1 + 18 = 20 in any minute."""

_BOT_PER_SECOND: Final = 30
"""Messages of the whole bot in any one-second window (a sliding window of booked moments, not GCRA, DEC-101)."""

_BOT_WINDOW: Final = 1.0

_PRUNE_AT: Final = 1024
"""How many chats the limiter keeps before dropping the ones that are idle again."""


def _limiter_chat(chat_id: object) -> int | str | None:
    """The chat ``chat_id`` names, as the limiter keys it: an integer given as a ``str`` (``"-100123"``) becomes the
    ``int``; an ``@username`` stays a ``str``; anything else is ``None`` (no chat to pace)."""
    if isinstance(chat_id, bool) or not isinstance(chat_id, (int, str)):
        return None
    if isinstance(chat_id, str):
        digits = chat_id[1:] if chat_id.startswith("-") else chat_id
        if digits.isascii() and digits.isdigit():
            return int(chat_id)
    return chat_id


class _RateLimiter:
    """The in-process pacing of messages sent by one bot (DEC-085, DEC-101): ``rate_limit=True`` and ``broadcast()``.

    Each chat, and each group or channel, is a GCRA ("virtual scheduling") bucket: a key's *theoretical arrival time*
    moves ``interval`` later per message, and a message may go once it is at most ``(burst - 1) * interval`` ahead of
    the clock. The bot-wide limit is a sorted list of the booked moments of the last second and the future, with the
    open intervals that full one-second windows block: a message takes the earliest moment its chat allows at which
    every one-second window around it still has room, so a backlog in one chat never delays another chat.
    :meth:`reserve` books that moment and returns how long to wait; the caller waits outside the lock (``time.sleep``
    or ``asyncio.sleep``), so waiting holds nothing others need, and callers from many threads or tasks are booked one
    after another. The lock is held only to book (no I/O, no await, ``O(log n)``), so it is a ``threading.Lock`` on
    both bots. A booked moment is not given back if the caller then gives up (a task cancelled while waiting): the
    limiter errs on the slow side. Chats idle again are forgotten, so memory follows the chats active in the last
    seconds, not every chat ever seen. Nothing is shared between processes.
    """

    def __init__(self, clock: Any = None) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        self._next: dict[tuple[str, int | str], float] = {}
        self._booked: list[float] = []
        self._blocked_lows: list[float] = []
        self._blocked_highs: list[float] = []
        self._prune_at = _PRUNE_AT

    def reserve(self, chat_id: object) -> float:
        """Books a message into ``chat_id`` (``None``: the bot-wide limit only); returns the seconds to wait first."""
        chat = _limiter_chat(chat_id)
        limits: list[tuple[tuple[str, int | str], _Limit]] = []
        if chat is not None:
            limits.append((("chat", chat), _CHAT_LIMIT))
            if isinstance(chat, str) or chat < 0:
                limits.append((("group", chat), _GROUP_LIMIT))
        with self._lock:
            now = (self._clock or _monotonic)()
            start = now
            for key, limit in limits:
                start = max(start, self._next.get(key, now) - (limit.burst - 1) * limit.interval)
            start = self._bot_moment(now, start)
            for key, limit in limits:
                self._next[key] = max(self._next.get(key, now), start) + limit.interval
            if len(self._next) > self._prune_at:
                self._next = {key: moment for key, moment in self._next.items() if moment > now}
                self._prune_at = max(_PRUNE_AT, 2 * len(self._next))
        return start - now

    def _bot_moment(self, now: float, start: float) -> float:
        """Books and returns the earliest moment from ``start`` on at which no window ``[s, s + 1)`` holding it has
        :data:`_BOT_PER_SECOND` booked messages yet, in ``O(log n)`` plus the list inserts (DEC-101).

        A window holding ``t`` starts in ``(t - 1, t]``. It is full exactly when it holds ``_BOT_PER_SECOND``
        consecutive booked moments ``x[i] … x[i + 29]`` with ``x[i + 29] - x[i] < 1``, and such a run lies in some
        window holding ``t`` exactly when ``x[i + 29] - 1 < t < x[i] + 1``. So every full run blocks one open interval
        of moments; the limiter keeps the union of those intervals, merged where they overlap (intervals that only
        touch stay apart: their common end is free). The answer is ``start``, or the end of the blocked interval that
        holds it. Booking a moment can only make the runs that contain it full, so at most ``_BOT_PER_SECOND``
        intervals are added per booking.
        """
        booked, lows, highs = self._booked, self._blocked_lows, self._blocked_highs
        # Nothing at or before now - 1 is in a window holding a moment >= now, and no interval ending by now matters.
        del booked[: bisect.bisect_right(booked, now - _BOT_WINDOW)]
        gone = bisect.bisect_right(highs, now)
        del lows[:gone], highs[:gone]
        moment = start
        index = bisect.bisect_right(highs, moment)  # the first interval ending after the moment
        if index < len(lows) and lows[index] < moment:
            moment = highs[index]  # the next interval starts at or after this end: merged ones never touch inside
        position = bisect.bisect_right(booked, moment)
        booked.insert(position, moment)
        run = _BOT_PER_SECOND - 1
        for first in range(max(0, position - run), min(position, len(booked) - 1 - run) + 1):
            if booked[first + run] < booked[first] + _BOT_WINDOW:  # not a difference: x + 1 - x may be < 1
                self._block(booked[first + run] - _BOT_WINDOW, booked[first] + _BOT_WINDOW)
        return moment

    def _block(self, low: float, high: float) -> None:
        """Adds the open interval ``(low, high)`` to the blocked ones, merging those it overlaps."""
        lows, highs = self._blocked_lows, self._blocked_highs
        first = bisect.bisect_right(highs, low)  # intervals ending after low …
        last = bisect.bisect_left(lows, high, lo=first)  # … and starting before high overlap it
        if first < last:
            low = min(low, lows[first])
            high = max(high, highs[last - 1])
        lows[first:last] = [low]
        highs[first:last] = [high]


class _Envelope(msgspec.Struct):
    """A Bot API answer: ``result`` on success, ``error_code`` / ``description`` / ``parameters`` on failure."""

    ok: bool
    result: msgspec.Raw = msgspec.field(default_factory=msgspec.Raw)
    error_code: int = 0
    description: str = ""
    parameters: ResponseParameters | None = None


_ENVELOPE_DECODER: Final = msgspec.json.Decoder(_Envelope)

_logger: Final = logging.getLogger(__name__)


class _UpdateId(msgspec.Struct):
    """Only the ``update_id`` of an update, read when the whole update fails to decode (DEC-029)."""

    update_id: int


_UPDATES: Final = list[Update]
"""The return type of ``getUpdates``, whose result is decoded per update (DEC-029)."""

_RAW_LIST_DECODER: Final = msgspec.json.Decoder(list[msgspec.Raw])
_UPDATE_DECODER: Final = msgspec.json.Decoder(Update, dec_hook=dec_hook)
_UPDATE_ID_DECODER: Final = msgspec.json.Decoder(_UpdateId)


class _UpdateBatch(list[Update]):
    """A ``getUpdates`` result: the updates, plus ``undecodable``, the entries that failed to decode (DEC-044).

    Still a ``list[Update]`` to the caller; the dispatcher reads ``undecodable`` and reports each entry to the error
    handler after dispatching the batch. Nothing is kept on the bot, so a batch nobody dispatches costs nothing.
    """

    __slots__ = ("undecodable",)

    def __init__(self) -> None:
        super().__init__()
        self.undecodable: list[UndecodableUpdate] = []


@functools.cache
def _result_decoder(return_type: Any) -> msgspec.json.Decoder[Any]:
    """A decoder of ``return_type`` with the generated ``dec_hook``, built once per return type."""
    return msgspec.json.Decoder(return_type, dec_hook=dec_hook)


class _Request(NamedTuple):
    """One Bot API request, as keyword arguments of ``httpx.Client.post`` / ``httpx.AsyncClient.post``.

    A JSON request sets ``content``; a multipart one sets ``data`` and ``files`` and leaves the ``Content-Type`` header
    (with its boundary) to ``httpx``.
    """

    url: str
    headers: dict[str, str]
    timeout: httpx.Timeout
    content: bytes | None = None
    data: dict[str, str] | None = None
    files: dict[str, tuple[str, bytes, str]] | None = None


_ATTACH_PREFIX: Final = "attach://"
"""How a struct field refers to a file sent as its own multipart part (``attach://<part name>``)."""

_ATTACH_NAME: Final = "file{}"
"""Part names of nested files: ``file1``, ``file2``, …, skipping any parameter name of the request."""


class _Attachments:
    """The files of one request: top-level file parameters and ``InputFile`` values nested in structs (DEC-027).

    :meth:`encode` encodes a value as JSON and replaces every nested ``InputFile`` with ``"attach://<name>"``, keeping
    the file under that part name. Names are unique in the request and never equal a parameter name; the same nested
    ``InputFile`` object gets one name. Every top-level file parameter is its own part, even when two parameters hold
    the same object; a nested use of such an object refers to the first one. :meth:`read` reads each object once,
    :meth:`parts` builds the parts from what it read.
    """

    def __init__(self, params: dict[str, Any]) -> None:
        self._reserved = set(params)
        self._names: dict[int, str] = {}
        self.files: dict[str, InputFile] = {}
        for name, value in params.items():
            if isinstance(value, InputFile):
                self._names.setdefault(id(value), name)
                self.files[name] = value
        self._encoder = msgspec.json.Encoder(enc_hook=self._enc_hook)

    def encode(self, value: Any) -> bytes:
        return self._encoder.encode(value)

    def in_memory(self) -> bool:
        """Whether every file is ``bytes`` already, so :meth:`read` neither opens a file nor calls ``read()``."""
        return all(file._in_memory for file in self.files.values())  # pyright: ignore[reportPrivateUsage]  # DEC-160

    def read(self) -> dict[int, bytes]:
        """The contents of each ``InputFile`` object, by ``id``; each object is read once (DEC-025)."""
        contents: dict[int, bytes] = {}
        for file in self.files.values():
            if id(file) not in contents:
                contents[id(file)] = file._read()  # pyright: ignore[reportPrivateUsage]  # bot-only (DEC-025)
        return contents

    def parts(self, contents: dict[int, bytes]) -> dict[str, tuple[str, bytes, str]]:
        """The multipart file parts from :meth:`read`'s ``contents``: name → (filename, contents, content type)."""
        return {name: (file.filename, contents[id(file)], file.content_type) for name, file in self.files.items()}

    def _enc_hook(self, obj: Any) -> str:
        if isinstance(obj, str):  # a str subclass msgspec does not encode itself, e.g. tgforge.utils.html.Html
            return str.__str__(obj)
        if not isinstance(obj, InputFile):
            raise TypeError(f"Encoding objects of type {type(obj).__name__} is unsupported")
        name = self._names.get(id(obj))
        if name is None:
            number = len(self.files) + 1
            while (name := _ATTACH_NAME.format(number)) in self._reserved or name in self.files:
                number += 1
            self._names[id(obj)] = name
            self.files[name] = obj
        return _ATTACH_PREFIX + name


def _timeout(method: str, params: dict[str, Any], timeout: httpx.Timeout) -> httpx.Timeout:
    """The client's timeouts, with ``read`` extended by the long-polling ``timeout`` of ``getUpdates``."""
    polling = params.get("timeout") if method == "getUpdates" else None
    if not polling or timeout.read is None:
        return timeout
    return httpx.Timeout(connect=timeout.connect, read=timeout.read + polling, write=timeout.write, pool=timeout.pool)


def _method_name(method: str) -> str:
    """``method`` if it can be a Bot API method name (an ASCII identifier such as ``sendMessage``), else ``ValueError``.

    The name becomes the last segment of the request URL, so ``/``, ``?`` or spaces must not get through.
    """
    if not (is_instance(method, str) and method.isascii() and method.isidentifier()):
        raise ValueError(f"not a Bot API method name: {method!r} (use the name from the docs, e.g. 'sendMessage')")
    return method


_PARSE_MODE: Final = "parse_mode"

_FIELD_DEFAULTS: Final[dict[type, tuple[str, ...]]] = {
    getattr(_types, name): fields for name, fields in DEFAULTABLE_FIELDS.items()
}
"""``DEFAULTABLE_FIELDS`` by class: the sent structs whose fields take a bot default (DEC-084)."""

_NESTED_DEFAULTS: Final = frozenset(name for fields in DEFAULTABLE_FIELDS.values() for name in fields)
"""The bot defaults that can fill a field of a nested struct (``parse_mode``, ``link_preview_options``)."""

_SPLIT_TEXT_METHOD: Final = "sendMessage"
"""Sends the parts after the first one of a split caption (DEC-088)."""

_SPLIT_FIRST_ONLY: Final = frozenset({"reply_parameters", "message_effect_id", "suggested_post_parameters"})
"""Parameters that go on the first message of a split call only: the reply, the effect, the suggested post (DEC-106)."""

_SPLIT_LAST_ONLY: Final = "reply_markup"
"""Goes on the last message of a split call only (DEC-088)."""

_PLAIN_PARSE_MODES: Final = frozenset({"", "none"})
"""Parse modes (lower-cased, as the Bot API server reads them) that mean plain text (DEC-099)."""


class _Layout(NamedTuple):
    """How ``msgspec`` encodes a struct class: its tag, if any, and its fields."""

    tag: tuple[str, Any] | None
    fields: tuple[tuple[str, str, Any], ...]
    """(attribute, wire name, default) of each field, in order."""


@functools.cache
def _layout(cls: type[msgspec.Struct]) -> _Layout:
    config = cls.__struct_config__
    tag = None if config.tag_field is None else (config.tag_field, config.tag)
    return _Layout(tag, tuple((f.name, f.encode_name, f.default) for f in msgspec.structs.fields(cls)))


def _bot_defaults(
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


_DEEP_LINK_PAYLOAD: Final = re.compile(r"[A-Za-z0-9_-]{1,64}")
"""A deep-link payload as Telegram takes it: 1-64 characters of ``A-Z``, ``a-z``, ``0-9``, ``_`` and ``-``."""


def _check_deep_link_payload(payload: str | None) -> None:
    """``payload`` is ``None`` or a valid deep-link payload; checked before any request (DEC-110)."""
    if payload is None:
        return
    if not is_instance(payload, str):
        raise TypeError(f"payload must be a str or None, not {type(payload).__name__}")
    if not _DEEP_LINK_PAYLOAD.fullmatch(payload):
        raise ValueError(
            f"payload {payload!r} is not a deep-link payload: 1-64 characters of A-Z, a-z, 0-9, _ and - "
            "(store longer data and pass its key, or encode it with base64.urlsafe_b64encode without '=')"
        )


def _deep_link(username: str | None, payload: str | None, group: bool) -> str:
    """The ``t.me`` link of the bot ``username`` (DEC-110): ``?start=`` / ``?startgroup=`` with a payload, the bare
    link without one (``?startgroup`` with ``group=True``)."""
    if not username:
        raise RuntimeError("get_me() returned no username for this bot, so it has no t.me link")
    link = f"https://t.me/{username}"
    parameter = "startgroup" if group else "start"
    if payload is not None:
        return f"{link}?{parameter}={payload}"
    return f"{link}?{parameter}" if group else link


_DOWNLOAD: Final = "download"
"""The name a failed download is reported under (``TransportError.method``): it calls no Bot API method."""

_DOWNLOAD_CHUNK: Final = 64 * 1024
"""Bytes per chunk when ``download(save_to=...)`` streams a file."""


class _HasFileId(Protocol):
    """A received object that names a file: ``PhotoSize``, ``Document``, ``Voice``, ``Sticker``, …"""

    @property
    def file_id(self) -> str: ...


def _check_save_to(save_to: object) -> None:
    """``save_to`` is ``None``, a path or a binary file object; ``TypeError`` before any request otherwise."""
    given = type(save_to).__name__
    if save_to is None or isinstance(save_to, str):
        return
    if isinstance(save_to, os.PathLike):
        if isinstance(os.fspath(cast("os.PathLike[Any]", save_to)), str):
            return
    elif not isinstance(save_to, io.TextIOBase) and callable(getattr(save_to, "write", None)):
        return
    raise TypeError(
        f"save_to= must be a path (str or os.PathLike) or a binary file object opened for writing, not {given}"
    )


def _download_source(file: object) -> tuple[str, str | None]:
    """``(file_id, file_path)`` of what ``download()`` was given; ``file_path`` is known only from a ``File``."""
    if isinstance(file, str):
        return file, None
    if isinstance(file, File):
        return file.file_id, file.file_path
    file_id = getattr(file, "file_id", None)
    if isinstance(file_id, str):
        return file_id, None
    raise TypeError(
        f"download() takes a file_id str, a File or a received object with a file_id, not {type(file).__name__}"
    )


def _retry_after_header(response: httpx.Response) -> int | None:
    """The ``Retry-After`` header of a 429 download answer in whole seconds, or ``None`` when absent or not a
    number of seconds (an HTTP date is not used: Telegram counts in seconds)."""
    value = response.headers.get("Retry-After", "").strip()
    return int(value) if value.isascii() and value.isdigit() else None


def _fetched_path(file: File) -> str:
    """The ``file_path`` of a ``getFile`` result."""
    if not file.file_path:
        raise RuntimeError("getFile returned no file_path for this file, so it cannot be downloaded")
    return file.file_path


class _PartFile:
    """A download to a path: written to ``<path>.<random>.part`` beside it and moved over ``<path>`` only when complete,
    so a failed download never leaves a half-written file at ``<path>`` (DEC-111). Blocking calls; ``AsyncBot`` runs
    them in a worker thread.

    :meth:`discard` may run while a worker thread is still inside :meth:`open` or :meth:`commit` (the awaiting task was
    cancelled): a flag set under a lock makes a late ``open`` remove the file it just created and a late ``commit``
    leave the path alone, so no ``.part`` file outlives a cancelled download.
    """

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self._path = os.fspath(path)
        self._part = f"{self._path}.{secrets.token_hex(4)}.part"
        self._file: IO[bytes] | None = None
        self._discarded = False
        self._lock = threading.Lock()

    def open(self) -> None:
        file = open(self._part, "xb")  # noqa: SIM115 (closed in commit or discard)
        with self._lock:
            if not self._discarded:
                self._file = file
                return
            file.close()
            with contextlib.suppress(OSError):
                os.remove(self._part)

    def write(self, chunk: bytes) -> None:
        assert self._file is not None  # noqa: S101
        self._file.write(chunk)

    def commit(self) -> None:
        with self._lock:
            if self._discarded:
                return
            assert self._file is not None  # noqa: S101
            self._file.close()
            os.replace(self._part, self._path)

    def discard(self) -> None:
        with self._lock:
            self._discarded = True
            if self._file is not None:
                with contextlib.suppress(OSError):
                    self._file.close()
            with contextlib.suppress(OSError):  # gone, never created, or still being opened (open removes it)
                os.remove(self._part)


def _bot_id(token: object) -> int:
    """The bot's numeric id: the part of ``token`` before the first ``:`` (public; part of every state key, DEC-082).

    Raises ``TypeError`` for a token that is not a ``str`` and ``ValueError`` for one without an integer id; the
    message never contains the token.
    """
    if not isinstance(token, str):
        raise TypeError(f"token must be a str, not {type(token).__name__}")
    bot_id, colon, _ = token.partition(":")
    if not colon or not bot_id.isascii() or not bot_id.isdigit():
        raise ValueError(
            "token must be the bot token from @BotFather, '<bot id>:<secret>' with an integer bot id before the ':'"
        )
    return int(bot_id)


def _record_failure(
    report: BroadcastReport, chat_id: int | str, exc: TelegramError | TransportError, *, copying: bool
) -> None:
    """Puts a chat a broadcast could not send to in ``blocked`` (a gone or blocking user, :data:`_GONE`) or, with the
    error, in ``failed`` (DEC-092). When ``copying``, ``ChatNotFound`` is ``failed``: the bot may have lost the source
    chat, and the audience must not be marked blocked for it (DEC-113)."""
    if isinstance(exc, _GONE) and not (copying and isinstance(exc, ChatNotFound)):
        report.blocked.append(chat_id)
    else:
        report.failed.append((chat_id, exc))


def _record_undecodable(report: BroadcastReport, chat_id: int | str, exc: UndecodableResult) -> None:
    """Puts a chat whose send was done but answered with an undecodable result in ``sent``, with a warning: Telegram
    delivered it, so a retry from the report must skip it (DEC-165)."""
    _logger.warning("broadcast: chat %s counted as sent, its result could not be decoded: %s", chat_id, exc.reason)
    report.sent.append(chat_id)


def _attach_report(exc: BaseException, report: BroadcastReport) -> None:
    """Hands the partial report of a stopped broadcast to its caller on the exception (DEC-113)."""
    exc.__dict__["broadcast_report"] = report  # an attribute of this exception only, not of its class
    exc.add_note(f"broadcast stopped after {len(report.sent)} sent")


class _BotCore:
    """Request building and answer parsing shared by :class:`Bot` and :class:`AsyncBot`; no I/O here (DEC-024).

    Holds the token, ``base_url`` and client ownership. A subclass creates its HTTP client, sends :meth:`_request`
    with it and passes the answer to :meth:`_parse`, or an ``httpx.RequestError`` to :meth:`_network_error`.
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
        self._rate_limit = rate_limit
        self._rate_limiter = _RateLimiter()
        self._safe_edits = safe_edits
        if not is_instance(collect_albums, bool):
            raise TypeError(f"collect_albums= must be a bool, not {type(collect_albums).__name__}")
        self._auto_answer_callbacks = auto_answer_callbacks
        self._collect_albums = collect_albums
        # callback query id -> answered, for the queries whose handler is running (DEC-087, DEC-103)
        self._pending_answers: dict[str, bool] = {}
        self._pending_answers_lock = threading.Lock()
        self._defaults = defaults
        self._nested_defaults = {name: value for name, value in defaults.items() if name in _NESTED_DEFAULTS}
        self._bot_id = _bot_id(token)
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
    ) -> tuple[_Request, _Attachments | None]:
        """URL, body, headers and timeouts of a call of ``method`` with wire-named ``params``, and its files.

        The body is JSON, or ``multipart/form-data`` when there is a file to send: a top-level ``InputFile`` is a part
        named after its parameter (DEC-025); an ``InputFile`` nested in a struct or list is encoded as
        ``"attach://<name>"`` and sent as the part ``<name>`` (DEC-027). Every other parameter is a form field: a
        ``str`` as it is, anything else as JSON text, which is how the Bot API reads form fields. The files are not
        read here: a multipart request comes with its ``_Attachments``, whose contents the bot reads, each object once,
        and puts in ``files`` (``Bot`` in its own thread, ``AsyncBot`` in a worker thread, DEC-160).
        """
        protect_token(self._token)  # again: logging may have been reconfigured since the bot was created (DEC-032)
        params = self._with_defaults(method, params)
        url = f"{self._base_url}/bot{self._token}/{method}"
        timeout = _timeout(method, params, client_timeout)
        attachments = _Attachments(params)
        if not attachments.files:
            content = attachments.encode(params)
            if not attachments.files:
                return _Request(url, {"Content-Type": "application/json"}, timeout, content=content), None
        data = {
            name: value if isinstance(value, str) else attachments.encode(value).decode()
            for name, value in params.items()
            if not isinstance(value, InputFile)
        }
        return _Request(url, {}, timeout, data=data), attachments

    def _with_defaults(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        """``params`` with the bot defaults filled in where the call left the parameter out (DEC-084).

        A top-level parameter of ``DEFAULTABLE`` that is not in ``params`` gets its default; ``parse_mode`` does not
        when the entities field that replaces it (``PARSE_MODE_ENTITIES``) is given. A struct of ``DEFAULTABLE_FIELDS``
        nested in a parameter (a media group's ``InputMediaPhoto``, an inline result's ``InputTextMessageContent``)
        whose field is ``None`` is sent as a dict, encoded exactly like the struct, with the default in that field; the
        caller's struct is not changed. ``params`` itself is not changed either: a new dict is returned when anything
        was filled.
        """
        if not self._defaults:
            return params
        filled: dict[str, Any] | None = None
        for name in DEFAULTABLE.get(method, ()):
            if name in params or name not in self._defaults:
                continue
            if name == _PARSE_MODE and PARSE_MODE_ENTITIES[method] in params:
                continue
            if filled is None:
                filled = dict(params)
            filled[name] = self._defaults[name]
        if self._nested_defaults:
            for name, value in params.items():
                new = self._fill_nested(value)
                if new is not value:
                    if filled is None:
                        filled = dict(params)
                    filled[name] = new
        return params if filled is None else filled

    def _fill_nested(self, value: Any) -> Any:
        """``value``, or, if a default fills a field of a struct inside it, a copy as plain dicts and lists."""
        if isinstance(value, (list, tuple)):
            sequence = cast("list[Any] | tuple[Any, ...]", value)
            items = [self._fill_nested(item) for item in sequence]
            changed = any(new is not old for new, old in zip(items, sequence, strict=True))
            return items if changed else sequence
        if not isinstance(value, msgspec.Struct):
            return value
        cls = type(value)
        layout = _layout(cls)
        defaultable = _FIELD_DEFAULTS.get(cls, ())
        encoded: dict[str, Any] = {} if layout.tag is None else {layout.tag[0]: layout.tag[1]}
        changed = False
        for name, wire, default in layout.fields:
            item = getattr(value, name)
            if item is None and name in defaultable and name in self._nested_defaults:
                if name != _PARSE_MODE or getattr(value, PARSE_MODE_ENTITIES[cls.__name__]) is None:
                    item = self._nested_defaults[name]
                    changed = True
            else:
                new = self._fill_nested(item)
                changed = changed or new is not item
                item = new
            if item is None and default is None:  # omit_defaults, as msgspec encodes the struct
                continue
            encoded[wire] = item
        return encoded if changed else value

    def _split_requests(self, method: str, params: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
        """The requests ``split=True`` turns a call of ``method`` (a key of ``SPLITTABLE``) into, in order (DEC-088).

        The parse mode is resolved first: the call's ``parse_mode`` (``""`` = plain), else the bot default (DEC-084);
        the entities parameter means entity splitting. Markdown modes are a ``ValueError``, before anything is sent. A
        text or caption that fits (or no caption) is one request with ``params`` unchanged. Otherwise the first request
        is ``method`` with the first part, and every next part is a ``sendMessage`` into the same chat and topic with
        the parameters of the call that ``sendMessage`` takes; ``reply_parameters``, ``message_effect_id`` and
        ``suggested_post_parameters`` go on the first request only, ``reply_markup`` on the last only, and each part
        carries the resolved parse mode (or its own entities).
        """
        field, entities_field, limit = SPLITTABLE[method]
        entities = params.get(entities_field)
        parse_mode = params.get(_PARSE_MODE)
        if entities is None and parse_mode is None:
            parse_mode = self._defaults.get(_PARSE_MODE)
        mode = None if parse_mode is None else parse_mode.lower()
        if mode is not None and mode not in _PLAIN_PARSE_MODES and mode != "html":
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
            and name not in _SPLIT_FIRST_ONLY
            and name not in (_SPLIT_LAST_ONLY, field, entities_field, "text", "entities", _PARSE_MODE)
        }
        requests: list[tuple[str, dict[str, Any]]] = []
        for number, (part, part_entities) in enumerate(parts):
            if number == 0:
                request = {name: value for name, value in params.items() if name != _SPLIT_LAST_ONLY}
                request_method, request_field, request_entities = method, field, entities_field
            else:
                request = dict(carried)
                request_method, request_field, request_entities = _SPLIT_TEXT_METHOD, "text", "entities"
            request[request_field] = part
            if part_entities is not None:
                request[request_entities] = part_entities  # an empty list too: keeps a default parse_mode out
            elif parse_mode is not None:
                request[_PARSE_MODE] = parse_mode
            if number == len(parts) - 1 and _SPLIT_LAST_ONLY in params:
                request[_SPLIT_LAST_ONLY] = params[_SPLIT_LAST_ONLY]
            requests.append((request_method, request))
        return requests

    def _parse(self, method: str, response: httpx.Response, return_type: Any) -> Any:
        """``result`` of a Bot API answer; ``TelegramError`` for an error answer, ``BadResponse`` for anything else.

        An ``ok`` answer whose ``result`` does not decode into ``return_type`` raises :class:`UndecodableResult` with
        the result as plain JSON and the ``msgspec`` error chained (DEC-165).
        """
        try:
            envelope = _ENVELOPE_DECODER.decode(response.content)
        except msgspec.DecodeError as exc:  # also ValidationError: JSON, but not an envelope
            raise self._bad_response(method, response, str(exc)) from None
        if not envelope.ok:
            # An envelope without error_code (not seen from Telegram) still gets a class by its HTTP status.
            error_code = envelope.error_code or response.status_code
            description = redact_token(envelope.description, self._token)
            raise error_for(error_code, description, envelope.parameters)
        if not envelope.result:
            raise self._bad_response(method, response, "ok without a result")
        try:
            if return_type == _UPDATES:
                return self._decode_updates(envelope.result)
            return _result_decoder(return_type).decode(envelope.result)
        except msgspec.DecodeError as exc:  # a ValidationError: the envelope itself was valid JSON
            reason = redact_token(str(exc), self._token)
            raise UndecodableResult(method, _result_decoder(Any).decode(envelope.result), reason) from exc

    def _decode_updates(self, result: msgspec.Raw) -> list[Update]:
        """The updates of a ``getUpdates`` result, decoded one by one so that one bad update cannot fail the batch.

        An update that fails to decode (e.g. a ``ChatMember.status`` newer than this release, DEC-016) becomes
        ``Update(update_id=…)`` without a kind, like an unknown kind (DEC-019); one whose ``update_id`` cannot be read
        is left out. Either way a warning is logged (DEC-029) and an :class:`~tgforge.errors.UndecodableUpdate` with the
        raw JSON, chaining the decoding error, is collected in the result's ``undecodable`` for the dispatcher to report
        after the batch (DEC-044). A result that is not a JSON array still raises.
        """
        updates = _UpdateBatch()
        for raw in _RAW_LIST_DECODER.decode(result):
            update, undecodable = self._decode_update(raw, raw, "getUpdates", "returned")
            if update is not None:
                updates.append(update)
            if undecodable is not None:
                updates.undecodable.append(undecodable)
        return updates

    def _decode_update(
        self, raw: bytes | msgspec.Raw, body: object, where: str, done: str
    ) -> tuple[Update | None, UndecodableUpdate | None]:
        """One update from its JSON ``raw``: ``(update, None)`` or, when it fails to decode, ``(kind-less update,
        UndecodableUpdate)``.

        The kind-less ``Update(update_id=…)`` is ``None`` when even the ``update_id`` cannot be read. A warning naming
        ``where`` (``getUpdates``, ``process_update``) and what is ``done`` with the update is logged (DEC-029); the
        :class:`~tgforge.errors.UndecodableUpdate` carries the decoded JSON, or ``body`` as it was given when ``raw`` is
        not JSON at all (a webhook body, DEC-048), and chains the ``msgspec`` error.
        """
        try:
            return _UPDATE_DECODER.decode(raw), None
        except msgspec.DecodeError as exc:  # a ValidationError, or malformed JSON in a webhook body
            error = exc
        try:
            update_id: int | None = _UPDATE_ID_DECODER.decode(raw).update_id
        except msgspec.DecodeError:
            update_id = None
        try:
            payload: Any = msgspec.json.decode(raw)
        except msgspec.DecodeError:  # not JSON: the body as it was given
            payload = body
        return self._undecodable_update(error, update_id, payload, where, done)

    def _undecodable_update(
        self, error: Exception, update_id: int | None, payload: Any, where: str, done: str
    ) -> tuple[Update | None, UndecodableUpdate]:
        """The kind-less ``Update(update_id=…)`` (``None`` without an id) and the :class:`UndecodableUpdate` of an
        update that failed to decode with ``error``; the warning of DEC-029 naming ``where`` is logged."""
        reason = redact_token(str(error), self._token)
        update: Update | None = None
        if update_id is None:
            _logger.warning("%s: skipped an update without a readable update_id: %s", where, reason)
        else:
            _logger.warning(
                "%s: update %d is %s without a kind, it failed to decode: %s", where, update_id, done, reason
            )
            update = Update(update_id=update_id)
        undecodable = UndecodableUpdate(payload, update, reason)
        undecodable.__cause__ = error
        return update, undecodable

    def _bad_response(self, method: str, response: httpx.Response, reason: str) -> BadResponse:
        text = redact_token(response.content.decode("utf-8", errors="replace"), self._token)
        return BadResponse.for_answer(method, response.status_code, text, redact_token(reason, self._token))

    def _file_url(self, file_path: str) -> str:
        """The download URL of ``file_path`` (from ``getFile``); it contains the token, so it never leaves the bot
        (DEC-032, DEC-091)."""
        if file_path.startswith("/") or PureWindowsPath(file_path).is_absolute():
            # A local Bot API server started with --local gives the file's path on its own disk. Not in the message:
            # that path contains the token.
            raise ValueError(
                "getFile returned an absolute file_path: the Bot API server runs with --local and the file is on its "
                "disk; read it from there, download() fetches files over HTTP only"
            )
        protect_token(self._token)
        return f"{self._base_url}/file/bot{self._token}/{quote(file_path, safe='/')}"

    def _download_error(self, response: httpx.Response) -> TelegramError | BadResponse:
        """The error for a download answered with a status other than 2xx (body already read): the ``TelegramError``
        of a Bot API error answer (``NotFound`` for a 404), else ``BadResponse``.

        A 429 takes its ``retry_after`` from the answer's ``parameters``, else from a ``Retry-After`` header in
        seconds; with such a header even a body that is not an envelope is a ``TooManyRequests``, so the flood retry of
        :meth:`Bot.download` can wait it out (DEC-136).
        """
        error: TelegramError | BadResponse
        try:
            self._parse(_DOWNLOAD, response, Any)
        except (TelegramError, BadResponse) as exc:
            error = exc
        else:
            error = self._bad_response(_DOWNLOAD, response, "an error status with an ok answer")
        if response.status_code != 429 or (isinstance(error, TooManyRequests) and error.retry_after is not None):
            return error
        retry_after = _retry_after_header(response)
        if retry_after is None or not isinstance(error, (TooManyRequests, BadResponse)):
            return error
        if isinstance(error, TooManyRequests):
            parameters = msgspec.structs.replace(error.parameters or ResponseParameters(), retry_after=retry_after)
            return TooManyRequests(error.error_code, error.description, parameters)
        description = f"Too Many Requests: retry after {retry_after}"
        return TooManyRequests(429, description, ResponseParameters(retry_after=retry_after))

    def _redact(self, exc: BaseException) -> None:
        """Remove the token from an exception raised while sending (an event hook's, a transport's), in place."""
        redact_exception(exc, self._token)

    def _retry_delay(self, method: str, exc: httpx.RequestError, attempt: int) -> float | None:
        """The pause before sending again after ``exc`` ended attempt number ``attempt``, or ``None`` to raise ``exc``.

        Only a request that never left the bot is sent again (DEC-045): ``exc`` is an ``httpx.ConnectError``,
        ``httpx.ConnectTimeout`` or ``httpx.PoolTimeout``, and at most ``connect_retries`` times. The pause is
        ``connect_backoff`` seconds, doubled before each next retry, at most 30 seconds. Each retry is logged as a
        warning on ``tgforge.bot``, token redacted.
        """
        if not isinstance(exc, _UNSENT_ERRORS) or attempt > self._connect_retries:
            return None
        # The exponent is capped: 2 ** 1024 would overflow a float, and the delay is capped anyway.
        delay = min(self._connect_backoff * 2.0 ** min(attempt - 1, 32), _MAX_CONNECT_DELAY)
        _logger.warning(
            "%s: the request was not sent (%s: %s); retry %d of %d in %.1f s",
            method,
            type(exc).__name__,
            redact_token(str(exc), self._token) or "no details",
            attempt,
            self._connect_retries,
            delay,
        )
        return delay

    def _rate_delay(self, method: str, params: dict[str, Any]) -> float:
        """The pause before sending ``method``: booked in the rate limiter when the method sends a message into a chat
        (``RATE_LIMITED_METHODS``) and ``rate_limit=True`` or this bot's ``broadcast()`` makes the call, else ``0``
        (DEC-085, DEC-092)."""
        if method not in RATE_LIMITED_METHODS or not (self._rate_limit or self._broadcasting()):
            return 0.0
        return self._rate_limiter.reserve(params.get("chat_id"))

    def _flood_delay(self, method: str, exc: TooManyRequests, retry: int) -> float | None:
        """The pause before sending again a request refused with ``exc``, as retry number ``retry``, or ``None`` to
        raise ``exc`` (DEC-085).

        The pause is exactly ``retry_after``. ``exc`` is raised instead on ``getUpdates`` (polling retries it), when
        the retries are used up (``flood_retries``, ``0`` = off), when the answer has no ``retry_after`` and when it is
        above ``max_retry_after``, and always inside this bot's ``broadcast()``, which retries the chat itself
        (DEC-092: one retry layer). Each retry is logged as a warning on ``tgforge.bot``; the description is already
        token-redacted (``_parse``).
        """
        retry_after = exc.retry_after
        if (
            method in _NOT_FLOOD_RETRIED
            or self._broadcasting()
            or retry > self._flood_retries
            or retry_after is None
            or retry_after < 0
            or retry_after > self._max_retry_after
        ):
            return None
        _logger.warning(
            "%s: flood control (%s); retry %d of %d in %d s",
            method,
            exc.description,
            retry,
            self._flood_retries,
            retry_after,
        )
        return float(retry_after)

    def _broadcasting(self) -> bool:
        """This bot's ``broadcast()`` runs in the current context (DEC-113)."""
        scope = _broadcasting.get()
        return scope is not None and scope.bot is self and scope.active

    def _check_broadcast(self, send: object, copy: object) -> None:
        """``broadcast()`` got exactly one of a ``send`` function and a ``copy=`` ``Message`` (the function's kind is
        checked by the bot)."""
        if (send is None) == (copy is None):
            raise TypeError("broadcast() takes a send function or copy=<message>, exactly one of them")
        if copy is not None and not isinstance(copy, Message):
            raise TypeError(f"broadcast(copy=...) takes a Message, not {type(copy).__name__}")
        if send is not None and not callable(send):
            raise TypeError(f"broadcast() takes a function of chat_id, not {type(send).__name__}")

    def _broadcast_delay(self, exc: TooManyRequests, retry: int) -> float | None:
        """The pause before ``broadcast()`` sends to the same chat again after ``exc``, as retry number ``retry``, or
        ``None`` when the chat goes to ``failed``: the full ``retry_after``, no ``max_retry_after`` cap, at most
        ``flood_retries`` times (DEC-092)."""
        retry_after = exc.retry_after
        if retry > self._flood_retries or retry_after is None or retry_after < 0:
            return None
        _logger.warning(
            "broadcast: flood control (%s); retry %d of %d in %d s",
            exc.description,
            retry,
            self._flood_retries,
            retry_after,
        )
        return float(retry_after)

    def _network_error(self, method: str, exc: httpx.RequestError, attempts: int) -> NetworkError:
        """The ``NetworkError`` (``TimedOut`` for a timeout) for an ``httpx`` failure, with the token redacted.

        ``attempts`` is how many times the request was tried; more than one is said in the message.
        """
        redact_exception(exc, self._token)
        error_class = TimedOut if isinstance(exc, httpx.TimeoutException) else NetworkError
        reason = str(exc) or "no details"
        tries = f" (after {attempts} attempts)" if attempts > 1 else ""
        return error_class(method, f"{type(exc).__name__}: {reason}{tries}")


class Bot(_BotCore, SyncDispatcher, Methods, Handlers):
    """A Telegram bot: every Bot API method as a plain method (``bot.send_message("Hi", chat_id=chat_id)``).

    ``token`` is the token from @BotFather (``ValueError`` without an integer bot id before its ``:``, DEC-098).
    ``base_url`` points to a local Bot API server if you run one.
    By default the bot creates its own ``httpx.Client`` and closes it in :meth:`close_client`; pass ``client=`` to use
    your own ``httpx.Client`` (proxies, limits, timeouts; you close it) or ``transport=`` to give the bot's client a
    custom ``httpx.BaseTransport`` (e.g. ``httpx.MockTransport`` in tests). With ``asyncio``, use :class:`AsyncBot`:
    the same names and parameters, awaited.

    A request that never left the bot is sent again, for every call (DEC-045): exactly when sending fails with
    ``httpx.ConnectError`` (connection refused or reset while connecting, DNS failure), ``httpx.ConnectTimeout`` or
    ``httpx.PoolTimeout`` (no free connection in the client's pool). Such a request did not reach Telegram, so sending
    it again cannot post a message twice. It is retried up to ``connect_retries`` times (``0`` switches retries off),
    pausing ``connect_backoff`` seconds before the first retry and twice as long before each next one (at most 30
    seconds); the same encoded request is sent again, so an ``InputFile`` stream is not read twice. Nothing else is
    retried for it: not read or write timeouts, not a connection lost during the request, not protocol errors, not
    ``BadResponse``. When the retries run out, the last failure raises the usual ``NetworkError`` (``TimedOut`` for a
    timeout).

    A call that Telegram refuses with ``TooManyRequests`` (429, flood control: the request was not processed) is sent
    again, the same encoded request, after exactly its ``retry_after`` seconds, for every method, shortcuts and
    :meth:`call` included, except ``getUpdates`` (``run_polling`` retries it itself) (DEC-085). At most
    ``flood_retries`` times (``0`` switches this off); a 429 without ``retry_after`` or with a ``retry_after`` above
    ``max_retry_after`` seconds (60 by default) is raised at once, so a handler is never blocked for long. Each send
    gets its own connect retries. Each wait is a ``WARNING`` on the ``tgforge.bot`` logger. No other error answer is
    retried, ``ServerError`` (5xx) included: Telegram may have executed the call before the answer failed.

    ``rate_limit=True`` (off by default) paces the calls that send a message into a chat (the methods named ``send…``,
    ``copy…`` or ``forward…`` that take ``chat_id``, except ``send_chat_action`` and the message drafts) to stay under
    Telegram's limits: at most 1 message per second per chat, 20 in any minute per group or channel, 30 in any second
    across the bot; a backlog in one chat does not hold back the others. A call over a limit waits for its turn before
    it is sent (the caller's thread sleeps; other threads are not blocked); every other call is never delayed. The
    limiter is per bot object and in this process only: several processes or bots with one token are not coordinated.
    A 429 that gets through is still retried as above.

    ``safe_edits=True`` (the default) makes the edit shortcuts :meth:`edit_text`, :meth:`edit_caption`,
    :meth:`edit_media` and :meth:`edit_reply_markup` treat ``MessageNotModified`` (a button pressed twice) as success:
    they return the message they were given (``True`` for an ``InaccessibleMessage``); ``safe_edits=False`` lets it
    through. ``edit_text(message, text=..., fallback="send")`` (off unless passed) sends the text as a new message into
    the same chat (topic and business connection as :meth:`answer_to`) when the edit fails with
    ``MessageToEditNotFound`` or ``MessageCantBeEdited``, and returns it. The generated ``edit_message_*`` methods
    always raise (DEC-086).

    ``auto_answer_callbacks=True`` (the default) stops the button's loading spinner for you: when a handler matched a
    callback query and finished (returned or raised, the error handler included) and nothing answered it during the
    update (a middleware, a filter, the handler or the error handler, by :meth:`answer_callback`,
    :meth:`answer_callback_query` or :meth:`call`), the bot sends an empty ``answerCallbackQuery``. A handler that
    answers keeps its own ``text=`` / ``show_alert=``; a callback query that no handler matched gets no answer. A failed
    automatic answer is a ``WARNING`` on the ``tgforge.dispatcher`` logger, never raised or sent to ``on_error``.
    ``auto_answer_callbacks=False`` switches it off (DEC-087)::

        @bot.on_callback_query(data="track")
        def track(callback_query):
            bot.edit_text(callback_query.message, text="Tracking")  # answered after the handler

    ``collect_albums=True`` (the default) handles an album once (DEC-089): Telegram sends each part of an album as an
    update of its own, and the bot holds the parts of a message, channel post, business or guest message that carry a
    ``media_group_id`` until 1 second passed after the last one arrived (or the tenth, Telegram's maximum, arrived, or
    polling or the webhook server stops), sorts them by ``message_id`` and dispatches them as one update: the first
    part's, through middleware and the first handler whose filters pass for every part. The handler gets the first part
    and, when it declares the context, all of them in ``context.album`` (``[message]`` for a message outside an album).
    Edited messages are not collected. Parts that reach different processes (several webhook servers behind a load
    balancer) are collected apart; ``collect_albums=False`` dispatches every part on its own::

        @bot.on_message(content="photo")  # every part is a photo
        def photos(message, context):
            bot.reply_to(message, f"{len(context.album)} photos")

    ``storage=`` keeps the state of :meth:`state` (a new :class:`~tgforge.state.MemoryStorage` by default); it takes a
    sync :class:`~tgforge.state.Storage` only, an :class:`~tgforge.state.AsyncStorage` is for :class:`AsyncBot`.

    Defaults for every call (DEC-084): ``parse_mode=`` (``"HTML"``, ``"MarkdownV2"``), ``link_preview=False`` (no link
    previews; or ``link_preview_options=`` a :class:`~tgforge.types.LinkPreviewOptions`, not both),
    ``protect_content=`` and ``disable_notification=``. Each fills its parameter wherever a call leaves it out: every
    method that takes it, shortcuts and :meth:`call` included, and the structs inside a call that have the field (the
    captions of a media group, inline query results, ``InputTextMessageContent``). A value passed to the call wins;
    ``parse_mode=""`` sends one message as plain text, and ``entities=`` / ``caption_entities=`` given in a call or a
    struct keep the default ``parse_mode`` out of it::

        bot = Bot(token, parse_mode="HTML", link_preview=False)
        bot.send_message("<b>bold</b>", chat_id=chat_id)  # sent with parse_mode="HTML"

    Use it as a context manager, or call :meth:`close_client` when done::

        with Bot(token) as bot:
            me = bot.get_me()

    Args:
        token: The token from @BotFather.
        base_url: The Bot API server: a local Bot API server if you run one.
        client: Your own ``httpx.Client`` (proxies, limits, timeouts); you close it.
        transport: An ``httpx.BaseTransport`` for the bot's own client (``httpx.MockTransport`` in tests).
        connect_retries: How many times a request that never left the bot is sent again (``0``: off).
        connect_backoff: Seconds before the first such retry, doubled before each next one (at most 30).
        flood_retries: How many times a call refused with ``TooManyRequests`` is sent again (``0``: off).
        max_retry_after: A ``retry_after`` above this many seconds is raised at once instead of waited out.
        rate_limit: Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all.
        safe_edits: The ``edit_*`` shortcuts treat ``MessageNotModified`` (nothing changed) as success.
        auto_answer_callbacks: Answer a callback query that a matched handler left unanswered.
        collect_albums: Dispatch an album once, its parts in ``context.album``.
        storage: Where ``bot.state(...)`` keeps dialog state (a new ``MemoryStorage`` by default).
        parse_mode: Default ``parse_mode`` of every call (``"HTML"``, ``"MarkdownV2"``).
        link_preview: ``False`` turns link previews off in every call.
        link_preview_options: Default ``link_preview_options`` of every call (not together with ``link_preview``).
        protect_content: Default ``protect_content`` of every call.
        disable_notification: Default ``disable_notification`` of every call.
    """

    def __init__(
        self,
        token: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        client: httpx.Client | None = None,
        transport: httpx.BaseTransport | None = None,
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
        self._storage: Storage = MemoryStorage() if storage is None else sync_storage(storage)
        super().__init__(
            token,
            base_url,
            client=client,
            transport=transport,
            connect_retries=connect_retries,
            connect_backoff=connect_backoff,
            flood_retries=flood_retries,
            max_retry_after=max_retry_after,
            rate_limit=rate_limit,
            safe_edits=safe_edits,
            auto_answer_callbacks=auto_answer_callbacks,
            collect_albums=collect_albums,
            defaults=_bot_defaults(
                parse_mode, link_preview, link_preview_options, protect_content, disable_notification
            ),
        )
        self._client = client if client is not None else httpx.Client(timeout=DEFAULT_TIMEOUT, transport=transport)

    def __enter__(self) -> Bot:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close_client()

    def close_client(self) -> None:
        """Close the HTTP client if the bot created it; a client passed as ``client=`` is left open.

        Waits first until the work of :meth:`run_in_background` is done (DEC-094). Not named ``close``: ``close`` and
        ``log_out`` are Bot API methods (``bot.close()`` closes the bot instance on the Bot API server).
        """
        self._wait_background()
        if self._owns_client:
            self._client.close()

    def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        # Built once: every retry sends the same request, files already read (DEC-025, DEC-045, DEC-061).
        fields, attachments = self._request(method, params, self._client.timeout)
        if attachments is not None:
            fields = fields._replace(files=attachments.parts(attachments.read()))
        request = self._client.build_request("POST", **fields._asdict())
        if delay := self._rate_delay(method, params):
            _sleep(delay)
        retry = 0
        while True:
            response = self._send(method, request)
            try:
                result = self._parse(method, response, return_type)
            except TooManyRequests as exc:
                retry += 1
                delay = self._flood_delay(method, exc, retry)
                if delay is None:
                    raise
            except UndecodableResult:
                self._note_answer(method, params)  # done on Telegram's side: it counts as answered (DEC-165)
                raise
            else:
                self._note_answer(method, params)
                return result
            _sleep(delay)

    def _call_split(self, method: str, params: dict[str, Any]) -> list[Message]:
        # Planned (and checked) before anything is sent; each part is a call of its own: defaults, the limiter and
        # the retries apply per request. A failing part raises, the earlier ones stay sent (DEC-088).
        return [self._call(name, request, Message) for name, request in self._split_requests(method, params)]

    def _send(self, method: str, request: httpx.Request, *, stream: bool = False) -> httpx.Response:
        """The answer to ``request``, sent again while it fails before leaving the bot (DEC-045, DEC-061).

        ``stream=True`` returns once the headers arrived; the caller reads the body and closes the answer.
        """
        attempt = 0
        while True:
            attempt += 1
            try:
                return self._client.send(request, stream=stream)
            except httpx.RequestError as exc:
                delay = self._retry_delay(method, exc, attempt)
                if delay is None:
                    raise self._network_error(method, exc, attempt) from exc
            except Exception as exc:  # e.g. raise_for_status() in a response hook of the user's client
                self._redact(exc)
                raise
            _sleep(delay)

    def call(self, method: str, /, **params: Any) -> Any:
        """Call any Bot API method by its name from the docs, e.g. one added to Telegram after this release.

        ``method`` is the docs name (``"sendMessage"``, not ``send_message``); ``params`` are passed by their docs
        names, and those left at ``None`` are dropped. Encoding, uploads (``InputFile`` at the top level or nested
        in structs, DEC-025, DEC-027) and errors are the same as for the generated methods. The result is the plain
        decoded JSON of ``result`` (``dict``, ``list``, ``str``, ``int``, ``bool``…), not a typed object::

            result = bot.call("sendMessage", chat_id=chat_id, text="Hi")
            result["message_id"]
        """
        return self._call(_method_name(method), drop_none(params), Any)

    def broadcast(
        self,
        chat_ids: Iterable[_ChatIdT],
        send: Callable[[_ChatIdT], object] | None = None,
        /,
        *,
        copy: Message | None = None,
    ) -> BroadcastReport:
        """Send to many chats, one after another, and report who got it (DEC-092)::

            report = bot.broadcast(user_ids, copy=post)  # post: a Message, copied with its media and buttons

            def send(chat_id):
                bot.send_photo(photo, chat_id=chat_id, caption="New in stock")

            report = bot.broadcast(user_ids, send)
            forget(report.blocked)

        Pass exactly one of ``send``, a plain ``def`` called with each chat id that makes any send, and ``copy=``, a
        :class:`~tgforge.types.Message` sent to each chat with ``copy_message`` (media, caption and buttons kept).
        The messages are paced by the bot's rate limiter (1 per second per chat, 20 per minute per group, 30 per
        second in all, DEC-085) whether or not ``rate_limit=`` is on. A ``TooManyRequests`` waits its full
        ``retry_after`` (no ``max_retry_after`` cap: a broadcast is a background job) and the chat is tried again, up
        to ``flood_retries`` times; then it goes to ``failed``. These are the only flood retries: the calls the
        broadcast makes, ``send``'s included, skip the bot's usual ones. A retry calls ``send`` again from the start,
        so a ``send`` of several messages may repeat the ones before the refused one.

        A chat whose user blocked the bot or is gone, or where the bot cannot write (``BotBlocked``,
        ``UserDeactivated``, ``BotKicked``, ``ChatNotFound``, ``CantInitiateConversation``), goes to ``blocked``; any
        other ``TelegramError`` or ``TransportError`` to ``failed`` with the error; either way the broadcast goes on.
        With ``copy=``, ``ChatNotFound`` goes to ``failed``: it may mean the bot lost the source chat, not the
        recipient's. An ``UndecodableResult`` (the send was done, only its answer is unreadable, DEC-165) counts the
        chat as ``sent``, with a warning. Returns a :class:`~tgforge.utils.broadcast.BroadcastReport`.

        Any other exception (a bug in ``send``, Ctrl+C, a cancellation) stops it and is raised with the report so far
        as its ``broadcast_report`` attribute, so a retry can skip chats that already got the message::

            try:
                report = bot.broadcast(user_ids, copy=post)
            except Exception as error:
                done = set(error.broadcast_report.sent)

        A broadcast to many chats takes minutes (1 000 chats: at least 34 s). From a handler, run it with
        ``bot.run_in_background(bot.broadcast, user_ids, copy=post)`` so the handler returns at once.
        """
        self._check_broadcast(send, copy)
        if send is not None:
            self._check_kind(send, role="broadcast function")
        report = BroadcastReport()
        scope = _BroadcastScope(self)
        token = _broadcasting.set(scope)
        try:
            for chat_id in chat_ids:
                retry = 0
                while True:
                    try:
                        if copy is not None:
                            self.copy_message(chat_id, copy.chat.id, copy.message_id)
                        elif send is not None:
                            sync_result(send(chat_id), f"broadcast function {qualified_name(send)}")
                    except TooManyRequests as exc:
                        retry += 1
                        delay = self._broadcast_delay(exc, retry)
                        if delay is None:
                            report.failed.append((chat_id, exc))
                            break
                        _sleep(delay)
                    except UndecodableResult as exc:
                        _record_undecodable(report, chat_id, exc)
                        break
                    except (TelegramError, TransportError) as exc:
                        _record_failure(report, chat_id, exc, copying=copy is not None)
                        break
                    else:
                        report.sent.append(chat_id)
                        break
        except BaseException as exc:
            _attach_report(exc, report)
            raise
        finally:
            scope.active = False
            _broadcasting.reset(token)
        return report

    def deep_link(self, payload: str | None = None, *, group: bool = False) -> str:
        """The ``t.me`` link that opens this bot with ``/start <payload>`` (DEC-090, DEC-110)::

            link = bot.deep_link("ref_42")  # https://t.me/<username>?start=ref_42

            @bot.on_message(commands="start")
            def start(message):
                if message.start_payload == "ref_42":
                    ...

        ``group=True`` makes a link that adds the bot to a group (``?startgroup=``); the group then gets
        ``/start@<username> <payload>``. Without ``payload`` the link opens the bot (or, with ``group=True``, picks a
        group) with no payload. ``payload`` is 1-64 characters of ``A-Z``, ``a-z``, ``0-9``, ``_`` and ``-``
        (``ValueError`` otherwise). The username comes from one ``get_me()``, made on the first call that needs it and
        cached for the bot's lifetime (the same one ``commands=`` uses, DEC-054).
        """
        _check_deep_link_payload(payload)
        return _deep_link(self._bot_me().username, payload, group)

    @overload
    def download(self, file: str | File | _HasFileId, /, *, save_to: None = None) -> bytes: ...
    @overload
    def download(self, file: str | File | _HasFileId, /, *, save_to: str | os.PathLike[str] | IO[bytes]) -> None: ...
    def download(
        self, file: str | File | _HasFileId, /, *, save_to: str | os.PathLike[str] | IO[bytes] | None = None
    ) -> bytes | None:
        """Download a file the bot received (DEC-091): its bytes, or, with ``save_to=``, nothing, the file streamed
        there in chunks::

            data = bot.download(message.photo[-1])
            bot.download(message.document, save_to="report.pdf")

        ``file`` is a ``file_id``, a :class:`~tgforge.types.File` from :meth:`get_file` (its ``file_path`` is used,
        no second ``get_file``) or any received object with a ``file_id`` (``PhotoSize``, ``Document``, ``Voice``,
        ``Sticker``, …); for the others one ``get_file`` is made first. ``save_to`` is a path or a binary file
        object opened for writing (``open(path, "wb")``, ``io.BytesIO()``). A path is written to a ``.part`` file
        beside it and moved over it only when the whole file arrived, so a failed download leaves nothing at the
        path; a file object gets the chunks as they arrive, so after a failure it may hold part of the file.

        The download URL contains the token, so it is never returned, logged or put in an exception (DEC-032). A
        request that never left the bot is retried like any call (``connect_retries=``), and a ``TooManyRequests``
        answer to the download is waited out and the download started again, as for any call (``flood_retries=``,
        ``max_retry_after=``; ``retry_after`` from the answer or its ``Retry-After`` header); nothing else is retried.
        Failures raise :class:`~tgforge.transport.TransportError` (``method="download"``) or the
        ``TelegramError`` of the answer (``NotFound`` for a 404). Telegram serves files of up to 20 MB this way. With
        a local Bot API server started with ``--local``, ``get_file`` gives a path on that server's disk: that is a
        ``ValueError`` here, read the file from the disk.
        """
        _check_save_to(save_to)
        file_id, file_path = _download_source(file)
        if file_path is None:
            file_path = _fetched_path(self.get_file(file_id))
        request = self._client.build_request("GET", self._file_url(file_path))
        response = self._download_response(request)
        try:
            if save_to is None:
                return response.read()
            if isinstance(save_to, (str, os.PathLike)):
                part = _PartFile(save_to)
                try:
                    part.open()
                    for chunk in response.iter_bytes(_DOWNLOAD_CHUNK):
                        part.write(chunk)
                    part.commit()
                except BaseException:
                    part.discard()
                    raise
            else:
                for chunk in response.iter_bytes(_DOWNLOAD_CHUNK):
                    save_to.write(chunk)
            return None
        except httpx.RequestError as exc:  # the body failed to arrive: a read timeout, a dropped connection
            raise self._network_error(_DOWNLOAD, exc, 1) from exc
        except Exception as exc:
            self._redact(exc)
            raise
        finally:
            response.close()

    def _download_response(self, request: httpx.Request) -> httpx.Response:
        """The streamed 2xx answer to the file GET ``request``; an error answer raises, a ``TooManyRequests`` only
        once the flood retry gives up (DEC-136): the same GET is sent again after ``retry_after``, so the download
        starts from scratch (nothing was written yet, the status comes before the body)."""
        retry = 0
        while True:
            response = self._send(_DOWNLOAD, request, stream=True)
            if response.is_success:
                return response
            try:
                response.read()
                error = self._download_error(response)
            except httpx.RequestError as exc:  # the error body failed to arrive
                raise self._network_error(_DOWNLOAD, exc, 1) from exc
            except Exception as exc:
                self._redact(exc)
                raise
            finally:
                response.close()
            retry += 1
            delay = self._flood_delay(_DOWNLOAD, error, retry) if isinstance(error, TooManyRequests) else None
            if delay is None:
                raise error
            _sleep(delay)

    def state(self, obj: object = None, /, *, user_id: int | None = None, chat_id: int | None = None) -> StateHandle:
        """The state and data of one user in one chat (DEC-068, DEC-070): a handle whose methods read and write the
        bot's storage directly, usable anywhere (handlers, admin tools, schedulers, other threads).

        Pass the payload of an update with an author (``bot.state(message)``, ``bot.state(callback_query)``: its
        user in its chat; the user's private chat for an update without a chat, such as an inline query), or the ids
        (``bot.state(user_id=…, chat_id=…)``; ``user_id`` alone means the user's private chat). A payload without a
        user, or a message sent on behalf of a chat (``sender_chat`` set), has no state: ``ValueError``::

            bot.state(message).set("ask_name")
            bot.state(message).update_data(name="Taras")
            bot.state(user_id=user_id).clear()

        The handle takes no lock (DEC-072), so a handler may call it for its own user without waiting for itself: what
        it writes goes straight to the storage and may be overwritten by the session of an update of the same user in
        the same chat being handled at that moment, if that session changed ``context.state`` / ``context.data`` (the
        last write wins, as between processes); a session that changed nothing writes nothing and leaves it.
        """
        return StateHandle(self._storage, self._state_key(obj, user_id, chat_id))


class AsyncBot(_BotCore, AsyncDispatcher, AsyncMethods, AsyncHandlers):
    """A Telegram bot for ``asyncio``: every Bot API method as an ``async`` method.

    The same names, parameters, answers and errors as :class:`Bot`, awaited
    (``await bot.send_message("Hi", chat_id=chat_id)``), over an ``httpx.AsyncClient``: ``client=`` takes your own
    ``httpx.AsyncClient`` (you close it), ``transport=`` an ``httpx.AsyncBaseTransport`` for the bot's own client.

    A request that never left the bot is retried exactly as on :class:`Bot` (DEC-045): only after
    ``httpx.ConnectError``, ``httpx.ConnectTimeout`` or ``httpx.PoolTimeout``, up to ``connect_retries`` times (``0``
    switches retries off), pausing ``connect_backoff`` seconds and twice as long before each next retry (at most 30
    seconds, with ``asyncio.sleep``). Read and write timeouts, a connection lost during the request, protocol errors and
    ``BadResponse`` are never retried. A ``TooManyRequests`` answer is sent again after exactly its ``retry_after``, as
    on :class:`Bot` (``flood_retries=``, ``max_retry_after=``, DEC-085; not ``getUpdates``, never a ``ServerError``),
    pausing with ``asyncio.sleep``. ``rate_limit=True`` paces message sends exactly as on :class:`Bot`, the waiting task
    sleeping with ``asyncio.sleep`` (other tasks run meanwhile). ``safe_edits=`` and ``edit_text(..., fallback="send")``
    work as on :class:`Bot` (DEC-086), and so does ``auto_answer_callbacks=`` (DEC-087), the answer awaited after the
    handler. ``collect_albums=`` collects albums as on :class:`Bot` (DEC-089), the timer a task in the event loop.

    ``storage=`` takes an :class:`~tgforge.state.AsyncStorage`, called in the event loop, or a sync
    :class:`~tgforge.state.Storage`, called in a worker thread (``asyncio.to_thread``) unless it declares itself
    non-blocking (``nonblocking = True``, as the default :class:`~tgforge.state.MemoryStorage` does), then called
    directly (DEC-071).

    ``parse_mode=``, ``link_preview=`` / ``link_preview_options=``, ``protect_content=`` and
    ``disable_notification=`` are defaults for every call, exactly as on :class:`Bot` (DEC-084).

    Use it as an async context manager, or await :meth:`close_client` when done::

        async with AsyncBot(token) as bot:
            me = await bot.get_me()

    Args:
        token: The token from @BotFather.
        base_url: The Bot API server: a local Bot API server if you run one.
        client: Your own ``httpx.AsyncClient`` (proxies, limits, timeouts); you close it.
        transport: An ``httpx.AsyncBaseTransport`` for the bot's own client (``httpx.MockTransport`` in tests).
        connect_retries: How many times a request that never left the bot is sent again (``0``: off).
        connect_backoff: Seconds before the first such retry, doubled before each next one (at most 30).
        flood_retries: How many times a call refused with ``TooManyRequests`` is sent again (``0``: off).
        max_retry_after: A ``retry_after`` above this many seconds is raised at once instead of waited out.
        rate_limit: Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all.
        safe_edits: The ``edit_*`` shortcuts treat ``MessageNotModified`` (nothing changed) as success.
        auto_answer_callbacks: Answer a callback query that a matched handler left unanswered.
        collect_albums: Dispatch an album once, its parts in ``context.album``.
        storage: Where ``bot.state(...)`` keeps dialog state: an ``AsyncStorage`` or a sync ``Storage``.
        parse_mode: Default ``parse_mode`` of every call (``"HTML"``, ``"MarkdownV2"``).
        link_preview: ``False`` turns link previews off in every call.
        link_preview_options: Default ``link_preview_options`` of every call (not together with ``link_preview``).
        protect_content: Default ``protect_content`` of every call.
        disable_notification: Default ``disable_notification`` of every call.
    """

    def __init__(
        self,
        token: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        client: httpx.AsyncClient | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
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
        self._storage: AsyncStorage = async_storage(MemoryStorage() if storage is None else storage)
        super().__init__(
            token,
            base_url,
            client=client,
            transport=transport,
            connect_retries=connect_retries,
            connect_backoff=connect_backoff,
            flood_retries=flood_retries,
            max_retry_after=max_retry_after,
            rate_limit=rate_limit,
            safe_edits=safe_edits,
            auto_answer_callbacks=auto_answer_callbacks,
            collect_albums=collect_albums,
            defaults=_bot_defaults(
                parse_mode, link_preview, link_preview_options, protect_content, disable_notification
            ),
        )
        self._client = client if client is not None else httpx.AsyncClient(timeout=DEFAULT_TIMEOUT, transport=transport)

    async def __aenter__(self) -> AsyncBot:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close_client()

    async def close_client(self) -> None:
        """Close the HTTP client if the bot created it; a client passed as ``client=`` is left open.

        The same as :meth:`Bot.close_client`, awaited: waits first for the tasks of :meth:`run_in_background`
        (DEC-094). Not named ``close``: ``close`` and ``log_out`` are Bot API methods.
        """
        await self._wait_background()
        if self._owns_client:
            await self._client.aclose()

    async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        # Built once: every retry sends the same request, files already read (DEC-025, DEC-045, DEC-061); a path or a
        # stream is read in a worker thread, so a slow disk or read() never blocks the event loop (DEC-160).
        fields, attachments = self._request(method, params, self._client.timeout)
        if attachments is not None:
            contents = attachments.read() if attachments.in_memory() else await asyncio.to_thread(attachments.read)
            fields = fields._replace(files=attachments.parts(contents))
        request = self._client.build_request("POST", **fields._asdict())
        if delay := self._rate_delay(method, params):
            await _async_sleep(delay)
        retry = 0
        while True:
            response = await self._send(method, request)
            try:
                result = self._parse(method, response, return_type)
            except TooManyRequests as exc:
                retry += 1
                delay = self._flood_delay(method, exc, retry)
                if delay is None:
                    raise
            except UndecodableResult:
                self._note_answer(method, params)  # done on Telegram's side: it counts as answered (DEC-165)
                raise
            else:
                self._note_answer(method, params)
                return result
            await _async_sleep(delay)

    async def _call_split(self, method: str, params: dict[str, Any]) -> list[Message]:
        # As Bot._call_split: planned first, then one awaited call per part, in order.
        return [await self._call(name, request, Message) for name, request in self._split_requests(method, params)]

    async def _send(self, method: str, request: httpx.Request, *, stream: bool = False) -> httpx.Response:
        """The answer to ``request``, sent again while it fails before leaving the bot (DEC-045, DEC-061).

        ``stream=True`` returns once the headers arrived; the caller reads the body and closes the answer.
        """
        attempt = 0
        while True:
            attempt += 1
            try:
                return await self._client.send(request, stream=stream)
            except httpx.RequestError as exc:
                delay = self._retry_delay(method, exc, attempt)
                if delay is None:
                    raise self._network_error(method, exc, attempt) from exc
            except Exception as exc:  # e.g. raise_for_status() in a response hook of the user's client
                self._redact(exc)
                raise
            await _async_sleep(delay)

    async def call(self, method: str, /, **params: Any) -> Any:
        """Call any Bot API method by its name from the docs, e.g. one added to Telegram after this release.

        The same as :meth:`Bot.call`, awaited: ``method`` by its docs name, ``params`` by their docs names (``None``
        dropped), the result as plain decoded JSON::

            result = await bot.call("sendMessage", chat_id=chat_id, text="Hi")
        """
        return await self._call(_method_name(method), drop_none(params), Any)

    async def broadcast(
        self,
        chat_ids: Iterable[_ChatIdT],
        send: Callable[[_ChatIdT], Awaitable[object]] | None = None,
        /,
        *,
        copy: Message | None = None,
    ) -> BroadcastReport:
        """Send to many chats, one after another, and report who got it: :meth:`Bot.broadcast`, awaited, with an
        ``async def`` ``send``::

            report = await bot.broadcast(user_ids, copy=post)

            async def send(chat_id):
                await bot.send_photo(photo, chat_id=chat_id, caption="New in stock")

            report = await bot.broadcast(user_ids, send)

        From a handler, ``bot.run_in_background(bot.broadcast, user_ids, copy=post)`` runs it as a task of its own.
        An exception that stops it, cancellation included, carries the report so far as ``broadcast_report``, so a
        retry can skip chats that already got the message.
        """
        self._check_broadcast(send, copy)
        if send is not None:
            self._check_kind(send, role="broadcast function")
        report = BroadcastReport()
        scope = _BroadcastScope(self)
        token = _broadcasting.set(scope)
        try:
            for chat_id in chat_ids:
                retry = 0
                while True:
                    try:
                        if copy is not None:
                            await self.copy_message(chat_id, copy.chat.id, copy.message_id)
                        elif send is not None:
                            await send(chat_id)
                    except TooManyRequests as exc:
                        retry += 1
                        delay = self._broadcast_delay(exc, retry)
                        if delay is None:
                            report.failed.append((chat_id, exc))
                            break
                        await _async_sleep(delay)
                    except UndecodableResult as exc:
                        _record_undecodable(report, chat_id, exc)
                        break
                    except (TelegramError, TransportError) as exc:
                        _record_failure(report, chat_id, exc, copying=copy is not None)
                        break
                    else:
                        report.sent.append(chat_id)
                        break
        except BaseException as exc:
            _attach_report(exc, report)
            raise
        finally:
            scope.active = False
            _broadcasting.reset(token)
        return report

    async def deep_link(self, payload: str | None = None, *, group: bool = False) -> str:
        """The ``t.me`` link that opens this bot with ``/start <payload>``: :meth:`Bot.deep_link`, awaited (the first
        call may make the one ``get_me()``)::

            link = await bot.deep_link("ref_42")
        """
        _check_deep_link_payload(payload)
        return _deep_link((await self._bot_me()).username, payload, group)

    @overload
    async def download(self, file: str | File | _HasFileId, /, *, save_to: None = None) -> bytes: ...
    @overload
    async def download(
        self, file: str | File | _HasFileId, /, *, save_to: str | os.PathLike[str] | IO[bytes]
    ) -> None: ...
    async def download(
        self, file: str | File | _HasFileId, /, *, save_to: str | os.PathLike[str] | IO[bytes] | None = None
    ) -> bytes | None:
        """Download a file the bot received: :meth:`Bot.download`, awaited::

            data = await bot.download(message.photo[-1])
            await bot.download(message.document, save_to="report.pdf")

        File writes run in a worker thread (``asyncio.to_thread``), except into an ``io.BytesIO``, so the event loop
        is not blocked. A cancelled download removes its ``.part`` file like a failed one.
        """
        _check_save_to(save_to)
        file_id, file_path = _download_source(file)
        if file_path is None:
            file_path = _fetched_path(await self.get_file(file_id))
        request = self._client.build_request("GET", self._file_url(file_path))
        response = await self._download_response(request)
        try:
            if save_to is None:
                return await response.aread()
            if isinstance(save_to, (str, os.PathLike)):
                part = _PartFile(save_to)
                try:
                    await asyncio.to_thread(part.open)
                    async for chunk in response.aiter_bytes(_DOWNLOAD_CHUNK):
                        await asyncio.to_thread(part.write, chunk)
                    await asyncio.to_thread(part.commit)
                except BaseException:
                    part.discard()  # in the loop: a cancelled task must not await again before cleaning up
                    raise
            elif isinstance(save_to, io.BytesIO):
                async for chunk in response.aiter_bytes(_DOWNLOAD_CHUNK):
                    save_to.write(chunk)
            else:
                async for chunk in response.aiter_bytes(_DOWNLOAD_CHUNK):
                    await asyncio.to_thread(save_to.write, chunk)
            return None
        except httpx.RequestError as exc:  # the body failed to arrive: a read timeout, a dropped connection
            raise self._network_error(_DOWNLOAD, exc, 1) from exc
        except Exception as exc:
            self._redact(exc)
            raise
        finally:
            await response.aclose()

    async def _download_response(self, request: httpx.Request) -> httpx.Response:
        """As :meth:`Bot._download_response`, awaited: the flood retry of the file GET (DEC-136)."""
        retry = 0
        while True:
            response = await self._send(_DOWNLOAD, request, stream=True)
            if response.is_success:
                return response
            try:
                await response.aread()
                error = self._download_error(response)
            except httpx.RequestError as exc:  # the error body failed to arrive
                raise self._network_error(_DOWNLOAD, exc, 1) from exc
            except Exception as exc:
                self._redact(exc)
                raise
            finally:
                await response.aclose()
            retry += 1
            delay = self._flood_delay(_DOWNLOAD, error, retry) if isinstance(error, TooManyRequests) else None
            if delay is None:
                raise error
            await _async_sleep(delay)

    def state(
        self, obj: object = None, /, *, user_id: int | None = None, chat_id: int | None = None
    ) -> AsyncStateHandle:
        """The state and data of one user in one chat: :meth:`Bot.state`, with the handle's methods awaited.

        ``bot.state(...)`` itself is a plain call; its methods are coroutines::

            await bot.state(message).set("ask_name")
            name = (await bot.state(message).get_data())["name"]
        """
        return AsyncStateHandle(self._storage, self._state_key(obj, user_id, chat_id))
