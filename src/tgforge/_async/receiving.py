"""Receiving updates on a bot (DEC-162, DEC-182, DEC-183): long polling and the webhook server with their workers, the
album timer with its hand-over, background work, and the graceful shutdown.

``run_polling`` loops ``getUpdates`` and hands each update to a bounded set of workers (DEC-046, DEC-047, DEC-062,
DEC-063), retrying the failures time heals after a pause that ``stop_polling`` ends; ``health()`` follows it and
``health_port`` serves it (DEC-152). ``run_webhook`` serves the updates Telegram posts (DEC-048, DEC-065), through
the same workers (the server itself is ``webhook_server``). The album timer hands each album over when it is due, to
the workers of the running ``run_polling`` / ``run_webhook`` or to a thread or task of its own (DEC-089, DEC-109).
``run_in_background``'s work is waited for at the shutdown and by ``close_client()`` (DEC-094, DEC-112). The shutdown
(DEC-047, DEC-063): the albums held are handed out once the handlers in flight are done, then those finish, then the
background work, then the handled updates are confirmed; a second Ctrl+C (on ``AsyncBot`` a second cancellation) stops
the waiting.

What differs between the flavours is in the ``tgforge._io`` pair: the workers (threads / tasks), the stop of a run
(``Bot`` sees it when a ``getUpdates`` in progress returns, ``AsyncBot`` abandons the request), the waits in ticks of
``Bot``'s main thread (Ctrl+C on Windows, DEC-169), what interrupts a run (Ctrl+C / the task's cancellation), the timer
(a thread / a task), background work (a daemon thread with a future / a task) and the servers (threads / tasks).
``run_in_background``'s public signature stays per flavour in :mod:`tgforge.dispatcher`.

Written once for both bots: the docstrings here are ``Bot``'s, each saying what differs on ``AsyncBot``. Private;
names here may change at any release.
"""

from __future__ import annotations

import functools
from collections.abc import Awaitable, Callable, Sequence
from typing import TYPE_CHECKING, Any

import tgforge._io.aio as primitives
from tgforge._async.dispatch import AsyncDispatchChain
from tgforge._async.health_server import AsyncHealthServer
from tgforge._async.webhook_server import listen_webhook
from tgforge._core import albums as albums_core
from tgforge._core.albums import AlbumParts, log_dropped
from tgforge._core.health import HEALTH_HOST
from tgforge._core.log import logger, which
from tgforge._core.receiving import POLLING_TIMEOUT, WEBHOOK_HOST, WEBHOOK_PORT, WORKERS, Offset
from tgforge._core.webhook import Endpoint, webhook_options
from tgforge.filters import qualified_name

if TYPE_CHECKING:
    import ssl

__all__: list[str] = []


