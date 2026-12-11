# `media_and_albums.py`

Albums, downloads and uploads: a photo inbox.

Send photos and videos, one at a time or as an album: the bot saves the largest size of each photo and each video up to 20 MB with `bot.download(..., save_to=...)` into `inbox/<chat id>/`. An album arrives as one update (`collect_albums=True`, the default): the handler runs once, its parts in `context.album`. A handler takes an album only when every part passes its filters, so this one takes both kinds (`content=["photo", "video"]`): with `content="photo"` an album of photos and a video would go to the next handler, here none. Send a document: the bot downloads it into memory and answers its size and SHA-256. `/inbox` sends the saved photos back as an album (`send_media_group`, each file uploaded with `InputFile`), and `/export` sends the list of saved files as a CSV document built in memory.

```text
BOT_TOKEN=123456:ABC... python examples/media_and_albums.py
```

[`examples/media_and_albums.py`](https://github.com/riadovsystems/tgforge/blob/main/examples/media_and_albums.py) on GitHub:

```python
"""Albums, downloads and uploads: a photo inbox.

Send photos and videos, one at a time or as an album: the bot saves the largest size of each photo and each video up to
20 MB with `bot.download(..., save_to=...)` into `inbox/<chat id>/`. An album arrives as one update
(`collect_albums=True`, the default): the handler runs once, its parts in `context.album`. A handler takes an album
only when every part passes its filters, so this one takes both kinds (`content=["photo", "video"]`): with
`content="photo"` an album of photos and a video would go to the next handler, here none. Send a document: the bot
downloads it into memory and answers its size and SHA-256. `/inbox` sends the saved photos back as an album
(`send_media_group`, each file uploaded with `InputFile`), and `/export` sends the list of saved files as a CSV document
built in memory.

    BOT_TOKEN=123456:ABC... python examples/media_and_albums.py
"""

import csv
import hashlib
import io
import os
from pathlib import Path

from tgforge import Bot, InputFile
from tgforge.context import Context
from tgforge.types import InputMediaPhoto, Message

INBOX = Path("inbox")
ALBUM_SIZE = 10  # send_media_group takes 2-10 items
MAX_DOWNLOAD = 20 * 1024 * 1024  # Telegram serves files of up to 20 MB to bots


def chat_folder(chat_id: int) -> Path:
    folder = INBOX / str(chat_id)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def saved_photos(chat_id: int) -> list[Path]:
    """The saved photos of a chat, oldest first."""
    return sorted(chat_folder(chat_id).glob("*.jpg"), key=lambda path: path.stat().st_mtime_ns)


def register(bot: Bot) -> None:
    @bot.on_message(content=["photo", "video"])
    def save_media(message: Message, context: Context[Bot]) -> None:
        folder = chat_folder(message.chat.id)
        photos = videos = skipped = 0
        for part in context.album or [message]:
            if part.photo:
                largest = part.photo[-1]  # the sizes go from the smallest to the largest
                bot.download(largest, save_to=folder / f"{largest.file_unique_id}.jpg")
                photos += 1
            elif part.video is not None:
                if part.video.file_size is not None and part.video.file_size > MAX_DOWNLOAD:
                    skipped += 1
                    continue
                bot.download(part.video, save_to=folder / f"{part.video.file_unique_id}.mp4")
                videos += 1
        report = f"Saved {photos} photo(s) and {videos} video(s)."
        if skipped:
            report += f" {skipped} video(s) over 20 MB skipped: bots cannot download them from Telegram."
        bot.reply_to(message, f"{report} Send /inbox to get the photos back.")

    @bot.on_message(content="document")
    def checksum(message: Message) -> None:
        document = message.document
        if document is None:
            return
        if document.file_size is not None and document.file_size > MAX_DOWNLOAD:
            bot.reply_to(message, "This file is over 20 MB: bots cannot download it from Telegram.")
            return
        data = bot.download(document)
        name = document.file_name or "Your file"
        bot.reply_to(message, f"{name}: {len(data)} bytes, SHA-256 {hashlib.sha256(data).hexdigest()}")

    @bot.on_message(commands="inbox")
    def send_inbox(message: Message) -> None:
        photos = saved_photos(message.chat.id)[-ALBUM_SIZE:]
        if not photos:
            bot.reply_to(message, "The inbox is empty: send me some photos first.")
        elif len(photos) == 1:
            bot.send_photo(message.chat.id, InputFile(photos[0]), caption="Your only photo")
        else:
            first = InputMediaPhoto(media=InputFile(photos[0]), caption=f"Your last {len(photos)} photos")
            rest = [InputMediaPhoto(media=InputFile(path)) for path in photos[1:]]
            bot.send_media_group(message.chat.id, [first, *rest])

    @bot.on_message(commands="export")
    def export(message: Message) -> None:
        table = io.StringIO()
        writer = csv.writer(table)
        writer.writerow(["file", "bytes"])
        for path in sorted(chat_folder(message.chat.id).iterdir()):
            writer.writerow([path.name, path.stat().st_size])
        report = InputFile(table.getvalue().encode(), filename="inbox.csv")
        bot.send_document(message.chat.id, report, caption="Your saved files")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```
