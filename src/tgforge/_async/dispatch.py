"""The dispatch chain of a bot (DEC-162): running one update, from its arrival to its handler and the error handler.

The middleware chain (DEC-043, DEC-059), the filters, some of which wait (``commands=``'s one ``get_me()``,
``admin_only=``'s ``get_chat_member()``, a ``func=`` returning an awaitable on ``AsyncBot``; DEC-053, DEC-054,
DEC-057), the first matching handler (DEC-041), ``throttle=`` and ``on_throttled`` (DEC-093), the error handler
(DEC-044, DEC-060), the auto-answer of a callback query (DEC-087, DEC-166), the ``context`` of the update with its
session, the state key's lock and the write-back (DEC-067, DEC-070, DEC-072, DEC-076 … DEC-078), a received update
held as an album part or dispatched (DEC-089, DEC-109), the dispatch of a flushed album, and ``process_update`` with
the window of updates sent again (DEC-064, DEC-168). What does no I/O is in ``DispatcherCore``
(``tgforge._core.dispatcher``) and ``ContextSlot`` (``tgforge._core.context``); polling, the webhook server, the
workers, the album timer, background work and the shutdown are in :mod:`tgforge.dispatcher`, which builds
``SyncDispatcher`` / ``AsyncDispatcher`` on this class (DEC-181).

Written once for both bots: the docstrings here are ``Bot``'s, each saying what differs on ``AsyncBot``. Private;
names here may change at any release.
"""

from __future__ import annotations

import contextlib
from collections.abc import Awaitable, Sequence
from typing import TYPE_CHECKING, Any, cast

import tgforge._io.aio as primitives
from tgforge._async.state import AsyncKeyLocks, AsyncSession
from tgforge._core.albums import AlbumParts, album_update
from tgforge._core.context import ContextSlot
from tgforge._core.dispatcher import DispatcherCore
from tgforge._core.log import log_unmatched
from tgforge._core.registry import admin_answers, call_next_once, is_admin, usernames_of
from tgforge._generated.methods import AsyncMethods
from tgforge._generated.types import BotFullInfo, Message, Update
from tgforge.context import Context
from tgforge.filters import Check, qualified_name

__all__: list[str] = []


async def _ready_session(slot: ContextSlot) -> AsyncSession:
    """The update's session for a ``state=`` check: on ``AsyncBot`` its key's lock is held (DEC-078) and its record
    read when the storage cannot be read lazily (DEC-076), since a property cannot wait; on ``Bot`` the first state
    read does both."""
    session: AsyncSession = slot.get_session()
    await primitives.wait_before_property(session.lock)
    await primitives.wait_before_property(session.load)
    return session


async def _ready_context(slot: ContextSlot) -> Context[Any]:
    """The update's ``context`` for a function that declares it, its session ready as in :func:`_ready_session`."""
    context = slot.get()
    await _ready_session(slot)
    return context


async def _error_context(slot: ContextSlot | None) -> Context[Any] | None:
    """The ``context`` of an error handler (``None`` without an update), its session ready when it can be.

    A failed read on ``AsyncBot`` (often the very error being reported) does not keep the error handler from running:
    it gets the ``context`` anyway, and ``context.state`` / ``context.data`` on it raise ``RuntimeError``.
    """
    if slot is None:
        return None
    context = slot.get()
    await primitives.wait_before_property(slot.session.lock)
    with contextlib.suppress(Exception):
        await primitives.wait_before_property(slot.session.load)
    return context


async def _passes(checks: tuple[Check, ...], parts: Sequence[Any], slot: ContextSlot) -> bool:
    """All ``checks`` pass for every one of ``parts`` (the payload, or the parts of an album, DEC-089): tried in order
    up to the first that fails; a ``state=`` check gets the update's session (DEC-077). On ``AsyncBot`` an awaitable
    result is awaited; on ``Bot`` it is a ``TypeError`` naming the check."""
    for check in checks:
        for part in [await _ready_session(slot)] if check.takes_state else parts:
            if not await primitives.filter_result(check.test(part), check.name):
                return False
    return True


