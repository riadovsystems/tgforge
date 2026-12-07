"""``InputFile``: a file to upload with a request (hand-written, DEC-016).

This is a placeholder so generated types can name the upload class in annotations. Uploading itself (paths, bytes,
streams, multipart encoding and ``attach://`` references) comes with the transport in stage 3.
"""

from __future__ import annotations

__all__ = ["InputFile"]


class InputFile:
    """The contents of a file to be uploaded with multipart/form-data.

    https://core.telegram.org/bots/api#inputfile
    """

    __slots__ = ()
