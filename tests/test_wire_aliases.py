"""Tests for the ``wire_aliases`` section of ``spec/overrides.yaml`` (DEC-190): a parameter also sent under a further
wire name, as ``repost_story`` sends ``from_story_id`` as ``story_id`` too."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from codegen.generator import GenerationError, render, wire_alias_parts
from codegen.overrides import OverridesError, decode, load
from codegen.spec import decode as decode_spec
from conftest import Flavor

from tgforge._generated.types import Story
from tgforge.testing import AsyncMockBot, MockBot

ROOT = Path(__file__).resolve().parents[1]
SPEC = decode_spec((ROOT / "spec" / "bot_api.json").read_bytes())
STORY = {"chat": {"id": 384719265, "type": "private", "first_name": "Ann"}, "id": 9}
SENT = {
    "business_connection_id": "biz-1",
    "from_chat_id": 271828182,
    "from_story_id": 7,
    "story_id": 7,
    "active_period": 86400,
}


class Recorder:
    """Answers every request with a Story and keeps the requests."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        return httpx.Response(200, json={"ok": True, "result": STORY})


def test_committed_file_aliases_repost_story() -> None:
    assert load(ROOT / "spec" / "overrides.yaml").wire_aliases == {"repostStory": {"from_story_id": ("story_id",)}}


def test_repost_story_sends_the_story_id_under_both_names(flavor: Flavor) -> None:
    fake = Recorder()
    story = flavor.run_one(fake, lambda bot: bot.repost_story("biz-1", 271828182, 7, 86400))
    assert isinstance(story, Story) and story.id == 9
    (request,) = fake.requests
    assert request.url.path.endswith("/repostStory")
    assert request.headers["content-type"] == "application/json"
    assert json.loads(request.content) == SENT


def test_repost_story_keeps_the_documented_signature() -> None:
    with pytest.raises(TypeError):
        MockBot("123:abc").repost_story("biz-1", 271828182, story_id=7, active_period=86400)  # type: ignore[call-arg]


def test_mock_bots_record_both_names() -> None:
    bot = MockBot("123:abc")
    bot.set_answer("repost_story", STORY)
    bot.repost_story("biz-1", 271828182, 7, 86400)
    assert bot.calls[-1].method == "repost_story"
    assert bot.calls[-1].params == SENT

    async def main() -> dict[str, Any]:
        async_bot = AsyncMockBot("123:abc")
        async_bot.set_answer("repost_story", STORY)
        await async_bot.repost_story("biz-1", 271828182, 7, 86400)
        return async_bot.calls[-1].params

    assert asyncio.run(main()) == SENT


def test_generated_entry_follows_its_parameter() -> None:
    """Every alias is one more entry of ``params``, right after its parameter: a plain value, so a multipart request
    (a method with a file) carries it as a form field as it carries the parameter."""
    overrides = decode("wire_aliases:\n  sendDocument:\n    caption: [text, comment]\n")
    code = render(SPEC, overrides)["methods.py"].decode()
    assert code.count('"caption": caption,\n            "text": caption,\n            "comment": caption,\n') == 2
    plain = render(SPEC, decode("{}"))["methods.py"].decode()
    assert '"story_id": from_story_id' not in plain


def test_decodes() -> None:
    content = "wire_aliases:\n  repostStory:\n    from_story_id: [story_id]\n"
    assert decode(content).wire_aliases == {"repostStory": {"from_story_id": ("story_id",)}}
    assert decode("{}").wire_aliases == {}


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("wire_aliases:\n  repost_story:\n    a: [b]\n", "wire_aliases.repost_story: a Bot API method name"),
        ("wire_aliases:\n  repostStory: {}\n", "wire_aliases.repostStory: map at least one parameter"),
        ("wire_aliases:\n  repostStory:\n    fromStoryId: [b]\n", "'fromStoryId' is not a parameter name"),
        ("wire_aliases:\n  repostStory:\n    from_story_id: []\n", "give at least one further wire name"),
        ("wire_aliases:\n  repostStory:\n    from_story_id: [storyId]\n", "'storyId' is not a wire name"),
        ("wire_aliases:\n  repostStory:\n    from_story_id: [from_story_id]\n", "is the parameter's own name"),
        ("wire_aliases:\n  repostStory:\n    a: [x]\n    b: [x]\n", "wire_aliases.repostStory.b: x given twice"),
        ("wire_aliases:\n  repostStory:\n    a: [x, x]\n", "wire_aliases.repostStory.a: x given twice"),
    ],
)
def test_validation_errors(content: str, message: str) -> None:
    with pytest.raises(OverridesError) as caught:
        decode(content)
    assert message in str(caught.value)


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("wire_aliases:\n  repostPigeon:\n    a: [b]\n", "wire_aliases.repostPigeon: unknown Bot API method"),
        ("wire_aliases:\n  repostStory:\n    story: [b]\n", "repostStory: repostStory has no parameter story"),
        (
            "wire_aliases:\n  repostStory:\n    from_story_id: [from_chat_id]\n",
            "wire_aliases.repostStory.from_story_id: from_chat_id is a parameter of repostStory; remove the alias",
        ),
    ],
)
def test_spec_errors(content: str, message: str) -> None:
    """The checks that need the spec run in the generator, on every regeneration: a Bot API update that renames or
    removes the parameter, or documents the name the server reads, fails instead of dropping the alias."""
    with pytest.raises(GenerationError) as caught:
        wire_alias_parts(SPEC, decode(content))
    assert message in str(caught.value)
