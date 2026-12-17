# Errors

Every exception of `tgforge.errors`; a Bot API error answer is raised as the most specific one.

## `BadResponse`

Error (tgforge.errors). An answer arrived but is not a Bot API envelope (HTML from a proxy, an empty body, a 502 without JSON).

What to do: Something between the bot and the Bot API answered instead of it: check base_url and the proxy, or retry later if Telegram is down.

```python
class BadResponse(TransportError)
```

## `NetworkError`

Error (tgforge.errors). No answer arrived: the connection failed, was reset or was refused, or the proxy failed.

What to do: Check the network, the proxy and base_url; the request may or may not have reached Telegram.

```python
class NetworkError(TransportError)
```

## `TimedOut`

Error (tgforge.errors). A timeout of the HTTP client expired (connect, read, write or pool).

What to do: Telegram or the network is slow: retry later or give the bot a client with longer timeouts; the request may or may not have reached Telegram.

```python
class TimedOut(NetworkError)
```

## `TransportError`

Error (tgforge.errors). A request ended without a Bot API answer: a network failure, a timeout or an answer that is not an envelope.

What to do: Check the network, the proxy and base_url; repeating the request later may succeed.

```python
class TransportError
```

## `UndecodableResult`

Error (tgforge.errors). Telegram answered `ok`, but the `result` does not decode into the method's return type.

What to do: The call succeeded on Telegram's side, do not repeat it; error.raw holds the result as plain JSON. This release may be older than the Bot API: upgrade tgforge, or make this call with bot.call(...), which returns the result as plain JSON.

```python
class UndecodableResult
```

## `UndecodableUpdate`

Error (tgforge.errors). An update from Telegram that failed to decode, reported to the error handler.

What to do: This release may be older than the Bot API; upgrading tgforge usually fixes it.

```python
class UndecodableUpdate
```

## `AcceptedGiftTypesArentSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “accepted gift types aren't specified”: Telegram sends “Bad Request: accepted gift types aren't specified” (the error catalogue).

What to do: accepted_gift_types of set_business_account_gift_settings is missing or an empty str (tgforge leaves out a None): pass an AcceptedGiftTypes with each kind of gift set to True or False.

```python
class AcceptedGiftTypesArentSpecified(BadRequest)
```

## `AddressMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “address must be non-empty”: Telegram sends “Bad Request: address must be non-empty” (the error catalogue).

What to do: tdlib checks addresses only in what a user sends (order info for a payment, a Telegram Passport address); no Bot API method sends an address, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AddressMustBeNonEmpty(BadRequest)
```

## `AdministratorListIsInaccessible`

Error (tgforge.errors). `error_code` 400 with a description containing “administrator list is inaccessible”: Telegram sends “Bad Request: administrator list is inaccessible” (the error catalogue).

What to do: The bot may not get this chat's administrators (for a channel, only its administrators can): have the bot made an administrator of the chat, then call get_chat_administrators again.

```python
class AdministratorListIsInaccessible(BadRequest)
```

## `AggressiveAntiSpamChecksCanBeEnabledInSupergroups`

Error (tgforge.errors). `error_code` 400 with a description containing “aggressive anti-spam checks can be enabled in supergroups only”: Telegram sends “Bad Request: aggressive anti-spam checks can be enabled in supergroups only” (the error catalogue).

What to do: tdlib was asked to turn on aggressive anti-spam checks outside a supergroup; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

```python
class AggressiveAntiSpamChecksCanBeEnabledInSupergroups(BadRequest)
```

## `AggressiveAntiSpamChecksCantBeEnabledInBroadcast`

Error (tgforge.errors). `error_code` 400 with a description containing “aggressive anti-spam checks can't be enabled in broadcast supergroups”: Telegram sends “Bad Request: aggressive anti-spam checks can't be enabled in broadcast supergroups” (the error catalogue).

What to do: tdlib was asked to turn on aggressive anti-spam checks in a channel, which can't have them; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

```python
class AggressiveAntiSpamChecksCantBeEnabledInBroadcast(BadRequest)
```

## `AnchorNameMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “anchor name must be encoded in utf-8”: Telegram sends “Bad Request: anchor name must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so an anchor name arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose RichTextAnchor.name, RichTextAnchorLink.anchor_name or InputRichBlockAnchor.name holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an anchor name of plain text.

```python
class AnchorNameMustBeEncodedInUtf8(BadRequest)
```

