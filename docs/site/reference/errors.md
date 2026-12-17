# Errors

Every exception of `tgforge.errors`; a Bot API error answer is raised as the most specific one.

### `BadResponse` { #BadResponse }

Error (tgforge.errors).

```python
class BadResponse(TransportError)
```

An answer arrived but is not a Bot API envelope (HTML from a proxy, an empty body, a 502 without JSON).

What to do: Something between the bot and the Bot API answered instead of it: check base_url and the proxy, or retry later if Telegram is down.

### `NetworkError` { #NetworkError }

Error (tgforge.errors).

```python
class NetworkError(TransportError)
```

No answer arrived: the connection failed, was reset or was refused, or the proxy failed.

The request may or may not have reached Telegram, so repeating it can send a message twice.

What to do: Check the network, the proxy and base_url; the request may or may not have reached Telegram.

### `TimedOut` { #TimedOut }

Error (tgforge.errors).

```python
class TimedOut(NetworkError)
```

A timeout of the HTTP client expired (connect, read, write or pool).

As with any [`NetworkError`](#NetworkError), the request may or may not have reached Telegram.

What to do: Telegram or the network is slow: retry later or give the bot a client with longer timeouts; the request may or may not have reached Telegram.

### `TransportError` { #TransportError }

Error (tgforge.errors).

```python
class TransportError
```

A request ended without a Bot API answer: a network failure, a timeout or an answer that is not an envelope.

Not a [`TelegramError`](#TelegramError): those are error answers of the Bot API itself. `method` is the Bot API method that was called. The `httpx` error, if any, is `__cause__`.

What to do: Check the network, the proxy and base_url; repeating the request later may succeed.

### `UndecodableResult` { #UndecodableResult }

Error (tgforge.errors).

```python
class UndecodableResult
```

Telegram answered `ok`, but the `result` does not decode into the method's return type.

Usually a Bot API addition newer than this release (a new [`MessageOrigin`](types.md#MessageOrigin) type, say). The call \*\*was done\*\* on Telegram's side (the message sent, the query answered): repeating it would do it again. Neither a [`TelegramError`](#TelegramError) (Telegram refused, nothing done) nor a [`TransportError`](#TransportError) (no answer, or not a Bot API one). `raw` holds the result as plain JSON, as `bot.call(...)` returns it; the `msgspec` error is `__cause__`. The message names the method and the decoding error, never the result (user data).

What to do: The call succeeded on Telegram's side, do not repeat it; error.raw holds the result as plain JSON. This release may be older than the Bot API: upgrade tgforge, or make this call with bot.call(...), which returns the result as plain JSON.

### `UndecodableUpdate` { #UndecodableUpdate }

Error (tgforge.errors).

```python
class UndecodableUpdate
```

An update from Telegram that failed to decode, reported to the error handler.

Usually a Bot API addition newer than this release (a new `ChatMember.status`, say). The update is not lost: `raw` holds it as plain JSON and the `msgspec` error is `__cause__`. The error handler receives it with `update` as its second argument: the `Update(update_id=…)` without a kind that took its place in the batch, or `None` when even the `update_id` could not be read. The message names the update and the decoding error, never the payload (user data). Reported, not raised: `bot.get_updates()` still returns the batch.

What to do: This release may be older than the Bot API; upgrading tgforge usually fixes it.

### `AcceptedGiftTypesArentSpecified` { #AcceptedGiftTypesArentSpecified }

Error (tgforge.errors).

```python
class AcceptedGiftTypesArentSpecified(BadRequest)
```

`error_code` 400 with a description containing “accepted gift types aren't specified”: Telegram sends “Bad Request: accepted gift types aren't specified” (the error catalogue).

Hint: accepted_gift_types of set_business_account_gift_settings is missing or an empty str (tgforge leaves out a None): pass an AcceptedGiftTypes with each kind of gift set to True or False.

What to do: accepted_gift_types of set_business_account_gift_settings is missing or an empty str (tgforge leaves out a None): pass an AcceptedGiftTypes with each kind of gift set to True or False.

### `AddressMustBeNonEmpty` { #AddressMustBeNonEmpty }

Error (tgforge.errors).

```python
class AddressMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “address must be non-empty”: Telegram sends “Bad Request: address must be non-empty” (the error catalogue).

Hint: tdlib checks addresses only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks addresses only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `AdministratorListIsInaccessible` { #AdministratorListIsInaccessible }

Error (tgforge.errors).

```python
class AdministratorListIsInaccessible(BadRequest)
```

`error_code` 400 with a description containing “administrator list is inaccessible”: Telegram sends “Bad Request: administrator list is inaccessible” (the error catalogue).

Hint: The bot may not get this chat's administrators (for a channel, only its administrators can): have the bot made an administrator of the chat, then call get_chat_administrators again.

What to do: The bot may not get this chat's administrators (for a channel, only its administrators can): have the bot made an administrator of the chat, then call get_chat_administrators again.

### `AggressiveAntiSpamChecksCanBeEnabledInSupergroups` { #AggressiveAntiSpamChecksCanBeEnabledInSupergroups }

Error (tgforge.errors).

```python
class AggressiveAntiSpamChecksCanBeEnabledInSupergroups(BadRequest)
```

`error_code` 400 with a description containing “aggressive anti-spam checks can be enabled in supergroups only”: Telegram sends “Bad Request: aggressive anti-spam checks can be enabled in supergroups only” (the error catalogue).

Hint: tdlib was asked to turn on aggressive anti-spam checks outside a supergroup; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib was asked to turn on aggressive anti-spam checks outside a supergroup; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `AggressiveAntiSpamChecksCantBeEnabledInBroadcast` { #AggressiveAntiSpamChecksCantBeEnabledInBroadcast }

Error (tgforge.errors).

```python
class AggressiveAntiSpamChecksCantBeEnabledInBroadcast(BadRequest)
```

`error_code` 400 with a description containing “aggressive anti-spam checks can't be enabled in broadcast supergroups”: Telegram sends “Bad Request: aggressive anti-spam checks can't be enabled in broadcast supergroups” (the error catalogue).

Hint: tdlib was asked to turn on aggressive anti-spam checks in a channel, which can't have them; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib was asked to turn on aggressive anti-spam checks in a channel, which can't have them; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `AnchorNameMustBeEncodedInUtf8` { #AnchorNameMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class AnchorNameMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “anchor name must be encoded in utf-8”: Telegram sends “Bad Request: anchor name must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so an anchor name arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose RichTextAnchor.name, RichTextAnchorLink.anchor_name or InputRichBlockAnchor.name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an anchor name of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so an anchor name arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose RichTextAnchor.name, RichTextAnchorLink.anchor_name or InputRichBlockAnchor.name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an anchor name of plain text.

### `AnimatedStickerMustBeUploadedAsInputFile` { #AnimatedStickerMustBeUploadedAsInputFile }

Error (tgforge.errors).

```python
class AnimatedStickerMustBeUploadedAsInputFile(BadRequest)
```

`error_code` 400 with a description containing “animated sticker must be uploaded as an inputfile”: Telegram sends “Bad Request: animated sticker must be uploaded as an InputFile” (the error catalogue).

Hint: create_new_sticker_set without stickers, or add_sticker_to_set or replace_sticker_in_set without sticker, took the old form of these methods (tgs_sticker, which the Bot API docs no longer list: bot.call() only), and its tgs_sticker is a str (a file_id or a URL) or an attach:// name whose file is not in the request: that form takes an animated sticker as a new upload only. Pass an InputSticker with format "animated" in sticker or stickers.

What to do: create_new_sticker_set without stickers, or add_sticker_to_set or replace_sticker_in_set without sticker, took the old form of these methods (tgs_sticker, which the Bot API docs no longer list: bot.call() only), and its tgs_sticker is a str (a file_id or a URL) or an attach:// name whose file is not in the request: that form takes an animated sticker as a new upload only. Pass an InputSticker with format "animated" in sticker or stickers.

### `AnimatedStickersCantBeUploadedByUrl` { #AnimatedStickersCantBeUploadedByUrl }

Error (tgforge.errors).

```python
class AnimatedStickersCantBeUploadedByUrl(BadRequest)
```

`error_code` 400 with a description containing “animated stickers can't be uploaded by url”: Telegram sends “Bad Request: animated stickers can't be uploaded by URL” (the error catalogue).

Hint: An "animated" sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) was given as an HTTP URL, which Telegram doesn't fetch for .TGS files: upload the file as an InputFile, or pass the file_id of one already on Telegram's servers.

What to do: An "animated" sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) was given as an HTTP URL, which Telegram doesn't fetch for .TGS files: upload the file as an InputFile, or pass the file_id of one already on Telegram's servers.

### `AnimationMustBeNonEmpty` { #AnimationMustBeNonEmpty }

Error (tgforge.errors).

```python
class AnimationMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “animation must be non-empty”: Telegram sends “Bad Request: animation must be non-empty” (the error catalogue).

Hint: tdlib got the animation with no file in it; the Bot API server rejects a missing or empty animation itself ("there is no animation in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the animation with no file in it; the Bot API server rejects a missing or empty animation itself ("there is no animation in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `AtLeast1StickerMustBeSpecified` { #AtLeast1StickerMustBeSpecified }

Error (tgforge.errors).

```python
class AtLeast1StickerMustBeSpecified(BadRequest)
```

`error_code` 400 with a description containing “at least 1 sticker must be specified”: Telegram sends “Bad Request: at least 1 sticker must be specified” (the error catalogue).

Hint: create_new_sticker_set got an empty stickers list: pass 1-50 InputSticker objects for the new set.

What to do: create_new_sticker_set got an empty stickers list: pass 1-50 InputSticker objects for the new set.

### `AtLeastOneChatTypeMustBeAllowed` { #AtLeastOneChatTypeMustBeAllowed }

Error (tgforge.errors).

```python
class AtLeastOneChatTypeMustBeAllowed(BadRequest)
```

`error_code` 400 with a description containing “at least one chat type must be allowed”: Telegram sends “Bad Request: at least one chat type must be allowed” (the error catalogue).

Hint: No chat type is allowed: SwitchInlineQueryChosenChat and save_prepared_inline_message need at least one of allow_user_chats, allow_bot_chats, allow_group_chats and allow_channel_chats set to True.

What to do: No chat type is allowed: SwitchInlineQueryChosenChat and save_prepared_inline_message need at least one of allow_user_chats, allow_bot_chats, allow_group_chats and allow_channel_chats set to True.

### `AudioMustBeNonEmpty` { #AudioMustBeNonEmpty }

Error (tgforge.errors).

```python
class AudioMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “audio must be non-empty”: Telegram sends “Bad Request: audio must be non-empty” (the error catalogue).

Hint: tdlib got the audio with no file in it; the Bot API server rejects a missing or empty audio itself ("there is no audio in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the audio with no file in it; the Bot API server rejects a missing or empty audio itself ("there is no audio in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `AudioPerformerMustBeEncodedInUtf8` { #AudioPerformerMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class AudioPerformerMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “audio performer must be encoded in utf-8”: Telegram sends “Bad Request: audio performer must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the performer of an InputMediaAudio arrived as JSON text written outside tgforge: media of send_media_group, edit_message_media or another method taking an InputMediaAudio passed as a str, e.g. made with json.dumps, whose performer holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputMediaAudio objects, or a performer of plain text. For send_audio's own performer, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the performer of an InputMediaAudio arrived as JSON text written outside tgforge: media of send_media_group, edit_message_media or another method taking an InputMediaAudio passed as a str, e.g. made with json.dumps, whose performer holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputMediaAudio objects, or a performer of plain text. For send_audio's own performer, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `AudioTitleMustBeEncodedInUtf8` { #AudioTitleMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class AudioTitleMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “audio title must be encoded in utf-8”: Telegram sends “Bad Request: audio title must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of an InputMediaAudio arrived as JSON text written outside tgforge: media of send_media_group, edit_message_media or another method taking an InputMediaAudio passed as a str, e.g. made with json.dumps, whose title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputMediaAudio objects, or a title of plain text. For send_audio's own title, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of an InputMediaAudio arrived as JSON text written outside tgforge: media of send_media_group, edit_message_media or another method taking an InputMediaAudio passed as a str, e.g. made with json.dumps, whose title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputMediaAudio objects, or a title of plain text. For send_audio's own title, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `BackgroundMustBeNonNull` { #BackgroundMustBeNonNull }

Error (tgforge.errors).

```python
class BackgroundMustBeNonNull(BadRequest)
```

`error_code` 400 with a description containing “background must be non-null”: Telegram sends “Bad Request: background must be non-null” (the error catalogue).

Hint: tdlib got a chat or profile photo made from a sticker, without its background fill; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a chat or profile photo made from a sticker, without its background fill; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

### `BadRequest` { #BadRequest }

Error (tgforge.errors).

```python
class BadRequest(TelegramError)
```

`error_code` 400: Telegram rejected the request (a parameter, a missing right, a deleted message, …).

Hint: Check the parameters and the bot's rights against the docs of the method.

What to do: Check the parameters and the bot's rights against the docs of the method.

### `BasicGroupIsTooSmall` { #BasicGroupIsTooSmall }

Error (tgforge.errors).

```python
class BasicGroupIsTooSmall(BadRequest)
```

`error_code` 400 with a description containing “the basic group is too small”: Telegram sends “Bad Request: the basic group is too small” (the error catalogue).

Hint: tdlib checks whether a basic group is big enough for hidden members or aggressive anti-spam checks only to fill flags of its full info and passes this error to no request, so the Bot API never returns it.

What to do: tdlib checks whether a basic group is big enough for hidden members or aggressive anti-spam checks only to fill flags of its full info and passes this error to no request, so the Bot API never returns it.

### `BasicGroupNotFound` { #BasicGroupNotFound }

Error (tgforge.errors).

```python
class BasicGroupNotFound(BadRequest)
```

`error_code` 400 with a description containing “basic group not found”: Telegram sends “Bad Request: basic group not found” (the error catalogue).

Hint: tdlib checks a basic group's hidden members and aggressive anti-spam settings only to fill flags of its full info and passes this error to no request, so the Bot API never returns it.

What to do: tdlib checks a basic group's hidden members and aggressive anti-spam settings only to fill flags of its full info and passes this error to no request, so the Bot API never returns it.

### `BlockIsNotAllowed` { #BlockIsNotAllowed }

Error (tgforge.errors).

```python
class BlockIsNotAllowed(BadRequest)
```

`error_code` 400 with a description containing “block is not allowed”: Telegram sends “Bad Request: block is not allowed” (the error catalogue).

Hint: tdlib got an icon or diff rich text (richTextIcon, richTextDiff), which it takes only from Telegram; the Bot API server never builds them, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an icon or diff rich text (richTextIcon, richTextDiff), which it takes only from Telegram; the Bot API server never builds them, so a bot sees this only from a modified Bot API server; ask its operator.

### `BlockMustBeNonEmpty` { #BlockMustBeNonEmpty }

Error (tgforge.errors).

```python
class BlockMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “block must be non-empty”: Telegram sends “Bad Request: block must be non-empty” (the error catalogue).

Hint: tdlib got an empty block in the blocks of a rich message; the Bot API server builds one block for each InputRichBlock it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty block in the blocks of a rich message; the Bot API server builds one block for each InputRichBlock it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

### `BoostsRequired` { #BoostsRequired }

Error (tgforge.errors).

```python
class BoostsRequired(BadRequest)
```

`error_code` 400 with a description containing “boosts_required”: Telegram sends “Bad Request: BOOSTS_REQUIRED” (the error catalogue).

Hint: Telegram's code for an action the chat needs more boosts for (BOOSTS_REQUIRED), which tdlib knows from posting stories to a channel. The Bot API posts stories only to business accounts (post_story, repost_story), so no Bot API method is known to cause it.

What to do: Telegram's code for an action the chat needs more boosts for (BOOSTS_REQUIRED), which tdlib knows from posting stories to a channel. The Bot API posts stories only to business accounts (post_story, repost_story), so no Bot API method is known to cause it.

### `BotAppInvalid` { #BotAppInvalid }

Error (tgforge.errors).

```python
class BotAppInvalid(BadRequest)
```

`error_code` 400 with a description containing “bot_app_invalid”: Telegram sends “Bad Request: BOT_APP_INVALID” (the error catalogue).

Hint: Telegram's code for a Mini App short name that is not among the bot's Mini Apps (BOT_APP_INVALID). Only user accounts look a Mini App up by its short name (a t.me/&lt;bot_username>/&lt;short_name> link), so no Bot API method is known to cause it.

What to do: Telegram's code for a Mini App short name that is not among the bot's Mini Apps (BOT_APP_INVALID). Only user accounts look a Mini App up by its short name (a t.me/&lt;bot_username>/&lt;short_name> link), so no Bot API method is known to cause it.

### `BotBlocked` { #BotBlocked }

Error (tgforge.errors).

```python
class BotBlocked(Forbidden)
```

`error_code` 403 with a description containing “bot was blocked by the user”.

Hint: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

What to do: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

### `BotCantBeEdited` { #BotCantBeEdited }

Error (tgforge.errors).

```python
class BotCantBeEdited(BadRequest)
```

`error_code` 400 with a description containing “the bot can't be edited”: Telegram sends “Bad Request: the bot can't be edited” (the error catalogue).

Hint: tdlib refused a user account's change to a bot it doesn't own; a bot changes only itself, by a path without this check, so the Bot API never returns it.

What to do: tdlib refused a user account's change to a bot it doesn't own; a bot changes only itself, by a path without this check, so the Bot API never returns it.

### `BotCommandScopeMustBeObject` { #BotCommandScopeMustBeObject }

Error (tgforge.errors).

```python
class BotCommandScopeMustBeObject(CantParseBotCommandScope)
```

`error_code` 400 with a description containing “can't parse botcommandscope: …botcommandscope must be an object”, the text of [`CantParseBotCommandScope`](#CantParseBotCommandScope) around “Bad Request: botCommandScope must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: scope of set_my_commands, get_my_commands or delete_my_commands is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a BotCommandScope as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass one of the BotCommandScope types, such as BotCommandScopeDefault().

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a BotCommandScope as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass one of the BotCommandScope types, such as BotCommandScopeDefault().

### `BotIsntOwned` { #BotIsntOwned }

Error (tgforge.errors).

```python
class BotIsntOwned(BadRequest)
```

`error_code` 400 with a description containing “the bot isn't owned”: Telegram sends “Bad Request: the bot isn't owned” (the error catalogue).

Hint: tdlib was asked for the Telegram Stars of another bot, one the account doesn't own; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked for the Telegram Stars of another bot, one the account doesn't own; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

### `BotKicked` { #BotKicked }

Error (tgforge.errors).

```python
class BotKicked(Forbidden)
```

`error_code` 403 with a description containing “bot was kicked from”.

Hint: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

What to do: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

### `BotMustBeOwned` { #BotMustBeOwned }

Error (tgforge.errors).

```python
class BotMustBeOwned(BadRequest)
```

`error_code` 400 with a description containing “bot must be owned”: Telegram sends “Bad Request: bot must be owned” (the error catalogue).

Hint: tdlib refused to change the media previews of a bot that the user account doesn't own; media previews are managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

What to do: tdlib refused to change the media previews of a bot that the user account doesn't own; media previews are managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

### `BotMustHaveMainMiniApp` { #BotMustHaveMainMiniApp }

Error (tgforge.errors).

```python
class BotMustHaveMainMiniApp(BadRequest)
```

`error_code` 400 with a description containing “bot must have the main mini app”: Telegram sends “Bad Request: bot must have the main Mini App” (the error catalogue).

Hint: tdlib refused the media previews of a bot without a main Mini App; media previews are read and managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

What to do: tdlib refused the media previews of a bot without a main Mini App; media previews are read and managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

### `BotNotFound` { #BotNotFound }

Error (tgforge.errors).

```python
class BotNotFound(BadRequest)
```

`error_code` 400 with a description containing “bot not found”: Telegram sends “Bad Request: bot not found” (the error catalogue).

Hint: tdlib doesn't know the bot named by user_id; the Bot API server looks the user up itself first (get_managed_bot_token, replace_managed_bot_token, get_managed_bot_access_settings and set_managed_bot_access_settings answer "user not found"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib doesn't know the bot named by user_id; the Bot API server looks the user up itself first (get_managed_bot_token, replace_managed_bot_token, get_managed_bot_access_settings and set_managed_bot_access_settings answer "user not found"), so a bot sees this only from a modified Bot API server; ask its operator.

### `BotNotMember` { #BotNotMember }

Error (tgforge.errors).

```python
class BotNotMember(Forbidden)
```

`error_code` 403 with a description containing “bot is not a member of”.

Hint: Add the bot to the chat first (as an administrator to post in a channel), then retry.

What to do: Add the bot to the chat first (as an administrator to post in a channel), then retry.

### `BotSettingMustBeNonEmpty` { #BotSettingMustBeNonEmpty }

Error (tgforge.errors).

```python
class BotSettingMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “bot setting must be non-empty”: Telegram sends “Bad Request: bot setting must be non-empty” (the error catalogue).

Hint: tdlib got an empty item in the list of settings to change; the Bot API server builds one item for each parameter of set_my_settings it gets, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty item in the list of settings to change; the Bot API server builds one item for each parameter of set_my_settings it gets, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

### `BotUsernameMustBeEmptyForLoginUrlButtonsInRich` { #BotUsernameMustBeEmptyForLoginUrlButtonsInRich }

Error (tgforge.errors).

```python
class BotUsernameMustBeEmptyForLoginUrlButtonsInRich(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …bot username must be empty for login_url buttons in rich messages”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: bot username must be empty for login_url buttons in rich messages” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The login_url of a RichMessageButton (a button of an InputRichBlockButtons, or the button of a RichTextButton) has a bot_username: a login button of a rich message takes none, so leave bot_username out. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and from a RichTextButton in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: The login_url of a RichMessageButton (a button of an InputRichBlockButtons, or the button of a RichTextButton) has a bot_username: a login button of a rich message takes none, so leave bot_username out. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and from a RichTextButton in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `BotsCantSendScheduledMessages` { #BotsCantSendScheduledMessages }

Error (tgforge.errors).

```python
class BotsCantSendScheduledMessages(BadRequest)
```

`error_code` 400 with a description containing “bots can't send scheduled messages”: Telegram sends “Bad Request: bots can't send scheduled messages” (the error catalogue).

Hint: tdlib got a scheduling state for a bot's message; the Bot API server sends every message without one, so a bot sees this only from a modified Bot API server; ask its operator. To send later, keep the schedule on your side (a job queue or timer) and send when it is due.

What to do: tdlib got a scheduling state for a bot's message; the Bot API server sends every message without one, so a bot sees this only from a modified Bot API server; ask its operator. To send later, keep the schedule on your side (a job queue or timer) and send when it is due.

### `BusinessConnectionNotFound` { #BusinessConnectionNotFound }

Error (tgforge.errors).

```python
class BusinessConnectionNotFound(BadRequest)
```

`error_code` 400 with a description containing “business connection not found”: Telegram sends “Bad Request: business connection not found” (the error catalogue).

Hint: business_connection_id is empty or names no business connection of the bot: pass it exactly as the BusinessConnection of a business_connection update, or the business_connection_id of a business message, gave it.

What to do: business_connection_id is empty or names no business connection of the bot: pass it exactly as the BusinessConnection of a business_connection update, or the business_connection_id of a business message, gave it.

### `BusinessMessagesCantBeSentAsEphemeralRepliesTo` { #BusinessMessagesCantBeSentAsEphemeralRepliesTo }

Error (tgforge.errors).

```python
class BusinessMessagesCantBeSentAsEphemeralRepliesTo(BadRequest)
```

`error_code` 400 with a description containing “business messages can't be sent as ephemeral replies to callback queries”: Telegram sends “Bad Request: business messages can't be sent as ephemeral replies to callback queries” (the error catalogue).

Hint: A send method got business_connection_id together with ephemeral_message_parameters that make the message an ephemeral reply to a callback query (a callback_query_id without receiver_user_id), which a business message can't be: leave business_connection_id out of the ephemeral reply, or send the business message without ephemeral_message_parameters.

What to do: A send method got business_connection_id together with ephemeral_message_parameters that make the message an ephemeral reply to a callback query (a callback_query_id without receiver_user_id), which a business message can't be: leave business_connection_id out of the ephemeral reply, or send the business message without ephemeral_message_parameters.

### `ButtonDataInvalid` { #ButtonDataInvalid }

Error (tgforge.errors).

```python
class ButtonDataInvalid(BadRequest)
```

`error_code` 400 with a description containing “button_data_invalid”.

Hint: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

What to do: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

### `ButtonInChannelChat` { #ButtonInChannelChat }

Error (tgforge.errors).

```python
class ButtonInChannelChat(BadRequest)
```

`error_code` 400 with a description containing “button in a channel chat, because users will not be able to use the button without knowing bot's username”: Telegram sends “Bad Request: can't use … button in a channel chat, because users will not be able to use the button without knowing bot's username” (the error catalogue).

Hint: A message sent, copied or edited in a channel or a channel's direct messages chat has a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button: messages there don't show the bot's username, which such a button needs, so leave that button out of messages in these chats.

What to do: A message sent, copied or edited in a channel or a channel's direct messages chat has a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button: messages there don't show the bot's username, which such a button needs, so leave that button out of messages in these chats.

### `ButtonMustBeNonEmpty` { #ButtonMustBeNonEmpty }

Error (tgforge.errors).

```python
class ButtonMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “button must be non-empty”: Telegram sends “Bad Request: button must be non-empty” (the error catalogue).

Hint: tdlib got a null button in a rich message; the Bot API server builds every RichMessageButton itself (a missing one gets "InlineButton must be an Object"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a null button in a rich message; the Bot API server builds every RichMessageButton itself (a missing one gets "InlineButton must be an Object"), so a bot sees this only from a modified Bot API server; ask its operator.

### `ButtonRowMustBeNonEmpty` { #ButtonRowMustBeNonEmpty }

Error (tgforge.errors).

```python
class ButtonRowMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “button row must be non-empty”: Telegram sends “Bad Request: button row must be non-empty” (the error catalogue).

Hint: An InputRichBlockButtons block of the rich message has an empty buttons list: give it 1-8 RichMessageButton items, or leave the block out.

What to do: An InputRichBlockButtons block of the rich message has an empty buttons list: give it 1-8 RichMessageButton items, or leave the block out.

### `ButtonTypeMustBeNonEmpty` { #ButtonTypeMustBeNonEmpty }

Error (tgforge.errors).

```python
class ButtonTypeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “button type must be non-empty”: Telegram sends “Bad Request: button type must be non-empty” (the error catalogue).

Hint: tdlib got the button of answer_inline_query without its kind; the Bot API server takes it from start_parameter or web_app and refuses an InlineQueryResultsButton with neither, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the button of answer_inline_query without its kind; the Bot API server takes it from start_parameter or web_app and refuses an InlineQueryResultsButton with neither, so a bot sees this only from a modified Bot API server; ask its operator.

### `ButtonUrlInvalid` { #ButtonUrlInvalid }

Error (tgforge.errors).

```python
class ButtonUrlInvalid(BadRequest)
```

`error_code` 400 with a description containing “button_url_invalid” or “inline keyboard button url”.

Hint: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

What to do: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

### `CallbackQueryModeMustBeNonEmpty` { #CallbackQueryModeMustBeNonEmpty }

Error (tgforge.errors).

```python
class CallbackQueryModeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “callback query mode must be non-empty”: Telegram sends “Bad Request: callback query mode must be non-empty” (the error catalogue).

Hint: tdlib got a callback query mode setting without a mode; the Bot API server builds the mode from set_my_settings' callback_query_mode and answers any value other than "default", "auto" or "inline" itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a callback query mode setting without a mode; the Bot API server builds the mode from set_my_settings' callback_query_mode and answers any value other than "default", "auto" or "inline" itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantAccessChat` { #CantAccessChat }

Error (tgforge.errors).

```python
class CantAccessChat(BadRequest)
```

`error_code` 400 with a description containing “can't access the chat”: Telegram sends “Bad Request: can't access the chat” (the error catalogue).

Hint: The bot has no access to this chat: it is not a member (never added, removed or banned), or the chat is private or gone; have the bot added to the chat, or use the chat_id of a chat the bot is in.

What to do: The bot has no access to this chat: it is not a member (never added, removed or banned), or the chat is private or gone; have the bot added to the chat, or use the chat_id of a chat the bot is in.

### `CantAccessChatToCopyMessageFrom` { #CantAccessChatToCopyMessageFrom }

Error (tgforge.errors).

```python
class CantAccessChatToCopyMessageFrom(BadRequest)
```

`error_code` 400 with a description containing “can't access the chat to copy message from”: Telegram sends “Bad Request: can't access the chat to copy message from” (the error catalogue).

Hint: tdlib could not access the from_chat_id of a copy_message sent as an ephemeral message (ephemeral_message_parameters with receiver_user_id, only through bot.call()), which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: copy only from chats the bot is still in.

What to do: tdlib could not access the from_chat_id of a copy_message sent as an ephemeral message (ephemeral_message_parameters with receiver_user_id, only through bot.call()), which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: copy only from chats the bot is still in.

### `CantAccessChatToForwardMessagesFrom` { #CantAccessChatToForwardMessagesFrom }

Error (tgforge.errors).

```python
class CantAccessChatToForwardMessagesFrom(BadRequest)
```

`error_code` 400 with a description containing “can't access the chat to forward messages from”: Telegram sends “Bad Request: can't access the chat to forward messages from” (the error catalogue).

Hint: tdlib could not access the from_chat_id of forward_message, forward_messages, copy_message or copy_messages, which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: forward or copy only from chats the bot is still in.

What to do: tdlib could not access the from_chat_id of forward_message, forward_messages, copy_message or copy_messages, which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: forward or copy only from chats the bot is still in.

### `CantAccessStory` { #CantAccessStory }

Error (tgforge.errors).

```python
class CantAccessStory(BadRequest)
```

`error_code` 400 with a description containing “can't access the story”: Telegram sends “Bad Request: can't access the story” (the error catalogue).

Hint: tdlib can't reach the chat that posted the story of a new story message; the Bot API server never sends a story as new message content (forward_message and copy_message take story messages by another path), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib can't reach the chat that posted the story of a new story message; the Bot API server never sends a story as new message content (forward_message and copy_message take story messages by another path), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantAccessStoryToRepost` { #CantAccessStoryToRepost }

Error (tgforge.errors).

```python
class CantAccessStoryToRepost(BadRequest)
```

`error_code` 400 with a description containing “can't access the story to repost”: Telegram sends “Bad Request: can't access the story to repost” (the error catalogue).

Hint: tdlib can't reach the chat of a story that a user account reposts; a bot reposts with repost_story, which takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

What to do: tdlib can't reach the chat of a story that a user account reposts; a bot reposts with repost_story, which takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

### `CantAccessTopic` { #CantAccessTopic }

Error (tgforge.errors).

```python
class CantAccessTopic(BadRequest)
```

`error_code` 400 with a description containing “can't access the topic”: Telegram sends “Bad Request: can't access the topic” (the error catalogue).

Hint: tdlib could not reach a topic to mark it (or its chat) as unread, an action of a user account; tdlib refuses it to bots and never passes this error on to a request, so the Bot API never returns it.

What to do: tdlib could not reach a topic to mark it (or its chat) as unread, an action of a user account; tdlib refuses it to bots and never passes this error on to a request, so the Bot API never returns it.

### `CantAccessUser` { #CantAccessUser }

Error (tgforge.errors).

```python
class CantAccessUser(BadRequest)
```

`error_code` 400 with a description containing “can't access the user”: Telegram sends “Bad Request: can't access the user” (the error catalogue).

Hint: tdlib can't use the user the request names: the bot has not met them (no update from them) or their account is gone; take user_id from an update the bot received from that user.

What to do: tdlib can't use the user the request names: the bot has not met them (no update from them) or their account is gone; take user_id from an update the bot received from that user.

### `CantAccessVerifiedEntity` { #CantAccessVerifiedEntity }

Error (tgforge.errors).

```python
class CantAccessVerifiedEntity(BadRequest)
```

`error_code` 400 with a description containing “can't access the verified entity”: Telegram sends “Bad Request: can't access the verified entity” (the error catalogue).

Hint: The user or chat whose verification is changed is out of the bot's reach: remove_user_verification and remove_chat_verification go on with an id the bot has never met, which then fails here. Pass the id of a user or chat as Telegram gave it to the bot, e.g. one it verified with verify_user or verify_chat.

What to do: The user or chat whose verification is changed is out of the bot's reach: remove_user_verification and remove_chat_verification go on with an id the bot has never met, which then fails here. Pass the id of a user or chat as Telegram gave it to the bot, e.g. one it verified with verify_user or verify_chat.

### `CantAddAnotherOwnerToChat` { #CantAddAnotherOwnerToChat }

Error (tgforge.errors).

```python
class CantAddAnotherOwnerToChat(BadRequest)
```

`error_code` 400 with a description containing “can't add another owner to the chat”: Telegram sends “Bad Request: can't add another owner to the chat” (the error catalogue).

Hint: tdlib was asked to make a member the chat's owner, which only an ownership transfer does; the Bot API server never asks for the owner status (promote_chat_member makes administrators), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to make a member the chat's owner, which only an ownership transfer does; the Bot API server never asks for the owner status (promote_chat_member makes administrators), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantAddChatsAsChatMembers` { #CantAddChatsAsChatMembers }

Error (tgforge.errors).

```python
class CantAddChatsAsChatMembers(BadRequest)
```

`error_code` 400 with a description containing “can't add chats as chat members”: Telegram sends “Bad Request: can't add chats as chat members” (the error catalogue).

Hint: tdlib was asked to make a chat (a channel) a member of the chat; the Bot API server only bans and unbans sender chats (ban_chat_sender_chat, unban_chat_sender_chat), never adds one, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to make a chat (a channel) a member of the chat; the Bot API server only bans and unbans sender chats (ban_chat_sender_chat, unban_chat_sender_chat), never adds one, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantAddLocalMessageToChat` { #CantAddLocalMessageToChat }

Error (tgforge.errors).

```python
class CantAddLocalMessageToChat(BadRequest)
```

`error_code` 400 with a description containing “can't add a local message to the chat”: Telegram sends “Bad Request: can't add a local message to the chat” (the error catalogue).

Hint: tdlib was asked to add a local message to a channel's direct messages chat, which can't take one; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

What to do: tdlib was asked to add a local message to a channel's direct messages chat, which can't take one; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

### `CantAddLocalMessageWithSpecifiedContent` { #CantAddLocalMessageWithSpecifiedContent }

Error (tgforge.errors).

```python
class CantAddLocalMessageWithSpecifiedContent(BadRequest)
```

`error_code` 400 with a description containing “can't add a local message with the specified content”: Telegram sends “Bad Request: can't add a local message with the specified content” (the error catalogue).

Hint: tdlib got content it does not store as a local message (one kept on this device only); only user accounts add local messages (tdlib refuses a bot first), so no Bot API method is known to cause it.

What to do: tdlib got content it does not store as a local message (one kept on this device only); only user accounts add local messages (tdlib refuses a bot first), so no Bot API method is known to cause it.

### `CantAddLocalMessageWithoutContent` { #CantAddLocalMessageWithoutContent }

Error (tgforge.errors).

```python
class CantAddLocalMessageWithoutContent(BadRequest)
```

`error_code` 400 with a description containing “can't add local message without content”: Telegram sends “Bad Request: can't add local message without content” (the error catalogue).

Hint: tdlib got a local message (one kept on this device only) without content; only user accounts add local messages (tdlib refuses a bot first), so no Bot API method is known to cause it.

What to do: tdlib got a local message (one kept on this device only) without content; only user accounts add local messages (tdlib refuses a bot first), so no Bot API method is known to cause it.

### `CantBanChatsInBasicGroups` { #CantBanChatsInBasicGroups }

Error (tgforge.errors).

```python
class CantBanChatsInBasicGroups(BadRequest)
```

`error_code` 400 with a description containing “can't ban chats in basic groups”: Telegram sends “Bad Request: can't ban chats in basic groups” (the error catalogue).

Hint: ban_chat_sender_chat got a basic group's chat_id: sender chats are banned and unbanned in supergroups and channels only, so leave basic groups out.

What to do: ban_chat_sender_chat got a basic group's chat_id: sender chats are banned and unbanned in supergroups and channels only, so leave basic groups out.

### `CantBanMembersInPrivateChats` { #CantBanMembersInPrivateChats }

Error (tgforge.errors).

```python
class CantBanMembersInPrivateChats(BadRequest)
```

`error_code` 400 with a description containing “can't ban members in private chats”: Telegram sends “Bad Request: can't ban members in private chats” (the error catalogue).

Hint: ban_chat_member or ban_chat_sender_chat got a private chat's chat_id: a private chat has no members to ban; ban in groups, supergroups and channels only.

What to do: ban_chat_member or ban_chat_sender_chat got a private chat's chat_id: a private chat has no members to ban; ban in groups, supergroups and channels only.

### `CantBeMixedWithOtherMediaTypes` { #CantBeMixedWithOtherMediaTypes }

Error (tgforge.errors).

```python
class CantBeMixedWithOtherMediaTypes(BadRequest)
```

`error_code` 400 with a description containing “can't be mixed with other media types”: Telegram sends “Bad Request: … can't be mixed with other media types” (the error catalogue).

Hint: The album of send_media_group mixes audio files or documents (the first word says which) with another kind: group audio files only with audio files, documents only with documents, and photos, live photos and videos together; send the rest as another album or message.

What to do: The album of send_media_group mixes audio files or documents (the first word says which) with another kind: group audio files only with audio files, documents only with documents, and photos, live photos and videos together; send the rest as another album or message.

### `CantChangeChannelChatPermissions` { #CantChangeChannelChatPermissions }

Error (tgforge.errors).

```python
class CantChangeChannelChatPermissions(BadRequest)
```

`error_code` 400 with a description containing “can't change channel chat permissions”: Telegram sends “Bad Request: can't change channel chat permissions” (the error catalogue).

Hint: set_chat_permissions got a channel's chat_id: a channel has no default member permissions (only administrators post there); call it for groups and supergroups only.

What to do: set_chat_permissions got a channel's chat_id: a channel has no default member permissions (only administrators post there); call it for groups and supergroups only.

### `CantChangeChatPhoto` { #CantChangeChatPhoto }

Error (tgforge.errors).

```python
class CantChangeChatPhoto(BadRequest)
```

`error_code` 400 with a description containing “can't change chat photo”: Telegram sends “Bad Request: can't change chat photo” (the error catalogue).

Hint: set_chat_photo or delete_chat_photo got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which has no photo of its own: change the photo of its parent channel (ChatFullInfo.parent_chat) instead.

What to do: set_chat_photo or delete_chat_photo got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which has no photo of its own: change the photo of its parent channel (ChatFullInfo.parent_chat) instead.

### `CantChangeCommandsInChannelChats` { #CantChangeCommandsInChannelChats }

Error (tgforge.errors).

```python
class CantChangeCommandsInChannelChats(BadRequest)
```

`error_code` 400 with a description containing “can't change commands in channel chats”: Telegram sends “Bad Request: can't change commands in channel chats” (the error catalogue).

Hint: The chat_id of the scope (BotCommandScopeChat, BotCommandScopeChatAdministrators or BotCommandScopeChatMember) of set_my_commands, delete_my_commands or get_my_commands is a channel's: commands are shown in private chats, groups and supergroups only, so pass one of those chats.

What to do: The chat_id of the scope (BotCommandScopeChat, BotCommandScopeChatAdministrators or BotCommandScopeChatMember) of set_my_commands, delete_my_commands or get_my_commands is a channel's: commands are shown in private chats, groups and supergroups only, so pass one of those chats.

### `CantChangeMediaTypeInAlbum` { #CantChangeMediaTypeInAlbum }

Error (tgforge.errors).

```python
class CantChangeMediaTypeInAlbum(BadRequest)
```

`error_code` 400 with a description containing “can't change media type in the album”: Telegram sends “Bad Request: can't change media type in the album” (the error catalogue).

Hint: edit_message_media would change an item of an album from or to an audio or a document: an item of an audio album can become only another audio, one of a document album only another document, and a photo, live photo or video only one of those three.

What to do: edit_message_media would change an item of an album from or to an audio or a document: an item of an audio album can become only another audio, one of a document album only another document, and a photo, live photo or video only one of those three.

### `CantChangeOwnerInBasicGroupChats` { #CantChangeOwnerInBasicGroupChats }

Error (tgforge.errors).

```python
class CantChangeOwnerInBasicGroupChats(BadRequest)
```

`error_code` 400 with a description containing “can't change owner in basic group chats”: Telegram sends “Bad Request: can't change owner in basic group chats” (the error catalogue).

Hint: tdlib was asked to give a member of a basic group the owner status; the Bot API server never asks for it (promote_chat_member makes administrators, in supergroups and channels only), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to give a member of a basic group the owner status; the Bot API server never asks for it (promote_chat_member makes administrators, in supergroups and channels only), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantChangePrivateChatAvailableReactions` { #CantChangePrivateChatAvailableReactions }

Error (tgforge.errors).

```python
class CantChangePrivateChatAvailableReactions(BadRequest)
```

`error_code` 400 with a description containing “can't change private chat available reactions”: Telegram sends “Bad Request: can't change private chat available reactions” (the error catalogue).

Hint: tdlib was asked to change the reactions allowed in a private chat; no Bot API method sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to change the reactions allowed in a private chat; no Bot API method sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantChangePrivateChatDescription` { #CantChangePrivateChatDescription }

Error (tgforge.errors).

```python
class CantChangePrivateChatDescription(BadRequest)
```

`error_code` 400 with a description containing “can't change private chat description”: Telegram sends “Bad Request: can't change private chat description” (the error catalogue).

Hint: set_chat_description got a private chat's chat_id: it sets the description of a group, supergroup or channel only; the bot's own description is set with set_my_description.

What to do: set_chat_description got a private chat's chat_id: it sets the description of a group, supergroup or channel only; the bot's own description is set with set_my_description.

### `CantChangePrivateChatPermissions` { #CantChangePrivateChatPermissions }

Error (tgforge.errors).

```python
class CantChangePrivateChatPermissions(BadRequest)
```

`error_code` 400 with a description containing “can't change private chat permissions”: Telegram sends “Bad Request: can't change private chat permissions” (the error catalogue).

Hint: set_chat_permissions got a private chat's chat_id: default member permissions exist in groups and supergroups only, so leave private chats out.

What to do: set_chat_permissions got a private chat's chat_id: default member permissions exist in groups and supergroups only, so leave private chats out.

### `CantChangePrivateChatPhoto` { #CantChangePrivateChatPhoto }

Error (tgforge.errors).

```python
class CantChangePrivateChatPhoto(BadRequest)
```

`error_code` 400 with a description containing “can't change private chat photo”: Telegram sends “Bad Request: can't change private chat photo” (the error catalogue).

Hint: set_chat_photo was called for a private chat, whose photo is the user's own: the Bot API changes the photos of groups, supergroups and channels only; pass the chat_id of one of those.

What to do: set_chat_photo was called for a private chat, whose photo is the user's own: the Bot API changes the photos of groups, supergroups and channels only; pass the chat_id of one of those.

### `CantChangePrivateChatTitle` { #CantChangePrivateChatTitle }

Error (tgforge.errors).

```python
class CantChangePrivateChatTitle(BadRequest)
```

`error_code` 400 with a description containing “can't change private chat title”: Telegram sends “Bad Request: can't change private chat title” (the error catalogue).

Hint: set_chat_title got a private chat's chat_id: only a group, supergroup or channel has a title a bot can set; a private chat shows the user's name.

What to do: set_chat_title got a private chat's chat_id: only a group, supergroup or channel has a title a bot can set; a private chat shows the user's name.

### `CantCopyMessage` { #CantCopyMessage }

Error (tgforge.errors).

```python
class CantCopyMessage(BadRequest)
```

`error_code` 400 with a description containing “can't copy message”: Telegram sends “Bad Request: can't copy message” (the error catalogue).

Hint: tdlib can't copy this message into an ephemeral message: copy_message through bot.call() with ephemeral_message_parameters naming receiver_user_id. Service messages, paid media, giveaways, giveaway winners, invoices, widget messages, self-destructing media and a quiz whose correct answers the bot doesn't know never are; an ordinary copy_message answers "The message can't be copied" instead.

What to do: tdlib can't copy this message into an ephemeral message: copy_message through bot.call() with ephemeral_message_parameters naming receiver_user_id. Service messages, paid media, giveaways, giveaway winners, invoices, widget messages, self-destructing media and a quiz whose correct answers the bot doesn't know never are; an ordinary copy_message answers "The message can't be copied" instead.

### `CantCopyMessageContent` { #CantCopyMessageContent }

Error (tgforge.errors).

```python
class CantCopyMessageContent(BadRequest)
```

`error_code` 400 with a description containing “can't copy message content”: Telegram sends “Bad Request: can't copy message content” (the error catalogue).

Hint: tdlib found the message but could not rebuild its content for an ephemeral copy (copy_message through bot.call() with ephemeral_message_parameters naming receiver_user_id), as a story whose poster's chat the bot can't reach: send such content anew with the matching send\_\* method.

What to do: tdlib found the message but could not rebuild its content for an ephemeral copy (copy_message through bot.call() with ephemeral_message_parameters naming receiver_user_id), as a story whose poster's chat the bot can't reach: send such content anew with the matching send\_\* method.

### `CantDeleteChat` { #CantDeleteChat }

Error (tgforge.errors).

```python
class CantDeleteChat(BadRequest)
```

`error_code` 400 with a description containing “can't delete the chat”: Telegram sends “Bad Request: can't delete the chat” (the error catalogue).

Hint: tdlib was asked to delete a sponsored chat that can't be deleted; only user accounts have sponsored chats and delete chats or their history (tdlib refuses a bot's request for it first), so the Bot API never returns it.

What to do: tdlib was asked to delete a sponsored chat that can't be deleted; only user accounts have sponsored chats and delete chats or their history (tdlib refuses a bot's request for it first), so the Bot API never returns it.

### `CantDeleteChatHistoryWithoutRemovingChat` { #CantDeleteChatHistoryWithoutRemovingChat }

Error (tgforge.errors).

```python
class CantDeleteChatHistoryWithoutRemovingChat(BadRequest)
```

`error_code` 400 with a description containing “can't delete chat history without removing the chat”: Telegram sends “Bad Request: can't delete chat history without removing the chat” (the error catalogue).

Hint: tdlib was asked to clear the history of a sponsored chat while keeping it in the chat list; only user accounts have sponsored chats and clear chat histories (tdlib refuses a bot's request for it first), so the Bot API never returns it.

What to do: tdlib was asked to clear the history of a sponsored chat while keeping it in the chat list; only user accounts have sponsored chats and clear chat histories (tdlib refuses a bot's request for it first), so the Bot API never returns it.

### `CantDeleteHistoryOf` { #CantDeleteHistoryOf }

Error (tgforge.errors).

```python
class CantDeleteHistoryOf(BadRequest)
```

`error_code` 400 with a description containing “can't delete history of”: Telegram sends “Bad Request: can't delete history of … only for self” (the error catalogue).

Hint: tdlib refused to delete a chat's history for the bot alone, which bots can't do: it gets there when ban_chat_member names the bot's own user_id with revoke_messages=True in a basic group the bot has already left. The Bot API server answers that itself first (bot is not a member of the group chat), so this is seen only when the bot left the group just before the request: nothing is left to do, the bot is out of the group.

What to do: tdlib refused to delete a chat's history for the bot alone, which bots can't do: it gets there when ban_chat_member names the bot's own user_id with revoke_messages=True in a basic group the bot has already left. The Bot API server answers that itself first (bot is not a member of the group chat), so this is seen only when the bot left the group just before the request: nothing is left to do, the bot is out of the group.

### `CantDownloadOrGenerateFile` { #CantDownloadOrGenerateFile }

Error (tgforge.errors).

```python
class CantDownloadOrGenerateFile(BadRequest)
```

`error_code` 400 with a description containing “can't download or generate the file”: Telegram sends “Bad Request: can't download or generate the file” (the error catalogue).

Hint: tdlib holds neither a copy of the file on Telegram's servers to download nor a way to make it, so get_file can't fetch it: take the file_id anew from an update that carries the file and call get_file again.

What to do: tdlib holds neither a copy of the file on Telegram's servers to download nor a way to make it, so get_file can't fetch it: take the file_id anew from an update that carries the file and call get_file again.

### `CantEditChatAdministrators` { #CantEditChatAdministrators }

Error (tgforge.errors).

```python
class CantEditChatAdministrators(BadRequest)
```

`error_code` 400 with a description containing “can't edit chat administrators”: Telegram sends “Bad Request: can't edit chat administrators” (the error catalogue).

Hint: Telegram's servers did not confirm a change of a basic group's administrators; the Bot API server answers basic-group promotions itself first, and only the group's creator, never a bot, gets this far, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: Telegram's servers did not confirm a change of a basic group's administrators; the Bot API server answers basic-group promotions itself first, and only the group's creator, never a bot, gets this far, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantEditChatOwner` { #CantEditChatOwner }

Error (tgforge.errors).

```python
class CantEditChatOwner(BadRequest)
```

`error_code` 400 with a description containing “can't edit chat owner”: Telegram sends “Bad Request: can't edit chat owner” (the error catalogue).

Hint: A member method named the owner (ChatMemberOwner) in a channel's direct messages chat (Chat.is_direct_messages), where the owner's record can't be changed: leave that user out of the member methods there.

What to do: A member method named the owner (ChatMemberOwner) in a channel's direct messages chat (Chat.is_direct_messages), where the owner's record can't be changed: leave that user out of the member methods there.

### `CantEditLiveLocationInScheduledMessage` { #CantEditLiveLocationInScheduledMessage }

Error (tgforge.errors).

```python
class CantEditLiveLocationInScheduledMessage(BadRequest)
```

`error_code` 400 with a description containing “can't edit live location in scheduled message”: Telegram sends “Bad Request: can't edit live location in scheduled message” (the error catalogue).

Hint: tdlib refuses to edit the live location of a scheduled message; only user accounts schedule messages (tdlib refuses a bot first, and the Bot API server names no scheduled message), so no Bot API method is known to cause it.

What to do: tdlib refuses to edit the live location of a scheduled message; only user accounts schedule messages (tdlib refuses a bot first, and the Bot API server names no scheduled message), so no Bot API method is known to cause it.

### `CantEditMessageWithoutNewContent` { #CantEditMessageWithoutNewContent }

Error (tgforge.errors).

```python
class CantEditMessageWithoutNewContent(BadRequest)
```

`error_code` 400 with a description containing “can't edit message without new content”: Telegram sends “Bad Request: can't edit message without new content” (the error catalogue).

Hint: tdlib got an edit without new content; the Bot API server always passes the new text, media or caption of an edit (it refuses a missing one itself), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an edit without new content; the Bot API server always passes the new text, media or caption of an edit (it refuses a missing one itself), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantEnableSelfDestructionForMedia` { #CantEnableSelfDestructionForMedia }

Error (tgforge.errors).

```python
class CantEnableSelfDestructionForMedia(BadRequest)
```

`error_code` 400 with a description containing “can't enable self-destruction for media”: Telegram sends “Bad Request: can't enable self-destruction for media” (the error catalogue).

Hint: tdlib got media marked to self-destruct where it does not take that (the new media of an edit); the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got media marked to self-destruct where it does not take that (the new media of an edit); the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantFindEndOf` { #CantFindEndOf }

Error (tgforge.errors).

```python
class CantFindEndOf(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: can't find end of”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: can't find end of … entity at byte offset …”, or that text alone (the error catalogue).

Hint: A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally.

What to do: A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally.

### `CantFindEndOfEntityStartingAtByteOffset` { #CantFindEndOfEntityStartingAtByteOffset }

Error (tgforge.errors).

```python
class CantFindEndOfEntityStartingAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: can't find end of the entity starting at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: can't find end of the entity starting at byte offset …”, or that text alone (the error catalogue).

Hint: A legacy Markdown entity (\*, \_, ` or \[) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined.

What to do: A legacy Markdown entity (\*, \_, ` or \[) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined.

### `CantFindEndOfUrlAtByteOffset` { #CantFindEndOfUrlAtByteOffset }

Error (tgforge.errors).

```python
class CantFindEndOfUrlAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: can't find end of a url at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: can't find end of a URL at byte offset …”, or that text alone (the error catalogue).

Hint: A MarkdownV2 link, \[text\] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\\" inside the URL with a backslash.

What to do: A MarkdownV2 link, \[text\] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\\" inside the URL with a backslash.

### `CantFindEndTagCorrespondingToStartTag` { #CantFindEndTagCorrespondingToStartTag }

Error (tgforge.errors).

```python
class CantFindEndTagCorrespondingToStartTag(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: can't find end tag corresponding to start tag”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: can't find end tag corresponding to start tag "…"”, or that text alone (the error catalogue).

Hint: An HTML tag opened in the text has no closing tag: close every &lt;b>, &lt;i>, &lt;a>, ... in the reverse order of opening, or escape "&lt;" as &amp;lt; where it is plain text.

What to do: An HTML tag opened in the text has no closing tag: close every &lt;b>, &lt;i>, &lt;a>, ... in the reverse order of opening, or escape "&lt;" as &amp;lt; where it is plain text.

### `CantFindMessageToCopy` { #CantFindMessageToCopy }

Error (tgforge.errors).

```python
class CantFindMessageToCopy(BadRequest)
```

`error_code` 400 with a description containing “can't find message to copy”: Telegram sends “Bad Request: can't find message to copy” (the error catalogue).

Hint: The message to copy was no longer there when the copy was made, most likely deleted at that moment: treat it like a deleted message and skip it, as no retry can bring it back.

What to do: The message to copy was no longer there when the copy was made, most likely deleted at that moment: treat it like a deleted message and skip it, as no retry can bring it back.

### `CantFindPhoto` { #CantFindPhoto }

Error (tgforge.errors).

```python
class CantFindPhoto(BadRequest)
```

`error_code` 400 with a description containing “can't find the photo”: Telegram sends “Bad Request: can't find the photo” (the error catalogue).

Hint: Only making a previous profile photo of a user account the main one again gives this (tdlib could not refresh its file); tdlib refuses a previous photo from a bot first, so no Bot API method is known to cause it.

What to do: Only making a previous profile photo of a user account the main one again gives this (tdlib could not refresh its file); tdlib refuses a previous photo from a bot first, so no Bot API method is known to cause it.

### `CantFindRealFilePath` { #CantFindRealFilePath }

Error (tgforge.errors).

```python
class CantFindRealFilePath(BadRequest)
```

`error_code` 400 with a description containing “can't find real file path”: Telegram sends “Bad Request: can't find real file path” (the error catalogue).

Hint: The Bot API server found no file at the local path it was given, e.g. a file:// URI given to a local Bot API server: the path must exist on the server's machine (not the bot's), or upload the file with InputFile.

What to do: The Bot API server found no file at the local path it was given, e.g. a file:// URI given to a local Bot API server: the path must exist on the server's machine (not the bot's), or upload the file with InputFile.

### `CantForceQuizModeAndRegularPollSimultaneously` { #CantForceQuizModeAndRegularPollSimultaneously }

Error (tgforge.errors).

```python
class CantForceQuizModeAndRegularPollSimultaneously(BadRequest)
```

`error_code` 400 with a description containing “can't force quiz mode and regular poll simultaneously”: Telegram sends “Bad Request: can't force quiz mode and regular poll simultaneously” (the error catalogue).

Hint: tdlib got a request_poll button that asks for quizzes and regular polls only at once; the Bot API server builds it from KeyboardButtonPollType.type, which picks at most one of them, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a request_poll button that asks for quizzes and regular polls only at once; the Bot API server builds it from KeyboardButtonPollType.type, which picks at most one of them, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantForceVideoProcessing` { #CantForceVideoProcessing }

Error (tgforge.errors).

```python
class CantForceVideoProcessing(BadRequest)
```

`error_code` 400 with a description containing “can't force video processing”: Telegram sends “Bad Request: can't force video processing” (the error catalogue).

Hint: tdlib got a request to wait for video processing before posting, a scheduling option of user accounts; the Bot API server sends every message without a scheduling state, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a request to wait for video processing before posting, a scheduling option of user accounts; the Bot API server sends every message without a scheduling state, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantForwardMessagesAsBusiness` { #CantForwardMessagesAsBusiness }

Error (tgforge.errors).

```python
class CantForwardMessagesAsBusiness(BadRequest)
```

`error_code` 400 with a description containing “can't forward messages as business”: Telegram sends “Bad Request: can't forward messages as business” (the error catalogue).

Hint: forward_message or copy_message got a business_connection_id, which neither method documents: messages can't be forwarded or copied on behalf of a business account, so send the content anew with the send method of its kind (send_message, send_photo, …) and business_connection_id.

What to do: forward_message or copy_message got a business_connection_id, which neither method documents: messages can't be forwarded or copied on behalf of a business account, so send the content anew with the send method of its kind (send_message, send_photo, …) and business_connection_id.

### `CantForwardMessagesToSpecificMessageThread` { #CantForwardMessagesToSpecificMessageThread }

Error (tgforge.errors).

```python
class CantForwardMessagesToSpecificMessageThread(BadRequest)
```

`error_code` 400 with a description containing “can't forward messages to a specific message thread”: Telegram sends “Bad Request: can't forward messages to a specific message thread” (the error catalogue).

Hint: tdlib got a message thread to forward into where it takes none; the Bot API server passes message_thread_id to forwards only for topics, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a message thread to forward into where it takes none; the Bot API server passes message_thread_id to forwards only for topics, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantForwardNegativeNumberOfMessages` { #CantForwardNegativeNumberOfMessages }

Error (tgforge.errors).

```python
class CantForwardNegativeNumberOfMessages(BadRequest)
```

`error_code` 400 with a description containing “can't forward negative number of messages”: Telegram sends “Bad Request: can't forward negative number of messages” (the error catalogue).

Hint: tdlib was asked to add a member to a basic group with a negative number of earlier messages to show them; only user accounts add members that way and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

What to do: tdlib was asked to add a member to a basic group with a negative number of earlier messages to show them; only user accounts add members that way and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

### `CantForwardScheduledMessages` { #CantForwardScheduledMessages }

Error (tgforge.errors).

```python
class CantForwardScheduledMessages(BadRequest)
```

`error_code` 400 with a description containing “can't forward scheduled messages”: Telegram sends “Bad Request: can't forward scheduled messages” (the error catalogue).

Hint: tdlib got a scheduled message's id to forward; the Bot API server turns every message_id into an ordinary message's id, never a scheduled one's, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a scheduled message's id to forward; the Bot API server turns every message_id into an ordinary message's id, never a scheduled one's, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantGetStatAboutFile` { #CantGetStatAboutFile }

Error (tgforge.errors).

```python
class CantGetStatAboutFile(BadRequest)
```

`error_code` 400 with a description containing “can't get stat about the file”: Telegram sends “Bad Request: can't get stat about the file” (the error catalogue).

Hint: The Bot API server could not read the size and date of the local file it was given (a file:// URI on a local Bot API server): make the file readable by the user the server runs as, or upload it with InputFile.

What to do: The Bot API server could not read the size and date of the local file it was given (a file:// URI on a local Bot API server): make the file readable by the user the server runs as, or upload it with InputFile.

### `CantInitiateConversation` { #CantInitiateConversation }

Error (tgforge.errors).

```python
class CantInitiateConversation(Forbidden)
```

`error_code` 403 with a description containing “bot can't initiate conversation with a user”.

Hint: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

What to do: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

### `CantInviteMembersToPrivateChat` { #CantInviteMembersToPrivateChat }

Error (tgforge.errors).

```python
class CantInviteMembersToPrivateChat(BadRequest)
```

`error_code` 400 with a description containing “can't invite members to a private chat”: Telegram sends “Bad Request: can't invite members to a private chat” (the error catalogue).

Hint: An invite link method (export_chat_invite_link, create_chat_invite_link, edit_chat_invite_link, create_chat_subscription_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link) got a private chat's chat_id: invite links exist for groups, supergroups and channels only.

What to do: An invite link method (export_chat_invite_link, create_chat_invite_link, edit_chat_invite_link, create_chat_subscription_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link) got a private chat's chat_id: invite links exist for groups, supergroups and channels only.

### `CantLeaveChannelDirectMessagesChatsLeaveParentChatInstead` { #CantLeaveChannelDirectMessagesChatsLeaveParentChatInstead }

Error (tgforge.errors).

```python
class CantLeaveChannelDirectMessagesChatsLeaveParentChatInstead(BadRequest)
```

`error_code` 400 with a description containing “can't leave channel direct messages chats; leave the parent chat instead”: Telegram sends “Bad Request: can't leave channel direct messages chats; leave the parent chat instead” (the error catalogue).

Hint: leave_chat got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which can't be left by itself: leave its parent channel (ChatFullInfo.parent_chat) instead.

What to do: leave_chat got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which can't be left by itself: leave its parent channel (ChatFullInfo.parent_chat) instead.

### `CantLeavePrivateChats` { #CantLeavePrivateChats }

Error (tgforge.errors).

```python
class CantLeavePrivateChats(BadRequest)
```

`error_code` 400 with a description containing “can't leave private chats”: Telegram sends “Bad Request: can't leave private chats” (the error catalogue).

Hint: tdlib refused to leave a private chat while deleting a chat folder together with its chats, a request of user accounts that tdlib refuses to bots first (leave_chat for a private chat fails with ChatMemberStatusCantBeChangedInPrivateChats), so no Bot API method is known to cause it.

What to do: tdlib refused to leave a private chat while deleting a chat folder together with its chats, a request of user accounts that tdlib refuses to bots first (leave_chat for a private chat fails with ChatMemberStatusCantBeChangedInPrivateChats), so no Bot API method is known to cause it.

### `CantMergeFiles` { #CantMergeFiles }

Error (tgforge.errors).

```python
class CantMergeFiles(BadRequest)
```

`error_code` 400 with a description containing “can't merge files”: Telegram sends “Bad Request: can't merge files …/… and …/…. Different size: … and …” (the error catalogue).

Hint: tdlib found two records of one file whose sizes differ (both are in the message) and could not join them: pass the file_id exactly as received in an update, or upload the file again with InputFile.

What to do: tdlib found two records of one file whose sizes differ (both are in the message) and could not join them: pass the file_id exactly as received in an update, or upload the file again with InputFile.

### `CantMergeFilesDifferentEncryptionKeys` { #CantMergeFilesDifferentEncryptionKeys }

Error (tgforge.errors).

```python
class CantMergeFilesDifferentEncryptionKeys(BadRequest)
```

`error_code` 400 with a description containing “can't merge files. different encryption keys”: Telegram sends “Bad Request: can't merge files. Different encryption keys” (the error catalogue).

Hint: tdlib found two records of one file with different encryption keys and could not join them: pass the file_id exactly as received in the update that carried the file, or upload the file again with InputFile.

What to do: tdlib found two records of one file with different encryption keys and could not join them: pass the file_id exactly as received in the update that carried the file, or upload the file again with InputFile.

### `CantMergeFilesFirstIdentifierIsInvalid` { #CantMergeFilesFirstIdentifierIsInvalid }

Error (tgforge.errors).

```python
class CantMergeFilesFirstIdentifierIsInvalid(BadRequest)
```

`error_code` 400 with a description containing “can't merge files. first identifier is invalid”: Telegram sends “Bad Request: can't merge files. First identifier is invalid: … and …” (the error catalogue).

Hint: tdlib, joining two records of one file, found no file for the first id (both ids are in the message), an internal error of the Bot API server's tdlib: send the request again; if it repeats, upload the file with InputFile.

What to do: tdlib, joining two records of one file, found no file for the first id (both ids are in the message), an internal error of the Bot API server's tdlib: send the request again; if it repeats, upload the file with InputFile.

### `CantMergeFilesSecondIdentifierIsInvalid` { #CantMergeFilesSecondIdentifierIsInvalid }

Error (tgforge.errors).

```python
class CantMergeFilesSecondIdentifierIsInvalid(BadRequest)
```

`error_code` 400 with a description containing “can't merge files. second identifier is invalid”: Telegram sends “Bad Request: can't merge files. Second identifier is invalid: … and …” (the error catalogue).

Hint: tdlib, joining two records of one file, found no file for the second id (both ids are in the message), an internal error of the Bot API server's tdlib: send the request again; if it repeats, pass the file as InputFile instead of a file_id.

What to do: tdlib, joining two records of one file, found no file for the second id (both ids are in the message), an internal error of the Bot API server's tdlib: send the request again; if it repeats, pass the file as InputFile instead of a file_id.

### `CantParseAcceptedGiftTypesJsonObject` { #CantParseAcceptedGiftTypesJsonObject }

Error (tgforge.errors).

```python
class CantParseAcceptedGiftTypesJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse accepted gift types json object”: Telegram sends “Bad Request: can't parse accepted gift types JSON object” (the error catalogue).

Hint: accepted_gift_types of set_business_account_gift_settings is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an AcceptedGiftTypes.

What to do: accepted_gift_types of set_business_account_gift_settings is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an AcceptedGiftTypes.

### `CantParseAddedUserIdsJsonObject` { #CantParseAddedUserIdsJsonObject }

Error (tgforge.errors).

```python
class CantParseAddedUserIdsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse added_user_ids json object”: Telegram sends “Bad Request: can't parse added_user_ids JSON object” (the error catalogue).

Hint: added_user_ids of set_managed_bot_access_settings is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of int user ids (up to 10), not a str such as "1,2".

What to do: added_user_ids of set_managed_bot_access_settings is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of int user ids (up to 10), not a str such as "1,2".

### `CantParseBotCommand` { #CantParseBotCommand }

Error (tgforge.errors).

```python
class CantParseBotCommand(BadRequest)
```

`error_code` 400 with a description containing “can't parse botcommand: ”: Telegram sends “Bad Request: can't parse BotCommand: …” (the error catalogue).

Hint: An item of commands of set_my_commands is no valid BotCommand; the text after the colon says why: no command or description, or a field of another type (an item that is no JSON object raises its subclass ExpectedObject). Pass a list of BotCommand objects, which always send both fields; a field error means a hand-built dict or str was sent (bot.call()).

What to do: An item of commands of set_my_commands is no valid BotCommand; the text after the colon says why: no command or description, or a field of another type (an item that is no JSON object raises its subclass ExpectedObject). Pass a list of BotCommand objects, which always send both fields; a field error means a hand-built dict or str was sent (bot.call()).

### `CantParseBotCommandScope` { #CantParseBotCommandScope }

Error (tgforge.errors).

```python
class CantParseBotCommandScope(BadRequest)
```

`error_code` 400 with a description containing “can't parse botcommandscope: ”: Telegram sends “Bad Request: can't parse BotCommandScope: …” (the error catalogue).

Hint: scope of set_my_commands, get_my_commands or delete_my_commands is JSON but no valid BotCommandScope; the text after the colon says why: a missing chat_id (BotCommandScopeChat, BotCommandScopeChatAdministrators, BotCommandScopeChatMember) or user_id, or a user_id of 0 or less (an unknown type raises its subclass UnsupportedTypeSpecified, an empty chat_id EmptyChatIdSpecified, a scope that is no JSON object BotCommandScopeMustBeObject). Pass one of the BotCommandScope types with its fields set.

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is JSON but no valid BotCommandScope; the text after the colon says why: a missing chat_id (BotCommandScopeChat, BotCommandScopeChatAdministrators, BotCommandScopeChatMember) or user_id, or a user_id of 0 or less (an unknown type raises its subclass UnsupportedTypeSpecified, an empty chat_id EmptyChatIdSpecified, a scope that is no JSON object BotCommandScopeMustBeObject). Pass one of the BotCommandScope types with its fields set.

### `CantParseBotCommandScopeJsonObject` { #CantParseBotCommandScopeJsonObject }

Error (tgforge.errors).

```python
class CantParseBotCommandScopeJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse botcommandscope json object”: Telegram sends “Bad Request: can't parse BotCommandScope JSON object” (the error catalogue).

Hint: scope of set_my_commands, get_my_commands or delete_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one of the BotCommandScope types (BotCommandScopeChat, BotCommandScopeAllPrivateChats, …) or leave scope out for the default scope.

What to do: scope of set_my_commands, get_my_commands or delete_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one of the BotCommandScope types (BotCommandScopeChat, BotCommandScopeAllPrivateChats, …) or leave scope out for the default scope.

### `CantParseChatAdministratorRights` { #CantParseChatAdministratorRights }

Error (tgforge.errors).

```python
class CantParseChatAdministratorRights(BadRequest)
```

`error_code` 400 with a description containing “can't parse chatadministratorrights: ”: Telegram sends “Bad Request: can't parse ChatAdministratorRights: …” (the error catalogue).

Hint: rights of set_my_default_administrator_rights is JSON but no valid ChatAdministratorRights: one of its fields is not a boolean (the text after the colon says which; rights that are no JSON object raise its subclass ChatAdministratorRightsMustBeObject). A ChatAdministratorRights always sends booleans, so a hand-built dict or str was sent (bot.call()): pass a ChatAdministratorRights.

What to do: rights of set_my_default_administrator_rights is JSON but no valid ChatAdministratorRights: one of its fields is not a boolean (the text after the colon says which; rights that are no JSON object raise its subclass ChatAdministratorRightsMustBeObject). A ChatAdministratorRights always sends booleans, so a hand-built dict or str was sent (bot.call()): pass a ChatAdministratorRights.

### `CantParseChatAdministratorRightsJsonObject` { #CantParseChatAdministratorRightsJsonObject }

Error (tgforge.errors).

```python
class CantParseChatAdministratorRightsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse chatadministratorrights json object”: Telegram sends “Bad Request: can't parse ChatAdministratorRights JSON object” (the error catalogue).

Hint: rights of set_my_default_administrator_rights is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatAdministratorRights, or leave rights out to clear the default rights.

What to do: rights of set_my_default_administrator_rights is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatAdministratorRights, or leave rights out to clear the default rights.

### `CantParseChatPermissions` { #CantParseChatPermissions }

Error (tgforge.errors).

```python
class CantParseChatPermissions(BadRequest)
```

`error_code` 400 with a description containing “can't parse chat permissions: ”: Telegram sends “Bad Request: can't parse chat permissions: …” (the error catalogue).

Hint: permissions of set_chat_permissions or restrict_chat_member is a JSON object, but one of its fields is not a boolean (the text after the colon names it). A ChatPermissions always sends booleans, so a hand-built dict or str was sent (bot.call()): pass a ChatPermissions.

What to do: permissions of set_chat_permissions or restrict_chat_member is a JSON object, but one of its fields is not a boolean (the text after the colon names it). A ChatPermissions always sends booleans, so a hand-built dict or str was sent (bot.call()): pass a ChatPermissions.

### `CantParseCommandsJsonObject` { #CantParseCommandsJsonObject }

Error (tgforge.errors).

```python
class CantParseCommandsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse commands json object”: Telegram sends “Bad Request: can't parse commands JSON object” (the error catalogue).

Hint: commands of set_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of BotCommand objects.

What to do: commands of set_my_commands is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of BotCommand objects.

### `CantParseCorrectOptionIdentifiersJsonObject` { #CantParseCorrectOptionIdentifiersJsonObject }

Error (tgforge.errors).

```python
class CantParseCorrectOptionIdentifiersJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse correct option identifiers json object”: Telegram sends “Bad Request: can't parse correct option identifiers JSON object” (the error catalogue).

Hint: correct_option_ids of a quiz sent with send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of the 0-based indexes of the correct options, such as \[0\].

What to do: correct_option_ids of a quiz sent with send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of the 0-based indexes of the correct options, such as \[0\].

### `CantParseCountryCodesJsonObject` { #CantParseCountryCodesJsonObject }

Error (tgforge.errors).

```python
class CantParseCountryCodesJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse country_codes json object”: Telegram sends “Bad Request: can't parse country_codes JSON object” (the error catalogue).

Hint: country_codes of send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of two-letter country codes, such as \["US"\], not a bare "US".

What to do: country_codes of send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of two-letter country codes, such as \["US"\], not a bare "US".

### `CantParseCustomEmojiIdentifiersJsonObject` { #CantParseCustomEmojiIdentifiersJsonObject }

Error (tgforge.errors).

```python
class CantParseCustomEmojiIdentifiersJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse custom emoji identifiers json object”: Telegram sends “Bad Request: can't parse custom emoji identifiers JSON object” (the error catalogue).

Hint: custom_emoji_ids of get_custom_emoji_stickers is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of custom_emoji_id str values (a bare id, all digits, gets "Expected an Array of custom emoji identifiers" instead).

What to do: custom_emoji_ids of get_custom_emoji_stickers is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of custom_emoji_id str values (a bare id, all digits, gets "Expected an Array of custom emoji identifiers" instead).

### `CantParseEmojiList` { #CantParseEmojiList }

Error (tgforge.errors).

```python
class CantParseEmojiList(BadRequest)
```

`error_code` 400 with a description containing “can't parse emoji list: ”: Telegram sends “Bad Request: can't parse emoji list: …” (the error catalogue).

Hint: emoji_list of set_sticker_emoji_list is JSON but no valid list of emoji; the text after the colon says why: no JSON array (an empty list raises its subclass EmojiListMustBeNonEmpty, more than 20 items TooManyEmojiSpecified, an item that is not a str EmojiMustBeString, an item that is not one Unicode emoji ExpectedUnicodeEmoji). Pass a list of 1-20 emoji, such as \["👍"\].

What to do: emoji_list of set_sticker_emoji_list is JSON but no valid list of emoji; the text after the colon says why: no JSON array (an empty list raises its subclass EmojiListMustBeNonEmpty, more than 20 items TooManyEmojiSpecified, an item that is not a str EmojiMustBeString, an item that is not one Unicode emoji ExpectedUnicodeEmoji). Pass a list of 1-20 emoji, such as \["👍"\].

### `CantParseEmojiListJsonArray` { #CantParseEmojiListJsonArray }

Error (tgforge.errors).

```python
class CantParseEmojiListJsonArray(BadRequest)
```

`error_code` 400 with a description containing “can't parse emoji list json array”: Telegram sends “Bad Request: can't parse emoji list JSON array” (the error catalogue).

Hint: emoji_list of set_sticker_emoji_list is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 1-20 emoji, even for one, not a bare str holding an emoji.

What to do: emoji_list of set_sticker_emoji_list is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 1-20 emoji, even for one, not a bare str holding an emoji.

### `CantParseEntities` { #CantParseEntities }

Error (tgforge.errors).

```python
class CantParseEntities(BadRequest)
```

`error_code` 400 with a description containing “can't parse entities”.

Hint: The text is not valid for parse_mode: escape &lt;, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

What to do: The text is not valid for parse_mode: escape &lt;, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

### `CantParseEphemeralMessageParametersJsonObject` { #CantParseEphemeralMessageParametersJsonObject }

Error (tgforge.errors).

```python
class CantParseEphemeralMessageParametersJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse ephemeralmessageparameters json object”: Telegram sends “Bad Request: can't parse EphemeralMessageParameters JSON object” (the error catalogue).

Hint: ephemeral_message_parameters of a send method is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an EphemeralMessageParameters.

What to do: ephemeral_message_parameters of a send method is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an EphemeralMessageParameters.

### `CantParseErrorsJsonObject` { #CantParseErrorsJsonObject }

Error (tgforge.errors).

```python
class CantParseErrorsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse errors json object”: Telegram sends “Bad Request: can't parse errors JSON object” (the error catalogue).

Hint: errors of set_passport_data_errors is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of PassportElementError objects (PassportElementErrorDataField, …).

What to do: errors of set_passport_data_errors is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of PassportElementError objects (PassportElementErrorDataField, …).

### `CantParseInlineKeyboardButton` { #CantParseInlineKeyboardButton }

Error (tgforge.errors).

```python
class CantParseInlineKeyboardButton(BadRequest)
```

`error_code` 400 with a description containing “can't parse inlinekeyboardbutton: ”: Telegram sends “Bad Request: can't parse InlineKeyboardButton: …” (the error catalogue).

Hint: A button of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no valid InlineKeyboardButton; the text after the colon says why: no text, a button with text only (an inline button needs one action field, such as callback_data or url), or an unknown style (an invalid login_url bot_username raises its subclass LoginUrlBotUsernameIsInvalid, a button that is no JSON object InlineKeyboardButtonMustBeObject). Give each InlineKeyboardButton text and exactly one action field. In the reply_markup of a result of answer_inline_query the text comes inside "Can't parse InlineQueryResult: …" and raises CantParseInlineQueryResult, the outermost wrapper.

What to do: A button of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no valid InlineKeyboardButton; the text after the colon says why: no text, a button with text only (an inline button needs one action field, such as callback_data or url), or an unknown style (an invalid login_url bot_username raises its subclass LoginUrlBotUsernameIsInvalid, a button that is no JSON object InlineKeyboardButtonMustBeObject). Give each InlineKeyboardButton text and exactly one action field. In the reply_markup of a result of answer_inline_query the text comes inside "Can't parse InlineQueryResult: …" and raises CantParseInlineQueryResult, the outermost wrapper.

### `CantParseInlineQueryResult` { #CantParseInlineQueryResult }

Error (tgforge.errors).

```python
class CantParseInlineQueryResult(BadRequest)
```

`error_code` 400 with a description containing “can't parse inlinequeryresult: ”: Telegram sends “Bad Request: can't parse InlineQueryResult: …” (the error catalogue).

Hint: An item of results of answer_inline_query is no valid InlineQueryResult; the text after the colon says which field and why: a missing field, or an item of its reply_markup, caption_entities or input_message_content (the entities, prices or suggested tip amounts of the content, the blocks or media of a rich message) whose own "Can't parse …: …" text follows, such as "Can't parse InlineKeyboardButton: …": they all raise this class, the outermost wrapper (an item that is no JSON object raises its subclass InlineQueryResultMustBeObject, an unknown type IsUnsupportedForInlineQueryResult, an article whose input_message_content holds no content InputMessageContentIsNotSpecified, and an invoice payload that is no valid UTF-8 InputInvoiceMessageContentPayloadMustBeEncodedIn). Pass InlineQueryResult objects with their required fields set. A text that can't be parsed with parse_mode raises CantParseEntities, and an empty legacy message_text field (no input_message_content) MessageTextIsEmpty.

What to do: An item of results of answer_inline_query is no valid InlineQueryResult; the text after the colon says which field and why: a missing field, or an item of its reply_markup, caption_entities or input_message_content (the entities, prices or suggested tip amounts of the content, the blocks or media of a rich message) whose own "Can't parse …: …" text follows, such as "Can't parse InlineKeyboardButton: …": they all raise this class, the outermost wrapper (an item that is no JSON object raises its subclass InlineQueryResultMustBeObject, an unknown type IsUnsupportedForInlineQueryResult, an article whose input_message_content holds no content InputMessageContentIsNotSpecified, and an invoice payload that is no valid UTF-8 InputInvoiceMessageContentPayloadMustBeEncodedIn). Pass InlineQueryResult objects with their required fields set. A text that can't be parsed with parse_mode raises CantParseEntities, and an empty legacy message_text field (no input_message_content) MessageTextIsEmpty.

### `CantParseInlineQueryResultsButton` { #CantParseInlineQueryResultsButton }

Error (tgforge.errors).

```python
class CantParseInlineQueryResultsButton(BadRequest)
```

`error_code` 400 with a description containing “can't parse inline query results button: ”: Telegram sends “Bad Request: can't parse inline query results button: …” (the error catalogue).

Hint: button of answer_inline_query is JSON but no valid InlineQueryResultsButton; the text after the colon says why: no text, or a web_app without url (a button that is no JSON object raises its subclass InlineQueryResultsButtonMustBeObject, one with neither start_parameter nor web_app InlineQueryResultsButtonMustHaveExactlyOneOptional). Pass an InlineQueryResultsButton with text and exactly one of start_parameter or web_app.

What to do: button of answer_inline_query is JSON but no valid InlineQueryResultsButton; the text after the colon says why: no text, or a web_app without url (a button that is no JSON object raises its subclass InlineQueryResultsButtonMustBeObject, one with neither start_parameter nor web_app InlineQueryResultsButtonMustHaveExactlyOneOptional). Pass an InlineQueryResultsButton with text and exactly one of start_parameter or web_app.

### `CantParseInlineQueryResultsButtonJsonObject` { #CantParseInlineQueryResultsButtonJsonObject }

Error (tgforge.errors).

```python
class CantParseInlineQueryResultsButtonJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse inline query results button json object”: Telegram sends “Bad Request: can't parse inline query results button JSON object” (the error catalogue).

Hint: button of answer_inline_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InlineQueryResultsButton.

What to do: button of answer_inline_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InlineQueryResultsButton.

### `CantParseInputChecklist` { #CantParseInputChecklist }

Error (tgforge.errors).

```python
class CantParseInputChecklist(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputchecklist: ”: Telegram sends “Bad Request: can't parse InputChecklist: …” (the error catalogue). Telegram sends “can't parse InputChecklistTask: …” only inside this text, and it has no class of its own: An item of tasks of an InputChecklist is no valid InputChecklistTask (no JSON object, no id or text, or a text_entities item that can't be parsed). The Bot API server reads tasks only inside checklist of send_checklist and edit_message_checklist, so this text comes only after "Can't parse InputChecklist: ": give each InputChecklistTask an id and a text.

Hint: checklist of send_checklist or edit_message_checklist is JSON but no valid InputChecklist; the text after the colon says why: no JSON object, no title or tasks, a title_entities item that can't be parsed, or a task ("Can't parse InputChecklistTask: …" follows: no JSON object, no id or text, or a text_entities item that can't be parsed); a parse_mode error raises CantParseEntities. Pass an InputChecklist with a title and a list of InputChecklistTask objects, each with an id and a text.

What to do: checklist of send_checklist or edit_message_checklist is JSON but no valid InputChecklist; the text after the colon says why: no JSON object, no title or tasks, a title_entities item that can't be parsed, or a task ("Can't parse InputChecklistTask: …" follows: no JSON object, no id or text, or a text_entities item that can't be parsed); a parse_mode error raises CantParseEntities. Pass an InputChecklist with a title and a list of InputChecklistTask objects, each with an id and a text.

### `CantParseInputChecklistJsonObject` { #CantParseInputChecklistJsonObject }

Error (tgforge.errors).

```python
class CantParseInputChecklistJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputchecklist json object”: Telegram sends “Bad Request: can't parse InputChecklist JSON object” (the error catalogue).

Hint: checklist of send_checklist or edit_message_checklist is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputChecklist.

What to do: checklist of send_checklist or edit_message_checklist is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputChecklist.

### `CantParseInputMedia` { #CantParseInputMedia }

Error (tgforge.errors).

```python
class CantParseInputMedia(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputmedia: ”: Telegram sends “Bad Request: can't parse InputMedia: …” (the error catalogue).

Hint: An item of media of send_media_group, or media of edit_message_media or edit_ephemeral_message_media, is no valid InputMedia; the text after the colon says why: "media not found" (media is empty, or an attach:// name whose file is not in the request: pass a file_id, a URL or an InputFile), "Photo not found" (the photo of an InputMediaLivePhoto, the same way), a type the method does not take, or a caption_entities item that can't be parsed ("Can't parse MessageEntity: …" follows: pass MessageEntity objects with offset, length and type). A caption parse_mode error raises CantParseEntities.

What to do: An item of media of send_media_group, or media of edit_message_media or edit_ephemeral_message_media, is no valid InputMedia; the text after the colon says why: "media not found" (media is empty, or an attach:// name whose file is not in the request: pass a file_id, a URL or an InputFile), "Photo not found" (the photo of an InputMediaLivePhoto, the same way), a type the method does not take, or a caption_entities item that can't be parsed ("Can't parse MessageEntity: …" follows: pass MessageEntity objects with offset, length and type). A caption parse_mode error raises CantParseEntities.

### `CantParseInputMediaJsonObject` { #CantParseInputMediaJsonObject }

Error (tgforge.errors).

```python
class CantParseInputMediaJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse input media json object”: Telegram sends “Bad Request: can't parse input media JSON object” (the error catalogue).

Hint: media of edit_message_media or edit_ephemeral_message_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputMedia object (InputMediaPhoto, InputMediaVideo, …).

What to do: media of edit_message_media or edit_ephemeral_message_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputMedia object (InputMediaPhoto, InputMediaVideo, …).

### `CantParseInputPaidMedia` { #CantParseInputPaidMedia }

Error (tgforge.errors).

```python
class CantParseInputPaidMedia(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputpaidmedia: ”: Telegram sends “Bad Request: can't parse InputPaidMedia: …” (the error catalogue).

Hint: An item of media of send_paid_media (or the paid_media / extended_media of send_invoice or create_invoice_link, which the Bot API docs don't list, reachable only with bot.call()) is no valid InputPaidMedia; the text after the colon says why: "media not found" (media is empty, or an attach:// name whose file is not in the request: pass a file_id, a URL or an InputFile), "Photo not found" (the photo of an InputPaidMediaLivePhoto, the same way), or an unknown type.

What to do: An item of media of send_paid_media (or the paid_media / extended_media of send_invoice or create_invoice_link, which the Bot API docs don't list, reachable only with bot.call()) is no valid InputPaidMedia; the text after the colon says why: "media not found" (media is empty, or an attach:// name whose file is not in the request: pass a file_id, a URL or an InputFile), "Photo not found" (the photo of an InputPaidMediaLivePhoto, the same way), or an unknown type.

### `CantParseInputPaidMediaJsonObject` { #CantParseInputPaidMediaJsonObject }

Error (tgforge.errors).

```python
class CantParseInputPaidMediaJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse input paid media json object”: Telegram sends “Bad Request: can't parse input paid media JSON object” (the error catalogue).

Hint: paid_media (or extended_media) of sendInvoice or createInvoiceLink, parameters the Bot API server reads though its docs don't list them (tgforge's send_invoice and create_invoice_link don't take them; only bot.call() sends them), is not valid JSON: pass one InputPaidMedia object there, not a str that is not JSON text.

What to do: paid_media (or extended_media) of sendInvoice or createInvoiceLink, parameters the Bot API server reads though its docs don't list them (tgforge's send_invoice and create_invoice_link don't take them; only bot.call() sends them), is not valid JSON: pass one InputPaidMedia object there, not a str that is not JSON text.

### `CantParseInputPollMediaJsonObject` { #CantParseInputPollMediaJsonObject }

Error (tgforge.errors).

```python
class CantParseInputPollMediaJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputpollmedia json object”: Telegram sends “Bad Request: can't parse InputPollMedia JSON object” (the error catalogue).

Hint: media or explanation_media of send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputPollMedia object (InputMediaPhoto, InputMediaLocation, …).

What to do: media or explanation_media of send_poll is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InputPollMedia object (InputMediaPhoto, InputMediaLocation, …).

### `CantParseInputPollOption` { #CantParseInputPollOption }

Error (tgforge.errors).

```python
class CantParseInputPollOption(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputpolloption: ”: Telegram sends “Bad Request: can't parse InputPollOption: …” (the error catalogue).

Hint: An item of options of send_poll is no valid InputPollOption; the text after the colon says why: no text, or a text_entities item that can't be parsed (a text_parse_mode error raises CantParseEntities, its media its subclass FailedToParsePollOptionMedia, and an item that is neither a str nor a JSON object its subclass ExpectedInputPollOptionToBeObject). Pass InputPollOption objects with their text set.

What to do: An item of options of send_poll is no valid InputPollOption; the text after the colon says why: no text, or a text_entities item that can't be parsed (a text_parse_mode error raises CantParseEntities, its media its subclass FailedToParsePollOptionMedia, and an item that is neither a str nor a JSON object its subclass ExpectedInputPollOptionToBeObject). Pass InputPollOption objects with their text set.

### `CantParseInputRichBlock` { #CantParseInputRichBlock }

Error (tgforge.errors).

```python
class CantParseInputRichBlock(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputrichblock: ”: Telegram sends “Bad Request: can't parse InputRichBlock: …” (the error catalogue). Telegram sends “can't parse InputRichBlockListItem: …” only inside this text, and it has no class of its own: An item of items of an InputRichBlockList is no valid InputRichBlockListItem (one of its blocks; an item that is no JSON object raises the subclass ObjectExpectedAsInputRichBlockListItem). The Bot API server reads list items only inside a block of an InputRichMessage, so this text comes only after "Can't parse InputRichBlock: " (in a result of answer_inline_query that text comes inside "Can't parse InlineQueryResult: …" in turn): give each InputRichBlockListItem its blocks. Telegram sends “can't parse PageBlockTableCell: …” only inside this text, and it has no class of its own: A cell of cells of an InputRichBlockTable is no valid RichBlockTableCell (a field of its text; an align other than left, center and right, a valign other than top, middle and bottom, or a cell that is no JSON object raises the subclass InvalidHorizontalAlignmentSpecified, InvalidVerticalAlignmentSpecified or RichBlockTableCellMustBeObject). The Bot API server reads table cells only inside a block of an InputRichMessage, so this text comes only after "Can't parse InputRichBlock: " (in a result of answer_inline_query that text comes inside "Can't parse InlineQueryResult: …" in turn): pass RichBlockTableCell objects. Telegram sends “can't parse RichMessageButton: …” only inside this text, and it has no class of its own: A button of buttons of an InputRichBlockButtons is no valid RichMessageButton (its text, an unknown style, or a button with no action field; a button that is no JSON object raises the subclass InlineButtonMustBeObject, a bot_username in a login_url BotUsernameMustBeEmptyForLoginUrlButtonsInRich). The Bot API server reads these buttons only inside a block of an InputRichMessage, so this text comes only after "Can't parse InputRichBlock: " (in a result of answer_inline_query that text comes inside "Can't parse InlineQueryResult: …" in turn): give each RichMessageButton text and exactly one action field.

Hint: A block of an InputRichMessage (rich_message of send_rich_message, send_rich_message_draft, edit_message_text, edit_ephemeral_message_text, or an InputRichMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), or a block nested in one, is no valid InputRichBlock; the text after the colon says which field and why, also for a list item, a table cell or a button of a block ("Can't parse InputRichBlockListItem: …", "Can't parse PageBlockTableCell: …" or "Can't parse RichMessageButton: …" follows): they all raise this class, the outermost wrapper. Pass InputRichBlock objects with their required fields set: each InputRichBlockListItem with its blocks, each RichBlockTableCell with an align of left, center or right and a valign of top, middle or bottom, each RichMessageButton with text and exactly one action field. A block, a list item, a caption, a table cell or a button that is no JSON object raises its subclass ObjectExpectedAsInputRichMessageBlock, ObjectExpectedAsInputRichBlockListItem, RichBlockCaptionMustBeObject, RichBlockTableCellMustBeObject or InlineButtonMustBeObject; an align or a valign of another value InvalidHorizontalAlignmentSpecified or InvalidVerticalAlignmentSpecified, the media of a media block of another type UnexpectedMediaType, a RichText of an unknown type UnsupportedRichTextType, and a RichText that is a number or a boolean InvalidRichTextSpecified, a login_url with a bot_username BotUsernameMustBeEmptyForLoginUrlButtonsInRich, the items of a list block that are no list ExpectedArrayOfInputRichBlockListItem, and a row of a table's cells that is no list ExpectedArrayOfPageBlockTableCell. A block inside answer_inline_query's results raises CantParseInlineQueryResult.

What to do: A block of an InputRichMessage (rich_message of send_rich_message, send_rich_message_draft, edit_message_text, edit_ephemeral_message_text, or an InputRichMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), or a block nested in one, is no valid InputRichBlock; the text after the colon says which field and why, also for a list item, a table cell or a button of a block ("Can't parse InputRichBlockListItem: …", "Can't parse PageBlockTableCell: …" or "Can't parse RichMessageButton: …" follows): they all raise this class, the outermost wrapper. Pass InputRichBlock objects with their required fields set: each InputRichBlockListItem with its blocks, each RichBlockTableCell with an align of left, center or right and a valign of top, middle or bottom, each RichMessageButton with text and exactly one action field. A block, a list item, a caption, a table cell or a button that is no JSON object raises its subclass ObjectExpectedAsInputRichMessageBlock, ObjectExpectedAsInputRichBlockListItem, RichBlockCaptionMustBeObject, RichBlockTableCellMustBeObject or InlineButtonMustBeObject; an align or a valign of another value InvalidHorizontalAlignmentSpecified or InvalidVerticalAlignmentSpecified, the media of a media block of another type UnexpectedMediaType, a RichText of an unknown type UnsupportedRichTextType, and a RichText that is a number or a boolean InvalidRichTextSpecified, a login_url with a bot_username BotUsernameMustBeEmptyForLoginUrlButtonsInRich, the items of a list block that are no list ExpectedArrayOfInputRichBlockListItem, and a row of a table's cells that is no list ExpectedArrayOfPageBlockTableCell. A block inside answer_inline_query's results raises CantParseInlineQueryResult.

### `CantParseInputRichMessageMedia` { #CantParseInputRichMessageMedia }

Error (tgforge.errors).

```python
class CantParseInputRichMessageMedia(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputrichmessagemedia: ”: Telegram sends “Bad Request: can't parse InputRichMessageMedia: …” (the error catalogue).

Hint: An item of media of an InputRichMessage given as markdown or html is no valid InputRichMessageMedia; the text after the colon says why: no JSON object, no id or media, or its media ("media not found": empty, or an attach:// name whose file is not in the request). Give each InputRichMessageMedia an id and its media. Inside answer_inline_query's results the text raises CantParseInlineQueryResult, the outermost wrapper.

What to do: An item of media of an InputRichMessage given as markdown or html is no valid InputRichMessageMedia; the text after the colon says why: no JSON object, no id or media, or its media ("media not found": empty, or an attach:// name whose file is not in the request). Give each InputRichMessageMedia an id and its media. Inside answer_inline_query's results the text raises CantParseInlineQueryResult, the outermost wrapper.

### `CantParseInputSticker` { #CantParseInputSticker }

Error (tgforge.errors).

```python
class CantParseInputSticker(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputsticker: ”: Telegram sends “Bad Request: can't parse InputSticker: …” (the error catalogue).

Hint: An item of stickers of create_new_sticker_set is no valid InputSticker; the text after the colon says why: an item that is no JSON object (a file_id str, for example), "sticker not found" (sticker is empty, or an attach:// name whose file is not in the request), an unknown format, an emoji_list that is empty, longer than 20 or holds no Unicode emoji, an invalid mask_position, or a keyword that is not a str. Pass InputSticker objects with sticker, format and emoji_list set.

What to do: An item of stickers of create_new_sticker_set is no valid InputSticker; the text after the colon says why: an item that is no JSON object (a file_id str, for example), "sticker not found" (sticker is empty, or an attach:// name whose file is not in the request), an unknown format, an emoji_list that is empty, longer than 20 or holds no Unicode emoji, an invalid mask_position, or a keyword that is not a str. Pass InputSticker objects with sticker, format and emoji_list set.

### `CantParseInputStoryArea` { #CantParseInputStoryArea }

Error (tgforge.errors).

```python
class CantParseInputStoryArea(BadRequest)
```

`error_code` 400 with a description containing “can't parse inputstoryarea: ”: Telegram sends “Bad Request: can't parse InputStoryArea: …” (the error catalogue).

Hint: An item of areas of post_story or edit_story is no valid StoryArea; the text after the colon says why: no JSON object, a missing position field, or the reaction_type of a suggested reaction ("can't parse ReactionType: …" follows: no emoji or custom_emoji_id, or a type other than emoji and custom_emoji); an unknown area type raises its subclass InvalidStoryAreaTypeSpecified, and a background_color of a weather area outside 0-0xFFFFFFFF InvalidBackgroundColorSpecified. Pass StoryArea objects with their position and type set, a suggested reaction with a ReactionTypeEmoji or ReactionTypeCustomEmoji.

What to do: An item of areas of post_story or edit_story is no valid StoryArea; the text after the colon says why: no JSON object, a missing position field, or the reaction_type of a suggested reaction ("can't parse ReactionType: …" follows: no emoji or custom_emoji_id, or a type other than emoji and custom_emoji); an unknown area type raises its subclass InvalidStoryAreaTypeSpecified, and a background_color of a weather area outside 0-0xFFFFFFFF InvalidBackgroundColorSpecified. Pass StoryArea objects with their position and type set, a suggested reaction with a ReactionTypeEmoji or ReactionTypeCustomEmoji.

### `CantParseJsonEncodedInlineQueryResults` { #CantParseJsonEncodedInlineQueryResults }

Error (tgforge.errors).

```python
class CantParseJsonEncodedInlineQueryResults(BadRequest)
```

`error_code` 400 with a description containing “can't parse json encoded inline query results: ”: Telegram sends “Bad Request: can't parse JSON encoded inline query results: …” (the error catalogue).

Hint: results of answer_inline_query is not valid JSON (the text after the colon is the JSON parser's reason); tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InlineQueryResult objects (InlineQueryResultArticle, InlineQueryResultPhoto, …).

What to do: results of answer_inline_query is not valid JSON (the text after the colon is the JSON parser's reason); tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InlineQueryResult objects (InlineQueryResultArticle, InlineQueryResultPhoto, …).

### `CantParseJsonEncodedWebViewQueryResults` { #CantParseJsonEncodedWebViewQueryResults }

Error (tgforge.errors).

```python
class CantParseJsonEncodedWebViewQueryResults(BadRequest)
```

`error_code` 400 with a description containing “can't parse json encoded web view query results”: Telegram sends “Bad Request: can't parse JSON encoded web view query results …” (the error catalogue).

Hint: result of answer_web_app_query, answer_guest_query or save_prepared_inline_message is not valid JSON (the JSON parser's reason follows); tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InlineQueryResult object.

What to do: result of answer_web_app_query, answer_guest_query or save_prepared_inline_message is not valid JSON (the JSON parser's reason follows); tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass one InlineQueryResult object.

### `CantParseKeyboardButtonJsonObject` { #CantParseKeyboardButtonJsonObject }

Error (tgforge.errors).

```python
class CantParseKeyboardButtonJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse keyboard button json object”: Telegram sends “Bad Request: can't parse keyboard button JSON object” (the error catalogue).

Hint: button of save_prepared_keyboard_button is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a KeyboardButton with request_users, request_chat or request_managed_bot.

What to do: button of save_prepared_keyboard_button is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a KeyboardButton with request_users, request_chat or request_managed_bot.

### `CantParseKeywordsJsonObject` { #CantParseKeywordsJsonObject }

Error (tgforge.errors).

```python
class CantParseKeywordsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse keywords json object”: Telegram sends “Bad Request: can't parse keywords JSON object” (the error catalogue).

Hint: keywords of set_sticker_keywords is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of str, even for one keyword, not a bare str.

What to do: keywords of set_sticker_keywords is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of str, even for one keyword, not a bare str.

### `CantParseLabeledPrice` { #CantParseLabeledPrice }

Error (tgforge.errors).

```python
class CantParseLabeledPrice(BadRequest)
```

`error_code` 400 with a description containing “can't parse labeledprice: ”: Telegram sends “Bad Request: can't parse LabeledPrice: …” (the error catalogue).

Hint: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no valid LabeledPrice; the text after the colon says why: no label or amount (an empty label raises its subclass LabeledPriceLabelMustBeNonEmpty, an item that is no JSON object LabeledPriceMustBeObject). Pass LabeledPrice objects with a non-empty label and an int amount. The prices of a ShippingOption raise CantParseShippingOption, and those of a result of answer_inline_query CantParseInlineQueryResult, the outermost wrapper.

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no valid LabeledPrice; the text after the colon says why: no label or amount (an empty label raises its subclass LabeledPriceLabelMustBeNonEmpty, an item that is no JSON object LabeledPriceMustBeObject). Pass LabeledPrice objects with a non-empty label and an int amount. The prices of a ShippingOption raise CantParseShippingOption, and those of a result of answer_inline_query CantParseInlineQueryResult, the outermost wrapper.

### `CantParseLinkPreviewOptionsJsonObject` { #CantParseLinkPreviewOptionsJsonObject }

Error (tgforge.errors).

```python
class CantParseLinkPreviewOptionsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse link preview options json object”: Telegram sends “Bad Request: can't parse link preview options JSON object” (the error catalogue).

Hint: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a LinkPreviewOptions.

What to do: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a LinkPreviewOptions.

### `CantParseMaskPosition` { #CantParseMaskPosition }

Error (tgforge.errors).

```python
class CantParseMaskPosition(BadRequest)
```

`error_code` 400 with a description containing “can't parse mask position: ”: Telegram sends “Bad Request: can't parse mask position: …” (the error catalogue).

Hint: mask_position of set_sticker_mask_position is JSON but no valid MaskPosition; the text after the colon says why: no point, x_shift, y_shift or scale, or one of another type (a mask_position that is no JSON object raises its subclass MaskPositionMustBeObject, a point other than forehead, eyes, mouth and chin WrongPointSpecifiedInMaskPosition). Pass a MaskPosition, or leave mask_position out to remove it.

What to do: mask_position of set_sticker_mask_position is JSON but no valid MaskPosition; the text after the colon says why: no point, x_shift, y_shift or scale, or one of another type (a mask_position that is no JSON object raises its subclass MaskPositionMustBeObject, a point other than forehead, eyes, mouth and chin WrongPointSpecifiedInMaskPosition). Pass a MaskPosition, or leave mask_position out to remove it.

### `CantParseMaskPositionJsonObject` { #CantParseMaskPositionJsonObject }

Error (tgforge.errors).

```python
class CantParseMaskPositionJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse mask position json object”: Telegram sends “Bad Request: can't parse mask position JSON object” (the error catalogue).

Hint: mask_position of set_sticker_mask_position (or of the old png_sticker form of add_sticker_to_set, replace_sticker_in_set and create_new_sticker_set, which only bot.call() sends) is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a MaskPosition, or leave it out to remove the mask position.

What to do: mask_position of set_sticker_mask_position (or of the old png_sticker form of add_sticker_to_set, replace_sticker_in_set and create_new_sticker_set, which only bot.call() sends) is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a MaskPosition, or leave it out to remove the mask position.

### `CantParseMaxTipAmountAsNumber` { #CantParseMaxTipAmountAsNumber }

Error (tgforge.errors).

```python
class CantParseMaxTipAmountAsNumber(BadRequest)
```

`error_code` 400 with a description containing “can't parse "max_tip_amount" as number”: Telegram sends “Bad Request: can't parse "max_tip_amount" as Number” (the error catalogue).

Hint: max_tip_amount of send_invoice or create_invoice_link is no plain integer as the Bot API server reads it: a float (100.0 too), a boolean, a str such as "1.45" or "10 USD", or a number outside the int64 range. tgforge sends an int as its digits: pass an int in the smallest units of the currency, such as 145 for US$ 1.45.

What to do: max_tip_amount of send_invoice or create_invoice_link is no plain integer as the Bot API server reads it: a float (100.0 too), a boolean, a str such as "1.45" or "10 USD", or a number outside the int64 range. tgforge sends an int as its digits: pass an int in the smallest units of the currency, such as 145 for US$ 1.45.

### `CantParseMediaJsonObject` { #CantParseMediaJsonObject }

Error (tgforge.errors).

```python
class CantParseMediaJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse media json object”: Telegram sends “Bad Request: can't parse media JSON object” (the error catalogue).

Hint: media of send_media_group is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 2-10 InputMedia objects (InputMediaPhoto, InputMediaVideo, …).

What to do: media of send_media_group is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of 2-10 InputMedia objects (InputMediaPhoto, InputMediaVideo, …).

### `CantParseMenuButton` { #CantParseMenuButton }

Error (tgforge.errors).

```python
class CantParseMenuButton(BadRequest)
```

`error_code` 400 with a description containing “can't parse menu button: ”: Telegram sends “Bad Request: can't parse menu button: …” (the error catalogue).

Hint: menu_button of set_chat_menu_button is JSON but no valid MenuButton; the text after the colon says why: a MenuButtonWebApp without text or web_app (an unknown type raises its subclass MenuButtonHasUnsupportedType, a menu_button that is no JSON object MenuButtonMustBeObject). Pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault.

What to do: menu_button of set_chat_menu_button is JSON but no valid MenuButton; the text after the colon says why: a MenuButtonWebApp without text or web_app (an unknown type raises its subclass MenuButtonHasUnsupportedType, a menu_button that is no JSON object MenuButtonMustBeObject). Pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault.

### `CantParseMenuButtonJsonObject` { #CantParseMenuButtonJsonObject }

Error (tgforge.errors).

```python
class CantParseMenuButtonJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse menu button json object”: Telegram sends “Bad Request: can't parse menu button JSON object” (the error catalogue).

Hint: menu_button of set_chat_menu_button is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault, or leave it out for the default button.

What to do: menu_button of set_chat_menu_button is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass MenuButtonCommands, MenuButtonWebApp or MenuButtonDefault, or leave it out for the default button.

### `CantParseMessageEntity` { #CantParseMessageEntity }

Error (tgforge.errors).

```python
class CantParseMessageEntity(BadRequest)
```

`error_code` 400 with a description containing “can't parse messageentity: ”: Telegram sends “Bad Request: can't parse MessageEntity: …” (the error catalogue).

Hint: An item of an entities parameter of the method (entities, caption_entities, question_entities, …) is no valid MessageEntity; the text after the colon says why: no JSON object, no offset or length, an unknown type, or a field its type needs (url, user, custom_emoji_id, unix_time, date_time_format) missing or not valid. Pass MessageEntity objects with offset, length and type. The entities of an InputMedia, an InputPollOption, an InputChecklist or its tasks, or a result of answer_inline_query come inside that object's text and raise its class instead, the outermost wrapper.

What to do: An item of an entities parameter of the method (entities, caption_entities, question_entities, …) is no valid MessageEntity; the text after the colon says why: no JSON object, no offset or length, an unknown type, or a field its type needs (url, user, custom_emoji_id, unix_time, date_time_format) missing or not valid. Pass MessageEntity objects with offset, length and type. The entities of an InputMedia, an InputPollOption, an InputChecklist or its tasks, or a result of answer_inline_query come inside that object's text and raise its class instead, the outermost wrapper.

### `CantParseMessageIdentifierAsNumber` { #CantParseMessageIdentifierAsNumber }

Error (tgforge.errors).

```python
class CantParseMessageIdentifierAsNumber(BadRequest)
```

`error_code` 400 with a description containing “can't parse message identifier as a number”: Telegram sends “Bad Request: can't parse message identifier as a Number” (the error catalogue).

Hint: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is a number or a str that is no plain 32-bit integer: a float (5.0 too), a str such as "5a", or an int over 2147483647 (an item that is neither a number nor a str raises MessageIdentifierMustBeNumber). Pass the int ids as a Message gave them, such as message.message_id.

What to do: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is a number or a str that is no plain 32-bit integer: a float (5.0 too), a str such as "5a", or an int over 2147483647 (an item that is neither a number nor a str raises MessageIdentifierMustBeNumber). Pass the int ids as a Message gave them, such as message.message_id.

### `CantParseMessageIdsJsonObject` { #CantParseMessageIdsJsonObject }

Error (tgforge.errors).

```python
class CantParseMessageIdsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse message_ids json object”: Telegram sends “Bad Request: can't parse message_ids JSON object” (the error catalogue).

Hint: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed, such as "1,2" (a bare id, all digits, gets "Expected an Array of message identifiers" instead): pass a list of int ids, such as \[message.message_id\].

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed, such as "1,2" (a bare id, all digits, gets "Expected an Array of message identifiers" instead): pass a list of int ids, such as \[message.message_id\].

### `CantParseOptionsJsonObject` { #CantParseOptionsJsonObject }

Error (tgforge.errors).

```python
class CantParseOptionsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse options json object”: Telegram sends “Bad Request: can't parse options JSON object” (the error catalogue).

Hint: options of send_poll is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputPollOption objects.

What to do: options of send_poll is missing (only bot.call() can leave it out) or not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputPollOption objects.

### `CantParsePaidMediaJsonObject` { #CantParsePaidMediaJsonObject }

Error (tgforge.errors).

```python
class CantParsePaidMediaJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse paid media json object”: Telegram sends “Bad Request: can't parse paid media JSON object” (the error catalogue).

Hint: media of send_paid_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputPaidMedia objects (InputPaidMediaPhoto, InputPaidMediaVideo, …).

What to do: media of send_paid_media is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputPaidMedia objects (InputPaidMediaPhoto, InputPaidMediaVideo, …).

### `CantParsePassportElementError` { #CantParsePassportElementError }

Error (tgforge.errors).

```python
class CantParsePassportElementError(BadRequest)
```

`error_code` 400 with a description containing “can't parse passportelementerror: ”: Telegram sends “Bad Request: can't parse PassportElementError: …” (the error catalogue).

Hint: An item of errors of set_passport_data_errors is no valid PassportElementError; the text after the colon says why: no JSON object, or a missing field, such as message or the hash of its source (an unknown type raises its subclass WrongTelegramPassportElementTypeSpecified, an unknown source WrongSourceSpecified, a hash that is not valid base64 HashIsntValidBase64EncodedString, an item of file_hashes that is not a str HashMustBeString). Pass PassportElementError objects with their source, type, message and hashes as received.

What to do: An item of errors of set_passport_data_errors is no valid PassportElementError; the text after the colon says why: no JSON object, or a missing field, such as message or the hash of its source (an unknown type raises its subclass WrongTelegramPassportElementTypeSpecified, an unknown source WrongSourceSpecified, a hash that is not valid base64 HashIsntValidBase64EncodedString, an item of file_hashes that is not a str HashMustBeString). Pass PassportElementError objects with their source, type, message and hashes as received.

### `CantParsePermissionsJsonObject` { #CantParsePermissionsJsonObject }

Error (tgforge.errors).

```python
class CantParsePermissionsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse permissions json object”: Telegram sends “Bad Request: can't parse permissions JSON object” (the error catalogue).

Hint: permissions of set_chat_permissions or restrict_chat_member is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatPermissions.

What to do: permissions of set_chat_permissions or restrict_chat_member is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ChatPermissions.

### `CantParsePhotoJsonObject` { #CantParsePhotoJsonObject }

Error (tgforge.errors).

```python
class CantParsePhotoJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse photo json object”: Telegram sends “Bad Request: can't parse photo JSON object” (the error catalogue).

Hint: photo of set_my_profile_photo or set_business_account_profile_photo is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InputProfilePhotoStatic or InputProfilePhotoAnimated, with the file inside it.

What to do: photo of set_my_profile_photo or set_business_account_profile_photo is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InputProfilePhotoStatic or InputProfilePhotoAnimated, with the file inside it.

### `CantParsePreparedKeyboardButton` { #CantParsePreparedKeyboardButton }

Error (tgforge.errors).

```python
class CantParsePreparedKeyboardButton(BadRequest)
```

`error_code` 400 with a description containing “can't parse keyboard button: ”: Telegram sends “Bad Request: can't parse keyboard button: …” (the error catalogue).

Hint: button of save_prepared_keyboard_button is JSON but no valid KeyboardButton; the text after the colon says why: neither a str nor a JSON object, no text, or an unknown style. Pass a KeyboardButton with its text and one of request_users, request_chat or request_managed_bot set.

What to do: button of save_prepared_keyboard_button is JSON but no valid KeyboardButton; the text after the colon says why: neither a str nor a JSON object, no text, or an unknown style. Pass a KeyboardButton with its text and one of request_users, request_chat or request_managed_bot set.

### `CantParsePricesJsonObject` { #CantParsePricesJsonObject }

Error (tgforge.errors).

```python
class CantParsePricesJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse prices json object”: Telegram sends “Bad Request: can't parse prices JSON object” (the error catalogue).

Hint: prices of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of LabeledPrice objects.

What to do: prices of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of LabeledPrice objects.

### `CantParseReactionType` { #CantParseReactionType }

Error (tgforge.errors).

```python
class CantParseReactionType(BadRequest)
```

`error_code` 400 with a description containing “can't parse reactiontype: ”: Telegram sends “Bad Request: can't parse ReactionType: …” (the error catalogue).

Hint: An item of reaction of set_message_reaction is no valid ReactionType; the text after the colon says why: no JSON object, or no emoji or custom_emoji_id (a type other than emoji and custom_emoji raises its subclass InvalidReactionTypeSpecified). Pass ReactionTypeEmoji or ReactionTypeCustomEmoji. The reaction_type of a suggested reaction story area comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea for every reason, the outermost wrapper.

What to do: An item of reaction of set_message_reaction is no valid ReactionType; the text after the colon says why: no JSON object, or no emoji or custom_emoji_id (a type other than emoji and custom_emoji raises its subclass InvalidReactionTypeSpecified). Pass ReactionTypeEmoji or ReactionTypeCustomEmoji. The reaction_type of a suggested reaction story area comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea for every reason, the outermost wrapper.

### `CantParseReactionTypesJsonObject` { #CantParseReactionTypesJsonObject }

Error (tgforge.errors).

```python
class CantParseReactionTypesJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse reaction types json object”: Telegram sends “Bad Request: can't parse reaction types JSON object” (the error catalogue).

Hint: reaction of set_message_reaction is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ReactionType objects (ReactionTypeEmoji, ReactionTypeCustomEmoji, …), not a bare emoji str.

What to do: reaction of set_message_reaction is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ReactionType objects (ReactionTypeEmoji, ReactionTypeCustomEmoji, …), not a bare emoji str.

### `CantParseReplyKeyboardButton` { #CantParseReplyKeyboardButton }

Error (tgforge.errors).

```python
class CantParseReplyKeyboardButton(BadRequest)
```

`error_code` 400 with a description containing “can't parse keyboardbutton: ”: Telegram sends “Bad Request: can't parse KeyboardButton: …” (the error catalogue).

Hint: A button of the keyboard of a ReplyKeyboardMarkup (reply_markup) is no valid KeyboardButton; the text after the colon says why: no text, or an unknown style (a button that is neither a str nor a JSON object raises its subclass KeyboardButtonMustBeStringOrObject). Pass KeyboardButton objects with their text set.

What to do: A button of the keyboard of a ReplyKeyboardMarkup (reply_markup) is no valid KeyboardButton; the text after the colon says why: no text, or an unknown style (a button that is neither a str nor a JSON object raises its subclass KeyboardButtonMustBeStringOrObject). Pass KeyboardButton objects with their text set.

### `CantParseReplyKeyboardMarkupJsonObject` { #CantParseReplyKeyboardMarkupJsonObject }

Error (tgforge.errors).

```python
class CantParseReplyKeyboardMarkupJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse reply keyboard markup json object”: Telegram sends “Bad Request: can't parse reply keyboard markup JSON object” (the error catalogue).

Hint: reply_markup is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InlineKeyboardMarkup, ReplyKeyboardMarkup, ReplyKeyboardRemove or ForceReply (tgforge.utils.keyboards builds the keyboards).

What to do: reply_markup is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InlineKeyboardMarkup, ReplyKeyboardMarkup, ReplyKeyboardRemove or ForceReply (tgforge.utils.keyboards builds the keyboards).

### `CantParseReplyParametersJsonObject` { #CantParseReplyParametersJsonObject }

Error (tgforge.errors).

```python
class CantParseReplyParametersJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse reply parameters json object”: Telegram sends “Bad Request: can't parse reply parameters JSON object” (the error catalogue).

Hint: reply_parameters is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ReplyParameters.

What to do: reply_parameters is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a ReplyParameters.

### `CantParseRichMessageJsonObject` { #CantParseRichMessageJsonObject }

Error (tgforge.errors).

```python
class CantParseRichMessageJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse rich message json object”: Telegram sends “Bad Request: can't parse rich message JSON object” (the error catalogue).

Hint: rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputRichMessage.

What to do: rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass an InputRichMessage.

### `CantParseShippingOption` { #CantParseShippingOption }

Error (tgforge.errors).

```python
class CantParseShippingOption(BadRequest)
```

`error_code` 400 with a description containing “can't parse shippingoption: ”: Telegram sends “Bad Request: can't parse ShippingOption: …” (the error catalogue). Telegram sends “can't parse shipping option prices: …” only inside this text, and it has no class of its own: prices of a ShippingOption is not a valid list of LabeledPrice (an item that is no JSON object, an empty label, or no amount). The Bot API server reads a ShippingOption only inside shipping_options of answer_shipping_query, so this text comes only after "Can't parse ShippingOption: ": pass LabeledPrice objects with a non-empty label and an int amount.

Hint: An item of shipping_options of answer_shipping_query is no valid ShippingOption; the text after the colon says why: a missing id or title, prices missing or not a list, or an item of prices that is not valid ("Can't parse shipping option prices: Can't parse LabeledPrice: …" follows: no JSON object, an empty label, or no amount); an empty id or title raises its subclass ShippingOptionIdentifierMustBeNonEmpty or ShippingOptionTitleMustBeNonEmpty, and an item of shipping_options that is no JSON object ShippingOptionMustBeObject. Pass ShippingOption objects with a non-empty id and title and a list of LabeledPrice, each with a non-empty label and an int amount.

What to do: An item of shipping_options of answer_shipping_query is no valid ShippingOption; the text after the colon says why: a missing id or title, prices missing or not a list, or an item of prices that is not valid ("Can't parse shipping option prices: Can't parse LabeledPrice: …" follows: no JSON object, an empty label, or no amount); an empty id or title raises its subclass ShippingOptionIdentifierMustBeNonEmpty or ShippingOptionTitleMustBeNonEmpty, and an item of shipping_options that is no JSON object ShippingOptionMustBeObject. Pass ShippingOption objects with a non-empty id and title and a list of LabeledPrice, each with a non-empty label and an int amount.

### `CantParseShippingOptionsJsonObject` { #CantParseShippingOptionsJsonObject }

Error (tgforge.errors).

```python
class CantParseShippingOptionsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse shipping options json object”: Telegram sends “Bad Request: can't parse shipping options JSON object” (the error catalogue).

Hint: shipping_options of answer_shipping_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ShippingOption objects.

What to do: shipping_options of answer_shipping_query is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of ShippingOption objects.

### `CantParseSticker` { #CantParseSticker }

Error (tgforge.errors).

```python
class CantParseSticker(BadRequest)
```

`error_code` 400 with a description containing “can't parse sticker: ”: Telegram sends “Bad Request: can't parse sticker: …” (the error catalogue).

Hint: sticker of add_sticker_to_set or replace_sticker_in_set is JSON but no valid InputSticker; the text after the colon says why: a format other than static, animated, video and auto, an emoji_list that is empty, longer than 20 or holds no Unicode emoji, or an invalid mask_position (an empty sticker, or an attach:// name whose file is not in the request, raises its subclass StickerNotFound, a sticker that is no JSON object InputStickerMustBeObject, and a keyword that is not a str KeywordMustBeString). Pass an InputSticker with sticker and emoji_list set.

What to do: sticker of add_sticker_to_set or replace_sticker_in_set is JSON but no valid InputSticker; the text after the colon says why: a format other than static, animated, video and auto, an emoji_list that is empty, longer than 20 or holds no Unicode emoji, or an invalid mask_position (an empty sticker, or an attach:// name whose file is not in the request, raises its subclass StickerNotFound, a sticker that is no JSON object InputStickerMustBeObject, and a keyword that is not a str KeywordMustBeString). Pass an InputSticker with sticker and emoji_list set.

### `CantParseStickerJsonObject` { #CantParseStickerJsonObject }

Error (tgforge.errors).

```python
class CantParseStickerJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse sticker json object”: Telegram sends “Bad Request: can't parse sticker JSON object” (the error catalogue).

Hint: sticker of add_sticker_to_set or replace_sticker_in_set is empty or not valid JSON: pass an InputSticker with the file inside it. An InputFile passed as sticker itself is sent as a file part, leaving the parameter empty, and a str is sent as it is, so it would have to be JSON text.

What to do: sticker of add_sticker_to_set or replace_sticker_in_set is empty or not valid JSON: pass an InputSticker with the file inside it. An InputFile passed as sticker itself is sent as a file part, leaving the parameter empty, and a str is sent as it is, so it would have to be JSON text.

### `CantParseStickersJsonObject` { #CantParseStickersJsonObject }

Error (tgforge.errors).

```python
class CantParseStickersJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse stickers json object”: Telegram sends “Bad Request: can't parse stickers JSON object” (the error catalogue).

Hint: stickers of create_new_sticker_set is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputSticker objects.

What to do: stickers of create_new_sticker_set is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of InputSticker objects.

### `CantParseStoryAreasJsonObject` { #CantParseStoryAreasJsonObject }

Error (tgforge.errors).

```python
class CantParseStoryAreasJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse story areas json object”: Telegram sends “Bad Request: can't parse story areas JSON object” (the error catalogue).

Hint: areas of post_story or edit_story is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of StoryArea objects.

What to do: areas of post_story or edit_story is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of StoryArea objects.

### `CantParseStoryContentJsonObject` { #CantParseStoryContentJsonObject }

Error (tgforge.errors).

```python
class CantParseStoryContentJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse story content json object”: Telegram sends “Bad Request: can't parse story content JSON object” (the error catalogue).

Hint: content of post_story or edit_story is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InputStoryContentPhoto or InputStoryContentVideo, with the file inside it.

What to do: content of post_story or edit_story is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass InputStoryContentPhoto or InputStoryContentVideo, with the file inside it.

### `CantParseSuggestedPostParametersJsonObject` { #CantParseSuggestedPostParametersJsonObject }

Error (tgforge.errors).

```python
class CantParseSuggestedPostParametersJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse suggested post parameters json object”: Telegram sends “Bad Request: can't parse suggested post parameters JSON object” (the error catalogue).

Hint: suggested_post_parameters of a send, copy or forward method is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a SuggestedPostParameters.

What to do: suggested_post_parameters of a send, copy or forward method is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a SuggestedPostParameters.

### `CantParseSuggestedTipAmount` { #CantParseSuggestedTipAmount }

Error (tgforge.errors).

```python
class CantParseSuggestedTipAmount(BadRequest)
```

`error_code` 400 with a description containing “can't parse suggested tip amount: ”: Telegram sends “Bad Request: can't parse suggested tip amount: …” (the error catalogue).

Hint: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is no int amount; the text after the colon says why, and each reason the Bot API server sends raises a subclass: an item that is neither a number nor a str SuggestedTipAmountMustBeOfTypeNumberOrString, a number or a str that is no plain integer in the int64 range (1.5 too) CantParseSuggestedTipAmountAsNumber. Pass a list of int amounts in the smallest units of the currency. Inside answer_inline_query's results the text raises CantParseInlineQueryResult, the outermost wrapper.

What to do: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is no int amount; the text after the colon says why, and each reason the Bot API server sends raises a subclass: an item that is neither a number nor a str SuggestedTipAmountMustBeOfTypeNumberOrString, a number or a str that is no plain integer in the int64 range (1.5 too) CantParseSuggestedTipAmountAsNumber. Pass a list of int amounts in the smallest units of the currency. Inside answer_inline_query's results the text raises CantParseInlineQueryResult, the outermost wrapper.

### `CantParseSuggestedTipAmountAsNumber` { #CantParseSuggestedTipAmountAsNumber }

Error (tgforge.errors).

```python
class CantParseSuggestedTipAmountAsNumber(CantParseSuggestedTipAmount)
```

`error_code` 400 with a description containing “can't parse suggested tip amount: …can't parse suggested tip amount as number”, the text of [`CantParseSuggestedTipAmount`](#CantParseSuggestedTipAmount) around “Bad Request: can't parse suggested tip amount as Number” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is a number or a str that is no plain integer in the int64 range: a float (100.0 too) or a str such as "1.45". Pass int amounts in the smallest units of the currency, such as \[100, 200\]. The text comes inside "Can't parse suggested tip amount: …"; inside answer_inline_query's results it raises CantParseInlineQueryResult, the outermost wrapper.

What to do: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is a number or a str that is no plain integer in the int64 range: a float (100.0 too) or a str such as "1.45". Pass int amounts in the smallest units of the currency, such as \[100, 200\]. The text comes inside "Can't parse suggested tip amount: …"; inside answer_inline_query's results it raises CantParseInlineQueryResult, the outermost wrapper.

### `CantParseSuggestedTipAmountsJsonObject` { #CantParseSuggestedTipAmountsJsonObject }

Error (tgforge.errors).

```python
class CantParseSuggestedTipAmountsJsonObject(BadRequest)
```

`error_code` 400 with a description containing “can't parse suggested_tip_amounts json object”: Telegram sends “Bad Request: can't parse suggested_tip_amounts JSON object” (the error catalogue).

Hint: suggested_tip_amounts of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of int amounts in the smallest units of the currency.

What to do: suggested_tip_amounts of send_invoice or create_invoice_link is not valid JSON; tgforge encodes its types as valid JSON but sends a str as it is, so a str that is no JSON text was passed: pass a list of int amounts in the smallest units of the currency.

### `CantParseUserIdentifierAsNumber` { #CantParseUserIdentifierAsNumber }

Error (tgforge.errors).

```python
class CantParseUserIdentifierAsNumber(BadRequest)
```

`error_code` 400 with a description containing “can't parse user identifier as a number”: Telegram sends “Bad Request: can't parse user identifier as a Number” (the error catalogue).

Hint: An item of added_user_ids of set_managed_bot_access_settings is a number or a str that is no plain integer in the int64 range: a float (5.0 too) or a str such as "@username" (the method takes ids only; an item that is neither a number nor a str raises UserIdentifierMustBeNumber). Pass int user ids, such as user.id.

What to do: An item of added_user_ids of set_managed_bot_access_settings is a number or a str that is no plain integer in the int64 range: a float (5.0 too) or a str such as "@username" (the method takes ids only; an item that is neither a number nor a str raises UserIdentifierMustBeNumber). Pass int user ids, such as user.id.

### `CantPromoteChatsToChatAdministrators` { #CantPromoteChatsToChatAdministrators }

Error (tgforge.errors).

```python
class CantPromoteChatsToChatAdministrators(BadRequest)
```

`error_code` 400 with a description containing “can't promote chats to chat administrators”: Telegram sends “Bad Request: can't promote chats to chat administrators” (the error catalogue).

Hint: tdlib was asked to make a chat (a channel) an administrator; promote_chat_member takes a user_id only, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to make a chat (a channel) an administrator; promote_chat_member takes a user_id only, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantPromoteMembersInChat` { #CantPromoteMembersInChat }

Error (tgforge.errors).

```python
class CantPromoteMembersInChat(BadRequest)
```

`error_code` 400 with a description containing “can't promote members in the chat”: Telegram sends “Bad Request: can't promote members in the chat” (the error catalogue).

Hint: Telegram doesn't let members of this chat be promoted, whatever the bot's rights: promote_chat_member works in supergroups and channels; a channel's direct messages chat (Chat.is_direct_messages) takes its administrators from its parent channel.

What to do: Telegram doesn't let members of this chat be promoted, whatever the bot's rights: promote_chat_member works in supergroups and channels; a channel's direct messages chat (Chat.is_direct_messages) takes its administrators from its parent channel.

### `CantPromoteOrDemoteSelf` { #CantPromoteOrDemoteSelf }

Error (tgforge.errors).

```python
class CantPromoteOrDemoteSelf(BadRequest)
```

`error_code` 400 with a description containing “can't promote or demote self”: Telegram sends “Bad Request: can't promote or demote self” (the error catalogue).

Hint: tdlib was asked to change the bot's own administrator status in a basic group; the Bot API server stops such requests itself first, and tdlib checks for the group creator's rights, which a bot never has, before this, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to change the bot's own administrator status in a basic group; the Bot API server stops such requests itself first, and tdlib checks for the group creator's rights, which a bot never has, before this, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantPromoteSelf` { #CantPromoteSelf }

Error (tgforge.errors).

```python
class CantPromoteSelf(BadRequest)
```

`error_code` 400 with a description containing “can't promote self”: Telegram sends “Bad Request: can't promote self” (the error catalogue).

Hint: promote_chat_member got the bot's own user_id with a right set: a bot can't promote itself; the chat's owner, or an administrator with can_promote_members, gives the bot its rights.

What to do: promote_chat_member got the bot's own user_id with a right set: a bot can't promote itself; the chat's owner, or an administrator with can_promote_members, gives the bot its rights.

### `CantRemoveChatOwner` { #CantRemoveChatOwner }

Error (tgforge.errors).

```python
class CantRemoveChatOwner(BadRequest)
```

`error_code` 400 with a description containing “can't remove chat owner”: Telegram sends “Bad Request: can't remove chat owner” (the error catalogue).

Hint: The request would take the owner status away (promote_chat_member, restrict_chat_member, ban_chat_member or unban_chat_member got the owner's user_id): the owner stays the owner; skip a user whose get_chat_member status is ChatMemberOwner.

What to do: The request would take the owner status away (promote_chat_member, restrict_chat_member, ban_chat_member or unban_chat_member got the owner's user_id): the owner stays the owner; skip a user whose get_chat_member status is ChatMemberOwner.

### `CantReplaceVideoStartTimestamp` { #CantReplaceVideoStartTimestamp }

Error (tgforge.errors).

```python
class CantReplaceVideoStartTimestamp(BadRequest)
```

`error_code` 400 with a description containing “can't replace video start timestamp”: Telegram sends “Bad Request: can't replace video start timestamp” (the error catalogue).

Hint: tdlib got a copied message with a new video start timestamp as an album item or as the new media of an edit; the Bot API server sends the video_start_timestamp of copy_message and forward_message only with a single message, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a copied message with a new video start timestamp as an album item or as the new media of an edit; the Bot API server sends the video_start_timestamp of copy_message and forward_message only with a single message, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantRestrictChat` { #CantRestrictChat }

Error (tgforge.errors).

```python
class CantRestrictChat(BadRequest)
```

`error_code` 400 with a description containing “can't restrict the chat”: Telegram sends “Bad Request: can't restrict the chat” (the error catalogue).

Hint: ban_chat_sender_chat or unban_chat_sender_chat got a basic group's chat_id as sender_chat_id: a basic group can't be banned or unbanned as a sender chat; pass the chat_id of a channel or a supergroup.

What to do: ban_chat_sender_chat or unban_chat_sender_chat got a basic group's chat_id as sender_chat_id: a basic group can't be banned or unbanned as a sender chat; pass the chat_id of a channel or a supergroup.

### `CantRestrictMembersInChatUsersMustBeBannedInCorrespondingChannelChat` { #CantRestrictMembersInChatUsersMustBeBannedInCorrespondingChannelChat }

Error (tgforge.errors).

```python
class CantRestrictMembersInChatUsersMustBeBannedInCorrespondingChannelChat(BadRequest)
```

`error_code` 400 with a description containing “can't restrict members in the chat; users must be banned in the corresponding channel chat”: Telegram sends “Bad Request: can't restrict members in the chat; users must be banned in the corresponding channel chat” (the error catalogue).

Hint: A member method got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), whose members can't be restricted there: ban the user in its parent channel (ChatFullInfo.parent_chat) instead.

What to do: A member method got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), whose members can't be restricted there: ban the user in its parent channel (ChatFullInfo.parent_chat) instead.

### `CantRestrictSelf` { #CantRestrictSelf }

Error (tgforge.errors).

```python
class CantRestrictSelf(BadRequest)
```

`error_code` 400 with a description containing “can't restrict self”: Telegram sends “Bad Request: can't restrict self” (the error catalogue).

Hint: restrict_chat_member or ban_chat_member got the bot's own user_id: a bot can't restrict or ban itself; pass another member's user_id (leave_chat makes the bot leave the chat).

What to do: restrict_chat_member or ban_chat_member got the bot's own user_id: a bot can't restrict or ban itself; pass another member's user_id (leave_chat makes the bot leave the chat).

### `CantRestrictUsersInBasicGroupChats` { #CantRestrictUsersInBasicGroupChats }

Error (tgforge.errors).

```python
class CantRestrictUsersInBasicGroupChats(BadRequest)
```

`error_code` 400 with a description containing “can't restrict users in basic group chats”: Telegram sends “Bad Request: can't restrict users in basic group chats” (the error catalogue).

Hint: tdlib was asked to restrict a member of a basic group, which has no member restrictions; restrict_chat_member works in supergroups only and the Bot API server answers other chats itself first, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to restrict a member of a basic group, which has no member restrictions; restrict_chat_member works in supergroups only and the Bot API server answers other chats itself first, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantReturnToKickedFromChat` { #CantReturnToKickedFromChat }

Error (tgforge.errors).

```python
class CantReturnToKickedFromChat(BadRequest)
```

`error_code` 400 with a description containing “can't return to kicked from chat”: Telegram sends “Bad Request: can't return to kicked from chat” (the error catalogue).

Hint: tdlib was asked to join a chat the account was banned from; only user accounts join chats (tdlib refuses a bot's join first, and a bot is added by an administrator), so no Bot API method is known to cause it.

What to do: tdlib was asked to join a chat the account was banned from; only user accounts join chats (tdlib refuses a bot's join first, and a bot is added by an administrator), so no Bot API method is known to cause it.

### `CantScheduleMessagesInChannelDirectMessagesChats` { #CantScheduleMessagesInChannelDirectMessagesChats }

Error (tgforge.errors).

```python
class CantScheduleMessagesInChannelDirectMessagesChats(BadRequest)
```

`error_code` 400 with a description containing “can't schedule messages in channel direct messages chats”: Telegram sends “Bad Request: can't schedule messages in channel direct messages chats” (the error catalogue).

Hint: tdlib refuses to schedule a message to a channel's direct messages chat; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

What to do: tdlib refuses to schedule a message to a channel's direct messages chat; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

### `CantSchedulePaidMessages` { #CantSchedulePaidMessages }

Error (tgforge.errors).

```python
class CantSchedulePaidMessages(BadRequest)
```

`error_code` 400 with a description containing “can't schedule paid messages”: Telegram sends “Bad Request: can't schedule paid messages” (the error catalogue).

Hint: tdlib refuses to schedule a message that costs Stars to send; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

What to do: tdlib refuses to schedule a message that costs Stars to send; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

### `CantScheduledTillOnlineMessagesInChatWithSelf` { #CantScheduledTillOnlineMessagesInChatWithSelf }

Error (tgforge.errors).

```python
class CantScheduledTillOnlineMessagesInChatWithSelf(BadRequest)
```

`error_code` 400 with a description containing “can't scheduled till online messages in chat with self”: Telegram sends “Bad Request: can't scheduled till online messages in chat with self” (the error catalogue).

Hint: tdlib refuses "send when online" in a chat with oneself; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

What to do: tdlib refuses "send when online" in a chat with oneself; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

### `CantSendEmojiStickersInMessages` { #CantSendEmojiStickersInMessages }

Error (tgforge.errors).

```python
class CantSendEmojiStickersInMessages(BadRequest)
```

`error_code` 400 with a description containing “can't send emoji stickers in messages”: Telegram sends “Bad Request: can't send emoji stickers in messages” (the error catalogue).

Hint: The sticker given to send_sticker is a custom emoji sticker (Sticker.type "custom_emoji"), which can't be sent as a message of its own: send a regular or mask sticker instead.

What to do: The sticker given to send_sticker is a custom emoji sticker (Sticker.type "custom_emoji"), which can't be sent as a message of its own: send a regular or mask sticker instead.

### `CantSendEncryptedFile` { #CantSendEncryptedFile }

Error (tgforge.errors).

```python
class CantSendEncryptedFile(BadRequest)
```

`error_code` 400 with a description containing “can't send encrypted file”: Telegram sends “Bad Request: can't send encrypted file” (the error catalogue).

Hint: tdlib refused an encrypted file (of a secret chat or of Telegram Passport) as an inline query result; tdlib refuses the file_id of such a file earlier, for its file type, so this text isn't expected from the Bot API: pass the file_id of a file the bot got in a Message or uploaded itself.

What to do: tdlib refused an encrypted file (of a secret chat or of Telegram Passport) as an inline query result; tdlib refuses the file_id of such a file earlier, for its file type, so this text isn't expected from the Bot API: pass the file_id of a file the bot got in a Message or uploaded itself.

### `CantSendMessageWithoutContent` { #CantSendMessageWithoutContent }

Error (tgforge.errors).

```python
class CantSendMessageWithoutContent(BadRequest)
```

`error_code` 400 with a description containing “can't send message without content”: Telegram sends “Bad Request: can't send message without content” (the error catalogue).

Hint: tdlib got a send without content; the Bot API server builds the content of every message it sends (or answers with its own error for a missing parameter), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a send without content; the Bot API server builds the content of every message it sends (or answers with its own error for a missing parameter), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantSendScheduledLiveLocationMessages` { #CantSendScheduledLiveLocationMessages }

Error (tgforge.errors).

```python
class CantSendScheduledLiveLocationMessages(BadRequest)
```

`error_code` 400 with a description containing “can't send scheduled live location messages”: Telegram sends “Bad Request: can't send scheduled live location messages” (the error catalogue).

Hint: tdlib refuses to schedule a live location; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

What to do: tdlib refuses to schedule a live location; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

### `CantSendScheduledSelfDestructingMessages` { #CantSendScheduledSelfDestructingMessages }

Error (tgforge.errors).

```python
class CantSendScheduledSelfDestructingMessages(BadRequest)
```

`error_code` 400 with a description containing “can't send scheduled self-destructing messages”: Telegram sends “Bad Request: can't send scheduled self-destructing messages” (the error catalogue).

Hint: tdlib refuses to schedule a self-destructing (view-once or timed) message; only user accounts schedule messages (tdlib refuses a bot's schedule first), and the Bot API server sets no self-destruct timer, so no Bot API method is known to cause it.

What to do: tdlib refuses to schedule a self-destructing (view-once or timed) message; only user accounts schedule messages (tdlib refuses a bot's schedule first), and the Bot API server sets no self-destruct timer, so no Bot API method is known to cause it.

### `CantSendSuggestedPostsWithMethod` { #CantSendSuggestedPostsWithMethod }

Error (tgforge.errors).

```python
class CantSendSuggestedPostsWithMethod(BadRequest)
```

`error_code` 400 with a description containing “can't send suggested posts with the method”: Telegram sends “Bad Request: can't send suggested posts with the method” (the error catalogue).

Hint: suggested_post_parameters reached a method that cannot send a suggested post: pass it only to the methods that document it (send_message, send_photo, copy_message, forward_message, ...).

What to do: suggested_post_parameters reached a method that cannot send a suggested post: pass it only to the methods that document it (send_message, send_photo, copy_message, forward_message, ...).

### `CantSendToBots` { #CantSendToBots }

Error (tgforge.errors).

```python
class CantSendToBots(Forbidden)
```

`error_code` 403 with a description containing “bot can't send messages to”.

Hint: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

What to do: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

### `CantSendWebFile` { #CantSendWebFile }

Error (tgforge.errors).

```python
class CantSendWebFile(BadRequest)
```

`error_code` 400 with a description containing “can't send web file”: Telegram sends “Bad Request: can't send web file” (the error catalogue).

Hint: The file_id of an inline query result names a web file, one Telegram only links to by its URL, which can't be sent by file_id: give the URL in the result's URL field (photo_url, document_url, …) or the file_id of a file stored on Telegram's servers.

What to do: The file_id of an inline query result names a web file, one Telegram only links to by its URL, which can't be sent by file_id: give the URL in the result's URL field (photo_url, document_url, …) or the file_id of a file stored on Telegram's servers.

### `CantSendWidgetsAsBusiness` { #CantSendWidgetsAsBusiness }

Error (tgforge.errors).

```python
class CantSendWidgetsAsBusiness(BadRequest)
```

`error_code` 400 with a description containing “can't send widgets as business”: Telegram sends “Bad Request: can't send widgets as business” (the error catalogue).

Hint: send_widget or send_shared_widget got a business_connection_id, which neither method documents: widgets can't be sent on behalf of a business account, so send them without business_connection_id.

What to do: send_widget or send_shared_widget got a business_connection_id, which neither method documents: widgets can't be sent on behalf of a business account, so send them without business_connection_id.

### `CantSetSupergroupStickerSet` { #CantSetSupergroupStickerSet }

Error (tgforge.errors).

```python
class CantSetSupergroupStickerSet(BadRequest)
```

`error_code` 400 with a description containing “can't set supergroup sticker set”: Telegram sends “Bad Request: can't set supergroup sticker set” (the error catalogue).

Hint: Telegram doesn't let this supergroup have a group sticker set now: call set_chat_sticker_set only when can_set_sticker_set of the chat's ChatFullInfo (get_chat) is True.

What to do: Telegram doesn't let this supergroup have a group sticker set now: call set_chat_sticker_set only when can_set_sticker_set of the chat's ChatFullInfo (get_chat) is True.

### `CantUnpinAllMessages` { #CantUnpinAllMessages }

Error (tgforge.errors).

```python
class CantUnpinAllMessages(BadRequest)
```

`error_code` 400 with a description containing “can't unpin all messages”: Telegram sends “Bad Request: can't unpin all messages” (the error catalogue).

Hint: tdlib could not write to the chat or topic to unpin all its messages: the bot lost access to it (it was removed, or the chat is gone), and unpin_chat_message would fail the same way; check that the bot is still a member.

What to do: tdlib could not write to the chat or topic to unpin all its messages: the bot lost access to it (it was removed, or the chat is gone), and unpin_chat_message would fail the same way; check that the bot is still a member.

### `CantUnrestrictSelf` { #CantUnrestrictSelf }

Error (tgforge.errors).

```python
class CantUnrestrictSelf(BadRequest)
```

`error_code` 400 with a description containing “can't unrestrict self”: Telegram sends “Bad Request: can't unrestrict self” (the error catalogue).

Hint: restrict_chat_member got the bot's own user_id with permissions that would lift its own restrictions: a bot can't unrestrict itself; an administrator of the chat changes the bot's permissions.

What to do: restrict_chat_member got the bot's own user_id with permissions that would lift its own restrictions: a bot can't unrestrict itself; an administrator of the chat changes the bot's permissions.

### `CantUpdatePinnedMessage` { #CantUpdatePinnedMessage }

Error (tgforge.errors).

```python
class CantUpdatePinnedMessage(BadRequest)
```

`error_code` 400 with a description containing “can't update pinned message”: Telegram sends “Bad Request: can't update pinned message” (the error catalogue).

Hint: tdlib could not reach chat_id when pinning or unpinning the message (the bot was removed, or the chat became inaccessible meanwhile): check that the bot is still in the chat, then retry.

What to do: tdlib could not reach chat_id when pinning or unpinning the message (the bot was removed, or the chat became inaccessible meanwhile): check that the bot is still in the chat, then retry.

### `CantUploadAudioFileEmptyFile` { #CantUploadAudioFileEmptyFile }

Error (tgforge.errors).

```python
class CantUploadAudioFileEmptyFile(BadRequest)
```

`error_code` 400 with a description containing “can't upload audio file: empty file”: Telegram sends “Bad Request: can't upload audio file: empty file” (the error catalogue).

Hint: Only uploading music for a story or a user's saved music gives this (Telegram answered with no document); the Bot API server never sends story music, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: Only uploading music for a story or a user's saved music gives this (Telegram answered with no document); the Bot API server never sends story music, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUploadAudioFileWrongFileType` { #CantUploadAudioFileWrongFileType }

Error (tgforge.errors).

```python
class CantUploadAudioFileWrongFileType(BadRequest)
```

`error_code` 400 with a description containing “can't upload audio file: wrong file type”: Telegram sends “Bad Request: can't upload audio file: wrong file type” (the error catalogue).

Hint: Only uploading music for a story or a user's saved music gives this (Telegram's answer is no audio file); the Bot API server never sends story music, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: Only uploading music for a story or a user's saved music gives this (Telegram's answer is no audio file); the Bot API server never sends story music, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUploadStickerFileEmptyFile` { #CantUploadStickerFileEmptyFile }

Error (tgforge.errors).

```python
class CantUploadStickerFileEmptyFile(BadRequest)
```

`error_code` 400 with a description containing “can't upload sticker file: empty file”: Telegram sends “Bad Request: can't upload sticker file: empty file” (the error catalogue).

Hint: Telegram's servers answered the upload of a sticker file (upload_sticker_file, a new file of an InputSticker or a set thumbnail) with an empty document instead of the file: check that the file, or what its URL serves, is a sticker file of the format given.

What to do: Telegram's servers answered the upload of a sticker file (upload_sticker_file, a new file of an InputSticker or a set thumbnail) with an empty document instead of the file: check that the file, or what its URL serves, is a sticker file of the format given.

### `CantUploadStickerFileWrongFileType` { #CantUploadStickerFileWrongFileType }

Error (tgforge.errors).

```python
class CantUploadStickerFileWrongFileType(BadRequest)
```

`error_code` 400 with a description containing “can't upload sticker file: wrong file type”: Telegram sends “Bad Request: can't upload sticker file: wrong file type” (the error catalogue).

Hint: Telegram's servers answered the upload of a sticker file (upload_sticker_file, a new file of an InputSticker or a set thumbnail) with media other than a document: check that the file, or what its URL serves, is a sticker file of the format given.

What to do: Telegram's servers answered the upload of a sticker file (upload_sticker_file, a new file of an InputSticker or a set thumbnail) with media other than a document: check that the file, or what its URL serves, is a sticker file of the format given.

### `CantUseAction` { #CantUseAction }

Error (tgforge.errors).

```python
class CantUseAction(BadRequest)
```

`error_code` 400 with a description containing “can't use the action”: Telegram sends “Bad Request: can't use the action” (the error catalogue).

Hint: tdlib refused to send the "speaking in a voice chat" action on behalf of a business account; send_chat_action never sends that action (no Bot API action maps to it), so the Bot API never returns it.

What to do: tdlib refused to send the "speaking in a voice chat" action on behalf of a business account; send_chat_action never sends that action (no Bot API action maps to it), so the Bot API never returns it.

### `CantUseCallbackWithPasswordInlineButton` { #CantUseCallbackWithPasswordInlineButton }

Error (tgforge.errors).

```python
class CantUseCallbackWithPasswordInlineButton(BadRequest)
```

`error_code` 400 with a description containing “can't use callbackwithpassword inline button”: Telegram sends “Bad Request: can't use CallbackWithPassword inline button” (the error catalogue).

Hint: tdlib got an inline keyboard button of the kind that asks for the user's password before the callback query; the Bot API server never builds such a button from an InlineKeyboardButton, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an inline keyboard button of the kind that asks for the user's password before the callback query; the Bot API server never builds such a button from an InlineKeyboardButton, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUseEmptyStartParameter` { #CantUseEmptyStartParameter }

Error (tgforge.errors).

```python
class CantUseEmptyStartParameter(BadRequest)
```

`error_code` 400 with a description containing “can't use empty start_parameter”: Telegram sends “Bad Request: can't use empty start_parameter” (the error catalogue).

Hint: The InlineQueryResultsButton of answer_inline_query has an empty start_parameter: pass 1-64 characters, only A-Z, a-z, 0-9, \_ and -, or a web_app instead.

What to do: The InlineQueryResultsButton of answer_inline_query has an empty start_parameter: pass 1-64 characters, only A-Z, a-z, 0-9, \_ and -, or a web_app instead.

### `CantUseEncryptedFile` { #CantUseEncryptedFile }

Error (tgforge.errors).

```python
class CantUseEncryptedFile(BadRequest)
```

`error_code` 400 with a description containing “can't use encrypted file”: Telegram sends “Bad Request: can't use encrypted file” (the error catalogue).

Hint: tdlib refused an encrypted file (of a secret chat or of Telegram Passport) for a sticker or a business message; tdlib refuses the file_id of such a file earlier, for its file type (CantUseFileOfType), so this is not expected: pass the file_id of a file the bot got in a Message or uploaded itself.

What to do: tdlib refused an encrypted file (of a secret chat or of Telegram Passport) for a sticker or a business message; tdlib refuses the file_id of such a file earlier, for its file type (CantUseFileOfType), so this is not expected: pass the file_id of a file the bot got in a Message or uploaded itself.

### `CantUseFileOfType` { #CantUseFileOfType }

Error (tgforge.errors).

```python
class CantUseFileOfType(BadRequest)
```

`error_code` 400 with a description containing “can't use file of type”: Telegram sends “Bad Request: can't use file of type … as …” (the error catalogue).

Hint: The file_id is of a kind the parameter does not take (both kinds are in the message; a photo can't be sent as a document, nor a video as a photo): send the file_id where its kind fits, or upload the file with InputFile.

What to do: The file_id is of a kind the parameter does not take (both kinds are in the message; a photo can't be sent as a document, nor a video as a photo): send the file_id where its kind fits, or upload the file with InputFile.

### `CantUseForwardedMessage` { #CantUseForwardedMessage }

Error (tgforge.errors).

```python
class CantUseForwardedMessage(BadRequest)
```

`error_code` 400 with a description containing “can't use forwarded message”: Telegram sends “Bad Request: can't use forwarded message” (the error catalogue).

Hint: forward_message got ephemeral_message_parameters naming receiver_user_id (only through bot.call(), as tgforge's forward_message doesn't take them), and an ephemeral message can't be a forward: drop them, or send an ephemeral copy with copy_message.

What to do: forward_message got ephemeral_message_parameters naming receiver_user_id (only through bot.call(), as tgforge's forward_message doesn't take them), and an ephemeral message can't be a forward: drop them, or send an ephemeral copy with copy_message.

### `CantUseInputChatPhotoPrevious` { #CantUseInputChatPhotoPrevious }

Error (tgforge.errors).

```python
class CantUseInputChatPhotoPrevious(BadRequest)
```

`error_code` 400 with a description containing “can't use inputchatphotoprevious”: Telegram sends “Bad Request: can't use inputChatPhotoPrevious” (the error catalogue).

Hint: tdlib got a previous photo (inputChatPhotoPrevious) where it does not take one; the Bot API's methods send only new uploads as chat and profile photos, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a previous photo (inputChatPhotoPrevious) where it does not take one; the Bot API's methods send only new uploads as chat and profile photos, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUseInputFileId` { #CantUseInputFileId }

Error (tgforge.errors).

```python
class CantUseInputFileId(BadRequest)
```

`error_code` 400 with a description containing “can't use inputfileid”: Telegram sends “Bad Request: can't use inputFileId” (the error catalogue).

Hint: Telegram needs a new upload here and was given a file it already holds by its local id, which the Bot API server never sends for a file_id (see CantUseInputFileRemote): pass the file's contents as InputFile.

What to do: Telegram needs a new upload here and was given a file it already holds by its local id, which the Bot API server never sends for a file_id (see CantUseInputFileRemote): pass the file's contents as InputFile.

### `CantUseInputFileRemote` { #CantUseInputFileRemote }

Error (tgforge.errors).

```python
class CantUseInputFileRemote(BadRequest)
```

`error_code` 400 with a description containing “can't use inputfileremote”: Telegram sends “Bad Request: can't use inputFileRemote” (the error catalogue).

Hint: tdlib got a file_id or URL where it needs a new upload (a chat or profile photo); the Bot API server refuses a file_id or URL there itself ("Photo must be uploaded as an InputFile" from set_chat_photo, "Photo must be uploaded as a file" from set_my_profile_photo and set_business_account_profile_photo), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a file_id or URL where it needs a new upload (a chat or profile photo); the Bot API server refuses a file_id or URL there itself ("Photo must be uploaded as an InputFile" from set_chat_photo, "Photo must be uploaded as a file" from set_my_profile_photo and set_business_account_profile_photo), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUseMediaOfSpecifiedTypeInAlbum` { #CantUseMediaOfSpecifiedTypeInAlbum }

Error (tgforge.errors).

```python
class CantUseMediaOfSpecifiedTypeInAlbum(BadRequest)
```

`error_code` 400 with a description containing “can't use the media of the specified type in the album”: Telegram sends “Bad Request: can't use the media of the specified type in the album” (the error catalogue).

Hint: Telegram's servers refused one of the media as an item of an album: group photos, live photos and videos together, audio files only with audio files and documents only with documents, and send a file Telegram will not group as a message of its own.

What to do: Telegram's servers refused one of the media as an item of an album: group photos, live photos and videos together, audio files only with audio files and documents only with documents, and send a file Telegram will not group as a message of its own.

### `CantUseMessageEffectsInChat` { #CantUseMessageEffectsInChat }

Error (tgforge.errors).

```python
class CantUseMessageEffectsInChat(BadRequest)
```

`error_code` 400 with a description containing “can't use message effects in the chat”: Telegram sends “Bad Request: can't use message effects in the chat” (the error catalogue).

Hint: message_effect_id works in private chats only: leave it out when sending to groups, supergroups and channels.

What to do: message_effect_id works in private chats only: leave it out when sending to groups, supergroups and channels.

### `CantUseMessageEffectsInMethod` { #CantUseMessageEffectsInMethod }

Error (tgforge.errors).

```python
class CantUseMessageEffectsInMethod(BadRequest)
```

`error_code` 400 with a description containing “can't use message effects in the method”: Telegram sends “Bad Request: can't use message effects in the method” (the error catalogue).

Hint: message_effect_id went to forward_messages or copy_messages, which can't attach an effect to several messages; tgforge's methods don't take it there, so it came through bot.call(): forward or copy the one message with forward_message or copy_message, which take message_effect_id, or leave the effect out.

What to do: message_effect_id went to forward_messages or copy_messages, which can't attach an effect to several messages; tgforge's methods don't take it there, so it came through bot.call(): forward or copy the one message with forward_message or copy_message, which take message_effect_id, or leave the effect out.

### `CantUseSpecifiedScopeInPrivateChats` { #CantUseSpecifiedScopeInPrivateChats }

Error (tgforge.errors).

```python
class CantUseSpecifiedScopeInPrivateChats(BadRequest)
```

`error_code` 400 with a description containing “can't use specified scope in private chats”: Telegram sends “Bad Request: can't use specified scope in private chats” (the error catalogue).

Hint: A BotCommandScopeChatAdministrators or BotCommandScopeChatMember scope of set_my_commands, delete_my_commands or get_my_commands names a private chat, which has no administrators or members to pick: use BotCommandScopeChat for a private chat, or pass a group or supergroup.

What to do: A BotCommandScopeChatAdministrators or BotCommandScopeChatMember scope of set_my_commands, delete_my_commands or get_my_commands names a private chat, which has no administrators or members to pick: use BotCommandScopeChat for a private chat, or pass a group or supergroup.

### `CantUseStory` { #CantUseStory }

Error (tgforge.errors).

```python
class CantUseStory(BadRequest)
```

`error_code` 400 with a description containing “can't use the story”: Telegram sends “Bad Request: can't use the story” (the error catalogue).

Hint: tdlib refused the identifier of a story that is not sent yet where only a sent story's is allowed (reactions to stories, story albums), which only user accounts use; the Bot API's story methods don't reach this check, so no Bot API method is known to cause it.

What to do: tdlib refused the identifier of a story that is not sent yet where only a sent story's is allowed (reactions to stories, story albums), which only user accounts use; the Bot API's story methods don't reach this check, so no Bot API method is known to cause it.

### `CantUseWebFile` { #CantUseWebFile }

Error (tgforge.errors).

```python
class CantUseWebFile(BadRequest)
```

`error_code` 400 with a description containing “can't use a web file”: Telegram sends “Bad Request: can't use a web file” (the error catalogue).

Hint: A media file of a business message (a send or edit method with business_connection_id) is one Telegram keeps only as a link to a file on the web, which business messages can't send: send the file as a new upload instead.

What to do: A media file of a business message (a send or edit method with business_connection_id) is one Telegram keeps only as a link to a file on the web, which business messages can't send: send the file as a new upload instead.

### `CantUseWebFileAsAudio` { #CantUseWebFileAsAudio }

Error (tgforge.errors).

```python
class CantUseWebFileAsAudio(BadRequest)
```

`error_code` 400 with a description containing “can't use web file as an audio”: Telegram sends “Bad Request: can't use web file as an audio” (the error catalogue).

Hint: Only uploading music for a story or a user's saved music gives this (a URL as the audio); the Bot API server never sends story music, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: Only uploading music for a story or a user's saved music gives this (a URL as the audio); the Bot API server never sends story music, so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUseWebFileToCreateSticker` { #CantUseWebFileToCreateSticker }

Error (tgforge.errors).

```python
class CantUseWebFileToCreateSticker(BadRequest)
```

`error_code` 400 with a description containing “can't use web file to create a sticker”: Telegram sends “Bad Request: can't use web file to create a sticker” (the error catalogue).

Hint: The file_id given for a sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) is of a web file, one Telegram keeps only as a link to another site: upload the file as an InputFile, or pass the file_id of a document stored on Telegram's servers.

What to do: The file_id given for a sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) is of a web file, one Telegram keeps only as a link to another site: upload the file as an InputFile, or pass the file_id of a document stored on Telegram's servers.

### `CantUseWebPhotoAsPreview` { #CantUseWebPhotoAsPreview }

Error (tgforge.errors).

```python
class CantUseWebPhotoAsPreview(BadRequest)
```

`error_code` 400 with a description containing “can't use web photo as a preview”: Telegram sends “Bad Request: can't use web photo as a preview” (the error catalogue).

Hint: tdlib refused a media preview of a bot that is a file on the web; media previews are added only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

What to do: tdlib refused a media preview of a bot that is a file on the web; media previews are added only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

### `CantUseWebPhotoAsProfilePhoto` { #CantUseWebPhotoAsProfilePhoto }

Error (tgforge.errors).

```python
class CantUseWebPhotoAsProfilePhoto(BadRequest)
```

`error_code` 400 with a description containing “can't use web photo as profile photo”: Telegram sends “Bad Request: can't use web photo as profile photo” (the error catalogue).

Hint: tdlib got a web file as a new chat or profile photo; the Bot API server takes only a new upload there (a URL or file_id gets "Photo must be uploaded as an InputFile" from set_chat_photo and "Photo must be uploaded as a file" from set_my_profile_photo and set_business_account_profile_photo first), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a web file as a new chat or profile photo; the Bot API server takes only a new upload there (a URL or file_id gets "Photo must be uploaded as an InputFile" from set_chat_photo and "Photo must be uploaded as a file" from set_my_profile_photo and set_business_account_profile_photo first), so a bot sees this only from a modified Bot API server; ask its operator.

### `CantUseWebPhotoAsStory` { #CantUseWebPhotoAsStory }

Error (tgforge.errors).

```python
class CantUseWebPhotoAsStory(BadRequest)
```

`error_code` 400 with a description containing “can't use web photo as a story”: Telegram sends “Bad Request: can't use web photo as a story” (the error catalogue).

Hint: tdlib got a story photo or video that is a file on the web; the Bot API server takes the content of post_story and edit_story only as a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a story photo or video that is a file on the web; the Bot API server takes the content of post_story and edit_story only as a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

### `CaptionIsTooLong` { #CaptionIsTooLong }

Error (tgforge.errors).

```python
class CaptionIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “message caption is too long”.

Hint: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

What to do: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

### `CertificateSizeIsTooBig` { #CertificateSizeIsTooBig }

Error (tgforge.errors).

```python
class CertificateSizeIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “certificate size is too big”: Telegram sends “Bad Request: certificate size is too big (… bytes)” (the error catalogue).

Hint: The certificate uploaded to set_webhook is larger than 3 MB (3145728 bytes), the limit of the Bot API server: upload only the public key certificate (a PEM file of a few KB), or leave certificate out when the webhook's certificate is signed by a trusted authority.

What to do: The certificate uploaded to set_webhook is larger than 3 MB (3145728 bytes), the limit of the Bot API server: upload only the public key certificate (a PEM file of a few KB), or leave certificate out when the webhook's certificate is signed by a trusted authority.

### `ChannelDirectMessagesTopicMustBeSpecified` { #ChannelDirectMessagesTopicMustBeSpecified }

Error (tgforge.errors).

```python
class ChannelDirectMessagesTopicMustBeSpecified(BadRequest)
```

`error_code` 400 with a description containing “channel direct messages topic must be specified”: Telegram sends “Bad Request: channel direct messages topic must be specified” (the error catalogue).

Hint: A message to a channel's direct messages chat needs direct_messages_topic_id, the topic (user) it goes to: take it from Message.direct_messages_topic.topic_id of that user's message.

What to do: A message to a channel's direct messages chat needs direct_messages_topic_id, the topic (user) it goes to: take it from Message.direct_messages_topic.topic_id of that user's message.

### `ChannelInvalid` { #ChannelInvalid }

Error (tgforge.errors).

```python
class ChannelInvalid(BadRequest)
```

`error_code` 400 with a description containing “channel_invalid”: Telegram sends “Bad Request: CHANNEL_INVALID” (the error catalogue).

Hint: Telegram's servers did not accept the channel or supergroup of the request (CHANNEL_INVALID): the bot does not know it or it no longer exists; use a chat_id from an update of that chat.

What to do: Telegram's servers did not accept the channel or supergroup of the request (CHANNEL_INVALID): the bot does not know it or it no longer exists; use a chat_id from an update of that chat.

### `ChannelMonoforumUnsupported` { #ChannelMonoforumUnsupported }

Error (tgforge.errors).

```python
class ChannelMonoforumUnsupported(BadRequest)
```

`error_code` 400 with a description containing “channel_monoforum_unsupported”: Telegram sends “Bad Request: CHANNEL_MONOFORUM_UNSUPPORTED” (the error catalogue).

Hint: Telegram's servers refused the request for a channel direct messages chat, which does not support it (CHANNEL_MONOFORUM_UNSUPPORTED): such a chat can't be used for this call.

What to do: Telegram's servers refused the request for a channel direct messages chat, which does not support it (CHANNEL_MONOFORUM_UNSUPPORTED): such a chat can't be used for this call.

### `ChannelPostCantHaveUserAsSender` { #ChannelPostCantHaveUserAsSender }

Error (tgforge.errors).

```python
class ChannelPostCantHaveUserAsSender(BadRequest)
```

`error_code` 400 with a description containing “channel post can't have user as a sender”: Telegram sends “Bad Request: channel post can't have user as a sender” (the error catalogue).

Hint: tdlib got a local channel post with a user as its sender; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a local channel post with a user as its sender; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

### `ChannelPrivate` { #ChannelPrivate }

Error (tgforge.errors).

```python
class ChannelPrivate(BadRequest)
```

`error_code` 400 with a description containing “channel_private”: Telegram sends “Bad Request: CHANNEL_PRIVATE” (the error catalogue).

Hint: Telegram's servers say the channel or supergroup is private and the bot is not in it (CHANNEL_PRIVATE): it was never added, or was removed or banned; have the bot added back before calling methods for that chat.

What to do: Telegram's servers say the channel or supergroup is private and the bot is not in it (CHANNEL_PRIVATE): it was never added, or was removed or banned; have the bot added back before calling methods for that chat.

### `ChannelPublicGroupNa` { #ChannelPublicGroupNa }

Error (tgforge.errors).

```python
class ChannelPublicGroupNa(BadRequest)
```

`error_code` 400 with a description containing “channel_public_group_na”: Telegram sends “Bad Request: CHANNEL_PUBLIC_GROUP_NA” (the error catalogue).

Hint: Telegram's servers say this channel or supergroup is not available (CHANNEL_PUBLIC_GROUP_NA): the bot can't use it, so stop calling methods for that chat.

What to do: Telegram's servers say this channel or supergroup is not available (CHANNEL_PUBLIC_GROUP_NA): the bot can't use it, so stop calling methods for that chat.

### `ChatActionsCantBeSentToChannelDirectMessagesChats` { #ChatActionsCantBeSentToChannelDirectMessagesChats }

Error (tgforge.errors).

```python
class ChatActionsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

`error_code` 400 with a description containing “chat actions can't be sent to channel direct messages chats”: Telegram sends “Bad Request: chat actions can't be sent to channel direct messages chats” (the error catalogue).

Hint: send_chat_action got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which takes no chat actions: skip the call for such a chat.

What to do: send_chat_action got the chat_id of a channel's direct messages chat (Chat.is_direct_messages), which takes no chat actions: skip the call for such a chat.

### `ChatAdminRequired` { #ChatAdminRequired }

Error (tgforge.errors).

```python
class ChatAdminRequired(BadRequest)
```

`error_code` 400 with a description containing “chat_admin_required”.

Hint: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

What to do: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

### `ChatAdministratorRightsMustBeObject` { #ChatAdministratorRightsMustBeObject }

Error (tgforge.errors).

```python
class ChatAdministratorRightsMustBeObject(CantParseChatAdministratorRights)
```

`error_code` 400 with a description containing “can't parse chatadministratorrights: …chatadministratorrights must be an object”, the text of [`CantParseChatAdministratorRights`](#CantParseChatAdministratorRights) around “Bad Request: chatAdministratorRights must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: rights of set_my_default_administrator_rights is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a ChatAdministratorRights as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a ChatAdministratorRights. A user_administrator_rights or bot_administrator_rights of a KeyboardButtonRequestChat that is no object (null too) gets the same text inside the button's, which raises CantParseReplyKeyboardButton or CantParsePreparedKeyboardButton.

What to do: rights of set_my_default_administrator_rights is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a ChatAdministratorRights as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a ChatAdministratorRights. A user_administrator_rights or bot_administrator_rights of a KeyboardButtonRequestChat that is no object (null too) gets the same text inside the button's, which raises CantParseReplyKeyboardButton or CantParsePreparedKeyboardButton.

### `ChatCantBeJoinedExplicitlySendMessageInstead` { #ChatCantBeJoinedExplicitlySendMessageInstead }

Error (tgforge.errors).

```python
class ChatCantBeJoinedExplicitlySendMessageInstead(BadRequest)
```

`error_code` 400 with a description containing “the chat can't be joined explicitly; send a message instead”: Telegram sends “Bad Request: the chat can't be joined explicitly; send a message instead” (the error catalogue).

Hint: tdlib was asked to join a chat that is entered only by sending a message to it; only user accounts join chats (tdlib refuses a bot's join first, and a bot is added by an administrator), so no Bot API method is known to cause it.

What to do: tdlib was asked to join a chat that is entered only by sending a message to it; only user accounts join chats (tdlib refuses a bot's join first, and a bot is added by an administrator), so no Bot API method is known to cause it.

### `ChatCantHaveJoinRequests` { #ChatCantHaveJoinRequests }

Error (tgforge.errors).

```python
class ChatCantHaveJoinRequests(BadRequest)
```

`error_code` 400 with a description containing “the chat can't have join requests”: Telegram sends “Bad Request: the chat can't have join requests” (the error catalogue).

Hint: approve_chat_join_request or decline_chat_join_request got the chat_id of a chat that has no join requests, such as a private chat: pass ChatJoinRequest.chat.id from the chat_join_request update.

What to do: approve_chat_join_request or decline_chat_join_request got the chat_id of a chat that has no join requests, such as a private chat: pass ChatJoinRequest.chat.id from the chat_join_request update.

### `ChatCantHaveWelcomeMessages` { #ChatCantHaveWelcomeMessages }

Error (tgforge.errors).

```python
class ChatCantHaveWelcomeMessages(BadRequest)
```

`error_code` 400 with a description containing “chat can't have welcome messages”: Telegram sends “Bad Request: chat can't have welcome messages” (the error catalogue).

Hint: This chat can't have welcome messages (its type doesn't allow them), so a bot can't manage or send them there, whatever its can_send_welcome_messages right: leave welcome messages out for this chat.

What to do: This chat can't have welcome messages (its type doesn't allow them), so a bot can't manage or send them there, whatever its can_send_welcome_messages right: leave welcome messages out for this chat.

### `ChatDescriptionIsNotModified` { #ChatDescriptionIsNotModified }

Error (tgforge.errors).

```python
class ChatDescriptionIsNotModified(BadRequest)
```

`error_code` 400 with a description containing “chat description is not modified”: Telegram sends “Bad Request: chat description is not modified” (the error catalogue).

Hint: set_chat_description got the description the chat already has (CHAT_ABOUT_NOT_MODIFIED): skip a call that would change nothing, or ignore this error.

What to do: set_chat_description got the description the chat already has (CHAT_ABOUT_NOT_MODIFIED): skip a call that would change nothing, or ignore this error.

### `ChatDoesntHaveThreads` { #ChatDoesntHaveThreads }

Error (tgforge.errors).

```python
class ChatDoesntHaveThreads(BadRequest)
```

`error_code` 400 with a description containing “chat doesn't have threads”: Telegram sends “Bad Request: chat doesn't have threads” (the error catalogue).

Hint: tdlib got a message thread for a chat that has no threads; the Bot API server picks the kind of topic of message_thread_id from the chat itself and checks it first (MessageThreadNotFound), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a message thread for a chat that has no threads; the Bot API server picks the kind of topic of message_thread_id from the chat itself and checks it first (MessageThreadNotFound), so a bot sees this only from a modified Bot API server; ask its operator.

### `ChatDoesntHaveTopics` { #ChatDoesntHaveTopics }

Error (tgforge.errors).

```python
class ChatDoesntHaveTopics(BadRequest)
```

`error_code` 400 with a description containing “chat doesn't have topics”: Telegram sends “Bad Request: chat doesn't have topics” (the error catalogue).

Hint: unpin_all_forum_topic_messages or unpin_all_general_forum_topic_messages got a basic group, a channel or a supergroup without topics (Chat.is_forum not set): use unpin_all_chat_messages for such a chat.

What to do: unpin_all_forum_topic_messages or unpin_all_general_forum_topic_messages got a basic group, a channel or a supergroup without topics (Chat.is_forum not set): use unpin_all_chat_messages for such a chat.

### `ChatForwardsRestricted` { #ChatForwardsRestricted }

Error (tgforge.errors).

```python
class ChatForwardsRestricted(BadRequest)
```

`error_code` 400 with a description containing “chat_forwards_restricted”: Telegram sends “Bad Request: CHAT_FORWARDS_RESTRICTED” (the error catalogue).

Hint: Telegram's servers refused the request as the source chat protects its content (CHAT_FORWARDS_RESTRICTED): its messages can't be forwarded or copied, so send the content as a new message instead.

What to do: Telegram's servers refused the request as the source chat protects its content (CHAT_FORWARDS_RESTRICTED): its messages can't be forwarded or copied, so send the content as a new message instead.

### `ChatGuestSendForbidden` { #ChatGuestSendForbidden }

Error (tgforge.errors).

```python
class ChatGuestSendForbidden(BadRequest)
```

`error_code` 400 with a description containing “chat_guest_send_forbidden”: Telegram sends “Bad Request: CHAT_GUEST_SEND_FORBIDDEN” (the error catalogue).

Hint: Telegram's servers refused the message as the sender is not a member of this group (CHAT_GUEST_SEND_FORBIDDEN), where only members may write (ChatFullInfo.join_to_send_messages): add the bot to the group first.

What to do: Telegram's servers refused the message as the sender is not a member of this group (CHAT_GUEST_SEND_FORBIDDEN), where only members may write (ChatFullInfo.join_to_send_messages): add the bot to the group first.

### `ChatHistoryCantBeDeleted` { #ChatHistoryCantBeDeleted }

Error (tgforge.errors).

```python
class ChatHistoryCantBeDeleted(BadRequest)
```

`error_code` 400 with a description containing “chat history can't be deleted”: Telegram sends “Bad Request: chat history can't be deleted” (the error catalogue).

Hint: tdlib was asked to delete the history of a chat whose history can't be deleted; only user accounts delete a chat's history (tdlib refuses a bot's request for it first; delete_messages deletes the messages given), so the Bot API never returns it.

What to do: tdlib was asked to delete the history of a chat whose history can't be deleted; only user accounts delete a chat's history (tdlib refuses a bot's request for it first; delete_messages deletes the messages given), so the Bot API never returns it.

### `ChatIdIsEmpty` { #ChatIdIsEmpty }

Error (tgforge.errors).

```python
class ChatIdIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “chat_id is empty”: Telegram sends “Bad Request: chat_id is empty” (the error catalogue).

Hint: The request had no chat_id, or an empty one: pass the chat's id as an int, or "@username" for a public channel or supergroup.

What to do: The request had no chat_id, or an empty one: pass the chat's id as an int, or "@username" for a public channel or supergroup.

### `ChatIdentifierIsEmpty` { #ChatIdentifierIsEmpty }

Error (tgforge.errors).

```python
class ChatIdentifierIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “chat identifier is empty”: Telegram sends “Bad Request: chat identifier is empty” (the error catalogue).

Hint: chat_id is missing or an empty str while business_connection_id is set (a method sent on behalf of a business account: a send or edit_message\_… method, stop_poll, pin_chat_message, unpin_chat_message, send_chat_action, read_business_message), or new_owner_chat_id of transfer_gift is missing or empty: pass the chat's int id, such as the chat.id of the business message.

What to do: chat_id is missing or an empty str while business_connection_id is set (a method sent on behalf of a business account: a send or edit_message\_… method, stop_poll, pin_chat_message, unpin_chat_message, send_chat_action, read_business_message), or new_owner_chat_id of transfer_gift is missing or empty: pass the chat's int id, such as the chat.id of the business message.

### `ChatIdentifierMustBeValidInteger` { #ChatIdentifierMustBeValidInteger }

Error (tgforge.errors).

```python
class ChatIdentifierMustBeValidInteger(BadRequest)
```

`error_code` 400 with a description containing “chat identifier must be a valid integer”: Telegram sends “Bad Request: chat identifier must be a valid Integer” (the error catalogue).

Hint: chat_id is no integer while business_connection_id is set: a method sent on behalf of a business account (a send or edit_message\_… method, stop_poll, pin_chat_message, unpin_chat_message, send_chat_action, read_business_message) and new_owner_chat_id of transfer_gift take the chat's numeric id only, never a @username. Pass the int id of the chat, such as the chat.id of the business message.

What to do: chat_id is no integer while business_connection_id is set: a method sent on behalf of a business account (a send or edit_message\_… method, stop_poll, pin_chat_message, unpin_chat_message, send_chat_action, read_business_message) and new_owner_chat_id of transfer_gift take the chat's numeric id only, never a @username. Pass the int id of the chat, such as the chat.id of the business message.

### `ChatInfoNotFound` { #ChatInfoNotFound }

Error (tgforge.errors).

```python
class ChatInfoNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat info not found”: Telegram sends “Bad Request: chat info not found” (the error catalogue).

Hint: tdlib had no record of the basic group the request names: take the chat_id from an update of that group; if it became a supergroup, switch to the supergroup's chat_id, which ChatMigrated carries.

What to do: tdlib had no record of the basic group the request names: take the chat_id from an update of that group; if it became a supergroup, switch to the supergroup's chat_id, which ChatMigrated carries.

### `ChatIsDeactivated` { #ChatIsDeactivated }

Error (tgforge.errors).

```python
class ChatIsDeactivated(BadRequest)
```

`error_code` 400 with a description containing “chat is deactivated”: Telegram sends “Bad Request: chat is deactivated” (the error catalogue).

Hint: tdlib found the basic group deactivated, as a group becomes when upgraded to a supergroup or deleted; the Bot API server answers such a group itself first (ChatMigrated, GroupChatWasDeleted), so a bot sees this only right after the upgrade or deletion, or from a modified Bot API server: after an upgrade use the supergroup's chat_id (migrate_to_chat_id), after a deletion drop the chat_id.

What to do: tdlib found the basic group deactivated, as a group becomes when upgraded to a supergroup or deleted; the Bot API server answers such a group itself first (ChatMigrated, GroupChatWasDeleted), so a bot sees this only right after the upgrade or deletion, or from a modified Bot API server: after an upgrade use the supergroup's chat_id (migrate_to_chat_id), after a deletion drop the chat_id.

### `ChatIsNotAForum` { #ChatIsNotAForum }

Error (tgforge.errors).

```python
class ChatIsNotAForum(BadRequest)
```

`error_code` 400 with a description containing “chat is not a forum”: Telegram sends “Bad Request: chat is not a forum” (the error catalogue).

Hint: tdlib got a forum topic for a chat without topics; the Bot API server picks the kind of topic from the chat itself (a forum topic only in a forum) and answers a wrong message_thread_id with MessageThreadNotFound, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a forum topic for a chat without topics; the Bot API server picks the kind of topic from the chat itself (a forum topic only in a forum) and answers a wrong message_thread_id with MessageThreadNotFound, so a bot sees this only from a modified Bot API server; ask its operator.

### `ChatIsNotAccessible` { #ChatIsNotAccessible }

Error (tgforge.errors).

```python
class ChatIsNotAccessible(BadRequest)
```

`error_code` 400 with a description containing “chat is not accessible”: Telegram sends “Bad Request: chat is not accessible” (the error catalogue).

Hint: tdlib can't read or change this chat's messages, as the bot has no access to the chat (not a member, removed, or a private chat): have the bot added to it, or drop the chat_id.

What to do: tdlib can't read or change this chat's messages, as the bot has no access to the chat (not a member, removed, or a private chat): have the bot added to it, or drop the chat_id.

### `ChatIsNotAdministeredChannelDirectMessagesChat` { #ChatIsNotAdministeredChannelDirectMessagesChat }

Error (tgforge.errors).

```python
class ChatIsNotAdministeredChannelDirectMessagesChat(BadRequest)
```

`error_code` 400 with a description containing “chat is not an administered channel direct messages chat”: Telegram sends “Bad Request: chat is not an administered channel direct messages chat” (the error catalogue).

Hint: direct_messages_topic_id was given for a channel's direct messages chat the bot does not manage: only an administrator of the parent channel sends to its topics; make the bot one, or send without the topic.

What to do: direct_messages_topic_id was given for a channel's direct messages chat the bot does not manage: only an administrator of the parent channel sends to its topics; make the bot one, or send without the topic.

### `ChatIsNotInChatList` { #ChatIsNotInChatList }

Error (tgforge.errors).

```python
class ChatIsNotInChatList(BadRequest)
```

`error_code` 400 with a description containing “chat is not in the chat list”: Telegram sends “Bad Request: chat is not in the chat list” (the error catalogue).

Hint: tdlib got a chat for a chat list (main, archive or a folder) that does not hold it; chat lists belong to user accounts and tdlib refuses their requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a chat for a chat list (main, archive or a folder) that does not hold it; chat lists belong to user accounts and tdlib refuses their requests to bots first, so no Bot API method is known to cause it.

### `ChatIsNotSavedMessagesChat` { #ChatIsNotSavedMessagesChat }

Error (tgforge.errors).

```python
class ChatIsNotSavedMessagesChat(BadRequest)
```

`error_code` 400 with a description containing “chat is not the saved messages chat”: Telegram sends “Bad Request: chat is not the Saved Messages chat” (the error catalogue).

Hint: tdlib got a Saved Messages topic for another chat; bots have no Saved Messages and the Bot API server never passes such a topic, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a Saved Messages topic for another chat; bots have no Saved Messages and the Bot API server never passes such a topic, so a bot sees this only from a modified Bot API server; ask its operator.

### `ChatIsNotSupergroupForum` { #ChatIsNotSupergroupForum }

Error (tgforge.errors).

```python
class ChatIsNotSupergroupForum(BadRequest)
```

`error_code` 400 with a description containing “the chat is not a supergroup forum”: Telegram sends “Bad Request: the chat is not a supergroup forum” (the error catalogue).

Hint: close_forum_topic, reopen_forum_topic, close_general_forum_topic, reopen_general_forum_topic, hide_general_forum_topic or unhide_general_forum_topic got a private chat with the bot's topics on: those methods work only in forum supergroups (Chat.is_forum set); leave private chats out of them.

What to do: close_forum_topic, reopen_forum_topic, close_general_forum_topic, reopen_general_forum_topic, hide_general_forum_topic or unhide_general_forum_topic got a private chat with the bot's topics on: those methods work only in forum supergroups (Chat.is_forum set); leave private chats out of them.

### `ChatListNotFound` { #ChatListNotFound }

Error (tgforge.errors).

```python
class ChatListNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat list not found”: Telegram sends “Bad Request: chat list not found” (the error catalogue).

Hint: tdlib got a chat list (main, archive or a folder) it does not have; chat lists belong to user accounts and tdlib refuses their requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a chat list (main, archive or a folder) it does not have; chat lists belong to user accounts and tdlib refuses their requests to bots first, so no Bot API method is known to cause it.

### `ChatMemberStatusCantBeChangedInPrivateChats` { #ChatMemberStatusCantBeChangedInPrivateChats }

Error (tgforge.errors).

```python
class ChatMemberStatusCantBeChangedInPrivateChats(BadRequest)
```

`error_code` 400 with a description containing “chat member status can't be changed in private chats”: Telegram sends “Bad Request: chat member status can't be changed in private chats” (the error catalogue).

Hint: leave_chat or unban_chat_sender_chat got a private chat's chat_id: a bot can't leave a private chat, and a private chat has no sender chats to ban or unban; call these methods for groups, supergroups and channels only (unban_chat_sender_chat for supergroups and channels).

What to do: leave_chat or unban_chat_sender_chat got a private chat's chat_id: a bot can't leave a private chat, and a private chat has no sender chats to ban or unban; call these methods for groups, supergroups and channels only (unban_chat_sender_chat for supergroups and channels).

### `ChatMemberTagCantBeChangedInPrivateChats` { #ChatMemberTagCantBeChangedInPrivateChats }

Error (tgforge.errors).

```python
class ChatMemberTagCantBeChangedInPrivateChats(BadRequest)
```

`error_code` 400 with a description containing “chat member tag can't be changed in private chats”: Telegram sends “Bad Request: chat member tag can't be changed in private chats” (the error catalogue).

Hint: tdlib was asked to set a member tag in a private chat; set_chat_member_tag works in groups and supergroups, and the Bot API server answers a private chat itself first, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to set a member tag in a private chat; set_chat_member_tag works in groups and supergroups, and the Bot API server answers a private chat itself first, so a bot sees this only from a modified Bot API server; ask its operator.

### `ChatMigrated` { #ChatMigrated }

Error (tgforge.errors).

```python
class ChatMigrated(BadRequest)
```

`error_code` 400 with a description containing “group chat was upgraded to a supergroup chat”.

Hint: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

What to do: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

### `ChatMustBePrivateChat` { #ChatMustBePrivateChat }

Error (tgforge.errors).

```python
class ChatMustBePrivateChat(BadRequest)
```

`error_code` 400 with a description containing “chat must be a private chat”: Telegram sends “Bad Request: chat must be a private chat” (the error catalogue).

Hint: A method called with business_connection_id got a chat_id that is not a private chat's (a group, supergroup or channel id, or 0): a business account's messages are sent, edited, pinned and read only in its private chats, so pass the chat.id of the business message (a positive int).

What to do: A method called with business_connection_id got a chat_id that is not a private chat's (a group, supergroup or channel id, or 0): a business account's messages are sent, edited, pinned and read only in its private chats, so pass the chat.id of the business message (a positive int).

### `ChatNotFound` { #ChatNotFound }

Error (tgforge.errors).

```python
class ChatNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat not found”.

Hint: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

What to do: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

### `ChatNotModified` { #ChatNotModified }

Error (tgforge.errors).

```python
class ChatNotModified(BadRequest)
```

`error_code` 400 with a description containing “chat_not_modified”: Telegram sends “Bad Request: CHAT_NOT_MODIFIED” (the error catalogue).

Hint: The chat already has what the request sets (CHAT_NOT_MODIFIED), as when set_chat_permissions gets the permissions the chat has: skip a call that would change nothing, or ignore this error.

What to do: The chat already has what the request sets (CHAT_NOT_MODIFIED), as when set_chat_permissions gets the permissions the chat has: skip a call that would change nothing, or ignore this error.

### `ChatStickerSetCanBeSetOnlyForSupergroups` { #ChatStickerSetCanBeSetOnlyForSupergroups }

Error (tgforge.errors).

```python
class ChatStickerSetCanBeSetOnlyForSupergroups(BadRequest)
```

`error_code` 400 with a description containing “chat sticker set can be set only for supergroups”: Telegram sends “Bad Request: chat sticker set can be set only for supergroups” (the error catalogue).

Hint: tdlib got a channel for a group sticker set; the Bot API server answers set_chat_sticker_set and delete_chat_sticker_set itself for any chat but a supergroup ("method is available only in supergroups"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a channel for a group sticker set; the Bot API server answers set_chat_sticker_set and delete_chat_sticker_set itself for any chat but a supergroup ("method is available only in supergroups"), so a bot sees this only from a modified Bot API server; ask its operator.

### `ChatToCopyMessageFromNotFound` { #ChatToCopyMessageFromNotFound }

Error (tgforge.errors).

```python
class ChatToCopyMessageFromNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat to copy message from not found”: Telegram sends “Bad Request: chat to copy message from not found” (the error catalogue).

Hint: tdlib did not know the from_chat_id of a copy_message sent as an ephemeral message (ephemeral_message_parameters with receiver_user_id, only through bot.call()), which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: copy only from chats the bot is still in.

What to do: tdlib did not know the from_chat_id of a copy_message sent as an ephemeral message (ephemeral_message_parameters with receiver_user_id, only through bot.call()), which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: copy only from chats the bot is still in.

### `ChatToForwardMessagesFromNotFound` { #ChatToForwardMessagesFromNotFound }

Error (tgforge.errors).

```python
class ChatToForwardMessagesFromNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat to forward messages from not found”: Telegram sends “Bad Request: chat to forward messages from not found” (the error catalogue).

Hint: tdlib did not know the from_chat_id of forward_message, forward_messages, copy_message or copy_messages, which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: forward or copy only from chats the bot is still in.

What to do: tdlib did not know the from_chat_id of forward_message, forward_messages, copy_message or copy_messages, which the Bot API server checks first (answering with its own chat-not-found or Forbidden error), so this is not expected; it comes only when the chat changed between the two checks, e.g. the bot was removed meanwhile: forward or copy only from chats the bot is still in.

### `ChatToForwardMessagesToNotFound` { #ChatToForwardMessagesToNotFound }

Error (tgforge.errors).

```python
class ChatToForwardMessagesToNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat to forward messages to not found”: Telegram sends “Bad Request: chat to forward messages to not found” (the error catalogue).

Hint: The chat_id to forward or copy the messages to names a chat tdlib does not know: use the id of a chat the bot is in, or of a user who started it, as an update gave it.

What to do: The chat_id to forward or copy the messages to names a chat tdlib does not know: use the id of a chat the bot is in, or of a user who started it, as an update gave it.

### `ChatsCanBeRequestedInPrivateChatsOnly` { #ChatsCanBeRequestedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class ChatsCanBeRequestedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “chats can be requested in private chats only”: Telegram sends “Bad Request: chats can be requested in private chats only” (the error catalogue).

Hint: A reply keyboard button with request_chat was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_chat out.

What to do: A reply keyboard button with request_chat was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_chat out.

### `ChatsCantBeMembersOfBasicGroups` { #ChatsCantBeMembersOfBasicGroups }

Error (tgforge.errors).

```python
class ChatsCantBeMembersOfBasicGroups(BadRequest)
```

`error_code` 400 with a description containing “chats can't be members of basic groups”: Telegram sends “Bad Request: chats can't be members of basic groups” (the error catalogue).

Hint: tdlib was asked to give a chat (a channel) a member status in a basic group; unban_chat_sender_chat asks for one tdlib accepts there and ban_chat_sender_chat gets its own error, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to give a chat (a channel) a member status in a basic group; unban_chat_sender_chat asks for one tdlib accepts there and ban_chat_sender_chat gets its own error, so a bot sees this only from a modified Bot API server; ask its operator.

### `ChecklistMustBeNonEmpty` { #ChecklistMustBeNonEmpty }

Error (tgforge.errors).

```python
class ChecklistMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “checklist must be non-empty”: Telegram sends “Bad Request: checklist must be non-empty” (the error catalogue).

Hint: tdlib got no checklist; send_checklist and edit_message_checklist always build one (a missing or non-object checklist is refused by the Bot API server first), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got no checklist; send_checklist and edit_message_checklist always build one (a missing or non-object checklist is refused by the Bot API server first), so a bot sees this only from a modified Bot API server; ask its operator.

### `ChecklistMustHaveAtLeast1Task` { #ChecklistMustHaveAtLeast1Task }

Error (tgforge.errors).

```python
class ChecklistMustHaveAtLeast1Task(BadRequest)
```

`error_code` 400 with a description containing “checklist must have at least 1 task”: Telegram sends “Bad Request: checklist must have at least 1 task” (the error catalogue).

Hint: InputChecklist.tasks is empty: a checklist needs 1-30 tasks, each an InputChecklistTask with its own positive id.

What to do: InputChecklist.tasks is empty: a checklist needs 1-30 tasks, each an InputChecklistTask with its own positive id.

### `ChecklistMustHaveAtMost` { #ChecklistMustHaveAtMost }

Error (tgforge.errors).

```python
class ChecklistMustHaveAtMost(BadRequest)
```

`error_code` 400 with a description containing “checklist must have at most”: Telegram sends “Bad Request: checklist must have at most … tasks” (the error catalogue).

Hint: InputChecklist.tasks holds more tasks than the number in the message (the Bot API documents 1-30): split them into several checklists.

What to do: InputChecklist.tasks holds more tasks than the number in the message (the Bot API documents 1-30): split them into several checklists.

### `ChecklistTaskIdentifierMustBePositive` { #ChecklistTaskIdentifierMustBePositive }

Error (tgforge.errors).

```python
class ChecklistTaskIdentifierMustBePositive(BadRequest)
```

`error_code` 400 with a description containing “checklist task identifier must be positive”: Telegram sends “Bad Request: checklist task identifier must be positive” (the error catalogue).

Hint: An InputChecklistTask.id is 0 or negative: number the tasks from 1, each id unique among the tasks of the checklist.

What to do: An InputChecklistTask.id is 0 or negative: number the tasks from 1, each id unique among the tasks of the checklist.

### `ChecklistTaskMustBeNonEmpty` { #ChecklistTaskMustBeNonEmpty }

Error (tgforge.errors).

```python
class ChecklistTaskMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “checklist task must be non-empty”: Telegram sends “Bad Request: checklist task must be non-empty” (the error catalogue).

Hint: tdlib got a null checklist task; the Bot API server builds every item of InputChecklist.tasks (a None item is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a null checklist task; the Bot API server builds every item of InputChecklist.tasks (a None item is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

### `ChecklistTaskTextLengthMustNotExceed` { #ChecklistTaskTextLengthMustNotExceed }

Error (tgforge.errors).

```python
class ChecklistTaskTextLengthMustNotExceed(BadRequest)
```

`error_code` 400 with a description containing “checklist task text length must not exceed”: Telegram sends “Bad Request: checklist task text length must not exceed …” (the error catalogue).

Hint: The text of an InputChecklistTask is longer than the limit in the message (1-100 characters after entities parsing): shorten it, or split the task in two.

What to do: The text of an InputChecklistTask is longer than the limit in the message (1-100 characters after entities parsing): shorten it, or split the task in two.

### `ChecklistTitleLengthMustNotExceed` { #ChecklistTitleLengthMustNotExceed }

Error (tgforge.errors).

```python
class ChecklistTitleLengthMustNotExceed(BadRequest)
```

`error_code` 400 with a description containing “checklist title length must not exceed”: Telegram sends “Bad Request: checklist title length must not exceed …” (the error catalogue).

Hint: InputChecklist.title is longer than the limit in the message (1-255 characters after entities parsing): shorten the title and move the details into the tasks.

What to do: InputChecklist.title is longer than the limit in the message (1-255 characters after entities parsing): shorten the title and move the details into the tasks.

### `ChecklistsCantBeSentToChannelChats` { #ChecklistsCantBeSentToChannelChats }

Error (tgforge.errors).

```python
class ChecklistsCantBeSentToChannelChats(BadRequest)
```

`error_code` 400 with a description containing “checklists can't be sent to channel chats”: Telegram sends “Bad Request: checklists can't be sent to channel chats” (the error catalogue).

Hint: A channel takes no checklists: send_checklist (with business_connection_id) got a channel's chat_id, or forward_message(s) or copy_message(s) would put a checklist message there; send the list as text instead.

What to do: A channel takes no checklists: send_checklist (with business_connection_id) got a channel's chat_id, or forward_message(s) or copy_message(s) would put a checklist message there; send the list as text instead.

### `ChecklistsCantBeSentToChannelDirectMessagesChats` { #ChecklistsCantBeSentToChannelDirectMessagesChats }

Error (tgforge.errors).

```python
class ChecklistsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

`error_code` 400 with a description containing “checklists can't be sent to channel direct messages chats”: Telegram sends “Bad Request: checklists can't be sent to channel direct messages chats” (the error catalogue).

Hint: A channel's direct messages chat (Chat.is_direct_messages) takes no checklists: send_checklist got its chat_id, or forward_message(s) or copy_message(s) would put a checklist message there; send the list as text instead.

What to do: A channel's direct messages chat (Chat.is_direct_messages) takes no checklists: send_checklist got its chat_id, or forward_message(s) or copy_message(s) would put a checklist message there; send the list as text instead.

### `CityMustBeEncodedInUtf8` { #CityMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class CityMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “city must be encoded in utf-8”: Telegram sends “Bad Request: city must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks the city of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks the city of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `CommandDescriptionLengthMustNotExceed` { #CommandDescriptionLengthMustNotExceed }

Error (tgforge.errors).

```python
class CommandDescriptionLengthMustNotExceed(BadRequest)
```

`error_code` 400 with a description containing “command description length must not exceed”: Telegram sends “Bad Request: command description length must not exceed …” (the error catalogue).

Hint: The description of a BotCommand of set_my_commands is longer than 256 characters once the whitespace around it is stripped: shorten it.

What to do: The description of a BotCommand of set_my_commands is longer than 256 characters once the whitespace around it is stripped: shorten it.

### `CommandDescriptionMustBeEncodedInUtf8` { #CommandDescriptionMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class CommandDescriptionMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “command description must be encoded in utf-8”: Telegram sends “Bad Request: command description must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the description of a BotCommand arrived as JSON text written outside tgforge: commands of set_my_commands passed as a str, e.g. made with json.dumps, whose description holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass BotCommand objects, or a description of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the description of a BotCommand arrived as JSON text written outside tgforge: commands of set_my_commands passed as a str, e.g. made with json.dumps, whose description holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass BotCommand objects, or a description of plain text.

### `CommandDescriptionMustBeNonEmpty` { #CommandDescriptionMustBeNonEmpty }

Error (tgforge.errors).

```python
class CommandDescriptionMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “command description must be non-empty”: Telegram sends “Bad Request: command description must be non-empty” (the error catalogue).

Hint: A BotCommand of set_my_commands has an empty description, or one of whitespace only: give every command a description of 1-256 characters.

What to do: A BotCommand of set_my_commands has an empty description, or one of whitespace only: give every command a description of 1-256 characters.

### `CommandLengthMustNotExceed` { #CommandLengthMustNotExceed }

Error (tgforge.errors).

```python
class CommandLengthMustNotExceed(BadRequest)
```

`error_code` 400 with a description containing “command length must not exceed”: Telegram sends “Bad Request: command length must not exceed …” (the error catalogue).

Hint: The command of a BotCommand of set_my_commands is longer than 32 characters once the whitespace around it and a leading "/" are stripped: shorten it to 1-32 characters (lowercase English letters, digits and underscores).

What to do: The command of a BotCommand of set_my_commands is longer than 32 characters once the whitespace around it and a leading "/" are stripped: shorten it to 1-32 characters (lowercase English letters, digits and underscores).

### `CommandMustBeEncodedInUtf8` { #CommandMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class CommandMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “command must be encoded in utf-8”: Telegram sends “Bad Request: command must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the command of a BotCommand arrived as JSON text written outside tgforge: commands of set_my_commands passed as a str, e.g. made with json.dumps, whose command holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass BotCommand objects, or a command of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the command of a BotCommand arrived as JSON text written outside tgforge: commands of set_my_commands passed as a str, e.g. made with json.dumps, whose command holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass BotCommand objects, or a command of plain text.

### `CommandMustBeNonEmpty` { #CommandMustBeNonEmpty }

Error (tgforge.errors).

```python
class CommandMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “command must be non-empty”: Telegram sends “Bad Request: command must be non-empty” (the error catalogue).

Hint: The command of a BotCommand of set_my_commands is empty once the whitespace around it and a leading "/" are stripped ("", " " or "/"): give it 1-32 characters (lowercase English letters, digits and underscores), without the "/".

What to do: The command of a BotCommand of set_my_commands is empty once the whitespace around it and a leading "/" are stripped ("", " " or "/"): give it 1-32 characters (lowercase English letters, digits and underscores), without the "/".

### `CommunityNotFound` { #CommunityNotFound }

Error (tgforge.errors).

```python
class CommunityNotFound(BadRequest)
```

`error_code` 400 with a description containing “community not found”: Telegram sends “Bad Request: community not found” (the error catalogue).

Hint: tdlib could not load a community it was asked about; communities are read and managed only by user accounts (tdlib refuses a bot's community requests first), so the Bot API never returns it.

What to do: tdlib could not load a community it was asked about; communities are read and managed only by user accounts (tdlib refuses a bot's community requests first), so the Bot API never returns it.

### `Conflict` { #Conflict }

Error (tgforge.errors).

```python
class Conflict(TelegramError)
```

`error_code` 409: another way of receiving updates is active for this bot.

Hint: Run one bot instance, and use either long polling or a webhook, not both.

What to do: Run one bot instance, and use either long polling or a webhook, not both.

### `ConnectionIedntifierMustBeNonEmpty` { #ConnectionIedntifierMustBeNonEmpty }

Error (tgforge.errors).

```python
class ConnectionIedntifierMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “connection iedntifier must be non-empty”: Telegram sends “Bad Request: connection iedntifier must be non-empty” (the error catalogue).

Hint: tdlib got an empty business connection identifier; the Bot API server answers an empty business_connection_id itself with "business connection not found", so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty business connection identifier; the Bot API server answers an empty business_connection_id itself with "business connection not found", so a bot sees this only from a modified Bot API server; ask its operator.

### `ContactMustBeNonEmpty` { #ContactMustBeNonEmpty }

Error (tgforge.errors).

```python
class ContactMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “contact must be non-empty”: Telegram sends “Bad Request: contact must be non-empty” (the error catalogue).

Hint: tdlib got a contact with no data at all; the Bot API server always builds one from the phone_number and first_name given, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a contact with no data at all; the Bot API server always builds one from the phone_number and first_name given, so a bot sees this only from a modified Bot API server; ask its operator.

### `CorrectOptionIdentifierMustBeOfTypeNumber` { #CorrectOptionIdentifierMustBeOfTypeNumber }

Error (tgforge.errors).

```python
class CorrectOptionIdentifierMustBeOfTypeNumber(BadRequest)
```

`error_code` 400 with a description containing “correct option identifier must be of type number”: Telegram sends “Bad Request: correct option identifier must be of type Number” (the error catalogue).

Hint: An item of correct_option_ids of send_poll (a quiz) is not a JSON number; the Bot API server takes no str here, not even one of digits. tgforge sends a list of int as numbers, so a str or another value was passed (a hand-built list or bot.call()): pass the 0-based int positions of the correct options.

What to do: An item of correct_option_ids of send_poll (a quiz) is not a JSON number; the Bot API server takes no str here, not even one of digits. tgforge sends a list of int as numbers, so a str or another value was passed (a hand-built list or bot.call()): pass the 0-based int positions of the correct options.

### `CorrectQuizOptionListMustBeIncreasing` { #CorrectQuizOptionListMustBeIncreasing }

Error (tgforge.errors).

```python
class CorrectQuizOptionListMustBeIncreasing(BadRequest)
```

`error_code` 400 with a description containing “correct quiz option list must be increasing”: Telegram sends “Bad Request: correct quiz option list must be increasing” (the error catalogue).

Hint: send_poll's correct_option_ids must be strictly increasing 0-based option indexes: pass sorted(set(ids)) instead of an unsorted list or one with repeats.

What to do: send_poll's correct_option_ids must be strictly increasing 0-based option indexes: pass sorted(set(ids)) instead of an unsorted list or one with repeats.

### `CorrectQuizOptionListMustBeNonEmpty` { #CorrectQuizOptionListMustBeNonEmpty }

Error (tgforge.errors).

```python
class CorrectQuizOptionListMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “correct quiz option list must be non-empty”: Telegram sends “Bad Request: correct quiz option list must be non-empty” (the error catalogue).

Hint: A quiz (type="quiz") was sent without correct_option_ids: give the 0-based indexes of its correct options, at least one, or send a regular poll.

What to do: A quiz (type="quiz") was sent without correct_option_ids: give the 0-based indexes of its correct options, at least one, or send a regular poll.

### `CountryCodeMustBeEncodedInUtf8` { #CountryCodeMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class CountryCodeMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “country code must be encoded in utf-8”: Telegram sends “Bad Request: country code must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks country codes only in what a user account sends (order info for a payment, Telegram Passport data); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks country codes only in what a user account sends (order info for a payment, Telegram Passport data); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `CustomEmojiAlternativeTextMustBeEncodedInUtf8` { #CustomEmojiAlternativeTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class CustomEmojiAlternativeTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “custom emoji alternative text must be encoded in utf-8”: Telegram sends “Bad Request: custom emoji alternative text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the alternative_text of a RichTextCustomEmoji arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose alternative_text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an alternative_text of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the alternative_text of a RichTextCustomEmoji arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose alternative_text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an alternative_text of plain text.

### `CustomEmojiIdentifierMustBeOfTypeString` { #CustomEmojiIdentifierMustBeOfTypeString }

Error (tgforge.errors).

```python
class CustomEmojiIdentifierMustBeOfTypeString(BadRequest)
```

`error_code` 400 with a description containing “custom emoji identifier must be of type string”: Telegram sends “Bad Request: custom emoji identifier must be of type String” (the error catalogue).

Hint: An item of custom_emoji_ids of get_custom_emoji_stickers is not a str: the Bot API server takes these ids only as JSON strings, so an id passed as an int gets this error. Pass each id as a str, as received in MessageEntity.custom_emoji_id or Sticker.custom_emoji_id.

What to do: An item of custom_emoji_ids of get_custom_emoji_stickers is not a str: the Bot API server takes these ids only as JSON strings, so an id passed as an int gets this error. Pass each id as a str, as received in MessageEntity.custom_emoji_id or Sticker.custom_emoji_id.

### `CustomEmojiNotFound` { #CustomEmojiNotFound }

Error (tgforge.errors).

```python
class CustomEmojiNotFound(BadRequest)
```

`error_code` 400 with a description containing “custom emoji not found”: Telegram sends “Bad Request: custom emoji not found” (the error catalogue).

Hint: tdlib doesn't know the custom emoji of a chat or profile photo made from a custom emoji sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib doesn't know the custom emoji of a chat or profile photo made from a custom emoji sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

### `CustomTitleChangeForbidden` { #CustomTitleChangeForbidden }

Error (tgforge.errors).

```python
class CustomTitleChangeForbidden(BadRequest)
```

`error_code` 400 with a description containing “custom_title_change_forbidden”: Telegram sends “Bad Request: CUSTOM_TITLE_CHANGE_FORBIDDEN” (the error catalogue).

Hint: Telegram's servers refused the change of the custom title with CUSTOM_TITLE_CHANGE_FORBIDDEN, after the Bot API server's own check of the bot's rights over this administrator (set_chat_administrator_custom_title) had passed.

What to do: Telegram's servers refused the change of the custom title with CUSTOM_TITLE_CHANGE_FORBIDDEN, after the Bot API server's own check of the bot's rights over this administrator (set_chat_administrator_custom_title) had passed.

### `CustomTitleEmojiNotAllowed` { #CustomTitleEmojiNotAllowed }

Error (tgforge.errors).

```python
class CustomTitleEmojiNotAllowed(BadRequest)
```

`error_code` 400 with a description containing “custom_title_emoji_not_allowed”: Telegram sends “Bad Request: CUSTOM_TITLE_EMOJI_NOT_ALLOWED” (the error catalogue).

Hint: custom_title of set_chat_administrator_custom_title contains an emoji (CUSTOM_TITLE_EMOJI_NOT_ALLOWED), which a custom title can't have: pass it without emoji.

What to do: custom_title of set_chat_administrator_custom_title contains an emoji (CUSTOM_TITLE_EMOJI_NOT_ALLOWED), which a custom title can't have: pass it without emoji.

### `CustomTitleInvalid` { #CustomTitleInvalid }

Error (tgforge.errors).

```python
class CustomTitleInvalid(BadRequest)
```

`error_code` 400 with a description containing “custom_title_invalid”: Telegram sends “Bad Request: CUSTOM_TITLE_INVALID” (the error catalogue).

Hint: Telegram's servers refused custom_title of set_chat_administrator_custom_title (CUSTOM_TITLE_INVALID): pass 0-16 characters without emoji.

What to do: Telegram's servers refused custom_title of set_chat_administrator_custom_title (CUSTOM_TITLE_INVALID): pass 0-16 characters without emoji.

### `DataInvalid` { #DataInvalid }

Error (tgforge.errors).

```python
class DataInvalid(BadRequest)
```

`error_code` 400 with a description containing “data_invalid”: Telegram sends “Bad Request: DATA_INVALID” (the error catalogue).

Hint: Telegram's servers rejected data the request refers to (DATA_INVALID), on a request about a message: check that chat_id and message_id still name an existing message of that chat.

What to do: Telegram's servers rejected data the request refers to (DATA_INVALID), on a request about a message: check that chat_id and message_id still name an existing message of that chat.

### `DiceEmojiMustBeEncodedInUtf8` { #DiceEmojiMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class DiceEmojiMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “dice emoji must be encoded in utf-8”: Telegram sends “Bad Request: dice emoji must be encoded in UTF-8” (the error catalogue).

Hint: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the emoji of send_dice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the emoji of send_dice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `DimensionsOfPhotoAreTooBig` { #DimensionsOfPhotoAreTooBig }

Error (tgforge.errors).

```python
class DimensionsOfPhotoAreTooBig(BadRequest)
```

`error_code` 400 with a description containing “dimensions of the photo are too big”: Telegram sends “Bad Request: dimensions of the photo are too big” (the error catalogue).

Hint: A video sent with a cover has width + height over 10000 (send_video, InputMediaVideo or InputPaidMediaVideo): tdlib makes the cover with the video's dimensions; pass the video's real width and height, or leave them out.

What to do: A video sent with a cover has width + height over 10000 (send_video, InputMediaVideo or InputPaidMediaVideo): tdlib makes the cover with the video's dimensions; pass the video's real width and height, or leave them out.

### `DocumentMustBeNonEmpty` { #DocumentMustBeNonEmpty }

Error (tgforge.errors).

```python
class DocumentMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “document must be non-empty”: Telegram sends “Bad Request: document must be non-empty” (the error catalogue).

Hint: tdlib got the document with no file in it; the Bot API server rejects a missing or empty document itself ("there is no document in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the document with no file in it; the Bot API server rejects a missing or empty document itself ("there is no document in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `DownloadLimitMustBeNonNegative` { #DownloadLimitMustBeNonNegative }

Error (tgforge.errors).

```python
class DownloadLimitMustBeNonNegative(BadRequest)
```

`error_code` 400 with a description containing “download limit must be non-negative”: Telegram sends “Bad Request: download limit must be non-negative” (the error catalogue).

Hint: Only tdlib's file download with a negative limit gives this; get_file makes the Bot API server download the whole file, so a bot sees it only from a modified Bot API server; ask its operator.

What to do: Only tdlib's file download with a negative limit gives this; get_file makes the Bot API server download the whole file, so a bot sees it only from a modified Bot API server; ask its operator.

### `DownloadOffsetMustBeNonNegative` { #DownloadOffsetMustBeNonNegative }

Error (tgforge.errors).

```python
class DownloadOffsetMustBeNonNegative(BadRequest)
```

`error_code` 400 with a description containing “download offset must be non-negative”: Telegram sends “Bad Request: download offset must be non-negative” (the error catalogue).

Hint: Only tdlib's file download with a negative offset gives this; get_file makes the Bot API server download the file from its start, so a bot sees it only from a modified Bot API server; ask its operator.

What to do: Only tdlib's file download with a negative offset gives this; get_file makes the Bot API server download the file from its start, so a bot sees it only from a modified Bot API server; ask its operator.

### `EmojiListMustBeNonEmpty` { #EmojiListMustBeNonEmpty }

Error (tgforge.errors).

```python
class EmojiListMustBeNonEmpty(CantParseEmojiList)
```

`error_code` 400 with a description containing “can't parse emoji list: …emoji list must be non-empty”, the text of [`CantParseEmojiList`](#CantParseEmojiList) around “Bad Request: emoji list must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: emoji_list of set_sticker_emoji_list is an empty list: pass 1-20 emoji, such as \["👍"\]. The empty emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: emoji_list of set_sticker_emoji_list is an empty list: pass 1-20 emoji, such as \["👍"\]. The empty emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `EmojiMustBeString` { #EmojiMustBeString }

Error (tgforge.errors).

```python
class EmojiMustBeString(CantParseEmojiList)
```

`error_code` 400 with a description containing “can't parse emoji list: …emoji must be a string”, the text of [`CantParseEmojiList`](#CantParseEmojiList) around “Bad Request: emoji must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of emoji_list of set_sticker_emoji_list is not a str (a number or None, for example): pass a list of 1-20 emoji, such as \["👍"\]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: An item of emoji_list of set_sticker_emoji_list is not a str (a number or None, for example): pass a list of 1-20 emoji, such as \["👍"\]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `EmojisMustBeEncodedInUtf8` { #EmojisMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class EmojisMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “emojis must be encoded in utf-8”: Telegram sends “Bad Request: emojis must be encoded in UTF-8” (the error catalogue).

Hint: Telegram saw invalid UTF-8 in emojis, the old parameter of create_new_sticker_set, add_sticker_to_set and replace_sticker_in_set that goes with png_sticker, tgs_sticker or webm_sticker (the Bot API docs no longer list them: bot.call() only); an emoji_list item of an InputSticker that is no Unicode emoji gets "expected a Unicode emoji" from the Bot API server instead. tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: Telegram saw invalid UTF-8 in emojis, the old parameter of create_new_sticker_set, add_sticker_to_set and replace_sticker_in_set that goes with png_sticker, tgs_sticker or webm_sticker (the Bot API docs no longer list them: bot.call() only); an emoji_list item of an InputSticker that is no Unicode emoji gets "expected a Unicode emoji" from the Bot API server instead. tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `EmptyAttributeNameInTag` { #EmptyAttributeNameInTag }

Error (tgforge.errors).

```python
class EmptyAttributeNameInTag(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: empty attribute name in the tag”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: empty attribute name in the tag "…" at byte offset …”, or that text alone (the error catalogue).

Hint: An HTML tag has an attribute without a name (such as a stray "=" or quote): write attributes as name="value", e.g. &lt;a href="<https://example.com>">.

What to do: An HTML tag has an attribute without a name (such as a stray "=" or quote): write attributes as name="value", e.g. &lt;a href="<https://example.com>">.

### `EmptyChatIdSpecified` { #EmptyChatIdSpecified }

Error (tgforge.errors).

```python
class EmptyChatIdSpecified(CantParseBotCommandScope)
```

`error_code` 400 with a description containing “can't parse botcommandscope: …empty chat_id specified”, the text of [`CantParseBotCommandScope`](#CantParseBotCommandScope) around “Bad Request: empty chat_id specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The chat_id of a BotCommandScopeChat, BotCommandScopeChatAdministrators or BotCommandScopeChatMember (scope of set_my_commands, get_my_commands or delete_my_commands) is an empty str: pass the chat's int id or @username.

What to do: The chat_id of a BotCommandScopeChat, BotCommandScopeChatAdministrators or BotCommandScopeChatMember (scope of set_my_commands, get_my_commands or delete_my_commands) is an empty str: pass the chat's int id or @username.

### `EntityBeginningAtUtf16Offset` { #EntityBeginningAtUtf16Offset }

Error (tgforge.errors).

```python
class EntityBeginningAtUtf16Offset(BadRequest)
```

`error_code` 400 with a description containing “entity beginning at utf-16 offset”: Telegram sends “Bad Request: entity beginning at UTF-16 offset … ends after the end of the text at UTF-16 offset …” or “Bad Request: entity beginning at UTF-16 offset … ends in a middle of a UTF-16 symbol at byte offset …” (the error catalogue).

Hint: An entity of entities= ends past the end of the text or inside a character: offset and length count UTF-16 code units (a character outside the BMP, as most emoji, counts 2), so measure with len(text.encode("utf-16-le")) // 2, not len(text).

What to do: An entity of entities= ends past the end of the text or inside a character: offset and length count UTF-16 code units (a character outside the BMP, as most emoji, counts 2), so measure with len(text.encode("utf-16-le")) // 2, not len(text).

### `EntityBeginsAfterEndOfTextAtUtf16Offset` { #EntityBeginsAfterEndOfTextAtUtf16Offset }

Error (tgforge.errors).

```python
class EntityBeginsAfterEndOfTextAtUtf16Offset(BadRequest)
```

`error_code` 400 with a description containing “entity begins after the end of the text at utf-16 offset”: Telegram sends “Bad Request: entity begins after the end of the text at UTF-16 offset …” (the error catalogue).

Hint: An entity's offset lies beyond the end of the text: entities= must describe the text sent with them, so rebuild them whenever the text is trimmed, translated or otherwise changed.

What to do: An entity's offset lies beyond the end of the text: entities= must describe the text sent with them, so rebuild them whenever the text is trimmed, translated or otherwise changed.

### `EntityBeginsInMiddleOfUtf16SymbolAtByteOffset` { #EntityBeginsInMiddleOfUtf16SymbolAtByteOffset }

Error (tgforge.errors).

```python
class EntityBeginsInMiddleOfUtf16SymbolAtByteOffset(BadRequest)
```

`error_code` 400 with a description containing “entity begins in a middle of a utf-16 symbol at byte offset”: Telegram sends “Bad Request: entity begins in a middle of a UTF-16 symbol at byte offset …” (the error catalogue).

Hint: An entity starts between the two halves of a surrogate pair (an emoji or another character outside the BMP): convert a Python str index to UTF-16 code units before using it as offset.

What to do: An entity starts between the two halves of a surrogate pair (an emoji or another character outside the BMP): convert a Python str index to UTF-16 code units before using it as offset.

### `EntityBoundsInvalid` { #EntityBoundsInvalid }

Error (tgforge.errors).

```python
class EntityBoundsInvalid(BadRequest)
```

`error_code` 400 with a description containing “entity_bounds_invalid”: Telegram sends “Bad Request: ENTITY_BOUNDS_INVALID” (the error catalogue).

Hint: Telegram's servers rejected the bounds of the entities (ENTITY_BOUNDS_INVALID): an entity is empty or does not fit the text as sent; recompute offset and length in UTF-16 units after the final edit of the text.

What to do: Telegram's servers rejected the bounds of the entities (ENTITY_BOUNDS_INVALID): an entity is empty or does not fit the text as sent; recompute offset and length in UTF-16 units after the final edit of the text.

### `EntityMustContainTgEmojiOrTgTimeUrl` { #EntityMustContainTgEmojiOrTgTimeUrl }

Error (tgforge.errors).

```python
class EntityMustContainTgEmojiOrTgTimeUrl(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: the entity must contain a tg://emoji or tg://time url”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: the entity must contain a tg://emoji or tg://time URL”, or that text alone (the error catalogue).

Hint: An entity written as "!", \[text\] and then (url) must link to tg://emoji?id=... (a custom emoji) or tg://time?unix=... (a date): write any other link without the leading "!".

What to do: An entity written as "!", \[text\] and then (url) must link to tg://emoji?id=... (a custom emoji) or tg://time?unix=... (a date): write any other link without the leading "!".

### `ExpectedArrayOfBotCommand` { #ExpectedArrayOfBotCommand }

Error (tgforge.errors).

```python
class ExpectedArrayOfBotCommand(BadRequest)
```

`error_code` 400 with a description containing “expected an array of botcommand”: Telegram sends “Bad Request: expected an Array of BotCommand” (the error catalogue).

Hint: commands of set_my_commands is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single BotCommand instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, such as \[BotCommand(command="start", description="Start the bot")\].

What to do: commands of set_my_commands is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single BotCommand instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, such as \[BotCommand(command="start", description="Start the bot")\].

### `ExpectedArrayOfCorrectOptionIdentifiers` { #ExpectedArrayOfCorrectOptionIdentifiers }

Error (tgforge.errors).

```python
class ExpectedArrayOfCorrectOptionIdentifiers(BadRequest)
```

`error_code` 400 with a description containing “expected an array of correct option identifiers”: Telegram sends “Bad Request: expected an Array of correct option identifiers” (the error catalogue).

Hint: correct_option_ids of a quiz sent with send_poll is JSON but no list: a single int, or a str of digits (sent as it is, so it parses as a number), instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass the 0-based indexes of the correct options in a list, even for one, such as \[0\].

What to do: correct_option_ids of a quiz sent with send_poll is JSON but no list: a single int, or a str of digits (sent as it is, so it parses as a number), instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass the 0-based indexes of the correct options in a list, even for one, such as \[0\].

### `ExpectedArrayOfCustomEmojiIdentifiers` { #ExpectedArrayOfCustomEmojiIdentifiers }

Error (tgforge.errors).

```python
class ExpectedArrayOfCustomEmojiIdentifiers(BadRequest)
```

`error_code` 400 with a description containing “expected an array of custom emoji identifiers”: Telegram sends “Bad Request: expected an Array of custom emoji identifiers” (the error catalogue).

Hint: custom_emoji_ids of get_custom_emoji_stickers is JSON but no list: most often one id passed as a str instead of a list (an id is all digits, so the str sent as it is parses as a number), or an int. tgforge sends a list as a JSON array: pass a list of str ids, even for one, such as \[entity.custom_emoji_id\].

What to do: custom_emoji_ids of get_custom_emoji_stickers is JSON but no list: most often one id passed as a str instead of a list (an id is all digits, so the str sent as it is parses as a number), or an int. tgforge sends a list as a JSON array: pass a list of str ids, even for one, such as \[entity.custom_emoji_id\].

### `ExpectedArrayOfInlineKeyboardButton` { #ExpectedArrayOfInlineKeyboardButton }

Error (tgforge.errors).

```python
class ExpectedArrayOfInlineKeyboardButton(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inlinekeyboardbutton”: Telegram sends “Bad Request: expected an Array of InlineKeyboardButton” (the error catalogue).

Hint: A row of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no list: a button put directly in inline_keyboard (a flat list of buttons) instead of in a row, or other JSON. inline_keyboard is a list of rows, each a list of InlineKeyboardButton: \[\[a, b\]\] puts two buttons side by side, \[\[a\], \[b\]\] one under the other. tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: A row of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no list: a button put directly in inline_keyboard (a flat list of buttons) instead of in a row, or other JSON. inline_keyboard is a list of rows, each a list of InlineKeyboardButton: \[\[a, b\]\] puts two buttons side by side, \[\[a\], \[b\]\] one under the other. tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `ExpectedArrayOfInlineQueryResult` { #ExpectedArrayOfInlineQueryResult }

Error (tgforge.errors).

```python
class ExpectedArrayOfInlineQueryResult(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inlinequeryresult”: Telegram sends “Bad Request: expected an Array of InlineQueryResult” (the error catalogue).

Hint: results of answer_inline_query is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InlineQueryResult instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, even for one result, such as \[result\].

What to do: results of answer_inline_query is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InlineQueryResult instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, even for one result, such as \[result\].

### `ExpectedArrayOfInputChecklistTask` { #ExpectedArrayOfInputChecklistTask }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputChecklistTask(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputchecklisttask”: Telegram sends “Bad Request: expected an Array of InputChecklistTask” (the error catalogue).

Hint: The Bot API server reads the tasks of an InputChecklist only when they are a JSON array and answers any other tasks with "Field "tasks" must be of type Array" first (inside "Can't parse InputChecklist: …", which raises CantParseInputChecklist), so the Bot API never returns it.

What to do: The Bot API server reads the tasks of an InputChecklist only when they are a JSON array and answers any other tasks with "Field "tasks" must be of type Array" first (inside "Can't parse InputChecklist: …", which raises CantParseInputChecklist), so the Bot API never returns it.

### `ExpectedArrayOfInputMedia` { #ExpectedArrayOfInputMedia }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputMedia(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputmedia”: Telegram sends “Bad Request: expected an Array of InputMedia” (the error catalogue).

Hint: media of send_media_group is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputMedia instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 2-10 InputMedia objects; send one media with its own method, such as send_photo.

What to do: media of send_media_group is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputMedia instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 2-10 InputMedia objects; send one media with its own method, such as send_photo.

### `ExpectedArrayOfInputPaidMedia` { #ExpectedArrayOfInputPaidMedia }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputPaidMedia(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputpaidmedia”: Telegram sends “Bad Request: expected an Array of InputPaidMedia” (the error catalogue).

Hint: media of send_paid_media is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputPaidMedia instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of up to 10 InputPaidMedia objects, even for one, such as \[InputPaidMediaPhoto(media=file_id)\].

What to do: media of send_paid_media is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputPaidMedia instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of up to 10 InputPaidMedia objects, even for one, such as \[InputPaidMediaPhoto(media=file_id)\].

### `ExpectedArrayOfInputPollOption` { #ExpectedArrayOfInputPollOption }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputPollOption(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputpolloption”: Telegram sends “Bad Request: expected an Array of InputPollOption” (the error catalogue).

Hint: options of send_poll is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputPollOption instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 1-12 InputPollOption objects, such as \[InputPollOption(text="Yes"), InputPollOption(text="No")\].

What to do: options of send_poll is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputPollOption instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 1-12 InputPollOption objects, such as \[InputPollOption(text="Yes"), InputPollOption(text="No")\].

### `ExpectedArrayOfInputRichBlock` { #ExpectedArrayOfInputRichBlock }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputRichBlock(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputrichblock”: Telegram sends “Bad Request: expected an Array of InputRichBlock” (the error catalogue).

Hint: blocks of an InputRichMessage (rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or of an InputRichMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is JSON but no list: a single block instead of a list, or other JSON. tgforge sends a list as a JSON array, so only a value of another type than its annotation or bot.call() gets this: pass a list of InputRichBlock objects, even for one, such as \[block\]. The blocks of a block nested in one (a quotation, a list item, details, a collage or a slideshow) that are no list give the text inside "Can't parse InputRichBlock: …", which raises CantParseInputRichBlock, and in a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: blocks of an InputRichMessage (rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or of an InputRichMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is JSON but no list: a single block instead of a list, or other JSON. tgforge sends a list as a JSON array, so only a value of another type than its annotation or bot.call() gets this: pass a list of InputRichBlock objects, even for one, such as \[block\]. The blocks of a block nested in one (a quotation, a list item, details, a collage or a slideshow) that are no list give the text inside "Can't parse InputRichBlock: …", which raises CantParseInputRichBlock, and in a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `ExpectedArrayOfInputRichBlockListItem` { #ExpectedArrayOfInputRichBlockListItem }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputRichBlockListItem(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …expected an array of inputrichblocklistitem”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: expected an Array of InputRichBlockListItem” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: items of an InputRichBlockList is JSON but no list: a single InputRichBlockListItem instead of a list, or other JSON. tgforge sends a list as a JSON array, so only a value of another type than its annotation or bot.call() gets this: pass a list of InputRichBlockListItem objects, even for one. The Bot API server reads list blocks only inside a block of an InputRichMessage, so the text comes after "Can't parse InputRichBlock: "; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: items of an InputRichBlockList is JSON but no list: a single InputRichBlockListItem instead of a list, or other JSON. tgforge sends a list as a JSON array, so only a value of another type than its annotation or bot.call() gets this: pass a list of InputRichBlockListItem objects, even for one. The Bot API server reads list blocks only inside a block of an InputRichMessage, so the text comes after "Can't parse InputRichBlock: "; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `ExpectedArrayOfInputRichMessageMedia` { #ExpectedArrayOfInputRichMessageMedia }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputRichMessageMedia(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputrichmessagemedia”: Telegram sends “Bad Request: expected an Array of InputRichMessageMedia” (the error catalogue).

Hint: media of an InputRichMessage given as markdown or html (rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or of an InputRichMessageContent) is JSON but no list: a single InputRichMessageMedia instead of a list, or other JSON. tgforge sends a list as a JSON array, so only a value of another type than its annotation or bot.call() gets this: pass a list of InputRichMessageMedia objects, even for one. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: media of an InputRichMessage given as markdown or html (rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or of an InputRichMessageContent) is JSON but no list: a single InputRichMessageMedia instead of a list, or other JSON. tgforge sends a list as a JSON array, so only a value of another type than its annotation or bot.call() gets this: pass a list of InputRichMessageMedia objects, even for one. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `ExpectedArrayOfInputSticker` { #ExpectedArrayOfInputSticker }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputSticker(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputsticker”: Telegram sends “Bad Request: expected an Array of InputSticker” (the error catalogue).

Hint: stickers of create_new_sticker_set is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputSticker instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 1-50 InputSticker objects, even for one, such as \[sticker\].

What to do: stickers of create_new_sticker_set is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single InputSticker instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of 1-50 InputSticker objects, even for one, such as \[sticker\].

### `ExpectedArrayOfInputStoryArea` { #ExpectedArrayOfInputStoryArea }

Error (tgforge.errors).

```python
class ExpectedArrayOfInputStoryArea(BadRequest)
```

`error_code` 400 with a description containing “expected an array of inputstoryarea”: Telegram sends “Bad Request: expected an Array of InputStoryArea” (the error catalogue).

Hint: areas of post_story or edit_story is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single StoryArea instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of StoryArea objects, even for one, such as \[area\].

What to do: areas of post_story or edit_story is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single StoryArea instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of StoryArea objects, even for one, such as \[area\].

### `ExpectedArrayOfKeyboardButton` { #ExpectedArrayOfKeyboardButton }

Error (tgforge.errors).

```python
class ExpectedArrayOfKeyboardButton(BadRequest)
```

`error_code` 400 with a description containing “expected an array of keyboardbutton”: Telegram sends “Bad Request: expected an Array of KeyboardButton” (the error catalogue).

Hint: A row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is no list: a button (a KeyboardButton or a str) put directly in keyboard instead of in a row, such as keyboard=\["Yes", "No"\], or other JSON. keyboard is a list of rows, each a list of buttons: ReplyKeyboardMarkup(keyboard=\[\[KeyboardButton(text="Yes"), KeyboardButton(text="No")\]\]). tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. Inside "Can't parse InlineQueryResult: …" the text raises CantParseInlineQueryResult.

What to do: A row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is no list: a button (a KeyboardButton or a str) put directly in keyboard instead of in a row, such as keyboard=\["Yes", "No"\], or other JSON. keyboard is a list of rows, each a list of buttons: ReplyKeyboardMarkup(keyboard=\[\[KeyboardButton(text="Yes"), KeyboardButton(text="No")\]\]). tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. Inside "Can't parse InlineQueryResult: …" the text raises CantParseInlineQueryResult.

### `ExpectedArrayOfLabeledPrice` { #ExpectedArrayOfLabeledPrice }

Error (tgforge.errors).

```python
class ExpectedArrayOfLabeledPrice(BadRequest)
```

`error_code` 400 with a description containing “expected an array of labeledprice”: Telegram sends “Bad Request: expected an Array of LabeledPrice” (the error catalogue).

Hint: prices of send_invoice or create_invoice_link is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single LabeledPrice instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, such as \[LabeledPrice(label="Total", amount=500)\]. prices of a ShippingOption or an InputInvoiceMessageContent that is no list gets "Field "prices" must be of type Array" instead.

What to do: prices of send_invoice or create_invoice_link is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single LabeledPrice instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list, such as \[LabeledPrice(label="Total", amount=500)\]. prices of a ShippingOption or an InputInvoiceMessageContent that is no list gets "Field "prices" must be of type Array" instead.

### `ExpectedArrayOfMessageIdentifiers` { #ExpectedArrayOfMessageIdentifiers }

Error (tgforge.errors).

```python
class ExpectedArrayOfMessageIdentifiers(BadRequest)
```

`error_code` 400 with a description containing “expected an array of message identifiers”: Telegram sends “Bad Request: expected an Array of message identifiers” (the error catalogue).

Hint: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is JSON but no list: a single id (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of ids, even for one, such as \[message.message_id\], or use forward_message, copy_message or delete_message for one message.

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is JSON but no list: a single id (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of ids, even for one, such as \[message.message_id\], or use forward_message, copy_message or delete_message for one message.

### `ExpectedArrayOfPageBlockTableCell` { #ExpectedArrayOfPageBlockTableCell }

Error (tgforge.errors).

```python
class ExpectedArrayOfPageBlockTableCell(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …expected an array of pageblocktablecell”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: expected an Array of PageBlockTableCell” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A row of cells of an InputRichBlockTable is no list: a cell put directly in cells (a flat list of cells) instead of in a row, or other JSON. cells is a list of rows, each a list of RichBlockTableCell: \[\[a, b\], \[c, d\]\] is two rows of two cells. tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. The Bot API server reads tables only inside a block of an InputRichMessage, so the text comes after "Can't parse InputRichBlock: "; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: A row of cells of an InputRichBlockTable is no list: a cell put directly in cells (a flat list of cells) instead of in a row, or other JSON. cells is a list of rows, each a list of RichBlockTableCell: \[\[a, b\], \[c, d\]\] is two rows of two cells. tgforge sends the value as it is given, so only a value of another shape than its annotation (flagged by a type checker) or bot.call() gets this. The Bot API server reads tables only inside a block of an InputRichMessage, so the text comes after "Can't parse InputRichBlock: "; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `ExpectedArrayOfPassportElementError` { #ExpectedArrayOfPassportElementError }

Error (tgforge.errors).

```python
class ExpectedArrayOfPassportElementError(BadRequest)
```

`error_code` 400 with a description containing “expected an array of passportelementerror”: Telegram sends “Bad Request: expected an Array of PassportElementError” (the error catalogue).

Hint: errors of set_passport_data_errors is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single PassportElementError instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of PassportElementError objects, even for one, such as \[error\].

What to do: errors of set_passport_data_errors is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single PassportElementError instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of PassportElementError objects, even for one, such as \[error\].

### `ExpectedArrayOfReactionType` { #ExpectedArrayOfReactionType }

Error (tgforge.errors).

```python
class ExpectedArrayOfReactionType(BadRequest)
```

`error_code` 400 with a description containing “expected an array of reactiontype”: Telegram sends “Bad Request: expected an Array of ReactionType” (the error catalogue).

Hint: reaction of set_message_reaction is JSON but no list: a single ReactionType instead of a list, such as reaction=ReactionTypeEmoji(emoji="👍"), or a str holding other JSON (a str is sent as it is). tgforge sends a list as a JSON array: pass a list, such as reaction=\[ReactionTypeEmoji(emoji="👍")\].

What to do: reaction of set_message_reaction is JSON but no list: a single ReactionType instead of a list, such as reaction=ReactionTypeEmoji(emoji="👍"), or a str holding other JSON (a str is sent as it is). tgforge sends a list as a JSON array: pass a list, such as reaction=\[ReactionTypeEmoji(emoji="👍")\].

### `ExpectedArrayOfRichMessageButton` { #ExpectedArrayOfRichMessageButton }

Error (tgforge.errors).

```python
class ExpectedArrayOfRichMessageButton(BadRequest)
```

`error_code` 400 with a description containing “expected an array of richmessagebutton”: Telegram sends “Bad Request: expected an Array of RichMessageButton” (the error catalogue).

Hint: The Bot API server reads the buttons of an InputRichBlockButtons only when they are a JSON array and answers any other buttons with "Field "buttons" must be of type Array" first (inside "Can't parse InputRichBlock: …", which raises CantParseInputRichBlock), so the Bot API never returns it.

What to do: The Bot API server reads the buttons of an InputRichBlockButtons only when they are a JSON array and answers any other buttons with "Field "buttons" must be of type Array" first (inside "Can't parse InputRichBlock: …", which raises CantParseInputRichBlock), so the Bot API never returns it.

### `ExpectedArrayOfShippingOption` { #ExpectedArrayOfShippingOption }

Error (tgforge.errors).

```python
class ExpectedArrayOfShippingOption(BadRequest)
```

`error_code` 400 with a description containing “expected an array of shippingoption”: Telegram sends “Bad Request: expected an Array of ShippingOption” (the error catalogue).

Hint: shipping_options of answer_shipping_query is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single ShippingOption instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of ShippingOption objects, even for one, such as \[option\].

What to do: shipping_options of answer_shipping_query is JSON but no list (an object, a number, a JSON string or a boolean). tgforge sends a list as a JSON array but a str as it is, so a single ShippingOption instead of a list, a str holding other JSON or a value of another type (bot.call()) was passed: pass a list of ShippingOption objects, even for one, such as \[option\].

### `ExpectedArrayOfString` { #ExpectedArrayOfString }

Error (tgforge.errors).

```python
class ExpectedArrayOfString(BadRequest)
```

`error_code` 400 with a description containing “expected an array of string”: Telegram sends “Bad Request: expected an Array of String” or “Bad Request: expected an Array of string” (the error catalogue).

Hint: country_codes of send_poll is JSON but no list of str: a list holding an item that is not a str (an int, for example), or JSON other than a list. tgforge sends a list\[str\] as a JSON array of strings, so only items of another type than the annotation or bot.call() get this: pass two-letter country codes as str, such as \["US", "GB"\]. emoji_list of set_sticker_emoji_list that is no list gets "expected an Array of string" inside "Can't parse emoji list: …", which raises CantParseEmojiList.

What to do: country_codes of send_poll is JSON but no list of str: a list holding an item that is not a str (an int, for example), or JSON other than a list. tgforge sends a list\[str\] as a JSON array of strings, so only items of another type than the annotation or bot.call() get this: pass two-letter country codes as str, such as \["US", "GB"\]. emoji_list of set_sticker_emoji_list that is no list gets "expected an Array of string" inside "Can't parse emoji list: …", which raises CantParseEmojiList.

### `ExpectedArrayOfSuggestedTipAmount` { #ExpectedArrayOfSuggestedTipAmount }

Error (tgforge.errors).

```python
class ExpectedArrayOfSuggestedTipAmount(BadRequest)
```

`error_code` 400 with a description containing “expected an array of suggested tip amount”: Telegram sends “Bad Request: expected an Array of suggested tip amount” (the error catalogue).

Hint: suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is JSON but no list: a single amount (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of up to 4 positive int amounts in the smallest units of the currency, even for one, such as \[100\]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is JSON but no list: a single amount (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of up to 4 positive int amounts in the smallest units of the currency, even for one, such as \[100\]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `ExpectedArrayOfUserIdentifiers` { #ExpectedArrayOfUserIdentifiers }

Error (tgforge.errors).

```python
class ExpectedArrayOfUserIdentifiers(BadRequest)
```

`error_code` 400 with a description containing “expected an array of user identifiers”: Telegram sends “Bad Request: expected an Array of user identifiers” (the error catalogue).

Hint: added_user_ids of set_managed_bot_access_settings is JSON but no list: a single id (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of up to 10 user ids, even for one, such as \[user.id\].

What to do: added_user_ids of set_managed_bot_access_settings is JSON but no list: a single id (an int, or a str of digits, sent as it is so it parses as a number) instead of a list, or other JSON. tgforge sends a list of int as a JSON array: pass a list of up to 10 user ids, even for one, such as \[user.id\].

### `ExpectedInputPollOptionToBeObject` { #ExpectedInputPollOptionToBeObject }

Error (tgforge.errors).

```python
class ExpectedInputPollOptionToBeObject(CantParseInputPollOption)
```

`error_code` 400 with a description containing “can't parse inputpolloption: …expected inputpolloption to be an object”, the text of [`CantParseInputPollOption`](#CantParseInputPollOption) around “Bad Request: expected InputPollOption to be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of options of send_poll is neither a str nor a JSON object (a number, None or a list): pass InputPollOption objects, such as InputPollOption(text="Yes").

What to do: An item of options of send_poll is neither a str nor a JSON object (a number, None or a list): pass InputPollOption objects, such as InputPollOption(text="Yes").

### `ExpectedObject` { #ExpectedObject }

Error (tgforge.errors).

```python
class ExpectedObject(CantParseBotCommand)
```

`error_code` 400 with a description containing “can't parse botcommand: …expected an object”, the text of [`CantParseBotCommand`](#CantParseBotCommand) around “Bad Request: expected an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of commands of set_my_commands is no JSON object (a str such as "/start", a number or a list): pass BotCommand objects, such as BotCommand(command="start", description="Start the bot"). The other parsers send the same text for an item that is no object inside their own text, which raises their class: an entity (CantParseMessageEntity), an item of errors (CantParsePassportElementError), reaction (CantParseReactionType), areas (CantParseInputStoryArea), media (CantParseInputMedia, CantParseInputPaidMedia, CantParseInputRichMessageMedia, FailedToParseInputPollMedia, FailedToParsePollOptionMedia) or a checklist (CantParseInputChecklist), or the outermost wrapper around them.

What to do: An item of commands of set_my_commands is no JSON object (a str such as "/start", a number or a list): pass BotCommand objects, such as BotCommand(command="start", description="Start the bot"). The other parsers send the same text for an item that is no object inside their own text, which raises their class: an entity (CantParseMessageEntity), an item of errors (CantParsePassportElementError), reaction (CantParseReactionType), areas (CantParseInputStoryArea), media (CantParseInputMedia, CantParseInputPaidMedia, CantParseInputRichMessageMedia, FailedToParseInputPollMedia, FailedToParsePollOptionMedia) or a checklist (CantParseInputChecklist), or the outermost wrapper around them.

### `ExpectedUnicodeEmoji` { #ExpectedUnicodeEmoji }

Error (tgforge.errors).

```python
class ExpectedUnicodeEmoji(CantParseEmojiList)
```

`error_code` 400 with a description containing “can't parse emoji list: …expected a unicode emoji”, the text of [`CantParseEmojiList`](#CantParseEmojiList) around “Bad Request: expected a Unicode emoji” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of emoji_list of set_sticker_emoji_list is not one Unicode emoji (a word, an emoticon such as ":)", or two emoji in one str): pass each emoji as an item of its own, such as \["👍", "🔥"\]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: An item of emoji_list of set_sticker_emoji_list is not one Unicode emoji (a word, an emoticon such as ":)", or two emoji in one str): pass each emoji as an item of its own, such as \["👍", "🔥"\]. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `ExtendedMediaCantBeAddedToInvoice` { #ExtendedMediaCantBeAddedToInvoice }

Error (tgforge.errors).

```python
class ExtendedMediaCantBeAddedToInvoice(BadRequest)
```

`error_code` 400 with a description containing “extended media can't be added to the invoice”: Telegram sends “Bad Request: extended media can't be added to the invoice” (the error catalogue).

Hint: create_invoice_link got paid media (the undocumented paid_media or extended_media parameter, reachable only with bot.call()), and an invoice link belongs to no chat, so it can't carry paid media: leave that parameter out; to sell media, use send_paid_media.

What to do: create_invoice_link got paid media (the undocumented paid_media or extended_media parameter, reachable only with bot.call()), and an invoice link belongs to no chat, so it can't carry paid media: leave that parameter out; to sell media, use send_paid_media.

### `ExtendedMediaInvalid` { #ExtendedMediaInvalid }

Error (tgforge.errors).

```python
class ExtendedMediaInvalid(BadRequest)
```

`error_code` 400 with a description containing “extended_media_invalid”: Telegram sends “Bad Request: EXTENDED_MEDIA_INVALID” (the error catalogue).

Hint: Telegram's servers refused a paid media item as unusable: give send_paid_media only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

What to do: Telegram's servers refused a paid media item as unusable: give send_paid_media only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

### `FailedToEditStory` { #FailedToEditStory }

Error (tgforge.errors).

```python
class FailedToEditStory(BadRequest)
```

`error_code` 400 with a description containing “failed to edit story”: Telegram sends “Bad Request: failed to edit story” (the error catalogue).

Hint: Telegram's answer to edit_story held no story, or another story than the one edited, which tdlib doesn't expect, so it reports the edit as failed although it may have been made; nothing in the request is known to cause it.

What to do: Telegram's answer to edit_story held no story, or another story than the one edited, which tdlib doesn't expect, so it reports the edit as failed although it may have been made; nothing in the request is known to cause it.

### `FailedToFindAnimation` { #FailedToFindAnimation }

Error (tgforge.errors).

```python
class FailedToFindAnimation(BadRequest)
```

`error_code` 400 with a description containing “failed to find the animation”: Telegram sends “Bad Request: failed to find the animation” (the error catalogue).

Hint: Only saving or removing a saved animation (GIF) of a user account gives this, when tdlib could not refresh its file; tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: Only saving or removing a saved animation (GIF) of a user account gives this, when tdlib could not refresh its file; tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `FailedToFindSticker` { #FailedToFindSticker }

Error (tgforge.errors).

```python
class FailedToFindSticker(BadRequest)
```

`error_code` 400 with a description containing “failed to find the sticker”: Telegram sends “Bad Request: failed to find the sticker” (the error catalogue).

Hint: Only saving a recent sticker of a user account gives this, when tdlib could not refresh the sticker's file; tdlib never does that for a bot account, so the Bot API never returns it.

What to do: Only saving a recent sticker of a user account gives this, when tdlib could not refresh the sticker's file; tdlib never does that for a bot account, so the Bot API never returns it.

### `FailedToGetUrlContent` { #FailedToGetUrlContent }

Error (tgforge.errors).

```python
class FailedToGetUrlContent(BadRequest)
```

`error_code` 400 with a description containing “failed to get http url content”.

Hint: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

What to do: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

### `FailedToParseInputPollMedia` { #FailedToParseInputPollMedia }

Error (tgforge.errors).

```python
class FailedToParseInputPollMedia(BadRequest)
```

`error_code` 400 with a description containing “failed to parse inputpollmedia: ”: Telegram sends “Bad Request: failed to parse InputPollMedia: …” (the error catalogue).

Hint: media or explanation_media of send_poll is JSON but no valid InputPollMedia; the text after the colon says what is wrong ("media not found": media is empty or names an attach:// part missing from the request). Pass one of the InputPollMedia types with its media set; a link or a sticker is media of an InputPollOption only.

What to do: media or explanation_media of send_poll is JSON but no valid InputPollMedia; the text after the colon says what is wrong ("media not found": media is empty or names an attach:// part missing from the request). Pass one of the InputPollMedia types with its media set; a link or a sticker is media of an InputPollOption only.

### `FailedToParsePollOptionMedia` { #FailedToParsePollOptionMedia }

Error (tgforge.errors).

```python
class FailedToParsePollOptionMedia(CantParseInputPollOption)
```

`error_code` 400 with a description containing “can't parse inputpolloption: …failed to parse poll option media”, the text of [`CantParseInputPollOption`](#CantParseInputPollOption) around “Bad Request: failed to parse poll option media: …” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The media of an InputPollOption in options of send_poll is no valid InputPollOptionMedia; the text after the colon says why ("media not found": media is empty or an attach:// name whose file is not in the request). Pass one of the InputPollOptionMedia types with its media set; an audio or a document is media of the poll itself (media of send_poll), not of an option.

What to do: The media of an InputPollOption in options of send_poll is no valid InputPollOptionMedia; the text after the colon says why ("media not found": media is empty or an attach:// name whose file is not in the request). Pass one of the InputPollOptionMedia types with its media set; an audio or a document is media of the poll itself (media of send_poll), not of an option.

### `FailedToRepostStory` { #FailedToRepostStory }

Error (tgforge.errors).

```python
class FailedToRepostStory(BadRequest)
```

`error_code` 400 with a description containing “failed to repost story”: Telegram sends “Bad Request: failed to repost story” (the error catalogue).

Hint: Telegram's answer to repost_story held no story, which tdlib doesn't expect, so it reports the repost as failed although it may have been made; nothing in the request is known to cause it, so check before reposting again.

What to do: Telegram's answer to repost_story held no story, which tdlib doesn't expect, so it reports the repost as failed although it may have been made; nothing in the request is known to cause it, so check before reposting again.

### `FailedToReuploadFile` { #FailedToReuploadFile }

Error (tgforge.errors).

```python
class FailedToReuploadFile(BadRequest)
```

`error_code` 400 with a description containing “failed to reupload file”: Telegram sends “Bad Request: failed to reupload file” (the error catalogue).

Hint: Telegram asked for a file of the request to be uploaded again, and tdlib had re-uploaded it shortly before, so it gave up: send the request again after a while; if it repeats, upload the file anew with InputFile.

What to do: Telegram asked for a file of the request to be uploaded again, and tdlib had re-uploaded it shortly before, so it gave up: send the request again after a while; if it repeats, upload the file anew with InputFile.

### `FailedToReuploadTheFile` { #FailedToReuploadTheFile }

Error (tgforge.errors).

```python
class FailedToReuploadTheFile(BadRequest)
```

`error_code` 400 with a description containing “failed to reupload the file”: Telegram sends “Bad Request: failed to reupload the file” (the error catalogue).

Hint: Telegram asked for the new chat or profile photo to be uploaded again, and the second upload gave no new file: call the method again with the photo as InputFile.

What to do: Telegram asked for the new chat or profile photo to be uploaded again, and the second upload gave no new file: call the method again with the photo as InputFile.

### `FailedToUploadFile` { #FailedToUploadFile }

Error (tgforge.errors).

```python
class FailedToUploadFile(BadRequest)
```

`error_code` 400 with a description containing “failed to upload file”: Telegram sends “Bad Request: failed to upload file” (the error catalogue).

Hint: The Bot API server could not finish uploading a file of the request to Telegram: send the request again, and if the same file fails every time, check it opens locally and is not empty, or send it in another format.

What to do: The Bot API server could not finish uploading a file of the request to Telegram: send the request again, and if the same file fails every time, check it opens locally and is not empty, or send it in another format.

### `FailedToUploadMessageContent` { #FailedToUploadMessageContent }

Error (tgforge.errors).

```python
class FailedToUploadMessageContent(BadRequest)
```

`error_code` 400 with a description containing “failed to upload message content”: Telegram sends “Bad Request: failed to upload message content” (the error catalogue).

Hint: A file of the message's content could not be uploaded to Telegram, so the message was not sent: send it again, and if it keeps failing, upload the files one by one to find the broken one.

What to do: A file of the message's content could not be uploaded to Telegram, so the message was not sent: send it again, and if it keeps failing, upload the files one by one to find the broken one.

### `FailedToUploadThumbnailWithoutLocalLocation` { #FailedToUploadThumbnailWithoutLocalLocation }

Error (tgforge.errors).

```python
class FailedToUploadThumbnailWithoutLocalLocation(BadRequest)
```

`error_code` 400 with a description containing “failed to upload thumbnail without local location”: Telegram sends “Bad Request: failed to upload thumbnail without local location” (the error catalogue).

Hint: tdlib had to upload a thumbnail it holds only on Telegram's servers, not as a file of its own, which it can't do: send the media again with its thumbnail as a new upload (thumbnail=InputFile(...)), or without one.

What to do: tdlib had to upload a thumbnail it holds only on Telegram's servers, not as a file of its own, which it can't do: send the media again with its thumbnail as a new upload (thumbnail=InputFile(...)), or without one.

### `FieldFirstNameMustBeNonEmpty` { #FieldFirstNameMustBeNonEmpty }

Error (tgforge.errors).

```python
class FieldFirstNameMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “field "first_name" must be non-empty”: Telegram sends “Bad Request: field "first_name" must be non-empty” (the error catalogue).

Hint: An InlineQueryResultContact has an empty first_name, or only spaces: give the contact's first name.

What to do: An InlineQueryResultContact has an empty first_name, or only spaces: give the contact's first name.

### `FieldKeywordsMustBeArray` { #FieldKeywordsMustBeArray }

Error (tgforge.errors).

```python
class FieldKeywordsMustBeArray(BadRequest)
```

`error_code` 400 with a description containing “field "keywords" must be an array”: Telegram sends “Bad Request: field "keywords" must be an Array” (the error catalogue).

Hint: keywords of set_sticker_keywords is JSON but no list (a number, a JSON string or an object). tgforge sends a list of str as a JSON array but a str as it is, so a str holding other JSON (a str of digits, for example) or a value of another type was passed: pass a list of str, such as \["cat"\], or leave keywords out to remove them.

What to do: keywords of set_sticker_keywords is JSON but no list (a number, a JSON string or an object). tgforge sends a list of str as a JSON array but a str as it is, so a str holding other JSON (a str of digits, for example) or a value of another type was passed: pass a list of str, such as \["cat"\], or leave keywords out to remove them.

### `FieldPhoneNumberMustContainValidPhoneNumber` { #FieldPhoneNumberMustContainValidPhoneNumber }

Error (tgforge.errors).

```python
class FieldPhoneNumberMustContainValidPhoneNumber(BadRequest)
```

`error_code` 400 with a description containing “field "phone_number" must contain a valid phone number”: Telegram sends “Bad Request: field "phone_number" must contain a valid phone number” (the error catalogue).

Hint: An InlineQueryResultContact has an empty phone_number, or only spaces: give the contact's phone number.

What to do: An InlineQueryResultContact has an empty phone_number, or only spaces: give the contact's phone number.

### `FieldQuoteRichTextsMustBeArray` { #FieldQuoteRichTextsMustBeArray }

Error (tgforge.errors).

```python
class FieldQuoteRichTextsMustBeArray(BadRequest)
```

`error_code` 400 with a description containing “field "quote_rich_texts" must be an array”: Telegram sends “Bad Request: field "quote_rich_texts" must be an Array” (the error catalogue).

Hint: quote_rich_texts of the reply_parameters is not a list (a single str or RichText given alone, for example): pass a list with one RichText for each quoted text, such as \["quoted words"\]. A ReplyParameters takes a list there, so only a value of another type, a hand-built dict or bot.call() sends anything else.

What to do: quote_rich_texts of the reply_parameters is not a list (a single str or RichText given alone, for example): pass a list with one RichText for each quoted text, such as \["quoted words"\]. A ReplyParameters takes a list there, so only a value of another type, a hand-built dict or bot.call() sends anything else.

### `FieldQuoteRichTextsMustNotContainNull` { #FieldQuoteRichTextsMustNotContainNull }

Error (tgforge.errors).

```python
class FieldQuoteRichTextsMustNotContainNull(BadRequest)
```

`error_code` 400 with a description containing “field "quote_rich_texts" must not contain null”: Telegram sends “Bad Request: field "quote_rich_texts" must not contain null” (the error catalogue).

Hint: An item of quote_rich_texts of the reply_parameters is None (JSON null): give every quoted text as a str or a RichText object, never None.

What to do: An item of quote_rich_texts of the reply_parameters is None (JSON null): give every quoted text as a str or a RichText object, never None.

### `FieldReceiverUserIdOrCallbackQueryIdMustBe` { #FieldReceiverUserIdOrCallbackQueryIdMustBe }

Error (tgforge.errors).

```python
class FieldReceiverUserIdOrCallbackQueryIdMustBe(BadRequest)
```

`error_code` 400 with a description containing “field "receiver_user_id" or "callback_query_id" must be specified”: Telegram sends “Bad Request: field "receiver_user_id" or "callback_query_id" must be specified” (the error catalogue).

Hint: ephemeral_message_parameters of a send method has another field set, such as EphemeralMessageParameters(replace_callback_query_message=True), but neither receiver_user_id nor callback_query_id (or both are 0): give receiver_user_id (the user who will receive the message) or callback_query_id (an ephemeral reply to that callback query). An EphemeralMessageParameters with no field set sends an ordinary message instead.

What to do: ephemeral_message_parameters of a send method has another field set, such as EphemeralMessageParameters(replace_callback_query_message=True), but neither receiver_user_id nor callback_query_id (or both are 0): give receiver_user_id (the user who will receive the message) or callback_query_id (an ephemeral reply to that callback query). An EphemeralMessageParameters with no field set sends an ordinary message instead.

### `FileDownloadHasFailedOrWasCanceled` { #FileDownloadHasFailedOrWasCanceled }

Error (tgforge.errors).

```python
class FileDownloadHasFailedOrWasCanceled(BadRequest)
```

`error_code` 400 with a description containing “file download has failed or was canceled”: Telegram sends “Bad Request: file download has failed or was canceled” (the error catalogue).

Hint: tdlib's synchronous file download stopped unfinished; the Bot API server downloads for get_file asynchronously and reports its own failed download as WrongFileIdOrFileIsTemporarilyUnavailable, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib's synchronous file download stopped unfinished; the Bot API server downloads for get_file asynchronously and reports its own failed download as WrongFileIdOrFileIsTemporarilyUnavailable, so a bot sees this only from a modified Bot API server; ask its operator.

### `FileIdInvalid` { #FileIdInvalid }

Error (tgforge.errors).

```python
class FileIdInvalid(BadRequest)
```

`error_code` 400 with a description containing “file_id_invalid”: Telegram sends “Bad Request: FILE_ID_INVALID” (the error catalogue).

Hint: Telegram's servers refused the file a file_id points to: use a file_id this bot received in an update, unchanged (file_ids are per bot, and a file_unique_id can't be used to send or download a file), or upload the file with InputFile.

What to do: Telegram's servers refused the file a file_id points to: use a file_id this bot received in an update, unchanged (file_ids are per bot, and a file_unique_id can't be used to send or download a file), or upload the file with InputFile.

### `FileIdNotSpecified` { #FileIdNotSpecified }

Error (tgforge.errors).

```python
class FileIdNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “file_id not specified”: Telegram sends “Bad Request: file_id not specified” (the error catalogue).

Hint: get_file was called with an empty file_id: pass the file_id of a file from an update, such as message.document.file_id or the file_id of the last PhotoSize in message.photo.

What to do: get_file was called with an empty file_id: pass the file_id of a file from an update, such as message.document.file_id or the file_id of the last PhotoSize in message.photo.

### `FileIsTooBig` { #FileIsTooBig }

Error (tgforge.errors).

```python
class FileIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “file is too big”.

Hint: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

What to do: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

### `FileMustBeNonEmpty` { #FileMustBeNonEmpty }

Error (tgforge.errors).

```python
class FileMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “file must be non-empty”: Telegram sends “Bad Request: file must be non-empty” (the error catalogue).

Hint: The file to upload is 0 bytes: check the bytes you pass, and for a stream seek(0) after reading it, because an InputFile reads a stream from its current position, so a stream already read to its end uploads nothing.

What to do: The file to upload is 0 bytes: check the bytes you pass, and for a stream seek(0) after reading it, because an InputFile reads a stream from its current position, so a stream already read to its end uploads nothing.

### `FileMustBeRegularFile` { #FileMustBeRegularFile }

Error (tgforge.errors).

```python
class FileMustBeRegularFile(BadRequest)
```

`error_code` 400 with a description containing “file must be a regular file”: Telegram sends “Bad Request: file must be a regular file” (the error catalogue).

Hint: The local path the Bot API server was given (a file:// URI on a local Bot API server) is a directory or a special file, not a regular file: give the path of the file itself.

What to do: The local path the Bot API server was given (a file:// URI on a local Bot API server) is a directory or a special file, not a regular file: give the path of the file itself.

### `FileMustHaveNonEmptyPath` { #FileMustHaveNonEmptyPath }

Error (tgforge.errors).

```python
class FileMustHaveNonEmptyPath(BadRequest)
```

`error_code` 400 with a description containing “file must have non-empty path”: Telegram sends “Bad Request: file must have non-empty path” (the error catalogue).

Hint: A local file reached the Bot API server with an empty path, e.g. a file:// URI without one given to a local Bot API server: pass the file's absolute path on the server's machine after file://, or upload it with InputFile.

What to do: A local file reached the Bot API server with an empty path, e.g. a file:// URI without one given to a local Bot API server: pass the file's absolute path on the server's machine after file://, or upload it with InputFile.

### `FileNotFound` { #FileNotFound }

Error (tgforge.errors).

```python
class FileNotFound(BadRequest)
```

`error_code` 400 with a description containing “file not found”: Telegram sends “Bad Request: file not found” (the error catalogue).

Hint: tdlib knows no file with the internal id it was given: send the request again, and if it repeats, take the file_id anew from an update or upload the file with InputFile.

What to do: tdlib knows no file with the internal id it was given: send the request again, and if it repeats, take the file_id anew from an update or upload the file with InputFile.

### `FileOfSize` { #FileOfSize }

Error (tgforge.errors).

```python
class FileOfSize(BadRequest)
```

`error_code` 400 with a description containing “file of size”: Telegram sends “Bad Request: file of size … bytes is too big…; the maximum size is … bytes” (the error catalogue).

Hint: A file is bigger than Telegram takes for its kind (its size and the maximum, in bytes, are in the message): compress or downscale it.

What to do: A file is bigger than Telegram takes for its kind (its size and the maximum, in bytes, are in the message): compress or downscale it.

### `FilePart1Missing` { #FilePart1Missing }

Error (tgforge.errors).

```python
class FilePart1Missing(BadRequest)
```

`error_code` 400 with a description containing “file_part_1_missing”: Telegram sends “Bad Request: FILE_PART_1_MISSING” (the error catalogue).

Hint: Telegram lost a part of the file the Bot API server uploaded in parts for this request (the parts are the server's, not the bot's): send the request again; if it repeats, the Bot API server in use is the cause.

What to do: Telegram lost a part of the file the Bot API server uploaded in parts for this request (the parts are the server's, not the bot's): send the request again; if it repeats, the Bot API server in use is the cause.

### `FilePartInvalid` { #FilePartInvalid }

Error (tgforge.errors).

```python
class FilePartInvalid(BadRequest)
```

`error_code` 400 with a description containing “file_part_invalid”: Telegram sends “Bad Request: FILE_PART_INVALID” (the error catalogue).

Hint: Telegram refused the number of an upload part the Bot API server sent for this file (the parts are the server's, not the bot's): send the request again; if it repeats, try a smaller file or another Bot API server.

What to do: Telegram refused the number of an upload part the Bot API server sent for this file (the parts are the server's, not the bot's): send the request again; if it repeats, try a smaller file or another Bot API server.

### `FilePartLengthInvalid` { #FilePartLengthInvalid }

Error (tgforge.errors).

```python
class FilePartLengthInvalid(BadRequest)
```

`error_code` 400 with a description containing “file_part_length_invalid”: Telegram sends “Bad Request: FILE_PART_LENGTH_INVALID” (the error catalogue).

Hint: Telegram refused the size of an upload part the Bot API server sent for this file (the parts are the server's, not the bot's): send the request again; if it repeats, try a smaller file or another Bot API server.

What to do: Telegram refused the size of an upload part the Bot API server sent for this file (the parts are the server's, not the bot's): send the request again; if it repeats, try a smaller file or another Bot API server.

### `FileSizeHasChanged` { #FileSizeHasChanged }

Error (tgforge.errors).

```python
class FileSizeHasChanged(BadRequest)
```

`error_code` 400 with a description containing “file size has changed”: Telegram sends “Bad Request: file size has changed” (the error catalogue).

Hint: The local file's size changed while the Bot API server was uploading it (a file:// URI on a local Bot API server): finish writing the file before you call the method, and leave it alone until the method returns.

What to do: The local file's size changed while the Bot API server was uploading it (a file:// URI on a local Bot API server): finish writing the file before you call the method, and leave it alone until the method returns.

### `FileSourceIsNotFound` { #FileSourceIsNotFound }

Error (tgforge.errors).

```python
class FileSourceIsNotFound(BadRequest)
```

`error_code` 400 with a description containing “file source is not found”: Telegram sends “Bad Request: file source is not found” (the error catalogue).

Hint: tdlib had to refresh the file reference inside a file_id (it expires) and knows no message or other source the file came from: use a file_id from a recent update, or upload the file again with InputFile.

What to do: tdlib had to refresh the file reference inside a file_id (it expires) and knows no message or other source the file came from: use a file_id from a recent update, or upload the file again with InputFile.

### `FileWasModified` { #FileWasModified }

Error (tgforge.errors).

```python
class FileWasModified(BadRequest)
```

`error_code` 400 with a description containing “file was modified”: Telegram sends “Bad Request: file was modified” (the error catalogue).

Hint: The local file's modification time changed while the Bot API server was uploading it (a file:// URI on a local Bot API server): write a new file to a fresh path and pass that, rather than rewriting the one being sent.

What to do: The local file's modification time changed while the Bot API server was uploading it (a file:// URI on a local Bot API server): write a new file to a fresh path and pass that, rather than rewriting the one being sent.

### `FirstFileIdIsInvalid` { #FirstFileIdIsInvalid }

Error (tgforge.errors).

```python
class FirstFileIdIsInvalid(BadRequest)
```

`error_code` 400 with a description containing “first file_id is invalid”: Telegram sends “Bad Request: first file_id is invalid” (the error catalogue).

Hint: tdlib was asked to join two records of one file without a valid first id, an internal error of the Bot API server's tdlib: send the request again; if it keeps failing, upload the file with InputFile rather than reusing its file_id.

What to do: tdlib was asked to join two records of one file without a valid first id, an internal error of the Bot API server's tdlib: send the request again; if it keeps failing, upload the file with InputFile rather than reusing its file_id.

### `FirstNameMustBeEncodedInUtf8` { #FirstNameMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class FirstNameMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “first name must be encoded in utf-8”: Telegram sends “Bad Request: first name must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the first_name of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose first_name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a first_name of plain text. For send_contact's own first_name, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the first_name of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose first_name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a first_name of plain text. For send_contact's own first_name, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `Forbidden` { #Forbidden }

Error (tgforge.errors).

```python
class Forbidden(TelegramError)
```

`error_code` 403: the bot may not act in this chat or towards this user.

Hint: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

What to do: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

### `FormSubmitDuplicate` { #FormSubmitDuplicate }

Error (tgforge.errors).

```python
class FormSubmitDuplicate(BadRequest)
```

`error_code` 400 with a description containing “form_submit_duplicate”: Telegram sends “Bad Request: FORM_SUBMIT_DUPLICATE” (the error catalogue).

Hint: Telegram's code for a payment form submitted a second time (FORM_SUBMIT_DUPLICATE): send_gift, upgrade_gift, transfer_gift and transfer_business_account_stars pay through such a form, and this payment was already submitted once, so check whether the earlier request went through before you repeat it.

What to do: Telegram's code for a payment form submitted a second time (FORM_SUBMIT_DUPLICATE): send_gift, upgrade_gift, transfer_gift and transfer_business_account_stars pay through such a form, and this payment was already submitted once, so check whether the earlier request went through before you repeat it.

### `FrozenMethodInvalid` { #FrozenMethodInvalid }

Error (tgforge.errors).

```python
class FrozenMethodInvalid(BadRequest)
```

`error_code` 400 with a description containing “frozen_method_invalid”: Telegram sends “Bad Request: FROZEN_METHOD_INVALID” (the error catalogue).

Hint: Telegram's servers refused the method because the account making the request is frozen (FROZEN_METHOD_INVALID, sent as code 406 and answered as a 400 by the Bot API server): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

What to do: Telegram's servers refused the method because the account making the request is frozen (FROZEN_METHOD_INVALID, sent as code 406 and answered as a 400 by the Bot API server): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

### `FrozenParticipantMissing` { #FrozenParticipantMissing }

Error (tgforge.errors).

```python
class FrozenParticipantMissing(BadRequest)
```

`error_code` 400 with a description containing “frozen_participant_missing”: Telegram sends “Bad Request: FROZEN_PARTICIPANT_MISSING” (the error catalogue).

Hint: Telegram's servers refused the chat because the account making the request is frozen and can't access it (FROZEN_PARTICIPANT_MISSING): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

What to do: Telegram's servers refused the chat because the account making the request is frozen and can't access it (FROZEN_PARTICIPANT_MISSING): a bot sees this only while Telegram keeps its own account frozen, which the bot's code can't change.

### `GameScoreCantBeSet` { #GameScoreCantBeSet }

Error (tgforge.errors).

```python
class GameScoreCantBeSet(BadRequest)
```

`error_code` 400 with a description containing “game score can't be set”: Telegram sends “Bad Request: game score can't be set” (the error catalogue).

Hint: The message of set_game_score is not a game the bot may score: pass chat_id and message_id of a game message the bot sent itself with send_game (not another kind of message, nor a game sent through another bot's inline mode); in a channel the bot must also still be allowed to edit that post.

What to do: The message of set_game_score is not a game the bot may score: pass chat_id and message_id of a game message the bot sent itself with send_game (not another kind of message, nor a game sent through another bot's inline mode); in a channel the bot must also still be allowed to edit that post.

### `GameShortNameMustBeEncodedInUtf8` { #GameShortNameMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class GameShortNameMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “game short name must be encoded in utf-8”: Telegram sends “Bad Request: game short name must be encoded in UTF-8” (the error catalogue).

Hint: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in game_short_name of send_game: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in game_short_name of send_game: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `GameShortNameMustBeNonEmpty` { #GameShortNameMustBeNonEmpty }

Error (tgforge.errors).

```python
class GameShortNameMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “game short name must be non-empty”: Telegram sends “Bad Request: game short name must be non-empty” (the error catalogue).

Hint: game_short_name of send_game was left empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters): pass the short name of the game exactly as set up with @BotFather.

What to do: game_short_name of send_game was left empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters): pass the short name of the game exactly as set up with @BotFather.

### `GamesCantBeSentToChannelDirectMessagesChats` { #GamesCantBeSentToChannelDirectMessagesChats }

Error (tgforge.errors).

```python
class GamesCantBeSentToChannelDirectMessagesChats(BadRequest)
```

`error_code` 400 with a description containing “games can't be sent to channel direct messages chats”: Telegram sends “Bad Request: games can't be sent to channel direct messages chats” (the error catalogue).

Hint: A game can't be sent to a channel direct messages chat, by send_game or by forwarding or copying a game message there: send it to a private chat, group or supergroup.

What to do: A game can't be sent to a channel direct messages chat, by send_game or by forwarding or copying a game message there: send it to a private chat, group or supergroup.

### `GenerationHasAlreadyBeenFinished` { #GenerationHasAlreadyBeenFinished }

Error (tgforge.errors).

```python
class GenerationHasAlreadyBeenFinished(BadRequest)
```

`error_code` 400 with a description containing “generation has already been finished”: Telegram sends “Bad Request: generation has already been finished” (the error catalogue).

Hint: Only tdlib's file generation requests give this (a generation already finished); the Bot API server calls finishFileGeneration only to refuse a generation tdlib starts, answering no request, so the Bot API never returns it.

What to do: Only tdlib's file generation requests give this (a generation already finished); the Bot API server calls finishFileGeneration only to refuse a generation tdlib starts, answering no request, so the Bot API never returns it.

### `GiftNotFound` { #GiftNotFound }

Error (tgforge.errors).

```python
class GiftNotFound(BadRequest)
```

`error_code` 400 with a description containing “gift not found”: Telegram sends “Bad Request: gift not found” (the error catalogue).

Hint: The name given to get_unique_gift names no unique gift: pass UniqueGift.name exactly as the bot received it.

What to do: The name given to get_unique_gift names no unique gift: pass UniqueGift.name exactly as the bot received it.

### `GroupChatWasDeleted` { #GroupChatWasDeleted }

Error (tgforge.errors).

```python
class GroupChatWasDeleted(Forbidden)
```

`error_code` 403 with a description containing “the group chat was deleted”: Telegram sends “Forbidden: the group chat was deleted” (the error catalogue).

Hint: The basic group was deleted (deactivated without an upgrade to a supergroup): it takes no more requests, so stop sending there and drop its chat_id.

What to do: The basic group was deleted (deactivated without an upgrade to a supergroup): it takes no more requests, so stop sending there and drop its chat_id.

### `GroupMembersAreHiddenByDefaultInChannels` { #GroupMembersAreHiddenByDefaultInChannels }

Error (tgforge.errors).

```python
class GroupMembersAreHiddenByDefaultInChannels(BadRequest)
```

`error_code` 400 with a description containing “group members are hidden by default in channels”: Telegram sends “Bad Request: group members are hidden by default in channels” (the error catalogue).

Hint: tdlib was asked to hide the member list of a channel, whose subscribers are hidden anyway; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib was asked to hide the member list of a channel, whose subscribers are hidden anyway; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `GroupNotFound` { #GroupNotFound }

Error (tgforge.errors).

```python
class GroupNotFound(BadRequest)
```

`error_code` 400 with a description containing “group not found”: Telegram sends “Bad Request: group not found” (the error catalogue).

Hint: tdlib did not know the basic group of the request: use the chat_id an update of that group gave, and after its upgrade to a supergroup the new chat_id (migrate_to_chat_id of ChatMigrated).

What to do: tdlib did not know the basic group of the request: use the chat_id an update of that group gave, and after its upgrade to a supergroup the new chat_id (migrate_to_chat_id of ChatMigrated).

### `GroupSendFailed` { #GroupSendFailed }

Error (tgforge.errors).

```python
class GroupSendFailed(BadRequest)
```

`error_code` 400 with a description containing “group send failed”: Telegram sends “Bad Request: group send failed” (the error catalogue).

Hint: send_media_group failed as a whole because another item of the album could not be sent: check every item's media (the file, file_id or URL) and send the album again.

What to do: send_media_group failed as a whole because another item of the album could not be sent: check every item's media (the file, file_id or URL) and send the album again.

### `HashIsntValidBase64EncodedString` { #HashIsntValidBase64EncodedString }

Error (tgforge.errors).

```python
class HashIsntValidBase64EncodedString(CantParsePassportElementError)
```

`error_code` 400 with a description containing “can't parse passportelementerror: …hash isn't a valid base64-encoded string”, the text of [`CantParsePassportElementError`](#CantParsePassportElementError) around “Bad Request: hash isn't a valid base64-encoded string” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A hash of a PassportElementError (errors of set_passport_data_errors: its element_hash, data_hash, file_hash or an item of file_hashes) is not valid base64: pass each hash as Telegram gave it, base64-encoded, such as the hash of the EncryptedPassportElement, or the data_hash or file_hash of the decrypted credentials.

What to do: A hash of a PassportElementError (errors of set_passport_data_errors: its element_hash, data_hash, file_hash or an item of file_hashes) is not valid base64: pass each hash as Telegram gave it, base64-encoded, such as the hash of the EncryptedPassportElement, or the data_hash or file_hash of the decrypted credentials.

### `HashMustBeString` { #HashMustBeString }

Error (tgforge.errors).

```python
class HashMustBeString(CantParsePassportElementError)
```

`error_code` 400 with a description containing “can't parse passportelementerror: …hash must be a string”, the text of [`CantParsePassportElementError`](#CantParsePassportElementError) around “Bad Request: hash must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of file_hashes of a PassportElementErrorFiles or PassportElementErrorTranslationFiles (errors of set_passport_data_errors) is not a str: pass the base64-encoded file hashes as str.

What to do: An item of file_hashes of a PassportElementErrorFiles or PassportElementErrorTranslationFiles (errors of set_passport_data_errors) is not a str: pass the base64-encoded file hashes as str.

### `HaveNoAccessToChat` { #HaveNoAccessToChat }

Error (tgforge.errors).

```python
class HaveNoAccessToChat(BadRequest)
```

`error_code` 400 with a description containing “have no access to the chat”: Telegram sends “Bad Request: have no access to the chat” (the error catalogue).

Hint: The bot lost its access to this chat or never had it (not a member, or a private chat): have the bot added to the chat again, or stop calling methods for it.

What to do: The bot lost its access to this chat or never had it (not a member, or a private chat): have the bot added to the chat again, or stop calling methods for it.

### `HaveNoAccessToGiftReceiver` { #HaveNoAccessToGiftReceiver }

Error (tgforge.errors).

```python
class HaveNoAccessToGiftReceiver(BadRequest)
```

`error_code` 400 with a description containing “have no access to the gift receiver”: Telegram sends “Bad Request: have no access to the gift receiver” (the error catalogue).

Hint: tdlib has no access to the receiver of send_gift (user_id, or chat_id of a channel), though the Bot API server found it: pass a receiver the bot can reach.

What to do: tdlib has no access to the receiver of send_gift (user_id, or chat_id of a channel), though the Bot API server found it: pass a receiver the bot can reach.

### `HaveNoAccessToNewGiftOwner` { #HaveNoAccessToNewGiftOwner }

Error (tgforge.errors).

```python
class HaveNoAccessToNewGiftOwner(BadRequest)
```

`error_code` 400 with a description containing “have no access to the new gift owner”: Telegram sends “Bad Request: have no access to the new gift owner” (the error catalogue).

Hint: transfer_gift's new_owner_chat_id is a chat tdlib doesn't know, so the gift can't be addressed to it: pass the id of a user the bot has seen in an update, and note the method's rule that the chat must have been active in the last 24 hours.

What to do: transfer_gift's new_owner_chat_id is a chat tdlib doesn't know, so the gift can't be addressed to it: pass the id of a user the bot has seen in an update, and note the method's rule that the chat must have been active in the last 24 hours.

### `HaveNoAccessToUser` { #HaveNoAccessToUser }

Error (tgforge.errors).

```python
class HaveNoAccessToUser(BadRequest)
```

`error_code` 400 with a description containing “have no access to the user”: Telegram sends “Bad Request: have no access to the user” (the error catalogue).

Hint: The bot has no access to this user: Telegram lets a bot use a user only once it has seen them (a message, a callback query, a chat member update); take user_id from such an update, as for create_new_sticker_set's owner.

What to do: The bot has no access to this user: Telegram lets a bot use a user only once it has seen them (a message, a callback query, a chat member update); take user_id from such an update, as for create_new_sticker_set's owner.

### `HaveNotEnoughTelegramStars` { #HaveNotEnoughTelegramStars }

Error (tgforge.errors).

```python
class HaveNotEnoughTelegramStars(BadRequest)
```

`error_code` 400 with a description containing “have not enough telegram stars”: Telegram sends “Bad Request: have not enough Telegram Stars” (the error catalogue).

Hint: tdlib found the account's own Telegram Stars balance too low; it checks so only for user accounts and for paid messages, which the Bot API server sends with no price, so no Bot API method is known to cause it. The bot's balance is in get_my_star_balance, a business account's in get_business_account_star_balance.

What to do: tdlib found the account's own Telegram Stars balance too low; it checks so only for user accounts and for paid messages, which the Bot API server sends with no price, so no Bot API method is known to cause it. The bot's balance is in get_my_star_balance, a business account's in get_business_account_star_balance.

### `HeightOfPhotoIsTooBig` { #HeightOfPhotoIsTooBig }

Error (tgforge.errors).

```python
class HeightOfPhotoIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “height of the photo is too big”: Telegram sends “Bad Request: height of the photo is too big” (the error catalogue).

Hint: tdlib got a photo height outside 0-10000; the Bot API server passes no height for a photo and keeps a video's height (used for its cover) within 0-10000, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a photo height outside 0-10000; the Bot API server passes no height for a photo and keeps a video's height (used for its cover) within 0-10000, so a bot sees this only from a modified Bot API server; ask its operator.

### `InlineButtonMustBeObject` { #InlineButtonMustBeObject }

Error (tgforge.errors).

```python
class InlineButtonMustBeObject(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …inlinebutton must be an object”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: inlineButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The button of a RichTextButton, or an item of buttons of an InputRichBlockButtons, is no JSON object: pass a RichMessageButton, which tgforge sends as an object (so a hand-built value or bot.call() sent something else). In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …" (an item of buttons also inside "Can't parse RichMessageButton: …"), and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: The button of a RichTextButton, or an item of buttons of an InputRichBlockButtons, is no JSON object: pass a RichMessageButton, which tgforge sends as an object (so a hand-built value or bot.call() sent something else). In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …" (an item of buttons also inside "Can't parse RichMessageButton: …"), and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `InlineKeyboardButtonCopiedTextMustBeEncodedInUtf8` { #InlineKeyboardButtonCopiedTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InlineKeyboardButtonCopiedTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button copied text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button copied text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so copy_text.text of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose copy_text.text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a copy_text.text of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so copy_text.text of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose copy_text.text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a copy_text.text of plain text.

### `InlineKeyboardButtonError` { #InlineKeyboardButtonError }

Error (tgforge.errors).

```python
class InlineKeyboardButtonError(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button”: Telegram sends “Bad Request: inline keyboard button …” (the error catalogue).

Hint: An inline keyboard button or a RichMessageButton was refused, and the rest of the text says why. tdlib's only text of this form is about an invalid url, which raises ButtonUrlInvalid, so this class only takes texts tdlib may add later.

What to do: An inline keyboard button or a RichMessageButton was refused, and the rest of the text says why. tdlib's only text of this form is about an invalid url, which raises ButtonUrlInvalid, so this class only takes texts tdlib may add later.

### `InlineKeyboardButtonForwardTextMustBeEncodedInUtf8` { #InlineKeyboardButtonForwardTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InlineKeyboardButtonForwardTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button forward text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button forward text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so login_url.forward_text of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose login_url.forward_text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a login_url.forward_text of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so login_url.forward_text of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose login_url.forward_text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a login_url.forward_text of plain text.

### `InlineKeyboardButtonLogin` { #InlineKeyboardButtonLogin }

Error (tgforge.errors).

```python
class InlineKeyboardButtonLogin(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button login”: Telegram sends “Bad Request: inline keyboard button login …” (the error catalogue).

Hint: The login_url.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give an https:// URL with a full host name; tg:// and http:// links are refused (http:// only works on the test server).

What to do: The login_url.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give an https:// URL with a full host name; tg:// and http:// links are refused (http:// only works on the test server).

### `InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8` { #InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InlineKeyboardButtonLoginUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button login url must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button login URL must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so login_url.url of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose login_url.url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a login_url.url of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so login_url.url of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose login_url.url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a login_url.url of plain text.

### `InlineKeyboardButtonMustBeObject` { #InlineKeyboardButtonMustBeObject }

Error (tgforge.errors).

```python
class InlineKeyboardButtonMustBeObject(CantParseInlineKeyboardButton)
```

`error_code` 400 with a description containing “can't parse inlinekeyboardbutton: …inlinekeyboardbutton must be an object”, the text of [`CantParseInlineKeyboardButton`](#CantParseInlineKeyboardButton) around “Bad Request: inlineKeyboardButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of a row of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no JSON object: a str (the Bot API server takes a str as a button of a reply keyboard only), a number, or a list (rows nested once too often). Pass rows of InlineKeyboardButton objects: InlineKeyboardMarkup(inline_keyboard=\[\[button\]\]). In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: An item of a row of the inline_keyboard of an InlineKeyboardMarkup (reply_markup) is no JSON object: a str (the Bot API server takes a str as a button of a reply keyboard only), a number, or a list (rows nested once too often). Pass rows of InlineKeyboardButton objects: InlineKeyboardMarkup(inline_keyboard=\[\[button\]\]). In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `InlineKeyboardButtonSwitchInlineQueryMustBeEncoded` { #InlineKeyboardButtonSwitchInlineQueryMustBeEncoded }

Error (tgforge.errors).

```python
class InlineKeyboardButtonSwitchInlineQueryMustBeEncoded(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button switch inline query must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button switch inline query must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the query of a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button (of an inline keyboard or a RichMessageButton) arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose query holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a query of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the query of a switch_inline_query, switch_inline_query_current_chat or switch_inline_query_chosen_chat button (of an inline keyboard or a RichMessageButton) arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose query holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a query of plain text.

### `InlineKeyboardButtonTextMustBeEncodedInUtf8` { #InlineKeyboardButtonTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InlineKeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button text must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of an inline keyboard button arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or plain text as its text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of an inline keyboard button arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or plain text as its text.

### `InlineKeyboardButtonTextMustBeNonEmpty` { #InlineKeyboardButtonTextMustBeNonEmpty }

Error (tgforge.errors).

```python
class InlineKeyboardButtonTextMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button text must be non-empty”: Telegram sends “Bad Request: inline keyboard button text must be non-empty” (the error catalogue).

Hint: The text of an inline keyboard button is empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters), or empty with an icon_custom_emoji_id set (a button with an empty text and no icon is left out without an error): give the button a visible text.

What to do: The text of an inline keyboard button is empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters), or empty with an icon_custom_emoji_id set (a button with an empty text and no icon is left out without an error): give the button a visible text.

### `InlineKeyboardButtonTypeMustBeNonEmpty` { #InlineKeyboardButtonTypeMustBeNonEmpty }

Error (tgforge.errors).

```python
class InlineKeyboardButtonTypeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button type must be non-empty”: Telegram sends “Bad Request: inline keyboard button type must be non-empty” (the error catalogue).

Hint: tdlib got an inline keyboard button without its kind; the Bot API server takes it from the button's fields (url, callback_data, web_app, …) and refuses a button with none of them, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an inline keyboard button without its kind; the Bot API server takes it from the button's fields (url, callback_data, web_app, …) and refuses a button with none of them, so a bot sees this only from a modified Bot API server; ask its operator.

### `InlineKeyboardButtonWebApp` { #InlineKeyboardButtonWebApp }

Error (tgforge.errors).

```python
class InlineKeyboardButtonWebApp(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button web app”: Telegram sends “Bad Request: inline keyboard button Web App …” (the error catalogue).

Hint: The web_app.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

What to do: The web_app.url of an inline keyboard button or a RichMessageButton is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

### `InlineKeyboardButtonWebAppUrlMustBeEncodedInUtf8` { #InlineKeyboardButtonWebAppUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InlineKeyboardButtonWebAppUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard button web app url must be encoded in utf-8”: Telegram sends “Bad Request: inline keyboard button Web App URL must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so web_app.url of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose web_app.url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a web_app.url of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so web_app.url of an inline keyboard button or a RichMessageButton arrived as JSON text written outside tgforge: reply_markup, or another parameter that holds the button (results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, or the rich_message holding a RichMessageButton), passed as a str, e.g. made with json.dumps, whose web_app.url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineKeyboardMarkup objects, or a web_app.url of plain text.

### `InlineKeyboardExpected` { #InlineKeyboardExpected }

Error (tgforge.errors).

```python
class InlineKeyboardExpected(BadRequest)
```

`error_code` 400 with a description containing “inline keyboard expected”: Telegram sends “Bad Request: inline keyboard expected” (the error catalogue).

Hint: reply_markup must be an InlineKeyboardMarkup here, as in a message to a channel, an edit of a message or an inline query result: a ReplyKeyboardMarkup, ReplyKeyboardRemove or ForceReply can't be used, so pass an InlineKeyboardMarkup or leave reply_markup out.

What to do: reply_markup must be an InlineKeyboardMarkup here, as in a message to a channel, an edit of a message or an inline query result: a ReplyKeyboardMarkup, ReplyKeyboardRemove or ForceReply can't be used, so pass an InlineKeyboardMarkup or leave reply_markup out.

### `InlineMessageMustBeNonEmpty` { #InlineMessageMustBeNonEmpty }

Error (tgforge.errors).

```python
class InlineMessageMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “inline message must be non-empty”: Telegram sends “Bad Request: inline message must be non-empty” (the error catalogue).

Hint: tdlib got an inline query result without the message to send; the Bot API server requires input_message_content for an InlineQueryResultArticle and builds the message of every other result from its own fields, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an inline query result without the message to send; the Bot API server requires input_message_content for an InlineQueryResultArticle and builds the message of every other result from its own fields, so a bot sees this only from a modified Bot API server; ask its operator.

### `InlineQueryButtonWebApp` { #InlineQueryButtonWebApp }

Error (tgforge.errors).

```python
class InlineQueryButtonWebApp(BadRequest)
```

`error_code` 400 with a description containing “inline query button web app”: Telegram sends “Bad Request: inline query button Web App …” (the error catalogue).

Hint: The web_app.url of answer_inline_query's InlineQueryResultsButton is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

What to do: The web_app.url of answer_inline_query's InlineQueryResultsButton is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

### `InlineQueryResultMustBeNonEmpty` { #InlineQueryResultMustBeNonEmpty }

Error (tgforge.errors).

```python
class InlineQueryResultMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “inline query result must be non-empty”: Telegram sends “Bad Request: inline query result must be non-empty” (the error catalogue).

Hint: tdlib got an inline query result that is null; the Bot API server builds one for every result it accepts (answer_inline_query, answer_web_app_query, answer_guest_query, save_prepared_inline_message) or refuses it itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an inline query result that is null; the Bot API server builds one for every result it accepts (answer_inline_query, answer_web_app_query, answer_guest_query, save_prepared_inline_message) or refuses it itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `InlineQueryResultMustBeObject` { #InlineQueryResultMustBeObject }

Error (tgforge.errors).

```python
class InlineQueryResultMustBeObject(CantParseInlineQueryResult)
```

`error_code` 400 with a description containing “can't parse inlinequeryresult: …inline query result must be an object”, the text of [`CantParseInlineQueryResult`](#CantParseInlineQueryResult) around “Bad Request: inline query result must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An inline query result is JSON but no object (a list, a number or a JSON string): result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (sent alone), or an item of results of answer_inline_query (sent inside "Can't parse InlineQueryResult: …"), this class both ways. tgforge sends its InlineQueryResult types as objects, so a list, a str holding other JSON or a value of another type was passed (bot.call()): pass one InlineQueryResult as result, a list of them as results.

What to do: An inline query result is JSON but no object (a list, a number or a JSON string): result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (sent alone), or an item of results of answer_inline_query (sent inside "Can't parse InlineQueryResult: …"), this class both ways. tgforge sends its InlineQueryResult types as objects, so a list, a str holding other JSON or a value of another type was passed (bot.call()): pass one InlineQueryResult as result, a list of them as results.

### `InlineQueryResultsButtonMustBeObject` { #InlineQueryResultsButtonMustBeObject }

Error (tgforge.errors).

```python
class InlineQueryResultsButtonMustBeObject(CantParseInlineQueryResultsButton)
```

`error_code` 400 with a description containing “can't parse inline query results button: …inlinequeryresultsbutton must be an object”, the text of [`CantParseInlineQueryResultsButton`](#CantParseInlineQueryResultsButton) around “Bad Request: inlineQueryResultsButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: button of answer_inline_query is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InlineQueryResultsButton as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InlineQueryResultsButton with text and exactly one of start_parameter or web_app.

What to do: button of answer_inline_query is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InlineQueryResultsButton as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InlineQueryResultsButton with text and exactly one of start_parameter or web_app.

### `InlineQueryResultsButtonMustHaveExactlyOneOptional` { #InlineQueryResultsButtonMustHaveExactlyOneOptional }

Error (tgforge.errors).

```python
class InlineQueryResultsButtonMustHaveExactlyOneOptional(CantParseInlineQueryResultsButton)
```

`error_code` 400 with a description containing “can't parse inline query results button: …inlinequeryresultsbutton must have exactly one optional field”, the text of [`CantParseInlineQueryResultsButton`](#CantParseInlineQueryResultsButton) around “Bad Request: inlineQueryResultsButton must have exactly one optional field” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: button of answer_inline_query has text but neither start_parameter nor web_app: set one of them, such as InlineQueryResultsButton(text="Log in", start_parameter="login") (with both set, the Bot API server takes start_parameter).

What to do: button of answer_inline_query has text but neither start_parameter nor web_app: set one of them, such as InlineQueryResultsButton(text="Log in", start_parameter="login") (with both set, the Bot API server takes start_parameter).

### `InputFileIdIsNotSupportedForThumbnails` { #InputFileIdIsNotSupportedForThumbnails }

Error (tgforge.errors).

```python
class InputFileIdIsNotSupportedForThumbnails(BadRequest)
```

`error_code` 400 with a description containing “inputfileid is not supported for thumbnails”: Telegram sends “Bad Request: inputFileId is not supported for thumbnails” (the error catalogue).

Hint: tdlib checks a thumbnail given by a local file id, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it.

What to do: tdlib checks a thumbnail given by a local file id, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it.

### `InputFileIsNotSpecified` { #InputFileIsNotSpecified }

Error (tgforge.errors).

```python
class InputFileIsNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “inputfile is not specified”: Telegram sends “Bad Request: inputFile is not specified” (the error catalogue).

Hint: A file of the request reached Telegram as no file at all: give every file parameter, and the media of every InputMedia item, an InputFile, a file_id or an HTTP URL; leave an optional one (a thumbnail) out instead.

What to do: A file of the request reached Telegram as no file at all: give every file parameter, and the media of every InputMedia item, an InputFile, a file_id or an HTTP URL; leave an optional one (a thumbnail) out instead.

### `InputFileRemoteIsNotSupportedForThumbnails` { #InputFileRemoteIsNotSupportedForThumbnails }

Error (tgforge.errors).

```python
class InputFileRemoteIsNotSupportedForThumbnails(BadRequest)
```

`error_code` 400 with a description containing “inputfileremote is not supported for thumbnails”: Telegram sends “Bad Request: inputFileRemote is not supported for thumbnails” (the error catalogue).

Hint: tdlib checks a thumbnail given as a file_id or URL, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it (pass a thumbnail as a new upload, thumbnail=InputFile(...), for it to be used).

What to do: tdlib checks a thumbnail given as a file_id or URL, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it (pass a thumbnail as a new upload, thumbnail=InputFile(...), for it to be used).

### `InputInvoiceMessageContentPayloadMustBeEncodedIn` { #InputInvoiceMessageContentPayloadMustBeEncodedIn }

Error (tgforge.errors).

```python
class InputInvoiceMessageContentPayloadMustBeEncodedIn(CantParseInlineQueryResult)
```

`error_code` 400 with a description containing “can't parse inlinequeryresult: …inputinvoicemessagecontent payload must be encoded in utf-8”, the text of [`CantParseInlineQueryResult`](#CantParseInlineQueryResult) around “Bad Request: inputInvoiceMessageContent payload must be encoded in UTF-8” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the payload of an InputInvoiceMessageContent arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, where the text comes alone) passed as a str, e.g. made with json.dumps, whose payload holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a payload of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the payload of an InputInvoiceMessageContent arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query, where the text comes alone) passed as a str, e.g. made with json.dumps, whose payload holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a payload of plain text.

### `InputMessageContentIsNotSpecified` { #InputMessageContentIsNotSpecified }

Error (tgforge.errors).

```python
class InputMessageContentIsNotSpecified(CantParseInlineQueryResult)
```

`error_code` 400 with a description containing “can't parse inlinequeryresult: …input message content is not specified”, the text of [`CantParseInlineQueryResult`](#CantParseInlineQueryResult) around “Bad Request: input message content is not specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The input_message_content of an InlineQueryResultArticle holds no content the Bot API server knows, such as an InputTextMessageContent with an empty message_text: an article needs its content. Pass an InputMessageContent with its required fields, a non-empty message_text for text. It comes alone from save_prepared_inline_message, answer_web_app_query or answer_guest_query, and inside "Can't parse InlineQueryResult: …" from answer_inline_query: this class both ways.

What to do: The input_message_content of an InlineQueryResultArticle holds no content the Bot API server knows, such as an InputTextMessageContent with an empty message_text: an article needs its content. Pass an InputMessageContent with its required fields, a non-empty message_text for text. It comes alone from save_prepared_inline_message, answer_web_app_query or answer_guest_query, and inside "Can't parse InlineQueryResult: …" from answer_inline_query: this class both ways.

### `InputMessageContentMustBeNonEmpty` { #InputMessageContentMustBeNonEmpty }

Error (tgforge.errors).

```python
class InputMessageContentMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “input message content must be non-empty”: Telegram sends “Bad Request: input message content must be non-empty” (the error catalogue).

Hint: tdlib got no content where it needs one (an edit, an item of an album or the media of a rich message); the Bot API server builds that content itself, or answers with its own error for a missing parameter, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got no content where it needs one (an edit, an item of an album or the media of a rich message); the Bot API server builds that content itself, or answers with its own error for a missing parameter, so a bot sees this only from a modified Bot API server; ask its operator.

### `InputMessageContentTypeMustBeInputMessageTextOr` { #InputMessageContentTypeMustBeInputMessageTextOr }

Error (tgforge.errors).

```python
class InputMessageContentTypeMustBeInputMessageTextOr(BadRequest)
```

`error_code` 400 with a description containing “input message content type must be inputmessagetext or inputmessagerichmessage”: Telegram sends “Bad Request: input message content type must be InputMessageText or inputMessageRichMessage” or “Bad Request: input message content type must be inputMessageText or inputMessageRichMessage” (the error catalogue).

Hint: tdlib got content other than text or a rich message for an edit of a message's text; the Bot API server builds that content itself from edit_message_text, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got content other than text or a rich message for an edit of a message's text; the Bot API server builds that content itself from edit_message_text, so a bot sees this only from a modified Bot API server; ask its operator.

### `InputStickerMustBeNonEmpty` { #InputStickerMustBeNonEmpty }

Error (tgforge.errors).

```python
class InputStickerMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “input sticker must be non-empty”: Telegram sends “Bad Request: input sticker must be non-empty” (the error catalogue).

Hint: tdlib got a sticker to add to a set without its InputSticker; the Bot API server builds one for every item of create_new_sticker_set's stickers and for the sticker of add_sticker_to_set and replace_sticker_in_set, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a sticker to add to a set without its InputSticker; the Bot API server builds one for every item of create_new_sticker_set's stickers and for the sticker of add_sticker_to_set and replace_sticker_in_set, so a bot sees this only from a modified Bot API server; ask its operator.

### `InputStickerMustBeObject` { #InputStickerMustBeObject }

Error (tgforge.errors).

```python
class InputStickerMustBeObject(CantParseSticker)
```

`error_code` 400 with a description containing “can't parse sticker: …inputsticker must be an object”, the text of [`CantParseSticker`](#CantParseSticker) around “Bad Request: inputSticker must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: sticker of add_sticker_to_set or replace_sticker_in_set is JSON but no object (a list of InputSticker, a number or a JSON string): pass one InputSticker. An item of stickers of create_new_sticker_set that is no object (a file_id str, for example) gets the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker.

What to do: sticker of add_sticker_to_set or replace_sticker_in_set is JSON but no object (a list of InputSticker, a number or a JSON string): pass one InputSticker. An item of stickers of create_new_sticker_set that is no object (a file_id str, for example) gets the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker.

### `InputStoryContentMustBeNonEmpty` { #InputStoryContentMustBeNonEmpty }

Error (tgforge.errors).

```python
class InputStoryContentMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “input story content must be non-empty”: Telegram sends “Bad Request: input story content must be non-empty” (the error catalogue).

Hint: tdlib got a story without content; the Bot API server refuses post_story and edit_story without content itself ("Story content isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a story without content; the Bot API server refuses post_story and edit_story without content itself ("Story content isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator.

### `InputThumbnailNotSpecified` { #InputThumbnailNotSpecified }

Error (tgforge.errors).

```python
class InputThumbnailNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “inputthumbnail not specified”: Telegram sends “Bad Request: inputThumbnail not specified” (the error catalogue).

Hint: tdlib checks a thumbnail given with no file, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it.

What to do: tdlib checks a thumbnail given with no file, but its only caller drops a thumbnail it can't use instead of failing, so the Bot API never returns it.

### `InvalidAmountOfGramCentsSpecified` { #InvalidAmountOfGramCentsSpecified }

Error (tgforge.errors).

```python
class InvalidAmountOfGramCentsSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid amount of gram cents specified”: Telegram sends “Bad Request: invalid amount of Gram cents specified” (the error catalogue).

Hint: The SuggestedPostPrice with currency="TON" in suggested_post_parameters has an amount outside the range Telegram allows for suggested posts: pass the price in nanograms within the range its amount documents, or leave price out for an unpaid post.

What to do: The SuggestedPostPrice with currency="TON" in suggested_post_parameters has an amount outside the range Telegram allows for suggested posts: pass the price in nanograms within the range its amount documents, or leave price out for an unpaid post.

### `InvalidAmountOfTelegramStarsSpecified` { #InvalidAmountOfTelegramStarsSpecified }

Error (tgforge.errors).

```python
class InvalidAmountOfTelegramStarsSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid amount of telegram stars specified”: Telegram sends “Bad Request: invalid amount of Telegram Stars specified” (the error catalogue).

Hint: The SuggestedPostPrice with currency="XTR" in suggested_post_parameters has an amount outside the range Telegram allows for suggested posts: pass the price in Telegram Stars within the range its amount documents, or leave price out for an unpaid post.

What to do: The SuggestedPostPrice with currency="XTR" in suggested_post_parameters has an amount outside the range Telegram allows for suggested posts: pass the price in Telegram Stars within the range its amount documents, or leave price out for an unpaid post.

### `InvalidAmountOfTelegramStarsToTransferSpecified` { #InvalidAmountOfTelegramStarsToTransferSpecified }

Error (tgforge.errors).

```python
class InvalidAmountOfTelegramStarsToTransferSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid amount of telegram stars to transfer specified”: Telegram sends “Bad Request: invalid amount of Telegram Stars to transfer specified” (the error catalogue).

Hint: transfer_business_account_stars got a star_count below 1 (0, negative or none): pass a positive number of Telegram Stars within the method's documented range.

What to do: transfer_business_account_stars got a star_count below 1 (0, negative or none): pass a positive number of Telegram Stars within the method's documented range.

### `InvalidAudioFileIdentifierSpecified` { #InvalidAudioFileIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidAudioFileIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid audio file identifier specified”: Telegram sends “Bad Request: invalid audio file identifier specified” (the error catalogue).

Hint: tdlib got music for a story that is not an audio file on Telegram's servers; the Bot API server adds no music to the stories it posts, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got music for a story that is not an audio file on Telegram's servers; the Bot API server adds no music to the stories it posts, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidBackgroundColorSpecified` { #InvalidBackgroundColorSpecified }

Error (tgforge.errors).

```python
class InvalidBackgroundColorSpecified(CantParseInputStoryArea)
```

`error_code` 400 with a description containing “can't parse inputstoryarea: …invalid background color specified”, the text of [`CantParseInputStoryArea`](#CantParseInputStoryArea) around “Bad Request: invalid background color specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The background_color of a StoryAreaTypeWeather (areas of post_story or edit_story) is negative or above 0xFFFFFFFF: pass the ARGB color as an int in 0-0xFFFFFFFF, such as 0xFF2196F3.

What to do: The background_color of a StoryAreaTypeWeather (areas of post_story or edit_story) is negative or above 0xFFFFFFFF: pass the ARGB color as an int in 0-0xFFFFFFFF, such as 0xFF2196F3.

### `InvalidBasicGroupIdentifier` { #InvalidBasicGroupIdentifier }

Error (tgforge.errors).

```python
class InvalidBasicGroupIdentifier(BadRequest)
```

`error_code` 400 with a description containing “invalid basic group identifier”: Telegram sends “Bad Request: invalid basic group identifier” (the error catalogue).

Hint: tdlib got a basic group id that is not a valid one: pass a basic group's chat_id exactly as an update gave it, never one made by hand, and after an upgrade the supergroup's chat_id.

What to do: tdlib got a basic group id that is not a valid one: pass a basic group's chat_id exactly as an update gave it, never one made by hand, and after an upgrade the supergroup's chat_id.

### `InvalidBotUserIdSpecified` { #InvalidBotUserIdSpecified }

Error (tgforge.errors).

```python
class InvalidBotUserIdSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid bot_user_id specified”: Telegram sends “Bad Request: invalid bot_user_id specified” (the error catalogue).

Hint: tdlib got a login_url button with an invalid bot user id; the Bot API server sets it from login_url.bot_username only after finding that bot (an unknown username fails with "bot … not found"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a login_url button with an invalid bot user id; the Bot API server sets it from login_url.bot_username only after finding that bot (an unknown username fails with "bot … not found"), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidBotUserIdentifierSpecified` { #InvalidBotUserIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidBotUserIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid bot user identifier specified”: Telegram sends “Bad Request: invalid bot user identifier specified” (the error catalogue).

Hint: tdlib got another bot's user id to change or read the name, the descriptions or the settings of; the Bot API server always passes the bot's own id (set_my_name, set_my_description, set_my_settings, …), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got another bot's user id to change or read the name, the descriptions or the settings of; the Bot API server always passes the bot's own id (set_my_name, set_my_description, set_my_settings, …), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidCacheTimeSpecified` { #InvalidCacheTimeSpecified }

Error (tgforge.errors).

```python
class InvalidCacheTimeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid cache time specified”: Telegram sends “Bad Request: invalid cache time specified” (the error catalogue).

Hint: The cache_time of edit_shared_widget_data is outside 5-3600 seconds: pass a value in that range, or leave it out to keep the current one.

What to do: The cache_time of edit_shared_widget_data is outside 5-3600 seconds: pass a value in that range, or leave it out to keep the current one.

### `InvalidChatIdSpecified` { #InvalidChatIdSpecified }

Error (tgforge.errors).

```python
class InvalidChatIdSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid chat_id specified”: Telegram sends “Bad Request: invalid chat_id specified” (the error catalogue).

Hint: chat_id of get_chat_menu_button or set_chat_menu_button is 0, negative or no integer: these methods take a private chat only, given by the user's id (a positive int, such as message.from_user.id), never a group's or a channel's id or a @username. Leave chat_id out for the bot's default menu button.

What to do: chat_id of get_chat_menu_button or set_chat_menu_button is 0, negative or no integer: these methods take a private chat only, given by the user's id (a positive int, such as message.from_user.id), never a group's or a channel's id or a @username. Leave chat_id out for the bot's default menu button.

### `InvalidChatIdentifierSpecified` { #InvalidChatIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidChatIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid chat identifier specified”: Telegram sends “Bad Request: invalid chat identifier specified” (the error catalogue).

Hint: tdlib got a chat id that is not a valid one (such as 0): pass every chat id, a sender_chat_id included, exactly as an update gave it, never one made by hand.

What to do: tdlib got a chat id that is not a valid one (such as 0): pass every chat id, a sender_chat_id included, exactly as an update gave it, never one made by hand.

### `InvalidCommunityIdentifier` { #InvalidCommunityIdentifier }

Error (tgforge.errors).

```python
class InvalidCommunityIdentifier(BadRequest)
```

`error_code` 400 with a description containing “invalid community identifier”: Telegram sends “Bad Request: invalid community identifier” (the error catalogue).

Hint: tdlib got a community id that is no valid one; communities are read and managed only by user accounts (tdlib refuses a bot's community requests first), so the Bot API never returns it.

What to do: tdlib got a community id that is no valid one; communities are read and managed only by user accounts (tdlib refuses a bot's community requests first), so the Bot API never returns it.

### `InvalidCorrectOptionIdentifierSpecified` { #InvalidCorrectOptionIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidCorrectOptionIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid correct option identifier specified”: Telegram sends “Bad Request: invalid correct option identifier specified” (the error catalogue).

Hint: An item of correct_option_ids of send_poll (a quiz) is a JSON number that is no 32-bit integer: a float such as 1.0 or 0.5, or a number out of range. Pass the 0-based int positions of the correct options, such as \[0\].

What to do: An item of correct_option_ids of send_poll (a quiz) is a JSON number that is no 32-bit integer: a float such as 1.0 or 0.5, or a number out of range. Pass the 0-based int positions of the correct options, such as \[0\].

### `InvalidCountryCodeSpecified` { #InvalidCountryCodeSpecified }

Error (tgforge.errors).

```python
class InvalidCountryCodeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid country code specified”: Telegram sends “Bad Request: invalid country code specified” (the error catalogue).

Hint: An item of send_poll's country_codes is not a two-letter ISO 3166-1 alpha-2 code: use codes such as "DE" or "US", and "FT" for voters with anonymous numbers.

What to do: An item of send_poll's country_codes is not a two-letter ISO 3166-1 alpha-2 code: use codes such as "DE" or "US", and "FT" for voters with anonymous numbers.

### `InvalidCustomEmojiIdentifierSpecified` { #InvalidCustomEmojiIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidCustomEmojiIdentifierSpecified(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: invalid custom emoji identifier specified”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: invalid custom emoji identifier specified”, or that text alone (the error catalogue).

Hint: The custom emoji id is not a number Telegram knows: take custom_emoji_id from a received message entity or a sticker of a custom emoji set, as a string of digits.

What to do: The custom emoji id is not a number Telegram knows: take custom_emoji_id from a received message entity or a sticker of a custom emoji set, as a string of digits.

### `InvalidDateFormatUsed` { #InvalidDateFormatUsed }

Error (tgforge.errors).

```python
class InvalidDateFormatUsed(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: invalid date format used”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: invalid date format used”, or that text alone (the error catalogue).

Hint: The format attribute of a &lt;tg-time> tag in a text with parse_mode="HTML" is neither "r" nor "R" (relative time) nor made only of the letters t, T, d, D, w and W: fix it, or leave it out.

What to do: The format attribute of a &lt;tg-time> tag in a text with parse_mode="HTML" is neither "r" nor "R" (relative time) nor made only of the letters t, T, d, D, w and W: fix it, or leave it out.

### `InvalidDateSpecified` { #InvalidDateSpecified }

Error (tgforge.errors).

```python
class InvalidDateSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid date specified”: Telegram sends “Bad Request: invalid date specified” (the error catalogue).

Hint: unix_time of a "date_time" MessageEntity or of a RichTextDateTime is 0 or negative: pass the Unix time the text stands for, a positive number of seconds.

What to do: unix_time of a "date_time" MessageEntity or of a RichTextDateTime is 0 or negative: pass the Unix time the text stands for, a positive number of seconds.

### `InvalidDateTimeFormatSpecified` { #InvalidDateTimeFormatSpecified }

Error (tgforge.errors).

```python
class InvalidDateTimeFormatSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid date-time format specified”: Telegram sends “Bad Request: invalid date-time format specified” (the error catalogue).

Hint: The date_time_format of a RichTextDateTime in quote_rich_texts of the reply_parameters is neither "r" nor "R" (a relative time) and holds a character other than t, T, d, D, w and W: pass "r", "R" or such letters, as the Bot API docs' date-time entity formatting describes. The same date_time_format of a date_time MessageEntity, or of a RichTextDateTime in a block of an InputRichMessage, comes inside "Can't parse MessageEntity: …" or another object's "Can't parse …: …" text, which raises that object's class.

What to do: The date_time_format of a RichTextDateTime in quote_rich_texts of the reply_parameters is neither "r" nor "R" (a relative time) and holds a character other than t, T, d, D, w and W: pass "r", "R" or such letters, as the Bot API docs' date-time entity formatting describes. The same date_time_format of a date_time MessageEntity, or of a RichTextDateTime in a block of an InputRichMessage, comes inside "Can't parse MessageEntity: …" or another object's "Can't parse …: …" text, which raises that object's class.

### `InvalidFileHttpUrlSpecified` { #InvalidFileHttpUrlSpecified }

Error (tgforge.errors).

```python
class InvalidFileHttpUrlSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid file http url specified: ”: Telegram sends “Bad Request: invalid file HTTP URL specified: …” (the error catalogue).

Hint: A str given as a file that is not a file_id is read as an HTTP URL, and this one could not be parsed (the text after the colon says why), often a local path passed as a str: wrap a local file in InputFile(path), or pass a full http:// or https:// URL.

What to do: A str given as a file that is not a file_id is read as an HTTP URL, and this one could not be parsed (the text after the colon says why), often a local path passed as a str: wrap a local file in InputFile(path), or pass a full http:// or https:// URL.

### `InvalidFileId` { #InvalidFileId }

Error (tgforge.errors).

```python
class InvalidFileId(BadRequest)
```

`error_code` 400 with a description containing “invalid file_id”: Telegram sends “Bad Request: invalid file_id” (the error catalogue).

Hint: The file_id given to get_file could not be resolved to a file (get_file answers so whatever tdlib's reason was): pass a file_id this bot received in an update, unchanged; file_ids are per bot, and a file_unique_id is no file_id.

What to do: The file_id given to get_file could not be resolved to a file (get_file answers so whatever tdlib's reason was): pass a file_id this bot received in an update, unchanged; file_ids are per bot, and a file_unique_id is no file_id.

### `InvalidForumTopicIdentifierSpecified` { #InvalidForumTopicIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidForumTopicIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid forum topic identifier specified”: Telegram sends “Bad Request: invalid forum topic identifier specified” (the error catalogue).

Hint: tdlib got a forum topic id that is no valid one: pass message_thread_id exactly as ForumTopic.message_thread_id or a topic message gave it, never one made by hand.

What to do: tdlib got a forum topic id that is no valid one: pass message_thread_id exactly as ForumTopic.message_thread_id or a topic message gave it, never one made by hand.

### `InvalidGiftIdentifierSpecified` { #InvalidGiftIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidGiftIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid gift identifier specified”: Telegram sends “Bad Request: invalid gift identifier specified” (the error catalogue).

Hint: owned_gift_id (of convert_gift_to_stars, delete_business_account_gift, upgrade_gift or transfer_gift) is empty, not in the form Telegram gives it, or names a gift of a chat the bot can't access: pass it exactly as get_business_account_gifts (OwnedGiftRegular, OwnedGiftUnique) or a GiftInfo / UniqueGiftInfo gave it.

What to do: owned_gift_id (of convert_gift_to_stars, delete_business_account_gift, upgrade_gift or transfer_gift) is empty, not in the form Telegram gives it, or names a gift of a chat the bot can't access: pass it exactly as get_business_account_gifts (OwnedGiftRegular, OwnedGiftUnique) or a GiftInfo / UniqueGiftInfo gave it.

### `InvalidHorizontalAlignmentSpecified` { #InvalidHorizontalAlignmentSpecified }

Error (tgforge.errors).

```python
class InvalidHorizontalAlignmentSpecified(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …invalid horizontal alignment specified”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: invalid horizontal alignment specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The align of a RichBlockTableCell, or of an InputRichBlockButtons, in a block of an InputRichMessage is none of "left", "center" and "right" (the Bot API server compares them case-sensitively): pass one of them. A table cell's text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: The align of a RichBlockTableCell, or of an InputRichBlockButtons, in a block of an InputRichMessage is none of "left", "center" and "right" (the Bot API server compares them case-sensitively): pass one of them. A table cell's text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `InvalidIconColorSpecified` { #InvalidIconColorSpecified }

Error (tgforge.errors).

```python
class InvalidIconColorSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid icon color specified”: Telegram sends “Bad Request: invalid icon color specified” (the error catalogue).

Hint: create_forum_topic got an icon_color that is negative or above 16777215 (0xFFFFFF), not an RGB colour: pass one of 7322096 (0x6FB9F0), 16766590 (0xFFD67E), 13338331 (0xCB86DB), 9367192 (0x8EEE98), 16749490 (0xFF93B2) or 16478047 (0xFB6F5F), or leave it out.

What to do: create_forum_topic got an icon_color that is negative or above 16777215 (0xFFFFFF), not an RGB colour: pass one of 7322096 (0x6FB9F0), 16766590 (0xFFD67E), 13338331 (0xCB86DB), 9367192 (0x8EEE98), 16749490 (0xFF93B2) or 16478047 (0xFB6F5F), or leave it out.

### `InvalidInlineMessageContentSpecified` { #InvalidInlineMessageContentSpecified }

Error (tgforge.errors).

```python
class InvalidInlineMessageContentSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid inline message content specified”: Telegram sends “Bad Request: invalid inline message content specified” (the error catalogue).

Hint: The rich_message of an InputRichMessageContent uses media that is not on Telegram's servers yet (given by HTTP URL, or a new upload): a rich message sent as an inline query result may use only previously uploaded files, so give each InputRichMessageMedia the file_id of a file the bot already sent or received.

What to do: The rich_message of an InputRichMessageContent uses media that is not on Telegram's servers yet (given by HTTP URL, or a new upload): a rich message sent as an inline query result may use only previously uploaded files, so give each InputRichMessageMedia the file_id of a file the bot already sent or received.

### `InvalidInlineMessageIdentifierSpecified` { #InvalidInlineMessageIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidInlineMessageIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid inline message identifier specified”: Telegram sends “Bad Request: invalid inline message identifier specified” (the error catalogue).

Hint: The inline_message_id is not one Telegram issued: pass it exactly as received (ChosenInlineResult, CallbackQuery, SentWebAppMessage or SentGuestMessage .inline_message_id) to edit_message_text, edit_message_media, set_game_score or another method taking inline_message_id; for a message in a chat, pass chat_id and message_id instead.

What to do: The inline_message_id is not one Telegram issued: pass it exactly as received (ChosenInlineResult, CallbackQuery, SentWebAppMessage or SentGuestMessage .inline_message_id) to edit_message_text, edit_message_media, set_game_score or another method taking inline_message_id; for a message in a chat, pass chat_id and message_id instead.

### `InvalidLanguageCodeSpecified` { #InvalidLanguageCodeSpecified }

Error (tgforge.errors).

```python
class InvalidLanguageCodeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid language code specified”: Telegram sends “Bad Request: invalid language code specified” (the error catalogue).

Hint: language_code of set_my_commands, delete_my_commands, get_my_commands or one of the set_my_name / get_my_name, set_my_description / get_my_description, set_my_short_description / get_my_short_description methods must be empty or exactly two lowercase English letters (an ISO 639-1 code such as "en" or "uk"): "EN", "en-US" or "eng" are refused.

What to do: language_code of set_my_commands, delete_my_commands, get_my_commands or one of the set_my_name / get_my_name, set_my_description / get_my_description, set_my_short_description / get_my_short_description methods must be empty or exactly two lowercase English letters (an ISO 639-1 code such as "en" or "uk"): "EN", "en-US" or "eng" are refused.

### `InvalidListItemTypeSpecified` { #InvalidListItemTypeSpecified }

Error (tgforge.errors).

```python
class InvalidListItemTypeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid list item type specified”: Telegram sends “Bad Request: invalid list item type specified” (the error catalogue).

Hint: type of an InputRichBlockListItem of a rich message is none of "a", "A", "i", "I" and "1": pass one of them for an ordered list, or leave it out for an unordered one.

What to do: type of an InputRichBlockListItem of a rich message is none of "a", "A", "i", "I" and "1": pass one of them for an ordered list, or leave it out for an unordered one.

### `InvalidLiveLocationSpecified` { #InvalidLiveLocationSpecified }

Error (tgforge.errors).

```python
class InvalidLiveLocationSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid live location specified”: Telegram sends “Bad Request: invalid live location specified” (the error catalogue).

Hint: The live location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location, InputLocationMessageContent or InlineQueryResultLocation with a live_period, or edit_message_live_location).

What to do: The live location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location, InputLocationMessageContent or InlineQueryResultLocation with a live_period, or edit_message_live_location).

### `InvalidLocalPrefixSize` { #InvalidLocalPrefixSize }

Error (tgforge.errors).

```python
class InvalidLocalPrefixSize(BadRequest)
```

`error_code` 400 with a description containing “invalid local prefix size”: Telegram sends “Bad Request: invalid local prefix size” (the error catalogue).

Hint: Only tdlib's setFileGenerationProgress gives this (a generated part's size below 0), which the Bot API server never calls, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: Only tdlib's setFileGenerationProgress gives this (a generated part's size below 0), which the Bot API server never calls, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidLocationSpecified` { #InvalidLocationSpecified }

Error (tgforge.errors).

```python
class InvalidLocationSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid location specified”: Telegram sends “Bad Request: invalid location specified” (the error catalogue).

Hint: The location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location, InputLocationMessageContent, InputMediaLocation, or the location of an InputRichBlockMap).

What to do: The location's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_location, InputLocationMessageContent, InputMediaLocation, or the location of an InputRichBlockMap).

### `InvalidMapPropertiesSpecified` { #InvalidMapPropertiesSpecified }

Error (tgforge.errors).

```python
class InvalidMapPropertiesSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid map properties specified”: Telegram sends “Bad Request: invalid map properties specified” (the error catalogue).

Hint: An InputRichBlockMap of a rich message has a zoom outside 0-24, a negative width or height, a width or height above 10000, a width and height above 10000 together, or one of them more than 20 times the other (a width with no height, or a height with no width, counts as such): pass values within those rules, or leave width and height out.

What to do: An InputRichBlockMap of a rich message has a zoom outside 0-24, a negative width or height, a width or height above 10000, a width and height above 10000 together, or one of them more than 20 times the other (a width with no height, or a height with no width, counts as such): pass values within those rules, or leave width and height out.

### `InvalidMaxTipAmountOfCurrencySpecified` { #InvalidMaxTipAmountOfCurrencySpecified }

Error (tgforge.errors).

```python
class InvalidMaxTipAmountOfCurrencySpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid max_tip_amount of the currency specified”: Telegram sends “Bad Request: invalid max_tip_amount of the currency specified” (the error catalogue).

Hint: The max_tip_amount of send_invoice, create_invoice_link or an InputInvoiceMessageContent is negative or over 999999999999: pass a positive amount in the smallest units of the currency (145 for US$ 1.45), or leave it out (always for payments in Telegram Stars, which take no tips).

What to do: The max_tip_amount of send_invoice, create_invoice_link or an InputInvoiceMessageContent is negative or over 999999999999: pass a positive amount in the smallest units of the currency (145 for US$ 1.45), or leave it out (always for payments in Telegram Stars, which take no tips).

### `InvalidMediaPriceSpecified` { #InvalidMediaPriceSpecified }

Error (tgforge.errors).

```python
class InvalidMediaPriceSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid media price specified”: Telegram sends “Bad Request: invalid media price specified” (the error catalogue).

Hint: send_paid_media got a star_count that is missing, zero or negative, or over 1000000: pass the price in Telegram Stars within the range its star_count documents.

What to do: send_paid_media got a star_count that is missing, zero or negative, or over 1000000: pass the price in Telegram Stars within the range its star_count documents.

### `InvalidMediaTimestampSpecified` { #InvalidMediaTimestampSpecified }

Error (tgforge.errors).

```python
class InvalidMediaTimestampSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid media timestamp specified”: Telegram sends “Bad Request: invalid media timestamp specified” (the error catalogue).

Hint: tdlib got a media timestamp entity (a link to a moment of the replied video or audio) with a negative time; the Bot API server builds no such entity from entities, and tdlib's parse modes never make a negative one, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a media timestamp entity (a link to a moment of the replied video or audio) with a negative time; the Bot API server builds no such entity from entities, and tdlib's parse modes never make a negative one, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidMessageContentSelfDestructTimeSpecified` { #InvalidMessageContentSelfDestructTimeSpecified }

Error (tgforge.errors).

```python
class InvalidMessageContentSelfDestructTimeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid message content self-destruct time specified”: Telegram sends “Bad Request: invalid message content self-destruct time specified” (the error catalogue).

Hint: tdlib got a self-destruct time outside 1-60 seconds for a message's media; the Bot API server sets no self-destruct timer on what a bot sends, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a self-destruct time outside 1-60 seconds for a message's media; the Bot API server sets no self-destruct timer on what a bot sends, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidMessageContentSpecified` { #InvalidMessageContentSpecified }

Error (tgforge.errors).

```python
class InvalidMessageContentSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid message content specified”: Telegram sends “Bad Request: invalid message content specified” (the error catalogue).

Hint: An inline message (inline_message_id) was edited with a file not on Telegram's servers yet: edit_message_media takes a file_id or an HTTP URL there, never a new upload, and the rich_message of edit_message_text only previously uploaded files (by file_id).

What to do: An inline message (inline_message_id) was edited with a file not on Telegram's servers yet: edit_message_media takes a file_id or an HTTP URL there, never a new upload, and the rich_message of edit_message_text only previously uploaded files (by file_id).

### `InvalidMessageContentType` { #InvalidMessageContentType }

Error (tgforge.errors).

```python
class InvalidMessageContentType(BadRequest)
```

`error_code` 400 with a description containing “invalid message content type”: Telegram sends “Bad Request: invalid message content type” (the error catalogue).

Hint: tdlib got an album item of a kind an album can't hold; the Bot API server refuses such items of send_media_group itself first (only InputMediaAudio, InputMediaDocument, InputMediaLivePhoto, InputMediaPhoto and InputMediaVideo pass), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an album item of a kind an album can't hold; the Bot API server refuses such items of send_media_group itself first (only InputMediaAudio, InputMediaDocument, InputMediaLivePhoto, InputMediaPhoto and InputMediaVideo pass), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidMessageIdentifier` { #InvalidMessageIdentifier }

Error (tgforge.errors).

```python
class InvalidMessageIdentifier(BadRequest)
```

`error_code` 400 with a description containing “invalid message identifier”: Telegram sends “Bad Request: invalid message identifier” (the error catalogue).

Hint: tdlib got a message identifier no message can have; the Bot API server turns message_id into tdlib's identifier itself and refuses one it can't, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a message identifier no message can have; the Bot API server turns message_id into tdlib's identifier itself and refuses one it can't, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidMessageIdentifierSpecified` { #InvalidMessageIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidMessageIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid message identifier specified”: Telegram sends “Bad Request: invalid message identifier specified” (the error catalogue).

Hint: A message_id of the request is not a valid message identifier: pass message_id exactly as a Message the bot received gave it (a positive int), never a computed one.

What to do: A message_id of the request is not a valid message identifier: pass message_id exactly as a Message the bot received gave it (a positive int), never a computed one.

### `InvalidMessageRepeatPeriodSpecified` { #InvalidMessageRepeatPeriodSpecified }

Error (tgforge.errors).

```python
class InvalidMessageRepeatPeriodSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid message repeat period specified”: Telegram sends “Bad Request: invalid message repeat period specified” (the error catalogue).

Hint: tdlib got a repeat period for a scheduled message; the Bot API server sends every message without a schedule, so a bot sees this only from a modified Bot API server; ask its operator. To repeat a message, send it from a periodic job of your own.

What to do: tdlib got a repeat period for a scheduled message; the Bot API server sends every message without a schedule, so a bot sees this only from a modified Bot API server; ask its operator. To repeat a message, send it from a periodic job of your own.

### `InvalidMessageSpecified` { #InvalidMessageSpecified }

Error (tgforge.errors).

```python
class InvalidMessageSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid message specified”: Telegram sends “Bad Request: invalid message specified” (the error catalogue).

Hint: tdlib refused the message of a request only user accounts make (opening a rich message in full, clicking or reporting a sponsored message); tdlib refuses them to a bot first, so no Bot API method is known to cause it.

What to do: tdlib refused the message of a request only user accounts make (opening a rich message in full, clicking or reporting a sponsored message); tdlib refuses them to a bot first, so no Bot API method is known to cause it.

### `InvalidMessageThreadIdentifierSpecified` { #InvalidMessageThreadIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidMessageThreadIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid message thread identifier specified”: Telegram sends “Bad Request: invalid message thread identifier specified” (the error catalogue).

Hint: tdlib got a message thread id that is not valid; the Bot API server checks message_thread_id first (a wrong one gets MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a message thread id that is not valid; the Bot API server checks message_thread_id first (a wrong one gets MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidNumberOfColorsSpecified` { #InvalidNumberOfColorsSpecified }

Error (tgforge.errors).

```python
class InvalidNumberOfColorsSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid number of colors specified”: Telegram sends “Bad Request: invalid number of colors specified” (the error catalogue).

Hint: tdlib got a chat or profile photo made from a sticker, on a freeform gradient of other than 3 or 4 colors; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a chat or profile photo made from a sticker, on a freeform gradient of other than 3 or 4 colors; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidNumberOfPaidMediaSpecified` { #InvalidNumberOfPaidMediaSpecified }

Error (tgforge.errors).

```python
class InvalidNumberOfPaidMediaSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid number of paid media specified”: Telegram sends “Bad Request: invalid number of paid media specified” (the error catalogue).

Hint: The media of send_paid_media is an empty list or holds more than 10 items: pass 1-10 InputPaidMedia items, and send the rest with another call.

What to do: The media of send_paid_media is an empty list or holds more than 10 items: pass 1-10 InputPaidMedia items, and send the rest with another call.

### `InvalidPaidMediaFileSpecified` { #InvalidPaidMediaFileSpecified }

Error (tgforge.errors).

```python
class InvalidPaidMediaFileSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid paid media file specified”: Telegram sends “Bad Request: invalid paid media file specified” (the error catalogue).

Hint: Telegram's servers refused a paid media item of send_paid_media as unusable (EXTENDED_MEDIA_INVALID): give only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

What to do: Telegram's servers refused a paid media item of send_paid_media as unusable (EXTENDED_MEDIA_INVALID): give only InputPaidMediaPhoto, InputPaidMediaLivePhoto and InputPaidMediaVideo items whose media is a photo or a video of that kind.

### `InvalidPollMediaContentSpecified` { #InvalidPollMediaContentSpecified }

Error (tgforge.errors).

```python
class InvalidPollMediaContentSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid poll media content specified”: Telegram sends “Bad Request: invalid poll media content specified” (the error catalogue).

Hint: tdlib got media of a kind a poll can't carry as the media or explanation_media of send_poll; the Bot API server rejects such types itself ("Failed to parse InputPollMedia: …"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got media of a kind a poll can't carry as the media or explanation_media of send_poll; the Bot API server rejects such types itself ("Failed to parse InputPollMedia: …"), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidPollOptionMediaContentSpecified` { #InvalidPollOptionMediaContentSpecified }

Error (tgforge.errors).

```python
class InvalidPollOptionMediaContentSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid poll option media content specified”: Telegram sends “Bad Request: invalid poll option media content specified” (the error catalogue).

Hint: tdlib got media of a kind a poll option can't carry as the media of an InputPollOption; the Bot API server rejects such types itself ("Failed to parse poll option media: …"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got media of a kind a poll option can't carry as the media of an InputPollOption; the Bot API server rejects such types itself ("Failed to parse poll option media: …"), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidPostSendDateSpecified` { #InvalidPostSendDateSpecified }

Error (tgforge.errors).

```python
class InvalidPostSendDateSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid post send date specified”: Telegram sends “Bad Request: invalid post send date specified” (the error catalogue).

Hint: SuggestedPostParameters.send_date is negative: give a Unix timestamp in seconds (the Bot API documents 300 seconds to 30 days ahead), or leave it out so that the approver picks the time.

What to do: SuggestedPostParameters.send_date is negative: give a Unix timestamp in seconds (the Bot API documents 300 seconds to 30 days ahead), or leave it out so that the approver picks the time.

### `InvalidPriceForPaidMessageSpecified` { #InvalidPriceForPaidMessageSpecified }

Error (tgforge.errors).

```python
class InvalidPriceForPaidMessageSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid price for paid message specified”: Telegram sends “Bad Request: invalid price for paid message specified” (the error catalogue).

Hint: tdlib got a Stars price outside 0-1000000 for sending a message; the Bot API server passes such a price only for user accounts or when resending messages, never for a bot's send, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a Stars price outside 0-1000000 for sending a message; the Bot API server passes such a price only for user accounts or when resending messages, never for a bot's send, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidPriceForPaidMessagesSpecified` { #InvalidPriceForPaidMessagesSpecified }

Error (tgforge.errors).

```python
class InvalidPriceForPaidMessagesSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid price for paid messages specified”: Telegram sends “Bad Request: invalid price for paid messages specified” (the error catalogue).

Hint: tdlib got a Stars price for several messages sent at once that does not fit their count; the Bot API server passes such a price only for user accounts or when resending messages, never for a bot's send, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a Stars price for several messages sent at once that does not fit their count; the Bot API server passes such a price only for user accounts or when resending messages, never for a bot's send, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidProfilePhotoIdentifierSpecified` { #InvalidProfilePhotoIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidProfilePhotoIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid profile photo identifier specified”: Telegram sends “Bad Request: invalid profile photo identifier specified” (the error catalogue).

Hint: tdlib got a previous profile photo as a chat's new photo and could not use that photo's file; set_chat_photo takes only a new upload (a file_id or URL gets "Photo must be uploaded as an InputFile" first), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a previous profile photo as a chat's new photo and could not use that photo's file; set_chat_photo takes only a new upload (a file_id or URL gets "Photo must be uploaded as an InputFile" first), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidProfilePhotoTypeSpecified` { #InvalidProfilePhotoTypeSpecified }

Error (tgforge.errors).

```python
class InvalidProfilePhotoTypeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid profile photo type specified”: Telegram sends “Bad Request: invalid profile photo type specified” (the error catalogue).

Hint: The type of photo of set_my_profile_photo or set_business_account_profile_photo is neither "static" nor "animated". InputProfilePhotoStatic and InputProfilePhotoAnimated send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them.

What to do: The type of photo of set_my_profile_photo or set_business_account_profile_photo is neither "static" nor "animated". InputProfilePhotoStatic and InputProfilePhotoAnimated send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them.

### `InvalidProfileTabSpecifiedForChat` { #InvalidProfileTabSpecifiedForChat }

Error (tgforge.errors).

```python
class InvalidProfileTabSpecifiedForChat(BadRequest)
```

`error_code` 400 with a description containing “invalid profile tab specified for the chat”: Telegram sends “Bad Request: invalid profile tab specified for the chat” (the error catalogue).

Hint: tdlib got a profile tab this chat can't show; only user accounts choose the tabs of a profile and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a profile tab this chat can't show; only user accounts choose the tabs of a profile and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `InvalidQueryResultSpecified` { #InvalidQueryResultSpecified }

Error (tgforge.errors).

```python
class InvalidQueryResultSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid query result specified”: Telegram sends “Bad Request: invalid query result specified” (the error catalogue).

Hint: result of answer_chat_join_request_query is none of "approve", "decline" and "queue" (the Bot API server ignores their case and surrounding spaces): pass one of them.

What to do: result of answer_chat_join_request_query is none of "approve", "decline" and "queue" (the Bot API server ignores their case and surrounding spaces): pass one of them.

### `InvalidRandomId` { #InvalidRandomId }

Error (tgforge.errors).

```python
class InvalidRandomId(BadRequest)
```

`error_code` 400 with a description containing “invalid random_id”: Telegram sends “Bad Request: invalid random_id” (the error catalogue).

Hint: Only an incoming secret chat message with a zero random_id gives this, inside tdlib and not as the answer to any request (bots have no secret chats), so the Bot API never returns it.

What to do: Only an incoming secret chat message with a zero random_id gives this, inside tdlib and not as the answer to any request (bots have no secret chats), so the Bot API never returns it.

### `InvalidReactionTypeSpecified` { #InvalidReactionTypeSpecified }

Error (tgforge.errors).

```python
class InvalidReactionTypeSpecified(CantParseReactionType)
```

`error_code` 400 with a description containing “can't parse reactiontype: …invalid reaction type specified”, the text of [`CantParseReactionType`](#CantParseReactionType) around “Bad Request: invalid reaction type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A ReactionType in reaction of set_message_reaction is not one a bot can set: the Bot API server takes only ReactionTypeEmoji and ReactionTypeCustomEmoji (so a ReactionTypePaid is refused), and tdlib refuses an empty emoji. Use ReactionTypeEmoji with one of the emoji the Bot API lists, or ReactionTypeCustomEmoji with the custom_emoji_id of an existing custom emoji. In a suggested reaction area of post_story or edit_story the same refusal comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea, the outermost wrapper.

What to do: A ReactionType in reaction of set_message_reaction is not one a bot can set: the Bot API server takes only ReactionTypeEmoji and ReactionTypeCustomEmoji (so a ReactionTypePaid is refused), and tdlib refuses an empty emoji. Use ReactionTypeEmoji with one of the emoji the Bot API lists, or ReactionTypeCustomEmoji with the custom_emoji_id of an existing custom emoji. In a suggested reaction area of post_story or edit_story the same refusal comes inside "Can't parse InputStoryArea: …" and raises CantParseInputStoryArea, the outermost wrapper.

### `InvalidReactionsSpecified` { #InvalidReactionsSpecified }

Error (tgforge.errors).

```python
class InvalidReactionsSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid reactions specified”: Telegram sends “Bad Request: invalid reactions specified” (the error catalogue).

Hint: Only tdlib's setChatAvailableReactions gives this (a reaction a chat can't allow); the Bot API server never sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: Only tdlib's setChatAvailableReactions gives this (a reaction a chat can't allow); the Bot API server never sets a chat's available reactions, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidReceiverUserIdSpecified` { #InvalidReceiverUserIdSpecified }

Error (tgforge.errors).

```python
class InvalidReceiverUserIdSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid receiver_user_id specified”: Telegram sends “Bad Request: invalid receiver_user_id specified” (the error catalogue).

Hint: receiver_user_id of edit_ephemeral_message_text, edit_ephemeral_message_media, edit_ephemeral_message_caption, edit_ephemeral_message_reply_markup or delete_ephemeral_message is missing, 0, negative or no integer: pass the id of the user who received the ephemeral message. A send method also reads a top-level receiver_user_id, which its docs don't list (only bot.call() sends it), with the same check: give the receiver in ephemeral_message_parameters instead, as EphemeralMessageParameters(receiver_user_id=user.id).

What to do: receiver_user_id of edit_ephemeral_message_text, edit_ephemeral_message_media, edit_ephemeral_message_caption, edit_ephemeral_message_reply_markup or delete_ephemeral_message is missing, 0, negative or no integer: pass the id of the user who received the ephemeral message. A send method also reads a top-level receiver_user_id, which its docs don't list (only bot.call() sends it), with the same check: give the receiver in ephemeral_message_parameters instead, as EphemeralMessageParameters(receiver_user_id=user.id).

### `InvalidRemoteFileIdentifier` { #InvalidRemoteFileIdentifier }

Error (tgforge.errors).

```python
class InvalidRemoteFileIdentifier(BadRequest)
```

`error_code` 400 with a description containing “invalid remote file identifier”: Telegram sends “Bad Request: invalid remote file identifier” (the error catalogue).

Hint: The file_id decodes, but its format version is one this Bot API server's tdlib does not know: pass a file_id this Bot API server itself gave (one from a newer server, e.g. the cloud one used with an older local server, is not taken), not cut or edited, or upload the file with InputFile.

What to do: The file_id decodes, but its format version is one this Bot API server's tdlib does not know: pass a file_id this Bot API server itself gave (one from a newer server, e.g. the cloud one used with an older local server, is not taken), not cut or edited, or upload the file with InputFile.

### `InvalidResultReceived` { #InvalidResultReceived }

Error (tgforge.errors).

```python
class InvalidResultReceived(BadRequest)
```

`error_code` 400 with a description containing “invalid result received”: Telegram sends “Bad Request: invalid result received” (the error catalogue).

Hint: tdlib could not find the new topic in Telegram's answer to create_forum_topic, yet the topic may exist: before creating it again, check for its forum_topic_created service message, so as not to make it twice.

What to do: tdlib could not find the new topic in Telegram's answer to create_forum_topic, yet the topic may exist: before creating it again, check for its forum_topic_created service message, so as not to make it twice.

### `InvalidRichMessageFileIdentifierSpecified` { #InvalidRichMessageFileIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidRichMessageFileIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid rich message file identifier specified”: Telegram sends “Bad Request: invalid rich message file identifier specified” (the error catalogue).

Hint: An InputRichMessageMedia.id is not usable: give each 1-64 characters of A-Z, a-z, 0-9, \_ and -, the same id as in the tg://photo?id= (video, document, audio) link of the html or markdown.

What to do: An InputRichMessageMedia.id is not usable: give each 1-64 characters of A-Z, a-z, 0-9, \_ and -, the same id as in the tg://photo?id= (video, document, audio) link of the html or markdown.

### `InvalidRichTextSpecified` { #InvalidRichTextSpecified }

Error (tgforge.errors).

```python
class InvalidRichTextSpecified(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …invalid rich text specified”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: invalid rich text specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A RichText is a number or a boolean: a RichText is a str, a list of RichText, or one of the RichText classes, such as RichTextBold(text="Note"). In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: A RichText is a number or a boolean: a RichText is a str, a list of RichText, or one of the RichText classes, such as RichTextBold(text="Note"). In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `InvalidSectionHeadingSizeSpecified` { #InvalidSectionHeadingSizeSpecified }

Error (tgforge.errors).

```python
class InvalidSectionHeadingSizeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid section heading size specified”: Telegram sends “Bad Request: invalid section heading size specified” (the error catalogue).

Hint: size of an InputRichBlockSectionHeading of a rich message is outside 1-6: pass 1 (the largest) to 6 (the smallest).

What to do: size of an InputRichBlockSectionHeading of a rich message is outside 1-6: pass 1 (the largest) to 6 (the smallest).

### `InvalidSendDateSpecified` { #InvalidSendDateSpecified }

Error (tgforge.errors).

```python
class InvalidSendDateSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid send date specified”: Telegram sends “Bad Request: invalid send date specified” (the error catalogue).

Hint: tdlib got a scheduled send date that is not valid; the Bot API server sends every message without a schedule (a suggested post's send_date takes another path), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a scheduled send date that is not valid; the Bot API server sends every message without a schedule (a suggested post's send_date takes another path), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidShareDenominatorSpecified` { #InvalidShareDenominatorSpecified }

Error (tgforge.errors).

```python
class InvalidShareDenominatorSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid share denominator specified”: Telegram sends “Bad Request: invalid share denominator specified” (the error catalogue).

Hint: inline_feedback_share_denominator of set_my_settings must be 1, 10, 100 or 1000 (the bot receives one chosen inline result out of that many), or 0 to stop receiving chosen inline results.

What to do: inline_feedback_share_denominator of set_my_settings must be 1, 10, 100 or 1000 (the bot receives one chosen inline result out of that many), or 0 to stop receiving chosen inline results.

### `InvalidStickerEmojis` { #InvalidStickerEmojis }

Error (tgforge.errors).

```python
class InvalidStickerEmojis(BadRequest)
```

`error_code` 400 with a description containing “invalid sticker emojis”: Telegram sends “Bad Request: invalid sticker emojis” (the error catalogue).

Hint: Telegram's servers refused an emoji of the sticker (STICKER_EMOJI_INVALID) that the Bot API server had accepted as a Unicode emoji: replace that emoji in the emoji_list of the InputSticker or of set_sticker_emoji_list.

What to do: Telegram's servers refused an emoji of the sticker (STICKER_EMOJI_INVALID) that the Bot API server had accepted as a Unicode emoji: replace that emoji in the emoji_list of the InputSticker or of set_sticker_emoji_list.

### `InvalidStickerFormatSpecified` { #InvalidStickerFormatSpecified }

Error (tgforge.errors).

```python
class InvalidStickerFormatSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid sticker format specified”: Telegram sends “Bad Request: invalid sticker format specified” (the error catalogue).

Hint: sticker_format of upload_sticker_file, or format of set_sticker_set_thumbnail, is none of "static", "animated" and "video" (the Bot API server compares them case-sensitively and also accepts "auto"; an empty format of set_sticker_set_thumbnail means "auto", an empty sticker_format of upload_sticker_file fails): pass one of them. The format of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: sticker_format of upload_sticker_file, or format of set_sticker_set_thumbnail, is none of "static", "animated" and "video" (the Bot API server compares them case-sensitively and also accepts "auto"; an empty format of set_sticker_set_thumbnail means "auto", an empty sticker_format of upload_sticker_file fails): pass one of them. The format of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `InvalidStickerSetNameIsSpecified` { #InvalidStickerSetNameIsSpecified }

Error (tgforge.errors).

```python
class InvalidStickerSetNameIsSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid sticker set name is specified”: Telegram sends “Bad Request: invalid sticker set name is specified” (the error catalogue).

Hint: Telegram refused the sticker set name (PACK_SHORT_NAME_INVALID): the name of create_new_sticker_set can contain only English letters, digits and underscores, must begin with a letter, can't contain consecutive underscores, must end in "\_by\_&lt;bot_username>" and is 1-64 characters long.

What to do: Telegram refused the sticker set name (PACK_SHORT_NAME_INVALID): the name of create_new_sticker_set can contain only English letters, digits and underscores, must begin with a letter, can't contain consecutive underscores, must end in "\_by\_&lt;bot_username>" and is 1-64 characters long.

### `InvalidStoryActivePeriodSpecified` { #InvalidStoryActivePeriodSpecified }

Error (tgforge.errors).

```python
class InvalidStoryActivePeriodSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid story active period specified”: Telegram sends “Bad Request: invalid story active period specified” (the error catalogue).

Hint: post_story or repost_story got an active_period other than 21600, 43200, 86400 or 172800 seconds (6, 12, 24 or 48 hours): pass one of these.

What to do: post_story or repost_story got an active_period other than 21600, 43200, 86400 or 172800 seconds (6, 12, 24 or 48 hours): pass one of these.

### `InvalidStoryAlbumIdentifierSpecified` { #InvalidStoryAlbumIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidStoryAlbumIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid story album identifier specified”: Telegram sends “Bad Request: invalid story album identifier specified” (the error catalogue).

Hint: tdlib got a story album identifier that is not valid; the Bot API server adds the stories it posts to no album, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a story album identifier that is not valid; the Bot API server adds the stories it posts to no album, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidStoryAreaTypeSpecified` { #InvalidStoryAreaTypeSpecified }

Error (tgforge.errors).

```python
class InvalidStoryAreaTypeSpecified(CantParseInputStoryArea)
```

`error_code` 400 with a description containing “can't parse inputstoryarea: …invalid story area type specified”, the text of [`CantParseInputStoryArea`](#CantParseInputStoryArea) around “Bad Request: invalid story area type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The type of a StoryArea (areas of post_story or edit_story) is an object whose type is none of "location", "suggested_reaction", "link", "weather" and "unique_gift". The StoryAreaType classes send their type themselves, so a hand-built dict was sent (bot.call()): pass one of them.

What to do: The type of a StoryArea (areas of post_story or edit_story) is an object whose type is none of "location", "suggested_reaction", "link", "weather" and "unique_gift". The StoryAreaType classes send their type themselves, so a hand-built dict was sent (bot.call()): pass one of them.

### `InvalidStoryContentTypeSpecified` { #InvalidStoryContentTypeSpecified }

Error (tgforge.errors).

```python
class InvalidStoryContentTypeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid story content type specified”: Telegram sends “Bad Request: invalid story content type specified” (the error catalogue).

Hint: The type of content of post_story or edit_story is neither "photo" nor "video". InputStoryContentPhoto and InputStoryContentVideo send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them.

What to do: The type of content of post_story or edit_story is neither "photo" nor "video". InputStoryContentPhoto and InputStoryContentVideo send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them.

### `InvalidStoryIdentifierSpecified` { #InvalidStoryIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidStoryIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid story identifier specified”: Telegram sends “Bad Request: invalid story identifier specified” (the error catalogue).

Hint: delete_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0): pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

What to do: delete_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0): pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

### `InvalidStoryToRepostSpecified` { #InvalidStoryToRepostSpecified }

Error (tgforge.errors).

```python
class InvalidStoryToRepostSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid story to repost specified”: Telegram sends “Bad Request: invalid story to repost specified” (the error catalogue).

Hint: repost_story's story can't be reposted as given: from_chat_id is not the chat of a user (the source business account) the bot can reach, or from_story_id is 0 or less. telegram-bot-api, the open-source Bot API server, reads that id from a parameter named story_id instead of the documented from_story_id; tgforge sends it under both names, so this error means a wrong from_chat_id or from_story_id: pass the source account's chat id and the id of a story the bot posted or reposted there, as post_story or repost_story returned it.

What to do: repost_story's story can't be reposted as given: from_chat_id is not the chat of a user (the source business account) the bot can reach, or from_story_id is 0 or less. telegram-bot-api, the open-source Bot API server, reads that id from a parameter named story_id instead of the documented from_story_id; tgforge sends it under both names, so this error means a wrong from_chat_id or from_story_id: pass the source account's chat id and the id of a story the bot posted or reposted there, as post_story or repost_story returned it.

### `InvalidSubscriptionPricingSpecified` { #InvalidSubscriptionPricingSpecified }

Error (tgforge.errors).

```python
class InvalidSubscriptionPricingSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid subscription pricing specified”: Telegram sends “Bad Request: invalid subscription pricing specified” (the error catalogue).

Hint: create_chat_subscription_invite_link got a subscription_period or subscription_price that is missing, zero or negative: pass subscription_period=2592000 (30 days) and a positive subscription_price.

What to do: create_chat_subscription_invite_link got a subscription_period or subscription_price that is missing, zero or negative: pass subscription_period=2592000 (30 days) and a positive subscription_price.

### `InvalidSuggestedPostPriceCurrencySpecified` { #InvalidSuggestedPostPriceCurrencySpecified }

Error (tgforge.errors).

```python
class InvalidSuggestedPostPriceCurrencySpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid suggested post price currency specified”: Telegram sends “Bad Request: invalid suggested post price currency specified” (the error catalogue).

Hint: The currency of the price of suggested_post_parameters is neither "XTR" nor "TON" (the Bot API server compares them case-sensitively): pass a SuggestedPostPrice with currency "XTR" and an amount in Telegram Stars, or "TON" and an amount in nanograms.

What to do: The currency of the price of suggested_post_parameters is neither "XTR" nor "TON" (the Bot API server compares them case-sensitively): pass a SuggestedPostPrice with currency "XTR" and an amount in Telegram Stars, or "TON" and an amount in nanograms.

### `InvalidSupergroupIdentifier` { #InvalidSupergroupIdentifier }

Error (tgforge.errors).

```python
class InvalidSupergroupIdentifier(BadRequest)
```

`error_code` 400 with a description containing “invalid supergroup identifier”: Telegram sends “Bad Request: invalid supergroup identifier” (the error catalogue).

Hint: tdlib got a supergroup or channel id that is not a valid one: pass the chat's id exactly as an update gave it (a supergroup's or channel's starts with -100), never one made by hand.

What to do: tdlib got a supergroup or channel id that is not a valid one: pass the chat's id exactly as an update gave it (a supergroup's or channel's starts with -100), never one made by hand.

### `InvalidTableCellColspanSpecified` { #InvalidTableCellColspanSpecified }

Error (tgforge.errors).

```python
class InvalidTableCellColspanSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid table cell colspan specified”: Telegram sends “Bad Request: invalid table cell colspan specified” (the error catalogue).

Hint: colspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of columns the cell spans, or leave it out for one.

What to do: colspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of columns the cell spans, or leave it out for one.

### `InvalidTableCellRowspanSpecified` { #InvalidTableCellRowspanSpecified }

Error (tgforge.errors).

```python
class InvalidTableCellRowspanSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid table cell rowspan specified”: Telegram sends “Bad Request: invalid table cell rowspan specified” (the error catalogue).

Hint: rowspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of rows the cell spans, or leave it out for one.

What to do: rowspan of a RichBlockTableCell of an InputRichBlockTable is negative: pass the number of rows the cell spans, or leave it out for one.

### `InvalidTgEmojiOrTgTimeUrlSpecified` { #InvalidTgEmojiOrTgTimeUrlSpecified }

Error (tgforge.errors).

```python
class InvalidTgEmojiOrTgTimeUrlSpecified(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: invalid tg://emoji or tg://time url specified”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: invalid tg://emoji or tg://time URL specified”, or that text alone (the error catalogue).

Hint: A tg://emoji or tg://time link is malformed: after "!", \[text\] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &format= and a format if needed), as valid numbers.

What to do: A tg://emoji or tg://time link is malformed: after "!", \[text\] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &format= and a format if needed), as valid numbers.

### `InvalidTopicIdentifierSpecified` { #InvalidTopicIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidTopicIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid topic identifier specified”: Telegram sends “Bad Request: invalid topic identifier specified” (the error catalogue).

Hint: tdlib got a forum topic id that is not valid for the message's topic; the Bot API server checks message_thread_id itself first (MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a forum topic id that is not valid for the message's topic; the Bot API server checks message_thread_id itself first (MessageThreadNotFound) and passes only valid ids, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvalidUserIdSpecified` { #InvalidUserIdSpecified }

Error (tgforge.errors).

```python
class InvalidUserIdSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid user_id specified”: Telegram sends “Bad Request: invalid user_id specified” (the error catalogue).

Hint: user_id of a method that takes one (ban_chat_member, get_chat_member, restrict_chat_member, promote_chat_member, get_user_profile_photos, upload_sticker_file, set_game_score, …) is missing (tgforge leaves out a None), 0, negative or no integer, or send_gift got neither chat_id nor user_id; delete_message_reaction and delete_all_message_reactions check a user_id only when one is given. A BotCommandScopeChatMember's user_id of 0 or less gets the same text inside "Can't parse BotCommandScope: …", which raises CantParseBotCommandScope. Pass the user's positive id, such as message.from_user.id.

What to do: user_id of a method that takes one (ban_chat_member, get_chat_member, restrict_chat_member, promote_chat_member, get_user_profile_photos, upload_sticker_file, set_game_score, …) is missing (tgforge leaves out a None), 0, negative or no integer, or send_gift got neither chat_id nor user_id; delete_message_reaction and delete_all_message_reactions check a user_id only when one is given. A BotCommandScopeChatMember's user_id of 0 or less gets the same text inside "Can't parse BotCommandScope: …", which raises CantParseBotCommandScope. Pass the user's positive id, such as message.from_user.id.

### `InvalidUserIdentifier` { #InvalidUserIdentifier }

Error (tgforge.errors).

```python
class InvalidUserIdentifier(BadRequest)
```

`error_code` 400 with a description containing “invalid user identifier”: Telegram sends “Bad Request: invalid user identifier” (the error catalogue).

Hint: tdlib got a user id that is not a valid one: pass a user's id (a positive int, the id of a User from an update), never a chat's negative id or a number made by hand.

What to do: tdlib got a user id that is not a valid one: pass a user's id (a positive int, the id of a User from an update), never a chat's negative id or a number made by hand.

### `InvalidUserIdentifierSpecified` { #InvalidUserIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidUserIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid user identifier specified”: Telegram sends “Bad Request: invalid user identifier specified” (the error catalogue).

Hint: A user id is not a valid user identifier: an item of added_user_ids (set_managed_bot_access_settings) is 0 or negative, or a user_id is above any user id Telegram uses (as in delete_message_reaction): pass User.id as an int, as received in an update.

What to do: A user id is not a valid user identifier: an item of added_user_ids (set_managed_bot_access_settings) is 0 or negative, or a user_id is above any user id Telegram uses (as in delete_message_reaction): pass User.id as an int, as received in an update.

### `InvalidVerticalAlignmentSpecified` { #InvalidVerticalAlignmentSpecified }

Error (tgforge.errors).

```python
class InvalidVerticalAlignmentSpecified(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …invalid vertical alignment specified”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: invalid vertical alignment specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The valign of a RichBlockTableCell in a block of an InputRichMessage is none of "top", "middle" and "bottom" (the Bot API server compares them case-sensitively): pass one of them. The text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: The valign of a RichBlockTableCell in a block of an InputRichMessage is none of "top", "middle" and "bottom" (the Bot API server compares them case-sensitively): pass one of them. The text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `InvalidVideoDurationSpecified` { #InvalidVideoDurationSpecified }

Error (tgforge.errors).

```python
class InvalidVideoDurationSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid video duration specified”: Telegram sends “Bad Request: invalid video duration specified” (the error catalogue).

Hint: The duration of an InputStoryContentVideo (post_story, edit_story) is negative or above 60 seconds: pass the video's precise duration, 0-60, or leave it out.

What to do: The duration of an InputStoryContentVideo (post_story, edit_story) is negative or above 60 seconds: pass the video's precise duration, 0-60, or leave it out.

### `InvalidWebhookUrlSpecified` { #InvalidWebhookUrlSpecified }

Error (tgforge.errors).

```python
class InvalidWebhookUrlSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid webhook url specified”: Telegram sends “Bad Request: invalid webhook URL specified” (the error catalogue).

Hint: The Bot API server can't parse set_webhook's url: a scheme other than https:// or http://, an empty host, a port outside 1-65535, or a character not allowed in the host name, such as a space. Give a full URL such as "<https://example.com/webhook>".

What to do: The Bot API server can't parse set_webhook's url: a scheme other than https:// or http://, an empty host, a port outside 1-65535, or a character not allowed in the host name, such as a space. Give a full URL such as "<https://example.com/webhook>".

### `InvalidWidgetIdentifierSpecified` { #InvalidWidgetIdentifierSpecified }

Error (tgforge.errors).

```python
class InvalidWidgetIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid widget identifier specified”: Telegram sends “Bad Request: invalid widget identifier specified” (the error catalogue).

Hint: The widget_id of send_shared_widget, edit_shared_widget_data or InputSharedWidgetMessageContent is empty, 0 or not a number: pass the id of a shared widget the bot created, as in Message.widget.id or the widget_id of a WidgetQuery or SharedWidgetQuery.

What to do: The widget_id of send_shared_widget, edit_shared_widget_data or InputSharedWidgetMessageContent is empty, 0 or not a number: pass the id of a shared widget the bot created, as in Message.widget.id or the widget_id of a WidgetQuery or SharedWidgetQuery.

### `InvalidWidgetSizeSpecified` { #InvalidWidgetSizeSpecified }

Error (tgforge.errors).

```python
class InvalidWidgetSizeSpecified(BadRequest)
```

`error_code` 400 with a description containing “invalid widget size specified”: Telegram sends “Bad Request: invalid widget size specified” (the error catalogue).

Hint: tdlib got a widget of negative width or height; the Bot API server turns a negative width or height of send_widget or InputWidgetMessageContent into 0, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a widget of negative width or height; the Bot API server turns a negative width or height of send_widget or InputWidgetMessageContent into 0, so a bot sees this only from a modified Bot API server; ask its operator.

### `InviteLinkMustBeNonEmpty` { #InviteLinkMustBeNonEmpty }

Error (tgforge.errors).

```python
class InviteLinkMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “invite link must be non-empty”: Telegram sends “Bad Request: invite link must be non-empty” (the error catalogue).

Hint: edit_chat_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link got an empty invite_link: pass the ChatInviteLink.invite_link of a link the bot created.

What to do: edit_chat_invite_link, edit_chat_subscription_invite_link or revoke_chat_invite_link got an empty invite_link: pass the ChatInviteLink.invite_link of a link the bot created.

### `InviteRequestDeclined` { #InviteRequestDeclined }

Error (tgforge.errors).

```python
class InviteRequestDeclined(BadRequest)
```

`error_code` 400 with a description containing “invite_request_declined”: Telegram sends “Bad Request: INVITE_REQUEST_DECLINED” (the error catalogue).

Hint: Telegram's servers answered a join of the chat with INVITE_REQUEST_DECLINED: an administrator declined the request to join. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_DECLINED: an administrator declined the request to join. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

### `InviteRequestSent` { #InviteRequestSent }

Error (tgforge.errors).

```python
class InviteRequestSent(BadRequest)
```

`error_code` 400 with a description containing “invite_request_sent”: Telegram sends “Bad Request: INVITE_REQUEST_SENT” (the error catalogue).

Hint: Telegram's servers answered a join of the chat with INVITE_REQUEST_SENT: the join waits for an administrator's approval. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

What to do: Telegram's servers answered a join of the chat with INVITE_REQUEST_SENT: the join waits for an administrator's approval. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

### `InvoiceBotStartParameterMustBeEncodedInUtf8` { #InvoiceBotStartParameterMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceBotStartParameterMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice bot start parameter must be encoded in utf-8”: Telegram sends “Bad Request: invoice bot start parameter must be encoded in UTF-8” (the error catalogue).

Hint: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the start_parameter of send_invoice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the start_parameter of send_invoice: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `InvoiceCurrencyMustBeEncodedInUtf8` { #InvoiceCurrencyMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceCurrencyMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice currency must be encoded in utf-8”: Telegram sends “Bad Request: invoice currency must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the currency of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent currency holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a currency of plain text. For the currency of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the currency of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent currency holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a currency of plain text. For the currency of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `InvoiceDescriptionMustBeEncodedInUtf8` { #InvoiceDescriptionMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceDescriptionMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice description must be encoded in utf-8”: Telegram sends “Bad Request: invoice description must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the description of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent description holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a description of plain text. For the description of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the description of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent description holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a description of plain text. For the description of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `InvoiceMustBeNonEmpty` { #InvoiceMustBeNonEmpty }

Error (tgforge.errors).

```python
class InvoiceMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “invoice must be non-empty”: Telegram sends “Bad Request: invoice must be non-empty” (the error catalogue).

Hint: tdlib got an invoice message without its invoice; the Bot API server always builds one for send_invoice, create_invoice_link and an InputInvoiceMessageContent, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an invoice message without its invoice; the Bot API server always builds one for send_invoice, create_invoice_link and an InputInvoiceMessageContent, so a bot sees this only from a modified Bot API server; ask its operator.

### `InvoicePhotoUrlMustBeEncodedInUtf8` { #InvoicePhotoUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoicePhotoUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice photo url must be encoded in utf-8”: Telegram sends “Bad Request: invoice photo URL must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the photo_url of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent photo_url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a photo_url of plain text. For the photo_url of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the photo_url of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent photo_url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a photo_url of plain text. For the photo_url of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `InvoiceProviderDataMustBeEncodedInUtf8` { #InvoiceProviderDataMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceProviderDataMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice provider data must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider data must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the provider_data of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent provider_data holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a provider_data of plain text. For the provider_data of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the provider_data of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent provider_data holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a provider_data of plain text. For the provider_data of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `InvoiceProviderTokenMustBeEncodedInUtf8` { #InvoiceProviderTokenMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceProviderTokenMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice provider token must be encoded in utf-8”: Telegram sends “Bad Request: invoice provider token must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the provider_token of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent provider_token holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a provider_token of plain text. For the provider_token of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the provider_token of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent provider_token holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a provider_token of plain text. For the provider_token of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `InvoiceTermsOfServiceUrlMustBeEncodedInUtf8` { #InvoiceTermsOfServiceUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceTermsOfServiceUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice terms of service url must be encoded in utf-8”: Telegram sends “Bad Request: invoice terms of service URL must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks the terms of service URLs of an invoice, which the Bot API server always sends empty (no Bot API method has such a parameter), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib checks the terms of service URLs of an invoice, which the Bot API server always sends empty (no Bot API method has such a parameter), so a bot sees this only from a modified Bot API server; ask its operator.

### `InvoiceTitleMustBeEncodedInUtf8` { #InvoiceTitleMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class InvoiceTitleMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “invoice title must be encoded in utf-8”: Telegram sends “Bad Request: invoice title must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a title of plain text. For the title of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of an invoice arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), passed as a str, e.g. made with json.dumps, whose InputInvoiceMessageContent title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or a title of plain text. For the title of send_invoice or create_invoice_link, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `IsReservedAndMustBeEscapedWithPreceding` { #IsReservedAndMustBeEscapedWithPreceding }

Error (tgforge.errors).

```python
class IsReservedAndMustBeEscapedWithPreceding(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: …is reserved and must be escaped with the preceding '\\”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: character '…' is reserved and must be escaped with the preceding '\\'”, or that text alone (the error catalogue).

Hint: In MarkdownV2 the characters \_\*\[\]()~`>#+-=|\{\}.! must be escaped with "\\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

What to do: In MarkdownV2 the characters \_\*\[\]()~`>#+-=|\{\}.! must be escaped with "\\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML".

### `IsUnsupportedForInlineQueryResult` { #IsUnsupportedForInlineQueryResult }

Error (tgforge.errors).

```python
class IsUnsupportedForInlineQueryResult(CantParseInlineQueryResult)
```

`error_code` 400 with a description containing “can't parse inlinequeryresult: …is unsupported for the inline query result”, the text of [`CantParseInlineQueryResult`](#CantParseInlineQueryResult) around “Bad Request: type "…" is unsupported for the inline query result” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The type of an inline query result is none of the InlineQueryResult types (article, audio, contact, document, game, gif, location, mpeg4_gif, photo, sticker, venue, video, voice; case ignored): result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (sent alone), or an item of results of answer_inline_query (inside "Can't parse InlineQueryResult: …"), this class both ways. The InlineQueryResult classes send their type themselves, so a hand-built dict was sent (bot.call()): pass one of them.

What to do: The type of an inline query result is none of the InlineQueryResult types (article, audio, contact, document, game, gif, location, mpeg4_gif, photo, sticker, venue, video, voice; case ignored): result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (sent alone), or an item of results of answer_inline_query (inside "Can't parse InlineQueryResult: …"), this class both ways. The InlineQueryResult classes send their type themselves, so a hand-built dict was sent (bot.call()): pass one of them.

### `JoinGuardTimeout` { #JoinGuardTimeout }

Error (tgforge.errors).

```python
class JoinGuardTimeout(BadRequest)
```

`error_code` 400 with a description containing “join_guard_timeout”: Telegram sends “Bad Request: JOIN_GUARD_TIMEOUT” (the error catalogue).

Hint: Telegram's servers answered a join of the chat with JOIN_GUARD_TIMEOUT. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

What to do: Telegram's servers answered a join of the chat with JOIN_GUARD_TIMEOUT. Only user accounts join chats (tdlib refuses a bot's join first), so no Bot API method is known to cause it.

### `KeyboardButtonMustBeStringOrObject` { #KeyboardButtonMustBeStringOrObject }

Error (tgforge.errors).

```python
class KeyboardButtonMustBeStringOrObject(CantParseReplyKeyboardButton)
```

`error_code` 400 with a description containing “can't parse keyboardbutton: …keyboardbutton must be a string or an object”, the text of [`CantParseReplyKeyboardButton`](#CantParseReplyKeyboardButton) around “Bad Request: keyboardButton must be a String or an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of a row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is neither a str nor a JSON object (a number, None, or a list: rows nested once too often): pass rows of KeyboardButton objects, such as ReplyKeyboardMarkup(keyboard=\[\[KeyboardButton(text="Yes")\]\]). button of save_prepared_keyboard_button gets the same text inside "Can't parse keyboard button: …", which raises CantParsePreparedKeyboardButton.

What to do: An item of a row of the keyboard of a ReplyKeyboardMarkup (reply_markup) is neither a str nor a JSON object (a number, None, or a list: rows nested once too often): pass rows of KeyboardButton objects, such as ReplyKeyboardMarkup(keyboard=\[\[KeyboardButton(text="Yes")\]\]). button of save_prepared_keyboard_button gets the same text inside "Can't parse keyboard button: …", which raises CantParsePreparedKeyboardButton.

### `KeyboardButtonTextMustBeEncodedInUtf8` { #KeyboardButtonTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class KeyboardButtonTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “keyboard button text must be encoded in utf-8”: Telegram sends “Bad Request: keyboard button text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of a reply keyboard button arrived as JSON text written outside tgforge: reply_markup, or button of save_prepared_keyboard_button, passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ReplyKeyboardMarkup and KeyboardButton objects, or plain text as its text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of a reply keyboard button arrived as JSON text written outside tgforge: reply_markup, or button of save_prepared_keyboard_button, passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ReplyKeyboardMarkup and KeyboardButton objects, or plain text as its text.

### `KeyboardButtonTextMustBeNonEmpty` { #KeyboardButtonTextMustBeNonEmpty }

Error (tgforge.errors).

```python
class KeyboardButtonTextMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “keyboard button text must be non-empty”: Telegram sends “Bad Request: keyboard button text must be non-empty” (the error catalogue).

Hint: The text of a reply keyboard button is empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters), or empty with an icon_custom_emoji_id set (a button with an empty text and no icon is left out without an error), or the button of save_prepared_keyboard_button has an empty text: give the button a visible text.

What to do: The text of a reply keyboard button is empty once tdlib removed the characters it drops from strings (carriage returns and a few invisible Unicode characters), or empty with an icon_custom_emoji_id set (a button with an empty text and no icon is left out without an error), or the button of save_prepared_keyboard_button has an empty text: give the button a visible text.

### `KeyboardButtonWebApp` { #KeyboardButtonWebApp }

Error (tgforge.errors).

```python
class KeyboardButtonWebApp(BadRequest)
```

`error_code` 400 with a description containing “keyboard button web app”: Telegram sends “Bad Request: keyboard button Web App …” (the error catalogue).

Hint: The web_app.url of a reply keyboard button (a KeyboardButton, or the button of save_prepared_keyboard_button) is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

What to do: The web_app.url of a reply keyboard button (a KeyboardButton, or the button of save_prepared_keyboard_button) is not a valid HTTPS URL (the rest of the text says why): give the Web App's https:// URL with a full host name.

### `KeywordMustBeString` { #KeywordMustBeString }

Error (tgforge.errors).

```python
class KeywordMustBeString(CantParseSticker)
```

`error_code` 400 with a description containing “can't parse sticker: …keyword must be a string”, the text of [`CantParseSticker`](#CantParseSticker) around “Bad Request: keyword must be a string” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of keywords is not a str (a number or None, for example): in set_sticker_keywords (sent alone) and in the InputSticker of add_sticker_to_set or replace_sticker_in_set (inside "Can't parse sticker: …") this class, in create_new_sticker_set CantParseInputSticker. Pass a list of str, such as \["cat"\].

What to do: An item of keywords is not a str (a number or None, for example): in set_sticker_keywords (sent alone) and in the InputSticker of add_sticker_to_set or replace_sticker_in_set (inside "Can't parse sticker: …") this class, in create_new_sticker_set CantParseInputSticker. Pass a list of str, such as \["cat"\].

### `KeywordsMustBeEncodedInUtf8` { #KeywordsMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class KeywordsMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “keywords must be encoded in utf-8”: Telegram sends “Bad Request: keywords must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the keywords of an InputSticker arrived as JSON text written outside tgforge: sticker of add_sticker_to_set or replace_sticker_in_set, or stickers of create_new_sticker_set, passed as a str, e.g. made with json.dumps, whose keywords hold a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8 (keywords of set_sticker_keywords with such an escape raise StringsMustBeEncodedInUtf8 instead). Pass InputSticker objects, or keywords of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the keywords of an InputSticker arrived as JSON text written outside tgforge: sticker of add_sticker_to_set or replace_sticker_in_set, or stickers of create_new_sticker_set, passed as a str, e.g. made with json.dumps, whose keywords hold a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8 (keywords of set_sticker_keywords with such an escape raise StringsMustBeEncodedInUtf8 instead). Pass InputSticker objects, or keywords of plain text.

### `LabeledPriceLabelMustBeNonEmpty` { #LabeledPriceLabelMustBeNonEmpty }

Error (tgforge.errors).

```python
class LabeledPriceLabelMustBeNonEmpty(CantParseLabeledPrice)
```

`error_code` 400 with a description containing “can't parse labeledprice: …labeledprice label must be non-empty”, the text of [`CantParseLabeledPrice`](#CantParseLabeledPrice) around “Bad Request: labeledPrice label must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) has an empty label: give each LabeledPrice a label, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) has an empty label: give each LabeledPrice a label, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

### `LabeledPriceMustBeObject` { #LabeledPriceMustBeObject }

Error (tgforge.errors).

```python
class LabeledPriceMustBeObject(CantParseLabeledPrice)
```

`error_code` 400 with a description containing “can't parse labeledprice: …labeledprice must be an object”, the text of [`CantParseLabeledPrice`](#CantParseLabeledPrice) around “Bad Request: labeledPrice must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no JSON object (an int amount alone, for example): pass LabeledPrice objects, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

What to do: An item of prices of send_invoice or create_invoice_link (or of an InputInvoiceMessageContent of the one result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) is no JSON object (an int amount alone, for example): pass LabeledPrice objects, such as LabeledPrice(label="Total", amount=500). In a ShippingOption it raises CantParseShippingOption, in a result of answer_inline_query CantParseInlineQueryResult.

### `LanguageMustBeEncodedInUtf8` { #LanguageMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class LanguageMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “language must be encoded in utf-8”: Telegram sends “Bad Request: language must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the language of an InputRichBlockPreformatted arrived as JSON text written outside tgforge: the parameter holding the rich message (rich_message, or an InputRichMessageContent in results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose language holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichBlockPreformatted objects, or a language of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the language of an InputRichBlockPreformatted arrived as JSON text written outside tgforge: the parameter holding the rich message (rich_message, or an InputRichMessageContent in results of answer_inline_query, or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose language holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichBlockPreformatted objects, or a language of plain text.

### `LastNameMustBeEncodedInUtf8` { #LastNameMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class LastNameMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “last name must be encoded in utf-8”: Telegram sends “Bad Request: last name must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the last_name of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose last_name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a last_name of plain text. For send_contact's own last_name, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the last_name of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose last_name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a last_name of plain text. For send_contact's own last_name, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `LatitudeIsEmpty` { #LatitudeIsEmpty }

Error (tgforge.errors).

```python
class LatitudeIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “latitude is empty”: Telegram sends “Bad Request: latitude is empty” (the error catalogue).

Hint: latitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the latitude as a float.

What to do: latitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the latitude as a float.

### `LimitMustBeNonNegative` { #LimitMustBeNonNegative }

Error (tgforge.errors).

```python
class LimitMustBeNonNegative(BadRequest)
```

`error_code` 400 with a description containing “limit must be non-negative”: Telegram sends “Bad Request: limit must be non-negative” (the error catalogue).

Hint: tdlib got a negative limit for a list (of Star transactions, gifts or another); the Bot API server clamps the limit of its methods into the documented range itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a negative limit for a list (of Star transactions, gifts or another); the Bot API server clamps the limit of its methods into the documented range itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `LimitMustBePositive` { #LimitMustBePositive }

Error (tgforge.errors).

```python
class LimitMustBePositive(BadRequest)
```

`error_code` 400 with a description containing “limit must be positive”: Telegram sends “Bad Request: limit must be positive” (the error catalogue).

Hint: get_user_personal_chat_messages got a limit of 0 or less (the Bot API server turns a negative one into 0): pass limit=1-20.

What to do: get_user_personal_chat_messages got a limit of 0 or less (the Bot API server turns a negative one into 0): pass limit=1-20.

### `LinkPreviewUrlMustBeEncodedInUtf8` { #LinkPreviewUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class LinkPreviewUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “link preview url must be encoded in utf-8”: Telegram sends “Bad Request: link preview URL must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so link_preview_options arrived as JSON text written outside tgforge: link_preview_options passed as a str, e.g. made with json.dumps, whose url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a LinkPreviewOptions object, or a url of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so link_preview_options arrived as JSON text written outside tgforge: link_preview_options passed as a str, e.g. made with json.dumps, whose url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a LinkPreviewOptions object, or a url of plain text.

### `LinkToUserCantBeUsedInLoginUrlButtons` { #LinkToUserCantBeUsedInLoginUrlButtons }

Error (tgforge.errors).

```python
class LinkToUserCantBeUsedInLoginUrlButtons(BadRequest)
```

`error_code` 400 with a description containing “link to a user can't be used in login url buttons”: Telegram sends “Bad Request: link to a user can't be used in login URL buttons” (the error catalogue).

Hint: The login_url.url of an inline keyboard button or a RichMessageButton is a tg://user?id= link: give the https:// URL of the page that logs the user in.

What to do: The login_url.url of an inline keyboard button or a RichMessageButton is a tg://user?id= link: give the https:// URL of the page that logs the user in.

### `LinkToUserCantBeUsedInWebAppButton` { #LinkToUserCantBeUsedInWebAppButton }

Error (tgforge.errors).

```python
class LinkToUserCantBeUsedInWebAppButton(BadRequest)
```

`error_code` 400 with a description containing “link to a user can't be used in the web app button”: Telegram sends “Bad Request: link to a user can't be used in the Web App button” (the error catalogue).

Hint: The web_app.url of answer_inline_query's InlineQueryResultsButton is a tg://user?id= link: give the https:// URL of the Web App to open.

What to do: The web_app.url of answer_inline_query's InlineQueryResultsButton is a tg://user?id= link: give the https:// URL of the Web App to open.

### `LinkToUserCantBeUsedInWebAppUrlButtons` { #LinkToUserCantBeUsedInWebAppUrlButtons }

Error (tgforge.errors).

```python
class LinkToUserCantBeUsedInWebAppUrlButtons(BadRequest)
```

`error_code` 400 with a description containing “link to a user can't be used in web app url buttons”: Telegram sends “Bad Request: link to a user can't be used in Web App URL buttons” (the error catalogue).

Hint: The web_app.url of an inline keyboard button, a RichMessageButton or a reply keyboard button is a tg://user?id= link: give the https:// URL of the Web App to open.

What to do: The web_app.url of an inline keyboard button, a RichMessageButton or a reply keyboard button is a tg://user?id= link: give the https:// URL of the Web App to open.

### `ListItemMustBeNonEmpty` { #ListItemMustBeNonEmpty }

Error (tgforge.errors).

```python
class ListItemMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “list item must be non-empty”: Telegram sends “Bad Request: list item must be non-empty” (the error catalogue).

Hint: tdlib got an empty item in the items of a rich message's list; the Bot API server builds one item for each InputRichBlockListItem it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty item in the items of a rich message's list; the Bot API server builds one item for each InputRichBlockListItem it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

### `ListMustBeEitherOrderedOrUnordered` { #ListMustBeEitherOrderedOrUnordered }

Error (tgforge.errors).

```python
class ListMustBeEitherOrderedOrUnordered(BadRequest)
```

`error_code` 400 with a description containing “list must be either ordered or unordered”: Telegram sends “Bad Request: list must be either ordered or unordered” (the error catalogue).

Hint: An InputRichBlockList of a rich message mixes items with a type (ordered) and items without one (unordered): give every item of the list a type, or none of them.

What to do: An InputRichBlockList of a rich message mixes items with a type (ordered) and items without one (unordered): give every item of the list a type, or none of them.

### `ListMustBeNonEmpty` { #ListMustBeNonEmpty }

Error (tgforge.errors).

```python
class ListMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “list must be non-empty”: Telegram sends “Bad Request: list must be non-empty” (the error catalogue).

Hint: An InputRichBlockList of a rich message has no items: give it at least one InputRichBlockListItem, or leave the block out.

What to do: An InputRichBlockList of a rich message has no items: give it at least one InputRichBlockListItem, or leave the block out.

### `LiveLocationMustBeNonEmpty` { #LiveLocationMustBeNonEmpty }

Error (tgforge.errors).

```python
class LiveLocationMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “live location must be non-empty”: Telegram sends “Bad Request: live location must be non-empty” (the error catalogue).

Hint: tdlib got a live location with no point in it; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a live location with no point in it; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

### `LocationCanBeRequestedInPrivateChatsOnly` { #LocationCanBeRequestedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class LocationCanBeRequestedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “location can be requested in private chats only”: Telegram sends “Bad Request: location can be requested in private chats only” (the error catalogue).

Hint: A reply keyboard button with request_location was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_location out.

What to do: A reply keyboard button with request_location was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_location out.

### `LocationInvalid` { #LocationInvalid }

Error (tgforge.errors).

```python
class LocationInvalid(BadRequest)
```

`error_code` 400 with a description containing “location_invalid”: Telegram sends “Bad Request: LOCATION_INVALID” (the error catalogue).

Hint: Telegram's servers refused the file location a file_id holds: take the file_id anew from an update that carries the file, or upload the file again with InputFile.

What to do: Telegram's servers refused the file location a file_id holds: take the file_id anew from an update that carries the file, or upload the file again with InputFile.

### `LocationMustBeNonEmpty` { #LocationMustBeNonEmpty }

Error (tgforge.errors).

```python
class LocationMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “location must be non-empty”: Telegram sends “Bad Request: location must be non-empty” (the error catalogue).

Hint: tdlib got an InlineQueryResultLocation without its point; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an InlineQueryResultLocation without its point; the Bot API server always builds one from latitude and longitude, so a bot sees this only from a modified Bot API server; ask its operator.

### `LoginUrlBotUsernameIsInvalid` { #LoginUrlBotUsernameIsInvalid }

Error (tgforge.errors).

```python
class LoginUrlBotUsernameIsInvalid(CantParseInlineKeyboardButton)
```

`error_code` 400 with a description containing “can't parse inlinekeyboardbutton: …loginurl bot username is invalid”, the text of [`CantParseInlineKeyboardButton`](#CantParseInlineKeyboardButton) around “Bad Request: loginUrl bot username is invalid” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The bot_username of a LoginUrl in an inline keyboard button holds a character other than Latin letters, digits and underscores, or is a bare "@": pass the username of the bot that authorizes the user, with or without "@", or leave bot_username out to use this bot. In a result of answer_inline_query the text comes inside "Can't parse InlineQueryResult: …" and raises CantParseInlineQueryResult, the outermost wrapper.

What to do: The bot_username of a LoginUrl in an inline keyboard button holds a character other than Latin letters, digits and underscores, or is a bare "@": pass the username of the bot that authorizes the user, with or without "@", or leave bot_username out to use this bot. In a result of answer_inline_query the text comes inside "Can't parse InlineQueryResult: …" and raises CantParseInlineQueryResult, the outermost wrapper.

### `LongitudeIsEmpty` { #LongitudeIsEmpty }

Error (tgforge.errors).

```python
class LongitudeIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “longitude is empty”: Telegram sends “Bad Request: longitude is empty” (the error catalogue).

Hint: longitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the longitude as a float.

What to do: longitude of send_location, send_venue or edit_message_live_location is missing (tgforge leaves out a None), an empty str or only spaces: pass the longitude as a float.

### `ManagedBotsCanBeRequestedInPrivateChatsOnly` { #ManagedBotsCanBeRequestedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class ManagedBotsCanBeRequestedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “managed bots can be requested in private chats only”: Telegram sends “Bad Request: managed bots can be requested in private chats only” (the error catalogue).

Hint: A reply keyboard button with request_managed_bot was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_managed_bot out.

What to do: A reply keyboard button with request_managed_bot was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_managed_bot out.

### `MaskPositionMustBeObject` { #MaskPositionMustBeObject }

Error (tgforge.errors).

```python
class MaskPositionMustBeObject(CantParseMaskPosition)
```

`error_code` 400 with a description containing “can't parse mask position: …maskposition must be an object”, the text of [`CantParseMaskPosition`](#CantParseMaskPosition) around “Bad Request: maskPosition must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, reachable only with bot.call()) is JSON but no object (a list, a number, a JSON string or a boolean): pass a MaskPosition, or leave mask_position out to remove it. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, reachable only with bot.call()) is JSON but no object (a list, a number, a JSON string or a boolean): pass a MaskPosition, or leave mask_position out to remove it. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `MathematicalExpressionMustBeEncodedInUtf8` { #MathematicalExpressionMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class MathematicalExpressionMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “mathematical expression must be encoded in utf-8”: Telegram sends “Bad Request: mathematical expression must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the expression of a RichTextMathematicalExpression or an InputRichBlockMathematicalExpression arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose expression holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an expression of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the expression of a RichTextMathematicalExpression or an InputRichBlockMathematicalExpression arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose expression holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an expression of plain text.

### `MediaCaptionTooLong` { #MediaCaptionTooLong }

Error (tgforge.errors).

```python
class MediaCaptionTooLong(BadRequest)
```

`error_code` 400 with a description containing “media_caption_too_long”: Telegram sends “Bad Request: MEDIA_CAPTION_TOO_LONG” (the error catalogue).

Hint: Telegram's servers found the media's caption over their limit (the Bot API documents 0-1024 characters after entities parsing): shorten caption, and send the rest with send_message after the media.

What to do: Telegram's servers found the media's caption over their limit (the Bot API documents 0-1024 characters after entities parsing): shorten caption, and send the rest with send_message after the media.

### `MediaEmpty` { #MediaEmpty }

Error (tgforge.errors).

```python
class MediaEmpty(BadRequest)
```

`error_code` 400 with a description containing “media_empty”: Telegram sends “Bad Request: MEDIA_EMPTY” (the error catalogue).

Hint: Telegram's servers found the media of the request empty or unusable: upload the file with InputFile, or check the file_id or URL you passed.

What to do: Telegram's servers found the media of the request empty or unusable: upload the file with InputFile, or check the file_id or URL you passed.

### `MediaMustBeNonEmpty` { #MediaMustBeNonEmpty }

Error (tgforge.errors).

```python
class MediaMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “media must be non-empty”: Telegram sends “Bad Request: media must be non-empty” (the error catalogue).

Hint: tdlib got a null InputRichMessageMedia item; the Bot API server builds every item of the media list itself (one without media is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a null InputRichMessageMedia item; the Bot API server builds every item of the media list itself (one without media is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

### `MemberLimitCantBeSpecifiedForLinksRequiringAdministratorApproval` { #MemberLimitCantBeSpecifiedForLinksRequiringAdministratorApproval }

Error (tgforge.errors).

```python
class MemberLimitCantBeSpecifiedForLinksRequiringAdministratorApproval(BadRequest)
```

`error_code` 400 with a description containing “member limit can't be specified for links requiring administrator approval”: Telegram sends “Bad Request: member limit can't be specified for links requiring administrator approval” (the error catalogue).

Hint: create_chat_invite_link or edit_chat_invite_link got member_limit together with creates_join_request=True: a link that needs an administrator's approval takes no member limit, so pass one of the two.

What to do: create_chat_invite_link or edit_chat_invite_link got member_limit together with creates_join_request=True: a link that needs an administrator's approval takes no member limit, so pass one of the two.

### `MemberListIsInaccessible` { #MemberListIsInaccessible }

Error (tgforge.errors).

```python
class MemberListIsInaccessible(BadRequest)
```

`error_code` 400 with a description containing “member list is inaccessible”: Telegram sends “Bad Request: member list is inaccessible” (the error catalogue).

Hint: The bot may not see this chat's members (in a channel only administrators can, and a supergroup may hide its members): have an administrator make the bot one, then retry.

What to do: The bot may not see this chat's members (in a channel only administrators can, and a supergroup may hide its members): have an administrator make the bot one, then retry.

### `MemberNotFound` { #MemberNotFound }

Error (tgforge.errors).

```python
class MemberNotFound(BadRequest)
```

`error_code` 400 with a description containing “member not found”: Telegram sends “Bad Request: member not found” (the error catalogue).

Hint: tdlib did not find the member the request names in this chat: take the user_id from an update of that member, and see their current status in a chat_member update or with get_chat_member.

What to do: tdlib did not find the member the request names in this chat: take the user_id from an update of that member, and see their current status in a chat_member update or with get_chat_member.

### `MenuButtonHasUnsupportedType` { #MenuButtonHasUnsupportedType }

Error (tgforge.errors).

```python
class MenuButtonHasUnsupportedType(CantParseMenuButton)
```

`error_code` 400 with a description containing “can't parse menu button: …menubutton has unsupported type”, the text of [`CantParseMenuButton`](#CantParseMenuButton) around “Bad Request: menuButton has unsupported type” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The type of menu_button of set_chat_menu_button is none of "commands", "web_app" and "default". The MenuButton classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass MenuButtonCommands(), MenuButtonWebApp or MenuButtonDefault().

What to do: The type of menu_button of set_chat_menu_button is none of "commands", "web_app" and "default". The MenuButton classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass MenuButtonCommands(), MenuButtonWebApp or MenuButtonDefault().

### `MenuButtonMustBeObject` { #MenuButtonMustBeObject }

Error (tgforge.errors).

```python
class MenuButtonMustBeObject(CantParseMenuButton)
```

`error_code` 400 with a description containing “can't parse menu button: …menubutton must be an object”, the text of [`CantParseMenuButton`](#CantParseMenuButton) around “Bad Request: menuButton must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: menu_button of set_chat_menu_button is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a MenuButton as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass MenuButtonCommands(), MenuButtonWebApp or MenuButtonDefault().

What to do: menu_button of set_chat_menu_button is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a MenuButton as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass MenuButtonCommands(), MenuButtonWebApp or MenuButtonDefault().

### `MenuButtonTextMustBeEncodedInUtf8` { #MenuButtonTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class MenuButtonTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “menu button text must be encoded in utf-8”: Telegram sends “Bad Request: menu button text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of a MenuButtonWebApp arrived as JSON text written outside tgforge: menu_button of set_chat_menu_button passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a MenuButtonWebApp, or plain text as its text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the text of a MenuButtonWebApp arrived as JSON text written outside tgforge: menu_button of set_chat_menu_button passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a MenuButtonWebApp, or plain text as its text.

### `MenuButtonTextMustBeNonEmpty` { #MenuButtonTextMustBeNonEmpty }

Error (tgforge.errors).

```python
class MenuButtonTextMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “menu button text must be non-empty”: Telegram sends “Bad Request: menu button text must be non-empty” (the error catalogue).

Hint: The MenuButtonWebApp of set_chat_menu_button has an empty text: give it the text shown on the button, or pass MenuButtonDefault or MenuButtonCommands instead.

What to do: The MenuButtonWebApp of set_chat_menu_button has an empty text: give it the text shown on the button, or pass MenuButtonDefault or MenuButtonCommands instead.

### `MenuButtonUrlMustBeEncodedInUtf8` { #MenuButtonUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class MenuButtonUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “menu button url must be encoded in utf-8”: Telegram sends “Bad Request: menu button URL must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so web_app.url of a MenuButtonWebApp arrived as JSON text written outside tgforge: menu_button of set_chat_menu_button passed as a str, e.g. made with json.dumps, whose web_app.url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a MenuButtonWebApp, or a web_app.url of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so web_app.url of a MenuButtonWebApp arrived as JSON text written outside tgforge: menu_button of set_chat_menu_button passed as a str, e.g. made with json.dumps, whose web_app.url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass a MenuButtonWebApp, or a web_app.url of plain text.

### `MenuButtonWebAppError` { #MenuButtonWebAppError }

Error (tgforge.errors).

```python
class MenuButtonWebAppError(BadRequest)
```

`error_code` 400 with a description containing “menu button web app”: Telegram sends “Bad Request: menu button Web App …” (the error catalogue).

Hint: The web_app.url of set_chat_menu_button's MenuButtonWebApp is not a valid HTTPS URL (the rest of the text says why): give the Mini App's https:// URL with a full host name.

What to do: The web_app.url of set_chat_menu_button's MenuButtonWebApp is not a valid HTTPS URL (the rest of the text says why): give the Mini App's https:// URL with a full host name.

### `MessageAutoDeleteTimeCantBeNegative` { #MessageAutoDeleteTimeCantBeNegative }

Error (tgforge.errors).

```python
class MessageAutoDeleteTimeCantBeNegative(BadRequest)
```

`error_code` 400 with a description containing “message auto-delete time can't be negative”: Telegram sends “Bad Request: message auto-delete time can't be negative” (the error catalogue).

Hint: Only tdlib's setChatMessageAutoDeleteTime gives this (a negative auto-delete timer), a request of user accounts that tdlib refuses to bots, so no Bot API method is known to cause it.

What to do: Only tdlib's setChatMessageAutoDeleteTime gives this (a negative auto-delete timer), a request of user accounts that tdlib refuses to bots, so no Bot API method is known to cause it.

### `MessageAutoDeleteTimeInChatCantBeChanged` { #MessageAutoDeleteTimeInChatCantBeChanged }

Error (tgforge.errors).

```python
class MessageAutoDeleteTimeInChatCantBeChanged(BadRequest)
```

`error_code` 400 with a description containing “message auto-delete time in the chat can't be changed”: Telegram sends “Bad Request: message auto-delete time in the chat can't be changed” (the error catalogue).

Hint: tdlib was asked to change the message auto-delete time of a chat where it can't be changed; only user accounts set it (ChatFullInfo.message_auto_delete_time only shows it) and tdlib refuses the request to bots first, so no Bot API method is known to cause it.

What to do: tdlib was asked to change the message auto-delete time of a chat where it can't be changed; only user accounts set it (ChatFullInfo.message_auto_delete_time only shows it) and tdlib refuses the request to bots first, so no Bot API method is known to cause it.

### `MessageCantBeCopied` { #MessageCantBeCopied }

Error (tgforge.errors).

```python
class MessageCantBeCopied(BadRequest)
```

`error_code` 400 with a description containing “the message can't be copied”: Telegram sends “Bad Request: the message can't be copied” (the error catalogue).

Hint: copy_message found the message, but tdlib can't copy it into chat_id: service messages, giveaways, giveaway winners, paid media, invoices, widget messages, self-destructing media and a quiz whose correct answers the bot doesn't know never are, and content the bot may not send to chat_id (photos, polls, ... without that right there) gets this text instead of a "not enough rights" one. The Bot API server answers first only for a message it can't find (MessageToCopyNotFound); copy_messages skips such messages, and forward_message answers "The message can't be forwarded" (MessageCantBeForwarded). Send the content anew with the matching send\_\* method where one exists, or give the bot that right in chat_id.

What to do: copy_message found the message, but tdlib can't copy it into chat_id: service messages, giveaways, giveaway winners, paid media, invoices, widget messages, self-destructing media and a quiz whose correct answers the bot doesn't know never are, and content the bot may not send to chat_id (photos, polls, ... without that right there) gets this text instead of a "not enough rights" one. The Bot API server answers first only for a message it can't find (MessageToCopyNotFound); copy_messages skips such messages, and forward_message answers "The message can't be forwarded" (MessageCantBeForwarded). Send the content anew with the matching send\_\* method where one exists, or give the bot that right in chat_id.

### `MessageCantBeDeleted` { #MessageCantBeDeleted }

Error (tgforge.errors).

```python
class MessageCantBeDeleted(BadRequest)
```

`error_code` 400 with a description containing “message can't be deleted”.

Hint: The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage.

What to do: The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage.

### `MessageCantBeEdited` { #MessageCantBeEdited }

Error (tgforge.errors).

```python
class MessageCantBeEdited(BadRequest)
```

`error_code` 400 with a description containing “message can't be edited”.

Hint: Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage\*: send a new message instead.

What to do: Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage\*: send a new message instead.

### `MessageCantBeForwarded` { #MessageCantBeForwarded }

Error (tgforge.errors).

```python
class MessageCantBeForwarded(BadRequest)
```

`error_code` 400 with a description containing “can't be forwarded”.

Hint: forward_message can't forward the message: it has protected content (has_protected_content of the chat or the message; the chat-wide case says so in the text), is a service message or self-destructing media, or is content the bot may not send to chat_id (photos, polls, ... without that right there). forward_messages and copy_messages answer "Messages can't be forwarded" when none of the messages can be sent. A bot may still copy protected content with copy_message (MessageCantBeCopied lists what can't be copied); otherwise send the content anew with the matching send\_\* method where one exists, or give the bot that right in chat_id.

What to do: forward_message can't forward the message: it has protected content (has_protected_content of the chat or the message; the chat-wide case says so in the text), is a service message or self-destructing media, or is content the bot may not send to chat_id (photos, polls, ... without that right there). forward_messages and copy_messages answer "Messages can't be forwarded" when none of the messages can be sent. A bot may still copy protected content with copy_message (MessageCantBeCopied lists what can't be copied); otherwise send the content anew with the matching send\_\* method where one exists, or give the bot that right in chat_id.

### `MessageCantBePinned` { #MessageCantBePinned }

Error (tgforge.errors).

```python
class MessageCantBePinned(BadRequest)
```

`error_code` 400 with a description containing “message can't be pinned”: Telegram sends “Bad Request: message can't be pinned” (the error catalogue).

Hint: tdlib can't pin a message that is not yet on Telegram's servers (unsent or local); pin_chat_message finds the sent message first, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib can't pin a message that is not yet on Telegram's servers (unsent or local); pin_chat_message finds the sent message first, so a bot sees this only from a modified Bot API server; ask its operator.

### `MessageCantBeUsedInMethod` { #MessageCantBeUsedInMethod }

Error (tgforge.errors).

```python
class MessageCantBeUsedInMethod(BadRequest)
```

`error_code` 400 with a description containing “message can't be used in the method”: Telegram sends “Bad Request: message can't be used in the method” (the error catalogue).

Hint: approve_suggested_post or decline_suggested_post got a message that is no pending suggested post the bot may act on: one already approved or declined, no suggested post at all, one sent by the bot, or one suggested by the channel's side; chat_id must be the channel's direct messages chat. To approve, the bot also needs can_post_messages, and a post whose suggested date is more than a day past can't be approved any more.

What to do: approve_suggested_post or decline_suggested_post got a message that is no pending suggested post the bot may act on: one already approved or declined, no suggested post at all, one sent by the bot, or one suggested by the channel's side; chat_id must be the channel's direct messages chat. To approve, the bot also needs can_post_messages, and a post whose suggested date is more than a day past can't be approved any more.

### `MessageContentTypeCantBeUsedInAlbum` { #MessageContentTypeCantBeUsedInAlbum }

Error (tgforge.errors).

```python
class MessageContentTypeCantBeUsedInAlbum(BadRequest)
```

`error_code` 400 with a description containing “message content type can't be used in an album”: Telegram sends “Bad Request: message content type can't be used in an album” (the error catalogue).

Hint: edit_message_media would turn an item of an album into an animation, which albums can't hold: give the item a photo, live photo or video, an audio in an audio album, or a document in a document album.

What to do: edit_message_media would turn an item of an album into an animation, which albums can't hold: give the item a photo, live photo or video, an audio in an audio album, or a document in a document album.

### `MessageEntityPreCodeLanguageMustBeEncodedInUtf8` { #MessageEntityPreCodeLanguageMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class MessageEntityPreCodeLanguageMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “messageentityprecode.language must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityPreCode.language must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the language of a "pre" entity arrived invalid from one of two sources: a text with parse_mode="HTML" whose &lt;code class="language-..."> holds a numeric character reference from &amp;#xD800; to &amp;#xDFFF; (tdlib decodes attributes without a check), so write the language in plain characters; or entities passed as a str, e.g. made with json.dumps, whose language holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, so pass MessageEntity objects.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the language of a "pre" entity arrived invalid from one of two sources: a text with parse_mode="HTML" whose &lt;code class="language-..."> holds a numeric character reference from &amp;#xD800; to &amp;#xDFFF; (tdlib decodes attributes without a check), so write the language in plain characters; or entities passed as a str, e.g. made with json.dumps, whose language holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, so pass MessageEntity objects.

### `MessageEntityTextUrlUrlMustBeEncodedInUtf8` { #MessageEntityTextUrlUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class MessageEntityTextUrlUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “messageentitytexturl.url must be encoded in utf-8”: Telegram sends “Bad Request: messageEntityTextUrl.url must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the url of a "text_link" entity arrived invalid from one of two sources: a text with parse_mode="HTML" whose &lt;a href="..."> holds a numeric character reference from &amp;#xD800; to &amp;#xDFFF; (tdlib decodes attributes without a check), so write the URL in plain characters; or entities passed as a str, e.g. made with json.dumps, whose url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, so pass MessageEntity objects.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the url of a "text_link" entity arrived invalid from one of two sources: a text with parse_mode="HTML" whose &lt;a href="..."> holds a numeric character reference from &amp;#xD800; to &amp;#xDFFF; (tdlib decodes attributes without a check), so write the URL in plain characters; or entities passed as a str, e.g. made with json.dumps, whose url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, so pass MessageEntity objects.

### `MessageHasNoFile` { #MessageHasNoFile }

Error (tgforge.errors).

```python
class MessageHasNoFile(BadRequest)
```

`error_code` 400 with a description containing “message has no file”: Telegram sends “Bad Request: message has no file” (the error catalogue).

Hint: tdlib could not build the media of a game or story business message; a game the bot sends with business_connection_id always has it, and the Bot API server sends no story messages, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib could not build the media of a game or story business message; a game the bot sends with business_connection_id always has it, and the Bot API server sends no story messages, so a bot sees this only from a modified Bot API server; ask its operator.

### `MessageHasWrongType` { #MessageHasWrongType }

Error (tgforge.errors).

```python
class MessageHasWrongType(BadRequest)
```

`error_code` 400 with a description containing “message has wrong type”: Telegram sends “Bad Request: message has wrong type” (the error catalogue).

Hint: tdlib got a message that is not a group call, successful payment or giveaway message for a request about one; those requests are user accounts' and tdlib refuses them to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a message that is not a group call, successful payment or giveaway message for a request about one; those requests are user accounts' and tdlib refuses them to bots first, so no Bot API method is known to cause it.

### `MessageIdInvalid` { #MessageIdInvalid }

Error (tgforge.errors).

```python
class MessageIdInvalid(BadRequest)
```

`error_code` 400 with a description containing “message_id_invalid”.

Hint: The message_id is not a message of this chat: take message ids from updates of that same chat.

What to do: The message_id is not a message of this chat: take message ids from updates of that same chat.

### `MessageIdentifierIsNotSpecified` { #MessageIdentifierIsNotSpecified }

Error (tgforge.errors).

```python
class MessageIdentifierIsNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “message identifier is not specified”: Telegram sends “Bad Request: message identifier is not specified” (the error catalogue).

Hint: An edit_message\_… method (edit_message_text, edit_message_caption, edit_message_media, edit_message_live_location, stop_message_live_location, edit_message_widget_data, edit_message_reply_markup), set_game_score or get_game_high_scores got neither chat_id and message_id nor a non-empty inline_message_id. Pass chat_id and message_id for a message in a chat, or the inline_message_id of the update (CallbackQuery, ChosenInlineResult) for a message sent via inline mode.

What to do: An edit_message\_… method (edit_message_text, edit_message_caption, edit_message_media, edit_message_live_location, stop_message_live_location, edit_message_widget_data, edit_message_reply_markup), set_game_score or get_game_high_scores got neither chat_id and message_id nor a non-empty inline_message_id. Pass chat_id and message_id for a message in a chat, or the inline_message_id of the update (CallbackQuery, ChosenInlineResult) for a message sent via inline mode.

### `MessageIdentifierMustBeNumber` { #MessageIdentifierMustBeNumber }

Error (tgforge.errors).

```python
class MessageIdentifierMustBeNumber(BadRequest)
```

`error_code` 400 with a description containing “message identifier must be a number”: Telegram sends “Bad Request: message identifier must be a Number” (the error catalogue).

Hint: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is neither a number nor a str (a Message object or None, for example): pass the int ids, such as message.message_id for each message.

What to do: An item of message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is neither a number nor a str (a Message object or None, for example): pass the int ids, such as message.message_id for each message.

### `MessageIdentifiersAreNotSpecified` { #MessageIdentifiersAreNotSpecified }

Error (tgforge.errors).

```python
class MessageIdentifiersAreNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “message identifiers are not specified”: Telegram sends “Bad Request: message identifiers are not specified” (the error catalogue).

Hint: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is missing or an empty str, or an empty list in forward_messages or copy_messages: pass a list of 1-100 message ids, such as \[message.message_id\].

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages is missing or an empty str, or an empty list in forward_messages or copy_messages: pass a list of 1-100 message ids, such as \[message.message_id\].

### `MessageIdentifiersMustBeInStrictlyIncreasingOrder` { #MessageIdentifiersMustBeInStrictlyIncreasingOrder }

Error (tgforge.errors).

```python
class MessageIdentifiersMustBeInStrictlyIncreasingOrder(BadRequest)
```

`error_code` 400 with a description containing “message identifiers must be in a strictly increasing order”: Telegram sends “Bad Request: message identifiers must be in a strictly increasing order” (the error catalogue).

Hint: message_ids of forward_messages / copy_messages must be sorted ascending without repeats: pass sorted(set(ids)), which also keeps the messages in the order they were sent.

What to do: message_ids of forward_messages / copy_messages must be sorted ascending without repeats: pass sorted(set(ids)), which also keeps the messages in the order they were sent.

### `MessageIdsEmpty` { #MessageIdsEmpty }

Error (tgforge.errors).

```python
class MessageIdsEmpty(BadRequest)
```

`error_code` 400 with a description containing “message_ids_empty”: Telegram sends “Bad Request: MESSAGE_IDS_EMPTY” (the error catalogue).

Hint: Telegram's servers found no valid message among the ids given (MESSAGE_IDS_EMPTY): check that the messages of message_ids still exist in that chat.

What to do: Telegram's servers found no valid message among the ids given (MESSAGE_IDS_EMPTY): check that the messages of message_ids still exist in that chat.

### `MessageIsNotAnimatedEmojiMessage` { #MessageIsNotAnimatedEmojiMessage }

Error (tgforge.errors).

```python
class MessageIsNotAnimatedEmojiMessage(BadRequest)
```

`error_code` 400 with a description containing “message is not an animated emoji message”: Telegram sends “Bad Request: message is not an animated emoji message” (the error catalogue).

Hint: Only clicking an animated emoji in a message, an action of a user account, gives this; tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: Only clicking an animated emoji in a message, an action of a user account, gives this; tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `MessageIsNotPoll` { #MessageIsNotPoll }

Error (tgforge.errors).

```python
class MessageIsNotPoll(BadRequest)
```

`error_code` 400 with a description containing “message is not a poll”: Telegram sends “Bad Request: message is not a poll” (the error catalogue).

Hint: stop_poll got the id of a message that is not a poll: pass the message_id of the Message send_poll returned, in the same chat.

What to do: stop_poll got the id of a message that is not a poll: pass the message_id of the Message send_poll returned, in the same chat.

### `MessageIsTooLong` { #MessageIsTooLong }

Error (tgforge.errors).

```python
class MessageIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “message is too long”.

Hint: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send\_&lt;media> with a caption, reply_to, answer_to), which sends several messages.

What to do: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send\_&lt;media> with a caption, reply_to, answer_to), which sends several messages.

### `MessageIsTooOldToBeReSentAutomatically` { #MessageIsTooOldToBeReSentAutomatically }

Error (tgforge.errors).

```python
class MessageIsTooOldToBeReSentAutomatically(BadRequest)
```

`error_code` 400 with a description containing “message is too old to be re-sent automatically”: Telegram sends “Bad Request: message is too old to be re-sent automatically” (the error catalogue).

Hint: tdlib refused to re-send a failed message because it failed too long ago: send the content anew with the matching send\_\* method rather than relying on an automatic resend.

What to do: tdlib refused to re-send a failed message because it failed too long ago: send the content anew with the matching send\_\* method rather than relying on an automatic resend.

### `MessageMediaCantBeEdited` { #MessageMediaCantBeEdited }

Error (tgforge.errors).

```python
class MessageMediaCantBeEdited(BadRequest)
```

`error_code` 400 with a description containing “message media can't be edited”: Telegram sends “Bad Request: message media can't be edited” (the error catalogue).

Hint: edit_message_media can't replace this message's media: it works on a message the bot may edit (one it sent, or a channel post with the can_edit_messages right; not a forwarded one) that holds an animation, audio, document, photo, live photo or video, or a text or rich message; not on a sticker, voice, video note, location, poll or the like.

What to do: edit_message_media can't replace this message's media: it works on a message the bot may edit (one it sent, or a channel post with the can_edit_messages right; not a forwarded one) that holds an animation, audio, document, photo, live photo or video, or a text or rich message; not on a sticker, voice, video note, location, poll or the like.

### `MessageMustHaveSender` { #MessageMustHaveSender }

Error (tgforge.errors).

```python
class MessageMustHaveSender(BadRequest)
```

`error_code` 400 with a description containing “the message must have a sender”: Telegram sends “Bad Request: the message must have a sender” (the error catalogue).

Hint: tdlib got a local message without a sender; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a local message without a sender; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

### `MessageNotFound` { #MessageNotFound }

Error (tgforge.errors).

```python
class MessageNotFound(BadRequest)
```

`error_code` 400 with a description containing “message not found”: Telegram sends “Bad Request: message not found” (the error catalogue).

Hint: The message was gone when Telegram acted on it (deleted meanwhile, or not in chat_id): take chat_id and message_id from the same Message; a deleted message cannot be used, so skip it.

What to do: The message was gone when Telegram acted on it (deleted meanwhile, or not in chat_id): take chat_id and message_id from the same Message; a deleted message cannot be used, so skip it.

### `MessageNotModified` { #MessageNotModified }

Error (tgforge.errors).

```python
class MessageNotModified(BadRequest)
```

`error_code` 400 with a description containing “message is not modified”.

Hint: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

What to do: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

### `MessagePollNotFound` { #MessagePollNotFound }

Error (tgforge.errors).

```python
class MessagePollNotFound(BadRequest)
```

`error_code` 400 with a description containing “message poll not found”: Telegram sends “Bad Request: message poll not found” (the error catalogue).

Hint: stop_poll stopped the poll, but the message the Bot API server holds (or got back for a business message) is no poll, an unexpected state: the poll is most likely stopped already; check the chat instead of retrying.

What to do: stop_poll stopped the poll, but the message the Bot API server holds (or got back for a business message) is no poll, an unexpected state: the poll is most likely stopped already; check the chat instead of retrying.

### `MessageSendFailed` { #MessageSendFailed }

Error (tgforge.errors).

```python
class MessageSendFailed(BadRequest)
```

`error_code` 400 with a description containing “message send failed”: Telegram sends “Bad Request: message send failed” (the error catalogue).

Hint: Telegram failed to send the message and gave no more precise reason: send it again.

What to do: Telegram failed to send the message and gave no more precise reason: send it again.

### `MessageSenderIsNotAccessible` { #MessageSenderIsNotAccessible }

Error (tgforge.errors).

```python
class MessageSenderIsNotAccessible(BadRequest)
```

`error_code` 400 with a description containing “message sender is not accessible”: Telegram sends “Bad Request: message sender is not accessible” (the error catalogue).

Hint: tdlib can't use the user or chat whose messages the request is about, as the bot has not met that sender: take the sender's id from an update of their messages.

What to do: tdlib can't use the user or chat whose messages the request is about, as the bot has not met that sender: take the sender's id from an update of their messages.

### `MessageSenderMustBeNonEmpty` { #MessageSenderMustBeNonEmpty }

Error (tgforge.errors).

```python
class MessageSenderMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “message sender must be non-empty”: Telegram sends “Bad Request: message sender must be non-empty” (the error catalogue).

Hint: tdlib got no message sender where it needs one; the Bot API server always builds the sender (with neither user_id nor actor_chat_id it answers "sender_chat_id is empty" itself), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got no message sender where it needs one; the Bot API server always builds the sender (with neither user_id nor actor_chat_id it answers "sender_chat_id is empty" itself), so a bot sees this only from a modified Bot API server; ask its operator.

### `MessageTextIsEmpty` { #MessageTextIsEmpty }

Error (tgforge.errors).

```python
class MessageTextIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “message text is empty”.

Hint: Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character.

What to do: Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character.

### `MessageThreadNotFound` { #MessageThreadNotFound }

Error (tgforge.errors).

```python
class MessageThreadNotFound(BadRequest)
```

`error_code` 400 with a description containing “message thread not found”.

Hint: message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic.

What to do: message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic.

### `MessageToCopyNotFound` { #MessageToCopyNotFound }

Error (tgforge.errors).

```python
class MessageToCopyNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to copy not found”: Telegram sends “Bad Request: message to copy not found” (the error catalogue).

Hint: copy_message found no message_id in from_chat_id: the message was deleted, belongs to another chat (ids are counted per chat, so take from_chat_id and message_id from the same Message), or the bot is no member of the supergroup or channel from_chat_id names.

What to do: copy_message found no message_id in from_chat_id: the message was deleted, belongs to another chat (ids are counted per chat, so take from_chat_id and message_id from the same Message), or the bot is no member of the supergroup or channel from_chat_id names.

### `MessageToDeleteNotFound` { #MessageToDeleteNotFound }

Error (tgforge.errors).

```python
class MessageToDeleteNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to delete not found”.

Hint: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

What to do: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

### `MessageToDeleteReactionsNotFound` { #MessageToDeleteReactionsNotFound }

Error (tgforge.errors).

```python
class MessageToDeleteReactionsNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to delete reactions not found”: Telegram sends “Bad Request: message to delete reactions not found” (the error catalogue).

Hint: delete_message_reaction found no message_id in chat_id: the message was deleted or belongs to another chat; nothing is left to remove, so this can usually be ignored.

What to do: delete_message_reaction found no message_id in chat_id: the message was deleted or belongs to another chat; nothing is left to remove, so this can usually be ignored.

### `MessageToEditNotFound` { #MessageToEditNotFound }

Error (tgforge.errors).

```python
class MessageToEditNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to edit not found”.

Hint: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

What to do: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

### `MessageToForwardNotFound` { #MessageToForwardNotFound }

Error (tgforge.errors).

```python
class MessageToForwardNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to forward not found”: Telegram sends “Bad Request: message to forward not found” (the error catalogue).

Hint: forward_message found no message_id in from_chat_id: the message was deleted or belongs to another chat, so take from_chat_id and message_id from the same Message. forward_message, forward_messages and copy_messages also give it when the bot is no member of the supergroup or channel from_chat_id names.

What to do: forward_message found no message_id in from_chat_id: the message was deleted or belongs to another chat, so take from_chat_id and message_id from the same Message. forward_message, forward_messages and copy_messages also give it when the bot is no member of the supergroup or channel from_chat_id names.

### `MessageToGetGameHighScoresNotFound` { #MessageToGetGameHighScoresNotFound }

Error (tgforge.errors).

```python
class MessageToGetGameHighScoresNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to get game high scores not found”: Telegram sends “Bad Request: message to get game high scores not found” (the error catalogue).

Hint: get_game_high_scores found no message_id in chat_id (deleted, of another chat, or message_id missing), or the bot is no longer a member of the supergroup or channel: pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

What to do: get_game_high_scores found no message_id in chat_id (deleted, of another chat, or message_id missing), or the bot is no longer a member of the supergroup or channel: pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

### `MessageToPinNotFound` { #MessageToPinNotFound }

Error (tgforge.errors).

```python
class MessageToPinNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to pin not found”: Telegram sends “Bad Request: message to pin not found” (the error catalogue).

Hint: pin_chat_message got a message_id that is no message of chat_id (deleted, or of another chat): pin only a message of that chat the bot got in an update or sent itself.

What to do: pin_chat_message got a message_id that is no message of chat_id (deleted, or of another chat): pin only a message of that chat the bot got in an update or sent itself.

### `MessageToReactNotFound` { #MessageToReactNotFound }

Error (tgforge.errors).

```python
class MessageToReactNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to react not found”: Telegram sends “Bad Request: message to react not found” (the error catalogue).

Hint: set_message_reaction found no message_id in chat_id: react only to messages of that chat the bot has seen in an update; a deleted message or one of another chat gives this error.

What to do: set_message_reaction found no message_id in chat_id: react only to messages of that chat the bot has seen in an update; a deleted message or one of another chat gives this error.

### `MessageToSetGameScoreNotFound` { #MessageToSetGameScoreNotFound }

Error (tgforge.errors).

```python
class MessageToSetGameScoreNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to set game score not found”: Telegram sends “Bad Request: message to set game score not found” (the error catalogue).

Hint: set_game_score found no message_id in chat_id (deleted, of another chat, or message_id missing), or the bot is no longer a member of the supergroup or channel: pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

What to do: set_game_score found no message_id in chat_id (deleted, of another chat, or message_id missing), or the bot is no longer a member of the supergroup or channel: pass chat_id and message_id of the game message the bot sent, or only inline_message_id for a game sent in inline mode.

### `MessageToUnpinNotFound` { #MessageToUnpinNotFound }

Error (tgforge.errors).

```python
class MessageToUnpinNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to unpin not found”: Telegram sends “Bad Request: message to unpin not found” (the error catalogue).

Hint: unpin_chat_message found nothing to unpin: without message_id, the chat has no pinned message; with it, the message is deleted or belongs to another chat. Take the id from ChatFullInfo.pinned_message (get_chat), or treat it as already unpinned.

What to do: unpin_chat_message found nothing to unpin: without message_id, the chat has no pinned message; with it, the message is deleted or belongs to another chat. Take the id from ChatFullInfo.pinned_message (get_chat), or treat it as already unpinned.

### `MessageTooLong` { #MessageTooLong }

Error (tgforge.errors).

```python
class MessageTooLong(BadRequest)
```

`error_code` 400 with a description containing “message_too_long”: Telegram sends “Bad Request: MESSAGE_TOO_LONG” (the error catalogue).

Hint: Telegram's servers found a text too long (MESSAGE_TOO_LONG). A send, albums included, reports this as MessageIsTooLong, so it came from another request, such as edit_message_text or edit_message_caption: shorten the text (4096 characters, 1024 for a caption) or send the rest as a new message.

What to do: Telegram's servers found a text too long (MESSAGE_TOO_LONG). A send, albums included, reports this as MessageIsTooLong, so it came from another request, such as edit_message_text or edit_message_caption: shorten the text (4096 characters, 1024 for a caption) or send the rest as a new message.

### `MessageWasNotForwarded` { #MessageWasNotForwarded }

Error (tgforge.errors).

```python
class MessageWasNotForwarded(BadRequest)
```

`error_code` 400 with a description containing “message was not forwarded”: Telegram sends “Bad Request: message was not forwarded” (the error catalogue).

Hint: Telegram's servers accepted the forward but answered without the new message: retry once, and if it repeats, check the message in from_chat_id before forwarding it again.

What to do: Telegram's servers accepted the forward but answered without the new message: retry once, and if it repeats, check the message in from_chat_id before forwarding it again.

### `MessageWasNotSent` { #MessageWasNotSent }

Error (tgforge.errors).

```python
class MessageWasNotSent(BadRequest)
```

`error_code` 400 with a description containing “message was not sent”: Telegram sends “Bad Request: message was not sent” (the error catalogue).

Hint: Telegram's answer to send_media_group lacked one item of the album, which did not go out (the others may have been sent): retry that item once; if it repeats, check its file and caption, as Telegram filtered that one.

What to do: Telegram's answer to send_media_group lacked one item of the album, which did not go out (the others may have been sent): retry that item once; if it repeats, check its file and caption, as Telegram filtered that one.

### `MessageWithPollToStopNotFound` { #MessageWithPollToStopNotFound }

Error (tgforge.errors).

```python
class MessageWithPollToStopNotFound(BadRequest)
```

`error_code` 400 with a description containing “message with poll to stop not found”: Telegram sends “Bad Request: message with poll to stop not found” (the error catalogue).

Hint: stop_poll found no message_id in chat_id: the poll message was deleted or belongs to another chat; take both from the Message that send_poll returned.

What to do: stop_poll found no message_id in chat_id: the poll message was deleted or belongs to another chat; take both from the Message that send_poll returned.

### `MessageWithWidgetToEditNotFound` { #MessageWithWidgetToEditNotFound }

Error (tgforge.errors).

```python
class MessageWithWidgetToEditNotFound(BadRequest)
```

`error_code` 400 with a description containing “message with widget to edit not found”: Telegram sends “Bad Request: message with widget to edit not found” (the error catalogue).

Hint: edit_message_widget_data found no message_id in chat_id: ids are counted per chat, the message may have been deleted, or the bot is no longer a member of the supergroup or channel; for a widget sent in inline mode, pass inline_message_id instead.

What to do: edit_message_widget_data found no message_id in chat_id: ids are counted per chat, the message may have been deleted, or the bot is no longer a member of the supergroup or channel; for a widget sent in inline mode, pass inline_message_id instead.

### `MessagesCanBeScheduledTillOnlineOnlyInPrivateChats` { #MessagesCanBeScheduledTillOnlineOnlyInPrivateChats }

Error (tgforge.errors).

```python
class MessagesCanBeScheduledTillOnlineOnlyInPrivateChats(BadRequest)
```

`error_code` 400 with a description containing “messages can be scheduled till online only in private chats”: Telegram sends “Bad Request: messages can be scheduled till online only in private chats” (the error catalogue).

Hint: tdlib refuses "send when online" outside a private chat; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

What to do: tdlib refuses "send when online" outside a private chat; only user accounts schedule messages (the Bot API server sends none, and tdlib refuses a bot's schedule first), so no Bot API method is known to cause it.

### `MessagesCanSelfDestructOnlyInPrivateChats` { #MessagesCanSelfDestructOnlyInPrivateChats }

Error (tgforge.errors).

```python
class MessagesCanSelfDestructOnlyInPrivateChats(BadRequest)
```

`error_code` 400 with a description containing “messages can self-destruct only in private chats”: Telegram sends “Bad Request: messages can self-destruct only in private chats” (the error catalogue).

Hint: tdlib got media set to self-destruct for a chat that is not a private one; the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got media set to self-destruct for a chat that is not a private one; the Bot API server never marks media so, so a bot sees this only from a modified Bot API server; ask its operator.

### `MessagesCantBeExplicitlySentToSavedMessagesTopic` { #MessagesCantBeExplicitlySentToSavedMessagesTopic }

Error (tgforge.errors).

```python
class MessagesCantBeExplicitlySentToSavedMessagesTopic(BadRequest)
```

`error_code` 400 with a description containing “messages can't be explicitly sent to a saved messages topic”: Telegram sends “Bad Request: messages can't be explicitly sent to a Saved Messages topic” (the error catalogue).

Hint: tdlib was asked to send into a Saved Messages topic, which takes no message sent to it directly; the Bot API server never sends there, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to send into a Saved Messages topic, which takes no message sent to it directly; the Bot API server never sends there, so a bot sees this only from a modified Bot API server; ask its operator.

### `MessagesCantBePinnedOnlyForSelfInChat` { #MessagesCantBePinnedOnlyForSelfInChat }

Error (tgforge.errors).

```python
class MessagesCantBePinnedOnlyForSelfInChat(BadRequest)
```

`error_code` 400 with a description containing “messages can't be pinned only for self in the chat”: Telegram sends “Bad Request: messages can't be pinned only for self in the chat” (the error catalogue).

Hint: tdlib was asked to pin a message for the bot alone, which only a private chat allows; pin_chat_message always pins for everyone, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to pin a message for the bot alone, which only a private chat allows; pin_chat_message always pins for everyone, so a bot sees this only from a modified Bot API server; ask its operator.

### `MessagesMustNotBeSentToSelf` { #MessagesMustNotBeSentToSelf }

Error (tgforge.errors).

```python
class MessagesMustNotBeSentToSelf(BadRequest)
```

`error_code` 400 with a description containing “messages must not be sent to self”: Telegram sends “Bad Request: messages must not be sent to self” (the error catalogue).

Hint: A method called with business_connection_id got the business account's own chat as chat_id (BusinessConnection.user_chat_id): business messages go to the account's chats with other users, so pass the chat.id of the business message instead.

What to do: A method called with business_connection_id got the business account's own chat as chat_id (BusinessConnection.user_chat_id): business messages go to the account's chats with other users, so pass the chat.id of the business message instead.

### `MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji` { #MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji }

Error (tgforge.errors).

```python
class MethodCanBeUsedToSetThumbnailOnlyForCustomEmoji(BadRequest)
```

`error_code` 400 with a description containing “the method can be used to set thumbnail only for custom emoji sticker sets”: Telegram sends “Bad Request: the method can be used to set thumbnail only for custom emoji sticker sets” (the error catalogue).

Hint: set_custom_emoji_sticker_set_thumbnail was called for a regular or mask sticker set: set the thumbnail of those with set_sticker_set_thumbnail.

What to do: set_custom_emoji_sticker_set_thumbnail was called for a regular or mask sticker set: set the thumbnail of those with set_sticker_set_thumbnail.

### `MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker` { #MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker }

Error (tgforge.errors).

```python
class MethodCantBeUsedToSetThumbnailOfCustomEmojiSticker(BadRequest)
```

`error_code` 400 with a description containing “the method can't be used to set thumbnail of custom emoji sticker sets”: Telegram sends “Bad Request: the method can't be used to set thumbnail of custom emoji sticker sets” (the error catalogue).

Hint: set_sticker_set_thumbnail was called for a custom emoji sticker set: use set_custom_emoji_sticker_set_thumbnail with the custom_emoji_id of a sticker of the set.

What to do: set_sticker_set_thumbnail was called for a custom emoji sticker set: use set_custom_emoji_sticker_set_thumbnail with the custom_emoji_id of a sticker of the set.

### `MethodForSupergroupsOnly` { #MethodForSupergroupsOnly }

Error (tgforge.errors).

```python
class MethodForSupergroupsOnly(BadRequest)
```

`error_code` 400 with a description containing “method is available only in supergroups”.

Hint: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

What to do: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

### `MethodIsAvailableOnlyInGroupsAndSupergroups` { #MethodIsAvailableOnlyInGroupsAndSupergroups }

Error (tgforge.errors).

```python
class MethodIsAvailableOnlyInGroupsAndSupergroups(BadRequest)
```

`error_code` 400 with a description containing “method is available only in groups and supergroups”: Telegram sends “Bad Request: method is available only in groups and supergroups” (the error catalogue).

Hint: set_chat_administrator_custom_title or set_chat_member_tag got the chat_id of a private chat or a channel: custom titles and member tags exist in groups and supergroups only, so pass such a chat.

What to do: set_chat_administrator_custom_title or set_chat_member_tag got the chat_id of a private chat or a channel: custom titles and member tags exist in groups and supergroups only, so pass such a chat.

### `MethodIsAvailableOnlyInSupergroupAndChannelChats` { #MethodIsAvailableOnlyInSupergroupAndChannelChats }

Error (tgforge.errors).

```python
class MethodIsAvailableOnlyInSupergroupAndChannelChats(BadRequest)
```

`error_code` 400 with a description containing “method is available only in supergroup and channel chats”: Telegram sends “Bad Request: method is available only in supergroup and channel chats” (the error catalogue).

Hint: promote_chat_member or unban_chat_member got the chat_id of a basic group or a private chat: the Bot API server takes these methods for supergroups and channels only. A basic group becomes a supergroup when its owner upgrades it, under a new chat id (Message.migrate_to_chat_id).

What to do: promote_chat_member or unban_chat_member got the chat_id of a basic group or a private chat: the Bot API server takes these methods for supergroups and channels only. A basic group becomes a supergroup when its owner upgrades it, under a new chat id (Message.migrate_to_chat_id).

### `MethodNotFound` { #MethodNotFound }

Error (tgforge.errors).

```python
class MethodNotFound(NotFound)
```

`error_code` 404 with a description containing “method not found”: Telegram sends “Not Found: method not found” (the error catalogue).

Hint: The Bot API server knows no method of that name: check the name passed to bot.call(), the docs name such as "sendMessage"; or, when base_url points to your own Bot API server, update that server: it is older than the Bot API version that added the method.

What to do: The Bot API server knows no method of that name: check the name passed to bot.call(), the docs name such as "sendMessage"; or, when base_url points to your own Bot API server, update that server: it is older than the Bot API version that added the method.

### `MsgIdInvalid` { #MsgIdInvalid }

Error (tgforge.errors).

```python
class MsgIdInvalid(BadRequest)
```

`error_code` 400 with a description containing “msg_id_invalid”: Telegram sends “Bad Request: MSG_ID_INVALID” (the error catalogue).

Hint: Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted.

What to do: Telegram's servers rejected a message identifier of the request (MSG_ID_INVALID): the id names no message of that chat as the server sees it; never reuse a message_id across chats or after the message was deleted.

### `MsgWaitFailed` { #MsgWaitFailed }

Error (tgforge.errors).

```python
class MsgWaitFailed(BadRequest)
```

`error_code` 400 with a description containing “msg_wait_failed”: Telegram sends “Bad Request: MSG_WAIT_FAILED” (the error catalogue).

Hint: Telegram's servers didn't run a request because one it had to wait for failed (MSG_WAIT_FAILED); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

What to do: Telegram's servers didn't run a request because one it had to wait for failed (MSG_WAIT_FAILED); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

### `MsgWaitTimeout` { #MsgWaitTimeout }

Error (tgforge.errors).

```python
class MsgWaitTimeout(BadRequest)
```

`error_code` 400 with a description containing “msg_wait_timeout”: Telegram sends “Bad Request: MSG_WAIT_TIMEOUT” (the error catalogue).

Hint: Telegram's servers didn't run a request because one it had to wait for took too long (MSG_WAIT_TIMEOUT); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

What to do: Telegram's servers didn't run a request because one it had to wait for took too long (MSG_WAIT_TIMEOUT); tdlib sends such requests again itself, so a bot is not expected to see it; if it does, send the request again.

### `MtprotoClusterInvalid` { #MtprotoClusterInvalid }

Error (tgforge.errors).

```python
class MtprotoClusterInvalid(BadRequest)
```

`error_code` 400 with a description containing “mtproto_cluster_invalid”: Telegram sends “Bad Request: MTPROTO_CLUSTER_INVALID” (the error catalogue).

Hint: Telegram's servers refused the data center a file_id names for its file: pass the file_id exactly as received; if it was, upload the file again with InputFile.

What to do: Telegram's servers refused the data center a file_id names for its file: pass the file_id exactly as received; if it was, upload the file again with InputFile.

### `NameMustBeNonEmpty` { #NameMustBeNonEmpty }

Error (tgforge.errors).

```python
class NameMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “name must be non-empty”: Telegram sends “Bad Request: name must be non-empty” (the error catalogue).

Hint: The topic name is empty, or only spaces once Telegram trims it: create_forum_topic and edit_general_forum_topic take 1-128 characters; edit_forum_topic keeps the current name when name is left out.

What to do: The topic name is empty, or only spaces once Telegram trims it: create_forum_topic and edit_general_forum_topic take 1-128 characters; edit_forum_topic keeps the current name when name is left out.

### `NeedAdministratorRightsInChannelChat` { #NeedAdministratorRightsInChannelChat }

Error (tgforge.errors).

```python
class NeedAdministratorRightsInChannelChat(BadRequest)
```

`error_code` 400 with a description containing “need administrator rights in the channel chat”: Telegram sends “Bad Request: need administrator rights in the channel chat” (the error catalogue).

Hint: The bot may not post in this channel: make it an administrator with the can_post_messages right.

What to do: The bot may not post in this channel: make it an administrator with the can_post_messages right.

### `NeedFullLocalOrGenerate` { #NeedFullLocalOrGenerate }

Error (tgforge.errors).

```python
class NeedFullLocalOrGenerate(BadRequest)
```

`error_code` 400 with a description containing “need full local (or generate, or inactive remote) location for upload”: Telegram sends “Bad Request: need full local (or generate, or inactive remote) location for upload” (the error catalogue).

Hint: Telegram had to upload a file anew but holds neither its contents nor a way to fetch them (a file_id that cannot be reused here): pass the file's contents as InputFile.

What to do: Telegram had to upload a file anew but holds neither its contents nor a way to fetch them (a file_id that cannot be reused here): pass the file's contents as InputFile.

### `NeedOwnerRightsInGroupChat` { #NeedOwnerRightsInGroupChat }

Error (tgforge.errors).

```python
class NeedOwnerRightsInGroupChat(BadRequest)
```

`error_code` 400 with a description containing “need owner rights in the group chat”: Telegram sends “Bad Request: need owner rights in the group chat” (the error catalogue).

Hint: tdlib needs a basic group's creator rights to change its administrators, which a bot never has; the Bot API server answers every basic-group request that would get here itself first, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib needs a basic group's creator rights to change its administrators, which a bot never has; the Bot API server answers every basic-group request that would get here itself first, so a bot sees this only from a modified Bot API server; ask its operator.

### `NewFilesCantBeUploadedUsingMethod` { #NewFilesCantBeUploadedUsingMethod }

Error (tgforge.errors).

```python
class NewFilesCantBeUploadedUsingMethod(BadRequest)
```

`error_code` 400 with a description containing “new files can't be uploaded using the method”: Telegram sends “Bad Request: new files can't be uploaded using the method” (the error catalogue).

Hint: This method takes only files already on Telegram, not a new upload: pass the file_id of a file sent before (from the Message that carried it) instead of an InputFile.

What to do: This method takes only files already on Telegram, not a new upload: pass the file_id of a file sent before (from the Message that carried it) instead of an InputFile.

### `NewPermissionsMustBeNonEmpty` { #NewPermissionsMustBeNonEmpty }

Error (tgforge.errors).

```python
class NewPermissionsMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “new permissions must be non-empty”: Telegram sends “Bad Request: new permissions must be non-empty” (the error catalogue).

Hint: tdlib got no permissions object for the chat; the Bot API server builds one from the permissions of set_chat_permissions, or fails first when it can't parse them, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got no permissions object for the chat; the Bot API server builds one from the permissions of set_chat_permissions, or fails first when it can't parse them, so a bot sees this only from a modified Bot API server; ask its operator.

### `NewProfilePhotoMustBeNonEmpty` { #NewProfilePhotoMustBeNonEmpty }

Error (tgforge.errors).

```python
class NewProfilePhotoMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “new profile photo must be non-empty”: Telegram sends “Bad Request: new profile photo must be non-empty” (the error catalogue).

Hint: tdlib got no new profile photo for the bot; the Bot API server rejects a set_my_profile_photo without a photo itself ("photo isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator. To remove the photo, call remove_my_profile_photo.

What to do: tdlib got no new profile photo for the bot; the Bot API server rejects a set_my_profile_photo without a photo itself ("photo isn't specified"), so a bot sees this only from a modified Bot API server; ask its operator. To remove the photo, call remove_my_profile_photo.

### `NoLocation` { #NoLocation }

Error (tgforge.errors).

```python
class NoLocation(BadRequest)
```

`error_code` 400 with a description containing “no location”: Telegram sends “Bad Request: no location” (the error catalogue).

Hint: tdlib found no location of the file where it needed one, an internal state of the Bot API server's tdlib: send the request again; if it repeats, take the file_id anew from an update or upload the file with InputFile.

What to do: tdlib found no location of the file where it needed one, an internal state of the Bot API server's tdlib: send the request again; if it repeats, take the file_id anew from an update or upload the file with InputFile.

### `NoTextToEdit` { #NoTextToEdit }

Error (tgforge.errors).

```python
class NoTextToEdit(BadRequest)
```

`error_code` 400 with a description containing “there is no text in the message to edit”.

Hint: The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media.

What to do: The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media.

### `NoWriteAccess` { #NoWriteAccess }

Error (tgforge.errors).

```python
class NoWriteAccess(BadRequest)
```

`error_code` 400 with a description containing “have no write access to the chat”.

Hint: The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction.

What to do: The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction.

### `NonAnonymousPollsCantBeSentToChannelChats` { #NonAnonymousPollsCantBeSentToChannelChats }

Error (tgforge.errors).

```python
class NonAnonymousPollsCantBeSentToChannelChats(BadRequest)
```

`error_code` 400 with a description containing “non-anonymous polls can't be sent to channel chats”: Telegram sends “Bad Request: non-anonymous polls can't be sent to channel chats” (the error catalogue).

Hint: Polls in channels are always anonymous: send_poll got is_anonymous=False for a channel (leave it out or pass True there), or forward_message(s) or copy_message(s) would put a non-anonymous poll into a channel.

What to do: Polls in channels are always anonymous: send_poll got is_anonymous=False for a channel (leave it out or pass True there), or forward_message(s) or copy_message(s) would put a non-anonymous poll into a channel.

### `NotEnoughRights` { #NotEnoughRights }

Error (tgforge.errors).

```python
class NotEnoughRights(BadRequest)
```

`error_code` 400 with a description containing “not enough rights”.

Hint: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

What to do: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

### `NotEnoughRightsToChangeUserEmojiStatus` { #NotEnoughRightsToChangeUserEmojiStatus }

Error (tgforge.errors).

```python
class NotEnoughRightsToChangeUserEmojiStatus(Forbidden)
```

`error_code` 403 with a description containing “not enough rights to change the user's emoji status”: Telegram sends “Forbidden: not enough rights to change the user's emoji status” (the error catalogue).

Hint: set_user_emoji_status works only for a user who allowed the bot to manage their emoji status: ask for that in the bot's Mini App (its requestEmojiStatusAccess method), then retry once the user agreed.

What to do: set_user_emoji_status works only for a user who allowed the bot to manage their emoji status: ask for that in the bot's Mini App (its requestEmojiStatusAccess method), then retry once the user agreed.

### `NotEnoughRightsToSend` { #NotEnoughRightsToSend }

Error (tgforge.errors).

```python
class NotEnoughRightsToSend(BadRequest)
```

`error_code` 400 with a description containing “not enough rights to send”.

Hint: The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator.

What to do: The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator.

### `NotFound` { #NotFound }

Error (tgforge.errors).

```python
class NotFound(TelegramError)
```

`error_code` 404: the method or the token in the request URL does not exist.

Hint: Check the method name and the token; a local Bot API server needs the right base_url.

What to do: Check the method name and the token; a local Bot API server needs the right base_url.

### `NotInChat` { #NotInChat }

Error (tgforge.errors).

```python
class NotInChat(BadRequest)
```

`error_code` 400 with a description containing “not in the chat”: Telegram sends “Bad Request: not in the chat” (the error catalogue).

Hint: The bot is no longer a member of this basic group (it left or was removed), so it can't change the status of other members there: have it added back as an administrator, or drop the call.

What to do: The bot is no longer a member of this basic group (it left or was removed), so it can't change the status of other members there: have it added back as an administrator, or drop the call.

### `ObjectExpectedAsAcceptedGiftTypes` { #ObjectExpectedAsAcceptedGiftTypes }

Error (tgforge.errors).

```python
class ObjectExpectedAsAcceptedGiftTypes(BadRequest)
```

`error_code` 400 with a description containing “object expected as accepted gift types”: Telegram sends “Bad Request: object expected as accepted gift types” (the error catalogue).

Hint: accepted_gift_types of set_business_account_gift_settings is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an AcceptedGiftTypes as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an AcceptedGiftTypes.

What to do: accepted_gift_types of set_business_account_gift_settings is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an AcceptedGiftTypes as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an AcceptedGiftTypes.

### `ObjectExpectedAsEphemeralMessageParameters` { #ObjectExpectedAsEphemeralMessageParameters }

Error (tgforge.errors).

```python
class ObjectExpectedAsEphemeralMessageParameters(BadRequest)
```

`error_code` 400 with a description containing “object expected as ephemeralmessageparameters”: Telegram sends “Bad Request: object expected as EphemeralMessageParameters” (the error catalogue).

Hint: ephemeral_message_parameters of a send method is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an EphemeralMessageParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an EphemeralMessageParameters with receiver_user_id or callback_query_id.

What to do: ephemeral_message_parameters of a send method is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an EphemeralMessageParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an EphemeralMessageParameters with receiver_user_id or callback_query_id.

### `ObjectExpectedAsInputRichBlockListItem` { #ObjectExpectedAsInputRichBlockListItem }

Error (tgforge.errors).

```python
class ObjectExpectedAsInputRichBlockListItem(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …object expected as inputrichblocklistitem”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: object expected as InputRichBlockListItem” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of items of an InputRichBlockList is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: ", this class too. Pass InputRichBlockListItem objects with their blocks. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: An item of items of an InputRichBlockList is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: ", this class too. Pass InputRichBlockListItem objects with their blocks. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `ObjectExpectedAsInputRichMessageBlock` { #ObjectExpectedAsInputRichMessageBlock }

Error (tgforge.errors).

```python
class ObjectExpectedAsInputRichMessageBlock(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …object expected as inputrichmessageblock”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: object expected as InputRichMessageBlock” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A block in blocks of an InputRichMessage, or of a block or list item that holds blocks, is no JSON object (a str, for example): pass InputRichBlock objects, such as InputRichBlockParagraph(text="Hello"). In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: A block in blocks of an InputRichMessage, or of a block or list item that holds blocks, is no JSON object (a str, for example): pass InputRichBlock objects, such as InputRichBlockParagraph(text="Hello"). In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `ObjectExpectedAsLinkPreviewOptions` { #ObjectExpectedAsLinkPreviewOptions }

Error (tgforge.errors).

```python
class ObjectExpectedAsLinkPreviewOptions(BadRequest)
```

`error_code` 400 with a description containing “object expected as link preview options”: Telegram sends “Bad Request: object expected as link preview options” (the error catalogue).

Hint: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is JSON but no object (a list, a number, a JSON string or a boolean such as true). tgforge sends a LinkPreviewOptions as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a LinkPreviewOptions, such as LinkPreviewOptions(is_disabled=True).

What to do: link_preview_options of send_message, edit_message_text or edit_ephemeral_message_text is JSON but no object (a list, a number, a JSON string or a boolean such as true). tgforge sends a LinkPreviewOptions as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a LinkPreviewOptions, such as LinkPreviewOptions(is_disabled=True).

### `ObjectExpectedAsPermissions` { #ObjectExpectedAsPermissions }

Error (tgforge.errors).

```python
class ObjectExpectedAsPermissions(BadRequest)
```

`error_code` 400 with a description containing “object expected as permissions”: Telegram sends “Bad Request: object expected as permissions” (the error catalogue).

Hint: permissions of set_chat_permissions or restrict_chat_member is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a ChatPermissions as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a ChatPermissions.

What to do: permissions of set_chat_permissions or restrict_chat_member is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a ChatPermissions as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a ChatPermissions.

### `ObjectExpectedAsProfilePhoto` { #ObjectExpectedAsProfilePhoto }

Error (tgforge.errors).

```python
class ObjectExpectedAsProfilePhoto(BadRequest)
```

`error_code` 400 with a description containing “object expected as profile photo”: Telegram sends “Bad Request: object expected as profile photo” (the error catalogue).

Hint: photo of set_my_profile_photo or set_business_account_profile_photo is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InputProfilePhoto as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputProfilePhotoStatic or InputProfilePhotoAnimated with an InputFile.

What to do: photo of set_my_profile_photo or set_business_account_profile_photo is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InputProfilePhoto as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputProfilePhotoStatic or InputProfilePhotoAnimated with an InputFile.

### `ObjectExpectedAsReplyMarkup` { #ObjectExpectedAsReplyMarkup }

Error (tgforge.errors).

```python
class ObjectExpectedAsReplyMarkup(BadRequest)
```

`error_code` 400 with a description containing “object expected as reply markup”: Telegram sends “Bad Request: object expected as reply markup” (the error catalogue).

Hint: reply_markup is JSON but no object: a list of rows or buttons, a number or a JSON string. tgforge sends its markup types as objects, so a list, a str holding other JSON or a value of another type was passed (bot.call()): wrap the rows in InlineKeyboardMarkup(inline_keyboard=rows) or ReplyKeyboardMarkup(keyboard=rows), or pass a ReplyKeyboardRemove or ForceReply.

What to do: reply_markup is JSON but no object: a list of rows or buttons, a number or a JSON string. tgforge sends its markup types as objects, so a list, a str holding other JSON or a value of another type was passed (bot.call()): wrap the rows in InlineKeyboardMarkup(inline_keyboard=rows) or ReplyKeyboardMarkup(keyboard=rows), or pass a ReplyKeyboardRemove or ForceReply.

### `ObjectExpectedAsReplyParameters` { #ObjectExpectedAsReplyParameters }

Error (tgforge.errors).

```python
class ObjectExpectedAsReplyParameters(BadRequest)
```

`error_code` 400 with a description containing “object expected as reply parameters”: Telegram sends “Bad Request: object expected as reply parameters” (the error catalogue).

Hint: reply_parameters of a send method is JSON but no object: a bare message id (a number), a list or a JSON string. tgforge sends a ReplyParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass ReplyParameters(message_id=message.message_id).

What to do: reply_parameters of a send method is JSON but no object: a bare message id (a number), a list or a JSON string. tgforge sends a ReplyParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass ReplyParameters(message_id=message.message_id).

### `ObjectExpectedAsRichMessage` { #ObjectExpectedAsRichMessage }

Error (tgforge.errors).

```python
class ObjectExpectedAsRichMessage(BadRequest)
```

`error_code` 400 with a description containing “object expected as rich message”: Telegram sends “Bad Request: object expected as rich message” (the error catalogue).

Hint: rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text is JSON but no object (a list of blocks, a number or a JSON string). tgforge sends an InputRichMessage as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputRichMessage with its blocks, markdown or html.

What to do: rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text is JSON but no object (a list of blocks, a number or a JSON string). tgforge sends an InputRichMessage as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputRichMessage with its blocks, markdown or html.

### `ObjectExpectedAsStoryContent` { #ObjectExpectedAsStoryContent }

Error (tgforge.errors).

```python
class ObjectExpectedAsStoryContent(BadRequest)
```

`error_code` 400 with a description containing “object expected as story content”: Telegram sends “Bad Request: object expected as story content” (the error catalogue).

Hint: content of post_story or edit_story is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InputStoryContent as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputStoryContentPhoto or InputStoryContentVideo with an InputFile.

What to do: content of post_story or edit_story is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends an InputStoryContent as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass an InputStoryContentPhoto or InputStoryContentVideo with an InputFile.

### `ObjectExpectedAsSuggestedPostParameters` { #ObjectExpectedAsSuggestedPostParameters }

Error (tgforge.errors).

```python
class ObjectExpectedAsSuggestedPostParameters(BadRequest)
```

`error_code` 400 with a description containing “object expected as suggested post parameters”: Telegram sends “Bad Request: object expected as suggested post parameters” (the error catalogue).

Hint: suggested_post_parameters of a send, copy or forward method is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a SuggestedPostParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a SuggestedPostParameters.

What to do: suggested_post_parameters of a send, copy or forward method is JSON but no object (a list, a number, a JSON string or a boolean). tgforge sends a SuggestedPostParameters as an object but a str as it is, so a str holding other JSON or a value of another type was passed (bot.call()): pass a SuggestedPostParameters.

### `ObjectExpectedAsSuggestedPostPrice` { #ObjectExpectedAsSuggestedPostPrice }

Error (tgforge.errors).

```python
class ObjectExpectedAsSuggestedPostPrice(BadRequest)
```

`error_code` 400 with a description containing “object expected as suggested post price”: Telegram sends “Bad Request: object expected as suggested post price” (the error catalogue).

Hint: The Bot API server reads the price of a SuggestedPostParameters only when it is a JSON object and answers any other price with "Field "price" must be of type Object" first, so the Bot API never returns it.

What to do: The Bot API server reads the price of a SuggestedPostParameters only when it is a JSON object and answers any other price with "Field "price" must be of type Object" first, so the Bot API never returns it.

### `OldStickerMustBeNonEmpty` { #OldStickerMustBeNonEmpty }

Error (tgforge.errors).

```python
class OldStickerMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “old sticker must be non-empty”: Telegram sends “Bad Request: old sticker must be non-empty” (the error catalogue).

Hint: tdlib got replace_sticker_in_set without the sticker to replace; the Bot API server answers an empty old_sticker itself ("Sticker is not specified"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got replace_sticker_in_set without the sticker to replace; the Bot API server answers an empty old_sticker itself ("Sticker is not specified"), so a bot sees this only from a modified Bot API server; ask its operator.

### `OnlyCustomEmojiStickersSupportRepainting` { #OnlyCustomEmojiStickersSupportRepainting }

Error (tgforge.errors).

```python
class OnlyCustomEmojiStickersSupportRepainting(BadRequest)
```

`error_code` 400 with a description containing “only custom emoji stickers support repainting”: Telegram sends “Bad Request: only custom emoji stickers support repainting” (the error catalogue).

Hint: create_new_sticker_set got needs_repainting=True for a set whose sticker_type isn't "custom_emoji": leave needs_repainting out, or create a custom emoji set.

What to do: create_new_sticker_set got needs_repainting=True for a set whose sticker_type isn't "custom_emoji": leave needs_repainting out, or create a custom emoji set.

### `OnlyOwnerCanEditTheirCustomTitle` { #OnlyOwnerCanEditTheirCustomTitle }

Error (tgforge.errors).

```python
class OnlyOwnerCanEditTheirCustomTitle(BadRequest)
```

`error_code` 400 with a description containing “only the owner can edit their custom title”: Telegram sends “Bad Request: only the owner can edit their custom title” (the error catalogue).

Hint: user_id of set_chat_administrator_custom_title is the chat's owner: no bot can set the owner's custom title, only the owner in a Telegram app. Set titles of administrators the bot may edit, such as those it promoted.

What to do: user_id of set_chat_administrator_custom_title is the chat's owner: no bot can set the owner's custom title, only the owner in a Telegram app. Set titles of administrators the bot may edit, such as those it promoted.

### `OtherChatsCanOnlyBeBannedOrUnbanned` { #OtherChatsCanOnlyBeBannedOrUnbanned }

Error (tgforge.errors).

```python
class OtherChatsCanOnlyBeBannedOrUnbanned(BadRequest)
```

`error_code` 400 with a description containing “other chats can only be banned or unbanned”: Telegram sends “Bad Request: other chats can only be banned or unbanned” (the error catalogue).

Hint: tdlib was asked to give a chat (a channel) a member status other than banned or left; the Bot API's methods only ban and unban sender chats (ban_chat_sender_chat, unban_chat_sender_chat), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to give a chat (a channel) a member status other than banned or left; the Bot API's methods only ban and unban sender chats (ban_chat_sender_chat, unban_chat_sender_chat), so a bot sees this only from a modified Bot API server; ask its operator.

### `PaidMediaCanBeSentOnlyInChannelChats` { #PaidMediaCanBeSentOnlyInChannelChats }

Error (tgforge.errors).

```python
class PaidMediaCanBeSentOnlyInChannelChats(BadRequest)
```

`error_code` 400 with a description containing “paid media can be sent only in channel chats”: Telegram sends “Bad Request: paid media can be sent only in channel chats” (the error catalogue).

Hint: tdlib makes this check for user accounts only and skips it for a bot (which sends paid media to any chat send_paid_media takes), so the Bot API never returns it.

What to do: tdlib makes this check for user accounts only and skips it for a bot (which sends paid media to any chat send_paid_media takes), so the Bot API never returns it.

### `PaidMediaMustBeNonEmpty` { #PaidMediaMustBeNonEmpty }

Error (tgforge.errors).

```python
class PaidMediaMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “paid media must be non-empty”: Telegram sends “Bad Request: paid media must be non-empty” (the error catalogue).

Hint: tdlib got an empty paid media item; the Bot API server builds every InputPaidMedia it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty paid media item; the Bot API server builds every InputPaidMedia it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

### `PaidMediaTypeMustBeNonEmpty` { #PaidMediaTypeMustBeNonEmpty }

Error (tgforge.errors).

```python
class PaidMediaTypeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “paid media type must be non-empty”: Telegram sends “Bad Request: paid media type must be non-empty” (the error catalogue).

Hint: tdlib got a paid media item without its kind; the Bot API server always sets it from the type of the InputPaidMediaPhoto, InputPaidMediaLivePhoto or InputPaidMediaVideo item, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a paid media item without its kind; the Bot API server always sets it from the type of the InputPaidMediaPhoto, InputPaidMediaLivePhoto or InputPaidMediaVideo item, so a bot sees this only from a modified Bot API server; ask its operator.

### `ParameterChecklistIsRequired` { #ParameterChecklistIsRequired }

Error (tgforge.errors).

```python
class ParameterChecklistIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "checklist" is required”: Telegram sends “Bad Request: parameter "checklist" is required” (the error catalogue).

Hint: checklist of send_checklist or edit_message_checklist is missing (tgforge leaves out a None) or an empty str: pass an InputChecklist with its title and tasks.

What to do: checklist of send_checklist or edit_message_checklist is missing (tgforge leaves out a None) or an empty str: pass an InputChecklist with its title and tasks.

### `ParameterCurrencyIsRequired` { #ParameterCurrencyIsRequired }

Error (tgforge.errors).

```python
class ParameterCurrencyIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "currency" is required”: Telegram sends “Bad Request: parameter "currency" is required” (the error catalogue).

Hint: currency of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass a three-letter ISO 4217 code, or "XTR" for payments in Telegram Stars.

What to do: currency of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass a three-letter ISO 4217 code, or "XTR" for payments in Telegram Stars.

### `ParameterCustomEmojiIdsIsRequired` { #ParameterCustomEmojiIdsIsRequired }

Error (tgforge.errors).

```python
class ParameterCustomEmojiIdsIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "custom_emoji_ids" is required”: Telegram sends “Bad Request: parameter "custom_emoji_ids" is required” (the error catalogue).

Hint: custom_emoji_ids of get_custom_emoji_stickers is missing or an empty str (tgforge leaves out a None; a list is sent as JSON, an empty one too): pass a list of custom emoji ids as str, such as entity.custom_emoji_id.

What to do: custom_emoji_ids of get_custom_emoji_stickers is missing or an empty str (tgforge leaves out a None; a list is sent as JSON, an empty one too): pass a list of custom emoji ids as str, such as entity.custom_emoji_id.

### `ParameterDescriptionIsRequired` { #ParameterDescriptionIsRequired }

Error (tgforge.errors).

```python
class ParameterDescriptionIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "description" is required”: Telegram sends “Bad Request: parameter "description" is required” (the error catalogue).

Hint: description of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass the product description.

What to do: description of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass the product description.

### `ParameterErrorMessageIsRequired` { #ParameterErrorMessageIsRequired }

Error (tgforge.errors).

```python
class ParameterErrorMessageIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "error_message" is required”: Telegram sends “Bad Request: parameter "error_message" is required” (the error catalogue).

Hint: answer_shipping_query or answer_pre_checkout_query was called with ok=False and no error_message (or an empty one): pass the reason the order can't go on, which Telegram shows to the user, or ok=True.

What to do: answer_shipping_query or answer_pre_checkout_query was called with ok=False and no error_message (or an empty one): pass the reason the order can't go on, which Telegram shows to the user, or ok=True.

### `ParameterExtendedMediaIsRequired` { #ParameterExtendedMediaIsRequired }

Error (tgforge.errors).

```python
class ParameterExtendedMediaIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "extended_media" is required”: Telegram sends “Bad Request: parameter "extended_media" is required” (the error catalogue).

Hint: The Bot API server never returns this at 5df614c: it reads extended_media of sendInvoice or createInvoiceLink (a parameter its docs don't list, which tgforge's send_invoice and create_invoice_link don't take; only bot.call() sends it) only when it is non-empty, and an empty one is ignored.

What to do: The Bot API server never returns this at 5df614c: it reads extended_media of sendInvoice or createInvoiceLink (a parameter its docs don't list, which tgforge's send_invoice and create_invoice_link don't take; only bot.call() sends it) only when it is non-empty, and an empty one is ignored.

### `ParameterFirstNameIsRequired` { #ParameterFirstNameIsRequired }

Error (tgforge.errors).

```python
class ParameterFirstNameIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "first_name" is required”: Telegram sends “Bad Request: parameter "first_name" is required” (the error catalogue).

Hint: first_name of send_contact or set_business_account_name is an empty str (or missing: tgforge leaves out a None): pass a non-empty first name.

What to do: first_name of send_contact or set_business_account_name is an empty str (or missing: tgforge leaves out a None): pass a non-empty first name.

### `ParameterFromChatIdIsRequired` { #ParameterFromChatIdIsRequired }

Error (tgforge.errors).

```python
class ParameterFromChatIdIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "from_chat_id" is required”: Telegram sends “Bad Request: parameter "from_chat_id" is required” (the error catalogue).

Hint: from_chat_id of forward_message, forward_messages, copy_message, copy_messages or repost_story is an empty str (or missing: tgforge leaves out a None): pass the id or @username of the chat the message or story comes from, such as message.chat.id.

What to do: from_chat_id of forward_message, forward_messages, copy_message, copy_messages or repost_story is an empty str (or missing: tgforge leaves out a None): pass the id or @username of the chat the message or story comes from, such as message.chat.id.

### `ParameterGameShortNameIsRequired` { #ParameterGameShortNameIsRequired }

Error (tgforge.errors).

```python
class ParameterGameShortNameIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "game_short_name" is required”: Telegram sends “Bad Request: parameter "game_short_name" is required” (the error catalogue).

Hint: game_short_name of send_game is an empty str (or missing: tgforge leaves out a None): pass the short name of a game set up for the bot via @BotFather.

What to do: game_short_name of send_game is an empty str (or missing: tgforge leaves out a None): pass the short name of a game set up for the bot via @BotFather.

### `ParameterHtmlIsRequired` { #ParameterHtmlIsRequired }

Error (tgforge.errors).

```python
class ParameterHtmlIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "html" is required”: Telegram sends “Bad Request: parameter "html" is required” (the error catalogue).

Hint: html of send_widget is an empty str (or missing: tgforge leaves out a None): pass the HTML of the widget.

What to do: html of send_widget is an empty str (or missing: tgforge leaves out a None): pass the HTML of the widget.

### `ParameterLimitMustBeNonNegative` { #ParameterLimitMustBeNonNegative }

Error (tgforge.errors).

```python
class ParameterLimitMustBeNonNegative(BadRequest)
```

`error_code` 400 with a description containing “parameter limit must be non-negative”: Telegram sends “Bad Request: parameter limit must be non-negative” (the error catalogue).

Hint: tdlib got a negative limit for a list of chat members or stickers; the Bot API server sets those lists' limits itself and never takes them from a bot, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a negative limit for a list of chat members or stickers; the Bot API server sets those lists' limits itself and never takes them from a bot, so a bot sees this only from a modified Bot API server; ask its operator.

### `ParameterLimitMustBePositive` { #ParameterLimitMustBePositive }

Error (tgforge.errors).

```python
class ParameterLimitMustBePositive(BadRequest)
```

`error_code` 400 with a description containing “parameter limit must be positive”: Telegram sends “Bad Request: parameter limit must be positive” (the error catalogue).

Hint: tdlib got a limit of 0 or less for a list of profile photos, profile audios or chat members; the Bot API server keeps the limit of get_user_profile_photos and get_user_profile_audios within 1-100 itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a limit of 0 or less for a list of profile photos, profile audios or chat members; the Bot API server keeps the limit of get_user_profile_photos and get_user_profile_audios within 1-100 itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `ParameterMediaIsRequired` { #ParameterMediaIsRequired }

Error (tgforge.errors).

```python
class ParameterMediaIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "media" is required”: Telegram sends “Bad Request: parameter "media" is required” (the error catalogue).

Hint: media of send_media_group, send_paid_media, edit_message_media or edit_ephemeral_message_media is missing (tgforge leaves out a None) or an empty str: pass the media, a list of InputMedia objects for send_media_group, of InputPaidMedia objects for send_paid_media, one InputMedia object for the edits.

What to do: media of send_media_group, send_paid_media, edit_message_media or edit_ephemeral_message_media is missing (tgforge leaves out a None) or an empty str: pass the media, a list of InputMedia objects for send_media_group, of InputPaidMedia objects for send_paid_media, one InputMedia object for the edits.

### `ParameterMethodIsRequired` { #ParameterMethodIsRequired }

Error (tgforge.errors).

```python
class ParameterMethodIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "method" is required”: Telegram sends “Bad Request: parameter "method" is required” (the error catalogue).

Hint: The Bot API server's sendCustomRequest, which the Bot API docs don't list and tgforge has no method for, got no method parameter: only bot.call("sendCustomRequest", …) sends it, and it needs a non-empty method.

What to do: The Bot API server's sendCustomRequest, which the Bot API docs don't list and tgforge has no method for, got no method parameter: only bot.call("sendCustomRequest", …) sends it, and it needs a non-empty method.

### `ParameterOffsetMustBeNonNegative` { #ParameterOffsetMustBeNonNegative }

Error (tgforge.errors).

```python
class ParameterOffsetMustBeNonNegative(BadRequest)
```

`error_code` 400 with a description containing “parameter offset must be non-negative”: Telegram sends “Bad Request: parameter offset must be non-negative” (the error catalogue).

Hint: tdlib got a negative offset for a list of profile photos, profile audios, chat members or stickers; the Bot API server turns a negative offset of get_user_profile_photos and get_user_profile_audios into 0 and sets the others itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a negative offset for a list of profile photos, profile audios, chat members or stickers; the Bot API server turns a negative offset of get_user_profile_photos and get_user_profile_audios into 0 and sets the others itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `ParameterPaidMediaIsRequired` { #ParameterPaidMediaIsRequired }

Error (tgforge.errors).

```python
class ParameterPaidMediaIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "paid_media" is required”: Telegram sends “Bad Request: parameter "paid_media" is required” (the error catalogue).

Hint: The Bot API server never returns this at 5df614c: it reads paid_media of sendInvoice or createInvoiceLink (a parameter its docs don't list, which tgforge's send_invoice and create_invoice_link don't take; only bot.call() sends it) only when it is non-empty, and an empty one is ignored.

What to do: The Bot API server never returns this at 5df614c: it reads paid_media of sendInvoice or createInvoiceLink (a parameter its docs don't list, which tgforge's send_invoice and create_invoice_link don't take; only bot.call() sends it) only when it is non-empty, and an empty one is ignored.

### `ParameterPayloadIsRequired` { #ParameterPayloadIsRequired }

Error (tgforge.errors).

```python
class ParameterPayloadIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "payload" is required”: Telegram sends “Bad Request: parameter "payload" is required” (the error catalogue).

Hint: payload of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass a non-empty bot-defined payload, such as an order id, which comes back in the SuccessfulPayment.

What to do: payload of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass a non-empty bot-defined payload, such as an order id, which comes back in the SuccessfulPayment.

### `ParameterPhoneNumberIsRequired` { #ParameterPhoneNumberIsRequired }

Error (tgforge.errors).

```python
class ParameterPhoneNumberIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "phone_number" is required”: Telegram sends “Bad Request: parameter "phone_number" is required” (the error catalogue).

Hint: phone_number of send_contact is an empty str (or missing: tgforge leaves out a None): pass the contact's phone number.

What to do: phone_number of send_contact is an empty str (or missing: tgforge leaves out a None): pass the contact's phone number.

### `ParameterPricesIsRequired` { #ParameterPricesIsRequired }

Error (tgforge.errors).

```python
class ParameterPricesIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "prices" is required”: Telegram sends “Bad Request: parameter "prices" is required” (the error catalogue).

Hint: prices of send_invoice or create_invoice_link is missing (tgforge leaves out a None) or an empty str; a list is sent as JSON, an empty one too. Pass a list of LabeledPrice, such as \[LabeledPrice(label="Total", amount=500)\].

What to do: prices of send_invoice or create_invoice_link is missing (tgforge leaves out a None) or an empty str; a list is sent as JSON, an empty one too. Pass a list of LabeledPrice, such as \[LabeledPrice(label="Total", amount=500)\].

### `ParameterShippingOptionsIsRequired` { #ParameterShippingOptionsIsRequired }

Error (tgforge.errors).

```python
class ParameterShippingOptionsIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "shipping_options" is required”: Telegram sends “Bad Request: parameter "shipping_options" is required” (the error catalogue).

Hint: answer_shipping_query was called with ok=True and no shipping_options (or an empty str): pass the list of ShippingOption objects available for the address, or ok=False with an error_message.

What to do: answer_shipping_query was called with ok=True and no shipping_options (or an empty str): pass the list of ShippingOption objects available for the address, or ok=False with an error_message.

### `ParameterShowCaptionAboveMediaMustBeSameForAll` { #ParameterShowCaptionAboveMediaMustBeSameForAll }

Error (tgforge.errors).

```python
class ParameterShowCaptionAboveMediaMustBeSameForAll(BadRequest)
```

`error_code` 400 with a description containing “parameter show_caption_above_media must be the same for all messages”: Telegram sends “Bad Request: parameter show_caption_above_media must be the same for all messages” (the error catalogue).

Hint: The items of the send_media_group album disagree on show_caption_above_media: give every InputMedia item of the album the same value, or leave it out of all of them.

What to do: The items of the send_media_group album disagree on show_caption_above_media: give every InputMedia item of the album the same value, or leave it out of all of them.

### `ParameterTelegramPaymentChargeIdIsRequired` { #ParameterTelegramPaymentChargeIdIsRequired }

Error (tgforge.errors).

```python
class ParameterTelegramPaymentChargeIdIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "telegram_payment_charge_id" is required”: Telegram sends “Bad Request: parameter "telegram_payment_charge_id" is required” (the error catalogue).

Hint: telegram_payment_charge_id of refund_star_payment is an empty str (or missing: tgforge leaves out a None): pass the telegram_payment_charge_id of the SuccessfulPayment to refund.

What to do: telegram_payment_charge_id of refund_star_payment is an empty str (or missing: tgforge leaves out a None): pass the telegram_payment_charge_id of the SuccessfulPayment to refund.

### `ParameterTitleIsRequired` { #ParameterTitleIsRequired }

Error (tgforge.errors).

```python
class ParameterTitleIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "title" is required”: Telegram sends “Bad Request: parameter "title" is required” (the error catalogue).

Hint: title of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass the product name.

What to do: title of send_invoice or create_invoice_link is an empty str (or missing: tgforge leaves out a None): pass the product name.

### `ParameterWebAppUrlIsRequired` { #ParameterWebAppUrlIsRequired }

Error (tgforge.errors).

```python
class ParameterWebAppUrlIsRequired(BadRequest)
```

`error_code` 400 with a description containing “parameter "web_app_url" is required”: Telegram sends “Bad Request: parameter "web_app_url" is required” (the error catalogue).

Hint: web_app_url of send_chat_join_request_web_app is an empty str (or missing: tgforge leaves out a None): pass the HTTPS URL of the Mini App to show to the user.

What to do: web_app_url of send_chat_join_request_web_app is an empty str (or missing: tgforge leaves out a None): pass the HTTPS URL of the Mini App to show to the user.

### `ParseModeMustBeNonEmpty` { #ParseModeMustBeNonEmpty }

Error (tgforge.errors).

```python
class ParseModeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “parse mode must be non-empty”: Telegram sends “Bad Request: parse mode must be non-empty” (the error catalogue).

Hint: tdlib got a text to parse with an empty parse mode; the Bot API server calls the parser only when parse_mode is given and answers an unknown one with "Unsupported parse_mode" itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a text to parse with an empty parse mode; the Bot API server calls the parser only when parse_mode is given and answers an unknown one with "Unsupported parse_mode" itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `PayloadMustBeEncodedInUtf8` { #PayloadMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class PayloadMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “the payload must be encoded in utf-8”: Telegram sends “Bad Request: the payload must be encoded in UTF-8” (the error catalogue).

Hint: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the Bot API server got invalid UTF-8 in the payload of send_invoice or create_invoice_link: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the Bot API server got invalid UTF-8 in the payload of send_invoice or create_invoice_link: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `PeerIdInvalid` { #PeerIdInvalid }

Error (tgforge.errors).

```python
class PeerIdInvalid(BadRequest)
```

`error_code` 400 with a description containing “peer_id_invalid”.

Hint: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

What to do: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

### `PerformerMustBeEncodedInUtf8` { #PerformerMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class PerformerMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “performer must be encoded in utf-8”: Telegram sends “Bad Request: performer must be encoded in UTF-8” (the error catalogue).

Hint: Only tdlib's album covers of audio files give this, when an audio's performer is not valid UTF-8; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

What to do: Only tdlib's album covers of audio files give this, when an audio's performer is not valid UTF-8; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

### `PersistentTimestampInvalid` { #PersistentTimestampInvalid }

Error (tgforge.errors).

```python
class PersistentTimestampInvalid(BadRequest)
```

`error_code` 400 with a description containing “persistent_timestamp_invalid”: Telegram sends “Bad Request: PERSISTENT_TIMESTAMP_INVALID” (the error catalogue).

Hint: Telegram's servers refused a request for a channel's missed updates (PERSISTENT_TIMESTAMP_INVALID); tdlib makes that request on its own, never for a Bot API method, so a bot is not expected to see it.

What to do: Telegram's servers refused a request for a channel's missed updates (PERSISTENT_TIMESTAMP_INVALID); tdlib makes that request on its own, never for a Bot API method, so a bot is not expected to see it.

### `PhoneNumberCanBeRequestedInPrivateChatsOnly` { #PhoneNumberCanBeRequestedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class PhoneNumberCanBeRequestedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “phone number can be requested in private chats only”: Telegram sends “Bad Request: phone number can be requested in private chats only” (the error catalogue).

Hint: A reply keyboard button with request_contact was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_contact out.

What to do: A reply keyboard button with request_contact was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_contact out.

### `PhoneNumberMustBeEncodedInUtf8` { #PhoneNumberMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class PhoneNumberMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “phone number must be encoded in utf-8”: Telegram sends “Bad Request: phone number must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the phone_number of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose phone_number holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a phone_number of plain text. For send_contact's own phone_number, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the phone_number of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose phone_number holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a phone_number of plain text. For send_contact's own phone_number, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `PhotoCantBeDeleted` { #PhotoCantBeDeleted }

Error (tgforge.errors).

```python
class PhotoCantBeDeleted(BadRequest)
```

`error_code` 400 with a description containing “photo can't be deleted”: Telegram sends “Bad Request: photo can't be deleted” (the error catalogue).

Hint: Telegram removed no photo when tdlib deleted one profile photo from a user account's list; for a bot, remove_my_profile_photo clears the current photo another way, so no Bot API method is known to cause it.

What to do: Telegram removed no photo when tdlib deleted one profile photo from a user account's list; for a bot, remove_my_profile_photo clears the current photo another way, so no Bot API method is known to cause it.

### `PhotoExtInvalid` { #PhotoExtInvalid }

Error (tgforge.errors).

```python
class PhotoExtInvalid(BadRequest)
```

`error_code` 400 with a description containing “photo_ext_invalid”: Telegram sends “Bad Request: PHOTO_EXT_INVALID” (the error catalogue).

Hint: Telegram's servers refused the photo's file extension: send a photo whose URL or InputFile filename ends in .jpg, .jpeg, .gif, .png, .tif or .bmp, or send any other file with send_document.

What to do: Telegram's servers refused the photo's file extension: send a photo whose URL or InputFile filename ends in .jpg, .jpeg, .gif, .png, .tif or .bmp, or send any other file with send_document.

### `PhotoHasUnsupportedExtension` { #PhotoHasUnsupportedExtension }

Error (tgforge.errors).

```python
class PhotoHasUnsupportedExtension(BadRequest)
```

`error_code` 400 with a description containing “photo has unsupported extension. use one of .jpg, .jpeg, .gif, .png, .tif or .bmp”: Telegram sends “Bad Request: photo has unsupported extension. Use one of .jpg, .jpeg, .gif, .png, .tif or .bmp” (the error catalogue).

Hint: The photo's URL or file name must end in one of the extensions the message lists: use such a URL, or upload the image with InputFile(data, filename="photo.jpg").

What to do: The photo's URL or file name must end in one of the extensions the message lists: use such a URL, or upload the image with InputFile(data, filename="photo.jpg").

### `PhotoIsntSpecified` { #PhotoIsntSpecified }

Error (tgforge.errors).

```python
class PhotoIsntSpecified(BadRequest)
```

`error_code` 400 with a description containing “photo isn't specified”: Telegram sends “Bad Request: photo isn't specified” (the error catalogue).

Hint: photo of set_my_profile_photo or set_business_account_profile_photo is missing or an empty str (tgforge leaves out a None): pass an InputProfilePhotoStatic or InputProfilePhotoAnimated with an InputFile.

What to do: photo of set_my_profile_photo or set_business_account_profile_photo is missing or an empty str (tgforge leaves out a None): pass an InputProfilePhotoStatic or InputProfilePhotoAnimated with an InputFile.

### `PhotoMustBeNonEmpty` { #PhotoMustBeNonEmpty }

Error (tgforge.errors).

```python
class PhotoMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “photo must be non-empty”: Telegram sends “Bad Request: photo must be non-empty” (the error catalogue).

Hint: tdlib got the photo with no file in it; the Bot API server rejects a missing or empty photo itself ("there is no photo in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the photo with no file in it; the Bot API server rejects a missing or empty photo itself ("there is no photo in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `PhotoMustBeUploadedAsFile` { #PhotoMustBeUploadedAsFile }

Error (tgforge.errors).

```python
class PhotoMustBeUploadedAsFile(BadRequest)
```

`error_code` 400 with a description containing “photo must be uploaded as a file”: Telegram sends “Bad Request: photo must be uploaded as a file” (the error catalogue).

Hint: The photo of an InputProfilePhotoStatic, or the animation of an InputProfilePhotoAnimated (photo of set_my_profile_photo or set_business_account_profile_photo), is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a profile photo can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

What to do: The photo of an InputProfilePhotoStatic, or the animation of an InputProfilePhotoAnimated (photo of set_my_profile_photo or set_business_account_profile_photo), is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a profile photo can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

### `PhotoMustBeUploadedAsInputFile` { #PhotoMustBeUploadedAsInputFile }

Error (tgforge.errors).

```python
class PhotoMustBeUploadedAsInputFile(BadRequest)
```

`error_code` 400 with a description containing “photo must be uploaded as an inputfile”: Telegram sends “Bad Request: photo must be uploaded as an InputFile” (the error catalogue).

Hint: photo of set_chat_photo is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a chat photo must be a new upload, so pass an InputFile.

What to do: photo of set_chat_photo is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a chat photo must be a new upload, so pass an InputFile.

### `PollCanBeRequestedInPrivateChatsOnly` { #PollCanBeRequestedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class PollCanBeRequestedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “poll can be requested in private chats only”: Telegram sends “Bad Request: poll can be requested in private chats only” (the error catalogue).

Hint: A reply keyboard button with request_poll was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_poll out.

What to do: A reply keyboard button with request_poll was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_poll out.

### `PollCantBeStopped` { #PollCantBeStopped }

Error (tgforge.errors).

```python
class PollCantBeStopped(BadRequest)
```

`error_code` 400 with a description containing “poll can't be stopped”: Telegram sends “Bad Request: poll can't be stopped” (the error catalogue).

Hint: The poll is not one the bot may stop: stop_poll works on polls the bot sent itself, or, with business_connection_id, on polls sent on behalf of that business account.

What to do: The poll is not one the bot may stop: stop_poll works on polls the bot sent itself, or, with business_connection_id, on polls sent on behalf of that business account.

### `PollCantHaveMoreThan` { #PollCantHaveMoreThan }

Error (tgforge.errors).

```python
class PollCantHaveMoreThan(BadRequest)
```

`error_code` 400 with a description containing “poll can't have more than”: Telegram sends “Bad Request: poll can't have more than … options” (the error catalogue).

Hint: send_poll's options list is longer than the limit in the message (the Bot API documents 1-12 options): drop options, or split the question into two polls.

What to do: send_poll's options list is longer than the limit in the message (the Bot API documents 1-12 options): drop options, or split the question into two polls.

### `PollHasAlreadyBeenClosed` { #PollHasAlreadyBeenClosed }

Error (tgforge.errors).

```python
class PollHasAlreadyBeenClosed(BadRequest)
```

`error_code` 400 with a description containing “poll has already been closed”: Telegram sends “Bad Request: poll has already been closed” (the error catalogue).

Hint: The poll is closed already (stopped before, closed by open_period or close_date, or sent with is_closed=True): nothing is left to stop, so this can be ignored.

What to do: The poll is closed already (stopped before, closed by open_period or close_date, or sent with is_closed=True): nothing is left to stop, so this can be ignored.

### `PollMustHaveAtLeastOneAnswerOption` { #PollMustHaveAtLeastOneAnswerOption }

Error (tgforge.errors).

```python
class PollMustHaveAtLeastOneAnswerOption(BadRequest)
```

`error_code` 400 with a description containing “poll must have at least one answer option”: Telegram sends “Bad Request: poll must have at least one answer option” (the error catalogue).

Hint: send_poll's options is empty: give 1-12 InputPollOption items, each with a text of 1-100 characters.

What to do: send_poll's options is empty: give 1-12 InputPollOption items, each with a text of 1-100 characters.

### `PollOptionLinkMustBeNonEmpty` { #PollOptionLinkMustBeNonEmpty }

Error (tgforge.errors).

```python
class PollOptionLinkMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “poll option link must be non-empty”: Telegram sends “Bad Request: poll option link must be non-empty” (the error catalogue).

Hint: The InputMediaLink of a poll option has an empty url: give it the HTTP URL to show, or leave the option's media out.

What to do: The InputMediaLink of a poll option has an empty url: give it the HTTP URL to show, or leave the option's media out.

### `PollOptionMustBeNonEmpty` { #PollOptionMustBeNonEmpty }

Error (tgforge.errors).

```python
class PollOptionMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “poll option must be non-empty”: Telegram sends “Bad Request: poll option must be non-empty” (the error catalogue).

Hint: tdlib got a poll option that is null; the Bot API server builds every option of send_poll itself (a None item gets "Expected InputPollOption to be an Object"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a poll option that is null; the Bot API server builds every option of send_poll itself (a None item gets "Expected InputPollOption to be an Object"), so a bot sees this only from a modified Bot API server; ask its operator.

### `PollOptionsLengthMustNotExceed` { #PollOptionsLengthMustNotExceed }

Error (tgforge.errors).

```python
class PollOptionsLengthMustNotExceed(BadRequest)
```

`error_code` 400 with a description containing “poll options length must not exceed”: Telegram sends “Bad Request: poll options length must not exceed …” (the error catalogue).

Hint: An InputPollOption.text is longer than the limit in the message (1-100 characters): shorten the option, and put the details into the question or the poll's description.

What to do: An InputPollOption.text is longer than the limit in the message (1-100 characters): shorten the option, and put the details into the question or the poll's description.

### `PollQuestionLengthMustNotExceed` { #PollQuestionLengthMustNotExceed }

Error (tgforge.errors).

```python
class PollQuestionLengthMustNotExceed(BadRequest)
```

`error_code` 400 with a description containing “poll question length must not exceed”: Telegram sends “Bad Request: poll question length must not exceed …” (the error catalogue).

Hint: send_poll's question is longer than the limit in the message (1-300 characters): shorten it, and put the rest into description (0-1024 characters).

What to do: send_poll's question is longer than the limit in the message (1-300 characters): shorten it, and put the rest into description (0-1024 characters).

### `PollTypeMustBeNonEmpty` { #PollTypeMustBeNonEmpty }

Error (tgforge.errors).

```python
class PollTypeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “poll type must be non-empty”: Telegram sends “Bad Request: poll type must be non-empty” (the error catalogue).

Hint: tdlib got a poll without a type; send_poll always sends one (a missing type means a regular poll, an unknown one gets "Unsupported poll type specified"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a poll without a type; send_poll always sends one (a missing type means a regular poll, an unknown one gets "Unsupported poll type specified"), so a bot sees this only from a modified Bot API server; ask its operator.

### `PollVotersCanBeRestrictedOnlyInChannelChats` { #PollVotersCanBeRestrictedOnlyInChannelChats }

Error (tgforge.errors).

```python
class PollVotersCanBeRestrictedOnlyInChannelChats(BadRequest)
```

`error_code` 400 with a description containing “poll voters can be restricted only in channel chats”: Telegram sends “Bad Request: poll voters can be restricted only in channel chats” (the error catalogue).

Hint: send_poll got members_only=True or country_codes for a chat that is not a channel: voters can be limited to members or by country in channel chats only, so leave both out elsewhere.

What to do: send_poll got members_only=True or country_codes for a chat that is not a channel: voters can be limited to members or by country in channel chats only, so leave both out elsewhere.

### `PollsCantBeSentToChannelDirectMessagesChats` { #PollsCantBeSentToChannelDirectMessagesChats }

Error (tgforge.errors).

```python
class PollsCantBeSentToChannelDirectMessagesChats(BadRequest)
```

`error_code` 400 with a description containing “polls can't be sent to channel direct messages chats”: Telegram sends “Bad Request: polls can't be sent to channel direct messages chats” (the error catalogue).

Hint: A channel's direct messages chat (Chat.is_direct_messages) takes no polls: send_poll got its chat_id, or forward_message(s) or copy_message(s) would put a poll there; send the poll to another chat.

What to do: A channel's direct messages chat (Chat.is_direct_messages) takes no polls: send_poll got its chat_id, or forward_message(s) or copy_message(s) would put a poll there; send the poll to another chat.

### `PollsCantBeSentToPrivateChat` { #PollsCantBeSentToPrivateChat }

Error (tgforge.errors).

```python
class PollsCantBeSentToPrivateChat(BadRequest)
```

`error_code` 400 with a description containing “polls can't be sent to the private chat”: Telegram sends “Bad Request: polls can't be sent to the private chat” (the error catalogue).

Hint: tdlib refuses polls a user account sends to another user's private chat; it never applies this check to bots, so no Bot API method is known to cause it.

What to do: tdlib refuses polls a user account sends to another user's private chat; it never applies this check to bots, so no Bot API method is known to cause it.

### `PostalCodeMustBeEncodedInUtf8` { #PostalCodeMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class PostalCodeMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “postal code must be encoded in utf-8”: Telegram sends “Bad Request: postal code must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks the postal code of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks the postal code of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `PremiumAccountRequired` { #PremiumAccountRequired }

Error (tgforge.errors).

```python
class PremiumAccountRequired(BadRequest)
```

`error_code` 400 with a description containing “premium_account_required”: Telegram sends “Bad Request: PREMIUM_ACCOUNT_REQUIRED” (the error catalogue).

Hint: Telegram's code for an action that only a Telegram Premium account may take (PREMIUM_ACCOUNT_REQUIRED), which tdlib knows from posting stories: the account the request acts for lacks Telegram Premium, which the bot can't change, so leave the action out for that account.

What to do: Telegram's code for an action that only a Telegram Premium account may take (PREMIUM_ACCOUNT_REQUIRED), which tdlib knows from posting stories: the account the request acts for lacks Telegram Premium, which the bot can't change, so leave the action out for that account.

### `PricePartLabelMustBeEncodedInUtf8` { #PricePartLabelMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class PricePartLabelMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “price part label must be encoded in utf-8”: Telegram sends “Bad Request: price part label must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the label of a LabeledPrice arrived as JSON text written outside tgforge: prices of send_invoice or create_invoice_link, shipping_options of answer_shipping_query, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputInvoiceMessageContent, passed as a str, e.g. made with json.dumps, whose label holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass LabeledPrice, ShippingOption and InlineQueryResult objects, or a label of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the label of a LabeledPrice arrived as JSON text written outside tgforge: prices of send_invoice or create_invoice_link, shipping_options of answer_shipping_query, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputInvoiceMessageContent, passed as a str, e.g. made with json.dumps, whose label holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass LabeledPrice, ShippingOption and InlineQueryResult objects, or a label of plain text.

### `PricePartMustBeNonEmpty` { #PricePartMustBeNonEmpty }

Error (tgforge.errors).

```python
class PricePartMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “price part must be non-empty”: Telegram sends “Bad Request: price part must be non-empty” (the error catalogue).

Hint: tdlib got an empty item in the prices of an invoice or a shipping option; the Bot API server builds every LabeledPrice it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty item in the prices of an invoice or a shipping option; the Bot API server builds every LabeledPrice it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

### `PriorityMustBeBetween1And32` { #PriorityMustBeBetween1And32 }

Error (tgforge.errors).

```python
class PriorityMustBeBetween1And32(BadRequest)
```

`error_code` 400 with a description containing “priority must be between 1 and 32”: Telegram sends “Bad Request: priority must be between 1 and 32” (the error catalogue).

Hint: Only a tdlib file download or upload with a priority out of 1-32 gives this; the Bot API server sets the priority itself (no method takes one), so a bot sees it only from a modified Bot API server; ask its operator.

What to do: Only a tdlib file download or upload with a priority out of 1-32 gives this; the Bot API server sets the priority itself (no method takes one), so a bot sees it only from a modified Bot API server; ask its operator.

### `ProfileTabMustBeNonEmpty` { #ProfileTabMustBeNonEmpty }

Error (tgforge.errors).

```python
class ProfileTabMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “profile tab must be non-empty”: Telegram sends “Bad Request: profile tab must be non-empty” (the error catalogue).

Hint: tdlib got no profile tab where it needs one; only user accounts choose the tabs of a profile and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib got no profile tab where it needs one; only user accounts choose the tabs of a profile and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `QueryIsTooOld` { #QueryIsTooOld }

Error (tgforge.errors).

```python
class QueryIsTooOld(BadRequest)
```

`error_code` 400 with a description containing “query is too old”.

Hint: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

What to do: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

### `QuoteTextInvalid` { #QuoteTextInvalid }

Error (tgforge.errors).

```python
class QuoteTextInvalid(BadRequest)
```

`error_code` 400 with a description containing “quote_text_invalid”: Telegram sends “Bad Request: QUOTE_TEXT_INVALID” (the error catalogue).

Hint: reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset.

What to do: reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset.

### `ReactionSenderNotFound` { #ReactionSenderNotFound }

Error (tgforge.errors).

```python
class ReactionSenderNotFound(BadRequest)
```

`error_code` 400 with a description containing “reaction sender not found”: Telegram sends “Bad Request: reaction sender not found” (the error catalogue).

Hint: The user_id or actor_chat_id of delete_message_reaction or delete_all_message_reactions names a user or chat tdlib does not know: take it from the user or actor_chat of the message_reaction update that reported it.

What to do: The user_id or actor_chat_id of delete_message_reaction or delete_all_message_reactions names a user or chat tdlib does not know: take it from the user or actor_chat of the message_reaction update that reported it.

### `ReceiveEntityWithIncorrectLength` { #ReceiveEntityWithIncorrectLength }

Error (tgforge.errors).

```python
class ReceiveEntityWithIncorrectLength(BadRequest)
```

`error_code` 400 with a description containing “receive an entity with incorrect length”: Telegram sends “Bad Request: receive an entity with incorrect length …” (the error catalogue).

Hint: An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text.

What to do: An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text.

### `ReceiveEntityWithIncorrectOffset` { #ReceiveEntityWithIncorrectOffset }

Error (tgforge.errors).

```python
class ReceiveEntityWithIncorrectOffset(BadRequest)
```

`error_code` 400 with a description containing “receive an entity with incorrect offset”: Telegram sends “Bad Request: receive an entity with incorrect offset …” (the error catalogue).

Hint: An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0.

What to do: An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0.

### `ReferenceNameMustBeEncodedInUtf8` { #ReferenceNameMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class ReferenceNameMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “reference name must be encoded in utf-8”: Telegram sends “Bad Request: reference name must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a reference name arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose RichTextReference.name or RichTextReferenceLink.reference_name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or a reference name of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a reference name arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose RichTextReference.name or RichTextReferenceLink.reference_name holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or a reference name of plain text.

### `RemoteFileIdentifierMustBeNonEmpty` { #RemoteFileIdentifierMustBeNonEmpty }

Error (tgforge.errors).

```python
class RemoteFileIdentifierMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “remote file identifier must be non-empty”: Telegram sends “Bad Request: remote file identifier must be non-empty” (the error catalogue).

Hint: An InlineQueryResultCached\* result (of answer_inline_query, save_prepared_inline_message, answer_web_app_query or answer_guest_query) has an empty photo_file_id, gif_file_id, mpeg4_file_id, sticker_file_id, video_file_id, audio_file_id, voice_file_id or document_file_id: pass the file_id of a file the bot received or uploaded.

What to do: An InlineQueryResultCached\* result (of answer_inline_query, save_prepared_inline_message, answer_web_app_query or answer_guest_query) has an empty photo_file_id, gif_file_id, mpeg4_file_id, sticker_file_id, video_file_id, audio_file_id, voice_file_id or document_file_id: pass the file_id of a file the bot received or uploaded.

### `RepeatedScheduledMessagesArentSupported` { #RepeatedScheduledMessagesArentSupported }

Error (tgforge.errors).

```python
class RepeatedScheduledMessagesArentSupported(BadRequest)
```

`error_code` 400 with a description containing “repeated scheduled messages aren't supported”: Telegram sends “Bad Request: repeated scheduled messages aren't supported” (the error catalogue).

Hint: tdlib got a repeating schedule for a message; the Bot API server sends every message without a schedule, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a repeating schedule for a message; the Bot API server sends every message without a schedule, so a bot sees this only from a modified Bot API server; ask its operator.

### `ReplyMarkupInvalid` { #ReplyMarkupInvalid }

Error (tgforge.errors).

```python
class ReplyMarkupInvalid(BadRequest)
```

`error_code` 400 with a description containing “reply_markup_invalid”: Telegram sends “Bad Request: REPLY_MARKUP_INVALID” (the error catalogue).

Hint: Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID). tdlib drops empty rows and keyboards and refuses request buttons outside private chats itself, so a button's own content is wrong: check each button's fields (text, url, callback_data, ...) against the Bot API docs, and send the keyboard kind the method takes.

What to do: Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID). tdlib drops empty rows and keyboards and refuses request buttons outside private chats itself, so a button's own content is wrong: check each button's fields (text, url, callback_data, ...) against the Bot API docs, and send the keyboard kind the method takes.

### `ReplyMarkupIsTooLong` { #ReplyMarkupIsTooLong }

Error (tgforge.errors).

```python
class ReplyMarkupIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “reply markup is too long”: Telegram sends “Bad Request: reply markup is too long” (the error catalogue).

Hint: The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination().

What to do: The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination().

### `ReplyMessageNotFound` { #ReplyMessageNotFound }

Error (tgforge.errors).

```python
class ReplyMessageNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to be replied not found”.

Hint: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

What to do: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

### `ReplyToMonoforumPeerInvalid` { #ReplyToMonoforumPeerInvalid }

Error (tgforge.errors).

```python
class ReplyToMonoforumPeerInvalid(BadRequest)
```

`error_code` 400 with a description containing “reply_to_monoforum_peer_invalid”: Telegram sends “Bad Request: REPLY_TO_MONOFORUM_PEER_INVALID” (the error catalogue).

Hint: The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out.

What to do: The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out.

### `ResultIsFalse` { #ResultIsFalse }

Error (tgforge.errors).

```python
class ResultIsFalse(BadRequest)
```

`error_code` 400 with a description containing “result is false”: Telegram sends “Bad Request: result is false” (the error catalogue).

Hint: Telegram's servers answered false to reordering the pinned chats or the installed sticker sets, actions of a user account; tdlib refuses them to bots and never passes this answer on to a request, so the Bot API never returns it.

What to do: Telegram's servers answered false to reordering the pinned chats or the installed sticker sets, actions of a user account; tdlib refuses them to bots and never passes this answer on to a request, so the Bot API never returns it.

### `ResultIsntSpecified` { #ResultIsntSpecified }

Error (tgforge.errors).

```python
class ResultIsntSpecified(BadRequest)
```

`error_code` 400 with a description containing “result isn't specified”: Telegram sends “Bad Request: result isn't specified” (the error catalogue).

Hint: result of save_prepared_inline_message, answer_web_app_query or answer_guest_query is missing or an empty str (tgforge leaves out a None): pass one InlineQueryResult.

What to do: result of save_prepared_inline_message, answer_web_app_query or answer_guest_query is missing or an empty str (tgforge leaves out a None): pass one InlineQueryResult.

### `RichBlockCaptionMustBeObject` { #RichBlockCaptionMustBeObject }

Error (tgforge.errors).

```python
class RichBlockCaptionMustBeObject(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …richblockcaption must be an object”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: richBlockCaption must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The caption of a collage, slideshow, map or media block of an InputRichMessage is no JSON object (a str, for example): pass a RichBlockCaption, such as RichBlockCaption(text="A view of the bay"); only a table takes a RichText as its caption. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: The caption of a collage, slideshow, map or media block of an InputRichMessage is no JSON object (a str, for example): pass a RichBlockCaption, such as RichBlockCaption(text="A view of the bay"); only a table takes a RichText as its caption. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `RichBlockTableCellMustBeObject` { #RichBlockTableCellMustBeObject }

Error (tgforge.errors).

```python
class RichBlockTableCellMustBeObject(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …richblocktablecell must be an object”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: richBlockTableCell must be an object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A cell in cells of an InputRichBlockTable is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too. Pass rows of RichBlockTableCell objects, such as \[\[RichBlockTableCell(text="A1", align="left", valign="top")\]\]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

What to do: A cell in cells of an InputRichBlockTable is no JSON object (a str, for example); the text comes after "Can't parse InputRichBlock: Can't parse PageBlockTableCell: ", this class too. Pass rows of RichBlockTableCell objects, such as \[\[RichBlockTableCell(text="A1", align="left", valign="top")\]\]. In a result of answer_inline_query the text raises CantParseInlineQueryResult.

### `RichMessageMustBeNonEmpty` { #RichMessageMustBeNonEmpty }

Error (tgforge.errors).

```python
class RichMessageMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “rich message must be non-empty”: Telegram sends “Bad Request: rich message must be non-empty” (the error catalogue).

Hint: rich_message of send_rich_message or send_rich_message_draft is missing or an empty str (of edit_message_text or edit_ephemeral_message_text an empty str), or an InputRichMessage has none of blocks, markdown and html, such as InputRichMessage(): give it exactly one of them. In the InputRichMessageContent of a result of answer_inline_query the text raises CantParseInlineQueryResult; tdlib's own check of the same text is never reached, the Bot API server always sends one of them.

What to do: rich_message of send_rich_message or send_rich_message_draft is missing or an empty str (of edit_message_text or edit_ephemeral_message_text an empty str), or an InputRichMessage has none of blocks, markdown and html, such as InputRichMessage(): give it exactly one of them. In the InputRichMessageContent of a result of answer_inline_query the text raises CantParseInlineQueryResult; tdlib's own check of the same text is never reached, the Bot API server always sends one of them.

### `RichTextEmailAddressMustBeEncodedInUtf8` { #RichTextEmailAddressMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class RichTextEmailAddressMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “rich text email address must be encoded in utf-8”: Telegram sends “Bad Request: rich text email address must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the email_address of a RichTextEmailAddress arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose email_address holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an email_address of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the email_address of a RichTextEmailAddress arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose email_address holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or an email_address of plain text.

### `RichTextMustBeEncodedInUtf8` { #RichTextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class RichTextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “rich text must be encoded in utf-8”: Telegram sends “Bad Request: rich text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a plain-text part of a RichText arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, with the text as a str.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a plain-text part of a RichText arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose text holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, with the text as a str.

### `RichTextPhoneNumberMustBeEncodedInUtf8` { #RichTextPhoneNumberMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class RichTextPhoneNumberMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “rich text phone number must be encoded in utf-8”: Telegram sends “Bad Request: rich text phone number must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the phone_number of a RichTextPhoneNumber arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose phone_number holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or a phone_number of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the phone_number of a RichTextPhoneNumber arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose phone_number holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or a phone_number of plain text.

### `RichTextUrlMustBeEncodedInUtf8` { #RichTextUrlMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class RichTextUrlMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “rich text url must be encoded in utf-8”: Telegram sends “Bad Request: rich text URL must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the url of a RichTextUrl arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or a url of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the url of a RichTextUrl arrived as JSON text written outside tgforge: the rich_message of send_rich_message, send_rich_message_draft, edit_message_text or edit_ephemeral_message_text, or results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InputRichMessageContent, passed as a str, e.g. made with json.dumps, whose url holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InputRichMessage and InlineQueryResult objects, or a url of plain text.

### `RightsNotModified` { #RightsNotModified }

Error (tgforge.errors).

```python
class RightsNotModified(BadRequest)
```

`error_code` 400 with a description containing “rights_not_modified”: Telegram sends “Bad Request: RIGHTS_NOT_MODIFIED” (the error catalogue).

Hint: Telegram's code for administrator rights that are already set (RIGHTS_NOT_MODIFIED); tdlib answers set_my_default_administrator_rights with success in that case, so the Bot API is not known to return it. If a method does, the rights it would set are already in place: nothing needs changing.

What to do: Telegram's code for administrator rights that are already set (RIGHTS_NOT_MODIFIED); tdlib answers set_my_default_administrator_rights with success in that case, so the Bot API is not known to return it. If a method does, the rights it would set are already in place: nothing needs changing.

### `SaveDraftFailed` { #SaveDraftFailed }

Error (tgforge.errors).

```python
class SaveDraftFailed(BadRequest)
```

`error_code` 400 with a description containing “save draft failed”: Telegram sends “Bad Request: save draft failed” (the error catalogue).

Hint: Only saving a chat draft of a user account (tdlib's setChatDraftMessage) gives this, a request tdlib refuses to bots; send_message_draft and send_rich_message_draft save no draft, so no Bot API method is known to cause it.

What to do: Only saving a chat draft of a user account (tdlib's setChatDraftMessage) gives this, a request tdlib refuses to bots; send_message_draft and send_rich_message_draft save no draft, so no Bot API method is known to cause it.

### `ScheduleTooMuch` { #ScheduleTooMuch }

Error (tgforge.errors).

```python
class ScheduleTooMuch(BadRequest)
```

`error_code` 400 with a description containing “schedule_too_much”: Telegram sends “Bad Request: SCHEDULE_TOO_MUCH” (the error catalogue).

Hint: Telegram's servers answered SCHEDULE_TOO_MUCH: the chat holds as many scheduled messages as Telegram allows. The Bot API server sends no message with a schedule; the one path known to schedule one is approve_suggested_post with a send_date in the future, so approve the post later, or without send_date to publish it at once.

What to do: Telegram's servers answered SCHEDULE_TOO_MUCH: the chat holds as many scheduled messages as Telegram allows. The Bot API server sends no message with a schedule; the one path known to schedule one is approve_suggested_post with a send_date in the future, so approve the post later, or without send_date to publish it at once.

### `ScheduledMessageCantBePinned` { #ScheduledMessageCantBePinned }

Error (tgforge.errors).

```python
class ScheduledMessageCantBePinned(BadRequest)
```

`error_code` 400 with a description containing “scheduled message can't be pinned”: Telegram sends “Bad Request: scheduled message can't be pinned” (the error catalogue).

Hint: tdlib got a scheduled message's id to pin; the Bot API server passes every message_id of pin_chat_message as a sent message's id, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a scheduled message's id to pin; the Bot API server passes every message_id of pin_chat_message as a sent message's id, so a bot sees this only from a modified Bot API server; ask its operator.

### `SecretTokenContainsIllegalCharacters` { #SecretTokenContainsIllegalCharacters }

Error (tgforge.errors).

```python
class SecretTokenContainsIllegalCharacters(BadRequest)
```

`error_code` 400 with a description containing “secret token contains illegal characters”: Telegram sends “Bad Request: secret token contains illegal characters” (the error catalogue).

Hint: secret_token of set_webhook may contain only A-Z, a-z, 0-9, \_ and -: make one with secrets.token_urlsafe(), or encode other data with base64.urlsafe_b64encode and the trailing "=" stripped.

What to do: secret_token of set_webhook may contain only A-Z, a-z, 0-9, \_ and -: make one with secrets.token_urlsafe(), or encode other data with base64.urlsafe_b64encode and the trailing "=" stripped.

### `SecretTokenIsTooLong` { #SecretTokenIsTooLong }

Error (tgforge.errors).

```python
class SecretTokenIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “secret token is too long”: Telegram sends “Bad Request: secret token is too long” (the error catalogue).

Hint: secret_token of set_webhook is longer than 256 bytes: use 1-256 of the characters A-Z, a-z, 0-9, \_ and -, e.g. secrets.token_urlsafe(32).

What to do: secret_token of set_webhook is longer than 256 bytes: use 1-256 of the characters A-Z, a-z, 0-9, \_ and -, e.g. secrets.token_urlsafe(32).

### `SendAsPeerInvalid` { #SendAsPeerInvalid }

Error (tgforge.errors).

```python
class SendAsPeerInvalid(BadRequest)
```

`error_code` 400 with a description containing “send_as_peer_invalid”: Telegram sends “Bad Request: SEND_AS_PEER_INVALID” (the error catalogue).

Hint: The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender.

What to do: The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender.

### `SendDateIsTooFarInFuture` { #SendDateIsTooFarInFuture }

Error (tgforge.errors).

```python
class SendDateIsTooFarInFuture(BadRequest)
```

`error_code` 400 with a description containing “send date is too far in the future”: Telegram sends “Bad Request: send date is too far in the future” (the error catalogue).

Hint: tdlib got a scheduled send date more than 367 days ahead; the Bot API server sends every message without a schedule (a suggested post's send_date takes another path), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a scheduled send date more than 367 days ahead; the Bot API server sends every message without a schedule (a suggested post's send_date takes another path), so a bot sees this only from a modified Bot API server; ask its operator.

### `SenderChatIdIsEmpty` { #SenderChatIdIsEmpty }

Error (tgforge.errors).

```python
class SenderChatIdIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “sender_chat_id is empty”: Telegram sends “Bad Request: sender_chat_id is empty” (the error catalogue).

Hint: ban_chat_sender_chat or unban_chat_sender_chat had no sender_chat_id, or an empty one: pass the id of the channel or group to ban or unban, an int as the sender_chat of its message gave it.

What to do: ban_chat_sender_chat or unban_chat_sender_chat had no sender_chat_id, or an empty one: pass the id of the channel or group to ban or unban, an int as the sender_chat of its message gave it.

### `SenderChatIdIsNotValidInteger` { #SenderChatIdIsNotValidInteger }

Error (tgforge.errors).

```python
class SenderChatIdIsNotValidInteger(BadRequest)
```

`error_code` 400 with a description containing “sender_chat_id is not a valid integer”: Telegram sends “Bad Request: sender_chat_id is not a valid Integer” (the error catalogue).

Hint: The sender_chat_id of ban_chat_sender_chat or unban_chat_sender_chat is not an integer: pass the channel's or group's id as an int (such as message.sender_chat.id), never a "@username".

What to do: The sender_chat_id of ban_chat_sender_chat or unban_chat_sender_chat is not an integer: pass the channel's or group's id as an int (such as message.sender_chat.id), never a "@username".

### `SenderChatMustBeSupergroupOrChannel` { #SenderChatMustBeSupergroupOrChannel }

Error (tgforge.errors).

```python
class SenderChatMustBeSupergroupOrChannel(BadRequest)
```

`error_code` 400 with a description containing “sender chat must be a supergroup or channel”: Telegram sends “Bad Request: sender chat must be a supergroup or channel” (the error catalogue).

Hint: tdlib got a local message whose sender chat is neither a supergroup nor a channel; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a local message whose sender chat is neither a supergroup nor a channel; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

### `SendingOfInternalDatabaseFilesIsForbidden` { #SendingOfInternalDatabaseFilesIsForbidden }

Error (tgforge.errors).

```python
class SendingOfInternalDatabaseFilesIsForbidden(BadRequest)
```

`error_code` 400 with a description containing “sending of internal database files is forbidden”: Telegram sends “Bad Request: sending of internal database files is forbidden” (the error catalogue).

Hint: The file:// URI given to the local Bot API server names one of the server's own database files, which it never uploads: copy the file you meant to send out of the server's working directory, or upload it with InputFile.

What to do: The file:// URI given to the local Bot API server names one of the server's own database files, which it never uploads: copy the file you meant to send out of the server's working directory, or upload it with InputFile.

### `SentMessageContentMustBeExplicitlySpecified` { #SentMessageContentMustBeExplicitlySpecified }

Error (tgforge.errors).

```python
class SentMessageContentMustBeExplicitlySpecified(BadRequest)
```

`error_code` 400 with a description containing “sent message content must be explicitly specified”: Telegram sends “Bad Request: sent message content must be explicitly specified” (the error catalogue).

Hint: tdlib raises this for an inline query result without media whose message was left to be its media, but its earlier checks never let such a result through (its message is then built only from an InputMessageContent), so the Bot API never returns it.

What to do: tdlib raises this for an inline query result without media whose message was left to be its media, but its earlier checks never let such a result through (its message is then built only from an InputMessageContent), so the Bot API never returns it.

### `ServerError` { #ServerError }

Error (tgforge.errors).

```python
class ServerError(TelegramError)
```

`error_code` 500–599: a failure on Telegram's side.

Hint: Retry later with a backoff; the request itself may be fine.

What to do: Retry later with a backoff; the request itself may be fine.

### `ServiceMessagesCantBePinned` { #ServiceMessagesCantBePinned }

Error (tgforge.errors).

```python
class ServiceMessagesCantBePinned(BadRequest)
```

`error_code` 400 with a description containing “service messages can't be pinned”: Telegram sends “Bad Request: service messages can't be pinned” (the error catalogue).

Hint: pin_chat_message got the message_id of a service message (a member joined, the title changed, a message was pinned, ...), which can't be pinned: pin an ordinary message of the chat.

What to do: pin_chat_message got the message_id of a service message (a member joined, the title changed, a message was pinned, ...), which can't be pinned: pin an ordinary message of the chat.

### `ShippingOptionIdentifierMustBeEncodedInUtf8` { #ShippingOptionIdentifierMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class ShippingOptionIdentifierMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “shipping option identifier must be encoded in utf-8”: Telegram sends “Bad Request: shipping option identifier must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the id of a ShippingOption arrived as JSON text written outside tgforge: shipping_options of answer_shipping_query passed as a str, e.g. made with json.dumps, whose id holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ShippingOption objects, or an id of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the id of a ShippingOption arrived as JSON text written outside tgforge: shipping_options of answer_shipping_query passed as a str, e.g. made with json.dumps, whose id holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ShippingOption objects, or an id of plain text.

### `ShippingOptionIdentifierMustBeNonEmpty` { #ShippingOptionIdentifierMustBeNonEmpty }

Error (tgforge.errors).

```python
class ShippingOptionIdentifierMustBeNonEmpty(CantParseShippingOption)
```

`error_code` 400 with a description containing “can't parse shippingoption: …shippingoption identifier must be non-empty”, the text of [`CantParseShippingOption`](#CantParseShippingOption) around “Bad Request: shippingOption identifier must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of shipping_options of answer_shipping_query has an empty id: give each ShippingOption an id, which comes back as the shipping_option_id of the order.

What to do: An item of shipping_options of answer_shipping_query has an empty id: give each ShippingOption an id, which comes back as the shipping_option_id of the order.

### `ShippingOptionMustBeNonEmpty` { #ShippingOptionMustBeNonEmpty }

Error (tgforge.errors).

```python
class ShippingOptionMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “shipping option must be non-empty”: Telegram sends “Bad Request: shipping option must be non-empty” (the error catalogue).

Hint: tdlib got an empty item in the shipping options of answer_shipping_query; the Bot API server builds every ShippingOption it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty item in the shipping options of answer_shipping_query; the Bot API server builds every ShippingOption it accepts (and answers a malformed one itself), so a bot sees this only from a modified Bot API server; ask its operator.

### `ShippingOptionMustBeObject` { #ShippingOptionMustBeObject }

Error (tgforge.errors).

```python
class ShippingOptionMustBeObject(CantParseShippingOption)
```

`error_code` 400 with a description containing “can't parse shippingoption: …shippingoption must be an object”, the text of [`CantParseShippingOption`](#CantParseShippingOption) around “Bad Request: shippingOption must be an Object” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of shipping_options of answer_shipping_query is no JSON object (a list, a number or a JSON string): pass ShippingOption objects with a non-empty id and title and a list of LabeledPrice.

What to do: An item of shipping_options of answer_shipping_query is no JSON object (a list, a number or a JSON string): pass ShippingOption objects with a non-empty id and title and a list of LabeledPrice.

### `ShippingOptionTitleMustBeEncodedInUtf8` { #ShippingOptionTitleMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class ShippingOptionTitleMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “shipping option title must be encoded in utf-8”: Telegram sends “Bad Request: shipping option title must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of a ShippingOption arrived as JSON text written outside tgforge: shipping_options of answer_shipping_query passed as a str, e.g. made with json.dumps, whose title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ShippingOption objects, or a title of plain text.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of a ShippingOption arrived as JSON text written outside tgforge: shipping_options of answer_shipping_query passed as a str, e.g. made with json.dumps, whose title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass ShippingOption objects, or a title of plain text.

### `ShippingOptionTitleMustBeNonEmpty` { #ShippingOptionTitleMustBeNonEmpty }

Error (tgforge.errors).

```python
class ShippingOptionTitleMustBeNonEmpty(CantParseShippingOption)
```

`error_code` 400 with a description containing “can't parse shippingoption: …shippingoption title must be non-empty”, the text of [`CantParseShippingOption`](#CantParseShippingOption) around “Bad Request: shippingOption title must be non-empty” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of shipping_options of answer_shipping_query has an empty title: give each ShippingOption the name of the shipping option that the user sees.

What to do: An item of shipping_options of answer_shipping_query has an empty title: give each ShippingOption the name of the shipping option that the user sees.

### `SizeOfPhotoIsTooBig` { #SizeOfPhotoIsTooBig }

Error (tgforge.errors).

```python
class SizeOfPhotoIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “size of the photo is too big”: Telegram sends “Bad Request: size of the photo is too big” (the error catalogue).

Hint: tdlib refused a file of 1 GB or more as a photo (or the cover of a video); an upload is size-checked before this (10 MB for a photo, FileOfSize), a URL has no size yet and a photo's file_id is never that big, so this is not expected: send the image as a new upload of at most 10 MB, or the file with send_document.

What to do: tdlib refused a file of 1 GB or more as a photo (or the cover of a video); an upload is size-checked before this (10 MB for a photo, FileOfSize), a URL has no size yet and a photo's file_id is never that big, so this is not expected: send the image as a new upload of at most 10 MB, or the file with send_document.

### `StateHashMustBeEncodedInUtf8` { #StateHashMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class StateHashMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “state hash must be encoded in utf-8”: Telegram sends “Bad Request: state hash must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks a state hash only in a stake dice message (inputMessageStakeDice), which the Bot API server never builds, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib checks a state hash only in a stake dice message (inputMessageStakeDice), which the Bot API server never builds, so a bot sees this only from a modified Bot API server; ask its operator.

### `StateHashMustBeNonEmpty` { #StateHashMustBeNonEmpty }

Error (tgforge.errors).

```python
class StateHashMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “state hash must be non-empty”: Telegram sends “Bad Request: state hash must be non-empty” (the error catalogue).

Hint: tdlib requires a state hash only in a stake dice message (inputMessageStakeDice), which the Bot API server never sends, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib requires a state hash only in a stake dice message (inputMessageStakeDice), which the Bot API server never sends, so a bot sees this only from a modified Bot API server; ask its operator.

### `StateMustBeEncodedInUtf8` { #StateMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class StateMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “state must be encoded in utf-8”: Telegram sends “Bad Request: state must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks the state of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks the state of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `StickerFormatMustBeNonEmpty` { #StickerFormatMustBeNonEmpty }

Error (tgforge.errors).

```python
class StickerFormatMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “sticker format must be non-empty”: Telegram sends “Bad Request: sticker format must be non-empty” (the error catalogue).

Hint: The sticker format was empty or "auto" (the format of an InputSticker or of set_sticker_set_thumbnail, the sticker_format of upload_sticker_file) and tdlib could not take one from the set (a new set, or stickers of different formats): pass "static", "animated" or "video".

What to do: The sticker format was empty or "auto" (the format of an InputSticker or of set_sticker_set_thumbnail, the sticker_format of upload_sticker_file) and tdlib could not take one from the set (a new set, or stickers of different formats): pass "static", "animated" or "video".

### `StickerIsNotSpecified` { #StickerIsNotSpecified }

Error (tgforge.errors).

```python
class StickerIsNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “sticker is not specified”: Telegram sends “Bad Request: sticker is not specified” (the error catalogue).

Hint: sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position, or old_sticker of replace_sticker_in_set, is missing, empty or only spaces: pass the file_id of a sticker of the set, such as sticker.file_id.

What to do: sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position, or old_sticker of replace_sticker_in_set, is missing, empty or only spaces: pass the file_id of a sticker of the set, such as sticker.file_id.

### `StickerMustBeNonEmpty` { #StickerMustBeNonEmpty }

Error (tgforge.errors).

```python
class StickerMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “sticker must be non-empty”: Telegram sends “Bad Request: sticker must be non-empty” (the error catalogue).

Hint: tdlib got a sticker message without its sticker; the Bot API server always builds one for send_sticker (and takes an inline query result's sticker from its sticker_file_id), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a sticker message without its sticker; the Bot API server always builds one for send_sticker (and takes an inline query result's sticker from its sticker_file_id), so a bot sees this only from a modified Bot API server; ask its operator.

### `StickerMustNotBeNull` { #StickerMustNotBeNull }

Error (tgforge.errors).

```python
class StickerMustNotBeNull(BadRequest)
```

`error_code` 400 with a description containing “sticker must not be null”: Telegram sends “Bad Request: sticker must not be null” (the error catalogue).

Hint: tdlib got a chat or profile photo made from a sticker, without the sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a chat or profile photo made from a sticker, without the sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

### `StickerNotFound` { #StickerNotFound }

Error (tgforge.errors).

```python
class StickerNotFound(CantParseSticker)
```

`error_code` 400 with a description containing “can't parse sticker: …sticker not found”, the text of [`CantParseSticker`](#CantParseSticker) around “Bad Request: sticker not found” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The sticker of the InputSticker in sticker of add_sticker_to_set or replace_sticker_in_set is empty, or an attach:// name whose file is not in the request (the text comes inside "Can't parse sticker: …"): pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own. create_new_sticker_set sends the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker. tdlib's own "Sticker not found" (a chat photo made from a sticker, recent and favorite stickers of user accounts) never reaches a bot.

What to do: The sticker of the InputSticker in sticker of add_sticker_to_set or replace_sticker_in_set is empty, or an attach:// name whose file is not in the request (the text comes inside "Can't parse sticker: …"): pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own. create_new_sticker_set sends the same text inside "Can't parse InputSticker: …", which raises CantParseInputSticker. tdlib's own "Sticker not found" (a chat photo made from a sticker, recent and favorite stickers of user accounts) never reaches a bot.

### `StickerSetNameIsAlreadyOccupied` { #StickerSetNameIsAlreadyOccupied }

Error (tgforge.errors).

```python
class StickerSetNameIsAlreadyOccupied(BadRequest)
```

`error_code` 400 with a description containing “sticker set name is already occupied”: Telegram sends “Bad Request: sticker set name is already occupied” (the error catalogue).

Hint: A sticker set with this name already exists (PACK_SHORT_NAME_OCCUPIED): choose another name for create_new_sticker_set, still ending in "\_by\_&lt;bot_username>", or add to the existing set with add_sticker_to_set if this bot created it.

What to do: A sticker set with this name already exists (PACK_SHORT_NAME_OCCUPIED): choose another name for create_new_sticker_set, still ending in "\_by\_&lt;bot_username>", or add to the existing set with add_sticker_to_set if this bot created it.

### `StickerSetNameIsEmpty` { #StickerSetNameIsEmpty }

Error (tgforge.errors).

```python
class StickerSetNameIsEmpty(BadRequest)
```

`error_code` 400 with a description containing “sticker_set_name is empty”: Telegram sends “Bad Request: sticker_set_name is empty” (the error catalogue).

Hint: set_chat_sticker_set got an empty sticker_set_name: pass the name of the set; to remove the group sticker set, call delete_chat_sticker_set.

What to do: set_chat_sticker_set got an empty sticker_set_name: pass the name of the set; to remove the group sticker set, call delete_chat_sticker_set.

### `StickerSetNameMustBeNonEmpty` { #StickerSetNameMustBeNonEmpty }

Error (tgforge.errors).

```python
class StickerSetNameMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “sticker set name must be non-empty”: Telegram sends “Bad Request: sticker set name must be non-empty” (the error catalogue).

Hint: The name of the sticker set is empty, or nothing but spaces or dots (create_new_sticker_set, add_sticker_to_set, replace_sticker_in_set, set_sticker_set_title, set_sticker_set_thumbnail, set_custom_emoji_sticker_set_thumbnail, delete_sticker_set): pass the set's name, as in Sticker.set_name or the name of create_new_sticker_set.

What to do: The name of the sticker set is empty, or nothing but spaces or dots (create_new_sticker_set, add_sticker_to_set, replace_sticker_in_set, set_sticker_set_title, set_sticker_set_thumbnail, set_custom_emoji_sticker_set_thumbnail, delete_sticker_set): pass the set's name, as in Sticker.set_name or the name of create_new_sticker_set.

### `StickerSetNotFound` { #StickerSetNotFound }

Error (tgforge.errors).

```python
class StickerSetNotFound(BadRequest)
```

`error_code` 400 with a description containing “sticker set not found”: Telegram sends “Bad Request: sticker set not found” (the error catalogue).

Hint: No sticker set was found by the name given: the sticker_set_name of set_chat_sticker_set, or the name of a method that changes a set, names no existing set; check it with get_sticker_set, the set may have been deleted.

What to do: No sticker set was found by the name given: the sticker_set_name of set_chat_sticker_set, or the name of a method that changes a set, names no existing set; check it with get_sticker_set, the set may have been deleted.

### `StickerSetTitleMustBeNonEmpty` { #StickerSetTitleMustBeNonEmpty }

Error (tgforge.errors).

```python
class StickerSetTitleMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “sticker set title must be non-empty”: Telegram sends “Bad Request: sticker set title must be non-empty” (the error catalogue).

Hint: The title of create_new_sticker_set or set_sticker_set_title is empty, or only spaces once Telegram trims it: pass 1-64 characters of visible text.

What to do: The title of create_new_sticker_set or set_sticker_set_title is empty, or only spaces once Telegram trims it: pass 1-64 characters of visible text.

### `StickersetInvalid` { #StickersetInvalid }

Error (tgforge.errors).

```python
class StickersetInvalid(BadRequest)
```

`error_code` 400 with a description containing “stickerset_invalid”: Telegram sends “Bad Request: STICKERSET_INVALID” (the error catalogue).

Hint: Telegram's servers refused the sticker set as invalid (STICKERSET_INVALID): no sticker set has the name given, or it was deleted; check the name passed to get_sticker_set or to the method that changes the set.

What to do: Telegram's servers refused the sticker set as invalid (STICKERSET_INVALID): no sticker set has the name given, or it was deleted; check the name passed to get_sticker_set or to the method that changes the set.

### `StoriesTooMuch` { #StoriesTooMuch }

Error (tgforge.errors).

```python
class StoriesTooMuch(BadRequest)
```

`error_code` 400 with a description containing “stories_too_much”: Telegram sends “Bad Request: STORIES_TOO_MUCH” (the error catalogue).

Hint: Telegram's code for an account that already has as many active stories as it may (STORIES_TOO_MUCH): post_story and repost_story can post more for that business account only after some stories expire or are deleted with delete_story.

What to do: Telegram's code for an account that already has as many active stories as it may (STORIES_TOO_MUCH): post_story and repost_story can post more for that business account only after some stories expire or are deleted with delete_story.

### `StoryCantBeDeleted` { #StoryCantBeDeleted }

Error (tgforge.errors).

```python
class StoryCantBeDeleted(BadRequest)
```

`error_code` 400 with a description containing “story can't be deleted”: Telegram sends “Bad Request: story can't be deleted” (the error catalogue).

Hint: tdlib refused to delete a story that the account may not delete, on the path user accounts use; delete_story deletes a business account's story by another path without this check, so no Bot API method is known to cause it.

What to do: tdlib refused to delete a story that the account may not delete, on the path user accounts use; delete_story deletes a business account's story by another path without this check, so no Bot API method is known to cause it.

### `StoryCantBeEdited` { #StoryCantBeEdited }

Error (tgforge.errors).

```python
class StoryCantBeEdited(BadRequest)
```

`error_code` 400 with a description containing “story can't be edited”: Telegram sends “Bad Request: story can't be edited” (the error catalogue).

Hint: edit_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0), which names no story that can be edited: pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

What to do: edit_story got a story_id of 0 or less, or none (the Bot API server reads a negative one as 0), which names no story that can be edited: pass the id of a Story the bot posted for the business account, as post_story or repost_story returned it.

### `StoryCantBeReposted` { #StoryCantBeReposted }

Error (tgforge.errors).

```python
class StoryCantBeReposted(BadRequest)
```

`error_code` 400 with a description containing “story can't be reposted”: Telegram sends “Bad Request: story can't be reposted” (the error catalogue).

Hint: tdlib refused to repost a story whose content is protected, on the path user accounts use; repost_story takes another path without this check, so no Bot API method is known to cause it.

What to do: tdlib refused to repost a story whose content is protected, on the path user accounts use; repost_story takes another path without this check, so no Bot API method is known to cause it.

### `StoryContentIsntSpecified` { #StoryContentIsntSpecified }

Error (tgforge.errors).

```python
class StoryContentIsntSpecified(BadRequest)
```

`error_code` 400 with a description containing “story content isn't specified”: Telegram sends “Bad Request: story content isn't specified” (the error catalogue).

Hint: content of post_story or edit_story is missing or an empty str (tgforge leaves out a None): pass an InputStoryContentPhoto or InputStoryContentVideo with an InputFile.

What to do: content of post_story or edit_story is missing or an empty str (tgforge leaves out a None): pass an InputStoryContentPhoto or InputStoryContentVideo with an InputFile.

### `StoryIsNotSentYet` { #StoryIsNotSentYet }

Error (tgforge.errors).

```python
class StoryIsNotSentYet(BadRequest)
```

`error_code` 400 with a description containing “story is not sent yet”: Telegram sends “Bad Request: story is not sent yet” (the error catalogue).

Hint: tdlib refused the viewers of a story that is not sent yet; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

What to do: tdlib refused the viewers of a story that is not sent yet; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

### `StoryIsTooOld` { #StoryIsTooOld }

Error (tgforge.errors).

```python
class StoryIsTooOld(BadRequest)
```

`error_code` 400 with a description containing “story is too old”: Telegram sends “Bad Request: story is too old” (the error catalogue).

Hint: tdlib refused the viewers of a story whose viewer list has expired; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

What to do: tdlib refused the viewers of a story whose viewer list has expired; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

### `StoryMustBeOutgoing` { #StoryMustBeOutgoing }

Error (tgforge.errors).

```python
class StoryMustBeOutgoing(BadRequest)
```

`error_code` 400 with a description containing “story must be outgoing”: Telegram sends “Bad Request: story must be outgoing” (the error catalogue).

Hint: tdlib refused the viewers of a story another account posted; only user accounts get the viewers of their own stories, so no Bot API method is known to cause it.

What to do: tdlib refused the viewers of a story another account posted; only user accounts get the viewers of their own stories, so no Bot API method is known to cause it.

### `StoryNotFound` { #StoryNotFound }

Error (tgforge.errors).

```python
class StoryNotFound(BadRequest)
```

`error_code` 400 with a description containing “story not found”: Telegram sends “Bad Request: story not found” (the error catalogue).

Hint: tdlib doesn't know the story of a new story message, or a story a user account deletes; the Bot API server sends no story as new message content and deletes a business account's story by another path (delete_story), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib doesn't know the story of a new story message, or a story a user account deletes; the Bot API server sends no story as new message content and deletes a business account's story by another path (delete_story), so a bot sees this only from a modified Bot API server; ask its operator.

### `StoryNotModified` { #StoryNotModified }

Error (tgforge.errors).

```python
class StoryNotModified(BadRequest)
```

`error_code` 400 with a description containing “story_not_modified”: Telegram sends “Bad Request: STORY_NOT_MODIFIED” (the error catalogue).

Hint: Telegram's code for a story edit that changes nothing (STORY_NOT_MODIFIED): edit_story gave the content, caption and areas the story already has; skip the call when nothing changed, or treat this error as done.

What to do: Telegram's code for a story edit that changes nothing (STORY_NOT_MODIFIED): edit_story gave the content, caption and areas the story already has; skip the call when nothing changed, or treat this error as done.

### `StoryPhotoMustBeUploadedAsFile` { #StoryPhotoMustBeUploadedAsFile }

Error (tgforge.errors).

```python
class StoryPhotoMustBeUploadedAsFile(BadRequest)
```

`error_code` 400 with a description containing “story photo must be uploaded as a file”: Telegram sends “Bad Request: story photo must be uploaded as a file” (the error catalogue).

Hint: The photo of an InputStoryContentPhoto (content of post_story or edit_story) is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a story photo can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

What to do: The photo of an InputStoryContentPhoto (content of post_story or edit_story) is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a story photo can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

### `StoryToRepostNotFound` { #StoryToRepostNotFound }

Error (tgforge.errors).

```python
class StoryToRepostNotFound(BadRequest)
```

`error_code` 400 with a description containing “story to repost not found”: Telegram sends “Bad Request: story to repost not found” (the error catalogue).

Hint: tdlib doesn't know a story that a user account reposts; repost_story takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

What to do: tdlib doesn't know a story that a user account reposts; repost_story takes another path and answers "invalid story to repost specified" instead, so no Bot API method is known to cause it.

### `StoryUploadHasBeenAlreadyCompleted` { #StoryUploadHasBeenAlreadyCompleted }

Error (tgforge.errors).

```python
class StoryUploadHasBeenAlreadyCompleted(BadRequest)
```

`error_code` 400 with a description containing “story upload has been already completed”: Telegram sends “Bad Request: story upload has been already completed” (the error catalogue).

Hint: tdlib couldn't cancel the posting of a story by deleting it, because its upload had already completed; only user accounts delete a story while it is being posted, so no Bot API method is known to cause it.

What to do: tdlib couldn't cancel the posting of a story by deleting it, because its upload had already completed; only user accounts delete a story while it is being posted, so no Bot API method is known to cause it.

### `StoryVideoMustBeUploadedAsFile` { #StoryVideoMustBeUploadedAsFile }

Error (tgforge.errors).

```python
class StoryVideoMustBeUploadedAsFile(BadRequest)
```

`error_code` 400 with a description containing “story video must be uploaded as a file”: Telegram sends “Bad Request: story video must be uploaded as a file” (the error catalogue).

Hint: The video of an InputStoryContentVideo (content of post_story or edit_story) is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a story video can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

What to do: The video of an InputStoryContentVideo (content of post_story or edit_story) is a str (a file_id or a URL) or an attach:// name whose file is not in the request: a story video can't be reused, so pass an InputFile, which tgforge sends as a file part of its own.

### `StoryViewersArentAvailable` { #StoryViewersArentAvailable }

Error (tgforge.errors).

```python
class StoryViewersArentAvailable(BadRequest)
```

`error_code` 400 with a description containing “story viewers aren't available”: Telegram sends “Bad Request: story viewers aren't available” (the error catalogue).

Hint: tdlib refused the viewers of a live story, which has no viewer list; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

What to do: tdlib refused the viewers of a live story, which has no viewer list; only user accounts get the viewers of their stories, so no Bot API method is known to cause it.

### `StreetLineMustBeEncodedInUtf8` { #StreetLineMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class StreetLineMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “street line must be encoded in utf-8”: Telegram sends “Bad Request: street line must be encoded in UTF-8” (the error catalogue).

Hint: tdlib checks the street lines of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks the street lines of an address only in what a user account sends (order info for a payment, a Telegram Passport address); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `StringsMustBeEncodedInUtf8` { #StringsMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class StringsMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “strings must be encoded in utf-8”: Telegram sends “Bad Request: strings must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the invalid UTF-8 came in JSON text written outside tgforge: an object or list parameter passed as a str, e.g. made with json.dumps, holding a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, such as results or button of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), rich_message, keywords of set_sticker_keywords, or a caption or text without parse_mode inside media, options, reply_parameters or checklist. Pass tgforge objects, or strings of plain text. In a str parameter of the method itself, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the invalid UTF-8 came in JSON text written outside tgforge: an object or list parameter passed as a str, e.g. made with json.dumps, holding a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8, such as results or button of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query), rich_message, keywords of set_sticker_keywords, or a caption or text without parse_mode inside media, options, reply_parameters or checklist. Pass tgforge objects, or strings of plain text. In a str parameter of the method itself, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `SuggestedPostNotFound` { #SuggestedPostNotFound }

Error (tgforge.errors).

```python
class SuggestedPostNotFound(BadRequest)
```

`error_code` 400 with a description containing “suggested post not found”: Telegram sends “Bad Request: suggested post not found” (the error catalogue).

Hint: approve_suggested_post / decline_suggested_post found no message_id in chat_id: pass the direct messages chat and the id of the suggested post message from its update; a deleted post cannot be approved.

What to do: approve_suggested_post / decline_suggested_post found no message_id in chat_id: pass the direct messages chat and the id of the suggested post message from its update; a deleted post cannot be approved.

### `SuggestedPostPriceMustBeDivisibleBy10000000` { #SuggestedPostPriceMustBeDivisibleBy10000000 }

Error (tgforge.errors).

```python
class SuggestedPostPriceMustBeDivisibleBy10000000(BadRequest)
```

`error_code` 400 with a description containing “suggested post price must be divisible by 10000000 nanograms”: Telegram sends “Bad Request: suggested post price must be divisible by 10000000 nanograms” (the error catalogue).

Hint: The price of suggested_post_parameters has currency "TON" and an amount in nanograms that is not a multiple of 10000000 (0.01 TON): pass a multiple, such as 10000000 for 0.01 TON.

What to do: The price of suggested_post_parameters has currency "TON" and an amount in nanograms that is not a multiple of 10000000 (0.01 TON): pass a multiple, such as 10000000 for 0.01 TON.

### `SuggestedPostsCanBeSentOnlyToChannelDirectMessages` { #SuggestedPostsCanBeSentOnlyToChannelDirectMessages }

Error (tgforge.errors).

```python
class SuggestedPostsCanBeSentOnlyToChannelDirectMessages(BadRequest)
```

`error_code` 400 with a description containing “suggested posts can be sent only to channel direct messages”: Telegram sends “Bad Request: suggested posts can be sent only to channel direct messages” (the error catalogue).

Hint: suggested_post_parameters works only in the direct messages chat of a channel (Chat.is_direct_messages): leave it out when sending to any other chat.

What to do: suggested_post_parameters works only in the direct messages chat of a channel (Chat.is_direct_messages): leave it out when sending to any other chat.

### `SuggestedTipAmountCantBeBiggerThanMaxTipAmount` { #SuggestedTipAmountCantBeBiggerThanMaxTipAmount }

Error (tgforge.errors).

```python
class SuggestedTipAmountCantBeBiggerThanMaxTipAmount(BadRequest)
```

`error_code` 400 with a description containing “suggested tip amount can't be bigger than max_tip_amount”: Telegram sends “Bad Request: suggested tip amount can't be bigger than max_tip_amount” (the error catalogue).

Hint: An amount of suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is over max_tip_amount (0 when left out): pass a max_tip_amount at least as big as the largest suggested tip.

What to do: An amount of suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent is over max_tip_amount (0 when left out): pass a max_tip_amount at least as big as the largest suggested tip.

### `SuggestedTipAmountMustBeOfTypeNumberOrString` { #SuggestedTipAmountMustBeOfTypeNumberOrString }

Error (tgforge.errors).

```python
class SuggestedTipAmountMustBeOfTypeNumberOrString(CantParseSuggestedTipAmount)
```

`error_code` 400 with a description containing “can't parse suggested tip amount: …suggested tip amount must be of type number or string”, the text of [`CantParseSuggestedTipAmount`](#CantParseSuggestedTipAmount) around “Bad Request: suggested tip amount must be of type Number or String” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is neither a number nor a str (None or a list, for example): pass a list of int amounts in the smallest units of the currency. Inside answer_inline_query's results the text raises CantParseInlineQueryResult.

What to do: An item of suggested_tip_amounts (send_invoice, create_invoice_link, an InputInvoiceMessageContent) is neither a number nor a str (None or a list, for example): pass a list of int amounts in the smallest units of the currency. Inside answer_inline_query's results the text raises CantParseInlineQueryResult.

### `SuggestedTipAmountMustBePositive` { #SuggestedTipAmountMustBePositive }

Error (tgforge.errors).

```python
class SuggestedTipAmountMustBePositive(BadRequest)
```

`error_code` 400 with a description containing “suggested tip amount must be positive”: Telegram sends “Bad Request: suggested tip amount must be positive” (the error catalogue).

Hint: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold an amount of 0 or less: give only positive amounts, in the smallest units of the currency.

What to do: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold an amount of 0 or less: give only positive amounts, in the smallest units of the currency.

### `SupergroupIsTooSmall` { #SupergroupIsTooSmall }

Error (tgforge.errors).

```python
class SupergroupIsTooSmall(BadRequest)
```

`error_code` 400 with a description containing “the supergroup is too small”: Telegram sends “Bad Request: the supergroup is too small” (the error catalogue).

Hint: tdlib found a supergroup too small for hidden members or aggressive anti-spam checks; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

What to do: tdlib found a supergroup too small for hidden members or aggressive anti-spam checks; only user accounts change these settings and tdlib refuses those requests to bots first, so no Bot API method is known to cause it.

### `SupergroupNotFound` { #SupergroupNotFound }

Error (tgforge.errors).

```python
class SupergroupNotFound(BadRequest)
```

`error_code` 400 with a description containing “supergroup not found”: Telegram sends “Bad Request: supergroup not found” (the error catalogue).

Hint: tdlib did not know the supergroup or channel of the request: take its chat_id from an update of that chat (a private one is reachable only while the bot is in it), not from elsewhere.

What to do: tdlib did not know the supergroup or channel of the request: take its chat_id from an update of that chat (a private one is reachable only while the bot is in it), not from elsewhere.

### `TableCellMustBeNonEmpty` { #TableCellMustBeNonEmpty }

Error (tgforge.errors).

```python
class TableCellMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “table cell must be non-empty”: Telegram sends “Bad Request: table cell must be non-empty” (the error catalogue).

Hint: tdlib got an empty cell in the cells of a rich message's table; the Bot API server builds one cell for each RichBlockTableCell it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an empty cell in the cells of a rich message's table; the Bot API server builds one cell for each RichBlockTableCell it accepts, never an empty one, so a bot sees this only from a modified Bot API server; ask its operator.

### `TagChangeForbidden` { #TagChangeForbidden }

Error (tgforge.errors).

```python
class TagChangeForbidden(BadRequest)
```

`error_code` 400 with a description containing “tag_change_forbidden”: Telegram sends “Bad Request: TAG_CHANGE_FORBIDDEN” (the error catalogue).

Hint: Telegram's servers refused to change this member's tag (TAG_CHANGE_FORBIDDEN, sent by them as RANK_CHANGE_FORBIDDEN); set_chat_member_tag is for a regular member of a group or supergroup, with the bot an administrator that has can_manage_tags: check both.

What to do: Telegram's servers refused to change this member's tag (TAG_CHANGE_FORBIDDEN, sent by them as RANK_CHANGE_FORBIDDEN); set_chat_member_tag is for a regular member of a group or supergroup, with the bot an administrator that has can_manage_tags: check both.

### `TagEmojiNotAllowed` { #TagEmojiNotAllowed }

Error (tgforge.errors).

```python
class TagEmojiNotAllowed(BadRequest)
```

`error_code` 400 with a description containing “tag_emoji_not_allowed”: Telegram sends “Bad Request: TAG_EMOJI_NOT_ALLOWED” (the error catalogue).

Hint: tag of set_chat_member_tag contains an emoji (TAG_EMOJI_NOT_ALLOWED), which a member's tag can't have: pass it without emoji.

What to do: tag of set_chat_member_tag contains an emoji (TAG_EMOJI_NOT_ALLOWED), which a member's tag can't have: pass it without emoji.

### `TagInvalid` { #TagInvalid }

Error (tgforge.errors).

```python
class TagInvalid(BadRequest)
```

`error_code` 400 with a description containing “tag_invalid”: Telegram sends “Bad Request: TAG_INVALID” (the error catalogue).

Hint: Telegram's servers refused tag of set_chat_member_tag (TAG_INVALID): pass 0-16 characters without emoji.

What to do: Telegram's servers refused tag of set_chat_member_tag (TAG_INVALID): pass 0-16 characters without emoji.

### `TagSpanMustHaveClassTgSpoilerAtByteOffset` { #TagSpanMustHaveClassTgSpoilerAtByteOffset }

Error (tgforge.errors).

```python
class TagSpanMustHaveClassTgSpoilerAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: tag "span" must have class "tg-spoiler" at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: tag "span" must have class "tg-spoiler" at byte offset …”, or that text alone (the error catalogue).

Hint: HTML &lt;span> is accepted only as a spoiler: write &lt;span class="tg-spoiler">...&lt;/span> or &lt;tg-spoiler>...&lt;/tg-spoiler>, and escape any other "&lt;".

What to do: HTML &lt;span> is accepted only as a spoiler: write &lt;span class="tg-spoiler">...&lt;/span> or &lt;tg-spoiler>...&lt;/tg-spoiler>, and escape any other "&lt;".

### `TargetChatMustBeNonEmpty` { #TargetChatMustBeNonEmpty }

Error (tgforge.errors).

```python
class TargetChatMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “target chat must be non-empty”: Telegram sends “Bad Request: target chat must be non-empty” (the error catalogue).

Hint: tdlib got a switch-inline button without its target chat; the Bot API server always sets it (chats to choose from for switch_inline_query and switch_inline_query_chosen_chat, the current chat for switch_inline_query_current_chat), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a switch-inline button without its target chat; the Bot API server always sets it (chats to choose from for switch_inline_query and switch_inline_query_chosen_chat, the current chat for switch_inline_query_current_chat), so a bot sees this only from a modified Bot API server; ask its operator.

### `TelegramError` { #TelegramError }

Error (tgforge.errors).

```python
class TelegramError
```

An error answer of the Bot API (`ok` is false), and the base of every tgforge API error.

Catch a subclass for one case ([`ChatNotFound`](#ChatNotFound)) or a class per `error_code` ([`BadRequest`](#BadRequest)); an answer with a code that has no class of its own is a plain `TelegramError`.

What to do: See the description and the docs of the method that was called.

### `TerminatedByOtherGetUpdates` { #TerminatedByOtherGetUpdates }

Error (tgforge.errors).

```python
class TerminatedByOtherGetUpdates(Conflict)
```

`error_code` 409 with a description containing “terminated by other getupdates request”.

Hint: Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs.

What to do: Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs.

### `TerminatedByOtherSetWebhook` { #TerminatedByOtherSetWebhook }

Error (tgforge.errors).

```python
class TerminatedByOtherSetWebhook(Conflict)
```

`error_code` 409 with a description containing “terminated by other setwebhook”: Telegram sends “Conflict: terminated by other setWebhook” (the error catalogue).

Hint: A set_webhook or delete_webhook call was still in progress (the Bot API server was closing the old webhook or checking the new one) when another set_webhook or delete_webhook of the same bot came in, which cancelled it: the later call decides the webhook. Set the webhook from one place only, and wait for each call's answer before the next.

What to do: A set_webhook or delete_webhook call was still in progress (the Bot API server was closing the old webhook or checking the new one) when another set_webhook or delete_webhook of the same bot came in, which cancelled it: the later call decides the webhook. Set the webhook from one place only, and wait for each call's answer before the next.

### `TerminatedBySetWebhookRequest` { #TerminatedBySetWebhookRequest }

Error (tgforge.errors).

```python
class TerminatedBySetWebhookRequest(Conflict)
```

`error_code` 409 with a description containing “terminated by setwebhook request”: Telegram sends “Conflict: terminated by setWebhook request” (the error catalogue).

Hint: A long-polling get_updates was cut off because set_webhook was called with a url (even one it then refused), from this or another process: run either polling or a webhook, not both; to go on polling, find what sets the webhook and call delete_webhook.

What to do: A long-polling get_updates was cut off because set_webhook was called with a url (even one it then refused), from this or another process: run either polling or a webhook, not both; to go on polling, find what sets the webhook and call delete_webhook.

### `TextButtonsAreNotAllowedInInlineKeyboard` { #TextButtonsAreNotAllowedInInlineKeyboard }

Error (tgforge.errors).

```python
class TextButtonsAreNotAllowedInInlineKeyboard(BadRequest)
```

`error_code` 400 with a description containing “text buttons are not allowed in the inline keyboard”: Telegram sends “Bad Request: text buttons are not allowed in the inline keyboard” (the error catalogue).

Hint: A button of an inline keyboard has text but no action: none of url and callback_data non-empty, nor web_app, login_url, switch_inline_query, switch_inline_query_current_chat, switch_inline_query_chosen_chat, copy_text, callback_game, pay or disabled set. Give it exactly one; a button with text only is a KeyboardButton of a ReplyKeyboardMarkup. This class comes only from the button of a RichTextButton in quote_rich_texts of the reply_parameters: in reply_markup the text comes inside "Can't parse InlineKeyboardButton: …" and raises CantParseInlineKeyboardButton, in a button of a rich message CantParseInputRichBlock, in a result of answer_inline_query CantParseInlineQueryResult.

What to do: A button of an inline keyboard has text but no action: none of url and callback_data non-empty, nor web_app, login_url, switch_inline_query, switch_inline_query_current_chat, switch_inline_query_chosen_chat, copy_text, callback_game, pay or disabled set. Give it exactly one; a button with text only is a KeyboardButton of a ReplyKeyboardMarkup. This class comes only from the button of a RichTextButton in quote_rich_texts of the reply_parameters: in reply_markup the text comes inside "Can't parse InlineKeyboardButton: …" and raises CantParseInlineKeyboardButton, in a button of a rich message CantParseInputRichBlock, in a result of answer_inline_query CantParseInlineQueryResult.

### `TextContainsInvalidUnicodeCharactersAfterDecoding` { #TextContainsInvalidUnicodeCharactersAfterDecoding }

Error (tgforge.errors).

```python
class TextContainsInvalidUnicodeCharactersAfterDecoding(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: text contains invalid Unicode characters after decoding HTML entities, check for unmatched surrogate code units”, or that text alone (the error catalogue).

Hint: An HTML entity such as &amp;#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&amp;#x1F600;).

What to do: An HTML entity such as &amp;#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&amp;#x1F600;).

### `TextIsTooLong` { #TextIsTooLong }

Error (tgforge.errors).

```python
class TextIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “text is too long”: Telegram sends “Bad Request: text is too long” (the error catalogue).

Hint: A text, caption, poll question or explanation, quote or other formatted text is longer than 32768 bytes in UTF-8 as sent, before parse_mode is applied: the Bot API server refuses it before Telegram's own limits apply (4096 characters of a message, 1024 of a caption). Shorten it, or send a long text or caption with split=True (send_message, send\_&lt;media>), which sends it in parts. Inside an object the server parses (an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

What to do: A text, caption, poll question or explanation, quote or other formatted text is longer than 32768 bytes in UTF-8 as sent, before parse_mode is applied: the Bot API server refuses it before Telegram's own limits apply (4096 characters of a message, 1024 of a caption). Shorten it, or send a long text or caption with split=True (send_message, send\_&lt;media>), which sends it in parts. Inside an object the server parses (an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

### `TextMustBeEncodedInUtf8` { #TextMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class TextMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “text must be encoded in utf-8”: Telegram sends “Bad Request: text must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a text to parse with a parse mode arrived invalid: JSON text written outside tgforge, e.g. made with json.dumps and passed as a str, holding a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Under this name it comes from reply_parameters with quote_parse_mode (its quote), or from the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (a caption or message_text with its parse mode); the same text inside an InputMedia, an InputPollOption, an InputChecklist or the results of answer_inline_query raises CantParseInputMedia, CantParseInputPollOption, CantParseInputChecklist or CantParseInlineQueryResult instead. Pass the objects, or text of plain characters. For the method's own text or caption, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so a text to parse with a parse mode arrived invalid: JSON text written outside tgforge, e.g. made with json.dumps and passed as a str, holding a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Under this name it comes from reply_parameters with quote_parse_mode (its quote), or from the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query (a caption or message_text with its parse mode); the same text inside an InputMedia, an InputPollOption, an InputChecklist or the results of answer_inline_query raises CantParseInputMedia, CantParseInputPollOption, CantParseInputChecklist or CantParseInlineQueryResult instead. Pass the objects, or text of plain characters. For the method's own text or caption, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `TextMustBeNonEmpty` { #TextMustBeNonEmpty }

Error (tgforge.errors).

```python
class TextMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “text must be non-empty”: Telegram sends “Bad Request: text must be non-empty” (the error catalogue).

Hint: Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out.

What to do: Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out.

### `TheChatIsNotAForum` { #TheChatIsNotAForum }

Error (tgforge.errors).

```python
class TheChatIsNotAForum(BadRequest)
```

`error_code` 400 with a description containing “the chat is not a forum”: Telegram sends “Bad Request: the chat is not a forum” (the error catalogue).

Hint: The forum topic method got a chat without topics: a basic group, a channel, a supergroup with its topics off (Chat.is_forum not set; its administrators turn them on), or a private chat while the bot's topics are off (set_my_settings with has_topics_enabled=True turns them on).

What to do: The forum topic method got a chat without topics: a basic group, a channel, a supergroup with its topics off (Chat.is_forum not set; its administrators turn them on), or a private chat while the bot's topics are off (set_my_settings with has_topics_enabled=True turns them on).

### `ThereAreNoAdministratorsInPrivateChat` { #ThereAreNoAdministratorsInPrivateChat }

Error (tgforge.errors).

```python
class ThereAreNoAdministratorsInPrivateChat(BadRequest)
```

`error_code` 400 with a description containing “there are no administrators in the private chat”: Telegram sends “Bad Request: there are no administrators in the private chat” (the error catalogue).

Hint: get_chat_administrators got the chat_id of a private chat (a user's id): call it for a group, a supergroup or a channel.

What to do: get_chat_administrators got the chat_id of a private chat (a user's id): call it for a group, a supergroup or a channel.

### `ThereAreNoMessagesToForward` { #ThereAreNoMessagesToForward }

Error (tgforge.errors).

```python
class ThereAreNoMessagesToForward(BadRequest)
```

`error_code` 400 with a description containing “there are no messages to forward”: Telegram sends “Bad Request: there are no messages to forward” (the error catalogue).

Hint: forward_messages or copy_messages found none of message_ids in from_chat_id (it skips ids it doesn't find): take the ids and from_chat_id from the same messages; deleted messages can't be forwarded.

What to do: forward_messages or copy_messages found none of message_ids in from_chat_id (it skips ids it doesn't find): take the ids and from_chat_id from the same messages; deleted messages can't be forwarded.

### `ThereAreNoMessagesToSend` { #ThereAreNoMessagesToSend }

Error (tgforge.errors).

```python
class ThereAreNoMessagesToSend(BadRequest)
```

`error_code` 400 with a description containing “there are no messages to send”: Telegram sends “Bad Request: there are no messages to send” (the error catalogue).

Hint: send_media_group got an empty media list: an album holds 2-10 items, so pass at least two.

What to do: send_media_group got an empty media list: an album holds 2-10 items, so pass at least two.

### `ThereCanBeAtMost4SuggestedTipAmounts` { #ThereCanBeAtMost4SuggestedTipAmounts }

Error (tgforge.errors).

```python
class ThereCanBeAtMost4SuggestedTipAmounts(BadRequest)
```

`error_code` 400 with a description containing “there can be at most 4 suggested tip amounts”: Telegram sends “Bad Request: there can be at most 4 suggested tip amounts” (the error catalogue).

Hint: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold more than 4 amounts: pass at most 4.

What to do: The suggested_tip_amounts of send_invoice, create_invoice_link or an InputInvoiceMessageContent hold more than 4 amounts: pass at most 4.

### `ThereIsNoAnimationInRequest` { #ThereIsNoAnimationInRequest }

Error (tgforge.errors).

```python
class ThereIsNoAnimationInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no animation in the request”: Telegram sends “Bad Request: there is no animation in the request” (the error catalogue).

Hint: animation of send_animation is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

What to do: animation of send_animation is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

### `ThereIsNoAudioInRequest` { #ThereIsNoAudioInRequest }

Error (tgforge.errors).

```python
class ThereIsNoAudioInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no audio in the request”: Telegram sends “Bad Request: there is no audio in the request” (the error catalogue).

Hint: audio of send_audio is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

What to do: audio of send_audio is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

### `ThereIsNoCaptionInMessageToEdit` { #ThereIsNoCaptionInMessageToEdit }

Error (tgforge.errors).

```python
class ThereIsNoCaptionInMessageToEdit(BadRequest)
```

`error_code` 400 with a description containing “there is no caption in the message to edit”: Telegram sends “Bad Request: there is no caption in the message to edit” (the error catalogue).

Hint: edit_message_caption on a message that cannot carry a caption (a text message, a sticker, a poll, a widget message, ...): edit a text message with edit_message_text; captions belong to photos, videos, animations, audio, documents, voice messages and paid media only.

What to do: edit_message_caption on a message that cannot carry a caption (a text message, a sticker, a poll, a widget message, ...): edit a text message with edit_message_text; captions belong to photos, videos, animations, audio, documents, voice messages and paid media only.

### `ThereIsNoChecklistInMessageToEdit` { #ThereIsNoChecklistInMessageToEdit }

Error (tgforge.errors).

```python
class ThereIsNoChecklistInMessageToEdit(BadRequest)
```

`error_code` 400 with a description containing “there is no checklist in the message to edit”: Telegram sends “Bad Request: there is no checklist in the message to edit” (the error catalogue).

Hint: edit_message_checklist got a message that is not a checklist: edit only a message sent with send_checklist; the other kinds of message have their own edit_message\_\* methods.

What to do: edit_message_checklist got a message that is not a checklist: edit only a message sent with send_checklist; the other kinds of message have their own edit_message\_\* methods.

### `ThereIsNoDocumentInRequest` { #ThereIsNoDocumentInRequest }

Error (tgforge.errors).

```python
class ThereIsNoDocumentInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no document in the request”: Telegram sends “Bad Request: there is no document in the request” (the error catalogue).

Hint: document of send_document is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

What to do: document of send_document is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

### `ThereIsNoLiveLocationInMessageToEdit` { #ThereIsNoLiveLocationInMessageToEdit }

Error (tgforge.errors).

```python
class ThereIsNoLiveLocationInMessageToEdit(BadRequest)
```

`error_code` 400 with a description containing “there is no live location in the message to edit”: Telegram sends “Bad Request: there is no live location in the message to edit” (the error catalogue).

Hint: edit_message_live_location and stop_message_live_location work only on a live location (one sent with a live_period), and this message is not one: check chat_id and message_id.

What to do: edit_message_live_location and stop_message_live_location work only on a live location (one sent with a live_period), and this message is not one: check chat_id and message_id.

### `ThereIsNoLivePhotoInRequest` { #ThereIsNoLivePhotoInRequest }

Error (tgforge.errors).

```python
class ThereIsNoLivePhotoInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no live photo in the request”: Telegram sends “Bad Request: there is no live photo in the request” (the error catalogue).

Hint: live_photo of send_live_photo is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass the video of the live photo as a file_id or an InputFile (the Bot API docs don't support a URL for live photos).

What to do: live_photo of send_live_photo is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass the video of the live photo as a file_id or an InputFile (the Bot API docs don't support a URL for live photos).

### `ThereIsNoPhotoInRequest` { #ThereIsNoPhotoInRequest }

Error (tgforge.errors).

```python
class ThereIsNoPhotoInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no photo in the request”: Telegram sends “Bad Request: there is no photo in the request” (the error catalogue).

Hint: photo of send_photo, send_live_photo or set_chat_photo is missing or an empty str (tgforge leaves out a None), or, in send_photo or send_live_photo, an attach:// name whose file is not in the request: pass a file_id, an HTTP URL (send_photo only) or an InputFile; set_chat_photo takes an InputFile only.

What to do: photo of send_photo, send_live_photo or set_chat_photo is missing or an empty str (tgforge leaves out a None), or, in send_photo or send_live_photo, an attach:// name whose file is not in the request: pass a file_id, an HTTP URL (send_photo only) or an InputFile; set_chat_photo takes an InputFile only.

### `ThereIsNoStickerFileInRequest` { #ThereIsNoStickerFileInRequest }

Error (tgforge.errors).

```python
class ThereIsNoStickerFileInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no sticker file in the request”: Telegram sends “Bad Request: there is no sticker file in the request” (the error catalogue).

Hint: add_sticker_to_set or replace_sticker_in_set got no sticker, or create_new_sticker_set no stickers (tgforge leaves out a None), and none of the old png_sticker, tgs_sticker and webm_sticker parameters the Bot API docs no longer list either: pass an InputSticker as sticker, or a list of them as stickers.

What to do: add_sticker_to_set or replace_sticker_in_set got no sticker, or create_new_sticker_set no stickers (tgforge leaves out a None), and none of the old png_sticker, tgs_sticker and webm_sticker parameters the Bot API docs no longer list either: pass an InputSticker as sticker, or a list of them as stickers.

### `ThereIsNoStickerInRequest` { #ThereIsNoStickerInRequest }

Error (tgforge.errors).

```python
class ThereIsNoStickerInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no sticker in the request”: Telegram sends “Bad Request: there is no sticker in the request” (the error catalogue).

Hint: sticker of send_sticker is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL of a .WEBP sticker, or an InputFile with a .WEBP, .TGS or .WEBM sticker.

What to do: sticker of send_sticker is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL of a .WEBP sticker, or an InputFile with a .WEBP, .TGS or .WEBM sticker.

### `ThereIsNoVideoInRequest` { #ThereIsNoVideoInRequest }

Error (tgforge.errors).

```python
class ThereIsNoVideoInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no video in the request”: Telegram sends “Bad Request: there is no video in the request” (the error catalogue).

Hint: video of send_video is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

What to do: video of send_video is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

### `ThereIsNoVideoNoteInRequest` { #ThereIsNoVideoNoteInRequest }

Error (tgforge.errors).

```python
class ThereIsNoVideoNoteInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no video note in the request”: Telegram sends “Bad Request: there is no video note in the request” (the error catalogue).

Hint: video_note of send_video_note is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id or an InputFile (the Bot API docs don't support a URL for video notes).

What to do: video_note of send_video_note is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id or an InputFile (the Bot API docs don't support a URL for video notes).

### `ThereIsNoVoiceInRequest` { #ThereIsNoVoiceInRequest }

Error (tgforge.errors).

```python
class ThereIsNoVoiceInRequest(BadRequest)
```

`error_code` 400 with a description containing “there is no voice in the request”: Telegram sends “Bad Request: there is no voice in the request” (the error catalogue).

Hint: voice of send_voice is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

What to do: voice of send_voice is missing or an empty str (tgforge leaves out a None), or an attach:// name whose file is not in the request: pass a file_id, an HTTP URL or an InputFile, which tgforge sends as a file part of its own.

### `ThereMustBeAtLeastOnePricePart` { #ThereMustBeAtLeastOnePricePart }

Error (tgforge.errors).

```python
class ThereMustBeAtLeastOnePricePart(BadRequest)
```

`error_code` 400 with a description containing “there must be at least one price part”: Telegram sends “Bad Request: there must be at least one price part” (the error catalogue).

Hint: The prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption of answer_shipping_query are an empty list: give at least one LabeledPrice (exactly one for payments in Telegram Stars).

What to do: The prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption of answer_shipping_query are an empty list: give at least one LabeledPrice (exactly one for payments in Telegram Stars).

### `ThereMustBeAtLeastOneShippingOption` { #ThereMustBeAtLeastOneShippingOption }

Error (tgforge.errors).

```python
class ThereMustBeAtLeastOneShippingOption(BadRequest)
```

`error_code` 400 with a description containing “there must be at least one shipping option”: Telegram sends “Bad Request: there must be at least one shipping option” (the error catalogue).

Hint: answer_shipping_query reached tdlib without a shipping option. With ok=True, pass at least one ShippingOption in shipping_options. With ok=False the Bot API server sends no options, and the tdlib it is built with refuses that too, so the error_message can't be delivered; nothing in the request avoids it.

What to do: answer_shipping_query reached tdlib without a shipping option. With ok=True, pass at least one ShippingOption in shipping_options. With ok=False the Bot API server sends no options, and the tdlib it is built with refuses that too, so the error_message can't be delivered; nothing in the request avoids it.

### `TitleMustBeEncodedInUtf8` { #TitleMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class TitleMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “title must be encoded in utf-8”: Telegram sends “Bad Request: title must be encoded in UTF-8” (the error catalogue).

Hint: Only tdlib's album covers of audio files give this, when an audio's title is not valid UTF-8; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

What to do: Only tdlib's album covers of audio files give this, when an audio's title is not valid UTF-8; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

### `TitleMustBeNonEmpty` { #TitleMustBeNonEmpty }

Error (tgforge.errors).

```python
class TitleMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “title must be non-empty”: Telegram sends “Bad Request: title must be non-empty” (the error catalogue).

Hint: set_chat_title got a title that is empty, or only spaces once Telegram trims it: pass 1-128 characters of visible text.

What to do: set_chat_title got a title that is empty, or only spaces once Telegram trims it: pass 1-128 characters of visible text.

### `TitleOrPerformerMustBeNonEmpty` { #TitleOrPerformerMustBeNonEmpty }

Error (tgforge.errors).

```python
class TitleOrPerformerMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “title or performer must be non-empty”: Telegram sends “Bad Request: title or performer must be non-empty” (the error catalogue).

Hint: Only tdlib's album covers of audio files give this, when an audio has neither a title nor a performer; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

What to do: Only tdlib's album covers of audio files give this, when an audio has neither a title nor a performer; tdlib makes them for user accounts only and skips a cover it can't make without failing a request, so the Bot API never returns it.

### `ToggleDialogMarkFailed` { #ToggleDialogMarkFailed }

Error (tgforge.errors).

```python
class ToggleDialogMarkFailed(BadRequest)
```

`error_code` 400 with a description containing “toggle dialog mark failed”: Telegram sends “Bad Request: toggle dialog mark failed” (the error catalogue).

Hint: Telegram's servers answered false to marking a chat or topic as unread or clearing that mark, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

What to do: Telegram's servers answered false to marking a chat or topic as unread or clearing that mark, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

### `ToggleDialogPinFailed` { #ToggleDialogPinFailed }

Error (tgforge.errors).

```python
class ToggleDialogPinFailed(BadRequest)
```

`error_code` 400 with a description containing “toggle dialog pin failed”: Telegram sends “Bad Request: toggle dialog pin failed” (the error catalogue).

Hint: Telegram's servers answered false to pinning or unpinning a chat in the chat list, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

What to do: Telegram's servers answered false to pinning or unpinning a chat in the chat list, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

### `ToggleDialogTranslationsFailed` { #ToggleDialogTranslationsFailed }

Error (tgforge.errors).

```python
class ToggleDialogTranslationsFailed(BadRequest)
```

`error_code` 400 with a description containing “toggle dialog translations failed”: Telegram sends “Bad Request: toggle dialog translations failed” (the error catalogue).

Hint: Telegram's servers answered false to turning a chat's translation offer on or off, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

What to do: Telegram's servers answered false to turning a chat's translation offer on or off, an action of a user account; tdlib refuses it to bots and never passes this answer on to a request, so the Bot API never returns it.

### `TooBigAmountOfCurrencySpecified` { #TooBigAmountOfCurrencySpecified }

Error (tgforge.errors).

```python
class TooBigAmountOfCurrencySpecified(BadRequest)
```

`error_code` 400 with a description containing “too big amount of the currency specified”: Telegram sends “Bad Request: too big amount of the currency specified” (the error catalogue).

Hint: A LabeledPrice.amount of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption is over 999999999999 or under -999999999999: pass each amount in the smallest units of the currency (145 for US$ 1.45).

What to do: A LabeledPrice.amount of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption is over 999999999999 or under -999999999999: pass each amount in the smallest units of the currency (145 for US$ 1.45).

### `TooBigOffsetSpecified` { #TooBigOffsetSpecified }

Error (tgforge.errors).

```python
class TooBigOffsetSpecified(BadRequest)
```

`error_code` 400 with a description containing “too big offset specified; trending sticker sets can be received only consequently”: Telegram sends “Bad Request: too big offset specified; trending sticker sets can be received only consequently” (the error catalogue).

Hint: tdlib was asked for trending sticker sets at an offset past the sets loaded so far; only user accounts ask for that list, and tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib was asked for trending sticker sets at an offset past the sets loaded so far; only user accounts ask for that list, and tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `TooLongStartParameterSpecified` { #TooLongStartParameterSpecified }

Error (tgforge.errors).

```python
class TooLongStartParameterSpecified(BadRequest)
```

`error_code` 400 with a description containing “too long start_parameter specified”: Telegram sends “Bad Request: too long start_parameter specified” (the error catalogue).

Hint: The start_parameter of answer_inline_query's InlineQueryResultsButton is longer than 64 bytes (only A-Z, a-z, 0-9, \_ and - are allowed anyway): shorten it, e.g. to a key the bot maps to the longer data itself.

What to do: The start_parameter of answer_inline_query's InlineQueryResultsButton is longer than 64 bytes (only A-Z, a-z, 0-9, \_ and - are allowed anyway): shorten it, e.g. to a key the bot maps to the longer data itself.

### `TooManyCountriesSpecified` { #TooManyCountriesSpecified }

Error (tgforge.errors).

```python
class TooManyCountriesSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many countries specified”: Telegram sends “Bad Request: too many countries specified” (the error catalogue).

Hint: send_poll's country_codes lists more countries than allowed (the Bot API documents 0-12): narrow the list, or leave it empty to let users from every country vote.

What to do: send_poll's country_codes lists more countries than allowed (the Bot API documents 0-12): narrow the list, or leave it empty to let users from every country vote.

### `TooManyCustomEmojiIdentifiersSpecified` { #TooManyCustomEmojiIdentifiersSpecified }

Error (tgforge.errors).

```python
class TooManyCustomEmojiIdentifiersSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many custom emoji identifiers specified”: Telegram sends “Bad Request: too many custom emoji identifiers specified” (the error catalogue).

Hint: get_custom_emoji_stickers got more than 200 custom_emoji_ids: ask for them in chunks of at most 200.

What to do: get_custom_emoji_stickers got more than 200 custom_emoji_ids: ask for them in chunks of at most 200.

### `TooManyEmojiSpecified` { #TooManyEmojiSpecified }

Error (tgforge.errors).

```python
class TooManyEmojiSpecified(CantParseEmojiList)
```

`error_code` 400 with a description containing “can't parse emoji list: …too many emoji specified”, the text of [`CantParseEmojiList`](#CantParseEmojiList) around “Bad Request: too many emoji specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: emoji_list of set_sticker_emoji_list has more than 20 items: pass 1-20 emoji. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: emoji_list of set_sticker_emoji_list has more than 20 items: pass 1-20 emoji. The emoji_list of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `TooManyInlineQueryResultsSpecified` { #TooManyInlineQueryResultsSpecified }

Error (tgforge.errors).

```python
class TooManyInlineQueryResultsSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many inline query results specified”: Telegram sends “Bad Request: too many inline query results specified” (the error catalogue).

Hint: answer_inline_query got more than 50 results, the limit for one answer: send at most 50 and pass next_offset; the client sends it back as InlineQuery.offset of the next query with the same text, for the next results.

What to do: answer_inline_query got more than 50 results, the limit for one answer: send at most 50 and pass next_offset; the client sends it back as InlineQuery.offset of the next query with the same text, for the next results.

### `TooManyItemsSpecified` { #TooManyItemsSpecified }

Error (tgforge.errors).

```python
class TooManyItemsSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many items specified”: Telegram sends “Bad Request: too many items specified” (the error catalogue).

Hint: country_codes of send_poll has more than 12 items: pass up to 12 two-letter ISO 3166-1 alpha-2 country codes.

What to do: country_codes of send_poll has more than 12 items: pass up to 12 two-letter ISO 3166-1 alpha-2 country codes.

### `TooManyMessageIdentifiersSpecified` { #TooManyMessageIdentifiersSpecified }

Error (tgforge.errors).

```python
class TooManyMessageIdentifiersSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many message identifiers specified”: Telegram sends “Bad Request: too many message identifiers specified” (the error catalogue).

Hint: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages has more than 100 items: send the ids in calls of up to 100 each.

What to do: message_ids of forward_messages, copy_messages, delete_messages or delete_business_messages has more than 100 items: send the ids in calls of up to 100 each.

### `TooManyMessagesIdentifiersSpecified` { #TooManyMessagesIdentifiersSpecified }

Error (tgforge.errors).

```python
class TooManyMessagesIdentifiersSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many messages identifiers specified”: Telegram sends “Bad Request: too many messages identifiers specified” (the error catalogue).

Hint: tdlib got more than 100 messages to delete for a business account; the Bot API server refuses more than 100 message_ids of delete_business_messages itself ("Too many message identifiers specified"), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got more than 100 messages to delete for a business account; the Bot API server refuses more than 100 message_ids of delete_business_messages itself ("Too many message identifiers specified"), so a bot sees this only from a modified Bot API server; ask its operator.

### `TooManyMessagesToForward` { #TooManyMessagesToForward }

Error (tgforge.errors).

```python
class TooManyMessagesToForward(BadRequest)
```

`error_code` 400 with a description containing “too many messages to forward”: Telegram sends “Bad Request: too many messages to forward” (the error catalogue).

Hint: tdlib got more messages to forward at once than it takes; the Bot API server refuses more than 100 message_ids itself, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got more messages to forward at once than it takes; the Bot API server refuses more than 100 message_ids itself, so a bot sees this only from a modified Bot API server; ask its operator.

### `TooManyMessagesToSendAsAlbum` { #TooManyMessagesToSendAsAlbum }

Error (tgforge.errors).

```python
class TooManyMessagesToSendAsAlbum(BadRequest)
```

`error_code` 400 with a description containing “too many messages to send as an album”: Telegram sends “Bad Request: too many messages to send as an album” (the error catalogue).

Hint: send_media_group got more than 10 items: an album holds 2-10 of them, so send the rest with another call.

What to do: send_media_group got more than 10 items: an album holds 2-10 of them, so send the rest with another call.

### `TooManyRequests` { #TooManyRequests }

Error (tgforge.errors).

```python
class TooManyRequests(TelegramError)
```

`error_code` 429: flood control; `retry_after` says how many seconds to wait.

Hint: Wait retry_after seconds before repeating the request and send less often to this chat.

What to do: Wait retry_after seconds before repeating the request and send less often to this chat.

### `TooManyUserIdentifiersSpecified` { #TooManyUserIdentifiersSpecified }

Error (tgforge.errors).

```python
class TooManyUserIdentifiersSpecified(BadRequest)
```

`error_code` 400 with a description containing “too many user identifiers specified”: Telegram sends “Bad Request: too many user identifiers specified” (the error catalogue).

Hint: added_user_ids of set_managed_bot_access_settings has more than 10 items: pass up to 10 user ids besides the bot's owner.

What to do: added_user_ids of set_managed_bot_access_settings has more than 10 items: pass up to 10 user ids besides the bot's owner.

### `TopicClosed` { #TopicClosed }

Error (tgforge.errors).

```python
class TopicClosed(BadRequest)
```

`error_code` 400 with a description containing “topic_closed”: Telegram sends “Bad Request: TOPIC_CLOSED” (the error catalogue).

Hint: The forum topic of message_thread_id is closed (TOPIC_CLOSED): a bot that is an administrator with can_manage_topics can reopen it with reopen_forum_topic; otherwise send to another topic.

What to do: The forum topic of message_thread_id is closed (TOPIC_CLOSED): a bot that is an administrator with can_manage_topics can reopen it with reopen_forum_topic; otherwise send to another topic.

### `TopicHasNoDrafts` { #TopicHasNoDrafts }

Error (tgforge.errors).

```python
class TopicHasNoDrafts(BadRequest)
```

`error_code` 400 with a description containing “topic has no drafts”: Telegram sends “Bad Request: topic has no drafts” (the error catalogue).

Hint: Only tdlib's own reload of a saved chat draft gives this (a draft in a topic that can't hold one), which answers no request, and bots save no drafts, so the Bot API never returns it.

What to do: Only tdlib's own reload of a saved chat draft gives this (a draft in a topic that can't hold one), which answers no request, and bots save no drafts, so the Bot API never returns it.

### `TopicNotFound` { #TopicNotFound }

Error (tgforge.errors).

```python
class TopicNotFound(BadRequest)
```

`error_code` 400 with a description containing “topic not found”: Telegram sends “Bad Request: topic not found” (the error catalogue).

Hint: direct_messages_topic_id names no topic of this channel's direct messages chat (gone, or of another chat): take it from Message.direct_messages_topic.topic_id of a message in that chat.

What to do: direct_messages_topic_id names no topic of this channel's direct messages chat (gone, or of another chat): take it from Message.direct_messages_topic.topic_id of a message in that chat.

### `TopicNotModified` { #TopicNotModified }

Error (tgforge.errors).

```python
class TopicNotModified(BadRequest)
```

`error_code` 400 with a description containing “topic_not_modified”: Telegram sends “Bad Request: TOPIC_NOT_MODIFIED” (the error catalogue).

Hint: The topic already is as the request asks (TOPIC_NOT_MODIFIED), as when edit_forum_topic gets the topic's current name and icon: skip a call that would change nothing, or ignore this error.

What to do: The topic already is as the request asks (TOPIC_NOT_MODIFIED), as when edit_forum_topic gets the topic's current name and icon: skip a call that would change nothing, or ignore this error.

### `TotalPriceIsTooBig` { #TotalPriceIsTooBig }

Error (tgforge.errors).

```python
class TotalPriceIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “total price is too big”: Telegram sends “Bad Request: total price is too big” (the error catalogue).

Hint: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to over 999999999999 in the smallest units of the currency: lower them.

What to do: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to over 999999999999 in the smallest units of the currency: lower them.

### `TotalPriceMustBePositive` { #TotalPriceMustBePositive }

Error (tgforge.errors).

```python
class TotalPriceMustBePositive(BadRequest)
```

`error_code` 400 with a description containing “total price must be positive”: Telegram sends “Bad Request: total price must be positive” (the error catalogue).

Hint: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to 0 or less (a negative amount, such as a discount, outweighs the rest): make their sum positive.

What to do: The LabeledPrice amounts of the prices of send_invoice, create_invoice_link, an InputInvoiceMessageContent or a ShippingOption add up to 0 or less (a negative amount, such as a discount, outweighs the rest): make their sum positive.

### `TrendingStickerSetsWereUpdated` { #TrendingStickerSetsWereUpdated }

Error (tgforge.errors).

```python
class TrendingStickerSetsWereUpdated(BadRequest)
```

`error_code` 400 with a description containing “trending sticker sets were updated”: Telegram sends “Bad Request: trending sticker sets were updated” (the error catalogue).

Hint: tdlib's list of trending sticker sets changed while more of it was being loaded; only user accounts ask for that list, and tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib's list of trending sticker sets changed while more of it was being loaded; only user accounts ask for that list, and tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `TriedToSendTooManyStoriesAboveDailyLimit` { #TriedToSendTooManyStoriesAboveDailyLimit }

Error (tgforge.errors).

```python
class TriedToSendTooManyStoriesAboveDailyLimit(BadRequest)
```

`error_code` 400 with a description containing “tried to send too many stories above daily limit”: Telegram sends “Bad Request: tried to send too many stories above daily limit” (the error catalogue).

Hint: tdlib gives each story it posts a temporary identifier, counted per chat since the Bot API server started, and ran out of them after about 147 million stories posted for the same business account; the count starts again when the Bot API server restarts.

What to do: tdlib gives each story it posts a temporary identifier, counted per chat since the Bot API server started, and ran out of them after about 147 million stories posted for the same business account; the count starts again when the Bot API server restarts.

### `TypeMustBeNonNull` { #TypeMustBeNonNull }

Error (tgforge.errors).

```python
class TypeMustBeNonNull(BadRequest)
```

`error_code` 400 with a description containing “type must be non-null”: Telegram sends “Bad Request: type must be non-null” (the error catalogue).

Hint: tdlib got a chat or profile photo made from a sticker, without the type of that sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a chat or profile photo made from a sticker, without the type of that sticker; no Bot API method sets such a photo, so a bot sees this only from a modified Bot API server; ask its operator.

### `UnallowedCharactersInStartParameterAreUsed` { #UnallowedCharactersInStartParameterAreUsed }

Error (tgforge.errors).

```python
class UnallowedCharactersInStartParameterAreUsed(BadRequest)
```

`error_code` 400 with a description containing “unallowed characters in start_parameter are used”: Telegram sends “Bad Request: unallowed characters in start_parameter are used” (the error catalogue).

Hint: The start_parameter of answer_inline_query's InlineQueryResultsButton may contain only A-Z, a-z, 0-9, \_ and -: encode other data, e.g. with base64.urlsafe_b64encode and the trailing "=" stripped.

What to do: The start_parameter of answer_inline_query's InlineQueryResultsButton may contain only A-Z, a-z, 0-9, \_ and -: encode other data, e.g. with base64.urlsafe_b64encode and the trailing "=" stripped.

### `UnallowedChatSpecified` { #UnallowedChatSpecified }

Error (tgforge.errors).

```python
class UnallowedChatSpecified(BadRequest)
```

`error_code` 400 with a description containing “unallowed chat specified”: Telegram sends “Bad Request: unallowed chat specified” (the error catalogue).

Hint: tdlib was asked for the Telegram Stars of a chat that is neither a user nor a channel; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked for the Telegram Stars of a chat that is neither a user nor a channel; get_my_star_balance and get_star_transactions always ask for the bot's own, so a bot sees this only from a modified Bot API server; ask its operator.

### `UnallowedDocumentMimeType` { #UnallowedDocumentMimeType }

Error (tgforge.errors).

```python
class UnallowedDocumentMimeType(BadRequest)
```

`error_code` 400 with a description containing “unallowed document mime type”: Telegram sends “Bad Request: unallowed document MIME type” (the error catalogue).

Hint: An InlineQueryResultDocument given by document_url has a mime_type other than "application/pdf" or "application/zip", the only files Telegram sends by URL in inline mode: fix mime_type, or send another kind of file as an InlineQueryResultCachedDocument with the file_id of an uploaded copy.

What to do: An InlineQueryResultDocument given by document_url has a mime_type other than "application/pdf" or "application/zip", the only files Telegram sends by URL in inline mode: fix mime_type, or send another kind of file as an InlineQueryResultCachedDocument with the file_id of an uploaded copy.

### `UnallowedInlineMessageContentType` { #UnallowedInlineMessageContentType }

Error (tgforge.errors).

```python
class UnallowedInlineMessageContentType(BadRequest)
```

`error_code` 400 with a description containing “unallowed inline message content type”: Telegram sends “Bad Request: unallowed inline message content type” (the error catalogue).

Hint: tdlib got an inline query result whose message is a kind it can't send for that result; the Bot API server builds only the kinds tdlib takes (the InputMessageContent types and the result's own media), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an inline query result whose message is a kind it can't send for that result; the Bot API server builds only the kinds tdlib takes (the InputMessageContent types and the result's own media), so a bot sees this only from a modified Bot API server; ask its operator.

### `UnallowedMediaSpecified` { #UnallowedMediaSpecified }

Error (tgforge.errors).

```python
class UnallowedMediaSpecified(BadRequest)
```

`error_code` 400 with a description containing “unallowed media specified”: Telegram sends “Bad Request: unallowed media specified” (the error catalogue).

Hint: tdlib got rich message media of a kind it does not take; the Bot API server builds only photos, videos, animations, audio, documents and voice notes there (another type is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got rich message media of a kind it does not take; the Bot API server builds only photos, videos, animations, audio, documents and voice notes there (another type is refused first), so a bot sees this only from a modified Bot API server; ask its operator.

### `UnallowedMessageContentSpecified` { #UnallowedMessageContentSpecified }

Error (tgforge.errors).

```python
class UnallowedMessageContentSpecified(BadRequest)
```

`error_code` 400 with a description containing “unallowed message content specified”: Telegram sends “Bad Request: unallowed message content specified” (the error catalogue).

Hint: Content went where that kind isn't allowed: an ephemeral message (ephemeral_message_parameters) holds only text, rich, photo, video, animation, audio, document, sticker, voice, video note, location, venue and contact content; forward_message or copy_message through bot.call() with business_connection_id or as an ephemeral callback answer is refused too. Otherwise check the new media of an edit.

What to do: Content went where that kind isn't allowed: an ephemeral message (ephemeral_message_parameters) holds only text, rich, photo, video, animation, audio, document, sticker, voice, video note, location, venue and contact content; forward_message or copy_message through bot.call() with business_connection_id or as an ephemeral callback answer is refused too. Otherwise check the new media of an edit.

### `UnallowedVideoMimeType` { #UnallowedVideoMimeType }

Error (tgforge.errors).

```python
class UnallowedVideoMimeType(BadRequest)
```

`error_code` 400 with a description containing “unallowed video mime type”: Telegram sends “Bad Request: unallowed video MIME type” (the error catalogue).

Hint: An InlineQueryResultVideo given by video_url has a mime_type other than "video/mp4" or "text/html" (a page with an embedded player): fix mime_type, or send the video as an InlineQueryResultCachedVideo with the file_id of an uploaded copy.

What to do: An InlineQueryResultVideo given by video_url has a mime_type other than "video/mp4" or "text/html" (a page with an embedded player): fix mime_type, or send the video as an InlineQueryResultCachedVideo with the file_id of an uploaded copy.

### `Unauthorized` { #Unauthorized }

Error (tgforge.errors).

```python
class Unauthorized(TelegramError)
```

`error_code` 401: the bot token is not accepted.

Hint: The token is wrong or was revoked: copy the current token from @BotFather.

What to do: The token is wrong or was revoked: copy the current token from @BotFather.

### `UnclosedEndTagAtByteOffset` { #UnclosedEndTagAtByteOffset }

Error (tgforge.errors).

```python
class UnclosedEndTagAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unclosed end tag at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unclosed end tag at byte offset …”, or that text alone (the error catalogue).

Hint: A closing HTML tag is cut off before its ">": finish it (&lt;/b>), or escape "&lt;" as &amp;lt; where it is plain text.

What to do: A closing HTML tag is cut off before its ">": finish it (&lt;/b>), or escape "&lt;" as &amp;lt; where it is plain text.

### `UnclosedStartTag` { #UnclosedStartTag }

Error (tgforge.errors).

```python
class UnclosedStartTag(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unclosed start tag”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unclosed start tag "…" at byte offset …”, or that text alone (the error catalogue).

Hint: An HTML start tag with attributes is cut off before its ">" (a missing quote or bracket): finish it, e.g. &lt;a href="<https://example.com>">.

What to do: An HTML start tag with attributes is cut off before its ">" (a missing quote or bracket): finish it, e.g. &lt;a href="<https://example.com>">.

### `UnclosedStartTagAtByteOffset` { #UnclosedStartTagAtByteOffset }

Error (tgforge.errors).

```python
class UnclosedStartTagAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unclosed start tag at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unclosed start tag at byte offset …”, or that text alone (the error catalogue).

Hint: An opening HTML tag is cut off before its ">": finish it, or escape "&lt;" as &amp;lt; (and ">" as &amp;gt;) where the text means them literally.

What to do: An opening HTML tag is cut off before its ">": finish it, or escape "&lt;" as &amp;lt; (and ">" as &amp;gt;) where the text means them literally.

### `UnexpectedConversionType` { #UnexpectedConversionType }

Error (tgforge.errors).

```python
class UnexpectedConversionType(BadRequest)
```

`error_code` 400 with a description containing “unexpected conversion type”: Telegram sends “Bad Request: unexpected conversion type” (the error catalogue).

Hint: The file_id is one of a thumbnail tdlib generates itself, naming a conversion tdlib does not take (only its map and audio cover thumbnails): pass such a file_id exactly as received; this one was changed or made elsewhere.

What to do: The file_id is one of a thumbnail tdlib generates itself, naming a conversion tdlib does not take (only its map and audio cover thumbnails): pass such a file_id exactly as received; this one was changed or made elsewhere.

### `UnexpectedEndOfNameTokenAtByteOffset` { #UnexpectedEndOfNameTokenAtByteOffset }

Error (tgforge.errors).

```python
class UnexpectedEndOfNameTokenAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unexpected end of name token at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unexpected end of name token at byte offset …”, or that text alone (the error catalogue).

Hint: An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values.

What to do: An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values.

### `UnexpectedEndTagAtByteOffset` { #UnexpectedEndTagAtByteOffset }

Error (tgforge.errors).

```python
class UnexpectedEndTagAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unexpected end tag at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unexpected end tag at byte offset …”, or that text alone (the error catalogue).

Hint: A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it.

What to do: A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it.

### `UnexpectedMediaType` { #UnexpectedMediaType }

Error (tgforge.errors).

```python
class UnexpectedMediaType(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …unexpected media type”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: unexpected media type "…" for block "…"” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The media of a media block of an InputRichMessage has a type other than the block's: an InputRichBlockPhoto takes an InputMediaPhoto, an InputRichBlockVideo an InputMediaVideo, and so on, and the type of an InputMediaVoiceNote must be "voice_note". Pass the InputMedia class of the block. In a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: The media of a media block of an InputRichMessage has a type other than the block's: an InputRichBlockPhoto takes an InputMediaPhoto, an InputRichBlockVideo an InputMediaVideo, and so on, and the type of an InputMediaVoiceNote must be "voice_note". Pass the InputMedia class of the block. In a result of answer_inline_query it raises CantParseInlineQueryResult.

### `UnknownChatIdentifierSpecified` { #UnknownChatIdentifierSpecified }

Error (tgforge.errors).

```python
class UnknownChatIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “unknown chat identifier specified”: Telegram sends “Bad Request: unknown chat identifier specified” (the error catalogue).

Hint: A chat given as a sender (actor_chat_id of delete_message_reaction or delete_all_message_reactions) is not a chat the bot knows: take the id from an update, e.g. MessageReactionUpdated.actor_chat.id.

What to do: A chat given as a sender (actor_chat_id of delete_message_reaction or delete_all_message_reactions) is not a chat the bot knows: take the id from an update, e.g. MessageReactionUpdated.actor_chat.id.

### `UnknownGenerationId` { #UnknownGenerationId }

Error (tgforge.errors).

```python
class UnknownGenerationId(BadRequest)
```

`error_code` 400 with a description containing “unknown generation_id”: Telegram sends “Bad Request: unknown generation_id” (the error catalogue).

Hint: Only tdlib's file generation requests give this (a generation_id tdlib does not know); the Bot API server calls finishFileGeneration only to refuse a generation tdlib starts, answering no request, so the Bot API never returns it.

What to do: Only tdlib's file generation requests give this (a generation_id tdlib does not know); the Bot API server calls finishFileGeneration only to refuse a generation tdlib starts, answering no request, so the Bot API never returns it.

### `UnknownProfilePhotoIdSpecified` { #UnknownProfilePhotoIdSpecified }

Error (tgforge.errors).

```python
class UnknownProfilePhotoIdSpecified(BadRequest)
```

`error_code` 400 with a description containing “unknown profile photo id specified”: Telegram sends “Bad Request: unknown profile photo ID specified” (the error catalogue).

Hint: Only a user account making one of its previous profile photos the main one again gives this, for a photo id tdlib does not know; tdlib refuses a previous photo from a bot first (CantUseInputChatPhotoPrevious), so no Bot API method is known to cause it.

What to do: Only a user account making one of its previous profile photos the main one again gives this, for a photo id tdlib does not know; tdlib refuses a previous photo from a bot first (CantUseInputChatPhotoPrevious), so no Bot API method is known to cause it.

### `UnknownProfilePhotoIdentifierSpecified` { #UnknownProfilePhotoIdentifierSpecified }

Error (tgforge.errors).

```python
class UnknownProfilePhotoIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “unknown profile photo identifier specified”: Telegram sends “Bad Request: unknown profile photo identifier specified” (the error catalogue).

Hint: tdlib got, as a chat's new photo, the id of a previous profile photo it does not know; set_chat_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got, as a chat's new photo, the id of a previous profile photo it does not know; set_chat_photo sends only a new upload, so a bot sees this only from a modified Bot API server; ask its operator.

### `UnknownUserIdentifierSpecified` { #UnknownUserIdentifierSpecified }

Error (tgforge.errors).

```python
class UnknownUserIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “unknown user identifier specified”: Telegram sends “Bad Request: unknown user identifier specified” (the error catalogue).

Hint: The user_id names a user the bot has not met, so Telegram cannot resolve it: use the id of a user from an update the bot received (a message, a reaction), as an int.

What to do: The user_id names a user the bot has not met, so Telegram cannot resolve it: use the id of a user from an update the bot received (a message, a reaction), as an int.

### `UnmatchedEndTagAtByteOffset` { #UnmatchedEndTagAtByteOffset }

Error (tgforge.errors).

```python
class UnmatchedEndTagAtByteOffset(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unmatched end tag at byte offset”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unmatched end tag at byte offset …, expected "&lt;/…>", found "&lt;/…>"”, or that text alone (the error catalogue).

Hint: HTML tags are closed in the wrong order: close the most recently opened tag first (&lt;b>&lt;i>x&lt;/i>&lt;/b>, not &lt;b>&lt;i>x&lt;/b>&lt;/i>).

What to do: HTML tags are closed in the wrong order: close the most recently opened tag first (&lt;b>&lt;i>x&lt;/i>&lt;/b>, not &lt;b>&lt;i>x&lt;/b>&lt;/i>).

### `UnsupportedCallbackQueryModeSpecified` { #UnsupportedCallbackQueryModeSpecified }

Error (tgforge.errors).

```python
class UnsupportedCallbackQueryModeSpecified(BadRequest)
```

`error_code` 400 with a description containing “unsupported callback query mode specified”: Telegram sends “Bad Request: unsupported callback query mode specified” (the error catalogue).

Hint: callback_query_mode of set_my_settings is none of "default", "auto" and "inline" (the Bot API server compares them case-sensitively, and an empty str fails too): pass one of them, or leave callback_query_mode out to keep the current mode.

What to do: callback_query_mode of set_my_settings is none of "default", "auto" and "inline" (the Bot API server compares them case-sensitively, and an empty str fails too): pass one of them, or leave callback_query_mode out to keep the current mode.

### `UnsupportedParseMode` { #UnsupportedParseMode }

Error (tgforge.errors).

```python
class UnsupportedParseMode(BadRequest)
```

`error_code` 400 with a description containing “unsupported parse_mode”: Telegram sends “Bad Request: unsupported parse_mode” (the error catalogue).

Hint: A parse_mode (question_parse_mode, explanation_parse_mode, text_parse_mode and the like too, or the default of Bot(parse_mode=…)) is none of "HTML", "MarkdownV2" and "Markdown" (the Bot API server ignores their case; "none" or an empty str means no parse mode) while its text is not empty: pass one of them, such as parse_mode="HTML". Inside the text of an object the server parses (the caption of an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

What to do: A parse_mode (question_parse_mode, explanation_parse_mode, text_parse_mode and the like too, or the default of Bot(parse_mode=…)) is none of "HTML", "MarkdownV2" and "Markdown" (the Bot API server ignores their case; "none" or an empty str means no parse mode) while its text is not empty: pass one of them, such as parse_mode="HTML". Inside the text of an object the server parses (the caption of an InputMedia, an InputPollOption, an InputChecklist, a result of answer_inline_query) it raises that object's "Can't parse …" class instead.

### `UnsupportedPollTypeSpecified` { #UnsupportedPollTypeSpecified }

Error (tgforge.errors).

```python
class UnsupportedPollTypeSpecified(BadRequest)
```

`error_code` 400 with a description containing “unsupported poll type specified”: Telegram sends “Bad Request: unsupported poll type specified” (the error catalogue).

Hint: type of send_poll is neither "regular" nor "quiz" (the Bot API server compares them case-sensitively): pass one of them, or leave type out for a regular poll.

What to do: type of send_poll is neither "regular" nor "quiz" (the Bot API server compares them case-sensitively): pass one of them, or leave type out for a regular poll.

### `UnsupportedRichTextType` { #UnsupportedRichTextType }

Error (tgforge.errors).

```python
class UnsupportedRichTextType(CantParseInputRichBlock)
```

`error_code` 400 with a description containing “can't parse inputrichblock: …unsupported rich text type”, the text of [`CantParseInputRichBlock`](#CantParseInputRichBlock) around “Bad Request: unsupported rich text type” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: A RichText given as an object has a type that is no RichText type. The RichText classes send their type themselves, so a hand-built dict was sent (bot.call()): pass a str, a list, or one of the RichText classes, such as RichTextBold. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

What to do: A RichText given as an object has a type that is no RichText type. The RichText classes send their type themselves, so a hand-built dict was sent (bot.call()): pass a str, a list, or one of the RichText classes, such as RichTextBold. In a block of an InputRichMessage the text comes inside "Can't parse InputRichBlock: …", and in quote_rich_texts of the reply_parameters alone: this class both ways; in a result of answer_inline_query it raises CantParseInlineQueryResult.

### `UnsupportedStartTag` { #UnsupportedStartTag }

Error (tgforge.errors).

```python
class UnsupportedStartTag(CantParseEntities)
```

`error_code` 400 with a description containing “can't parse entities: unsupported start tag”, the text of [`CantParseEntities`](#CantParseEntities) around “Bad Request: unsupported start tag "…" at byte offset …”, or that text alone (the error catalogue).

Hint: The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "&lt;" as &amp;lt;.

What to do: The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "&lt;" as &amp;lt;.

### `UnsupportedStickerTypeSpecified` { #UnsupportedStickerTypeSpecified }

Error (tgforge.errors).

```python
class UnsupportedStickerTypeSpecified(BadRequest)
```

`error_code` 400 with a description containing “unsupported sticker type specified”: Telegram sends “Bad Request: unsupported sticker type specified” (the error catalogue).

Hint: sticker_type of create_new_sticker_set is none of "regular", "mask" and "custom_emoji" (the Bot API server compares them case-sensitively): pass one of them, or leave sticker_type out for regular stickers.

What to do: sticker_type of create_new_sticker_set is none of "regular", "mask" and "custom_emoji" (the Bot API server compares them case-sensitively): pass one of them, or leave sticker_type out for regular stickers.

### `UnsupportedTargetChatSpecified` { #UnsupportedTargetChatSpecified }

Error (tgforge.errors).

```python
class UnsupportedTargetChatSpecified(BadRequest)
```

`error_code` 400 with a description containing “unsupported target chat specified”: Telegram sends “Bad Request: unsupported target chat specified” (the error catalogue).

Hint: tdlib got a switch-inline button whose target is an internal link, which tdlib refuses; the Bot API server never builds such a button, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a switch-inline button whose target is an internal link, which tdlib refuses; the Bot API server never builds such a button, so a bot sees this only from a modified Bot API server; ask its operator.

### `UnsupportedTypeSpecified` { #UnsupportedTypeSpecified }

Error (tgforge.errors).

```python
class UnsupportedTypeSpecified(CantParseBotCommandScope)
```

`error_code` 400 with a description containing “can't parse botcommandscope: …unsupported type specified”, the text of [`CantParseBotCommandScope`](#CantParseBotCommandScope) around “Bad Request: unsupported type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The type of scope of set_my_commands, get_my_commands or delete_my_commands is no BotCommandScope type. The BotCommandScope classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them, such as BotCommandScopeAllGroupChats(). A MessageEntity of an unknown type gets the same text inside "Can't parse MessageEntity: …", which raises CantParseMessageEntity.

What to do: The type of scope of set_my_commands, get_my_commands or delete_my_commands is no BotCommandScope type. The BotCommandScope classes send their type themselves, so a hand-built dict or str was sent (bot.call()): pass one of them, such as BotCommandScopeAllGroupChats(). A MessageEntity of an unknown type gets the same text inside "Can't parse MessageEntity: …", which raises CantParseMessageEntity.

### `UrlMustBeInUtf8` { #UrlMustBeInUtf8 }

Error (tgforge.errors).

```python
class UrlMustBeInUtf8(BadRequest)
```

`error_code` 400 with a description containing “url must be in utf-8”: Telegram sends “Bad Request: URL must be in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so an HTTP URL given as a file arrived as JSON text written outside tgforge: an object holding it (an InputMedia, an InputPaidMedia, an InputSticker, ...) passed as a str, e.g. made with json.dumps, whose URL holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass the objects, or a URL of plain text. For a method's own file parameter, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so an HTTP URL given as a file arrived as JSON text written outside tgforge: an object holding it (an InputMedia, an InputPaidMedia, an InputSticker, ...) passed as a str, e.g. made with json.dumps, whose URL holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass the objects, or a URL of plain text. For a method's own file parameter, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `UseDraftMessageContentInputRichMessageInsteadOf` { #UseDraftMessageContentInputRichMessageInsteadOf }

Error (tgforge.errors).

```python
class UseDraftMessageContentInputRichMessageInsteadOf(BadRequest)
```

`error_code` 400 with a description containing “use draftmessagecontentinputrichmessage instead of draftmessagecontentrichmessage”: Telegram sends “Bad Request: use draftMessageContentInputRichMessage instead of draftMessageContentRichMessage” (the error catalogue).

Hint: Only saving a chat draft of a user account (tdlib's setChatDraftMessage) with a received rich message gives this, a request tdlib refuses to bots, so no Bot API method is known to cause it.

What to do: Only saving a chat draft of a user account (tdlib's setChatDraftMessage) with a received rich message gives this, a request tdlib refuses to bots, so no Bot API method is known to cause it.

### `UserBotInvalid` { #UserBotInvalid }

Error (tgforge.errors).

```python
class UserBotInvalid(BadRequest)
```

`error_code` 400 with a description containing “user_bot_invalid”: Telegram sends “Bad Request: USER_BOT_INVALID” (the error catalogue).

Hint: Telegram's servers refused the request with USER_BOT_INVALID, a code about the user or bot account the request names: check the user_id the call passed.

What to do: Telegram's servers refused the request with USER_BOT_INVALID, a code about the user or bot account the request names: check the user_id the call passed.

### `UserDeactivated` { #UserDeactivated }

Error (tgforge.errors).

```python
class UserDeactivated(Forbidden)
```

`error_code` 403 with a description containing “user is deactivated”.

Hint: The user's account was deleted: remove them from your recipients.

What to do: The user's account was deleted: remove them from your recipients.

### `UserDeleted` { #UserDeleted }

Error (tgforge.errors).

```python
class UserDeleted(BadRequest)
```

`error_code` 400 with a description containing “user_deleted”: Telegram sends “Bad Request: USER_DELETED” (the error catalogue).

Hint: Telegram's servers say the user deleted their account (USER_DELETED): the bot can't reach them any more; remove their user_id from your recipients.

What to do: Telegram's servers say the user deleted their account (USER_DELETED): the bot can't reach them any more; remove their user_id from your recipients.

### `UserIdentifierMustBeNumber` { #UserIdentifierMustBeNumber }

Error (tgforge.errors).

```python
class UserIdentifierMustBeNumber(BadRequest)
```

`error_code` 400 with a description containing “user identifier must be a number”: Telegram sends “Bad Request: user identifier must be a Number” (the error catalogue).

Hint: An item of added_user_ids of set_managed_bot_access_settings is neither a number nor a str (a User object or None, for example): pass the int ids of the users, such as user.id.

What to do: An item of added_user_ids of set_managed_bot_access_settings is neither a number nor a str (a User object or None, for example): pass the int ids of the users, such as user.id.

### `UserIdentifiersAreNotSpecified` { #UserIdentifiersAreNotSpecified }

Error (tgforge.errors).

```python
class UserIdentifiersAreNotSpecified(BadRequest)
```

`error_code` 400 with a description containing “user identifiers are not specified”: Telegram sends “Bad Request: user identifiers are not specified” (the error catalogue).

Hint: added_user_ids of set_managed_bot_access_settings was sent as an empty str with is_access_restricted True. A list is sent as JSON, an empty one too, so only a hand-built value or bot.call() sends this: pass a list of up to 10 user ids, or leave added_user_ids out.

What to do: added_user_ids of set_managed_bot_access_settings was sent as an empty str with is_access_restricted True. A list is sent as JSON, an empty one too, so only a hand-built value or bot.call() sends this: pass a list of up to 10 user ids, or leave added_user_ids out.

### `UserIsAdministrator` { #UserIsAdministrator }

Error (tgforge.errors).

```python
class UserIsAdministrator(BadRequest)
```

`error_code` 400 with a description containing “user is an administrator of the chat”.

Hint: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

What to do: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

### `UserIsBannedFromChat` { #UserIsBannedFromChat }

Error (tgforge.errors).

```python
class UserIsBannedFromChat(BadRequest)
```

`error_code` 400 with a description containing “user is banned from the chat”: Telegram sends “Bad Request: user is banned from the chat” (the error catalogue).

Hint: tdlib was asked to add the account itself to (join) a basic group it is banned from; the Bot API's methods never add members or join chats, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib was asked to add the account itself to (join) a basic group it is banned from; the Bot API's methods never add members or join chats, so a bot sees this only from a modified Bot API server; ask its operator.

### `UserIsBot` { #UserIsBot }

Error (tgforge.errors).

```python
class UserIsBot(BadRequest)
```

`error_code` 400 with a description containing “user_is_bot”: Telegram sends “Bad Request: USER_IS_BOT” (the error catalogue).

Hint: Telegram's servers refused the request because a user it names is a bot (USER_IS_BOT) where only a human is accepted: check the user_id (or user ids) passed and give a user whose User.is_bot is False. (A message to a bot's private chat gives CantSendToBots instead.)

What to do: Telegram's servers refused the request because a user it names is a bot (USER_IS_BOT) where only a human is accepted: check the user_id (or user ids) passed and give a user whose User.is_bot is False. (A message to a bot's private chat gives CantSendToBots instead.)

### `UserIsDeleted` { #UserIsDeleted }

Error (tgforge.errors).

```python
class UserIsDeleted(BadRequest)
```

`error_code` 400 with a description containing “user is deleted”: Telegram sends “Bad Request: user is deleted” (the error catalogue).

Hint: The user the request names has deleted their Telegram account: nothing can be done with them any more; remove the user_id from your records.

What to do: The user the request names has deleted their Telegram account: nothing can be done with them any more; remove the user_id from your records.

### `UserIsInaccessible` { #UserIsInaccessible }

Error (tgforge.errors).

```python
class UserIsInaccessible(BadRequest)
```

`error_code` 400 with a description containing “user is inaccessible”: Telegram sends “Bad Request: user is inaccessible” (the error catalogue).

Hint: tdlib has no access to the user of the request, as the bot has not seen them in an update: take user_id from an update in which that user appeared, such as a message of theirs.

What to do: tdlib has no access to the user of the request, as the bot has not seen them in an update: take user_id from an update in which that user appeared, such as a message of theirs.

### `UserIsNotAdministrator` { #UserIsNotAdministrator }

Error (tgforge.errors).

```python
class UserIsNotAdministrator(BadRequest)
```

`error_code` 400 with a description containing “user is not an administrator”: Telegram sends “Bad Request: user is not an administrator” (the error catalogue).

Hint: user_id of set_chat_administrator_custom_title is no administrator of the chat (a member, a restricted or banned user, or one not in the chat): promote the user with promote_chat_member first, then set the title.

What to do: user_id of set_chat_administrator_custom_title is no administrator of the chat (a member, a restricted or banned user, or one not in the chat): promote the user with promote_chat_member first, then set the title.

### `UserIsNotBot` { #UserIsNotBot }

Error (tgforge.errors).

```python
class UserIsNotBot(BadRequest)
```

`error_code` 400 with a description containing “user is not a bot”: Telegram sends “Bad Request: user is not a bot” (the error catalogue).

Hint: The request names a user account where tdlib needs a bot: pass the user_id of a bot there (a User whose is_bot is True).

What to do: The request names a user account where tdlib needs a bot: pass the user_id of a bot there (a User whose is_bot is True).

### `UserNotFound` { #UserNotFound }

Error (tgforge.errors).

```python
class UserNotFound(BadRequest)
```

`error_code` 400 with a description containing “user not found”.

Hint: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

What to do: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

### `UserNotParticipant` { #UserNotParticipant }

Error (tgforge.errors).

```python
class UserNotParticipant(BadRequest)
```

`error_code` 400 with a description containing “user_not_participant”: Telegram sends “Bad Request: USER_NOT_PARTICIPANT” (the error catalogue).

Hint: Telegram's servers say the user, or the bot itself, is not a member of the chat (USER_NOT_PARTICIPANT): check the membership with get_chat_member, and skip the call for someone who already left.

What to do: Telegram's servers say the user, or the bot itself, is not a member of the chat (USER_NOT_PARTICIPANT): check the membership with get_chat_member, and skip the call for someone who already left.

### `UserPermissionDenied` { #UserPermissionDenied }

Error (tgforge.errors).

```python
class UserPermissionDenied(BadRequest)
```

`error_code` 400 with a description containing “user_permission_denied”: Telegram sends “Bad Request: USER_PERMISSION_DENIED” (the error catalogue).

Hint: Telegram's servers say the user did not give the bot a permission the request needs (USER_PERMISSION_DENIED). set_user_emoji_status reports this as NotEnoughRightsToChangeUserEmojiStatus, and no other Bot API method is known to return the raw code; if one does, the user it names has not granted the bot that request's permission.

What to do: Telegram's servers say the user did not give the bot a permission the request needs (USER_PERMISSION_DENIED). set_user_emoji_status reports this as NotEnoughRightsToChangeUserEmojiStatus, and no other Bot API method is known to return the raw code; if one does, the user it names has not granted the bot that request's permission.

### `UserPrivacyRestricted` { #UserPrivacyRestricted }

Error (tgforge.errors).

```python
class UserPrivacyRestricted(BadRequest)
```

`error_code` 400 with a description containing “user_privacy_restricted”: Telegram sends “Bad Request: USER_PRIVACY_RESTRICTED” (the error catalogue).

Hint: The request would add the user to the chat, which the user's privacy settings don't allow (USER_PRIVACY_RESTRICTED): have the user join by themselves first, by an invite link from create_chat_invite_link, then call the method again.

What to do: The request would add the user to the chat, which the user's privacy settings don't allow (USER_PRIVACY_RESTRICTED): have the user join by themselves first, by an invite link from create_chat_invite_link, then call the method again.

### `UserRestrictedReceivingOfVideoNoteMessages` { #UserRestrictedReceivingOfVideoNoteMessages }

Error (tgforge.errors).

```python
class UserRestrictedReceivingOfVideoNoteMessages(BadRequest)
```

`error_code` 400 with a description containing “user restricted receiving of video note messages”: Telegram sends “Bad Request: user restricted receiving of video note messages” (the error catalogue).

Hint: The user's privacy settings do not let the bot send video notes to them: send the clip with send_video instead, or as a document.

What to do: The user's privacy settings do not let the bot send video notes to them: send the clip with send_video instead, or as a document.

### `UserRestrictedReceivingOfVoiceNoteMessages` { #UserRestrictedReceivingOfVoiceNoteMessages }

Error (tgforge.errors).

```python
class UserRestrictedReceivingOfVoiceNoteMessages(BadRequest)
```

`error_code` 400 with a description containing “user restricted receiving of voice note messages”: Telegram sends “Bad Request: user restricted receiving of voice note messages” (the error catalogue).

Hint: The user's privacy settings do not let the bot send voice messages to them: send the recording with send_audio or send_document instead, or write the message as text.

What to do: The user's privacy settings do not let the bot send voice messages to them: send the recording with send_audio or send_document instead, or write the message as text.

### `UsernameIsInvalid` { #UsernameIsInvalid }

Error (tgforge.errors).

```python
class UsernameIsInvalid(BadRequest)
```

`error_code` 400 with a description containing “username is invalid”: Telegram sends “Bad Request: username is invalid” (the error catalogue).

Hint: set_business_account_username got a username Telegram doesn't allow: 5-32 Latin letters, digits and underscores, starting with a letter, with no "\_\_" and no "\_" at the end, and not starting with admin, telegram, support, security, settings, contacts, service or telegraph; or pass an empty one to remove the username.

What to do: set_business_account_username got a username Telegram doesn't allow: 5-32 Latin letters, digits and underscores, starting with a letter, with no "\_\_" and no "\_" at the end, and not starting with admin, telegram, support, security, settings, contacts, service or telegraph; or pass an empty one to remove the username.

### `UsersCanBeRequestedInPrivateChatsOnly` { #UsersCanBeRequestedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class UsersCanBeRequestedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “users can be requested in private chats only”: Telegram sends “Bad Request: users can be requested in private chats only” (the error catalogue).

Hint: A reply keyboard button with request_users was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_users out.

What to do: A reply keyboard button with request_users was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave request_users out.

### `VCardMustBeEncodedInUtf8` { #VCardMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class VCardMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “vcard must be encoded in utf-8”: Telegram sends “Bad Request: vCard must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the vcard of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose vcard holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a vcard of plain text. For send_contact's own vcard, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the vcard of a contact arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultContact or InputContactMessageContent, passed as a str, e.g. made with json.dumps, whose vcard holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult and InputContactMessageContent objects, or a vcard of plain text. For send_contact's own vcard, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `VenueAddressMustBeEncodedInUtf8` { #VenueAddressMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class VenueAddressMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “venue address must be encoded in utf-8”: Telegram sends “Bad Request: venue address must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the address of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose address holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or an address of plain text. For send_venue's own address, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the address of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose address holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or an address of plain text. For send_venue's own address, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `VenueIdentifierMustBeEncodedInUtf8` { #VenueIdentifierMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class VenueIdentifierMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “venue identifier must be encoded in utf-8”: Telegram sends “Bad Request: venue identifier must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the foursquare_id or google_place_id of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose foursquare_id or google_place_id holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or ids of plain text. For send_venue's own ids, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the foursquare_id or google_place_id of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose foursquare_id or google_place_id holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or ids of plain text. For send_venue's own ids, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `VenueMustBeNonEmpty` { #VenueMustBeNonEmpty }

Error (tgforge.errors).

```python
class VenueMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “venue must be non-empty”: Telegram sends “Bad Request: venue must be non-empty” (the error catalogue).

Hint: tdlib got a venue with no data at all; the Bot API server always builds one from the latitude, longitude, title and address given, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a venue with no data at all; the Bot API server always builds one from the latitude, longitude, title and address given, so a bot sees this only from a modified Bot API server; ask its operator.

### `VenueProviderMustBeEncodedInUtf8` { #VenueProviderMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class VenueProviderMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “venue provider must be encoded in utf-8”: Telegram sends “Bad Request: venue provider must be encoded in UTF-8” (the error catalogue).

Hint: The Bot API server sets a venue's provider itself ("foursquare" or "gplaces", from the fields given), so invalid UTF-8 in it comes only from a modified Bot API server; ask its operator.

What to do: The Bot API server sets a venue's provider itself ("foursquare" or "gplaces", from the fields given), so invalid UTF-8 in it comes only from a modified Bot API server; ask its operator.

### `VenueTitleMustBeEncodedInUtf8` { #VenueTitleMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class VenueTitleMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “venue title must be encoded in utf-8”: Telegram sends “Bad Request: venue title must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or a title of plain text. For send_venue's own title, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the title of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose title holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or a title of plain text. For send_venue's own title, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `VenueTypeMustBeEncodedInUtf8` { #VenueTypeMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class VenueTypeMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “venue type must be encoded in utf-8”: Telegram sends “Bad Request: venue type must be encoded in UTF-8” (the error catalogue).

Hint: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the foursquare_type or google_place_type of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose foursquare_type or google_place_type holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or types of plain text. For send_venue's own types, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

What to do: tgforge encodes every str it gets as valid UTF-8 (one it can't encode raises UnicodeEncodeError before any request), so the foursquare_type or google_place_type of a venue arrived as JSON text written outside tgforge: results of answer_inline_query (or the result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) with an InlineQueryResultVenue or InputVenueMessageContent, or the media, explanation_media or an InputPollOption's media of send_poll holding an InputMediaVenue, passed as a str, e.g. made with json.dumps, whose foursquare_type or google_place_type holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult, InputVenueMessageContent and InputMediaVenue objects, or types of plain text. For send_venue's own types, the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

### `VideoMustBeNonEmpty` { #VideoMustBeNonEmpty }

Error (tgforge.errors).

```python
class VideoMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “video must be non-empty”: Telegram sends “Bad Request: video must be non-empty” (the error catalogue).

Hint: tdlib got the video with no file in it; the Bot API server rejects a missing or empty video itself ("there is no video in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the video with no file in it; the Bot API server rejects a missing or empty video itself ("there is no video in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `VideoNoteMustBeNonEmpty` { #VideoNoteMustBeNonEmpty }

Error (tgforge.errors).

```python
class VideoNoteMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “video note must be non-empty”: Telegram sends “Bad Request: video note must be non-empty” (the error catalogue).

Hint: tdlib got the video note with no file in it; the Bot API server rejects a missing or empty video note itself ("there is no video note in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the video note with no file in it; the Bot API server rejects a missing or empty video note itself ("there is no video note in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `VideoStickerMustBeUploadedAsInputFile` { #VideoStickerMustBeUploadedAsInputFile }

Error (tgforge.errors).

```python
class VideoStickerMustBeUploadedAsInputFile(BadRequest)
```

`error_code` 400 with a description containing “video sticker must be uploaded as an inputfile”: Telegram sends “Bad Request: video sticker must be uploaded as an InputFile” (the error catalogue).

Hint: create_new_sticker_set without stickers, or add_sticker_to_set or replace_sticker_in_set without sticker, took the old form of these methods (webm_sticker, which the Bot API docs no longer list: bot.call() only), and its webm_sticker is a str (a file_id or a URL) or an attach:// name whose file is not in the request: that form takes a video sticker as a new upload only. Pass an InputSticker with format "video" in sticker or stickers.

What to do: create_new_sticker_set without stickers, or add_sticker_to_set or replace_sticker_in_set without sticker, took the old form of these methods (webm_sticker, which the Bot API docs no longer list: bot.call() only), and its webm_sticker is a str (a file_id or a URL) or an attach:// name whose file is not in the request: that form takes a video sticker as a new upload only. Pass an InputSticker with format "video" in sticker or stickers.

### `VideoStickersCantBeUploadedByUrl` { #VideoStickersCantBeUploadedByUrl }

Error (tgforge.errors).

```python
class VideoStickersCantBeUploadedByUrl(BadRequest)
```

`error_code` 400 with a description containing “video stickers can't be uploaded by url”: Telegram sends “Bad Request: video stickers can't be uploaded by URL” (the error catalogue).

Hint: A "video" sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) was given as an HTTP URL, which Telegram doesn't fetch for .WEBM files: upload the file as an InputFile, or pass the file_id of one already on Telegram's servers.

What to do: A "video" sticker (an InputSticker, or the thumbnail of set_sticker_set_thumbnail) was given as an HTTP URL, which Telegram doesn't fetch for .WEBM files: upload the file as an InputFile, or pass the file_id of one already on Telegram's servers.

### `VoiceNoteMustBeNonEmpty` { #VoiceNoteMustBeNonEmpty }

Error (tgforge.errors).

```python
class VoiceNoteMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “voice note must be non-empty”: Telegram sends “Bad Request: voice note must be non-empty” (the error catalogue).

Hint: tdlib got the voice message with no file in it; the Bot API server rejects a missing or empty voice itself ("there is no voice in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got the voice message with no file in it; the Bot API server rejects a missing or empty voice itself ("there is no voice in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

### `WebAppButtonsCanBeUsedInPrivateChatsOnly` { #WebAppButtonsCanBeUsedInPrivateChatsOnly }

Error (tgforge.errors).

```python
class WebAppButtonsCanBeUsedInPrivateChatsOnly(BadRequest)
```

`error_code` 400 with a description containing “web app buttons can be used in private chats only”: Telegram sends “Bad Request: web App buttons can be used in private chats only” (the error catalogue).

Hint: A reply keyboard button with web_app was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave web_app out.

What to do: A reply keyboard button with web_app was sent to a group, a supergroup or a channel's direct messages chat: such buttons work only in private chats with the bot, so send that keyboard to a private chat, or leave web_app out.

### `WebhookActive` { #WebhookActive }

Error (tgforge.errors).

```python
class WebhookActive(Conflict)
```

`error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

Hint: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

### `WidgetChatDataMustBeEncodedInUtf8` { #WidgetChatDataMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class WidgetChatDataMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “widget chat data must be encoded in utf-8”: Telegram sends “Bad Request: widget chat data must be encoded in UTF-8” (the error catalogue).

Hint: In chat_data of send_widget or send_shared_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the chat_data of an InputWidgetMessageContent or InputSharedWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose chat_data holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or chat_data of plain text.

What to do: In chat_data of send_widget or send_shared_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the chat_data of an InputWidgetMessageContent or InputSharedWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose chat_data holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or chat_data of plain text.

### `WidgetHtmlCodeMustBeEncodedInUtf8` { #WidgetHtmlCodeMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class WidgetHtmlCodeMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “widget html code must be encoded in utf-8”: Telegram sends “Bad Request: widget HTML code must be encoded in UTF-8” (the error catalogue).

Hint: In html of send_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the html of an InputWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose html holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or html of plain text.

What to do: In html of send_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the html of an InputWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose html holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or html of plain text.

### `WidgetHtmlCodeMustBeNonEmpty` { #WidgetHtmlCodeMustBeNonEmpty }

Error (tgforge.errors).

```python
class WidgetHtmlCodeMustBeNonEmpty(BadRequest)
```

`error_code` 400 with a description containing “widget html code must be non-empty”: Telegram sends “Bad Request: widget HTML code must be non-empty” (the error catalogue).

Hint: The html of an InputWidgetMessageContent is empty: give the widget's HTML code, 1-32768 bytes (send_widget refuses an empty html itself).

What to do: The html of an InputWidgetMessageContent is empty: give the widget's HTML code, 1-32768 bytes (send_widget refuses an empty html itself).

### `WidgetPublicDataMustBeEncodedInUtf8` { #WidgetPublicDataMustBeEncodedInUtf8 }

Error (tgforge.errors).

```python
class WidgetPublicDataMustBeEncodedInUtf8(BadRequest)
```

`error_code` 400 with a description containing “widget public data must be encoded in utf-8”: Telegram sends “Bad Request: widget public data must be encoded in UTF-8” (the error catalogue).

Hint: In public_data of send_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the public_data of an InputWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose public_data holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or public_data of plain text.

What to do: In public_data of send_widget: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between. In the public_data of an InputWidgetMessageContent: tgforge encodes every str it gets as valid UTF-8 too, so it arrived as JSON text written outside tgforge: results of answer_inline_query (or result of save_prepared_inline_message, answer_web_app_query or answer_guest_query) passed as a str, e.g. made with json.dumps, whose public_data holds a \\uD800-\\uDFFF escape that is not part of a pair, which the Bot API server decodes to invalid UTF-8. Pass InlineQueryResult objects, or public_data of plain text.

### `WidthOfPhotoIsTooBig` { #WidthOfPhotoIsTooBig }

Error (tgforge.errors).

```python
class WidthOfPhotoIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “width of the photo is too big”: Telegram sends “Bad Request: width of the photo is too big” (the error catalogue).

Hint: tdlib got a photo width outside 0-10000; the Bot API server passes no width for a photo and keeps a video's width (used for its cover) within 0-10000, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a photo width outside 0-10000; the Bot API server passes no width for a photo and keeps a video's width (used for its cover) within 0-10000, so a bot sees this only from a modified Bot API server; ask its operator.

### `WrongAnimationMimeTypeSpecified` { #WrongAnimationMimeTypeSpecified }

Error (tgforge.errors).

```python
class WrongAnimationMimeTypeSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong animation mime type specified”: Telegram sends “Bad Request: wrong animation MIME type specified” (the error catalogue).

Hint: tdlib got an animation result whose MIME type is neither "image/gif" nor "video/mp4"; the Bot API server sets it itself (InlineQueryResultGif, InlineQueryResultMpeg4Gif), so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got an animation result whose MIME type is neither "image/gif" nor "video/mp4"; the Bot API server sets it itself (InlineQueryResultGif, InlineQueryResultMpeg4Gif), so a bot sees this only from a modified Bot API server; ask its operator.

### `WrongCountryCodeSpecified` { #WrongCountryCodeSpecified }

Error (tgforge.errors).

```python
class WrongCountryCodeSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong country code specified”: Telegram sends “Bad Request: wrong country code specified” (the error catalogue).

Hint: tdlib checks country codes (two capital letters) only in what a user account sends (order info for a payment, Telegram Passport data); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

What to do: tdlib checks country codes (two capital letters) only in what a user account sends (order info for a payment, Telegram Passport data); tdlib refuses such requests to bots before the check, so no Bot API method is known to cause it.

### `WrongCoverTimestampSpecified` { #WrongCoverTimestampSpecified }

Error (tgforge.errors).

```python
class WrongCoverTimestampSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong cover timestamp specified”: Telegram sends “Bad Request: wrong cover timestamp specified” (the error catalogue).

Hint: The cover_frame_timestamp of an InputStoryContentVideo (post_story, edit_story) is negative: pass the time in seconds of a frame of the video, or leave it out for the first frame.

What to do: The cover_frame_timestamp of an InputStoryContentVideo (post_story, edit_story) is negative: pass the time in seconds of a frame of the video, or leave it out for the first frame.

### `WrongDirectMessagesTopicIdentifierSpecified` { #WrongDirectMessagesTopicIdentifierSpecified }

Error (tgforge.errors).

```python
class WrongDirectMessagesTopicIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong direct messages topic identifier specified”: Telegram sends “Bad Request: wrong direct messages topic identifier specified” (the error catalogue).

Hint: Telegram's servers refused direct_messages_topic_id (REPLY_TO_MONOFORUM_PEER_INVALID): it names no user of the channel's direct messages chat; pass the topic_id of a DirectMessagesTopic from a message of that chat.

What to do: Telegram's servers refused direct_messages_topic_id (REPLY_TO_MONOFORUM_PEER_INVALID): it names no user of the channel's direct messages chat; pass the topic_id of a DirectMessagesTopic from a message of that chat.

### `WrongFileIdOrFileIsTemporarilyUnavailable` { #WrongFileIdOrFileIsTemporarilyUnavailable }

Error (tgforge.errors).

```python
class WrongFileIdOrFileIsTemporarilyUnavailable(BadRequest)
```

`error_code` 400 with a description containing “wrong file_id or the file is temporarily unavailable”: Telegram sends “Bad Request: wrong file_id or the file is temporarily unavailable” (the error catalogue).

Hint: The Bot API server's download of the file for get_file stopped unfinished (a download that started and then stopped ends so): call get_file again later; if it keeps failing, the file_id is not one this bot can download (file_ids are per bot).

What to do: The Bot API server's download of the file for get_file stopped unfinished (a download that started and then stopped ends so): call get_file again later; if it keeps failing, the file_id is not one this bot can download (file_ids are per bot).

### `WrongFileIdentifier` { #WrongFileIdentifier }

Error (tgforge.errors).

```python
class WrongFileIdentifier(BadRequest)
```

`error_code` 400 with a description containing “wrong file identifier/http url specified”.

Hint: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

### `WrongFileType` { #WrongFileType }

Error (tgforge.errors).

```python
class WrongFileType(BadRequest)
```

`error_code` 400 with a description containing “wrong file type”: Telegram sends “Bad Request: wrong file type” (the error catalogue).

Hint: Telegram took the uploaded sticker file (of upload_sticker_file, or a new sticker or thumbnail of a sticker set) for another kind of document than the sticker_format given: convert the file to that format, or pass the format the file has.

What to do: Telegram took the uploaded sticker file (of upload_sticker_file, or a new sticker or thumbnail of a sticker set) for another kind of document than the sticker_format given: convert the file to that format, or pass the format the file has.

### `WrongGameShortNameSpecified` { #WrongGameShortNameSpecified }

Error (tgforge.errors).

```python
class WrongGameShortNameSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong game short name specified”: Telegram sends “Bad Request: wrong game short name specified” (the error catalogue).

Hint: game_short_name of send_game names no game of this bot (Telegram's servers answered MEDIA_EMPTY): create the game with @BotFather and pass its short name exactly.

What to do: game_short_name of send_game names no game of this bot (Telegram's servers answered MEDIA_EMPTY): create the game with @BotFather and pass its short name exactly.

### `WrongHttpUrlSpecified` { #WrongHttpUrlSpecified }

Error (tgforge.errors).

```python
class WrongHttpUrlSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong http url specified”: Telegram sends “Bad Request: wrong HTTP URL specified” (the error catalogue).

Hint: Telegram's servers refused the HTTP URL given as a file as no valid web address: pass a full http:// or https:// URL of a publicly reachable file, or download the file yourself and upload it with InputFile.

What to do: Telegram's servers refused the HTTP URL given as a file as no valid web address: pass a full http:// or https:// URL of a publicly reachable file, or download the file yourself and upload it with InputFile.

### `WrongInvoiceInformationSpecified` { #WrongInvoiceInformationSpecified }

Error (tgforge.errors).

```python
class WrongInvoiceInformationSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong invoice information specified”: Telegram sends “Bad Request: wrong invoice information specified” (the error catalogue).

Hint: Telegram's servers refused the invoice of send_invoice as a whole (MEDIA_EMPTY), naming no parameter: compare each of its parameters with its documented rules (for payments in Telegram Stars: currency="XTR", exactly one LabeledPrice and an empty provider_token).

What to do: Telegram's servers refused the invoice of send_invoice as a whole (MEDIA_EMPTY), naming no parameter: compare each of its parameters with its documented rules (for payments in Telegram Stars: currency="XTR", exactly one LabeledPrice and an empty provider_token).

### `WrongLiveLocationHeadingSpecified` { #WrongLiveLocationHeadingSpecified }

Error (tgforge.errors).

```python
class WrongLiveLocationHeadingSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong live location heading specified”: Telegram sends “Bad Request: wrong live location heading specified” (the error catalogue).

Hint: A live location's heading must be 1-360 degrees: fix the heading of send_location, edit_message_live_location, InputLocationMessageContent or InlineQueryResultLocation, or leave it out when there is no direction.

What to do: A live location's heading must be 1-360 degrees: fix the heading of send_location, edit_message_live_location, InputLocationMessageContent or InlineQueryResultLocation, or leave it out when there is no direction.

### `WrongLiveLocationPeriodSpecified` { #WrongLiveLocationPeriodSpecified }

Error (tgforge.errors).

```python
class WrongLiveLocationPeriodSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong live location period specified”: Telegram sends “Bad Request: wrong live location period specified” (the error catalogue).

Hint: A live location's live_period must be 60-86400 seconds, or 0x7FFFFFFF (2147483647) for one that can be edited indefinitely: fix the live_period of send_location or InputLocationMessageContent, or leave it out for a plain location.

What to do: A live location's live_period must be 60-86400 seconds, or 0x7FFFFFFF (2147483647) for one that can be edited indefinitely: fix the live_period of send_location or InputLocationMessageContent, or leave it out for a plain location.

### `WrongLiveLocationProximityAlertRadiusSpecified` { #WrongLiveLocationProximityAlertRadiusSpecified }

Error (tgforge.errors).

```python
class WrongLiveLocationProximityAlertRadiusSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong live location proximity alert radius specified”: Telegram sends “Bad Request: wrong live location proximity alert radius specified” (the error catalogue).

Hint: tdlib refused the proximity_alert_radius of a live location: give 1-100000 meters, the range the Bot API documents, in send_location, edit_message_live_location, InputLocationMessageContent or InlineQueryResultLocation, or leave it out for no proximity alerts.

What to do: tdlib refused the proximity_alert_radius of a live location: give 1-100000 meters, the range the Bot API documents, in send_location, edit_message_live_location, InputLocationMessageContent or InlineQueryResultLocation, or leave it out for no proximity alerts.

### `WrongMainFrameTimestampSpecified` { #WrongMainFrameTimestampSpecified }

Error (tgforge.errors).

```python
class WrongMainFrameTimestampSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong main frame timestamp specified”: Telegram sends “Bad Request: wrong main frame timestamp specified” (the error catalogue).

Hint: main_frame_timestamp of the InputProfilePhotoAnimated (set_my_profile_photo, set_business_account_profile_photo) is below 0.0 or above 10.0: pass the second of the frame to show, 0.0-10.0, or leave it unset.

What to do: main_frame_timestamp of the InputProfilePhotoAnimated (set_my_profile_photo, set_business_account_profile_photo) is below 0.0 or above 10.0: pass the second of the frame to show, 0.0-10.0, or leave it unset.

### `WrongMediaToEditSpecified` { #WrongMediaToEditSpecified }

Error (tgforge.errors).

```python
class WrongMediaToEditSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong media to edit specified”: Telegram sends “Bad Request: wrong media to edit specified” (the error catalogue).

Hint: tdlib got no media preview to replace in an edit of a bot's media previews; media previews are managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

What to do: tdlib got no media preview to replace in an edit of a bot's media previews; media previews are managed only by user accounts (tdlib refuses a bot's request for them first), so the Bot API never returns it.

### `WrongMessageIdentifier` { #WrongMessageIdentifier }

Error (tgforge.errors).

```python
class WrongMessageIdentifier(BadRequest)
```

`error_code` 400 with a description containing “wrong message identifier”: Telegram sends “Bad Request: wrong message identifier” (the error catalogue).

Hint: tdlib got a message identifier that is not one of a message on Telegram's servers; the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a message identifier that is not one of a message on Telegram's servers; the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

### `WrongMessageIdentifierSpecified` { #WrongMessageIdentifierSpecified }

Error (tgforge.errors).

```python
class WrongMessageIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong message identifier specified”: Telegram sends “Bad Request: wrong message identifier specified” (the error catalogue).

Hint: tdlib got a message identifier that is not one of a message on Telegram's servers (of a business message, or of get_game_high_scores); the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a message identifier that is not one of a message on Telegram's servers (of a business message, or of get_game_high_scores); the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

### `WrongParameterActionInRequest` { #WrongParameterActionInRequest }

Error (tgforge.errors).

```python
class WrongParameterActionInRequest(BadRequest)
```

`error_code` 400 with a description containing “wrong parameter action in request”: Telegram sends “Bad Request: wrong parameter action in request” (the error catalogue).

Hint: action of send_chat_action is none of the actions the Bot API server knows: typing, upload_photo, record_video, upload_video, record_voice, upload_voice, upload_document, choose_sticker, find_location, record_video_note and upload_video_note, and the undocumented cancel and old names record_audio, upload_audio and pick_up_location (it ignores their case, but not surrounding spaces; an empty action fails too): pass a documented one, such as action="typing".

What to do: action of send_chat_action is none of the actions the Bot API server knows: typing, upload_photo, record_video, upload_video, record_voice, upload_voice, upload_document, choose_sticker, find_location, record_video_note and upload_video_note, and the undocumented cancel and old names record_audio, upload_audio and pick_up_location (it ignores their case, but not surrounding spaces; an empty action fails too): pass a documented one, such as action="typing".

### `WrongPhoneNumberSpecified` { #WrongPhoneNumberSpecified }

Error (tgforge.errors).

```python
class WrongPhoneNumberSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong phone number specified”: Telegram sends “Bad Request: wrong phone number specified” (the error catalogue).

Hint: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

What to do: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

### `WrongPointSpecifiedInMaskPosition` { #WrongPointSpecifiedInMaskPosition }

Error (tgforge.errors).

```python
class WrongPointSpecifiedInMaskPosition(CantParseMaskPosition)
```

`error_code` 400 with a description containing “can't parse mask position: …wrong point specified in maskposition”, the text of [`CantParseMaskPosition`](#CantParseMaskPosition) around “Bad Request: wrong point specified in MaskPosition” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The point of mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, bot.call() only) is none of "forehead", "eyes", "mouth" and "chin" (the Bot API server ignores their case and surrounding spaces): pass a MaskPosition with one of them. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

What to do: The point of mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, bot.call() only) is none of "forehead", "eyes", "mouth" and "chin" (the Bot API server ignores their case and surrounding spaces): pass a MaskPosition with one of them. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

### `WrongPollDataSpecified` { #WrongPollDataSpecified }

Error (tgforge.errors).

```python
class WrongPollDataSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong poll data specified”: Telegram sends “Bad Request: wrong poll data specified” (the error catalogue).

Hint: Telegram's servers rejected the poll as sent without naming the part at fault: compare the question, the options, the quiz fields and any media with the limits documented for send_poll.

What to do: Telegram's servers rejected the poll as sent without naming the part at fault: compare the question, the options, the quiz fields and any media with the limits documented for send_poll.

### `WrongPollMessageSpecified` { #WrongPollMessageSpecified }

Error (tgforge.errors).

```python
class WrongPollMessageSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong poll message specified”: Telegram sends “Bad Request: wrong poll message specified” (the error catalogue).

Hint: tdlib got a poll message that is scheduled or not yet sent; the Bot API server passes only ids of sent messages, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a poll message that is scheduled or not yet sent; the Bot API server passes only ids of sent messages, so a bot sees this only from a modified Bot API server; ask its operator.

### `WrongRemoteFileIdentifierSpecified` { #WrongRemoteFileIdentifierSpecified }

Error (tgforge.errors).

```python
class WrongRemoteFileIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong remote file identifier specified: ”: Telegram sends “Bad Request: wrong remote file identifier specified: …” (the error catalogue).

Hint: A str given as a file is neither an HTTP URL nor a file_id: it is not valid base64url (the text after the colon says what is wrong): pass the file_id exactly as received, or wrap a local file in InputFile(path).

What to do: A str given as a file is neither an HTTP URL nor a file_id: it is not valid base64url (the text after the colon says what is wrong): pass the file_id exactly as received, or wrap a local file in InputFile(path).

### `WrongRemoteFileIdentifierSpecifiedCantUnserializeIt` { #WrongRemoteFileIdentifierSpecifiedCantUnserializeIt }

Error (tgforge.errors).

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeIt(WrongRemoteFileIdentifierSpecified)
```

`error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it”, the text of [`WrongRemoteFileIdentifierSpecified`](#WrongRemoteFileIdentifierSpecified) around “Bad Request: wrong remote file identifier specified: can't unserialize it”, or that text alone (the error catalogue).

Hint: The str given as a file decodes as base64url but holds no file tdlib can read: pass the file_id field exactly as received (not the file_unique_id, not cut or changed), or upload the file with InputFile.

What to do: The str given as a file decodes as base64url but holds no file tdlib can read: pass the file_id field exactly as received (not the file_unique_id, not cut or changed), or upload the file with InputFile.

### `WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong` { #WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong }

Error (tgforge.errors).

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong(WrongRemoteFileIdentifierSpecified)
```

`error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it. wrong last symbol”, the text of [`WrongRemoteFileIdentifierSpecified`](#WrongRemoteFileIdentifierSpecified) around “Bad Request: wrong remote file identifier specified: can't unserialize it. Wrong last symbol”, or that text alone (the error catalogue).

Hint: The str given as a file decodes as base64url but does not end in the version mark of a file_id, so it is none: pass the file_id field (not the file_unique_id) exactly as received, or upload the file with InputFile.

What to do: The str given as a file decodes as base64url but does not end in the version mark of a file_id, so it is none: pass the file_id field (not the file_unique_id) exactly as received, or upload the file with InputFile.

### `WrongScheduledMessageIdentifier` { #WrongScheduledMessageIdentifier }

Error (tgforge.errors).

```python
class WrongScheduledMessageIdentifier(BadRequest)
```

`error_code` 400 with a description containing “wrong scheduled message identifier”: Telegram sends “Bad Request: wrong scheduled message identifier” (the error catalogue).

Hint: tdlib got a scheduled message's id for a group call, payment receipt or giveaway request, requests of user accounts that tdlib refuses to bots first, so no Bot API method is known to cause it.

What to do: tdlib got a scheduled message's id for a group call, payment receipt or giveaway request, requests of user accounts that tdlib refuses to bots first, so no Bot API method is known to cause it.

### `WrongSenderUser` { #WrongSenderUser }

Error (tgforge.errors).

```python
class WrongSenderUser(BadRequest)
```

`error_code` 400 with a description containing “wrong sender user”: Telegram sends “Bad Request: wrong sender user” (the error catalogue).

Hint: tdlib refused the sender user given for a local message; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

What to do: tdlib refused the sender user given for a local message; only user accounts add local messages and tdlib refuses that request to bots first, so no Bot API method is known to cause it.

### `WrongSourceSpecified` { #WrongSourceSpecified }

Error (tgforge.errors).

```python
class WrongSourceSpecified(CantParsePassportElementError)
```

`error_code` 400 with a description containing “can't parse passportelementerror: …wrong source specified”, the text of [`CantParsePassportElementError`](#CantParsePassportElementError) around “Bad Request: wrong source specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The source of a PassportElementError (errors of set_passport_data_errors) is none of "data", "front_side", "reverse_side", "selfie", "file", "files", "translation_file", "translation_files" and "unspecified". The PassportElementError classes send their source themselves, so a hand-built dict was sent (bot.call()): pass one of them.

What to do: The source of a PassportElementError (errors of set_passport_data_errors) is none of "data", "front_side", "reverse_side", "selfie", "file", "files", "translation_file", "translation_files" and "unspecified". The PassportElementError classes send their source themselves, so a hand-built dict was sent (bot.call()): pass one of them.

### `WrongStickerFileIdSpecified` { #WrongStickerFileIdSpecified }

Error (tgforge.errors).

```python
class WrongStickerFileIdSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong sticker_file_id specified”: Telegram sends “Bad Request: wrong sticker_file_id specified” (the error catalogue).

Hint: The sticker_file_id of an InlineQueryResultCachedSticker contains a dot, so it was taken for a URL, and stickers can't be sent by URL in inline mode: pass the file_id of a sticker (Sticker.file_id).

What to do: The sticker_file_id of an InlineQueryResultCachedSticker contains a dot, so it was taken for a URL, and stickers can't be sent by URL in inline mode: pass the file_id of a sticker (Sticker.file_id).

### `WrongStickerFileSpecified` { #WrongStickerFileSpecified }

Error (tgforge.errors).

```python
class WrongStickerFileSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong sticker file specified”: Telegram sends “Bad Request: wrong sticker file specified” (the error catalogue).

Hint: The sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position (or the old_sticker of replace_sticker_in_set) is not the file_id of a document stored on Telegram's servers (an HTTP URL, for one): pass the Sticker.file_id of a sticker of the set, as get_sticker_set returns it.

What to do: The sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position (or the old_sticker of replace_sticker_in_set) is not the file_id of a document stored on Telegram's servers (an HTTP URL, for one): pass the Sticker.file_id of a sticker of the set, as get_sticker_set returns it.

### `WrongStickerPositionSpecified` { #WrongStickerPositionSpecified }

Error (tgforge.errors).

```python
class WrongStickerPositionSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong sticker position specified”: Telegram sends “Bad Request: wrong sticker position specified” (the error catalogue).

Hint: set_sticker_position_in_set got a negative position, or none (only bot.call() can leave it out): pass the new zero-based position of the sticker in the set, 0 or more.

What to do: set_sticker_position_in_set got a negative position, or none (only bot.call() can leave it out): pass the new zero-based position of the sticker in the set, 0 or more.

### `WrongStoryFileSpecified` { #WrongStoryFileSpecified }

Error (tgforge.errors).

```python
class WrongStoryFileSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong story file specified”: Telegram sends “Bad Request: wrong story file specified” (the error catalogue).

Hint: Telegram's servers refused the story of a story message the bot forwarded or copied (forward_message, forward_messages, copy_message, copy_messages) as empty or unusable (MEDIA_EMPTY): the story may have been deleted or be out of the bot's reach, so leave that message out.

What to do: Telegram's servers refused the story of a story message the bot forwarded or copied (forward_message, forward_messages, copy_message, copy_messages) as empty or unusable (MEDIA_EMPTY): the story may have been deleted or be out of the bot's reach, so leave that message out.

### `WrongStoryIdentifierSpecified` { #WrongStoryIdentifierSpecified }

Error (tgforge.errors).

```python
class WrongStoryIdentifierSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong story identifier specified”: Telegram sends “Bad Request: wrong story identifier specified” (the error catalogue).

Hint: tdlib got a story identifier of a story that is not sent yet; the Bot API server reads story_id within the ids of sent stories, so a bot sees this only from a modified Bot API server; ask its operator.

What to do: tdlib got a story identifier of a story that is not sent yet; the Bot API server reads story_id within the ids of sent stories, so a bot sees this only from a modified Bot API server; ask its operator.

### `WrongTelegramPassportElementTypeSpecified` { #WrongTelegramPassportElementTypeSpecified }

Error (tgforge.errors).

```python
class WrongTelegramPassportElementTypeSpecified(CantParsePassportElementError)
```

`error_code` 400 with a description containing “can't parse passportelementerror: …wrong telegram passport element type specified”, the text of [`CantParsePassportElementError`](#CantParsePassportElementError) around “Bad Request: wrong Telegram Passport element type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

Hint: The type of a PassportElementError (errors of set_passport_data_errors) is no Telegram Passport element type (personal_details, passport, driver_license, identity_card, internal_passport, address, utility_bill, bank_statement, rental_agreement, passport_registration, temporary_registration, phone_number or email; the Bot API server compares them case-sensitively): pass the type of the element with the error, such as EncryptedPassportElement.type.

What to do: The type of a PassportElementError (errors of set_passport_data_errors) is no Telegram Passport element type (personal_details, passport, driver_license, identity_card, internal_passport, address, utility_bill, bank_statement, rental_agreement, passport_registration, temporary_registration, phone_number or email; the Bot API server compares them case-sensitively): pass the type of the element with the error, such as EncryptedPassportElement.type.

### `WrongTransferPriceSpecified` { #WrongTransferPriceSpecified }

Error (tgforge.errors).

```python
class WrongTransferPriceSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong transfer price specified”: Telegram sends “Bad Request: wrong transfer price specified” (the error catalogue).

Hint: transfer_gift got a star_count other than the price Telegram asks for transferring this gift: pass the gift's OwnedGiftUnique.transfer_star_count exactly. From transfer_business_account_stars, Telegram priced the transfer differently from its star_count, which tdlib doesn't expect and no change of the request is known to fix.

What to do: transfer_gift got a star_count other than the price Telegram asks for transferring this gift: pass the gift's OwnedGiftUnique.transfer_star_count exactly. From transfer_business_account_stars, Telegram priced the transfer differently from its star_count, which tdlib doesn't expect and no change of the request is known to fix.

### `WrongTypeOfWebPageContent` { #WrongTypeOfWebPageContent }

Error (tgforge.errors).

```python
class WrongTypeOfWebPageContent(BadRequest)
```

`error_code` 400 with a description containing “wrong type of the web page content”: Telegram sends “Bad Request: wrong type of the web page content” (the error catalogue).

Hint: Telegram's servers found no usable media at the HTTP URL passed as a file (WEBPAGE_MEDIA_EMPTY): check that the URL serves the file itself, in a format the method accepts for URLs, or download it and upload it with InputFile.

What to do: Telegram's servers found no usable media at the HTTP URL passed as a file (WEBPAGE_MEDIA_EMPTY): check that the URL serves the file itself, in a format the method accepts for URLs, or download it and upload it with InputFile.

### `WrongUpgradePriceSpecified` { #WrongUpgradePriceSpecified }

Error (tgforge.errors).

```python
class WrongUpgradePriceSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong upgrade price specified”: Telegram sends “Bad Request: wrong upgrade price specified” (the error catalogue).

Hint: upgrade_gift got a star_count below the price Telegram asks for upgrading this gift: pass the gift's upgrade_star_count, or 0 when the upgrade is prepaid (prepaid_upgrade_star_count above 0).

What to do: upgrade_gift got a star_count below the price Telegram asks for upgrading this gift: pass the gift's upgrade_star_count, or 0 when the upgrade is prepaid (prepaid_upgrade_star_count above 0).

### `WrongVenueLocationSpecified` { #WrongVenueLocationSpecified }

Error (tgforge.errors).

```python
class WrongVenueLocationSpecified(BadRequest)
```

`error_code` 400 with a description containing “wrong venue location specified”: Telegram sends “Bad Request: wrong venue location specified” (the error catalogue).

Hint: The venue's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_venue, InputVenueMessageContent or InputMediaVenue).

What to do: The venue's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_venue, InputVenueMessageContent or InputMediaVenue).

### `WrongVideoNoteLength` { #WrongVideoNoteLength }

Error (tgforge.errors).

```python
class WrongVideoNoteLength(BadRequest)
```

`error_code` 400 with a description containing “wrong video note length”: Telegram sends “Bad Request: wrong video note length” (the error catalogue).

Hint: send_video_note's length (the side of the square video in pixels) is above 640, the most tdlib accepts: leave length unset, or pass the real side of the video.

What to do: send_video_note's length (the side of the square video in pixels) is above 640, the most tdlib accepts: leave length unset, or pass the real side of the video.

### `error_class` { #error_class }

Function (tgforge.errors).

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive; a `…` in a pattern stands for any text), but among the rows of the wrappers from the error catalogue (“Can't parse InputMedia: …”) and the classes nested under them, the one found earliest in the description, the outermost wrapper; else the class for the code ([`ServerError`](#ServerError) for 500–599), else [`TelegramError`](#TelegramError).

### `error_for` { #error_for }

Function (tgforge.errors).

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```

The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

`parameters` is the answer's [`ResponseParameters`](types.md#ResponseParameters), if any: it fills `retry_after` and `migrate_to_chat_id`. The class is chosen by [`error_class`](#error_class).
