"""Schema of ``spec/overrides.yaml``: human edits the generator applies on top of the spec (DEC-001, DEC-020).

The file is YAML, decoded with ``msgspec.yaml`` (PyYAML underneath, a ``dev`` dependency: only codegen reads it)
into frozen structs with ``forbid_unknown_fields``, so a typo in a key fails instead of being ignored. Sections are
added by the items that need them, each as a field with a default, so an older file still decodes. Today:

- ``errors`` — named Bot API errors for ``errors.py``: class name, ``error_code``, description pattern and hint, or
  the pattern of an entry of the error catalogue and its hint (DEC-185).
- ``shortcuts`` — bot methods that take a decoded object and call one Bot API method with parameters read from its
  fields (DEC-034, DEC-035). Checks that need the spec (the method, types and fields exist, types fit, names do not
  clash) are in ``codegen.generator.shortcut_plans``. A shortcut may also name errors it treats as success when the
  bot's ``safe_edits`` is on (``ignore``) and a ``fallback`` method it calls instead on other errors (DEC-086).
- ``properties`` — read-only properties of a generated type computed from its own fields (DEC-090, DEC-110): each
  returns the function of the same name in ``tgforge._properties`` called with the object. Checks that need the spec
  (the type exists, the name is not a field) are in ``codegen.generator.property_plans``.
- ``examples`` — the hand-written usage example, the ``Example::`` of a method or shortcut (DEC-119, DEC-129, DEC-198):
  name → sync code calling ``bot.<name>(...)``; the generator awaits the bot calls for the async mixin. The check that
  the name is a method or a shortcut needs the spec (``codegen.generator.example_overrides``), as does the one that
  every method and shortcut has one (``codegen.generator.missing_examples``).
- ``positional`` — the exceptions to the argument-order rule (DEC-161): method (docs name) → the full ordered list of
  its positional parameters (docs names), where the rule's result reads badly. Here: the names are well formed and
  none is given twice; the checks that need the spec (the method and every name exist, the list differs from the
  rule's) are in ``codegen.generator.positional_parts``.
- ``wire_aliases`` — further wire names a parameter is sent under, with the same value, besides its docs name
  (DEC-190): method (docs name) → parameter (docs name) → the extra names, for a Bot API server that reads the
  parameter under another name than the docs give (``repostStory``'s ``from_story_id``, read as ``story_id``). Here:
  the names are well formed, none is given twice and none is its own parameter; the checks that need the spec (the
  method and the parameter exist, no extra name is a parameter of the method) are in
  ``codegen.generator.wire_alias_parts``.

A key given twice in one mapping fails too (PyYAML would silently keep the last one).
"""

from __future__ import annotations

import ast
import keyword
import re
from pathlib import Path
from typing import NamedTuple

import msgspec
import msgspec.yaml
import yaml

__all__ = [
    "ErrorDef",
    "Fallback",
    "Fill",
    "FillSource",
    "Overrides",
    "OverridesError",
    "PathFill",
    "Property",
    "Shortcut",
    "StructFill",
    "bot_calls",
    "decode",
    "fills",
    "load",
    "targets",
]

_CLASS_NAME = re.compile(r"[A-Z][A-Za-z0-9]*")
_SNAKE_NAME = re.compile(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*")
_METHOD_NAME = re.compile(r"[a-z][A-Za-z0-9]*")
_WIRE_NAME = re.compile(r"[a-z][a-z0-9_]*")
_PATH = re.compile(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)*")
_ANNOTATION = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\[[A-Za-z0-9_, |\[\]]+\])?(?: \| [A-Za-z_][A-Za-z0-9_]*)*")


class OverridesError(ValueError):
    """``overrides.yaml`` is malformed: bad YAML, a wrong key or type, or a rule of DEC-020 broken."""


