# Errors (12)

## `WrongMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong message identifier”: Telegram sends “Bad Request: wrong message identifier” (the error catalogue).

What to do: tdlib got a message identifier that is not one of a message on Telegram's servers; the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongMessageIdentifier(BadRequest)
```

## `WrongMessageIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong message identifier specified”: Telegram sends “Bad Request: wrong message identifier specified” (the error catalogue).

What to do: tdlib got a message identifier that is not one of a message on Telegram's servers (of a business message, or of get_game_high_scores); the Bot API server turns every message_id into such an identifier, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongMessageIdentifierSpecified(BadRequest)
```

## `WrongParameterActionInRequest`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong parameter action in request”: Telegram sends “Bad Request: wrong parameter action in request” (the error catalogue).

What to do: action of send_chat_action is none of typing, upload_photo, record_video, upload_video, record_voice, upload_voice, upload_document, choose_sticker, find_location, record_video_note and upload_video_note (the Bot API server ignores their case, but not surrounding spaces; an empty action fails too): pass one of them, such as action="typing".

```python
class WrongParameterActionInRequest(BadRequest)
```

## `WrongPhoneNumberSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong phone number specified”: Telegram sends “Bad Request: wrong phone number specified” (the error catalogue).

What to do: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

```python
class WrongPhoneNumberSpecified(BadRequest)
```

## `WrongPointSpecifiedInMaskPosition`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse mask position: …wrong point specified in maskposition”, the text of `CantParseMaskPosition` around “Bad Request: wrong point specified in MaskPosition” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The point of mask_position of set_sticker_mask_position (or of the legacy png_sticker form of the sticker methods, bot.call() only) is none of "forehead", "eyes", "mouth" and "chin" (the Bot API server ignores their case and surrounding spaces): pass a MaskPosition with one of them. The mask_position of an InputSticker gets the same text inside "Can't parse sticker: …" or "Can't parse InputSticker: …", which raise CantParseSticker and CantParseInputSticker.

```python
class WrongPointSpecifiedInMaskPosition(CantParseMaskPosition)
```

## `WrongPollDataSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll data specified”: Telegram sends “Bad Request: wrong poll data specified” (the error catalogue).

What to do: Telegram's servers rejected the poll as sent without naming the part at fault: compare the question, the options, the quiz fields and any media with the limits documented for send_poll.

```python
class WrongPollDataSpecified(BadRequest)
```

## `WrongPollMessageSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong poll message specified”: Telegram sends “Bad Request: wrong poll message specified” (the error catalogue).

What to do: Telegram cannot stop a poll in this message: stop_poll takes only a poll message already sent, by the message_id send_poll returned, in the same chat.

```python
class WrongPollMessageSpecified(BadRequest)
```

## `WrongRemoteFileIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: ”: Telegram sends “Bad Request: wrong remote file identifier specified: …” (the error catalogue).

What to do: A str given as a file is neither an HTTP URL nor a file_id: it is not valid base64url (the text after the colon says what is wrong): pass the file_id exactly as received, or wrap a local file in InputFile(path).

```python
class WrongRemoteFileIdentifierSpecified(BadRequest)
```

## `WrongRemoteFileIdentifierSpecifiedCantUnserializeIt`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it”, the text of `WrongRemoteFileIdentifierSpecified` around “Bad Request: wrong remote file identifier specified: can't unserialize it”, or that text alone (the error catalogue).

What to do: The str given as a file decodes as base64url but holds no file tdlib can read: pass the file_id field exactly as received (not the file_unique_id, not cut or changed), or upload the file with InputFile.

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeIt(WrongRemoteFileIdentifierSpecified)
```

## `WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified: can't unserialize it.

What to do: The str given as a file decodes as base64url but does not end in the version mark of a file_id, so it is none: pass the file_id field (not the file_unique_id) exactly as received, or upload the file with InputFile.

```python
class WrongRemoteFileIdentifierSpecifiedCantUnserializeItWrong(WrongRemoteFileIdentifierSpecified)
```

## `WrongScheduledMessageIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong scheduled message identifier”: Telegram sends “Bad Request: wrong scheduled message identifier” (the error catalogue).

What to do: tdlib got a scheduled message's id that is not one on Telegram's servers; the Bot API server turns every message_id into an ordinary message's id, never a scheduled one's, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongScheduledMessageIdentifier(BadRequest)
```

## `WrongSenderUser`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sender user”: Telegram sends “Bad Request: wrong sender user” (the error catalogue).

What to do: tdlib refused the sender user given for a local message; no Bot API method adds local messages, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongSenderUser(BadRequest)
```

## `WrongSourceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: …wrong source specified”, the text of `CantParsePassportElementError` around “Bad Request: wrong source specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The source of a PassportElementError (errors of set_passport_data_errors) is none of "data", "front_side", "reverse_side", "selfie", "file", "files", "translation_file", "translation_files" and "unspecified". The PassportElementError classes send their source themselves, so a hand-built dict was sent (bot.call()): pass one of them.

```python
class WrongSourceSpecified(CantParsePassportElementError)
```

## `WrongStickerFileIdSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sticker_file_id specified”: Telegram sends “Bad Request: wrong sticker_file_id specified” (the error catalogue).

