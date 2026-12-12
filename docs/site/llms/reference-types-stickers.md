# Types: Stickers

The types that a method of the section "Stickers" of the Bot API docs is the first to take or return, with the members of such a union, in the order of the docs, as their constructors: the fields with their types (`from` is `from_user`). Import them from `tgforge.types`.

## `StickerSet`

Type (tgforge.types). This object represents a sticker set.

```python
class StickerSet
StickerSet(
    *,
    name: str,
    title: str,
    sticker_type: Literal['regular', 'mask', 'custom_emoji'] | str,
    stickers: list[Sticker],
    thumbnail: PhotoSize | None = None,
)
```

## `MaskPosition`

Type (tgforge.types). This object describes the position on faces where a mask should be placed by default.

```python
class MaskPosition
MaskPosition(*, point: Literal['forehead', 'eyes', 'mouth', 'chin'] | str, x_shift: float, y_shift: float, scale: float)
```

## `InputSticker`

Type (tgforge.types). This object describes a sticker to be added to a sticker set.

```python
class InputSticker
InputSticker(
    *,
    sticker: InputFile | str,
    format: Literal['static', 'animated', 'video'] | str,
    emoji_list: list[str],
    mask_position: MaskPosition | None = None,
    keywords: list[str] | None = None,
)
```
