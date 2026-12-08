"""The functions behind the read-only properties generated on types from ``overrides.yaml`` (DEC-090, DEC-110).

A generated property (``Message.start_payload``) returns the function of the same name here called with the object:
the logic is hand-written and tested here, the generated code only attaches it. These functions read the object's own
fields and nothing else (no bot, no I/O, DEC-034). This module imports no generated module at runtime, so the generated
types can import it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from tgforge._generated.types import Message

__all__ = ["leading_command", "start_payload"]


def leading_command(message: Any) -> tuple[str, str, str] | None:
    """``(command, username, rest)`` of the ``bot_command`` entity at offset 0 of ``message.text`` (DEC-054).

    ``command`` and ``username`` are lowercased and without ``/`` and ``@`` (``username`` is ``""`` for ``/start``);
    ``rest`` is the text after the entity, unchanged. ``None`` when the text does not start with a command entity (no
    text, a caption, or a command later in the text). Entity offsets and lengths count UTF-16 code units.
    """
    text = getattr(message, "text", None)
    entities = getattr(message, "entities", None)
    if not text or not entities:
        return None
    for entity in entities:
        if entity.offset == 0 and entity.type == "bot_command":
            units = text.encode("utf-16-le")
            raw = units[: entity.length * 2].decode("utf-16-le", errors="replace")
            rest = units[entity.length * 2 :].decode("utf-16-le", errors="replace")
            command, _, username = raw.removeprefix("/").partition("@")
            return command.lower(), username.lower(), rest
    return None


def start_payload(message: Message) -> str | None:
    """The payload of a ``/start <payload>`` text (``/start@name <payload>`` too), stripped; ``None`` for any other
    message, a ``/start`` without a payload included (DEC-090).

    The payload is returned as sent: a link from :meth:`~tgforge.bot.Bot.deep_link` carries only ``A-Z a-z 0-9 _ -``,
    but a user may type ``/start`` with anything after it.
    """
    found = leading_command(message)
    if found is None or found[0] != "start":
        return None
    return found[2].strip() or None
