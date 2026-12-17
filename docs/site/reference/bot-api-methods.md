# Bot API methods

Every method of the Bot API in the order of the official docs, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

### `get_updates` { #get_updates }

Bot API method getUpdates; awaited on AsyncBot.

```python
bot.get_updates(
    *,
    offset: int | None = None,
    limit: int | None = None,
    timeout: int | None = None,
    allowed_updates: list[str] | None = None,
) -> list[Update]
```

Use this method to receive incoming updates using long polling (wiki). Returns an Array of Update objects.

Notes 1. This method will not work if an outgoing webhook is set up. 2. In order to avoid getting duplicate updates, recalculate offset after each server response.

Parameters:

- `offset`: Optional. Identifier of the first update to be returned. Must be greater by one than the highest among the identifiers of previously received updates. By default, updates starting with the earliest unconfirmed update are returned. An update is considered confirmed as soon as getUpdates is called with an offset higher than its update_id. The negative offset can be specified to retrieve updates starting from -offset update from the end of the updates queue. All previous updates will be forgotten.
- `limit`: Optional. Limits the number of updates to be retrieved. Values between 1-100 are accepted. Defaults to 100.
- `timeout`: Optional. Timeout in seconds for long polling. Defaults to 0, i.e. usual short polling. Should be positive; short polling should be used for testing purposes only.
- `allowed_updates`: Optional. A JSON-serialized list of the update types you want your bot to receive. For example, specify \["message", "edited_channel_post", "callback_query"\] to only receive updates of these types. See Update for a complete list of available update types. Specify an empty list to receive all update types except chat_member, message_reaction, and message_reaction_count (default). If not specified, the previous setting will be used. Please note that this parameter doesn't affect updates created before the call to getUpdates, so unwanted updates may be received for a short period of time.

Example:

```python
updates = bot.get_updates(timeout=30, allowed_updates=["message"])  # run_polling() loops this for you
for update in updates:
    if update.message:
        print(update.message.chat.id, update.message.text)  # e.g. to learn the chat_id of your chat
if updates:
    bot.get_updates(offset=updates[-1].update_id + 1)  # confirms them: they are not returned again
```

