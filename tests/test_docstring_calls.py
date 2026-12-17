"""Every ``bot.<method>(...)`` call written in the hand-written docstrings, the method examples (DEC-198), the README
and the topic pages of the site (DEC-163) binds to the method's real signature: right number of positional arguments,
known keyword names. A wrong example is copied by people and agents. A call on a received object named in full
(``message.reply_text(...)``) must name a real attribute of its type: decoded types are plain data (ROADMAP "API rules"
11), so such a call is a mistake.
"""

from __future__ import annotations

import ast
import inspect
import re
import textwrap
from collections.abc import Iterator
from pathlib import Path

import pytest
from codegen.docs import PAGES_DIR, TOPIC_PAGES

from tgforge import AsyncBot, Bot
from tgforge.context import Context
from tgforge.testing import AsyncMockBot, MockBot
from tgforge.types import Update
from tgforge.updates import UPDATE_KIND_TYPES

ROOT = Path(__file__).resolve().parents[1]
# Methods the docs already name and a later stage 7 item adds (BACKLOG); remove a name when its item lands.
PLANNED: set[str] = set()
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


def _generated_docstrings() -> Iterator[tuple[str, str]]:
    for name in ("methods.py", "handlers.py"):
        path = ROOT / "src" / "tgforge" / "_generated" / name
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                doc = ast.get_docstring(node)
                if doc:
                    yield f"_generated/{name}:{getattr(node, 'name', '')}", doc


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


def _sources() -> list[tuple[str, str]]:
    sources = list(_docstrings())
    # The hand-written examples of every method and shortcut (DEC-198); their other inline spans hold no bot calls.
    sources += [(where, doc) for where, doc in _generated_docstrings() if where.startswith("_generated/methods.py")]
    for name in ("README.md", *(f"{PAGES_DIR}/{page}" for page in TOPIC_PAGES)):
        text = (ROOT / name).read_text(encoding="utf-8")
        sources.append((name, "\n".join(f"``{block}``" for block in FENCED.findall(text))))
    return sources


def _method_calls(receivers: frozenset[str]) -> list[tuple[str, str]]:
    """``(where, call)`` for every ``<name>.<attribute>(...)`` call whose receiver is one of ``receivers``."""
    found: list[tuple[str, str]] = []
    for where, doc in _sources():
        for snippet in _snippets(doc):
            tree = _parse(snippet)
            for node in ast.walk(tree) if tree else ():
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id in receivers
                ):
                    found.append((where, ast.unparse(node)))
    return sorted(set(found))


def _calls() -> list[tuple[str, str]]:
    return _method_calls(frozenset({"bot"}))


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
    # set_answer() / set_error() exist on the mock bots only (DEC-115)
    bots = (Bot, AsyncBot) if hasattr(Bot, node.func.attr) else (MockBot, AsyncMockBot)
    for bot in bots:
        method = getattr(bot, node.func.attr, None)
        assert method is not None, f"{where}: {bot.__name__} has no {node.func.attr}"
        args = [object()] * len(node.args)
        kwargs = {kw.arg: object() for kw in node.keywords}
        try:
            inspect.signature(method).bind(object(), *args, **kwargs)
        except TypeError as error:
            pytest.fail(f"{where}: {call}: {error}")


# Received objects named in full (DEC-081): the payload of each update kind, the update and the context. A call on one
# must name a real attribute of its type; this finds invented methods such as ``message.reply_text`` or
# ``callback_query.answer`` (decoded types are plain data, ROADMAP "API rules" 11).
RECEIVERS: dict[str, type] = {**UPDATE_KIND_TYPES, "update": Update, "context": Context}


def _missing_attribute(call: str) -> str | None:
    node = ast.parse(call, mode="eval").body
    assert isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    assert isinstance(node.func.value, ast.Name)
    receiver = RECEIVERS[node.func.value.id]
    if hasattr(receiver, node.func.attr):
        return None
    return f"{node.func.value.id} is a {receiver.__name__}, which has no {node.func.attr}"


def test_calls_on_received_objects_name_real_attributes() -> None:
    # One test over every such call, not one per call: the docs write none today (received objects are plain data,
    # so they call the bot, checked by test_example_call_binds), and a test parametrized over them collected no case,
    # reported as skipped (DEC-193). The check stays for the first such call a docstring or page adds.
    calls = _method_calls(frozenset(RECEIVERS))
    assert [f"{where}: {call}: {problem}" for where, call in calls if (problem := _missing_attribute(call))] == []


def test_receiver_check_catches_invented_methods() -> None:
    assert _missing_attribute('message.reply_text("Hi")') == "message is a Message, which has no reply_text"
    assert _missing_attribute("callback_query.answer()") == "callback_query is a CallbackQuery, which has no answer"
    assert _missing_attribute("update.to_builtins()") is not None


# DEC-081, DEC-121: handler parameters are spelled in full. Bare names and parameters only (AST ``Name`` / ``arg``
# nodes), so the Bot API names ``inline_query.query`` and ``query=`` stay allowed.
SHORT_NAMES = frozenset({"ctx", "msg", "cb", "query"})


def _short_names(snippet: str) -> set[str]:
    tree = _parse(snippet)
    found: set[str] = set()
    for node in ast.walk(tree) if tree else ():
        if isinstance(node, ast.Name) and node.id in SHORT_NAMES:
            found.add(node.id)
        elif isinstance(node, ast.arg) and node.arg in SHORT_NAMES:
            found.add(node.arg)
    return found


def _short_name_uses() -> list[str]:
    found: list[str] = []
    for where, doc in [*_docstrings(), *_generated_docstrings()]:
        for snippet in _snippets(doc):
            found.extend(f"{where}: {name} in {snippet.strip()[:60]!r}" for name in sorted(_short_names(snippet)))
    return found


def test_docstrings_name_handler_parameters_in_full() -> None:
    assert _short_name_uses() == []


def test_short_name_rule_allows_bot_api_fields() -> None:
    assert _short_names("inline_query.query") == set()
    assert _short_names("bot.answer_inline_query(inline_query.id, [], query=text)") == set()
    assert _short_names("def handle(query): ...") == {"query"}
    assert _short_names("ctx.state") == {"ctx"}
