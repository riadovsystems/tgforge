"""The ``Example::`` of every method and shortcut (DEC-119, DEC-128, DEC-129): the value rules, the generation
errors, the formatting, the hand-written examples of ``overrides.yaml``, and every example run against ``MockBot`` /
``AsyncMockBot``: a generated one making exactly its own call, a hand-written one its own call among any others."""

from __future__ import annotations

import asyncio
import re
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Any

import msgspec
import pytest
from codegen.generator import (
    EXAMPLE_FILE_ID,
    EXAMPLE_INDENT,
    LINE_LENGTH,
    ExampleCode,
    ExampleContext,
    GenerationError,
    example_call,
    example_context,
    example_parameters,
    example_value,
    python_name,
    render,
    snake_case,
    written_example,
)
from codegen.overrides import Overrides
from codegen.overrides import load as load_overrides
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeDef, TypeName, TypeRef, decode
from conftest import split_example

import tgforge.types
from tgforge import InputFile
from tgforge._generated.methods import AsyncMethods, Methods
from tgforge.testing import AsyncMockBot, MockBot

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())
OVERRIDES = load_overrides(ROOT / "spec" / "overrides.yaml")
STRING = Primitive(name="String")
INTEGER = Primitive(name="Integer")
BOOLEAN = Primitive(name="Boolean")


def _field(name: str, ref: TypeRef, *, required: bool = True, values: tuple[str, ...] = (), text: str = "") -> Field:
    return Field(name=name, type=ref, required=required, description=text, values=values)


TYPES = (
    TypeDef(name="Point", description="", fields=(_field("x", INTEGER), _field("label", STRING, required=False))),
    TypeDef(name="Author", description="", fields=(_field("from", TypeName(name="Point")),)),
    TypeDef(name="Shape", description="", members=("Circle", "Square"), discriminator="kind"),
    TypeDef(name="Circle", description="", fields=(_field("kind", STRING, values=("circle",)), _field("r", INTEGER))),
    TypeDef(name="Square", description="", fields=(_field("kind", STRING, values=("square",)), _field("a", INTEGER))),
    TypeDef(name="Media", description="", fields=(_field("media", STRING),)),
    TypeDef(name="Node", description="", fields=(_field("next", TypeName(name="Node")),)),
    TypeDef(name="Ring", description="", fields=(_field("nodes", ArrayOf(item=TypeName(name="Link"))),)),
    TypeDef(name="Link", description="", fields=(_field("ring", TypeName(name="Ring")),)),
)
CONTEXT = ExampleContext(
    {typedef.name: typedef for typedef in TYPES},
    {"Circle": ("kind", "circle"), "Square": ("kind", "square")},
    {("Media", "media")},
)
FILE = f'"{EXAMPLE_FILE_ID}"'

VALUES: list[tuple[str, TypeRef, tuple[str, ...], str]] = [
    # names first (DEC-119), where the type takes the value
    ("chat_id", OneOf(options=(INTEGER, STRING)), (), "123456789"),
    ("from_chat_id", INTEGER, (), "123456789"),
    ("user_id", INTEGER, (), "987654321"),
    ("message_id", INTEGER, (), "42"),
    ("message_ids", ArrayOf(item=INTEGER), (), "[42, 43]"),
    ("text", STRING, (), '"Hello"'),
    ("caption", STRING, (), '"Hello"'),
    ("url", STRING, (), '"https://example.com"'),
    ("action", STRING, (), '"typing"'),
    ("currency", STRING, (), '"XTR"'),
    ("photo_url", STRING, (), '"https://example.com"'),
    ("callback_query_id", STRING, (), '"4382bfdwdsb323b2d9"'),
    ("inline_query_id", STRING, (), '"4382bfdwdsb323b2d9"'),
    # a name rule whose type does not fit falls back to the type rules
    ("chat_id", STRING, (), '"example"'),
    ("text", TypeName(name="Point"), (), "Point(x=1)"),
    # then types
    ("photo", OneOf(options=(TypeName(name="InputFile"), STRING)), (), FILE),
    ("sticker", TypeName(name="InputFile"), (), 'InputFile(b"example")'),
    ("count", INTEGER, (), "1"),
    ("latitude", Primitive(name="Float"), (), "1.0"),
    ("ok", BOOLEAN, (), "True"),
    ("pinned", Primitive(name="True"), (), "True"),
    ("title", STRING, (), '"example"'),
    ("format", STRING, ("static", "animated"), '"static"'),
    ("allowed", ArrayOf(item=STRING), ("message", "edited_message"), '["message"]'),
    ("ids", ArrayOf(item=INTEGER), (), "[1]"),
    ("rows", ArrayOf(item=ArrayOf(item=TypeName(name="Point"))), (), "[[Point(x=1)]]"),
    ("point", TypeName(name="Point"), (), "Point(x=1)"),
    ("author", TypeName(name="Author"), (), "Author(from_user=Point(x=1))"),
    ("shape", TypeName(name="Shape"), (), "Circle(r=1)"),
    ("either", OneOf(options=(TypeName(name="Square"), INTEGER)), (), "Square(a=1)"),
    ("media", TypeName(name="Media"), (), f"Media(media={FILE})"),
]


