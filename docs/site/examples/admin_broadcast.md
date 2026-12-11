# `admin_broadcast.py`

Announcements: users subscribe in private, administrators of a staff group broadcast a post to all of them.

`/subscribe` and `/unsubscribe` work in the private chat with the bot; each runs at most once per 10 seconds per user (`throttle=10`), and the first extra tap gets one "slow down" answer from `@bot.on_throttled`. In the staff group (`STAFF_GROUP_ID`, and only there: an administrator of any other group, one anybody can create, is ignored), an administrator replies to a post with `/announce` (`admin_only=True`, checked with `getChatMember`); the bot copies the post, media and buttons included, to every subscriber with `bot.broadcast(...)`, paced under Telegram's limits. A broadcast takes minutes for thousands of chats, so it runs in `bot.run_in_background(...)` and the handler returns at once; when it is done the group gets the report and the chats that blocked the bot are unsubscribed.

```text
BOT_TOKEN=123456:ABC... STAFF_GROUP_ID=-1001234567890 python examples/admin_broadcast.py
```

[`examples/admin_broadcast.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/admin_broadcast.py) on GitHub:

```python
"""Announcements: users subscribe in private, administrators of a staff group broadcast a post to all of them.

`/subscribe` and `/unsubscribe` work in the private chat with the bot; each runs at most once per 10 seconds per user
(`throttle=10`), and the first extra tap gets one "slow down" answer from `@bot.on_throttled`. In the staff group
(`STAFF_GROUP_ID`, and only there: an administrator of any other group, one anybody can create, is ignored), an
administrator replies to a post with `/announce` (`admin_only=True`, checked with `getChatMember`); the bot copies the
post, media and buttons included, to every subscriber with `bot.broadcast(...)`, paced under Telegram's limits. A
broadcast takes minutes for thousands of chats, so it runs in `bot.run_in_background(...)` and the handler returns at
once; when it is done the group gets the report and the chats that blocked the bot are unsubscribed.

    BOT_TOKEN=123456:ABC... STAFF_GROUP_ID=-1001234567890 python examples/admin_broadcast.py
"""

import os
import threading

from tgforge import Bot
from tgforge.types import Message

subscribers: set[int] = set()  # keep them in your database; a set is lost on restart
subscribers_lock = threading.Lock()  # handlers run in worker threads, the broadcast in a thread of its own


def register(bot: Bot) -> None:
    staff_group_id = int(os.environ["STAFF_GROUP_ID"])  # the group whose administrators may announce

    @bot.on_message(commands="subscribe", chat_type="private", throttle=10)
    def subscribe(message: Message) -> None:
        with subscribers_lock:
            subscribers.add(message.chat.id)
        bot.reply_to(message, "Subscribed. Send /unsubscribe to stop the announcements.")

    @bot.on_message(commands="unsubscribe", chat_type="private", throttle=10)
    def unsubscribe(message: Message) -> None:
        with subscribers_lock:
            subscribers.discard(message.chat.id)
        bot.reply_to(message, "Unsubscribed. Send /subscribe to get the announcements again.")

    @bot.on_throttled
    def slow_down(message: Message) -> None:
        bot.reply_to(message, "Done already; please wait a few seconds before trying again.")

    def in_staff_group(message: Message) -> bool:
        return message.chat.id == staff_group_id

    @bot.on_message(commands="announce", func=in_staff_group, admin_only=True)
    def announce(message: Message) -> None:
        post = message.reply_to_message
        if post is None:
            bot.reply_to(message, "Reply to the post you want to send with /announce.")
            return
        with subscribers_lock:
            chat_ids = sorted(subscribers)
        bot.reply_to(message, f"Sending to {len(chat_ids)} subscribers...")
        bot.run_in_background(send_announcement, message, post, chat_ids)

    @bot.on_message(commands="announce", func=in_staff_group)
    def announce_denied(message: Message) -> None:
        bot.reply_to(message, "Only the administrators of this group can send announcements.")

    def send_announcement(command: Message, post: Message, chat_ids: list[int]) -> None:
        """The background work: copy the post to every chat, then report to the group."""
        report = bot.broadcast(chat_ids, copy=post)
        with subscribers_lock:
            subscribers.difference_update(chat_id for chat_id in report.blocked if isinstance(chat_id, int))
        summary = f"Sent to {len(report.sent)}, blocked by {len(report.blocked)}, failed for {len(report.failed)}."
        bot.answer_to(command, summary)  # into the group (and topic) of the command, not as a reply: it may be deleted


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```
