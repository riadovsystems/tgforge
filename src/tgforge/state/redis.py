"""Redis storages: ``RedisStorage`` over a sync redis-py client, ``AsyncRedisStorage`` over an async one (DEC-071,
DEC-080).

Needs the optional extra (redis-py)::

    pip install "tgforge[redis]"

Importing this module without it raises ``ImportError`` with that hint; ``tgforge`` and ``tgforge.state`` never import
it. Usage::

    import redis
    from tgforge.state.redis import RedisStorage

    bot = Bot(TOKEN, storage=RedisStorage(redis.Redis()))  # keys expire 30 days after their last write
    bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(), ttl=7 * 24 * 3600))  # 7 days; ttl=None: never

    import redis.asyncio
    from tgforge.state.redis import AsyncRedisStorage

    bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis()))
"""

from __future__ import annotations

import importlib
from typing import ClassVar

# Only checked for: the storages take a client object and call its get / set / delete (duck-typed, DEC-080). Imported
# by name, so the module type-checks without redis-py installed (DEC-124).
try:
    importlib.import_module("redis")
except ImportError as error:
    raise ImportError(
        'tgforge.state.redis needs redis-py, which is an optional extra of tgforge: pip install "tgforge[redis]"'
    ) from error

from tgforge._async.redis import AsyncRedisClient as _AsyncRedisClient
from tgforge._async.redis import AsyncRedisCommands
from tgforge._sync.redis import RedisClient as _RedisClient
from tgforge._sync.redis import RedisCommands
from tgforge.state._redis import is_async_client, type_name
from tgforge.state._storage import UNSET, Unset

__all__ = ["AsyncRedisStorage", "RedisStorage"]


class RedisStorage(RedisCommands):
    """A sync, blocking :class:`~tgforge.state.Storage` over a sync redis-py client (``redis.Redis``).

    Works with both bots: ``Bot`` calls it in its worker threads, ``AsyncBot`` through ``asyncio.to_thread`` (it does
    not declare ``nonblocking``). For ``AsyncBot`` with a ``redis.asyncio.Redis`` client use
    :class:`AsyncRedisStorage`. An async client here is a ``TypeError``.

    Keys are stored as ``prefix`` + tgforge's key ``<bot id>:<chat id>:<user id>`` (``"tgforge:"`` by default, since a
    Redis database is often shared; ``""`` for none): ``prefix=`` replaces only ``tgforge:``, the bot id stays.
    ``ttl=`` (seconds, fractional allowed) makes a key expire that long after its last write, by Redis itself (``SET …
    PX``, the milliseconds rounded up): 30 days (``DEFAULT_STATE_TTL``) when not given, ``ttl=None`` keeps keys until
    they are deleted (a plain ``SET``; state that must live forever).
    ``max_record_size=`` (bytes) is the largest encoded state record tgforge writes into it: 1 MiB
    (``DEFAULT_MAX_RECORD_SIZE``) when not given, ``None`` for no limit; a larger record raises ``StateTooLarge``
    before anything is written.

    An option not given here is taken from the bot the storage is given to (``state_ttl=`` / ``max_state_size=`` of
    ``Bot`` / ``AsyncBot``): a value given here wins over the bot's, the bot's over the default; bots sharing the
    storage must then give the same values (else a ``ValueError`` when the second one is created).

    The client must return bytes (``decode_responses=False``, redis-py's default). The storage does not close the
    client: the application that made it does.
    """

    nonblocking: ClassVar[bool] = False
    _name = "RedisStorage"

    def __init__(
        self,
        client: _RedisClient,
        *,
        prefix: str = "tgforge:",
        ttl: float | None | Unset = UNSET,
        max_record_size: int | None | Unset = UNSET,
    ) -> None:
        if is_async_client(client, "RedisStorage"):
            raise TypeError(
                f"RedisStorage takes a sync redis client (redis.Redis), and {type_name(client)} is an async "
                "one: use AsyncRedisStorage with it (AsyncBot only)"
            )
        self._client = client
        self._setup(prefix, ttl, max_record_size)


class AsyncRedisStorage(AsyncRedisCommands):
    """An :class:`~tgforge.state.AsyncStorage` over an async redis-py client (``redis.asyncio.Redis``); ``AsyncBot``
    only (``Bot`` rejects an async storage). A sync client here is a ``TypeError``: use :class:`RedisStorage`.

    ``prefix=``, ``ttl=`` (30 days when not given, ``None`` for no expiry) and ``max_record_size=`` (1 MiB when not
    given, ``None`` for no limit) as in :class:`RedisStorage`, taken from the bot when not given here as there. The
    storage does not close the client.
    """

    _name = "AsyncRedisStorage"

    def __init__(
        self,
        client: _AsyncRedisClient,
        *,
        prefix: str = "tgforge:",
        ttl: float | None | Unset = UNSET,
        max_record_size: int | None | Unset = UNSET,
    ) -> None:
        if not is_async_client(client, "AsyncRedisStorage"):
            raise TypeError(
                f"AsyncRedisStorage takes an async redis client (redis.asyncio.Redis), and {type_name(client)} "
                "is a sync one: use RedisStorage with it"
            )
        self._client = client
        self._setup(prefix, ttl, max_record_size)
