"""``codegen.changelog``: the spec diff as changelog text (DEC-143, DEC-144)."""

import datetime
import os
import re
from pathlib import Path

import msgspec
import pytest
from codegen.changelog import (
    ChangelogError,
    add_unreleased,
    main,
    release,
    release_notes,
    set_package_version,
    set_project_version,
    set_site_release,
    spec_diff,
    type_text,
)
from codegen.spec import ArrayOf, Field, Method, OneOf, Primitive, Spec, TypeDef, TypeName, TypeRef, decode, encode

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec" / "bot_api.json"

INT = Primitive(name="Integer")
STR = Primitive(name="String")
DATE = datetime.date(2026, 11, 22)


def _field(name: str, type_: TypeRef = STR, *, required: bool = True, values: tuple[str, ...] = ()) -> Field:
    return Field(name=name, type=type_, required=required, description=f"{name} doc", values=values)


def _spec(*, methods: tuple[Method, ...] = (), types: tuple[TypeDef, ...] = (), version: str = "10.5") -> Spec:
    return Spec(version=version, release_date=DATE, methods=methods, types=types)


SEND = Method(
    name="sendThing", description="Sends.", parameters=(_field("chat_id", INT),), returns=TypeName(name="Message")
)
THING = TypeDef(name="Thing", description="A thing.", fields=(_field("id", INT), _field("kind", values=("a", "b"))))
UNION = TypeDef(name="Union", description="One of.", members=("Thing", "Other"), discriminator="kind")
BASE = _spec(methods=(SEND,), types=(THING, UNION))


def _with_method(**changes: object) -> Spec:
    return msgspec.structs.replace(BASE, methods=(msgspec.structs.replace(SEND, **changes),))


def _with_thing(**changes: object) -> Spec:
    return msgspec.structs.replace(BASE, types=(msgspec.structs.replace(THING, **changes), UNION))


def _with_union(**changes: object) -> Spec:
    return msgspec.structs.replace(BASE, types=(THING, msgspec.structs.replace(UNION, **changes)))


HEAD = "Docs revised, Bot API 10.5\n\n"
CASES = {
    "method added": (
        msgspec.structs.replace(BASE, methods=(SEND, Method(name="getHTTPInfo", description="", returns=STR))),
        "Added methods:\n- `getHTTPInfo` → `bot.get_http_info`\n",
    ),
    "method removed": (
        msgspec.structs.replace(BASE, methods=()),
        "Removed methods:\n- `sendThing` (was `bot.send_thing`)\n",
    ),
    "parameter added": (
        _with_method(parameters=(*SEND.parameters, _field("text", required=False))),
        "Changed methods:\n- `sendThing`: parameter `text` added (`String`, optional)\n",
    ),
    "parameter removed": (
        _with_method(parameters=()),
        "Changed methods:\n- `sendThing`: parameter `chat_id` removed\n",
    ),
    "parameter required flag": (
        _with_method(parameters=(_field("chat_id", INT, required=False),)),
        "Changed methods:\n- `sendThing`: parameter `chat_id` now optional\n",
    ),
    "parameter type": (
        _with_method(parameters=(_field("chat_id", OneOf(options=(INT, STR))),)),
        "Changed methods:\n- `sendThing`: parameter `chat_id` type `Integer` → `Integer or String`\n",
    ),
    "return type": (
        _with_method(returns=ArrayOf(item=TypeName(name="Message"))),
        "Changed methods:\n- `sendThing`: returns `Message` → `Array of Message`\n",
    ),
    "type added": (
        msgspec.structs.replace(BASE, types=(THING, UNION, TypeDef(name="Other", description=""))),
        "Added types:\n- `Other`\n",
    ),
    "type removed": (msgspec.structs.replace(BASE, types=(UNION,)), "Removed types:\n- `Thing`\n"),
    "field added": (
        _with_thing(fields=(*THING.fields, _field("photo", ArrayOf(item=TypeName(name="PhotoSize")), required=False))),
        "Changed types:\n- `Thing`: field `photo` added (`Array of PhotoSize`, optional)\n",
    ),
    "field removed": (_with_thing(fields=THING.fields[1:]), "Changed types:\n- `Thing`: field `id` removed\n"),
    "field type": (
        _with_thing(fields=(_field("id", STR), THING.fields[1])),
        "Changed types:\n- `Thing`: field `id` type `Integer` → `String`\n",
    ),
    "union member": (
        _with_union(members=("Thing", "Third")),
        "Changed types:\n- `Union`: member `Third` added\n- `Union`: member `Other` removed\n",
    ),
    "discriminator": (
        _with_union(discriminator=None),
        "Changed types:\n- `Union`: discriminator `kind` → none\n",
    ),
    "values": (
        _with_thing(fields=(THING.fields[0], _field("kind", values=("a", "c")))),
        "Changed types:\n- `Thing`: field `kind` value `c` added\n- `Thing`: field `kind` value `b` removed\n",
    ),
    "descriptions": (
        msgspec.structs.replace(
            BASE,
            methods=(msgspec.structs.replace(SEND, description="Sends a thing."),),
            types=(THING, msgspec.structs.replace(UNION, description="Any of.")),
        ),
        "Descriptions changed: `sendThing`, `Union`.\n",
    ),
    "field description": (
        _with_thing(fields=(msgspec.structs.replace(THING.fields[0], description="Identifier."), THING.fields[1])),
        "Descriptions changed: `Thing`.\n",
    ),
}


