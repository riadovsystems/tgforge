# Bot API methods: Stickers

The Bot API methods of the section "Stickers" of the official docs, in their order, on `Bot`; on `AsyncBot` the same methods take the same parameters and are awaited. Each is the Bot API name in snake_case.

## `send_sticker`

Bot API method sendSticker; awaited on AsyncBot. Use this method to send static .WEBP, animated .TGS, or video .WEBM stickers.

```python
bot.send_sticker(
    chat_id: int | str | None,
    sticker: InputFile | str,
    *,
    business_connection_id: str | None = None,
    message_thread_id: int | None = None,
    direct_messages_topic_id: int | None = None,
    ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    emoji: str | None = None,
    disable_notification: bool | None = None,
    protect_content: bool | None = None,
    allow_paid_broadcast: bool | None = None,
    message_effect_id: str | None = None,
    suggested_post_parameters: SuggestedPostParameters | None = None,
    reply_parameters: ReplyParameters | None = None,
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply | None = None,
) -> Message
```

## `get_sticker_set`

Bot API method getStickerSet; awaited on AsyncBot. Use this method to get a sticker set.

```python
bot.get_sticker_set(name: str) -> StickerSet
```

## `get_custom_emoji_stickers`

Bot API method getCustomEmojiStickers; awaited on AsyncBot. Use this method to get information about custom emoji stickers by their identifiers.

```python
bot.get_custom_emoji_stickers(custom_emoji_ids: list[str]) -> list[Sticker]
```

## `upload_sticker_file`

Bot API method uploadStickerFile; awaited on AsyncBot. Use this method to upload a file with a sticker for later use in the createNewStickerSet, addStickerToSet, or replaceStickerInSet methods (the file can be used multiple times).

```python
bot.upload_sticker_file(user_id: int, sticker: InputFile, sticker_format: UploadStickerFileStickerFormat) -> File
```

## `create_new_sticker_set`

Bot API method createNewStickerSet; awaited on AsyncBot. Use this method to create a new sticker set owned by a user.

```python
bot.create_new_sticker_set(
    user_id: int,
    name: str,
    title: str,
    stickers: Sequence[InputSticker],
    *,
    sticker_type: CreateNewStickerSetStickerType | None = None,
    needs_repainting: bool | None = None,
) -> Literal[True]
```

## `add_sticker_to_set`

Bot API method addStickerToSet; awaited on AsyncBot. Use this method to add a new sticker to a set created by the bot.

```python
bot.add_sticker_to_set(user_id: int, name: str, sticker: InputSticker) -> Literal[True]
```

## `set_sticker_position_in_set`

Bot API method setStickerPositionInSet; awaited on AsyncBot. Use this method to move a sticker in a set created by the bot to a specific position.

```python
bot.set_sticker_position_in_set(sticker: str, position: int) -> Literal[True]
```

## `delete_sticker_from_set`

Bot API method deleteStickerFromSet; awaited on AsyncBot. Use this method to delete a sticker from a set created by the bot.

```python
bot.delete_sticker_from_set(sticker: str) -> Literal[True]
```

## `replace_sticker_in_set`

Bot API method replaceStickerInSet; awaited on AsyncBot. Use this method to replace an existing sticker in a sticker set with a new one.

```python
bot.replace_sticker_in_set(user_id: int, name: str, old_sticker: str, sticker: InputSticker) -> Literal[True]
```

## `set_sticker_emoji_list`

Bot API method setStickerEmojiList; awaited on AsyncBot. Use this method to change the list of emoji assigned to a regular or custom emoji sticker.

```python
bot.set_sticker_emoji_list(sticker: str, emoji_list: list[str]) -> Literal[True]
```

## `set_sticker_keywords`

Bot API method setStickerKeywords; awaited on AsyncBot. Use this method to change search keywords assigned to a regular or custom emoji sticker.

```python
bot.set_sticker_keywords(sticker: str, keywords: list[str] | None = None) -> Literal[True]
```

## `set_sticker_mask_position`

Bot API method setStickerMaskPosition; awaited on AsyncBot. Use this method to change the mask position of a mask sticker.

```python
bot.set_sticker_mask_position(sticker: str, mask_position: MaskPosition | None = None) -> Literal[True]
```

## `set_sticker_set_title`

Bot API method setStickerSetTitle; awaited on AsyncBot. Use this method to set the title of a created sticker set.

```python
bot.set_sticker_set_title(name: str, title: str) -> Literal[True]
```

## `set_sticker_set_thumbnail`

Bot API method setStickerSetThumbnail; awaited on AsyncBot. Use this method to set the thumbnail of a regular or mask sticker set.

```python
bot.set_sticker_set_thumbnail(
    name: str,
    user_id: int,
    format: SetStickerSetThumbnailFormat,
    thumbnail: InputFile | str | None = None,
) -> Literal[True]
```

## `set_custom_emoji_sticker_set_thumbnail`

Bot API method setCustomEmojiStickerSetThumbnail; awaited on AsyncBot. Use this method to set the thumbnail of a custom emoji sticker set.

```python
bot.set_custom_emoji_sticker_set_thumbnail(name: str, custom_emoji_id: str | None = None) -> Literal[True]
```

## `delete_sticker_set`

Bot API method deleteStickerSet; awaited on AsyncBot. Use this method to delete a sticker set that was created by the bot.

```python
bot.delete_sticker_set(name: str) -> Literal[True]
```
