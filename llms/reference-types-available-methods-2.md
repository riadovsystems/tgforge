# Types: Available methods (2)

## `InlineQueryResultCachedMpeg4Gif`

Type (tgforge.types). Represents a link to a video animation (H.264/MPEG-4 AVC video without sound) stored on the Telegram servers.

```python
class InlineQueryResultCachedMpeg4Gif
InlineQueryResultCachedMpeg4Gif(
    *,
    id: str,
    mpeg4_file_id: str,
    title: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

## `InlineQueryResultCachedSticker`

Type (tgforge.types). Represents a link to a sticker stored on the Telegram servers.

```python
class InlineQueryResultCachedSticker
InlineQueryResultCachedSticker(
    *,
    id: str,
    sticker_file_id: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

## `InlineQueryResultCachedDocument`

Type (tgforge.types). Represents a link to a file stored on the Telegram servers.

```python
class InlineQueryResultCachedDocument
InlineQueryResultCachedDocument(
    *,
    id: str,
    title: str,
    document_file_id: str,
    description: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

## `InlineQueryResultCachedVideo`

Type (tgforge.types). Represents a link to a video file stored on the Telegram servers.

```python
class InlineQueryResultCachedVideo
InlineQueryResultCachedVideo(
    *,
    id: str,
    video_file_id: str,
    title: str,
    description: str | None = None,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    show_caption_above_media: bool | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

## `InlineQueryResultCachedVoice`

Type (tgforge.types). Represents a link to a voice message stored on the Telegram servers.

```python
class InlineQueryResultCachedVoice
InlineQueryResultCachedVoice(
    *,
    id: str,
    voice_file_id: str,
    title: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```

## `InlineQueryResultCachedAudio`

Type (tgforge.types). Represents a link to an MP3 audio file stored on the Telegram servers.

```python
class InlineQueryResultCachedAudio
InlineQueryResultCachedAudio(
    *,
    id: str,
    audio_file_id: str,
    caption: str | None = None,
    parse_mode: str | None = None,
    caption_entities: list[MessageEntity] | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
    input_message_content: InputTextMessageContent | InputRichMessageContent | InputLocationMessageContent | InputVenueMessageContent | InputContactMessageContent | InputInvoiceMessageContent | InputWidgetMessageContent | InputSharedWidgetMessageContent | None = None,
)
```
