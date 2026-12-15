# Errors (4)

## `VenueAddressMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue address must be encoded in utf-8”: Telegram sends “Bad Request: venue address must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the address of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueAddressMustBeEncodedInUtf8(BadRequest)
```

## `VenueIdentifierMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue identifier must be encoded in utf-8”: Telegram sends “Bad Request: venue identifier must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the foursquare_id or google_place_id of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueIdentifierMustBeEncodedInUtf8(BadRequest)
```

## `VenueMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “venue must be non-empty”: Telegram sends “Bad Request: venue must be non-empty” (the error catalogue).

What to do: tdlib got a venue with no data at all; the Bot API server always builds one from the latitude, longitude, title and address given, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VenueMustBeNonEmpty(BadRequest)
```

## `VenueProviderMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue provider must be encoded in utf-8”: Telegram sends “Bad Request: venue provider must be encoded in UTF-8” (the error catalogue).

What to do: The Bot API server sets a venue's provider itself ("foursquare" or "gplaces", from the fields given), so invalid UTF-8 in it comes only from a modified Bot API server; ask its operator.

```python
class VenueProviderMustBeEncodedInUtf8(BadRequest)
```

## `VenueTitleMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue title must be encoded in utf-8”: Telegram sends “Bad Request: venue title must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the title of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueTitleMustBeEncodedInUtf8(BadRequest)
```

## `VenueTypeMustBeEncodedInUtf8`

Error (tgforge.errors). `error_code` 400 with a description containing “venue type must be encoded in utf-8”: Telegram sends “Bad Request: venue type must be encoded in UTF-8” (the error catalogue).

What to do: tgforge sends only valid UTF-8 (a str it cannot encode raises UnicodeEncodeError before any request), so Telegram saw invalid UTF-8 in the foursquare_type or google_place_type of a venue: the request was changed after tgforge encoded it, by a proxy or a modified Bot API server in between.

```python
class VenueTypeMustBeEncodedInUtf8(BadRequest)
```

## `VideoMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “video must be non-empty”: Telegram sends “Bad Request: video must be non-empty” (the error catalogue).

