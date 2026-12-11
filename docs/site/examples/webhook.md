# `webhook.py`

Receiving updates with a webhook: the built-in server, or a view in your own web framework.

Run as a script, `bot.run_webhook(...)` serves the webhook itself (standard library, `127.0.0.1:8080`) behind a reverse proxy (nginx, Caddy) that terminates HTTPS for `WEBHOOK_URL`, and calls `setWebhook` with `WEBHOOK_SECRET`:

```text
BOT_TOKEN=123456:ABC... WEBHOOK_URL=https://bot.example.com/telegram WEBHOOK_SECRET=s3cr3t-T0ken \
    python examples/webhook.py
```

In a sync web framework such as Flask or Django, route `POST /telegram` to `telegram_view` (it takes the bot, the request's headers and raw body) and set the webhook once with `bot.set_webhook(WEBHOOK_URL, secret_token=WEBHOOK_SECRET)`. Flask, for example:

```python
@app.post("/telegram")
def telegram():
    return "", telegram_view(bot, request.headers, request.get_data())
```

In Django pass `request.headers` and `request.body`. An async framework (FastAPI, Starlette) needs `AsyncBot` instead: the same view as an `async def` with `body = await request.body()` and `await bot.process_update(body)`, since this sync view would block its event loop while the handler runs.

[`examples/webhook.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/webhook.py) on GitHub:

```python
"""Receiving updates with a webhook: the built-in server, or a view in your own web framework.

Run as a script, `bot.run_webhook(...)` serves the webhook itself (standard library, `127.0.0.1:8080`) behind a reverse
proxy (nginx, Caddy) that terminates HTTPS for `WEBHOOK_URL`, and calls `setWebhook` with `WEBHOOK_SECRET`:

    BOT_TOKEN=123456:ABC... WEBHOOK_URL=https://bot.example.com/telegram WEBHOOK_SECRET=s3cr3t-T0ken \\
        python examples/webhook.py

In a sync web framework such as Flask or Django, route `POST /telegram` to `telegram_view` (it takes the bot,
the request's headers and raw body) and set the webhook once with
`bot.set_webhook(WEBHOOK_URL, secret_token=WEBHOOK_SECRET)`.
Flask, for example:

    @app.post("/telegram")
    def telegram():
        return "", telegram_view(bot, request.headers, request.get_data())

In Django pass `request.headers` and `request.body`. An async framework (FastAPI, Starlette) needs `AsyncBot` instead:
the same view as an `async def` with `body = await request.body()` and `await bot.process_update(body)`, since this
sync view would block its event loop while the handler runs.
"""

import os
from collections.abc import Mapping

from tgforge import Bot
from tgforge.types import Message
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token

WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]  # 1-256 characters of A-Z, a-z, 0-9, _ and -


def telegram_view(bot: Bot, headers: Mapping[str, str], body: bytes) -> int:
    """Handle one webhook request; returns the HTTP status to answer with. Pass the headers as your framework gives
    them (their lookup is case-insensitive there) and the body as received, not decoded."""
    if not check_secret_token(headers.get(SECRET_TOKEN_HEADER), WEBHOOK_SECRET):
        return 403  # not from Telegram
    bot.process_update(body)  # runs the handler here; its errors go to on_error, never out
    return 200


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        bot.reply_to(message, "Hi! I receive my updates through a webhook. Send me anything.")

    @bot.on_message(content="text")
    def echo(message: Message) -> None:
        if message.text is not None:
            bot.answer_to(message, message.text)


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_webhook(os.environ["WEBHOOK_URL"], secret_token=WEBHOOK_SECRET)
```
