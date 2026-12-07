"""Tests for ``InputFile`` and multipart uploads of top-level file parameters (DEC-025), for ``Bot`` and ``SyncBot``."""

from __future__ import annotations

import email.parser
import email.policy
import io
import json
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path

import httpx
import pytest
from conftest import Flavor

from tgforge._generated.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from tgforge.input_file import DEFAULT_CONTENT_TYPE, DEFAULT_FILENAME, InputFile

RESPONSES = Path(__file__).parent / "fixtures" / "responses"

PHOTO = b"\x89PNG\r\n\x1a\n fake photo bytes \x00\xff"
PDF = b"%PDF-1.7 fake invoice\r\n--not-a-boundary--\r\n"
THUMB = b"\xff\xd8\xff\xe0 fake jpeg thumbnail"


# --- InputFile -------------------------------------------------------------------------------------------------------


def test_from_path(tmp_path: Path) -> None:
    path = tmp_path / "cat.png"
    path.write_bytes(PHOTO)
    for source in (path, str(path)):
        file = InputFile(source)
        assert file.filename == "cat.png"
        assert file.content_type == "image/png"
        assert file._read() == PHOTO


def test_path_is_read_when_sent(tmp_path: Path) -> None:
    path = tmp_path / "report.txt"
    path.write_bytes(b"old")
    file = InputFile(path)
    path.write_bytes(b"new")
    assert file._read() == b"new"


def test_missing_path_fails_at_once(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="plain str"):
        InputFile(tmp_path / "missing.jpg")
    with pytest.raises(FileNotFoundError):
        InputFile("AgACAgIAAxkDAAIQDWc0aX5v")  # a file_id is not a path
    with pytest.raises(FileNotFoundError):
        InputFile(tmp_path)  # a directory


def test_from_bytes() -> None:
    for source in (PHOTO, bytearray(PHOTO), memoryview(PHOTO)):
        file = InputFile(source)
        assert file.filename == DEFAULT_FILENAME == "file"
        assert file.content_type == DEFAULT_CONTENT_TYPE == "application/octet-stream"
        assert file._read() == PHOTO


def test_bytes_are_copied() -> None:
    buffer = bytearray(b"abc")
    file = InputFile(buffer, filename="a.txt")
    buffer[:] = b"xyz"
    assert file._read() == b"abc"


def test_explicit_filename_and_content_type(tmp_path: Path) -> None:
    file = InputFile(PHOTO, filename="cat.jpg")
    assert (file.filename, file.content_type) == ("cat.jpg", "image/jpeg")
    file = InputFile(PHOTO, filename="cat.jpg", content_type="image/webp")
    assert (file.filename, file.content_type) == ("cat.jpg", "image/webp")
    path = tmp_path / "cat.png"
    path.write_bytes(PHOTO)
    assert InputFile(path, filename="other.pdf").filename == "other.pdf"
    assert InputFile(path, filename="other.pdf").content_type == "application/pdf"
    assert InputFile(PHOTO, filename="data.unknown-ext").content_type == DEFAULT_CONTENT_TYPE


def test_stream_is_read_when_sent_and_left_open() -> None:
    stream = io.BytesIO(b"skip:" + PHOTO)
    stream.seek(5)
    file = InputFile(stream)
    assert file.filename == DEFAULT_FILENAME
    assert stream.tell() == 5  # not read yet
    assert file._read() == PHOTO
    assert not stream.closed


def test_stream_name_gives_filename(tmp_path: Path) -> None:
    path = tmp_path / "invoice.pdf"
    path.write_bytes(PDF)
    with path.open("rb") as stream:
        file = InputFile(stream)
        assert (file.filename, file.content_type) == ("invoice.pdf", "application/pdf")
        assert file._read() == PDF
        assert not stream.closed


def test_text_stream_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(TypeError, match="binary mode"):
        InputFile(io.StringIO("text"))
    path = tmp_path / "a.txt"
    path.write_text("text")
    with path.open() as stream, pytest.raises(TypeError, match="binary mode"):
        InputFile(stream)


def test_stream_returning_text_fails_when_read() -> None:
    class Odd:
        def read(self) -> str:
            return "text"

    with pytest.raises(TypeError, match="not bytes"):
        InputFile(Odd())._read()  # type: ignore[arg-type]


def test_unsupported_source() -> None:
    with pytest.raises(TypeError, match="got int"):
        InputFile(42)  # type: ignore[arg-type]


def test_repr_has_no_contents() -> None:
    assert repr(InputFile(PHOTO, filename="cat.png")) == "InputFile(filename='cat.png', content_type='image/png')"