@pytest.mark.parametrize("name", list(CASES))
def test_one_change_of_each_kind(name: str) -> None:
    new, expected = CASES[name]
    assert spec_diff(BASE, new) == HEAD + expected


def test_field_made_required() -> None:
    old = _spec(types=(TypeDef(name="Thing", description="", fields=(_field("id", required=False),)),))
    new = _spec(types=(TypeDef(name="Thing", description="", fields=(_field("id"),)),))
    assert spec_diff(old, new) == HEAD + "Changed types:\n- `Thing`: field `id` now required\n"


def test_sections_in_fixed_order() -> None:
    old = BASE
    new = _spec(
        version="10.6",
        methods=(Method(name="getMe", description="", returns=STR),),
        types=(TypeDef(name="Other", description=""), msgspec.structs.replace(UNION, members=("Thing",))),
    )
    assert spec_diff(old, new) == (
        "Bot API 10.5 → 10.6 (2026-11-22)\n\n"
        "Added methods:\n- `getMe` → `bot.get_me`\n\n"
        "Removed methods:\n- `sendThing` (was `bot.send_thing`)\n\n"
        "Added types:\n- `Other`\n\n"
        "Removed types:\n- `Thing`\n\n"
        "Changed types:\n- `Union`: member `Other` removed\n"
    )


def test_version_only_change() -> None:
    new = msgspec.structs.replace(BASE, version="10.6", release_date=datetime.date(2027, 1, 15))
    assert spec_diff(BASE, new) == "Bot API 10.5 → 10.6 (2027-01-15)\n"


def test_date_only_change() -> None:
    new = msgspec.structs.replace(BASE, release_date=datetime.date(2026, 12, 1))
    assert spec_diff(BASE, new) == "Bot API 10.5 (2026-11-22 → 2026-12-01)\n"


def test_no_change_is_empty() -> None:
    assert spec_diff(BASE, BASE) == ""


def test_type_text() -> None:
    assert type_text(ArrayOf(item=ArrayOf(item=TypeName(name="PhotoSize")))) == "Array of Array of PhotoSize"
    assert type_text(OneOf(options=(TypeName(name="InputFile"), STR))) == "InputFile or String"


def _committed_with_additions() -> Spec:
    spec = decode(SPEC.read_bytes())
    method = Method(name="sendTest", description="Sends a test.", parameters=(_field("chat_id", INT),), returns=STR)
    types = tuple(
        msgspec.structs.replace(t, fields=(*t.fields, _field("test_note", required=False)))
        if t.name == "Message"
        else t
        for t in spec.types
    )
    return msgspec.structs.replace(spec, methods=(*spec.methods, method), types=types)


def test_committed_spec_against_itself_is_empty(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["diff", "--old", str(SPEC), "--new", str(SPEC)]) == 0
    assert capsys.readouterr().out == ""
    out = tmp_path / "diff.md"
    assert main(["diff", "--old", str(SPEC), "--new", str(SPEC), "-o", str(out)]) == 0
    assert out.read_bytes() == b""


