"""Tests for ``InputFile`` and multipart uploads of top-level file parameters (DEC-025), for both bots."""

from __future__ import annotations

import asyncio
import io
import json
import threading
from pathlib import Path

import httpx
import pytest
from conftest import RESPONSES, TOKEN, FakeUpload, Flavor, Part

from tgforge._generated.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from tgforge.bot import AsyncBot
from tgforge.input_file import DEFAULT_CONTENT_TYPE, DEFAULT_FILENAME, InputFile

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


@pytest.mark.parametrize(
    ("filename", "content_type"),
    [
        ("sticker.webp", "image/webp"),
        ("sticker.webm", "video/webm"),
        ("sticker.tgs", "application/x-tgsticker"),
        ("voice.ogg", "audio/ogg"),
        ("voice.oga", "audio/ogg"),
        ("voice.opus", "audio/ogg"),
        ("song.m4a", "audio/mp4"),
        ("song.mp3", "audio/mpeg"),
        ("clip.mp4", "video/mp4"),
        ("photo.JPG", "image/jpeg"),
        ("photo.png", "image/png"),
        ("anim.gif", "image/gif"),
    ],
)
def test_telegram_extensions_same_on_every_python(filename: str, content_type: str) -> None:
    assert InputFile(b"x", filename=filename).content_type == content_type


# --- AsyncBot reads uploads off the event loop (DEC-160) -------------------------------------------------------------


class _GatedStream(io.BytesIO):
    """A stream whose ``read()`` waits until ``gate`` is set and records the thread it ran in."""

    def __init__(self, data: bytes, gate: threading.Event) -> None:
        super().__init__(data)
        self.gate = gate
        self.threads: list[int] = []

    def read(self, size: int | None = -1, /) -> bytes:
        self.threads.append(threading.get_ident())
        if not self.gate.wait(timeout=10):
            raise AssertionError("read() blocked the event loop: the task that opens the gate never ran")
        return super().read(size)


def test_async_bot_reads_a_stream_off_the_event_loop() -> None:
    gate = threading.Event()
    stream = _GatedStream(PDF, gate)
    fake = FakeUpload("send_document.json")
    opened_by: list[str] = []

    async def open_gate() -> None:
        await asyncio.sleep(0)  # runs only if the loop is free while read() waits
        opened_by.append("task")
        gate.set()

    async def main() -> tuple[Message, int]:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(fake)) as bot:
            opener = asyncio.create_task(open_gate())
            message = await bot.send_document(InputFile(stream, filename="invoice.pdf"), chat_id=384719265)
            await opener
            return message, threading.get_ident()

    message, loop_thread = asyncio.run(main())
    assert isinstance(message, Message)
    assert opened_by == ["task"]
    assert stream.threads and all(thread != loop_thread for thread in stream.threads)
    assert fake.parts["document"] == Part("invoice.pdf", "application/pdf", PDF)
    assert not stream.closed


@pytest.mark.parametrize("kind", ["path", "stream", "bytes"])
def test_async_bot_reads_files_once_across_retries(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, retry_sleeps: list[float], kind: str
) -> None:
    path = tmp_path / "invoice.pdf"
    path.write_bytes(PDF)
    source = {"path": path, "stream": io.BytesIO(PDF), "bytes": PDF}[kind]
    document = InputFile(source, filename="invoice.pdf")
    reads: list[int] = []
    original = InputFile._read  # pyright: ignore[reportPrivateUsage]

    def recording_read(self: InputFile) -> bytes:
        reads.append(threading.get_ident())
        return original(self)

    monkeypatch.setattr(InputFile, "_read", recording_read)
    bodies: list[bytes] = []
    answers = [
        httpx.Response(
            429,
            json={
                "ok": False,
                "error_code": 429,
                "description": "Too Many Requests: retry after 1",
                "parameters": {"retry_after": 1},
            },
        ),
        httpx.Response(200, content=(RESPONSES / "send_document.json").read_bytes()),
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        bodies.append(request.read())
        return answers[len(bodies) - 1]

    async def main() -> int:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(handler)) as bot:
            # The same object twice: one top-level part and one nested part, still read once.
            await bot.send_document(document, chat_id=384719265, thumbnail=document)
            return threading.get_ident()

    loop_thread = asyncio.run(main())
    assert len(reads) == 1  # once across the retried request
    if kind == "bytes":
        assert reads == [loop_thread]  # in memory already: no thread needed
    else:
        assert reads[0] != loop_thread
    assert retry_sleeps == [1.0]
    assert len(bodies) == 2 and bodies[0] == bodies[1]
    assert bodies[0].count(PDF) == 2