# --- multipart over the fake HTTP layer ------------------------------------------------------------------------------


@dataclass
class Part:
    filename: str | None
    content_type: str | None
    content: bytes


class FakeUpload:
    """Answers with a recorded JSON file and keeps the requests (multipart bodies read in full)."""

    def __init__(self, answer: str) -> None:
        self.answer = answer
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        request.read()
        self.requests.append(request)
        body = (RESPONSES / self.answer).read_bytes()
        return httpx.Response(200, content=body, headers={"Content-Type": "application/json"})

    @property
    def parts(self) -> dict[str, Part]:
        """The multipart body of the single request: form field name → part."""
        assert len(self.requests) == 1
        request = self.requests[0]
        content_type = request.headers["content-type"]
        assert content_type.startswith("multipart/form-data; boundary=")
        raw = f"Content-Type: {content_type}\r\n\r\n".encode() + request.content
        message = email.parser.BytesParser(policy=email.policy.HTTP).parsebytes(raw)
        assert isinstance(message, EmailMessage)
        assert message.is_multipart()
        parts: dict[str, Part] = {}
        for part in message.iter_parts():
            assert isinstance(part, EmailMessage)
            name = part.get_param("name", header="content-disposition")
            assert isinstance(name, str)
            assert name not in parts
            filename = part.get_filename()
            payload = part.get_payload(decode=True)
            assert isinstance(payload, bytes)
            parts[name] = Part(filename, part.get("content-type") if filename else None, payload)
        return parts

    def fields(self) -> dict[str, str]:
        """Parts without a filename, as text."""
        return {name: part.content.decode() for name, part in self.parts.items() if part.filename is None}


@pytest.mark.parametrize("kind", ["path", "bytes", "stream"])
def test_send_photo(flavor: Flavor, tmp_path: Path, kind: str) -> None:
    path = tmp_path / "parcel.png"
    path.write_bytes(PHOTO)
    stream = io.BytesIO(PHOTO)
    source = {"path": path, "bytes": PHOTO, "stream": stream}[kind]
    photo = InputFile(source, filename="parcel.png") if kind != "path" else InputFile(source)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Track", callback_data="track:17")]])
    fake = FakeUpload("send_photo.json")

    message = flavor.run_one(
        fake,
        lambda bot: bot.send_photo(
            photo,
            chat_id=384719265,
            caption="Order #17: packed",
            has_spoiler=False,
            disable_notification=True,
            reply_markup=keyboard,
        ),
    )

    assert isinstance(message, Message)
    assert message.photo is not None and len(message.photo) == 2
    request = fake.requests[0]
    assert request.url.path.endswith("/sendPhoto")
    parts = fake.parts
    assert parts["photo"] == Part("parcel.png", "image/png", PHOTO)
    assert fake.fields() == {
        "chat_id": "384719265",
        "caption": "Order #17: packed",
        "has_spoiler": "false",
        "disable_notification": "true",
        "reply_markup": '{"inline_keyboard":[[{"text":"Track","callback_data":"track:17"}]]}',
    }
    assert json.loads(fake.fields()["reply_markup"]) == {
        "inline_keyboard": [[{"text": "Track", "callback_data": "track:17"}]]
    }
    if kind == "stream":
        assert not stream.closed


def test_send_document_with_thumbnail(flavor: Flavor, tmp_path: Path) -> None:
    path = tmp_path / "invoice-17.pdf"
    path.write_bytes(PDF)
    fake = FakeUpload("send_document.json")

    with path.open("rb") as stream:
        message = flavor.run_one(
            fake,
            lambda bot: bot.send_document(
                InputFile(stream),
                chat_id="@order_desk",
                thumbnail=InputFile(THUMB, filename="thumb.jpg"),
                caption="Invoice for order #17",
            ),
        )
        assert not stream.closed

    assert isinstance(message, Message)
    assert message.document is not None and message.document.file_name == "invoice-17.pdf"
    parts = fake.parts
    assert parts["document"] == Part("invoice-17.pdf", "application/pdf", PDF)
    assert parts["thumbnail"] == Part("thumb.jpg", "image/jpeg", THUMB)
    assert fake.fields() == {"chat_id": "@order_desk", "caption": "Invoice for order #17"}


def test_file_id_and_url_stay_json(flavor: Flavor) -> None:
    fake = FakeUpload("send_photo.json")
    flavor.run_one(fake, lambda bot: bot.send_photo("https://example.com/parcel.png", chat_id=384719265))
    request = fake.requests[0]
    assert request.headers["content-type"] == "application/json"
    assert json.loads(request.content) == {"chat_id": 384719265, "photo": "https://example.com/parcel.png"}
