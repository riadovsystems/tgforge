## Testing

`tgforge.testing.MockBot` (`AsyncMockBot` for `AsyncBot`) is the real bot over a fake Bot API: no request leaves the
process. Every call is recorded in `bot.calls` as `Call(method, params)` (`method` in snake_case, a shortcut recorded
as the method it calls) and gets a plausible answer; `bot.set_answer(method, result)` and `bot.set_error(method,
error)` choose one; `bot.set_file(file_id, data)` makes a file downloadable (`get_file` and `bot.download`).
`feed_message(text, user_id=…)`, `feed_callback_query(data, user_id=…)` and `feed_update(data)` dispatch an update
through middleware, filters, handlers and conveniences and return when the handler is done (awaited on
`AsyncMockBot`); a handler's exception is raised out of `feed_*` unless `on_error` takes it. `flush_albums()`
dispatches the album parts held. As on a webhook, an update whose `update_id` was fed before is skipped: give each
hand-written update its own id (those `feed_message` and `feed_callback_query` make start at 1 000 000 000). With pytest, these are ordinary test functions:

```python
import io

from tgforge.testing import AsyncMockBot, MockBot

USER_ID = 1001


def test_question_dialog() -> None:
    bot = MockBot()
    register(bot)
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_callback_query("ask", user_id=USER_ID)
    bot.feed_message("Do you deliver on Sundays?", user_id=USER_ID)
    assert [call.method for call in bot.calls] == [
        "send_message",
        "edit_message_text",
        "answer_callback_query",  # the auto-answer
        "send_message",
    ]
    assert bot.calls[-1].params["text"] == "Thanks! We answer within a day."
    assert bot.state(user_id=USER_ID).get() is None


def test_blocked_user_is_dropped() -> None:
    bot = MockBot()
    bot.set_error("send_message", BotBlocked)
    assert notify(bot, USER_ID, "Your order shipped") is False


def test_errors_reach_on_error() -> None:
    bot = MockBot()
    register(bot)
    register_errors(bot)
    bot.set_error("send_message", BotBlocked)
    bot.feed_message("/start", user_id=USER_ID)  # does not raise: on_error took it


async def test_report_in_background() -> None:
    bot = AsyncMockBot()
    register_reports(bot)
    await bot.feed_message("/report", user_id=USER_ID)
    await bot.close_client()  # waits for the background work
    assert [call.params["text"] for call in bot.calls] == ["Building the report...", "Report: 3 orders today"]


def test_downloaded_file() -> None:
    bot = MockBot()
    bot.set_file("doc-1", b"name,qty\nsoap,3\n")  # get_file("doc-1") and bot.download of it now work
    assert bot.download("doc-1") == b"name,qty\nsoap,3\n"
    saved = io.BytesIO()
    bot.download("doc-1", save_to=saved)  # a path works too
    assert saved.getvalue() == b"name,qty\nsoap,3\n"
```
