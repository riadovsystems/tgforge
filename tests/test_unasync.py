"""The sync runtime generated from the async one (DEC-162, DEC-178): the rewriter's rules, the ``_io`` pair and the
committed ``src/tgforge/_sync/`` matching a fresh generation."""

from __future__ import annotations

import inspect
from pathlib import Path

import pytest
from codegen.unasync import OUT, ROOT, SOURCE, UnasyncError, generate, header, rewrite, ruff_format

import tgforge._io.aio
import tgforge._io.sync


def body(source: str) -> str:
    """The rewrite of ``source`` without its header line."""
    text = rewrite(source, "src/tgforge/_async/x.py")
    assert text.startswith(header("src/tgforge/_async/x.py"))
    return text[len(header("src/tgforge/_async/x.py")) :]


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("async def f():\n    pass\n", "def f():\n    pass\n"),
        ("async def f():\n    async with a as b:\n        pass\n", "def f():\n    with a as b:\n        pass\n"),
        ("async def f():\n    async for x in y:\n        pass\n", "def f():\n    for x in y:\n        pass\n"),
        ("x = await f(await g())\n", "x = f(g())\n"),
        ("x = [await f(y) async for y in z]\n", "x = [f(y) for y in z]\n"),
        ("x = {k: await v for k, v in z}\n", "x = {k: v for k, v in z}\n"),
        ("x = (\n    await\n    f()\n)\n", "x = (\n    \n    f()\n)\n"),  # only the spaces after it go
        ("class A(AsyncBot, AsyncDispatcher):\n    pass\n", "class A(Bot, SyncDispatcher):\n    pass\n"),
        ("async def __aenter__(self): ...\n", "def __enter__(self): ...\n"),
        ("async def __aexit__(self, *a): ...\n", "def __exit__(self, *a): ...\n"),
        ("def __aiter__(self): ...\n", "def __iter__(self): ...\n"),
        ("async def __anext__(self): ...\n", "def __next__(self): ...\n"),
        ("raise StopAsyncIteration\n", "raise StopIteration\n"),
        ("x: AsyncIterator[int]\n", "x: Iterator[int]\n"),
        ("s: AsyncStorage = AsyncMockBot()\n", "s: Storage = MockBot()\n"),
        ("from tgforge._io.aio import Lock\n", "from tgforge._io.sync import Lock\n"),
        ("from tgforge._async.state import AsyncSession\n", "from tgforge._sync.state import SyncSession\n"),
        ("import tgforge._async.state\n", "import tgforge._sync.state\n"),
        ("x = tgforge . _async\n", "x = tgforge._sync\n"),
        ("x = self.AsyncBot\n", "x = self.Bot\n"),
        ("AsyncBotX = AsyncBot_\n", "AsyncBotX = AsyncBot_\n"),
        ("await self._client.aclose()\n", "self._client.close()\n"),
        ("c: httpx.AsyncClient\n", "c: httpx.Client\n"),
        ("async for b in r.aiter_bytes(8):\n    await r.aread()\n", "for b in r.iter_bytes(8):\n    r.read()\n"),
        # an Awaitable[X] (an async def callback's result) becomes X, its brackets matched
        ("f: Callable[[int], Awaitable[object]]\n", "f: Callable[[int], object]\n"),
        ("f: Callable[[], Awaitable[dict[str, AsyncBot]]]\n", "f: Callable[[], dict[str, Bot]]\n"),
        ("f: Awaitable[\n    int\n]\n", "f: \n    int\n\n"),
        ("x = Awaitable\n", "x = Awaitable\n"),  # not subscripted: left
        ("f: abc.Awaitable[int]\n", "f: abc.Awaitable[int]\n"),  # dotted: left
    ],
)
def test_the_rules(source: str, expected: str) -> None:
    assert body(source) == expected


@pytest.mark.parametrize(
    "source",
    [
        'x = "await AsyncBot asyncio tgforge._async"\n',
        "x = 1  # await AsyncBot, asyncio, async def\n",
        'def f():\n    """async def __aenter__: await the AsyncStorage of asyncio."""\n',
        "x = f'{y} AsyncBot await'\n",
    ],
)
def test_strings_and_comments_are_untouched(source: str) -> None:
    assert body(source) == source


@pytest.mark.parametrize(
    ("source", "line"),
    [
        ("import asyncio\n", 1),
        ("x = 1\n\n\ny = asyncio.sleep(0)\n", 4),
        ("from asyncio import Lock\n", 1),
        ("from tgforge._io import aio\n", 1),
        ("x = 1\nfrom tgforge import _async\n", 2),
    ],
)
def test_an_async_name_left_fails_naming_file_and_line(source: str, line: int) -> None:
    with pytest.raises(UnasyncError, match=rf"^src/tgforge/_async/m\.py:{line}: '(asyncio|aio|_async)' left"):
        rewrite(source, "src/tgforge/_async/m.py")


def test_async_before_anything_else_fails() -> None:
    with pytest.raises(UnasyncError, match=r"^src/tgforge/_async/m\.py:1: `async` before 'x'"):
        rewrite("async x\n", "src/tgforge/_async/m.py")


