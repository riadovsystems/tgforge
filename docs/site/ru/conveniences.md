# Удобства { #conveniences }

Слой поверх Bot API, который никогда его не переименовывает: сгенерированные методы сохраняют свои имена и параметры,
а каждое автоматическое удобство можно отключить. В `AsyncBot` всё работает так же, только вызовы пишутся с
`await`.

Примеры используют `TOKEN` — токен вашего бота от @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, как в [полном
боте](index.md#a-complete-bot)), `CHAT_ID` — id чата, в который бот может писать, и `bot` —
`Bot(TOKEN)` с обработчиками, как на странице [Обработка обновлений](handling-updates.md).

## Параметры бота: значения по умолчанию, повторы, rate limit { #bot-options-defaults-retries-rate-limit }

Значения по умолчанию, один раз переданные в `Bot(...)` / `AsyncBot(...)`, подставляются в каждый вызов, где
параметр не указан: `parse_mode`, `link_preview` (`False` отключает предпросмотр ссылок; `link_preview_options=` — для
полного контроля), `protect_content` и `disable_notification`. Они действуют для методов, методов-сокращений и
`bot.call(...)`, а также для структур, которые отправляются внутри вызова (подписей медиагруппы, текстов
inline-результатов). Явное значение имеет приоритет; `parse_mode=""` в отдельном вызове отправляет текст без разметки,
а вызов с `entities=` не получает `parse_mode` по умолчанию.

```python
store_bot = Bot(TOKEN, parse_mode="HTML", link_preview=False, disable_notification=True, rate_limit=True)
store_bot.send_message(CHAT_ID, "<b>Tea</b> is back in stock: https://example.com/tea")
store_bot.send_message(CHAT_ID, "Write <b> for bold", parse_mode="")  # this one is plain text
```

Ответ `429 Too Many Requests` означает, что Telegram не обработал запрос, поэтому бот отправляет его ещё раз ровно
через указанный в нём `retry_after` и пишет в лог предупреждение: не больше `flood_retries=3` раз, а при
`retry_after` больше `max_retry_after=60` секунд исключение выбрасывается сразу, так что обработчик никогда не зависнет
на час. Больше ничего не повторяется: ответ `5xx` может прийти уже после того, как Telegram выполнил вызов, поэтому на
него выбрасывается исключение (повторяется только запрос, который так и не покинул бота, `connect_retries=`).

`rate_limit=True` (по умолчанию отключено) притормаживает вызовы, отправляющие сообщения в чат, перед отправкой: не больше 1 в секунду на чат, 20 в минуту на группу или канал и 30 за любую секунду на бота в целом.
Ограничения строгие, никогда не выше лимитов Telegram (без дополнительных всплесков), и действуют в пределах процесса:
несколько процессов одного бота между собой не согласуются. Большинству ботов это не нужно; `bot.broadcast(...)` и так
сам притормаживает свои вызовы.

Все параметры `Bot(...)`; `AsyncBot(...)` принимает те же (`client=` — `httpx.AsyncClient`, `transport=` —
`httpx.AsyncBaseTransport`, `storage=` — `AsyncStorage` или синхронное `Storage`):

| Параметр | По умолчанию | Что делает |
|---|---|---|
| `token` | обязательный | Токен от @BotFather. |
| `base_url` | `"https://api.telegram.org"` | Сервер Bot API: локальный сервер Bot API, если вы его запускаете. |
| `client` | `None` | Ваш собственный `httpx.Client` (прокси, лимиты, тайм-ауты); закрываете его вы. |
| `transport` | `None` | `httpx.BaseTransport` для собственного клиента бота (`httpx.MockTransport` в тестах). |
| `connect_retries` | `3` | Сколько раз заново отправляется запрос, который так и не ушёл от бота (`0`: выключено). |
| `connect_backoff` | `0.5` | Секунды до первого такого повтора, удваиваемые перед каждым следующим (не больше 30). |
| `flood_retries` | `3` | Сколько раз заново отправляется вызов, отклонённый с `TooManyRequests` (`0`: выключено). |
| `max_retry_after` | `60.0` | Если `retry_after` больше стольких секунд, исключение выбрасывается сразу, без ожидания. |
| `rate_limit` | `False` | Распределять отправку сообщений во времени в пределах лимитов Telegram: 1/с на чат, 20/мин на группу, 30/с всего. |
| `safe_edits` | `True` | Методы-сокращения `edit_*` считают `MessageNotModified` (ничего не изменилось) успехом. |
| `auto_answer_callbacks` | `True` | Отвечать на callback query, к которому подошёл обработчик, но не ответил на него. |
| `collect_albums` | `True` | Обрабатывать альбом один раз, его части — в `context.album`. |
| `storage` | `None` | Где `bot.state(...)` хранит состояние диалогов (по умолчанию — новый `MemoryStorage`). |
| `state_ttl` | `2592000` | Через сколько секунд после последней записи состояние истекает, если хранилище не задаёт `ttl=` (`None`: никогда). |
| `max_state_size` | `1048576` | Наибольший размер закодированной записи состояния в байтах, если хранилище не задаёт свой (`None`: без ограничения). |
| `parse_mode` | `None` | `parse_mode` по умолчанию для каждого вызова (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` отключает предпросмотр ссылок в каждом вызове. |
| `link_preview_options` | `None` | `link_preview_options` по умолчанию для каждого вызова (не вместе с `link_preview`). |
| `protect_content` | `None` | `protect_content` по умолчанию для каждого вызова. |
| `disable_notification` | `None` | `disable_notification` по умолчанию для каждого вызова. |

## Как отключить удобства { #switching-conveniences-off }

Эти автоматические удобства по умолчанию включены:

| Переключатель | По умолчанию | Чтобы отключить | Что делает |
|---|---|---|---|
| `safe_edits` | `True` | `False` | Методы-сокращения `edit_*` считают `MessageNotModified` (ничего не изменилось) успехом. |
| `auto_answer_callbacks` | `True` | `False` | Отвечать на callback query, к которому подошёл обработчик, но не ответил на него. |
| `collect_albums` | `True` | `False` | Обрабатывать альбом один раз, его части — в `context.album`. |
| `flood_retries` | `3` | `0` | Сколько раз заново отправляется вызов, отклонённый с `TooManyRequests` (`0`: выключено). |

Когда все они отключены и значений по умолчанию нет, бот отправляет ровно те запросы, которые описаны в Bot API
для этих вызовов:

```python
plain_bot = Bot(TOKEN, safe_edits=False, auto_answer_callbacks=False, collect_albums=False, flood_retries=0)
```

## HTML { #html }

`tgforge.utils.html` формирует разметку для `parse_mode="HTML"`: `bold`, `italic`, `underline`, `strikethrough`,
`spoiler`, `code`, `pre`, `link`, `mention`, `blockquote`, `custom_emoji`, `escape` и `join`. Обычные аргументы `str`
экранируются (`<name>` покупателя остаётся текстом), а результаты — строки `Html`, которые повторно не
экранируются, так что вспомогательные функции можно вкладывать друг в друга. `+` и f-строки дают обычный `str`: объединяйте через
`html.join(...)`.

```python
from tgforge.utils import html

customer = "Taras <the tea lover>"
receipt = html.join([html.bold("Order #17"), " for ", customer, "\n", html.link("Track it", "https://example.com/17")])
bot.send_message(CHAT_ID, receipt, parse_mode="HTML")
```

## Длинные тексты { #long-texts }

`split=True` в `send_message`, в методах `send_<media>` с подписью и в `reply_to` / `answer_to` отправляет текст
длиннее 4096 символов (подпись — длиннее 1024) несколькими сообщениями и возвращает их список. Текст режется по
границе абзаца, а если не выходит — предложения или слова (с пометкой `...`), а в HTML теги, открытые в месте разреза,
закрываются и снова открываются в следующей части. Ответ (reply) привязывается к первому сообщению, `reply_markup` —
к последнему; каждая часть — отдельный запрос, со значениями по умолчанию, повторами и rate limit. Делить можно
обычный текст, HTML и `entities=`; Markdown приводит к `ValueError`. Если часть не отправилась, предыдущие части так и
остаются отправленными.

```python
TERMS = "\n\n".join(f"<b>{n}.</b> " + "Goods are delivered within two days of the order. " * 12 for n in range(1, 11))


@bot.on_message(commands="terms")
def terms(message: Message) -> None:
    parts = bot.reply_to(message, TERMS, parse_mode="HTML", split=True)  # a list of the messages sent
    log.info("terms sent in %d messages", len(parts))
```

## Клавиатуры и пагинация { #keyboards-and-pagination }

`tgforge.utils.keyboards` строит сгенерированные типы клавиатур: `button(text, data=…)` (или `url=`, …: ровно одно
действие; `data` длиннее 64 байт, допустимых в Telegram, приводит к `ValueError` с названием кнопки),
`inline_keyboard(buttons, columns=…)` и `reply_keyboard(buttons, columns=…, resize_keyboard=…)` из плоского списка,
нарезанного на ряды, или из готовых рядов. `pagination(page, pages, prefix=…)` — это ряд `«` `‹` `2/5` `›` `»`, чьи
данные `f"{prefix}{page}"` разбирает фильтр `prefix=`, а `page_of(items, page, per_page=…)` возвращает элементы
страницы (страницы нумеруются с 1).

```python
from tgforge.types import CallbackQuery, InlineKeyboardMarkup
from tgforge.utils.keyboards import button, inline_keyboard, page_of, pagination, reply_keyboard

TEAS = [f"Tea #{n}" for n in range(1, 24)]
PER_PAGE = 5
PAGES = (len(TEAS) + PER_PAGE - 1) // PER_PAGE


def catalog(page: int) -> InlineKeyboardMarkup:
    rows = [[button(tea, data=f"tea:{tea}")] for tea in page_of(TEAS, page, per_page=PER_PAGE)]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="catalog:")])


