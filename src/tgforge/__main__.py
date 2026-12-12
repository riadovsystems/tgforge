"""Command line: ``python -m tgforge doc <name>``, the offline reference of the installed version (DEC-130), and
``python -m tgforge agents``, the guide for agents writing bots (DEC-117).

``doc`` prints the signature, the full docstring and the docs link of a name, read from the installed code with
:mod:`inspect`, so it always matches the version in use. A name is a Bot API method or a shortcut (``send_message``,
also ``sendMessage``), another bot member (``run_polling``, ``broadcast``), a decorator (``on_message``), a type
(``Message``), an enum alias (``ChatType``), an error (``ChatNotFound``), a ``tgforge.utils`` function (``html.bold``)
or another public class (``Context``, ``Router``, ``MockBot``). An unknown name prints up to five close matches and
exits with 2. Plain text, no colours; no console script, only ``python -m tgforge``.

``agents`` prints ``AGENTS.md`` of the installed package as it is, in UTF-8; ``-o AGENTS.md`` writes it into a bot
project byte for byte (a shell redirect may re-encode it).
"""

from __future__ import annotations

import argparse
import ast
import difflib
import importlib
import inspect
import re
import sys
import types
import typing
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from importlib import resources
from pathlib import Path

import tgforge
from tgforge._generated import BOT_API_VERSION
from tgforge._generated import types as _generated_types
from tgforge._generated.handlers import Handlers
from tgforge._generated.methods import Methods
from tgforge.bot import AsyncBot, Bot

__all__ = ["main"]

SITE_URL = "https://tgforge.riadov.app"
"""The docs site (DEC-137): the docs link of a name that is not part of the Bot API is its entry there, and
``llms.txt`` links its pages. Equal to ``site_url`` of ``mkdocs.yml`` (a test keeps them equal)."""

LINE_WIDTH = 120
"""A signature longer than this goes one parameter per line."""

_BOT_API_LINK = re.compile(r"https://core\.telegram\.org/bots/api#[\w-]+")
_OWNER_FIELD = re.compile(r"``([A-Za-z]\w*)\.\w+``")
_CAMEL_HUMP = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_QUALIFIER = re.compile(r"\b(?:tgforge|typing|collections\.abc)(?:\.\w+)*\.(?=\w)")

# Public modules whose names `doc` knows besides the bot members, in lookup order: the first module with a name wins.
_TYPE_MODULES = ("tgforge.types",)
_ALIAS_MODULES = ("tgforge.enums", "tgforge.updates")
_ERROR_MODULES = ("tgforge.errors",)
_CLASS_MODULES = (
    "tgforge",
    "tgforge.context",
    "tgforge.health",
    "tgforge.router",
    "tgforge.state",
    "tgforge.webhook",
    "tgforge.testing",
    "tgforge.updates",
)
_UTILS_MODULES = ("tgforge.utils.html", "tgforge.utils.keyboards", "tgforge.utils.broadcast")
# Modules holding the source of aliases (their docstrings are string literals after the assignment).
_ALIAS_SOURCES = ("tgforge._generated.enums", "tgforge._generated.updates", "tgforge._generated.types")