@pytest.mark.parametrize(("name", "ref", "values", "expected"), VALUES)
def test_value_rules(name: str, ref: TypeRef, values: tuple[str, ...], expected: str) -> None:
    assert example_value(ref, name, CONTEXT, where="m.p", values=values) == expected


@pytest.mark.parametrize(
    ("ref", "message"),
    [
        (TypeName(name="Mystery"), "sendThing.thing: no example rule for type Mystery"),
        (ArrayOf(item=TypeName(name="Mystery")), "sendThing.thing: no example rule for type Mystery"),
        (TypeName(name="Node"), "sendThing.thing: example struct Node needs itself (Node -> Node)"),
        (TypeName(name="Ring"), "sendThing.thing: example struct Ring needs itself (Ring -> Link -> Ring)"),
    ],
)
def test_uncovered_values_fail(ref: TypeRef, message: str) -> None:
    with pytest.raises(GenerationError) as caught:
        example_value(ref, "thing", CONTEXT, where="sendThing.thing")
    assert str(caught.value) == message


def _spec_with(method: Method, *types: TypeDef) -> Spec:
    return Spec(version="1.0", release_date=SPEC.release_date, types=types, methods=(method,))


def test_an_uncovered_parameter_fails_generation() -> None:
    node = TypeDef(name="Node", description="", fields=(_field("next", TypeName(name="Node")),))
    method = Method(
        name="sendNode",
        description="Returns True on success.",
        parameters=(_field("node", TypeName(name="Node")),),
        returns=Primitive(name="True"),
    )
    with pytest.raises(GenerationError, match=r"sendNode\.node: example struct Node needs itself"):
        render(_spec_with(method, node), Overrides())


def _names(parameters: list[tuple[str, Field]]) -> list[str]:
    return [name for name, _ in example_parameters(parameters)]


def test_parameters_required_ones_and_the_conditionally_required() -> None:
    def optional(name: str, text: str = "", ref: TypeRef = INTEGER) -> tuple[str, Field]:
        return name, _field(name, ref, required=False, text=text)

    required = ("text", _field("text", STRING))
    assert _names([required, optional("parse_mode")]) == ["text"]
    unless = "Unique identifier; required unless the message is sent as an ephemeral reply to a callback query"
    assert _names([required, optional("chat_id", unless)]) == ["text", "chat_id"]
    direct = "Identifier of the topic; required if the message is sent to a direct messages chat"
    assert _names([optional("direct_messages_topic_id", direct)]) == []
    edit = [
        optional("chat_id", "Required if inline_message_id is not specified. Unique identifier"),
        optional("message_id", "Required if inline_message_id is not specified. Identifier"),
        optional("inline_message_id", "Required if chat_id and message_id are not specified. Identifier"),
        optional("text", "New text; required if rich_message isn't specified", STRING),
        optional("rich_message", "New rich message; required if text isn't specified", STRING),
    ]
    assert _names(edit) == ["chat_id", "message_id", "text"]
    shipping = [
        ("ok", _field("ok", BOOLEAN)),
        optional("shipping_options", "Required if ok is True. A JSON-serialized array"),
        optional("error_message", "Required if ok is False. Error message"),
    ]
    assert _names(shipping) == ["ok", "shipping_options"]
    assert _names([optional("price", "Required if paid is True."), ("paid", _field("paid", STRING))]) == ["paid"]
    business = "Required if business_connection_id is specified. Identifier of the message"
    assert _names([optional("message_id", business)]) == []


