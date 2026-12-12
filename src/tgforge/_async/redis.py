"""The redis storages' commands (DEC-071, DEC-080, DEC-162): what of ``RedisStorage`` / ``AsyncRedisStorage`` waits on
the client, written once.

``AsyncRedisCommands`` is the base of ``tgforge.state.redis.AsyncRedisStorage``, generated into ``tgforge._sync.redis``
as ``RedisCommands``, the base of ``RedisStorage``: ``get``, ``set`` and ``delete`` over the client, and the client's
protocol. The options are ``tgforge.state._redis.RedisCore``; the public classes with their constructors are in
``tgforge.state.redis``. Nothing here imports redis-py.
"""

from __future__ import annotations

from collections.abc import Awaitable
from typing import Protocol

from tgforge.state._redis import RedisCore, check_reply, type_name
from tgforge.state._storage import check_key, check_value

__all__ = []


class AsyncRedisClient(Protocol):
    """The commands a redis storage calls on its redis-py client: ``redis.Redis`` or ``redis.RedisCluster`` for
    ``RedisStorage``, ``redis.asyncio.Redis`` (awaited) for ``AsyncRedisStorage``."""

    def get(self, name: str, /) -> Awaitable[object]: ...

    def set(self, name: str, value: bytes, /, *, px: int | None = ...) -> Awaitable[object]: ...

    def delete(self, name: str, /) -> Awaitable[object]: ...


class AsyncRedisCommands(RedisCore):
    """The commands of a redis storage over its client (DEC-080)."""

    _client: AsyncRedisClient

    async def get(self, key: str, /) -> bytes | None:
        """Return the record under ``key``, or ``None`` when it is missing or expired."""
        check_key(key)
        return check_reply(await self._client.get(self._prefix + key))

    async def set(self, key: str, value: bytes, /) -> None:
        """Store ``value`` under ``key``; with ``ttl`` the key expires ``ttl`` seconds from now."""
        check_key(key)
        check_value(value)
        if self._px is None:
            await self._client.set(self._prefix + key, value)
        else:
            await self._client.set(self._prefix + key, value, px=self._px)

    async def delete(self, key: str, /) -> None:
        """Remove ``key``; a missing key is not an error."""
        check_key(key)
        await self._client.delete(self._prefix + key)

    def __repr__(self) -> str:
        return (
            f"{self._name}(<{type_name(self._client)}>, prefix={self._prefix!r}, ttl={self._ttl!r}, "
            f"max_record_size={self._max_record_size!r})"
        )
