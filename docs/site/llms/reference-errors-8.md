# Errors (8)

## `ShippingOptionIdentifierMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option identifier must be encoded in utf-8”: Telegram sends “Bad Request: shipping option identifier must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the id of a ShippingOption: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ShippingOptionIdentifierMustBeEncodedInUtf8(BadRequest)
```

## `ShippingOptionMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option must be non-empty”: Telegram sends “Bad Request: shipping option must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the shipping options of answer_shipping_query; the Bot API server builds every ShippingOption it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ShippingOptionMustBeNonEmpty(BadRequest)
```

## `ShippingOptionTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “shipping option title must be encoded in utf-8”: Telegram sends “Bad Request: shipping option title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of a ShippingOption: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class ShippingOptionTitleMustBeEncodedInUtf8(BadRequest)
```

## `SizeOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “size of the photo is too big”: Telegram sends “Bad Request: size of the photo is too big” (the error catalogue).

What to do: The photo file is bigger than a photo may be (the Bot API documents 10 MB for photos): compress or downscale the image, or send it with send_document to keep it as it is.

```python
class SizeOfPhotoIsTooBig(BadRequest)
```

## `StateHashMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “state hash must be encoded in utf-8”: Telegram sends “Bad Request: state hash must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks a state hash only in message content the Bot API's methods never build (no request of a bot has such a parameter): seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class StateHashMustBeEncodedInUtf8(BadRequest)
```

## `StateHashMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “state hash must be non-empty”: Telegram sends “Bad Request: state hash must be non-empty” (the error catalogue).

What to do: tdlib requires a state hash only in message content that no Bot API method sends: seen from a bot, the Bot API server in use is a modified one, so report the request to its operator.

```python
class StateHashMustBeNonEmpty(BadRequest)
```

## `StateMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “state must be encoded in utf-8”: Telegram sends “Bad Request: state must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the state of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StateMustBeEncodedInUtf8(BadRequest)
```

## `StickerFormatMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker format must be non-empty”: Telegram sends “Bad Request: sticker format must be non-empty” (the error catalogue).

What to do: The sticker format was empty or "auto" (the format of an InputSticker or of set_sticker_set_thumbnail, the sticker_format of upload_sticker_file) and tdlib could not take one from the set (a new set, or stickers of different formats): pass "static", "animated" or "video".

```python
class StickerFormatMustBeNonEmpty(BadRequest)
```

## `StickerMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker must be non-empty”: Telegram sends “Bad Request: sticker must be non-empty” (the error catalogue).