def test_committed_spec_with_a_method_and_a_field(tmp_path: Path) -> None:
    new = tmp_path / "new.json"
    new.write_bytes(encode(_committed_with_additions()))
    first, second = tmp_path / "first.md", tmp_path / "second.md"
    assert main(["diff", "--old", str(SPEC), "--new", str(new), "-o", str(first)]) == 0
    assert main(["diff", "--old", str(SPEC), "--new", str(new), "-o", str(second)]) == 0
    version = decode(SPEC.read_bytes()).version
    expected = (
        f"Docs revised, Bot API {version}\n\n"
        "Added methods:\n- `sendTest` → `bot.send_test`\n\n"
        "Changed types:\n- `Message`: field `test_note` added (`String`, optional)\n"
    )
    assert first.read_bytes() == expected.encode()
    assert second.read_bytes() == first.read_bytes()
    assert b"\r" not in first.read_bytes()


def test_bad_spec_is_an_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "bad.json"
    bad.write_bytes(b"{}")
    assert main(["diff", "--old", str(SPEC), "--new", str(bad)]) == 1
    assert "error:" in capsys.readouterr().err


# CHANGELOG.md and the release notes (DEC-143, DEC-145)

CHANGELOG = ROOT / "CHANGELOG.md"
PREAMBLE = "# Changelog\n\nIntro.\n\n"
FILLED = PREAMBLE + "## Unreleased\n\n- Fixed a thing.\n\n## 0.0.1 — 2026-12-07\n\nThe placeholder.\n"
EMPTY = PREAMBLE + "## Unreleased\n\n## 0.0.1 — 2026-12-07\n\nThe placeholder.\n"
BLOCK = "### Bot API changes\n\nBot API 10.5 → 10.6 (2027-01-15)\n"
PYPROJECT = '[project]\nname = "tgforge"\nversion = "0.0.1"\n\n[tool.x]\ntarget-version = "py311"\n'
INIT = '"""Docs: __version__ = "x"."""\n\n__all__ = ["__version__"]\n\n__version__ = "0.0.1"\n'
MKDOCS = 'site_name: x\nextra:\n  released: "2026-12-07"  # the date\n'


def test_add_unreleased_to_an_empty_section() -> None:
    assert add_unreleased(EMPTY, BLOCK) == (
        PREAMBLE + "## Unreleased\n\n" + BLOCK + "\n## 0.0.1 — 2026-12-07\n\nThe placeholder.\n"
    )


def test_add_unreleased_after_existing_lines() -> None:
    assert add_unreleased(FILLED, BLOCK) == (
        PREAMBLE + "## Unreleased\n\n- Fixed a thing.\n\n" + BLOCK + "\n## 0.0.1 — 2026-12-07\n\nThe placeholder.\n"
    )


def test_add_unreleased_needs_the_section() -> None:
    with pytest.raises(ChangelogError, match="no '## Unreleased' section"):
        add_unreleased("# Changelog\n", BLOCK)


def _files(tmp_path: Path, changelog: str, spec_version: str = "10.5") -> tuple[Path, Path, Path]:
    log, spec, project = tmp_path / "CHANGELOG.md", tmp_path / "bot_api.json", tmp_path / "pyproject.toml"
    log.write_bytes(changelog.encode())
    spec.write_bytes(encode(msgspec.structs.replace(decode(SPEC.read_bytes()), version=spec_version)))
    project.write_bytes(PYPROJECT.encode())
    (tmp_path / "__init__.py").write_bytes(INIT.encode())
    (tmp_path / "mkdocs.yml").write_bytes(MKDOCS.encode())
    return log, spec, project


RELEASED = PREAMBLE + "## Unreleased\n\n## 10.5.0 — 2027-01-02\n\n- First.\n- Second.\n\n## 0.0.1 — 2026-12-07\n\nP.\n"


