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

from tgforge._async.mock import AsyncFakeTransport, AsyncMockBase
from tgforge._core.mock import TOKEN, Call
from tgforge._generated.types import LinkPreviewOptions
from tgforge._sync.mock import FakeTransport, MockBase
from tgforge.bot import (
    DEFAULT_BASE_URL,
    DEFAULT_CONNECT_BACKOFF,
    DEFAULT_CONNECT_RETRIES,
    DEFAULT_FLOOD_RETRIES,
    DEFAULT_MAX_RETRY_AFTER,
)
from tgforge.state._storage import DEFAULT_MAX_RECORD_SIZE, DEFAULT_STATE_TTL, AsyncStorage, Storage

__all__ = ["AsyncMockBot", "Call", "MockBot"]


class MockBot(MockBase):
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
            TOKEN,
            base_url=base_url,
            transport=FakeTransport(self._served_file),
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


class AsyncMockBot(AsyncMockBase):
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
            TOKEN,
            base_url=base_url,
            transport=AsyncFakeTransport(self._served_file),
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
