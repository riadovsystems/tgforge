"""State storages (DEC-068 … DEC-072, DEC-074).

A storage keeps opaque records under bare string keys, so a custom one is three methods::

    class MyStorage:  # a tgforge.state.Storage
        def get(self, key: str, /) -> bytes | None: ...
        def set(self, key: str, value: bytes, /) -> None: ...
        def delete(self, key: str, /) -> None: ...

:class:`AsyncStorage` is the same with ``async def`` methods (``AsyncBot`` only). tgforge owns what is inside a
record (versioned JSON) and the key; expiry is a storage's constructor option (``ttl=``), never a ``set()`` argument.
:class:`MemoryStorage` keeps records in this process and works with both bots.
"""

from tgforge.state import _memory, _storage
from tgforge.state._memory import *  # noqa: F403
from tgforge.state._storage import *  # noqa: F403

__all__: list[str] = []
__all__ += _storage.__all__
__all__ += _memory.__all__
