"""``InputFile``: a local file to upload with a request (hand-written, DEC-016, DEC-025).

Pass an ``InputFile`` where the Bot API accepts one (``bot.send_photo(InputFile("cat.jpg"), chat_id=chat_id)``) and
the bot sends the request as ``multipart/form-data``; inside a struct (``InputMediaPhoto(media=InputFile("a.jpg"))``)
it is sent as ``attach://<name>`` with its own part (DEC-027). A ``file_id`` or an HTTP URL is passed as a plain
``str`` instead.
"""

from __future__ import annotations

import io
import mimetypes
import os
from pathlib import Path
from typing import IO, Final, cast

from tgforge._checks import is_instance

__all__ = ["InputFile"]

DEFAULT_FILENAME: Final = "file"
"""The filename sent for bytes and for streams without a ``name``, unless ``filename=`` is given."""

DEFAULT_CONTENT_TYPE: Final = "application/octet-stream"
"""The content type sent when ``content_type=`` is not given and the filename extension is not a known type."""

# Built-in extension table only: the global ``mimetypes`` functions also read system files (the Windows registry,
# ``/etc/mime.types``), so the same filename could get another content type on another machine.
_MIME_TYPES: Final = mimetypes.MimeTypes()

# The built-in table also differs between Python versions (``.webp`` only since 3.13), so the extensions Telegram
# uploads use are pinned here and give the same content type on every supported Python.
_TELEGRAM_TYPES: Final = {
    ".webp": "image/webp",
    ".webm": "video/webm",
    ".tgs": "application/x-tgsticker",
    ".ogg": "audio/ogg",
    ".oga": "audio/ogg",
    ".opus": "audio/ogg",
    ".m4a": "audio/mp4",
    ".mp3": "audio/mpeg",
    ".mp4": "video/mp4",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
}


def _pin_telegram_types() -> None:
    for extension, content_type in _TELEGRAM_TYPES.items():
        _MIME_TYPES.add_type(content_type, extension)


_pin_telegram_types()


class InputFile:
    """The contents of a file to be uploaded with multipart/form-data.

    ``source`` is one of:

    - a path (``str`` or ``os.PathLike``): the file must exist now; it is opened, read and closed when the request is
      sent, so the file on disk at that moment is uploaded;
    - ``bytes`` (or ``bytearray`` / ``memoryview``): uploaded as is (copied now);
    - a binary file-like object with ``read()`` (an ``open(..., "rb")`` file, ``io.BytesIO``): read from its current
      position to the end when the request is sent; the bot never closes it, the caller does.

    A path or a stream is read once per request, before the first attempt, so every retry sends the same contents;
    ``AsyncBot`` reads it in a worker thread (``asyncio.to_thread``), so the event loop is never blocked by the read.

    ``filename`` defaults to the path's name (for a stream, the name of its ``name`` attribute if it is a path),
    otherwise ``"file"``. ``content_type`` defaults to the type of the filename extension (built-in table, the same on
    every machine), otherwise ``"application/octet-stream"``.

    A ``file_id`` or an HTTP URL is not an ``InputFile``: pass it as a ``str`` to the method directly.

    https://core.telegram.org/bots/api#inputfile
    """

    __slots__ = ("_source", "content_type", "filename")

    filename: str
    """The filename sent with the file."""
    content_type: str
    """The content type sent with the file."""

    def __init__(
        self,
        source: str | os.PathLike[str] | bytes | bytearray | memoryview | IO[bytes],
        *,
        filename: str | None = None,
        content_type: str | None = None,
    ) -> None:
        default_name: str | None
        if isinstance(source, str | os.PathLike):
            path = Path(source)
            if not path.is_file():
                raise FileNotFoundError(
                    f"InputFile: no file at {str(path)!r}. "
                    "A file_id or an HTTP URL is passed to the method as a plain str, not as an InputFile."
                )
            self._source: Path | bytes | IO[bytes] = path
            default_name = path.name
        elif isinstance(source, bytes | bytearray | memoryview):
            self._source = bytes(source)
            default_name = None
        elif isinstance(source, io.TextIOBase):
            raise TypeError("InputFile: the file is open in text mode; open it in binary mode ('rb')")
        elif callable(getattr(source, "read", None)):
            self._source = source
            name = getattr(source, "name", None)
            default_name = (
                Path(cast("str | os.PathLike[str]", name)).name if isinstance(name, str | os.PathLike) else None
            )
        else:
            raise TypeError(
                f"InputFile: expected a path, bytes or a binary file-like object, got {type(source).__name__}"
            )
        self.filename = filename or default_name or DEFAULT_FILENAME
        self.content_type = content_type or _MIME_TYPES.guess_type(self.filename)[0] or DEFAULT_CONTENT_TYPE

    def __repr__(self) -> str:
        return f"InputFile(filename={self.filename!r}, content_type={self.content_type!r})"

    @property
    def _in_memory(self) -> bool:
        """Whether the contents are ``bytes`` already: reading them opens no file and calls no ``read()`` (DEC-160)."""
        return isinstance(self._source, bytes)

    def _read(self) -> bytes:
        """The contents to send: called by the bot when it builds the request (DEC-025)."""
        source = self._source
        if isinstance(source, bytes):
            return source
        if isinstance(source, Path):
            return source.read_bytes()
        data = source.read()
        if not is_instance(data, (bytes, bytearray, memoryview)):
            raise TypeError(f"InputFile {self.filename!r}: read() returned {type(data).__name__}, not bytes")
        return bytes(data)
