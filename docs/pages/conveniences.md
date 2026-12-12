# Conveniences

A layer on top of the Bot API that never renames it: the generated methods keep their names and parameters, and every
automatic convenience has an off switch. Each works the same on `AsyncBot`, awaited where the call is.

The examples use `TOKEN`, your bot's token from @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, as in [the complete
bot](https://tgforge.riadov.app/#a-complete-bot)), `CHAT_ID`, the id of a chat the bot may write to, and `bot`, a
`Bot(TOKEN)` with handlers as on [Handling updates](https://tgforge.riadov.app/handling-updates/).

## Bot options: defaults, retries, rate limit

Defaults given once to `Bot(...)` / `AsyncBot(...)` fill the parameter wherever a call leaves it out: `parse_mode`,
`link_preview` (`False` turns link previews off; `link_preview_options=` for full control), `protect_content` and
`disable_notification`. They reach the methods, the shortcuts and `bot.call(...)`, and the structures sent inside a
call (the captions of a media group, the texts of inline results). An explicit value wins; `parse_mode=""` sends one
call as plain text, and a call with `entities=` gets no default `parse_mode`.

```python
store_bot = Bot(TOKEN, parse_mode="HTML", link_preview=False, disable_notification=True, rate_limit=True)
store_bot.send_message(CHAT_ID, "<b>Tea</b> is back in stock: https://example.com/tea")
store_bot.send_message(CHAT_ID, "Write <b> for bold", parse_mode="")  # this one is plain text
```

A `429 Too Many Requests` answer means Telegram did not process the request, so the bot sends it again after exactly
the `retry_after` it names, logging a warning: up to `flood_retries=3` times, and a `retry_after` above
`max_retry_after=60` seconds is raised at once, so a handler never hangs for an hour. Nothing else is repeated: a
`5xx` answer may come after Telegram executed the call, so it is raised (only a request that never left the bot is
retried, `connect_retries=`).

`rate_limit=True` (off by default) paces the calls that send a message into a chat before they leave: at most 1 per
second per chat, 20 per minute per group or channel and 30 in any second across the bot. The limits are strict, never
above Telegram's (no extra burst), and in-process: several processes of one bot do not coordinate. Most bots never
need it; `bot.broadcast(...)` paces itself anyway.

Every option of `Bot(...)`; `AsyncBot(...)` takes the same ones (`client=` an `httpx.AsyncClient`, `transport=` an
`httpx.AsyncBaseTransport`, `storage=` an `AsyncStorage` or a sync `Storage`):

<!-- generated: bot-options -->

| Option | Default | What it does |
|---|---|---|
| `token` | required | The token from @BotFather. |
| `base_url` | `"https://api.telegram.org"` | The Bot API server: a local Bot API server if you run one. |
| `client` | `None` | Your own `httpx.Client` (proxies, limits, timeouts); you close it. |
| `transport` | `None` | An `httpx.BaseTransport` for the bot's own client (`httpx.MockTransport` in tests). |
| `connect_retries` | `3` | How many times a request that never left the bot is sent again (`0`: off). |
| `connect_backoff` | `0.5` | Seconds before the first such retry, doubled before each next one (at most 30). |
| `flood_retries` | `3` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |
| `max_retry_after` | `60.0` | A `retry_after` above this many seconds is raised at once instead of waited out. |
| `rate_limit` | `False` | Pace message sends under Telegram's limits: 1/s per chat, 20/min per group, 30/s in all. |
| `safe_edits` | `True` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | Dispatch an album once, its parts in `context.album`. |
| `storage` | `None` | Where `bot.state(...)` keeps dialog state (a new `MemoryStorage` by default). |
| `state_ttl` | `2592000` | Seconds after its last write a state expires, unless the storage has `ttl=` (`None`: never). |
| `max_state_size` | `1048576` | The largest encoded state record in bytes, unless the storage sets one (`None`: no limit). |
| `parse_mode` | `None` | Default `parse_mode` of every call (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` turns link previews off in every call. |
| `link_preview_options` | `None` | Default `link_preview_options` of every call (not together with `link_preview`). |
| `protect_content` | `None` | Default `protect_content` of every call. |
| `disable_notification` | `None` | Default `disable_notification` of every call. |

<!-- /generated -->

## Switching conveniences off

These automatic conveniences are on by default:

<!-- generated: switches -->

| Switch | Default | Off | What it does |
|---|---|---|---|
| `safe_edits` | `True` | `False` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | `False` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | `False` | Dispatch an album once, its parts in `context.album`. |
| `flood_retries` | `3` | `0` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |

<!-- /generated -->

With all of them off and no defaults, the bot sends exactly the requests the plain Bot API calls describe:

```python
plain_bot = Bot(TOKEN, safe_edits=False, auto_answer_callbacks=False, collect_albums=False, flood_retries=0)
```

## HTML

`tgforge.utils.html` writes markup for `parse_mode="HTML"`: `bold`, `italic`, `underline`, `strikethrough`,
`spoiler`, `code`, `pre`, `link`, `mention`, `blockquote`, `custom_emoji`, `escape` and `join`. Plain `str` arguments
are escaped (a customer's `<name>` stays text), and the results are an `Html` string that is not escaped again, so
helpers nest. `+` and f-strings give a plain `str`: combine with `html.join(...)`.

```python
from tgforge.utils import html

customer = "Taras <the tea lover>"
receipt = html.join([html.bold("Order #17"), " for ", customer, "\n", html.link("Track it", "https://example.com/17")])
bot.send_message(CHAT_ID, receipt, parse_mode="HTML")
```

## Long texts

`split=True` on `send_message`, on the `send_<media>` methods with a caption, and on `reply_to` / `answer_to` sends a
text over 4096 characters (a caption over 1024) as several messages and returns the list of them. It cuts at a
paragraph, else a sentence, else a word (marked with `...`), and in HTML closes the tags open at a cut and reopens them
in the next part. The reply goes on the first message, `reply_markup` on the last; each part is one request, with the
defaults, retries and rate limit. Plain text, HTML and `entities=` are split; Markdown is a `ValueError`. If a part
fails, the parts before it stay sent.

```python
TERMS = "\n\n".join(f"<b>{n}.</b> " + "Goods are delivered within two days of the order. " * 12 for n in range(1, 11))


@bot.on_message(commands="terms")
def terms(message: Message) -> None:
    parts = bot.reply_to(message, TERMS, parse_mode="HTML", split=True)  # a list of the messages sent
    log.info("terms sent in %d messages", len(parts))
```

## Keyboards and pagination

`tgforge.utils.keyboards` builds the generated keyboard types: `button(text, data=…)` (or `url=`, …: exactly one
action; `data` over Telegram's 64 bytes is a `ValueError` naming the button), `inline_keyboard(buttons, columns=…)`
and `reply_keyboard(buttons, columns=…, resize_keyboard=…)` from a flat list cut into rows or from rows as given.
`pagination(page, pages, prefix=…)` is a row `«` `‹` `2/5` `›` `»` whose data `f"{prefix}{page}"` the `prefix=`
filter reads back, and `page_of(items, page, per_page=…)` slices the items of a page (pages count from 1).

```python
from tgforge.types import CallbackQuery, InlineKeyboardMarkup
from tgforge.utils.keyboards import button, inline_keyboard, page_of, pagination, reply_keyboard

TEAS = [f"Tea #{n}" for n in range(1, 24)]
PER_PAGE = 5
PAGES = (len(TEAS) + PER_PAGE - 1) // PER_PAGE


def catalog(page: int) -> InlineKeyboardMarkup:
    rows = [[button(tea, data=f"tea:{tea}")] for tea in page_of(TEAS, page, per_page=PER_PAGE)]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="catalog:")])


