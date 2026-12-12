# Types: Getting updates

The types that a method of the section "Getting updates" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `Update`

Type (tgforge.types). This object represents an incoming update.

```python
class Update
Update(
    *,
    update_id: int,
    message: Message | None = None,
    edited_message: Message | None = None,
    channel_post: Message | None = None,
    edited_channel_post: Message | None = None,
    business_connection: BusinessConnection | None = None,
    business_message: Message | None = None,
    edited_business_message: Message | None = None,
    deleted_business_messages: BusinessMessagesDeleted | None = None,
    guest_message: Message | None = None,
    message_reaction: MessageReactionUpdated | None = None,
    message_reaction_count: MessageReactionCountUpdated | None = None,
    inline_query: InlineQuery | None = None,
    chosen_inline_result: ChosenInlineResult | None = None,
    callback_query: CallbackQuery | None = None,
    widget_query: WidgetQuery | None = None,
    shared_widget_query: SharedWidgetQuery | None = None,
    shipping_query: ShippingQuery | None = None,
    pre_checkout_query: PreCheckoutQuery | None = None,
    purchased_paid_media: PaidMediaPurchased | None = None,
    poll: Poll | None = None,
    poll_answer: PollAnswer | None = None,
    my_chat_member: ChatMemberUpdated | None = None,
    chat_member: ChatMemberUpdated | None = None,
    chat_join_request: ChatJoinRequest | None = None,
    chat_boost: ChatBoostUpdated | None = None,
    removed_chat_boost: ChatBoostRemoved | None = None,
    managed_bot: ManagedBotUpdated | None = None,
    subscription: BotSubscriptionUpdated | None = None,
    stopped_message_generation: MessageGenerationStopped | None = None,
)
```

## `WebhookInfo`

Type (tgforge.types). Describes the current status of a webhook.

```python
class WebhookInfo
WebhookInfo(
    *,
    url: str,
    has_custom_certificate: bool,
    pending_update_count: int,
    ip_address: str | None = None,
    last_error_date: int | None = None,
    last_error_message: str | None = None,
    last_synchronization_error_date: int | None = None,
    max_connections: int | None = None,
    allowed_updates: list[str] | None = None,
)
```

## `InputFile`

Class (tgforge). The contents of a file to be uploaded with multipart/form-data.

```python
class InputFile
InputFile(
    source: str | os.PathLike[str] | bytes | bytearray | memoryview | IO[bytes],
    *,
    filename: str | None = None,
    content_type: str | None = None,
)
```
