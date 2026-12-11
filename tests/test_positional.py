"""Tests for the argument-order rule of DEC-161 (``codegen.generator``) and its printer ``codegen.positional``."""

from __future__ import annotations

import datetime
from pathlib import Path

import pytest
from codegen.generator import (
    GenerationError,
    positional_parameters,
    positional_parts,
    render,
    rule_positional,
    shortcut_plans,
    shortcut_positional,
)
from codegen.overrides import Overrides
from codegen.overrides import load as load_overrides
from codegen.positional import main, table
from codegen.spec import Field, Method, Primitive, Spec, decode

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec" / "bot_api.json"
OVERRIDES = ROOT / "spec" / "overrides.yaml"
SNAPSHOT = ROOT / "tests" / "fixtures" / "positional.txt"

_INTEGER = Primitive(name="Integer")


def _method(name: str, *params: str) -> Method:
    """A method whose parameters are ``params`` in order, ``name?`` marking an optional one."""
    fields = tuple(
        Field(name=param.rstrip("?"), type=_INTEGER, required=not param.endswith("?"), description="")
        for param in params
    )
    return Method(name=name, description="", parameters=fields, returns=Primitive(name="True"))


def test_snapshot() -> None:
    """The whole reviewed table (every method and shortcut); after a reviewed change rewrite the snapshot with
    ``python -m codegen.positional -o tests/fixtures/positional.txt``."""
    expected = SNAPSHOT.read_bytes().decode("utf-8")
    assert table(decode(SPEC.read_bytes()), load_overrides(OVERRIDES)) == expected


def test_snapshot_counts() -> None:
    """The counts recorded in DEC-173: methods by the rule (some with no positional part) and by override."""
    spec = decode(SPEC.read_bytes())
    overrides = load_overrides(OVERRIDES)
    parts = positional_parts(spec, overrides)
    by_rule = [method.name for method in spec.methods if method.name not in overrides.positional]
    assert (len(spec.methods), len(by_rule), len(overrides.positional)) == (194, 124, 70)
    assert sum(1 for name in by_rule if not parts[name]) == 19


def test_required_flags_are_not_read() -> None:
    """The same names give the same positional part whatever Telegram marks required."""
    required = _method("sendMessage", "business_connection_id", "chat_id", "text", "parse_mode")
    optional = _method("sendMessage", "business_connection_id?", "chat_id?", "text?", "parse_mode?")
    assert rule_positional(required) == rule_positional(optional) == ("chat_id", "text")


RULE: list[tuple[Method, tuple[str, ...]]] = [
    # An optional chat_id is still first; the rest of the address part follows in spec order.
    (_method("sendMessage", "business_connection_id?", "chat_id?", "message_thread_id?", "text"), ("chat_id", "text")),
    (
        _method("forwardMessage", "chat_id", "message_thread_id?", "from_chat_id", "message_id"),
        ("chat_id", "from_chat_id", "message_id"),
    ),
    (
        _method("editEphemeralMessageText", "chat_id", "receiver_user_id", "ephemeral_message_id", "text?"),
        ("chat_id", "receiver_user_id", "ephemeral_message_id", "text"),
    ),
    (_method("deleteMessages", "chat_id", "message_ids"), ("chat_id", "message_ids")),
    # inline_message_id is never positional; beside it, chat_id / message_id follow the content (DEC-173).
    (
        _method("editMessageText", "chat_id?", "message_id?", "inline_message_id?", "text?"),
        ("text", "chat_id", "message_id"),
    ),
    (
        _method(
            "editMessageMedia", "business_connection_id?", "chat_id?", "message_id?", "inline_message_id?", "media"
        ),
        ("media", "chat_id", "message_id"),
    ),
    (
        _method("setGameScore", "user_id", "score", "chat_id?", "message_id?", "inline_message_id?"),
        ("user_id", "score", "chat_id", "message_id"),
    ),
    (
        _method("getGameHighScores", "user_id", "chat_id?", "message_id?", "inline_message_id?"),
        ("user_id", "chat_id", "message_id"),
    ),
    (_method("editMessageChecklist", "chat_id", "message_id", "checklist"), ("chat_id", "message_id", "checklist")),
    (_method("stopMessageLiveLocation", "inline_message_id?", "reply_markup?"), ()),
    # message_thread_id is positional only in a ForumTopic method.
    (_method("closeForumTopic", "chat_id", "message_thread_id"), ("chat_id", "message_thread_id")),
    (_method("sendChatAction", "chat_id", "message_thread_id?", "action"), ("chat_id", "action")),
    # business_connection_id only without chat_id / user_id.
    (_method("getBusinessAccountStarBalance", "business_connection_id"), ("business_connection_id",)),
    (_method("pinChatMessage", "business_connection_id?", "chat_id", "message_id"), ("chat_id", "message_id")),
    (_method("verifyUser", "business_connection_id?", "user_id"), ("user_id",)),
    # Any *_query_id is an address.
    (_method("answerCallbackQuery", "callback_query_id", "text?"), ("callback_query_id",)),
    (_method("answerChatJoinRequestQuery", "chat_join_request_query_id", "result"), ("chat_join_request_query_id",)),
    # The content part: the trailing words, longest match first.
    (_method("sendVideoNote", "chat_id", "note", "video_note"), ("chat_id", "video_note")),
    (_method("sendVideo", "chat_id", "video", "video_note"), ("chat_id", "video")),
    (_method("setChatTitle", "chat_id", "title"), ("chat_id", "title")),
    (_method("setMyCommands", "commands", "scope?"), ("commands",)),
    (
        _method("editMessageReplyMarkup", "chat_id?", "message_id?", "reply_markup?"),
        ("chat_id", "message_id", "reply_markup"),
    ),
    # The verb alone never matches.
    (_method("close", "close"), ()),
    # text for ...Message / ...Text with no parameter named by the trailing words; nothing otherwise.
    (_method("sendRichMessage", "chat_id", "rich_message", "text?"), ("chat_id", "rich_message")),
    (_method("sendMessage", "chat_id", "text"), ("chat_id", "text")),
    (_method("forwardMessage", "chat_id", "message_id"), ("chat_id", "message_id")),
    (_method("getChat", "chat_id", "text?"), ("chat_id",)),
    (_method("getMe"), ()),
]


