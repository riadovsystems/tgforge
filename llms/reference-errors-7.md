# Errors (7)

## `InvalidProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile photo identifier specified”: Telegram sends “Bad Request: invalid profile photo identifier specified” (the error catalogue).

What to do: tdlib got a previous profile photo as a chat's new photo and could not use that photo's file; set_chat_photo takes only a new upload (a file_id or URL gets "Photo must be uploaded as an InputFile" first), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidProfilePhotoIdentifierSpecified(BadRequest)
```

## `InvalidProfilePhotoTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile photo type specified”: Telegram sends “Bad Request: invalid profile photo type specified” (the error catalogue).

What to do: The type of photo of set_my_profile_photo or set_business_account_profile_photo is neither "static" nor "animated". InputProfilePhotoStatic and InputProfilePhotoAnimated send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them.

```python
class InvalidProfilePhotoTypeSpecified(BadRequest)
```

## `InvalidProfileTabSpecifiedForChat`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile tab specified for the chat”: Telegram sends “Bad Request: invalid profile tab specified for the chat” (the error catalogue).

What to do: tdlib got a profile tab this chat can't show; only user accounts choose the tabs of a profile and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

```python
class InvalidProfileTabSpecifiedForChat(BadRequest)
```

## `InvalidQueryResultSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid query result specified”: Telegram sends “Bad Request: invalid query result specified” (the error catalogue).

What to do: result of answer_chat_join_request_query is none of "approve", "decline" and "queue" (the Bot API server ignores their case and surrounding spaces): pass one of them.

```python
class InvalidQueryResultSpecified(BadRequest)
```

## `InvalidRandomId`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid random_id”: Telegram sends “Bad Request: invalid random_id” (the error catalogue).

What to do: Only an incoming secret chat message with a zero random_id gives this, inside tdlib and not as the answer to any request (bots have no secret chats), so the Bot API never returns it.

```python
class InvalidRandomId(BadRequest)
```

## `InvalidReactionTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse reactiontype: …invalid reaction type specified”, the text of `CantParseReactionType` around “Bad Request: invalid reaction type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A ReactionType in reaction of set_message_reaction is not one a bot can set: the Bot API server takes only ReactionTypeEmoji and ReactionTypeCustomEmoji (so a ReactionTypePaid is refused), and tdlib refuses an empty emoji. Use ReactionTypeEmoji with one of the emoji the Bot API lists, or ReactionTypeCustomEmoji with the custom_emoji_id of an existing custom emoji. In a suggested reaction area of post_story or edit_story the same refusal comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea, the outermost wrapper.

```python
class InvalidReactionTypeSpecified(CantParseReactionType)
```

## `InvalidReactionsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid reactions specified”: Telegram sends “Bad Request: invalid reactions specified” (the error catalogue).

What to do: Only tdlib's setChatAvailableReactions gives this (a reaction a chat can't allow); the Bot API server never sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidReactionsSpecified(BadRequest)
```

## `InvalidReceiverUserIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid receiver_user_id specified”: Telegram sends “Bad Request: invalid receiver_user_id specified” (the error catalogue).

What to do: receiver_user_id of edit_ephemeral_message_text, edit_ephemeral_message_media, edit_ephemeral_message_caption, edit_ephemeral_message_reply_markup or delete_ephemeral_message is missing, 0, negative or no integer: pass the id of the user who received the ephemeral message. A send method also reads a top-level receiver_user_id, which its docs don't list (only bot.call() sends it), with the same check: give the receiver in ephemeral_message_parameters instead, as EphemeralMessageParameters(receiver_user_id=user.id).

```python
class InvalidReceiverUserIdSpecified(BadRequest)
```

## `InvalidRemoteFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid remote file identifier”: Telegram sends “Bad Request: invalid remote file identifier” (the error catalogue).

What to do: The file_id decodes, but its format version is one this Bot API server's tdlib does not know: pass a file_id this Bot API server itself gave (one from a newer server, e.g. the cloud one used with an older local server, is not taken), not cut or edited, or upload the file with InputFile.

```python
class InvalidRemoteFileIdentifier(BadRequest)
```

