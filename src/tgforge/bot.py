"""``Bot`` and ``AsyncBot``: the transport behind the generated ``Methods`` / ``AsyncMethods`` (DEC-017, DEC-031).

Every generated method builds its wire-named parameters and calls ``_call``, which encodes them as a JSON body with
``msgspec`` (``multipart/form-data`` when a parameter is an :class:`~tgforge.input_file.InputFile`, DEC-025, or holds
one nested in a struct, sent as ``attach://<name>``, DEC-027),
POSTs them to ``<base_url>/bot<token>/<method>``, reads the ``{"ok": …, "result": …}`` envelope and decodes
``result`` into the method's return type with :func:`tgforge._generated.types.dec_hook` (DEC-016, DEC-022).
Both bots share that code in ``BotCore`` (:mod:`tgforge._core.bot`); only the HTTP call differs (DEC-024, DEC-162).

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
import contextlib
import io
import os
import secrets
import threading
import time
from collections.abc import Awaitable, Callable, Iterable
from types import TracebackType
from typing import IO, Any, Final, TypeVar, overload

import httpx

from tgforge._core.answers import DOWNLOAD
from tgforge._core.bot import BotCore
from tgforge._core.broadcast import (
    BroadcastScope,
    attach_report,
    broadcasting,
    check_broadcast,
    record_failure,
    record_undecodable,
)
from tgforge._core.checks import sync_result
from tgforge._core.deep_links import check_deep_link_payload, deep_link
from tgforge._core.defaults import bot_defaults
from tgforge._core.downloads import DOWNLOAD_CHUNK, check_save_to, download_source, fetched_path
from tgforge._core.downloads import HasFileId as _HasFileId  # the name the rendered signatures show
from tgforge._core.requests import method_name
from tgforge._core.retry import RetryAfter
from tgforge._generated.errors import TelegramError, TooManyRequests
from tgforge._generated.handlers import AsyncHandlers, Handlers
from tgforge._generated.methods import AsyncMethods, Methods, drop_none
from tgforge._generated.types import File, LinkPreviewOptions, Message
from tgforge.dispatcher import AsyncDispatcher, SyncDispatcher
from tgforge.filters import qualified_name
from tgforge.state._handle import AsyncStateHandle, StateHandle, async_storage, sync_storage
from tgforge.state._memory import MemoryStorage
from tgforge.state._storage import (
    DEFAULT_MAX_RECORD_SIZE,
    DEFAULT_STATE_TTL,
    AsyncStorage,
    Storage,
    check_bot_limits,
    take_bot_limits,
)
from tgforge.transport import TransportError, UndecodableResult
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


# The pauses before retries, looked up at call time: tests replace them so that nothing really waits.
_sleep = time.sleep
_async_sleep = asyncio.sleep
# The rate limiter's clock, looked up at call time: tests replace it with a fake one.
_monotonic = time.monotonic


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


class Bot(BotCore, SyncDispatcher, Methods, Handlers):
    """A Telegram bot: every Bot API method as a plain method (``bot.send_message(chat_id, "Hi")``).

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
    ``state_ttl=`` (seconds; 30 days by default, ``None`` for no expiry) and ``max_state_size=`` (bytes; 1 MiB by
    default, ``None`` for no limit) are the limits of the state (DEC-179): a built-in storage takes them for the
    options it was not given, so the priority is "explicit in the storage > on the bot > the default", and bots sharing
    a storage must give the same values for its unset options (else a ``ValueError`` here). A storage of your own keeps
    its own expiry; ``max_state_size`` still applies to it, unless it has a ``max_record_size`` attribute. A larger
    record raises :class:`~tgforge.state.StateTooLarge` before anything is written.

    Defaults for every call (DEC-084): ``parse_mode=`` (``"HTML"``, ``"MarkdownV2"``), ``link_preview=False`` (no link
    previews; or ``link_preview_options=`` a :class:`~tgforge.types.LinkPreviewOptions`, not both),
    ``protect_content=`` and ``disable_notification=``. Each fills its parameter wherever a call leaves it out: every
    method that takes it, shortcuts and :meth:`call` included, and the structs inside a call that have the field (the
    captions of a media group, inline query results, ``InputTextMessageContent``). A value passed to the call wins;
    ``parse_mode=""`` sends one message as plain text, and ``entities=`` / ``caption_entities=`` given in a call or a
    struct keep the default ``parse_mode`` out of it::

        bot = Bot(token, parse_mode="HTML", link_preview=False)
        bot.send_message(chat_id, "<b>bold</b>")  # sent with parse_mode="HTML"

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
        state_ttl: Seconds after its last write a state expires, unless the storage has ``ttl=`` (``None``: never).
        max_state_size: The largest encoded state record in bytes, unless the storage sets one (``None``: no limit).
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
        state_ttl: float | None = DEFAULT_STATE_TTL,
        max_state_size: int | None = DEFAULT_MAX_RECORD_SIZE,
        parse_mode: str | None = None,
        link_preview: bool | None = None,
        link_preview_options: LinkPreviewOptions | None = None,
        protect_content: bool | None = None,
        disable_notification: bool | None = None,
    ) -> None:
        own_storage = MemoryStorage() if storage is None else sync_storage(storage)
        self._storage: Storage = own_storage
        # Checked now, handed to the storage once the bot is built, so a failed bot leaves it unchanged (DEC-179).
        limits = check_bot_limits(own_storage, state_ttl=state_ttl, max_state_size=max_state_size)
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
            defaults=bot_defaults(
                parse_mode, link_preview, link_preview_options, protect_content, disable_notification
            ),
        )
        # Filled into the options the storage was not given; the limit is checked by the record encoder (DEC-179).
        self._max_record_size = take_bot_limits(own_storage, limits)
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
        if delay := self._rate_delay(method, params, _monotonic):
            _sleep(delay)
        attempt = 0
        while True:
            attempt += 1
            response = self._send(method, request)
            try:
                outcome = self._decide(method, response, return_type, attempt)
            except UndecodableResult:
                self._note_answer(method, params)  # done on Telegram's side: it counts as answered (DEC-165)
                raise
            if isinstance(outcome, RetryAfter):  # a TooManyRequests waited out (DEC-085)
                _sleep(outcome.seconds)
                continue
            self._note_answer(method, params)
            return outcome.value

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
        return self._call(method_name(method), drop_none(params), Any)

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
                bot.send_photo(chat_id, photo, caption="New in stock")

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
        check_broadcast(send, copy)
        if send is not None:
            self._check_kind(send, role="broadcast function")
        report = BroadcastReport()
        scope = BroadcastScope(self)
        token = broadcasting.set(scope)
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
                        record_undecodable(report, chat_id, exc)
                        break
                    except (TelegramError, TransportError) as exc:
                        record_failure(report, chat_id, exc, copying=copy is not None)
                        break
                    else:
                        report.sent.append(chat_id)
                        break
        except BaseException as exc:
            attach_report(exc, report)
            raise
        finally:
            scope.active = False
            broadcasting.reset(token)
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
        check_deep_link_payload(payload)
        return deep_link(self._bot_me().username, payload, group)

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
        check_save_to(save_to)
        file_id, file_path = download_source(file)
        if file_path is None:
            file_path = fetched_path(self.get_file(file_id))
        request = self._client.build_request("GET", self._file_url(file_path))
        response = self._download_response(request)
        try:
            if save_to is None:
                return response.read()
            if isinstance(save_to, (str, os.PathLike)):
                part = _PartFile(save_to)
                try:
                    part.open()
                    for chunk in response.iter_bytes(DOWNLOAD_CHUNK):
                        part.write(chunk)
                    part.commit()
                except BaseException:
                    part.discard()
                    raise
            else:
                for chunk in response.iter_bytes(DOWNLOAD_CHUNK):
                    save_to.write(chunk)
            return None
        except httpx.RequestError as exc:  # the body failed to arrive: a read timeout, a dropped connection
            raise self._network_error(DOWNLOAD, exc, 1) from exc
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
            response = self._send(DOWNLOAD, request, stream=True)
            if response.is_success:
                return response
            try:
                response.read()
                error = self._download_error(response)
            except httpx.RequestError as exc:  # the error body failed to arrive
                raise self._network_error(DOWNLOAD, exc, 1) from exc
            except Exception as exc:
                self._redact(exc)
                raise
            finally:
                response.close()
            retry += 1
            delay = self._flood_delay(DOWNLOAD, error, retry) if isinstance(error, TooManyRequests) else None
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
        return StateHandle(self._storage, self._state_key(obj, user_id, chat_id), self._max_record_size)


