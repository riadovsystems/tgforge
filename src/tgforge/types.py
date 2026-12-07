"""Every Bot API type: ``from tgforge.types import Message, InlineKeyboardMarkup`` (DEC-033).

The names are defined in the generated ``tgforge._generated.types`` and re-exported here unchanged; ``dec_hook`` is the
``msgspec`` decoding hook the bots use for the untagged unions (DEC-016). Upload contents are
:class:`tgforge.InputFile`.
"""

from tgforge._generated import types as _types
from tgforge._generated.types import *  # noqa: F403

__all__: list[str] = []
__all__ += _types.__all__
