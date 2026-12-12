"""The update-id window of ``process_update`` (DEC-168) and the undecodable updates of a batch (DEC-044)."""

from __future__ import annotations

import collections
import threading
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Iterable

    from tgforge._generated.types import Update
    from tgforge.dispatcher import UndecodableUpdate

__all__ = ["SEEN_UPDATES", "SeenUpdates", "undecodable"]


SEEN_UPDATES: Final = 10_000
"""How many update ids of the last updates ``process_update`` took are remembered, so an update Telegram sends
again (a 200 lost on the way) is not dispatched twice (DEC-168); about 1 MB at most."""


class SeenUpdates:
    """The update ids of the last :data:`SEEN_UPDATES` updates ``process_update`` took (DEC-168): a bounded
    window, the oldest id forgotten first; thread-safe (``Bot.process_update`` may be called from many threads)."""

    __slots__ = ("_ids", "_lock", "_order", "_size")

    def __init__(self, size: int = SEEN_UPDATES) -> None:
        self._size = size
        self._ids: set[int] = set()
        self._order: collections.deque[int] = collections.deque()
        self._lock = threading.Lock()

    def __contains__(self, update_id: int) -> bool:
        with self._lock:
            return update_id in self._ids

    def take(self, update_id: int) -> bool:
        """Remember ``update_id``; ``False`` when it is in the window already (the update was taken before)."""
        with self._lock:
            if update_id in self._ids:
                return False
            self._ids.add(update_id)
            self._order.append(update_id)
            if len(self._order) > self._size:
                self._ids.discard(self._order.popleft())
            return True


def undecodable(updates: Iterable[Update]) -> tuple[UndecodableUpdate, ...]:
    """The updates of a ``getUpdates`` batch that failed to decode (DEC-044); a plain list has none."""
    return tuple(getattr(updates, "undecodable", ()))
