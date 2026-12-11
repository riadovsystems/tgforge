"""Every exception a bot raises or reports (DEC-020, DEC-023, DEC-033, DEC-044).

- ``TelegramError`` and its subclasses: the Bot API answered with an error (``BadRequest``, ``Forbidden``,
  ``TooManyRequests``, …, and named errors such as ``ChatNotFound`` or ``BotBlocked`` whose message says what to do).
  Defined in the generated ``tgforge._generated.errors``, with the ``error_for`` / ``error_class`` lookups.
- ``TransportError`` and its subclasses ``NetworkError``, ``TimedOut``, ``BadResponse``: no Bot API answer arrived,
  or the answer was not one. Defined in :mod:`tgforge.transport`.
- ``UndecodableResult``: Telegram answered ``ok`` (the call was done), but the result does not decode into the
  method's return type; ``raw`` holds it as plain JSON. Defined in :mod:`tgforge.transport` (DEC-165).
- ``UndecodableUpdate``: an update this version cannot decode. Never raised: the dispatcher hands it to the error
  handler (``@bot.on_error``). Defined in :mod:`tgforge.dispatcher`.

All of them are re-exported here unchanged::

    from tgforge.errors import BotBlocked, TransportError, UndecodableUpdate
"""

from tgforge._generated import errors as _errors
from tgforge._generated.errors import *  # noqa: F403
from tgforge.dispatcher import UndecodableUpdate
from tgforge.transport import BadResponse, NetworkError, TimedOut, TransportError, UndecodableResult

__all__ = ["BadResponse", "NetworkError", "TimedOut", "TransportError", "UndecodableResult", "UndecodableUpdate"]
__all__ += _errors.__all__
