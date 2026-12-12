# Bot API methods: Rich messages

The Bot API methods of the section "Rich messages" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `send_rich_message`

Bot API method sendRichMessage; awaited on AsyncBot. Use this method to send rich messages.

```python
bot.send_rich_message(
    chat_id: int | str | None,
    rich_message: InputRichMessage,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `send_rich_message_draft`

Bot API method sendRichMessageDraft; awaited on AsyncBot. Use this method to stream a partial rich message to a user while the message is being generated.

```python
bot.send_rich_message_draft(
    chat_id: int,
    draft_id: int,
    rich_message: InputRichMessage,
    *,
    message_thread_id: int | None = None,
    can_stop: bool | None = None,
    keep_on_stop: bool | None = None,
) -> Literal[True]
```
