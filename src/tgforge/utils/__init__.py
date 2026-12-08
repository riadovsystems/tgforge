"""Helpers built on the Bot API types (DEC-095): :mod:`tgforge.utils.html`, markup for ``parse_mode="HTML"`` with
escaping, :mod:`tgforge.utils.keyboards`, inline and reply keyboards, and :mod:`tgforge.utils.broadcast`, the report of
``bot.broadcast(chat_ids, ...)`` (DEC-092). Each helper module is a public submodule with its own ``__all__``,
imported as an attribute of this package (``from tgforge.utils import html``); this package itself exports no names.
"""

from tgforge.utils import broadcast as broadcast
from tgforge.utils import html as html
from tgforge.utils import keyboards as keyboards

__all__: list[str] = []