class AsyncBot(BotCore, AsyncDispatcher, AsyncMethods, AsyncHandlers):
    """A Telegram bot for ``asyncio``: every Bot API method as an ``async`` method.

    The same names, parameters, answers and errors as :class:`Bot`, awaited
    (``await bot.send_message(chat_id, "Hi")``), over an ``httpx.AsyncClient``: ``client=`` takes your own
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
    directly (DEC-071). ``state_ttl=`` and ``max_state_size=`` work as on :class:`Bot`, with the same priority
    "explicit in the storage > on the bot > the default".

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
        state_ttl: Seconds after its last write a state expires, unless the storage has ``ttl=`` (``None``: never).
        max_state_size: The largest encoded state record in bytes, unless the storage sets one (``None``: no limit).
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
        state_ttl: float | None = DEFAULT_STATE_TTL,
        max_state_size: int | None = DEFAULT_MAX_RECORD_SIZE,
        parse_mode: str | None = None,
        link_preview: bool | None = None,
        link_preview_options: LinkPreviewOptions | None = None,
        protect_content: bool | None = None,
        disable_notification: bool | None = None,
    ) -> None:
        own_storage = MemoryStorage() if storage is None else storage
        self._storage: AsyncStorage = async_storage(own_storage)
        # Checked now, handed to the storage once the bot is built, so a failed bot leaves it unchanged (DEC-179).
        limits = check_bot_limits(own_storage, state_ttl=state_ttl, max_state_size=max_state_size)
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
            defaults=bot_defaults(
                parse_mode, link_preview, link_preview_options, protect_content, disable_notification
            ),
        )
        # Filled into the options the storage was not given; the limit is checked by the record encoder (DEC-179).
        self._max_record_size = take_bot_limits(own_storage, limits)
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
        if delay := self._rate_delay(method, params, _monotonic):
            await _async_sleep(delay)
        attempt = 0
        while True:
            attempt += 1
            response = await self._send(method, request)
            try:
                outcome = self._decide(method, response, return_type, attempt)
            except UndecodableResult:
                self._note_answer(method, params)  # done on Telegram's side: it counts as answered (DEC-165)
                raise
            if isinstance(outcome, RetryAfter):  # a TooManyRequests waited out (DEC-085)
                await _async_sleep(outcome.seconds)
                continue
            self._note_answer(method, params)
            return outcome.value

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
        return await self._call(method_name(method), drop_none(params), Any)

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
                await bot.send_photo(chat_id, photo, caption="New in stock")

            report = await bot.broadcast(user_ids, send)

        From a handler, ``bot.run_in_background(bot.broadcast, user_ids, copy=post)`` runs it as a task of its own.
        An exception that stops it, cancellation included, carries the report so far as ``broadcast_report``, so a
        retry can skip chats that already got the message.
        """
        check_broadcast(send, copy)
        if send is not None:
            self._check_kind(send, role="broadcast function")
        report = BroadcastReport()
        scope = BroadcastScope(self)
        token = broadcasting.set(scope)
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
                        record_undecodable(report, chat_id, exc)
                        break
                    except (TelegramError, TransportError) as exc:
                        record_failure(report, chat_id, exc, copying=copy is not None)
                        break
                    else:
                        report.sent.append(chat_id)
                        break
        except BaseException as exc:
            attach_report(exc, report)
            raise
        finally:
            scope.active = False
            broadcasting.reset(token)
        return report

    async def deep_link(self, payload: str | None = None, *, group: bool = False) -> str:
        """The ``t.me`` link that opens this bot with ``/start <payload>``: :meth:`Bot.deep_link`, awaited (the first
        call may make the one ``get_me()``)::

            link = await bot.deep_link("ref_42")
        """
        check_deep_link_payload(payload)
        return deep_link((await self._bot_me()).username, payload, group)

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
        check_save_to(save_to)
        file_id, file_path = download_source(file)
        if file_path is None:
            file_path = fetched_path(await self.get_file(file_id))
        request = self._client.build_request("GET", self._file_url(file_path))
        response = await self._download_response(request)
        try:
            if save_to is None:
                return await response.aread()
            if isinstance(save_to, (str, os.PathLike)):
                part = _PartFile(save_to)
                try:
                    await asyncio.to_thread(part.open)
                    async for chunk in response.aiter_bytes(DOWNLOAD_CHUNK):
                        await asyncio.to_thread(part.write, chunk)
                    await asyncio.to_thread(part.commit)
                except BaseException:
                    part.discard()  # in the loop: a cancelled task must not await again before cleaning up
                    raise
            elif isinstance(save_to, io.BytesIO):
                async for chunk in response.aiter_bytes(DOWNLOAD_CHUNK):
                    save_to.write(chunk)
            else:
                async for chunk in response.aiter_bytes(DOWNLOAD_CHUNK):
                    await asyncio.to_thread(save_to.write, chunk)
            return None
        except httpx.RequestError as exc:  # the body failed to arrive: a read timeout, a dropped connection
            raise self._network_error(DOWNLOAD, exc, 1) from exc
        except Exception as exc:
            self._redact(exc)
            raise
        finally:
            await response.aclose()

    async def _download_response(self, request: httpx.Request) -> httpx.Response:
        """As :meth:`Bot._download_response`, awaited: the flood retry of the file GET (DEC-136)."""
        retry = 0
        while True:
            response = await self._send(DOWNLOAD, request, stream=True)
            if response.is_success:
                return response
            try:
                await response.aread()
                error = self._download_error(response)
            except httpx.RequestError as exc:  # the error body failed to arrive
                raise self._network_error(DOWNLOAD, exc, 1) from exc
            except Exception as exc:
                self._redact(exc)
                raise
            finally:
                await response.aclose()
            retry += 1
            delay = self._flood_delay(DOWNLOAD, error, retry) if isinstance(error, TooManyRequests) else None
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
        return AsyncStateHandle(self._storage, self._state_key(obj, user_id, chat_id), self._max_record_size)
