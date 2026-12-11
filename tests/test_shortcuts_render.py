"""Tests for shortcuts rendered into the method mixins (DEC-036), with inline overrides on the committed spec."""

from __future__ import annotations

import asyncio
import difflib
import importlib.util
import inspect
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from codegen.generator import GenerationError, python_name, render
from codegen.overrides import Overrides
from codegen.overrides import decode as decode_overrides
from codegen.overrides import load as load_overrides
from codegen.spec import decode

from tgforge._generated import types as t

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode((ROOT / "spec" / "bot_api.json").read_bytes())

OVERRIDES = """\
shortcuts:
  - name: reply_to
    method: sendMessage
    target: Message
    fill:
      chat_id: chat.id
      message_thread_id: {path: message_thread_id, if: is_topic_message}
      direct_messages_topic_id: direct_messages_topic.topic_id
      business_connection_id: business_connection_id
      reply_parameters: {struct: ReplyParameters, fields: {message_id: message_id}}
    doc: Reply to a message, quoting it.
  - name: edit_text
    method: editMessageText
    target: [Message, InaccessibleMessage]
    fill:
      chat_id: chat.id
      message_id: message_id
      business_connection_id: business_connection_id
    omit: [inline_message_id]
    doc: Edit the text of a message.
  - name: answer_callback
    method: answerCallbackQuery
    target: CallbackQuery
    fill: {callback_query_id: id}
    doc: Answer a callback query.
"""

FILLED = {  # filled or omitted: not in the shortcut's signature
    ("reply_to", "send_message"): {
        "chat_id",
        "message_thread_id",
        "direct_messages_topic_id",
        "business_connection_id",
        "reply_parameters",
    },
    ("edit_text", "edit_message_text"): {"chat_id", "message_id", "business_connection_id", "inline_message_id"},
    ("answer_callback", "answer_callback_query"): {"callback_query_id"},
}

REPLY_TO_BODY = """\
        message_thread_id = None
        if message.is_topic_message:
            message_thread_id = message.message_thread_id
        direct_messages_topic_id = None
        if message.direct_messages_topic is not None:
            direct_messages_topic_id = message.direct_messages_topic.topic_id
        return {call}self.send_message(
            text=text,
            business_connection_id=message.business_connection_id,
            chat_id=message.chat.id,
            message_thread_id=message_thread_id,
            direct_messages_topic_id=direct_messages_topic_id,
"""

EDIT_TEXT_BODY = """\
        business_connection_id = None
        if isinstance(message, Message):
            business_connection_id = message.business_connection_id
        return {call}self.edit_message_text(
            text=text,
            business_connection_id=business_connection_id,
            chat_id=message.chat.id,
            message_id=message.message_id,
"""


@pytest.fixture(scope="module")
def source() -> str:
    return render(SPEC, decode_overrides(OVERRIDES))["methods.py"].decode("utf-8")


@pytest.fixture(scope="module")
def module(source: str, tmp_path_factory: pytest.TempPathFactory) -> ModuleType:
    path = tmp_path_factory.mktemp("rendered") / "rendered_methods.py"
    path.write_text(source, encoding="utf-8", newline="\n")
    spec = importlib.util.spec_from_file_location("rendered_methods", path)
    assert spec is not None and spec.loader is not None
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def _sync_part(source: str) -> str:
    return source[source.index("class Methods:") : source.index("class AsyncMethods:")]


def _async_part(source: str) -> str:
    return source[source.index("class AsyncMethods:") :]


def test_rendered_source_in_both_flavours(source: str) -> None:
    sync, asynchronous = _sync_part(source), _async_part(source)
    assert (
        "    def reply_to(\n        self,\n        message: Message,\n        /,\n        text: str,\n        *,\n"
        in sync
    )
    assert (
        "    async def reply_to(\n        self,\n        message: Message,\n        /,\n        text: str,\n"
        in asynchronous
    )
    assert REPLY_TO_BODY.format(call="") in sync
    assert REPLY_TO_BODY.format(call="await ") in asynchronous
    assert EDIT_TEXT_BODY.format(call="") in sync
    assert EDIT_TEXT_BODY.format(call="await ") in asynchronous
    assert "            reply_parameters=ReplyParameters(message_id=message.message_id),\n" in sync
    assert "        message: Message | InaccessibleMessage,\n" in sync
    # Shortcuts come after the API methods, in file order.
    for part in (sync, asynchronous):
        positions = [part.index(f"def {name}(") for name in ("reply_to", "edit_text", "answer_callback")]
        assert positions == sorted(positions)
        assert positions[0] > part.index(f"def {python_name(SPEC.methods[-1].name)}(")


