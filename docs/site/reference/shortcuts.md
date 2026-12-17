# Shortcuts

Methods that take a received object (a `Message`, a `CallbackQuery`, …) and call one Bot API method with the chat, message or query read from it.

### `reply_to` { #reply_to }

Shortcut; awaited on AsyncBot.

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

Send a text message into the chat (and topic) of a message, as a reply to it.

From `message`:

- `business_connection_id`: `message.business_connection_id`
- `chat_id`: `message.chat.id`
- `message_thread_id`: `message.message_thread_id` if `message.is_topic_message`
- `direct_messages_topic_id`: `message.direct_messages_topic.topic_id`
- `reply_parameters`: `ReplyParameters(message_id=message.message_id)`

Parameters:

- `text`: Text of the message to be sent, 1-4096 characters after entities parsing
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `parse_mode`: Optional. Mode for parsing entities in the message text. See formatting options for more details.
- `entities`: Optional. A JSON-serialized list of special entities that appear in message text, which can be specified instead of parse_mode
- `link_preview_options`: Optional. Link preview generation options for the message
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a text longer than 4096 characters goes out as several messages (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
from tgforge.utils import keyboards

days = keyboards.reply_keyboard(["Today", "Tomorrow"], columns=2, resize_keyboard=True)
bot.reply_to(message, "When should we deliver?", reply_markup=days)
```

Calls [`send_message`](bot-api-methods.md#send_message) (sendMessage): <https://core.telegram.org/bots/api#sendmessage>

[Bot API docs](https://core.telegram.org/bots/api#sendmessage)

### `answer_to` { #answer_to }

Shortcut; awaited on AsyncBot.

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

Send a text message into the chat (and topic) of a message, without replying to it.

From `message`:

- `business_connection_id`: `message.business_connection_id`
- `chat_id`: `message.chat.id`
- `message_thread_id`: `message.message_thread_id` if `message.is_topic_message`
- `direct_messages_topic_id`: `message.direct_messages_topic.topic_id`

Parameters:

- `text`: Text of the message to be sent, 1-4096 characters after entities parsing
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `parse_mode`: Optional. Mode for parsing entities in the message text. See formatting options for more details.
- `entities`: Optional. A JSON-serialized list of special entities that appear in message text, which can be specified instead of parse_mode
- `link_preview_options`: Optional. Link preview generation options for the message
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a text longer than 4096 characters goes out as several messages (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
from tgforge.utils import html

name = message.from_user.first_name if message.from_user else "there"  # html.bold() escapes it
bot.answer_to(message, f"Hello, {html.bold(name)}!", parse_mode="HTML")
```

Calls [`send_message`](bot-api-methods.md#send_message) (sendMessage): <https://core.telegram.org/bots/api#sendmessage>

[Bot API docs](https://core.telegram.org/bots/api#sendmessage)

### `edit_text` { #edit_text }

Shortcut; awaited on AsyncBot.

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

Edit the text of a message.

From `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Not offered (never sent): inline_message_id.

Parameters:

- `text`: Optional. New text of the message, 1-4096 characters after entity parsing; required if rich_message isn't specified
- `parse_mode`: Optional. Mode for parsing entities in the message text. See formatting options for more details.
- `entities`: Optional. A JSON-serialized list of special entities that appear in message text, which can be specified instead of parse_mode
- `link_preview_options`: Optional. Link preview generation options for the message
- `rich_message`: Optional. New rich content of the message; required if text isn't specified. Direct upload of new files and explicit upload of files by a URL aren't supported when an inline message is edited.
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard
- `fallback`: Optional. `"send"` to send instead (below).

With the bot's `safe_edits` on (the default), [`MessageNotModified`](errors.md#MessageNotModified) is not raised: the call returns `message` (`True` for InaccessibleMessage).

`fallback="send"` (off unless passed): when the call fails with [`MessageToEditNotFound`](errors.md#MessageToEditNotFound) or [`MessageCantBeEdited`](errors.md#MessageCantBeEdited), call [`send_message`](bot-api-methods.md#send_message) (sendMessage) instead and return its result, with, from `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_thread_id`: `message.message_thread_id` if `message.is_topic_message` for Message; `None` for InaccessibleMessage
- `direct_messages_topic_id`: `message.direct_messages_topic.topic_id` for Message; `None` for InaccessibleMessage

and the given text, parse_mode, entities, link_preview_options, reply_markup. It needs text; `ValueError` without. send_message has no rich_message: `ValueError` with it.

Example:

```python
from tgforge.utils import keyboards

sent = bot.reply_to(message, "Searching flights...")
markup = keyboards.inline_keyboard([keyboards.button("Book", data="book:LH123")])
bot.edit_text(sent, "Found <b>3</b> flights", parse_mode="HTML", reply_markup=markup)
```

Calls [`edit_message_text`](bot-api-methods.md#edit_message_text) (editMessageText): <https://core.telegram.org/bots/api#editmessagetext>

[Bot API docs](https://core.telegram.org/bots/api#editmessagetext)

### `edit_caption` { #edit_caption }

Shortcut; awaited on AsyncBot.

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

Edit the caption of a message.

From `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Not offered (never sent): inline_message_id.

Parameters:

- `caption`: Optional. New caption of the message, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the message caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media. Supported only for animation, live photo, paid media, photo, video and widget messages.
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

With the bot's `safe_edits` on (the default), [`MessageNotModified`](errors.md#MessageNotModified) is not raised: the call returns `message` (`True` for InaccessibleMessage).

Example:

```python
sent = bot.send_photo(123456789, InputFile("sencha.jpg"), caption="Sencha, 100 g: 12 EUR")
# a message the bot sent; returns the edited Message
bot.edit_caption(sent, "Sencha, 100 g: <s>12</s> 9 EUR", parse_mode="HTML")
```

Calls [`edit_message_caption`](bot-api-methods.md#edit_message_caption) (editMessageCaption): <https://core.telegram.org/bots/api#editmessagecaption>

[Bot API docs](https://core.telegram.org/bots/api#editmessagecaption)

### `edit_media` { #edit_media }

Shortcut; awaited on AsyncBot.

```python
bot.edit_media(
    message: Message | InaccessibleMessage,
    /,
    media: InputMedia,
    *,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

Replace the media of a message (or turn a text message into a media one).

From `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Not offered (never sent): inline_message_id.

Parameters:

- `media`: A JSON-serialized object for the new media content of the message
- `reply_markup`: Optional. A JSON-serialized object for a new inline keyboard

With the bot's `safe_edits` on (the default), [`MessageNotModified`](errors.md#MessageNotModified) is not raised: the call returns `message` (`True` for InaccessibleMessage).

Example:

```python
sent = bot.send_photo(123456789, InputFile("chart-may.png"), caption="Sales in May")
# a new upload or a file_id; the caption goes with the new media
chart = InputMediaPhoto(media=InputFile("chart-june.png"), caption="Sales in June")
bot.edit_media(sent, chart)  # a message the bot sent; returns the edited Message
```

Calls [`edit_message_media`](bot-api-methods.md#edit_message_media) (editMessageMedia): <https://core.telegram.org/bots/api#editmessagemedia>

[Bot API docs](https://core.telegram.org/bots/api#editmessagemedia)

### `edit_reply_markup` { #edit_reply_markup }

Shortcut; awaited on AsyncBot.

```python
bot.edit_reply_markup(
    message: Message | InaccessibleMessage,
    /,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message | Literal[True]
```

Edit the inline keyboard of a message.

From `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Not offered (never sent): inline_message_id.

Parameters:

- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

With the bot's `safe_edits` on (the default), [`MessageNotModified`](errors.md#MessageNotModified) is not raised: the call returns `message` (`True` for InaccessibleMessage).

Example:

```python
from tgforge.utils import keyboards

vote = keyboards.inline_keyboard([keyboards.button("Vote for Sencha", data="vote:sencha")])
sent = bot.send_message(-1001234567890, "Tea of the month?", reply_markup=vote)
# voting closed: without reply_markup, the inline keyboard is removed (Client.cpp sends none)
bot.edit_reply_markup(sent)
```

Calls [`edit_message_reply_markup`](bot-api-methods.md#edit_message_reply_markup) (editMessageReplyMarkup):

[Bot API docs](https://core.telegram.org/bots/api#editmessagereplymarkup)

### `delete` { #delete }

Shortcut; awaited on AsyncBot.

```python
bot.delete(message: Message | InaccessibleMessage, /) -> Literal[True]
```

Delete a message.

From `message`:

- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Example:

```python
bot.delete(message)
bot.answer_to(message, "Deleted: never send a password in a chat.")
```

Calls [`delete_message`](bot-api-methods.md#delete_message) (deleteMessage): <https://core.telegram.org/bots/api#deletemessage>

[Bot API docs](https://core.telegram.org/bots/api#deletemessage)

### `answer_callback` { #answer_callback }

Shortcut; awaited on AsyncBot.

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

Answer a callback query (a pressed inline keyboard button).

From `callback_query`:

- `callback_query_id`: `callback_query.id`

Parameters:

- `text`: Optional. Text of the notification. If not specified, nothing will be shown to the user, 0-200 characters.
- `show_alert`: Optional. If True, an alert will be shown by the client instead of a notification at the top of the chat screen. Defaults to False.
- `url`: Optional. URL that will be opened by the user's client. If you have created a Game and accepted the conditions via @BotFather, specify the URL that opens your game - note that this will only work if the query comes from a callback_game button. Otherwise, you may use links like t.me/your_bot?start=XXXX that open your bot with a parameter.
- `cache_time`: Optional. The maximum amount of time in seconds that the result of the callback query may be cached client-side. Defaults to 0.

Example:

```python
bot.answer_callback(callback_query, "Sorry, this offer has expired", show_alert=True)
```

Calls [`answer_callback_query`](bot-api-methods.md#answer_callback_query) (answerCallbackQuery):

[Bot API docs](https://core.telegram.org/bots/api#answercallbackquery)

### `answer_inline` { #answer_inline }

Shortcut; awaited on AsyncBot.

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

Answer an inline query with a list of results.

From `inline_query`:

- `inline_query_id`: `inline_query.id`

Parameters:

- `results`: A JSON-serialized Array of results for the inline query
- `cache_time`: Optional. The maximum amount of time in seconds that the result of the inline query may be cached on the server. Defaults to 300.
- `is_personal`: Optional. Pass True if results may be cached on the server side only for the user that sent the query. By default, results may be returned to any user who sends the same query.
- `next_offset`: Optional. Pass the offset that a client should send in the next query with the same text to receive more results. Pass an empty string if there are no more results or if you don't support pagination. Offset length can't exceed 64 bytes.
- `button`: Optional. A JSON-serialized object describing a button to be shown above inline query results

Example:

```python
article = InlineQueryResultArticle(
    id="tea-1",
    title=f"Tea for {inline_query.query!r}",
    input_message_content=InputTextMessageContent(message_text="Try <b>green tea</b>", parse_mode="HTML"),
)
bot.answer_inline(inline_query, [article], cache_time=60, is_personal=True)
```

Calls [`answer_inline_query`](bot-api-methods.md#answer_inline_query) (answerInlineQuery): <https://core.telegram.org/bots/api#answerinlinequery>

[Bot API docs](https://core.telegram.org/bots/api#answerinlinequery)

### `answer_shipping` { #answer_shipping }

Shortcut; awaited on AsyncBot.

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

Answer a shipping query (a flexible-price invoice asked for shipping options).

From `shipping_query`:

- `shipping_query_id`: `shipping_query.id`

Parameters:

- `ok`: Pass True if delivery to the specified address is possible and False if there are any problems (for example, if delivery to the specified address is not possible)
- `shipping_options`: Optional. Required if ok is True. A JSON-serialized Array of available shipping options.
- `error_message`: Optional. Required if ok is False. Error message in human-readable form that explains why it is impossible to complete the order (e.g. “Sorry, delivery to your desired address is unavailable”). Telegram will display this message to the user.

Example:

```python
# in an on_shipping_query handler; prices in the smallest units of the invoice's currency: 490 is
# 4.90 EUR
delivery = [LabeledPrice(label="Delivery", amount=490)]
options = [ShippingOption(id="dhl", title="DHL, 3-5 days", prices=delivery)]
if shipping_query.shipping_address.country_code == "DE":  # ISO 3166-1 alpha-2
    express = [LabeledPrice(label="Express delivery", amount=1290)]
    options.append(ShippingOption(id="express", title="Express, next day", prices=express))
# ok=False with an error_message is refused by the current Bot API server (see the
# ThereMustBeAtLeastOneShippingOption error)
bot.answer_shipping(shipping_query, True, shipping_options=options)
```

Calls [`answer_shipping_query`](bot-api-methods.md#answer_shipping_query) (answerShippingQuery):

[Bot API docs](https://core.telegram.org/bots/api#answershippingquery)

### `answer_pre_checkout` { #answer_pre_checkout }

Shortcut; awaited on AsyncBot.

```python
bot.answer_pre_checkout(
    pre_checkout_query: PreCheckoutQuery,
    /,
    ok: bool,
    *,
    error_message: str | None = None,
) -> Literal[True]
```

Answer a pre-checkout query (confirm or reject the order before payment).

From `pre_checkout_query`:

- `pre_checkout_query_id`: `pre_checkout_query.id`

Parameters:

- `ok`: Specify True if everything is alright (goods are available, etc.) and the bot is ready to proceed with the order. Use False if there are any problems.
- `error_message`: Optional. Required if ok is False. Error message in human-readable form that explains the reason for failure to proceed with the checkout (e.g. "Sorry, somebody just bought the last of our amazing black T-shirts while you were busy filling out your payment details. Please choose a different color or garment!"). Telegram will display this message to the user.

Example:

```python
# in an on_pre_checkout_query handler; answer within 10 seconds
tea = pre_checkout_query.invoice_payload.removeprefix("order:")  # the invoice's payload
in_stock = {"sencha": 12, "gyokuro": 0}
if in_stock.get(tea, 0) > 0:
    bot.answer_pre_checkout(pre_checkout_query, True)
else:
    # required with ok=False: Telegram shows the error message to the user
    sold_out = f"Sorry, {tea.capitalize()} has just sold out"
    bot.answer_pre_checkout(pre_checkout_query, False, error_message=sold_out)
```

Calls [`answer_pre_checkout_query`](bot-api-methods.md#answer_pre_checkout_query) (answerPreCheckoutQuery):

[Bot API docs](https://core.telegram.org/bots/api#answerprecheckoutquery)

### `answer_widget` { #answer_widget }

Shortcut; awaited on AsyncBot.

```python
bot.answer_widget(widget_query: WidgetQuery | SharedWidgetQuery, /, data: str | None = None) -> Literal[True]
```

Answer a query from a widget or a shared widget (optionally with data for the widget).

From `widget_query`:

- `widget_query_id`: `widget_query.id`

Parameters:

- `data`: Optional. Data to be returned to the widget, 0-1024 bytes

Example:

```python
import json

# in an on_widget_query handler; answer within 15 seconds
in_stock = {"sencha": 12, "gyokuro": 0}
count = in_stock.get(widget_query.data, 0)  # the query's data, 1-64 bytes
# 0-1024 bytes, received only by the widget that sent the query; the widget's own data is changed
# with edit_message_widget_data or edit_shared_widget_data
bot.answer_widget(widget_query, json.dumps({"in_stock": count}))
```

Calls [`answer_widget_query`](bot-api-methods.md#answer_widget_query) (answerWidgetQuery): <https://core.telegram.org/bots/api#answerwidgetquery>

[Bot API docs](https://core.telegram.org/bots/api#answerwidgetquery)

### `forward` { #forward }

Shortcut; awaited on AsyncBot.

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

Forward a message to another chat.

From `message`:

- `from_chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be forwarded; required if the message is forwarded to a direct messages chat
- `video_start_timestamp`: Optional. New start timestamp for the forwarded video in the message
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the forwarded message from forwarding and saving
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; only available when forwarding to private chats
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only

Example:

```python
bot.forward(message, -1001234567890)  # to the support group, with "Forwarded from"
```

Calls [`forward_message`](bot-api-methods.md#forward_message) (forwardMessage): <https://core.telegram.org/bots/api#forwardmessage>

[Bot API docs](https://core.telegram.org/bots/api#forwardmessage)

### `copy` { #copy }

Shortcut; awaited on AsyncBot.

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

Copy a message to another chat, without a link to the original.

From `message`:

- `from_chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `video_start_timestamp`: Optional. New start timestamp for the copied video in the message
- `caption`: Optional. New caption for media, 0-1024 characters after entities parsing. If not specified, the original caption is kept.
- `parse_mode`: Optional. Mode for parsing entities in the new caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the new caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media. Ignored if a new caption isn't specified.
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; only available when copying to private chats
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
copied = bot.copy(message, -1001234567890)  # no "Forwarded from"; returns only the new id
bot.answer_to(message, f"Posted to the channel as message {copied.message_id}")
```

Calls [`copy_message`](bot-api-methods.md#copy_message) (copyMessage): <https://core.telegram.org/bots/api#copymessage>

[Bot API docs](https://core.telegram.org/bots/api#copymessage)

### `pin` { #pin }

Shortcut; awaited on AsyncBot.

```python
bot.pin(message: Message | InaccessibleMessage, /, *, disable_notification: bool | None = None) -> Literal[True]
```

Pin a message in its chat.

From `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Parameters:

- `disable_notification`: Optional. Pass True if it is not necessary to send a notification to all chat members about the new pinned message. Notifications are always disabled in channels and private chats.

Example:

```python
sent = bot.send_message(-1001234567890, "Tasting on Sunday at 11:00. Sign up below!")
# the bot needs the can_pin_messages right in a group, can_edit_messages in a channel
bot.pin(sent)
```

Calls [`pin_chat_message`](bot-api-methods.md#pin_chat_message) (pinChatMessage): <https://core.telegram.org/bots/api#pinchatmessage>

[Bot API docs](https://core.telegram.org/bots/api#pinchatmessage)

### `unpin` { #unpin }

Shortcut; awaited on AsyncBot.

```python
bot.unpin(message: Message | InaccessibleMessage, /) -> Literal[True]
```

Unpin a message in its chat.

From `message`:

- `business_connection_id`: `message.business_connection_id` for Message; `None` for InaccessibleMessage
- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Example:

```python
sent = bot.send_message(-1001234567890, "Tasting on Sunday at 11:00. Sign up below!")
bot.pin(sent)
# after the tasting: this message, not the most recent pinned one; the bot needs the
# can_pin_messages right in a group, can_edit_messages in a channel
bot.unpin(sent)
```

Calls [`unpin_chat_message`](bot-api-methods.md#unpin_chat_message) (unpinChatMessage): <https://core.telegram.org/bots/api#unpinchatmessage>

[Bot API docs](https://core.telegram.org/bots/api#unpinchatmessage)

### `react` { #react }

Shortcut; awaited on AsyncBot.

```python
bot.react(
    message: Message | InaccessibleMessage,
    /,
    reaction: Sequence[ReactionType] | None = None,
    *,
    is_big: bool | None = None,
) -> Literal[True]
```

Set (or, with no reaction, remove) the bot's reaction on a message.

From `message`:

- `chat_id`: `message.chat.id`
- `message_id`: `message.message_id`

Parameters:

- `reaction`: Optional. A JSON-serialized list of reaction types to set on the message. Currently, as non-premium users, bots can set up to one reaction per message. A custom emoji reaction can be used if it is either already present on the message or explicitly allowed by chat administrators. Paid reactions can't be used by bots.
- `is_big`: Optional. Pass True to set the reaction with a big animation

Example:

```python
bot.react(message, [ReactionTypeEmoji(emoji="👀")])  # bots can set up to one reaction per message
bot.reply_to(message, "Your order #1042 is confirmed")
bot.react(message)  # without a reaction: the bot's reaction is removed
```

Calls [`set_message_reaction`](bot-api-methods.md#set_message_reaction) (setMessageReaction): <https://core.telegram.org/bots/api#setmessagereaction>

[Bot API docs](https://core.telegram.org/bots/api#setmessagereaction)
