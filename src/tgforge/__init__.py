"""tgforge — Telegram Bot API for Python.

Early development: the package name is reserved and the API is not implemented yet.
See https://github.com/riadovsystems/tgforge for the roadmap.
"""

__all__ = ["BOT_API_VERSION", "__version__"]

__version__ = "0.0.1"

# Telegram Bot API version the generated code follows; None until the first generated release.
# From then on the package version is `<Bot API major>.<Bot API minor>.<patch>` (docs/dev/DECISIONS.md, DEC-002).
BOT_API_VERSION: str | None = None
