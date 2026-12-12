"""The request core of a bot (DEC-162): what sends, reads or waits on the calling side of ``BotCore``.

The request with its connect retries and flood waits (DEC-045, DEC-085), the rate limiter's wait (DEC-085, DEC-101),
the reading of uploads (DEC-025, DEC-160), ``call`` (DEC-028), ``split=True`` (DEC-088), downloads (DEC-091,
DEC-111, DEC-136), broadcasts (DEC-092, DEC-113), ``deep_link`` (DEC-090) and ``close_client`` with the context
manager, and ``bot.state(...)`` (DEC-068). What does no I/O is :class:`~tgforge._core.bot.BotCore`'s; the
constructors and the class docstrings are in :mod:`tgforge.bot`, which assembles ``Bot`` / ``AsyncBot`` from this class,
the handler mixin and their options.

Written once for both bots: the docstrings here are ``Bot``'s (what the docs show), each saying what differs on
``AsyncBot``. Private; names here may change at any release.
"""

from __future__ import annotations

import io
import os
from collections.abc import Awaitable, Callable, Iterable
from types import TracebackType
from typing import IO, Any, Self, TypeVar, overload

import httpx

import tgforge._io.aio as primitives
from tgforge._async.state import AsyncStateHandle
from tgforge._core import limiter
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
from tgforge._core.deep_links import check_deep_link_payload, deep_link
from tgforge._core.downloads import DOWNLOAD_CHUNK, check_save_to, download_source, fetched_path
from tgforge._core.downloads import HasFileId as _HasFileId  # the name the rendered signatures show
from tgforge._core.requests import method_name
from tgforge._core.retry import RetryAfter
from tgforge._generated.errors import TelegramError, TooManyRequests
from tgforge._generated.methods import AsyncMethods, drop_none
from tgforge._generated.types import File, Message
from tgforge._io.files import PartFile
from tgforge.dispatcher import AsyncDispatcher
from tgforge.filters import qualified_name
from tgforge.state._storage import AsyncStorage
from tgforge.transport import TransportError, UndecodableResult
from tgforge.utils.broadcast import BroadcastReport

__all__: list[str] = []

_ChatIdT = TypeVar("_ChatIdT", bound=int | str)
"""The chat ids of a broadcast: ``send`` takes what ``chat_ids`` holds (``int`` ids, ``@channel`` names or both)."""


