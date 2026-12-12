# Bot API methods: Updating messages

The Bot API methods of the section "Updating messages" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `edit_message_text`

Bot API method editMessageText; awaited on AsyncBot. Use this method to edit text, rich and game messages.

```python
bot.edit_message_text(
    text: str | None = None,
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
    inline_message_id: str | None = None,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    rich_message: InputRichMessage | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `edit_message_caption`

Bot API method editMessageCaption; awaited on AsyncBot. Use this method to edit captions of messages.

```python
bot.edit_message_caption(
    caption: str | None = None,
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
    inline_message_id: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `edit_message_media`

Bot API method editMessageMedia; awaited on AsyncBot. Use this method to edit animation, audio, document, live photo, photo, or video messages, or to replace a text or a rich message with media.

```python
bot.edit_message_media(
    media: InputMedia,
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
    inline_message_id: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `edit_message_live_location`

Bot API method editMessageLiveLocation; awaited on AsyncBot. Use this method to edit live location messages.

```python
bot.edit_message_live_location(
    latitude: float,
    longitude: float,
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
    inline_message_id: str | None = None,
    live_period: int | None = None,
    horizontal_accuracy: float | None = None,
    heading: int | None = None,
    proximity_alert_radius: int | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `stop_message_live_location`

Bot API method stopMessageLiveLocation; awaited on AsyncBot. Use this method to stop updating a live location message before live_period expires.

```python
bot.stop_message_live_location(
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
    inline_message_id: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

## `edit_message_checklist`

Bot API method editMessageChecklist; awaited on AsyncBot. Use this method to edit a checklist on behalf of a connected business account.

```python
bot.edit_message_checklist(
    business_connection_id: str,
    chat_id: int | str,
    message_id: int,
    checklist: InputChecklist,
    *,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

## `edit_message_widget_data`

Bot API method editMessageWidgetData; awaited on AsyncBot. Use this method to edit data of a widget in a message sent by the bot or via the bot (for inline bots).

```python
bot.edit_message_widget_data(
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    inline_message_id: str | None = None,
    public_data: str | None = None,
    chat_data: str | None = None,
) -> Literal[True]
```

## `edit_shared_widget_data`

Bot API method editSharedWidgetData; awaited on AsyncBot. Use this method to edit public data of a shared widget created by the bot.

```python
bot.edit_shared_widget_data(widget_id: str, public_data: str, *, cache_time: int | None = None) -> Literal[True]
```

## `edit_message_reply_markup`

Bot API method editMessageReplyMarkup; awaited on AsyncBot. Use this method to edit only the reply markup of messages.

```python
bot.edit_message_reply_markup(
    reply_markup: InlineKeyboardMarkup | None = None,
    chat_id: int | str | None = None,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
    inline_message_id: str | None = None,
) -> Message | Literal[True]
```

## `stop_poll`

Bot API method stopPoll; awaited on AsyncBot. Use this method to stop a poll which was sent by the bot.

```python
bot.stop_poll(
    chat_id: int | str,
    message_id: int,
    *,
    business_connection_id: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Poll
```

## `edit_ephemeral_message_text`

Bot API method editEphemeralMessageText; awaited on AsyncBot. Use this method to edit an ephemeral text or rich message.

```python
bot.edit_ephemeral_message_text(
    chat_id: int | str,
    receiver_user_id: int,
    ephemeral_message_id: int,
    text: str | None = None,
    *,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    rich_message: InputRichMessage | None = None,
    link_preview_options: LinkPreviewOptions | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Literal[True]
```

## `edit_ephemeral_message_media`

Bot API method editEphemeralMessageMedia; awaited on AsyncBot. Use this method to edit the media of an ephemeral message.

```python
bot.edit_ephemeral_message_media(
    chat_id: int | str,
    receiver_user_id: int,
    ephemeral_message_id: int,
    media: InputMedia,
    *,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Literal[True]
```

## `edit_ephemeral_message_caption`

Bot API method editEphemeralMessageCaption; awaited on AsyncBot. Use this method to edit the caption of an ephemeral message.

```python
bot.edit_ephemeral_message_caption(
    chat_id: int | str,
    receiver_user_id: int,
    ephemeral_message_id: int,
    caption: str | None = None,
    *,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Literal[True]
```

## `edit_ephemeral_message_reply_markup`

Bot API method editEphemeralMessageReplyMarkup; awaited on AsyncBot. Use this method to edit only the reply markup of an ephemeral message.

```python
bot.edit_ephemeral_message_reply_markup(
    chat_id: int | str,
    receiver_user_id: int,
    ephemeral_message_id: int,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Literal[True]
```

## `approve_suggested_post`

Bot API method approveSuggestedPost; awaited on AsyncBot. Use this method to approve a suggested post in a direct messages chat.

```python
bot.approve_suggested_post(chat_id: int, message_id: int, *, send_date: int | None = None) -> Literal[True]
```

## `decline_suggested_post`

Bot API method declineSuggestedPost; awaited on AsyncBot. Use this method to decline a suggested post in a direct messages chat.

```python
bot.decline_suggested_post(chat_id: int, message_id: int, *, comment: str | None = None) -> Literal[True]
```

## `delete_message`

Bot API method deleteMessage; awaited on AsyncBot. Use this method to delete a message, including service messages, with the following limitations: - A message can only be deleted if it was sent less than 48 hours ago.

```python
bot.delete_message(chat_id: int | str, message_id: int) -> Literal[True]
```

## `delete_messages`

Bot API method deleteMessages; awaited on AsyncBot. Use this method to delete multiple messages simultaneously.

```python
bot.delete_messages(chat_id: int | str, message_ids: Sequence[int]) -> Literal[True]
```

## `delete_ephemeral_message`

Bot API method deleteEphemeralMessage; awaited on AsyncBot. Use this method to delete an ephemeral message.

```python
bot.delete_ephemeral_message(chat_id: int | str, receiver_user_id: int, ephemeral_message_id: int) -> Literal[True]
```

## `delete_message_reaction`

Bot API method deleteMessageReaction; awaited on AsyncBot. Use this method to remove a reaction from a message in a group or a supergroup chat.

```python
bot.delete_message_reaction(
    chat_id: int | str,
    message_id: int,
    user_id: int | None = None,
    *,
    actor_chat_id: int | None = None,
) -> Literal[True]
```

## `delete_all_message_reactions`

Bot API method deleteAllMessageReactions; awaited on AsyncBot. Use this method to remove up to 10000 recent reactions in a group or a supergroup chat added by a given user or chat.

```python
bot.delete_all_message_reactions(
    chat_id: int | str,
    user_id: int | None = None,
    *,
    actor_chat_id: int | None = None,
) -> Literal[True]
```
