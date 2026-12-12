## Errors

An error answer from Telegram raises a subclass of `TelegramError` (`tgforge.errors`) for its code (`BadRequest`,
`Forbidden`, …); the answers bots meet most have a named class whose message ends with what to do. Catch the class,
never match the message text. An exception in a handler goes to `@bot.on_error` (`(error, update)` or
`(error, update, context)`) and dispatching goes on; without one it is logged.

```python
import logging

from tgforge.errors import BotBlocked, ChatNotFound
from tgforge.types import Update

log = logging.getLogger("support_bot")


def notify(bot: Bot, chat_id: int, text: str) -> bool:
    """Tell one customer that their order changed; False when the chat can no longer get messages.

    For many chats at once, use bot.broadcast(...) (see "Long texts, mass sends, albums, throttling").
    """
    try:
        bot.send_message(chat_id, text)
    except (BotBlocked, ChatNotFound):
        return False  # drop this subscriber
    return True


def register_errors(bot: Bot) -> None:
    @bot.on_error
    def on_error(error: Exception, update: Update | None) -> None:
        if isinstance(error, BotBlocked):
            return  # the user blocked the bot: nothing to tell them
        log.error("update %s failed", update.update_id if update else None, exc_info=error)
```

| Error | Base | Telegram says | What to do |
|---|---|---|---|
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients. |
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage\*: send a new message instead. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_&lt;media&gt; with a caption, reply_to, answer_to), which sends several messages. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | The text is not valid for parse_mode: escape &lt;, &gt; and &amp; in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator. |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted). |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” or “button_url_invalid” | An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | The message_id is not a message of this chat: take message ids from updates of that same chat. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Add the bot to the chat first (as an administrator to post in a channel), then retry. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | The user's account was deleted: remove them from your recipients. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending. |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Another process is polling with the same token: run exactly one instance of the bot, or revoke the token in @BotFather if you do not know where the other one runs. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook. |
| `BotsCantSendScheduledMessages` | `BadRequest` (400) | “bots can't send scheduled messages” | Bots cannot schedule messages: keep the schedule on your side (a job queue, cron or asyncio timer) and send the message when it is due. |
| `CantFindEndOf` | `CantParseEntities` (400) | “can't parse entities: can't find end of” or “can't find end of” | A bold, italic, code or other entity opened in the text is never closed: add its closing mark (in MarkdownV2 the same character again), or escape the opening one if it was meant literally. |
| `CantFindEndOfUrlAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: can't find end of a url at byte offset” or “can't find end of a url at byte offset” | A MarkdownV2 link, [text] and then (url), is missing its closing parenthesis: close it, and escape ")" and "\\" inside the URL with a backslash. |
| `CantFindEndOfEntityStartingAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: can't find end of the entity starting at byte offset” or “can't find end of the entity starting at byte offset” | A legacy Markdown entity (\*, _, \` or [) is never closed: close it, or switch to parse_mode="MarkdownV2" or "HTML", where escaping is well defined. |
| `CantFindEndTagCorrespondingToStartTag` | `CantParseEntities` (400) | “can't parse entities: can't find end tag corresponding to start tag” or “can't find end tag corresponding to start tag” | An HTML tag opened in the text has no closing tag: close every &lt;b&gt;, &lt;i&gt;, &lt;a&gt;, ... in the reverse order of opening, or escape "&lt;" as &amp;lt; where it is plain text. |
| `CantForceVideoProcessing` | `BadRequest` (400) | “can't force video processing” | Waiting for a video to be processed before posting is a scheduling option of user accounts: a bot sends the video right away, without any scheduling state. |
| `CantScheduleMessagesInChannelDirectMessagesChats` | `BadRequest` (400) | “can't schedule messages in channel direct messages chats” | Messages to a channel's direct messages chat cannot be scheduled: send them at once, with direct_messages_topic_id naming the topic. |
| `CantSchedulePaidMessages` | `BadRequest` (400) | “can't schedule paid messages” | A message that costs Stars to send cannot be scheduled: send it when it is due, paying its price then. |
| `CantScheduledTillOnlineMessagesInChatWithSelf` | `BadRequest` (400) | “can't scheduled till online messages in chat with self” | "Send when online" has no meaning in a chat with oneself, and bots cannot schedule anyway: drop the scheduling and send the message directly. |
| `CantSendMessageWithoutContent` | `BadRequest` (400) | “can't send message without content” | The send request carried no content at all: fill the method's content parameter (the text of send_message, the file of send_photo, ...) with a real value, not None. |
| `CantSendScheduledLiveLocationMessages` | `BadRequest` (400) | “can't send scheduled live location messages” | A live location cannot be scheduled: send it when sharing should start, with live_period, then move it with edit_message_live_location. |
| `CantSendScheduledSelfDestructingMessages` | `BadRequest` (400) | “can't send scheduled self-destructing messages” | A self-destructing (view-once or timed) message cannot be scheduled: send it at the moment it is meant to be viewed. |
| `CantUseMessageEffectsInChat` | `BadRequest` (400) | “can't use message effects in the chat” | message_effect_id works in private chats only: leave it out when sending to groups, supergroups and channels. |
| `CantUseMessageEffectsInMethod` | `BadRequest` (400) | “can't use message effects in the method” | This method cannot attach a message effect (forwards and copies keep none of their own): send the content with a send_\* method that takes message_effect_id, or drop the effect. |
| `EmptyAttributeNameInTag` | `CantParseEntities` (400) | “can't parse entities: empty attribute name in the tag” or “empty attribute name in the tag” | An HTML tag has an attribute without a name (such as a stray "=" or quote): write attributes as name="value", e.g. &lt;a href="https://example.com"&gt;. |
| `EntityBeginningAtUtf16Offset` | `BadRequest` (400) | “entity beginning at utf-16 offset” | An entity of entities= ends past the end of the text or inside a character: offset and length count UTF-16 code units (a character outside the BMP, as most emoji, counts 2), so measure with len(text.encode("utf-16-le")) // 2, not len(text). |
| `EntityBeginsAfterEndOfTextAtUtf16Offset` | `BadRequest` (400) | “entity begins after the end of the text at utf-16 offset” | An entity's offset lies beyond the end of the text: entities= must describe the text sent with them, so rebuild them whenever the text is trimmed, translated or otherwise changed. |
| `EntityBeginsInMiddleOfUtf16SymbolAtByteOffset` | `BadRequest` (400) | “entity begins in a middle of a utf-16 symbol at byte offset” | An entity starts between the two halves of a surrogate pair (an emoji or another character outside the BMP): convert a Python str index to UTF-16 code units before using it as offset. |
| `EntityBoundsInvalid` | `BadRequest` (400) | “entity_bounds_invalid” | Telegram's servers rejected the bounds of the entities (ENTITY_BOUNDS_INVALID): an entity is empty or does not fit the text as sent; recompute offset and length in UTF-16 units after the final edit of the text. |
| `InputMessageContentMustBeNonEmpty` | `BadRequest` (400) | “input message content must be non-empty” | An input_message_content is missing where one is required: give every inline query result or prepared message that needs it an InputTextMessageContent or another InputMessageContent. |
| `InvalidCustomEmojiIdentifierSpecified` | `CantParseEntities` (400) | “can't parse entities: invalid custom emoji identifier specified” or “invalid custom emoji identifier specified” | The custom emoji id is not a number Telegram knows: take custom_emoji_id from a received message entity or a sticker of a custom emoji set, as a string of digits. |
| `InvalidMediaTimestampSpecified` | `BadRequest` (400) | “invalid media timestamp specified” | A media timestamp entity (a link to a moment of the replied video or audio) has a negative time: send back the entities of a received message unchanged, and build new ones only of the MessageEntity types the Bot API documents. |
| `InvalidMessageContentSelfDestructTimeSpecified` | `BadRequest` (400) | “invalid message content self-destruct time specified” | The self-destruct timer of the media is outside what Telegram accepts (view once, or a few seconds up to a minute, in private chats): send the media without a timer. |
| `InvalidMessageRepeatPeriodSpecified` | `BadRequest` (400) | “invalid message repeat period specified” | The repeat period of a scheduled message is not one Telegram offers; bots cannot schedule at all, so send each repetition from a periodic job of your own. |
| `InvalidPriceForPaidMessageSpecified` | `BadRequest` (400) | “invalid price for paid message specified” | The number of Stars paid to send a message is negative or above Telegram's limit: bots pay for broadcasts only through allow_paid_broadcast, never with a price of their own. |
| `InvalidPriceForPaidMessagesSpecified` | `BadRequest` (400) | “invalid price for paid messages specified” | The Stars paid for several messages sent at once (an album, many forwards) do not make a valid total for that count: send fewer messages per call. |
| `InvalidSendDateSpecified` | `BadRequest` (400) | “invalid send date specified” | The date of a delayed send is not a valid Unix time: pass whole seconds since the epoch; ordinary messages of a bot cannot be delayed, only a suggested post's send_date can be set. |
| `InvalidTgEmojiOrTgTimeUrlSpecified` | `CantParseEntities` (400) | “can't parse entities: invalid tg://emoji or tg://time url specified” or “invalid tg://emoji or tg://time url specified” | A tg://emoji or tg://time link is malformed: after "!", [text] and "(", write tg://emoji?id= and the custom_emoji_id, or tg://time?unix= and a Unix time (with &amp;format= and a format if needed), as valid numbers. |
| `IsReservedAndMustBeEscapedWithPreceding` | `CantParseEntities` (400) | “can't parse entities: …is reserved and must be escaped with the preceding '\\” or “is reserved and must be escaped with the preceding '\\” | In MarkdownV2 the characters _\*[]\()~\`&gt;#+-=\|{}.! must be escaped with "\\" when they are plain text: escape them (a helper over the text), or use parse_mode="HTML". |
| `LinkPreviewUrlMustBeEncodedInUtf8` | `BadRequest` (400) | “link preview url must be encoded in utf-8” | link_preview_options.url is not valid UTF-8: pass it as a properly decoded str, or leave url out to preview the first link found in the text. |
| `MessageWasNotSent` | `BadRequest` (400) | “message was not sent” | Telegram answered the send without the new message, so it did not go out: retry once; if it repeats, the content is filtered in that chat (its rules, slow mode, the bot's rights). |
| `MessageTooLong` | `BadRequest` (400) | “message_too_long” | Telegram's servers found the text too long (MESSAGE_TOO_LONG) in a request not checked before sending, such as an album's caption: shorten it, or send the rest as a separate message. |
| `MessageEntityPreCodeLanguageMustBeEncodedInUtf8` | `BadRequest` (400) | “messageentityprecode.language must be encoded in utf-8” | The language of a "pre" entity is not valid UTF-8 (a lone surrogate, or bytes decoded with errors="surrogateescape"): pass a clean str such as "python". |
| `MessageEntityTextUrlUrlMustBeEncodedInUtf8` | `BadRequest` (400) | “messageentitytexturl.url must be encoded in utf-8” | The url of a "text_link" entity is not valid UTF-8: decode it properly before sending, and percent-encode the characters a URL should not carry raw. |
| `MessagesCanBeScheduledTillOnlineOnlyInPrivateChats` | `BadRequest` (400) | “messages can be scheduled till online only in private chats” | "Send when online" waits for one user, so it exists in private chats only: send to groups and channels immediately. |
| `ParseModeMustBeNonEmpty` | `BadRequest` (400) | “parse mode must be non-empty” | The text reached Telegram's parser without a parse mode: pass parse_mode="HTML", "MarkdownV2" or "Markdown", or leave it out and give the formatting as entities instead. |
| `QuoteTextInvalid` | `BadRequest` (400) | “quote_text_invalid” | reply_parameters.quote is not part of the message replied to: copy it exactly from that message's text (as shown, after entity parsing), with quote_position as its UTF-16 offset. |
| `ReceiveEntityWithIncorrectLength` | `BadRequest` (400) | “receive an entity with incorrect length” | An entity of entities= has a negative length, or one over 1000000: give each entity its length in UTF-16 code units, within the text. |
| `ReceiveEntityWithIncorrectOffset` | `BadRequest` (400) | “receive an entity with incorrect offset” | An entity of entities= has a negative offset, or one over 1000000: offsets count UTF-16 code units from the start of the text, the first character being 0. |
| `RepeatedScheduledMessagesArentSupported` | `BadRequest` (400) | “repeated scheduled messages aren't supported” | Repeating scheduled messages are not supported for this chat or sender: send every occurrence yourself from a periodic job. |
| `ReplyMarkupIsTooLong` | `BadRequest` (400) | “reply markup is too long” | The keyboard exceeds the size Telegram accepts for reply_markup: use fewer buttons and shorter texts and callback_data, or show it in pages with pagination(). |
| `ReplyMarkupInvalid` | `BadRequest` (400) | “reply_markup_invalid” | Telegram's servers rejected reply_markup (REPLY_MARKUP_INVALID): an empty keyboard or row, or a button this chat or method cannot have (request_contact in a group, a reply keyboard on an inline message); check every button. |
| `ReplyToMonoforumPeerInvalid` | `BadRequest` (400) | “reply_to_monoforum_peer_invalid” | The replied message belongs to another topic of the channel's direct messages chat: reply only to messages of the same direct_messages_topic_id, or leave reply_parameters out. |
| `ScheduleTooMuch` | `BadRequest` (400) | “schedule_too_much” | The chat already holds as many scheduled messages as Telegram allows (SCHEDULE_TOO_MUCH): let some go out or delete them before scheduling more. |
| `SendDateIsTooFarInFuture` | `BadRequest` (400) | “send date is too far in the future” | The send date lies further ahead than Telegram keeps scheduled messages: choose a nearer date, or hold the message in your own queue until closer to the time. |
| `SendAsPeerInvalid` | `BadRequest` (400) | “send_as_peer_invalid” | The identity the message is sent as (SEND_AS_PEER_INVALID) may not post in this chat: a bot posts as itself, or as the channel in a channel, so drop any other sender. |
| `TagSpanMustHaveClassTgSpoilerAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: tag "span" must have class "tg-spoiler" at byte offset” or “tag "span" must have class "tg-spoiler" at byte offset” | HTML &lt;span&gt; is accepted only as a spoiler: write &lt;span class="tg-spoiler"&gt;...&lt;/span&gt; or &lt;tg-spoiler&gt;...&lt;/tg-spoiler&gt;, and escape any other "&lt;". |
| `TextContainsInvalidUnicodeCharactersAfterDecoding` | `CantParseEntities` (400) | “can't parse entities: text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units” or “text contains invalid unicode characters after decoding html entities, check for unmatched surrogate code units” | An HTML entity such as &amp;#xD83D; decodes to half a surrogate pair: write the character itself, or one numeric entity for its full code point (&amp;#x1F600;). |
| `TextMustBeEncodedInUtf8` | `BadRequest` (400) | “text must be encoded in utf-8” | The text given with parse_mode is not valid UTF-8: it holds a lone surrogate or undecodable bytes (e.g. from decoding with errors="surrogateescape" or "surrogatepass"); pass a clean str. |
| `TextMustBeNonEmpty` | `BadRequest` (400) | “text must be non-empty” | Nothing visible is left of the text once Telegram strips the whitespace and invisible characters around it: put at least one visible character into it, or leave the optional text out. |
| `EntityMustContainTgEmojiOrTgTimeUrl` | `CantParseEntities` (400) | “can't parse entities: the entity must contain a tg://emoji or tg://time url” or “the entity must contain a tg://emoji or tg://time url” | An entity written as "!", [text] and then (url) must link to tg://emoji?id=... (a custom emoji) or tg://time?unix=... (a date): write any other link without the leading "!". |
| `UnallowedMessageContentSpecified` | `BadRequest` (400) | “unallowed message content specified” | This kind of content is not allowed where it is going (an inline or business message, an album, paid media, an edit that changes the kind of message): send it with the method made for that content. |
| `UnclosedEndTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unclosed end tag at byte offset” or “unclosed end tag at byte offset” | A closing HTML tag is cut off before its "&gt;": finish it (&lt;/b&gt;), or escape "&lt;" as &amp;lt; where it is plain text. |
| `UnclosedStartTag` | `CantParseEntities` (400) | “can't parse entities: unclosed start tag” or “unclosed start tag” | An HTML start tag with attributes is cut off before its "&gt;" (a missing quote or bracket): finish it, e.g. &lt;a href="https://example.com"&gt;. |
| `UnclosedStartTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unclosed start tag at byte offset” or “unclosed start tag at byte offset” | An opening HTML tag is cut off before its "&gt;": finish it, or escape "&lt;" as &amp;lt; (and "&gt;" as &amp;gt;) where the text means them literally. |
| `UnexpectedEndOfNameTokenAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unexpected end of name token at byte offset” or “unexpected end of name token at byte offset” | An HTML attribute name or value is cut off at the end of the text: complete the tag and quote its attribute values. |
| `UnexpectedEndTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unexpected end tag at byte offset” or “unexpected end tag at byte offset” | A closing HTML tag has no matching opening tag: remove it, or add the opening tag before it. |
| `UnmatchedEndTagAtByteOffset` | `CantParseEntities` (400) | “can't parse entities: unmatched end tag at byte offset” or “unmatched end tag at byte offset” | HTML tags are closed in the wrong order: close the most recently opened tag first (&lt;b&gt;&lt;i&gt;x&lt;/i&gt;&lt;/b&gt;, not &lt;b&gt;&lt;i&gt;x&lt;/b&gt;&lt;/i&gt;). |
| `UnsupportedStartTag` | `CantParseEntities` (400) | “can't parse entities: unsupported start tag” or “unsupported start tag” | The HTML tag is not one Telegram supports: use only b, strong, i, em, u, ins, s, strike, del, span class="tg-spoiler", tg-spoiler, a, tg-emoji, tg-time, code, pre and blockquote, and escape other "&lt;" as &amp;lt;. |

Tell the failures of a call apart by class: `TelegramError`, Telegram refused and nothing was done; `NetworkError` /
`TimedOut` (`TransportError`), no answer arrived and the call may have been done; `BadResponse` (`TransportError`),
something other than the Bot API answered; `UndecodableResult`, the call was done but its result does not decode (a
Bot API addition newer than this release): never repeat it, `error.raw` holds the result as plain JSON, as
`bot.call(...)` returns it.
