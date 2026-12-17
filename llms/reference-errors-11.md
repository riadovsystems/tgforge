# Errors (11)

## `TerminatedByOtherSetWebhook`

Error (tgforge.errors). `error_code` 409 with a description containing “terminated by other setwebhook”: Telegram sends “Conflict: terminated by other setWebhook” (the error catalogue).

What to do: A set_webhook or delete_webhook call was still in progress (the Bot API server was closing the old webhook or checking the new one) when another set_webhook or delete_webhook of the same bot came in, which cancelled it: the later call decides the webhook. Set the webhook from one place only, and wait for each call's answer before the next.

```python
class TerminatedByOtherSetWebhook(Conflict)
```

## `TerminatedBySetWebhookRequest`

Error (tgforge.errors). `error_code` 409 with a description containing “terminated by setwebhook request”: Telegram sends “Conflict: terminated by setWebhook request” (the error catalogue).

What to do: A long-polling get_updates was cut off because set_webhook was called with a url (even one it then refused), from this or another process: run either polling or a webhook, not both; to go on polling, find what sets the webhook and call delete_webhook.

```python
class TerminatedBySetWebhookRequest(Conflict)
```

## `TextButtonsAreNotAllowedInInlineKeyboard`

Error (tgforge.errors). `error_code` 400 with a description containing “text buttons are not allowed in the inline keyboard”: Telegram sends “Bad Request: text buttons are not allowed in the inline keyboard” (the error catalogue).

What to do: A button of an inline keyboard has text but no action: none of url and callback_data non-empty, nor web_app, login_url, switch_inline_query, switch_inline_query_current_chat, switch_inline_query_chosen_chat, copy_text, callback_game, pay or disabled set. Give it exactly one; a button with text only is a KeyboardButton of a ReplyKeyboardMarkup. This class comes only from the button of a RichTextButton in quote_rich_texts of the reply_parameters: in reply_markup the text comes inside "Can't parse InlineKeyboardButton: …" and raises CantParseInlineKeyboardButton, in a button of a rich message CantParseInputRichBlock, in a result of answer_inline_query CantParseInlineQueryResult.

```python
class TextButtonsAreNotAllowedInInlineKeyboard(BadRequest)
```

## `TextContainsInvalidUnicodeCharactersAfterDecoding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units”, the text of `CantParseEntities` around “Bad Request: text contains invalid Unicode characters after decoding HTML entities, check for unmatched surrogate code units”, or that text alone (the error catalogue).

What to do: An HTML entity such as &#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&#x1F600;).

```python
class TextContainsInvalidUnicodeCharactersAfterDecoding(CantParseEntities)
```

## `TextIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “text is too long”: Telegram sends “Bad Request: text is too long” (the error catalogue).

What to do: A text, caption, poll question or explanation, quote or other formatted text is longer than 32768 bytes in UTF-8 as sent, before parse_mode is applied: the Bot API server refuses it before Telegram's own limits apply (4096 characters of a message, 1024 of a caption). Shorten it, or send a long text or caption with split=True (send_message, send_<media>), which sends it in parts. Inside an object the server parses (an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

```python
class TextIsTooLong(BadRequest)
```

## `TextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “text must be encoded in utf-8”: Telegram sends “Bad Request: text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a text to parse with a parse mode arrived invalid: JSON text written outside tgforge, e.g. made with json.dumps and passed as a str, holding a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Under this name it comes from reply_parameters with quote_parse_mode (its quote), or from the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (a caption or message_text with its parse mode); the same text inside an InputMedia, an InputPollOption, an InputChecklist or the results of answer_inline_query raises CantParseInputMedia, CantParseInputPollOption, CantParseInputChecklist or CantParseInlineQueryResult instead. Pass the objects, or text of plain characters. For the method's own text or caption, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class TextMustBeEncodedInUtf8(BadRequest)
```

## `TextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “text must be non-empty”: Telegram sends “Bad Request: text must be non-empty” (the error catalogue).

What to do: Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out.

```python
class TextMustBeNonEmpty(BadRequest)
```

## `TheChatIsNotAForum`

Error (tgforge.errors). `error_code` 400 with a description containing “the chat is not a forum”: Telegram sends “Bad Request: the chat is not a forum” (the error catalogue).

