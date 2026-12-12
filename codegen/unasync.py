"""The sync runtime from the async one (DEC-162, DEC-178): ``python -m codegen.unasync``, the second step of ``python -m
codegen``.

Every ``.py`` file under ``src/tgforge/_async/`` (hand-written) is rewritten into the file of the same name under
``src/tgforge/_sync/`` (derived, never edited by hand, DEC-120); a ``.py`` file there that this step did not write is
removed. The rewrite works on the tokens of the standard library's ``tokenize``, so comments and layout are kept:

- ``async`` before ``def`` / ``with`` / ``for`` is dropped, and so is every ``await`` (with the spaces after them);
- every name of :data:`RENAMES` is renamed, a dotted key (``tgforge._io.aio``) where its parts follow one another, also
  as the start of a longer dotted name (``tgforge._async.state`` → ``tgforge._sync.state``);
- a subscripted ``Awaitable[X]`` becomes ``X`` (an ``async def`` callback's type → a plain ``def``'s);
- strings and comments are never changed, so a docstring is written for both flavours;
- an ``asyncio`` name left, or the last part of a dotted key (``aio``, ``_async``) left on its own, is an
  :class:`UnasyncError` naming the file and the line: a missing table entry or ``_io`` primitive is loud.

Each output starts with the line :func:`header`; its imports are then sorted again and those left unused removed
(``ruff check --select I,F401 --fix``: a renamed name or module may sort elsewhere, an unwrapped ``Awaitable`` is no
longer used) and it is formatted by ``ruff format``, both with the repository's settings
(ruff pinned to one version in ``pyproject.toml``, so the bytes are the same everywhere). Only the standard library and
ruff are used; the package is not imported, so a broken ``_sync/`` never stops its own regeneration.
"""

from __future__ import annotations

import argparse
import ast
import io
import subprocess
import sys
import tokenize
from pathlib import Path, PurePosixPath
from typing import Final

ROOT: Final = Path(__file__).resolve().parents[1]

SOURCE: Final = "src/tgforge/_async"
"""The hand-written async runtime, relative to the repository root."""

OUT: Final = "src/tgforge/_sync"
"""The generated sync runtime, relative to the repository root."""

RENAMES: Final[dict[str, str]] = {
    # the flavours' public and private names
    "AsyncBot": "Bot",
    "AsyncDispatcher": "SyncDispatcher",
    "AsyncMockBot": "MockBot",
    "AsyncStorage": "Storage",
    "AsyncStateHandle": "StateHandle",
    "AsyncSession": "SyncSession",
    "AsyncKeyLocks": "SyncKeyLocks",
    "async_direct_storage": "sync_direct_storage",
    "AsyncBotBase": "BotBase",
    "AsyncMethods": "Methods",
    "AsyncDispatchChain": "DispatchChain",
    "AsyncReceiver": "Receiver",
    "AsyncHealthServer": "HealthServer",
    "AsyncMockBase": "MockBase",
    "AsyncFakeTransport": "FakeTransport",
    "AsyncRedisClient": "RedisClient",
    "AsyncRedisCommands": "RedisCommands",
    # httpx's async names
    "AsyncClient": "Client",
    "aclose": "close",
    "aread": "read",
    "aiter_bytes": "iter_bytes",
    "AsyncBaseTransport": "BaseTransport",
    "handle_async_request": "handle_request",
    # the protocols of the language and the standard library
    "__aenter__": "__enter__",
    "__aexit__": "__exit__",
    "__aiter__": "__iter__",
    "__anext__": "__next__",
    "StopAsyncIteration": "StopIteration",
    "AsyncIterator": "Iterator",
    "AsyncIterable": "Iterable",
    # the modules
    "tgforge._io.aio": "tgforge._io.sync",
    "tgforge._async": "tgforge._sync",
}
"""The one rename table: a name (or a dotted module name) of the async runtime → its sync counterpart."""

FORBIDDEN: Final = frozenset({"asyncio", *(key.rpartition(".")[2] for key in RENAMES if "." in key)})
"""Names that must not be left in a sync output: ``asyncio``, and the async modules' own names."""

_DROPPED_BEFORE: Final = frozenset({"def", "with", "for"})
"""What ``async`` may precede: the keyword is dropped there."""

UNWRAPPED: Final = "Awaitable"
"""A subscripted ``Awaitable[X]`` becomes ``X``: what an ``async def`` callback returns, a plain ``def`` returns as is
(``Callable[[int], Awaitable[object]]`` → ``Callable[[int], object]``)."""


class UnasyncError(Exception):
    """The async source cannot be rewritten: the message names the file and the line."""


