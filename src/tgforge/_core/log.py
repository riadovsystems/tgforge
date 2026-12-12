"""The ``tgforge.dispatcher`` and ``tgforge.bot`` loggers, and how the dispatcher's records name an update (DEC-044,
DEC-060).

The loggers keep the names of the public modules: the records of the logic moved here are the ones users filter on, and
their logger name does not change with the module that writes them (DEC-162).
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from tgforge._generated.types import Update

__all__ = ["TRACEBACK_FORMATTER", "bot_logger", "log_unmatched", "logger", "which"]


logger: Final = logging.getLogger("tgforge.dispatcher")

bot_logger: Final = logging.getLogger("tgforge.bot")
"""The logger of the request core's records: retries, flood waits, undecodable updates and results (DEC-029, DEC-045,
DEC-085, DEC-165)."""

TRACEBACK_FORMATTER: Final = logging.Formatter()
"""Formats tracebacks for ``exc_text`` exactly as a default ``logging.Formatter`` would (DEC-060)."""


def which(update: Update | None) -> str:
    """How log records name an update: ``update 7``, or a placeholder for an undecodable one without an id."""
    return f"update {update.update_id}" if update is not None else "an update without a readable update_id"


def log_unmatched(update: Update, kind: str) -> None:
    logger.debug("update %d (%s) matched no handler, skipped", update.update_id, kind)