What to do: tdlib got a sticker message without its sticker; the Bot API server always builds one for send_sticker (and takes an inline query result's sticker from its sticker_file_id), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StickerMustBeNonEmpty(BadRequest)
```

## `StickerMustNotBeNull`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker must not be null”: Telegram sends “Bad Request: sticker must not be null” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, without the sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StickerMustNotBeNull(BadRequest)
```

## `StickerNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse sticker: sticker not found”, the text of `CantParseSticker` around “Bad Request: sticker not found”, or that text alone (the error catalogue).

What to do: The sticker of the InputSticker is empty, or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own. create_new_sticker_set sends the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker.

```python
class StickerNotFound(CantParseSticker)
```

## `StickerSetNameIsAlreadyOccupied`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set name is already occupied”: Telegram sends “Bad Request: sticker set name is already occupied” (the error catalogue).

What to do: A sticker set with this name already exists (PACK_SHORT_NAME_OCCUPIED): choose another name for create_new_sticker_set, still ending in "_by_<bot_username>", or add to the existing set with add_sticker_to_set if this bot created it.

```python
class StickerSetNameIsAlreadyOccupied(BadRequest)
```

## `StickerSetNameIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker_set_name is empty”: Telegram sends “Bad Request: sticker_set_name is empty” (the error catalogue).

What to do: set_chat_sticker_set got an empty sticker_set_name: pass the name of the set; to remove the group sticker set, call delete_chat_sticker_set.

```python
class StickerSetNameIsEmpty(BadRequest)
```

## `StickerSetNameMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set name must be non-empty”: Telegram sends “Bad Request: sticker set name must be non-empty” (the error catalogue).

What to do: The name of the sticker set is empty, or nothing but spaces or dots (create_new_sticker_set, add_sticker_to_set, replace_sticker_in_set, set_sticker_set_title, set_sticker_set_thumbnail, set_custom_emoji_sticker_set_thumbnail, delete_sticker_set): pass the set's name, as in Sticker.set_name or the name of create_new_sticker_set.

```python
class StickerSetNameMustBeNonEmpty(BadRequest)
```

## `StickerSetNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set not found”: Telegram sends “Bad Request: sticker set not found” (the error catalogue).

What to do: No sticker set was found by the name given: the sticker_set_name of set_chat_sticker_set, or the name of a method that changes a set, names no existing set; check it with get_sticker_set, the set may have been deleted.

```python
class StickerSetNotFound(BadRequest)
```

## `StickerSetTitleMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “sticker set title must be non-empty”: Telegram sends “Bad Request: sticker set title must be non-empty” (the error catalogue).

What to do: The title of create_new_sticker_set or set_sticker_set_title is empty, or only spaces once Telegram trims it: pass 1-64 characters of visible text.

```python
class StickerSetTitleMustBeNonEmpty(BadRequest)
```

## `StickersetInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “stickerset_invalid”: Telegram sends “Bad Request: STICKERSET_INVALID” (the error catalogue).

What to do: Telegram's servers refused the sticker set as invalid (STICKERSET_INVALID): no sticker set has the name given, or it was deleted; check the name passed to get_sticker_set or to the method that changes the set.

```python
class StickersetInvalid(BadRequest)
```

## `StoriesTooMuch`

Error (tgforge.errors). `error_code` 400 with a description containing “stories_too_much”: Telegram sends “Bad Request: STORIES_TOO_MUCH” (the error catalogue).

What to do: Telegram's code for an account that already has as many active stories as it may (STORIES_TOO_MUCH): post_story and repost_story can post more for that business account only after some stories expire or are deleted with delete_story.

```python
class StoriesTooMuch(BadRequest)
```

## `StoryCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “story can't be deleted”: Telegram sends “Bad Request: story can't be deleted” (the error catalogue).

What to do: tdlib refused to delete a story that the account may not delete, on the path user accounts use; delete_story deletes a business account's story by another path without this check, so no Bot API method is known to cause it.

```python
class StoryCantBeDeleted(BadRequest)
```

## `StoryCantBeEdited`

Error (tgforge.errors). `error_code` 400 with a description containing “story can't be edited”: Telegram sends “Bad Request: story can't be edited” (the error catalogue).

What to do: edit_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0), which names no story that can be edited: pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

```python
class StoryCantBeEdited(BadRequest)
```

## `StoryCantBeReposted`

Error (tgforge.errors). `error_code` 400 with a description containing “story can't be reposted”: Telegram sends “Bad Request: story can't be reposted” (the error catalogue).

What to do: tdlib refused to repost a story whose content is protected, on the path user accounts use; repost_story takes another path without this check, so no Bot API method is known to cause it.

```python
class StoryCantBeReposted(BadRequest)
```

## `StoryIsNotSentYet`

Error (tgforge.errors). `error_code` 400 with a description containing “story is not sent yet”: Telegram sends “Bad Request: story is not sent yet” (the error catalogue).

What to do: tdlib refused the viewers of a story that is not sent yet; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

```python
class StoryIsNotSentYet(BadRequest)
```

## `StoryIsTooOld`

Error (tgforge.errors). `error_code` 400 with a description containing “story is too old”: Telegram sends “Bad Request: story is too old” (the error catalogue).

What to do: tdlib refused the viewers of a story whose viewer list has expired; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

```python
class StoryIsTooOld(BadRequest)
```

## `StoryMustBeOutgoing`

Error (tgforge.errors). `error_code` 400 with a description containing “story must be outgoing”: Telegram sends “Bad Request: story must be outgoing” (the error catalogue).

What to do: tdlib refused the viewers of a story another account posted; only user accounts get the viewers of their own stories, so no Bot API method is known to cause it.

```python
class StoryMustBeOutgoing(BadRequest)
```

## `StoryNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “story not found”: Telegram sends “Bad Request: story not found” (the error catalogue).

What to do: tdlib doesn't know the story of a new story message, or a story a user account deletes; the Bot API server sends no story as new message content and deletes a business account's story by another path (delete_story), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StoryNotFound(BadRequest)
```

## `StoryNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “story_not_modified”: Telegram sends “Bad Request: STORY_NOT_MODIFIED” (the error catalogue).

What to do: Telegram's code for a story edit that changes nothing (STORY_NOT_MODIFIED): edit_story gave the content, caption and areas the story already has; skip the call when nothing changed, or treat this error as done.

