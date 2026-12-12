"""The runtime is written once (DEC-162, DEC-184): no hand-written function has a sync / async twin outside the one
allowed pair, the primitives of ``tgforge/_io/aio.py`` and ``tgforge/_io/sync.py``.

Every function of the hand-written package (``_sync/`` and ``_generated/`` are derived) is made sync the way
``codegen.unasync`` does it, on its AST: ``async def`` / ``async with`` / ``async for`` made plain, every ``await``
dropped, the names of ``RENAMES`` renamed, a function's own name included (``__aexit__`` / ``__exit__``). Two functions
that are then the same (signature, decorators and body; the docstring aside) are written twice when they are methods of
twin classes (``AsyncX`` / ``X``, a pair of ``RENAMES``, or one class name in two modules), even copies word for word,
or module-level functions that differed before (one of them async, or naming the other flavour's names). Methods of
unrelated classes are never twins, however small and alike. A stub (``...``, a protocol's method) is no code. A twin
outside the allowed pair belongs in ``tgforge/_async/`` (generated into ``_sync/``), in ``tgforge/_core/`` when it does
no I/O, or, when it is a primitive that differs between the flavours, in the ``_io`` pair.
"""

from __future__ import annotations

import ast
import copy
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

from codegen.unasync import RENAMES

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "tgforge"
DERIVED = ("_sync", "_generated")
"""The directories of the package that are generated, not written by hand."""

ALLOWED = frozenset({"_io/aio.py", "_io/sync.py"})
"""The only hand-written code allowed in two flavours: the primitives that genuinely differ (DEC-162)."""

NAMES = {key: value for key, value in RENAMES.items() if "." not in key}


class Function(NamedTuple):
    path: str
    qualname: str
    line: int
    lines: int
    raw: str
    owner: str