## `InvalidResultReceived`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid result received”: Telegram sends “Bad Request: invalid result received” (the error catalogue).

What to do: tdlib could not find the new topic in Telegram's answer to create_forum_topic, yet the topic may exist: before creating it again, check for its forum_topic_created service message, so as not to make it twice.

```python
class InvalidResultReceived(BadRequest)
```

## `InvalidRichMessageFileIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid rich message file identifier specified”: Telegram sends “Bad Request: invalid rich message file identifier specified” (the error catalogue).

What to do: An InputRichMessageMedia.id is not usable: give each 1-64 characters of A-Z, a-z, 0-9, _ and -, the same id as in the tg://photo?id= (video, document, audio) link of the html or markdown.

```python
class InvalidRichMessageFileIdentifierSpecified(BadRequest)
```

## `InvalidRichTextSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …invalid rich text specified”, the text of `CantParseInputRichBlock` around “Bad Request: invalid rich text specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A RichText is a number or a boolean: a RichText is a str, a list of RichText, or one of the RichText classes, such as RichTextBold(text="Note"). In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class InvalidRichTextSpecified(CantParseInputRichBlock)
```

## `InvalidSectionHeadingSizeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid section heading size specified”: Telegram sends “Bad Request: invalid section heading size specified” (the error catalogue).

What to do: size of an InputRichBlockSectionHeading of a rich message is outside 1-6: pass 1 (the largest) to 6 (the smallest).

```python
class InvalidSectionHeadingSizeSpecified(BadRequest)
```

## `InvalidSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid send date specified”: Telegram sends “Bad Request: invalid send date specified” (the error catalogue).

What to do: tdlib got a scheduled send date that is not valid; the Bot API server sends every message without a schedule (a suggested post's send_date takes another path), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidSendDateSpecified(BadRequest)
```

## `InvalidShareDenominatorSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid share denominator specified”: Telegram sends “Bad Request: invalid share denominator specified” (the error catalogue).

What to do: inline_feedback_share_denominator of set_my_settings must be 1, 10, 100 or 1000 (the bot receives one chosen inline result out of that many), or 0 to stop receiving chosen inline results.

```python
class InvalidShareDenominatorSpecified(BadRequest)
```

## `InvalidStickerEmojis`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid sticker emojis”: Telegram sends “Bad Request: invalid sticker emojis” (the error catalogue).

What to do: Telegram's servers refused an emoji of the sticker (STICKER_EMOJI_INVALID) that the Bot API server had accepted as a Unicode emoji: replace that emoji in the emoji_list of the InputSticker or of set_sticker_emoji_list.

```python
class InvalidStickerEmojis(BadRequest)
```

## `InvalidStickerFormatSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid sticker format specified”: Telegram sends “Bad Request: invalid sticker format specified” (the error catalogue).

What to do: sticker_format of upload_sticker_file, or format of set_sticker_set_thumbnail, is none of "static", "animated" and "video" (the Bot API server compares them case-sensitively and also accepts "auto"; an empty format of set_sticker_set_thumbnail means "auto", an empty sticker_format of upload_sticker_file fails): pass one of them. The format of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class InvalidStickerFormatSpecified(BadRequest)
```

## `InvalidStickerSetNameIsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid sticker set name is specified”: Telegram sends “Bad Request: invalid sticker set name is specified” (the error catalogue).

What to do: Telegram refused the sticker set name (PACK_SHORT_NAME_INVALID): the name of create_new_sticker_set can contain only English letters, digits and underscores, must begin with a letter, can't contain consecutive underscores, must end in "_by_<bot_username>" and is 1-64 characters long.

```python
class InvalidStickerSetNameIsSpecified(BadRequest)
```

## `InvalidStoryActivePeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story active period specified”: Telegram sends “Bad Request: invalid story active period specified” (the error catalogue).

What to do: post_story or repost_story got an active_period other than 21600, 43200, 86400 or 172800 seconds (6, 12, 24 or 48 hours): pass one of these.

```python
class InvalidStoryActivePeriodSpecified(BadRequest)
```

## `InvalidStoryAlbumIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story album identifier specified”: Telegram sends “Bad Request: invalid story album identifier specified” (the error catalogue).

What to do: tdlib got a story album identifier that is not valid; the Bot API server adds the stories it posts to no album, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidStoryAlbumIdentifierSpecified(BadRequest)
```

## `InvalidStoryAreaTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputstoryarea: …invalid story area type specified”, the text of `CantParseInputStoryArea` around “Bad Request: invalid story area type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of a StoryArea (areas of post_story or edit_story) is an object whose type is none of "location", "suggested_reaction", "link", "weather" and "unique_gift". The StoryAreaType classes send their type themselves, so a hand-built dict was sent (bot.call()): pass one of them.

```python
class InvalidStoryAreaTypeSpecified(CantParseInputStoryArea)
```

## `InvalidStoryContentTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story content type specified”: Telegram sends “Bad Request: invalid story content type specified” (the error catalogue).

What to do: The type of content of post_story or edit_story is neither "photo" nor "video". InputStoryContentPhoto and InputStoryContentVideo send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them.

```python
class InvalidStoryContentTypeSpecified(BadRequest)
```

## `InvalidStoryIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story identifier specified”: Telegram sends “Bad Request: invalid story identifier specified” (the error catalogue).

What to do: delete_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0): pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