def header(source: str) -> str:
    """The first line of an output: generated from ``source`` (its path from the repository root), not to be edited."""
    return f"# Generated from {source} by `python -m codegen` (codegen.unasync). Do not edit by hand.\n"


def _dotted(tokens: list[tokenize.TokenInfo], start: int, parts: list[str]) -> int | None:
    """The index of the last token of ``parts`` written as a dotted name from ``tokens[start]``, else ``None``."""
    index = start
    for number, part in enumerate(parts):
        if number:
            index += 1
            if index >= len(tokens) or tokens[index].type != tokenize.OP or tokens[index].string != ".":
                return None
            index += 1
        if index >= len(tokens) or tokens[index].type != tokenize.NAME or tokens[index].string != part:
            return None
    return index


_FSTRING_STARTS: Final = frozenset(
    getattr(tokenize, name) for name in ("FSTRING_START", "TSTRING_START") if hasattr(tokenize, name)
)
"""The tokens that open an f-string (Python 3.12+) or a t-string (3.14+), each closed by its ``*_END``."""

_FSTRING_ENDS: Final = frozenset(
    getattr(tokenize, name) for name in ("FSTRING_END", "TSTRING_END") if hasattr(tokenize, name)
)


def _string_end(tokens: list[tokenize.TokenInfo], start: int) -> int:
    """The index of the token closing the f-string or t-string opened at ``tokens[start]`` (nested ones skipped)."""
    depth = 0
    for index in range(start, len(tokens)):
        if tokens[index].type in _FSTRING_STARTS:
            depth += 1
        elif tokens[index].type in _FSTRING_ENDS:
            depth -= 1
            if not depth:
                return index
    return len(tokens) - 1


def _is_fstring(literal: str) -> bool:
    """Whether a string token is an f-string or a t-string (by its prefix)."""
    prefix = literal[: min(i for i in (literal.find("'"), literal.find('"'), len(literal)) if i >= 0)]
    return bool(set(prefix.lower()) & {"f", "t"})


def _check_fstring(literal: str, path: str, line: int) -> None:
    """``UnasyncError`` when a replacement field of the f-string ``literal`` (starting at ``line``) holds what the
    rewrite would change: ``await``, ``async for``, a name of :data:`RENAMES` or :data:`FORBIDDEN`. The rewrite never
    enters an f-string, the same on every Python (3.11 has it as one token, 3.12+ as many), so these are refused."""
    try:
        tree = ast.parse(literal.strip(), mode="eval")
    except SyntaxError as error:
        raise UnasyncError(f"{path}:{line}: an f-string that cannot be parsed: {error.msg}") from error
    dotted = [key for key in RENAMES if "." in key]
    for node in ast.walk(tree):
        found: str | None = None
        if isinstance(node, ast.Await):
            found = "await"
        elif isinstance(node, ast.comprehension) and node.is_async:
            found = "async for"
        elif isinstance(node, ast.Name) and (node.id in RENAMES or node.id in FORBIDDEN):
            found = node.id
        elif isinstance(node, ast.Attribute):
            name = ast.unparse(node)
            if node.attr in RENAMES or node.attr in FORBIDDEN:
                found = node.attr
            elif any(name == key or name.startswith(key + ".") for key in dotted):
                found = name
        if found is not None:
            at = line + getattr(node, "lineno", 1) - 1
            raise UnasyncError(
                f"{path}:{at}: {found!r} inside an f-string, which the rewrite does not change: move it out of the "
                "f-string (DEC-178)"
            )


def _closing(tokens: list[tokenize.TokenInfo], start: int) -> int:
    """The index of the ``]`` closing the ``[`` at ``tokens[start]``."""
    depth = 0
    for index in range(start, len(tokens)):
        if tokens[index].type == tokenize.OP and tokens[index].string in "([{":
            depth += 1
        elif tokens[index].type == tokenize.OP and tokens[index].string in ")]}":
            depth -= 1
            if not depth:
                return index
    return len(tokens) - 1