@bot.on_message(commands="catalog")
def show_catalog(message: Message) -> None:
    bot.reply_to(message, "Catalog, page 1", reply_markup=catalog(1))


@bot.on_message(commands="delivery")
def ask_delivery(message: Message) -> None:
    days = reply_keyboard(["Today", "Tomorrow", "Pick a date"], columns=2, resize_keyboard=True)
    bot.reply_to(message, "When should we deliver?", reply_markup=days)
```

## Callback query: автоответ и безопасное редактирование { #callback-queries-auto-answer-and-safe-edits }

Telegram показывает индикатор загрузки на нажатой кнопке, пока бот не ответит на callback query. С
`auto_answer_callbacks=True` (по умолчанию), если запросу подошёл обработчик, но не ответил на него, бот отправляет
пустой ответ после обработчика (а если обработчик выбросил исключение — после обработчика ошибок); обработчик,
который отвечает сам, текстом или уведомлением (alert), остаётся как есть. На запрос, которому не подошёл ни один
обработчик, ответ не отправляется.

Методы-сокращения для редактирования (`edit_text`, `edit_caption`, `edit_media`, `edit_reply_markup`) с
`safe_edits=True` (по умолчанию) считают ошибку Telegram «message is not modified» успехом: именно её Telegram
возвращает при повторном нажатии кнопки. `edit_text(..., fallback="send")` отправляет текст новым сообщением, если старого
уже нет или его больше нельзя редактировать. Сгенерированные методы `edit_message_*` никогда не меняются.

```python
@bot.on_callback_query(prefix="catalog:")
def turn_page(callback_query: CallbackQuery) -> None:
    page = int(str(callback_query.data).removeprefix("catalog:"))
    if callback_query.message is not None:  # the middle button shows the same page again: "not modified", ignored
        bot.edit_text(callback_query.message, text=f"Catalog, page {page}", reply_markup=catalog(page), fallback="send")
    # no answer_callback(...) here: the bot answers after the handler
