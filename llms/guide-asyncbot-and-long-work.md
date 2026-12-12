## AsyncBot and long work

On `AsyncBot` every handler is `async def` and every call is awaited; never block the event loop (no `time.sleep`, no
`requests`, no sync database driver in a handler): await an async library or `asyncio.to_thread(...)`. Work that takes
long (a report, a big download, an external API) goes to `bot.run_in_background(function, *args)` on both bots: it
returns at once (not awaited), runs a plain `def` in a thread on `Bot` and an `async def` as a task on `AsyncBot`, gets
no `context` (pass it what it needs) and sends its exception to `on_error` with `update=None`. Updates of one user in
one chat that use state run one at a time, under a lock held to the end of the update (error handler included): on
`Bot` from the first read of `context.state` / `context.data` or a `state=` check; on `AsyncBot` as soon as the
handler declares `context` or a `state=` check runs. Long work under that lock stalls the user's next update, another
reason to move it out.

```python
import asyncio

from tgforge import AsyncBot


async def build_report(bot: AsyncBot, chat_id: int) -> None:
    await asyncio.sleep(0)  # the slow part, awaited
    await bot.send_message(chat_id, "Report: 3 orders today")


def register_reports(bot: AsyncBot) -> None:
    @bot.on_message(commands="report")
    async def report(message: Message) -> None:
        await bot.reply_to(message, "Building the report...")
        bot.run_in_background(build_report, bot, message.chat.id)


async def main() -> None:
    async with AsyncBot(os.environ["BOT_TOKEN"]) as bot:
        register_reports(bot)
        await bot.run_polling()


if __name__ == "__main__":
    asyncio.run(main())
```