def test_imports_left_unused_by_the_rewrite_are_removed(tmp_path: Path) -> None:
    source = (
        "from collections.abc import Awaitable, Callable\n\n\n"
        "async def run(f: Callable[[], Awaitable[int]]) -> int:\n    return await f()\n"
    )
    text = ruff_format(rewrite(source, "src/tgforge/_async/x.py"), tmp_path / "x.py").decode()
    assert "from collections.abc import Callable\n" in text
    assert "Awaitable" not in text
    assert "def run(f: Callable[[], int]) -> int:\n    return f()\n" in text


def test_the_header_names_the_source_and_says_it_is_derived() -> None:
    line = header("src/tgforge/_async/state.py")
    assert line == (
        "# Generated from src/tgforge/_async/state.py by `python -m codegen` (codegen.unasync). Do not edit by hand.\n"
    )
    assert len(line.rstrip("\n")) <= 120


def generated(out: Path) -> dict[str, bytes]:
    return {path.relative_to(out).as_posix(): path.read_bytes() for path in sorted(out.rglob("*.py"))}


def test_the_committed_sync_runtime_is_regenerated_byte_for_byte(tmp_path: Path) -> None:
    """A fresh generation equals ``src/tgforge/_sync/``; generating again gives the same bytes; a hand edit and a
    stale file in the output are undone."""
    out = tmp_path / "_sync"
    generate(ROOT / SOURCE, out)
    first = generated(out)
    assert first == generated(ROOT / OUT)
    assert set(first) == {path.relative_to(ROOT / SOURCE).as_posix() for path in (ROOT / SOURCE).rglob("*.py")}
    (out / "state.py").write_bytes(first["state.py"].replace(b"class SyncKeyLocks", b"class Edited", 1))
    (out / "stale.py").write_bytes(b"x = 1\n")
    generate(ROOT / SOURCE, out)
    assert generated(out) == first
    for data in first.values():
        assert data.startswith(b"# Generated from src/tgforge/_async/")
        assert b"\r" not in data


def _members(module: object) -> dict[str, object]:
    return {name: getattr(module, name) for name in module.__all__}  # type: ignore[attr-defined]


def _signature(obj: object) -> list[tuple[str, inspect._ParameterKind]]:  # pyright: ignore[reportPrivateUsage]
    return [(p.name, p.kind) for p in inspect.signature(obj).parameters.values()]  # type: ignore[arg-type]


def _methods(cls: type) -> dict[str, object]:
    return {name: value for name, value in vars(cls).items() if callable(value) and name != "__init__"}


def test_the_io_pair_exports_the_same_names_with_matching_signatures() -> None:
    aio, sync = _members(tgforge._io.aio), _members(tgforge._io.sync)
    assert sorted(aio) == sorted(sync)
    for name, a in aio.items():
        s = sync[name]
        assert isinstance(a, type) == isinstance(s, type), name
        if isinstance(a, type):
            assert isinstance(s, type)
            assert _signature(a) == _signature(s), name
            assert sorted(_methods(a)) == sorted(_methods(s)), name
            for method, function in _methods(a).items():
                other = _methods(s)[method]
                assert _signature(function) == _signature(other), f"{name}.{method}"
                assert not inspect.iscoroutinefunction(other), f"{name}.{method}"
        else:
            assert _signature(a) == _signature(s), name
            assert not inspect.iscoroutinefunction(s), name


@pytest.mark.parametrize(
    ("source", "found"),
    [
        ('x = f"{await y}"\n', "await"),
        ('x = f"{AsyncBot}"\n', "AsyncBot"),
        ('x = f"{asyncio.x}"\n', "asyncio"),
        ('x = f"{self.AsyncBot!r}"\n', "AsyncBot"),
        ('x = f"{[a async for a in b]}"\n', "async for"),
        ('x = f"{tgforge._async.state}"\n', "tgforge._async.state"),
        ("x = 1\ny = rf\"a {f'{await z}'} b\"\n", "await"),  # nested, other quotes (3.11)
        ('x = 1\ny = f"""\n{\nAsyncBot\n}"""\n', "AsyncBot"),
    ],
)
def test_what_the_rewrite_would_change_inside_an_f_string_fails(source: str, found: str) -> None:
    """The rewrite never enters an f-string, on every Python (one token on 3.11, many on 3.12+): what it would change
    there fails, naming the file and the line."""
    line = source[: source.index(found if found != "async for" else "async")].count("\n") + 1
    with pytest.raises(UnasyncError, match=rf"^src/tgforge/_async/m\.py:{line}: '{found}' inside an f-string"):
        rewrite(source, "src/tgforge/_async/m.py")


@pytest.mark.parametrize(
    "source",
    [
        'x = f"{y!r:>{width}} {z.attr} {len(w)}"\n',
        "x = F'{a}' + rb'{AsyncBot}' + b'await'\n",
        'x = f"{y}"  # AsyncBot\n',
    ],
)
def test_a_harmless_f_string_passes_unchanged(source: str) -> None:
    assert body(source) == source


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('x = "a\x0cb"\ny = await z\n', 'x = "a\x0cb"\ny = z\n'),
        ("x = 1  # a\u2028b\x1cc\x85d\ny = await z(AsyncBot)\n", "x = 1  # a\u2028b\x1cc\x85d\ny = z(Bot)\n"),
    ],
)
def test_line_breaks_tokenize_does_not_see_keep_the_offsets(source: str, expected: str) -> None:
    assert body(source) == expected
