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

## `BadRequest`

Error (tgforge.errors). `error_code` 400: Telegram rejected the request (a parameter, a missing right, a deleted message, …).

What to do: Check the parameters and the bot's rights against the docs of the method.

```python
class BadRequest(TelegramError)
```

## `BotBlocked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was blocked by the user”.

What to do: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

```python
class BotBlocked(Forbidden)
```

## `BotKicked`

Error (tgforge.errors). `error_code` 403 with a description containing “bot was kicked from”.

What to do: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

```python
class BotKicked(Forbidden)
```

## `BotNotMember`

Error (tgforge.errors). `error_code` 403 with a description containing “bot is not a member of”.

What to do: Add the bot to the chat first (as an administrator to post in a channel), then retry.

```python
class BotNotMember(Forbidden)
```

## `ButtonDataInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_data_invalid”.

What to do: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

```python
class ButtonDataInvalid(BadRequest)
```

## `ButtonUrlInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “button_url_invalid” or “inline keyboard button url”.

What to do: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

```python
class ButtonUrlInvalid(BadRequest)
```

## `CantInitiateConversation`

Error (tgforge.errors). `error_code` 403 with a description containing “bot can't initiate conversation with a user”.

What to do: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

```python
class CantInitiateConversation(Forbidden)
```

## `CantParseEntities`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse entities”.

What to do: The text is not valid for parse_mode: escape <, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

```python
class CantParseEntities(BadRequest)
```

## `CantSendToBots`

Error (tgforge.errors). `error_code` 403 with a description containing “bot can't send messages to”.

What to do: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

```python
class CantSendToBots(Forbidden)
```

## `CaptionIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message caption is too long”.

What to do: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

```python
class CaptionIsTooLong(BadRequest)
```

## `ChatAdminRequired`

Error (tgforge.errors). `error_code` 400 with a description containing “chat_admin_required”.

What to do: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

```python
class ChatAdminRequired(BadRequest)
```

## `ChatMigrated`

Error (tgforge.errors). `error_code` 400 with a description containing “group chat was upgraded to a supergroup chat”.

What to do: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

```python
class ChatMigrated(BadRequest)
```

## `ChatNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “chat not found”.

What to do: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

```python
class ChatNotFound(BadRequest)
```

## `Conflict`

Error (tgforge.errors). `error_code` 409: another way of receiving updates is active for this bot.

What to do: Run one bot instance, and use either long polling or a webhook, not both.

```python
class Conflict(TelegramError)
```

## `FailedToGetUrlContent`

Error (tgforge.errors). `error_code` 400 with a description containing “failed to get http url content”.

What to do: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

```python
class FailedToGetUrlContent(BadRequest)
```

## `FileIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “file is too big”.

What to do: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

```python
class FileIsTooBig(BadRequest)
```

## `Forbidden`

Error (tgforge.errors). `error_code` 403: the bot may not act in this chat or towards this user.

What to do: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

```python
class Forbidden(TelegramError)
```

## `MessageCantBeDeleted`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be deleted”.

What to do: The message is too old to delete (48 hours for most messages) or the bot lacks the can_delete_messages administrator right in this chat; see deleteMessage.

```python
class MessageCantBeDeleted(BadRequest)
```

## `MessageCantBeEdited`

Error (tgforge.errors). `error_code` 400 with a description containing “message can't be edited”.

What to do: Bots can edit only their own messages (and inline messages sent via them), within the limits of editMessage*: send a new message instead.

```python
class MessageCantBeEdited(BadRequest)
```

## `MessageCantBeForwarded`

Error (tgforge.errors). `error_code` 400 with a description containing “can't be forwarded”.

What to do: The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead.

```python
class MessageCantBeForwarded(BadRequest)
```

## `MessageIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “message_id_invalid”.

What to do: The message_id is not a message of this chat: take message ids from updates of that same chat.

```python
class MessageIdInvalid(BadRequest)
```

## `MessageIsTooLong`

Error (tgforge.errors). `error_code` 400 with a description containing “message is too long”.

What to do: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send_<media> with a caption, reply_to, answer_to), which sends several messages.

```python
class MessageIsTooLong(BadRequest)
```

## `MessageNotModified`

Error (tgforge.errors). `error_code` 400 with a description containing “message is not modified”.

What to do: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

```python
class MessageNotModified(BadRequest)
```

## `MessageTextIsEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “message text is empty”.

