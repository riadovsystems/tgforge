## Long texts, mass sends, albums, throttling

- **Long texts:** `split=True` on `send_message`, on the `send_<media>` methods with a caption and on `reply_to` /
  `answer_to` sends a text over 4096 characters (a caption over 1024) as several messages, cut at paragraphs, HTML
  tags closed and reopened, and returns the list of them.
- **Mass sends:** `bot.broadcast(chat_ids, send)` calls `send(chat_id)` for each chat, or `bot.broadcast(chat_ids,
  copy=message)` copies one prepared message; it is paced under Telegram's limits, waits out `429`s, goes on past
  failures and returns a report (`sent`, `blocked`, `failed`). Start it from a handler with `bot.run_in_background`.
  `rate_limit=True` paces every other send of the bot too (off by default; most bots never need it).
- **Albums:** with `collect_albums=True` (the default) photos and videos sent together reach `on_message` once, the
  first part as `message` and every part in `context.album`.
- **Throttling:** `throttle=N` on a decorator runs the handler at most once per `N` seconds per user in a chat; the
  first update dropped in each window goes to `@bot.on_throttled`.

```python
TERMS = "\n\n".join(f"{number}. " + "Orders ship within two days of payment. " * 30 for number in range(1, 6))
STAFF = {1001}  # user ids allowed to announce
SUBSCRIBERS = [1001, 1002, 1003]  # from your database


def from_staff(message: Message) -> bool:
    return message.from_user is not None and message.from_user.id in STAFF


def send_announcement(bot: Bot, text: str) -> None:
    report = bot.broadcast(SUBSCRIBERS, lambda chat_id: bot.send_message(chat_id, text))
    log.info("announcement: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))


def register_more(bot: Bot) -> None:
    @bot.on_message(commands="terms")
    def terms(message: Message) -> None:
        bot.reply_to(message, TERMS, split=True)  # several messages, the reply on the first

    @bot.on_message(commands="announce", func=from_staff, throttle=60)
    def announce(message: Message) -> None:
        text = (message.text or "").removeprefix("/announce").strip()
        bot.run_in_background(send_announcement, bot, text)  # returns at once

    @bot.on_throttled
    def slow_down(message: Message) -> None:
        bot.answer_to(message, "One announcement a minute, please.")

    @bot.on_message(content="photo")
    def photos(message: Message, context: Context[Bot]) -> None:
        album = context.album or [message]
        bot.reply_to(message, f"Got {len(album)} photos")
```