@bot.on_message(commands="catalog")
def show_catalog(message: Message) -> None:
    bot.reply_to(message, "Catalog, page 1", reply_markup=catalog(1))


@bot.on_message(commands="delivery")
def ask_delivery(message: Message) -> None:
    days = reply_keyboard(["Today", "Tomorrow", "Pick a date"], columns=2, resize_keyboard=True)
    bot.reply_to(message, "When should we deliver?", reply_markup=days)
```

## Callback queries: auto-answer and safe edits

Telegram shows a spinner on a pressed button until the bot answers the callback query. With
`auto_answer_callbacks=True` (the default), when a handler matched the query and did not answer it, the bot sends an
empty answer after the handler (and after the error handler, if it raised); a handler that answers itself, with a
text or an alert, is left alone. A query no handler matches is not answered.

The edit shortcuts (`edit_text`, `edit_caption`, `edit_media`, `edit_reply_markup`) with `safe_edits=True` (the
default) treat Telegram's "message is not modified" as success, which is what a button pressed twice gets.
`edit_text(..., fallback="send")` sends the text as a new message when the message is gone or can no longer be edited.
The generated `edit_message_*` methods are never changed.

```python
@bot.on_callback_query(prefix="catalog:")
def turn_page(callback_query: CallbackQuery) -> None:
    page = int(str(callback_query.data).removeprefix("catalog:"))
    if callback_query.message is not None:  # the middle button shows the same page again: "not modified", ignored
        bot.edit_text(callback_query.message, text=f"Catalog, page {page}", reply_markup=catalog(page), fallback="send")
    # no answer_callback(...) here: the bot answers after the handler