@dataclass(frozen=True)
class _Entry:
    """A name `doc` can print."""

    name: str
    """The name as looked up and suggested (``send_message``, ``html.bold``)."""
    kind: str
    """What it is, for the first line (``Bot API method sendMessage``)."""
    obj: object
    """The function, class, property or alias object."""
    shown_as: str
    """The name in the signature line (``bot.send_message``, ``html.bold``)."""
    link: str
    """The docs link: the Bot API docs, or the entry on the site (``""`` until :func:`_entries` sets it)."""
    doc: str = ""
    """The docstring when ``obj`` cannot carry one (an alias)."""
    bases: tuple[str, ...] = ()
    """The public base classes of a class, by the names `doc` knows them."""


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line with ``argv`` (``sys.argv[1:]`` when ``None``); returns the exit code."""
    parser = argparse.ArgumentParser(prog="python -m tgforge", description="tgforge command line.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    doc = commands.add_parser(
        "doc",
        help="print the reference of a name: signature, docstring, docs link",
        description=_DOC_DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    doc.add_argument("name", nargs="?", help="a method, shortcut, bot member, decorator, type, enum alias or error")
    agents = commands.add_parser(
        "agents",
        help="print the guide for AI agents writing bots with tgforge (-o AGENTS.md writes it)",
        description="Print the guide for AI agents writing bots with tgforge, AGENTS.md of the installed package.",
    )
    agents.add_argument(
        "-o", "--output", metavar="PATH", help="write the guide to PATH as shipped (UTF-8) instead of printing it"
    )
    arguments = parser.parse_args(argv)
    if arguments.command == "agents":
        if arguments.output is None:
            _write_utf8(_guide())
            return 0
        try:
            Path(arguments.output).write_bytes(_guide().encode("utf-8"))
        except OSError as error:
            print(f"python -m tgforge agents: cannot write {arguments.output}: {error}", file=sys.stderr)
            return 1
        return 0
    name: str | None = (arguments.name or "").strip() or None
    if name is None:
        print(doc.format_help(), end="")
        print()
        print(f"tgforge {tgforge.__version__}, Bot API {BOT_API_VERSION}")
        return 0
    entries = _entries()
    entry = _lookup(name, entries)
    if entry is None:
        matches = _suggestions(name, entries)
        print(f"python -m tgforge doc: unknown name {name!r}", file=sys.stderr)
        if matches:
            print("Close matches: " + ", ".join(matches), file=sys.stderr)
        return 2
    _write(render(entry))
    return 0


def _guide() -> str:
    """The guide for agents writing bots, ``AGENTS.md`` of the installed package (DEC-117)."""
    return resources.files("tgforge").joinpath("AGENTS.md").read_text(encoding="utf-8")


def _write_utf8(text: str) -> None:
    """``text`` to stdout as UTF-8 whatever the console's encoding, so ``> AGENTS.md`` gives the file as shipped (a
    Windows console redirect would otherwise use the ANSI code page); a stream without bytes gets the text."""
    stream = getattr(sys.stdout, "buffer", None)
    if stream is None:
        sys.stdout.write(text)
        return
    sys.stdout.flush()
    stream.write(text.encode("utf-8"))
    stream.flush()


def _write(text: str) -> None:
    """``text`` to stdout; a console that cannot show a character (a curly quote on a legacy code page) still gets
    the rest."""
    encoding = sys.stdout.encoding or "utf-8"
    print(text.encode(encoding, "backslashreplace").decode(encoding), end="")


_DOC_DESCRIPTION = """\
Print the signature, the full docstring and the docs link of a name of the installed tgforge.