class AsyncBotBase(BotCore, AsyncDispatcher, AsyncMethods):
    """The calling side of a bot: ``BotCore``'s requests sent with the bot's ``httpx`` client, the dispatcher, and the
    generated methods that call :meth:`_call`."""

    _client: httpx.AsyncClient
    """The bot's HTTP client, its own or the one passed as ``client=`` (set by the constructor)."""
    _storage: AsyncStorage
    """Where ``bot.state(...)`` and the sessions keep state (set by the constructor; a sync storage adapted on
    ``AsyncBot``)."""
    _max_record_size: int | None
    """The largest encoded state record, in bytes (set by the constructor, DEC-179)."""

    async def __aenter__(self) -> Self:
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

        Waits first until the work of :meth:`run_in_background` is done (DEC-094): its threads on ``Bot``, its tasks on
        ``AsyncBot``, where it is awaited. Not named ``close``: ``close`` and
        ``log_out`` are Bot API methods (``bot.close()`` closes the bot instance on the Bot API server).
        """
        await self._wait_background()
        if self._owns_client:
            await self._client.aclose()

    async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
        # Built once: every retry sends the same request, files already read (DEC-025, DEC-045, DEC-061); on AsyncBot a
        # path or a stream is read in a worker thread, so a slow disk or read() never blocks the event loop (DEC-160).
        fields, attachments = self._request(method, params, self._client.timeout)
        if attachments is not None:
            if attachments.in_memory():
                contents = attachments.read()
            else:
                contents = await primitives.run_blocking(attachments.read)
            fields = fields._replace(files=attachments.parts(contents))
        request = self._client.build_request("POST", **fields._asdict())
        if delay := self._rate_delay(method, params, limiter.monotonic):
            await primitives.sleep(delay)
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
                await primitives.sleep(outcome.seconds)
                continue
            self._note_answer(method, params)
            return outcome.value

    async def _call_split(self, method: str, params: dict[str, Any]) -> list[Message]:
        # Planned (and checked) before anything is sent; each part is a call of its own: defaults, the limiter and
        # the retries apply per request. A failing part raises, the earlier ones stay sent (DEC-088).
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
            await primitives.sleep(delay)

    def state(
        self, obj: object = None, /, *, user_id: int | None = None, chat_id: int | None = None
    ) -> AsyncStateHandle:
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

        On ``AsyncBot`` ``bot.state(...)`` itself is a plain call and returns an ``AsyncStateHandle``, whose methods are
        coroutines::

            await bot.state(message).set("ask_name")
            name = (await bot.state(message).get_data())["name"]
        """
        return AsyncStateHandle(self._storage, self._state_key(obj, user_id, chat_id), self._max_record_size)

    async def call(self, method: str, /, **params: Any) -> Any:
        """Call any Bot API method by its name from the docs, e.g. one added to Telegram after this release.

        ``method`` is the docs name (``"sendMessage"``, not ``send_message``); ``params`` are passed by their docs
        names, and those left at ``None`` are dropped. Encoding, uploads (``InputFile`` at the top level or nested
        in structs, DEC-025, DEC-027) and errors are the same as for the generated methods. The result is the plain
        decoded JSON of ``result`` (``dict``, ``list``, ``str``, ``int``, ``bool``…), not a typed object::

            result = bot.call("sendMessage", chat_id=chat_id, text="Hi")
            result["message_id"]

        On ``AsyncBot`` it is awaited: ``result = await bot.call("sendMessage", chat_id=chat_id, text="Hi")``.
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

        On ``AsyncBot`` it is awaited (``report = await bot.broadcast(user_ids, copy=post)``) and ``send`` is an
        ``async def`` (``await bot.send_photo(chat_id, photo)`` inside); ``run_in_background`` runs it as a task of its
        own.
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
                            what = f"broadcast function {qualified_name(send)}"
                            await primitives.function_result(send(chat_id), what)
                    except TooManyRequests as exc:
                        retry += 1
                        delay = self._broadcast_delay(exc, retry)
                        if delay is None:
                            report.failed.append((chat_id, exc))
                            break
                        await primitives.sleep(delay)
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
        cached for the bot's lifetime (the same one ``commands=`` uses, DEC-054). Awaited on ``AsyncBot``
        (``link = await bot.deep_link("ref_42")``), as its first call may make that ``get_me()``.
        """
        check_deep_link_payload(payload)
        me = await self._bot_me()
        return deep_link(me.username, payload, group)

    @overload
    async def download(self, file: str | File | _HasFileId, /, *, save_to: None = None) -> bytes: ...
    @overload
    async def download(
        self, file: str | File | _HasFileId, /, *, save_to: str | os.PathLike[str] | IO[bytes]
    ) -> None: ...
    async def download(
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

        On ``AsyncBot`` it is awaited (``data = await bot.download(message.photo[-1])``); file writes run in a worker
        thread (``asyncio.to_thread``), except into an ``io.BytesIO``, so the event loop is not blocked, and a
        cancelled download removes its ``.part`` file like a failed one.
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
                part = PartFile(save_to)
                try:
                    await primitives.run_blocking(part.open)
                    async for chunk in response.aiter_bytes(DOWNLOAD_CHUNK):
                        await primitives.run_blocking(part.write, chunk)
                    await primitives.run_blocking(part.commit)
                except BaseException:
                    part.discard()  # not in a worker thread: a cancelled task must not wait again before cleaning up
                    raise
            elif isinstance(save_to, io.BytesIO):
                async for chunk in response.aiter_bytes(DOWNLOAD_CHUNK):
                    save_to.write(chunk)
            else:
                async for chunk in response.aiter_bytes(DOWNLOAD_CHUNK):
                    await primitives.run_blocking(save_to.write, chunk)
            return None
        except httpx.RequestError as exc:  # the body failed to arrive: a read timeout, a dropped connection
            raise self._network_error(DOWNLOAD, exc, 1) from exc
        except Exception as exc:
            self._redact(exc)
            raise
        finally:
            await response.aclose()

    async def _download_response(self, request: httpx.Request) -> httpx.Response:
        """The streamed 2xx answer to the file GET ``request``; an error answer raises, a ``TooManyRequests`` only
        once the flood retry gives up (DEC-136): the same GET is sent again after ``retry_after``, so the download
        starts from scratch (nothing was written yet, the status comes before the body)."""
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
            await primitives.sleep(delay)
