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

### `BadRequest` { #BadRequest }

Error (tgforge.errors).

```python
class BadRequest(TelegramError)
```

`error_code` 400: Telegram rejected the request (a parameter, a missing right, a deleted message, …).

Hint: Check the parameters and the bot's rights against the docs of the method.

What to do: Check the parameters and the bot's rights against the docs of the method.

### `BotBlocked` { #BotBlocked }

Error (tgforge.errors).

```python
class BotBlocked(Forbidden)
```

`error_code` 403 with a description containing “bot was blocked by the user”.

Hint: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

What to do: The user blocked the bot: stop sending to them (mark them inactive) until they unblock it, which a my_chat_member update reports.

### `BotKicked` { #BotKicked }

Error (tgforge.errors).

```python
class BotKicked(Forbidden)
```

`error_code` 403 with a description containing “bot was kicked from”.

Hint: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

What to do: The bot was removed from this chat: stop sending there until it is added back, which a my_chat_member update reports.

### `BotNotMember` { #BotNotMember }

Error (tgforge.errors).

```python
class BotNotMember(Forbidden)
```

`error_code` 403 with a description containing “bot is not a member of”.

Hint: Add the bot to the chat first (as an administrator to post in a channel), then retry.

What to do: Add the bot to the chat first (as an administrator to post in a channel), then retry.

### `ButtonDataInvalid` { #ButtonDataInvalid }

Error (tgforge.errors).

```python
class ButtonDataInvalid(BadRequest)
```

`error_code` 400 with a description containing “button_data_invalid”.

Hint: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

What to do: callback_data must be 1-64 bytes in UTF-8: shorten it, or keep the payload elsewhere and put only a key into the button.

### `ButtonUrlInvalid` { #ButtonUrlInvalid }

Error (tgforge.errors).

```python
class ButtonUrlInvalid(BadRequest)
```

`error_code` 400 with a description containing “button_url_invalid” or “inline keyboard button url”.

Hint: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

What to do: An inline button's url is not a valid link: use an absolute http://, https:// or tg:// URL without spaces.

### `CantInitiateConversation` { #CantInitiateConversation }

Error (tgforge.errors).

```python
class CantInitiateConversation(Forbidden)
```

`error_code` 403 with a description containing “bot can't initiate conversation with a user”.

Hint: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

What to do: Bots cannot write first: the user must open the bot and press Start (send /start) before the bot can message them.

### `CantParseEntities` { #CantParseEntities }

Error (tgforge.errors).

```python
class CantParseEntities(BadRequest)
```

`error_code` 400 with a description containing “can't parse entities”.

Hint: The text is not valid for parse_mode: escape &lt;, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

What to do: The text is not valid for parse_mode: escape &lt;, > and & in HTML (special characters in MarkdownV2) and close every tag; the description names the byte offset.

### `CantSendToBots` { #CantSendToBots }

Error (tgforge.errors).

```python
class CantSendToBots(Forbidden)
```

`error_code` 403 with a description containing “bot can't send messages to”.

Hint: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

What to do: Bots cannot message other bots: skip chat ids of bots (User.is_bot) when sending.

### `CaptionIsTooLong` { #CaptionIsTooLong }

Error (tgforge.errors).