```

## Скачивание файлов { #downloads }

`bot.download(file)` принимает `file_id`, `File` или любой объект с `file_id` (`PhotoSize`, `Document`, …) и
возвращает байты файла. `save_to=` (путь или двоичный файловый объект) вместо этого передаёт его туда потоком;
если это путь, файл сначала записывается во временный файл рядом и перемещается на место, когда скачивание
завершено. После ответа `429` на скачивание бот ждёт и начинает скачивание заново, как и для любого вызова
(`flood_retries=`, `max_retry_after=`). URL файла содержит токен, поэтому URL создаётся и используется только внутри
бота: никогда не возвращается, не пишется в лог и не попадает в исключение.

```python
from pathlib import Path

from tgforge.types import PhotoSize

PHOTOS = Path("photos")
PHOTOS.mkdir(exist_ok=True)


def save_photos(chat_id: int, photos: list[PhotoSize]) -> None:
    for photo in photos:
        bot.download(photo, save_to=PHOTOS / f"{photo.file_unique_id}.jpg")
    bot.send_message(chat_id, f"Saved {len(photos)} photos")
```

## Фоновая работа { #background-work }

`bot.run_in_background(function, *args)` запускает медленную работу (скачивание, отчёт, обращение к внешнему API) вне обновления и
сразу возвращает управление: в `Bot` — `concurrent.futures.Future` (обычная функция `def`, в отдельном потоке), в `AsyncBot`
— `asyncio.Task` (функция `async def`). Обработчик завершается, его воркер берёт следующее обновление, а блокировка состояния
пользователя освобождается: в `AsyncBot` обработчик, объявивший `context`, держит эту блокировку до конца, поэтому
долгую работу стоит выносить сюда. Работа не получает `context`; передайте ей то, что нужно. Её исключение попадает в
обработчик ошибок с `update=None`. Остановка polling или вебхука, а также `close_client()` дожидаются её.

## Альбомы { #albums }

С `collect_albums=True` (по умолчанию) фото и видео, которые пользователь отправляет вместе, приходят одним
обновлением: части накапливаются, пока не пройдёт 1 с после последней (или не придёт десятая), после чего `on_message` срабатывает один
раз — с первой частью в `message` и всеми частями по порядку в `context.album` (`[message]` для сообщения вне
альбома). Обработчик берёт альбом, только если каждая часть проходит его фильтры (`content="photo"`, а внутри видео —
тогда проверяется следующий обработчик). Таймеру нужен долгоживущий процесс: с `process_update` в короткоживущем цикле
событий на каждый запрос альбом, срок ожидания которого истёк, будет передан только со следующим обновлением. Остановка polling или вебхука
передаёт обработчикам все накопленные альбомы. За балансировщиком нагрузки каждый процесс видит только свои части
альбома.

```python
@bot.on_message(content="photo")
def photos(message: Message, context: Context[Bot]) -> None:
    parts = context.album or [message]
    biggest = [part.photo[-1] for part in parts if part.photo]
    bot.reply_to(message, f"Saving {len(biggest)} photos")
    bot.run_in_background(save_photos, message.chat.id, biggest)