What to do: The forum topic method got a chat without topics: a basic group, a channel, a supergroup with its topics off (Chat.is_forum not set; its administrators turn them on), or a private chat while the bot's topics are off (set_my_settings with has_topics_enabled=True turns them on).

```python
class TheChatIsNotAForum(BadRequest)
```

## `ThereAreNoAdministratorsInPrivateChat`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no administrators in the private chat”: Telegram sends “Bad Request: there are no administrators in the private chat” (the error catalogue).

What to do: get_chat_administrators got the chat_id of a private chat (a user's id): call it for a group, a supergroup or a channel.

```python
class ThereAreNoAdministratorsInPrivateChat(BadRequest)
```

## `ThereAreNoMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no messages to forward”: Telegram sends “Bad Request: there are no messages to forward” (the error catalogue).

What to do: forward_messages or copy_messages found none of message_ids in from_chat_id (it skips ids it doesn't find): take the ids and from_chat_id from the same messages; deleted messages can't be forwarded.

```python
class ThereAreNoMessagesToForward(BadRequest)
```

## `ThereAreNoMessagesToSend`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no messages to send”: Telegram sends “Bad Request: there are no messages to send” (the error catalogue).

What to do: send_media_group got an empty media list: an album holds 2-10 items, so pass at least two.

```python
class ThereAreNoMessagesToSend(BadRequest)
```

## `ThereCanBeAtMost4SuggestedTipAmounts`

Error (tgforge.errors). `error_code` 400 with a description containing “there can be at most 4 suggested tip amounts”: Telegram sends “Bad Request: there can be at most 4 suggested tip amounts” (the error catalogue).

What to do: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold more than 4 amounts: pass at most 4.

```python
class ThereCanBeAtMost4SuggestedTipAmounts(BadRequest)
```

## `ThereIsNoAnimationInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no animation in the request”: Telegram sends “Bad Request: there is no animation in the request” (the error catalogue).

What to do: animation of send_animation is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

```python
class ThereIsNoAnimationInRequest(BadRequest)
```

## `ThereIsNoAudioInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no audio in the request”: Telegram sends “Bad Request: there is no audio in the request” (the error catalogue).

What to do: audio of send_audio is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

```python
class ThereIsNoAudioInRequest(BadRequest)
```

## `ThereIsNoCaptionInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no caption in the message to edit”: Telegram sends “Bad Request: there is no caption in the message to edit” (the error catalogue).

What to do: edit_message_caption on a message that cannot carry a caption (a text message, a sticker, a poll, a widget message, ...): edit a text message with edit_message_text; captions belong to photos, videos, animations, audio, documents, voice messages and paid media only.

```python
class ThereIsNoCaptionInMessageToEdit(BadRequest)
```

## `ThereIsNoChecklistInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no checklist in the message to edit”: Telegram sends “Bad Request: there is no checklist in the message to edit” (the error catalogue).

What to do: edit_message_checklist got a message that is not a checklist: edit only a message sent with send_checklist; the other kinds of message have their own edit_message_* methods.

```python
class ThereIsNoChecklistInMessageToEdit(BadRequest)
```

## `ThereIsNoDocumentInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no document in the request”: Telegram sends “Bad Request: there is no document in the request” (the error catalogue).

What to do: document of send_document is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

```python
class ThereIsNoDocumentInRequest(BadRequest)
```

## `ThereIsNoLiveLocationInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no live location in the message to edit”: Telegram sends “Bad Request: there is no live location in the message to edit” (the error catalogue).

What to do: edit_message_live_location and stop_message_live_location work only on a live location (one sent with a live_period), and this message is not one: check chat_id and message_id.

```python
class ThereIsNoLiveLocationInMessageToEdit(BadRequest)
```

## `ThereIsNoLivePhotoInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no live photo in the request”: Telegram sends “Bad Request: there is no live photo in the request” (the error catalogue).

What to do: live_photo of send_live_photo is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass the video of the live photo as a file_id or an InputFile (the Bot API docs don't support a URL for live photos).

```python
class ThereIsNoLivePhotoInRequest(BadRequest)
```

## `ThereIsNoPhotoInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no photo in the request”: Telegram sends “Bad Request: there is no photo in the request” (the error catalogue).

What to do: photo of send_photo, send_live_photo or set_chat_photo is missing or an empty str (tgforge leaves out a None), or, in send_photo or send_live_photo, an attach:// name whose file is not in the request: pass a file_id, an HTTP URL (send_photo only) or an InputFile; set_chat_photo takes an InputFile only.

```python
class ThereIsNoPhotoInRequest(BadRequest)
```

## `ThereIsNoStickerFileInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no sticker file in the request”: Telegram sends “Bad Request: there is no sticker file in the request” (the error catalogue).

What to do: add_sticker_to_set or replace_sticker_in_set got no sticker, or create_new_sticker_set no stickers (tgforge leaves out a None), and none of the old png_sticker, tgs_sticker and webm_sticker parameters the Bot API docs no longer list either: pass an InputSticker as sticker, or a list of them as stickers.

```python
class ThereIsNoStickerFileInRequest(BadRequest)
```

## `ThereIsNoStickerInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no sticker in the request”: Telegram sends “Bad Request: there is no sticker in the request” (the error catalogue).

What to do: sticker of send_sticker is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL of a .WEBP sticker, or an InputFile with a .WEBP, .TGS or .WEBM sticker.

```python
class ThereIsNoStickerInRequest(BadRequest)
```

## `ThereIsNoVideoInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no video in the request”: Telegram sends “Bad Request: there is no video in the request” (the error catalogue).

What to do: video of send_video is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

```python
class ThereIsNoVideoInRequest(BadRequest)
```

## `ThereIsNoVideoNoteInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no video note in the request”: Telegram sends “Bad Request: there is no video note in the request” (the error catalogue).

What to do: video_note of send_video_note is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id or an InputFile (the Bot API docs don't support a URL for video notes).

```python
class ThereIsNoVideoNoteInRequest(BadRequest)
```

## `ThereIsNoVoiceInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no voice in the request”: Telegram sends “Bad Request: there is no voice in the request” (the error catalogue).

What to do: voice of send_voice is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

```python
class ThereIsNoVoiceInRequest(BadRequest)
```

## `ThereMustBeAtLeastOnePricePart`

Error (tgforge.errors). `error_code` 400 with a description containing “there must be at least one price part”: Telegram sends “Bad Request: there must be at least one price part” (the error catalogue).

What to do: The prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption of answer_shipping_query are an empty list: give at least one LabeledPrice (exactly one for payments in Telegram Stars).

```python
class ThereMustBeAtLeastOnePricePart(BadRequest)
```

## `ThereMustBeAtLeastOneShippingOption`

Error (tgforge.errors). `error_code` 400 with a description containing “there must be at least one shipping option”: Telegram sends “Bad Request: there must be at least one shipping option” (the error catalogue).

What to do: answer_shipping_query reached tdlib without a shipping option. With ok=True, pass at least one ShippingOption in shipping_options. With ok=False the Bot API server sends no options, and the tdlib it is built with refuses that too, so the error_message can't be delivered; nothing in the request avoids it.

```python
class ThereMustBeAtLeastOneShippingOption(BadRequest)
```

## `TitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “title must be encoded in utf-8”: Telegram sends “Bad Request: title must be encoded in UTF-8” (the error catalogue).

What to do: Only tdlib's album covers of audio files give this, when an audio's title is not valid UTF-8; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

```python
class TitleMustBeEncodedInUtf8(BadRequest)
```

## `TitleMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “title must be non-empty”: Telegram sends “Bad Request: title must be non-empty” (the error catalogue).

What to do: set_chat_title got a title that is empty, or only spaces once Telegram trims it: pass 1-128 characters of visible text.

```python
class TitleMustBeNonEmpty(BadRequest)
```

## `TitleOrPerformerMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “title or performer must be non-empty”: Telegram sends “Bad Request: title or performer must be non-empty” (the error catalogue).

What to do: Only tdlib's album covers of audio files give this, when an audio has neither a title nor a performer; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

```python
class TitleOrPerformerMustBeNonEmpty(BadRequest)
```

## `ToggleDialogMarkFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “toggle dialog mark failed”: Telegram sends “Bad Request: toggle dialog mark failed” (the error catalogue).

What to do: Telegram's servers answered false to marking a chat or topic as unread or clearing that mark, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

```python
class ToggleDialogMarkFailed(BadRequest)
```

## `ToggleDialogPinFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “toggle dialog pin failed”: Telegram sends “Bad Request: toggle dialog pin failed” (the error catalogue).

What to do: Telegram's servers answered false to pinning or unpinning a chat in the chat list, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

```python
class ToggleDialogPinFailed(BadRequest)
```

## `ToggleDialogTranslationsFailed`

Error (tgforge.errors). `error_code` 400 with a description containing “toggle dialog translations failed”: Telegram sends “Bad Request: toggle dialog translations failed” (the error catalogue).

What to do: Telegram's servers answered false to turning a chat's translation offer on or off, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

```python
class ToggleDialogTranslationsFailed(BadRequest)
```

## `TooBigAmountOfCurrencySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too big amount of the currency specified”: Telegram sends “Bad Request: too big amount of the currency specified” (the error catalogue).

What to do: A LabeledPrice.amount of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption is over 999999999999 or under -999999999999: pass each amount in the smallest units of the currency (145 for US$ 1.45).

```python
class TooBigAmountOfCurrencySpecified(BadRequest)
```

## `TooBigOffsetSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too big offset specified; trending sticker sets can be received only consequently”: Telegram sends “Bad Request: too big offset specified; trending sticker sets can be received only consequently” (the error catalogue).

What to do: tdlib was asked for trending sticker sets at an offset past the sets loaded so far; only user accounts ask for that list, and tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

```python
class TooBigOffsetSpecified(BadRequest)
```

## `TooLongStartParameterSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too long start_parameter specified”: Telegram sends “Bad Request: too long start_parameter specified” (the error catalogue).

What to do: The start_parameter of answer_inline_query's InlineQueryResultsButton is longer than 64 bytes (only A-Z, a-z, 0-9, _ and - are allowed anyway): shorten it, e.g. to a key the bot maps to the longer data itself.

```python
class TooLongStartParameterSpecified(BadRequest)
```

## `TooManyCountriesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many countries specified”: Telegram sends “Bad Request: too many countries specified” (the error catalogue).

What to do: send_poll's country_codes lists more countries than allowed (the Bot API documents 0-12): narrow the list, or leave it empty to let users from every country vote.

```python
class TooManyCountriesSpecified(BadRequest)
```

## `TooManyCustomEmojiIdentifiersSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many custom emoji identifiers specified”: Telegram sends “Bad Request: too many custom emoji identifiers specified” (the error catalogue).

What to do: get_custom_emoji_stickers got more than 200 custom_emoji_ids: ask for them in chunks of at most 200.

```python
class TooManyCustomEmojiIdentifiersSpecified(BadRequest)
```

## `TooManyEmojiSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse emoji list: …too many emoji specified”, the text of `CantParseEmojiList` around “Bad Request: too many emoji specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: emoji_list of set_sticker_emoji_list has more than 20 items: pass 1-20 emoji. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class TooManyEmojiSpecified(CantParseEmojiList)
```

## `TooManyInlineQueryResultsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many inline query results specified”: Telegram sends “Bad Request: too many inline query results specified” (the error catalogue).

What to do: answer_inline_query got more than 50 results, the limit for one answer: send at most 50 and pass next_offset; the client sends it back as InlineQuery.offset of the next query with the same text, for the next results.

```python
class TooManyInlineQueryResultsSpecified(BadRequest)
```

## `TooManyItemsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many items specified”: Telegram sends “Bad Request: too many items specified” (the error catalogue).

What to do: country_codes of send_poll has more than 12 items: pass up to 12 two-letter ISO 3166-1 alpha-2 country codes.

```python
class TooManyItemsSpecified(BadRequest)
```

## `TooManyMessageIdentifiersSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many message identifiers specified”: Telegram sends “Bad Request: too many message identifiers specified” (the error catalogue).

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages has more than 100 items: send the ids in calls of up to 100 each.

```python
class TooManyMessageIdentifiersSpecified(BadRequest)
```

## `TooManyMessagesIdentifiersSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many messages identifiers specified”: Telegram sends “Bad Request: too many messages identifiers specified” (the error catalogue).

What to do: tdlib got more than 100 messages to delete for a business account; the Bot API server refuses more than 100 message_ids of delete_business_messages itself ("Too many message identifiers specified"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TooManyMessagesIdentifiersSpecified(BadRequest)
```

## `TooManyMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “too many messages to forward”: Telegram sends “Bad Request: too many messages to forward” (the error catalogue).

What to do: tdlib got more messages to forward at once than it takes; the Bot API server refuses more than 100 message_ids itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TooManyMessagesToForward(BadRequest)
```

## `TooManyMessagesToSendAsAlbum`

Error (tgforge.errors). `error_code` 400 with a description containing “too many messages to send as an album”: Telegram sends “Bad Request: too many messages to send as an album” (the error catalogue).

What to do: send_media_group got more than 10 items: an album holds 2-10 of them, so send the rest with another call.

```python
class TooManyMessagesToSendAsAlbum(BadRequest)
```

## `TooManyRequests`

Error (tgforge.errors). `error_code` 429: flood control; `retry_after` says how many seconds to wait.

What to do: Wait retry_after seconds before repeating the request and send less often to this chat.

```python
class TooManyRequests(TelegramError)
```

## `TooManyUserIdentifiersSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many user identifiers specified”: Telegram sends “Bad Request: too many user identifiers specified” (the error catalogue).

What to do: added_user_ids of set_managed_bot_access_settings has more than 10 items: pass up to 10 user ids besides the bot's owner.

```python
class TooManyUserIdentifiersSpecified(BadRequest)
```

## `TopicClosed`

Error (tgforge.errors). `error_code` 400 with a description containing “topic_closed”: Telegram sends “Bad Request: TOPIC_CLOSED” (the error catalogue).

What to do: The forum topic of message_thread_id is closed (TOPIC_CLOSED): a bot that is an administrator with can_manage_topics can reopen it with reopen_forum_topic; otherwise send to another topic.

```python
class TopicClosed(BadRequest)
```

## `TopicHasNoDrafts`

Error (tgforge.errors). `error_code` 400 with a description containing “topic has no drafts”: Telegram sends “Bad Request: topic has no drafts” (the error catalogue).

What to do: Only tdlib's own reload of a saved chat draft gives this (a draft in a topic that can't hold one), which answers no request, and bots save no drafts, so the Bot API never returns it.

```python
class TopicHasNoDrafts(BadRequest)
```

## `TopicNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “topic not found”: Telegram sends “Bad Request: topic not found” (the error catalogue).

What to do: direct_messages_topic_id names no topic of this channel's direct messages chat (gone, or of another chat): take it from Message.direct_messages_topic.topic_id of a message in that chat.

```python
class TopicNotFound(BadRequest)
```

## `TopicNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “topic_not_modified”: Telegram sends “Bad Request: TOPIC_NOT_MODIFIED” (the error catalogue).

What to do: The topic already is as the request asks (TOPIC_NOT_MODIFIED), as when edit_forum_topic gets the topic's current name and icon: skip a call that would change nothing, or ignore this error.

```python
class TopicNotModified(BadRequest)
```

## `TotalPriceIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “total price is too big”: Telegram sends “Bad Request: total price is too big” (the error catalogue).

What to do: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to over 999999999999 in the smallest units of the currency: lower them.

```python
class TotalPriceIsTooBig(BadRequest)
```

## `TotalPriceMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “total price must be positive”: Telegram sends “Bad Request: total price must be positive” (the error catalogue).

What to do: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to 0 or less (a negative amount, such as a discount, outweighs the rest): make their sum positive.

```python
class TotalPriceMustBePositive(BadRequest)
```

## `TrendingStickerSetsWereUpdated`

Error (tgforge.errors). `error_code` 400 with a description containing “trending sticker sets were updated”: Telegram sends “Bad Request: trending sticker sets were updated” (the error catalogue).

What to do: tdlib's list of trending sticker sets changed while more of it was being loaded; only user accounts ask for that list, and tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

```python
class TrendingStickerSetsWereUpdated(BadRequest)
```

## `TriedToSendTooManyStoriesAboveDailyLimit`

Error (tgforge.errors). `error_code` 400 with a description containing “tried to send too many stories above daily limit”: Telegram sends “Bad Request: tried to send too many stories above daily limit” (the error catalogue).

What to do: tdlib gives each story it posts a temporary identifier, counted per chat since the Bot API server started, and ran out of them after about 147 million stories posted for the same business account; the count starts again when the Bot API server restarts.

```python
class TriedToSendTooManyStoriesAboveDailyLimit(BadRequest)
```

## `TypeMustBeNonNull`

Error (tgforge.errors). `error_code` 400 with a description containing “type must be non-null”: Telegram sends “Bad Request: type must be non-null” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, without the type of that sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TypeMustBeNonNull(BadRequest)
```

## `UnallowedCharactersInStartParameterAreUsed`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed characters in start_parameter are used”: Telegram sends “Bad Request: unallowed characters in start_parameter are used” (the error catalogue).

What to do: The start_parameter of answer_inline_query's InlineQueryResultsButton may contain only A-Z, a-z, 0-9, _ and -: encode other data, e.g. with base64.urlsafe_b64encode and the trailing "=" stripped.

```python
class UnallowedCharactersInStartParameterAreUsed(BadRequest)
```

## `UnallowedChatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed chat specified”: Telegram sends “Bad Request: unallowed chat specified” (the error catalogue).

What to do: tdlib was asked for the Telegram Stars of a chat that is neither a user nor a channel; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnallowedChatSpecified(BadRequest)
```

## `UnallowedDocumentMimeType`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed document mime type”: Telegram sends “Bad Request: unallowed document MIME type” (the error catalogue).

What to do: An InlineQueryResultDocument given by document_url has a mime_type other than "application/pdf" or "application/zip", the only files Telegram sends by URL in inline mode: fix mime_type, or send another kind of file as an InlineQueryResultCachedDocument with the file_id of an uploaded copy.

```python
class UnallowedDocumentMimeType(BadRequest)
```

## `UnallowedInlineMessageContentType`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed inline message content type”: Telegram sends “Bad Request: unallowed inline message content type” (the error catalogue).

What to do: tdlib got an inline query result whose message is a kind it can't send for that result; the Bot API server builds only the kinds tdlib takes (the InputMessageContent types and the result's own media), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnallowedInlineMessageContentType(BadRequest)
```

## `UnallowedMediaSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed media specified”: Telegram sends “Bad Request: unallowed media specified” (the error catalogue).

What to do: tdlib got rich message media of a kind it does not take; the Bot API server builds only photos, videos, animations, audio, documents and voice notes there (another type is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnallowedMediaSpecified(BadRequest)
```

## `UnallowedMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed message content specified”: Telegram sends “Bad Request: unallowed message content specified” (the error catalogue).

What to do: Content went where that kind isn't allowed: an ephemeral message (ephemeral_message_parameters) holds only text, rich, photo, video, animation, audio, document, sticker, voice, video note, location, venue and contact content; forward_message or copy_message through bot.call() with business_connection_id or as an ephemeral callback answer is refused too. Otherwise check the new media of an edit.

```python
class UnallowedMessageContentSpecified(BadRequest)
```

## `UnallowedVideoMimeType`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed video mime type”: Telegram sends “Bad Request: unallowed video MIME type” (the error catalogue).

What to do: An InlineQueryResultVideo given by video_url has a mime_type other than "video/mp4" or "text/html" (a page with an embedded player): fix mime_type, or send the video as an InlineQueryResultCachedVideo with the file_id of an uploaded copy.

```python
class UnallowedVideoMimeType(BadRequest)
```

## `Unauthorized`

Error (tgforge.errors). `error_code` 401: the bot token is not accepted.

What to do: The token is wrong or was revoked: copy the current token from @BotFather.

```python
class Unauthorized(TelegramError)
```

## `UnclosedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unclosed end tag at byte offset …”, or that text alone (the error catalogue).

What to do: A closing HTML tag is cut off before its ">": finish it (</b>), or escape "<" as &lt; where it is plain text.

```python
class UnclosedEndTagAtByteOffset(CantParseEntities)
```

## `UnclosedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed start tag”, the text of `CantParseEntities` around “Bad Request: unclosed start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML start tag with attributes is cut off before its ">" (a missing quote or bracket): finish it, e.g. <a href="https://example.com">.

```python
class UnclosedStartTag(CantParseEntities)
```

## `UnclosedStartTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unclosed start tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unclosed start tag at byte offset …”, or that text alone (the error catalogue).

What to do: An opening HTML tag is cut off before its ">": finish it, or escape "<" as &lt; (and ">" as &gt;) where the text means them literally.

```python
class UnclosedStartTagAtByteOffset(CantParseEntities)
```

## `UnexpectedConversionType`

Error (tgforge.errors). `error_code` 400 with a description containing “unexpected conversion type”: Telegram sends “Bad Request: unexpected conversion type” (the error catalogue).

What to do: The file_id is one of a thumbnail tdlib generates itself, naming a conversion tdlib does not take (only its map and audio cover thumbnails): pass such a file_id exactly as received; this one was changed or made elsewhere.

```python
class UnexpectedConversionType(BadRequest)
```

## `UnexpectedEndOfNameTokenAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unexpected end of name token at byte offset”, the text of `CantParseEntities` around “Bad Request: unexpected end of name token at byte offset …”, or that text alone (the error catalogue).

What to do: An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values.

```python
class UnexpectedEndOfNameTokenAtByteOffset(CantParseEntities)
```

## `UnexpectedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unexpected end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unexpected end tag at byte offset …”, or that text alone (the error catalogue).

What to do: A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it.

```python
class UnexpectedEndTagAtByteOffset(CantParseEntities)
```

## `UnexpectedMediaType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …unexpected media type”, the text of `CantParseInputRichBlock` around “Bad Request: unexpected media type "…" for block "…"” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The media of a media block of an InputRichMessage has a type other than the block's: an InputRichBlockPhoto takes an InputMediaPhoto, an InputRichBlockVideo an InputMediaVideo, and so on, and the type of an InputMediaVoiceNote must be "voice_note". Pass the InputMedia class of the block. In a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class UnexpectedMediaType(CantParseInputRichBlock)
```

## `UnknownChatIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown chat identifier specified”: Telegram sends “Bad Request: unknown chat identifier specified” (the error catalogue).

What to do: A chat given as a sender (actor_chat_id of delete_message_reaction or delete_all_message_reactions) is not a chat the bot knows: take the id from an update, e.g. MessageReactionUpdated.actor_chat.id.

```python
class UnknownChatIdentifierSpecified(BadRequest)
```

## `UnknownGenerationId`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown generation_id”: Telegram sends “Bad Request: unknown generation_id” (the error catalogue).

What to do: Only tdlib's file generation requests give this (a generation_id tdlib does not know); the Bot API server calls finishFileGeneration only to refuse a generation tdlib starts, answering no request, so the Bot API never returns it.

```python
class UnknownGenerationId(BadRequest)
```

## `UnknownProfilePhotoIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown profile photo id specified”: Telegram sends “Bad Request: unknown profile photo ID specified” (the error catalogue).

What to do: Only a user account making one of its previous profile photos the main one again gives this, for a photo id tdlib does not know; tdlib refuses a previous photo from a bot first (CantUseInputChatPhotoPrevious), so no Bot API method is known to cause it.

```python
class UnknownProfilePhotoIdSpecified(BadRequest)
```

## `UnknownProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown profile photo identifier specified”: Telegram sends “Bad Request: unknown profile photo identifier specified” (the error catalogue).

What to do: tdlib got, as a chat's new photo, the id of a previous profile photo it does not know; set_chat_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnknownProfilePhotoIdentifierSpecified(BadRequest)
```

## `UnknownUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unknown user identifier specified”: Telegram sends “Bad Request: unknown user identifier specified” (the error catalogue).

What to do: The user_id names a user the bot has not met, so Telegram cannot resolve it: use the id of a user from an update the bot received (a message, a reaction), as an int.

```python
class UnknownUserIdentifierSpecified(BadRequest)
```

## `UnmatchedEndTagAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unmatched end tag at byte offset”, the text of `CantParseEntities` around “Bad Request: unmatched end tag at byte offset …, expected "</…>", found "</…>"”, or that text alone (the error catalogue).

What to do: HTML tags are closed in the wrong order: close the most recently opened tag first (<b><i>x</i></b>, not <b><i>x</b></i>).

```python
class UnmatchedEndTagAtByteOffset(CantParseEntities)
```

## `UnsupportedCallbackQueryModeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported callback query mode specified”: Telegram sends “Bad Request: unsupported callback query mode specified” (the error catalogue).

What to do: callback_query_mode of set_my_settings is none of "default", "auto" and "inline" (the Bot API server compares them case-sensitively, and an empty str fails too): pass one of them, or leave callback_query_mode out to keep the current mode.

```python
class UnsupportedCallbackQueryModeSpecified(BadRequest)
```

## `UnsupportedParseMode`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported parse_mode”: Telegram sends “Bad Request: unsupported parse_mode” (the error catalogue).

What to do: A parse_mode (question_parse_mode, explanation_parse_mode, text_parse_mode and the like too, or the default of Bot(parse_mode=…)) is none of "HTML", "MarkdownV2" and "Markdown" (the Bot API server ignores their case; "none" or an empty str means no parse mode) while its text is not empty: pass one of them, such as parse_mode="HTML". Inside the text of an object the server parses (the caption of an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

```python
class UnsupportedParseMode(BadRequest)
```

## `UnsupportedPollTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported poll type specified”: Telegram sends “Bad Request: unsupported poll type specified” (the error catalogue).

What to do: type of send_poll is neither "regular" nor "quiz" (the Bot API server compares them case-sensitively): pass one of them, or leave type out for a regular poll.

```python
class UnsupportedPollTypeSpecified(BadRequest)
```

## `UnsupportedRichTextType`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …unsupported rich text type”, the text of `CantParseInputRichBlock` around “Bad Request: unsupported rich text type” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A RichText given as an object has a type that is no RichText type. The RichText classes send their type themselves, so a hand-built dict was sent (bot.call()): pass a str, a list, or one of the RichText classes, such as RichTextBold. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class UnsupportedRichTextType(CantParseInputRichBlock)
```

## `UnsupportedStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: unsupported start tag”, the text of `CantParseEntities` around “Bad Request: unsupported start tag "…" at byte offset …”, or that text alone (the error catalogue).

What to do: The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "<" as &lt;.

```python
class UnsupportedStartTag(CantParseEntities)
```

## `UnsupportedStickerTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported sticker type specified”: Telegram sends “Bad Request: unsupported sticker type specified” (the error catalogue).

What to do: sticker_type of create_new_sticker_set is none of "regular", "mask" and "custom_emoji" (the Bot API server compares them case-sensitively): pass one of them, or leave sticker_type out for regular stickers.

```python
class UnsupportedStickerTypeSpecified(BadRequest)
```

## `UnsupportedTargetChatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unsupported target chat specified”: Telegram sends “Bad Request: unsupported target chat specified” (the error catalogue).

What to do: tdlib got a switch-inline button whose target is an internal link, which tdlib refuses; the Bot API server never builds such a button, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class UnsupportedTargetChatSpecified(BadRequest)
```

## `UnsupportedTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: …unsupported type specified”, the text of `CantParseBotCommandScope` around “Bad Request: unsupported type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of scope of set_my_commands, get_my_commands or delete_my_commands is no BotCommandScope type. The BotCommandScope classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them, such as BotCommandScopeAllGroupChats(). A MessageEntity of an unknown type gets the same text inside "Can't parse MessageEntity: …", which raises CantParseMessageEntity.

```python
class UnsupportedTypeSpecified(CantParseBotCommandScope)
```

## `UrlMustBeInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “url must be in utf-8”: Telegram sends “Bad Request: URL must be in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so an HTTP URL given as a file arrived as JSON text written outside tgforge: an object holding it (an InputMedia, an InputPaidMedia, an InputSticker, ...) passed as a str, e.g. made with json.dumps, whose URL holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass the objects, or a URL of plain text. For a method's own file parameter, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class UrlMustBeInUtf8(BadRequest)
```

## `UseDraftMessageContentInputRichMessageInsteadOf`

Error (tgforge.errors). `error_code` 400 with a description containing “use draftmessagecontentinputrichmessage instead of draftmessagecontentrichmessage”: Telegram sends “Bad Request: use draftMessageContentInputRichMessage instead of draftMessageContentRichMessage” (the error catalogue).

What to do: Only saving a chat draft of a user account (tdlib's setChatDraftMessage) with a received rich message gives this, a request tdlib refuses to bots, so no Bot API method is known to cause it.

```python
class UseDraftMessageContentInputRichMessageInsteadOf(BadRequest)
```
