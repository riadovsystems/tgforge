"""Every exception a bot raises (DEC-020, DEC-023, DEC-033).

- ``TelegramError`` and its subclasses: the Bot API answered with an error (``BadRequest``, ``Forbidden``,
  ``TooManyRequests``, …, and named errors such as ``ChatNotFound`` or ``BotBlocked`` whose message says what to do).
  Defined in the generated ``tgforge._generated.errors``, with the ``error_for`` / ``error_class`` lookups.
- ``TransportError`` and its subclasses ``NetworkError``, ``TimedOut``, ``BadResponse``: no Bot API answer arrived,
  or the answer was not one. Defined in :mod:`tgforge.transport`.

Both families are re-exported here unchanged::

    from tgforge.errors import BotBlocked, TransportError
"""

from tgforge._generated import errors as _errors
from tgforge._generated.errors import *  # noqa: F403
from tgforge.transport import BadResponse, NetworkError, TimedOut, TransportError

__all__ = ["BadResponse", "NetworkError", "TimedOut", "TransportError"]
__all__ += _errors.__all__