## `AnimatedStickerMustBeUploadedAsInputFile`

Error (tgforge.errors). `error_code` 400 with a description containing “animated sticker must be uploaded as an inputfile”: Telegram sends “Bad Request: animated sticker must be uploaded as an InputFile” (the error catalogue).

What to do: create_new_sticker_set without stickers, or add_sticker_to_set or replace_sticker_in_set without sticker, took the old form of these methods (tgs_sticker, which the Bot API docs no longer list: bot.call() only), and its tgs_sticker is a str (a file_id or a URL) or an attach:// name whose file is not in the request: that form takes an animated sticker as a new upload only. Pass an InputSticker with format "animated" in sticker or stickers.

```python
class AnimatedStickerMustBeUploadedAsInputFile(BadRequest)
```

## `AnimatedStickersCantBeUploadedByUrl`

Error (tgforge.errors). `error_code` 400 with a description containing “animated stickers can't be uploaded by url”: Telegram sends “Bad Request: animated stickers can't be uploaded by URL” (the error catalogue).

What to do: An "animated" sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) was given as an HTTP URL, which Telegram doesn't fetch for .TGS files: upload the file as an InputFile, or pass the file_id of one already on Telegram's servers.

```python
class AnimatedStickersCantBeUploadedByUrl(BadRequest)
```

## `AnimationMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “animation must be non-empty”: Telegram sends “Bad Request: animation must be non-empty” (the error catalogue).

