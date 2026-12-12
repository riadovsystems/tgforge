"""The checks of ``bot.download(...)`` before any request, and the file URL (DEC-091, DEC-111). The download itself,
and the ``.part`` file it writes, are the bot's."""

from __future__ import annotations

import io
import os
from pathlib import PureWindowsPath
from typing import Any, Final, Protocol, cast
from urllib.parse import quote

from tgforge._generated.types import File
from tgforge.transport import protect_token

__all__ = ["DOWNLOAD_CHUNK", "HasFileId", "check_save_to", "download_source", "fetched_path", "file_url"]


DOWNLOAD_CHUNK: Final = 64 * 1024
"""Bytes per chunk when ``download(save_to=...)`` streams a file."""


class HasFileId(Protocol):
    """A received object that names a file: ``PhotoSize``, ``Document``, ``Voice``, ``Sticker``, …"""

    @property
    def file_id(self) -> str: ...


def check_save_to(save_to: object) -> None:
    """``save_to`` is ``None``, a path or a binary file object; ``TypeError`` before any request otherwise."""
    given = type(save_to).__name__
    if save_to is None or isinstance(save_to, str):
        return
    if isinstance(save_to, os.PathLike):
        if isinstance(os.fspath(cast("os.PathLike[Any]", save_to)), str):
            return
    elif not isinstance(save_to, io.TextIOBase) and callable(getattr(save_to, "write", None)):
        return
    raise TypeError(
        f"save_to= must be a path (str or os.PathLike) or a binary file object opened for writing, not {given}"
    )


def download_source(file: object) -> tuple[str, str | None]:
    """``(file_id, file_path)`` of what ``download()`` was given; ``file_path`` is known only from a ``File``."""
    if isinstance(file, str):
        return file, None
    if isinstance(file, File):
        return file.file_id, file.file_path
    file_id = getattr(file, "file_id", None)
    if isinstance(file_id, str):
        return file_id, None
    raise TypeError(
        f"download() takes a file_id str, a File or a received object with a file_id, not {type(file).__name__}"
    )


def fetched_path(file: File) -> str:
    """The ``file_path`` of a ``getFile`` result."""
    if not file.file_path:
        raise RuntimeError("getFile returned no file_path for this file, so it cannot be downloaded")
    return file.file_path


def file_url(base_url: str, token: str, file_path: str) -> str:
    """The download URL of ``file_path`` (from ``getFile``); it contains the token, so it never leaves the bot
    (DEC-032, DEC-091)."""
    if file_path.startswith("/") or PureWindowsPath(file_path).is_absolute():
        # A local Bot API server started with --local gives the file's path on its own disk. Not in the message:
        # that path contains the token.
        raise ValueError(
            "getFile returned an absolute file_path: the Bot API server runs with --local and the file is on its "
            "disk; read it from there, download() fetches files over HTTP only"
        )
    protect_token(token)
    return f"{base_url}/file/bot{token}/{quote(file_path, safe='/')}"
