# Shortcuts

Methods that take a received object (a `Message`, a `CallbackQuery`, …) and call one Bot API method with the chat, message or query read from it.

## `reply_to`

Shortcut; awaited on AsyncBot. Send a text message into the chat (and topic) of a message, as a reply to it.

```python
bot.reply_to(
    message: Message,
    /,
    text: str,
    *,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `answer_to`

Shortcut; awaited on AsyncBot. Send a text message into the chat (and topic) of a message, without replying to it.

```python
bot.answer_to(
    message: Message,
    /,
    text: str,
    *,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

## `edit_text`

Shortcut; awaited on AsyncBot. Edit the text of a message.

```python
bot.edit_text(
    message: Message | InaccessibleMessage,
    /,
    text: str | None = None,
    *,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    rich_message: InputRichMessage | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    fallback: Literal['send'] | None = None,
) -> Message | Literal[True]
```

## `edit_caption`

Shortcut; awaited on AsyncBot. Edit the caption of a message.

```python
bot.edit_caption(
    message: Message | InaccessibleMessage,
    /,
    caption: str | None = None,
    *,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `edit_media`

Shortcut; awaited on AsyncBot. Replace the media of a message (or turn a text message into a media one).

```python
bot.edit_media(
    message: Message | InaccessibleMessage,
    /,
    media: InputMedia,
    *,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `edit_reply_markup`

Shortcut; awaited on AsyncBot. Edit the inline keyboard of a message.

```python
bot.edit_reply_markup(
    message: Message | InaccessibleMessage,
    /,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `delete`

Shortcut; awaited on AsyncBot. Delete a message.

```python
bot.delete(message: Message | InaccessibleMessage, /) -> Literal[True]
```

## `answer_callback`

Shortcut; awaited on AsyncBot. Answer a callback query (a pressed inline keyboard button).

```python
bot.answer_callback(
    callback_query: CallbackQuery,
    /,
    text: str | None = None,
    *,
    show_alert: bool | None = None,
    url: str | None = None,
    cache_time: int | None = None,
) -> Literal[True]
```

## `answer_inline`

Shortcut; awaited on AsyncBot. Answer an inline query with a list of results.

```python
bot.answer_inline(
    inline_query: InlineQuery,
    /,
    results: Sequence[InlineQueryResult],
    *,
    cache_time: int | None = None,
    is_personal: bool | None = None,
    next_offset: str | None = None,
    button: InlineQueryResultsButton | None = None,
) -> Literal[True]
```

## `answer_shipping`

Shortcut; awaited on AsyncBot. Answer a shipping query (a flexible-price invoice asked for shipping options).

```python
bot.answer_shipping(
    shipping_query: ShippingQuery,
    /,
    ok: bool,
    *,
    shipping_options: Sequence[ShippingOption] | None = None,
    error_message: str | None = None,
) -> Literal[True]
```

## `answer_pre_checkout`

Shortcut; awaited on AsyncBot. Answer a pre-checkout query (confirm or reject the order before payment).

```python
bot.answer_pre_checkout(
    pre_checkout_query: PreCheckoutQuery,
    /,
    ok: bool,
    *,
    error_message: str | None = None,
) -> Literal[True]
```

## `answer_widget`

Shortcut; awaited on AsyncBot. Answer a query from a widget or a shared widget (optionally with data for the widget).

```python
bot.answer_widget(widget_query: WidgetQuery | SharedWidgetQuery, /, data: str | None = None) -> Literal[True]
```

## `forward`

Shortcut; awaited on AsyncBot. Forward a message to another chat.

```python
bot.forward(
    message: Message | InaccessibleMessage,
    /,
    chat_id: int | str,
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    video_start_timestamp: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
) -> Message
```

## `copy`

Shortcut; awaited on AsyncBot. Copy a message to another chat, without a link to the original.

```python
bot.copy(
    message: Message | InaccessibleMessage,
    /,
    chat_id: int | str,
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    video_start_timestamp: int | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> MessageId
```

## `pin`

Shortcut; awaited on AsyncBot. Pin a message in its chat.

```python
bot.pin(message: Message | InaccessibleMessage, /, *, disable_notification: bool | None = None) -> Literal[True]
```

## `unpin`

Shortcut; awaited on AsyncBot. Unpin a message in its chat.

```python
bot.unpin(message: Message | InaccessibleMessage, /) -> Literal[True]
```

## `react`

Shortcut; awaited on AsyncBot. Set (or, with no reaction, remove) the bot's reaction on a message.

```python
bot.react(
    message: Message | InaccessibleMessage,
    /,
    reaction: Sequence[ReactionType] | None = None,
    *,
    is_big: bool | None = None,
) -> Literal[True]
```