def test_notes_print_the_section_body(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log, spec, _ = _files(tmp_path, RELEASED)
    assert main(["notes", "10.5.0", "--changelog", str(log), "--spec", str(spec)]) == 0
    assert capsys.readouterr().out == "- First.\n- Second.\n"
    assert main(["notes", "0.0.1", "--changelog", str(log), "--spec", str(spec)]) == 0  # 0.0.x: no X.Y check
    assert capsys.readouterr().out == "P.\n"


@pytest.mark.parametrize(
    ("changelog", "version", "message"),
    [
        (RELEASED, "10.5.1", "no '## 10.5.1 — DATE' section"),
        (RELEASED.replace("- First.\n- Second.\n\n", ""), "10.5.0", "section '## 10.5.0 — 2027-01-02' is empty"),
        (RELEASED, "10.4.0", "X.Y must be the Bot API version of the spec, 10.5"),
        (RELEASED, "10.5", "is not X.Y.Z"),
        (RELEASED, "10.05.0", "is not X.Y.Z"),
        (RELEASED, "10.05.1", "is not X.Y.Z"),
    ],
)
def test_notes_errors(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], changelog: str, version: str, message: str
) -> None:
    log, spec, _ = _files(tmp_path, changelog)
    assert main(["notes", version, "--changelog", str(log), "--spec", str(spec)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert message in captured.err


def test_notes_of_the_committed_changelog(capsys: pytest.CaptureFixture[str]) -> None:
    """The committed file parses, its newest release is the version of ``pyproject.toml``, and it has its notes."""
    text = CHANGELOG.read_text(encoding="utf-8")
    assert "\r" not in text and text.endswith("\n") and "\n## Unreleased\n" in text
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    (version,) = re.findall(r'^version = "(.*)"$', project, re.M)
    newest = re.findall(r"^## (\S+) — \d{4}-\d{2}-\d{2}$", text, re.M)[0]
    assert newest == version
    assert main(["notes", version]) == 0
    assert capsys.readouterr().out.strip()


def _release(tmp_path: Path, version: str, date: str, spec_version: str = "10.5") -> int:
    log, spec, project = tmp_path / "CHANGELOG.md", tmp_path / "bot_api.json", tmp_path / "pyproject.toml"
    spec.write_bytes(encode(msgspec.structs.replace(decode(SPEC.read_bytes()), version=spec_version)))
    args = ["--changelog", str(log), "--spec", str(spec), "--pyproject", str(project), "--date", date]
    args += ["--init", str(tmp_path / "__init__.py"), "--mkdocs", str(tmp_path / "mkdocs.yml")]
    return main(["release", version, *args])


def test_release_sequence(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log, _, project = _files(tmp_path, FILLED)
    assert _release(tmp_path, "10.5.0", "2027-01-02") == 0
    assert "Next: uv lock" in capsys.readouterr().out
    assert log.read_bytes().decode() == (
        PREAMBLE + "## Unreleased\n\n## 10.5.0 — 2027-01-02\n\n- Fixed a thing.\n\n"
        "## 0.0.1 — 2026-12-07\n\nThe placeholder.\n"
    )
    assert project.read_bytes().decode() == PYPROJECT.replace('"0.0.1"', '"10.5.0"')
    assert (tmp_path / "__init__.py").read_bytes().decode() == INIT.replace('"0.0.1"', '"10.5.0"')
    assert (tmp_path / "mkdocs.yml").read_bytes().decode() == MKDOCS.replace("2026-12-07", "2027-01-02")

    log.write_bytes(add_unreleased(log.read_bytes().decode(), "- Another fix.").encode())
    assert _release(tmp_path, "10.5.1", "2027-01-05") == 0
    assert project.read_bytes().decode() == PYPROJECT.replace('"0.0.1"', '"10.5.1"')
    assert "## Unreleased\n\n## 10.5.1 — 2027-01-05\n\n- Another fix.\n\n## 10.5.0 — 2027-01-02\n" in log.read_text(
        encoding="utf-8"
    )

    log.write_bytes(add_unreleased(log.read_bytes().decode(), BLOCK).encode())
    assert _release(tmp_path, "10.6.0", "2027-01-15", spec_version="10.6") == 0
    assert project.read_bytes().decode() == PYPROJECT.replace('"0.0.1"', '"10.6.0"')
    assert (tmp_path / "__init__.py").read_bytes().decode() == INIT.replace('"0.0.1"', '"10.6.0"')
    assert "## Unreleased\n\n## 10.6.0 — 2027-01-15\n\n" + BLOCK + "\n## 10.5.1" in log.read_text(encoding="utf-8")
    assert main(["notes", "10.6.0", "--changelog", str(log), "--spec", str(tmp_path / "bot_api.json")]) == 0
    assert capsys.readouterr().out.endswith(BLOCK)


@pytest.mark.parametrize(
    ("changelog", "version", "spec_version", "message"),
    [
        (RELEASED, "10.5.2", "10.5", "'## Unreleased' is empty: nothing to release"),
        (RELEASED.replace("## Unreleased\n", "## Unreleased\n\n- Fix.\n"), "10.5.2", "10.5", "is 10.5.1"),
        (RELEASED.replace("## Unreleased\n", "## Unreleased\n\n- Fix.\n"), "10.5.0", "10.5", "is 10.5.1"),
        (FILLED, "10.5.1", "10.5", "the next 10.5 release is 10.5.0"),
        (FILLED, "10.6.0", "10.5", "X.Y must be the Bot API version of the spec, 10.5"),
        (FILLED, "10.6.1", "10.6", "the next 10.6 release is 10.6.0"),
        (EMPTY.replace("## Unreleased\n\n", ""), "10.5.0", "10.5", "no '## Unreleased' section"),
        (FILLED, "10.05.1", "10.5", "is not X.Y.Z"),
        (FILLED, "010.5.0", "10.5", "is not X.Y.Z"),
        (FILLED, "10.5.00", "10.5", "is not X.Y.Z"),
    ],
)
def test_release_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], changelog: str, version: str, spec_version: str, message: str
) -> None:
    log, _, project = _files(tmp_path, changelog)
    assert _release(tmp_path, version, "2027-01-02", spec_version) == 1
    assert message in capsys.readouterr().err
    assert log.read_bytes().decode() == changelog
    assert project.read_bytes().decode() == PYPROJECT
    assert (tmp_path / "__init__.py").read_bytes().decode() == INIT


def test_release_writes_no_file_when_a_write_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """``__init__.py`` cannot be replaced (say, read-only): ``CHANGELOG.md`` and ``pyproject.toml``, replaced first, get
    their bytes back."""
    log, _, project = _files(tmp_path, FILLED)
    real_replace = os.replace

    def replace(source: str | os.PathLike[str], target: str | os.PathLike[str]) -> None:
        if Path(target) == tmp_path / "__init__.py":
            raise PermissionError(f"read-only: {target}")
        real_replace(source, target)

    monkeypatch.setattr("codegen.changelog.os.replace", replace)
    assert _release(tmp_path, "10.5.0", "2027-01-02") == 1
    assert "read-only" in capsys.readouterr().err
    assert log.read_bytes().decode() == FILLED
    assert project.read_bytes().decode() == PYPROJECT
    assert (tmp_path / "__init__.py").read_bytes().decode() == INIT
    assert (tmp_path / "mkdocs.yml").read_bytes().decode() == MKDOCS
    names = sorted(path.name for path in tmp_path.iterdir())
    assert names == ["CHANGELOG.md", "__init__.py", "bot_api.json", "mkdocs.yml", "pyproject.toml"]


def test_set_project_version_needs_one_line() -> None:
    assert set_project_version(PYPROJECT, "10.5.0") == PYPROJECT.replace('"0.0.1"', '"10.5.0"')
    with pytest.raises(ChangelogError, match="has 0"):
        set_project_version("[project]\n", "10.5.0")
    with pytest.raises(ChangelogError, match="has 2"):
        set_project_version(PYPROJECT + 'version = "1"\n', "10.5.0")


def test_set_package_version_needs_one_line() -> None:
    """Only a whole ``__version__ = "..."`` line counts, not the same text inside the docstring (DEC-150)."""
    assert set_package_version(INIT, "10.5.0") == INIT.replace('"0.0.1"\n', '"10.5.0"\n')
    with pytest.raises(ChangelogError, match="has 0"):
        set_package_version('"""Docs."""\n', "10.5.0")
    with pytest.raises(ChangelogError, match="has 2"):
        set_package_version(INIT + '__version__ = "1"\n', "10.5.0")


def test_set_site_release_needs_one_line() -> None:
    """``extra.released`` of ``mkdocs.yml`` (DEC-200): the date only, the comment kept."""
    assert set_site_release(MKDOCS, datetime.date(2027, 1, 2)) == MKDOCS.replace("2026-12-07", "2027-01-02")
    with pytest.raises(ChangelogError, match="has 0"):
        set_site_release("site_name: x\n", DATE)
    with pytest.raises(ChangelogError, match="has 2"):
        set_site_release(MKDOCS + '  released: "1"\n', DATE)


def test_release_function_keeps_the_rest() -> None:
    released = release(FILLED, "10.5.0", datetime.date(2027, 1, 2), "10.5")
    assert released.startswith(PREAMBLE + "## Unreleased\n\n## 10.5.0 — 2027-01-02\n\n- Fixed a thing.\n\n")
    assert release_notes(released, "10.5.0", "10.5") == "- Fixed a thing.\n"