```python
class StoryNotModified(BadRequest)
```

## `StoryToRepostNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “story to repost not found”: Telegram sends “Bad Request: story to repost not found” (the error catalogue).

What to do: tdlib doesn't know a story that a user account reposts; repost_story takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

```python
class StoryToRepostNotFound(BadRequest)
```

## `StoryUploadHasBeenAlreadyCompleted`

Error (tgforge.errors). `error_code` 400 with a description containing “story upload has been already completed”: Telegram sends “Bad Request: story upload has been already completed” (the error catalogue).

What to do: tdlib couldn't cancel the posting of a story by deleting it, because its upload had already completed; only user accounts delete a story while it is being posted, so no Bot API method is known to cause it.

```python
class StoryUploadHasBeenAlreadyCompleted(BadRequest)
```

## `StoryViewersArentAvailable`

Error (tgforge.errors). `error_code` 400 with a description containing “story viewers aren't available”: Telegram sends “Bad Request: story viewers aren't available” (the error catalogue).

What to do: tdlib refused the viewers of a live story, which has no viewer list; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

```python
class StoryViewersArentAvailable(BadRequest)
```

## `StreetLineMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “street line must be encoded in utf-8”: Telegram sends “Bad Request: street line must be encoded in UTF-8” (the error catalogue).

What to do: tdlib checks the street lines of an address only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class StreetLineMustBeEncodedInUtf8(BadRequest)
```

## `StringsMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “strings must be encoded in utf-8”: Telegram sends “Bad Request: strings must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in a string such as the title, description or URLs of an inline query result, the text of answer_inline_query's button or the html or markdown of an InputRichMessage: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class StringsMustBeEncodedInUtf8(BadRequest)
```

## `SuggestedPostNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested post not found”: Telegram sends “Bad Request: suggested post not found” (the error catalogue).

What to do: approve_suggested_post / decline_suggested_post found no message_id in chat_id: pass the direct messages chat and the id of the suggested post message from its update; a deleted post cannot be approved.

```python
class SuggestedPostNotFound(BadRequest)
```

## `SuggestedPostsCanBeSentOnlyToChannelDirectMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested posts can be sent only to channel direct messages”: Telegram sends “Bad Request: suggested posts can be sent only to channel direct messages” (the error catalogue).

What to do: suggested_post_parameters works only in the direct messages chat of a channel (Chat.is_direct_messages): leave it out when sending to any other chat.

```python
class SuggestedPostsCanBeSentOnlyToChannelDirectMessages(BadRequest)
```

## `SuggestedTipAmountCantBeBiggerThanMaxTipAmount`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested tip amount can't be bigger than max_tip_amount”: Telegram sends “Bad Request: suggested tip amount can't be bigger than max_tip_amount” (the error catalogue).

What to do: An amount of suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is over max_tip_amount (0 when left out): pass a max_tip_amount at least as big as the largest suggested tip.

```python
class SuggestedTipAmountCantBeBiggerThanMaxTipAmount(BadRequest)
```

## `SuggestedTipAmountMustBePositive`

Error (tgforge.errors). `error_code` 400 with a description containing “suggested tip amount must be positive”: Telegram sends “Bad Request: suggested tip amount must be positive” (the error catalogue).

What to do: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold an amount of 0 or less: give only positive amounts, in the smallest units of the currency.

```python
class SuggestedTipAmountMustBePositive(BadRequest)
```

## `SupergroupIsTooSmall`

Error (tgforge.errors). `error_code` 400 with a description containing “the supergroup is too small”: Telegram sends “Bad Request: the supergroup is too small” (the error catalogue).

What to do: tdlib refused a supergroup's hidden members or aggressive anti-spam checks, as it has fewer members than Telegram requires for them; the Bot API's methods never change those settings: seen from a bot, the Bot API server in use is a modified one; ask its operator.

```python
class SupergroupIsTooSmall(BadRequest)
```

## `SupergroupNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “supergroup not found”: Telegram sends “Bad Request: supergroup not found” (the error catalogue).

What to do: tdlib did not know the supergroup or channel of the request: take its chat_id from an update of that chat (a private one is reachable only while the bot is in it), not from elsewhere.

```python
class SupergroupNotFound(BadRequest)
```

## `TableCellMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “table cell must be non-empty”: Telegram sends “Bad Request: table cell must be non-empty” (the error catalogue).

What to do: tdlib got an empty cell in the cells of a rich message's table; the Bot API server builds one cell for each RichBlockTableCell it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TableCellMustBeNonEmpty(BadRequest)
```

## `TagChangeForbidden`

Error (tgforge.errors). `error_code` 400 with a description containing “tag_change_forbidden”: Telegram sends “Bad Request: TAG_CHANGE_FORBIDDEN” (the error catalogue).

What to do: Telegram's servers refused to change this member's tag (TAG_CHANGE_FORBIDDEN, sent by them as RANK_CHANGE_FORBIDDEN); set_chat_member_tag is for a regular member of a group or supergroup, with the bot an administrator that has can_manage_tags: check both.

```python
class TagChangeForbidden(BadRequest)
```

## `TagEmojiNotAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “tag_emoji_not_allowed”: Telegram sends “Bad Request: TAG_EMOJI_NOT_ALLOWED” (the error catalogue).

What to do: tag of set_chat_member_tag contains an emoji (TAG_EMOJI_NOT_ALLOWED), which a member's tag can't have: pass it without emoji.

```python
class TagEmojiNotAllowed(BadRequest)
```

## `TagInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “tag_invalid”: Telegram sends “Bad Request: TAG_INVALID” (the error catalogue).

What to do: Telegram's servers refused tag of set_chat_member_tag (TAG_INVALID): pass 0-16 characters without emoji.

```python
class TagInvalid(BadRequest)
```

## `TagSpanMustHaveClassTgSpoilerAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: tag "span" must have class "tg-spoiler" at byte offset”, the text of `CantParseEntities` around “Bad Request: tag "span" must have class "tg-spoiler" at byte offset …”, or that text alone (the error catalogue).

What to do: HTML <span> is accepted only as a spoiler: write <span class="tg-spoiler">...</span> or <tg-spoiler>...</tg-spoiler>, and escape any other "<".

```python
class TagSpanMustHaveClassTgSpoilerAtByteOffset(CantParseEntities)
```

## `TargetChatMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “target chat must be non-empty”: Telegram sends “Bad Request: target chat must be non-empty” (the error catalogue).

What to do: tdlib got a switch-inline button without its target chat; the Bot API server always sets it (chats to choose from for switch_inline_query and switch_inline_query_chosen_chat, the current chat for switch_inline_query_current_chat), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TargetChatMustBeNonEmpty(BadRequest)
```

## `TelegramError`

Error (tgforge.errors). An error answer of the Bot API (`ok` is false), and the base of every tgforge API error.

What to do: See the description and the docs of the method that was called.

```python
class TelegramError
```

## `TerminatedByOtherGetUpdates`

Error (tgforge.errors). `error_code` 409 with a description containing “terminated by other getupdates request”.

What to do: Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs.

```python
class TerminatedByOtherGetUpdates(Conflict)
```

## `TerminatedBySetWebhookRequest`

Error (tgforge.errors). `error_code` 409 with a description containing “terminated by setwebhook request”: Telegram sends “Conflict: terminated by setWebhook request” (the error catalogue).

What to do: A long-polling get_updates was cut off because set_webhook was called with a url (even one it then refused), from this or another process: run either polling or a webhook, not both; to go on polling, find what sets the webhook and call delete_webhook.

```python
class TerminatedBySetWebhookRequest(Conflict)
```

## `TextContainsInvalidUnicodeCharactersAfterDecoding`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units”, the text of `CantParseEntities` around “Bad Request: text contains invalid Unicode characters after decoding HTML entities, check for unmatched surrogate code units”, or that text alone (the error catalogue).

What to do: An HTML entity such as &#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&#x1F600;).

```python
class TextContainsInvalidUnicodeCharactersAfterDecoding(CantParseEntities)
```

## `TextMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “text must be encoded in utf-8”: Telegram sends “Bad Request: text must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the text given with parse_mode: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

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

What to do: The forum topic method got a chat without topics: a supergroup with its topics off (Chat.is_forum not set; its administrators turn them on), or a private chat while the bot's topics are off (set_my_settings with has_topics_enabled=True turns them on).

```python
class TheChatIsNotAForum(BadRequest)
```

## `ThereAreNoMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “there are no messages to forward”: Telegram sends “Bad Request: there are no messages to forward” (the error catalogue).

What to do: forward_messages / copy_messages got an empty message_ids: pass 1 to 100 identifiers, and skip the call when there is nothing to forward.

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

## `ThereIsNoCaptionInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no caption in the message to edit”: Telegram sends “Bad Request: there is no caption in the message to edit” (the error catalogue).

What to do: edit_message_caption on a message that cannot carry a caption (a text message, a sticker, a poll, ...): edit a text message with edit_message_text; captions belong to photos, videos, animations, audio, documents, voice messages and paid media only.

```python
class ThereIsNoCaptionInMessageToEdit(BadRequest)
```

## `ThereIsNoChecklistInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no checklist in the message to edit”: Telegram sends “Bad Request: there is no checklist in the message to edit” (the error catalogue).

What to do: edit_message_checklist got a message that is not a checklist: edit only a message sent with send_checklist; the other kinds of message have their own edit_message_* methods.

```python
class ThereIsNoChecklistInMessageToEdit(BadRequest)
```

## `ThereIsNoLiveLocationInMessageToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no live location in the message to edit”: Telegram sends “Bad Request: there is no live location in the message to edit” (the error catalogue).

What to do: edit_message_live_location and stop_message_live_location work only on a live location (one sent with a live_period), and this message is not one: check chat_id and message_id.

```python
class ThereIsNoLiveLocationInMessageToEdit(BadRequest)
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

What to do: Only tdlib's album covers of audio files (made from their title and performer, for user accounts only) give this, and tdlib skips a cover it can't make, so the Bot API's methods never return it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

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

What to do: Only tdlib's album covers of audio files give this, for an audio with neither a title nor a performer; tdlib makes them for user accounts only and then just shows no cover, so the Bot API's methods never return it: seen from a bot, the Bot API server in use is a modified one; ask its operator.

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

What to do: tdlib was asked for trending sticker sets (a list for user accounts) at an offset past the sets loaded so far; no Bot API method asks for trending sticker sets, so a bot sees this only from a modified Bot API server; ask its operator.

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

## `TooManyInlineQueryResultsSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many inline query results specified”: Telegram sends “Bad Request: too many inline query results specified” (the error catalogue).

What to do: answer_inline_query got more than 50 results, the limit for one answer: send at most 50 and pass next_offset; the client sends it back as InlineQuery.offset of the next query with the same text, for the next results.

```python
class TooManyInlineQueryResultsSpecified(BadRequest)
```

## `TooManyMessagesIdentifiersSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “too many messages identifiers specified”: Telegram sends “Bad Request: too many messages identifiers specified” (the error catalogue).

What to do: tdlib got more than 100 messages to delete for a business account; the Bot API server refuses more than 100 message_ids of delete_business_messages itself ("Too many message identifiers specified"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class TooManyMessagesIdentifiersSpecified(BadRequest)
```

## `TooManyMessagesToForward`

Error (tgforge.errors). `error_code` 400 with a description containing “too many messages to forward”: Telegram sends “Bad Request: too many messages to forward” (the error catalogue).

What to do: message_ids of forward_messages / copy_messages holds more than 100 identifiers: send them in chunks of at most 100, e.g. ids[i:i + 100] for i in range(0, len(ids), 100).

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

## `TopicClosed`

Error (tgforge.errors). `error_code` 400 with a description containing “topic_closed”: Telegram sends “Bad Request: TOPIC_CLOSED” (the error catalogue).

What to do: The forum topic of message_thread_id is closed (TOPIC_CLOSED): a bot that is an administrator with can_manage_topics can reopen it with reopen_forum_topic; otherwise send to another topic.

```python
class TopicClosed(BadRequest)
```

## `TopicHasNoDrafts`

Error (tgforge.errors). `error_code` 400 with a description containing “topic has no drafts”: Telegram sends “Bad Request: topic has no drafts” (the error catalogue).

What to do: The topic the draft was meant for cannot hold drafts: if this comes from send_message_draft or send_rich_message_draft with message_thread_id, leave the draft out and send the final message directly.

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

What to do: tdlib's list of trending sticker sets (a list for user accounts) changed while more of it was being loaded; no Bot API method asks for trending sticker sets, so a bot sees this only from a modified Bot API server; ask its operator.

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

What to do: A media item of the rich message is of a kind or source Telegram does not allow there: use the InputMedia types InputRichMessageMedia.media lists, and in send_rich_message_draft only files already on Telegram (a file_id).

```python
class UnallowedMediaSpecified(BadRequest)
```

## `UnallowedMessageContentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “unallowed message content specified”: Telegram sends “Bad Request: unallowed message content specified” (the error catalogue).

What to do: This kind of content is not allowed where it is going (an inline or business message, an album, paid media, an edit that changes the kind of message): send it with the method made for that content.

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