What to do: The sticker_file_id of an InlineQueryResultCachedSticker contains a dot, so it was taken for a URL, and stickers can't be sent by URL in inline mode: pass the file_id of a sticker (Sticker.file_id).

```python
class WrongStickerFileIdSpecified(BadRequest)
```

## `WrongStickerFileSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sticker file specified”: Telegram sends “Bad Request: wrong sticker file specified” (the error catalogue).

What to do: The sticker of set_sticker_position_in_set, delete_sticker_from_set, set_sticker_emoji_list, set_sticker_keywords or set_sticker_mask_position (or the old_sticker of replace_sticker_in_set) is not the file_id of a document stored on Telegram's servers (an HTTP URL, for one): pass the Sticker.file_id of a sticker of the set, as get_sticker_set returns it.

```python
class WrongStickerFileSpecified(BadRequest)
```

## `WrongStickerPositionSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong sticker position specified”: Telegram sends “Bad Request: wrong sticker position specified” (the error catalogue).

What to do: set_sticker_position_in_set got a negative position: pass the new zero-based position of the sticker in the set, 0 or more.

```python
class WrongStickerPositionSpecified(BadRequest)
```

## `WrongStoryFileSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong story file specified”: Telegram sends “Bad Request: wrong story file specified” (the error catalogue).

What to do: Telegram's servers refused the story of a story message the bot forwarded or copied (forward_message, forward_messages, copy_message, copy_messages) as empty or unusable (MEDIA_EMPTY): the story may have been deleted or be out of the bot's reach, so leave that message out.

```python
class WrongStoryFileSpecified(BadRequest)
```

## `WrongStoryIdentifierSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong story identifier specified”: Telegram sends “Bad Request: wrong story identifier specified” (the error catalogue).

What to do: tdlib got a story identifier of a story that is not sent yet; the Bot API server reads story_id within the ids of sent stories, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class WrongStoryIdentifierSpecified(BadRequest)
```

## `WrongTelegramPassportElementTypeSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “can't parse passportelementerror: …wrong telegram passport element type specified”, the text of `CantParsePassportElementError` around “Bad Request: wrong Telegram Passport element type specified” (directly or inside another text it wraps), or that text alone (the error catalogue).

What to do: The type of a PassportElementError (errors of set_passport_data_errors) is no Telegram Passport element type (personal_details, passport, driver_license, identity_card, internal_passport, address, utility_bill, bank_statement, rental_agreement, passport_registration, temporary_registration, phone_number or email; the Bot API server compares them case-sensitively): pass the type of the element with the error, such as EncryptedPassportElement.type.

```python
class WrongTelegramPassportElementTypeSpecified(CantParsePassportElementError)
```

## `WrongTransferPriceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong transfer price specified”: Telegram sends “Bad Request: wrong transfer price specified” (the error catalogue).

What to do: transfer_gift got a star_count other than the price Telegram asks for transferring this gift: pass the gift's OwnedGiftUnique.transfer_star_count exactly. From transfer_business_account_stars, Telegram priced the transfer differently from its star_count, which tdlib doesn't expect and no change of the request is known to fix.

```python
class WrongTransferPriceSpecified(BadRequest)
```

## `WrongTypeOfWebPageContent`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong type of the web page content”: Telegram sends “Bad Request: wrong type of the web page content” (the error catalogue).

What to do: Telegram's servers found no usable media at the HTTP URL passed as a file (WEBPAGE_MEDIA_EMPTY): check that the URL serves the file itself, in a format the method accepts for URLs, or download it and upload it with InputFile.

```python
class WrongTypeOfWebPageContent(BadRequest)
```

## `WrongUpgradePriceSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong upgrade price specified”: Telegram sends “Bad Request: wrong upgrade price specified” (the error catalogue).

What to do: upgrade_gift got a star_count below the price Telegram asks for upgrading this gift: pass the gift's upgrade_star_count, or 0 when the upgrade is prepaid (prepaid_upgrade_star_count above 0).

```python
class WrongUpgradePriceSpecified(BadRequest)
```

## `WrongVenueLocationSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong venue location specified”: Telegram sends “Bad Request: wrong venue location specified” (the error catalogue).

What to do: The venue's latitude or longitude is out of range: give latitude within -90..90 and longitude within -180..180 (in send_venue, InputVenueMessageContent or InputMediaVenue).

```python
class WrongVenueLocationSpecified(BadRequest)
```

## `WrongVideoNoteLength`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong video note length”: Telegram sends “Bad Request: wrong video note length” (the error catalogue).

What to do: send_video_note's length (the side of the square video in pixels) is out of the range Telegram accepts, e.g. negative: leave length unset, or pass the real side of the video.

```python
class WrongVideoNoteLength(BadRequest)
```

## `error_class`

Function (tgforge.errors). The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive; a `…` in a pattern stands for any text), but among the rows of the wrappers from the error catalogue (“Can't parse InputMedia: …”) and the classes nested under them, the one found earliest in the description, the outermost wrapper; else the class for the code (`ServerError` for 500–599), else `TelegramError`.

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

## `error_for`

Function (tgforge.errors). The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```
