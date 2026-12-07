"""Schema of ``spec/overrides.yaml``: human edits the generator applies on top of the spec (DEC-001, DEC-020).

The file is YAML, decoded with ``msgspec.yaml`` (PyYAML underneath, a ``dev`` dependency: only codegen reads it)
into frozen structs with ``forbid_unknown_fields``, so a typo in a key fails instead of being ignored. Sections are
added by the items that need them, each as a field with a default, so an older file still decodes. Today:

- ``errors`` — named Bot API errors for ``errors.py``: class name, ``error_code``, description pattern and hint.
"""

from __future__ import annotations

import re
from pathlib import Path

import msgspec
import msgspec.yaml

__all__ = ["ErrorDef", "Overrides", "OverridesError", "decode", "load"]

_CLASS_NAME = re.compile(r"[A-Z][A-Za-z0-9]*")


class OverridesError(ValueError):
    """``overrides.yaml`` is malformed: bad YAML, a wrong key or type, or a rule of DEC-020 broken."""


class _Base(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    pass


class ErrorDef(_Base, frozen=True, kw_only=True):
    """One named error: a subclass of the base class for ``error_code`` (``400`` → ``BadRequest``, …)."""

    name: str
    """Class name, ``CamelCase`` (``ChatNotFound``)."""
    error_code: int
    """The ``error_code`` Telegram answers with (``400``)."""
    description: str
    """Lower-case text the description must contain (``chat not found``); matched case-insensitively."""
    hint: str
    """What to do about the error, one line: ends up in the class docstring and in the exception message."""


class Overrides(_Base, frozen=True, kw_only=True):
    """The whole file. Every section is optional."""

    errors: tuple[ErrorDef, ...] = ()


def _check_errors(errors: tuple[ErrorDef, ...]) -> None:
    names: set[str] = set()
    patterns: set[tuple[int, str]] = set()
    for index, error in enumerate(errors):
        where = f"errors[{index}] ({error.name})"
        if not _CLASS_NAME.fullmatch(error.name):
            raise OverridesError(f"{where}: name must be a CamelCase class name")
        if error.name in names:
            raise OverridesError(f"{where}: duplicate name")
        names.add(error.name)
        if not 100 <= error.error_code <= 599:
            raise OverridesError(f"{where}: error_code must be an HTTP status code, got {error.error_code}")
        pattern = error.description
        if not pattern or pattern != " ".join(pattern.split()) or pattern != pattern.lower():
            raise OverridesError(f"{where}: description must be non-empty lower-case text with single spaces")
        if (error.error_code, pattern) in patterns:
            raise OverridesError(f"{where}: duplicate description {pattern!r} for error_code {error.error_code}")
        patterns.add((error.error_code, pattern))
        if not error.hint or error.hint != " ".join(error.hint.split()):
            raise OverridesError(f"{where}: hint must be non-empty text on one line with single spaces")


def decode(data: bytes | str) -> Overrides:
    """Decode and validate ``overrides.yaml`` content; any problem raises :class:`OverridesError`."""
    try:
        overrides = msgspec.yaml.decode(data, type=Overrides)
    except (msgspec.DecodeError, msgspec.ValidationError) as error:
        raise OverridesError(str(error)) from error
    _check_errors(overrides.errors)
    return overrides


def load(path: Path) -> Overrides:
    """Read and :func:`decode` an ``overrides.yaml`` file."""
    return decode(path.read_bytes())
