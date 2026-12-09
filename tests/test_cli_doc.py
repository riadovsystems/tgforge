"""``python -m tgforge doc <name>``: the offline reference read from the installed code (DEC-130)."""

from __future__ import annotations

import collections.abc
import os
import subprocess
import sys
import typing
from pathlib import Path

import pytest

import tgforge
from tgforge import __main__ as cli
from tgforge._generated import BOT_API_VERSION
from tgforge._generated.handlers import KIND_FILTERS
from tgforge.errors import ChatNotFound

ROOT = Path(__file__).resolve().parents[1]
BOT_API = "https://core.telegram.org/bots/api#"


def doc(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = cli.main(["doc", *argv])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_bot_api_method(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "send_message")
    assert code == 0
    assert out.startswith("send_message - Bot API method sendMessage; awaited on AsyncBot\n\nbot.send_message(\n")
    assert "    text: str,\n    *,\n" in out
    assert ") -> Message | list[Message]\n" in out
    # The full docstring: every parameter description and the example.
    assert "Use this method to send text messages." in out
    assert "- chat_id: Optional. Unique identifier for the target chat" in out
    assert "- split: ``True`` returns the list of messages sent" in out
    assert "Example::" in out
    assert "bot.send_message(" in out.split("Example::")[1]
    # The link once, last.
    assert out.endswith(f"\n\nDocs: {BOT_API}sendmessage\n")
    assert out.count(f"{BOT_API}sendmessage") == 1


def test_camel_case_name_is_the_snake_case_one(capsys: pytest.CaptureFixture[str]) -> None:
    assert doc(capsys, "sendMessage") == doc(capsys, "send_message")
    assert doc(capsys, "bot.send_message") == doc(capsys, "send_message")


def test_shortcut(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "reply_to")
    assert code == 0
    assert out.startswith("reply_to - shortcut; awaited on AsyncBot\n\nbot.reply_to(\n    message: Message,\n    /,\n")
    assert "Calls :meth:`send_message` (sendMessage)" in out
    assert "Example::" in out
    assert out.endswith(f"Docs: {BOT_API}sendmessage\n")


@pytest.mark.parametrize("name", ["run_polling", "broadcast"])
def test_bot_member(capsys: pytest.CaptureFixture[str], name: str) -> None:
    code, out, _ = doc(capsys, name)
    assert code == 0
    assert out.startswith(f"{name} - bot member; awaited on AsyncBot\n\nbot.{name}(")
    assert "(self" not in out
    assert out.endswith(f"Docs: {cli.SITE_URL}/reference/other-bot-members-and-decorators/#{name}\n")


def test_bot_property(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "data")
    assert code == 0
    assert "\n\nbot.data: dict[str, Any]\n\n" in out


def test_decorator_lists_its_filter_arguments(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "on_message")
    assert code == 0
    assert out.startswith("on_message - decorator\n\nbot.on_message(\n    *,\n")
    signature, _, docstring = out.partition("\n\n")[2].partition("\n\n")
    for name in KIND_FILTERS["message"]:
        assert f"    {name}: " in signature, name
        assert f"- {name}: " in docstring, name
    assert out.endswith(f"Docs: {BOT_API}update\n")


def test_type(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "Message")
    assert code == 0
    assert out.startswith("Message - type (tgforge.types)\n\nclass Message\nMessage(\n    *,\n    message_id: int,\n")
    assert "    chat: Chat,\n" in out  # annotations without their module
    assert "tgforge." not in out.partition("\n\n")[2].partition("\n\n")[0]
    assert out.endswith(f"Docs: {BOT_API}message\n")


def test_enum_alias(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "ChatType")
    assert code == 0
    assert out == (
        "ChatType - type alias (tgforge.enums)\n\n"
        "ChatType = Literal['private', 'group', 'supergroup', 'channel']\n\n"
        "Values of ``Chat.type``, ``ChatFullInfo.type``.\n\n"
        f"Docs: {BOT_API}chat\n"
    )


def test_error(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "ChatNotFound")
    assert code == 0
    assert out.startswith("ChatNotFound - error (tgforge.errors)\n\nclass ChatNotFound(BadRequest)\n\n")
    assert f"Hint: {ChatNotFound.hint[:40]}" in out


def test_utils_function(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "html.bold")
    assert code == 0
    assert out.startswith("html.bold - function (tgforge.utils.html)\n\nhtml.bold(text: str) -> Html\n\n")
    assert doc(capsys, "tgforge.utils.html.bold") == (code, out, "")


def test_other_public_class(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "MockBot")
    assert code == 0
    assert out.startswith("MockBot - class (tgforge.testing)\n\nclass MockBot(Bot)\nMockBot(\n")


def test_every_known_name_renders() -> None:
    for entry in cli._entries().values():  # pyright: ignore[reportPrivateUsage]
        text = cli.render(entry)
        assert text.startswith(f"{entry.name} - "), entry.name
        assert text.endswith(f"Docs: {entry.link}\n"), entry.name


@pytest.mark.parametrize(
    ("name", "link"),
    [
        ("ChatNotFound", "reference/errors/#ChatNotFound"),
        ("html.bold", "reference/conveniences/#html.bold"),
        ("Context", "reference/other-classes-and-functions/#Context"),
        ("InputFile", "reference/types/#InputFile"),
        ("middleware", "reference/other-bot-members-and-decorators/#middleware"),
    ],
)
def test_a_name_outside_the_bot_api_links_its_site_entry(
    capsys: pytest.CaptureFixture[str], name: str, link: str
) -> None:
    """DEC-130, DEC-137: the entry on the site; ``tests/test_site.py`` checks every such anchor exists."""
    code, out, _ = doc(capsys, name)
    assert code == 0
    assert out.endswith(f"\n\nDocs: https://tgforge.riadov.app/{link}\n")


def test_every_link_is_the_bot_api_or_the_site() -> None:
    for entry in cli._entries().values():  # pyright: ignore[reportPrivateUsage]
        assert entry.link.startswith((BOT_API, f"{cli.SITE_URL}/reference/")), entry.name
        if entry.link.startswith(cli.SITE_URL):
            assert entry.link.endswith(f"/#{entry.name}"), entry.name


def test_unknown_name_suggests_close_matches(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, err = doc(capsys, "sned_mesage")
    assert code == 2
    assert out == ""
    assert "unknown name 'sned_mesage'" in err
    matches = err.split("Close matches: ")[1].strip().split(", ")
    assert matches[0] == "send_message"
    assert len(matches) <= 5


def test_unknown_name_without_close_matches(capsys: pytest.CaptureFixture[str]) -> None:
    code, _, err = doc(capsys, "xyzzyq")
    assert code == 2
    assert "Close matches" not in err


def test_no_name_prints_usage_and_versions(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys)
    assert code == 0
    assert out.startswith("usage: python -m tgforge doc [-h] [name]\n")
    assert out.endswith(f"\ntgforge {tgforge.__version__}, Bot API {BOT_API_VERSION}\n")


def test_no_command_is_a_usage_error(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main([])
    assert exit_info.value.code == 2
    assert "usage: python -m tgforge" in capsys.readouterr().err


def test_python_m_tgforge_doc() -> None:
    path = os.pathsep.join([str(ROOT / "src"), os.environ.get("PYTHONPATH", "")])
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": path}
    result = subprocess.run(
        [sys.executable, "-m", "tgforge", "doc", "send_message"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        cwd=ROOT,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("send_message - Bot API method sendMessage")
    assert result.stdout.rstrip().endswith(f"Docs: {BOT_API}sendmessage")


def test_union_type(capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = doc(capsys, "ChatMember")
    assert code == 0
    assert out.startswith("ChatMember - type (tgforge.types)\n\nChatMember = (\n    ChatMemberOwner\n")
    assert "This object contains information about one member of a chat." in out
    assert out.endswith(f"\n\nDocs: {BOT_API}chatmember\n")
    assert out.count(f"{BOT_API}chatmember") == 1


def test_every_type_name_resolves() -> None:
    entries = cli._entries()  # pyright: ignore[reportPrivateUsage]
    missing = [name for name in tgforge.types.__all__ if name != "dec_hook" and name not in entries]
    assert missing == []


@pytest.mark.parametrize("name", ["error_for", "error_class"])
def test_error_helper_function(capsys: pytest.CaptureFixture[str], name: str) -> None:
    code, out, _ = doc(capsys, name)
    assert code == 0
    assert out.startswith(f"{name} - function (tgforge.errors)\n\n{name}(")


@pytest.mark.parametrize("name", ["", "  "])
def test_blank_name_prints_the_help(capsys: pytest.CaptureFixture[str], name: str) -> None:
    assert doc(capsys, name) == doc(capsys)


@pytest.mark.parametrize(
    ("annotation", "text"),
    [
        (typing.Optional[typing.Literal[True]], "Literal[True] | None"),  # noqa: UP045 - the form this test is about
        (typing.Union[typing.Literal["a", "b"], str], "Literal['a', 'b'] | str"),  # noqa: UP007
        (list[typing.Optional[int]], "list[int | None]"),  # noqa: UP045
        (collections.abc.Callable[[int], object], "Callable[[int], object]"),
        (typing.ForwardRef("dict[str, Any]"), "dict[str, Any]"),
        (None, "None"),
    ],
)
def test_annotations_print_the_same_on_every_python(annotation: object, text: str) -> None:
    assert cli._annotation(annotation) == text