class _Sync(ast.NodeTransformer):
    """An AST made sync as ``codegen.unasync`` makes a module sync."""

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.FunctionDef:
        self.generic_visit(node)
        fields = {field: getattr(node, field, None) for field in ast.FunctionDef._fields}
        fields["name"] = NAMES.get(node.name, node.name)
        return ast.copy_location(ast.FunctionDef(**fields), node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        self.generic_visit(node)
        node.name = NAMES.get(node.name, node.name)
        return node

    def visit_Await(self, node: ast.Await) -> ast.expr:
        self.generic_visit(node)
        return node.value

    def visit_AsyncWith(self, node: ast.AsyncWith) -> ast.With:
        self.generic_visit(node)
        return ast.copy_location(ast.With(items=node.items, body=node.body), node)

    def visit_AsyncFor(self, node: ast.AsyncFor) -> ast.For:
        self.generic_visit(node)
        return ast.copy_location(ast.For(target=node.target, iter=node.iter, body=node.body, orelse=node.orelse), node)

    def visit_Name(self, node: ast.Name) -> ast.Name:
        node.id = NAMES.get(node.id, node.id)
        return node

    def visit_Attribute(self, node: ast.Attribute) -> ast.Attribute:
        self.generic_visit(node)
        node.attr = NAMES.get(node.attr, node.attr)
        return node


def _code(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[ast.stmt]:
    """The body without its docstring; empty for a stub."""
    body = node.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]
    if all(isinstance(statement, ast.Pass) for statement in body):
        return []
    if len(body) == 1 and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        return [] if body[0].value.value is Ellipsis else body
    return body


def _dump(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    parts: list[ast.AST] = [node.args, *node.decorator_list, *_code(node)]
    if node.returns is not None:
        parts.append(node.returns)
    return "|".join([node.name, type(node).__name__, *(ast.dump(part) for part in parts)])


def _twin_name(name: str) -> str:
    """A class name with its flavour taken off: ``AsyncMockBase`` / ``MockBase`` → ``MockBase``."""
    name = NAMES.get(name, name)
    bare = name.lstrip("_")
    for prefix in ("Async", "Sync"):
        if bare.startswith(prefix) and bare[len(prefix) : len(prefix) + 1].isupper():
            bare = bare[len(prefix) :]
    return bare


def _functions(relative: str, source: str) -> list[tuple[str, Function]]:
    """``(normalized dump, function)`` of every function in ``source``, the module at ``relative``."""
    tree = ast.parse(source)
    found: list[tuple[str, Function]] = []

    def walk(node: ast.AST, scope: list[str], owner: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                walk(child, [*scope, child.name], child.name)
            elif isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef):
                if _code(child):
                    synced = _Sync().visit(copy.deepcopy(child))
                    end = child.end_lineno or child.lineno
                    function = Function(
                        relative,
                        ".".join([*scope, child.name]),
                        child.lineno,
                        end - child.lineno + 1,
                        _dump(child),
                        owner,
                    )
                    found.append((_dump(synced), function))
                walk(child, [*scope, child.name], "")
            else:
                walk(child, scope, owner)

    walk(tree, [], "")
    return found


def _package() -> list[tuple[str, str]]:
    """``(path, source)`` of every hand-written module of the package."""
    return [
        (path.relative_to(PACKAGE).as_posix(), path.read_text(encoding="utf-8"))
        for path in sorted(PACKAGE.rglob("*.py"))
        if path.relative_to(PACKAGE).parts[0] not in DERIVED
    ]


def _twins(modules: list[tuple[str, str]] | None = None) -> list[list[Function]]:
    """The groups of hand-written functions written twice in ``modules`` (the package by default).

    Methods are twins only in twin classes (one name once the flavour is taken off, in two classes or two modules):
    two unrelated classes with the same small method (``return self``) are not. Module-level functions are twins when
    they differed before they were made sync (one async, or naming the other flavour's names)."""
    groups: defaultdict[str, list[Function]] = defaultdict(list)
    for relative, source in _package() if modules is None else modules:
        for key, function in _functions(relative, source):
            groups[key].append(function)
    twins: list[list[Function]] = []
    for group in groups.values():
        classes: defaultdict[str, list[Function]] = defaultdict(list)
        for function in group:
            if function.owner:
                classes[_twin_name(function.owner)].append(function)
        for members in classes.values():
            if len({(function.path, function.owner) for function in members}) > 1:
                twins.append(members)
        plain = [function for function in group if not function.owner]
        if len({function.raw for function in plain}) > 1:
            twins.append(plain)
    return twins


def test_no_runtime_code_is_written_twice_outside_the_io_pair() -> None:
    outside = [group for group in _twins() if not all(function.path in ALLOWED for function in group)]
    assert not outside, "written in two flavours; write it once in tgforge/_async/ or tgforge/_core/:\n" + "\n".join(
        ", ".join(f"{function.path}:{function.line} {function.qualname}" for function in group) for group in outside
    )


def test_the_check_sees_twins() -> None:
    # The pair's primitives with one body (Lock.acquire, Lock.release) are found, so an empty list above means none.
    inside = [group for group in _twins() if all(function.path in ALLOWED for function in group)]
    assert {function.qualname for group in inside for function in group} >= {"Lock.acquire", "Lock.release"}
    assert {path for path in ALLOWED if not (PACKAGE / path).is_file()} == set()


def test_twin_class_names() -> None:
    assert _twin_name("AsyncMockBase") == _twin_name("MockBase") == "MockBase"
    assert _twin_name("AsyncDispatcher") == _twin_name("SyncDispatcher") == "Dispatcher"
    assert _twin_name("_AsyncRedisClient") == "RedisClient"
    assert _twin_name("Asynchronous") == "Asynchronous"


def test_a_renamed_method_in_twin_classes_is_a_twin() -> None:
    source = """
class AsyncThing:
    async def __aexit__(self, *exc):
        await self.aclose()

class Thing:
    def __exit__(self, *exc):
        self.close()
"""
    [group] = _twins([("thing.py", source)])
    assert {function.qualname for function in group} == {"AsyncThing.__aexit__", "Thing.__exit__"}


def test_the_same_small_method_in_unrelated_classes_is_not() -> None:
    first = "class AsyncBotBase:\n    async def __aenter__(self):\n        return self\n"
    second = "class SqliteStorage:\n    def __enter__(self):\n        return self\n"
    assert _twins([("bot.py", first), ("sqlite.py", second)]) == []


def test_module_functions_in_two_flavours_are_twins() -> None:
    source = "async def pause(stop):\n    await stop.wait()\n\ndef pause_sync(stop):\n    stop.wait()\n"
    assert _twins([("a.py", source)]) == []  # different names: not one function
    flavours = [
        ("aio.py", "async def pause(stop):\n    await stop.wait()\n"),
        ("sync.py", "def pause(stop):\n    stop.wait()\n"),
    ]
    [group] = _twins(flavours)
    assert {function.path for function in group} == {"aio.py", "sync.py"}