@pytest.mark.parametrize(("method", "expected"), RULE, ids=[method.name for method, _ in RULE])
def test_rule(method: Method, expected: tuple[str, ...]) -> None:
    assert rule_positional(method) == expected


def _defaults(method: Method, names: tuple[str, ...]) -> list[tuple[str, bool]]:
    return [(item.python_name, item.default) for item in positional_parameters(method, names)]


def test_defaults_only_when_every_later_one_is_optional() -> None:
    send = _method("sendMessage", "chat_id?", "text")
    assert _defaults(send, ("chat_id", "text")) == [("chat_id", False), ("text", False)]
    edit = _method("editMessageText", "chat_id?", "message_id?", "inline_message_id?", "text?")
    assert _defaults(edit, ("text", "chat_id", "message_id")) == [
        ("text", True),
        ("chat_id", True),
        ("message_id", True),
    ]
    media = _method("editMessageMedia", "chat_id?", "message_id?", "inline_message_id?", "media")
    assert _defaults(media, ("media", "chat_id", "message_id")) == [
        ("media", False),
        ("chat_id", True),
        ("message_id", True),
    ]
    # An optional parameter before a required one has no default.
    location = _method("sendLocation", "chat_id?", "latitude", "longitude")
    assert _defaults(location, ("chat_id", "latitude", "longitude")) == [
        ("chat_id", False),
        ("latitude", False),
        ("longitude", False),
    ]
    # The override's order, not the spec's, decides (from is renamed in Python).
    ordered = _method("setStickerSetThumbnail", "name", "from", "thumbnail?", "format")
    assert _defaults(ordered, ("name", "from", "format", "thumbnail")) == [
        ("name", False),
        ("from_user", False),
        ("format", False),
        ("thumbnail", True),
    ]


def _spec(*methods: Method) -> Spec:
    return Spec(version="1.0", release_date=datetime.date(2026, 1, 1), methods=methods)


def test_override_replaces_the_rule() -> None:
    spec = _spec(_method("sendLocation", "chat_id?", "latitude", "longitude", "heading?"), _method("getMe"))
    overrides = Overrides(positional={"sendLocation": ("chat_id", "latitude", "longitude")})
    assert positional_parts(spec, overrides) == {"sendLocation": ("chat_id", "latitude", "longitude"), "getMe": ()}
    assert positional_parts(spec, Overrides()) == {"sendLocation": ("chat_id",), "getMe": ()}


def test_override_may_empty_the_positional_part() -> None:
    spec = _spec(_method("sendMessage", "chat_id", "text"))
    assert positional_parts(spec, Overrides(positional={"sendMessage": ()})) == {"sendMessage": ()}


def test_shortcut_takes_what_the_object_does_not_fill() -> None:
    spec = decode(SPEC.read_bytes())
    overrides = load_overrides(OVERRIDES)
    parts = positional_parts(spec, overrides)
    plans = {plan.name: plan for plan in shortcut_plans(spec, overrides)}
    assert shortcut_positional(plans["reply_to"], parts["sendMessage"]) == ("text",)
    assert shortcut_positional(plans["edit_text"], parts["editMessageText"]) == ("text",)
    assert shortcut_positional(plans["forward"], parts["forwardMessage"]) == ("chat_id",)
    assert shortcut_positional(plans["answer_callback"], parts["answerCallbackQuery"]) == ("text",)
    assert shortcut_positional(plans["delete"], parts["deleteMessage"]) == ()


def test_shortcut_skips_omitted() -> None:
    spec = decode(SPEC.read_bytes())
    overrides = load_overrides(OVERRIDES)
    plans = {plan.name: plan for plan in shortcut_plans(spec, overrides)}
    names = ("chat_id", "message_id", "inline_message_id", "text")
    assert shortcut_positional(plans["edit_text"], names) == ("text",)


def test_render_checks_the_overrides() -> None:
    """``python -m codegen`` fails on a bad override although nothing is rendered from the table yet."""
    spec = decode(SPEC.read_bytes())
    with pytest.raises(GenerationError, match="positional.sendMessage: the rule already gives"):
        render(spec, Overrides(positional={"sendMessage": ("chat_id", "text")}))


def test_printer(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "table.txt"
    assert main(["-o", str(out)]) == 0
    assert out.read_bytes() == SNAPSHOT.read_bytes()
    assert main([]) == 0
    assert capsys.readouterr().out.splitlines()[7].split() == ["sendMessage", "rule", "send_message(chat_id?,", "text)"]


def test_printer_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    bad = tmp_path / "overrides.yaml"
    bad.write_text("positional:\n  sendMessage: [chat_id, text]\n", encoding="utf-8")
    assert main(["--overrides", str(bad)]) == 1
    assert "the rule already gives ['chat_id', 'text']" in capsys.readouterr().err
