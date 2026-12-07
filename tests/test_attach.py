"""Tests for ``attach://`` uploads: ``InputFile`` nested in params (DEC-027), for ``Bot`` and ``AsyncBot``."""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any, Literal

import pytest
from conftest import FakeUpload, Flavor, Part

from tgforge._generated.types import InputMediaPhoto, InputMediaVideo, InputSticker, Message
from tgforge.input_file import InputFile

PHOTO_FRONT = b"\x89PNG\r\n\x1a\n front of the parcel \x00\xff"
PHOTO_BACK = b"\x89PNG\r\n\x1a\n back of the parcel \x01\xfe"
VIDEO = b"\x00\x00\x00\x18ftypmp42 fake unboxing video"
THUMB = b"\xff\xd8\xff\xe0 fake jpeg thumbnail"
STICKER_A = b"RIFF fake webp sticker A"
STICKER_B = b"RIFF fake webp sticker B"
FILE_ID = "AgACAgIAAxkDAAIQDWc0aX5v1Qp8sT2kHf3nYb7uRjLmAAJx5DEbQ2mJSZr0aQAB"


def test_send_media_group(flavor: Flavor, tmp_path: Path) -> None:
    front = tmp_path / "front.png"
    front.write_bytes(PHOTO_FRONT)
    fake = FakeUpload("send_media_group.json")

    messages = flavor.run_one(
        fake,
        lambda bot: bot.send_media_group(
            384719265,
            [
                InputMediaPhoto(media=InputFile(front), caption="Order #17: front and back"),
                InputMediaPhoto(media=InputFile(PHOTO_BACK, filename="back.png")),
                InputMediaPhoto(media=FILE_ID),
            ],
            disable_notification=True,
        ),
    )

    assert [type(m) for m in messages] == [Message, Message, Message]
    assert fake.requests[0].url.path.endswith("/sendMediaGroup")
    parts = fake.parts
    assert parts["file1"] == Part("front.png", "image/png", PHOTO_FRONT)
    assert parts["file2"] == Part("back.png", "image/png", PHOTO_BACK)
    fields = fake.fields()
    assert set(parts) == {"file1", "file2", *fields}
    assert fields.keys() == {"chat_id", "media", "disable_notification"}
    assert fields["chat_id"] == "384719265"
    assert fields["disable_notification"] == "true"
    assert json.loads(fields["media"]) == [
        {"type": "photo", "media": "attach://file1", "caption": "Order #17: front and back"},
        {"type": "photo", "media": "attach://file2"},
        {"type": "photo", "media": FILE_ID},
    ]


def test_edit_message_media(flavor: Flavor, tmp_path: Path) -> None:
    video = tmp_path / "unboxing.mp4"
    video.write_bytes(VIDEO)
    fake = FakeUpload("edit_message_media.json")

    message = flavor.run_one(
        fake,
        lambda bot: bot.edit_message_media(
            InputMediaVideo(
                media=InputFile(video),
                thumbnail=InputFile(THUMB, filename="thumb.jpg"),
                caption="Order #17: unboxing",
                supports_streaming=True,
            ),
            chat_id=384719265,
            message_id=4109,
        ),
    )

    assert isinstance(message, Message)
    assert message.video is not None and message.video.file_name == "unboxing.mp4"
    parts = fake.parts
    assert parts["file1"] == Part("unboxing.mp4", "video/mp4", VIDEO)
    assert parts["file2"] == Part("thumb.jpg", "image/jpeg", THUMB)
    fields = fake.fields()
    assert fields.keys() == {"chat_id", "message_id", "media"}
    assert json.loads(fields["media"]) == {
        "type": "video",
        "media": "attach://file1",
        "thumbnail": "attach://file2",
        "caption": "Order #17: unboxing",
        "supports_streaming": True,
    }


def test_create_new_sticker_set(flavor: Flavor, tmp_path: Path) -> None:
    path = tmp_path / "parcel.webp"
    path.write_bytes(STICKER_A)
    fake = FakeUpload("create_new_sticker_set.json")

    result = flavor.run_one(
        fake,
        lambda bot: bot.create_new_sticker_set(
            384719265,
            "parcels_by_order_desk_bot",
            "Parcels",
            [
                InputSticker(sticker=InputFile(path), format="static", emoji_list=["📦"]),
                InputSticker(
                    sticker=InputFile(io.BytesIO(STICKER_B), filename="truck.webp"), format="static", emoji_list=["🚚"]
                ),
                InputSticker(sticker=FILE_ID, format="static", emoji_list=["✅"]),
            ],
        ),
    )

    assert result is True
    parts = fake.parts
    assert parts["file1"] == Part("parcel.webp", "image/webp", STICKER_A)
    assert parts["file2"] == Part("truck.webp", "image/webp", STICKER_B)
    fields = fake.fields()
    assert fields.keys() == {"user_id", "name", "title", "stickers"}
    assert fields["name"] == "parcels_by_order_desk_bot"
    assert json.loads(fields["stickers"]) == [
        {"sticker": "attach://file1", "format": "static", "emoji_list": ["📦"]},
        {"sticker": "attach://file2", "format": "static", "emoji_list": ["🚚"]},
        {"sticker": FILE_ID, "format": "static", "emoji_list": ["✅"]},
    ]


