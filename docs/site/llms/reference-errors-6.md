# Errors (6)

## `InvalidMapPropertiesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid map properties specified”: Telegram sends “Bad Request: invalid map properties specified” (the error catalogue).

What to do: An InputRichBlockMap of a rich message has a zoom outside 0-24, a negative width or height, a width or height above 10000, a width and height above 10000 together, or one of them more than 20 times the other (a width with no height counts as such): pass values within those rules, or leave width and height out.

```python
class InvalidMapPropertiesSpecified(BadRequest)
```

## `InvalidMaxTipAmountOfCurrencySpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid max_tip_amount of the currency specified”: Telegram sends “Bad Request: invalid max_tip_amount of the currency specified” (the error catalogue).

What to do: The max_tip_amount of send_invoice, create_invoice_link or an InputInvoiceMessageContent is negative or over 999999999999: pass a positive amount in the smallest units of the currency (145 for US$ 1.45), or leave it out (always for payments in Telegram Stars, which take no tips).

```python
class InvalidMaxTipAmountOfCurrencySpecified(BadRequest)
```

## `InvalidMediaPriceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid media price specified”: Telegram sends “Bad Request: invalid media price specified” (the error catalogue).

What to do: send_paid_media got a star_count that is missing, zero or negative, or over 1000000: pass the price in Telegram Stars within the range its star_count documents.

```python
class InvalidMediaPriceSpecified(BadRequest)
```

## `InvalidMediaTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid media timestamp specified”: Telegram sends “Bad Request: invalid media timestamp specified” (the error catalogue).

What to do: A media timestamp entity (a link to a moment of the replied video or audio) has a negative time: send back the entities of a received message unchanged, and build new ones only of the MessageEntity types the Bot API documents.

```python
class InvalidMediaTimestampSpecified(BadRequest)
```

## `InvalidMessageContentSelfDestructTimeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content self-destruct time specified”: Telegram sends “Bad Request: invalid message content self-destruct time specified” (the error catalogue).

What to do: The self-destruct timer of the media is outside what Telegram accepts (view once, or a few seconds up to a minute, in private chats): send the media without a timer.

```python
class InvalidMessageContentSelfDestructTimeSpecified(BadRequest)
```

## `InvalidMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content specified”: Telegram sends “Bad Request: invalid message content specified” (the error catalogue).

What to do: An inline message (inline_message_id) was edited with a file not on Telegram's servers yet: edit_message_media takes a file_id or an HTTP URL there, never a new upload, and the rich_message of edit_message_text only previously uploaded files (by file_id).

```python
class InvalidMessageContentSpecified(BadRequest)
```

## `InvalidMessageContentType`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message content type”: Telegram sends “Bad Request: invalid message content type” (the error catalogue).

What to do: An item of the send_media_group album is of a kind an album can't hold: pass only InputMediaAudio, InputMediaDocument, InputMediaLivePhoto, InputMediaPhoto and InputMediaVideo items.

```python
class InvalidMessageContentType(BadRequest)
```

## `InvalidMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message identifier”: Telegram sends “Bad Request: invalid message identifier” (the error catalogue).

What to do: message_id is not an identifier any sent message can have (zero, negative, or out of range): pass the int Message.message_id of a message of that chat, never an update_id or a value computed by hand.

```python
class InvalidMessageIdentifier(BadRequest)
```

## `InvalidMessageIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message identifier specified”: Telegram sends “Bad Request: invalid message identifier specified” (the error catalogue).

What to do: A message_id of the request is not a valid message identifier: pass message_id exactly as a Message the bot received gave it (a positive int), never a computed one.

```python
class InvalidMessageIdentifierSpecified(BadRequest)
```

## `InvalidMessageRepeatPeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message repeat period specified”: Telegram sends “Bad Request: invalid message repeat period specified” (the error catalogue).

What to do: The repeat period of a scheduled message is not one Telegram offers; bots cannot schedule at all, so send each repetition from a periodic job of your own.

```python
class InvalidMessageRepeatPeriodSpecified(BadRequest)
```

## `InvalidMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message specified”: Telegram sends “Bad Request: invalid message specified” (the error catalogue).