class _Base(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    pass


class ErrorDef(_Base, frozen=True, kw_only=True):
    """One named error: a subclass of the base class for ``error_code`` (``400`` → ``BadRequest``, …).

    Two forms (DEC-185). A named error by hand gives ``name`` and ``description`` (and maybe ``also_descriptions``):
    the 38 named errors of DEC-020 / DEC-127 (with the 8 base classes, the 46 classes named by hand). A hint for an
    entry of the error catalogue (``spec/bot_api_errors.json``) gives ``entry``, the entry's pattern, instead of
    ``description``, and the class ``name`` the generator gives it by the rules of ``codegen.error_names`` (it says
    the name when a hint has none); written down, the name never changes (ROADMAP API rule 1). A hint for an entry the
    Bot API server sends only inside another wrapper's text gives ``inside`` instead of ``name``: no class (DEC-192).
    """

    name: str = ""
    """Class name, ``CamelCase`` (``ChatNotFound``); for an ``entry``, the name the generator gave it, kept."""
    error_code: int
    """The ``error_code`` Telegram answers with (``400``)."""
    description: str = ""
    """Lower-case text the description must contain (``chat not found``); matched case-insensitively; by hand only."""
    also_descriptions: tuple[str, ...] = ()
    """Further patterns for the same class, when Telegram words the same error another way (DEC-127); by hand only."""
    entry: str = ""
    """The pattern of a catalogue entry (``animation must be non-empty``): its class gets this hint (DEC-185)."""
    parent: str = ""
    """For an ``entry`` only: the named error whose text wraps this entry's text (``Can't parse entities: …`` around
    td's "Unclosed start tag …"): the class subclasses it and matches only inside that text (DEC-187)."""
    inside: str = ""
    """For an ``entry`` only, instead of ``name``: the catalogue wrapper whose text this wrapper's text always comes
    inside, so the outer one always wins (DEC-191) and the entry gets no class of its own; its hint goes into that
    class's docstring (DEC-192)."""
    hint: str
    """What to do about the error, one line: ends up in the class docstring and in the exception message."""


class FillSource(_Base, frozen=True, kw_only=True):
    """The mapping form of a ``fill`` value: a guarded path or a struct built from paths (see :class:`Shortcut`)."""

    path: str | None = None
    """Dotted field path of the target (``message_thread_id``)."""
    if_: str | None = msgspec.field(default=None, name="if")
    """Dotted path of a ``Boolean`` (or ``True``) field of the target; unless it is true, the parameter is ``None``."""
    struct: str | None = None
    """A Bot API type to build (``ReplyParameters``)."""
    fields: dict[str, str] | None = None
    """Field of ``struct`` (docs name) → dotted field path of the target (``{message_id: message_id}``)."""


class Fallback(_Base, frozen=True, kw_only=True):
    """What a shortcut calls instead when its method fails with one of ``errors`` and the call passed
    ``fallback="send"`` (DEC-086)."""

    method: str
    """The Bot API method called instead, as named in the docs (``sendMessage``)."""
    errors: tuple[str, ...]
    """Named errors of the ``errors`` section that trigger it (``MessageToEditNotFound``)."""
    fill: dict[str, str | FillSource]
    """Parameter of ``method`` (docs name) → source in the object, as :attr:`Shortcut.fill`."""
    carry: tuple[str, ...]
    """Parameters of the shortcut (docs names) passed on to ``method`` under the same name (``text``). Every other
    parameter the shortcut offers must be left out when the fallback is asked for (a ``ValueError`` otherwise), so
    nothing given is silently dropped."""


class Shortcut(_Base, frozen=True, kw_only=True):
    """A bot method that takes a decoded object and calls one Bot API method (DEC-034, DEC-035).

    ``fill`` maps a parameter of ``method`` (docs name) to where its value comes from in the object; a value is
    one of: a dotted field path (``chat.id``; ``None`` when an optional field on the way is ``None``), a guarded path
    (``{path: message_thread_id, if: is_topic_message}``) or a struct built from paths
    (``{struct: ReplyParameters, fields: {message_id: message_id}}``). ``omit`` lists optional parameters the
    shortcut does not offer (never sent). Every other parameter of the method is a parameter of the shortcut, in the
    method's order and with its default (ROADMAP "API rules" 2).
    """

    name: str
    """The bot method name, snake_case (``reply_to``)."""
    method: str
    """The Bot API method as named in the docs (``sendMessage``)."""
    target: str | tuple[str, ...]
    """The type of the object, or a list of types it may be (``[Message, InaccessibleMessage]``)."""
    fill: dict[str, str | FillSource]
    """Parameter of ``method`` (docs name) → source in the object."""
    omit: tuple[str, ...] = ()
    """Optional parameters of ``method`` (docs names) the shortcut does not offer, because they contradict what the
    object is (``inline_message_id`` when the object is a chat message, DEC-038); they are never sent."""
    doc: str
    """What the shortcut does, one line: the first line of its docstring."""
    ignore: tuple[str, ...] = ()
    """Named errors of the ``errors`` section the shortcut treats as success when the bot's ``safe_edits`` is on
    (``MessageNotModified``, DEC-086): it returns the object, or ``True`` for a target type the method does not
    return."""
    fallback: Fallback | None = None
    """A method called instead on some errors, when the call passes ``fallback="send"`` (DEC-086)."""


class Property(_Base, frozen=True, kw_only=True):
    """A read-only property of a generated type, computed from the object's own fields (DEC-034, DEC-090, DEC-110).

    The generated property returns ``_properties.<name>(self)``: the logic is hand-written and tested in
    ``tgforge._properties``, the generated code only attaches it, so nothing generated is edited by hand.
    """

    type: str
    """The Bot API type that gets the property (``Message``)."""
    name: str
    """The property name, snake_case; also the name of the function in ``tgforge._properties`` (``start_payload``)."""
    returns: str
    """The return annotation (``str | None``)."""
    doc: str
    """What the property is, one line: its docstring."""


class Overrides(_Base, frozen=True, kw_only=True):
    """The whole file. Every section is optional."""

    errors: tuple[ErrorDef, ...] = ()
    shortcuts: tuple[Shortcut, ...] = ()
    properties: tuple[Property, ...] = ()
    examples: dict[str, str] = msgspec.field(default_factory=dict)
    """Method or shortcut name (``send_message``, ``reply_to``) → its hand-written example, sync (DEC-129)."""
    positional: dict[str, tuple[str, ...]] = msgspec.field(default_factory=dict)
    """Bot API method (docs name, ``sendLocation``) → its positional parameters in order (docs names), replacing the
    rule's result (DEC-161)."""
    wire_aliases: dict[str, dict[str, tuple[str, ...]]] = msgspec.field(default_factory=dict)
    """Bot API method (docs name, ``repostStory``) → parameter (docs name) → further wire names it is also sent under,
    with the same value (DEC-190)."""


class PathFill(NamedTuple):
    """A parameter read from a field path of the object, ``None`` unless the ``guard`` field is true (if given)."""

    path: tuple[str, ...]
    """Field names (docs names) from the object to the value: ``("chat", "id")``."""
    guard: tuple[str, ...] | None = None
    """Path of a boolean field that must be true for the value to be sent."""


class StructFill(NamedTuple):
    """A parameter built as a Bot API struct whose fields are read from field paths of the object."""

    struct: str
    fields: tuple[tuple[str, tuple[str, ...]], ...]
    """``(field of the struct, path in the object)`` pairs, in file order."""


Fill = PathFill | StructFill


def targets(shortcut: Shortcut) -> tuple[str, ...]:
    """The target types of ``shortcut`` as a tuple (a single type is a tuple of one)."""
    return (shortcut.target,) if isinstance(shortcut.target, str) else shortcut.target


def _path(text: str) -> tuple[str, ...]:
    return tuple(text.split("."))


def fills(shortcut: Shortcut | Fallback) -> list[tuple[str, Fill]]:
    """``(parameter, source)`` pairs of a validated ``shortcut`` (or its ``fallback``), in file order."""
    result: list[tuple[str, Fill]] = []
    for param, source in shortcut.fill.items():
        if isinstance(source, str):
            result.append((param, PathFill(_path(source))))
        elif source.struct is not None and source.fields is not None:
            fields = tuple((name, _path(path)) for name, path in source.fields.items())
            result.append((param, StructFill(source.struct, fields)))
        elif source.path is not None:
            result.append((param, PathFill(_path(source.path), None if source.if_ is None else _path(source.if_))))
        else:  # pragma: no cover - _check_shortcuts rejects it
            raise OverridesError(f"fill.{param}: no source")
    return result


def _check_errors(errors: tuple[ErrorDef, ...]) -> None:
    names: set[str] = set()
    patterns: set[tuple[int, str]] = set()
    entries: set[tuple[int, str]] = set()
    for index, error in enumerate(errors):
        where = f"errors[{index}] ({error.name or error.entry})"
        if error.entry and (error.description or error.also_descriptions):
            raise OverridesError(f"{where}: give either entry or description, not both")
        if error.parent and not error.entry:
            raise OverridesError(f"{where}: parent is given with entry only (DEC-187)")
        if error.inside and (not error.entry or error.name or error.parent):
            raise OverridesError(f"{where}: inside is given with entry only, without name or parent (DEC-192)")
        if not 100 <= error.error_code <= 599:
            raise OverridesError(f"{where}: error_code must be an HTTP status code, got {error.error_code}")
        if error.entry:
            if not _lower_text(error.entry):
                raise OverridesError(f"{where}: entry must be non-empty lower-case text with single spaces")
            if (error.error_code, error.entry) in entries:
                raise OverridesError(f"{where}: entry {error.entry!r} given twice for error_code {error.error_code}")
            entries.add((error.error_code, error.entry))
        if (error.name or not error.entry) and not error.inside:
            if not _CLASS_NAME.fullmatch(error.name):
                raise OverridesError(f"{where}: name must be a CamelCase class name")
            if error.name in names:
                raise OverridesError(f"{where}: duplicate name")
            names.add(error.name)
        if not error.entry:
            for pattern in (error.description, *error.also_descriptions):
                if not _lower_text(pattern):
                    raise OverridesError(f"{where}: description must be non-empty lower-case text with single spaces")
                if (error.error_code, pattern) in patterns:
                    raise OverridesError(
                        f"{where}: duplicate description {pattern!r} for error_code {error.error_code}"
                    )
                patterns.add((error.error_code, pattern))
        if not _one_line(error.hint):
            raise OverridesError(f"{where}: hint must be non-empty text on one line with single spaces")


def _lower_text(text: str) -> bool:
    return bool(text) and text == " ".join(text.split()) and text == text.lower()


def _one_line(text: str) -> bool:
    return bool(text) and text == " ".join(text.split())


def _check_path(where: str, text: str) -> None:
    if not _PATH.fullmatch(text):
        raise OverridesError(f"{where}: {text!r} is not a dotted path of snake_case field names")


def _check_source(where: str, source: str | FillSource) -> None:
    if isinstance(source, str):
        _check_path(where, source)
        return
    if source.struct is not None or source.fields is not None:
        if source.path is not None or source.if_ is not None:
            raise OverridesError(f"{where}: give either path (with an optional if) or struct with fields, not both")
        if source.struct is None or not _CLASS_NAME.fullmatch(source.struct):
            raise OverridesError(f"{where}: struct must be a Bot API type name")
        if not source.fields:
            raise OverridesError(f"{where}: fields must map at least one field of {source.struct}")
        for name, path in source.fields.items():
            if not _WIRE_NAME.fullmatch(name):
                raise OverridesError(f"{where}.fields: {name!r} is not a field name")
            _check_path(f"{where}.fields.{name}", path)
        return
    if source.path is None:
        raise OverridesError(f"{where}: a mapping needs path (with an optional if) or struct with fields")
    _check_path(f"{where}.path", source.path)
    if source.if_ is not None:
        _check_path(f"{where}.if", source.if_)


def _check_error_names(where: str, names: tuple[str, ...], known: set[str]) -> None:
    for name in names:
        if name not in known:
            raise OverridesError(f"{where}: {name!r} is not a name of the errors section")
    if len(set(names)) != len(names):
        raise OverridesError(f"{where}: an error is listed twice")


def _check_fallback(where: str, shortcut: Shortcut, fallback: Fallback, known: set[str]) -> None:
    if not _METHOD_NAME.fullmatch(fallback.method):
        raise OverridesError(f"{where}.method: a Bot API method name as in the docs (sendMessage)")
    if not fallback.errors:
        raise OverridesError(f"{where}.errors: name at least one error")
    _check_error_names(f"{where}.errors", fallback.errors, known)
    if overlap := set(fallback.errors) & set(shortcut.ignore):
        raise OverridesError(f"{where}.errors: {sorted(overlap)} also in ignore")
    if not fallback.fill:
        raise OverridesError(f"{where}.fill: map at least one parameter")
    for param, source in fallback.fill.items():
        if not _WIRE_NAME.fullmatch(param):
            raise OverridesError(f"{where}.fill: {param!r} is not a parameter name as in the docs")
        _check_source(f"{where}.fill.{param}", source)
    for param in fallback.carry:
        if not _WIRE_NAME.fullmatch(param):
            raise OverridesError(f"{where}.carry: {param!r} is not a parameter name as in the docs")
        if param in shortcut.fill or param in shortcut.omit:
            raise OverridesError(f"{where}.carry: {param!r} is not a parameter of the shortcut (filled or omitted)")
        if param in fallback.fill:
            raise OverridesError(f"{where}.carry: {param!r} is also in fallback.fill")
    if len(set(fallback.carry)) != len(fallback.carry):
        raise OverridesError(f"{where}.carry: a parameter is listed twice")


def _check_shortcuts(shortcuts: tuple[Shortcut, ...], known: set[str]) -> None:
    names: set[str] = set()
    for index, shortcut in enumerate(shortcuts):
        where = f"shortcuts[{index}] ({shortcut.name})"
        if not _SNAKE_NAME.fullmatch(shortcut.name) or keyword.iskeyword(shortcut.name):
            raise OverridesError(f"{where}: name must be a snake_case identifier")
        if shortcut.name in names:
            raise OverridesError(f"{where}: duplicate name")
        names.add(shortcut.name)
        if not _METHOD_NAME.fullmatch(shortcut.method):
            raise OverridesError(f"{where}: method must be a Bot API method name as in the docs (sendMessage)")
        types = targets(shortcut)
        if not types:
            raise OverridesError(f"{where}: target must name at least one type")
        for name in types:
            if not _CLASS_NAME.fullmatch(name):
                raise OverridesError(f"{where}: target {name!r} is not a Bot API type name")
        if len(set(types)) != len(types):
            raise OverridesError(f"{where}: target lists a type twice")
        if not shortcut.fill:
            raise OverridesError(f"{where}: fill must map at least one parameter")
        for param, source in shortcut.fill.items():
            if not _WIRE_NAME.fullmatch(param):
                raise OverridesError(f"{where}: fill: {param!r} is not a parameter name as in the docs")
            _check_source(f"{where}: fill.{param}", source)
        for param in shortcut.omit:
            if not _WIRE_NAME.fullmatch(param):
                raise OverridesError(f"{where}: omit: {param!r} is not a parameter name as in the docs")
            if param in shortcut.fill:
                raise OverridesError(f"{where}: omit: {param!r} is also in fill")
        if len(set(shortcut.omit)) != len(shortcut.omit):
            raise OverridesError(f"{where}: omit lists a parameter twice")
        if not _one_line(shortcut.doc):
            raise OverridesError(f"{where}: doc must be non-empty text on one line with single spaces")
        _check_error_names(f"{where}: ignore", shortcut.ignore, known)
        if shortcut.fallback is not None:
            _check_fallback(f"{where}: fallback", shortcut, shortcut.fallback, known)


def _check_properties(properties: tuple[Property, ...]) -> None:
    seen: set[tuple[str, str]] = set()
    for index, item in enumerate(properties):
        where = f"properties[{index}] ({item.type}.{item.name})"
        if not _CLASS_NAME.fullmatch(item.type):
            raise OverridesError(f"{where}: type must be a Bot API type name")
        if not _SNAKE_NAME.fullmatch(item.name) or keyword.iskeyword(item.name):
            raise OverridesError(f"{where}: name must be a snake_case identifier")
        if (item.type, item.name) in seen:
            raise OverridesError(f"{where}: duplicate property")
        seen.add((item.type, item.name))
        if not _ANNOTATION.fullmatch(item.returns):
            raise OverridesError(f"{where}: returns {item.returns!r} is not a simple annotation (str | None)")
        if not _one_line(item.doc):
            raise OverridesError(f"{where}: doc must be non-empty text on one line with single spaces")


def bot_calls(tree: ast.AST) -> list[ast.Call]:
    """Every ``bot.<name>(...)`` call in ``tree``, in walk order."""
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "bot"
    ]


