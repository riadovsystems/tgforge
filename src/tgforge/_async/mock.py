"""The mock bots' cores (DEC-115, DEC-125, DEC-126, DEC-162): what of ``MockBot`` / ``AsyncMockBot`` waits, written
once.

``AsyncMockBase`` is the base of ``tgforge.testing.AsyncMockBot``, generated into ``tgforge._sync.mock`` as
``MockBase``, the base of ``MockBot``: feeding updates (``feed_message``, ``feed_callback_query``, ``feed_update``,
``flush_albums``), the fed errors no error handler took, the album timer a fed album does not start, the recorded call
answered through the fake transport, and that transport. The sans-IO part (the answers, the defaults, the made-up
updates) is ``tgforge._core.mock.MockCore``; the public classes with their constructors are in ``tgforge.testing``.
"""

from __future__ import annotations

from typing import Any

import httpx

from tgforge._core.mock import (
    USER_ID,
    ChatType,
    Files,
    MockCore,
    answer_body,
    fed_errors,
    feeding,
    respond,
    wrong_answer,
)
from tgforge._generated.types import Message, Update
from tgforge.bot import AsyncBot
from tgforge.transport import UndecodableResult

__all__ = []


class AsyncFakeTransport(httpx.AsyncBaseTransport):
    """The in-process transport of a mock bot: the answer prepared for the request, or a file set with ``set_file``."""

    def __init__(self, files: Files) -> None:
        self._files = files

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        return respond(request, self._files)


class AsyncMockBase(MockCore, AsyncBot):
    """A bot that never leaves the process: the base of the mock bots (DEC-115)."""

    async def feed_message(
        self,
        text: str,
        *,
        user_id: int = USER_ID,
        chat_id: int | None = None,
        chat_type: ChatType = "private",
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

        On ``AsyncMockBot`` it is awaited: it returns when the handler is done.
        """
        await self.feed_update(self._message_update(text, user_id, chat_id, chat_type, first_name, username))

    async def feed_callback_query(
        self,
        data: str,
        *,
        message: Message | None = None,
        user_id: int = USER_ID,
        chat_id: int | None = None,
        chat_type: ChatType = "private",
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

        On ``AsyncMockBot`` it is awaited: it returns when the handler is done.
        """
        update = self._callback_query_update(data, message, user_id, chat_id, chat_type, first_name, username)
        await self.feed_update(update)

    async def feed_update(self, data: bytes | bytearray | str | dict[str, Any] | Update, /) -> None:
        """Dispatch any update: what :meth:`~tgforge.bot.Bot.process_update` takes (the JSON as ``bytes`` / ``str``,
        a ``dict``, or an :class:`~tgforge.types.Update`), in the calling thread (DEC-126).

        Unlike ``process_update``, an exception no error handler takes is raised out of here, so a failing handler
        fails the test; a body that cannot be decoded raises its :class:`~tgforge.errors.UndecodableUpdate` the same
        way. An album part is held (``collect_albums=True``): its album is dispatched by the ``feed_*`` call that
        brings its tenth part, or by :meth:`flush_albums`; nothing runs in the background. An update whose
        ``update_id`` was fed before is skipped, as Telegram's resend is by ``process_update`` (DEC-168); the updates
        :meth:`feed_message` and :meth:`feed_callback_query` make have ids from 1 000 000 000 up, apart from the
        small ids of hand-written updates.

        On ``AsyncMockBot`` it is awaited: dispatched in the calling task.
        """
        with feeding():
            await self.process_update(data)

    async def flush_albums(self) -> None:
        """Dispatch every album held now, oldest first, in the calling thread (DEC-126).

        Fed album parts (``collect_albums=True``) wait like on a real bot, where an album goes to the handler 1 s
        after its last part; this stands for that second passing. Each album reaches the handler once, as its first
        part with ``context.album`` holding the parts in order; errors are raised as by :meth:`feed_update`::

            for part in parts:
                bot.feed_update(part)
            bot.flush_albums()

        On ``AsyncMockBot`` it is awaited: every album held is dispatched in the calling task.
        """
        with feeding():
            for parts in self._albums.drain():
                await self._dispatch_parts(parts)

    async def _report(
        self, error: Exception, update: Update | None, slot: Any = None, source: str | None = None
    ) -> None:
        errors = fed_errors.get()
        if errors is not None and source is None and self._error_handler is None:
            errors.append(error)  # raised by the feed_* call when the dispatch is over (DEC-126)
            return
        await super()._report(error, update, slot, source)

    def _ensure_album_timer(self) -> None:
        if fed_errors.get() is None:  # a fed album waits for flush_albums() or its tenth part (DEC-126)
            super()._ensure_album_timer()

    async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        body = self._prepare(method, self._with_defaults(method, params), return_type)
        token = answer_body.set(body)
        try:
            return await super()._call(method, params, return_type)
        except UndecodableResult as exc:  # only a set answer can fail to decode (DEC-165)
            raise wrong_answer(method, return_type, exc) from None
        finally:
            answer_body.reset(token)