def test_rendered_docstring(module: ModuleType) -> None:
    doc = inspect.getdoc(module.Methods.reply_to)
    assert doc is not None
    assert doc.startswith("Reply to a message, quoting it.\n\nFrom ``message``:\n")
    assert "- chat_id: ``message.chat.id``" in doc
    assert "- message_thread_id: ``message.message_thread_id`` if ``message.is_topic_message``" in doc
    assert "- reply_parameters: ``ReplyParameters(message_id=message.message_id)``" in doc
    assert "\nParameters:\n- text: " in doc
    assert "- parse_mode: Optional." in doc
    assert doc.endswith("Calls :meth:`send_message` (sendMessage): https://core.telegram.org/bots/api#sendmessage")
    edit = inspect.getdoc(module.AsyncMethods.edit_text)
    assert edit is not None
    assert (
        "- business_connection_id: ``message.business_connection_id`` for Message; ``None`` for InaccessibleMessage"
    ) in edit
    assert "\n\nNot offered (never sent): inline_message_id.\n\nParameters:\n- text: Optional." in edit
    assert "Not offered" not in doc
    assert '\n\nExample::\n\n    bot.reply_to(message, "Hello")\n\nCalls :meth:' in doc
    awaited = inspect.getdoc(module.AsyncMethods.reply_to)
    assert awaited == doc.replace("    bot.reply_to(", "    await bot.reply_to(")