What to do: tdlib got the animation with no file in it; the Bot API server rejects a missing or empty animation itself ("there is no animation in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AnimationMustBeNonEmpty(BadRequest)
```

## `AtLeast1StickerMustBeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “at least 1 sticker must be specified”: Telegram sends “Bad Request: at least 1 sticker must be specified” (the error catalogue).

What to do: create_new_sticker_set got an empty stickers list: pass 1-50 InputSticker objects for the new set.

```python
class AtLeast1StickerMustBeSpecified(BadRequest)
```

## `AtLeastOneChatTypeMustBeAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “at least one chat type must be allowed”: Telegram sends “Bad Request: at least one chat type must be allowed” (the error catalogue).

What to do: No chat type is allowed: SwitchInlineQueryChosenChat and save_prepared_inline_message need at least one of allow_user_chats, allow_bot_chats, allow_group_chats and allow_channel_chats set to True.

```python
class AtLeastOneChatTypeMustBeAllowed(BadRequest)
```

## `AudioMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “audio must be non-empty”: Telegram sends “Bad Request: audio must be non-empty” (the error catalogue).

What to do: tdlib got the audio with no file in it; the Bot API server rejects a missing or empty audio itself ("there is no audio in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class AudioMustBeNonEmpty(BadRequest)
```

## `AudioPerformerMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “audio performer must be encoded in utf-8”: Telegram sends “Bad Request: audio performer must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the performer of an InputMediaAudio arrived as JSON text written outside tgforge: media of send_media_group, edit_message_media or another method taking an InputMediaAudio passed as a str, e.g. made with json.dumps, whose performer holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputMediaAudio objects, or a performer of plain text. For send_audio's own performer, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class AudioPerformerMustBeEncodedInUtf8(BadRequest)
```

## `AudioTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “audio title must be encoded in utf-8”: Telegram sends “Bad Request: audio title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of an InputMediaAudio arrived as JSON text written outside tgforge: media of send_media_group, edit_message_media or another method taking an InputMediaAudio passed as a str, e.g. made with json.dumps, whose title holds a \uD800-\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputMediaAudio objects, or a title of plain text. For send_audio's own title, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class AudioTitleMustBeEncodedInUtf8(BadRequest)
```

## `BackgroundMustBeNonNull`

Error (tgforge.errors). `error_code` 400 with a description containing “background must be non-null”: Telegram sends “Bad Request: background must be non-null” (the error catalogue).

What to do: tdlib got a chat or profile photo made from a sticker, without its background fill; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BackgroundMustBeNonNull(BadRequest)
```

## `BadRequest`

Error (tgforge.errors). `error_code` 400: Telegram rejected the request (a parameter, a missing right, a deleted message, …).

What to do: Check the parameters and the bot's rights against the docs of the method.

```python
class BadRequest(TelegramError)
```

## `BasicGroupIsTooSmall`

Error (tgforge.errors). `error_code` 400 with a description containing “the basic group is too small”: Telegram sends “Bad Request: the basic group is too small” (the error catalogue).

What to do: tdlib checks whether a basic group is big enough for hidden members or aggressive anti-spam checks only to fill flags of its full info and passes this error to no request, so the Bot API never returns it.

```python
class BasicGroupIsTooSmall(BadRequest)
```

## `BasicGroupNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “basic group not found”: Telegram sends “Bad Request: basic group not found” (the error catalogue).

What to do: tdlib checks a basic group's hidden members and aggressive anti-spam settings only to fill flags of its full info and passes this error to no request, so the Bot API never returns it.

```python
class BasicGroupNotFound(BadRequest)
```

## `BlockIsNotAllowed`

Error (tgforge.errors). `error_code` 400 with a description containing “block is not allowed”: Telegram sends “Bad Request: block is not allowed” (the error catalogue).

What to do: tdlib got an icon or diff rich text (richTextIcon, richTextDiff), which it takes only from Telegram; the Bot API server never builds them, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BlockIsNotAllowed(BadRequest)
```

## `BlockMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “block must be non-empty”: Telegram sends “Bad Request: block must be non-empty” (the error catalogue).

What to do: tdlib got an empty block in the blocks of a rich message; the Bot API server builds one block for each InputRichBlock it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BlockMustBeNonEmpty(BadRequest)
```

## `BoostsRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “boosts_required”: Telegram sends “Bad Request: BOOSTS_REQUIRED” (the error catalogue).

What to do: Telegram's code for an action the chat needs more boosts for (BOOSTS_REQUIRED), which tdlib knows from posting stories to a channel. The Bot API posts stories only to business accounts (post_story, repost_story), so no Bot API method is known to cause it.

```python
class BoostsRequired(BadRequest)
```

## `BotAppInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “bot_app_invalid”: Telegram sends “Bad Request: BOT_APP_INVALID” (the error catalogue).

What to do: Telegram's code for a Mini App short name that is not among the bot's Mini Apps (BOT_APP_INVALID). Only user accounts look a Mini App up by its short name (a t.me/<bot_username>/<short_name> link), so no Bot API method is known to cause it.

```python
class BotAppInvalid(BadRequest)
```

## `BotBlocked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was blocked by the user”.

What to do: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

```python
class BotBlocked(Forbidden)
```

## `BotCantBeEdited`

Error (tgforge.errors). `error_code` 400 with a description containing “the bot can't be edited”: Telegram sends “Bad Request: the bot can't be edited” (the error catalogue).

What to do: tdlib refused a user account's change to a bot it doesn't own; a bot changes only itself, by a path without this check, so the Bot API never returns it.

```python
class BotCantBeEdited(BadRequest)
```

## `BotCommandScopeMustBeObject`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse botcommandscope: …botcommandscope must be an object”, the text of `CantParseBotCommandScope` around “Bad Request: botCommandScope must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a BotCommandScope as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass one of the BotCommandScope types, such as BotCommandScopeDefault().

```python
class BotCommandScopeMustBeObject(CantParseBotCommandScope)
```

## `BotIsntOwned`

Error (tgforge.errors). `error_code` 400 with a description containing “the bot isn't owned”: Telegram sends “Bad Request: the bot isn't owned” (the error catalogue).

What to do: tdlib was asked for the Telegram Stars of another bot, one the account doesn't own; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BotIsntOwned(BadRequest)
```

## `BotKicked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was kicked from”.

What to do: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

```python
class BotKicked(Forbidden)
```

## `BotMustBeOwned`

Error (tgforge.errors). `error_code` 400 with a description containing “bot must be owned”: Telegram sends “Bad Request: bot must be owned” (the error catalogue).

What to do: tdlib refused to change the media previews of a bot that the user account doesn't own; media previews are managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

```python
class BotMustBeOwned(BadRequest)
```

## `BotMustHaveMainMiniApp`

Error (tgforge.errors). `error_code` 400 with a description containing “bot must have the main mini app”: Telegram sends “Bad Request: bot must have the main Mini App” (the error catalogue).

What to do: tdlib refused the media previews of a bot without a main Mini App; media previews are read and managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

```python
class BotMustHaveMainMiniApp(BadRequest)
```

## `BotNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “bot not found”: Telegram sends “Bad Request: bot not found” (the error catalogue).

What to do: tdlib doesn't know the bot named by user_id; the Bot API server looks the user up itself first (get_managed_bot_token, replace_managed_bot_token, get_managed_bot_access_settings and set_managed_bot_access_settings answer "user not found"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BotNotFound(BadRequest)
```

## `BotNotMember`

Error (tgforge.errors). `error_code` 403 with a description containing “bot is not a member of”.

What to do: Add the bot to the chat first (as an administrator to post in a channel), then retry.

```python
class BotNotMember(Forbidden)
```

## `BotSettingMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “bot setting must be non-empty”: Telegram sends “Bad Request: bot setting must be non-empty” (the error catalogue).

What to do: tdlib got an empty item in the list of settings to change; the Bot API server builds one item for each parameter of set_my_settings it gets, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class BotSettingMustBeNonEmpty(BadRequest)
```

## `BotUsernameMustBeEmptyForLoginUrlButtonsInRich`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse inputrichblock: …bot username must be empty for login_url buttons in rich messages”, the text of `CantParseInputRichBlock` around “Bad Request: bot username must be empty for login_url buttons in rich messages” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The login_url of a RichMessageButton (a button of an InputRichBlockButtons, or the button of a RichTextButton) has a bot_username: a login button of a rich message takes none, so leave bot_username out. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and from a RichTextButton in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

```python
class BotUsernameMustBeEmptyForLoginUrlButtonsInRich(CantParseInputRichBlock)
```

## `BotsCantSendScheduledMessages`

Error (tgforge.errors). `error_code` 400 with a description containing “bots can't send scheduled messages”: Telegram sends “Bad Request: bots can't send scheduled messages” (the error catalogue).

What to do: tdlib got a scheduling state for a bot's message; the Bot API server sends every message without one, so a bot sees this only from a modified Bot API server; ask its operator. To send later, keep the schedule on your side (a job queue or timer) and send when it is due.

```python
class BotsCantSendScheduledMessages(BadRequest)
```

## `BusinessConnectionNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “business connection not found”: Telegram sends “Bad Request: business connection not found” (the error catalogue).

What to do: business_connection_id is empty or names no business connection of the bot: pass it exactly as the BusinessConnection of a business_connection update, or the business_connection_id of a business message, gave it.

```python
class BusinessConnectionNotFound(BadRequest)
```

## `BusinessMessagesCantBeSentAsEphemeralRepliesTo`

Error (tgforge.errors). `error_code` 400 with a description containing “business messages can't be sent as ephemeral replies to callback queries”: Telegram sends “Bad Request: business messages can't be sent as ephemeral replies to callback queries” (the error catalogue).

What to do: A send method got business_connection_id together with ephemeral_message_parameters that make the message an ephemeral reply to a callback query (a callback_query_id without receiver_user_id), which a business message can't be: leave business_connection_id out of the ephemeral reply, or send the business message without ephemeral_message_parameters.

```python
class BusinessMessagesCantBeSentAsEphemeralRepliesTo(BadRequest)
```

## `ButtonDataInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_data_invalid”.

What to do: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

```python
class ButtonDataInvalid(BadRequest)
```

## `ButtonInChannelChat`

Error (tgforge.errors). `error_code` 400 with a description containing “button in a channel chat, because users will not be able to use the button without knowing bot's username”: Telegram sends “Bad Request: can't use … button in a channel chat, because users will not be able to use the button without knowing bot's username” (the error catalogue).

What to do: A message sent, copied or edited in a channel or a channel's direct messages chat has a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button: messages there don't show the bot's username, which such a button needs, so leave that button out of messages in these chats.

```python
class ButtonInChannelChat(BadRequest)
```

## `ButtonMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “button must be non-empty”: Telegram sends “Bad Request: button must be non-empty” (the error catalogue).

What to do: tdlib got a null button in a rich message; the Bot API server builds every RichMessageButton itself (a missing one gets "InlineButton must be an Object"), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ButtonMustBeNonEmpty(BadRequest)
```

## `ButtonRowMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “button row must be non-empty”: Telegram sends “Bad Request: button row must be non-empty” (the error catalogue).

What to do: An InputRichBlockButtons block of the rich message has an empty buttons list: give it 1-8 RichMessageButton items, or leave the block out.

```python
class ButtonRowMustBeNonEmpty(BadRequest)
```

## `ButtonTypeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “button type must be non-empty”: Telegram sends “Bad Request: button type must be non-empty” (the error catalogue).

What to do: tdlib got the button of answer_inline_query without its kind; the Bot API server takes it from start_parameter or web_app and refuses an InlineQueryResultsButton with neither, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class ButtonTypeMustBeNonEmpty(BadRequest)
```

## `ButtonUrlInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_url_invalid” or “inline keyboard button url”.

What to do: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

```python
class ButtonUrlInvalid(BadRequest)
```

## `CallbackQueryModeMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “callback query mode must be non-empty”: Telegram sends “Bad Request: callback query mode must be non-empty” (the error catalogue).

What to do: tdlib got a callback query mode setting without a mode; the Bot API server builds the mode from set_my_settings' callback_query_mode and answers any value other than "default", "auto" or "inline" itself, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CallbackQueryModeMustBeNonEmpty(BadRequest)
```

## `CantAccessChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the chat”: Telegram sends “Bad Request: can't access the chat” (the error catalogue).

What to do: The bot has no access to this chat: it is not a member (never added, removed or banned), or the chat is private or gone; have the bot added to the chat, or use the chat_id of a chat the bot is in.

```python
class CantAccessChat(BadRequest)
```

## `CantAccessChatToCopyMessageFrom`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the chat to copy message from”: Telegram sends “Bad Request: can't access the chat to copy message from” (the error catalogue).

What to do: tdlib could not access the from_chat_id of a copy_message sent as an ephemeral message (ephemeral_message_parameters with receiver_user_id, only through bot.call()), which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: copy only from chats the bot is still in.

```python
class CantAccessChatToCopyMessageFrom(BadRequest)
```

## `CantAccessChatToForwardMessagesFrom`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the chat to forward messages from”: Telegram sends “Bad Request: can't access the chat to forward messages from” (the error catalogue).

What to do: tdlib could not access the from_chat_id of forward_message, forward_messages, copy_message or copy_messages, which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: forward or copy only from chats the bot is still in.

```python
class CantAccessChatToForwardMessagesFrom(BadRequest)
```

## `CantAccessStory`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the story”: Telegram sends “Bad Request: can't access the story” (the error catalogue).

What to do: tdlib can't reach the chat that posted the story of a new story message; the Bot API server never sends a story as new message content (forward_message and copy_message take story messages by another path), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantAccessStory(BadRequest)
```

## `CantAccessStoryToRepost`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the story to repost”: Telegram sends “Bad Request: can't access the story to repost” (the error catalogue).

What to do: tdlib can't reach the chat of a story that a user account reposts; a bot reposts with repost_story, which takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

```python
class CantAccessStoryToRepost(BadRequest)
```

## `CantAccessTopic`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the topic”: Telegram sends “Bad Request: can't access the topic” (the error catalogue).

What to do: tdlib could not reach a topic to mark it (or its chat) as unread, an action of a user account; tdlib refuses it to bots and never passes this error on to a request, so the Bot API never returns it.

```python
class CantAccessTopic(BadRequest)
```

## `CantAccessUser`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the user”: Telegram sends “Bad Request: can't access the user” (the error catalogue).

What to do: tdlib can't use the user the request names: the bot has not met them (no update from them) or their account is gone; take user_id from an update the bot received from that user.

```python
class CantAccessUser(BadRequest)
```

## `CantAccessVerifiedEntity`

Error (tgforge.errors). `error_code` 400 with a description containing “can't access the verified entity”: Telegram sends “Bad Request: can't access the verified entity” (the error catalogue).

What to do: The user or chat whose verification is changed is out of the bot's reach: remove_user_verification and remove_chat_verification go on with an id the bot has never met, which then fails here. Pass the id of a user or chat as Telegram gave it to the bot, e.g. one it verified with verify_user or verify_chat.

```python
class CantAccessVerifiedEntity(BadRequest)
```

## `CantAddAnotherOwnerToChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add another owner to the chat”: Telegram sends “Bad Request: can't add another owner to the chat” (the error catalogue).

What to do: tdlib was asked to make a member the chat's owner, which only an ownership transfer does; the Bot API server never asks for the owner status (promote_chat_member makes administrators), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantAddAnotherOwnerToChat(BadRequest)
```

## `CantAddChatsAsChatMembers`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add chats as chat members”: Telegram sends “Bad Request: can't add chats as chat members” (the error catalogue).

What to do: tdlib was asked to make a chat (a channel) a member of the chat; the Bot API server only bans and unbans sender chats (ban_chat_sender_chat, unban_chat_sender_chat), never adds one, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantAddChatsAsChatMembers(BadRequest)
```

## `CantAddLocalMessageToChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add a local message to the chat”: Telegram sends “Bad Request: can't add a local message to the chat” (the error catalogue).

What to do: tdlib was asked to add a local message to a channel's direct messages chat, which can't take one; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

```python
class CantAddLocalMessageToChat(BadRequest)
```

## `CantAddLocalMessageWithSpecifiedContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add a local message with the specified content”: Telegram sends “Bad Request: can't add a local message with the specified content” (the error catalogue).

What to do: tdlib got content it does not store as a local message (one kept on this device only); only user accounts add local messages (tdlib refuses a bot first), so no Bot API method is known to cause it.

```python
class CantAddLocalMessageWithSpecifiedContent(BadRequest)
```

## `CantAddLocalMessageWithoutContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't add local message without content”: Telegram sends “Bad Request: can't add local message without content” (the error catalogue).

What to do: tdlib got a local message (one kept on this device only) without content; only user accounts add local messages (tdlib refuses a bot first), so no Bot API method is known to cause it.

```python
class CantAddLocalMessageWithoutContent(BadRequest)
```

## `CantBanChatsInBasicGroups`

Error (tgforge.errors). `error_code` 400 with a description containing “can't ban chats in basic groups”: Telegram sends “Bad Request: can't ban chats in basic groups” (the error catalogue).

What to do: ban_chat_sender_chat got a basic group's chat_id: sender chats are banned and unbanned in supergroups and channels only, so leave basic groups out.

```python
class CantBanChatsInBasicGroups(BadRequest)
```

## `CantBanMembersInPrivateChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't ban members in private chats”: Telegram sends “Bad Request: can't ban members in private chats” (the error catalogue).

What to do: ban_chat_member or ban_chat_sender_chat got a private chat's chat_id: a private chat has no members to ban; ban in groups, supergroups and channels only.

```python
class CantBanMembersInPrivateChats(BadRequest)
```

## `CantBeMixedWithOtherMediaTypes`

Error (tgforge.errors). `error_code` 400 with a description containing “can't be mixed with other media types”: Telegram sends “Bad Request: … can't be mixed with other media types” (the error catalogue).

What to do: The album of send_media_group mixes audio files or documents (the first word says which) with another kind: group audio files only with audio files, documents only with documents, and photos, live photos and videos together; send the rest as another album or message.

```python
class CantBeMixedWithOtherMediaTypes(BadRequest)
```

## `CantChangeChannelChatPermissions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change channel chat permissions”: Telegram sends “Bad Request: can't change channel chat permissions” (the error catalogue).

What to do: set_chat_permissions got a channel's chat_id: a channel has no default member permissions (only administrators post there); call it for groups and supergroups only.

```python
class CantChangeChannelChatPermissions(BadRequest)
```

## `CantChangeChatPhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change chat photo”: Telegram sends “Bad Request: can't change chat photo” (the error catalogue).

What to do: set_chat_photo or delete_chat_photo got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which has no photo of its own: change the photo of its parent channel (ChatFullInfo.parent_chat) instead.

```python
class CantChangeChatPhoto(BadRequest)
```

## `CantChangeCommandsInChannelChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change commands in channel chats”: Telegram sends “Bad Request: can't change commands in channel chats” (the error catalogue).

What to do: The chat_id of the scope (BotCommandScopeChat, BotCommandScopeChatAdministrators or BotCommandScopeChatMember) of set_my_commands, delete_my_commands or get_my_commands is a channel's: commands are shown in private chats, groups and supergroups only, so pass one of those chats.

```python
class CantChangeCommandsInChannelChats(BadRequest)
```

## `CantChangeMediaTypeInAlbum`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change media type in the album”: Telegram sends “Bad Request: can't change media type in the album” (the error catalogue).

What to do: edit_message_media would change an item of an album from or to an audio or a document: an item of an audio album can become only another audio, one of a document album only another document, and a photo, live photo or video only one of those three.

```python
class CantChangeMediaTypeInAlbum(BadRequest)
```

## `CantChangeOwnerInBasicGroupChats`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change owner in basic group chats”: Telegram sends “Bad Request: can't change owner in basic group chats” (the error catalogue).

What to do: tdlib was asked to give a member of a basic group the owner status; the Bot API server never asks for it (promote_chat_member makes administrators, in supergroups and channels only), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantChangeOwnerInBasicGroupChats(BadRequest)
```

## `CantChangePrivateChatAvailableReactions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat available reactions”: Telegram sends “Bad Request: can't change private chat available reactions” (the error catalogue).

What to do: tdlib was asked to change the reactions allowed in a private chat; no Bot API method sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantChangePrivateChatAvailableReactions(BadRequest)
```

## `CantChangePrivateChatDescription`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat description”: Telegram sends “Bad Request: can't change private chat description” (the error catalogue).

What to do: set_chat_description got a private chat's chat_id: it sets the description of a group, supergroup or channel only; the bot's own description is set with set_my_description.

```python
class CantChangePrivateChatDescription(BadRequest)
```

## `CantChangePrivateChatPermissions`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat permissions”: Telegram sends “Bad Request: can't change private chat permissions” (the error catalogue).

What to do: set_chat_permissions got a private chat's chat_id: default member permissions exist in groups and supergroups only, so leave private chats out.

```python
class CantChangePrivateChatPermissions(BadRequest)
```

## `CantChangePrivateChatPhoto`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat photo”: Telegram sends “Bad Request: can't change private chat photo” (the error catalogue).

What to do: set_chat_photo was called for a private chat, whose photo is the user's own: the Bot API changes the photos of groups, supergroups and channels only; pass the chat_id of one of those.

```python
class CantChangePrivateChatPhoto(BadRequest)
```

## `CantChangePrivateChatTitle`

Error (tgforge.errors). `error_code` 400 with a description containing “can't change private chat title”: Telegram sends “Bad Request: can't change private chat title” (the error catalogue).

What to do: set_chat_title got a private chat's chat_id: only a group, supergroup or channel has a title a bot can set; a private chat shows the user's name.

```python
class CantChangePrivateChatTitle(BadRequest)
```

## `CantCopyMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't copy message”: Telegram sends “Bad Request: can't copy message” (the error catalogue).

What to do: tdlib can't copy this message into an ephemeral message: copy_message through bot.call() with ephemeral_message_parameters naming receiver_user_id. Service messages, paid media, giveaways, giveaway winners, invoices, widget messages, self-destructing media and a quiz whose correct answers the bot doesn't know never are; an ordinary copy_message answers "The message can't be copied" instead.

```python
class CantCopyMessage(BadRequest)
```

## `CantCopyMessageContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't copy message content”: Telegram sends “Bad Request: can't copy message content” (the error catalogue).

What to do: tdlib found the message but could not rebuild its content for an ephemeral copy (copy_message through bot.call() with ephemeral_message_parameters naming receiver_user_id), as a story whose poster's chat the bot can't reach: send such content anew with the matching send_* method.

```python
class CantCopyMessageContent(BadRequest)
```

## `CantDeleteChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't delete the chat”: Telegram sends “Bad Request: can't delete the chat” (the error catalogue).

What to do: tdlib was asked to delete a sponsored chat that can't be deleted; only user accounts have sponsored chats and delete chats or their history (tdlib refuses a bot's request for it first), so the Bot API never returns it.

```python
class CantDeleteChat(BadRequest)
```

## `CantDeleteChatHistoryWithoutRemovingChat`

Error (tgforge.errors). `error_code` 400 with a description containing “can't delete chat history without removing the chat”: Telegram sends “Bad Request: can't delete chat history without removing the chat” (the error catalogue).

What to do: tdlib was asked to clear the history of a sponsored chat while keeping it in the chat list; only user accounts have sponsored chats and clear chat histories (tdlib refuses a bot's request for it first), so the Bot API never returns it.

```python
class CantDeleteChatHistoryWithoutRemovingChat(BadRequest)
```

## `CantDeleteHistoryOf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't delete history of”: Telegram sends “Bad Request: can't delete history of … only for self” (the error catalogue).

What to do: tdlib refused to delete a chat's history for the bot alone, which bots can't do: it gets there when ban_chat_member names the bot's own user_id with revoke_messages=True in a basic group the bot has already left. The Bot API server answers that itself first (bot is not a member of the group chat), so this is seen only when the bot left the group just before the request: nothing is left to do, the bot is out of the group.

```python
class CantDeleteHistoryOf(BadRequest)
```

## `CantDownloadOrGenerateFile`

Error (tgforge.errors). `error_code` 400 with a description containing “can't download or generate the file”: Telegram sends “Bad Request: can't download or generate the file” (the error catalogue).

What to do: tdlib holds neither a copy of the file on Telegram's servers to download nor a way to make it, so get_file can't fetch it: take the file_id anew from an update that carries the file and call get_file again.

```python
class CantDownloadOrGenerateFile(BadRequest)
```

## `CantEditChatAdministrators`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit chat administrators”: Telegram sends “Bad Request: can't edit chat administrators” (the error catalogue).

What to do: Telegram's servers did not confirm a change of a basic group's administrators; the Bot API server answers basic-group promotions itself first, and only the group's creator, never a bot, gets this far, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantEditChatAdministrators(BadRequest)
```

## `CantEditChatOwner`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit chat owner”: Telegram sends “Bad Request: can't edit chat owner” (the error catalogue).

What to do: A member method named the owner (ChatMemberOwner) in a channel's direct messages chat (Chat.is_direct_messages), where the owner's record can't be changed: leave that user out of the member methods there.

```python
class CantEditChatOwner(BadRequest)
```

## `CantEditLiveLocationInScheduledMessage`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit live location in scheduled message”: Telegram sends “Bad Request: can't edit live location in scheduled message” (the error catalogue).

What to do: tdlib refuses to edit the live location of a scheduled message; only user accounts schedule messages (tdlib refuses a bot first, and the Bot API server names no scheduled message), so no Bot API method is known to cause it.

```python
class CantEditLiveLocationInScheduledMessage(BadRequest)
```

## `CantEditMessageWithoutNewContent`

Error (tgforge.errors). `error_code` 400 with a description containing “can't edit message without new content”: Telegram sends “Bad Request: can't edit message without new content” (the error catalogue).

What to do: tdlib got an edit without new content; the Bot API server always passes the new text, media or caption of an edit (it refuses a missing one itself), so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantEditMessageWithoutNewContent(BadRequest)
```

## `CantEnableSelfDestructionForMedia`

Error (tgforge.errors). `error_code` 400 with a description containing “can't enable self-destruction for media”: Telegram sends “Bad Request: can't enable self-destruction for media” (the error catalogue).

What to do: tdlib got media marked to self-destruct where it does not take that (the new media of an edit); the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class CantEnableSelfDestructionForMedia(BadRequest)
```

## `CantFindEndOf`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of”, the text of `CantParseEntities` around “Bad Request: can't find end of … entity at byte offset …”, or that text alone (the error catalogue).

What to do: A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally.

```python
class CantFindEndOf(CantParseEntities)
```

## `CantFindEndOfEntityStartingAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of the entity starting at byte offset”, the text of `CantParseEntities` around “Bad Request: can't find end of the entity starting at byte offset …”, or that text alone (the error catalogue).

What to do: A legacy Markdown entity (*, _, ` or [) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined.

```python
class CantFindEndOfEntityStartingAtByteOffset(CantParseEntities)
```

## `CantFindEndOfUrlAtByteOffset`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end of a url at byte offset”, the text of `CantParseEntities` around “Bad Request: can't find end of a URL at byte offset …”, or that text alone (the error catalogue).

What to do: A MarkdownV2 link, [text] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\" inside the URL with a backslash.

```python
class CantFindEndOfUrlAtByteOffset(CantParseEntities)
```

## `CantFindEndTagCorrespondingToStartTag`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities: can't find end tag corresponding to start tag”, the text of `CantParseEntities` around “Bad Request: can't find end tag corresponding to start tag "…"”, or that text alone (the error catalogue).

What to do: An HTML tag opened in the text has no closing tag: close every <b>, <i>, <a>, ... in the reverse order of opening, or escape "<" as &lt; where it is plain text.

```python
class CantFindEndTagCorrespondingToStartTag(CantParseEntities)
```

## `CantFindMessageToCopy`

Error (tgforge.errors). `error_code` 400 with a description containing “can't find message to copy”: Telegram sends “Bad Request: can't find message to copy” (the error catalogue).

What to do: The message to copy was no longer there when the copy was made, most likely deleted at that moment: treat it like a deleted message and skip it, as no retry can bring it back.

```python
class CantFindMessageToCopy(BadRequest)
```
