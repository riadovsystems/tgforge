"""Redis storages: ``RedisStorage`` over a sync redis-py client, ``AsyncRedisStorage`` over an async one (DEC-071,
DEC-080).

Needs the optional extra (redis-py)::

    pip install "tgforge[redis]"

Importing this module without it raises ``ImportError`` with that hint; ``tgforge`` and ``tgforge.state`` never import
it. Usage::

    import redis
    from tgforge.state.redis import RedisStorage

    bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(), ttl=7 * 24 * 3600))

    import redis.asyncio
    from tgforge.state.redis import AsyncRedisStorage

    bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis()))
"""

from __future__ import annotations

import inspect
import math
from typing import TYPE_CHECKING, Any, ClassVar

# Only checked for: the storages take a client object and call its get / set / delete.
try:
    import redis  # noqa: F401
except ImportError as error:
    raise ImportError(
        'tgforge.state.redis needs redis-py, which is an optional extra of tgforge: pip install "tgforge[redis]"'
    ) from error

from tgforge.state._storage import _check_key, _check_ttl, _check_value

if TYPE_CHECKING:
    import redis.asyncio

__all__ = ["AsyncRedisStorage", "RedisStorage"]

_CLIENT_METHODS = ("get", "set", "delete", "execute_command")


class RedisStorage:
    """A sync, blocking :class:`~tgforge.state.Storage` over a sync redis-py client (``redis.Redis``).

    Works with both bots: ``Bot`` calls it in its worker threads, ``AsyncBot`` through ``asyncio.to_thread`` (it does
    not declare ``nonblocking``). For ``AsyncBot`` with a ``redis.asyncio.Redis`` client use
    :class:`AsyncRedisStorage`. An async client here is a ``TypeError``.

    Keys are stored as ``prefix`` + tgforge's key (``"tgforge:"`` by default, since a Redis database is often shared;
    ``""`` for none). ``ttl=`` (seconds, fractional allowed) makes a key expire that long after its last write, by
    Redis itself (``SET … PX``, the milliseconds rounded up); the default ``None`` keeps keys until they are deleted.

    The client must return bytes (``decode_responses=False``, redis-py's default). The storage does not close the
    client: the application that made it does.
    """

    nonblocking: ClassVar[bool] = False

    def __init__(self, client: redis.Redis, *, prefix: str = "tgforge:", ttl: float | None = None) -> None:
        if _is_async_client(client, "RedisStorage"):
            raise TypeError(
                f"RedisStorage takes a sync redis client (redis.Redis), and {_type_name(client)} is an async "
                "one: use AsyncRedisStorage with it (AsyncBot only)"
            )
        self._client = client
        self._prefix = _check_prefix(prefix)
        self._ttl = _check_ttl(ttl)
        self._px = _milliseconds(self._ttl)

    @property
    def ttl(self) -> float | None:
        """Seconds after the last write a key expires, or ``None`` (no expiry)."""
        return self._ttl

    @property
    def prefix(self) -> str:
        """What is put before tgforge's key in Redis."""
        return self._prefix

    def get(self, key: str, /) -> bytes | None:
        """Return the record under ``key``, or ``None`` when it is missing or expired."""
        _check_key(key)
        return _check_reply(self._client.get(self._prefix + key))

    def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``; with ``ttl`` the key expires ``ttl`` seconds from now."""
        _check_key(key)
        _check_value(value)
        if self._px is None:
            self._client.set(self._prefix + key, value)
        else:
            self._client.set(self._prefix + key, value, px=self._px)

    def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        _check_key(key)
        self._client.delete(self._prefix + key)

    def __repr__(self) -> str:
        return f"RedisStorage(<{_type_name(self._client)}>, prefix={self._prefix!r}, ttl={self._ttl!r})"


class AsyncRedisStorage:
    """An :class:`~tgforge.state.AsyncStorage` over an async redis-py client (``redis.asyncio.Redis``); ``AsyncBot``
    only (``Bot`` rejects an async storage). A sync client here is a ``TypeError``: use :class:`RedisStorage`.

    ``prefix=`` and ``ttl=`` as in :class:`RedisStorage`. The storage does not close the client.
    """

    def __init__(self, client: redis.asyncio.Redis, *, prefix: str = "tgforge:", ttl: float | None = None) -> None:
        if not _is_async_client(client, "AsyncRedisStorage"):
            raise TypeError(
                f"AsyncRedisStorage takes an async redis client (redis.asyncio.Redis), and {_type_name(client)} "
                "is a sync one: use RedisStorage with it"
            )
        self._client = client
        self._prefix = _check_prefix(prefix)
        self._ttl = _check_ttl(ttl)
        self._px = _milliseconds(self._ttl)

    @property
    def ttl(self) -> float | None:
        """Seconds after the last write a key expires, or ``None`` (no expiry)."""
        return self._ttl

    @property
    def prefix(self) -> str:
        """What is put before tgforge's key in Redis."""
        return self._prefix

    async def get(self, key: str, /) -> bytes | None:
        """Return the record under ``key``, or ``None`` when it is missing or expired."""
        _check_key(key)
        return _check_reply(await self._client.get(self._prefix + key))

    async def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``; with ``ttl`` the key expires ``ttl`` seconds from now."""
        _check_key(key)
        _check_value(value)
        if self._px is None:
            await self._client.set(self._prefix + key, value)
        else:
            await self._client.set(self._prefix + key, value, px=self._px)

    async def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        _check_key(key)
        await self._client.delete(self._prefix + key)

    def __repr__(self) -> str:
        return f"AsyncRedisStorage(<{_type_name(self._client)}>, prefix={self._prefix!r}, ttl={self._ttl!r})"


def _is_async_client(client: object, storage: str) -> bool:
    """Whether ``client`` is an async redis-py client: its ``execute_command`` is a coroutine function (it is on
    ``redis.asyncio.Redis`` and ``RedisCluster``, while the command methods themselves are plain functions returning
    coroutines). ``TypeError`` for an object that is not a redis client at all or that returns text."""
    missing = [name for name in _CLIENT_METHODS if not callable(getattr(client, name, None))]
    if missing:
        raise TypeError(f"{storage} takes a redis-py client, and {_type_name(client)} has no {', '.join(missing)}")
    connection_kwargs = getattr(client, "get_connection_kwargs", None)
    if callable(connection_kwargs):
        options: Any = connection_kwargs()
        if isinstance(options, dict) and options.get("decode_responses"):
            raise TypeError(
                f"{storage} needs a redis client that returns bytes: create it without decode_responses=True"
            )
    return inspect.iscoroutinefunction(client.execute_command)  # type: ignore[attr-defined]


def _type_name(client: object) -> str:
    cls = type(client)
    return f"{cls.__module__}.{cls.__qualname__}"


def _check_prefix(prefix: object) -> str:
    if not isinstance(prefix, str):
        raise TypeError(f"prefix must be str, not {type(prefix).__name__}")
    return prefix


_MAX_PX = 2**62
"""The largest ``PX`` accepted at construction: Redis refuses an expiry past a signed 64-bit millisecond time (now plus
``PX`` must fit), so a larger ``ttl`` would make every write fail; 2**62 ms is about 146 million years."""


def _milliseconds(ttl: float | None) -> int | None:
    """``ttl`` for ``SET … PX``: whole milliseconds, rounded up so a key never expires early (and never at 0).

    ``ValueError`` for a ``ttl`` above :data:`_MAX_PX` milliseconds, which Redis would refuse on every write."""
    if ttl is None:
        return None
    px = math.ceil(ttl * 1000)
    if px > _MAX_PX:
        raise ValueError(f"ttl is too large for Redis: at most {_MAX_PX // 1000} seconds, not {ttl!r}")
    return px


def _check_reply(reply: object) -> bytes | None:
    if reply is None or isinstance(reply, bytes):
        return reply
    raise TypeError(
        f"the redis client returned {type(reply).__name__}, not bytes: create it without decode_responses=True"
    )