def _called(call: ast.Call) -> str:
    return call.func.attr if isinstance(call.func, ast.Attribute) else ""


def _check_examples(examples: dict[str, str]) -> None:
    for name, code in examples.items():
        where = f"examples.{name}"
        if not _SNAKE_NAME.fullmatch(name) or keyword.iskeyword(name):
            raise OverridesError(f"{where}: name must be a method or shortcut name in snake_case (send_message)")
        lines = code.rstrip("\n").split("\n")
        if not lines[0].strip() or lines[0][0].isspace():
            raise OverridesError(f"{where}: the code must start on its first line, unindented")
        if any(line != line.rstrip() or "\t" in line for line in lines):
            raise OverridesError(f"{where}: no tabs and no trailing spaces in the code")
        try:
            tree = ast.parse("\n".join(lines))
        except SyntaxError as error:
            raise OverridesError(f"{where}: not valid Python: {error.msg} on line {error.lineno}") from error
        if any(isinstance(node, ast.Await) for node in ast.walk(tree)):
            raise OverridesError(f"{where}: write the sync code; the generator awaits the calls for the async mixin")
        calls = bot_calls(tree)
        if any(
            isinstance(node, ast.Attribute | ast.Subscript) and any(node.value is call for call in calls)
            for node in ast.walk(tree)
        ):
            raise OverridesError(
                f"{where}: read the result of a bot call into a variable first (me = bot.get_me(); me.username): "
                "the async variant would await the attribute or item, not the call"
            )
        if name not in {_called(call) for call in calls}:
            raise OverridesError(f"{where}: the example must call bot.{name}(...)")


