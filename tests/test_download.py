"""``bot.download()`` (DEC-091, DEC-111) on both bots over ``httpx.MockTransport``: bytes or ``save_to=``, ``getFile``
only when needed, errors, connect and flood retries (DEC-136), and the token kept out of everything (DEC-032)."""

from __future__ import annotations

import asyncio
import io
import logging
import traceback
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import TOKEN, Flavor

from tgforge._generated.errors import NotFound, TooManyRequests
from tgforge._generated.types import Document, File, PhotoSize
from tgforge.transport import _HTTP_LOGGERS, BadResponse, NetworkError, TimedOut

RESPONSES = Path(__file__).parent / "fixtures" / "responses"
GET_FILE = (RESPONSES / "get_file.json").read_bytes()  # file_path "photos/file_7.jpg"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/photos/file_7.jpg"
SECRET = TOKEN.split(":")[1]
CONTENT = bytes(range(256)) * 700  # 179,200 bytes: three chunks of 64 KiB


class FileServer:
    """Answers ``getFile`` with the recorded fixture and a file URL with ``body`` (or ``status`` and ``error``)."""

    def __init__(
        self, body: bytes = CONTENT, *, status: int = 200, error: bytes | None = None, stream: Any = None
    ) -> None:
        self.body = body
        self.status = status
        self.error = error
        self.stream = stream
        self.requests: list[tuple[str, str]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append((request.method, str(request.url)))
        if request.url.path.endswith("/getFile"):
            return httpx.Response(200, content=GET_FILE, headers={"Content-Type": "application/json"})
        if self.stream is not None:
            return httpx.Response(200, stream=self.stream)
        if self.status != 200:
            return httpx.Response(self.status, content=self.error or b"")
        return httpx.Response(200, content=self.body)

    @property
    def methods(self) -> list[str]:
        return [url.rsplit("/", 1)[-1] if "/file/" not in url else "FILE" for _, url in self.requests]


class BrokenStream(httpx.SyncByteStream, httpx.AsyncByteStream):
    """A body that sends one chunk and then loses the connection."""

    def __iter__(self) -> Iterator[bytes]:
        yield CONTENT[:1000]
        raise httpx.ReadError(f"connection lost reading {FILE_URL}")

    async def __aiter__(self) -> AsyncIterator[bytes]:
        yield CONTENT[:1000]
        raise httpx.ReadError(f"connection lost reading {FILE_URL}")


class Writes(io.BytesIO):
    """A ``BytesIO`` that records the size of each write."""

    def __init__(self) -> None:
        super().__init__()
        self.sizes: list[int] = []

    def write(self, data: Any) -> int:
        self.sizes.append(len(data))
        return super().write(data)


class Sink:
    """A binary file object that is not an ``io`` class: only ``write``."""

    def __init__(self) -> None:
        self.chunks: list[bytes] = []

    def write(self, data: bytes) -> int:
        self.chunks.append(data)
        return len(data)


PHOTO = PhotoSize(file_id="AgACAgIAAxkBAAIBY2c", file_unique_id="AQADc7sxG", width=90, height=90)


def _run(flavor: Flavor, server: FileServer, call: Any, **bot_kwargs: Any) -> Any:
    return flavor.run_one(server, call, **bot_kwargs)


# --- what is downloaded ---------------------------------------------------------------------------------------------


def test_by_file_id(flavor: Flavor) -> None:
    server = FileServer()
    assert _run(flavor, server, lambda bot: bot.download("AgACAgIAAxkBAAIBY2c")) == CONTENT
    assert server.methods == ["getFile", "FILE"]
    assert server.requests[1] == ("GET", FILE_URL)


def test_by_photo_size(flavor: Flavor) -> None:
    server = FileServer()
    assert _run(flavor, server, lambda bot: bot.download(PHOTO)) == CONTENT
    assert server.methods == ["getFile", "FILE"]


def test_by_document(flavor: Flavor) -> None:
    document = Document(file_id="AgACAgIAAxkBAAIBY2c", file_unique_id="AQADc7sxG")
    assert _run(flavor, FileServer(), lambda bot: bot.download(document)) == CONTENT


def test_by_file_makes_no_second_get_file(flavor: Flavor) -> None:
    server = FileServer()
    file = File(file_id="x", file_unique_id="y", file_path="documents/file_1.pdf")
    assert _run(flavor, server, lambda bot: bot.download(file)) == CONTENT
    assert server.requests == [("GET", f"https://api.telegram.org/file/bot{TOKEN}/documents/file_1.pdf")]


def test_file_without_a_path_gets_one(flavor: Flavor) -> None:
    server = FileServer()
    file = File(file_id="AgACAgIAAxkBAAIBY2c", file_unique_id="y")
    assert _run(flavor, server, lambda bot: bot.download(file)) == CONTENT
    assert server.methods == ["getFile", "FILE"]


def test_base_url_and_quoted_path(flavor: Flavor) -> None:
    server = FileServer()
    file = File(file_id="x", file_unique_id="y", file_path="music/a b#1.mp3")
    _run(flavor, server, lambda bot: bot.download(file), base_url="http://localhost:8081/")
    assert server.requests == [("GET", f"http://localhost:8081/file/bot{TOKEN}/music/a%20b%231.mp3")]


def test_empty_file(flavor: Flavor) -> None:
    assert _run(flavor, FileServer(b""), lambda bot: bot.download(PHOTO)) == b""


# --- save_to= -------------------------------------------------------------------------------------------------------


def test_to_a_path_in_chunks(flavor: Flavor, tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    assert _run(flavor, FileServer(), lambda bot: bot.download(PHOTO, save_to=target)) is None
    assert target.read_bytes() == CONTENT
    assert [p.name for p in tmp_path.iterdir()] == ["photo.jpg"]


def test_to_a_str_path_replaces_an_existing_file(flavor: Flavor, tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    target.write_bytes(b"old")
    _run(flavor, FileServer(), lambda bot: bot.download(PHOTO, save_to=str(target)))
    assert target.read_bytes() == CONTENT


def test_to_a_bytes_io_in_chunks(flavor: Flavor) -> None:
    out = Writes()
    assert _run(flavor, FileServer(), lambda bot: bot.download(PHOTO, save_to=out)) is None
    assert out.getvalue() == CONTENT
    assert out.sizes == [65536, 65536, len(CONTENT) - 2 * 65536]


def test_to_any_binary_writer(flavor: Flavor) -> None:
    out = Sink()
    _run(flavor, FileServer(), lambda bot: bot.download(PHOTO, save_to=out))
    assert b"".join(out.chunks) == CONTENT
    assert len(out.chunks) == 3


def test_to_an_open_file(flavor: Flavor, tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    with target.open("wb") as out:
        _run(flavor, FileServer(), lambda bot: bot.download(PHOTO, save_to=out))
    assert target.read_bytes() == CONTENT


def test_failed_body_leaves_no_file_at_the_path(flavor: Flavor, tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    with pytest.raises(NetworkError, match="ReadError") as info:
        _run(flavor, FileServer(stream=BrokenStream()), lambda bot: bot.download(PHOTO, save_to=target))
    assert info.value.method == "download"
    assert list(tmp_path.iterdir()) == []


def test_failed_body_keeps_an_existing_file(flavor: Flavor, tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    target.write_bytes(b"old")
    with pytest.raises(NetworkError):
        _run(flavor, FileServer(stream=BrokenStream()), lambda bot: bot.download(PHOTO, save_to=target))
    assert [p.name for p in tmp_path.iterdir()] == ["photo.jpg"]
    assert target.read_bytes() == b"old"


def test_error_answer_creates_no_file(flavor: Flavor, tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    server = FileServer(status=404, error=b'{"ok":false,"error_code":404,"description":"Not Found"}')
    with pytest.raises(NotFound):
        _run(flavor, server, lambda bot: bot.download(PHOTO, save_to=target))
    assert list(tmp_path.iterdir()) == []


def test_missing_directory_is_an_os_error(flavor: Flavor, tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        _run(flavor, FileServer(), lambda bot: bot.download(PHOTO, save_to=tmp_path / "no" / "photo.jpg"))


def test_cancelled_async_download_removes_the_part_file(tmp_path: Path) -> None:
    from tgforge import AsyncBot

    started = asyncio.Event()

    class SlowStream(httpx.AsyncByteStream):
        async def __aiter__(self) -> AsyncIterator[bytes]:
            yield CONTENT[:1000]
            started.set()
            await asyncio.sleep(3600)
            yield CONTENT[1000:]

    server = FileServer(stream=SlowStream())
    target = tmp_path / "photo.jpg"

    async def main() -> None:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(server)) as bot:
            task = asyncio.create_task(bot.download(PHOTO, save_to=target))
            await started.wait()
            await asyncio.sleep(0.05)  # the first chunk reaches the .part file
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task

    asyncio.run(main())
    assert list(tmp_path.iterdir()) == []


def test_cancel_during_a_slow_open_leaves_no_part_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The task is cancelled while the worker thread is still inside ``open``: the file it creates afterwards is
    removed by that thread (review round 1 of DEC-111)."""
    import builtins
    import threading

    import tgforge._io.files
    from tgforge import AsyncBot

    entered, release, done = threading.Event(), threading.Event(), threading.Event()

    def slow_open(*args: Any, **kwargs: Any) -> Any:
        entered.set()
        release.wait(5)
        return builtins.open(*args, **kwargs)

    part_open = tgforge._io.files.PartFile.open

    def tracked_open(self: Any) -> None:
        try:
            part_open(self)
        finally:
            done.set()  # after PartFile.open's own cleanup

    monkeypatch.setattr(tgforge._io.files, "open", slow_open, raising=False)
    monkeypatch.setattr(tgforge._io.files.PartFile, "open", tracked_open)
    target = tmp_path / "photo.jpg"

    async def main() -> None:
        async with AsyncBot(TOKEN, transport=httpx.MockTransport(FileServer())) as bot:
            task = asyncio.create_task(bot.download(PHOTO, save_to=target))
            while not entered.is_set():
                await asyncio.sleep(0.001)
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
            release.set()
            assert await asyncio.to_thread(done.wait, 5)

    asyncio.run(main())
    assert list(tmp_path.iterdir()) == []


# --- errors ---------------------------------------------------------------------------------------------------------


def test_404_raises_not_found(flavor: Flavor) -> None:
    server = FileServer(status=404, error=b'{"ok":false,"error_code":404,"description":"Not Found"}')
    with pytest.raises(NotFound, match="Not Found"):
        _run(flavor, server, lambda bot: bot.download(PHOTO))


def test_non_envelope_error_is_a_bad_response(flavor: Flavor) -> None:
    with pytest.raises(BadResponse) as info:
        _run(flavor, FileServer(status=502, error=b"<html>Bad Gateway</html>"), lambda bot: bot.download(PHOTO))
    assert info.value.method == "download"
    assert info.value.status_code == 502


def test_ok_envelope_with_an_error_status_is_a_bad_response(flavor: Flavor) -> None:
    with pytest.raises(BadResponse, match="an error status with an ok answer"):
        _run(flavor, FileServer(status=500, error=b'{"ok":true,"result":1}'), lambda bot: bot.download(PHOTO))


# --- flood retry (DEC-136) -------------------------------------------------------------------------------------------

FLOOD = (RESPONSES / "error_too_many_requests.json").read_bytes()  # retry_after 17


class FloodServer(FileServer):
    """``FileServer`` whose first ``floods`` file requests are answered 429 with ``error`` and ``headers``."""

    def __init__(self, floods: int, *, error: bytes = FLOOD, headers: dict[str, str] | None = None) -> None:
        super().__init__()
        self.floods = floods
        self.flood_error = error
        self.headers = headers or {}

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if "/file/" in str(request.url) and self.floods > 0:
            self.floods -= 1
            self.requests.append((request.method, str(request.url)))
            return httpx.Response(429, content=self.flood_error, headers=self.headers)
        return super().__call__(request)


def test_429_is_waited_out_and_the_download_restarted(flavor: Flavor, retry_sleeps: list[float]) -> None:
    server = FloodServer(2)
    assert _run(flavor, server, lambda bot: bot.download(PHOTO)) == CONTENT
    assert server.methods == ["getFile", "FILE", "FILE", "FILE"]  # getFile is not repeated
    assert retry_sleeps == [17.0, 17.0]


def test_429_retry_to_a_path_leaves_no_part_file(flavor: Flavor, retry_sleeps: list[float], tmp_path: Path) -> None:
    target = tmp_path / "photo.jpg"
    _run(flavor, FloodServer(1), lambda bot: bot.download(PHOTO, save_to=target))
    assert target.read_bytes() == CONTENT
    assert [p.name for p in tmp_path.iterdir()] == ["photo.jpg"]
    assert retry_sleeps == [17.0]


def test_429_retry_logs_a_warning(flavor: Flavor, retry_sleeps: list[float], caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger="tgforge.bot"):
        _run(flavor, FloodServer(1), lambda bot: bot.download(PHOTO))
    assert [r.getMessage() for r in caplog.records] == [
        "download: flood control (Too Many Requests: retry after 17); retry 1 of 3 in 17 s"
    ]


def test_429_gives_up_after_flood_retries(flavor: Flavor, retry_sleeps: list[float], tmp_path: Path) -> None:
    server = FloodServer(10)
    with pytest.raises(TooManyRequests) as info:
        _run(flavor, server, lambda bot: bot.download(PHOTO, save_to=tmp_path / "photo.jpg"), flood_retries=2)
    assert info.value.retry_after == 17
    assert server.methods == ["getFile", "FILE", "FILE", "FILE"]
    assert retry_sleeps == [17.0, 17.0]
    assert list(tmp_path.iterdir()) == []


def test_429_not_retried_with_flood_retries_0(flavor: Flavor, retry_sleeps: list[float]) -> None:
    server = FloodServer(1)
    with pytest.raises(TooManyRequests):
        _run(flavor, server, lambda bot: bot.download(PHOTO), flood_retries=0)
    assert server.methods == ["getFile", "FILE"]
    assert retry_sleeps == []


def test_429_over_max_retry_after_is_raised_at_once(flavor: Flavor, retry_sleeps: list[float]) -> None:
    server = FloodServer(1)
    with pytest.raises(TooManyRequests):
        _run(flavor, server, lambda bot: bot.download(PHOTO), max_retry_after=16)
    assert server.methods == ["getFile", "FILE"]
    assert retry_sleeps == []
    assert _run(flavor, FloodServer(1), lambda bot: bot.download(PHOTO), max_retry_after=17) == CONTENT


def test_429_retry_after_from_the_header(flavor: Flavor, retry_sleeps: list[float]) -> None:
    server = FloodServer(1, error=b"<html>Too Many Requests</html>", headers={"Retry-After": "5"})
    assert _run(flavor, server, lambda bot: bot.download(PHOTO)) == CONTENT
    assert retry_sleeps == [5.0]
    envelope = b'{"ok":false,"error_code":429,"description":"Too Many Requests"}'
    server = FloodServer(1, error=envelope, headers={"Retry-After": "3"})
    assert _run(flavor, server, lambda bot: bot.download(PHOTO)) == CONTENT
    assert retry_sleeps == [5.0, 3.0]


def test_429_body_retry_after_wins_over_the_header(flavor: Flavor, retry_sleeps: list[float]) -> None:
    _run(flavor, FloodServer(1, headers={"Retry-After": "5"}), lambda bot: bot.download(PHOTO))
    assert retry_sleeps == [17.0]


def test_429_header_gives_up_as_too_many_requests(flavor: Flavor, retry_sleeps: list[float]) -> None:
    server = FloodServer(10, error=b"slow down", headers={"Retry-After": "5"})
    with pytest.raises(TooManyRequests) as info:
        _run(flavor, server, lambda bot: bot.download(PHOTO), flood_retries=1)
    assert info.value.retry_after == 5
    assert info.value.error_code == 429
    assert info.value.description == "Too Many Requests: retry after 5"


@pytest.mark.parametrize("header", [None, "Wed, 21 Oct 2026 07:28:00 GMT", "-1", "soon"])
def test_429_without_a_usable_retry_after_is_raised_at_once(
    flavor: Flavor, retry_sleeps: list[float], header: str | None
) -> None:
    headers = {} if header is None else {"Retry-After": header}
    envelope = b'{"ok":false,"error_code":429,"description":"Too Many Requests"}'
    with pytest.raises(TooManyRequests):
        _run(flavor, FloodServer(1, error=envelope, headers=headers), lambda bot: bot.download(PHOTO))
    with pytest.raises(BadResponse):
        _run(flavor, FloodServer(1, error=b"slow down", headers=headers), lambda bot: bot.download(PHOTO))
    assert retry_sleeps == []


def test_timeout(flavor: Flavor) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/getFile"):
            return httpx.Response(200, content=GET_FILE)
        raise httpx.ReadTimeout(f"timed out reading {request.url}", request=request)

    with pytest.raises(TimedOut) as info:
        flavor.run_one(handler, lambda bot: bot.download(PHOTO))
    assert info.value.method == "download"
    assert str(info.value.__cause__) == "timed out reading https://api.telegram.org/file/bot<token>/photos/file_7.jpg"


def test_connect_errors_are_retried(flavor: Flavor, retry_sleeps: list[float]) -> None:
    attempts: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/getFile"):
            return httpx.Response(200, content=GET_FILE)
        attempts.append(str(request.url))
        if len(attempts) < 3:
            raise httpx.ConnectError("refused", request=request)
        return httpx.Response(200, content=CONTENT)

    assert flavor.run_one(handler, lambda bot: bot.download(PHOTO)) == CONTENT
    assert len(attempts) == 3
    assert retry_sleeps == [0.5, 1.0]


def test_local_server_absolute_path_is_a_value_error(flavor: Flavor) -> None:
    server = FileServer()
    file = File(file_id="x", file_unique_id="y", file_path=f"/var/lib/telegram-bot-api/{TOKEN}/photos/file_7.jpg")
    with pytest.raises(ValueError, match="--local") as info:
        _run(flavor, server, lambda bot: bot.download(file))
    assert TOKEN not in str(info.value)
    assert server.requests == []


def test_windows_absolute_path_is_a_value_error(flavor: Flavor) -> None:
    file = File(file_id="x", file_unique_id="y", file_path="C:\\telegram\\photos\\file_7.jpg")
    with pytest.raises(ValueError, match="--local"):
        _run(flavor, FileServer(), lambda bot: bot.download(file))


@pytest.mark.parametrize("file", [42, None, b"id", object()], ids=["int", "None", "bytes", "object"])
def test_wrong_file_is_a_type_error_before_any_request(flavor: Flavor, file: Any) -> None:
    server = FileServer()
    with pytest.raises(TypeError, match="download\\(\\) takes a file_id"):
        _run(flavor, server, lambda bot: bot.download(file))
    assert server.requests == []


@pytest.mark.parametrize("save_to", [io.StringIO(), 42, b"path"], ids=["text file", "int", "bytes path"])
def test_wrong_save_to_is_a_type_error_before_any_request(flavor: Flavor, save_to: Any) -> None:
    server = FileServer()
    with pytest.raises(TypeError, match="save_to= must be"):
        _run(flavor, server, lambda bot: bot.download(PHOTO, save_to=save_to))
    assert server.requests == []


# --- the token (DEC-032) --------------------------------------------------------------------------------------------


def _text_of(exc: BaseException) -> str:
    """Everything a traceback prints, plus the URLs of the requests attached to chained ``httpx`` errors."""
    text = "".join(traceback.format_exception(exc))
    seen: BaseException | None = exc
    while seen is not None:
        if isinstance(seen, httpx.HTTPError):
            text += str(seen.request.url)
        seen = seen.__cause__ or seen.__context__
    return text


def _assert_clean(text: str) -> None:
    assert TOKEN not in text
    assert SECRET not in text


def _read_timeout(request: httpx.Request) -> httpx.Response:
    if request.url.path.endswith("/getFile"):
        return httpx.Response(200, content=GET_FILE)
    raise httpx.ReadTimeout(f"timed out reading {request.url}", request=request)


def _refused(request: httpx.Request) -> httpx.Response:
    if request.url.path.endswith("/getFile"):
        return httpx.Response(200, content=GET_FILE)
    raise httpx.ConnectError(f"cannot connect to {request.url}", request=request)


def test_the_token_leaks_nowhere(flavor: Flavor, caplog: pytest.LogCaptureFixture, tmp_path: Path) -> None:
    """Every log record (any logger, DEBUG) and every exception of downloads that succeed and fail is token-free."""
    caplog.set_level(logging.DEBUG)
    for name in (*_HTTP_LOGGERS, "tgforge"):
        caplog.set_level(logging.DEBUG, logger=name)
    results = flavor.run(
        FileServer(),
        lambda bot: bot.download(PHOTO),
        lambda bot: bot.download(PHOTO, save_to=tmp_path / "a.jpg"),
        lambda bot: bot.download(PHOTO, save_to=io.BytesIO()),
    )
    _assert_clean(repr(results))
    failures = [
        (FileServer(status=404, error=b'{"ok":false,"error_code":404,"description":"Not Found"}'), {}),
        (FileServer(status=502, error=f"<html>{FILE_URL}</html>".encode()), {}),
        (FileServer(stream=BrokenStream()), {"save_to": tmp_path / "b.jpg"}),
        (_read_timeout, {}),
        (_refused, {}),
    ]
    for handler, kwargs in failures:
        with pytest.raises(Exception) as info:  # noqa: PT011 (each failure is checked for the token only)
            flavor.run_one(handler, lambda bot, kwargs=kwargs: bot.download(PHOTO, **kwargs))
        _assert_clean(_text_of(info.value))
        _assert_clean(repr(info.value))
    local = File(file_id="x", file_unique_id="y", file_path=f"/srv/{TOKEN}/photos/file_7.jpg")
    with pytest.raises(ValueError) as info:  # noqa: PT011
        flavor.run_one(FileServer(), lambda bot: bot.download(local))
    _assert_clean(_text_of(info.value))
    formatter = logging.Formatter("%(name)s %(levelname)s %(message)s")
    logged = "\n".join(formatter.format(record) for record in caplog.records)
    _assert_clean(logged)
    assert "HTTP Request: GET https://api.telegram.org/file/bot<token>/photos/file_7.jpg" in logged


def test_the_bot_keeps_no_file_url(flavor: Flavor) -> None:
    bot = flavor.make(transport=httpx.MockTransport(FileServer()))
    try:
        result: Any = bot.download(PHOTO)
        if flavor.is_async:
            asyncio.run(result)
        _assert_clean(repr(bot))
        assert not any(isinstance(value, str) and "/file/bot" in value for value in vars(bot).values())
    finally:
        flavor.close(bot)