```

## Deep links { #deep-links }

`bot.deep_link(payload)` — это ссылка `https://t.me/<bot username>?start=<payload>` (с `group=True` — ссылка для добавления
бота в группу); payload — от 1 до 64 символов из `A-Z`, `a-z`, `0-9`, `_` и `-`. Тот, кто её откроет, отправит
`/start <payload>`, и payload можно прочитать как `message.start_payload` (`None` для любого другого сообщения).

```python
@bot.on_message(commands="invite")
def invite(message: Message) -> None:
    bot.reply_to(message, f"Send this link to a friend: {bot.deep_link(f'ref_{message.chat.id}')}")


def referrer(message: Message) -> int | None:
    """The chat that invited the author of a /start message."""
    payload = message.start_payload  # "ref_384719265" for "/start ref_384719265", None for a plain /start
    if payload is None or not payload.startswith("ref_"):
        return None
    return int(payload.removeprefix("ref_"))
```

## Рассылки { #broadcasts }

`bot.broadcast(chat_ids, send)` вызывает `send(chat_id)` для каждого чата по очереди; `bot.broadcast(chat_ids,
copy=message)` вместо этого копирует заранее подготовленное сообщение (с медиа и кнопками). Рассылку всегда
притормаживает ограничитель частоты отправки, независимо от `rate_limit=`; на `429` она ждёт всё указанное время,
повторяет для этого чата до `flood_retries` раз и продолжает работу несмотря на сбои. Отчёт, который она возвращает,
содержит списки `sent` и `blocked` с идентификаторами чатов (бот заблокирован, аккаунт пользователя удалён, бот исключён
из чата, чат не найден; с `copy=` ненайденный чат — это сбой, так как отсутствовать может именно чат-источник) и пары
`failed` `(chat_id, error)`: прочие ошибки API и сети. Любое другое исключение (баг в `send`, Ctrl+C) останавливает
рассылку и пробрасывается дальше с отчётом на этот момент в атрибуте `broadcast_report`, так что повторный запуск может
пропустить чаты из `error.broadcast_report.sent`. Отправка, которую Telegram выполнил, но ответ на которую не удаётся
декодировать (`UndecodableResult`), засчитывается в `sent` с предупреждением. Из обработчика запускайте её через
`bot.run_in_background(bot.broadcast, chat_ids, send)`.