examples:
  python -m tgforge doc send_message     a Bot API method (sendMessage works too)
  python -m tgforge doc reply_to         a shortcut
  python -m tgforge doc run_polling      another bot member
  python -m tgforge doc on_message       a decorator and its filter arguments
  python -m tgforge doc Message          a type
  python -m tgforge doc ChatType         an enum alias
  python -m tgforge doc ChatNotFound     an error
  python -m tgforge doc html.bold        a tgforge.utils function"""


def render(entry: _Entry) -> str:
    """The text `doc` prints for ``entry``."""
    parts = [f"{entry.name} - {entry.kind}", _signature_text(entry)]
    doc = _docstring(entry)
    if doc:
        parts.append(doc)
    parts.append(f"Docs: {entry.link}")
    return "\n\n".join(parts) + "\n"


def _docstring(entry: _Entry) -> str:
    """The docstring `doc` prints for ``entry``: without the final line when that is its docs link (the generated
    docstrings end in it; the link is printed once, last)."""
    doc = entry.doc or inspect.getdoc(entry.obj) or ""
    lines = doc.rstrip().splitlines()
    if lines and lines[-1].strip() == entry.link:
        lines.pop()
    return "\n".join(lines).strip()


# --- Names ---


def _entries() -> dict[str, _Entry]:
    """Every name `doc` knows, by its lookup name and its qualified forms (``tgforge.types.Message``)."""
    entries: dict[str, _Entry] = {}

    def add(entry: _Entry, *aliases: str) -> None:
        for key in (entry.name, *aliases):
            entries.setdefault(key, entry)

    for name in sorted({*_public(Bot), *_public(AsyncBot)}):
        entry = _bot_member(name)
        add(entry, f"Bot.{name}", f"AsyncBot.{name}", f"bot.{name}")
    aliases_docs = _alias_docstrings()
    for module_name in _TYPE_MODULES:
        for name, obj in _module_names(module_name):
            if inspect.isclass(obj):
                add(_Entry(name, f"type ({module_name})", obj, name, _bot_api_link(obj)), f"{module_name}.{name}")
            elif typing.get_origin(obj) is not None:  # a union of types (ChatMember, InputMedia, ...)
                doc = aliases_docs.get(name, "")
                links = _BOT_API_LINK.findall(doc)
                link = links[-1] if links else ""
                add(_Entry(name, f"type ({module_name})", obj, name, link, doc), f"{module_name}.{name}")
    for module_name in _ALIAS_MODULES:
        for name, obj in _module_names(module_name):
            if typing.get_origin(obj) is not None:
                doc = aliases_docs.get(name, "")
                owner = _OWNER_FIELD.search(doc)
                link = f"https://core.telegram.org/bots/api#{owner.group(1).lower()}" if owner else ""
                add(_Entry(name, f"type alias ({module_name})", obj, name, link, doc), f"{module_name}.{name}")
    for module_name in _ERROR_MODULES:
        for name, obj in _module_names(module_name):
            if inspect.isclass(obj):
                add(_Entry(name, f"error ({module_name})", obj, name, ""), f"{module_name}.{name}")
            elif inspect.isfunction(obj):
                add(_Entry(name, f"function ({module_name})", obj, name, ""), f"{module_name}.{name}")
    for module_name in _CLASS_MODULES:
        for name, obj in _module_names(module_name):
            if inspect.isclass(obj) or inspect.isfunction(obj):
                what = "class" if inspect.isclass(obj) else "function"
                add(_Entry(name, f"{what} ({module_name})", obj, name, ""), f"{module_name}.{name}")
    for module_name in _UTILS_MODULES:
        short = module_name.rpartition(".")[2]
        for name, obj in _module_names(module_name):
            what = "class" if inspect.isclass(obj) else "function"
            qualified = f"{short}.{name}"
            add(_Entry(qualified, f"{what} ({module_name})", obj, qualified, ""), f"{module_name}.{name}")
    public = {id(entry.obj): entry.name for entry in entries.values() if inspect.isclass(entry.obj)}
    for key, entry in entries.items():
        if inspect.isclass(entry.obj):
            entry = replace(entry, bases=_public_bases(entry.obj, public))
        if not entry.link:  # not a Bot API name: its entry on the site
            entry = replace(entry, link=_site_link(_reference_page(entry), entry.name))
        entries[key] = entry
    return entries


def _public_bases(cls: type, public: dict[int, str]) -> tuple[str, ...]:
    """The public classes ``cls`` is built on: its public bases, a private base standing for its own (a mock bot's
    ``MockBase`` for ``Bot``), each once."""
    names: list[str] = []
    for base in cls.__bases__:
        found = (public[id(base)],) if id(base) in public else () if base is object else _public_bases(base, public)
        names.extend(name for name in found if name not in names)
    return tuple(names)


def _reference_page(entry: _Entry) -> str:
    """The page of the site's reference that holds ``entry`` (``reference/types.md``): the section its kind belongs
    to, as ``codegen.llms.reference_sections`` sorts the names (the site step fails if they disagree)."""
    kind = entry.kind
    if kind.startswith("Bot API method"):
        section = "bot-api-methods"
    elif kind.startswith("shortcut"):
        section = "shortcuts"
    elif entry.shown_as.startswith("bot."):
        section = "other-bot-members-and-decorators"
    elif kind.startswith("type alias ("):
        section = "enums-and-other-type-aliases"
    elif kind.startswith("type (") or getattr(_generated_types, entry.name, None) is entry.obj:
        section = "types"  # every Bot API type, InputFile (a top-level name) too
    elif kind.startswith(("error (", "function (tgforge.errors)")):
        section = "errors"
    elif kind.startswith(("function (tgforge.utils.", "class (tgforge.utils.")):
        section = "conveniences"
    else:
        section = "other-classes-and-functions"
    return f"reference/{section}.md"


def _site_link(path: str, anchor: str = "") -> str:
    """The URL of a file of the site's sources (``docs/site/``) as the site serves it: a Markdown page as its
    directory (``reference/types.md`` -> ``/reference/types/``, ``examples/index.md`` -> ``/examples/``, ``index.md``
    -> ``/``), any other file as it is (``/llms.txt``); then ``#anchor`` when given."""
    if path.endswith(".md"):
        stem = path.removesuffix(".md")
        if stem == "index" or stem.endswith("/index"):
            stem = stem.removesuffix("index")
        else:
            stem += "/"
        path = stem
    return f"{SITE_URL}/{path}" + (f"#{anchor}" if anchor else "")


