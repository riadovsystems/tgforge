"""``Bot`` and ``AsyncBot``: the transport behind the generated ``Methods`` / ``AsyncMethods`` (DEC-017, DEC-031).

Every generated method builds its wire-named parameters and calls ``_call``, which encodes them as a JSON body with
``msgspec`` (``multipart/form-data`` when a parameter is an :class:`~tgforge.input_file.InputFile`, DEC-025, or holds
one nested in a struct, sent as ``attach://<name>``, DEC-027),
POSTs them to ``<base_url>/bot<token>/<method>``, reads the ``{"ok": …, "result": …}`` envelope and decodes
``result`` into the method's return type with :func:`tgforge._generated.types.dec_hook` (DEC-016, DEC-022).
Both bots share that code in ``BotCore`` (:mod:`tgforge._core.bot`); what sends, reads or waits is written once in
:mod:`tgforge._async.bot` and generated for ``Bot`` into :mod:`tgforge._sync.bot` (DEC-024, DEC-162).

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

from typing import Final

import httpx

from tgforge._async.bot import AsyncBotBase
from tgforge._core.defaults import bot_defaults
from tgforge._generated.handlers import AsyncHandlers, Handlers
from tgforge._generated.types import LinkPreviewOptions
from tgforge._sync.bot import BotBase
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


class Bot(BotBase, Handlers):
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


class AsyncBot(AsyncBotBase, AsyncHandlers):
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

    def state(
        self, obj: object = None, /, *, user_id: int | None = None, chat_id: int | None = None
    ) -> AsyncStateHandle:
        """The state and data of one user in one chat: :meth:`Bot.state`, with the handle's methods awaited.

        ``bot.state(...)`` itself is a plain call; its methods are coroutines::

            await bot.state(message).set("ask_name")
            name = (await bot.state(message).get_data())["name"]
        """
        return AsyncStateHandle(self._storage, self._state_key(obj, user_id, chat_id), self._max_record_size)
