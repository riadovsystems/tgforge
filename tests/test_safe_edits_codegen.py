"""The ``ignore`` and ``fallback`` keys of a shortcut in ``overrides.yaml`` (DEC-086): validation, plans, rendering."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from codegen.generator import GenerationError, render, shortcut_plans
from codegen.overrides import Fallback, OverridesError
from codegen.overrides import decode as decode_overrides
from codegen.overrides import load as load_overrides
from codegen.spec import Spec, decode

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "bot_api.json"

ERRORS = """\
errors:
  - name: MessageNotModified
    error_code: 400
    description: message is not modified
    hint: Nothing changed.
  - name: MessageToEditNotFound
    error_code: 400
    description: message to edit not found
    hint: The message is gone.
  - name: MessageCantBeEdited
    error_code: 400
    description: message can't be edited
    hint: The message cannot be edited.
"""

FALLBACK_FILL = (
    "{chat_id: chat.id, message_thread_id: {path: message_thread_id, if: is_topic_message},"
    " business_connection_id: business_connection_id}"
)


def _yaml(
    *,
    method: str = "editMessageText",
    target: str = "[Message, InaccessibleMessage]",
    fill: str = "{chat_id: chat.id, message_id: message_id}",
    omit: str = "[inline_message_id]",
    ignore: str = "[MessageNotModified]",
    fallback: dict[str, str] | None = None,
) -> str:
    lines = [
        "shortcuts:",
        "  - name: edit_text",
        f"    method: {method}",
        f"    target: {target}",
        f"    fill: {fill}",
        f"    omit: {omit}",
        "    doc: Edit the text of a message.",
        f"    ignore: {ignore}",
    ]
    if fallback is not None:
        item = {
            "method": "sendMessage",
            "errors": "[MessageToEditNotFound, MessageCantBeEdited]",
            "fill": FALLBACK_FILL,
            "carry": "[text, parse_mode, reply_markup]",
        }
        item.update(fallback)
        lines.append("    fallback:")
        lines += [f"      {key}: {value}" for key, value in item.items()]
    return ERRORS + "\n".join(lines) + "\n"


@pytest.fixture(scope="module")
def spec() -> Spec:
    return decode(SPEC_PATH.read_bytes())


def test_committed_file(spec: Spec) -> None:
    overrides = load_overrides(SPEC_PATH.with_name("overrides.yaml"))
    by_name = {shortcut.name: shortcut for shortcut in overrides.shortcuts}
    for name in ("edit_text", "edit_caption", "edit_media", "edit_reply_markup"):
        assert by_name[name].ignore == ("MessageNotModified",)
    assert all(by_name[name].fallback is None for name in ("edit_caption", "edit_media", "edit_reply_markup"))
    fallback = by_name["edit_text"].fallback
    assert isinstance(fallback, Fallback)
    assert (fallback.method, fallback.errors) == ("sendMessage", ("MessageToEditNotFound", "MessageCantBeEdited"))
    assert all(not shortcut.ignore and shortcut.fallback is None for shortcut in overrides.shortcuts[:2])
    plans = {plan.name: plan for plan in shortcut_plans(spec, overrides)}
    plan = plans["edit_text"]
    assert plan.returned == ("Message",)
    assert plan.fallback is not None
    assert plan.fallback.carry == ("text", "parse_mode", "entities", "link_preview_options", "reply_markup")
    assert plan.fallback.needed == ("text",)
    assert plan.fallback.dropped == ("rich_message",)
    assert [param.python_name for param in plan.fallback.params] == [
        "business_connection_id",
        "chat_id",
        "message_thread_id",
        "direct_messages_topic_id",
    ]


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_yaml(ignore="[NotModified]"), "ignore: 'NotModified' is not a name of the errors section"),
        (_yaml(ignore="[MessageNotModified, MessageNotModified]"), "ignore: an error is listed twice"),
        (_yaml(ignore="MessageNotModified"), "at `$.shortcuts[0].ignore`"),
        (_yaml(fallback={"method": "send_message"}), "fallback.method: a Bot API method name as in the docs"),
        (_yaml(fallback={"errors": "[]"}), "fallback.errors: name at least one error"),
        (_yaml(fallback={"errors": "[Gone]"}), "fallback.errors: 'Gone' is not a name of the errors section"),
        (_yaml(fallback={"errors": "[MessageNotModified]"}), "fallback.errors: ['MessageNotModified'] also in ignore"),
        (_yaml(fallback={"fill": "{}"}), "fallback.fill: map at least one parameter"),
        (_yaml(fallback={"fill": "{chatId: chat.id}"}), "fallback.fill: 'chatId' is not a parameter name"),
        (_yaml(fallback={"fill": "{chat_id: Chat.Id}"}), "fallback.fill.chat_id: 'Chat.Id' is not a dotted path"),
        (_yaml(fallback={"carry": "[Text]"}), "fallback.carry: 'Text' is not a parameter name"),
        (_yaml(fallback={"carry": "[chat_id]"}), "fallback.carry: 'chat_id' is not a parameter of the shortcut"),
        (
            _yaml(fallback={"carry": "[inline_message_id]"}),
            "fallback.carry: 'inline_message_id' is not a parameter of the shortcut",
        ),
        (
            _yaml(fallback={"fill": "{chat_id: chat.id, text: text}", "carry": "[text]"}),
            "fallback.carry: 'text' is also in fallback.fill",
        ),
        (_yaml(fallback={"carry": "[text, text]"}), "fallback.carry: a parameter is listed twice"),
        (_yaml(fallback={"if": "x"}), "unknown field `if`"),
    ],
)
def test_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode_overrides(content)
    assert message in str(caught.value)


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (_yaml(fallback={"method": "sendMesage"}), "shortcut edit_text: fallback: unknown Bot API method sendMesage"),
        (
            _yaml(method="deleteMessage", omit="[]", ignore="[]", fallback={"carry": "[]"}),
            "fallback: sendMessage returns Message, not what deleteMessage returns (Literal[True])",
        ),
        (
            _yaml(fallback={"carry": "[text, rich_message]"}),
            "fallback: carry: sendMessage has no parameter 'rich_message'",
        ),
        (
            _yaml(fallback={"carry": "[parse_mode]"}),
            "fallback: required parameters of sendMessage neither filled nor carried: ['text']",
        ),
        (
            _yaml(fallback={"fill": "{chat_id: chat.idd}"}),
            "shortcut edit_text: fallback: fill.chat_id: Chat has no field 'idd'",
        ),
        (
            _yaml(fallback={"fill": "{chat_id: chat.id, message_thread_id: text}"}),
            "fallback: fill.message_thread_id: Message.text is str, not assignable to message_thread_id: int",
        ),
        (
            _yaml(method="sendMessage", fill="{chat_id: chat.id}", omit="[]"),
            "ignore: sendMessage returns Message, which neither the target nor True fits",
        ),
    ],
)
def test_plan_errors(spec: Spec, content: str, message: str) -> None:
    with pytest.raises(GenerationError) as caught:
        shortcut_plans(spec, decode_overrides(content))
    assert message in str(caught.value)


def test_carry_must_be_offered_by_the_shortcut_method(spec: Spec) -> None:
    content = _yaml(method="editMessageCaption", fallback={"carry": "[caption]"})
    with pytest.raises(GenerationError, match="fallback: carry: sendMessage has no parameter 'caption'"):
        shortcut_plans(spec, decode_overrides(content))
    content = _yaml(fallback={"carry": "[text, caption]"})
    with pytest.raises(GenerationError, match="fallback: carry: editMessageText has no parameter 'caption'"):
        shortcut_plans(spec, decode_overrides(content))


def test_ignore_returning_true_for_every_target(spec: Spec) -> None:
    """A method returning only ``True`` makes an ignored error return ``True``."""
    content = _yaml(method="deleteMessage", target="Message", omit="[]")
    (plan,) = shortcut_plans(spec, decode_overrides(content))
    assert plan.returned == ()
    source = render(spec, decode_overrides(content))["methods.py"].decode()
    assert "            return True\n" in source


def test_ignore_returning_the_object(spec: Spec) -> None:
    content = _yaml(target="Message")
    source = render(spec, decode_overrides(content))["methods.py"].decode()
    assert "        except MessageNotModified:\n            if not self._safe_edits:\n" in source
    assert "            return message\n" in source


def test_no_ignore_no_safe_edits_attribute(spec: Spec) -> None:
    source = render(spec, decode_overrides(_yaml(ignore="[]")))["methods.py"].decode()
    assert "_safe_edits" not in source
    assert "tgforge._generated.errors" not in source
    assert "        try:\n" not in source


def test_rendered_fallback_is_ruff_clean(spec: Spec, tmp_path: Path) -> None:
    source = render(spec, decode_overrides(_yaml(fallback={})))["methods.py"]
    path = tmp_path / "methods.py"
    path.write_bytes(source)
    for args in (("format", "--check", "--diff"), ("check", "--no-cache")):
        result = subprocess.run(  # noqa: S603 - fixed arguments, local ruff
            [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml"), str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
    text = source.decode()
    assert "            if fallback is None or text is None:\n                raise\n" in text
    assert "        except (MessageToEditNotFound, MessageCantBeEdited):\n" in text
    assert "raise ValueError(\"fallback='send' cannot pass entities to send_message\")" in text