class AsyncDispatchChain(DispatcherCore):
    """Running an update on a bot: middleware, filters, the handler, the error handler, the write-back and the
    auto-answer; the base of the flavour's dispatcher."""

    if TYPE_CHECKING:  # defined by the bot

        async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any: ...

    @property
    def _api(self) -> AsyncMethods:
        """This bot as its generated Bot API methods: the dispatcher is mixed into the bot only (DEC-124)."""
        return cast(AsyncMethods, self)

    def __init__(self) -> None:
        super().__init__()
        self._me_lock = primitives.Lock()  # handlers run at the same time (DEC-047): one getMe for all
        self._state_locks = AsyncKeyLocks()  # one update of a state key at a time (DEC-072)

    async def _bot_me(self) -> BotFullInfo:
        """The bot itself from one ``get_me()``, made on first use and cached for the bot's lifetime (DEC-054)."""
        if self._me is None:
            await self._me_lock.acquire()
            try:
                if self._me is None:
                    self._me = await self._api.get_me()
            finally:
                self._me_lock.release()
        return self._me

    def _bot_usernames(self) -> frozenset[str] | Awaitable[frozenset[str]]:
        """The bot's lowercased usernames from one cached ``get_me()`` (DEC-054): the cached set, else (on
        ``AsyncBot`` an awaitable of) the set from the bot's ``get_me()``."""
        if self._usernames is not None:
            return self._usernames
        return self._fetch_usernames()

    async def _fetch_usernames(self) -> frozenset[str]:
        self._usernames = usernames_of(await self._bot_me())
        return self._usernames

    async def _is_chat_admin(self, chat_id: int, user_id: int) -> bool:
        """The user is the creator or an administrator of the chat: one ``get_chat_member()`` per dispatch (DEC-057,
        DEC-109)."""
        answers = admin_answers.get()
        if answers is not None and (chat_id, user_id) in answers:
            return answers[chat_id, user_id]
        answer = is_admin(await self._api.get_chat_member(chat_id, user_id))
        if answers is not None:
            answers[chat_id, user_id] = answer
        return answer

    async def process_update(self, data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None:
        """Dispatch one update received by a webhook (DEC-048); for a web framework's view.

        ``data`` is the request body as it came (``bytes`` or ``str``), the body decoded as JSON (a ``dict``), or an
        :class:`~tgforge.types.Update`. The update goes through middleware, the first matching handler and the error
        handler, as with :meth:`run_polling`, but right here, in the calling thread: no workers (the web server has its
        own), and this returns when the handler is done. A body that cannot be decoded (not JSON, or not an update this
        version knows how to read, or a ``dict`` that cannot be encoded as JSON) is logged as a warning and reaches the
        error handler as an :class:`~tgforge.errors.UndecodableUpdate`; when its ``update_id`` can be read, the
        kind-less ``Update(update_id=…)`` goes through middleware first. Exceptions of handlers do not leave here
        (DEC-044), so the view can always answer 200 and Telegram does not send the update again. Any other type of
        ``data`` is a ``TypeError``. An update Telegram sends again all the same (its 200 lost on the way) is skipped
        with a ``DEBUG`` record: the ``update_id`` of the last 10 000 updates taken are remembered (DEC-168).

        An album part (``collect_albums=True``, DEC-089) is held and this returns at once; the call that brings the
        tenth part dispatches the album here, otherwise it is dispatched 1 s after its last part in a thread of its own
        (or by the workers of :meth:`run_webhook`). Parts that reach other processes are not seen here. The timer needs
        a long-lived process to flush on time; an album whose second is up is also dispatched by the next call, whatever
        update it brings, and one still held when the process exits is lost.

        Check the ``X-Telegram-Bot-Api-Secret-Token`` header with :func:`tgforge.webhook.check_secret_token` before
        calling this::

            if not check_secret_token(request.headers.get(SECRET_TOKEN_HEADER), SECRET):
                return Response(status=403)
            bot.process_update(request.get_data())
            return Response(status=200)

        On ``AsyncBot`` it is awaited (``await bot.process_update(await request.body())``) and dispatches in the calling
        task; the album timer is a task of the running loop, so it needs a long-lived event loop: with a loop per
        request (``asyncio.run`` per call) it dies with the loop, and an overdue album is dispatched by the next call
        instead.
        """
        update, undecodable = self._webhook_update(data)
        if self._sent_again(update):
            return
        if update is not None:
            await self._receive(update)
        if undecodable is not None:
            await self._report(undecodable, update)

    async def _dispatch_updates(self, updates: list[Update]) -> None:
        """Dispatch a ``getUpdates`` batch in order, then report its undecodable updates to the error handler."""
        for _, work in self._batch_work(updates):
            await work()

    async def _receive(self, update: Update) -> None:
        """Dispatch a received ``update``, or hold it as an album part; an album it completes is dispatched here
        (DEC-089)."""
        for first, album in self._collect(update):
            await self._dispatch(first, album)

    async def _dispatch_parts(self, parts: AlbumParts) -> None:
        """Dispatch a flushed album as its first part's update (DEC-089)."""
        await self._dispatch(*album_update(parts))

    async def _dispatch(self, update: Update, album: list[Message] | None = None) -> bool:
        """Pass ``update`` through the middleware to its first matching handler; ``True`` if a handler ran (DEC-043).

        ``album`` holds the parts of a collected album, ``update`` being the first part's (DEC-089). An ``Exception``
        escaping the chain goes to the error handler, or is logged (DEC-044); ``False`` then.
        """
        slot = ContextSlot(self, update, AsyncSession, album)
        self._track_answer(update, slot)
        try:
            handled = await self._run_chain(update, slot)
            if slot.session is not None:
                await slot.session.save()  # once, after the chain returned (DEC-070)
        except Exception as error:
            handled = False
            await self._report(error, update, slot)
        finally:
            # held since the first state read (on AsyncBot: since context or state= first needed it), write-back and
            # error handler included (DEC-072, DEC-078)
            slot.release()
            query_id = self._unanswered(slot)
        if query_id is not None:
            await self._auto_answer(query_id, update)
        return handled

    async def _auto_answer(self, query_id: str, update: Update) -> None:
        """Send the empty ``answerCallbackQuery`` of DEC-087; a failure is logged, never raised."""
        try:
            await self._call("answerCallbackQuery", {"callback_query_id": query_id}, bool)
        except Exception as error:
            self._log_failed_answer(error, query_id, update)

    async def _report(
        self, error: Exception, update: Update | None, slot: ContextSlot | None = None, source: str | None = None
    ) -> None:
        """Hand ``error`` to the error handler, or log it; an error handler's own exception is logged (DEC-044).

        ``slot`` holds the ``context`` of the update whose dispatch failed; without it a ``context`` is built when
        declared. ``source`` names what raised it in log records when no update did (background work, DEC-112)."""
        handler = self._error_handler
        if handler is None:
            self._log_error(error, update, source)
            return
        own: ContextSlot | None = None  # the slot made here, released here
        if slot is None and update is not None and self._error_takes_ctx:
            slot = own = ContextSlot(self, update, AsyncSession)
        try:
            if self._error_takes_ctx:
                result = handler(error, update, await _error_context(slot))
            else:
                result = handler(error, update)
            await primitives.function_result(result, f"error handler {qualified_name(handler)}")
        except Exception as failure:
            self._log_failed_error_handler(failure, error, update, source)
        finally:
            if own is not None:
                own.release()

    async def _run_chain(self, update: Update, slot: ContextSlot) -> bool:
        """The middleware chain around :meth:`_handle`; exceptions propagate."""
        middlewares = tuple(self._middlewares)
        handled = False

        async def run(index: int) -> None:
            nonlocal handled
            if index == len(middlewares):
                handled = await self._handle(update, slot)
                return
            middleware, takes_ctx = middlewares[index]
            called: list[bool] = []

            async def call_next() -> None:
                call_next_once(called, middleware)
                await run(index + 1)

            if takes_ctx:
                result = middleware(update, call_next, await _ready_context(slot))
            else:
                result = middleware(update, call_next)
            await primitives.function_result(result, f"middleware {qualified_name(middleware)}")

        await run(0)
        return handled

    async def _handle(self, update: Update, slot: ContextSlot) -> bool:
        """Run the first matching handler of ``update`` with its payload; ``False`` if it was skipped (DEC-041)."""
        found = self._candidates(update)
        if found is None:
            return False
        kind, payload, handlers = found
        parts = (payload,) if slot.album is None else slot.album
        answers = admin_answers.set({})  # admin_only= asks once per dispatch (DEC-109)
        try:
            for handler in handlers:
                if await _passes(handler.checks, parts, slot):
                    break
            else:
                log_unmatched(update, kind)
                return False
        finally:
            admin_answers.reset(answers)
        slot.answer_matched = True  # a handler was chosen: its callback query is auto-answered if left (DEC-087)
        throttled = self._throttled(handler, kind, payload, update)
        if throttled is not None:
            notify = self._throttled_handler
            if throttled and notify is not None:  # throttled is True only with an on_throttled handler
                if self._throttled_takes_ctx:
                    result = notify(payload, await _ready_context(slot))
                else:
                    result = notify(payload)
                await primitives.function_result(result, f"throttled handler {qualified_name(notify)}")
            return False
        if handler.takes_ctx:
            result = handler.callback(payload, await _ready_context(slot))
        else:
            result = handler.callback(payload)
        await primitives.function_result(result, f"handler {qualified_name(handler.callback)}")
        return True