def _check_positional(positional: dict[str, tuple[str, ...]]) -> None:
    for method, names in positional.items():
        where = f"positional.{method}"
        if not _METHOD_NAME.fullmatch(method):
            raise OverridesError(f"{where}: a Bot API method name as in the docs (sendLocation)")
        for name in names:
            if not _WIRE_NAME.fullmatch(name):
                raise OverridesError(f"{where}: {name!r} is not a parameter name as in the docs")
        repeated = sorted({name for name in names if names.count(name) > 1})
        if repeated:
            raise OverridesError(f"{where}: {', '.join(repeated)} listed twice")


def _check_wire_aliases(wire_aliases: dict[str, dict[str, tuple[str, ...]]]) -> None:
    for method, parameters in wire_aliases.items():
        where = f"wire_aliases.{method}"
        if not _METHOD_NAME.fullmatch(method):
            raise OverridesError(f"{where}: a Bot API method name as in the docs (repostStory)")
        if not parameters:
            raise OverridesError(f"{where}: map at least one parameter")
        seen: set[str] = set()
        for parameter, names in parameters.items():
            if not _WIRE_NAME.fullmatch(parameter):
                raise OverridesError(f"{where}: {parameter!r} is not a parameter name as in the docs")
            if not names:
                raise OverridesError(f"{where}.{parameter}: give at least one further wire name")
            for name in names:
                if not _WIRE_NAME.fullmatch(name):
                    raise OverridesError(f"{where}.{parameter}: {name!r} is not a wire name")
                if name == parameter:
                    raise OverridesError(f"{where}.{parameter}: {name} is the parameter's own name")
                if name in seen:
                    raise OverridesError(f"{where}.{parameter}: {name} given twice")
                seen.add(name)


