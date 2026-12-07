"""State storages and the ``bot.state(...)`` handle (DEC-068 … DEC-072, DEC-074, DEC-075, DEC-079).

A storage keeps opaque records under bare string keys, so a custom one is three methods::

    class MyStorage:  # a tgforge.state.Storage
        def get(self, key: str, /) -> bytes | None: ...
        def set(self, key: str, value: bytes, /) -> None: ...
        def delete(self, key: str, /) -> None: ...

:class:`AsyncStorage` is the same with ``async def`` methods (``AsyncBot`` only). tgforge owns what is inside a
record (versioned JSON) and the key; expiry is a storage's constructor option (``ttl=``), never a ``set()`` argument.
:class:`MemoryStorage` keeps records in this process, :class:`SqliteStorage` in an SQLite database file that survives a
restart; both work with both bots. The Redis storages (``RedisStorage``, ``AsyncRedisStorage``) live in
:mod:`tgforge.state.redis`, which needs the optional extra ``tgforge[redis]`` and is not imported from here.

``bot.state(message)`` / ``bot.state(user_id=…, chat_id=…)`` returns a :class:`StateHandle` (``Bot``) or an
:class:`AsyncStateHandle` (``AsyncBot``) that reads and writes one key's state and data.
"""

from tgforge.state import _handle, _memory, _sqlite, _storage
from tgforge.state._handle import *  # noqa: F403
from tgforge.state._memory import *  # noqa: F403
from tgforge.state._sqlite import *  # noqa: F403
from tgforge.state._storage import *  # noqa: F403

__all__: list[str] = []
__all__ += _storage.__all__
__all__ += _memory.__all__
__all__ += _sqlite.__all__
__all__ += _handle.__all__
