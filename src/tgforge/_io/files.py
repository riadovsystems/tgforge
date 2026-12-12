"""The ``.part`` file of ``bot.download(file, save_to=<path>)`` (DEC-111): blocking file calls both flavours share,
``AsyncBot`` running them in a worker thread (``run_blocking`` of :mod:`tgforge._io.aio`). Private."""

from __future__ import annotations

import contextlib
import os
import secrets
import threading
from typing import IO

__all__ = ["PartFile"]


class PartFile:
    """A download to a path: written to ``<path>.<random>.part`` beside it and moved over ``<path>`` only when complete,
    so a failed download never leaves a half-written file at ``<path>`` (DEC-111). Blocking calls; ``AsyncBot`` runs
    them in a worker thread.

    :meth:`discard` may run while a worker thread is still inside :meth:`open` or :meth:`commit` (the awaiting task was
    cancelled): a flag set under a lock makes a late ``open`` remove the file it just created and a late ``commit``
    leave the path alone, so no ``.part`` file outlives a cancelled download.
    """

    def __init__(self, path: str | os.PathLike[str]) -> None:
        self._path = os.fspath(path)
        self._part = f"{self._path}.{secrets.token_hex(4)}.part"
        self._file: IO[bytes] | None = None
        self._discarded = False
        self._lock = threading.Lock()

    def open(self) -> None:
        file = open(self._part, "xb")  # noqa: SIM115 (closed in commit or discard)
        with self._lock:
            if not self._discarded:
                self._file = file
                return
            file.close()
            with contextlib.suppress(OSError):
                os.remove(self._part)

    def write(self, chunk: bytes) -> None:
        assert self._file is not None  # noqa: S101
        self._file.write(chunk)

    def commit(self) -> None:
        with self._lock:
            if self._discarded:
                return
            assert self._file is not None  # noqa: S101
            self._file.close()
            os.replace(self._part, self._path)

    def discard(self) -> None:
        with self._lock:
            self._discarded = True
            if self._file is not None:
                with contextlib.suppress(OSError):
                    self._file.close()
            with contextlib.suppress(OSError):  # gone, never created, or still being opened (open removes it)
                os.remove(self._part)
