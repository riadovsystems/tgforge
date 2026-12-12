"""What the redis storages share that does no I/O (DEC-071, DEC-080, DEC-162, DEC-179): the options, the bot's limits,
the client checks and the ``PX`` of a ``ttl``.

``RedisCore`` is the base of both storages; their commands, which wait on the client, are written once in
``tgforge._async.redis`` and generated into ``tgforge._sync.redis``; ``tgforge.state.redis`` keeps the public classes
with their constructors, per flavour, behind the check that redis-py is installed. Nothing here imports redis-py.
Private; names here may change at any release.
"""

from __future__ import annotations

import inspect
import math
from typing import ClassVar, Final, cast

from tgforge.state._storage import (
    BotLimits,
    Unset,
    resolve_max_record_size,
    resolve_ttl,
    unset_options,
)

__all__ = ["RedisCore"]

CLIENT_METHODS: Final = ("get", "set", "delete", "execute_command")


class RedisCore(BotLimits):
    """The options of a redis storage: ``prefix``, ``ttl`` (and its ``PX``), ``max_record_size`` (DEC-080, DEC-179)."""

    _name: ClassVar[str]
    """The storage's class name, for its ``repr``."""
    _prefix: str
    _px: int | None
    """``ttl`` for ``SET … PX``, or ``None`` (a plain ``SET``)."""

    def _setup(self, prefix: str, ttl: float | None | Unset, max_record_size: int | None | Unset) -> None:
        """Check and keep the options, once the client is checked."""
        self._prefix = check_prefix(prefix)
        self._ttl = resolve_ttl(ttl)
        self._max_record_size = resolve_max_record_size(max_record_size)
        self._unset = unset_options(ttl=ttl, max_record_size=max_record_size)  # left to the default
        self._px = milliseconds(self._ttl)

    def _check_bot_limits(self, *, ttl: float | None, max_record_size: int | None) -> None:
        super()._check_bot_limits(ttl=ttl, max_record_size=max_record_size)
        if "ttl" in self._unset:
            milliseconds(ttl)  # a ttl Redis would refuse is refused before anything changes

    def _take_bot_limits(self, *, ttl: float | None, max_record_size: int | None) -> None:
        super()._take_bot_limits(ttl=ttl, max_record_size=max_record_size)
        self._px = milliseconds(self._ttl)

    @property
    def ttl(self) -> float | None:
        """Seconds after the last write a key expires, or ``None`` (no expiry)."""
        return self._ttl

    @property
    def max_record_size(self) -> int | None:
        """The largest encoded state record in bytes tgforge writes into this storage, or ``None`` (no limit)."""
        return self._max_record_size

    @property
    def prefix(self) -> str:
        """What is put before tgforge's key in Redis."""
        return self._prefix


def is_async_client(client: object, storage: str) -> bool:
    """Whether ``client`` is an async redis-py client: its ``execute_command`` is a coroutine function (it is on
    ``redis.asyncio.Redis`` and ``RedisCluster``, while the command methods themselves are plain functions returning
    coroutines). ``TypeError`` for an object that is not a redis client at all or that returns text."""
    missing = [name for name in CLIENT_METHODS if not callable(getattr(client, name, None))]
    if missing:
        raise TypeError(f"{storage} takes a redis-py client, and {type_name(client)} has no {', '.join(missing)}")
    connection_kwargs = getattr(client, "get_connection_kwargs", None)
    if callable(connection_kwargs):
        options: object = connection_kwargs()
        if isinstance(options, dict) and cast("dict[str, object]", options).get("decode_responses"):
            raise TypeError(
                f"{storage} needs a redis client that returns bytes: create it without decode_responses=True"
            )
    return inspect.iscoroutinefunction(getattr(client, "execute_command", None))


def type_name(client: object) -> str:
    cls = type(client)
    return f"{cls.__module__}.{cls.__qualname__}"


def check_prefix(prefix: object) -> str:
    if not isinstance(prefix, str):
        raise TypeError(f"prefix must be str, not {type(prefix).__name__}")
    return prefix


MAX_PX = 2**62
"""The largest ``PX`` accepted at construction: Redis refuses an expiry past a signed 64-bit millisecond time (now plus
``PX`` must fit), so a larger ``ttl`` would make every write fail; 2**62 ms is about 146 million years."""


def milliseconds(ttl: float | None) -> int | None:
    """``ttl`` for ``SET … PX``: whole milliseconds, rounded up so a key never expires early (and never at 0).

    ``ValueError`` for a ``ttl`` above :data:`MAX_PX` milliseconds, which Redis would refuse on every write."""
    if ttl is None:
        return None
    px = math.ceil(ttl * 1000)
    if px > MAX_PX:
        raise ValueError(f"ttl is too large for Redis: at most {MAX_PX // 1000} seconds, not {ttl!r}")
    return px


def check_reply(reply: object) -> bytes | None:
    if reply is None or isinstance(reply, bytes):
        return reply
    raise TypeError(
        f"the redis client returned {type(reply).__name__}, not bytes: create it without decode_responses=True"
    )
