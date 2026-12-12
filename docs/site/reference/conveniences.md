# Conveniences

The options of `Bot(...)` / `AsyncBot(...)`:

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

The conveniences that are on by default and the value of the option that switches each off:

| Switch | Default | Off | What it does |
|---|---|---|---|
| `safe_edits` | `True` | `False` | The `edit_*` shortcuts treat `MessageNotModified` (nothing changed) as success. |
| `auto_answer_callbacks` | `True` | `False` | Answer a callback query that a matched handler left unanswered. |
| `collect_albums` | `True` | `False` | Dispatch an album once, its parts in `context.album`. |
| `flood_retries` | `3` | `0` | How many times a call refused with `TooManyRequests` is sent again (`0`: off). |

The helpers of `tgforge.utils` (`from tgforge.utils import html, keyboards`):

### `html.Html` { #html.Html }

Class (tgforge.utils.html).

```python
class html.Html
```

A `str` holding Telegram HTML markup: the helpers of this module pass it through without escaping it again.

`Html("<b>x</b>")` marks text you wrote yourself as markup. Ordinary `str` operations (`+`, `.format`, an f-string) return a plain `str`; build combined markup with [`join`](#html.join) to keep it `Html`.

### `html.blockquote` { #html.blockquote }

Function (tgforge.utils.html).

```python
html.blockquote(text: str, *, expandable: bool = False) -> Html
```

`<blockquote>text</blockquote>`, or `<blockquote expandable>` (collapsed until tapped).

### `html.bold` { #html.bold }

Function (tgforge.utils.html).

```python
html.bold(text: str) -> Html
```

`<b>text</b>`.

### `html.code` { #html.code }

Function (tgforge.utils.html).

```python
html.code(text: str) -> Html
```

`<code>text</code>`: inline fixed-width text (no language: the Bot API takes one only in [`pre`](#html.pre)).

### `html.custom_emoji` { #html.custom_emoji }

Function (tgforge.utils.html).

```python
html.custom_emoji(text: str, emoji_id: str) -> Html
```

`<tg-emoji emoji-id="emoji_id">text</tg-emoji>`; `text` is the emoji shown where custom ones cannot be.

### `html.escape` { #html.escape }

Function (tgforge.utils.html).

```python
html.escape(text: str) -> Html
```

`text` with `&`, `<` and `>` replaced by `&amp;`, `&lt;` and `&gt;`; an [`Html`](#html.Html) unchanged.

### `html.italic` { #html.italic }

Function (tgforge.utils.html).

```python
html.italic(text: str) -> Html
```

`<i>text</i>`.

### `html.join` { #html.join }

Function (tgforge.utils.html).

```python
html.join(parts: Iterable[str], separator: str = '') -> Html
```

The `parts` joined with `separator`, each plain `str` escaped and each [`Html`](#html.Html) kept as it is.

### `html.link` { #html.link }

Function (tgforge.utils.html).

```python
html.link(text: str, url: str) -> Html
```

`<a href="url">text</a>`.

### `html.mention` { #html.mention }

Function (tgforge.utils.html).

```python
html.mention(text: str, user_id: int) -> Html
```

`<a href="tg://user?id=user_id">text</a>`: an inline mention of a user.

### `html.pre` { #html.pre }

Function (tgforge.utils.html).

```python
html.pre(text: str, *, language: str | None = None) -> Html
```

`<pre>text</pre>`, or `<pre><code class="language-…">text</code></pre>` with a `language`.

### `html.spoiler` { #html.spoiler }

Function (tgforge.utils.html).

```python
html.spoiler(text: str) -> Html
```

`<tg-spoiler>text</tg-spoiler>`.

### `html.strikethrough` { #html.strikethrough }

Function (tgforge.utils.html).

```python
html.strikethrough(text: str) -> Html
```

`<s>text</s>`.

### `html.underline` { #html.underline }

Function (tgforge.utils.html).

```python
html.underline(text: str) -> Html
```

`<u>text</u>`.

### `keyboards.button` { #keyboards.button }

Function (tgforge.utils.keyboards).

```python
keyboards.button(
    text: str,
    *,
    data: str | None = None,
    url: str | None = None,
    web_app: WebAppInfo | None = None,
    login_url: LoginUrl | None = None,
    switch_inline_query: str | None = None,
    switch_inline_query_current_chat: str | None = None,
    switch_inline_query_chosen_chat: SwitchInlineQueryChosenChat | None = None,
    copy_text: CopyTextButton | None = None,
    callback_game: CallbackGame | None = None,
    pay: bool = False,
    disabled: DisabledButton | None = None,
    icon_custom_emoji_id: str | None = None,
    style: InlineKeyboardButtonStyle | str | None = None,
) -> InlineKeyboardButton
```

An [`InlineKeyboardButton`](types.md#InlineKeyboardButton) with exactly one action.

`data` is the button's `callback_data`, read back as `callback_query.data`; every other keyword is the Bot API field of the same name. Exactly one action must be given (`pay` counts when `True`), otherwise a `ValueError`; so is `data` outside 1-64 bytes in UTF-8 (Telegram's limit: 64 bytes is 32 Cyrillic letters).

### `keyboards.inline_keyboard` { #keyboards.inline_keyboard }

Function (tgforge.utils.keyboards).

```python
keyboards.inline_keyboard(
    buttons: Iterable[InlineKeyboardButton] | Iterable[Sequence[InlineKeyboardButton]],
    *,
    columns: int = 1,
) -> InlineKeyboardMarkup
```

An [`InlineKeyboardMarkup`](types.md#InlineKeyboardMarkup): a flat list cut into rows of `columns` buttons, or a list of lists kept as the given rows (`columns` is then not allowed).

### `keyboards.page_of` { #keyboards.page_of }

Function (tgforge.utils.keyboards).

```python
keyboards.page_of(items: Sequence[_T], number: int, *, per_page: int) -> Sequence[_T]
```

Page `number` (from 1) of `items`, `per_page` items a page: a slice of the same type (a list gives a list).

A page past the end is empty (a stale button after the list shrank); `number` or `per_page` below 1 is a `ValueError`.

### `keyboards.pagination` { #keyboards.pagination }

Function (tgforge.utils.keyboards).

```python
keyboards.pagination(page: int, pages: int, *, prefix: str) -> list[InlineKeyboardButton]
```

A row of page buttons: `«` first, `‹` previous, `page/pages`, `›` next, `»` last.

Pages count from 1. Each button's `data` is `f"{prefix}{n}"`, the page it leads to (the middle button: the current page), read back with the `prefix=` filter. Buttons leading nowhere are left out: no first and previous on the first page, no next and last on the last one; one page only gives an empty row (`[]`), which you leave out of the keyboard. `page` outside `1..pages`, `pages` below 1, an empty `prefix` or data over 64 bytes is a `ValueError`.

### `keyboards.reply_keyboard` { #keyboards.reply_keyboard }

Function (tgforge.utils.keyboards).

```python
keyboards.reply_keyboard(
    buttons: Iterable[KeyboardButton | str] | Iterable[Sequence[KeyboardButton | str]],
    *,
    columns: int = 1,
    is_persistent: bool | None = None,
    resize_keyboard: bool | None = None,
    one_time_keyboard: bool | None = None,
    input_field_placeholder: str | None = None,
    selective: bool | None = None,
    force_reply: bool | None = None,
) -> ReplyKeyboardMarkup
```

A [`ReplyKeyboardMarkup`](types.md#ReplyKeyboardMarkup), rows as in [`inline_keyboard`](#keyboards.inline_keyboard).

A button is a [`KeyboardButton`](types.md#KeyboardButton) or a `str`, its text (a plain text button, as the Bot API allows). The keywords are the Bot API options of the markup; `None` leaves an option out (Telegram's default).

### `broadcast.BroadcastReport` { #broadcast.BroadcastReport }

Class (tgforge.utils.broadcast).

```python
class broadcast.BroadcastReport
broadcast.BroadcastReport(
    sent: list[int | str] = <factory>,
    blocked: list[int | str] = <factory>,
    failed: list[tuple[int | str, TelegramError | TransportError]] = <factory>,
)
```

Where a broadcast got to: every chat id it was given is in exactly one list, in the order they were sent.