What to do: Pass non-empty text: after parse_mode is applied, the text must still contain at least one visible character.

```python
class MessageTextIsEmpty(BadRequest)
```

## `MessageThreadNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message thread not found”.

What to do: message_thread_id names no topic of this chat (deleted, or from another chat): take it from a message in the topic, or leave it out to send to the General topic.

```python
class MessageThreadNotFound(BadRequest)
```

## `MessageToDeleteNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to delete not found”.

What to do: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

```python
class MessageToDeleteNotFound(BadRequest)
```

## `MessageToEditNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to edit not found”.

What to do: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

```python
class MessageToEditNotFound(BadRequest)
```

## `MethodForSupergroupsOnly`

Error (tgforge.errors). `error_code` 400 with a description containing “method is available only in supergroups”.

What to do: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

```python
class MethodForSupergroupsOnly(BadRequest)
```

## `NoTextToEdit`

Error (tgforge.errors). `error_code` 400 with a description containing “there is no text in the message to edit”.

What to do: The message has no text (a photo, a document, ...): edit its caption with edit_message_caption, or its media with edit_message_media.

```python
class NoTextToEdit(BadRequest)
```

## `NoWriteAccess`

Error (tgforge.errors). `error_code` 400 with a description containing “have no write access to the chat”.

What to do: The bot may not write in this chat (it is restricted, or only administrators may post): make it an administrator or lift the restriction.

```python
class NoWriteAccess(BadRequest)
```

## `NotEnoughRights`

Error (tgforge.errors). `error_code` 400 with a description containing “not enough rights”.

What to do: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

```python
class NotEnoughRights(BadRequest)
```

## `NotEnoughRightsToSend`

Error (tgforge.errors). `error_code` 400 with a description containing “not enough rights to send”.

What to do: The chat's permissions forbid the bot this kind of message (text, photos, ...): ask an administrator to allow it, or make the bot an administrator.

```python
class NotEnoughRightsToSend(BadRequest)
```

## `NotFound`

Error (tgforge.errors). `error_code` 404: the method or the token in the request URL does not exist.

What to do: Check the method name and the token; a local Bot API server needs the right base_url.

```python
class NotFound(TelegramError)
```

## `PeerIdInvalid`

Error (tgforge.errors). `error_code` 400 with a description containing “peer_id_invalid”.

What to do: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

```python
class PeerIdInvalid(BadRequest)
```

## `QueryIsTooOld`

Error (tgforge.errors). `error_code` 400 with a description containing “query is too old”.

What to do: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

```python
class QueryIsTooOld(BadRequest)
```

## `ReplyMessageNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “message to be replied not found”.

What to do: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

```python
class ReplyMessageNotFound(BadRequest)
```

## `ServerError`

Error (tgforge.errors). `error_code` 500–599: a failure on Telegram's side.

What to do: Retry later with a backoff; the request itself may be fine.

```python
class ServerError(TelegramError)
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

## `TooManyRequests`

Error (tgforge.errors). `error_code` 429: flood control; `retry_after` says how many seconds to wait.

What to do: Wait retry_after seconds before repeating the request and send less often to this chat.

```python
class TooManyRequests(TelegramError)
```

## `Unauthorized`

Error (tgforge.errors). `error_code` 401: the bot token is not accepted.

What to do: The token is wrong or was revoked: copy the current token from @BotFather.

```python
class Unauthorized(TelegramError)
```

## `UserDeactivated`

Error (tgforge.errors). `error_code` 403 with a description containing “user is deactivated”.

What to do: The user's account was deleted: remove them from your recipients.

```python
class UserDeactivated(Forbidden)
```

## `UserIsAdministrator`

Error (tgforge.errors). `error_code` 400 with a description containing “user is an administrator of the chat”.

What to do: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

```python
class UserIsAdministrator(BadRequest)
```

## `UserNotFound`

Error (tgforge.errors). `error_code` 400 with a description containing “user not found”.

What to do: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

```python
class UserNotFound(BadRequest)
```

## `WebhookActive`

Error (tgforge.errors). `error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

```python
class WebhookActive(Conflict)
```

## `WrongFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file identifier/http url specified”.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

```python
class WrongFileIdentifier(BadRequest)
```

## `error_class`

Function (tgforge.errors). The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive), else the class for the code (`ServerError` for 500–599), else `TelegramError`.

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

## `error_for`

Function (tgforge.errors). The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```