```python
class InvalidStoryIdentifierSpecified(BadRequest)
```

## `InvalidStoryToRepostSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid story to repost specified”: Telegram sends “Bad Request: invalid story to repost specified” (the error catalogue).

What to do: repost_story's story can't be reposted as given: from_chat_id is not the chat of a user (the source business account) the bot can reach, or from_story_id is 0 or less. telegram-bot-api, the open-source Bot API server, reads that id from a parameter named story_id instead of the documented from_story_id; tgforge sends it under both names, so this error means a wrong from_chat_id or from_story_id: pass the source account's chat id and the id of a story the bot posted or reposted there, as post_story or repost_story returned it.

```python
class InvalidStoryToRepostSpecified(BadRequest)
```

## `InvalidSubscriptionPricingSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid subscription pricing specified”: Telegram sends “Bad Request: invalid subscription pricing specified” (the error catalogue).

What to do: create_chat_subscription_invite_link got a subscription_period or subscription_price that is missing, zero or negative: pass subscription_period=2592000 (30 days) and a positive subscription_price.

```python
class InvalidSubscriptionPricingSpecified(BadRequest)
```

## `InvalidSuggestedPostPriceCurrencySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid suggested post price currency specified”: Telegram sends “Bad Request: invalid suggested post price currency specified” (the error catalogue).

What to do: The currency of the price of suggested_post_parameters is neither "XTR" nor "TON" (the Bot API server compares them case-sensitively): pass a SuggestedPostPrice with currency "XTR" and an amount in Telegram Stars, or "TON" and an amount in nanograms.

```python
class InvalidSuggestedPostPriceCurrencySpecified(BadRequest)
```

## `InvalidSupergroupIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid supergroup identifier”: Telegram sends “Bad Request: invalid supergroup identifier” (the error catalogue).

What to do: tdlib got a supergroup or channel id that is not a valid one: pass the chat's id exactly as an update gave it (a supergroup's or channel's starts with -100), never one made by hand.

```python
class InvalidSupergroupIdentifier(BadRequest)
```

## `InvalidTableCellColspanSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid table cell colspan specified”: Telegram sends “Bad Request: invalid table cell colspan specified” (the error catalogue).

What to do: colspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of columns the cell spans, or leave it out for one.

```python
class InvalidTableCellColspanSpecified(BadRequest)
```

## `InvalidTableCellRowspanSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid table cell rowspan specified”: Telegram sends “Bad Request: invalid table cell rowspan specified” (the error catalogue).

What to do: rowspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of rows the cell spans, or leave it out for one.

```python
class InvalidTableCellRowspanSpecified(BadRequest)
```

## `InvalidTgEmojiOrTgTimeUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: invalid tg://emoji or tg://time url specified”, the text of `CantParseEntities` around “Bad Request: invalid tg://emoji or tg://time URL specified”, or that text alone (the error catalogue).