def test_same_input_file_is_sent_once(flavor: Flavor) -> None:
    stream = io.BytesIO(PHOTO_FRONT)
    photo = InputFile(stream, filename="front.png")
    fake = FakeUpload("send_media_group.json")

    flavor.run_one(
        fake,
        lambda bot: bot.send_media_group(
            384719265,
            [InputMediaPhoto(media=photo), InputMediaPhoto(media=InputFile(PHOTO_BACK)), InputMediaPhoto(media=photo)],
        ),
    )

    parts = fake.parts
    assert parts["file1"] == Part("front.png", "image/png", PHOTO_FRONT)  # the stream was read once, in full
    assert parts["file2"] == Part("file", "application/octet-stream", PHOTO_BACK)
    assert parts.keys() == {"file1", "file2", "chat_id", "media"}
    assert [m["media"] for m in json.loads(fake.fields()["media"])] == [
        "attach://file1",
        "attach://file2",
        "attach://file1",
    ]
    assert not stream.closed


def _raw_call(params: dict[str, Any]) -> Any:
    """A call of ``_call`` with hand-made params (names a generated method cannot produce)."""
    return lambda bot: bot._call("sendMediaGroup", params, Literal[True])


def test_names_do_not_clash_with_parameters(flavor: Flavor) -> None:
    first, second = InputFile(PHOTO_FRONT), InputFile(PHOTO_BACK)
    fake = FakeUpload("create_new_sticker_set.json")

    media = [InputMediaPhoto(media=first), InputMediaPhoto(media=second)]
    flavor.run_one(fake, _raw_call({"file1": "a field", "file3": 3, "media": media}))

    parts = fake.parts
    assert parts["file2"].content == PHOTO_FRONT
    assert parts["file4"].content == PHOTO_BACK
    fields = fake.fields()
    assert fields["file1"] == "a field"
    assert fields["file3"] == "3"
    assert [m["media"] for m in json.loads(fields["media"])] == ["attach://file2", "attach://file4"]


def test_top_level_file_used_nested_is_sent_once(flavor: Flavor) -> None:
    thumb = InputFile(THUMB, filename="thumb.jpg")
    fake = FakeUpload("create_new_sticker_set.json")

    flavor.run_one(fake, _raw_call({"thumbnail": thumb, "media": [InputMediaVideo(media=FILE_ID, thumbnail=thumb)]}))

    parts = fake.parts
    assert parts.keys() == {"thumbnail", "media"}
    assert parts["thumbnail"] == Part("thumb.jpg", "image/jpeg", THUMB)
    assert json.loads(fake.fields()["media"]) == [
        {"type": "video", "media": FILE_ID, "thumbnail": "attach://thumbnail"}
    ]


def test_without_files_the_body_stays_json(flavor: Flavor) -> None:
    fake = FakeUpload("send_media_group.json")

    flavor.run_one(
        fake,
        lambda bot: bot.send_media_group(
            384719265, [InputMediaPhoto(media=FILE_ID), InputMediaPhoto(media="https://example.com/back.png")]
        ),
    )

    request = fake.requests[0]
    assert request.headers["content-type"] == "application/json"
    assert json.loads(request.content) == {
        "chat_id": 384719265,
        "media": [{"type": "photo", "media": FILE_ID}, {"type": "photo", "media": "https://example.com/back.png"}],
    }


def test_other_objects_are_still_not_encodable(flavor: Flavor) -> None:
    fake = FakeUpload("create_new_sticker_set.json")
    with pytest.raises(TypeError, match="Encoding objects of type object is unsupported"):
        flavor.run_one(fake, _raw_call({"media": [object()]}))
    with pytest.raises(TypeError, match="Encoding objects of type object is unsupported"):
        flavor.run_one(fake, _raw_call({"photo": InputFile(PHOTO_FRONT), "media": [object()]}))
    assert fake.requests == []


def test_one_stream_as_two_top_level_parameters(flavor: Flavor) -> None:
    stream = io.BytesIO(THUMB)
    file = InputFile(stream, filename="thumb.jpg")
    fake = FakeUpload("send_document.json")

    flavor.run_one(fake, lambda bot: bot.send_document(file, chat_id=384719265, thumbnail=file))

    parts = fake.parts
    assert parts["document"] == Part("thumb.jpg", "image/jpeg", THUMB)
    assert parts["thumbnail"] == Part("thumb.jpg", "image/jpeg", THUMB)  # the stream was read once, used twice
    assert parts.keys() == {"document", "thumbnail", "chat_id"}
    assert not stream.closed