WIDTH = LINE_LENGTH - EXAMPLE_INDENT


def test_call_on_one_line_and_awaited() -> None:
    assert example_call("send_message", ['text="Hello"', "chat_id=123456789"], sync=True) == [
        'bot.send_message(text="Hello", chat_id=123456789)'
    ]
    assert example_call("get_me", [], sync=False) == ["await bot.get_me()"]


def test_call_wrapped_as_ruff_does() -> None:
    long = "x" * 60
    arguments: list[ExampleCode | str] = [f'a="{long}"', f'b="{long[:33]}"']
    assert example_call("f", arguments, sync=True) == ["bot.f(", f'    a="{long}", b="{long[:33]}"', ")"]
    arguments = [f'a="{long}"', f'b="{long}"']
    assert example_call("f", arguments, sync=True) == ["bot.f(", f'    a="{long}",', f'    b="{long}",', ")"]
    # a lone item that does not fit is wrapped itself, without a trailing comma
    inner = ExampleCode("Point(", (f'x="{long}"', f'y="{long[:25]}"'), ")")
    listed = ExampleCode("points=[", (inner,), "]")
    assert example_call("f", ["a=1", listed], sync=True) == [
        "bot.f(",
        "    a=1,",
        "    points=[",
        "        Point(",
        f'            x="{long}", y="{long[:25]}"',
        "        )",
        "    ],",
        ")",
    ]
    assert all(len(line) <= WIDTH for line in example_call("f", ["a=1", listed], sync=False))


def test_a_value_too_long_for_any_wrapping_fails() -> None:
    with pytest.raises(GenerationError, match="f: example line too long"):
        example_call("f", [f'a="{"x" * WIDTH}"'], sync=True)


# --- the generated examples --------------------------------------------------------------------------------------

SHORTCUT_METHODS = {shortcut.name: python_name(shortcut.method) for shortcut in OVERRIDES.shortcuts}
SHORTCUT_OBJECTS = {
    shortcut.name: shortcut.target if isinstance(shortcut.target, str) else shortcut.target[0]
    for shortcut in OVERRIDES.shortcuts
}
METHODS = {python_name(method.name): method for method in SPEC.methods}
WRITTEN = set(OVERRIDES.examples)
# The handler payloads a hand-written example may use as if written inside a handler (DEC-129).
PAYLOADS = ("Message", "CallbackQuery", "InlineQuery")
# The common methods and shortcuts DEC-119 gives a hand-written example (the list may grow).
COMMON = {
    "send_message",
    "send_photo",
    "send_document",
    "send_media_group",
    "edit_message_text",
    "delete_message",
    "answer_callback_query",
    "get_chat_member",
    "set_my_commands",
    "ban_chat_member",
    "reply_to",
    "answer_to",
    "edit_text",
    "delete",
    "answer_callback",
    "answer_inline",
    "copy",
    "forward",
}
BY_NAME = {typedef.name: typedef for typedef in SPEC.types}
MEMBERS = [name for name in vars(Methods) if not name.startswith("_")]


def test_every_method_and_shortcut_has_an_example() -> None:
    assert sorted(MEMBERS) == sorted([*METHODS, *SHORTCUT_METHODS])
    assert set(MEMBERS) == WRITTEN  # every one hand-written (DEC-198)
    for name in MEMBERS:
        for mixin in (Methods, AsyncMethods):
            _, code = split_example(getattr(mixin, name).__doc__)
            assert code, f"{mixin.__name__}.{name}"