def test_rendered_module_is_ruff_clean(source: str, tmp_path: Path) -> None:
    path = tmp_path / "methods.py"
    path.write_text(source, encoding="utf-8", newline="\n")
    for args in (("format", "--check", "--diff"), ("check", "--no-cache")):
        result = subprocess.run(  # noqa: S603 - fixed arguments, local ruff
            [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml"), str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(("shortcut", "method"), list(FILLED))
@pytest.mark.parametrize("mixin", ["Methods", "AsyncMethods"])
def test_signature_is_the_method_minus_filled_plus_object(
    module: ModuleType, mixin: str, shortcut: str, method: str
) -> None:
    cls = getattr(module, mixin)
    short = inspect.signature(getattr(cls, shortcut))
    full = inspect.signature(getattr(cls, method))
    params = list(short.parameters.values())
    assert params[0].name == "self"
    obj = params[1]
    assert obj.kind is inspect.Parameter.POSITIONAL_ONLY
    assert obj.default is inspect.Parameter.empty
    expected = [p for p in list(full.parameters.values())[1:] if p.name not in FILLED[shortcut, method]]
    assert params[2:] == expected
    assert short.return_annotation == full.return_annotation
    assert inspect.iscoroutinefunction(getattr(cls, shortcut)) is (mixin == "AsyncMethods")


def test_object_names(module: ModuleType) -> None:
    def obj(name: str) -> tuple[str, Any]:
        param = list(inspect.signature(getattr(module.Methods, name)).parameters.values())[1]
        return param.name, param.annotation

    assert obj("reply_to") == ("message", "Message")
    assert obj("edit_text") == ("message", "Message | InaccessibleMessage")
    assert obj("answer_callback") == ("callback_query", "CallbackQuery")


def _recorders(module: ModuleType) -> tuple[Any, Any]:
    class Recorder(module.Methods):  # type: ignore[name-defined, misc]
        def __init__(self) -> None:
            self.calls: list[tuple[str, dict[str, Any], Any]] = []

        def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
            self.calls.append((method, params, return_type))

    class AsyncRecorder(module.AsyncMethods):  # type: ignore[name-defined, misc]
        def __init__(self) -> None:
            self.calls: list[tuple[str, dict[str, Any], Any]] = []

        async def _call(self, method: str, params: dict[str, Any], return_type: Any) -> Any:
            self.calls.append((method, params, return_type))

    return Recorder(), AsyncRecorder()


CHAT = t.Chat(id=-100123, type="supergroup")
TOPIC = t.Message(message_id=7, date=1, chat=CHAT, message_thread_id=42, is_topic_message=True)
THREAD_REPLY = t.Message(message_id=8, date=1, chat=CHAT, message_thread_id=42)
DM_TOPIC = t.Message(
    message_id=9,
    date=1,
    chat=CHAT,
    direct_messages_topic=t.DirectMessagesTopic(topic_id=5),
    business_connection_id="bc",
)
GONE = t.InaccessibleMessage(chat=CHAT, message_id=10, date=0)

CASES: list[tuple[str, tuple[Any, ...], dict[str, Any], str, dict[str, Any]]] = [
    (
        "reply_to",
        (TOPIC, "hi"),
        {"parse_mode": "HTML"},
        "send_message",
        {
            "text": "hi",
            "chat_id": CHAT.id,
            "message_thread_id": 42,
            "parse_mode": "HTML",
            "reply_parameters": t.ReplyParameters(message_id=7),
        },
    ),
    (
        "reply_to",
        (THREAD_REPLY, "hi"),
        {},
        "send_message",
        {"text": "hi", "chat_id": CHAT.id, "reply_parameters": t.ReplyParameters(message_id=8)},
    ),
    (
        "reply_to",
        (DM_TOPIC, "hi"),
        {},
        "send_message",
        {
            "text": "hi",
            "chat_id": CHAT.id,
            "direct_messages_topic_id": 5,
            "business_connection_id": "bc",
            "reply_parameters": t.ReplyParameters(message_id=9),
        },
    ),
    (
        "edit_text",
        (DM_TOPIC,),
        {"text": "new"},
        "edit_message_text",
        {"business_connection_id": "bc", "chat_id": CHAT.id, "message_id": 9, "text": "new"},
    ),
    ("edit_text", (GONE,), {"text": "new"}, "edit_message_text", {"chat_id": CHAT.id, "message_id": 10, "text": "new"}),
]


@pytest.mark.parametrize(("shortcut", "args", "kwargs", "method", "direct"), CASES)
def test_recorder_sees_the_same_call_as_the_direct_call(
    module: ModuleType,
    shortcut: str,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    method: str,
    direct: dict[str, Any],
) -> None:
    sync, asynchronous = _recorders(module)
    getattr(sync, shortcut)(*args, **kwargs)
    getattr(sync, method)(**direct)
    assert len(sync.calls) == 2
    assert sync.calls[0] == sync.calls[1]

    async def run() -> None:
        await getattr(asynchronous, shortcut)(*args, **kwargs)
        await getattr(asynchronous, method)(**direct)

    asyncio.run(run())
    assert asynchronous.calls == sync.calls


def test_object_is_positional_only(module: ModuleType) -> None:
    sync, _ = _recorders(module)
    with pytest.raises(TypeError):
        sync.reply_to(message=TOPIC, text="hi")
    with pytest.raises(TypeError):
        sync.reply_to(TOPIC, "hi", "HTML")  # optional parameters are keyword-only


def test_empty_shortcuts_render_no_shortcuts() -> None:
    """No overrides and an empty ``shortcuts`` give the same module: API methods only, no shortcut sentence."""
    plain = render(SPEC)["methods.py"]
    assert render(SPEC, decode_overrides("shortcuts: []\n"))["methods.py"] == plain
    assert b"shortcuts" not in plain
    assert b"def reply_to(" not in plain
    # The committed module (with the shortcuts of overrides.yaml) is the plain one plus added lines only, once the
    # plain one has the hand-written examples of the methods and the positional overrides too (DEC-129, DEC-161).
    methods = {python_name(method.name) for method in SPEC.methods}
    overrides = load_overrides(ROOT / "spec" / "overrides.yaml")
    examples = {k: v for k, v in overrides.examples.items() if k in methods}
    plain = render(SPEC, Overrides(examples=examples, positional=overrides.positional))["methods.py"]
    committed = (ROOT / "src" / "tgforge" / "_generated" / "methods.py").read_text(encoding="utf-8").splitlines()
    opcodes = difflib.SequenceMatcher(None, plain.decode("utf-8").splitlines(), committed, autojunk=False).get_opcodes()
    assert {tag for tag, *_ in opcodes} == {"equal", "insert"}


def test_omitted_parameter_is_not_sent(module: ModuleType) -> None:
    sync, _ = _recorders(module)
    with pytest.raises(TypeError):
        sync.edit_text(GONE, text="new", inline_message_id="abc")
    sync.edit_text(GONE, text="new")
    ((_, params, _),) = sync.calls
    assert "inline_message_id" not in params


def test_object_name_clashing_with_a_parameter_fails() -> None:
    overrides = decode_overrides(
        "shortcuts:\n"
        "  - name: copy_it\n"
        "    method: copyMessage\n"
        "    target: MessageId\n"
        "    fill: {message_id: message_id}\n"
        "    doc: Copy.\n"
    )
    with pytest.raises(GenerationError, match="object name 'message_id' clashes with a parameter of copyMessage"):
        render(SPEC, overrides)


RESTRICT_SENDER = """\
shortcuts:
  - name: restrict_sender
    method: restrictChatMember
    target: [Message, CallbackQuery]
    fill:
      permissions: {struct: ChatPermissions, fields: {can_send_polls: from.is_bot}}
    doc: Restrict.
"""

RESTRICT_SENDER_BODY = """\
        if isinstance(message, Message):
            permissions = ChatPermissions(
                can_send_polls=message.from_user.is_bot if message.from_user is not None else None
            )
        else:
            permissions = ChatPermissions(can_send_polls=message.from_user.is_bot)
        return self.restrict_chat_member(
"""


def test_required_struct_differing_per_target_never_starts_at_none(tmp_path: Path) -> None:
    """A required parameter built differently per target branches with ``else``, so it stays non-optional; the long
    struct call is wrapped as ruff does."""
    source = render(SPEC, decode_overrides(RESTRICT_SENDER))["methods.py"].decode("utf-8")
    sync = _sync_part(source)
    assert RESTRICT_SENDER_BODY in sync
    assert "permissions = None" not in sync
    assert RESTRICT_SENDER_BODY.replace("return self.", "return await self.") in _async_part(source)
    path = tmp_path / "methods.py"
    path.write_text(source, encoding="utf-8", newline="\n")
    for args in (("format", "--check", "--diff"), ("check", "--no-cache")):
        result = subprocess.run(  # noqa: S603 - fixed arguments, local ruff
            [sys.executable, "-m", "ruff", *args, "--config", str(ROOT / "pyproject.toml"), str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr
