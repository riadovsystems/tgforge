"""Tests for the generator skeleton: naming, annotation mapping, docs links, source snippets and the CLI."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

import pytest
from codegen.generator import (
    HEADER,
    LINE_LENGTH,
    GenerationError,
    annotation,
    docs_url,
    docstring,
    main,
    python_name,
    python_names,
    render,
    snake_case,
    string_literal,
)
from codegen.overrides import load as load_overrides
from codegen.spec import ArrayOf, Field, OneOf, Primitive, TypeName, TypeRef, decode

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec" / "bot_api.json"
FIXTURE = ROOT / "tests" / "fixtures" / "bot_api.html"


def _p(name: str) -> TypeRef:
    return Primitive(name=name)  # type: ignore[arg-type]


def _t(name: str) -> TypeRef:
    return TypeName(name=name)


SNAKE: list[tuple[str, str]] = [
    ("getMe", "get_me"),
    ("sendMessage", "send_message"),
    ("setMyDefaultAdministratorRights", "set_my_default_administrator_rights"),
    ("answerWebAppQuery", "answer_web_app_query"),
    ("chat_id", "chat_id"),
    ("from", "from"),
    ("Message", "message"),
    ("InlineQueryResultMpeg4Gif", "inline_query_result_mpeg4_gif"),
    ("mpeg4_url", "mpeg4_url"),
    ("getHTTPInfo", "get_http_info"),
    ("sendURL", "send_url"),
]


@pytest.mark.parametrize(("wire", "expected"), SNAKE)
def test_snake_case(wire: str, expected: str) -> None:
    assert snake_case(wire) == expected


PYTHON_NAMES: list[tuple[str, str]] = [
    ("from", "from_user"),
    ("sendMessage", "send_message"),
    ("chat_id", "chat_id"),
    ("type", "type"),
    ("match", "match"),
    ("id", "id"),
    ("hash", "hash"),
    ("format", "format"),
    ("class", "class_"),
    ("import", "import_"),
    ("async", "async_"),
    ("None", "none"),
]


@pytest.mark.parametrize(("wire", "expected"), PYTHON_NAMES)
def test_python_name(wire: str, expected: str) -> None:
    assert python_name(wire) == expected
    assert expected.isidentifier()


@pytest.mark.parametrize("bad", ["", "1abc", "send-message", "chat id", "_private", "Ünicode"])
def test_bad_names_raise(bad: str) -> None:
    with pytest.raises(GenerationError):
        snake_case(bad)
    with pytest.raises(GenerationError):
        docs_url(bad)


def _field(name: str) -> Field:
    return Field(name=name, type=_p("String"), required=True, description="")


def test_python_names_keep_wire_names() -> None:
    assert python_names([_field("message_id"), _field("from"), _field("chat")], "Message") == [
        ("message_id", "message_id"),
        ("from_user", "from"),
        ("chat", "chat"),
    ]


def test_python_names_reject_clashes() -> None:
    with pytest.raises(GenerationError, match="Message: fields 'from' and 'from_user'"):
        python_names([_field("from"), _field("from_user")], "Message")


def test_every_spec_name_maps_without_clashes() -> None:
    spec = decode(SPEC.read_bytes())
    for type_def in spec.types:
        for name, _ in python_names(type_def.fields, type_def.name):
            assert name.isidentifier()
    methods = [python_name(method.name) for method in spec.methods]
    assert len(set(methods)) == len(methods)
    for method in spec.methods:
        python_names(method.parameters, method.name)


ANNOTATIONS: list[tuple[TypeRef, str]] = [
    (_p("Integer"), "int"),
    (_p("Float"), "float"),
    (_p("String"), "str"),
    (_p("Boolean"), "bool"),
    (_p("True"), "Literal[True]"),
    (_t("Message"), "Message"),
    (_t("InputFile"), "InputFile"),
    (ArrayOf(item=_t("PhotoSize")), "list[PhotoSize]"),
    (ArrayOf(item=ArrayOf(item=_t("PhotoSize"))), "list[list[PhotoSize]]"),
    (OneOf(options=(_p("Integer"), _p("String"))), "int | str"),
    (OneOf(options=(_t("InputFile"), _p("String"))), "InputFile | str"),
    (OneOf(options=(_t("Message"), _p("True"))), "Message | Literal[True]"),
    (OneOf(options=(_p("Integer"), ArrayOf(item=_p("String")))), "int | list[str]"),
    (ArrayOf(item=OneOf(options=(_t("InputMediaPhoto"), _t("Sticker")))), "list[InputMediaPhoto | Sticker]"),
    (OneOf(options=(_p("Integer"), _p("Integer"))), "int"),
]


@pytest.mark.parametrize(("ref", "expected"), ANNOTATIONS)
def test_annotation(ref: TypeRef, expected: str) -> None:
    assert annotation(ref) == expected


PREFIXED: list[tuple[TypeRef, str]] = [
    (_t("Message"), "types.Message"),
    (_t("InputFile"), "InputFile"),
    (_p("String"), "str"),
    (OneOf(options=(_t("Message"), _p("True"))), "types.Message | Literal[True]"),
    (ArrayOf(item=OneOf(options=(_t("InputFile"), _t("Sticker")))), "list[InputFile | types.Sticker]"),
]


@pytest.mark.parametrize(("ref", "expected"), PREFIXED)
def test_annotation_with_types_prefix(ref: TypeRef, expected: str) -> None:
    assert annotation(ref, types_prefix="types.") == expected


def test_every_spec_type_ref_has_an_annotation() -> None:
    spec = decode(SPEC.read_bytes())
    refs = [f.type for t in spec.types for f in t.fields]
    refs += [p.type for m in spec.methods for p in m.parameters] + [m.returns for m in spec.methods]
    for ref in refs:
        text = annotation(ref)
        assert ast.parse(text, mode="eval")


@pytest.mark.parametrize(
    ("name", "url"),
    [
        ("sendMessage", "https://core.telegram.org/bots/api#sendmessage"),
        ("Message", "https://core.telegram.org/bots/api#message"),
        ("InlineQueryResultMpeg4Gif", "https://core.telegram.org/bots/api#inlinequeryresultmpeg4gif"),
    ],
)
def test_docs_url(name: str, url: str) -> None:
    assert docs_url(name) == url


def test_every_docs_anchor_exists_in_the_fixture() -> None:
    page = FIXTURE.read_text(encoding="utf-8")
    spec = decode(SPEC.read_bytes())
    for name in [t.name for t in spec.types] + [m.name for m in spec.methods]:
        anchor = docs_url(name).split("#", 1)[1]
        assert f'name="{anchor}"' in page, name


STRINGS: list[tuple[str, str]] = [
    ("10.5", '"10.5"'),
    ("it's", '"it\'s"'),
    ('say "hi"', "'say \"hi\"'"),
    ("a \"b\" 'c'", '"a \\"b\\" \'c\'"'),
    ("back\\slash", '"back\\\\slash"'),
    ("line\nbreak\ttab", '"line\\nbreak\\ttab"'),
    ("“curly” ü", '"“curly” ü"'),
]


@pytest.mark.parametrize(("value", "expected"), STRINGS)
def test_string_literal(value: str, expected: str) -> None:
    assert string_literal(value) == expected
    assert ast.literal_eval(expected) == value


def test_docstring_one_line() -> None:
    assert docstring("Use this method to get basic information about the bot.") == (
        '"""Use this method to get basic information about the bot."""\n'
    )
    assert docstring("Short.", indent=4) == '    """Short."""\n'


def test_docstring_wraps_and_keeps_paragraphs() -> None:
    text = ("word " * 40).strip() + "\n\n- item " + ("x " * 70).strip() + "\nSee https://example.com/" + "a" * 130
    result = docstring(text, indent=4)
    lines = result.splitlines()
    assert lines[0].startswith('    """word')
    assert lines[-1] == '    """'
    assert "" in lines
    assert any(line.startswith("      x") for line in lines)  # hanging indent of a list item
    assert any(line.strip() == "https://example.com/" + "a" * 130 for line in lines)  # URLs are never broken
    assert all(len(line) <= LINE_LENGTH for line in lines if "https" not in line)


def test_docstring_escapes() -> None:
    for text in ['Ends with "quote"', 'Has """ inside', "Back\\slash", 'Ends with """']:
        source = "def f():\n" + docstring(text, indent=4) + "    pass\n"
        tree = ast.parse(source)
        assert ast.get_docstring(tree.body[0]) == text  # type: ignore[arg-type]


def _ruff(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # noqa: S603 - fixed arguments, local ruff
        [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml")],
        capture_output=True,
        text=True,
        check=False,
    )


def test_snippets_are_ruff_clean(tmp_path: Path) -> None:
    long_text = "First paragraph " + ("words " * 50) + '\n\n- list item "quoted"\nLast line ends with "quote"'
    source = (
        HEADER
        + docstring("Module docstring.")
        + "\n"
        + f"VALUE = {string_literal(chr(39) + 'mixed' + chr(34))}\n"
        + f"OTHER = {string_literal('plain')}\n"
        + "\n\n"
        + "class Example:\n"
        + docstring(long_text, indent=4)
        + "\n"
        + "    def method(self) -> None:\n"
        + docstring('Has """ and \\ inside.', indent=8)
    )
    path = tmp_path / "snippets.py"
    path.write_bytes(source.encode("utf-8"))
    check = _ruff("format", "--check", "--diff", str(path))
    assert check.returncode == 0, check.stdout + check.stderr
    lint = _ruff("check", "--no-cache", str(path))
    assert lint.returncode == 0, lint.stdout + lint.stderr


def test_render_is_deterministic_and_lf() -> None:
    spec = decode(SPEC.read_bytes())
    files = render(spec)
    assert files == render(spec)
    assert {"__init__.py", "enums.py", "methods.py", "types.py"} <= set(files)
    for data in files.values():
        assert data.startswith(HEADER.encode())
        assert b"\r" not in data and data.endswith(b"\n") and not data.endswith(b"\n\n")
    namespace: dict[str, object] = {}
    exec(compile(files["__init__.py"], "__init__.py", "exec"), namespace)  # noqa: S102 - our own output
    assert namespace["BOT_API_VERSION"] == spec.version


def test_cli_writes_package(tmp_path: Path) -> None:
    out = tmp_path / "pkg" / "_generated"
    out.mkdir(parents=True)
    stale = out / "old.py"
    stale.write_bytes(HEADER.encode() + b"X = 1\n")
    keep = out / "hand_written.py"
    keep.write_bytes(b"Y = 2\n")
    assert main(["--spec", str(SPEC), "--out", str(out)]) == 0
    files = render(decode(SPEC.read_bytes()), load_overrides(SPEC.with_name("overrides.yaml")))
    assert "errors.py" in files
    for path, data in files.items():
        assert (out / path).read_bytes() == data
    assert not stale.exists()
    assert keep.read_bytes() == b"Y = 2\n"
    check = _ruff("format", "--check", str(out))
    assert check.returncode == 0, check.stdout + check.stderr
    lint = _ruff("check", "--no-cache", str(out))
    assert lint.returncode == 0, lint.stdout + lint.stderr


def test_cli_reports_bad_spec(tmp_path: Path, capsys) -> None:
    bad = tmp_path / "bad.json"
    bad.write_bytes(b'{"version": "1.0"}')
    out = tmp_path / "out"
    assert main(["--spec", str(bad), "--out", str(out)]) == 1
    assert "error:" in capsys.readouterr().err
    assert not out.exists()
