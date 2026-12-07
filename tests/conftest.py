"""Shared fixtures: ``flavor`` runs a transport test against both ``Bot`` and ``SyncBot`` (DEC-024)."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any

import httpx
import pytest

from tgforge.bot import Bot, SyncBot

TOKEN = "123456789:AAH-secret-token-value_xyz"  # noqa: S105 (a fake token)

Handler = Callable[[httpx.Request], httpx.Response]


class Flavor:
    """One bot class (async ``Bot`` or ``SyncBot``) with helpers that hide ``await`` from the tests."""

    def __init__(self, bot_class: type[Bot] | type[SyncBot]) -> None:
        self.bot_class = bot_class
        self.is_async = bot_class is Bot

    def __repr__(self) -> str:
        return self.bot_class.__name__

    def run(self, handler: Handler | None, *calls: Callable[[Any], Any], **bot_kwargs: Any) -> list[Any]:
        """Opens a bot over ``httpx.MockTransport(handler)`` (or ``bot_kwargs`` alone), makes the calls, closes it.

        Each call gets the bot and returns a coroutine (``Bot``) or a result (``SyncBot``); results are returned.
        """
        if handler is not None:
            bot_kwargs["transport"] = httpx.MockTransport(handler)
        if self.is_async:

            async def main() -> list[Any]:
                async with Bot(TOKEN, **bot_kwargs) as bot:
                    return [await call(bot) for call in calls]

            return asyncio.run(main())
        with SyncBot(TOKEN, **bot_kwargs) as bot:
            return [call(bot) for call in calls]

    def run_one(self, handler: Handler, call: Callable[[Any], Any], **bot_kwargs: Any) -> Any:
        return self.run(handler, call, **bot_kwargs)[0]

    def make(self, **bot_kwargs: Any) -> Bot | SyncBot:
        return self.bot_class(TOKEN, **bot_kwargs)

    def close(self, bot: Bot | SyncBot) -> None:
        """Closes the bot's HTTP client by the bot's own close method."""
        if isinstance(bot, Bot):
            asyncio.run(bot.aclose())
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


@pytest.fixture(params=[Bot, SyncBot], ids=["Bot", "SyncBot"])
def flavor(request: pytest.FixtureRequest) -> Flavor:
    return Flavor(request.param)
