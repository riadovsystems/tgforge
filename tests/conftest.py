"""Shared fixtures: ``flavor`` runs a transport test against both ``Bot`` and ``AsyncBot`` (DEC-024); ``FakeUpload``
records multipart requests (DEC-025, DEC-027)."""

from __future__ import annotations

import ast
import asyncio
import email.parser
import email.policy
import inspect
import os
import subprocess
import sys
import textwrap
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path
from typing import Any

import httpx
import pytest

import tgforge._io.aio
import tgforge._io.sync
import tgforge.dispatcher
from tgforge.bot import AsyncBot, Bot

# The storage conformance suite is a helper module of assertions, not a test module: rewrite its asserts too.
pytest.register_assert_rewrite("storage_contract")

pytest_plugins = ["pytester"]  # test_no_network.py runs the no_network fixture in an inner session

TOKEN = "123456789:AAH-secret-token-value_xyz"  # noqa: S105 (a fake token)
BOT_ID = 123456789  # the part of TOKEN before ":", in every state key (DEC-082)
OTHER_TOKEN = "987654321:AAH-another-bot-secret"  # noqa: S105 (a second fake bot sharing a storage, DEC-082)
OTHER_BOT_ID = 987654321

RESPONSES = Path(__file__).parent / "fixtures" / "responses"

Handler = Callable[[httpx.Request], httpx.Response]


class Flavor:
    """One bot class (sync ``Bot`` or ``AsyncBot``) with helpers that hide ``await`` from the tests."""

    def __init__(self, bot_class: type[Bot] | type[AsyncBot]) -> None:
        self.bot_class = bot_class
        self.is_async = bot_class is AsyncBot

    def __repr__(self) -> str:
        return self.bot_class.__name__

    def run(self, handler: Handler | None, *calls: Callable[[Any], Any], **bot_kwargs: Any) -> list[Any]:
        """Opens a bot over ``httpx.MockTransport(handler)`` (or ``bot_kwargs`` alone), makes the calls, closes it.

        Each call gets the bot and returns a result (``Bot``) or a coroutine (``AsyncBot``); results are returned.
        """
        if handler is not None:
            bot_kwargs["transport"] = httpx.MockTransport(handler)
        if self.is_async:

            async def main() -> list[Any]:
                async with AsyncBot(TOKEN, **bot_kwargs) as bot:
                    return [await call(bot) for call in calls]

            return asyncio.run(main())
        with Bot(TOKEN, **bot_kwargs) as bot:
            return [call(bot) for call in calls]

    def run_one(self, handler: Handler, call: Callable[[Any], Any], **bot_kwargs: Any) -> Any:
        return self.run(handler, call, **bot_kwargs)[0]

    def make(self, **bot_kwargs: Any) -> Bot | AsyncBot:
        return self.bot_class(TOKEN, **bot_kwargs)

    def close(self, bot: Bot | AsyncBot) -> None:
        """Closes the bot's HTTP client by the bot's own close method."""
        if isinstance(bot, AsyncBot):
            asyncio.run(bot.close_client())
        else:
            bot.close_client()

    def client(self, handler: Handler, **kwargs: Any) -> httpx.AsyncClient | httpx.Client:
        """An HTTP client of the kind the bot class takes as ``client=``."""
        client_class = httpx.AsyncClient if self.is_async else httpx.Client
        return client_class(transport=httpx.MockTransport(handler), **kwargs)

    def close_client(self, client: httpx.AsyncClient | httpx.Client) -> None:
        if isinstance(client, httpx.AsyncClient):
            asyncio.run(client.aclose())
        else:
            client.close()


def record_errors(bot: Bot | AsyncBot) -> list[tuple[Exception, Any]]:
    """Registers an error handler of the bot's kind (DEC-044) and returns the list of ``(error, update)`` it gets."""
    reported: list[tuple[Exception, Any]] = []
    if isinstance(bot, AsyncBot):

        async def async_record(error: Exception, update: Any) -> None:
            reported.append((error, update))

        bot.on_error(async_record)
    else:

        def record(error: Exception, update: Any) -> None:
            reported.append((error, update))

        bot.on_error(record)
    return reported


ROOT = Path(__file__).resolve().parents[1]


def split_example(doc: str | None) -> tuple[str, str]:
    """A generated method or shortcut docstring (DEC-119), cleaned as :func:`inspect.cleandoc` does, without its
    ``Example::`` block, and the block's code dedented; ``""`` for the code when there is none. A hand-written example
    (DEC-129) may hold blank lines (after an import)."""
    lines = inspect.cleandoc(doc or "").splitlines()
    if "Example::" not in lines:
        return "\n".join(lines), ""
    start = lines.index("Example::")
    end = start + 2
    while end < len(lines) and (
        lines[end].startswith("    ") or (not lines[end] and end + 1 < len(lines) and lines[end + 1].startswith("    "))
    ):
        end += 1
    code = "\n".join(line[4:] for line in lines[start + 2 : end])
    return "\n".join(lines[:start] + lines[end + 1 :]), code