What to do: A tg://emoji or tg://time link is malformed: after "!", [text] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &format= and a format if needed), as valid numbers.

```python
class InvalidTgEmojiOrTgTimeUrlSpecified(CantParseEntities)
```

## `InvalidTopicIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid topic identifier specified”: Telegram sends “Bad Request: invalid topic identifier specified” (the error catalogue).

What to do: tdlib got a forum topic id that is not valid for the message's topic; the Bot API server checks message_thread_id itself first (MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidTopicIdentifierSpecified(BadRequest)
```

## `InvalidUserIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user_id specified”: Telegram sends “Bad Request: invalid user_id specified” (the error catalogue).

What to do: user_id of a method that takes one (ban_chat_member, get_chat_member, restrict_chat_member, promote_chat_member, get_user_profile_photos, upload_sticker_file, set_game_score, …) is missing (tgforge leaves out a None), 0, negative or no integer, or send_gift got neither chat_id nor user_id; delete_message_reaction and delete_all_message_reactions check a user_id only when one is given. A BotCommandScopeChatMember's user_id of 0 or less gets the same text inside "Can't parse BotCommandScope: …", which raises CantParseBotCommandScope. Pass the user's positive id, such as message.from_user.id.

```python
class InvalidUserIdSpecified(BadRequest)
```

## `InvalidUserIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier”: Telegram sends “Bad Request: invalid user identifier” (the error catalogue).

What to do: tdlib got a user id that is not a valid one: pass a user's id (a positive int, the id of a User from an update), never a chat's negative id or a number made by hand.

```python
class InvalidUserIdentifier(BadRequest)
```

## `InvalidUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier specified”: Telegram sends “Bad Request: invalid user identifier specified” (the error catalogue).

What to do: A user id is not a valid user identifier: an item of added_user_ids (set_managed_bot_access_settings) is 0 or negative, or a user_id is above any user id Telegram uses (as in delete_message_reaction): pass User.id as an int, as received in an update.

```python
class InvalidUserIdentifierSpecified(BadRequest)
```

## `InvalidVerticalAlignmentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …invalid vertical alignment specified”, the text of `CantParseInputRichBlock` around “Bad Request: invalid vertical alignment specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The valign of a RichBlockTableCell in a block of an InputRichMessage is none of "top", "middle" and "bottom" (the Bot API server compares them case-sensitively): pass one of them. The text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class InvalidVerticalAlignmentSpecified(CantParseInputRichBlock)
```

## `InvalidVideoDurationSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid video duration specified”: Telegram sends “Bad Request: invalid video duration specified” (the error catalogue).

What to do: The duration of an InputStoryContentVideo (post_story, edit_story) is negative or above 60 seconds: pass the video's precise duration, 0-60, or leave it out.

```python
class InvalidVideoDurationSpecified(BadRequest)
```

## `InvalidWebhookUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid webhook url specified”: Telegram sends “Bad Request: invalid webhook URL specified” (the error catalogue).

What to do: The Bot API server can't parse set_webhook's url: a scheme other than https:// or http://, an empty host, a port outside 1-65535, or a character not allowed in the host name, such as a space. Give a full URL such as "https://example.com/webhook".

```python
class InvalidWebhookUrlSpecified(BadRequest)
```

## `InvalidWidgetIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid widget identifier specified”: Telegram sends “Bad Request: invalid widget identifier specified” (the error catalogue).

What to do: The widget_id of send_shared_widget, edit_shared_widget_data or InputSharedWidgetMessageContent is empty, 0 or not a number: pass the id of a shared widget the bot created, as in Message.widget.id or the widget_id of a WidgetQuery or SharedWidgetQuery.

```python
class InvalidWidgetIdentifierSpecified(BadRequest)
```

## `InvalidWidgetSizeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid widget size specified”: Telegram sends “Bad Request: invalid widget size specified” (the error catalogue).

What to do: tdlib got a widget of negative width or height; the Bot API server turns a negative width or height of send_widget or InputWidgetMessageContent into 0, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidWidgetSizeSpecified(BadRequest)
```

## `InviteLinkMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “invite link must be non-empty”: Telegram sends “Bad Request: invite link must be non-empty” (the error catalogue).