```

## Downloads

`bot.download(file)` returns the bytes of a received file: a `file_id`, a `File` or any object with a `file_id`
(`PhotoSize`, `Document`, …). `save_to=` (a path or a binary file object) streams it there instead; a path is written
to a temporary file beside it and moved into place when complete. A `429` answer to the download is waited out and
the download started again, like any call (`flood_retries=`, `max_retry_after=`). The file URL contains the token, so
it is built and used inside the bot only: never returned, logged or put in an exception.

```python
from pathlib import Path

from tgforge.types import PhotoSize

PHOTOS = Path("photos")
PHOTOS.mkdir(exist_ok=True)


def save_photos(chat_id: int, photos: list[PhotoSize]) -> None:
    for photo in photos:
        bot.download(photo, save_to=PHOTOS / f"{photo.file_unique_id}.jpg")
    bot.send_message(chat_id, f"Saved {len(photos)} photos")
```

## Background work

`bot.run_in_background(function, *args)` starts slow work (a download, a report, an external API) outside the update
and returns at once: a `concurrent.futures.Future` on `Bot` (a plain `def`, in a thread of its own), an `asyncio.Task`
on `AsyncBot` (an `async def`). The handler returns, its worker takes the next update and the user's state lock is
released: on `AsyncBot` a handler that declares `context` holds that lock to its end, so long work there belongs here.
The work gets no `context`; pass it what it needs. Its exception goes to the error handler with `update=None`.
Stopping polling or the webhook, and `close_client()`, wait for it.

## Albums

With `collect_albums=True` (the default), the photos and videos a user sends together arrive as one update: the parts
are held until 1 s after the last one (or the tenth), then `on_message` runs once, with the first part as `message`
and every part, in order, in `context.album` (`[message]` for a message outside an album). A handler takes the album
only when every part passes its filters (`content="photo"` and a video inside: the next handler is tried). The timer
needs a long-lived process: with `process_update` in a short-lived event loop per request, a due album waits for the
next update. Stopping polling or the webhook dispatches the albums held. Behind a load balancer, each process sees only
its own parts of an album.

```python
@bot.on_message(content="photo")
def photos(message: Message, context: Context[Bot]) -> None:
    parts = context.album or [message]
    biggest = [part.photo[-1] for part in parts if part.photo]
    bot.reply_to(message, f"Saving {len(biggest)} photos")
    bot.run_in_background(save_photos, message.chat.id, biggest)
