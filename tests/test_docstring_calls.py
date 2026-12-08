"""Every ``bot.<method>(...)`` call written in the hand-written docstrings and the README binds to the method's real
signature: right number of positional arguments, known keyword names. A wrong example is copied by people and agents.
"""

from __future__ import annotations

import ast
import inspect
import re
import textwrap
from collections.abc import Iterator
from pathlib import Path

import pytest

from tgforge import AsyncBot, Bot

ROOT = Path(__file__).resolve().parents[1]
# Methods the docs already name and a later stage 7 item adds (BACKLOG); remove a name when its item lands.
PLANNED = {"run_in_background"}
INLINE = re.compile(r"``(.+?)``", re.DOTALL)
FENCED = re.compile(r"```python\n(.*?)```", re.DOTALL)


def _docstrings() -> Iterator[tuple[str, str]]:
    """The docstrings of every hand-written module, class and function, read from the source (no import, so modules
    of optional extras are covered too)."""
    for path in sorted((ROOT / "src" / "tgforge").rglob("*.py")):
        if "_generated" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node)
                if doc:
                    name = getattr(node, "name", "")
                    yield f"{path.relative_to(ROOT).as_posix()}:{name}", doc


def _snippets(doc: str) -> Iterator[str]:
    """The inline ``code`` spans and the indented ``::`` blocks of a docstring."""
    yield from (span.replace("\n", " ") for span in INLINE.findall(doc))
    lines = doc.splitlines()
    for index, line in enumerate(lines):
        if not line.rstrip().endswith("::"):
            continue
        block: list[str] = []
        for following in lines[index + 1 :]:
            if following.strip() and not following.startswith(" " * (len(line) - len(line.lstrip()) + 1)):
                break
            block.append(following)
        yield textwrap.dedent("\n".join(block))


def _parse(snippet: str) -> ast.AST | None:
    for source in (snippet, f"async def _():\n{textwrap.indent(snippet, '    ')}"):
        try:
            return ast.parse(source)
        except SyntaxError:
            continue
    return None


def _calls() -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    sources = list(_docstrings())
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    sources.append(("README.md", "\n".join(f"``{block}``" for block in FENCED.findall(readme))))
    for where, doc in sources:
        for snippet in _snippets(doc):
            tree = _parse(snippet)
            for node in ast.walk(tree) if tree else ():
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "bot"
                ):
                    found.append((where, ast.unparse(node)))
    return sorted(set(found))


CALLS = _calls()


def test_examples_were_found() -> None:
    assert any("send_message" in call for _, call in CALLS)


@pytest.mark.parametrize(("where", "call"), CALLS)
def test_example_call_binds(where: str, call: str) -> None:
    node = ast.parse(call, mode="eval").body
    assert isinstance(node, ast.Call)
    assert isinstance(node.func, ast.Attribute)
    if any(isinstance(arg, ast.Starred) for arg in node.args) or any(kw.arg is None for kw in node.keywords):
        return
    if node.func.attr in PLANNED:
        return
    for bot in (Bot, AsyncBot):
        method = getattr(bot, node.func.attr, None)
        assert method is not None, f"{where}: {bot.__name__} has no {node.func.attr}"
        args = [object()] * len(node.args)
        kwargs = {kw.arg: object() for kw in node.keywords}
        try:
            inspect.signature(method).bind(object(), *args, **kwargs)
        except TypeError as error:
            pytest.fail(f"{where}: {call}: {error}")