def smallest(ref: TypeRef, stack: tuple[str, ...] = ()) -> Any:
    """The smallest valid JSON value of a spec type: required fields only, the first member or option, ``[]``."""
    if isinstance(ref, Primitive):
        return {"Integer": 1, "Float": 1.0, "String": "example", "Boolean": True, "True": True}[ref.name]
    if isinstance(ref, ArrayOf):
        return []
    if isinstance(ref, OneOf):
        return smallest(ref.options[0], stack)
    typedef = BY_NAME[ref.name]
    assert ref.name not in stack, stack
    if typedef.members:
        return smallest(TypeName(name=typedef.members[0]), (*stack, ref.name))
    return {
        item.name: item.values[0] if item.values else smallest(item.type, (*stack, ref.name))
        for item in typedef.fields
        if item.required
    }


def _payload(target: str) -> Any:
    value = smallest(TypeName(name=target))
    return msgspec.convert(value, getattr(tgforge.types, target), dec_hook=tgforge.types.dec_hook)


INPUT_FILE_PATH = re.compile(r'InputFile\("([^"]+)"\)')


def _prepared(bot: MockBot | AsyncMockBot, name: str, code: str, directory: Path) -> dict[str, Any]:
    """Set the answer of the method ``name`` calls and build the namespace its example runs in; the files an example
    uploads by path (``InputFile("photo.jpg")``) are created in ``directory``, the working directory of the test."""
    method = METHODS[SHORTCUT_METHODS.get(name, name)]
    bot.set_answer(python_name(method.name), smallest(method.returns))
    namespace: dict[str, Any] = {name: getattr(tgforge.types, name) for name in tgforge.types.__all__}
    namespace |= {"bot": bot, "InputFile": InputFile}
    targets = {SHORTCUT_OBJECTS[name]} if name in SHORTCUT_OBJECTS else set[str]()
    if name in WRITTEN:
        targets.update(PAYLOADS)
    namespace |= {snake_case(target): _payload(target) for target in targets}
    for path in INPUT_FILE_PATH.findall(code):
        (directory / path).write_bytes(b"example")
    return namespace


def _check_calls(bot: MockBot | AsyncMockBot, name: str) -> None:
    made = [call.method for call in bot.calls]
    if name in WRITTEN:
        assert SHORTCUT_METHODS.get(name, name) in made, made
    else:
        assert made == [SHORTCUT_METHODS.get(name, name)]


