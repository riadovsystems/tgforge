"""Webhook building blocks (DEC-048, DEC-064): plug a bot into any web framework.

Telegram sends each update as a ``POST`` with a JSON body and, when the webhook was set with ``secret_token``, the
header :data:`SECRET_TOKEN_HEADER`. A view checks the header with :func:`check_secret_token` and hands the body to
``bot.process_update`` (awaited on ``AsyncBot``)::

    from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token

    bot.set_webhook("https://example.com/telegram", secret_token=SECRET)

    @app.post("/telegram")
    def telegram():
        if not check_secret_token(request.headers.get(SECRET_TOKEN_HEADER), SECRET):
            return "", 403
        bot.process_update(request.get_data())
        return "", 200

Without a web framework, ``bot.run_webhook(url)`` (DEC-065) serves the webhook itself with the standard library; its
server code is internal (``tgforge._async.webhook_server``, DEC-124, DEC-183).
"""

from __future__ import annotations

import hmac
import re
from typing import Final

from tgforge._checks import is_instance

__all__ = ["SECRET_TOKEN_HEADER", "check_secret_token"]

SECRET_TOKEN_HEADER: Final = "X-Telegram-Bot-Api-Secret-Token"  # noqa: S105 (a header name, not a secret)
"""The header that carries the webhook's ``secret_token`` in every request from Telegram (``setWebhook``)."""

_SECRET_TOKEN: Final = re.compile(r"[A-Za-z0-9_-]{1,256}")
"""What ``setWebhook`` accepts as ``secret_token``: 1-256 characters ``A-Z``, ``a-z``, ``0-9``, ``_`` and ``-``."""


def check_secret_token(header: str | bytes | None, secret_token: str) -> bool:
    """Whether a webhook request carries the expected secret: ``header`` is the value of the
    :data:`SECRET_TOKEN_HEADER` header (``None`` when the request has none), ``secret_token`` the one given to
    ``setWebhook``.

    Compared in constant time (:func:`hmac.compare_digest`), so the time taken does not tell how much of a guess was
    right. A missing or empty header never matches. Answer 403 and do not call ``process_update`` when this is
    ``False``. Reading the header is the framework's job (most look header names up ignoring case); ``bytes`` are
    accepted for raw ASGI headers. A ``secret_token`` that ``setWebhook`` would reject (empty, longer than 256
    characters, or with a character other than ``A-Z``, ``a-z``, ``0-9``, ``_``, ``-``) is a ``ValueError``: no
    webhook can have it.
    """
    _check_secret(secret_token)
    if header is None:
        return False
    if isinstance(header, str):
        header = header.encode("utf-8", "surrogatepass")
    elif not is_instance(header, bytes):
        raise TypeError(f"header must be the header value as str or bytes, or None, not {type(header).__name__}")
    return hmac.compare_digest(header, secret_token.encode("ascii"))


def _check_secret(secret_token: str) -> None:
    """``secret_token`` is one ``setWebhook`` accepts: a ``TypeError`` / ``ValueError`` otherwise, without the value."""
    if not is_instance(secret_token, str):
        raise TypeError(f"secret_token must be a str, not {type(secret_token).__name__}")
    if _SECRET_TOKEN.fullmatch(secret_token) is None:
        # The value itself stays out of the message: it is a secret.
        raise ValueError("secret_token must be the setWebhook secret: 1-256 characters A-Z, a-z, 0-9, _ and -")