[Bot API docs](https://core.telegram.org/bots/api#getupdates)

### `set_webhook` { #set_webhook }

Bot API method setWebhook; awaited on AsyncBot.

```python
bot.set_webhook(
    url: str,
    *,
    certificate: InputFile | None = None,
    ip_address: str | None = None,
    max_connections: int | None = None,
    allowed_updates: list[str] | None = None,
    drop_pending_updates: bool | None = None,
    secret_token: str | None = None,
) -> Literal[True]
```

Use this method to specify a URL and receive incoming updates via an outgoing webhook. Whenever there is an update for the bot, we will send an HTTPS POST request to the specified URL, containing a JSON-serialized Update. In case of an unsuccessful request (a request with response HTTP status code different from 2XY), we will repeat the request and give up after a reasonable number of attempts. Returns True on success.

If you'd like to make sure that the webhook was set by you, you can specify secret data in the parameter secret_token. If specified, the request will contain a header “X-Telegram-Bot-Api-Secret-Token” with the secret token as content.

Notes 1. You will not be able to receive updates using getUpdates for as long as an outgoing webhook is set up. 2. To use a self-signed certificate, you need to upload your public key certificate using the certificate parameter. Please upload it as InputFile; sending a String will not work. 3. Ports currently supported for webhooks: 443, 80, 88, 8443. If you're having any trouble setting up webhooks, please check out this amazing guide to webhooks.

Parameters:

- `url`: HTTPS URL to send updates to. Use an empty string to remove webhook integration.
- `certificate`: Optional. Upload your public key certificate so that the root certificate in use can be checked. See our self-signed guide for details.
- `ip_address`: Optional. The fixed IP address which will be used to send webhook requests instead of the IP address resolved through DNS
- `max_connections`: Optional. The maximum allowed number of simultaneous HTTPS connections to the webhook for update delivery, 1-100. Defaults to 40. Use lower values to limit the load on your bot's server, and higher values to increase your bot's throughput.
- `allowed_updates`: Optional. A JSON-serialized list of the update types you want your bot to receive. For example, specify \["message", "edited_channel_post", "callback_query"\] to only receive updates of these types. See Update for a complete list of available update types. Specify an empty list to receive all update types except chat_member, message_reaction, and message_reaction_count (default). If not specified, the previous setting will be used. Please note that this parameter doesn't affect updates created before the call to setWebhook, so unwanted updates may be received for a short period of time.
- `drop_pending_updates`: Optional. Pass True to drop all pending updates
- `secret_token`: Optional. A secret token to be sent in a header “X-Telegram-Bot-Api-Secret-Token” in every webhook request, 1-256 characters. Only characters A-Z, a-z, 0-9, \_ and - are allowed. The header is useful to ensure that the request comes from a webhook set by you.

Example:

```python
# for a view in your own web framework; bot.run_webhook(url) sets the webhook itself
bot.set_webhook(
    "https://bot.example.com/telegram",
    secret_token="s3cr3t-T0ken",  # sent back in every request: check it with check_secret_token()
    allowed_updates=["message", "callback_query"],
)
```

[Bot API docs](https://core.telegram.org/bots/api#setwebhook)

### `delete_webhook` { #delete_webhook }

Bot API method deleteWebhook; awaited on AsyncBot.

```python
bot.delete_webhook(*, drop_pending_updates: bool | None = None) -> Literal[True]
```

Use this method to remove webhook integration if you decide to switch back to getUpdates. Returns True on success.

Parameters:

- `drop_pending_updates`: Optional. Pass True to drop all pending updates

Example:

```python
# before run_polling(): getUpdates fails while a webhook is set
bot.delete_webhook(drop_pending_updates=True)
```

[Bot API docs](https://core.telegram.org/bots/api#deletewebhook)

### `get_webhook_info` { #get_webhook_info }

Bot API method getWebhookInfo; awaited on AsyncBot.

```python
bot.get_webhook_info() -> WebhookInfo
```

Use this method to get the current webhook status. Requires no parameters. On success, returns a WebhookInfo object. If the bot is using getUpdates, it will return an object with the url field empty.

Example:

```python
info = bot.get_webhook_info()  # info.url is empty while the bot uses getUpdates
if info.last_error_message:  # the most recent failed delivery; info.last_error_date says when
    pending = info.pending_update_count
    bot.send_message(123456789, f"Webhook error: {info.last_error_message} ({pending} pending)")
```

[Bot API docs](https://core.telegram.org/bots/api#getwebhookinfo)

### `get_me` { #get_me }

Bot API method getMe; awaited on AsyncBot.

```python
bot.get_me() -> BotFullInfo
```

A simple method for testing your bot's authentication token. Requires no parameters. Returns information about the bot in the form of a BotFullInfo object.

Example:

```python
me = bot.get_me()
bot.send_message(123456789, f"Hi, I am {me.first_name} (@{me.username})")
```

[Bot API docs](https://core.telegram.org/bots/api#getme)

### `log_out` { #log_out }

Bot API method logOut; awaited on AsyncBot.

```python
bot.log_out() -> Literal[True]
```

Use this method to log out from the cloud Bot API server before launching the bot locally. You must log out the bot before running it locally; otherwise, there is no guarantee that the bot will receive updates. After a successful call, you can immediately log in on a local server, but will not be able to log back in to the cloud Bot API server for 10 minutes. Returns True on success. Requires no parameters.

Example:

```python
# once, before running the bot on your own Bot API server: Bot(token, base_url="http://localhost:8081")
bot.log_out()  # the bot can't log back in to api.telegram.org for 10 minutes
```

[Bot API docs](https://core.telegram.org/bots/api#logout)

### `close` { #close }

Bot API method close; awaited on AsyncBot.

```python
bot.close() -> Literal[True]
```

Use this method to close the bot instance before moving it from one local server to another. You need to delete the webhook before calling this method to ensure that the bot isn't launched again after server restart. The method will return error 429 in the first 10 minutes after the bot is launched. Returns True on success. Requires no parameters.

Example:

```python
# before moving the bot from one local Bot API server to another
bot.delete_webhook()  # first, so that the bot isn't launched again after the server restarts
bot.close()  # fails with 429 in the first 10 minutes after the bot is launched
```

[Bot API docs](https://core.telegram.org/bots/api#close)

### `send_message` { #send_message }

Bot API method sendMessage; awaited on AsyncBot.

```python
bot.send_message(
    chat_id: int | str | None,
    text: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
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

Use this method to send text messages. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `text`: Text of the message to be sent, 1-4096 characters after entities parsing
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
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
from tgforge.utils import keyboards

markup = keyboards.inline_keyboard(
    [keyboards.button("Yes", data="vote:yes"), keyboards.button("No", data="vote:no")], columns=2
)
bot.send_message(123456789, "<b>Do you like green tea?</b>", parse_mode="HTML", reply_markup=markup)
```

[Bot API docs](https://core.telegram.org/bots/api#sendmessage)

### `forward_message` { #forward_message }

Bot API method forwardMessage; awaited on AsyncBot.

```python
bot.forward_message(
    chat_id: int | str,
    from_chat_id: int | str,
    message_id: int,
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

Use this method to forward messages of any kind. Service messages and messages with protected content can't be forwarded. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `from_chat_id`: Unique identifier for the chat where the original message was sent (or username of the target bot, supergroup, or channel in the format @username)
- `message_id`: Message identifier in the chat specified in from_chat_id
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be forwarded; required if the message is forwarded to a direct messages chat
- `video_start_timestamp`: Optional. New start timestamp for the forwarded video in the message
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the forwarded message from forwarding and saving
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; only available when forwarding to private chats
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only

Example:

```python
# a user's question to the support group, with a link to the original (copy_message has none)
bot.forward_message(-1001234567890, message.chat.id, message.message_id, disable_notification=True)
```

[Bot API docs](https://core.telegram.org/bots/api#forwardmessage)

### `forward_messages` { #forward_messages }

Bot API method forwardMessages; awaited on AsyncBot.

```python
bot.forward_messages(
    chat_id: int | str,
    from_chat_id: int | str,
    message_ids: Sequence[int],
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
) -> list[MessageId]
```

Use this method to forward multiple messages of any kind. If some of the specified messages can't be found or forwarded, they are skipped. Service messages and messages with protected content can't be forwarded. Album grouping is kept for forwarded messages. On success, an Array of MessageId of the sent messages is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `from_chat_id`: Unique identifier for the chat where the original messages were sent (or username of the target bot, supergroup, or channel in the format @username)
- `message_ids`: A JSON-serialized list of 1-100 identifiers of messages in the chat from_chat_id to forward. The identifiers must be specified in a strictly increasing order.
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the messages will be forwarded; required if the messages are forwarded to a direct messages chat
- `disable_notification`: Optional. Sends the messages silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the forwarded messages from forwarding and saving

Example:

```python
# 1-100 ids in strictly increasing order; those that can't be found or forwarded are skipped
sent = bot.forward_messages(-1001234567890, 123456789, [101, 102, 103])
bot.send_message(123456789, f"Forwarded {len(sent)} of 3 messages")
```

[Bot API docs](https://core.telegram.org/bots/api#forwardmessages)

### `copy_message` { #copy_message }

Bot API method copyMessage; awaited on AsyncBot.

```python
bot.copy_message(
    chat_id: int | str,
    from_chat_id: int | str,
    message_id: int,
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

Use this method to copy messages of any kind. Service messages, paid media messages, giveaway messages, giveaway winners messages, invoice messages, and widget messages can't be copied. A quiz poll can be copied only if the value of the field correct_option_ids is known to the bot. The method is analogous to the method forwardMessage, but the copied message doesn't have a link to the original message. Returns the MessageId of the sent message on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `from_chat_id`: Unique identifier for the chat where the original message was sent (or username of the target bot, supergroup, or channel in the format @username)
- `message_id`: Message identifier in the chat specified in from_chat_id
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
# an approved post from the editors' group to the channel, without a link to the original
copied = bot.copy_message(
    "@tea_news", -1001234567890, 42, caption="<b>New:</b> first flush Darjeeling", parse_mode="HTML"
)
bot.send_message(-1001234567890, f"Published in the channel as message {copied.message_id}")
```

[Bot API docs](https://core.telegram.org/bots/api#copymessage)

### `copy_messages` { #copy_messages }

Bot API method copyMessages; awaited on AsyncBot.

```python
bot.copy_messages(
    chat_id: int | str,
    from_chat_id: int | str,
    message_ids: Sequence[int],
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    remove_caption: bool | None = None,
) -> list[MessageId]
```

Use this method to copy messages of any kind. If some of the specified messages can't be found or copied, they are skipped. Service messages, paid media messages, giveaway messages, giveaway winners messages, invoice messages, and widget messages can't be copied. A quiz poll can be copied only if the value of the field correct_option_ids is known to the bot. The method is analogous to the method forwardMessages, but the copied messages don't have a link to the original message. Album grouping is kept for copied messages. On success, an Array of MessageId of the sent messages is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `from_chat_id`: Unique identifier for the chat where the original messages were sent (or username of the target bot, supergroup, or channel in the format @username)
- `message_ids`: A JSON-serialized list of 1-100 identifiers of messages in the chat from_chat_id to copy. The identifiers must be specified in a strictly increasing order.
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the messages will be sent; required if the messages are sent to a direct messages chat
- `disable_notification`: Optional. Sends the messages silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent messages from forwarding and saving
- `remove_caption`: Optional. Pass True to copy the messages without their captions

Example:

```python
# album grouping is kept; remove_caption=True copies the messages without their captions
copied = bot.copy_messages(123456789, -1001234567890, [201, 202, 203], remove_caption=True)
bot.send_message(123456789, f"{len(copied)} photos from the archive")
```

[Bot API docs](https://core.telegram.org/bots/api#copymessages)

### `send_photo` { #send_photo }

Bot API method sendPhoto; awaited on AsyncBot.

```python
bot.send_photo(
    chat_id: int | str | None,
    photo: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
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

Use this method to send photos. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `photo`: Photo to send. Pass a file_id as String to send a photo that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get a photo from the Internet, or upload a new photo using multipart/form-data. The photo must be at most 10 MB in size. The photo's width and height must not exceed 10000 in total. Width and height ratio must be at most 20. More information on Sending Files »
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `caption`: Optional. Photo caption (may also be used when resending photos by file_id), 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the photo caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media
- `has_spoiler`: Optional. Pass True if the photo needs to be covered with a spoiler animation
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
bot.send_photo(123456789, InputFile("photo.jpg"), caption="<b>Sunset</b> at sea", parse_mode="HTML")
bot.send_photo(123456789, "AgACAgIAAxkBAAIBOWZ")  # the file_id of a photo sent before
```

[Bot API docs](https://core.telegram.org/bots/api#sendphoto)

### `send_live_photo` { #send_live_photo }

Bot API method sendLivePhoto; awaited on AsyncBot.

```python
bot.send_live_photo(
    chat_id: int | str | None,
    live_photo: InputFile | str,
    photo: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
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

Use this method to send live photos. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `live_photo`: Live photo video to send. The video must be no longer than 10 seconds and must not exceed 10 MB in size. Pass a file_id as String to send a video that exists on the Telegram servers (recommended) or upload a new video using multipart/form-data. More information on Sending Files ». Sending live photos by a URL is currently unsupported.
- `photo`: The static photo to send. Pass a file_id as String to send a photo that exists on the Telegram servers (recommended) or upload a new photo using multipart/form-data. More information on Sending Files ». Sending live photos by a URL is currently unsupported.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `caption`: Optional. Live photo caption (may also be used when resending live photos by file_id), 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the live photo caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media
- `has_spoiler`: Optional. Pass True if the live photo needs to be covered with a spoiler animation
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
# the video part: at most 10 seconds and 10 MB; live photos can't be sent by URL
bot.send_live_photo(123456789, InputFile("sunset.mp4"), InputFile("sunset.jpg"), caption="Sunset")
```

[Bot API docs](https://core.telegram.org/bots/api#sendlivephoto)

### `send_audio` { #send_audio }

Bot API method sendAudio; awaited on AsyncBot.

```python
bot.send_audio(
    chat_id: int | str | None,
    audio: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    duration: int | None = None,
    performer: str | None = None,
    title: str | None = None,
    thumbnail: InputFile | str | None = None,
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

Use this method to send audio files, if you want Telegram clients to display them in the music player. Your audio must be in the .MP3 or .M4A format. On success, the sent Message is returned. Bots can currently send audio files of up to 50 MB in size; this limit may be changed in the future.

For sending voice messages, use the sendVoice method instead.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `audio`: Audio file to send. Pass a file_id as String to send an audio file that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get an audio file from the Internet, or upload a new one using multipart/form-data. More information on Sending Files »
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `caption`: Optional. Audio caption, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the audio caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `duration`: Optional. Duration of the audio in seconds
- `performer`: Optional. Performer
- `title`: Optional. Track name
- `thumbnail`: Optional. Thumbnail of the file sent; can be ignored if thumbnail generation for the file is supported server-side. The thumbnail should be in JPEG format and less than 200 kB in size. A thumbnail's width and height should not exceed 320. Ignored if the file is not uploaded using multipart/form-data. Thumbnails can't be reused and can only be uploaded as a new file, so you can pass “attach://&lt;file_attach_name>” if the thumbnail was uploaded using multipart/form-data under &lt;file_attach_name>. More information on Sending Files »
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
bot.send_audio(
    123456789,
    InputFile("episode-12.mp3"),  # .MP3 or .M4A; for a voice message use send_voice
    caption="Episode 12: brewing oolong",
    performer="Tea Talk",
    title="Brewing oolong",
    duration=1834,
    thumbnail=InputFile("cover.jpg"),  # a JPEG under 200 kB, at most 320x320
)
```

[Bot API docs](https://core.telegram.org/bots/api#sendaudio)

### `send_document` { #send_document }

Bot API method sendDocument; awaited on AsyncBot.

```python
bot.send_document(
    chat_id: int | str | None,
    document: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    disable_content_type_detection: bool | None = None,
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

Use this method to send general files. On success, the sent Message is returned. Bots can currently send files of any type of up to 50 MB in size; this limit may be changed in the future.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `document`: File to send. Pass a file_id as String to send a file that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get a file from the Internet, or upload a new one using multipart/form-data. More information on Sending Files »
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `thumbnail`: Optional. Thumbnail of the file sent; can be ignored if thumbnail generation for the file is supported server-side. The thumbnail should be in JPEG format and less than 200 kB in size. A thumbnail's width and height should not exceed 320. Ignored if the file is not uploaded using multipart/form-data. Thumbnails can't be reused and can only be uploaded as a new file, so you can pass “attach://&lt;file_attach_name>” if the thumbnail was uploaded using multipart/form-data under &lt;file_attach_name>. More information on Sending Files »
- `caption`: Optional. Document caption (may also be used when resending documents by file_id), 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the document caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `disable_content_type_detection`: Optional. Disables automatic server-side content type detection for files uploaded using multipart/form-data
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
bot.send_document(123456789, InputFile("report.pdf"), caption="Monthly report")
csv = InputFile(b"id,name\n1,Green tea\n", filename="teas.csv")  # contents made in memory
bot.send_document(123456789, csv, protect_content=True)
```

[Bot API docs](https://core.telegram.org/bots/api#senddocument)

### `send_video` { #send_video }

Bot API method sendVideo; awaited on AsyncBot.

```python
bot.send_video(
    chat_id: int | str | None,
    video: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    duration: int | None = None,
    width: int | None = None,
    height: int | None = None,
    thumbnail: InputFile | str | None = None,
    cover: InputFile | str | None = None,
    start_timestamp: int | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
    supports_streaming: bool | None = None,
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

Use this method to send video files; Telegram clients support MPEG4 videos (other formats may be sent as Document). On success, the sent Message is returned. Bots can currently send video files of up to 50 MB in size; this limit may be changed in the future.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `video`: Video to send. Pass a file_id as String to send a video that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get a video from the Internet, or upload a new video using multipart/form-data. More information on Sending Files »
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `duration`: Optional. Duration of sent video in seconds
- `width`: Optional. Video width
- `height`: Optional. Video height
- `thumbnail`: Optional. Thumbnail of the file sent; can be ignored if thumbnail generation for the file is supported server-side. The thumbnail should be in JPEG format and less than 200 kB in size. A thumbnail's width and height should not exceed 320. Ignored if the file is not uploaded using multipart/form-data. Thumbnails can't be reused and can only be uploaded as a new file, so you can pass “attach://&lt;file_attach_name>” if the thumbnail was uploaded using multipart/form-data under &lt;file_attach_name>. More information on Sending Files »
- `cover`: Optional. Cover for the video in the message. Pass a file_id to send a file that exists on the Telegram servers (recommended), pass an HTTP URL for Telegram to get a file from the Internet, or pass “attach://&lt;file_attach_name>” to upload a new one using multipart/form-data under &lt;file_attach_name> name. More information on Sending Files »
- `start_timestamp`: Optional. Start timestamp for the video in the message
- `caption`: Optional. Video caption (may also be used when resending videos by file_id), 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the video caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media
- `has_spoiler`: Optional. Pass True if the video needs to be covered with a spoiler animation
- `supports_streaming`: Optional. Pass True if the uploaded video is suitable for streaming
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
bot.send_video(
    123456789,
    InputFile("garden-tour.mp4"),  # MPEG4
    caption="A tour of our tea garden",
    cover=InputFile("garden.jpg"),
    supports_streaming=True,
)
# the file_id of a video sent before, played from 1:35
bot.send_video(123456789, "BAACAgIAAxkBAAIBOWZ", start_timestamp=95)
```

[Bot API docs](https://core.telegram.org/bots/api#sendvideo)

### `send_animation` { #send_animation }

Bot API method sendAnimation; awaited on AsyncBot.

```python
bot.send_animation(
    chat_id: int | str | None,
    animation: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    duration: int | None = None,
    width: int | None = None,
    height: int | None = None,
    thumbnail: InputFile | str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    has_spoiler: bool | None = None,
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

Use this method to send animation files (GIF or H.264/MPEG-4 AVC video without sound). On success, the sent Message is returned. Bots can currently send animation files of up to 50 MB in size; this limit may be changed in the future.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `animation`: Animation to send. Pass a file_id as String to send an animation that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get an animation from the Internet, or upload a new animation using multipart/form-data. More information on Sending Files »
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `duration`: Optional. Duration of sent animation in seconds
- `width`: Optional. Animation width
- `height`: Optional. Animation height
- `thumbnail`: Optional. Thumbnail of the file sent; can be ignored if thumbnail generation for the file is supported server-side. The thumbnail should be in JPEG format and less than 200 kB in size. A thumbnail's width and height should not exceed 320. Ignored if the file is not uploaded using multipart/form-data. Thumbnails can't be reused and can only be uploaded as a new file, so you can pass “attach://&lt;file_attach_name>” if the thumbnail was uploaded using multipart/form-data under &lt;file_attach_name>. More information on Sending Files »
- `caption`: Optional. Animation caption (may also be used when resending animations by file_id), 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the animation caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media
- `has_spoiler`: Optional. Pass True if the animation needs to be covered with a spoiler animation
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
# a GIF or an H.264/MPEG-4 AVC video without sound
bot.send_animation(123456789, InputFile("shipped.gif"), caption="Your order is on its way!")
```

[Bot API docs](https://core.telegram.org/bots/api#sendanimation)

### `send_voice` { #send_voice }

Bot API method sendVoice; awaited on AsyncBot.

```python
bot.send_voice(
    chat_id: int | str | None,
    voice: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    duration: int | None = None,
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

Use this method to send audio files, if you want Telegram clients to display the file as a playable voice message. For this to work, your audio must be in an .OGG file encoded with OPUS, or in .MP3 format, or in .M4A format (other formats may be sent as Audio or Document). On success, the sent Message is returned. Bots can currently send voice messages of up to 50 MB in size; this limit may be changed in the future.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `voice`: Audio file to send. Pass a file_id as String to send a file that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get a file from the Internet, or upload a new one using multipart/form-data. More information on Sending Files »
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `caption`: Optional. Voice message caption, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the voice message caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `duration`: Optional. Duration of the voice message in seconds
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
# an .OGG encoded with OPUS, an .MP3 or an .M4A; other formats: send_audio or send_document
bot.send_voice(123456789, InputFile("answer.ogg"), caption="About your order", duration=12)
```

[Bot API docs](https://core.telegram.org/bots/api#sendvoice)

### `send_video_note` { #send_video_note }

Bot API method sendVideoNote; awaited on AsyncBot.

```python
bot.send_video_note(
    chat_id: int | str | None,
    video_note: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    duration: int | None = None,
    length: int | None = None,
    thumbnail: InputFile | str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send a rounded square MPEG4 video up to 1 minute long. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `video_note`: Video note to send. Pass a file_id as String to send a video note that exists on the Telegram servers (recommended) or upload a new video using multipart/form-data. More information on Sending Files ». Sending video notes by a URL is currently unsupported.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `duration`: Optional. Duration of sent video in seconds
- `length`: Optional. Video width and height, i.e. diameter of the video message
- `thumbnail`: Optional. Thumbnail of the file sent; can be ignored if thumbnail generation for the file is supported server-side. The thumbnail should be in JPEG format and less than 200 kB in size. A thumbnail's width and height should not exceed 320. Ignored if the file is not uploaded using multipart/form-data. Thumbnails can't be reused and can only be uploaded as a new file, so you can pass “attach://&lt;file_attach_name>” if the thumbnail was uploaded using multipart/form-data under &lt;file_attach_name>. More information on Sending Files »
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
# a rounded square MPEG4 up to 1 minute long; video notes can't be sent by URL
bot.send_video_note(123456789, InputFile("hello.mp4"), length=360, duration=8)
```

[Bot API docs](https://core.telegram.org/bots/api#sendvideonote)

### `send_widget` { #send_widget }

Bot API method sendWidget; awaited on AsyncBot.

```python
bot.send_widget(
    chat_id: int | str,
    html: str,
    *,
    message_thread_id: int | None = None,
    width: int | None = None,
    height: int | None = None,
    public_data: str | None = None,
    chat_data: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    allow_queries: bool | None = None,
    is_shared: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

Use this method to send a message with an HTML widget. Currently, in the production environment, widgets can be sent only to private chats, and sent widgets automatically have protected content and therefore can't be forwarded. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `html`: HTML code of the widget, 1-32768 bytes. The code must not exceed 4096 bytes when compressed by zlib with the maximum compression level.
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `width`: Optional. Width of the widget in logical pixels; omit if the widget must occupy the whole width of the message bubble. The width is clamped by the app to the range from 200 to the maximum width of the message bubble.
- `height`: Optional. Height of the widget in logical pixels; omit if the height of the widget isn't fixed. The height is clamped by the app to the range 50-600.
- `public_data`: Optional. Public data of the widget, 0-1024 bytes, which will be available wherever the widget is shown. If the widget is shared, then all messages with it will have the same public data.
- `chat_data`: Optional. Data of the widget, which is specific to the message, 0-1024 bytes
- `caption`: Optional. Widget caption, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the widget caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the widget
- `allow_queries`: Optional. Pass True to allow the widget to send queries to the bot
- `is_shared`: Optional. Pass True to create a shared widget, which can be sent again using the method sendSharedWidget
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
card = "<div style='padding:12px;font-family:sans-serif'><b>Sencha</b><br>75 °C, 2 minutes</div>"
# in production, widgets can be sent to private chats only
bot.send_widget(123456789, card, height=120, caption="Today's tea")
```

[Bot API docs](https://core.telegram.org/bots/api#sendwidget)

### `send_shared_widget` { #send_shared_widget }

Bot API method sendSharedWidget; awaited on AsyncBot.

```python
bot.send_shared_widget(
    chat_id: int | str,
    widget_id: str,
    *,
    message_thread_id: int | None = None,
    chat_data: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

Use this method to resend a shared widget created by the bot. Currently, in the production environment, widgets can be sent only to private chats, and sent widgets automatically have protected content and therefore can't be forwarded. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `widget_id`: Unique identifier of the shared widget
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `chat_data`: Optional. Data of the widget, which is specific to the message, 0-1024 bytes
- `caption`: Optional. Widget caption, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the widget caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the widget
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
# Message.widget.id of a widget the bot sent with send_widget(..., is_shared=True), kept by the bot
widget_id = "5432109876543210987"
bot.send_shared_widget(987654321, widget_id, chat_data="order:1042", caption="Today's tea")
```

[Bot API docs](https://core.telegram.org/bots/api#sendsharedwidget)

### `send_paid_media` { #send_paid_media }

Bot API method sendPaidMedia; awaited on AsyncBot.

```python
bot.send_paid_media(
    chat_id: int | str,
    star_count: int,
    media: Sequence[InputPaidMedia],
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    payload: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
    split: bool = False,
) -> Message | list[Message]
```

Use this method to send paid media. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username. If the chat is a channel, all Telegram Star proceeds from this media will be credited to the chat's balance. Otherwise, they will be credited to the bot's balance.
- `star_count`: The number of Telegram Stars that must be paid to buy access to the media; 1-25000
- `media`: A JSON-serialized Array describing the media to be sent; up to 10 items
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `payload`: Optional. Bot-defined paid media payload, 0-128 bytes. This will not be displayed to the user; use it for your internal processes.
- `caption`: Optional. Media caption, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the media caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.
- `split`: `True` returns the list of messages sent: a caption longer than 1024 characters goes with its first part on the media and the rest as text messages after it (reply_parameters on the first, reply_markup on the last; HTML, plain text or entities, not Markdown); a failing part raises after the earlier ones were sent.

Example:

```python
media = [
    InputPaidMediaPhoto(media=InputFile("recipe.jpg")),
    InputPaidMediaVideo(media=InputFile("recipe.mp4"), supports_streaming=True),
]
# 1-25000 Stars; sent to a channel, the proceeds go to the channel's balance
bot.send_paid_media(-1001234567890, 50, media, caption="The full recipe", payload="recipe-42")
```

[Bot API docs](https://core.telegram.org/bots/api#sendpaidmedia)

### `send_media_group` { #send_media_group }

Bot API method sendMediaGroup; awaited on AsyncBot.

```python
bot.send_media_group(
    chat_id: int | str,
    media: Sequence[InputMediaAudio | InputMediaDocument | InputMediaLivePhoto | InputMediaPhoto | InputMediaVideo],
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
) -> list[Message]
```

Use this method to send a group of photos, live photos, videos, documents or audios as an album. Documents and audio files can only be grouped in an album with messages of the same type. On success, an Array of Message objects that were sent is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `media`: A JSON-serialized Array describing messages to be sent, must include 2-10 items
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the messages will be sent; required if the messages are sent to a direct messages chat
- `disable_notification`: Optional. Sends messages silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent messages from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `reply_parameters`: Optional. Description of the message to reply to

Example:

```python
bot.send_media_group(
    123456789,
    [
        InputMediaPhoto(media=InputFile("day1.jpg"), caption="Our trip, day 1"),
        InputMediaPhoto(media=InputFile("day2.jpg")),
        InputMediaPhoto(media="AgACAgIAAxkBAAIBOWZ"),  # the file_id of a photo sent before
    ],
)
```

[Bot API docs](https://core.telegram.org/bots/api#sendmediagroup)

### `send_location` { #send_location }

Bot API method sendLocation; awaited on AsyncBot.

```python
bot.send_location(
    chat_id: int | str | None,
    latitude: float,
    longitude: float,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    horizontal_accuracy: float | None = None,
    live_period: int | None = None,
    heading: int | None = None,
    proximity_alert_radius: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send a point on the map. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `latitude`: Latitude of the location
- `longitude`: Longitude of the location
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `horizontal_accuracy`: Optional. The radius of uncertainty for the location, measured in meters; 0-1500
- `live_period`: Optional. Period in seconds during which the location will be updated (see Live Locations), must be between 60 and 86400, or 0x7FFFFFFF for live locations that can be edited indefinitely. Must be 0 for ephemeral messages.
- `heading`: Optional. For live locations, a direction in which the user is moving, in degrees. Must be between 1 and 360 if specified.
- `proximity_alert_radius`: Optional. For live locations, a maximum distance for proximity alerts about approaching another chat member, in meters. Must be between 1 and 100000 if specified.
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
bot.send_location(123456789, 52.520008, 13.404954, horizontal_accuracy=25)  # the pickup point
# a live location, updated with edit_message_live_location for an hour (60-86400 s)
sent = bot.send_location(123456789, 52.5163, 13.3777, live_period=3600)
bot.edit_message_live_location(52.5170, 13.3889, 123456789, sent.message_id)
```

[Bot API docs](https://core.telegram.org/bots/api#sendlocation)

### `send_venue` { #send_venue }

Bot API method sendVenue; awaited on AsyncBot.

```python
bot.send_venue(
    chat_id: int | str | None,
    latitude: float,
    longitude: float,
    title: str,
    address: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    foursquare_id: str | None = None,
    foursquare_type: str | None = None,
    google_place_id: str | None = None,
    google_place_type: str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send information about a venue. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `latitude`: Latitude of the venue
- `longitude`: Longitude of the venue
- `title`: Name of the venue
- `address`: Address of the venue
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `foursquare_id`: Optional. Foursquare identifier of the venue
- `foursquare_type`: Optional. Foursquare type of the venue, if known. (For example, “arts_entertainment/default”, “arts_entertainment/aquarium” or “food/icecream”.)
- `google_place_id`: Optional. Google Places identifier of the venue
- `google_place_type`: Optional. Google Places type of the venue. (See supported types.)
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
bot.send_venue(123456789, 52.520008, 13.404954, "Tea Shop Mitte", "Alexanderplatz 1, 10178 Berlin")
```

[Bot API docs](https://core.telegram.org/bots/api#sendvenue)

### `send_contact` { #send_contact }

Bot API method sendContact; awaited on AsyncBot.

```python
bot.send_contact(
    chat_id: int | str | None,
    phone_number: str,
    first_name: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    last_name: str | None = None,
    vcard: str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send phone contacts. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `phone_number`: Contact's phone number
- `first_name`: Contact's first name
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `last_name`: Optional. Contact's last name
- `vcard`: Optional. Additional data about the contact in the form of a vCard, 0-2048 bytes
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
bot.send_contact(123456789, "+49301234567", "Tea Shop", last_name="Support")
```

[Bot API docs](https://core.telegram.org/bots/api#sendcontact)

### `send_poll` { #send_poll }

Bot API method sendPoll; awaited on AsyncBot.

```python
bot.send_poll(
    chat_id: int | str,
    question: str,
    options: Sequence[InputPollOption],
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    question_parse_mode: str | None = None,
    question_entities: Sequence[MessageEntity] | None = None,
    is_anonymous: bool | None = None,
    type: SendPollType | None = None,
    allows_multiple_answers: bool | None = None,
    allows_revoting: bool | None = None,
    shuffle_options: bool | None = None,
    allow_adding_options: bool | None = None,
    hide_results_until_closes: bool | None = None,
    members_only: bool | None = None,
    country_codes: list[str] | None = None,
    correct_option_ids: Sequence[int] | None = None,
    explanation: str | None = None,
    explanation_parse_mode: str | None = None,
    explanation_entities: Sequence[MessageEntity] | None = None,
    explanation_media: InputPollMedia | None = None,
    open_period: int | None = None,
    close_date: int | None = None,
    is_closed: bool | None = None,
    description: str | None = None,
    description_parse_mode: str | None = None,
    description_entities: Sequence[MessageEntity] | None = None,
    media: InputPollMedia | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send a native poll. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username. Polls can't be sent to channel direct messages chats.
- `question`: Poll question, 1-300 characters
- `options`: A JSON-serialized list of 1-12 answer options
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `question_parse_mode`: Optional. Mode for parsing entities in the question. See formatting options for more details. Currently, only custom emoji entities are allowed.
- `question_entities`: Optional. A JSON-serialized list of special entities that appear in the poll question. It can be specified instead of question_parse_mode.
- `is_anonymous`: Optional. True, if the poll needs to be anonymous, defaults to True
- `type`: Optional. Poll type, “quiz” or “regular”, defaults to “regular”
- `allows_multiple_answers`: Optional. Pass True if the poll allows multiple answers, defaults to False
- `allows_revoting`: Optional. Pass True if the poll allows changing the chosen answer options, defaults to False for quizzes and to True for regular polls
- `shuffle_options`: Optional. Pass True if the poll options must be shown in random order
- `allow_adding_options`: Optional. Pass True if answer options can be added to the poll after creation; not supported for anonymous polls and quizzes
- `hide_results_until_closes`: Optional. Pass True if poll results must be shown only after the poll closes
- `members_only`: Optional. Pass True if voting is limited to users who have been members of the chat where the poll is being sent for more than 24 hours; for channel chats only
- `country_codes`: Optional. A JSON-serialized list of 0-12 two-letter ISO 3166-1 alpha-2 country codes indicating the countries from which users can vote in the poll; for channel chats only. Use “FT” as a country code to allow users with anonymous numbers to vote. If omitted or empty, then users from any country can participate in the poll.
- `correct_option_ids`: Optional. A JSON-serialized list of monotonically increasing 0-based identifiers of the correct answer options, required for polls in quiz mode
- `explanation`: Optional. Text that is shown when a user chooses an incorrect answer or taps on the lamp icon in a quiz-style poll, 0-200 characters with at most 2 line feeds after entities parsing
- `explanation_parse_mode`: Optional. Mode for parsing entities in the explanation. See formatting options for more details.
- `explanation_entities`: Optional. A JSON-serialized list of special entities that appear in the poll explanation. It can be specified instead of explanation_parse_mode.
- `explanation_media`: Optional. Media added to the quiz explanation
- `open_period`: Optional. Amount of time in seconds the poll will be active after creation, 5-2628000. Can't be used together with close_date.
- `close_date`: Optional. Point in time (Unix timestamp) when the poll will be automatically closed. Must be at least 5 and no more than 2628000 seconds in the future. Can't be used together with open_period.
- `is_closed`: Optional. Pass True if the poll needs to be immediately closed. This can be useful for poll preview.
- `description`: Optional. Description of the poll to be sent, 0-1024 characters after entities parsing
- `description_parse_mode`: Optional. Mode for parsing entities in the poll description. See formatting options for more details.
- `description_entities`: Optional. A JSON-serialized list of special entities that appear in the poll description, which can be specified instead of description_parse_mode
- `media`: Optional. Media added to the poll description
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
teas = [InputPollOption(text="Sencha"), InputPollOption(text="Assam"), InputPollOption(text="Rooibos")]
bot.send_poll(
    -1001234567890,
    "Which teas should we stock next?",
    teas,
    is_anonymous=False,
    allows_multiple_answers=True,
)
bot.send_poll(
    123456789,
    "Which of these is not made from the tea plant?",
    teas,
    type="quiz",
    correct_option_ids=[2],  # 0-based: Rooibos
    explanation="Rooibos is a herbal infusion",
)
```

[Bot API docs](https://core.telegram.org/bots/api#sendpoll)

### `send_checklist` { #send_checklist }

Bot API method sendChecklist; awaited on AsyncBot.

```python
bot.send_checklist(
    business_connection_id: str,
    chat_id: int | str,
    checklist: InputChecklist,
    *,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

Use this method to send a checklist on behalf of a connected business account. On success, the sent Message is returned.

Parameters:

- `business_connection_id`: Unique identifier of the business connection on behalf of which the message will be sent
- `chat_id`: Unique identifier for the target chat or username of the target bot in the format @username
- `checklist`: A JSON-serialized object for the checklist to send
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message
- `reply_parameters`: Optional. A JSON-serialized object for description of the message to reply to
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
checklist = InputChecklist(
    title="Order #1042",
    tasks=[
        InputChecklistTask(id=1, text="Pack 200 g of Sencha"),
        InputChecklistTask(id=2, text="Hand over to the courier"),
    ],
    others_can_mark_tasks_as_done=True,
)
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
bot.send_checklist(connection_id, 123456789, checklist)
```

[Bot API docs](https://core.telegram.org/bots/api#sendchecklist)

### `send_dice` { #send_dice }

Bot API method sendDice; awaited on AsyncBot.

```python
bot.send_dice(
    chat_id: int | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    emoji: SendDiceEmoji | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send an animated emoji that will display a random value. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `emoji`: Optional. Emoji on which the dice throw animation is based. Currently, must be one of “🎲”, “🎯”, “🏀”, “⚽”, “🎳”, or “🎰”. Dice can have values 1-6 for “🎲”, “🎯” and “🎳”, values 1-5 for “🏀” and “⚽”, and values 1-64 for “🎰”. Defaults to “🎲”.
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
sent = bot.send_dice(123456789, emoji="🎯")  # the value is 1-6 for 🎯; the default emoji is 🎲
if sent.dice is not None and sent.dice.value == 6:
    bot.send_message(123456789, "A 6! Your next tea is on us")
```

[Bot API docs](https://core.telegram.org/bots/api#senddice)

### `send_message_draft` { #send_message_draft }

Bot API method sendMessageDraft; awaited on AsyncBot.

```python
bot.send_message_draft(
    chat_id: int,
    draft_id: int,
    text: str | None = None,
    *,
    message_thread_id: int | None = None,
    parse_mode: str | None = None,
    entities: Sequence[MessageEntity] | None = None,
    can_stop: bool | None = None,
    keep_on_stop: bool | None = None,
) -> Literal[True]
```

Use this method to stream a partial message to a user while the message is being generated. Note that the streamed draft is ephemeral and acts as a temporary 30-second preview - once the output is finalized, you must call sendMessage with the complete message to persist it in the user's chat. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target private chat
- `draft_id`: Unique identifier of the message draft; must be non-zero. Changes to drafts with the same identifier are animated. Otherwise, the draft is replaced without animation.
- `text`: Optional. Text of the message to be sent, 0-4096 characters after entities parsing. Pass an empty text to show a “Thinking…” placeholder.
- `message_thread_id`: Optional. Unique identifier for the target message thread
- `parse_mode`: Optional. Mode for parsing entities in the message text. See formatting options for more details.
- `entities`: Optional. A JSON-serialized list of special entities that appear in message text, which can be specified instead of parse_mode
- `can_stop`: Optional. Pass True to show the user a button to stop further drafts. The bot will receive an Update “stopped_message_generation” if the user presses the button.
- `keep_on_stop`: Optional. Pass True to keep the draft in the chat when the button is pressed. The draft will still disappear after a short time or if the bot sends a message. To fully preserve the partial draft, the bot should send it as a new message.

Example:

```python
# a 30-second preview while the answer is generated; send_message then keeps the complete answer
draft_id = 1  # non-zero; changes to a draft with the same id are animated
bot.send_message_draft(123456789, draft_id, "")  # an empty text shows a "Thinking…" placeholder
answer = ""
for part in ["Green tea ", "is best brewed ", "at 70-80 °C."]:
    answer += part
    # can_stop: a button to stop; pressing it sends the bot a stopped_message_generation update
    bot.send_message_draft(123456789, draft_id, answer, can_stop=True)
bot.send_message(123456789, answer)
```

[Bot API docs](https://core.telegram.org/bots/api#sendmessagedraft)

### `send_chat_action` { #send_chat_action }

Bot API method sendChatAction; awaited on AsyncBot.

```python
bot.send_chat_action(
    chat_id: int | str,
    action: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
) -> Literal[True]
```

Use this method when you need to tell the user that something is happening on the bot's side. The status is set for 5 seconds or less (when a message arrives from your bot, Telegram clients clear its typing status). Returns True on success.

Example: The ImageBot needs some time to process a request and upload the image. Instead of sending a text message along the lines of “Retrieving image, please wait…”, the bot may use sendChatAction with action = upload_photo. The user will see a “sending photo” status for the bot.

We only recommend using this method when a response from the bot will take a noticeable amount of time to arrive.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot or supergroup in the format @username. Channel chats and channel direct messages chats aren't supported.
- `action`: Type of action to broadcast. Choose one, depending on what the user is about to receive: typing for text messages, upload_photo for photos, record_video or upload_video for videos, record_voice or upload_voice for voice notes, upload_document for general files, choose_sticker for stickers, find_location for location data, record_video_note or upload_video_note for video notes.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the action will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread or topic of a forum; for supergroups and private chats of bots with forum topic mode enabled only

Example:

```python
# shown for 5 seconds or less, or until the bot's message arrives
bot.send_chat_action(123456789, "upload_document")
bot.send_document(123456789, InputFile("report.pdf"))
```

[Bot API docs](https://core.telegram.org/bots/api#sendchataction)

### `set_message_reaction` { #set_message_reaction }

Bot API method setMessageReaction; awaited on AsyncBot.

```python
bot.set_message_reaction(
    chat_id: int | str,
    message_id: int,
    reaction: Sequence[ReactionType] | None = None,
    *,
    is_big: bool | None = None,
) -> Literal[True]
```

Use this method to change the chosen reactions on a message. Service messages of some types can't be reacted to. Automatically forwarded messages from a channel to its discussion group have the same available reactions as messages in the channel. Bots can't use paid reactions. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `message_id`: Identifier of the target message. If the message belongs to a media group, the reaction is set to the first non-deleted message in the group instead.
- `reaction`: Optional. A JSON-serialized list of reaction types to set on the message. Currently, as non-premium users, bots can set up to one reaction per message. A custom emoji reaction can be used if it is either already present on the message or explicitly allowed by chat administrators. Paid reactions can't be used by bots.
- `is_big`: Optional. Pass True to set the reaction with a big animation

Example:

```python
like = [ReactionTypeEmoji(emoji="👍")]  # bots can set up to one reaction per message
bot.set_message_reaction(message.chat.id, message.message_id, like, is_big=True)
```

[Bot API docs](https://core.telegram.org/bots/api#setmessagereaction)

### `get_user_profile_photos` { #get_user_profile_photos }

Bot API method getUserProfilePhotos; awaited on AsyncBot.

```python
bot.get_user_profile_photos(user_id: int, *, offset: int | None = None, limit: int | None = None) -> UserProfilePhotos
```

Use this method to get a list of profile pictures for a user. Returns a UserProfilePhotos object.

Parameters:

- `user_id`: Unique identifier of the target user
- `offset`: Optional. Sequential number of the first photo to be returned. By default, all photos are returned.
- `limit`: Optional. Limits the number of photos to be retrieved. Values between 1-100 are accepted. Defaults to 100.

Example:

```python
profile = bot.get_user_profile_photos(987654321, limit=1)  # User.id, e.g. message.from_user.id
if profile.photos:  # each photo in up to 4 sizes
    largest = max(profile.photos[0], key=lambda size: size.width)
    bot.send_photo(message.chat.id, largest.file_id, caption=f"1 of {profile.total_count} photos")
```

[Bot API docs](https://core.telegram.org/bots/api#getuserprofilephotos)

### `get_user_profile_audios` { #get_user_profile_audios }

Bot API method getUserProfileAudios; awaited on AsyncBot.

```python
bot.get_user_profile_audios(user_id: int, *, offset: int | None = None, limit: int | None = None) -> UserProfileAudios
```

Use this method to get a list of profile audios for a user. Returns a UserProfileAudios object.

Parameters:

- `user_id`: Unique identifier of the target user
- `offset`: Optional. Sequential number of the first audio to be returned. By default, all audios are returned.
- `limit`: Optional. Limits the number of audios to be retrieved. Values between 1-100 are accepted. Defaults to 100.

Example:

```python
profile = bot.get_user_profile_audios(987654321, limit=5)  # User.id, e.g. message.from_user.id
titles = [audio.title or audio.file_name or "Untitled" for audio in profile.audios]
bot.reply_to(message, f"{profile.total_count} audios on your profile:\n" + "\n".join(titles))
```

[Bot API docs](https://core.telegram.org/bots/api#getuserprofileaudios)

### `set_user_emoji_status` { #set_user_emoji_status }

Bot API method setUserEmojiStatus; awaited on AsyncBot.

```python
bot.set_user_emoji_status(
    user_id: int,
    *,
    emoji_status_custom_emoji_id: str | None = None,
    emoji_status_expiration_date: int | None = None,
) -> Literal[True]
```

Changes the emoji status for a given user that previously allowed the bot to manage their emoji status via the Mini App method requestEmojiStatusAccess. Returns True on success.

Parameters:

- `user_id`: Unique identifier of the target user
- `emoji_status_custom_emoji_id`: Optional. Custom emoji identifier of the emoji status to set. Pass an empty string to remove the status.
- `emoji_status_expiration_date`: Optional. Expiration date of the emoji status, if any

Example:

```python
import time

# User.id of a user who allowed the bot to manage their emoji status (requestEmojiStatusAccess
# in the Mini App); Sticker.custom_emoji_id of a custom emoji sticker; for a day
tea = "5368324170671202286"
tomorrow = int(time.time()) + 86400
bot.set_user_emoji_status(
    987654321, emoji_status_custom_emoji_id=tea, emoji_status_expiration_date=tomorrow
)
```

[Bot API docs](https://core.telegram.org/bots/api#setuseremojistatus)

### `get_file` { #get_file }

Bot API method getFile; awaited on AsyncBot.

```python
bot.get_file(file_id: str) -> File
```

Use this method to get basic information about a file and prepare it for downloading. For the moment, bots can download files of up to 20MB in size. On success, a File object is returned. The file can then be downloaded via the link <https://api.telegram.org/file/bot>&lt;token>/&lt;file_path>, where &lt;file_path> is taken from the response. It is guaranteed that the link will be valid for at least 1 hour. When the link expires, a new one can be requested by calling getFile again.

Note: This function may not preserve the original file name and MIME type. You should save the file's MIME type and name (if available) when the File object is received.

Parameters:

- `file_id`: File identifier to get information about

Example:

```python
file = bot.get_file("BQACAgIAAxkBAAIBOWZ")  # e.g. message.document.file_id; files of up to 20 MB
if file.file_path is not None:  # the download link is valid for at least an hour
    bot.download(file, save_to="invoice.pdf")  # uses file.file_path: no second get_file
```

[Bot API docs](https://core.telegram.org/bots/api#getfile)

### `ban_chat_member` { #ban_chat_member }

Bot API method banChatMember; awaited on AsyncBot.

```python
bot.ban_chat_member(
    chat_id: int | str,
    user_id: int,
    *,
    until_date: int | None = None,
    revoke_messages: bool | None = None,
) -> Literal[True]
```

Use this method to ban a user in a group, a supergroup or a channel. In the case of supergroups and channels, the user will not be able to return to the chat on their own using invite links, etc., unless unbanned first. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target group or username of the target supergroup or channel in the format @username
- `user_id`: Unique identifier of the target user
- `until_date`: Optional. Date when the user will be unbanned; Unix time. If the user is banned for more than 366 days or less than 30 seconds from the current time, they are considered to be banned forever. Applied for supergroups and channels only.
- `revoke_messages`: Optional. Pass True to delete all messages from the chat for the user that is being removed. If False, the user will be able to see messages in the group that were sent before the user was removed. Always True for supergroups and channels.

Example:

```python
import time

# banned for a day (under 30 seconds or over 366 days from now: for ever), can't rejoin by a link
# until then; the bot needs the can_restrict_members right
bot.ban_chat_member(-1001234567890, 987654321, until_date=int(time.time()) + 86400)
```

[Bot API docs](https://core.telegram.org/bots/api#banchatmember)

### `unban_chat_member` { #unban_chat_member }

Bot API method unbanChatMember; awaited on AsyncBot.

```python
bot.unban_chat_member(chat_id: int | str, user_id: int, *, only_if_banned: bool | None = None) -> Literal[True]
```

Use this method to unban a previously banned user in a supergroup or channel. The user will not return to the group or channel automatically, but will be able to join via link, etc. The bot must be an administrator for this to work. By default, this method guarantees that after the call the user is not a member of the chat, but will be able to join it. So if the user is a member of the chat they will also be removed from the chat. If you don't want this, use the parameter only_if_banned. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target group or username of the target supergroup or channel in the format @username
- `user_id`: Unique identifier of the target user
- `only_if_banned`: Optional. Do nothing if the user is not banned

Example:

```python
# the user isn't returned to the chat but can join by a link again; only_if_banned=True: a user who
# isn't banned stays (without it, a member is removed); the bot needs the can_restrict_members right
bot.unban_chat_member(-1001234567890, 987654321, only_if_banned=True)
```

[Bot API docs](https://core.telegram.org/bots/api#unbanchatmember)

### `restrict_chat_member` { #restrict_chat_member }

Bot API method restrictChatMember; awaited on AsyncBot.

```python
bot.restrict_chat_member(
    chat_id: int | str,
    user_id: int,
    permissions: ChatPermissions,
    *,
    use_independent_chat_permissions: bool | None = None,
    until_date: int | None = None,
) -> Literal[True]
```

Use this method to restrict a user in a supergroup. The bot must be an administrator in the supergroup for this to work and must have the appropriate administrator rights. Pass True for all permissions to lift restrictions from a user. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `user_id`: Unique identifier of the target user
- `permissions`: A JSON-serialized object for new user permissions
- `use_independent_chat_permissions`: Optional. Pass True if chat permissions are set independently. Otherwise, the can_send_other_messages and can_add_web_page_previews permissions will imply the can_send_messages, can_send_audios, can_send_documents, can_send_photos, can_send_videos, can_send_video_notes, and can_send_voice_notes permissions; the can_send_polls permission will imply the can_send_messages permission.
- `until_date`: Optional. Date when restrictions will be lifted for the user; Unix time. If the user is restricted for more than 366 days or less than 30 seconds from the current time, they are considered to be restricted forever.

Example:

```python
import time

# muted for an hour (under 30 seconds or over 366 days from now: for ever); can_react_to_messages,
# left out, follows can_send_messages; the bot needs the can_restrict_members right
muted = ChatPermissions(can_send_messages=False)
bot.restrict_chat_member(-1001234567890, 987654321, muted, until_date=int(time.time()) + 3600)
```

[Bot API docs](https://core.telegram.org/bots/api#restrictchatmember)

### `promote_chat_member` { #promote_chat_member }

Bot API method promoteChatMember; awaited on AsyncBot.

```python
bot.promote_chat_member(
    chat_id: int | str,
    user_id: int,
    *,
    is_anonymous: bool | None = None,
    can_manage_chat: bool | None = None,
    can_delete_messages: bool | None = None,
    can_manage_video_chats: bool | None = None,
    can_restrict_members: bool | None = None,
    can_promote_members: bool | None = None,
    can_change_info: bool | None = None,
    can_invite_users: bool | None = None,
    can_post_stories: bool | None = None,
    can_edit_stories: bool | None = None,
    can_delete_stories: bool | None = None,
    can_post_messages: bool | None = None,
    can_edit_messages: bool | None = None,
    can_pin_messages: bool | None = None,
    can_manage_topics: bool | None = None,
    can_manage_direct_messages: bool | None = None,
    can_manage_tags: bool | None = None,
    can_send_welcome_messages: bool | None = None,
) -> Literal[True]
```

Use this method to promote or demote a user in a supergroup or a channel. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Pass False for all boolean parameters to demote a user. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `user_id`: Unique identifier of the target user
- `is_anonymous`: Optional. Pass True if the administrator's presence in the chat is hidden
- `can_manage_chat`: Optional. Pass True if the administrator can access the chat event log, get boost list, see hidden supergroup and channel members, report spam messages, ignore slow mode, and send messages to the chat without paying Telegram Stars. Implied by any other administrator privilege.
- `can_delete_messages`: Optional. Pass True if the administrator can delete messages of other users
- `can_manage_video_chats`: Optional. Pass True if the administrator can manage video chats
- `can_restrict_members`: Optional. Pass True if the administrator can restrict, ban or unban chat members, or access supergroup statistics. For backward compatibility, defaults to True for promotions of channel administrators.
- `can_promote_members`: Optional. Pass True if the administrator can add new administrators with a subset of their own privileges or demote administrators that they have promoted, directly or indirectly (promoted by administrators that were appointed by him)
- `can_change_info`: Optional. Pass True if the administrator can change the chat title, photo and other settings
- `can_invite_users`: Optional. Pass True if the administrator can invite new users to the chat
- `can_post_stories`: Optional. Pass True if the administrator can post stories to the chat
- `can_edit_stories`: Optional. Pass True if the administrator can edit stories posted by other users, post stories to the chat page, pin chat stories, and access the chat's story archive
- `can_delete_stories`: Optional. Pass True if the administrator can delete stories posted by other users
- `can_post_messages`: Optional. Pass True if the administrator can post messages in the channel, approve suggested posts, or access channel statistics; for channels only
- `can_edit_messages`: Optional. Pass True if the administrator can edit messages of other users and can pin messages; for channels only
- `can_pin_messages`: Optional. Pass True if the administrator can pin messages; for supergroups only
- `can_manage_topics`: Optional. Pass True if the user is allowed to create, rename, close, and reopen forum topics; for supergroups only
- `can_manage_direct_messages`: Optional. Pass True if the administrator can manage direct messages within the channel and decline suggested posts; for channels only
- `can_manage_tags`: Optional. Pass True if the administrator can edit the tags of regular members; for groups and supergroups only
- `can_send_welcome_messages`: Optional. Pass True if the administrator can manage chat welcome messages or directly send them in the case of bots

Example:

```python
# a moderator who deletes and pins messages (any right implies can_manage_chat); the bot needs the
# can_promote_members right and the rights it grants
bot.promote_chat_member(-1001234567890, 987654321, can_delete_messages=True, can_pin_messages=True)
```

[Bot API docs](https://core.telegram.org/bots/api#promotechatmember)

### `set_chat_administrator_custom_title` { #set_chat_administrator_custom_title }

Bot API method setChatAdministratorCustomTitle; awaited on AsyncBot.

```python
bot.set_chat_administrator_custom_title(chat_id: int | str, user_id: int, custom_title: str) -> Literal[True]
```

Use this method to set a custom title for an administrator in a supergroup promoted by the bot. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `user_id`: Unique identifier of the target user
- `custom_title`: New custom title for the administrator; 0-16 characters, emoji are not allowed

Example:

```python
# in a supergroup, for an administrator the bot promoted (the bot needs the can_promote_members
# right and the rights it grants); 0-16 characters, no emoji
bot.promote_chat_member(-1001234567890, 987654321, can_delete_messages=True)
bot.set_chat_administrator_custom_title(-1001234567890, 987654321, "Tea moderator")
```

[Bot API docs](https://core.telegram.org/bots/api#setchatadministratorcustomtitle)

### `set_chat_member_tag` { #set_chat_member_tag }

Bot API method setChatMemberTag; awaited on AsyncBot.

```python
bot.set_chat_member_tag(chat_id: int | str, user_id: int, tag: str | None = None) -> Literal[True]
```

Use this method to set a tag for a regular member in a group or a supergroup. The bot must be an administrator in the chat for this to work and must have the can_manage_tags administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `user_id`: Unique identifier of the target user
- `tag`: Optional. New tag for the member; 0-16 characters, emoji are not allowed

Example:

```python
# a regular member of a group or supergroup; 0-16 characters, no emoji; the bot needs the
# can_manage_tags right
bot.set_chat_member_tag(-1001234567890, 987654321, "Tea expert")
```

[Bot API docs](https://core.telegram.org/bots/api#setchatmembertag)

### `ban_chat_sender_chat` { #ban_chat_sender_chat }

Bot API method banChatSenderChat; awaited on AsyncBot.

```python
bot.ban_chat_sender_chat(chat_id: int | str, sender_chat_id: int) -> Literal[True]
```

Use this method to ban a channel chat in a supergroup or a channel. Until the chat is unbanned, the owner of the banned chat won't be able to send messages on behalf of any of their channels. The bot must be an administrator in the supergroup or channel for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `sender_chat_id`: Unique identifier of the target sender chat

Example:

```python
# Message.sender_chat.id of a message sent on behalf of a channel: until it is unbanned, its owner
# can't send messages on behalf of any of their channels; the bot needs the can_restrict_members right
bot.ban_chat_sender_chat(-1001234567890, -1009876543210)
```

[Bot API docs](https://core.telegram.org/bots/api#banchatsenderchat)

### `unban_chat_sender_chat` { #unban_chat_sender_chat }

Bot API method unbanChatSenderChat; awaited on AsyncBot.

```python
bot.unban_chat_sender_chat(chat_id: int | str, sender_chat_id: int) -> Literal[True]
```

Use this method to unban a previously banned channel chat in a supergroup or channel. The bot must be an administrator for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `sender_chat_id`: Unique identifier of the target sender chat

Example:

```python
# a channel banned by ban_chat_sender_chat: its owner can send messages on behalf of their channels
# again; the bot needs the can_restrict_members right
bot.unban_chat_sender_chat(-1001234567890, -1009876543210)
```

[Bot API docs](https://core.telegram.org/bots/api#unbanchatsenderchat)

### `set_chat_permissions` { #set_chat_permissions }

Bot API method setChatPermissions; awaited on AsyncBot.

```python
bot.set_chat_permissions(
    chat_id: int | str,
    permissions: ChatPermissions,
    *,
    use_independent_chat_permissions: bool | None = None,
) -> Literal[True]
```

Use this method to set default chat permissions for all members. The bot must be an administrator in the group or a supergroup for this to work and must have the can_restrict_members administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `permissions`: A JSON-serialized object for new default chat permissions
- `use_independent_chat_permissions`: Optional. Pass True if chat permissions are set independently. Otherwise, the can_send_other_messages and can_add_web_page_previews permissions will imply the can_send_messages, can_send_audios, can_send_documents, can_send_photos, can_send_videos, can_send_video_notes, and can_send_voice_notes permissions; the can_send_polls permission will imply the can_send_messages permission.

Example:

```python
# what every member may do by default: text and photos; can_react_to_messages, left out, follows
# can_send_messages; the bot needs the can_restrict_members right
text_and_photos = ChatPermissions(can_send_messages=True, can_send_photos=True)
bot.set_chat_permissions(-1001234567890, text_and_photos)
```

[Bot API docs](https://core.telegram.org/bots/api#setchatpermissions)

### `export_chat_invite_link` { #export_chat_invite_link }

Bot API method exportChatInviteLink; awaited on AsyncBot.

```python
bot.export_chat_invite_link(chat_id: int | str) -> str
```

Use this method to generate a new primary invite link for a chat; any previously generated primary link is revoked. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns the new invite link as String on success.

Note: Each administrator in a chat generates their own invite links. Bots can't use invite links generated by other administrators. If you want your bot to work with invite links, it will need to generate its own link using exportChatInviteLink or by calling the getChat method. If your bot needs to generate a new primary invite link replacing its previous one, use exportChatInviteLink again.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username

Example:

```python
# a new primary link: the one the bot generated before is revoked; returns the link as a str;
# the bot needs the can_invite_users right
link = bot.export_chat_invite_link(-1001234567890)
bot.send_message(123456789, f"Join our tea club: {link}")
```

[Bot API docs](https://core.telegram.org/bots/api#exportchatinvitelink)

### `create_chat_invite_link` { #create_chat_invite_link }

Bot API method createChatInviteLink; awaited on AsyncBot.

```python
bot.create_chat_invite_link(
    chat_id: int | str,
    *,
    name: str | None = None,
    expire_date: int | None = None,
    member_limit: int | None = None,
    creates_join_request: bool | None = None,
) -> ChatInviteLink
```

Use this method to create an additional invite link for a chat. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. The link can be revoked using the method revokeChatInviteLink. Returns the new invite link as a ChatInviteLink object.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `name`: Optional. Invite link name; 0-32 characters
- `expire_date`: Optional. Point in time (Unix timestamp) when the link will expire
- `member_limit`: Optional. The maximum number of users that can be members of the chat simultaneously after joining the chat via this invite link; 1-99999
- `creates_join_request`: Optional. True, if users joining the chat via the link need to be approved by chat administrators. If True, member_limit can't be specified.

Example:

```python
import time

# an additional link for a week, with at most 100 members at a time who joined by it; the bot
# needs the can_invite_users right
week = int(time.time()) + 7 * 86400
link = bot.create_chat_invite_link(-1001234567890, name="Tasting", expire_date=week, member_limit=100)
bot.send_message(123456789, f"Join the tasting: {link.invite_link}")
```

[Bot API docs](https://core.telegram.org/bots/api#createchatinvitelink)

### `edit_chat_invite_link` { #edit_chat_invite_link }

Bot API method editChatInviteLink; awaited on AsyncBot.

```python
bot.edit_chat_invite_link(
    chat_id: int | str,
    invite_link: str,
    *,
    name: str | None = None,
    expire_date: int | None = None,
    member_limit: int | None = None,
    creates_join_request: bool | None = None,
) -> ChatInviteLink
```

Use this method to edit a non-primary invite link created by the bot. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns the edited invite link as a ChatInviteLink object.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `invite_link`: The invite link to edit
- `name`: Optional. Invite link name; 0-32 characters
- `expire_date`: Optional. Point in time (Unix timestamp) when the link will expire
- `member_limit`: Optional. The maximum number of users that can be members of the chat simultaneously after joining the chat via this invite link; 1-99999
- `creates_join_request`: Optional. True, if users joining the chat via the link need to be approved by chat administrators. If True, member_limit can't be specified.

Example:

```python
import time

# ChatInviteLink.invite_link of the "Tasting" link the bot created with member_limit=100
link = "https://t.me/+AbCdEfGhIjKlMnOp"
# the tasting moves to Sunday: the link now expires in two days; the bot needs the
# can_invite_users right
sunday = int(time.time()) + 2 * 86400
# every setting is sent with the edit (a left-out one is sent empty / 0): pass again the ones to keep
bot.edit_chat_invite_link(-1001234567890, link, name="Tasting", expire_date=sunday, member_limit=100)
```

[Bot API docs](https://core.telegram.org/bots/api#editchatinvitelink)

### `create_chat_subscription_invite_link` { #create_chat_subscription_invite_link }

Bot API method createChatSubscriptionInviteLink; awaited on AsyncBot.

```python
bot.create_chat_subscription_invite_link(
    chat_id: int | str,
    subscription_period: int,
    subscription_price: int,
    *,
    name: str | None = None,
) -> ChatInviteLink
```

Use this method to create a subscription invite link for a channel chat. The bot must have the can_invite_users administrator right. The link can be edited using the method editChatSubscriptionInviteLink or revoked using the method revokeChatInviteLink. Returns the new invite link as a ChatInviteLink object.

Parameters:

- `chat_id`: Unique identifier for the target channel chat or username of the target channel in the format @username
- `subscription_period`: The number of seconds the subscription will be active for before the next payment. Currently, it must always be 2592000 (30 days).
- `subscription_price`: The amount of Telegram Stars a user must pay initially and after each subsequent subscription period to be a member of the chat; 1-10000
- `name`: Optional. Invite link name; 0-32 characters

Example:

```python
# a channel's paid link: 250 Telegram Stars every 30 days (2592000 s, the only period allowed now);
# the bot needs the can_invite_users right
link = bot.create_chat_subscription_invite_link(-1001234567890, 2592000, 250, name="Tea club")
bot.send_message(123456789, f"Subscribe: {link.invite_link}")
```

[Bot API docs](https://core.telegram.org/bots/api#createchatsubscriptioninvitelink)

### `edit_chat_subscription_invite_link` { #edit_chat_subscription_invite_link }

Bot API method editChatSubscriptionInviteLink; awaited on AsyncBot.

```python
bot.edit_chat_subscription_invite_link(
    chat_id: int | str,
    invite_link: str,
    *,
    name: str | None = None,
) -> ChatInviteLink
```

Use this method to edit a subscription invite link created by the bot. The bot must have the can_invite_users administrator right. Returns the edited invite link as a ChatInviteLink object.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `invite_link`: The invite link to edit
- `name`: Optional. Invite link name; 0-32 characters

Example:

```python
# ChatInviteLink.invite_link of a link the bot created (create_chat_subscription_invite_link)
link = "https://t.me/+QrStUvWxYz012345"
# only the name of a subscription link changes (0-32 characters); the bot needs the
# can_invite_users right
bot.edit_chat_subscription_invite_link(-1001234567890, link, name="Tea club: 250 Stars / 30 days")
```

[Bot API docs](https://core.telegram.org/bots/api#editchatsubscriptioninvitelink)

### `revoke_chat_invite_link` { #revoke_chat_invite_link }

Bot API method revokeChatInviteLink; awaited on AsyncBot.

```python
bot.revoke_chat_invite_link(chat_id: int | str, invite_link: str) -> ChatInviteLink
```

Use this method to revoke an invite link created by the bot. If the primary link is revoked, a new link is automatically generated. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns the revoked invite link as a ChatInviteLink object.

Parameters:

- `chat_id`: Unique identifier of the target chat or username of the target channel in the format @username
- `invite_link`: The invite link to revoke

Example:

```python
# ChatInviteLink.invite_link of a link the bot created; a revoked primary link is replaced by a new
# one; the bot needs the can_invite_users right
link = "https://t.me/+AbCdEfGhIjKlMnOp"
revoked = bot.revoke_chat_invite_link(-1001234567890, link)  # the revoked ChatInviteLink
bot.send_message(123456789, f"The link {revoked.invite_link} no longer works")
```

[Bot API docs](https://core.telegram.org/bots/api#revokechatinvitelink)

### `approve_chat_join_request` { #approve_chat_join_request }

Bot API method approveChatJoinRequest; awaited on AsyncBot.

```python
bot.approve_chat_join_request(chat_id: int | str, user_id: int) -> Literal[True]
```

Use this method to approve a chat join request. The bot must be an administrator in the chat for this to work and must have the can_invite_users administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `user_id`: Unique identifier of the target user

Example:

```python
# in an on_chat_join_request handler: ChatJoinRequest.chat.id and .from_user.id; the bot needs the
# can_invite_users right
bot.approve_chat_join_request(-1001234567890, 987654321)
```

[Bot API docs](https://core.telegram.org/bots/api#approvechatjoinrequest)

### `decline_chat_join_request` { #decline_chat_join_request }

Bot API method declineChatJoinRequest; awaited on AsyncBot.

```python
bot.decline_chat_join_request(chat_id: int | str, user_id: int) -> Literal[True]
```

Use this method to decline a chat join request. The bot must be an administrator in the chat for this to work and must have the can_invite_users administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `user_id`: Unique identifier of the target user

Example:

```python
# in an on_chat_join_request handler: ChatJoinRequest.user_chat_id lets the bot message the user
# for 5 minutes, until the request is processed
bot.send_message(987654321, "Sorry, the tasting club is for our tea shop's customers only")
# ChatJoinRequest.chat.id and .from_user.id; the bot needs the can_invite_users right
bot.decline_chat_join_request(-1001234567890, 987654321)
```

[Bot API docs](https://core.telegram.org/bots/api#declinechatjoinrequest)

### `answer_chat_join_request_query` { #answer_chat_join_request_query }

Bot API method answerChatJoinRequestQuery; awaited on AsyncBot.

```python
bot.answer_chat_join_request_query(
    chat_join_request_query_id: str,
    result: AnswerChatJoinRequestQueryResult,
) -> Literal[True]
```

Use this method to process a received chat join request query. Returns True on success.

Parameters:

- `chat_join_request_query_id`: Unique identifier of the join request query
- `result`: Result of the query. Must be either “approve” to allow the user to join the chat, “decline” to disallow the user to join the chat, or “queue” to leave the decision to other administrators.

Example:

```python
# ChatJoinRequest.query_id, set for a bot assigned to process the chat's join requests: answer it
# within 10 seconds (or call send_chat_join_request_web_app)
query_id = "4382bfdwdsb323b2d9"
bio = "Best casino bonuses, DM me"  # ChatJoinRequest.bio, None if the user has none
spam = bio is not None and "casino" in bio.lower()
# "approve", "decline", or "queue" to leave the decision to other administrators
bot.answer_chat_join_request_query(query_id, "decline" if spam else "queue")
```

[Bot API docs](https://core.telegram.org/bots/api#answerchatjoinrequestquery)

### `send_chat_join_request_web_app` { #send_chat_join_request_web_app }

Bot API method sendChatJoinRequestWebApp; awaited on AsyncBot.

```python
bot.send_chat_join_request_web_app(chat_join_request_query_id: str, web_app_url: str) -> Literal[True]
```

Use this method to process a received chat join request query by showing a Mini App to the user before deciding the outcome. Call answerChatJoinRequestQuery to resolve the join request query based on the user interaction with the Mini App. Returns True on success.

Parameters:

- `chat_join_request_query_id`: Unique identifier of the join request query
- `web_app_url`: An HTTPS URL of a Web App to be opened with additional data as specified in Initializing Web Apps

Example:

```python
# ChatJoinRequest.query_id, set for a bot assigned to process the chat's join requests: within 10
# seconds; the Mini App talks to the user, then answer_chat_join_request_query gives the outcome
query_id = "4382bfdwdsb323b2d9"
bot.send_chat_join_request_web_app(query_id, "https://shop.example.com/join-check")
```

[Bot API docs](https://core.telegram.org/bots/api#sendchatjoinrequestwebapp)

### `set_chat_photo` { #set_chat_photo }

Bot API method setChatPhoto; awaited on AsyncBot.

```python
bot.set_chat_photo(chat_id: int | str, photo: InputFile) -> Literal[True]
```

Use this method to set a new profile photo for the chat. Photos can't be changed for private chats. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `photo`: New chat photo, uploaded using multipart/form-data

Example:

```python
# uploaded as a file (a file_id or a URL is refused); not in private chats; the bot needs the
# can_change_info right
bot.set_chat_photo(-1001234567890, InputFile("tea_club_logo.jpg"))
```

[Bot API docs](https://core.telegram.org/bots/api#setchatphoto)

### `delete_chat_photo` { #delete_chat_photo }

Bot API method deleteChatPhoto; awaited on AsyncBot.

```python
bot.delete_chat_photo(chat_id: int | str) -> Literal[True]
```

Use this method to delete a chat photo. Photos can't be changed for private chats. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username

Example:

```python
# not in private chats; the bot needs the can_change_info right
bot.delete_chat_photo(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#deletechatphoto)

### `set_chat_title` { #set_chat_title }

Bot API method setChatTitle; awaited on AsyncBot.

```python
bot.set_chat_title(chat_id: int | str, title: str) -> Literal[True]
```

Use this method to change the title of a chat. Titles can't be changed for private chats. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `title`: New chat title, 1-128 characters

Example:

```python
# 1-128 characters; not in private chats; the bot needs the can_change_info right
bot.set_chat_title(-1001234567890, "Tea Club: spring tasting")
```

[Bot API docs](https://core.telegram.org/bots/api#setchattitle)

### `set_chat_description` { #set_chat_description }

Bot API method setChatDescription; awaited on AsyncBot.

```python
bot.set_chat_description(chat_id: int | str, description: str | None = None) -> Literal[True]
```

Use this method to change the description of a group, a supergroup or a channel. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `description`: Optional. New chat description, 0-255 characters

Example:

```python
# a group, a supergroup or a channel; 0-255 characters; the bot needs the can_change_info right
bot.set_chat_description(-1001234567890, "Loose-leaf tea lovers. Tastings every Sunday at 11:00.")
```

[Bot API docs](https://core.telegram.org/bots/api#setchatdescription)

### `pin_chat_message` { #pin_chat_message }

Bot API method pinChatMessage; awaited on AsyncBot.

```python
bot.pin_chat_message(
    chat_id: int | str,
    message_id: int,
    *,
    business_connection_id: str | None = None,
    disable_notification: bool | None = None,
) -> Literal[True]
```

Use this method to add a message to the list of pinned messages in a chat. In private chats and channel direct messages chats, all non-service messages can be pinned. Conversely, the bot must be an administrator with the 'can_pin_messages' right or the 'can_edit_messages' right to pin messages in groups and channels respectively. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `message_id`: Identifier of a message to pin
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be pinned
- `disable_notification`: Optional. Pass True if it is not necessary to send a notification to all chat members about the new pinned message. Notifications are always disabled in channels and private chats.

Example:

```python
sent = bot.send_message(-1001234567890, "Tasting on Sunday at 11:00. Sign up below!")
# without a notification to the members (channels and private chats never get one); the bot needs
# the can_pin_messages right in a group, can_edit_messages in a channel
bot.pin_chat_message(-1001234567890, sent.message_id, disable_notification=True)
```

[Bot API docs](https://core.telegram.org/bots/api#pinchatmessage)

### `unpin_chat_message` { #unpin_chat_message }

Bot API method unpinChatMessage; awaited on AsyncBot.

```python
bot.unpin_chat_message(
    chat_id: int | str,
    message_id: int | None = None,
    *,
    business_connection_id: str | None = None,
) -> Literal[True]
```

Use this method to remove a message from the list of pinned messages in a chat. In private chats and channel direct messages chats, all messages can be unpinned. Conversely, the bot must be an administrator with the 'can_pin_messages' right or the 'can_edit_messages' right to unpin messages in groups and channels respectively. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `message_id`: Optional. Identifier of the message to unpin. Required if business_connection_id is specified. If not specified, the most recent pinned message (by sending date) will be unpinned.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be unpinned

Example:

```python
# Message.message_id of the announcement the bot pinned; without it, the most recent pinned message
# is unpinned; the bot needs the can_pin_messages right in a group, can_edit_messages in a channel
bot.unpin_chat_message(-1001234567890, 42)
```

[Bot API docs](https://core.telegram.org/bots/api#unpinchatmessage)

### `unpin_all_chat_messages` { #unpin_all_chat_messages }

Bot API method unpinAllChatMessages; awaited on AsyncBot.

```python
bot.unpin_all_chat_messages(chat_id: int | str) -> Literal[True]
```

Use this method to clear the list of pinned messages in a chat. In private chats and channel direct messages chats, no additional rights are required to unpin all pinned messages. Conversely, the bot must be an administrator with the 'can_pin_messages' right or the 'can_edit_messages' right to unpin all pinned messages in groups and channels respectively. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username

Example:

```python
# clears the list of pinned messages; the bot needs the can_pin_messages right in a group,
# can_edit_messages in a channel
bot.unpin_all_chat_messages(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#unpinallchatmessages)

### `leave_chat` { #leave_chat }

Bot API method leaveChat; awaited on AsyncBot.

```python
bot.leave_chat(chat_id: int | str) -> Literal[True]
```

Use this method for your bot to leave a group, supergroup or channel. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup or channel in the format @username. Channel direct messages chats aren't supported; leave the corresponding channel instead.

Example:

```python
bot.send_message(-1001234567890, "This bot only serves the Tea Club group. Bye!")
# a group, a supergroup or a channel (for a channel's direct messages chat: leave the channel)
bot.leave_chat(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#leavechat)

### `get_chat` { #get_chat }

Bot API method getChat; awaited on AsyncBot.

```python
bot.get_chat(chat_id: int | str) -> ChatFullInfo
```

Use this method to get up-to-date information about the chat. Returns a ChatFullInfo object on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup or channel in the format @username

Example:

```python
chat = bot.get_chat("@teaclub")  # a supergroup or a channel by username; returns a ChatFullInfo
if chat.description:  # None if the chat has none
    bot.reply_to(message, f"About {chat.title}: {chat.description}")
```

[Bot API docs](https://core.telegram.org/bots/api#getchat)

### `get_chat_administrators` { #get_chat_administrators }

Bot API method getChatAdministrators; awaited on AsyncBot.

```python
bot.get_chat_administrators(chat_id: int | str, *, return_bots: bool | None = None) -> list[ChatMember]
```

Use this method to get a list of administrators in a chat. Returns an Array of ChatMember objects.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup or channel in the format @username
- `return_bots`: Optional. Pass True to additionally receive all bots that are administrators of the chat. By default, bots other than the current bot are omitted.

Example:

```python
admins = bot.get_chat_administrators(-1001234567890)  # other bots only with return_bots=True
names = [admin.user.first_name for admin in admins]
bot.reply_to(message, "Administrators: " + ", ".join(names))
```

[Bot API docs](https://core.telegram.org/bots/api#getchatadministrators)

### `get_chat_member_count` { #get_chat_member_count }

Bot API method getChatMemberCount; awaited on AsyncBot.

```python
bot.get_chat_member_count(chat_id: int | str) -> int
```

Use this method to get the number of members in a chat. Returns Integer on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup or channel in the format @username

Example:

```python
count = bot.get_chat_member_count(-1001234567890)
bot.send_message(-1001234567890, f"Welcome! We are {count} tea lovers now")
```

[Bot API docs](https://core.telegram.org/bots/api#getchatmembercount)

### `get_chat_member` { #get_chat_member }

Bot API method getChatMember; awaited on AsyncBot.

```python
bot.get_chat_member(chat_id: int | str, user_id: int) -> ChatMember
```

Use this method to get information about a member of a chat. The method is only guaranteed to work for other users if the bot is an administrator in the chat. Returns a ChatMember object on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup or channel in the format @username
- `user_id`: Unique identifier of the target user

Example:

```python
member = bot.get_chat_member(-1001234567890, 987654321)
if member.status in ("creator", "administrator"):
    bot.send_message(-1001234567890, "Welcome, admin!")
```

[Bot API docs](https://core.telegram.org/bots/api#getchatmember)

### `get_chat_share_theme_backdrops` { #get_chat_share_theme_backdrops }

Bot API method getChatShareThemeBackdrops; awaited on AsyncBot.

```python
bot.get_chat_share_theme_backdrops() -> ChatShareThemeBackdrops
```

Use this method to get the list of backdrops, which can be used as the background of a theme of the screen for sharing a link to a user or a chat. Requires no parameters. Returns a ChatShareThemeBackdrops object.

Example:

```python
# ChatShareThemeEmoji.background_backdrop_id of the ChatFullInfo.share_theme get_chat returned
backdrop_id = 12
result = bot.get_chat_share_theme_backdrops()
for backdrop in result.backdrops:
    if backdrop.id == backdrop_id:
        bot.reply_to(message, f"The chat's share screen uses the {backdrop.name} backdrop")
```

[Bot API docs](https://core.telegram.org/bots/api#getchatsharethemebackdrops)

### `get_user_personal_chat_messages` { #get_user_personal_chat_messages }

Bot API method getUserPersonalChatMessages; awaited on AsyncBot.

```python
bot.get_user_personal_chat_messages(user_id: int, *, limit: int) -> list[Message]
```

Use this method to get the last messages from the personal chat (i.e., the chat currently added to their profile) of a given user. On success, an Array of Message objects is returned.

Parameters:

- `user_id`: Unique identifier for the target user
- `limit`: The maximum number of messages to return; 1-20

Example:

```python
# User.id, e.g. message.from_user.id: the last messages of the chat the user added to their profile
posts = bot.get_user_personal_chat_messages(987654321, limit=3)  # 1-20
texts = [post.text for post in posts if post.text]
bot.reply_to(message, "\n\n".join(texts) or "No text posts in your personal chat yet")
```

[Bot API docs](https://core.telegram.org/bots/api#getuserpersonalchatmessages)

### `set_chat_sticker_set` { #set_chat_sticker_set }

Bot API method setChatStickerSet; awaited on AsyncBot.

```python
bot.set_chat_sticker_set(chat_id: int | str, sticker_set_name: str) -> Literal[True]
```

Use this method to set a new group sticker set for a supergroup. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Use the field can_set_sticker_set optionally returned in getChat requests to check if the bot can use this method. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `sticker_set_name`: Name of the sticker set to be set as the group sticker set

Example:

```python
# a supergroup only, when get_chat returns can_set_sticker_set=True; StickerSet.name of the set;
# the bot needs the can_change_info right
bot.set_chat_sticker_set(-1001234567890, "TeaClubStickers")
```

[Bot API docs](https://core.telegram.org/bots/api#setchatstickerset)

### `delete_chat_sticker_set` { #delete_chat_sticker_set }

Bot API method deleteChatStickerSet; awaited on AsyncBot.

```python
bot.delete_chat_sticker_set(chat_id: int | str) -> Literal[True]
```

Use this method to delete a group sticker set from a supergroup. The bot must be an administrator in the chat for this to work and must have the appropriate administrator rights. Use the field can_set_sticker_set optionally returned in getChat requests to check if the bot can use this method. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username

Example:

```python
# a supergroup only, when get_chat returns can_set_sticker_set=True; the bot needs the
# can_change_info right
bot.delete_chat_sticker_set(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#deletechatstickerset)

### `get_forum_topic_icon_stickers` { #get_forum_topic_icon_stickers }

Bot API method getForumTopicIconStickers; awaited on AsyncBot.

```python
bot.get_forum_topic_icon_stickers() -> list[Sticker]
```

Use this method to get custom emoji stickers, which can be used as a forum topic icon by any user. Requires no parameters. Returns an Array of Sticker objects.

Example:

```python
stickers = bot.get_forum_topic_icon_stickers()  # the custom emoji any user may set as a topic icon
icons = {sticker.emoji: sticker.custom_emoji_id for sticker in stickers}
tea = icons.get("🍵")
if tea:
    # a forum supergroup: the bot needs the can_manage_topics right
    bot.create_forum_topic(-1001234567890, "Tea of the week", icon_custom_emoji_id=tea)
```

[Bot API docs](https://core.telegram.org/bots/api#getforumtopiciconstickers)

### `create_forum_topic` { #create_forum_topic }

Bot API method createForumTopic; awaited on AsyncBot.

```python
bot.create_forum_topic(
    chat_id: int | str,
    name: str,
    *,
    icon_color: int | None = None,
    icon_custom_emoji_id: str | None = None,
) -> ForumTopic
```

Use this method to create a topic in a forum supergroup chat or a private chat with a user. In the case of a supergroup chat the bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right. In the case of a private chat, a link to the topic can be created in the format <https://t.me/>&lt;bot_username>/&lt;message_thread_id>; the link opens the topic only for the user. Returns information about the created topic as a ForumTopic object.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `name`: Topic name, 1-128 characters
- `icon_color`: Optional. Color of the topic icon in RGB format. Currently, must be one of 7322096 (0x6FB9F0), 16766590 (0xFFD67E), 13338331 (0xCB86DB), 9367192 (0x8EEE98), 16749490 (0xFF93B2), or 16478047 (0xFB6F5F).
- `icon_custom_emoji_id`: Optional. Unique identifier of the custom emoji shown as the topic icon. Use getForumTopicIconStickers to get all allowed custom emoji identifiers.

Example:

```python
# a forum supergroup: the bot needs the can_manage_topics right; the name 1-128 characters, the
# icon color one of the six the docs list
topic = bot.create_forum_topic(-1001234567890, "Order #1042", icon_color=0x6FB9F0)
thread_id = topic.message_thread_id
bot.send_message(-1001234567890, "Questions about order #1042 go here", message_thread_id=thread_id)
```

[Bot API docs](https://core.telegram.org/bots/api#createforumtopic)

### `edit_forum_topic` { #edit_forum_topic }

Bot API method editForumTopic; awaited on AsyncBot.

```python
bot.edit_forum_topic(
    chat_id: int | str,
    message_thread_id: int,
    *,
    name: str | None = None,
    icon_custom_emoji_id: str | None = None,
) -> Literal[True]
```

Use this method to edit the name and icon of a topic in a forum supergroup chat or a private chat with a user. In the case of a supergroup chat the bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right, unless it is the creator of the topic. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `message_thread_id`: Unique identifier for the target message thread of the forum topic
- `name`: Optional. New topic name, 0-128 characters. If not specified or empty, the current name of the topic will be kept.
- `icon_custom_emoji_id`: Optional. New unique identifier of the custom emoji shown as the topic icon. Use getForumTopicIconStickers to get all allowed custom emoji identifiers. Pass an empty string to remove the icon. If not specified, the current icon will be kept.

Example:

```python
# ForumTopic.message_thread_id that create_forum_topic returned; in a supergroup the bot needs the
# can_manage_topics right unless it created the topic; the icon is kept (not passed)
bot.edit_forum_topic(-1001234567890, 211, name="Order #1042: shipped")
```

[Bot API docs](https://core.telegram.org/bots/api#editforumtopic)

### `close_forum_topic` { #close_forum_topic }

Bot API method closeForumTopic; awaited on AsyncBot.

```python
bot.close_forum_topic(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

Use this method to close an open topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right, unless it is the creator of the topic. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `message_thread_id`: Unique identifier for the target message thread of the forum topic

Example:

```python
# ForumTopic.message_thread_id that create_forum_topic returned
thread_id = 211
bot.send_message(-1001234567890, "Delivered! Closing this topic.", message_thread_id=thread_id)
# a forum supergroup: the bot needs the can_manage_topics right unless it created the topic
bot.close_forum_topic(-1001234567890, thread_id)
```

[Bot API docs](https://core.telegram.org/bots/api#closeforumtopic)

### `reopen_forum_topic` { #reopen_forum_topic }

Bot API method reopenForumTopic; awaited on AsyncBot.

```python
bot.reopen_forum_topic(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

Use this method to reopen a closed topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right, unless it is the creator of the topic. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `message_thread_id`: Unique identifier for the target message thread of the forum topic

Example:

```python
# ForumTopic.message_thread_id of a topic closed with close_forum_topic
thread_id = 211
# a forum supergroup: the bot needs the can_manage_topics right unless it created the topic
bot.reopen_forum_topic(-1001234567890, thread_id)
bot.send_message(-1001234567890, "Reopened for your question", message_thread_id=thread_id)
```

[Bot API docs](https://core.telegram.org/bots/api#reopenforumtopic)

### `delete_forum_topic` { #delete_forum_topic }

Bot API method deleteForumTopic; awaited on AsyncBot.

```python
bot.delete_forum_topic(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

Use this method to delete a forum topic along with all its messages in a forum supergroup chat or a private chat with a user. In the case of a supergroup chat the bot must be an administrator in the chat for this to work and must have the can_delete_messages administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `message_thread_id`: Unique identifier for the target message thread of the forum topic

Example:

```python
# ForumTopic.message_thread_id that create_forum_topic returned; the topic goes with all its
# messages; in a supergroup the bot needs the can_delete_messages right
bot.delete_forum_topic(-1001234567890, 211)
```

[Bot API docs](https://core.telegram.org/bots/api#deleteforumtopic)

### `unpin_all_forum_topic_messages` { #unpin_all_forum_topic_messages }

Bot API method unpinAllForumTopicMessages; awaited on AsyncBot.

```python
bot.unpin_all_forum_topic_messages(chat_id: int | str, message_thread_id: int) -> Literal[True]
```

Use this method to clear the list of pinned messages in a forum topic in a forum supergroup chat or a private chat with a user. In the case of a supergroup chat the bot must be an administrator in the chat for this to work and must have the can_pin_messages administrator right in the supergroup. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `message_thread_id`: Unique identifier for the target message thread of the forum topic

Example:

```python
# ForumTopic.message_thread_id that create_forum_topic returned; clears the topic's list of pinned
# messages; in a supergroup the bot needs the can_pin_messages right
bot.unpin_all_forum_topic_messages(-1001234567890, 211)
```

[Bot API docs](https://core.telegram.org/bots/api#unpinallforumtopicmessages)

### `edit_general_forum_topic` { #edit_general_forum_topic }

Bot API method editGeneralForumTopic; awaited on AsyncBot.

```python
bot.edit_general_forum_topic(chat_id: int | str, name: str) -> Literal[True]
```

Use this method to edit the name of the 'General' topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `name`: New topic name, 1-128 characters

Example:

```python
# a forum supergroup: the bot needs the can_manage_topics right; 1-128 characters
bot.edit_general_forum_topic(-1001234567890, "Tea talk")
```

[Bot API docs](https://core.telegram.org/bots/api#editgeneralforumtopic)

### `close_general_forum_topic` { #close_general_forum_topic }

Bot API method closeGeneralForumTopic; awaited on AsyncBot.

```python
bot.close_general_forum_topic(chat_id: int | str) -> Literal[True]
```

Use this method to close an open 'General' topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username

Example:

```python
bot.send_message(-1001234567890, "General is closed during the tasting, see you in the Tasting topic")
# a forum supergroup: the bot needs the can_manage_topics right
bot.close_general_forum_topic(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#closegeneralforumtopic)

### `reopen_general_forum_topic` { #reopen_general_forum_topic }

Bot API method reopenGeneralForumTopic; awaited on AsyncBot.

```python
bot.reopen_general_forum_topic(chat_id: int | str) -> Literal[True]
```

Use this method to reopen a closed 'General' topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right. The topic will be automatically unhidden if it was hidden. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username

Example:

```python
# a forum supergroup: the bot needs the can_manage_topics right; a hidden General topic is also
# unhidden
bot.reopen_general_forum_topic(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#reopengeneralforumtopic)

### `hide_general_forum_topic` { #hide_general_forum_topic }

Bot API method hideGeneralForumTopic; awaited on AsyncBot.

```python
bot.hide_general_forum_topic(chat_id: int | str) -> Literal[True]
```

Use this method to hide the 'General' topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right. The topic will be automatically closed if it was open. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username

Example:

```python
# a forum supergroup: the bot needs the can_manage_topics right; an open General topic is also
# closed
bot.hide_general_forum_topic(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#hidegeneralforumtopic)

### `unhide_general_forum_topic` { #unhide_general_forum_topic }

Bot API method unhideGeneralForumTopic; awaited on AsyncBot.

```python
bot.unhide_general_forum_topic(chat_id: int | str) -> Literal[True]
```

Use this method to unhide the 'General' topic in a forum supergroup chat. The bot must be an administrator in the chat for this to work and must have the can_manage_topics administrator right. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username

Example:

```python
# a forum supergroup: the bot needs the can_manage_topics right
bot.unhide_general_forum_topic(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#unhidegeneralforumtopic)

### `unpin_all_general_forum_topic_messages` { #unpin_all_general_forum_topic_messages }

Bot API method unpinAllGeneralForumTopicMessages; awaited on AsyncBot.

```python
bot.unpin_all_general_forum_topic_messages(chat_id: int | str) -> Literal[True]
```

Use this method to clear the list of pinned messages in a General forum topic. The bot must be an administrator in the chat for this to work and must have the can_pin_messages administrator right in the supergroup. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username

Example:

```python
# a forum supergroup: clears the General topic's list of pinned messages; the bot needs the
# can_pin_messages right
bot.unpin_all_general_forum_topic_messages(-1001234567890)
```

[Bot API docs](https://core.telegram.org/bots/api#unpinallgeneralforumtopicmessages)

### `answer_callback_query` { #answer_callback_query }

Bot API method answerCallbackQuery; awaited on AsyncBot.

```python
bot.answer_callback_query(
    callback_query_id: str,
    text: str | None = None,
    *,
    show_alert: bool | None = None,
    url: str | None = None,
    cache_time: int | None = None,
) -> Literal[True]
```

Use this method to send answers to callback queries sent from inline keyboards or rich messages. The answer will be displayed to the user as a notification at the top of the chat screen or as an alert. On success, True is returned.

Alternatively, the user can be redirected to the specified Game URL. For this option to work, you must first create a game for your bot via @BotFather and accept the terms. Otherwise, you may use links like t.me/your_bot?start=XXXX that open your bot with a parameter.

Parameters:

- `callback_query_id`: Unique identifier for the query to be answered
- `text`: Optional. Text of the notification. If not specified, nothing will be shown to the user, 0-200 characters.
- `show_alert`: Optional. If True, an alert will be shown by the client instead of a notification at the top of the chat screen. Defaults to False.
- `url`: Optional. URL that will be opened by the user's client. If you have created a Game and accepted the conditions via @BotFather, specify the URL that opens your game - note that this will only work if the query comes from a callback_game button. Otherwise, you may use links like t.me/your_bot?start=XXXX that open your bot with a parameter.
- `cache_time`: Optional. The maximum amount of time in seconds that the result of the callback query may be cached client-side. Defaults to 0.

Example:

```python
bot.answer_callback_query(callback_query.id, "Added to cart")
```

[Bot API docs](https://core.telegram.org/bots/api#answercallbackquery)

### `answer_widget_query` { #answer_widget_query }

Bot API method answerWidgetQuery; awaited on AsyncBot.

```python
bot.answer_widget_query(widget_query_id: str, data: str | None = None) -> Literal[True]
```

Use this method to send an answer to a query from a widget. The query must be answered within 15 seconds. The answer is received only by the widget that sent the query and doesn't change data of the widget; use editMessageWidgetData or editSharedWidgetData to change it. On success, True is returned.

Parameters:

- `widget_query_id`: Unique identifier for the query to be answered
- `data`: Optional. Data to be returned to the widget, 0-1024 bytes

Example:

```python
# WidgetQuery.id or SharedWidgetQuery.id (in an on_widget_query or on_shared_widget_query
# handler: bot.answer_widget(widget_query, data)); answer within 15 seconds
query_id = "5826740191387392001"
# 0-1024 bytes, received only by the widget that sent the query; the widget's own data is changed
# with edit_message_widget_data or edit_shared_widget_data
bot.answer_widget_query(query_id, '{"in_stock": 12}')
```

[Bot API docs](https://core.telegram.org/bots/api#answerwidgetquery)

### `answer_guest_query` { #answer_guest_query }

Bot API method answerGuestQuery; awaited on AsyncBot.

```python
bot.answer_guest_query(guest_query_id: str, result: InlineQueryResult) -> SentGuestMessage
```

Use this method to reply to a received guest message. On success, a SentGuestMessage object is returned.

Parameters:

- `guest_query_id`: Unique identifier for the query to be answered
- `result`: A JSON-serialized object describing the message to be sent

Example:

```python
# Message.guest_query_id of a guest message (an on_guest_message handler)
guest_query_id = "5826740191387392001"
card = InputTextMessageContent(message_text="<b>Sencha</b>: 75 °C, 2 minutes", parse_mode="HTML")
article = InlineQueryResultArticle(id="sencha", title="Sencha", input_message_content=card)
bot.answer_guest_query(guest_query_id, article)
```

[Bot API docs](https://core.telegram.org/bots/api#answerguestquery)

### `get_user_chat_boosts` { #get_user_chat_boosts }

Bot API method getUserChatBoosts; awaited on AsyncBot.

```python
bot.get_user_chat_boosts(chat_id: int | str, user_id: int) -> UserChatBoosts
```

Use this method to get the list of boosts added to a chat by a user. Requires administrator rights in the chat. Returns a UserChatBoosts object.

Parameters:

- `chat_id`: Unique identifier for the chat or username of the channel in the format @username
- `user_id`: Unique identifier of the target user

Example:

```python
# User.id, e.g. message.from_user.id; the bot needs the can_manage_chat right (implied by any
# other administrator right)
boosts = bot.get_user_chat_boosts(-1001234567890, 987654321)
if boosts.boosts:
    bot.reply_to(message, f"Thanks for {len(boosts.boosts)} boosts! Your discount code: TEA10")
```

[Bot API docs](https://core.telegram.org/bots/api#getuserchatboosts)

### `get_business_connection` { #get_business_connection }

Bot API method getBusinessConnection; awaited on AsyncBot.

```python
bot.get_business_connection(business_connection_id: str) -> BusinessConnection
```

Use this method to get information about the connection of the bot with a business account. Returns a BusinessConnection object on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection

Example:

```python
# Message.business_connection_id of a message received on behalf of a business account
connection = bot.get_business_connection("Bf8sAAAAAgABCDEF")
# rights is optional; user_chat_id: the bot's private chat with the account's owner
if connection.is_enabled and connection.rights is not None and connection.rights.can_reply:
    bot.send_message(connection.user_chat_id, "I can now answer your customers for you")
```

[Bot API docs](https://core.telegram.org/bots/api#getbusinessconnection)

### `get_managed_bot_token` { #get_managed_bot_token }

Bot API method getManagedBotToken; awaited on AsyncBot.

```python
bot.get_managed_bot_token(user_id: int) -> str
```

Use this method to get the token of a managed bot. Returns the token as String on success.

Parameters:

- `user_id`: User identifier of the managed bot whose token will be returned

Example:

```python
managed_bot_id = 987654321  # ManagedBotUpdated.bot.id, from an on_managed_bot handler
token = bot.get_managed_bot_token(managed_bot_id)  # run it with Bot(token); keep the token secret
```

[Bot API docs](https://core.telegram.org/bots/api#getmanagedbottoken)

### `replace_managed_bot_token` { #replace_managed_bot_token }

Bot API method replaceManagedBotToken; awaited on AsyncBot.

```python
bot.replace_managed_bot_token(user_id: int) -> str
```

Use this method to revoke the current token of a managed bot and generate a new one. Returns the new token as String on success.

Parameters:

- `user_id`: User identifier of the managed bot whose token will be replaced

Example:

```python
token = bot.replace_managed_bot_token(987654321)  # the managed bot's user id; revokes the old one
```

[Bot API docs](https://core.telegram.org/bots/api#replacemanagedbottoken)

### `get_managed_bot_access_settings` { #get_managed_bot_access_settings }

Bot API method getManagedBotAccessSettings; awaited on AsyncBot.

```python
bot.get_managed_bot_access_settings(user_id: int) -> BotAccessSettings
```

Use this method to get the access settings of a managed bot. Returns a BotAccessSettings object on success.

Parameters:

- `user_id`: User identifier of the managed bot whose access settings will be returned

Example:

```python
settings = bot.get_managed_bot_access_settings(987654321)  # the managed bot's user id
if settings.is_access_restricted:  # its owner and settings.added_users only
    bot.reply_to(message, f"Users with access besides you: {len(settings.added_users or [])}")
```

[Bot API docs](https://core.telegram.org/bots/api#getmanagedbotaccesssettings)

### `set_managed_bot_access_settings` { #set_managed_bot_access_settings }

Bot API method setManagedBotAccessSettings; awaited on AsyncBot.

```python
bot.set_managed_bot_access_settings(
    user_id: int,
    is_access_restricted: bool,
    *,
    added_user_ids: Sequence[int] | None = None,
) -> Literal[True]
```

Use this method to change the access settings of a managed bot. Returns True on success.

Parameters:

- `user_id`: User identifier of the managed bot whose access settings will be changed
- `is_access_restricted`: Pass True if only selected users can access the bot. The bot's owner can always access it.
- `added_user_ids`: Optional. A JSON-serialized list of up to 10 identifiers of users who will have access to the bot in addition to its owner. Ignored if is_access_restricted is False.

Example:

```python
bot.set_managed_bot_access_settings(987654321, True, added_user_ids=[111111111, 222222222])  # <= 10
bot.set_managed_bot_access_settings(987654321, False)  # open to everyone again
```

[Bot API docs](https://core.telegram.org/bots/api#setmanagedbotaccesssettings)

### `set_my_settings` { #set_my_settings }

Bot API method setMySettings; awaited on AsyncBot.

```python
bot.set_my_settings(
    *,
    supports_inline_queries: bool | None = None,
    inline_query_placeholder: str | None = None,
    needs_inline_query_location: bool | None = None,
    inline_feedback_share_denominator: int | None = None,
    can_join_groups: bool | None = None,
    can_read_all_group_messages: bool | None = None,
    can_connect_to_business: bool | None = None,
    can_manage_bots: bool | None = None,
    supports_guest_queries: bool | None = None,
    supports_join_request_queries: bool | None = None,
    has_topics_enabled: bool | None = None,
    allows_users_to_create_topics: bool | None = None,
    has_topic_sidebar: bool | None = None,
    can_communicate_with_bots: bool | None = None,
    callback_query_mode: SetMySettingsCallbackQueryMode | None = None,
) -> Literal[True]
```

Use this method to change the settings of the bot. Settings that aren't specified remain unchanged. Returns True on success.

Parameters:

- `supports_inline_queries`: Optional. Pass True to enable inline mode for the bot or False to disable it
- `inline_query_placeholder`: Optional. New placeholder for inline queries, which is shown in the input field after the bot's username. Pass an empty string to use the default placeholder.
- `needs_inline_query_location`: Optional. Pass True to request the location of the user with every inline query to the bot or False to stop requesting it
- `inline_feedback_share_denominator`: Optional. Denominator of the share of chosen inline results received by the bot; the bot receives 1 out of inline_feedback_share_denominator chosen results. Must be one of 1, 10, 100, or 1000. Pass 0 to stop receiving chosen inline results.
- `can_join_groups`: Optional. Pass True to allow adding the bot to groups or False to disallow it
- `can_read_all_group_messages`: Optional. Pass True to disable privacy mode for the bot or False to enable it
- `can_connect_to_business`: Optional. Pass True to allow connecting the bot to user accounts to manage them or False to disallow it
- `can_manage_bots`: Optional. Pass True to allow creating other bots that will be controlled by the bot or False to disallow it
- `supports_guest_queries`: Optional. Pass True to allow guest queries to the bot from chats it isn't a member of or False to disallow them
- `supports_join_request_queries`: Optional. Pass True to allow assigning the bot to process join request queries or False to disallow it
- `has_topics_enabled`: Optional. Pass True to enable forum topic mode in private chats with the bot or False to disable it
- `allows_users_to_create_topics`: Optional. Pass True to allow users to create and delete topics in private chats with the bot or False to disallow it
- `has_topic_sidebar`: Optional. Pass True to show topics in private chats with the bot in a sidebar or False to stop showing them in a sidebar
- `can_communicate_with_bots`: Optional. Pass True to allow the bot to communicate with other bots in groups, private chats, and through business accounts or False to disallow it
- `callback_query_mode`: Optional. Mode in which the bot receives callback queries from buttons in messages sent by the bot. Must be one of “default” (the field message is always used and contains an InaccessibleMessage if the message is inaccessible to the bot), “auto” (the field inline_message_id is used instead of the field message if the message is inaccessible to the bot; the field message can still contain an inaccessible message if the message has just been deleted), or “inline” (the field inline_message_id is always used instead of the field message).

Example:

```python
bot.set_my_settings(
    supports_inline_queries=True,
    inline_query_placeholder="Search teas...",
    can_join_groups=False,
)
```

[Bot API docs](https://core.telegram.org/bots/api#setmysettings)

### `set_my_commands` { #set_my_commands }

Bot API method setMyCommands; awaited on AsyncBot.

```python
bot.set_my_commands(
    commands: Sequence[BotCommand],
    *,
    scope: BotCommandScope | None = None,
    language_code: str | None = None,
) -> Literal[True]
```

Use this method to change the list of the bot's commands. See this manual for more details about bot commands. Returns True on success.

Parameters:

- `commands`: A JSON-serialized list of bot commands to be set as the list of the bot's commands. At most 100 commands can be specified.
- `scope`: Optional. A JSON-serialized object, describing scope of users for which the commands are relevant. Defaults to BotCommandScopeDefault.
- `language_code`: Optional. A two-letter ISO 639-1 language code. If empty, commands will be applied to all users from the given scope, for whose language there are no dedicated commands.

Example:

```python
bot.set_my_commands(
    [
        BotCommand(command="start", description="Start the bot"),
        BotCommand(command="help", description="What the bot can do"),
    ],
    scope=BotCommandScopeAllPrivateChats(),
)
```

[Bot API docs](https://core.telegram.org/bots/api#setmycommands)

### `delete_my_commands` { #delete_my_commands }

Bot API method deleteMyCommands; awaited on AsyncBot.

```python
bot.delete_my_commands(*, scope: BotCommandScope | None = None, language_code: str | None = None) -> Literal[True]
```

Use this method to delete the list of the bot's commands for the given scope and user language. After deletion, higher level commands will be shown to affected users. Returns True on success.

Parameters:

- `scope`: Optional. A JSON-serialized object, describing scope of users for which the commands are relevant. Defaults to BotCommandScopeDefault.
- `language_code`: Optional. A two-letter ISO 639-1 language code. If empty, commands will be applied to all users from the given scope, for whose language there are no dedicated commands.

Example:

```python
# the chat sees the commands of a broader scope again
bot.delete_my_commands(scope=BotCommandScopeChat(chat_id=123456789))
```

[Bot API docs](https://core.telegram.org/bots/api#deletemycommands)

### `get_my_commands` { #get_my_commands }

Bot API method getMyCommands; awaited on AsyncBot.

```python
bot.get_my_commands(*, scope: BotCommandScope | None = None, language_code: str | None = None) -> list[BotCommand]
```

Use this method to get the current list of the bot's commands for the given scope and user language. Returns an Array of BotCommand objects. If commands aren't set, an empty list is returned.

Parameters:

- `scope`: Optional. A JSON-serialized object, describing scope of users. Defaults to BotCommandScopeDefault.
- `language_code`: Optional. A two-letter ISO 639-1 language code or an empty string

Example:

```python
commands = bot.get_my_commands(scope=BotCommandScopeAllPrivateChats())
lines = [f"/{command.command} - {command.description}" for command in commands]
bot.reply_to(message, "\n".join(lines) or "No commands yet")
```

[Bot API docs](https://core.telegram.org/bots/api#getmycommands)

### `set_my_name` { #set_my_name }

Bot API method setMyName; awaited on AsyncBot.

```python
bot.set_my_name(name: str | None = None, *, language_code: str | None = None) -> Literal[True]
```

Use this method to change the bot's name. Returns True on success.

Parameters:

- `name`: Optional. New bot name; 0-64 characters. Pass an empty string to remove the dedicated name for the given language.
- `language_code`: Optional. A two-letter ISO 639-1 language code. If empty, the name will be shown to all users for whose language there is no dedicated name.

Example:

```python
bot.set_my_name("Tea Shop")
bot.set_my_name("Teeladen", language_code="de")  # for users whose Telegram is in German
```

[Bot API docs](https://core.telegram.org/bots/api#setmyname)

### `get_my_name` { #get_my_name }

Bot API method getMyName; awaited on AsyncBot.

```python
bot.get_my_name(*, language_code: str | None = None) -> BotName
```

Use this method to get the current bot name for the given user language. Returns BotName on success.

Parameters:

- `language_code`: Optional. A two-letter ISO 639-1 language code or an empty string

Example:

```python
name = bot.get_my_name(language_code="de")
if name.name != "Teeladen":  # set it only when it differs
    bot.set_my_name("Teeladen", language_code="de")
```

[Bot API docs](https://core.telegram.org/bots/api#getmyname)

### `set_my_description` { #set_my_description }

Bot API method setMyDescription; awaited on AsyncBot.

```python
bot.set_my_description(description: str | None = None, *, language_code: str | None = None) -> Literal[True]
```

Use this method to change the bot's description, which is shown in the chat with the bot if the chat is empty. Returns True on success.

Parameters:

- `description`: Optional. New bot description; 0-512 characters. Pass an empty string to remove the dedicated description for the given language.
- `language_code`: Optional. A two-letter ISO 639-1 language code. If empty, the description will be applied to all users for whose language there is no dedicated description.

Example:

```python
bot.set_my_description("Order loose-leaf tea and track your delivery. Tap Start to see the offers.")
bot.set_my_description("Bestelle losen Tee und verfolge deine Lieferung.", language_code="de")
```

[Bot API docs](https://core.telegram.org/bots/api#setmydescription)

### `get_my_description` { #get_my_description }

Bot API method getMyDescription; awaited on AsyncBot.

```python
bot.get_my_description(*, language_code: str | None = None) -> BotDescription
```

Use this method to get the current bot description for the given user language. Returns BotDescription on success.

Parameters:

- `language_code`: Optional. A two-letter ISO 639-1 language code or an empty string

Example:

```python
description = bot.get_my_description()  # shown in the empty chat with the bot
if not description.description:
    bot.set_my_description("Order loose-leaf tea and track your delivery.")
```

[Bot API docs](https://core.telegram.org/bots/api#getmydescription)

### `set_my_short_description` { #set_my_short_description }

Bot API method setMyShortDescription; awaited on AsyncBot.

```python
bot.set_my_short_description(short_description: str | None = None, *, language_code: str | None = None) -> Literal[True]
```

Use this method to change the bot's short description, which is shown on the bot's profile page and is sent together with the link when users share the bot. Returns True on success.

Parameters:

- `short_description`: Optional. New short description for the bot; 0-120 characters. Pass an empty string to remove the dedicated short description for the given language.
- `language_code`: Optional. A two-letter ISO 639-1 language code. If empty, the short description will be applied to all users for whose language there is no dedicated short description.

Example:

```python
bot.set_my_short_description("Loose-leaf tea, delivered")  # on the profile page and in shared links
bot.set_my_short_description("", language_code="de")  # removes the German one: the default is shown
```

[Bot API docs](https://core.telegram.org/bots/api#setmyshortdescription)

### `get_my_short_description` { #get_my_short_description }

Bot API method getMyShortDescription; awaited on AsyncBot.

```python
bot.get_my_short_description(*, language_code: str | None = None) -> BotShortDescription
```

Use this method to get the current bot short description for the given user language. Returns BotShortDescription on success.

Parameters:

- `language_code`: Optional. A two-letter ISO 639-1 language code or an empty string

Example:

```python
wanted = "Loose-leaf tea, delivered"
current = bot.get_my_short_description()
if current.short_description != wanted:  # set it only when it differs
    bot.set_my_short_description(wanted)
```

[Bot API docs](https://core.telegram.org/bots/api#getmyshortdescription)

### `set_my_profile_photo` { #set_my_profile_photo }

Bot API method setMyProfilePhoto; awaited on AsyncBot.

```python
bot.set_my_profile_photo(photo: InputProfilePhoto) -> Literal[True]
```

Changes the profile photo of the bot. Returns True on success.

Parameters:

- `photo`: The new profile photo to set

Example:

```python
bot.set_my_profile_photo(InputProfilePhotoStatic(photo=InputFile("avatar.jpg")))  # a .JPG upload
video = InputProfilePhotoAnimated(animation=InputFile("avatar.mp4"), main_frame_timestamp=1.5)
bot.set_my_profile_photo(video)  # an MPEG4; the frame at 1.5 s is the static photo
```

[Bot API docs](https://core.telegram.org/bots/api#setmyprofilephoto)

### `remove_my_profile_photo` { #remove_my_profile_photo }

Bot API method removeMyProfilePhoto; awaited on AsyncBot.

```python
bot.remove_my_profile_photo() -> Literal[True]
```

Removes the profile photo of the bot. Requires no parameters. Returns True on success.

Example:

```python
bot.remove_my_profile_photo()
```

[Bot API docs](https://core.telegram.org/bots/api#removemyprofilephoto)

### `set_chat_menu_button` { #set_chat_menu_button }

Bot API method setChatMenuButton; awaited on AsyncBot.

```python
bot.set_chat_menu_button(chat_id: int | None = None, menu_button: MenuButton | None = None) -> Literal[True]
```

Use this method to change the bot's menu button in a private chat, or the default menu button. Returns True on success.

Parameters:

- `chat_id`: Optional. Unique identifier for the target private chat. If not specified, the bot's default menu button will be changed.
- `menu_button`: Optional. A JSON-serialized object for the bot's new menu button. Defaults to MenuButtonDefault.

Example:

```python
shop = MenuButtonWebApp(text="Shop", web_app=WebAppInfo(url="https://shop.example.com"))
bot.set_chat_menu_button(menu_button=shop)  # the default button, for every private chat
bot.set_chat_menu_button(123456789, MenuButtonCommands())  # this private chat only: the commands
```

[Bot API docs](https://core.telegram.org/bots/api#setchatmenubutton)

### `get_chat_menu_button` { #get_chat_menu_button }

Bot API method getChatMenuButton; awaited on AsyncBot.

```python
bot.get_chat_menu_button(chat_id: int | None = None) -> MenuButton
```

Use this method to get the current value of the bot's menu button in a private chat, or the default menu button. Returns MenuButton on success.

Parameters:

- `chat_id`: Optional. Unique identifier for the target private chat. If not specified, the bot's default menu button will be returned.

Example:

```python
button = bot.get_chat_menu_button(123456789)
if not isinstance(button, MenuButtonWebApp):  # MenuButtonCommands or MenuButtonDefault
    shop = MenuButtonWebApp(text="Shop", web_app=WebAppInfo(url="https://shop.example.com"))
    bot.set_chat_menu_button(123456789, shop)
```

[Bot API docs](https://core.telegram.org/bots/api#getchatmenubutton)

### `set_my_default_administrator_rights` { #set_my_default_administrator_rights }

Bot API method setMyDefaultAdministratorRights; awaited on AsyncBot.

```python
bot.set_my_default_administrator_rights(
    rights: ChatAdministratorRights | None = None,
    *,
    for_channels: bool | None = None,
) -> Literal[True]
```

Use this method to change the default administrator rights requested by the bot when it's added as an administrator to groups or channels. These rights will be suggested to users, but they are free to modify the list before adding the bot. Returns True on success.

Parameters:

- `rights`: Optional. A JSON-serialized object describing new default administrator rights. If not specified, the default administrator rights will be cleared.
- `for_channels`: Optional. Pass True to change the default administrator rights of the bot in channels. Otherwise, the default administrator rights of the bot for groups and supergroups will be changed.

Example:

```python
moderator = ChatAdministratorRights(
    is_anonymous=False,
    can_manage_chat=True,
    can_delete_messages=True,
    can_manage_video_chats=False,
    can_restrict_members=True,
    can_promote_members=False,
    can_change_info=False,
    can_invite_users=True,
    can_post_stories=False,
    can_edit_stories=False,
    can_delete_stories=False,
    can_pin_messages=True,
    can_send_welcome_messages=False,
)
bot.set_my_default_administrator_rights(moderator)  # suggested when a user adds the bot to a group
```

[Bot API docs](https://core.telegram.org/bots/api#setmydefaultadministratorrights)

### `get_my_default_administrator_rights` { #get_my_default_administrator_rights }

Bot API method getMyDefaultAdministratorRights; awaited on AsyncBot.

```python
bot.get_my_default_administrator_rights(*, for_channels: bool | None = None) -> ChatAdministratorRights
```

Use this method to get the current default administrator rights of the bot. Returns ChatAdministratorRights on success.

Parameters:

- `for_channels`: Optional. Pass True to get the default administrator rights of the bot in channels. Otherwise, the default administrator rights of the bot for groups and supergroups will be returned.

Example:

```python
rights = bot.get_my_default_administrator_rights(for_channels=True)  # else: groups and supergroups
if not rights.can_post_messages:
    bot.reply_to(message, "When you add me to your channel, give me the right to post messages")
```

[Bot API docs](https://core.telegram.org/bots/api#getmydefaultadministratorrights)

### `get_available_gifts` { #get_available_gifts }

Bot API method getAvailableGifts; awaited on AsyncBot.

```python
bot.get_available_gifts() -> Gifts
```

Returns the list of gifts that can be sent by the bot to users and channel chats. Requires no parameters. Returns a Gifts object.

Example:

```python
available = bot.get_available_gifts()
# star_count: the Telegram Stars the bot pays to send one
cheapest = min(available.gifts, key=lambda gift: gift.star_count, default=None)
if cheapest is not None:
    # User.id of the customer
    bot.send_gift(cheapest.id, 987654321, text="Thank you for your 10th order!")
```

[Bot API docs](https://core.telegram.org/bots/api#getavailablegifts)

### `send_gift` { #send_gift }

Bot API method sendGift; awaited on AsyncBot.

```python
bot.send_gift(
    gift_id: str,
    user_id: int | None = None,
    chat_id: int | str | None = None,
    *,
    pay_for_upgrade: bool | None = None,
    text: str | None = None,
    text_parse_mode: str | None = None,
    text_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

Sends a gift to the given user or channel chat. The gift can't be converted to Telegram Stars by the receiver. Returns True on success.

Parameters:

- `gift_id`: Identifier of the gift; limited gifts can't be sent to channel chats
- `user_id`: Optional. Required if chat_id is not specified. Unique identifier of the target user who will receive the gift.
- `chat_id`: Optional. Required if user_id is not specified. Unique identifier for the chat that will receive the gift or username of the channel in the format @username.
- `pay_for_upgrade`: Optional. Pass True to pay for the gift upgrade from the bot's balance, thereby making the upgrade free for the receiver
- `text`: Optional. Text that will be shown along with the gift; 0-128 characters
- `text_parse_mode`: Optional. Mode for parsing entities in the text. See formatting options for more details. Entities other than “bold”, “italic”, “underline”, “strikethrough”, “spoiler”, “custom_emoji”, and “date_time” are ignored.
- `text_entities`: Optional. A JSON-serialized list of special entities that appear in the gift text. It can be specified instead of text_parse_mode. Entities other than “bold”, “italic”, “underline”, “strikethrough”, “spoiler”, “custom_emoji”, and “date_time” are ignored.

Example:

```python
gift_id = "5170145012310081615"  # Gift.id, from get_available_gifts
# the bot pays Gift.star_count Stars; text: 0-128 characters, of the entities only bold, italic,
# underline, strikethrough, spoiler, custom_emoji and date_time are kept
text = "Thank you for your <b>10th</b> order!"
bot.send_gift(gift_id, 987654321, text=text, text_parse_mode="HTML")  # User.id of the customer
# to a channel: chat_id instead of user_id; limited gifts can't be sent to channel chats
bot.send_gift(gift_id, chat_id="@teaclub_news")
```

[Bot API docs](https://core.telegram.org/bots/api#sendgift)

### `gift_premium_subscription` { #gift_premium_subscription }

Bot API method giftPremiumSubscription; awaited on AsyncBot.

```python
bot.gift_premium_subscription(
    user_id: int,
    month_count: int,
    star_count: int,
    *,
    text: str | None = None,
    text_parse_mode: str | None = None,
    text_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

Gifts a Telegram Premium subscription to the given user. Returns True on success.

Parameters:

- `user_id`: Unique identifier of the target user who will receive a Telegram Premium subscription
- `month_count`: Number of months the Telegram Premium subscription will be active for the user; must be one of 3, 6, or 12
- `star_count`: Number of Telegram Stars to pay for the Telegram Premium subscription; must be 1000 for 3 months, 1500 for 6 months, and 2500 for 12 months
- `text`: Optional. Text that will be shown along with the service message about the subscription; 0-128 characters
- `text_parse_mode`: Optional. Mode for parsing entities in the text. See formatting options for more details. Entities other than “bold”, “italic”, “underline”, “strikethrough”, “spoiler”, “custom_emoji”, and “date_time” are ignored.
- `text_entities`: Optional. A JSON-serialized list of special entities that appear in the gift text. It can be specified instead of text_parse_mode. Entities other than “bold”, “italic”, “underline”, “strikethrough”, “spoiler”, “custom_emoji”, and “date_time” are ignored.

Example:

```python
# star_count, the Stars the bot pays, must be 1000 for 3 months, 1500 for 6 and 2500 for 12
stars = {3: 1000, 6: 1500, 12: 2500}
months = 3
text = "For winning the tea tasting quiz!"  # 0-128 characters
bot.gift_premium_subscription(987654321, months, stars[months], text=text)  # User.id of the winner
```

[Bot API docs](https://core.telegram.org/bots/api#giftpremiumsubscription)

### `verify_user` { #verify_user }

Bot API method verifyUser; awaited on AsyncBot.

```python
bot.verify_user(
    user_id: int,
    *,
    custom_description: str | None = None,
    custom_description_parse_mode: str | None = None,
    custom_description_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

Verifies a user on behalf of the organization which is represented by the bot. Returns True on success.

Parameters:

- `user_id`: Unique identifier of the target user
- `custom_description`: Optional. Custom description for the verification; 0-70 characters. Must be empty if the organization isn't allowed to provide a custom verification description.
- `custom_description_parse_mode`: Optional. Mode for parsing entities in the custom description. See formatting options for more details. Only “text_link” entities are supported.
- `custom_description_entities`: Optional. A JSON-serialized list of special entities that appear in the custom description, which can be specified instead of custom_description_parse_mode. Only “text_link” entities are supported.

Example:

```python
# on behalf of the organization the bot represents; custom_description (0-70 characters) only if
# the organization is allowed to provide one
bot.verify_user(987654321, custom_description="Certified tea sommelier")  # User.id
```

[Bot API docs](https://core.telegram.org/bots/api#verifyuser)

### `verify_chat` { #verify_chat }

Bot API method verifyChat; awaited on AsyncBot.

```python
bot.verify_chat(
    chat_id: int | str,
    *,
    custom_description: str | None = None,
    custom_description_parse_mode: str | None = None,
    custom_description_entities: Sequence[MessageEntity] | None = None,
) -> Literal[True]
```

Verifies a chat on behalf of the organization which is represented by the bot. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username. Channel direct messages chats can't be verified.
- `custom_description`: Optional. Custom description for the verification; 0-70 characters. Must be empty if the organization isn't allowed to provide a custom verification description.
- `custom_description_parse_mode`: Optional. Mode for parsing entities in the custom description. See formatting options for more details. Only “text_link” entities are supported.
- `custom_description_entities`: Optional. A JSON-serialized list of special entities that appear in the custom description, which can be specified instead of custom_description_parse_mode. Only “text_link” entities are supported.

Example:

```python
# a bot, supergroup or channel; channel direct messages chats can't be verified
bot.verify_chat("@teaclub_news")
bot.reply_to(message, "@teaclub_news is verified")
```

[Bot API docs](https://core.telegram.org/bots/api#verifychat)

### `remove_user_verification` { #remove_user_verification }

Bot API method removeUserVerification; awaited on AsyncBot.

```python
bot.remove_user_verification(user_id: int) -> Literal[True]
```

Removes verification from a user who is currently verified on behalf of the organization represented by the bot. Returns True on success.

Parameters:

- `user_id`: Unique identifier of the target user

Example:

```python
# User.id of a user verified on behalf of the organization the bot represents
bot.remove_user_verification(987654321)
```

[Bot API docs](https://core.telegram.org/bots/api#removeuserverification)

### `remove_chat_verification` { #remove_chat_verification }

Bot API method removeChatVerification; awaited on AsyncBot.

```python
bot.remove_chat_verification(chat_id: int | str) -> Literal[True]
```

Removes verification from a chat that is currently verified on behalf of the organization represented by the bot. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username

Example:

```python
# a chat verified on behalf of the organization the bot represents
bot.remove_chat_verification("@teaclub_news")
bot.reply_to(message, "@teaclub_news is no longer verified")
```

[Bot API docs](https://core.telegram.org/bots/api#removechatverification)

### `read_business_message` { #read_business_message }

Bot API method readBusinessMessage; awaited on AsyncBot.

```python
bot.read_business_message(business_connection_id: str, chat_id: int, message_id: int) -> Literal[True]
```

Marks an incoming message as read on behalf of a business account. Requires the can_read_messages business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection on behalf of which to read the message
- `chat_id`: Unique identifier of the chat in which the message was received. The chat must have been active in the last 24 hours.
- `message_id`: Unique identifier of the message to mark as read

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# a message received on behalf of the business account, in a chat active in the last 24 hours;
# needs the can_read_messages business bot right
bot.read_business_message(connection_id, message.chat.id, message.message_id)
```

[Bot API docs](https://core.telegram.org/bots/api#readbusinessmessage)

### `delete_business_messages` { #delete_business_messages }

Bot API method deleteBusinessMessages; awaited on AsyncBot.

```python
bot.delete_business_messages(business_connection_id: str, message_ids: Sequence[int]) -> Literal[True]
```

Deletes messages on behalf of a business account. Requires the can_delete_sent_messages business bot right to delete messages sent by the bot itself, or the can_delete_all_messages business bot right to delete any message. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection on behalf of which to delete the messages
- `message_ids`: A JSON-serialized list of 1-100 identifiers of messages to delete. All messages must be from the same chat. See deleteMessage for limitations on which messages can be deleted.

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# 1-100 Message.message_id values, all from the same chat; needs the can_delete_sent_messages
# business bot right for the bot's own messages, can_delete_all_messages for any
bot.delete_business_messages(connection_id, [4201, 4202, 4203])
```

[Bot API docs](https://core.telegram.org/bots/api#deletebusinessmessages)

### `set_business_account_name` { #set_business_account_name }

Bot API method setBusinessAccountName; awaited on AsyncBot.

```python
bot.set_business_account_name(
    business_connection_id: str,
    first_name: str,
    *,
    last_name: str | None = None,
) -> Literal[True]
```

Changes the first and last name of a managed business account. Requires the can_edit_name business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `first_name`: The new value of the first name for the business account; 1-64 characters
- `last_name`: Optional. The new value of the last name for the business account; 0-64 characters

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_edit_name business bot right; first_name 1-64, last_name 0-64 characters; a
# left-out last_name is sent empty and removes the account's last name (Client.cpp)
bot.set_business_account_name(connection_id, "Tea Club", last_name="Berlin")
```

[Bot API docs](https://core.telegram.org/bots/api#setbusinessaccountname)

### `set_business_account_username` { #set_business_account_username }

Bot API method setBusinessAccountUsername; awaited on AsyncBot.

```python
bot.set_business_account_username(business_connection_id: str, username: str | None = None) -> Literal[True]
```

Changes the username of a managed business account. Requires the can_edit_username business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `username`: Optional. The new value of the username for the business account; 0-32 characters

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_edit_username business bot right; 0-32 characters, without the @
bot.set_business_account_username(connection_id, "teaclub_berlin")
```

[Bot API docs](https://core.telegram.org/bots/api#setbusinessaccountusername)

### `set_business_account_bio` { #set_business_account_bio }

Bot API method setBusinessAccountBio; awaited on AsyncBot.

```python
bot.set_business_account_bio(business_connection_id: str, bio: str | None = None) -> Literal[True]
```

Changes the bio of a managed business account. Requires the can_edit_bio business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `bio`: Optional. The new value of the bio for the business account; 0-140 characters

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_edit_bio business bot right; 0-140 characters
bio = "Loose-leaf tea from Japan and China. Orders Mon-Fri, 9-18"
bot.set_business_account_bio(connection_id, bio)
```

[Bot API docs](https://core.telegram.org/bots/api#setbusinessaccountbio)

### `set_business_account_profile_photo` { #set_business_account_profile_photo }

Bot API method setBusinessAccountProfilePhoto; awaited on AsyncBot.

```python
bot.set_business_account_profile_photo(
    business_connection_id: str,
    photo: InputProfilePhoto,
    *,
    is_public: bool | None = None,
) -> Literal[True]
```

Changes the profile photo of a managed business account. Requires the can_edit_profile_photo business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `photo`: The new profile photo to set
- `is_public`: Optional. Pass True to set the public photo, which will be visible even if the main photo is hidden by the business account's privacy settings. An account can have only one public photo.

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_edit_profile_photo business bot right; a .JPG upload (profile photos can't be
# reused by file_id)
shop = InputProfilePhotoStatic(photo=InputFile("shop.jpg"))
bot.set_business_account_profile_photo(connection_id, shop)
# the public photo, visible even if the main one is hidden by the account's privacy settings
logo = InputProfilePhotoStatic(photo=InputFile("logo.jpg"))
bot.set_business_account_profile_photo(connection_id, logo, is_public=True)
```

[Bot API docs](https://core.telegram.org/bots/api#setbusinessaccountprofilephoto)

### `remove_business_account_profile_photo` { #remove_business_account_profile_photo }

Bot API method removeBusinessAccountProfilePhoto; awaited on AsyncBot.

```python
bot.remove_business_account_profile_photo(
    business_connection_id: str,
    *,
    is_public: bool | None = None,
) -> Literal[True]
```

Removes the current profile photo of a managed business account. Requires the can_edit_profile_photo business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `is_public`: Optional. Pass True to remove the public photo, which is visible even if the main photo is hidden by the business account's privacy settings. After the main photo is removed, the previous profile photo (if present) becomes the main photo.

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_edit_profile_photo business bot right; the previous profile photo, if any,
# becomes the main photo
bot.remove_business_account_profile_photo(connection_id)
```

[Bot API docs](https://core.telegram.org/bots/api#removebusinessaccountprofilephoto)

### `set_business_account_gift_settings` { #set_business_account_gift_settings }

Bot API method setBusinessAccountGiftSettings; awaited on AsyncBot.

```python
bot.set_business_account_gift_settings(
    business_connection_id: str,
    show_gift_button: bool,
    accepted_gift_types: AcceptedGiftTypes,
) -> Literal[True]
```

Changes the privacy settings pertaining to incoming gifts in a managed business account. Requires the can_change_gift_settings business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `show_gift_button`: Pass True if a button for sending a gift to the user or by the business account must always be shown in the input field
- `accepted_gift_types`: Types of gifts accepted by the business account

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_change_gift_settings business bot right; every gift type is set with each call
accepted = AcceptedGiftTypes(
    unlimited_gifts=True,
    limited_gifts=True,
    unique_gifts=True,
    premium_subscription=False,
    gifts_from_channels=False,
)
# show_gift_button=True: a button for sending a gift is always shown in the input field
bot.set_business_account_gift_settings(connection_id, True, accepted)
```

[Bot API docs](https://core.telegram.org/bots/api#setbusinessaccountgiftsettings)

### `get_business_account_star_balance` { #get_business_account_star_balance }

Bot API method getBusinessAccountStarBalance; awaited on AsyncBot.

```python
bot.get_business_account_star_balance(business_connection_id: str) -> StarAmount
```

Returns the amount of Telegram Stars owned by a managed business account. Requires the can_view_gifts_and_stars business bot right. Returns StarAmount on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_view_gifts_and_stars business bot right
balance = bot.get_business_account_star_balance(connection_id)
# BusinessConnection.user_chat_id: the bot's private chat with the account's owner
bot.send_message(123456789, f"Your business account has {balance.amount} Stars")
```

[Bot API docs](https://core.telegram.org/bots/api#getbusinessaccountstarbalance)

### `transfer_business_account_stars` { #transfer_business_account_stars }

Bot API method transferBusinessAccountStars; awaited on AsyncBot.

```python
bot.transfer_business_account_stars(business_connection_id: str, star_count: int) -> Literal[True]
```

Transfers Telegram Stars from the business account balance to the bot's balance. Requires the can_transfer_stars business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `star_count`: Number of Telegram Stars to transfer; 1-10000

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# 1-10000 Stars from the business account's balance to the bot's; needs the can_transfer_stars
# business bot right
bot.transfer_business_account_stars(connection_id, 500)
```

[Bot API docs](https://core.telegram.org/bots/api#transferbusinessaccountstars)

### `get_business_account_gifts` { #get_business_account_gifts }

Bot API method getBusinessAccountGifts; awaited on AsyncBot.

```python
bot.get_business_account_gifts(
    business_connection_id: str,
    *,
    exclude_unsaved: bool | None = None,
    exclude_saved: bool | None = None,
    exclude_unlimited: bool | None = None,
    exclude_limited_upgradable: bool | None = None,
    exclude_limited_non_upgradable: bool | None = None,
    exclude_unique: bool | None = None,
    exclude_from_blockchain: bool | None = None,
    sort_by_price: bool | None = None,
    offset: str | None = None,
    limit: int | None = None,
) -> OwnedGifts
```

Returns the gifts received and owned by a managed business account. Requires the can_view_gifts_and_stars business bot right. Returns OwnedGifts on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `exclude_unsaved`: Optional. Pass True to exclude gifts that aren't saved to the account's profile page
- `exclude_saved`: Optional. Pass True to exclude gifts that are saved to the account's profile page
- `exclude_unlimited`: Optional. Pass True to exclude gifts that can be purchased an unlimited number of times
- `exclude_limited_upgradable`: Optional. Pass True to exclude gifts that can be purchased a limited number of times and can be upgraded to unique
- `exclude_limited_non_upgradable`: Optional. Pass True to exclude gifts that can be purchased a limited number of times and can't be upgraded to unique
- `exclude_unique`: Optional. Pass True to exclude unique gifts
- `exclude_from_blockchain`: Optional. Pass True to exclude gifts that were assigned from the TON blockchain and can't be resold or transferred in Telegram
- `sort_by_price`: Optional. Pass True to sort results by gift price instead of send date. Sorting is applied before pagination.
- `offset`: Optional. Offset of the first entry to return as received from the previous request; use an empty string to get the first chunk of results
- `limit`: Optional. The maximum number of gifts to be returned; 1-100. Defaults to 100.

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_view_gifts_and_stars business bot right; regular gifts only, page by page
stars = 0
offset = ""  # empty: the first page
while True:
    page = bot.get_business_account_gifts(connection_id, exclude_unique=True, offset=offset)
    for owned in page.gifts:
        # convert_star_count is omitted if the gift can't be converted to Stars
        if isinstance(owned, OwnedGiftRegular) and owned.convert_star_count is not None:
            stars += owned.convert_star_count
    if not page.next_offset:  # empty: no more results
        break
    offset = page.next_offset
# BusinessConnection.user_chat_id: the bot's private chat with the account's owner
bot.send_message(123456789, f"Your gifts can be converted to {stars} Stars")
```

[Bot API docs](https://core.telegram.org/bots/api#getbusinessaccountgifts)

### `get_user_gifts` { #get_user_gifts }

Bot API method getUserGifts; awaited on AsyncBot.

```python
bot.get_user_gifts(
    user_id: int,
    *,
    exclude_unlimited: bool | None = None,
    exclude_limited_upgradable: bool | None = None,
    exclude_limited_non_upgradable: bool | None = None,
    exclude_from_blockchain: bool | None = None,
    exclude_unique: bool | None = None,
    sort_by_price: bool | None = None,
    offset: str | None = None,
    limit: int | None = None,
) -> OwnedGifts
```

Returns the gifts owned and hosted by a user. Returns OwnedGifts on success.

Parameters:

- `user_id`: Unique identifier of the user
- `exclude_unlimited`: Optional. Pass True to exclude gifts that can be purchased an unlimited number of times
- `exclude_limited_upgradable`: Optional. Pass True to exclude gifts that can be purchased a limited number of times and can be upgraded to unique
- `exclude_limited_non_upgradable`: Optional. Pass True to exclude gifts that can be purchased a limited number of times and can't be upgraded to unique
- `exclude_from_blockchain`: Optional. Pass True to exclude gifts that were assigned from the TON blockchain and can't be resold or transferred in Telegram
- `exclude_unique`: Optional. Pass True to exclude unique gifts
- `sort_by_price`: Optional. Pass True to sort results by gift price instead of send date. Sorting is applied before pagination.
- `offset`: Optional. Offset of the first entry to return as received from the previous request; use an empty string to get the first chunk of results
- `limit`: Optional. The maximum number of gifts to be returned; 1-100. Defaults to 100.

Example:

```python
owned = bot.get_user_gifts(987654321, limit=20)  # User.id; the first 20 gifts (1-100)
unique = [item.gift for item in owned.gifts if isinstance(item, OwnedGiftUnique)]
# UniqueGift.name is used in https://t.me/nft/... links
links = [f"https://t.me/nft/{gift.name}" for gift in unique]
bot.reply_to(message, "\n".join(links) or "No unique gifts among the first 20")
```

[Bot API docs](https://core.telegram.org/bots/api#getusergifts)

### `get_chat_gifts` { #get_chat_gifts }

Bot API method getChatGifts; awaited on AsyncBot.

```python
bot.get_chat_gifts(
    chat_id: int | str,
    *,
    exclude_unsaved: bool | None = None,
    exclude_saved: bool | None = None,
    exclude_unlimited: bool | None = None,
    exclude_limited_upgradable: bool | None = None,
    exclude_limited_non_upgradable: bool | None = None,
    exclude_from_blockchain: bool | None = None,
    exclude_unique: bool | None = None,
    sort_by_price: bool | None = None,
    offset: str | None = None,
    limit: int | None = None,
) -> OwnedGifts
```

Returns the gifts owned by a chat. Returns OwnedGifts on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target channel in the format @username
- `exclude_unsaved`: Optional. Pass True to exclude gifts that aren't saved to the chat's profile page. Always True, unless the bot has the can_post_messages administrator right in the channel.
- `exclude_saved`: Optional. Pass True to exclude gifts that are saved to the chat's profile page. Always False, unless the bot has the can_post_messages administrator right in the channel.
- `exclude_unlimited`: Optional. Pass True to exclude gifts that can be purchased an unlimited number of times
- `exclude_limited_upgradable`: Optional. Pass True to exclude gifts that can be purchased a limited number of times and can be upgraded to unique
- `exclude_limited_non_upgradable`: Optional. Pass True to exclude gifts that can be purchased a limited number of times and can't be upgraded to unique
- `exclude_from_blockchain`: Optional. Pass True to exclude gifts that were assigned from the TON blockchain and can't be resold or transferred in Telegram
- `exclude_unique`: Optional. Pass True to exclude unique gifts
- `sort_by_price`: Optional. Pass True to sort results by gift price instead of send date. Sorting is applied before pagination.
- `offset`: Optional. Offset of the first entry to return as received from the previous request; use an empty string to get the first chunk of results
- `limit`: Optional. The maximum number of gifts to be returned; 1-100. Defaults to 100.

Example:

```python
# a channel's gifts, page by page; unsaved ones only with the can_post_messages right there
senders: set[str] = set()
offset = ""  # empty: the first page
while True:
    page = bot.get_chat_gifts("@teaclub_news", offset=offset)
    for owned in page.gifts:
        if owned.sender_user is not None:  # set if the sender is a known user
            senders.add(owned.sender_user.first_name)
    if not page.next_offset:  # empty: no more results
        break
    offset = page.next_offset
if senders:
    bot.send_message("@teaclub_news", f"Thank you for the gifts, {', '.join(sorted(senders))}!")
```

[Bot API docs](https://core.telegram.org/bots/api#getchatgifts)

### `get_unique_gift` { #get_unique_gift }

Bot API method getUniqueGift; awaited on AsyncBot.

```python
bot.get_unique_gift(name: str) -> UniqueGift
```

Use this method to get information about a unique gift by its name. Returns a UniqueGift object on success.

Parameters:

- `name`: Unique name of the gift

Example:

```python
# UniqueGift.name, as in https://t.me/nft/PlushPepe-1042
gift = bot.get_unique_gift("PlushPepe-1042")
model, backdrop = gift.model.name, gift.backdrop.name
bot.reply_to(message, f"{gift.base_name} #{gift.number}: {model} on {backdrop}")
```

[Bot API docs](https://core.telegram.org/bots/api#getuniquegift)

### `convert_gift_to_stars` { #convert_gift_to_stars }

Bot API method convertGiftToStars; awaited on AsyncBot.

```python
bot.convert_gift_to_stars(business_connection_id: str, owned_gift_id: str) -> Literal[True]
```

Converts a given regular gift to Telegram Stars. Requires the can_convert_gifts_to_stars business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `owned_gift_id`: Unique identifier of the regular gift that should be converted to Telegram Stars

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# OwnedGiftRegular.owned_gift_id, from get_business_account_gifts, of a gift with convert_star_count
# set; needs the can_convert_gifts_to_stars business bot right
bot.convert_gift_to_stars(connection_id, "2817")
```

[Bot API docs](https://core.telegram.org/bots/api#convertgifttostars)

### `upgrade_gift` { #upgrade_gift }

Bot API method upgradeGift; awaited on AsyncBot.

```python
bot.upgrade_gift(
    business_connection_id: str,
    owned_gift_id: str,
    *,
    keep_original_details: bool | None = None,
    star_count: int | None = None,
) -> Literal[True]
```

Upgrades a given regular gift to a unique gift. Requires the can_transfer_and_upgrade_gifts business bot right. Additionally requires the can_transfer_stars business bot right if the upgrade is paid. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `owned_gift_id`: Unique identifier of the regular gift that should be upgraded to a unique one
- `keep_original_details`: Optional. Pass True to keep the original gift text, sender and receiver in the upgraded gift
- `star_count`: Optional. The amount of Telegram Stars that will be paid for the upgrade from the business account balance. If gift.prepaid_upgrade_star_count > 0, then pass 0; otherwise, the can_transfer_stars business bot right is required and gift.upgrade_star_count must be passed.

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# OwnedGiftRegular.owned_gift_id, from get_business_account_gifts, of a gift with can_be_upgraded
# set; needs the can_transfer_and_upgrade_gifts business bot right
owned_gift_id = "2817"
# prepaid (prepaid_upgrade_star_count > 0): star_count=0; otherwise gift.upgrade_star_count, paid
# from the account's balance, which also needs the can_transfer_stars right
# keep_original_details: the upgraded gift keeps the original text, sender and receiver
bot.upgrade_gift(connection_id, owned_gift_id, keep_original_details=True, star_count=0)
```

[Bot API docs](https://core.telegram.org/bots/api#upgradegift)

### `transfer_gift` { #transfer_gift }

Bot API method transferGift; awaited on AsyncBot.

```python
bot.transfer_gift(
    business_connection_id: str,
    owned_gift_id: str,
    new_owner_chat_id: int,
    *,
    star_count: int | None = None,
) -> Literal[True]
```

Transfers an owned unique gift to another user. Requires the can_transfer_and_upgrade_gifts business bot right. Requires the can_transfer_stars business bot right if the transfer is paid. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `owned_gift_id`: Unique identifier of the unique gift that should be transferred
- `new_owner_chat_id`: Unique identifier of the chat which will own the gift. The chat must have been active in the last 24 hours.
- `star_count`: Optional. The amount of Telegram Stars that will be paid for the transfer from the business account balance. If positive, then the can_transfer_stars business bot right is required.

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# OwnedGiftUnique.owned_gift_id, from get_business_account_gifts, of a gift with can_be_transferred
# set; needs the can_transfer_and_upgrade_gifts business bot right
owned_gift_id = "2818"
new_owner = 123456789  # Chat.id of the new owner, a chat active in the last 24 hours
# star_count: the gift's transfer_star_count, paid from the account's balance, which needs the
# can_transfer_stars right
bot.transfer_gift(connection_id, owned_gift_id, new_owner, star_count=25)
```

[Bot API docs](https://core.telegram.org/bots/api#transfergift)

### `delete_business_account_gift` { #delete_business_account_gift }

Bot API method deleteBusinessAccountGift; awaited on AsyncBot.

```python
bot.delete_business_account_gift(business_connection_id: str, owned_gift_id: str) -> Literal[True]
```

Deletes a regular gift owned by a managed business account without receiving Telegram Stars for it. Requires the can_convert_gifts_to_stars business bot right. The gift can be deleted only if it isn't limited (the field total_count of the Gift is omitted) and wasn't refunded. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `owned_gift_id`: Unique identifier of the regular gift that should be deleted

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# OwnedGiftRegular.owned_gift_id, from get_business_account_gifts: a gift that isn't limited (its
# gift.total_count is omitted) and wasn't refunded; no Stars are received for it (convert_gift_to_stars
# gives them); needs the can_convert_gifts_to_stars business bot right
bot.delete_business_account_gift(connection_id, "2819")
```

[Bot API docs](https://core.telegram.org/bots/api#deletebusinessaccountgift)

### `post_story` { #post_story }

Bot API method postStory; awaited on AsyncBot.

```python
bot.post_story(
    business_connection_id: str,
    content: InputStoryContent,
    active_period: int,
    *,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    areas: Sequence[StoryArea] | None = None,
    post_to_chat_page: bool | None = None,
    protect_content: bool | None = None,
) -> Story
```

Posts a story on behalf of a managed business account. Requires the can_manage_stories business bot right. Returns Story on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `content`: Content of the story
- `active_period`: Period after which the story is moved to the archive, in seconds; must be one of 6 \* 3600, 12 \* 3600, 86400, or 2 \* 86400
- `caption`: Optional. Caption of the story, 0-2048 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the story caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `areas`: Optional. A JSON-serialized list of clickable areas to be shown on the story
- `post_to_chat_page`: Optional. Pass True to keep the story accessible after it expires
- `protect_content`: Optional. Pass True if the content of the story must be protected from forwarding and screenshotting

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# needs the can_manage_stories business bot right; a 1080x1920 photo of at most 10 MB, uploaded
# (a story's photo can't be reused by file_id)
content = InputStoryContentPhoto(photo=InputFile("harvest.jpg"))
position = AreaPosition(
    x_percentage=50,
    y_percentage=85,
    width_percentage=60,
    height_percentage=8,
    rotation_angle=0,
    corner_radius_percentage=4,
)
shop = StoryArea(position=position, type=StoryAreaTypeLink(url="https://shop.example.com/sencha"))
# active_period: 6 * 3600, 12 * 3600, 86400 or 2 * 86400 seconds, then the story is archived
caption = "The new harvest Sencha is here"
story = bot.post_story(connection_id, content, 86400, caption=caption, areas=[shop])
story_id = story.id  # with Story.chat.id, for edit_story, delete_story and repost_story
```

[Bot API docs](https://core.telegram.org/bots/api#poststory)

### `repost_story` { #repost_story }

Bot API method repostStory; awaited on AsyncBot.

```python
bot.repost_story(
    business_connection_id: str,
    from_chat_id: int,
    from_story_id: int,
    active_period: int,
    *,
    post_to_chat_page: bool | None = None,
    protect_content: bool | None = None,
) -> Story
```

Reposts a story on behalf of a business account from another business account. Both business accounts must be managed by the same bot, and the story on the source account must have been posted (or reposted) by the bot. Requires the can_manage_stories business bot right for both business accounts. Returns Story on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `from_chat_id`: Unique identifier of the chat which posted the story that should be reposted
- `from_story_id`: Unique identifier of the story that should be reposted
- `active_period`: Period after which the story is moved to the archive, in seconds; must be one of 6 \* 3600, 12 \* 3600, 86400, or 2 \* 86400
- `post_to_chat_page`: Optional. Pass True to keep the story accessible after it expires
- `protect_content`: Optional. Pass True if the content of the story must be protected from forwarding and screenshotting

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# Story.chat.id and Story.id of a story the bot posted on another business account it manages
# (post_story); needs the can_manage_stories business bot right on both accounts
story = bot.repost_story(connection_id, 123456789, 17, 86400)  # archived after 86400 seconds
story_id = story.id  # with Story.chat.id, for edit_story and delete_story
```

[Bot API docs](https://core.telegram.org/bots/api#repoststory)

### `edit_story` { #edit_story }

Bot API method editStory; awaited on AsyncBot.

```python
bot.edit_story(
    business_connection_id: str,
    story_id: int,
    content: InputStoryContent,
    *,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: Sequence[MessageEntity] | None = None,
    areas: Sequence[StoryArea] | None = None,
) -> Story
```

Edits a story previously posted by the bot on behalf of a managed business account. Requires the can_manage_stories business bot right. Returns Story on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `story_id`: Unique identifier of the story to edit
- `content`: Content of the story
- `caption`: Optional. Caption of the story, 0-2048 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the story caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `areas`: Optional. A JSON-serialized list of clickable areas to be shown on the story

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
story_id = 17  # Story.id of a story the bot posted on the business account (post_story)
# needs the can_manage_stories business bot right; the content is uploaded again, and the caption
# and areas are sent with every edit: left out, they are removed (Client.cpp, StoryManager.cpp)
content = InputStoryContentPhoto(photo=InputFile("harvest-sold-out.jpg"))
position = AreaPosition(
    x_percentage=50,
    y_percentage=85,
    width_percentage=60,
    height_percentage=8,
    rotation_angle=0,
    corner_radius_percentage=4,
)
shop = StoryArea(position=position, type=StoryAreaTypeLink(url="https://shop.example.com/sencha"))
caption = "The new harvest Sencha: sold out, back in May"
bot.edit_story(connection_id, story_id, content, caption=caption, areas=[shop])
```

[Bot API docs](https://core.telegram.org/bots/api#editstory)

### `delete_story` { #delete_story }

Bot API method deleteStory; awaited on AsyncBot.

```python
bot.delete_story(business_connection_id: str, story_id: int) -> Literal[True]
```

Deletes a story previously posted by the bot on behalf of a managed business account. Requires the can_manage_stories business bot right. Returns True on success.

Parameters:

- `business_connection_id`: Unique identifier of the business connection
- `story_id`: Unique identifier of the story to delete

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
# Story.id of a story the bot posted on the business account (post_story); needs the
# can_manage_stories business bot right
bot.delete_story(connection_id, 17)
```

[Bot API docs](https://core.telegram.org/bots/api#deletestory)

### `answer_web_app_query` { #answer_web_app_query }

Bot API method answerWebAppQuery; awaited on AsyncBot.

```python
bot.answer_web_app_query(web_app_query_id: str, result: InlineQueryResult) -> SentWebAppMessage
```

Use this method to set the result of an interaction with a Web App and send a corresponding message on behalf of the user to the chat from which the query originated. On success, a SentWebAppMessage object is returned.

Parameters:

- `web_app_query_id`: Unique identifier for the query to be answered
- `result`: A JSON-serialized object describing the message to be sent

Example:

```python
# query_id of the init data of a Mini App opened from an InlineKeyboardButton.web_app button (see
# Initializing Mini Apps); the Mini App sends it to the bot's server, no update brings it; the
# message is sent on behalf of the user to the chat the query came from
query_id = "AAHdF6IQAAAAAN0XohDhrOrc"
card = InputTextMessageContent(message_text="I ordered Sencha, 100 g")
article = InlineQueryResultArticle(id="order-1042", title="Order #1042", input_message_content=card)
bot.answer_web_app_query(query_id, article)
```

[Bot API docs](https://core.telegram.org/bots/api#answerwebappquery)

### `save_prepared_inline_message` { #save_prepared_inline_message }

Bot API method savePreparedInlineMessage; awaited on AsyncBot.

```python
bot.save_prepared_inline_message(
    user_id: int,
    result: InlineQueryResult,
    *,
    allow_user_chats: bool | None = None,
    allow_bot_chats: bool | None = None,
    allow_group_chats: bool | None = None,
    allow_channel_chats: bool | None = None,
) -> PreparedInlineMessage
```

Stores a message that can be sent by a user of a Mini App. Returns a PreparedInlineMessage object.

Parameters:

- `user_id`: Unique identifier of the target user that can use the prepared message
- `result`: A JSON-serialized object describing the message to be sent
- `allow_user_chats`: Optional. Pass True if the message can be sent to private chats with users
- `allow_bot_chats`: Optional. Pass True if the message can be sent to private chats with bots
- `allow_group_chats`: Optional. Pass True if the message can be sent to group and supergroup chats
- `allow_channel_chats`: Optional. Pass True if the message can be sent to channel chats

Example:

```python
card = InputTextMessageContent(message_text="I brewed Sencha with @teaclub_bot. Try it!")
article = InlineQueryResultArticle(id="share-sencha", title="Share Sencha", input_message_content=card)
# User.id of the Mini App's user; it may be sent to private chats with users and to groups
prepared = bot.save_prepared_inline_message(
    987654321, article, allow_user_chats=True, allow_group_chats=True
)
# for the Mini App: its user can send the message until prepared.expiration_date
prepared_message_id = prepared.id
```

[Bot API docs](https://core.telegram.org/bots/api#savepreparedinlinemessage)

### `save_prepared_keyboard_button` { #save_prepared_keyboard_button }

Bot API method savePreparedKeyboardButton; awaited on AsyncBot.

```python
bot.save_prepared_keyboard_button(user_id: int, button: KeyboardButton) -> PreparedKeyboardButton
```

Stores a keyboard button that can be used by a user within a Mini App. Returns a PreparedKeyboardButton object.

Parameters:

- `user_id`: Unique identifier of the target user that can use the button
- `button`: A JSON-serialized object describing the button to be saved. The button must be of the type request_users, request_chat, or request_managed_bot.

Example:

```python
# up to 3 users who are not bots, with their first and last names
friends = KeyboardButtonRequestUsers(request_id=1, user_is_bot=False, max_quantity=3, request_name=True)
# a request_users, request_chat or request_managed_bot button only
button = KeyboardButton(text="Invite friends", request_users=friends)
prepared = bot.save_prepared_keyboard_button(987654321, button)  # User.id of the Mini App's user
prepared_button_id = prepared.id  # for the Mini App: the button its user can use
```

[Bot API docs](https://core.telegram.org/bots/api#savepreparedkeyboardbutton)

### `edit_message_text` { #edit_message_text }

Bot API method editMessageText; awaited on AsyncBot.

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

Use this method to edit text, rich and game messages. On success, if the edited message is not an inline message, the edited Message is returned; otherwise, True is returned. Note that business messages that were not sent by the bot and do not contain an inline keyboard can only be edited within 48 hours from the time they were sent.

Parameters:

- `text`: Optional. New text of the message, 1-4096 characters after entity parsing; required if rich_message isn't specified
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message to edit.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.
- `parse_mode`: Optional. Mode for parsing entities in the message text. See formatting options for more details.
- `entities`: Optional. A JSON-serialized list of special entities that appear in message text, which can be specified instead of parse_mode
- `link_preview_options`: Optional. Link preview generation options for the message
- `rich_message`: Optional. New rich content of the message; required if text isn't specified. Direct upload of new files and explicit upload of files by a URL aren't supported when an inline message is edited.
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
sent = bot.send_message(123456789, "Processing your order...")
# a message the bot sent: by chat_id and message_id, and the edited Message is returned; a message
# sent via the bot in inline mode: by inline_message_id=CallbackQuery.inline_message_id, True returned
bot.edit_message_text("Order <b>#1042</b> confirmed", 123456789, sent.message_id, parse_mode="HTML")
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagetext)

### `edit_message_caption` { #edit_message_caption }

Bot API method editMessageCaption; awaited on AsyncBot.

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

Use this method to edit captions of messages. On success, if the edited message is not an inline message, the edited Message is returned; otherwise, True is returned. Note that business messages that were not sent by the bot and do not contain an inline keyboard can only be edited within 48 hours from the time they were sent.

Parameters:

- `caption`: Optional. New caption of the message, 0-1024 characters after entities parsing
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message to edit.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.
- `parse_mode`: Optional. Mode for parsing entities in the message caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media. Supported only for animation, live photo, paid media, photo, video and widget messages.
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
sent = bot.send_photo(123456789, InputFile("sencha.jpg"), caption="Sencha, 100 g: 12 EUR")
# a message the bot sent: by chat_id and message_id (inline_message_id= for an inline message)
bot.edit_message_caption("Sencha: <s>12</s> 9 EUR", 123456789, sent.message_id, parse_mode="HTML")
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagecaption)

### `edit_message_media` { #edit_message_media }

Bot API method editMessageMedia; awaited on AsyncBot.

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

Use this method to edit animation, audio, document, live photo, photo, or video messages, or to replace a text or a rich message with media. If a message is part of a message album, then it can be edited only to an audio for audio albums, only to a document for document albums and to a photo, a live photo, or a video otherwise. When an inline message is edited, a new file can't be uploaded; use a previously uploaded file via its file_id or specify a URL. On success, if the edited message is not an inline message, the edited Message is returned; otherwise, True is returned. Note that business messages that were not sent by the bot and do not contain an inline keyboard can only be edited within 48 hours from the time they were sent.

Parameters:

- `media`: A JSON-serialized object for the new media content of the message
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message to edit.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.
- `reply_markup`: Optional. A JSON-serialized object for a new inline keyboard

Example:

```python
sent = bot.send_message(123456789, "Drawing the chart...")
# a text message can be replaced with media; a message the bot sent: by chat_id and message_id
chart = InputMediaPhoto(media=InputFile("chart.png"), caption="Sales in May")
bot.edit_message_media(chart, 123456789, sent.message_id)
# a message sent via the bot in inline mode: by inline_message_id, True returned; no new upload
# there, a file_id or a URL instead
inline_id = "BAAAAMs4AQC1bGFdWl9fXw"  # CallbackQuery.inline_message_id, from a button under it
bot.edit_message_media(InputMediaPhoto(media="AgACAgIAAxkBAAIBOWZ"), inline_message_id=inline_id)
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagemedia)

### `edit_message_live_location` { #edit_message_live_location }

Bot API method editMessageLiveLocation; awaited on AsyncBot.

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

Use this method to edit live location messages. A location can be edited until its live_period expires or editing is explicitly disabled by a call to stopMessageLiveLocation. On success, if the edited message is not an inline message, the edited Message is returned; otherwise, True is returned.

Parameters:

- `latitude`: Latitude of new location
- `longitude`: Longitude of new location
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message to edit.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.
- `live_period`: Optional. New period in seconds during which the location can be updated, starting from the message send date. If 0x7FFFFFFF is specified, then the location can be updated forever. Otherwise, the new value must not exceed the current live_period by more than a day, and the live location expiration date must remain within the next 90 days. If not specified, then live_period remains unchanged.
- `horizontal_accuracy`: Optional. The radius of uncertainty for the location, measured in meters; 0-1500
- `heading`: Optional. Direction in which the user is moving, in degrees. Must be between 1 and 360 if specified.
- `proximity_alert_radius`: Optional. The maximum distance for proximity alerts about approaching another chat member, in meters. Must be between 1 and 100000 if specified.
- `reply_markup`: Optional. A JSON-serialized object for a new inline keyboard

Example:

```python
sent = bot.send_location(123456789, 52.5163, 13.3777, live_period=3600)  # the courier, for an hour
# a message the bot sent: by chat_id and message_id; editable until live_period ends or it is stopped
bot.edit_message_live_location(52.5170, 13.3889, 123456789, sent.message_id, horizontal_accuracy=20)
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagelivelocation)

### `stop_message_live_location` { #stop_message_live_location }

Bot API method stopMessageLiveLocation; awaited on AsyncBot.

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

Use this method to stop updating a live location message before live_period expires. On success, if the message is not an inline message, the edited Message is returned; otherwise, True is returned.

Parameters:

- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message with live location to stop.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.
- `reply_markup`: Optional. A JSON-serialized object for a new inline keyboard

Example:

```python
sent = bot.send_location(123456789, 52.5163, 13.3777, live_period=3600)  # the courier, for an hour
# delivered before live_period ends: the location can't be edited any more; a message the bot
# sent: by chat_id and message_id
bot.stop_message_live_location(123456789, sent.message_id)
bot.send_message(123456789, "Your order has been delivered")
```

[Bot API docs](https://core.telegram.org/bots/api#stopmessagelivelocation)

### `edit_message_checklist` { #edit_message_checklist }

Bot API method editMessageChecklist; awaited on AsyncBot.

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

Use this method to edit a checklist on behalf of a connected business account. On success, the edited Message is returned.

Parameters:

- `business_connection_id`: Unique identifier of the business connection on behalf of which the message to be edited was sent
- `chat_id`: Unique identifier for the target chat or username of the target bot in the format @username
- `message_id`: Unique identifier for the target message
- `checklist`: A JSON-serialized object for the new checklist
- `reply_markup`: Optional. A JSON-serialized object for the new inline keyboard for the message

Example:

```python
connection_id = "Bf8sAAAAAgABCDEF"  # BusinessConnection.id, from an on_business_connection handler
pack = InputChecklistTask(id=1, text="Pack 200 g of Sencha")
hand_over = InputChecklistTask(id=2, text="Hand over to the courier")
checklist = InputChecklist(title="Order #1042", tasks=[pack, hand_over])
sent = bot.send_checklist(connection_id, 123456789, checklist)
# the new checklist: every task to keep, an added one with an id unused in the checklist
track = InputChecklistTask(id=3, text="Send the tracking number")
checklist = InputChecklist(title="Order #1042", tasks=[pack, hand_over, track])
bot.edit_message_checklist(connection_id, 123456789, sent.message_id, checklist)
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagechecklist)

### `edit_message_widget_data` { #edit_message_widget_data }

Bot API method editMessageWidgetData; awaited on AsyncBot.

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

Use this method to edit data of a widget in a message sent by the bot or via the bot (for inline bots). Public data of a shared widget can be changed at most once per second. On success, True is returned.

Parameters:

- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target supergroup in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message with the widget.
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.
- `public_data`: Optional. New public data of the widget, 0-1024 bytes; pass an empty string to remove the public data. If omitted, then the public data isn't changed.
- `chat_data`: Optional. New data of the widget, which is specific to the message, 0-1024 bytes; pass an empty string to remove the data. If omitted, then the data isn't changed.

Example:

```python
card = "<div style='padding:12px;font-family:sans-serif'><b>Sencha</b>: steep 1</div>"
sent = bot.send_widget(123456789, card, height=120, chat_data="steep:1")
# a message the bot sent: by chat_id and message_id; chat_data belongs to this message, 0-1024 bytes
bot.edit_message_widget_data(123456789, sent.message_id, chat_data="steep:2")
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagewidgetdata)

### `edit_shared_widget_data` { #edit_shared_widget_data }

Bot API method editSharedWidgetData; awaited on AsyncBot.

```python
bot.edit_shared_widget_data(widget_id: str, public_data: str, *, cache_time: int | None = None) -> Literal[True]
```

Use this method to edit public data of a shared widget created by the bot. A shared widget can be edited at most once per second. On success, True is returned.

Parameters:

- `widget_id`: Unique identifier of the shared widget
- `public_data`: New public data of the widget, 0-1024 bytes; pass an empty string to remove the public data
- `cache_time`: Optional. The maximum amount of time in seconds that the public data of the widget may be cached client-side; 5-3600. If omitted, then the current value is kept, which is 30 by default.

Example:

```python
# Message.widget.id of a widget the bot sent with send_widget(..., is_shared=True), kept by the bot
widget_id = "5432109876543210987"
# the same public data in every message with the widget, 0-1024 bytes; at most one edit per second
bot.edit_shared_widget_data(widget_id, '{"in_stock": 12}', cache_time=60)  # cached for up to 60 s
```

[Bot API docs](https://core.telegram.org/bots/api#editsharedwidgetdata)

### `edit_message_reply_markup` { #edit_message_reply_markup }

Bot API method editMessageReplyMarkup; awaited on AsyncBot.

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

Use this method to edit only the reply markup of messages. On success, if the edited message is not an inline message, the edited Message is returned; otherwise, True is returned. Note that business messages that were not sent by the bot and do not contain an inline keyboard can only be edited within 48 hours from the time they were sent.

Parameters:

- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the message to edit.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.

Example:

```python
from tgforge.utils import keyboards

vote = keyboards.inline_keyboard([keyboards.button("Vote for Sencha", data="vote:sencha")])
sent = bot.send_message(-1001234567890, "Tea of the month?", reply_markup=vote)
# voting closed: only the keyboard changes; a message the bot sent: by chat_id and message_id
results = keyboards.inline_keyboard([keyboards.button("Results", url="https://shop.example.com/vote")])
bot.edit_message_reply_markup(results, -1001234567890, sent.message_id)
```

[Bot API docs](https://core.telegram.org/bots/api#editmessagereplymarkup)

### `stop_poll` { #stop_poll }

Bot API method stopPoll; awaited on AsyncBot.

```python
bot.stop_poll(
    chat_id: int | str,
    message_id: int,
    *,
    business_connection_id: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Poll
```

Use this method to stop a poll which was sent by the bot. On success, the stopped Poll is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `message_id`: Identifier of the original message with the poll
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message to be edited was sent
- `reply_markup`: Optional. A JSON-serialized object for a new message inline keyboard

Example:

```python
teas = [InputPollOption(text="Sencha"), InputPollOption(text="Assam")]
sent = bot.send_poll(-1001234567890, "Which tea should we stock next?", teas)
poll = bot.stop_poll(-1001234567890, sent.message_id)  # returns the stopped Poll
counts = ", ".join(f"{option.text}: {option.voter_count}" for option in poll.options)
bot.send_message(-1001234567890, f"Voting closed. {counts}")
```

[Bot API docs](https://core.telegram.org/bots/api#stoppoll)

### `edit_ephemeral_message_text` { #edit_ephemeral_message_text }

Bot API method editEphemeralMessageText; awaited on AsyncBot.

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

Use this method to edit an ephemeral text or rich message. Note that it is not guaranteed that the user will receive the message edit event, especially if they are offline. On success, True is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `receiver_user_id`: Identifier of the user who received the message
- `ephemeral_message_id`: Identifier of the ephemeral message to edit
- `text`: Optional. New text of the message, 1-4096 characters after entity parsing; required if rich_message isn't specified
- `parse_mode`: Optional. Mode for parsing entities in the message text. See formatting options for more details.
- `entities`: Optional. A JSON-serialized list of special entities that appear in message text, which can be specified instead of parse_mode
- `rich_message`: Optional. New rich content of the message; required if text isn't specified
- `link_preview_options`: Optional. Link preview generation options for the message
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
# Message.ephemeral_message_id of the message the bot sent to user 987654321 only
# (send_message with ephemeral_message_parameters)
ephemeral_id = 17
text = "Your order <b>#1042</b> ships today"
# the edit may not reach the user, especially while they are offline
bot.edit_ephemeral_message_text(-1001234567890, 987654321, ephemeral_id, text, parse_mode="HTML")
```

[Bot API docs](https://core.telegram.org/bots/api#editephemeralmessagetext)

### `edit_ephemeral_message_media` { #edit_ephemeral_message_media }

Bot API method editEphemeralMessageMedia; awaited on AsyncBot.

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

Use this method to edit the media of an ephemeral message. Note that it is not guaranteed that the user will receive the message edit event, especially if they are offline. On success, True is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `receiver_user_id`: Identifier of the user who received the message
- `ephemeral_message_id`: Identifier of the ephemeral message to edit
- `media`: A JSON-serialized object for the new media content of the message
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
ephemeral_id = 17  # Message.ephemeral_message_id of the message the bot sent to user 987654321 only
receipt = InputMediaPhoto(media=InputFile("receipt.jpg"), caption="Your receipt for order #1042")
bot.edit_ephemeral_message_media(-1001234567890, 987654321, ephemeral_id, receipt)
```

[Bot API docs](https://core.telegram.org/bots/api#editephemeralmessagemedia)

### `edit_ephemeral_message_caption` { #edit_ephemeral_message_caption }

Bot API method editEphemeralMessageCaption; awaited on AsyncBot.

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

Use this method to edit the caption of an ephemeral message. Note that it is not guaranteed that the user will receive the message edit event, especially if they are offline. On success, True is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `receiver_user_id`: Identifier of the user who received the message
- `ephemeral_message_id`: Identifier of the ephemeral message to edit
- `caption`: Optional. New caption of the message, 0-1024 characters after entities parsing
- `parse_mode`: Optional. Mode for parsing entities in the message caption. See formatting options for more details.
- `caption_entities`: Optional. A JSON-serialized list of special entities that appear in the caption, which can be specified instead of parse_mode
- `show_caption_above_media`: Optional. Pass True if the caption must be shown above the message media. Supported only for animation, live photo, photo and video messages.
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
ephemeral_id = 17  # Message.ephemeral_message_id of the photo the bot sent to user 987654321 only
caption = "Order #1042: paid, thank you!"  # 0-1024 characters
bot.edit_ephemeral_message_caption(-1001234567890, 987654321, ephemeral_id, caption)
```

[Bot API docs](https://core.telegram.org/bots/api#editephemeralmessagecaption)

### `edit_ephemeral_message_reply_markup` { #edit_ephemeral_message_reply_markup }

Bot API method editEphemeralMessageReplyMarkup; awaited on AsyncBot.

```python
bot.edit_ephemeral_message_reply_markup(
    chat_id: int | str,
    receiver_user_id: int,
    ephemeral_message_id: int,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Literal[True]
```

Use this method to edit only the reply markup of an ephemeral message. Note that it is not guaranteed that the user will receive the message edit event, especially if they are offline. On success, True is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `receiver_user_id`: Identifier of the user who received the message
- `ephemeral_message_id`: Identifier of the ephemeral message to edit
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard

Example:

```python
from tgforge.utils import keyboards

# in an on_callback_query handler, for a button under an ephemeral message: such a message is
# edited by the edit_ephemeral_message_* methods
ephemeral_id = 17  # callback_query.message's ephemeral_message_id
chosen = keyboards.inline_keyboard([keyboards.button("Sencha ✓", data="tea:sencha")])
user_id = callback_query.from_user.id  # the user who pressed the button: the message's receiver
bot.edit_ephemeral_message_reply_markup(-1001234567890, user_id, ephemeral_id, chosen)
```

[Bot API docs](https://core.telegram.org/bots/api#editephemeralmessagereplymarkup)

### `approve_suggested_post` { #approve_suggested_post }

Bot API method approveSuggestedPost; awaited on AsyncBot.

```python
bot.approve_suggested_post(chat_id: int, message_id: int, *, send_date: int | None = None) -> Literal[True]
```

Use this method to approve a suggested post in a direct messages chat. The bot must have the 'can_post_messages' administrator right in the corresponding channel chat. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target direct messages chat
- `message_id`: Identifier of a suggested post message to approve
- `send_date`: Optional. Point in time (Unix timestamp) when the post is expected to be published; omit if the date has already been specified when the suggested post was created. If specified, then the date must not be more than 2678400 seconds (30 days) in the future.

Example:

```python
import time

# in an on_message handler of the channel's direct messages chat, for a suggested post
# (message.suggested_post_info); the bot needs the can_post_messages right in the channel
tomorrow = int(time.time()) + 86400  # at most 30 days ahead; omit it if the post already has a date
bot.approve_suggested_post(message.chat.id, message.message_id, send_date=tomorrow)
```

[Bot API docs](https://core.telegram.org/bots/api#approvesuggestedpost)

### `decline_suggested_post` { #decline_suggested_post }

Bot API method declineSuggestedPost; awaited on AsyncBot.

```python
bot.decline_suggested_post(chat_id: int, message_id: int, *, comment: str | None = None) -> Literal[True]
```

Use this method to decline a suggested post in a direct messages chat. The bot must have the 'can_manage_direct_messages' administrator right in the corresponding channel chat. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target direct messages chat
- `message_id`: Identifier of a suggested post message to decline
- `comment`: Optional. Comment for the creator of the suggested post; 0-128 characters

Example:

```python
# in an on_message handler of the channel's direct messages chat, for a suggested post
# (message.suggested_post_info); the bot needs the can_manage_direct_messages right in the channel
reason = "We only publish posts about tea"  # 0-128 characters, shown to the post's creator
bot.decline_suggested_post(message.chat.id, message.message_id, comment=reason)
```

[Bot API docs](https://core.telegram.org/bots/api#declinesuggestedpost)

### `delete_message` { #delete_message }

Bot API method deleteMessage; awaited on AsyncBot.

```python
bot.delete_message(chat_id: int | str, message_id: int) -> Literal[True]
```

Use this method to delete a message, including service messages, with the following limitations:

- A message can only be deleted if it was sent less than 48 hours ago.
- Service messages about a supergroup, channel, or forum topic creation can't be deleted.
- A dice message in a private chat can only be deleted if it was sent more than 24 hours ago.
- Bots can delete outgoing messages in private chats, groups, and supergroups.
- Bots can delete incoming messages in private chats.
- Bots granted can_post_messages permissions can delete outgoing messages in channels.
- If the bot is an administrator of a group, it can delete any message there.
- If the bot has the can_delete_messages administrator right in a supergroup or a channel, it can delete any message there.
- If the bot has the can_manage_direct_messages administrator right in a channel, it can delete any message in the corresponding direct messages chat.

Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `message_id`: Identifier of the message to delete

Example:

```python
sent = bot.send_message(123456789, "Uploading...")
bot.delete_message(123456789, sent.message_id)
```

[Bot API docs](https://core.telegram.org/bots/api#deletemessage)

### `delete_messages` { #delete_messages }

Bot API method deleteMessages; awaited on AsyncBot.

```python
bot.delete_messages(chat_id: int | str, message_ids: Sequence[int]) -> Literal[True]
```

Use this method to delete multiple messages simultaneously. If some of the specified messages can't be found, they are skipped. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `message_ids`: A JSON-serialized list of 1-100 identifiers of messages to delete. See deleteMessage for limitations on which messages can be deleted.

Example:

```python
steps = [bot.send_message(123456789, f"Step {step} of 3...") for step in (1, 2, 3)]
# 1-100 ids; the limits of delete_message apply to each; ids that can't be found are skipped
bot.delete_messages(123456789, [sent.message_id for sent in steps])
bot.send_message(123456789, "Done!")
```

[Bot API docs](https://core.telegram.org/bots/api#deletemessages)

### `delete_ephemeral_message` { #delete_ephemeral_message }

Bot API method deleteEphemeralMessage; awaited on AsyncBot.

```python
bot.delete_ephemeral_message(chat_id: int | str, receiver_user_id: int, ephemeral_message_id: int) -> Literal[True]
```

Use this method to delete an ephemeral message. Note that it is not guaranteed that the user will receive the message deletion event, especially if they are offline. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `receiver_user_id`: Identifier of the user who received the message
- `ephemeral_message_id`: Identifier of the ephemeral message to delete

Example:

```python
ephemeral_id = 17  # Message.ephemeral_message_id of the hint the bot sent to user 987654321 only
# the deletion may not reach the user, especially while they are offline
bot.delete_ephemeral_message(-1001234567890, 987654321, ephemeral_id)
```

[Bot API docs](https://core.telegram.org/bots/api#deleteephemeralmessage)

### `delete_message_reaction` { #delete_message_reaction }

Bot API method deleteMessageReaction; awaited on AsyncBot.

```python
bot.delete_message_reaction(
    chat_id: int | str,
    message_id: int,
    user_id: int | None = None,
    *,
    actor_chat_id: int | None = None,
) -> Literal[True]
```

Use this method to remove a reaction from a message in a group or a supergroup chat. The bot must have the 'can_delete_messages' administrator right in the chat. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `message_id`: Identifier of the target message
- `user_id`: Optional. Identifier of the user whose reaction will be removed, if the reaction was added by a user
- `actor_chat_id`: Optional. Identifier of the chat whose reaction will be removed, if the reaction was added by a chat

Example:

```python
# from an on_message_reaction handler: MessageReactionUpdated.message_id and .user.id, or, for a
# reaction on behalf of a chat, .actor_chat.id; the bot needs the can_delete_messages right
bot.delete_message_reaction(-1001234567890, 42, 987654321)
bot.delete_message_reaction(-1001234567890, 43, actor_chat_id=-1009876543210)
```

[Bot API docs](https://core.telegram.org/bots/api#deletemessagereaction)

### `delete_all_message_reactions` { #delete_all_message_reactions }

Bot API method deleteAllMessageReactions; awaited on AsyncBot.

```python
bot.delete_all_message_reactions(
    chat_id: int | str,
    user_id: int | None = None,
    *,
    actor_chat_id: int | None = None,
) -> Literal[True]
```

Use this method to remove up to 10000 recent reactions in a group or a supergroup chat added by a given user or chat. The bot must have the 'can_delete_messages' administrator right in the chat. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target supergroup in the format @username
- `user_id`: Optional. Identifier of the user whose reactions will be removed, if the reactions were added by a user
- `actor_chat_id`: Optional. Identifier of the chat whose reactions will be removed, if the reactions were added by a chat

Example:

```python
# a spammer's user id: up to 10000 recent reactions they added in the group are removed;
# the bot needs the can_delete_messages right (and can_restrict_members for the ban)
bot.ban_chat_member(-1001234567890, 987654321)
bot.delete_all_message_reactions(-1001234567890, 987654321)
```

[Bot API docs](https://core.telegram.org/bots/api#deleteallmessagereactions)

### `send_sticker` { #send_sticker }

Bot API method sendSticker; awaited on AsyncBot.

```python
bot.send_sticker(
    chat_id: int | str | None,
    sticker: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    emoji: str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

Use this method to send static .WEBP, animated .TGS, or video .WEBM stickers. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `sticker`: Sticker to send. Pass a file_id as String to send a file that exists on the Telegram servers (recommended), pass an HTTP URL as a String for Telegram to get a .WEBP sticker from the Internet, or upload a new .WEBP, .TGS, or .WEBM sticker using multipart/form-data. More information on Sending Files ». Video and animated stickers can't be sent via an HTTP URL.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `emoji`: Optional. Emoji associated with the sticker; only for just uploaded stickers
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
# a new .WEBP upload (.TGS and .WEBM upload too); emoji is taken for a just uploaded sticker only
bot.send_sticker(message.chat.id, InputFile("teapot.webp"), emoji="🍵")
# Message.sticker.file_id of a sticker sent before: reused without an upload (a custom emoji
# sticker can't be sent as a message)
bot.send_sticker(message.chat.id, "CAACAgIAAxkBAAIBe2ZpR1sAAX0rQb8vJx1n5mZbI2cAAk0FAAJkF0lL")
```

[Bot API docs](https://core.telegram.org/bots/api#sendsticker)

### `get_sticker_set` { #get_sticker_set }

Bot API method getStickerSet; awaited on AsyncBot.

```python
bot.get_sticker_set(name: str) -> StickerSet
```

Use this method to get a sticker set. On success, a StickerSet object is returned.

Parameters:

- `name`: Name of the sticker set

Example:

```python
# StickerSet.name, as in Sticker.set_name of a received sticker
sticker_set = bot.get_sticker_set("tea_by_teaclub_bot")
if sticker_set.stickers:
    bot.send_sticker(message.chat.id, sticker_set.stickers[0].file_id)
link = f"https://t.me/addstickers/{sticker_set.name}"
bot.reply_to(message, f"{sticker_set.title}: {len(sticker_set.stickers)} stickers, {link}")
```

[Bot API docs](https://core.telegram.org/bots/api#getstickerset)

### `get_custom_emoji_stickers` { #get_custom_emoji_stickers }

Bot API method getCustomEmojiStickers; awaited on AsyncBot.

```python
bot.get_custom_emoji_stickers(custom_emoji_ids: list[str]) -> list[Sticker]
```

Use this method to get information about custom emoji stickers by their identifiers. Returns an Array of Sticker objects.

Parameters:

- `custom_emoji_ids`: A JSON-serialized list of custom emoji identifiers. At most 200 custom emoji identifiers can be specified.

Example:

```python
# MessageEntity.custom_emoji_id of the "custom_emoji" entities of a message: digit strings, at
# most 200 ids
ids = ["5368324170671202286", "5370856741086960948"]
stickers = bot.get_custom_emoji_stickers(ids)
sets = sorted({sticker.set_name for sticker in stickers if sticker.set_name})
bot.reply_to(message, "These emoji come from: " + (", ".join(sets) or "no sticker set"))
```

[Bot API docs](https://core.telegram.org/bots/api#getcustomemojistickers)

### `upload_sticker_file` { #upload_sticker_file }

Bot API method uploadStickerFile; awaited on AsyncBot.

```python
bot.upload_sticker_file(user_id: int, sticker: InputFile, sticker_format: UploadStickerFileStickerFormat) -> File
```

Use this method to upload a file with a sticker for later use in the createNewStickerSet, addStickerToSet, or replaceStickerInSet methods (the file can be used multiple times). Returns the uploaded File on success.

Parameters:

- `user_id`: User identifier of sticker file owner
- `sticker`: A file with the sticker in .WEBP, .PNG, .TGS, or .WEBM format. See <https://core.telegram.org/stickers> for technical requirements. More information on Sending Files »
- `sticker_format`: Format of the sticker, must be one of “static”, “animated”, “video”

Example:

```python
# User.id of the sticker file's owner, e.g. message.from_user.id
owner = 987654321
# "static" for a .WEBP or .PNG file, "animated" for .TGS, "video" for .WEBM; the uploaded file
# can be used several times
file = bot.upload_sticker_file(owner, InputFile("sencha.png"), "static")
sencha = InputSticker(sticker=file.file_id, format="static", emoji_list=["🍵"])
# StickerSet.name of a set the bot created for the owner
bot.add_sticker_to_set(owner, "tea_by_teaclub_bot", sencha)
```

[Bot API docs](https://core.telegram.org/bots/api#uploadstickerfile)

### `create_new_sticker_set` { #create_new_sticker_set }

Bot API method createNewStickerSet; awaited on AsyncBot.

```python
bot.create_new_sticker_set(
    user_id: int,
    name: str,
    title: str,
    stickers: Sequence[InputSticker],
    *,
    sticker_type: CreateNewStickerSetStickerType | None = None,
    needs_repainting: bool | None = None,
) -> Literal[True]
```

Use this method to create a new sticker set owned by a user. The bot will be able to edit the sticker set thus created. Returns True on success.

Parameters:

- `user_id`: User identifier of created sticker set owner
- `name`: Short name of sticker set, to be used in t.me/addstickers/ URLs (e.g., animals). Can contain only English letters, digits and underscores. Must begin with a letter, can't contain consecutive underscores and must end in "\_by\_&lt;bot_username>". &lt;bot_username> is case insensitive. 1-64 characters.
- `title`: Sticker set title, 1-64 characters
- `stickers`: A JSON-serialized list of 1-50 initial stickers to be added to the sticker set
- `sticker_type`: Optional. Type of stickers in the set, pass “regular”, “mask”, or “custom_emoji”. By default, a regular sticker set is created.
- `needs_repainting`: Optional. Pass True if stickers in the sticker set must be repainted to the color of text when used in messages, the accent color if used as emoji status, white on chat photos, or another appropriate color based on context; for custom emoji sticker sets only

Example:

```python
# English letters, digits and underscores, 1-64 characters, ending in "_by_" and the bot's
# username (get_me's User.username)
name = "tea_by_teaclub_bot"
# File.file_id that upload_sticker_file returned for a .PNG
uploaded = "BQACAgIAAxkBAAIBX2ZpR0QAAcT1pX4Z7rJmQ3bW8yUAAjxJAAJkF0lL"
stickers = [
    # uploaded with the call; 1-20 emoji, 0-20 keywords of up to 64 characters in all
    InputSticker(
        sticker=InputFile("sencha.png"),
        format="static",
        emoji_list=["🍵", "🌿"],
        keywords=["sencha", "green tea"],
    ),
    InputSticker(sticker=uploaded, format="static", emoji_list=["☕"]),
]
# owned by the user (User.id, e.g. message.from_user.id), editable by the bot; 1-50 stickers,
# a title of 1-64 characters
bot.create_new_sticker_set(987654321, name, "Tea Club", stickers)
bot.send_message(987654321, f"Your sticker set: https://t.me/addstickers/{name}")
```

[Bot API docs](https://core.telegram.org/bots/api#createnewstickerset)

### `add_sticker_to_set` { #add_sticker_to_set }

Bot API method addStickerToSet; awaited on AsyncBot.

```python
bot.add_sticker_to_set(user_id: int, name: str, sticker: InputSticker) -> Literal[True]
```

Use this method to add a new sticker to a set created by the bot. Emoji sticker sets can have up to 200 stickers. Other sticker sets can have up to 120 stickers. Returns True on success.

Parameters:

- `user_id`: User identifier of sticker set owner
- `name`: Sticker set name
- `sticker`: A JSON-serialized object with information about the added sticker. If exactly the same sticker had already been added to the set, then the set isn't changed.

Example:

```python
# a custom emoji set holds up to 200 stickers, any other set up to 120; adding exactly the same
# sticker again leaves the set unchanged
oolong = InputSticker(sticker=InputFile("oolong.png"), format="static", emoji_list=["🍵"])
# User.id of the set's owner and StickerSet.name of a set the bot created
bot.add_sticker_to_set(987654321, "tea_by_teaclub_bot", oolong)
```

[Bot API docs](https://core.telegram.org/bots/api#addstickertoset)

### `set_sticker_position_in_set` { #set_sticker_position_in_set }

Bot API method setStickerPositionInSet; awaited on AsyncBot.

```python
bot.set_sticker_position_in_set(sticker: str, position: int) -> Literal[True]
```

Use this method to move a sticker in a set created by the bot to a specific position. Returns True on success.

Parameters:

- `sticker`: File identifier of the sticker
- `position`: New sticker position in the set, zero-based

Example:

```python
# Sticker.file_id of a sticker of a set the bot created (StickerSet.stickers of get_sticker_set)
sticker = "CAACAgIAAxUAAWZpR6xH0n3Wq8bE1VtZ2fP9rLcAAj9JAAJkF0lLmB4AAQ"
bot.set_sticker_position_in_set(sticker, 0)  # zero-based: the first sticker of the set
```

[Bot API docs](https://core.telegram.org/bots/api#setstickerpositioninset)

### `delete_sticker_from_set` { #delete_sticker_from_set }

Bot API method deleteStickerFromSet; awaited on AsyncBot.

```python
bot.delete_sticker_from_set(sticker: str) -> Literal[True]
```

Use this method to delete a sticker from a set created by the bot. Returns True on success.

Parameters:

- `sticker`: File identifier of the sticker

Example:

```python
# Sticker.file_id of a sticker of a set the bot created (StickerSet.stickers of get_sticker_set)
bot.delete_sticker_from_set("CAACAgIAAxUAAWZpR6xH0n3Wq8bE1VtZ2fP9rLcAAj9JAAJkF0lLmB4AAQ")
```

[Bot API docs](https://core.telegram.org/bots/api#deletestickerfromset)

### `replace_sticker_in_set` { #replace_sticker_in_set }

Bot API method replaceStickerInSet; awaited on AsyncBot.

```python
bot.replace_sticker_in_set(user_id: int, name: str, old_sticker: str, sticker: InputSticker) -> Literal[True]
```

Use this method to replace an existing sticker in a sticker set with a new one. The method is equivalent to calling deleteStickerFromSet, then addStickerToSet, then setStickerPositionInSet. Returns True on success.

Parameters:

- `user_id`: User identifier of the sticker set owner
- `name`: Sticker set name
- `old_sticker`: File identifier of the replaced sticker
- `sticker`: A JSON-serialized object with information about the added sticker. If exactly the same sticker had already been added to the set, then the set remains unchanged.

Example:

```python
# Sticker.file_id of the sticker to replace (StickerSet.stickers of get_sticker_set)
old = "CAACAgIAAxUAAWZpR6xH0n3Wq8bE1VtZ2fP9rLcAAj9JAAJkF0lLmB4AAQ"
new = InputSticker(sticker=InputFile("sencha_v2.png"), format="static", emoji_list=["🍵"])
# like delete_sticker_from_set, add_sticker_to_set and set_sticker_position_in_set: the new
# sticker takes the old one's place; User.id of the set's owner
bot.replace_sticker_in_set(987654321, "tea_by_teaclub_bot", old, new)
```

[Bot API docs](https://core.telegram.org/bots/api#replacestickerinset)

### `set_sticker_emoji_list` { #set_sticker_emoji_list }

Bot API method setStickerEmojiList; awaited on AsyncBot.

```python
bot.set_sticker_emoji_list(sticker: str, emoji_list: list[str]) -> Literal[True]
```

Use this method to change the list of emoji assigned to a regular or custom emoji sticker. The sticker must belong to a sticker set created by the bot. Returns True on success.

Parameters:

- `sticker`: File identifier of the sticker
- `emoji_list`: A JSON-serialized list of 1-20 emoji associated with the sticker

Example:

```python
# Sticker.file_id of a regular or custom emoji sticker of a set the bot created; 1-20 emoji
sticker = "CAACAgIAAxUAAWZpR6xH0n3Wq8bE1VtZ2fP9rLcAAj9JAAJkF0lLmB4AAQ"
bot.set_sticker_emoji_list(sticker, ["🍵", "🌿", "😌"])
```

[Bot API docs](https://core.telegram.org/bots/api#setstickeremojilist)

### `set_sticker_keywords` { #set_sticker_keywords }

Bot API method setStickerKeywords; awaited on AsyncBot.

```python
bot.set_sticker_keywords(sticker: str, keywords: list[str] | None = None) -> Literal[True]
```

Use this method to change search keywords assigned to a regular or custom emoji sticker. The sticker must belong to a sticker set created by the bot. Returns True on success.

Parameters:

- `sticker`: File identifier of the sticker
- `keywords`: Optional. A JSON-serialized list of 0-20 search keywords for the sticker with a total length of up to 64 characters

Example:

```python
# Sticker.file_id of a regular or custom emoji sticker of a set the bot created; 0-20 keywords
# of up to 64 characters in all
sticker = "CAACAgIAAxUAAWZpR6xH0n3Wq8bE1VtZ2fP9rLcAAj9JAAJkF0lLmB4AAQ"
bot.set_sticker_keywords(sticker, ["sencha", "green tea", "calm"])
```

[Bot API docs](https://core.telegram.org/bots/api#setstickerkeywords)

### `set_sticker_mask_position` { #set_sticker_mask_position }

Bot API method setStickerMaskPosition; awaited on AsyncBot.

```python
bot.set_sticker_mask_position(sticker: str, mask_position: MaskPosition | None = None) -> Literal[True]
```

Use this method to change the mask position of a mask sticker. The sticker must belong to a sticker set that was created by the bot. Returns True on success.

Parameters:

- `sticker`: File identifier of the sticker
- `mask_position`: Optional. A JSON-serialized object with the position where the mask should be placed on faces. Omit the parameter to remove the mask position.

Example:

```python
# Sticker.file_id of a mask sticker of a set the bot created
glasses = "CAACAgIAAxUAAWZpR9Ft3H2mQwE4ZcV7nX0aJ5sAAkFJAAJkF0lL0x8AAQ"
# on the eyes, a tenth of the mask's height higher and 1.2 times bigger; without mask_position,
# the position is removed
position = MaskPosition(point="eyes", x_shift=0.0, y_shift=-0.1, scale=1.2)
bot.set_sticker_mask_position(glasses, position)
```

[Bot API docs](https://core.telegram.org/bots/api#setstickermaskposition)

### `set_sticker_set_title` { #set_sticker_set_title }

Bot API method setStickerSetTitle; awaited on AsyncBot.

```python
bot.set_sticker_set_title(name: str, title: str) -> Literal[True]
```

Use this method to set the title of a created sticker set. Returns True on success.

Parameters:

- `name`: Sticker set name
- `title`: Sticker set title, 1-64 characters

Example:

```python
# StickerSet.name of a set the bot created; a title of 1-64 characters
bot.set_sticker_set_title("tea_by_teaclub_bot", "Tea Club: spring teas")
```

[Bot API docs](https://core.telegram.org/bots/api#setstickersettitle)

### `set_sticker_set_thumbnail` { #set_sticker_set_thumbnail }

Bot API method setStickerSetThumbnail; awaited on AsyncBot.

```python
bot.set_sticker_set_thumbnail(
    name: str,
    user_id: int,
    format: SetStickerSetThumbnailFormat,
    thumbnail: InputFile | str | None = None,
) -> Literal[True]
```

Use this method to set the thumbnail of a regular or mask sticker set. The format of the thumbnail file must match the format of the stickers in the set. Returns True on success.

Parameters:

- `name`: Sticker set name
- `user_id`: User identifier of the sticker set owner
- `format`: Format of the thumbnail, must be one of “static” for a .WEBP or .PNG image, “animated” for a .TGS animation, or “video” for a .WEBM video
- `thumbnail`: Optional. A .WEBP or .PNG image with the thumbnail, must be up to 128 kilobytes in size and have a width and height of exactly 100px, or a .TGS animation with a thumbnail up to 32 kilobytes in size (see <https://core.telegram.org/stickers#animation-requirements> for animated sticker technical requirements), or a .WEBM video with the thumbnail up to 32 kilobytes in size; see <https://core.telegram.org/stickers#video-requirements> for video sticker technical requirements. Pass a file_id as a String to send a file that already exists on the Telegram servers, pass an HTTP URL as a String for Telegram to get a file from the Internet, or upload a new one using multipart/form-data. More information on Sending Files ». Animated and video sticker set thumbnails can't be uploaded via HTTP URL. If omitted, then the thumbnail is dropped and the first sticker is used as the thumbnail.

Example:

```python
# a regular or mask set the bot created, User.id of its owner; the format of the stickers in the
# set: "static", a .WEBP or .PNG of exactly 100x100 px, up to 128 KB (left out, the thumbnail is
# dropped and the first sticker is used)
thumbnail = InputFile("tea_thumbnail.png")
bot.set_sticker_set_thumbnail("tea_by_teaclub_bot", 987654321, "static", thumbnail)
```

[Bot API docs](https://core.telegram.org/bots/api#setstickersetthumbnail)

### `set_custom_emoji_sticker_set_thumbnail` { #set_custom_emoji_sticker_set_thumbnail }

Bot API method setCustomEmojiStickerSetThumbnail; awaited on AsyncBot.

```python
bot.set_custom_emoji_sticker_set_thumbnail(name: str, custom_emoji_id: str | None = None) -> Literal[True]
```

Use this method to set the thumbnail of a custom emoji sticker set. Returns True on success.

Parameters:

- `name`: Sticker set name
- `custom_emoji_id`: Optional. Custom emoji identifier of a sticker from the sticker set; pass an empty string to drop the thumbnail and use the first sticker as the thumbnail

Example:

```python
# StickerSet.name of a custom emoji set the bot created; Sticker.custom_emoji_id of a sticker of
# the set ("" drops the thumbnail: the first sticker is used instead)
name = "tea_emoji_by_teaclub_bot"
bot.set_custom_emoji_sticker_set_thumbnail(name, "5368324170671202286")
```

[Bot API docs](https://core.telegram.org/bots/api#setcustomemojistickersetthumbnail)

### `delete_sticker_set` { #delete_sticker_set }

Bot API method deleteStickerSet; awaited on AsyncBot.

```python
bot.delete_sticker_set(name: str) -> Literal[True]
```

Use this method to delete a sticker set that was created by the bot. Returns True on success.

Parameters:

- `name`: Sticker set name

Example:

```python
# StickerSet.name of a set the bot created
bot.delete_sticker_set("tea_by_teaclub_bot")
bot.send_message(987654321, "Your Tea Club sticker set is deleted")  # User.id of its owner
```

[Bot API docs](https://core.telegram.org/bots/api#deletestickerset)

### `send_rich_message` { #send_rich_message }

Bot API method sendRichMessage; awaited on AsyncBot.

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

Use this method to send rich messages. If the message contains a block with a media element, then the bot must have the right to send the media to the chat. On success, the sent Message is returned.

Parameters:

- `chat_id`: Optional. Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username; required unless the message is sent as an ephemeral reply to a callback query
- `rich_message`: The message to be sent
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent. The bot can send rich messages on behalf of a business account only if the corresponding user can send rich messages.
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `ephemeral_message_parameters`: Optional. A JSON-serialized object containing the parameters of the ephemeral message to send
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. Additional interface options. A JSON-serialized object for an inline keyboard, custom reply keyboard, instructions to remove a reply keyboard or to force a reply from the user.

Example:

```python
report = InputRichMessage(
    markdown=(
        "## Order #1042\n\n"
        "| Tea | Grams |\n|:--|--:|\n| Sencha | 200 |\n| Assam | 100 |\n\n"
        "![](tg://photo?id=parcel)"
    ),
    media=[InputRichMessageMedia(id="parcel", media=InputMediaPhoto(media=InputFile("parcel.jpg")))],
)
bot.send_rich_message(123456789, report)
```

[Bot API docs](https://core.telegram.org/bots/api#sendrichmessage)

### `send_rich_message_draft` { #send_rich_message_draft }

Bot API method sendRichMessageDraft; awaited on AsyncBot.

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

Use this method to stream a partial rich message to a user while the message is being generated. Note that the streamed draft is ephemeral and acts as a temporary 30-second preview - once the output is finalized, you must call sendRichMessage with the complete message to persist it in the user's chat. Returns True on success.

Parameters:

- `chat_id`: Unique identifier for the target private chat
- `draft_id`: Unique identifier of the message draft; must be non-zero. Changes to drafts with the same identifier are animated. Otherwise, the draft is replaced without animation.
- `rich_message`: The partial message to be streamed. Direct upload of new files and explicit upload of files by a URL aren't supported.
- `message_thread_id`: Optional. Unique identifier for the target message thread
- `can_stop`: Optional. Pass True to show the user a button to stop further drafts. The bot will receive an Update “stopped_message_generation” if the user presses the button.
- `keep_on_stop`: Optional. Pass True to keep the draft in the chat when the button is pressed. The draft will still disappear after a short time or if the bot sends a message. To fully preserve the partial draft, the bot should send it as a new message.

Example:

```python
# a 30-second preview while the answer is generated; send_rich_message then keeps the complete one
thinking = InputRichMessage(html="<tg-thinking>Comparing the teas...</tg-thinking>")
bot.send_rich_message_draft(123456789, 1, thinking)  # draft_id: non-zero
answer = InputRichMessage(markdown="## Sencha or Gyokuro?\n\n- **Sencha**: grown in full sun")
bot.send_rich_message_draft(123456789, 1, answer)  # the same draft_id: the change is animated
bot.send_rich_message(123456789, answer)
```

[Bot API docs](https://core.telegram.org/bots/api#sendrichmessagedraft)

### `answer_inline_query` { #answer_inline_query }

Bot API method answerInlineQuery; awaited on AsyncBot.

```python
bot.answer_inline_query(
    inline_query_id: str,
    results: Sequence[InlineQueryResult],
    *,
    cache_time: int | None = None,
    is_personal: bool | None = None,
    next_offset: str | None = None,
    button: InlineQueryResultsButton | None = None,
) -> Literal[True]
```

Use this method to send answers to an inline query. On success, True is returned. No more than 50 results per query are allowed.

Parameters:

- `inline_query_id`: Unique identifier for the answered query
- `results`: A JSON-serialized Array of results for the inline query
- `cache_time`: Optional. The maximum amount of time in seconds that the result of the inline query may be cached on the server. Defaults to 300.
- `is_personal`: Optional. Pass True if results may be cached on the server side only for the user that sent the query. By default, results may be returned to any user who sends the same query.
- `next_offset`: Optional. Pass the offset that a client should send in the next query with the same text to receive more results. Pass an empty string if there are no more results or if you don't support pagination. Offset length can't exceed 64 bytes.
- `button`: Optional. A JSON-serialized object describing a button to be shown above inline query results

Example:

```python
card = InputTextMessageContent(message_text="<b>Sencha</b>: 75 °C, 2 minutes", parse_mode="HTML")
sencha = InlineQueryResultArticle(
    id="sencha",  # 1-64 bytes, unique within the answer
    title="Sencha",
    description="Steamed green tea from Japan",
    input_message_content=card,
)
# above the results: opens the private chat with the bot, which gets /start inline_help
help_button = InlineQueryResultsButton(text="How does this work?", start_parameter="inline_help")
# at most 50 results; in an on_inline_query handler, bot.answer_inline(inline_query, ...) does the same
bot.answer_inline_query(inline_query.id, [sencha], button=help_button)
```

[Bot API docs](https://core.telegram.org/bots/api#answerinlinequery)

### `send_invoice` { #send_invoice }

Bot API method sendInvoice; awaited on AsyncBot.

```python
bot.send_invoice(
    chat_id: int | str,
    title: str,
    description: str,
    payload: str,
    currency: str,
    prices: Sequence[LabeledPrice],
    *,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    provider_token: str | None = None,
    max_tip_amount: int | None = None,
    suggested_tip_amounts: Sequence[int] | None = None,
    start_parameter: str | None = None,
    provider_data: str | None = None,
    photo_url: str | None = None,
    photo_size: int | None = None,
    photo_width: int | None = None,
    photo_height: int | None = None,
    need_name: bool | None = None,
    need_phone_number: bool | None = None,
    need_email: bool | None = None,
    need_shipping_address: bool | None = None,
    send_phone_number_to_provider: bool | None = None,
    send_email_to_provider: bool | None = None,
    is_flexible: bool | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

Use this method to send invoices. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot, supergroup, or channel in the format @username
- `title`: Product name, 1-32 characters
- `description`: Product description, 1-255 characters
- `payload`: Bot-defined invoice payload, 1-128 bytes. This will not be displayed to the user; use it for your internal processes.
- `currency`: Three-letter ISO 4217 currency code, see more on currencies. Pass “XTR” for payments in Telegram Stars.
- `prices`: Price breakdown, a JSON-serialized list of components (e.g. product price, tax, discount, delivery cost, delivery tax, bonus, etc.). Must contain exactly one item for payments in Telegram Stars.
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `direct_messages_topic_id`: Optional. Identifier of the direct messages topic to which the message will be sent; required if the message is sent to a direct messages chat
- `provider_token`: Optional. Payment provider token, obtained via @BotFather. Pass an empty string for payments in Telegram Stars.
- `max_tip_amount`: Optional. The maximum accepted amount for tips in the smallest units of the currency (integer, not float/double). For example, for a maximum tip of US$ 1.45 pass max_tip_amount = 145. See the exp parameter in currencies.json; it shows the number of digits past the decimal point for each currency (2 for the majority of currencies). Defaults to 0. Not supported for payments in Telegram Stars.
- `suggested_tip_amounts`: Optional. A JSON-serialized Array of suggested amounts of tips in the smallest units of the currency (integer, not float/double). At most 4 suggested tip amounts can be specified. The suggested tip amounts must be positive, passed in a strictly increasing order and must not exceed max_tip_amount.
- `start_parameter`: Optional. Unique deep-linking parameter. If left empty, forwarded copies of the sent message will have a Pay button, allowing multiple users to pay directly from the forwarded message, using the same invoice. If non-empty, forwarded copies of the sent message will have a URL button with a deep link to the bot (instead of a Pay button), with the value used as the start parameter.
- `provider_data`: Optional. JSON-serialized data about the invoice, which will be shared with the payment provider. A detailed description of the required fields should be provided by the payment provider.
- `photo_url`: Optional. URL of the product photo for the invoice. Can be a photo of the goods or a marketing image for a service. People like it better when they see what they are paying for.
- `photo_size`: Optional. Photo size in bytes
- `photo_width`: Optional. Photo width
- `photo_height`: Optional. Photo height
- `need_name`: Optional. Pass True if you require the user's full name to complete the order. Ignored for payments in Telegram Stars.
- `need_phone_number`: Optional. Pass True if you require the user's phone number to complete the order. Ignored for payments in Telegram Stars.
- `need_email`: Optional. Pass True if you require the user's email address to complete the order. Ignored for payments in Telegram Stars.
- `need_shipping_address`: Optional. Pass True if you require the user's shipping address to complete the order. Ignored for payments in Telegram Stars.
- `send_phone_number_to_provider`: Optional. Pass True if the user's phone number should be sent to the provider. Ignored for payments in Telegram Stars.
- `send_email_to_provider`: Optional. Pass True if the user's email address should be sent to the provider. Ignored for payments in Telegram Stars.
- `is_flexible`: Optional. Pass True if the final price depends on the shipping method. Ignored for payments in Telegram Stars.
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `suggested_post_parameters`: Optional. A JSON-serialized object containing the parameters of the suggested post to send; for direct messages chats only. If the message is sent as a reply to another suggested post, then that suggested post is automatically declined.
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard. If empty, one 'Pay total price' button will be shown. If not empty, the first button must be a Pay button.

Example:

```python
# Telegram Stars: currency "XTR", exactly one price (amount=150 is 150 Stars), provider_token left
# out (the docs: empty for Stars); the payload, 1-128 bytes, is not shown to the user and comes
# back in PreCheckoutQuery.invoice_payload and SuccessfulPayment.invoice_payload
guide = [LabeledPrice(label="Brewing guide", amount=150)]
description = "40 teas, step by step, as a PDF"
bot.send_invoice(123456789, "Brewing guide", description, "guide:1042", "XTR", guide)
```

[Bot API docs](https://core.telegram.org/bots/api#sendinvoice)

### `create_invoice_link` { #create_invoice_link }

Bot API method createInvoiceLink; awaited on AsyncBot.

```python
bot.create_invoice_link(
    title: str,
    description: str,
    payload: str,
    currency: str,
    prices: Sequence[LabeledPrice],
    *,
    business_connection_id: str | None = None,
    provider_token: str | None = None,
    subscription_period: int | None = None,
    max_tip_amount: int | None = None,
    suggested_tip_amounts: Sequence[int] | None = None,
    provider_data: str | None = None,
    photo_url: str | None = None,
    photo_size: int | None = None,
    photo_width: int | None = None,
    photo_height: int | None = None,
    need_name: bool | None = None,
    need_phone_number: bool | None = None,
    need_email: bool | None = None,
    need_shipping_address: bool | None = None,
    send_phone_number_to_provider: bool | None = None,
    send_email_to_provider: bool | None = None,
    is_flexible: bool | None = None,
) -> str
```

Use this method to create a link for an invoice. Returns the created invoice link as String on success.

Parameters:

- `title`: Product name, 1-32 characters
- `description`: Product description, 1-255 characters
- `payload`: Bot-defined invoice payload, 1-128 bytes. This will not be displayed to the user; use it for your internal processes.
- `currency`: Three-letter ISO 4217 currency code, see more on currencies. Pass “XTR” for payments in Telegram Stars.
- `prices`: Price breakdown, a JSON-serialized list of components (e.g. product price, tax, discount, delivery cost, delivery tax, bonus, etc.). Must contain exactly one item for payments in Telegram Stars.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the link will be created. For payments in Telegram Stars only.
- `provider_token`: Optional. Payment provider token, obtained via @BotFather. Pass an empty string for payments in Telegram Stars.
- `subscription_period`: Optional. The number of seconds the subscription will be active for before the next payment. The currency must be set to “XTR” (Telegram Stars) if the parameter is used. Currently, it must always be 2592000 (30 days) if specified. Any number of subscriptions can be active for a given bot at the same time, including multiple concurrent subscriptions from the same user. Subscription price must not exceed 10000 Telegram Stars.
- `max_tip_amount`: Optional. The maximum accepted amount for tips in the smallest units of the currency (integer, not float/double). For example, for a maximum tip of US$ 1.45 pass max_tip_amount = 145. See the exp parameter in currencies.json; it shows the number of digits past the decimal point for each currency (2 for the majority of currencies). Defaults to 0. Not supported for payments in Telegram Stars.
- `suggested_tip_amounts`: Optional. A JSON-serialized Array of suggested amounts of tips in the smallest units of the currency (integer, not float/double). At most 4 suggested tip amounts can be specified. The suggested tip amounts must be positive, passed in a strictly increasing order and must not exceed max_tip_amount.
- `provider_data`: Optional. JSON-serialized data about the invoice, which will be shared with the payment provider. A detailed description of the required fields should be provided by the payment provider.
- `photo_url`: Optional. URL of the product photo for the invoice. Can be a photo of the goods or a marketing image for a service.
- `photo_size`: Optional. Photo size in bytes
- `photo_width`: Optional. Photo width
- `photo_height`: Optional. Photo height
- `need_name`: Optional. Pass True if you require the user's full name to complete the order. Ignored for payments in Telegram Stars.
- `need_phone_number`: Optional. Pass True if you require the user's phone number to complete the order. Ignored for payments in Telegram Stars.
- `need_email`: Optional. Pass True if you require the user's email address to complete the order. Ignored for payments in Telegram Stars.
- `need_shipping_address`: Optional. Pass True if you require the user's shipping address to complete the order. Ignored for payments in Telegram Stars.
- `send_phone_number_to_provider`: Optional. Pass True if the user's phone number should be sent to the provider. Ignored for payments in Telegram Stars.
- `send_email_to_provider`: Optional. Pass True if the user's email address should be sent to the provider. Ignored for payments in Telegram Stars.
- `is_flexible`: Optional. Pass True if the final price depends on the shipping method. Ignored for payments in Telegram Stars.

Example:

```python
# a monthly Telegram Stars subscription: currency "XTR", one price of at most 10000 Stars,
# subscription_period always 2592000 (30 days)
club = [LabeledPrice(label="Tea Club, 1 month", amount=300)]
link = bot.create_invoice_link(
    "Tea Club", "A new tea guide every week", "club:monthly", "XTR", club, subscription_period=2592000
)
bot.reply_to(message, f"Join the Tea Club: {link}")
```

[Bot API docs](https://core.telegram.org/bots/api#createinvoicelink)

### `answer_shipping_query` { #answer_shipping_query }

Bot API method answerShippingQuery; awaited on AsyncBot.

```python
bot.answer_shipping_query(
    shipping_query_id: str,
    ok: bool,
    *,
    shipping_options: Sequence[ShippingOption] | None = None,
    error_message: str | None = None,
) -> Literal[True]
```

If you sent an invoice requesting a shipping address and the parameter is_flexible was specified, the Bot API will send an Update with a shipping_query field to the bot. Use this method to reply to shipping queries. On success, True is returned.

Parameters:

- `shipping_query_id`: Unique identifier for the query to be answered
- `ok`: Pass True if delivery to the specified address is possible and False if there are any problems (for example, if delivery to the specified address is not possible)
- `shipping_options`: Optional. Required if ok is True. A JSON-serialized Array of available shipping options.
- `error_message`: Optional. Required if ok is False. Error message in human-readable form that explains why it is impossible to complete the order (e.g. “Sorry, delivery to your desired address is unavailable”). Telegram will display this message to the user.

Example:

```python
# ShippingQuery.id, sent for an invoice with need_shipping_address and is_flexible (in an
# on_shipping_query handler: bot.answer_shipping(shipping_query, ...))
query_id = "5826740191387392001"
# prices in the smallest units of the invoice's currency: 490 is 4.90 EUR
delivery = [LabeledPrice(label="Delivery", amount=490)]
express = [LabeledPrice(label="Express delivery", amount=1290)]
options = [
    ShippingOption(id="dhl", title="DHL, 3-5 days", prices=delivery),
    ShippingOption(id="express", title="Express, next day", prices=express),
]
# ok=False with an error_message is refused by the current Bot API server (see the
# ThereMustBeAtLeastOneShippingOption error)
bot.answer_shipping_query(query_id, True, shipping_options=options)
```

[Bot API docs](https://core.telegram.org/bots/api#answershippingquery)

### `answer_pre_checkout_query` { #answer_pre_checkout_query }

Bot API method answerPreCheckoutQuery; awaited on AsyncBot.

```python
bot.answer_pre_checkout_query(
    pre_checkout_query_id: str,
    ok: bool,
    *,
    error_message: str | None = None,
) -> Literal[True]
```

Once the user has confirmed their payment and shipping details, the Bot API sends the final confirmation in the form of an Update with the field pre_checkout_query. Use this method to respond to such pre-checkout queries. On success, True is returned. Note: The Bot API must receive an answer within 10 seconds after the pre-checkout query was sent.

Parameters:

- `pre_checkout_query_id`: Unique identifier for the query to be answered
- `ok`: Specify True if everything is alright (goods are available, etc.) and the bot is ready to proceed with the order. Use False if there are any problems.
- `error_message`: Optional. Required if ok is False. Error message in human-readable form that explains the reason for failure to proceed with the checkout (e.g. "Sorry, somebody just bought the last of our amazing black T-shirts while you were busy filling out your payment details. Please choose a different color or garment!"). Telegram will display this message to the user.

Example:

```python
# PreCheckoutQuery.id (in an on_pre_checkout_query handler:
# bot.answer_pre_checkout(pre_checkout_query, ...)); answer within 10 seconds
query_id = "5826740191387392002"
payload = "order:1042:gyokuro"  # PreCheckoutQuery.invoice_payload, the invoice's payload
in_stock = {"sencha": 12, "gyokuro": 0}
if in_stock.get(payload.rsplit(":", 1)[1], 0) > 0:
    bot.answer_pre_checkout_query(query_id, True)
else:
    # required with ok=False: Telegram shows the error message to the user
    bot.answer_pre_checkout_query(query_id, False, error_message="Sorry, Gyokuro has just sold out")
```

[Bot API docs](https://core.telegram.org/bots/api#answerprecheckoutquery)

### `get_my_star_balance` { #get_my_star_balance }

Bot API method getMyStarBalance; awaited on AsyncBot.

```python
bot.get_my_star_balance() -> StarAmount
```

A method to get the current Telegram Stars balance of the bot. Requires no parameters. On success, returns a StarAmount object.

Example:

```python
balance = bot.get_my_star_balance()  # a StarAmount; amount can be negative
bot.reply_to(message, f"The bot's balance: {balance.amount} Stars")
```

[Bot API docs](https://core.telegram.org/bots/api#getmystarbalance)

### `get_star_transactions` { #get_star_transactions }

Bot API method getStarTransactions; awaited on AsyncBot.

```python
bot.get_star_transactions(*, offset: int | None = None, limit: int | None = None) -> StarTransactions
```

Returns the bot's Telegram Star transactions in chronological order. On success, returns a StarTransactions object.

Parameters:

- `offset`: Optional. Number of transactions to skip in the response
- `limit`: Optional. The maximum number of transactions to be retrieved. Values between 1-100 are accepted. Defaults to 100.

Example:

```python
# in chronological order, 1-100 per call (100 if limit is left out); offset is the number of
# transactions to skip
received = 0
offset = 0
while True:
    page = bot.get_star_transactions(offset=offset, limit=100)
    if not page.transactions:
        break
    # source is set for incoming transactions only
    received += sum(item.amount for item in page.transactions if item.source is not None)
    offset += len(page.transactions)
bot.reply_to(message, f"Received in all: {received} Stars")
```

[Bot API docs](https://core.telegram.org/bots/api#getstartransactions)

### `refund_star_payment` { #refund_star_payment }

Bot API method refundStarPayment; awaited on AsyncBot.

```python
bot.refund_star_payment(user_id: int, telegram_payment_charge_id: str) -> Literal[True]
```

Refunds a successful payment in Telegram Stars. Returns True on success.

Parameters:

- `user_id`: Identifier of the user whose payment will be refunded
- `telegram_payment_charge_id`: Telegram payment identifier

Example:

```python
# SuccessfulPayment.telegram_payment_charge_id of message.successful_payment, kept by the bot
# (the same as the StarTransaction.id of the payment in get_star_transactions)
charge_id = "Q3dVnJz4M1qEwXyHk2rTpL0aF7uGcS9oN3vYiD6eKjRmZbW5tUhA8sPgXlC"  # an opaque string
bot.refund_star_payment(987654321, charge_id)  # User.id of the user who paid
bot.send_message(987654321, "Your 150 Stars for the brewing guide are refunded")
```

[Bot API docs](https://core.telegram.org/bots/api#refundstarpayment)

### `edit_user_star_subscription` { #edit_user_star_subscription }

Bot API method editUserStarSubscription; awaited on AsyncBot.

```python
bot.edit_user_star_subscription(user_id: int, telegram_payment_charge_id: str, is_canceled: bool) -> Literal[True]
```

Allows the bot to cancel or re-enable extension of a subscription paid in Telegram Stars. Returns True on success.

Parameters:

- `user_id`: Identifier of the user whose subscription will be edited
- `telegram_payment_charge_id`: Telegram payment identifier for the subscription
- `is_canceled`: Pass True to cancel extension of the user subscription; the subscription must be active up to the end of the current subscription period. Pass False to allow the user to re-enable a subscription that was previously canceled by the bot.

Example:

```python
# the Telegram payment identifier for the subscription (SuccessfulPayment.telegram_payment_charge_id,
# is_recurring set), kept by the bot, and the subscriber's User.id
charge_id = "R7kPmW2nB9vXcL4qT1yHf6sJ0aZgE3uDoN8iVrK5bYtQwMhC2xGpLzS4eFj"  # an opaque string
# True cancels the extension: the subscription stays active up to the end of the current period;
# False lets the user re-enable a subscription the bot canceled
bot.edit_user_star_subscription(987654321, charge_id, True)
```

[Bot API docs](https://core.telegram.org/bots/api#edituserstarsubscription)

### `set_passport_data_errors` { #set_passport_data_errors }

Bot API method setPassportDataErrors; awaited on AsyncBot.

```python
bot.set_passport_data_errors(user_id: int, errors: Sequence[PassportElementError]) -> Literal[True]
```

Informs a user that some of the Telegram Passport elements they provided contain errors. The user will not be able to re-submit their Passport to you until the errors are fixed (the contents of the field for which you returned the error must change). Returns True on success.

Use this if the data submitted by the user doesn't satisfy the standards your service requires for any reason. For example, if a birthday date seems invalid, a submitted document is blurry, a scan shows evidence of tampering, etc. Supply some details in the error message to make sure the user knows how to correct the issues.

Parameters:

- `user_id`: User identifier
- `errors`: A JSON-serialized Array describing the errors

Example:

```python
# base64 hashes from the decrypted credentials of message.passport_data (DataCredentials.data_hash
# and FileCredentials.file_hash in the Telegram Passport docs)
birth_date = PassportElementErrorDataField(
    type="personal_details",
    field_name="birth_date",
    data_hash="3CE9lTOzSJ4835+Z4egdnPXCrO4CGskaFO00iKAhw9c=",
    message="The birth date seems invalid",
)
selfie = PassportElementErrorSelfie(
    type="passport",
    file_hash="4TlaeKsyvjxNU55FVSsZqUVJqDafGyk+89PM0qaBgaM=",
    message="The selfie is blurry, please take a new one",
)
# User.id of the user who shared the data; they can't re-submit it until the fields with errors
# change
bot.set_passport_data_errors(987654321, [birth_date, selfie])
```

[Bot API docs](https://core.telegram.org/bots/api#setpassportdataerrors)

### `send_game` { #send_game }

Bot API method sendGame; awaited on AsyncBot.

```python
bot.send_game(
    chat_id: int | str,
    game_short_name: str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> Message
```

Use this method to send a game. On success, the sent Message is returned.

Parameters:

- `chat_id`: Unique identifier for the target chat or username of the target bot in the format @username. Games can't be sent to channel direct messages chats and channel chats.
- `game_short_name`: Short name of the game, serves as the unique identifier for the game. Set up your games via @BotFather.
- `business_connection_id`: Optional. Unique identifier of the business connection on behalf of which the message will be sent
- `message_thread_id`: Optional. Unique identifier for the target message thread (topic) of a forum; for forum supergroups and private chats of bots with forum topic mode enabled only
- `disable_notification`: Optional. Sends the message silently. Users will receive a notification with no sound.
- `protect_content`: Optional. Protects the contents of the sent message from forwarding and saving
- `allow_paid_broadcast`: Optional. Pass True to allow up to 1000 messages per second, ignoring broadcasting limits for a fee of 0.1 Telegram Stars per message. The relevant Stars will be withdrawn from the bot's balance.
- `message_effect_id`: Optional. Unique identifier of the message effect to be added to the message; for private chats only
- `reply_parameters`: Optional. Description of the message to reply to
- `reply_markup`: Optional. A JSON-serialized object for an inline keyboard. If empty, one 'Play game_title' button will be shown. If not empty, the first button must launch the game.

Example:

```python
# the game's short name, set up with @BotFather; games can't be sent to channels or channel
# direct messages chats; without reply_markup, one "Play <game title>" button is shown
sent = bot.send_game(-1001234567890, "tea_runner")
game_message_id = sent.message_id  # with the chat's id, for set_game_score and get_game_high_scores
```

[Bot API docs](https://core.telegram.org/bots/api#sendgame)

### `set_game_score` { #set_game_score }

Bot API method setGameScore; awaited on AsyncBot.

```python
bot.set_game_score(
    user_id: int,
    score: int,
    chat_id: int | None = None,
    message_id: int | None = None,
    *,
    force: bool | None = None,
    disable_edit_message: bool | None = None,
    inline_message_id: str | None = None,
) -> Message | Literal[True]
```

Use this method to set the score of the specified user in a game message. On success, if the message is not an inline message, the Message is returned; otherwise, True is returned. Returns an error if the new score is not greater than the user's current score in the chat and force is False.

Parameters:

- `user_id`: User identifier
- `score`: New score, must be non-negative
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the sent message.
- `force`: Optional. Pass True if the high score is allowed to decrease. This can be useful when fixing mistakes or banning cheaters.
- `disable_edit_message`: Optional. Pass True if the game message should not be automatically edited to include the current scoreboard
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.

Example:

```python
sent = bot.send_game(-1001234567890, "tea_runner")
# User.id of the player; a score not greater than the player's current one is an error unless
# force=True; the game message is edited to show the scoreboard
bot.set_game_score(987654321, 1250, -1001234567890, sent.message_id)  # returns the edited Message
# a game sent via the bot in inline mode: by inline_message_id, True returned
inline_id = "BAAAAMs4AQC1bGFdWl9fXw"  # CallbackQuery.inline_message_id, from the Play button
bot.set_game_score(987654321, 1250, inline_message_id=inline_id)
```

[Bot API docs](https://core.telegram.org/bots/api#setgamescore)

### `get_game_high_scores` { #get_game_high_scores }

Bot API method getGameHighScores; awaited on AsyncBot.

```python
bot.get_game_high_scores(
    user_id: int,
    chat_id: int | None = None,
    message_id: int | None = None,
    *,
    inline_message_id: str | None = None,
) -> list[GameHighScore]
```

Use this method to get data for high score tables. Will return the score of the specified user and several of their neighbors in a game. Returns an Array of GameHighScore objects.

This method will currently return scores for the target user, plus two of their closest neighbors on each side. Will also return the top three users if the user and their neighbors are not among them. Please note that this behavior is subject to change.

Parameters:

- `user_id`: Target user id
- `chat_id`: Optional. Required if inline_message_id is not specified. Unique identifier for the target chat.
- `message_id`: Optional. Required if inline_message_id is not specified. Identifier of the sent message.
- `inline_message_id`: Optional. Required if chat_id and message_id are not specified. Identifier of the inline message.

Example:

```python
# Message.message_id of the game message the bot sent to the chat (or inline_message_id= for a
# game sent in inline mode)
game_message_id = 4242
# currently the user, two neighbors on each side, and the top three if they are not among them
rows = bot.get_game_high_scores(987654321, -1001234567890, game_message_id)
table = "\n".join(f"{row.position}. {row.user.first_name}: {row.score}" for row in rows)
bot.send_message(-1001234567890, table or "No scores yet")
```

[Bot API docs](https://core.telegram.org/bots/api#getgamehighscores)
