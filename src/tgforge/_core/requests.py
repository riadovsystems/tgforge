"""Building a Bot API request: its body, its files and its timeouts (DEC-025, DEC-027, DEC-160).

The body is JSON, or ``multipart/form-data`` when there is a file to send; the files are not read here: the bot reads
them (``Bot`` in its own thread, ``AsyncBot`` in a worker thread, DEC-160) and puts the parts in the request.
"""

from __future__ import annotations

from typing import Any, Final, NamedTuple

import httpx
import msgspec

from tgforge._checks import is_instance
from tgforge.input_file import InputFile

__all__ = ["ATTACH_NAME", "ATTACH_PREFIX", "Attachments", "Request", "build_request", "method_name", "request_timeout"]


class Request(NamedTuple):
    """One Bot API request, as keyword arguments of ``httpx.Client.post`` / ``httpx.AsyncClient.post``.

    A JSON request sets ``content``; a multipart one sets ``data`` and ``files`` and leaves the ``Content-Type`` header
    (with its boundary) to ``httpx``.
    """

    url: str
    headers: dict[str, str]
    timeout: httpx.Timeout
    content: bytes | None = None
    data: dict[str, str] | None = None
    files: dict[str, tuple[str, bytes, str]] | None = None


ATTACH_PREFIX: Final = "attach://"
"""How a struct field refers to a file sent as its own multipart part (``attach://<part name>``)."""

ATTACH_NAME: Final = "file{}"
"""Part names of nested files: ``file1``, ``file2``, …, skipping any parameter name of the request."""


class Attachments:
    """The files of one request: top-level file parameters and ``InputFile`` values nested in structs (DEC-027).

    :meth:`encode` encodes a value as JSON and replaces every nested ``InputFile`` with ``"attach://<name>"``, keeping
    the file under that part name. Names are unique in the request and never equal a parameter name; the same nested
    ``InputFile`` object gets one name. Every top-level file parameter is its own part, even when two parameters hold
    the same object; a nested use of such an object refers to the first one. :meth:`read` reads each object once,
    :meth:`parts` builds the parts from what it read.
    """

    def __init__(self, params: dict[str, Any]) -> None:
        self._reserved = set(params)
        self._names: dict[int, str] = {}
        self.files: dict[str, InputFile] = {}
        for name, value in params.items():
            if isinstance(value, InputFile):
                self._names.setdefault(id(value), name)
                self.files[name] = value
        self._encoder = msgspec.json.Encoder(enc_hook=self._enc_hook)

    def encode(self, value: Any) -> bytes:
        return self._encoder.encode(value)

    def in_memory(self) -> bool:
        """Whether every file is ``bytes`` already, so :meth:`read` neither opens a file nor calls ``read()``."""
        return all(file._in_memory for file in self.files.values())  # pyright: ignore[reportPrivateUsage]  # DEC-160

    def read(self) -> dict[int, bytes]:
        """The contents of each ``InputFile`` object, by ``id``; each object is read once (DEC-025)."""
        contents: dict[int, bytes] = {}
        for file in self.files.values():
            if id(file) not in contents:
                contents[id(file)] = file._read()  # pyright: ignore[reportPrivateUsage]  # bot-only (DEC-025)
        return contents

    def parts(self, contents: dict[int, bytes]) -> dict[str, tuple[str, bytes, str]]:
        """The multipart file parts from :meth:`read`'s ``contents``: name → (filename, contents, content type)."""
        return {name: (file.filename, contents[id(file)], file.content_type) for name, file in self.files.items()}

    def _enc_hook(self, obj: Any) -> str:
        if isinstance(obj, str):  # a str subclass msgspec does not encode itself, e.g. tgforge.utils.html.Html
            return str.__str__(obj)
        if not isinstance(obj, InputFile):
            raise TypeError(f"Encoding objects of type {type(obj).__name__} is unsupported")
        name = self._names.get(id(obj))
        if name is None:
            number = len(self.files) + 1
            while (name := ATTACH_NAME.format(number)) in self._reserved or name in self.files:
                number += 1
            self._names[id(obj)] = name
            self.files[name] = obj
        return ATTACH_PREFIX + name


def request_timeout(method: str, params: dict[str, Any], timeout: httpx.Timeout) -> httpx.Timeout:
    """The client's timeouts, with ``read`` extended by the long-polling ``timeout`` of ``getUpdates``."""
    polling = params.get("timeout") if method == "getUpdates" else None
    if not polling or timeout.read is None:
        return timeout
    return httpx.Timeout(connect=timeout.connect, read=timeout.read + polling, write=timeout.write, pool=timeout.pool)


def method_name(method: str) -> str:
    """``method`` if it can be a Bot API method name (an ASCII identifier such as ``sendMessage``), else ``ValueError``.

    The name becomes the last segment of the request URL, so ``/``, ``?`` or spaces must not get through.
    """
    if not (is_instance(method, str) and method.isascii() and method.isidentifier()):
        raise ValueError(f"not a Bot API method name: {method!r} (use the name from the docs, e.g. 'sendMessage')")
    return method


def build_request(
    url: str, method: str, params: dict[str, Any], client_timeout: httpx.Timeout
) -> tuple[Request, Attachments | None]:
    """The request to ``url`` of a call of ``method`` with wire-named ``params`` (the defaults already filled in), and
    its files.

    The body is JSON, or ``multipart/form-data`` when there is a file to send: a top-level ``InputFile`` is a part
    named after its parameter (DEC-025); an ``InputFile`` nested in a struct or list is encoded as
    ``"attach://<name>"`` and sent as the part ``<name>`` (DEC-027). Every other parameter is a form field: a ``str`` as
    it is, anything else as JSON text, which is how the Bot API reads form fields. A multipart request comes with its
    :class:`Attachments`, whose contents the bot reads, each object once, and puts in ``files`` (DEC-160).
    """
    timeout = request_timeout(method, params, client_timeout)
    attachments = Attachments(params)
    if not attachments.files:
        content = attachments.encode(params)
        if not attachments.files:
            return Request(url, {"Content-Type": "application/json"}, timeout, content=content), None
    data = {
        name: value if isinstance(value, str) else attachments.encode(value).decode()
        for name, value in params.items()
        if not isinstance(value, InputFile)
    }
    return Request(url, {}, timeout, data=data), attachments