```

## Deep links

`bot.deep_link(payload)` is a `https://t.me/<bot username>?start=<payload>` link (`group=True`: add the bot to a
group); the payload is 1-64 characters of `A-Z`, `a-z`, `0-9`, `_` and `-`. Whoever opens it sends `/start <payload>`,
read back as `message.start_payload` (`None` for any other message).

```python
@bot.on_message(commands="invite")
def invite(message: Message) -> None:
    bot.reply_to(message, f"Send this link to a friend: {bot.deep_link(f'ref_{message.chat.id}')}")


def referrer(message: Message) -> int | None:
    """The chat that invited the author of a /start message."""
    payload = message.start_payload  # "ref_384719265" for "/start ref_384719265", None for a plain /start
    if payload is None or not payload.startswith("ref_"):
        return None
    return int(payload.removeprefix("ref_"))
```

## Broadcasts

`bot.broadcast(chat_ids, send)` calls `send(chat_id)` for each chat, one after another; `bot.broadcast(chat_ids,
copy=message)` copies a prepared message (media and buttons kept) instead. It is paced by the rate limiter whatever
`rate_limit=` says, waits out a `429` in full and retries that chat up to `flood_retries` times, and goes on past
failures. The returned report lists `sent` and `blocked` chat ids (the bot was blocked, the user deleted, the bot
kicked, the chat not found; with `copy=` a chat not found is a failure, since the source chat may be the one missing)
and `failed` `(chat_id, error)` pairs: other API and network errors. Any other exception (a bug in `send`, Ctrl+C) stops
it and propagates with the report so far as its `broadcast_report` attribute, so a second run can skip the chats in
`error.broadcast_report.sent`. A send that Telegram did but whose answer cannot be decoded (`UndecodableResult`) counts
as `sent`, with a warning. From a handler, start it with `bot.run_in_background(bot.broadcast, chat_ids, send)`.

```python
def send_news(chat_id: int) -> None:
    bot.send_message(chat_id, "Tea is 10% off today")


subscribers = [384719265, 528193746, 610245873]  # from your database
report = bot.broadcast(subscribers, send_news)
log.info("news: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))
```

## Throttling

`throttle=N` lets a handler run at most once per `N` seconds for each user in each chat. An update inside that window
is dropped (no other handler is tried); the first one of each window goes to `@bot.on_throttled`, so the user hears
"slow down" once, not for every message. Without an `on_throttled`, throttled updates are dropped silently and
`run_polling` / `run_webhook` log a warning at start saying so. The windows are kept in the process.

```python
@bot.on_message(commands="report", throttle=30)
def daily_report(message: Message) -> None:
    bot.reply_to(message, "Today: 3 orders, 2 delivered")


@bot.on_throttled
def slow_down(message: Message) -> None:
    bot.answer_to(message, "One report per 30 seconds, please")
```

## On AsyncBot

The same names, awaited where the call is (`download`, `deep_link`, `broadcast`, the sends); `run_in_background` takes
an `async def` and is not awaited, and `send` of a broadcast is an `async def`.

```python
async def evening_news() -> None:
    async with AsyncBot(TOKEN, parse_mode="HTML", link_preview=False) as news_bot:
        link = await news_bot.deep_link("news")

        async def send(chat_id: int) -> None:
            text = html.join([html.bold("Evening news"), "\nTea is 10% off. ", html.link("Tell a friend", link)])
            await news_bot.send_message(chat_id, text)

        task = news_bot.run_in_background(news_bot.broadcast, subscribers, send)  # returns at once
        news = await task
        log.info("evening news: %d sent, %d blocked", len(news.sent), len(news.blocked))


asyncio.run(evening_news())
```
