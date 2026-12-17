## Errors

An error answer from Telegram raises a subclass of `TelegramError` (`tgforge.errors`) for its code (`BadRequest`,
`Forbidden`, …). Every error text found in the Bot API server's sources has a named class, a subclass of that one,
whose message ends with what to do (any other text raises the class for its code): the table below lists the ones bots
meet most, the errors reference all of them. Catch the class, never match the message text. An exception in a handler goes to `@bot.on_error` (`(error, update)` or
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
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | forward_message can't forward the message: it has protected content (has_protected_content of the chat or the message; the chat-wide case says so in the text), is a service message or self-destructing media, or is content the bot may not send to chat_id (photos, polls, ... without that right there). forward_messages and copy_messages answer "Messages can't be forwarded" when none of the messages can be sent. A bot may still copy protected content with copy_message (MessageCantBeCopied lists what can't be copied); otherwise send the content anew with the matching send_\* method where one exists, or give the bot that right in chat_id. |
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

The other 945 named errors, from Telegram's error catalogue, are in the [errors
reference](https://tgforge.riadov.app/reference/errors/), each with what to do.

Tell the failures of a call apart by class: `TelegramError`, Telegram refused and nothing was done; `NetworkError` /
`TimedOut` (`TransportError`), no answer arrived and the call may have been done; `BadResponse` (`TransportError`),
something other than the Bot API answered; `UndecodableResult`, the call was done but its result does not decode (a
Bot API addition newer than this release): never repeat it, `error.raw` holds the result as plain JSON, as
`bot.call(...)` returns it.