```python
class CaptionIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “message caption is too long”.

Hint: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

What to do: A caption is limited to 1024 characters after entity parsing: shorten it, or send the rest as a separate text message.

### `ChatAdminRequired` { #ChatAdminRequired }

Error (tgforge.errors).

```python
class ChatAdminRequired(BadRequest)
```

`error_code` 400 with a description containing “chat_admin_required”.

Hint: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

What to do: This call needs the bot to be an administrator of the chat: promote it with the right the method's docs name.

### `ChatMigrated` { #ChatMigrated }

Error (tgforge.errors).

```python
class ChatMigrated(BadRequest)
```

`error_code` 400 with a description containing “group chat was upgraded to a supergroup chat”.

Hint: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

What to do: The group became a supergroup: use error.migrate_to_chat_id as the new chat_id and store it instead of the old one.

### `ChatNotFound` { #ChatNotFound }

Error (tgforge.errors).

```python
class ChatNotFound(BadRequest)
```

`error_code` 400 with a description containing “chat not found”.

Hint: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

What to do: The chat_id is wrong, or the bot is not in that chat (never added or removed); a user must start the bot before it can write to them.

### `Conflict` { #Conflict }

Error (tgforge.errors).

```python
class Conflict(TelegramError)
```

`error_code` 409: another way of receiving updates is active for this bot.

Hint: Run one bot instance, and use either long polling or a webhook, not both.

What to do: Run one bot instance, and use either long polling or a webhook, not both.

### `FailedToGetUrlContent` { #FailedToGetUrlContent }

Error (tgforge.errors).

```python
class FailedToGetUrlContent(BadRequest)
```

`error_code` 400 with a description containing “failed to get http url content”.

Hint: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

What to do: Telegram could not download the URL passed as a file: make it publicly reachable over HTTP(S), or upload the file itself with InputFile.

### `FileIsTooBig` { #FileIsTooBig }

Error (tgforge.errors).

```python
class FileIsTooBig(BadRequest)
```

`error_code` 400 with a description containing “file is too big”.

Hint: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

What to do: getFile serves files up to 20 MB, so the bot cannot download this one from Telegram's servers: a local Bot API server (base_url=) has no such limit.

### `Forbidden` { #Forbidden }

Error (tgforge.errors).

```python
class Forbidden(TelegramError)
```

`error_code` 403: the bot may not act in this chat or towards this user.

Hint: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

What to do: The bot was blocked, removed or never allowed here: stop sending to this chat until that changes.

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

Hint: The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead.

What to do: The message has protected content or is a service message, so it cannot be forwarded or copied: send its content as a new message instead.

### `MessageIdInvalid` { #MessageIdInvalid }

Error (tgforge.errors).

```python
class MessageIdInvalid(BadRequest)
```

`error_code` 400 with a description containing “message_id_invalid”.

Hint: The message_id is not a message of this chat: take message ids from updates of that same chat.

What to do: The message_id is not a message of this chat: take message ids from updates of that same chat.

### `MessageIsTooLong` { #MessageIsTooLong }

Error (tgforge.errors).

```python
class MessageIsTooLong(BadRequest)
```

`error_code` 400 with a description containing “message is too long”.

Hint: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send\_&lt;media> with a caption, reply_to, answer_to), which sends several messages.

What to do: Message text is limited to 4096 characters (captions to 1024) after entity parsing: send it with split=True (send_message, send\_&lt;media> with a caption, reply_to, answer_to), which sends several messages.

### `MessageNotModified` { #MessageNotModified }

Error (tgforge.errors).

```python
class MessageNotModified(BadRequest)
```

`error_code` 400 with a description containing “message is not modified”.

Hint: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

What to do: The new text, entities and reply markup equal the current ones: skip the edit when nothing changed, or ignore this error.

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

### `MessageToDeleteNotFound` { #MessageToDeleteNotFound }

Error (tgforge.errors).

```python
class MessageToDeleteNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to delete not found”.

Hint: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

What to do: The message is already deleted or the chat_id / message_id pair is wrong; usually safe to ignore when cleaning up.

### `MessageToEditNotFound` { #MessageToEditNotFound }

Error (tgforge.errors).