def rewrite(source: str, path: str) -> str:
    """``source`` (the text of the async file at ``path``) as sync code, unformatted, with :func:`header` first."""
    lines = io.StringIO(source).readlines()  # split where tokenize splits: at "\n" only, not "\x0c" or "\u2028"
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))

    def offset(position: tuple[int, int]) -> int:
        row, column = position
        return offsets[row - 1] + column

    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, SyntaxError) as error:
        raise UnasyncError(f"{path}: cannot be tokenized: {error}") from error
    dotted = sorted(
        ((key.split("."), value) for key, value in RENAMES.items() if "." in key), key=lambda item: -len(item[0])
    )
    edits: list[tuple[int, int, str]] = []  # (start, end, replacement), applied in the order of the source
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.type in _FSTRING_STARTS:  # Python 3.12+: an f-string (3.14+: a t-string) in tokens of its own
            last = _string_end(tokens, index)
            _check_fstring(source[offset(token.start) : offset(tokens[last].end)], path, token.start[0])
            index = last + 1
            continue
        if token.type == tokenize.STRING and _is_fstring(token.string):  # Python 3.11: one token
            _check_fstring(token.string, path, token.start[0])
        if token.type != tokenize.NAME:
            index += 1
            continue
        name, line = token.string, token.start[0]
        after_dot = index > 0 and tokens[index - 1].string == "."
        if name == UNWRAPPED and not after_dot and index + 1 < len(tokens) and tokens[index + 1].string == "[":
            close = _closing(tokens, index + 1)
            edits.append((offset(token.start), offset(tokens[index + 1].end), ""))
            edits.append((offset(tokens[close].start), offset(tokens[close].end), ""))
            index += 2
            continue
        if name in ("async", "await"):
            following = tokens[index + 1]
            if name == "async" and following.string not in _DROPPED_BEFORE:
                raise UnasyncError(f"{path}:{line}: `async` before {following.string!r}, not def / with / for")
            edits.append((offset(token.start), offset(following.start), ""))
            index += 1
            continue
        for parts, value in dotted:
            last = _dotted(tokens, index, parts)
            if last is not None:
                edits.append((offset(token.start), offset(tokens[last].end), value))
                index = last + 1
                break
        else:
            if name in RENAMES:
                edits.append((offset(token.start), offset(token.end), RENAMES[name]))
            elif name in FORBIDDEN:
                raise UnasyncError(
                    f"{path}:{line}: {name!r} left in the sync output: add a rename to codegen.unasync.RENAMES "
                    "or a primitive to tgforge._io (DEC-162)"
                )
            index += 1
    pieces: list[str] = []
    done = 0
    for start, end, replacement in sorted(edits):
        pieces.extend((source[done:start], replacement))
        done = end
    pieces.append(source[done:])
    return header(path) + "".join(pieces)


def _ruff(arguments: list[str], text: str, path: Path) -> str:
    """``text`` (a file at ``path``) through ``ruff <arguments>`` with the repository's settings."""
    command = [sys.executable, "-m", "ruff", *arguments, "--config", str(ROOT / "pyproject.toml")]
    result = subprocess.run(  # noqa: S603  # ruff of this environment, fixed arguments
        [*command, "--stdin-filename", str(path), "-"],
        input=text.encode("utf-8"),
        capture_output=True,
        cwd=ROOT,
        check=False,
    )
    if result.returncode:
        message = (result.stderr or result.stdout).decode("utf-8", "replace").strip()
        raise UnasyncError(f"{path}: ruff {arguments[0]} failed: {message}")
    return result.stdout.decode("utf-8")


def ruff_format(text: str, path: Path) -> bytes:
    """``text`` as the repository's ruff writes it, for a file at ``path``: the imports sorted again (a renamed module
    or name may sort elsewhere) and those left unused removed (``Awaitable`` once unwrapped), then ``ruff format``."""
    text = _ruff(["check", "--select", "I,F401", "--fix", "--quiet"], text, path)
    return _ruff(["format"], text, path).encode("utf-8")


def generate(source: Path, out: Path, *, label: str = SOURCE) -> list[Path]:
    """Rewrite every ``.py`` file under ``source`` into ``out`` and remove the ``.py`` files there it did not write; the
    files written. ``label`` is ``source`` as the headers name it (its path from the repository root)."""
    written: list[Path] = []
    for path in sorted(source.rglob("*.py")):
        relative = path.relative_to(source)
        name = str(PurePosixPath(label, *relative.parts))
        target = out / relative
        data = ruff_format(rewrite(path.read_text(encoding="utf-8"), name), target)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file() or target.read_bytes() != data:
            target.write_bytes(data)
        written.append(target)
    for path in sorted(out.rglob("*.py")):
        if path not in written:
            path.unlink()
    return written


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(prog="codegen.unasync", description="Generate the sync runtime (DEC-162).")
    cli.add_argument("--source", default=SOURCE, help=f"the async runtime (default {SOURCE})")
    cli.add_argument("--out", default=OUT, help=f"where the sync runtime is written (default {OUT})")
    args = cli.parse_args(argv)
    try:
        generate(Path(args.source), Path(args.out), label=Path(args.source).as_posix())
    except UnasyncError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
