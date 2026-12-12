"""Album grouping (DEC-089, DEC-109): the parts held per album, when an album is due, how it is dispatched.

The timer that flushes albums waits, so it is in ``tgforge._async.receiving`` (written once, DEC-182);
:func:`album_clock` is looked up through this module at call time, so tests can replace it.
"""

from __future__ import annotations

import threading
import time
from typing import Final

from tgforge._core.log import logger, which
from tgforge._generated.types import Message, Update
from tgforge._generated.updates import UPDATE_KIND_TYPES

__all__ = [
    "ALBUM_DELAY",
    "ALBUM_KINDS",
    "ALBUM_SIZE",
    "AlbumParts",
    "Albums",
    "PendingAlbum",
    "album_clock",
    "album_update",
    "log_dropped",
]


ALBUM_DELAY: Final = 1.0
"""Seconds an album waits after its last part arrived before it is dispatched (DEC-089)."""

ALBUM_SIZE: Final = 10
"""The most parts an album has (Telegram's limit): the tenth part flushes it at once (DEC-089)."""


ALBUM_KINDS: Final = frozenset(
    kind for kind, payload in UPDATE_KIND_TYPES.items() if payload is Message and not kind.startswith("edited_")
)
"""The update kinds whose album parts are collected: the ``Message`` kinds that are not edits (DEC-089)."""

AlbumParts = list[tuple[Update, Message]]
"""The parts of a flushed album, sorted by ``message_id``: each part's update and message."""


def album_clock() -> float:
    """The clock of album collection, in seconds (DEC-089); looked up at call time so that tests can replace it."""
    return time.monotonic()


class PendingAlbum:
    """The parts of one album received so far, by ``message_id``, and when it is due (DEC-089)."""

    __slots__ = ("deadline", "parts")

    def __init__(self) -> None:
        self.parts: dict[int, tuple[Update, Message]] = {}
        self.deadline = 0.0

    def sorted(self) -> AlbumParts:
        return [self.parts[message_id] for message_id in sorted(self.parts)]


class Albums:
    """The album parts a bot holds (DEC-089, DEC-109), shared by the paths that receive updates and the timer.

    :attr:`condition` guards every attribute; :meth:`add`, :meth:`due` and :meth:`next_deadline` are called with it
    held, and the timer waits with it held (through the ``Wake`` of the ``tgforge._io`` pair: ``condition.wait`` on
    ``Bot``, an event waited for with the condition let go on ``AsyncBot``). ``held`` stops the timer from handing
    albums over during a graceful shutdown, ``delivering`` counts the timer's hand-overs in progress, and
    ``timer_running`` tells whether the timer (a thread on ``Bot``, a task on ``AsyncBot``) runs; both bots use them.
    Memory stays bounded by the albums of the last second or so: every album is flushed 1 s after its last part, or at
    its tenth.
    """

    __slots__ = ("condition", "delivering", "held", "pending", "timer_running")

    def __init__(self) -> None:
        self.condition = threading.Condition()
        self.pending: dict[tuple[str, int, str], PendingAlbum] = {}
        self.held = False
        self.delivering = 0
        self.timer_running = False

    def add(self, key: tuple[str, int, str], update: Update, message: Message, now: float) -> list[AlbumParts]:
        """Hold a part; the albums to dispatch at once: the part's album when the part makes ten, and before it the
        album of the same key whose second was already up (the timer has not flushed it yet: the part starts a new
        album). A part already held (the same ``message_id``: a webhook request sent again) is kept once."""
        ready: list[AlbumParts] = []
        album = self.pending.get(key)
        if album is not None and album.deadline <= now:
            ready.append(self.pending.pop(key).sorted())
            album = None
        if album is None:
            album = self.pending[key] = PendingAlbum()
        album.parts.setdefault(message.message_id, (update, message))
        album.deadline = now + ALBUM_DELAY
        if len(album.parts) >= ALBUM_SIZE:
            ready.append(self.pending.pop(key).sorted())
        return ready

    def due(self, now: float) -> list[AlbumParts]:
        """Take the albums whose second after the last part is up, oldest first."""
        keys = [key for key, album in self.pending.items() if album.deadline <= now]
        return [self.pending.pop(key).sorted() for key in keys]

    def next_deadline(self) -> float | None:
        """When the next album is due, or ``None`` when none is held."""
        return min((album.deadline for album in self.pending.values()), default=None)

    def drain(self) -> list[AlbumParts]:
        """Take every album held, due or not (a graceful shutdown); takes :attr:`condition` itself."""
        with self.condition:
            albums = [album.sorted() for album in self.pending.values()]
            self.pending.clear()
        return albums


def log_dropped(albums: list[AlbumParts]) -> None:
    """A shutdown interrupted a second time drops the albums not handed to a worker yet: a ``WARNING`` naming them."""
    if albums:
        logger.warning(
            "shutdown interrupted: %d album(s) held were not dispatched (%s)",
            len(albums),
            ", ".join(which(parts[0][0]) for parts in albums),
        )


def album_update(parts: AlbumParts) -> tuple[Update, list[Message]]:
    """The update an album is dispatched as (its first part's) and the album's messages."""
    return parts[0][0], [message for _, message in parts]