```python
def send_news(chat_id: int) -> None:
    bot.send_message(chat_id, "Tea is 10% off today")


subscribers = [384719265, 528193746, 610245873]  # from your database
report = bot.broadcast(subscribers, send_news)
log.info("news: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))
```

## Ограничение частоты { #throttling }

`throttle=N` позволяет обработчику срабатывать не чаще одного раза в `N` секунд для каждого пользователя в каждом
чате. Обновление внутри этого окна отбрасывается (другие обработчики не проверяются); первое из каждого окна попадает в
`@bot.on_throttled`, так что пользователь услышит «помедленнее» один раз, а не на каждое сообщение. Без
`on_throttled` такие обновления отбрасываются молча, и `run_polling` / `run_webhook` при запуске пишут об этом
предупреждение в лог. Окна хранятся в памяти процесса.

```python
@bot.on_message(commands="report", throttle=30)
def daily_report(message: Message) -> None:
    bot.reply_to(message, "Today: 3 orders, 2 delivered")


@bot.on_throttled
def slow_down(message: Message) -> None:
    bot.answer_to(message, "One report per 30 seconds, please")
```

## В AsyncBot { #on-asyncbot }

Те же имена, только вызовы пишутся с `await` (`download`, `deep_link`, `broadcast`, методы отправки);
`run_in_background` принимает `async def` и вызывается без `await`, а `send` рассылки — это `async def`.

```python
async def evening_news() -> None:
    async with AsyncBot(TOKEN, parse_mode="HTML", link_preview=False) as news_bot:
        link = await news_bot.deep_link("news")

        async def send(chat_id: int) -> None:
            text = html.join([html.bold("Evening news"), "\nTea is 10% off. ", html.link("Tell a friend", link)])
            await news_bot.send_message(chat_id, text)

        task = news_bot.run_in_background(news_bot.broadcast, subscribers, send)  # returns at once
        news = await task
        log.info("evening news: %d sent, %d blocked", len(news.sent), len(news.blocked))


asyncio.run(evening_news())
```