What to do: edit_chat_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link got an empty invite_link: pass the ChatInviteLink.invite_link of a link the bot created.

```python
class InviteLinkMustBeNonEmpty(BadRequest)
```

## `InviteRequestDeclined`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_declined”: Telegram sends “Bad Request: INVITE_REQUEST_DECLINED” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_DECLINED: an administrator declined the request to join. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

```python
class InviteRequestDeclined(BadRequest)
```

## `InviteRequestSent`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_sent”: Telegram sends “Bad Request: INVITE_REQUEST_SENT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_SENT: the join waits for an administrator's approval. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

```python
class InviteRequestSent(BadRequest)
```

## `InvoiceBotStartParameterMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice bot start parameter must be encoded in utf-8”: Telegram sends “Bad Request: invoice bot start parameter must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the start_parameter of send_invoice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceBotStartParameterMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceCurrencyMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice currency must be encoded in utf-8”: Telegram sends “Bad Request: invoice currency must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the currency of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent currency holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a currency of plain text. For the currency of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceCurrencyMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceDescriptionMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice description must be encoded in utf-8”: Telegram sends “Bad Request: invoice description must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the description of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent description holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a description of plain text. For the description of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceDescriptionMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice must be non-empty”: Telegram sends “Bad Request: invoice must be non-empty” (the error catalogue).

What to do: tdlib got an invoice message without its invoice; the Bot API server always builds one for send_invoice, create_invoice_link and an InputInvoiceMessageContent, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvoiceMustBeNonEmpty(BadRequest)
```

## `InvoicePhotoUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice photo url must be encoded in utf-8”: Telegram sends “Bad Request: invoice photo URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the photo_url of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent photo_url holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a photo_url of plain text. For the photo_url of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoicePhotoUrlMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceProviderDataMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice provider data must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider data must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the provider_data of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent provider_data holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a provider_data of plain text. For the provider_data of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceProviderDataMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceProviderTokenMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice provider token must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider token must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the provider_token of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent provider_token holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a provider_token of plain text. For the provider_token of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceProviderTokenMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceTermsOfServiceUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice terms of service url must be encoded in utf-8”: Telegram sends “Bad Request: invoice terms of service URL must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the terms of service URLs of an invoice, which the Bot API server always sends empty (no Bot API method has such a parameter), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvoiceTermsOfServiceUrlMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice title must be encoded in utf-8”: Telegram sends “Bad Request: invoice title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent title holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a title of plain text. For the title of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceTitleMustBeEncodedInUtf8(BadRequest)
```

## `IsReservedAndMustBeEscapedWithPreceding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: …is reserved and must be escaped with the preceding '\”, the text of `CantParseEntities` around “Bad Request: character '…' is reserved and must be escaped with the preceding '\'”, or that text alone (the error catalogue).

What to do: In MarkdownV2 the characters _*[]()~`>#+-=|{}.! must be escaped with "\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

```python
class IsReservedAndMustBeEscapedWithPreceding(CantParseEntities)
```

## `IsUnsupportedForInlineQueryResult`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inlinequeryresult: …is unsupported for the inline query result”, the text of `CantParseInlineQueryResult` around “Bad Request: type "…" is unsupported for the inline query result” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of an inline query result is none of the InlineQueryResult types (article, audio, contact, document, game, gif, location, mpeg4_gif, photo, sticker, venue, video, voice; case ignored): result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (sent alone), or an item of results of answer_inline_query (inside "Can't parse InlineQueryResult: …"), this class both ways. The InlineQueryResult classes send their type themselves, so a hand-built dict was sent (bot.call()): pass one of them.

```python
class IsUnsupportedForInlineQueryResult(CantParseInlineQueryResult)
```

## `JoinGuardTimeout`

Error (tgforge.errors). `error_code` 400 with a description containing “join_guard_timeout”: Telegram sends “Bad Request: JOIN_GUARD_TIMEOUT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with JOIN_GUARD_TIMEOUT. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

```python
class JoinGuardTimeout(BadRequest)
```

## `KeyboardButtonMustBeStringOrObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse keyboardbutton: …keyboardbutton must be a string or an object”, the text of `CantParseReplyKeyboardButton` around “Bad Request: keyboardButton must be a String or an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of a row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is neither a str nor a JSON object (a number, None, or a list: rows nested once too often): pass rows of KeyboardButton objects, such as ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Yes")]]). button of save_prepared_keyboard_button gets the same text inside "Can't parse keyboard button: …", which raises CantParsePreparedKeyboardButton.