What to do: The message named cannot be used for this request in that chat: check that message_id names a message already sent in chat_id, and not one of another chat.

```python
class InvalidMessageSpecified(BadRequest)
```

## `InvalidMessageThreadIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid message thread identifier specified”: Telegram sends “Bad Request: invalid message thread identifier specified” (the error catalogue).

What to do: tdlib got a message thread id that is not valid; the Bot API server checks message_thread_id first (a wrong one gets MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidMessageThreadIdentifierSpecified(BadRequest)
```

## `InvalidNumberOfColorsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid number of colors specified”: Telegram sends “Bad Request: invalid number of colors specified” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, on a freeform gradient of other than 3 or 4 colors; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidNumberOfColorsSpecified(BadRequest)
```

## `InvalidNumberOfPaidMediaSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid number of paid media specified”: Telegram sends “Bad Request: invalid number of paid media specified” (the error catalogue).

What to do: The media of send_paid_media is an empty list or holds more than 10 items: pass 1-10 InputPaidMedia items, and send the rest with another call.

```python
class InvalidNumberOfPaidMediaSpecified(BadRequest)
```

## `InvalidPaidMediaFileSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid paid media file specified”: Telegram sends “Bad Request: invalid paid media file specified” (the error catalogue).

What to do: Telegram's servers refused a paid media item of send_paid_media as unusable (EXTENDED_MEDIA_INVALID): give only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

```python
class InvalidPaidMediaFileSpecified(BadRequest)
```

## `InvalidPollMediaContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid poll media content specified”: Telegram sends “Bad Request: invalid poll media content specified” (the error catalogue).

What to do: tdlib got media of a kind a poll can't carry as the media or explanation_media of send_poll; the Bot API server rejects such types itself ("Failed to parse InputPollMedia: …"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidPollMediaContentSpecified(BadRequest)
```

## `InvalidPollOptionMediaContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid poll option media content specified”: Telegram sends “Bad Request: invalid poll option media content specified” (the error catalogue).

What to do: tdlib got media of a kind a poll option can't carry as the media of an InputPollOption; the Bot API server rejects such types itself ("Failed to parse poll option media: …"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class InvalidPollOptionMediaContentSpecified(BadRequest)
```

## `InvalidPostSendDateSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid post send date specified”: Telegram sends “Bad Request: invalid post send date specified” (the error catalogue).

What to do: SuggestedPostParameters.send_date is out of range: give a Unix timestamp in seconds between 300 seconds and 30 days ahead, or leave it out so that the approver picks the time.

```python
class InvalidPostSendDateSpecified(BadRequest)
```

## `InvalidPriceForPaidMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid price for paid message specified”: Telegram sends “Bad Request: invalid price for paid message specified” (the error catalogue).

What to do: The number of Stars paid to send a message is negative or above Telegram's limit: bots pay for broadcasts only through allow_paid_broadcast, never with a price of their own.

```python
class InvalidPriceForPaidMessageSpecified(BadRequest)
```

## `InvalidPriceForPaidMessagesSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid price for paid messages specified”: Telegram sends “Bad Request: invalid price for paid messages specified” (the error catalogue).

What to do: The Stars paid for several messages sent at once (an album, many forwards) do not make a valid total for that count: send fewer messages per call.

```python
class InvalidPriceForPaidMessagesSpecified(BadRequest)
```

## `InvalidProfilePhotoIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid profile photo identifier specified”: Telegram sends “Bad Request: invalid profile photo identifier specified” (the error catalogue).

What to do: tdlib got a previous profile photo as a chat's new photo and could not use that photo's file; set_chat_photo sends only a new upload, so the Bot API's methods never cause it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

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

What to do: tdlib got a profile tab this chat can't show; no Bot API method chooses the tabs of a chat's profile, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: The random_id tdlib checked is never a parameter of the Bot API (tdlib makes its own for each message), so nothing in the bot's request can fix it: if it repeats, report the method and its parameters to the operator of the Bot API server.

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

What to do: Only tdlib's setChatAvailableReactions gives this (the reactions a chat allows), and no Bot API method sets them: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InvalidReactionsSpecified(BadRequest)
```

## `InvalidReceiverUserIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid receiver_user_id specified”: Telegram sends “Bad Request: invalid receiver_user_id specified” (the error catalogue).

What to do: receiver_user_id of edit_ephemeral_message_text, edit_ephemeral_message_media, edit_ephemeral_message_caption, edit_ephemeral_message_reply_markup or delete_ephemeral_message is missing, 0, negative or no integer: pass the id of the user who received the ephemeral message.

```python
class InvalidReceiverUserIdSpecified(BadRequest)
```

## `InvalidRemoteFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid remote file identifier”: Telegram sends “Bad Request: invalid remote file identifier” (the error catalogue).

What to do: The file_id decoded, but the file location in it is not valid: pass the file_id exactly as received in an update of this bot (not cut, joined or edited), or upload the file with InputFile.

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

What to do: The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set.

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

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker: …invalid sticker format specified”, the text of `CantParseSticker` around “Bad Request: invalid sticker format specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: A sticker format is none of "static", "animated" and "video" (the Bot API server compares them case-sensitively): sticker_format of upload_sticker_file (an empty str fails too) and format of set_sticker_set_thumbnail (sent alone), or the format of the InputSticker of add_sticker_to_set or replace_sticker_in_set (inside "Can't parse sticker: …"), this class; in create_new_sticker_set CantParseInputSticker. Pass one of them.

```python
class InvalidStickerFormatSpecified(CantParseSticker)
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

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: …invalid user_id specified”, the text of `CantParseBotCommandScope` around “Bad Request: invalid user_id specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The user_id of a BotCommandScopeChatMember (scope of set_my_commands, get_my_commands or delete_my_commands) is 0 or negative: pass the positive id of the user, such as message.from_user.id.

```python
class InvalidUserIdSpecified(CantParseBotCommandScope)
```

## `InvalidUserIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier”: Telegram sends “Bad Request: invalid user identifier” (the error catalogue).

What to do: tdlib got a user id that is not a valid one: pass a user's id (a positive int, the id of a User from an update), never a chat's negative id or a number made by hand.

```python
class InvalidUserIdentifier(BadRequest)
```

## `InvalidUserIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “invalid user identifier specified”: Telegram sends “Bad Request: invalid user identifier specified” (the error catalogue).

What to do: A user_id of the request is not a valid user identifier (0 or out of range), as in delete_message_reaction: pass User.id as an int, as received in an update.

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

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_DECLINED: an administrator declined the request to join. Only users join chats (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class InviteRequestDeclined(BadRequest)
```

## `InviteRequestSent`

Error (tgforge.errors). `error_code` 400 with a description containing “invite_request_sent”: Telegram sends “Bad Request: INVITE_REQUEST_SENT” (the error catalogue).

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_SENT: the join waits for an administrator's approval. Only users join chats, by an invite link or a username (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the currency of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceCurrencyMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceDescriptionMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice description must be encoded in utf-8”: Telegram sends “Bad Request: invoice description must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the description of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the photo_url of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoicePhotoUrlMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceProviderDataMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice provider data must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider data must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the provider_data of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class InvoiceProviderDataMustBeEncodedInUtf8(BadRequest)
```

## `InvoiceProviderTokenMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “invoice provider token must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider token must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the provider_token of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of send_invoice, create_invoice_link or an InputInvoiceMessageContent: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: Telegram's servers answered a join of the chat with JOIN_GUARD_TIMEOUT. Only users join chats (a bot is added), so the Bot API's methods never cause this: seen from a bot, the Bot API server in use is a modified one; ask its operator.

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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the text of a reply keyboard button (a KeyboardButton, or the button of save_prepared_keyboard_button): the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class KeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

## `KeyboardButtonTextMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “keyboard button text must be non-empty”: Telegram sends “Bad Request: keyboard button text must be non-empty” (the error catalogue).

What to do: A reply keyboard button has an icon_custom_emoji_id but an empty text (a button with neither is left out without an error), or the button of save_prepared_keyboard_button has an empty text: give the button a text.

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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the keywords of an InputSticker: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the language of an InputRichBlockPreformatted: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class LanguageMustBeEncodedInUtf8(BadRequest)
```