def _bot_member(name: str) -> _Entry:
    """The entry of the bot member ``name``: a Bot API method, a shortcut, a decorator or another member."""
    owner = Bot if hasattr(Bot, name) else AsyncBot
    obj: object = inspect.getattr_static(owner, name)
    if isinstance(obj, staticmethod | classmethod):
        obj = getattr(owner, name)
    doc = inspect.getdoc(obj) or ""
    on = [] if owner is Bot else ["on AsyncBot only"]
    if owner is Bot and inspect.iscoroutinefunction(getattr(AsyncBot, name, None)):
        on.append("awaited on AsyncBot")
    if not hasattr(AsyncBot, name):
        on.append("on Bot only")
    suffix = f"; {', '.join(on)}" if on else ""
    if name in vars(Methods):
        links = _BOT_API_LINK.findall(doc)
        link = links[-1] if links else ""
        if link.rpartition("#")[2] == name.replace("_", ""):
            camel = re.sub(r"_([a-z])", lambda match: match.group(1).upper(), name)
            return _Entry(name, f"Bot API method {camel}{suffix}", obj, f"bot.{name}", link)
        return _Entry(name, f"shortcut{suffix}", obj, f"bot.{name}", link)
    if name in vars(Handlers):
        links = _BOT_API_LINK.findall(doc)
        return _Entry(name, f"decorator{suffix}", obj, f"bot.{name}", links[-1] if links else "")
    kind = "decorator" if name.startswith("on_") or name == "middleware" else "bot member"
    return _Entry(name, f"{kind}{suffix}", obj, f"bot.{name}", "")


def _lookup(name: str, entries: dict[str, _Entry]) -> _Entry | None:
    """The entry of ``name`` as given, or of its snake_case form (``sendMessage`` -> ``send_message``)."""
    name = name.strip()
    if name in entries:
        return entries[name]
    snake = _CAMEL_HUMP.sub("_", name).lower()
    if snake != name and name[:1].islower():
        return entries.get(snake)
    return None


def _suggestions(name: str, entries: dict[str, _Entry]) -> list[str]:
    """Up to five known names close to ``name`` (or to its snake_case form)."""
    known = sorted({entry.name for entry in entries.values()})
    snake = _CAMEL_HUMP.sub("_", name).lower()
    found: list[str] = []
    for query in dict.fromkeys((name, snake)):
        for match in difflib.get_close_matches(query, known, n=5):
            if match not in found:
                found.append(match)
    return found[:5]


def _public(cls: type) -> list[str]:
    return [name for name in dir(cls) if not name.startswith("_")]


def _module_names(module_name: str) -> list[tuple[str, object]]:
    """The public names of ``module_name`` (its ``__all__``) with their objects."""
    module = importlib.import_module(module_name)
    names: list[str] = list(getattr(module, "__all__", []))
    return [(name, getattr(module, name)) for name in names]


def _bot_api_link(obj: object) -> str:
    links = _BOT_API_LINK.findall(inspect.getdoc(obj) or "")
    return links[-1] if links else ""


def _alias_docstrings() -> dict[str, str]:
    """The docstrings of the type aliases: the string literal after each assignment in their modules' source."""
    found: dict[str, str] = {}
    for module_name in _ALIAS_SOURCES:
        module = importlib.import_module(module_name)
        try:
            tree = ast.parse(inspect.getsource(module))
        except (OSError, TypeError):  # no source installed: the aliases print without a docstring
            continue
        body = tree.body
        for statement, following in zip(body, body[1:], strict=False):
            target = _assigned_name(statement)
            if (
                target is not None
                and isinstance(following, ast.Expr)
                and isinstance(following.value, ast.Constant)
                and isinstance(following.value.value, str)
            ):
                found.setdefault(target, inspect.cleandoc(following.value.value))
    return found


def _assigned_name(statement: ast.stmt) -> str | None:
    if isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name):
        return statement.target.id
    if isinstance(statement, ast.Assign) and len(statement.targets) == 1 and isinstance(statement.targets[0], ast.Name):
        return statement.targets[0].id
    return None


# --- Signatures ---


def _signature_text(entry: _Entry) -> str:
    """The signature line(s) of ``entry``: a call, a class with its bases and constructor, or an alias' value."""
    obj = entry.obj
    if isinstance(obj, property):
        getter: Callable[..., object] | None = obj.fget
        returns = _returns(getter) if getter is not None else ""
        return f"{entry.shown_as}{': ' + returns if returns else ''}"
    if typing.get_origin(obj) is not None:
        return _alias_text(entry.shown_as, obj)
    if inspect.isclass(obj):
        bases = ", ".join(entry.bases)
        header = f"class {entry.shown_as}({bases})" if bases else f"class {entry.shown_as}"
        if issubclass(obj, BaseException):
            return header
        call = _call_text(entry.shown_as, obj, skip_self=False)
        return f"{header}\n{call}" if call else header
    if callable(obj):
        return _call_text(entry.shown_as, obj, skip_self=entry.shown_as.startswith("bot.")) or entry.shown_as
    return entry.shown_as