What to do: tdlib got the video with no file in it; the Bot API server rejects a missing or empty video itself ("there is no video in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VideoMustBeNonEmpty(BadRequest)
```

## `VideoNoteMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “video note must be non-empty”: Telegram sends “Bad Request: video note must be non-empty” (the error catalogue).

What to do: tdlib got the video note with no file in it; the Bot API server rejects a missing or empty video note itself ("there is no video note in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VideoNoteMustBeNonEmpty(BadRequest)
```

## `VoiceNoteMustBeNonEmpty`

Error (tgforge.errors). `error_code` 400 with a description containing “voice note must be non-empty”: Telegram sends “Bad Request: voice note must be non-empty” (the error catalogue).

What to do: tdlib got the voice message with no file in it; the Bot API server rejects a missing or empty voice itself ("there is no voice in the request"), also in the media of an InputMedia, so a bot sees this only from a modified Bot API server; ask its operator.

```python
class VoiceNoteMustBeNonEmpty(BadRequest)
```

## `WebhookActive`

Error (tgforge.errors). `error_code` 409 with a description containing “can't use getupdates method while webhook is active”.

What to do: A webhook is set for this bot: call delete_webhook before long polling, or keep receiving updates through the webhook.

```python
class WebhookActive(Conflict)
```

## `WidthOfPhotoIsTooBig`

Error (tgforge.errors). `error_code` 400 with a description containing “width of the photo is too big”: Telegram sends “Bad Request: width of the photo is too big” (the error catalogue).

What to do: Telegram took the photo's width as out of range: downscale the image (the Bot API documents width + height at most 10000) or send it with send_document.

```python
class WidthOfPhotoIsTooBig(BadRequest)
```

## `WrongFileIdOrFileIsTemporarilyUnavailable`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file_id or the file is temporarily unavailable”: Telegram sends “Bad Request: wrong file_id or the file is temporarily unavailable” (the error catalogue).

What to do: The Bot API server's download of the file for get_file stopped unfinished (a download that started and then stopped ends so): call get_file again later; if it keeps failing, the file_id is not one this bot can download (file_ids are per bot).

```python
class WrongFileIdOrFileIsTemporarilyUnavailable(BadRequest)
```

## `WrongFileIdentifier`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file identifier/http url specified”.

What to do: The file_id is malformed or belongs to another bot, or Telegram could not download the URL: upload the file itself with InputFile.

```python
class WrongFileIdentifier(BadRequest)
```

## `WrongFileType`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong file type”: Telegram sends “Bad Request: wrong file type” (the error catalogue).

What to do: Telegram found the file to be of another kind than the method takes (an audio, or a sticker of the sticker_format given): send a file of the kind the parameter names, or a file of another kind with send_document.

```python
class WrongFileType(BadRequest)
```

## `WrongHttpUrlSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong http url specified”: Telegram sends “Bad Request: wrong HTTP URL specified” (the error catalogue).

What to do: Telegram's servers refused the HTTP URL given as a file as no valid web address: pass a full http:// or https:// URL of a publicly reachable file, or download the file yourself and upload it with InputFile.

```python
class WrongHttpUrlSpecified(BadRequest)
```

## `WrongLiveLocationHeadingSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong live location heading specified”: Telegram sends “Bad Request: wrong live location heading specified” (the error catalogue).

What to do: A live location's heading must be 1-360 degrees: fix the heading of send_location or InputLocationMessageContent, or leave it out when there is no direction.

```python
class WrongLiveLocationHeadingSpecified(BadRequest)
```

## `WrongLiveLocationPeriodSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong live location period specified”: Telegram sends “Bad Request: wrong live location period specified” (the error catalogue).

What to do: A live location's live_period must be 60-86400 seconds, or 0x7FFFFFFF (2147483647) for one that can be edited indefinitely: fix the live_period of send_location or InputLocationMessageContent, or leave it out for a plain location.

```python
class WrongLiveLocationPeriodSpecified(BadRequest)
```

## `WrongLiveLocationProximityAlertRadiusSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong live location proximity alert radius specified”: Telegram sends “Bad Request: wrong live location proximity alert radius specified” (the error catalogue).

What to do: tdlib refused the proximity_alert_radius of a live location: give 1-100000 meters, the range the Bot API documents, in send_location or InputLocationMessageContent, or leave it out for no proximity alerts.

```python
class WrongLiveLocationProximityAlertRadiusSpecified(BadRequest)
```

## `WrongMainFrameTimestampSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong main frame timestamp specified”: Telegram sends “Bad Request: wrong main frame timestamp specified” (the error catalogue).

What to do: main_frame_timestamp of the InputProfilePhotoAnimated is negative: pass the second of the frame to show, 0.0 or more, or leave it unset.

```python
class WrongMainFrameTimestampSpecified(BadRequest)
```

## `WrongPhoneNumberSpecified`

Error (tgforge.errors). `error_code` 400 with a description containing “wrong phone number specified”: Telegram sends “Bad Request: wrong phone number specified” (the error catalogue).

What to do: Telegram's servers rejected the contact sent with send_contact, without more detail: check that phone_number is a real phone number.

```python
class WrongPhoneNumberSpecified(BadRequest)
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

Error (tgforge.errors). `error_code` 400 with a description containing “wrong remote file identifier specified”: Telegram sends “Bad Request: wrong remote file identifier specified: …” (the error catalogue).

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

Function (tgforge.errors). The class for an error answer: the first row of `NAMED_ERRORS` with this `error_code` whose pattern the description contains (case-insensitive; a `…` in a pattern stands for any text), else the class for the code (`ServerError` for 500–599), else `TelegramError`.

```python
error_class(error_code: int, description: str) -> type[TelegramError]
```

## `error_for`

Function (tgforge.errors). The exception to raise for an error answer `{"ok": false, "error_code": …, "description": …}`.

```python
error_for(error_code: int, description: str, parameters: ResponseParameters | None = None) -> TelegramError
```