def awaited_alike(sync_code: str, async_code: str) -> bool:
    """Whether ``async_code`` is ``sync_code`` with every ``bot.<method>(...)`` call awaited and nothing else
    (DEC-119, DEC-129), however either is wrapped. Both empty (no example) count as alike."""
    if not async_code:
        return not sync_code
    wrapped = ast.parse(f"async def _():\n{textwrap.indent(async_code, '    ')}").body[0]
    assert isinstance(wrapped, ast.AsyncFunctionDef)
    awaited = [node.value for node in ast.walk(wrapped) if isinstance(node, ast.Await)]
    # codegen.overrides.bot_calls, not imported: this conftest also runs in inner sessions without codegen
    bot_calls = [
        node
        for node in ast.walk(wrapped)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "bot"
    ]
    if not awaited or {id(node) for node in awaited} != {id(node) for node in bot_calls}:
        return False

    class Unawait(ast.NodeTransformer):
        def visit_Await(self, node: ast.Await) -> ast.AST:
            return self.visit(node.value)

    plain = Unawait().visit(ast.Module(wrapped.body, []))
    return ast.dump(plain) == ast.dump(ast.parse(sync_code))


def run_pyright(*paths: Path) -> subprocess.CompletedProcess[str]:
    """Run the ``dev`` group's pinned pyright (DEC-116) with the repository's ``[tool.pyright]`` config.

    ``python -m pyright`` of the running interpreter, not ``PATH``: the same pyright under ``uv run`` and in the
    environment of another Python. ``--pythonpath`` points it at this interpreter's packages (``tgforge`` included);
    ``PYRIGHT_PYTHON_IGNORE_WARNINGS`` keeps the wrapper from asking PyPI for a newer version (no network in tests).
    """
    environment = {**os.environ, "PYRIGHT_PYTHON_IGNORE_WARNINGS": "1"}
    command = [sys.executable, "-m", "pyright", "--pythonpath", sys.executable, *map(str, paths)]
    return subprocess.run(  # noqa: S603 - fixed arguments
        command, capture_output=True, text=True, check=False, cwd=ROOT, env=environment
    )


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[str]]:
    """Tests never touch the network: a request sent by a real ``httpx`` transport (a bot made without
    ``transport=`` / ``client=``) or by ``urllib.request.urlopen`` (``codegen.fetch_docs``, ``codegen.fetch_errors``)
    raises, and the test fails after it even when the code caught that error (the auto-answer of DEC-087 logs it,
    polling retries it). Only the method name (or the host) is kept: the URL holds the token."""
    attempts: list[str] = []

    def refuse(self: Any, request: httpx.Request) -> httpx.Response:
        attempt = f"{request.method} {request.url.path.rsplit('/', 1)[-1]}"
        attempts.append(attempt)
        raise RuntimeError(f"a test sent {attempt} to the network")

    async def async_refuse(self: Any, request: httpx.Request) -> httpx.Response:
        refuse(self, request)
        raise AssertionError  # unreachable

    def refuse_urlopen(url: str | urllib.request.Request, *args: Any, **kwargs: Any) -> Any:
        full = url.full_url if isinstance(url, urllib.request.Request) else url
        attempt = f"urlopen {urllib.parse.urlsplit(full).hostname}"
        attempts.append(attempt)
        raise RuntimeError(f"a test sent {attempt} to the network")

    monkeypatch.setattr(urllib.request, "urlopen", refuse_urlopen)
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", refuse)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", async_refuse)
    yield attempts
    if attempts:
        pytest.fail(f"the test tried to reach the network: {', '.join(attempts)}", pytrace=False)


@pytest.fixture(params=[Bot, AsyncBot], ids=["Bot", "AsyncBot"])
def flavor(request: pytest.FixtureRequest) -> Flavor:
    return Flavor(request.param)


@pytest.fixture(autouse=True)
def retry_sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Replaces the pauses before retries (DEC-045) and polling retries (DEC-046): nothing waits, the delays are kept.

    Both kinds of pause land in one list, in the order they were taken.
    """
    delays: list[float] = []

    def sleep(delay: float) -> None:
        delays.append(delay)

    async def async_sleep(delay: float) -> None:
        delays.append(delay)

    def polling_wait(stop: Any, delay: float) -> None:
        delays.append(delay)

    async def async_polling_wait(stop: Any, delay: float) -> None:
        delays.append(delay)

    monkeypatch.setattr(tgforge._io.sync, "sleep", sleep)
    monkeypatch.setattr(tgforge._io.aio, "sleep", async_sleep)
    monkeypatch.setattr(tgforge.dispatcher, "_polling_wait", polling_wait)
    monkeypatch.setattr(tgforge.dispatcher, "_async_polling_wait", async_polling_wait)
    return delays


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