class AsyncReceiver(AsyncDispatchChain):
    """Receiving updates on a bot: polling, its workers, the album timer, background work and the shutdown; the base of
    the flavour's dispatcher."""

    def __init__(self) -> None:
        super().__init__()
        self._polling_stop: primitives.Signal | None = None  # set by stop_polling while run_polling runs (DEC-046)
        self._webhook_stop: primitives.Signal | None = None  # set by stop_webhook while run_webhook runs (DEC-065)
        self._album_task: primitives.Task | None = None  # the album timer, running while albums are held (DEC-109)
        self._album_wake = primitives.Wake(self._albums.condition)  # wakes the timer; made again with each timer
        self._album_delivery: list[AlbumParts] | None = None  # the albums of the timer's hand-over in progress
        self._album_tasks: set[Any] = set()  # albums dispatched outside the workers (process_update), on AsyncBot
        self._background_tasks = primitives.Background()  # run_in_background work not done yet (DEC-094, DEC-112)

    async def run_polling(
        self,
        *,
        timeout: int = POLLING_TIMEOUT,
        allowed_updates: Sequence[str] | None = None,
        workers: int = WORKERS,
        health_port: int | None = None,
        health_host: str = HEALTH_HOST,
        health_window: float | None = None,
    ) -> None:
        """Receive updates with long polling and dispatch them until :meth:`stop_polling` is called (DEC-046).

        Loops ``getUpdates`` with the long-poll ``timeout`` (seconds Telegram holds the request open while there is
        nothing new, 10 by default) and the offset after the last update received, so each update is fetched once.
        Each update goes through middleware, the first matching handler and the error handler (``@bot.on_error``),
        which also gets the updates that could not be decoded. ``allowed_updates`` is computed from the kinds that have
        handlers, those of included routers too (with no handler at all, ``[]``: Telegram's default kinds), so opt-in
        kinds such as ``chat_member`` arrive as soon as they have a handler; pass a list to choose yourself.

        Updates are handled in a pool of ``workers`` threads (2 by default, DEC-047): at most ``workers`` at a time,
        and fetching waits while all of them are busy. With more than one worker, two updates of one chat may be
        handled at the same time and finish in any order; ``workers=1`` handles one update after another. Handlers
        share the bot, so state they change needs a lock of its own. ``context.state`` / ``context.data`` have one
        (DEC-072): two updates of one user in one chat that use them (or ``state=``) run their state part one after the
        other, from the first read of ``context.state`` / ``context.data`` to the save; ``bot.state(...)`` takes no
        lock, and between processes the last write wins.

        A failure that time heals is retried forever: a network failure or timeout (``NetworkError``, ``TimedOut``),
        an answer that is not a Bot API envelope (``BadResponse``), ``ServerError`` (5xx) and ``TooManyRequests``. The
        pause is exactly ``retry_after`` when Telegram gives one, otherwise 1 s, doubled after each failure in a row up
        to 30 s, and back to 1 s after a successful call; each retry is logged as a warning. Any other error is raised
        from here and ends polling once the handlers in flight are done: ``Unauthorized`` (the token is wrong or
        revoked), ``Conflict`` (another instance is polling, or a webhook is set) and other error answers.

        Album parts are held and each album is handed to the workers once (``collect_albums=True``, DEC-089).

        Graceful shutdown (DEC-047): after :meth:`stop_polling` the batch in hand is handed out, a ``getUpdates`` in
        progress is waited for (at most ``timeout`` seconds; what it brings is left for the next run), the handlers in
        flight and the albums still held run to completion, and a last ``getUpdates(timeout=0)`` confirms the handled
        updates so they are not delivered again; then this returns. ``KeyboardInterrupt`` (Ctrl+C) does the same without
        handing out the rest of the batch and is raised afterwards; a second one stops the waiting. On Windows a Ctrl+C
        during the long-poll request is seen when that request returns, within ``timeout`` (10 s by default); on Linux
        and macOS at once (DEC-169). A ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler stops polling the
        same way and is raised here.
        Running it twice at a time on one bot is a ``RuntimeError``.

        ``health_port`` (off by default) serves :meth:`health` over HTTP while polling runs (DEC-152): ``GET /health``
        answers 200 ``ok <age>`` when healthy within ``health_window`` (the default window of :meth:`health`),
        otherwise 503 ``stale <age>`` (``stale never`` before the first answer); any other path is 404, any other
        method 405. It listens on ``health_host``, ``127.0.0.1`` by default (this machine only, enough for a Docker
        ``healthcheck``, which runs inside the container); pass ``"0.0.0.0"`` only for a probe from another container
        of its network, and never publish the port. The server starts before the first ``getUpdates`` (a port in use
        raises ``OSError`` naming it, before polling starts) and stops when this returns or raises. Nothing else is
        served: no token, no update, no other route.

        On ``AsyncBot`` it is awaited: each update is handled in a task of its own, at most ``workers`` at a time, and
        two updates of one user in one chat that use ``context`` or ``state=`` run one after the other from the point
        their ``context`` or ``state=`` check is handed over (DEC-078); the pauses use ``asyncio``; :meth:`stop_polling`
        also interrupts a ``getUpdates`` in progress (what it would have brought is left for the next run). Cancelling
        the task that runs it (``asyncio.run`` does so on Ctrl+C, then raises ``KeyboardInterrupt``) is the
        ``KeyboardInterrupt`` above and re-raises the cancellation; a second cancellation cancels the handlers in
        flight. The health endpoint is served by ``asyncio.start_server`` in the bot's loop.
        """
        kinds = self._polling_options(timeout, allowed_updates, workers)
        status = self._health_options(health_port, health_host, health_window)
        stop = primitives.Signal()

        def prepare() -> None:
            self._polling_stop = stop

        self._start_receiving(webhook=False, prepare=prepare)  # no await since the check: atomic among tasks
        try:
            health_server = (
                None
                if status is None or health_port is None
                else await AsyncHealthServer.start(health_host, health_port, status)
            )
            if health_server is not None:
                self._health_address = health_server.address
            try:
                await self._run_polling(timeout, kinds, workers, stop)
            finally:
                if health_server is not None:
                    await primitives.in_own_task(health_server.close())
                    self._health_address = None
        finally:
            # Its own stop only, and before the flag: a next run may start (and store its stop) once the flag is clear.
            if self._polling_stop is stop:
                self._polling_stop = None
            self._polling = False

    async def _run_polling(self, timeout: int, kinds: list[str], workers: int, stop: primitives.Signal) -> None:
        """:meth:`run_polling` after its options are checked, the run is marked and the health endpoint is up."""
        try:
            offset = Offset()
            pool = primitives.Workers(workers, self.stop_polling)
            self._album_sink = pool.submit
            interrupt: BaseException | None = None
            self._poll_health.start(timeout)
            try:
                await self._poll(pool, offset, timeout, kinds, stop)
            except BaseException as error:
                if not primitives.interrupted(error):
                    self._poll_health.stop()
                    await primitives.in_own_task(self._drain(pool))  # the error leaves after the handlers in flight
                    raise
                interrupt = error
            self._poll_health.stop()
            # On AsyncBot a task of its own: the cancelled polling task may be cancelled again (then the handlers are),
            # and the last getUpdates must not inherit its pending cancellation.
            await primitives.in_own_task(self._finish(pool, offset, kinds))
            failure = interrupt or pool.failure
            if failure is not None:
                raise failure
        finally:
            self._release_albums()

    async def _poll(
        self, pool: primitives.Workers, offset: Offset, timeout: int, kinds: list[str], stop: primitives.Signal
    ) -> None:
        """The polling loop of :meth:`run_polling`, up to a stop; every update taken is handed to ``pool``."""
        failures = 0
        while True:
            await pool.wait_free()
            if stop.is_set():
                return
            try:
                updates = await primitives.unless_stopped(
                    stop,
                    functools.partial(
                        self._api.get_updates, offset=offset.next, timeout=timeout, allowed_updates=kinds
                    ),
                )
            except Exception as error:
                failures += 1
                delay = self._polling_delay(error, failures)
                if delay is None:
                    raise
                await primitives.pause(stop, delay)
                continue
            if updates is None:  # stopped during the request (AsyncBot): its answer is left for the next run
                return
            offset.confirmed = offset.next
            if stop.is_set():  # stopped while the request was out: these updates are left for the next run
                return
            self._poll_health.polled()
            stalled = self._stalled_delay(updates, offset.next, failures + 1)
            failures = 0 if stalled is None else failures + 1
            for update_id, work in self._batch_work(updates):
                await pool.submit(work)
                offset.take(update_id)
            if stalled is not None:
                await primitives.pause(stop, stalled)

    async def _finish(self, pool: primitives.Workers, offset: Offset, kinds: list[str]) -> None:
        """Wait for the handlers in flight, the albums held and the background work, then confirm the updates handed
        out with a last ``getUpdates(timeout=0)`` unless Telegram has the offset."""
        await self._drain(pool)
        unconfirmed = offset.unconfirmed()
        if unconfirmed is None:
            return
        try:
            await self._api.get_updates(offset=unconfirmed, limit=1, timeout=0, allowed_updates=kinds)
        except Exception as error:
            self._confirm_failed(error, unconfirmed)

    def stop_polling(self) -> None:
        """Make a running :meth:`run_polling` return (DEC-046, DEC-047); a plain method on both bots, callable from a
        handler, another thread or (on ``AsyncBot``) another task.

        No update is taken after the batch in hand; a backoff pause ends at once. ``run_polling`` returns once the
        handlers in flight are done and the handled updates are confirmed. Does nothing when the bot is not polling.
        On ``AsyncBot`` a ``getUpdates`` in progress is interrupted too.
        """
        stop = self._polling_stop
        if stop is None:
            return
        self._poll_health.stop()
        stop.set()

    # --- the webhook (DEC-048, DEC-065, DEC-159) ----------------------------------------------------------------------

    async def run_webhook(
        self,
        url: str,
        *,
        host: str = WEBHOOK_HOST,
        port: int = WEBHOOK_PORT,
        path: str | None = None,
        secret_token: str | None = None,
        allowed_updates: Sequence[str] | None = None,
        workers: int = WORKERS,
        ssl_context: ssl.SSLContext | None = None,
    ) -> None:
        """Receive updates with a webhook served by a built-in HTTP server until :meth:`stop_webhook` is called
        (DEC-048, DEC-065); standard library only, meant to run behind a reverse proxy that terminates HTTPS.

        Listens on ``host``:``port`` (``127.0.0.1:8080`` by default: only the proxy on the same machine reaches it;
        ``"0.0.0.0"`` listens everywhere), then calls ``setWebhook`` with ``url`` (the public HTTPS address Telegram
        posts to), ``secret_token`` (a random one when not given) and ``allowed_updates`` (computed from the kinds that
        have handlers unless given, as in :meth:`run_polling`). The server answers ``POST`` requests to ``path`` (the
        path of ``url`` unless given, for a proxy that rewrites it) that carry the secret header and a body of at most
        1 MiB with ``Content-Length``; others get 404 (another path), 405 (another method), 403 (a wrong or missing
        secret), 411, 413 or 400. A client has 10 seconds to send its request. Pass ``ssl_context`` (a server-side
        :class:`ssl.SSLContext` with the certificate loaded) to serve HTTPS directly.

        Each update is handed to one of ``workers`` threads (2 by default, DEC-047) and answered 200 right away, before
        its handler runs; while all workers are busy the request waits for a free one, so Telegram slows down instead
        of updates piling up. Handlers go through middleware and the error handler as with :meth:`process_update`; a
        body that cannot be decoded reaches the error handler as :class:`~tgforge.errors.UndecodableUpdate`.

        Graceful shutdown (DEC-047): after :meth:`stop_webhook` the server stops listening, requests still being read
        are dropped and requests waiting for a worker are answered 503 (Telegram sends them again), the handlers in
        flight and the albums still held (DEC-089) run to completion; then this returns. ``KeyboardInterrupt`` (Ctrl+C)
        does the same and is raised
        afterwards; a ``KeyboardInterrupt`` or ``SystemExit`` raised by a handler stops the server the same way and is
        raised here. The webhook is not deleted (DEC-048): Telegram keeps the updates until the server is back; call
        ``delete_webhook()`` to switch to polling. Errors of ``setWebhook`` and of binding the port are raised. Running
        it while :meth:`run_polling` or another ``run_webhook`` runs on the bot is a ``RuntimeError``.

        On ``AsyncBot`` it is awaited and the server is ``asyncio`` streams in the bot's loop: each update is handled
        in a task of its own, at most ``workers`` at a time. Cancelling the task that runs it (``asyncio.run`` does so
        on Ctrl+C) is the ``KeyboardInterrupt`` above and re-raises the cancellation; a second cancellation cancels the
        handlers in flight.
        """
        path, secret = webhook_options(url, path, host, port, secret_token, ssl_context)
        kinds = self._receiving_options(allowed_updates, workers)
        stop = primitives.Signal()

        def prepare() -> None:
            self._webhook_stop = stop

        self._start_receiving(webhook=True, prepare=prepare)  # no await since the check: atomic among tasks
        try:

            async def accept(body: bytes) -> bool:
                if stop.is_set():
                    return False
                return await pool.offer(functools.partial(self.process_update, body), stop)

            # Bound first: a port that cannot be bound is raised before anything starts (no worker, nothing to drain).
            # No request reaches accept before the pool is made: Bot accepts in serve_until, AsyncBot's tasks run at
            # its next await.
            server = await listen_webhook(host, port, Endpoint(path, secret, self._token), accept, ssl_context)
            pool = primitives.Workers(workers, stop.set)
            self._album_sink = pool.submit
            interrupt: BaseException | None = None
            try:
                self._webhook_address = server.address
                await self._api.set_webhook(url, allowed_updates=kinds, secret_token=secret)
                await server.serve_until(stop)
            except BaseException as error:
                if not primitives.interrupted(error):
                    await primitives.in_own_task(self._close_webhook(server, pool, stop))
                    raise
                interrupt = error
            # On AsyncBot a task of its own, as for run_polling: free of the cancellation already delivered here.
            await primitives.in_own_task(self._close_webhook(server, pool, stop))
            failure = interrupt or pool.failure
            if failure is not None:
                raise failure
        finally:
            # Its own stop only, and before the flag: a next run may start (and store its stop) once the flag is clear.
            if self._webhook_stop is stop:
                self._webhook_stop = None
            self._webhook = False
            self._webhook_address = None
            self._release_albums()

    async def _close_webhook(
        self, server: primitives.Server, pool: primitives.Workers, stop: primitives.Signal
    ) -> None:
        """Stop listening, drop the requests still being read, answer the rest, wait for the handlers in flight."""
        stop.set()  # no update is taken any more, whatever ended the wait
        await server.close(finish=True)
        await self._drain(pool)

    def stop_webhook(self) -> None:
        """Make a running :meth:`run_webhook` return (DEC-065); a plain method on both bots, callable from a handler,
        another thread or (on ``AsyncBot``) another task.

        The server stops taking updates (on ``Bot`` at most half a second later) and ``run_webhook`` returns once the
        handlers in flight are done. The webhook stays set (DEC-048). Does nothing when the bot is not serving a
        webhook.
        """
        stop = self._webhook_stop
        if stop is not None:
            stop.set()  # from any thread: on AsyncBot woken through its loop

    # --- the album timer (DEC-089, DEC-109) ---------------------------------------------------------------------------

    def _ensure_album_timer(self) -> None:
        """Start the album timer unless it runs (on ``AsyncBot``: in the running loop); called with the albums'
        condition held (DEC-109)."""
        albums = self._albums
        task = self._album_task
        if albums.timer_running and task is not None and task.running_here():
            return
        self._album_wake = primitives.Wake(albums.condition)
        self._album_task = primitives.Task(self._album_timer, "tgforge-albums")
        albums.timer_running = True

    async def _album_timer(self) -> None:
        """The timer: hands each album over when it is due; ends when no album is held (DEC-109)."""
        albums = self._albums
        wake = self._album_wake
        try:
            while True:
                with albums.condition:
                    while not (ready := [] if albums.held else albums.due(albums_core.album_clock())):
                        deadline = albums.next_deadline()
                        if deadline is None:  # decided under the condition: a part added next starts a new timer
                            albums.timer_running = False
                            return
                        await wake.wait(None if albums.held else max(deadline - albums_core.album_clock(), 0.0))
                    albums.delivering += 1
                    self._album_delivery = ready  # what is left of it is logged if the timer is stopped
                try:
                    while ready:
                        await self._deliver_album(ready[0])
                        del ready[0]
                finally:
                    with albums.condition:
                        albums.delivering -= 1
                        self._album_delivery = None
                        wake.set()
        except BaseException:  # stopped (AsyncBot), or never expected: the next part held starts a new timer
            with albums.condition:
                albums.timer_running = False
            raise

    async def _deliver_album(self, parts: AlbumParts) -> None:
        """Hand a due album to the workers of ``run_polling`` / ``run_webhook``, else to a thread (on ``AsyncBot`` a
        task) of its own."""
        work = functools.partial(self._dispatch_parts, parts)
        sink = self._album_sink
        try:
            if sink is not None:
                await sink(work)
            else:
                primitives.detach(work, "tgforge-album", self._album_tasks)
        except Exception:
            logger.exception("could not hand over the album of %s; it is lost", which(parts[0][0]))

    async def _flush_albums(self, pool: primitives.Workers) -> None:
        """Graceful shutdown (DEC-089): the timer stops handing albums over and ends its hand-over in progress, the
        handlers in flight finish (they may still add parts), every album held is handed to the workers, and those
        finish too. A second Ctrl+C (on ``AsyncBot`` a second cancellation) stops it: :meth:`_cancel_albums`."""
        albums = self._albums
        waiting: list[AlbumParts] = []  # drained, not handed to a worker yet
        try:
            with albums.condition:
                albums.held = True
                while albums.delivering:
                    await self._album_wake.wait(None)
            await pool.wait_idle()
            waiting = albums.drain()
            while waiting:
                await pool.submit(functools.partial(self._dispatch_parts, waiting[0]))
                del waiting[0]
            await pool.join()
        except BaseException as error:
            if primitives.interrupted(error):
                await self._cancel_albums(pool, waiting)
            raise

    async def _cancel_albums(self, pool: primitives.Workers, waiting: list[AlbumParts]) -> None:
        """A shutdown interrupted a second time (DEC-047, DEC-109): the albums not dispatched are logged. On
        ``AsyncBot`` the timer stops even in the middle of a hand-over (blocked in ``submit`` while every worker is
        busy, it would start a handler as soon as a slot frees) and every handler task is cancelled and awaited until
        none is left; ``Bot``'s threads cannot be stopped (daemons, they end with the process)."""
        delivery = self._album_delivery
        timer = self._album_task
        undelivered = list(delivery) if delivery is not None and timer is not None and await timer.stop() else []
        await pool.cancel()
        log_dropped(undelivered + waiting + self._albums.drain())

    def _release_albums(self) -> None:
        """After ``run_polling`` / ``run_webhook``: albums go to threads (tasks) of their own again, the timer runs
        again."""
        albums = self._albums
        with albums.condition:
            albums.held = False
            self._album_sink = None
            self._album_wake.set()

    # --- background work (DEC-094, DEC-112) and the shutdown ----------------------------------------------------------

    def _background_report(self, function: Callable[..., object]) -> tuple[str, Callable[[Exception], Awaitable[None]]]:
        """What names ``run_in_background``'s ``function`` in errors, and what reports its ``Exception`` to the error
        handler with ``update=None``."""
        what = f"background function {qualified_name(function)}"
        return what, functools.partial(self._report, update=None, source=what)

    async def _wait_background(self) -> None:
        """Wait until no background work is left (DEC-094), work started while waiting included; called from a piece of
        background work, it does not wait for that piece. On ``Bot`` a ``KeyboardInterrupt`` stops the waiting
        (DEC-063); on ``AsyncBot`` only the tasks of the running loop count, and cancelled, it cancels them and waits
        for them before re-raising."""
        await self._background_tasks.wait()

    async def _cancel_background(self) -> None:
        """On ``AsyncBot`` cancel the background tasks of the running loop (the calling task excepted) and wait until
        none is left; nothing on ``Bot``."""
        await self._background_tasks.cancel()

    async def _drain(self, pool: primitives.Workers) -> None:
        """Graceful shutdown: the handlers in flight and the albums held (DEC-089), then the background work; on
        ``AsyncBot`` a second cancellation while either is awaited cancels the background tasks too (DEC-047)."""
        try:
            await self._flush_albums(pool)
        except BaseException as error:
            if primitives.interrupted(error):
                await self._cancel_background()
            raise
        await self._wait_background()