@pytest.mark.parametrize("name", MEMBERS)
def test_example_runs_on_mock_bot(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    bot = MockBot()
    _, code = split_example(getattr(Methods, name).__doc__)
    namespace = _prepared(bot, name, code, tmp_path)
    exec(code, namespace)  # noqa: S102 - example code of the generated docstrings
    _check_calls(bot, name)


@pytest.mark.parametrize("name", MEMBERS)
def test_example_runs_on_async_mock_bot(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    bot = AsyncMockBot()
    _, code = split_example(getattr(AsyncMethods, name).__doc__)
    namespace = _prepared(bot, name, code, tmp_path)
    exec(f"async def _example():\n{textwrap.indent(code, '    ')}", namespace)  # noqa: S102 - example code
    asyncio.run(namespace["_example"]())
    _check_calls(bot, name)


def test_the_common_methods_have_hand_written_examples() -> None:
    assert COMMON <= WRITTEN
    for name in WRITTEN:
        for mixin in (Methods, AsyncMethods):
            _, code = split_example(getattr(mixin, name).__doc__)
            written = OVERRIDES.examples[name].rstrip("\n")
            assert code == "\n".join(written_example(name, written, sync=mixin is Methods)), name


def test_send_media_group_example_sends_two_to_ten_items(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The generated call is not valid as is (a one-item album, DEC-128); the hand-written one is."""
    monkeypatch.chdir(tmp_path)
    bot = MockBot()
    _, code = split_example(Methods.send_media_group.__doc__)
    exec(code, _prepared(bot, "send_media_group", code, tmp_path))  # noqa: S102 - example code
    (call,) = bot.calls
    assert 2 <= len(call.params["media"]) <= 10


def test_written_example_awaits_only_the_bot_calls() -> None:
    code = 'from tgforge.utils import keyboards\n\nsent = bot.f(x=keyboards.button("A", data="a"))\nbot.g(bot.h(), y=1)'
    assert written_example("f", code, sync=True) == code.split("\n")
    assert written_example("f", code, sync=False) == [
        "from tgforge.utils import keyboards",
        "",
        'sent = await bot.f(x=keyboards.button("A", data="a"))',
        "await bot.g(await bot.h(), y=1)",
    ]
    assert written_example("f", 'bot.f(text="Привіт")', sync=False) == ['await bot.f(text="Привіт")']


def test_written_example_too_long_fails() -> None:
    line = f'bot.f(text="{"x" * (WIDTH - 15)}")'
    assert written_example("f", line, sync=True) == [line]
    with pytest.raises(GenerationError, match=r"examples\.f: example line too long \(async\)"):
        written_example("f", line, sync=False)


def test_unknown_example_name_fails_generation() -> None:
    method = Method(name="sendNode", description="Returns True on success.", parameters=(), returns=BOOLEAN)
    with pytest.raises(GenerationError, match=r"examples\.send_nothing: not a Bot API method or a shortcut"):
        render(_spec_with(method), Overrides(examples={"send_nothing": "bot.send_nothing()"}))
    files = render(_spec_with(method), Overrides(examples={"send_node": "bot.send_node()  # written"}))
    assert b"bot.send_node()  # written" in files["methods.py"]
    assert b"await bot.send_node()  # written" in files["methods.py"]


def test_a_method_without_a_written_example_fails_complete_generation() -> None:
    """``complete`` (the CLI's, so ``python -m codegen``'s) fails naming each method and shortcut without a
    hand-written example, the generated call its draft in the YAML of ``examples:`` (DEC-198); without ``complete``
    the generated example stands in."""
    node = Method(name="sendNode", description="Returns True on success.", parameters=(), returns=BOOLEAN)
    chat = _field("chat_id", INTEGER)
    ping = Method(name="pingChat", description="Returns True on success.", parameters=(chat,), returns=BOOLEAN)
    spec = Spec(version="1.0", release_date=SPEC.release_date, types=(), methods=(node, ping))
    overrides = Overrides(examples={"send_node": "bot.send_node()"})
    with pytest.raises(GenerationError) as caught:
        render(spec, overrides, complete=True)
    assert str(caught.value) == (
        "examples: 1 method or shortcut without a hand-written example: every one needs one under examples: of "
        "spec/overrides.yaml (DEC-119, DEC-198); a draft of each from its required parameters, to make realistic "
        "(DEC-129):\n  ping_chat: |\n    bot.ping_chat(123456789)"
    )
    assert b"bot.ping_chat(123456789)" in render(spec, overrides)["methods.py"]
    written = Overrides(examples={"send_node": "bot.send_node()", "ping_chat": "bot.ping_chat(-1001234567890)"})
    assert b"bot.ping_chat(-1001234567890)" in render(spec, written, complete=True)["methods.py"]
    with pytest.raises(GenerationError, match=r"^examples: 2 methods or shortcuts without .*\n  send_node: \|\n"):
        render(spec, Overrides(), complete=True)


def test_examples_are_ruff_format_clean(tmp_path: Path) -> None:
    """Each example is what ruff's formatter writes at the example's width (``docstring-code-line-length =
    "dynamic"``), sync and async."""
    codes = [split_example(getattr(mixin, name).__doc__)[1] for mixin in (Methods, AsyncMethods) for name in MEMBERS]
    path = tmp_path / "examples.py"
    path.write_text("\n".join(codes) + "\n", encoding="utf-8", newline="\n")
    command = [sys.executable, "-m", "ruff", "format", "--diff", "--isolated", f"--line-length={WIDTH}", str(path)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)  # noqa: S603 - fixed arguments
    assert result.returncode == 0, result.stdout + result.stderr


def test_context_reads_the_spec() -> None:
    context = example_context(SPEC)
    assert ("InputMediaPhoto", "media") in context.attach
    assert context.tags["ChatMemberOwner"] == ("status", "creator")