def _check_duplicate_keys(node: yaml.Node) -> None:
    if isinstance(node, yaml.MappingNode):
        seen: set[object] = set()
        for key, value in node.value:
            if isinstance(key, yaml.ScalarNode):
                if key.value in seen:
                    line = key.start_mark.line + 1
                    raise OverridesError(f"duplicate key {key.value!r} on line {line}")
                seen.add(key.value)
            _check_duplicate_keys(value)
    elif isinstance(node, yaml.SequenceNode):
        for item in node.value:
            _check_duplicate_keys(item)


def decode(data: bytes | str) -> Overrides:
    """Decode and validate ``overrides.yaml`` content; any problem raises :class:`OverridesError`."""
    try:
        overrides = msgspec.yaml.decode(data, type=Overrides)
    except (msgspec.DecodeError, msgspec.ValidationError) as error:
        raise OverridesError(str(error)) from error
    root = yaml.compose(data, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    if root is not None:
        _check_duplicate_keys(root)
    _check_errors(overrides.errors)
    _check_shortcuts(overrides.shortcuts, {error.name for error in overrides.errors if error.name and not error.entry})
    _check_properties(overrides.properties)
    _check_examples(overrides.examples)
    _check_positional(overrides.positional)
    _check_wire_aliases(overrides.wire_aliases)
    return overrides


def load(path: Path) -> Overrides:
    """Read and :func:`decode` an ``overrides.yaml`` file."""
    return decode(path.read_bytes())
