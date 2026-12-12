# Conveniences: options and helpers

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

## `html.Html`

Class (tgforge.utils.html). A `str` holding Telegram HTML markup: the helpers of this module pass it through without escaping it again.

```python
class html.Html
```

## `html.blockquote`

Function (tgforge.utils.html). `<blockquote>text</blockquote>`, or `<blockquote expandable>` (collapsed until tapped).

```python
html.blockquote(text: str, *, expandable: bool = False) -> Html
```

## `html.bold`

Function (tgforge.utils.html). `<b>text</b>`.

```python
html.bold(text: str) -> Html
```

## `html.code`

Function (tgforge.utils.html). `<code>text</code>`: inline fixed-width text (no language: the Bot API takes one only in `pre`).

```python
html.code(text: str) -> Html
```

## `html.custom_emoji`

Function (tgforge.utils.html). `<tg-emoji emoji-id="emoji_id">text</tg-emoji>`; `text` is the emoji shown where custom ones cannot be.

```python
html.custom_emoji(text: str, emoji_id: str) -> Html
```

## `html.escape`

Function (tgforge.utils.html). `text` with `&`, `<` and `>` replaced by `&amp;`, `&lt;` and `&gt;`; an `Html` unchanged.

```python
html.escape(text: str) -> Html
```

## `html.italic`

Function (tgforge.utils.html). `<i>text</i>`.

```python
html.italic(text: str) -> Html
```

## `html.join`

Function (tgforge.utils.html). The `parts` joined with `separator`, each plain `str` escaped and each `Html` kept as it is.

```python
html.join(parts: Iterable[str], separator: str = '') -> Html
```

## `html.link`

Function (tgforge.utils.html). `<a href="url">text</a>`.

```python
html.link(text: str, url: str) -> Html
```

## `html.mention`

Function (tgforge.utils.html). `<a href="tg://user?id=user_id">text</a>`: an inline mention of a user.

```python
html.mention(text: str, user_id: int) -> Html
```

## `html.pre`

Function (tgforge.utils.html). `<pre>text</pre>`, or `<pre><code class="language-…">text</code></pre>` with a `language`.

```python
html.pre(text: str, *, language: str | None = None) -> Html
```

## `html.spoiler`

Function (tgforge.utils.html). `<tg-spoiler>text</tg-spoiler>`.

```python
html.spoiler(text: str) -> Html
```

## `html.strikethrough`

Function (tgforge.utils.html). `<s>text</s>`.

```python
html.strikethrough(text: str) -> Html
```

## `html.underline`

Function (tgforge.utils.html). `<u>text</u>`.

```python
html.underline(text: str) -> Html
```

## `keyboards.button`

Function (tgforge.utils.keyboards). An `InlineKeyboardButton` with exactly one action.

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

## `keyboards.inline_keyboard`

Function (tgforge.utils.keyboards). An `InlineKeyboardMarkup`: a flat list cut into rows of `columns` buttons, or a list of lists kept as the given rows (`columns` is then not allowed).

```python
keyboards.inline_keyboard(
    buttons: Iterable[InlineKeyboardButton] | Iterable[Sequence[InlineKeyboardButton]],
    *,
    columns: int = 1,
) -> InlineKeyboardMarkup
```

## `keyboards.page_of`

Function (tgforge.utils.keyboards). Page `number` (from 1) of `items`, `per_page` items a page: a slice of the same type (a list gives a list).

```python
keyboards.page_of(items: Sequence[_T], number: int, *, per_page: int) -> Sequence[_T]
```

## `keyboards.pagination`

Function (tgforge.utils.keyboards). A row of page buttons: `«` first, `‹` previous, `page/pages`, `›` next, `»` last.

```python
keyboards.pagination(page: int, pages: int, *, prefix: str) -> list[InlineKeyboardButton]
```

## `keyboards.reply_keyboard`

Function (tgforge.utils.keyboards). A `ReplyKeyboardMarkup`, rows as in `inline_keyboard`.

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

## `broadcast.BroadcastReport`

Class (tgforge.utils.broadcast). Where a broadcast got to: every chat id it was given is in exactly one list, in the order they were sent.

```python
class broadcast.BroadcastReport
broadcast.BroadcastReport(
    sent: list[int | str] = <factory>,
    blocked: list[int | str] = <factory>,
    failed: list[tuple[int | str, TelegramError | TransportError]] = <factory>,
)
```