def _alias_text(shown_as: str, alias: object) -> str:
    """``Name = value``; a union too long for one line goes one member per line."""
    one_line = f"{shown_as} = {_annotation(alias)}"
    members = typing.get_args(alias)
    if len(one_line) <= LINE_WIDTH or typing.get_origin(alias) not in (typing.Union, types.UnionType):
        return one_line
    body = "\n    | ".join(_annotation(member) for member in members)
    return f"{shown_as} = (\n    {body}\n)"


def _call_text(shown_as: str, obj: Callable[..., object], *, skip_self: bool) -> str:
    try:
        signature = inspect.signature(obj)
    except (TypeError, ValueError):
        return ""
    parameters = list(signature.parameters.values())
    if skip_self and parameters and parameters[0].name == "self":
        parameters = parameters[1:]
    texts = _parameter_texts(parameters)
    returns = ""
    if signature.return_annotation is not inspect.Signature.empty and not inspect.isclass(obj):
        returns = f" -> {_annotation(signature.return_annotation)}"
    one_line = f"{shown_as}({', '.join(texts)}){returns}"
    if len(one_line) <= LINE_WIDTH or not texts:
        return one_line
    body = "".join(f"    {text},\n" for text in texts)
    return f"{shown_as}(\n{body}){returns}"


def _parameter_texts(parameters: list[inspect.Parameter]) -> list[str]:
    """Each parameter as written in a ``def``, with ``/`` and ``*`` where they belong."""
    texts: list[str] = []
    kinds = inspect.Parameter
    for index, parameter in enumerate(parameters):
        if parameter.kind is kinds.KEYWORD_ONLY and (
            index == 0 or parameters[index - 1].kind not in (kinds.KEYWORD_ONLY, kinds.VAR_POSITIONAL)
        ):
            texts.append("*")
        text = parameter.name
        if parameter.kind is kinds.VAR_POSITIONAL:
            text = f"*{text}"
        elif parameter.kind is kinds.VAR_KEYWORD:
            text = f"**{text}"
        annotated = parameter.annotation is not inspect.Parameter.empty
        if annotated:
            text += f": {_annotation(parameter.annotation)}"
        if parameter.default is not inspect.Parameter.empty:
            text += f" = {parameter.default!r}" if annotated else f"={parameter.default!r}"
        texts.append(text)
        following = parameters[index + 1].kind if index + 1 < len(parameters) else None
        if parameter.kind is kinds.POSITIONAL_ONLY and following is not kinds.POSITIONAL_ONLY:
            texts.append("/")
    return texts


def _returns(function: Callable[..., object]) -> str:
    try:
        annotation = inspect.signature(function).return_annotation
    except (TypeError, ValueError):
        return ""
    return "" if annotation is inspect.Signature.empty else _annotation(annotation)


def _annotation(annotation: object) -> str:
    """An annotation as written in the source: the string itself (postponed annotations) or its short form."""
    text = annotation if isinstance(annotation, str) else _format_annotation(annotation)
    return _QUALIFIER.sub("", text)


def _format_annotation(annotation: object) -> str:
    """An evaluated annotation written the same on every Python version: unions as ``X | None`` (Python before 3.14
    prints ``typing.Union`` as ``Optional[X]`` / ``Union[X, Y]``), the arguments of a generic formatted alike."""
    if annotation is None or annotation is type(None):
        return "None"
    if annotation is Ellipsis:
        return "..."
    if isinstance(annotation, typing.ForwardRef):  # a postponed annotation some versions wrap (a dataclass on 3.11)
        return annotation.__forward_arg__
    if isinstance(annotation, list):  # the parameters of Callable[[X], Y]
        items = typing.cast("list[object]", annotation)
        return "[" + ", ".join(_format_annotation(item) for item in items) + "]"
    origin = typing.get_origin(annotation)
    arguments = typing.get_args(annotation)
    if origin is typing.Union or origin is types.UnionType:
        return " | ".join(_format_annotation(argument) for argument in arguments)
    if origin is typing.Literal:
        return "Literal[" + ", ".join(repr(argument) for argument in arguments) + "]"
    if origin is not None and arguments and isinstance(origin, type):
        inner = ", ".join(_format_annotation(argument) for argument in arguments)
        return f"{inspect.formatannotation(origin)}[{inner}]"
    return inspect.formatannotation(annotation)


if __name__ == "__main__":
    sys.exit(main())