```python
class MessageToEditNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to edit not found”.

Hint: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

What to do: The message was deleted or the chat_id / message_id pair is wrong: send a new message instead of editing.

### `MethodForSupergroupsOnly` { #MethodForSupergroupsOnly }

Error (tgforge.errors).

```python
class MethodForSupergroupsOnly(BadRequest)
```

`error_code` 400 with a description containing “method is available only in supergroups”.

Hint: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

What to do: This method works in supergroups only, not in basic groups: upgrade the group to a supergroup and use its new chat id.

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

### `NotEnoughRights` { #NotEnoughRights }

Error (tgforge.errors).

```python
class NotEnoughRights(BadRequest)
```

`error_code` 400 with a description containing “not enough rights”.

Hint: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

What to do: The bot lacks a right this call needs: make it an administrator with that right, or relax the chat's member permissions.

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

### `PeerIdInvalid` { #PeerIdInvalid }

Error (tgforge.errors).

```python
class PeerIdInvalid(BadRequest)
```

`error_code` 400 with a description containing “peer_id_invalid”.

Hint: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

What to do: The chat_id is not a chat the bot can reach: take it from an update the bot received; a user must start the bot first, and the bot must be a member of a group or channel.

### `QueryIsTooOld` { #QueryIsTooOld }

Error (tgforge.errors).

```python
class QueryIsTooOld(BadRequest)
```

`error_code` 400 with a description containing “query is too old”.

Hint: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

What to do: The callback or inline query was answered too late or more than once: answer it right away, before any slow work, and only once.

### `ReplyMessageNotFound` { #ReplyMessageNotFound }

Error (tgforge.errors).

```python
class ReplyMessageNotFound(BadRequest)
```

`error_code` 400 with a description containing “message to be replied not found”.

Hint: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

What to do: The message to reply to was deleted or is in another chat: check reply_parameters, or set allow_sending_without_reply=True to send anyway.

### `ServerError` { #ServerError }

Error (tgforge.errors).

```python
class ServerError(TelegramError)
```

`error_code` 500–599: a failure on Telegram's side.

Hint: Retry later with a backoff; the request itself may be fine.

What to do: Retry later with a backoff; the request itself may be fine.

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

### `TooManyRequests` { #TooManyRequests }

Error (tgforge.errors).

```python
class TooManyRequests(TelegramError)
```

`error_code` 429: flood control; `retry_after` says how many seconds to wait.

Hint: Wait retry_after seconds before repeating the request and send less often to this chat.

What to do: Wait retry_after seconds before repeating the request and send less often to this chat.

### `Unauthorized` { #Unauthorized }

Error (tgforge.errors).

```python
class Unauthorized(TelegramError)
```

`error_code` 401: the bot token is not accepted.

Hint: The token is wrong or was revoked: copy the current token from @BotFather.

What to do: The token is wrong or was revoked: copy the current token from @BotFather.

### `UserDeactivated` { #UserDeactivated }

Error (tgforge.errors).

```python
class UserDeactivated(Forbidden)
```

`error_code` 403 with a description containing “user is deactivated”.

Hint: The user's account was deleted: remove them from your recipients.

What to do: The user's account was deleted: remove them from your recipients.

### `UserIsAdministrator` { #UserIsAdministrator }

Error (tgforge.errors).

```python
class UserIsAdministrator(BadRequest)
```

`error_code` 400 with a description containing “user is an administrator of the chat”.

Hint: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

What to do: Administrators cannot be restricted or banned: demote the user first (a bot can demote only administrators it promoted).

### `UserNotFound` { #UserNotFound }

Error (tgforge.errors).

```python
class UserNotFound(BadRequest)
```

`error_code` 400 with a description containing “user not found”.

Hint: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

What to do: The user_id is wrong or unknown to the bot: take ids from updates the bot received, not from other bots or clients.

### `WebhookActive` { #WebhookActive }

Error (tgforge.errors).

```python
class WebhookActive(Conflict)
```

`error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

Hint: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

### `WrongFileIdentifier` { #WrongFileIdentifier }

Error (tgforge.errors).

```python
class WrongFileIdentifier(BadRequest)
```

`error_code` 400 with a description containing “wrong file identifier/http url specified”.

Hint: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

### `error_class` { #error_class }

Function (tgforge.errors).

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive), else the class for the code ([`ServerError`](#ServerError) for 500–599), else [`TelegramError`](#TelegramError).

### `error_for` { #error_for }

Function (tgforge.errors).

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```

The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

`parameters` is the answer's [`ResponseParameters`](types.md#ResponseParameters), if any: it fills `retry_after` and `migrate_to_chat_id`. The class is chosen by [`error_class`](#error_class).