```python
class KeyboardButtonMustBeStringOrObject(CantParseReplyKeyboardButton)
```

## `KeyboardButtonTextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button text must be encoded in utf-8”: Telegram sends “Bad Request: keyboard button text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of a reply keyboard button arrived as JSON text written outside tgforge: reply_markup, or button of save_prepared_keyboard_button, passed as a str, e.g. made with json.dumps, whose text holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ReplyKeyboardMarkup and KeyboardButton objects, or plain text as its text.

```python
class KeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

## `KeyboardButtonTextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button text must be non-empty”: Telegram sends “Bad Request: keyboard button text must be non-empty” (the error catalogue).

What to do: The text of a reply keyboard button is empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters), or empty with an icon_custom_emoji_id set (a button with an empty text and no icon is left out without an error), or the button of save_prepared_keyboard_button has an empty text: give the button a visible text.

```python
class KeyboardButtonTextMustBeNonEmpty(BadRequest)
```

## `KeyboardButtonWebApp`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button web app”: Telegram sends “Bad Request: keyboard button Web App …” (the error catalogue).

What to do: The web_app.url of a reply keyboard button (a KeyboardButton, or the button of save_prepared_keyboard_button) is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

```python
class KeyboardButtonWebApp(BadRequest)
```

## `KeywordMustBeString`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker: …keyword must be a string”, the text of `CantParseSticker` around “Bad Request: keyword must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of keywords is not a str (a number or None, for example): in set_sticker_keywords (sent alone) and in the InputSticker of add_sticker_to_set or replace_sticker_in_set (inside "Can't parse sticker: …") this class, in create_new_sticker_set CantParseInputSticker. Pass a list of str, such as ["cat"].

```python
class KeywordMustBeString(CantParseSticker)
```

## `KeywordsMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “keywords must be encoded in utf-8”: Telegram sends “Bad Request: keywords must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the keywords of an InputSticker arrived as JSON text written outside tgforge: sticker of add_sticker_to_set or replace_sticker_in_set, or stickers of create_new_sticker_set, passed as a str, e.g. made with json.dumps, whose keywords hold a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8 (keywords of set_sticker_keywords with such an escape raise StringsMustBeEncodedInUtf8 instead). Pass InputSticker objects, or keywords of plain text.

```python
class KeywordsMustBeEncodedInUtf8(BadRequest)
```

## `LabeledPriceLabelMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse labeledprice: …labeledprice label must be non-empty”, the text of `CantParseLabeledPrice` around “Bad Request: labeledPrice label must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) has an empty label: give each LabeledPrice a label, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

```python
class LabeledPriceLabelMustBeNonEmpty(CantParseLabeledPrice)
```

## `LabeledPriceMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse labeledprice: …labeledprice must be an object”, the text of `CantParseLabeledPrice` around “Bad Request: labeledPrice must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no JSON object (an int amount alone, for example): pass LabeledPrice objects, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

```python
class LabeledPriceMustBeObject(CantParseLabeledPrice)
```

## `LanguageMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “language must be encoded in utf-8”: Telegram sends “Bad Request: language must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the language of an InputRichBlockPreformatted arrived as JSON text written outside tgforge: the parameter holding the rich message (rich_message, or an InputRichMessageContent in results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose language holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichBlockPreformatted objects, or a language of plain text.

```python
class LanguageMustBeEncodedInUtf8(BadRequest)
```

## `LastNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “last name must be encoded in utf-8”: Telegram sends “Bad Request: last name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the last_name of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose last_name holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a last_name of plain text. For send_contact's own last_name, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LastNameMustBeEncodedInUtf8(BadRequest)
```

## `LatitudeIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “latitude is empty”: Telegram sends “Bad Request: latitude is empty” (the error catalogue).

What to do: latitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the latitude as a float.

```python
class LatitudeIsEmpty(BadRequest)
```

## `LimitMustBeNonNegative`

Error (tgforge.errors). `error_code` 400 with a description containing “limit must be non-negative”: Telegram sends “Bad Request: limit must be non-negative” (the error catalogue).

What to do: tdlib got a negative limit for a list (of Star transactions, gifts or another); the Bot API server clamps the limit of its methods into the documented range itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LimitMustBeNonNegative(BadRequest)
```

## `LimitMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “limit must be positive”: Telegram sends “Bad Request: limit must be positive” (the error catalogue).

What to do: get_user_personal_chat_messages got a limit of 0 or less (the Bot API server turns a negative one into 0): pass limit=1-20.

```python
class LimitMustBePositive(BadRequest)
```

## `LinkPreviewUrlMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “link preview url must be encoded in utf-8”: Telegram sends “Bad Request: link preview URL must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so link_preview_options arrived as JSON text written outside tgforge: link_preview_options passed as a str, e.g. made with json.dumps, whose url holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a LinkPreviewOptions object, or a url of plain text.

```python
class LinkPreviewUrlMustBeEncodedInUtf8(BadRequest)
```

## `LinkToUserCantBeUsedInLoginUrlButtons`

Error (tgforge.errors). `error_code` 400 with a description containing “link to a user can't be used in login url buttons”: Telegram sends “Bad Request: link to a user can't be used in login URL buttons” (the error catalogue).

What to do: The login_url.url of an inline keyboard button or a RichMessageButton is a tg://user?id= link: give the https:// URL of the page that logs the user in.

```python
class LinkToUserCantBeUsedInLoginUrlButtons(BadRequest)
```

## `LinkToUserCantBeUsedInWebAppButton`

Error (tgforge.errors). `error_code` 400 with a description containing “link to a user can't be used in the web app button”: Telegram sends “Bad Request: link to a user can't be used in the Web App button” (the error catalogue).

What to do: The web_app.url of answer_inline_query's InlineQueryResultsButton is a tg://user?id= link: give the https:// URL of the Web App to open.

```python
class LinkToUserCantBeUsedInWebAppButton(BadRequest)
```

## `LinkToUserCantBeUsedInWebAppUrlButtons`

Error (tgforge.errors). `error_code` 400 with a description containing “link to a user can't be used in web app url buttons”: Telegram sends “Bad Request: link to a user can't be used in Web App URL buttons” (the error catalogue).

What to do: The web_app.url of an inline keyboard button, a RichMessageButton or a reply keyboard button is a tg://user?id= link: give the https:// URL of the Web App to open.

```python
class LinkToUserCantBeUsedInWebAppUrlButtons(BadRequest)
```

## `ListItemMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “list item must be non-empty”: Telegram sends “Bad Request: list item must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the items of a rich message's list; the Bot API server builds one item for each InputRichBlockListItem it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ListItemMustBeNonEmpty(BadRequest)
```

## `ListMustBeEitherOrderedOrUnordered`

Error (tgforge.errors). `error_code` 400 with a description containing “list must be either ordered or unordered”: Telegram sends “Bad Request: list must be either ordered or unordered” (the error catalogue).

What to do: An InputRichBlockList of a rich message mixes items with a type (ordered) and items without one (unordered): give every item of the list a type, or none of them.

```python
class ListMustBeEitherOrderedOrUnordered(BadRequest)
```

## `ListMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “list must be non-empty”: Telegram sends “Bad Request: list must be non-empty” (the error catalogue).

What to do: An InputRichBlockList of a rich message has no items: give it at least one InputRichBlockListItem, or leave the block out.

```python
class ListMustBeNonEmpty(BadRequest)
```

## `LiveLocationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “live location must be non-empty”: Telegram sends “Bad Request: live location must be non-empty” (the error catalogue).

What to do: tdlib got a live location with no point in it; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class LiveLocationMustBeNonEmpty(BadRequest)
```
