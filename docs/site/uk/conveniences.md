# Зручності { #conveniences }

Шар поверх Bot API, який ніколи його не перейменовує: згенеровані методи зберігають свої імена й параметри, а кожну
автоматичну зручність можна вимкнути. Кожна працює так само в `AsyncBot`, з `await` там, де є виклик.

Приклади використовують `TOKEN` — токен вашого бота від @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, як у [повному
боті](index.md#a-complete-bot)), `CHAT_ID` — id чату, у який бот може писати, і `bot` — `Bot(TOKEN)`
з обробниками, як на сторінці [Обробка оновлень](handling-updates.md).

## Параметри бота: типові значення, повтори, rate limit { #bot-options-defaults-retries-rate-limit }

Типові значення, один раз передані в `Bot(...)` / `AsyncBot(...)`, підставляються в параметр скрізь, де виклик його
пропускає: `parse_mode`, `link_preview` (`False` вимикає попередній перегляд посилань; `link_preview_options=` — для
повного контролю), `protect_content` і `disable_notification`. Вони доходять до методів, методів-скорочень і `bot.call(...)`,
а також до структур, що надсилаються всередині виклику (підписів медіагрупи, текстів inline-результатів). Явне
значення має перевагу; `parse_mode=""` надсилає один виклик як звичайний текст, а виклик з `entities=` не отримує
типового `parse_mode`.

```python
store_bot = Bot(TOKEN, parse_mode="HTML", link_preview=False, disable_notification=True, rate_limit=True)
store_bot.send_message(CHAT_ID, "<b>Tea</b> is back in stock: https://example.com/tea")
store_bot.send_message(CHAT_ID, "Write <b> for bold", parse_mode="")  # this one is plain text
```

Відповідь `429 Too Many Requests` означає, що Telegram не обробив запит, тож бот надсилає його ще раз рівно через
вказаний у ній `retry_after` і пише в лог попередження: щонайбільше `flood_retries=3` рази, а при `retry_after` понад
`max_retry_after=60` секунд виняток кидається одразу, тож обробник ніколи не зависне на годину. Нічого іншого не
повторюється: відповідь `5xx` може прийти вже після того, як Telegram виконав виклик, тому на неї кидається виняток
(повторюється лише запит, який так і не залишив бота, `connect_retries=`).

`rate_limit=True` (типово вимкнено) розподіляє в часі виклики, що надсилають повідомлення в чат, ще до відправлення:
щонайбільше 1 на секунду на чат, 20 на хвилину на групу чи канал і 30 за будь-яку секунду на бота загалом. Обмеження
суворі, ніколи не вищі за ліміти Telegram (без додаткових сплесків), і діють у межах процесу: кілька процесів одного
бота між собою не узгоджуються. Більшості ботів це не потрібно; `bot.broadcast(...)` і так сам розподіляє свої
виклики.

Усі параметри `Bot(...)`; `AsyncBot(...)` приймає ті самі (`client=` — `httpx.AsyncClient`, `transport=` —
`httpx.AsyncBaseTransport`, `storage=` — `AsyncStorage` або синхронне `Storage`):

| Параметр | Типово | Що робить |
|---|---|---|
| `token` | обов'язковий | Токен від @BotFather. |
| `base_url` | `"https://api.telegram.org"` | Сервер Bot API: локальний сервер Bot API, якщо ви його запускаєте. |
| `client` | `None` | Ваш власний `httpx.Client` (проксі, ліміти, тайм-аути); закриваєте його ви. |
| `transport` | `None` | `httpx.BaseTransport` для власного клієнта бота (`httpx.MockTransport` у тестах). |
| `connect_retries` | `3` | Скільки разів знову надсилається запит, який так і не залишив бота (`0`: вимкнено). |
| `connect_backoff` | `0.5` | Секунди до першого такого повтору, що подвоюються перед кожним наступним (щонайбільше 30). |
| `flood_retries` | `3` | Скільки разів знову надсилається виклик, відхилений з `TooManyRequests` (`0`: вимкнено). |
| `max_retry_after` | `60.0` | Якщо `retry_after` перевищує стільки секунд, виняток кидається одразу, без очікування. |
| `rate_limit` | `False` | Розподіляти надсилання повідомлень у часі в межах лімітів Telegram: 1/с на чат, 20/хв на групу, 30/с загалом. |
| `safe_edits` | `True` | Методи-скорочення `edit_*` вважають `MessageNotModified` (нічого не змінилося) успіхом. |
| `auto_answer_callbacks` | `True` | Відповідати на callback query, якщо обробник, якому він підійшов, лишив його без відповіді. |
| `collect_albums` | `True` | Обробляти альбом один раз, з його частинами в `context.album`. |
| `storage` | `None` | Де `bot.state(...)` зберігає стан діалогів (типово — новий `MemoryStorage`). |
| `state_ttl` | `2592000` | Через скільки секунд після останнього запису стан втрачає чинність, якщо сховище не задає `ttl=` (`None`: ніколи). |
| `max_state_size` | `1048576` | Найбільший розмір закодованого запису стану в байтах, якщо сховище не задає власного (`None`: без обмеження). |
| `parse_mode` | `None` | Типовий `parse_mode` кожного виклику (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` вимикає попередній перегляд посилань у кожному виклику. |
| `link_preview_options` | `None` | Типові `link_preview_options` кожного виклику (не разом із `link_preview`). |
| `protect_content` | `None` | Типовий `protect_content` кожного виклику. |
| `disable_notification` | `None` | Типовий `disable_notification` кожного виклику. |

## Як вимкнути зручності { #switching-conveniences-off }

Ці автоматичні зручності типово увімкнені:

| Перемикач | Типово | Щоб вимкнути | Що робить |
|---|---|---|---|
| `safe_edits` | `True` | `False` | Методи-скорочення `edit_*` вважають `MessageNotModified` (нічого не змінилося) успіхом. |
| `auto_answer_callbacks` | `True` | `False` | Відповідати на callback query, якщо обробник, якому він підійшов, лишив його без відповіді. |
| `collect_albums` | `True` | `False` | Обробляти альбом один раз, з його частинами в `context.album`. |
| `flood_retries` | `3` | `0` | Скільки разів знову надсилається виклик, відхилений з `TooManyRequests` (`0`: вимкнено). |

Коли всі вони вимкнені й типових значень немає, бот надсилає саме ті запити, які описують звичайні виклики Bot API:

```python
plain_bot = Bot(TOKEN, safe_edits=False, auto_answer_callbacks=False, collect_albums=False, flood_retries=0)
```

## HTML { #html }

`tgforge.utils.html` формує розмітку для `parse_mode="HTML"`: `bold`, `italic`, `underline`, `strikethrough`,
`spoiler`, `code`, `pre`, `link`, `mention`, `blockquote`, `custom_emoji`, `escape` і `join`. Звичайні аргументи
`str` екрануються (`<name>` покупця лишається текстом), а результати — це рядок `Html`, який повторно не
екранується, тож допоміжні функції можна вкладати одну в одну. `+` і f-рядки дають звичайний `str`: поєднуйте через
`html.join(...)`.

```python
from tgforge.utils import html

customer = "Taras <the tea lover>"
receipt = html.join([html.bold("Order #17"), " for ", customer, "\n", html.link("Track it", "https://example.com/17")])
bot.send_message(CHAT_ID, receipt, parse_mode="HTML")
```

## Довгі тексти { #long-texts }

`split=True` у `send_message`, у методах `send_<media>` з підписом і в `reply_to` / `answer_to` надсилає текст,
довший за 4096 символів (підпис — за 1024), кількома повідомленнями й повертає їхній список. Текст розрізається
на межі абзацу, інакше речення, інакше слова (з позначкою `...`), а в HTML теги, відкриті в місці розрізу, закриваються
й знову відкриваються в наступній частині. Відповідь (reply) прив'язується до першого повідомлення, `reply_markup` —
до останнього; кожна частина — окремий запит, з типовими значеннями, повторами й rate limit. Ділити можна звичайний
текст, HTML і `entities=`; Markdown дає `ValueError`. Якщо частина не надіслалася, попередні частини так і лишаються
надісланими.

```python
TERMS = "\n\n".join(f"<b>{n}.</b> " + "Goods are delivered within two days of the order. " * 12 for n in range(1, 11))


@bot.on_message(commands="terms")
def terms(message: Message) -> None:
    parts = bot.reply_to(message, TERMS, parse_mode="HTML", split=True)  # a list of the messages sent
    log.info("terms sent in %d messages", len(parts))
```

## Клавіатури й пагінація { #keyboards-and-pagination }

`tgforge.utils.keyboards` будує згенеровані типи клавіатур: `button(text, data=…)` (або `url=`, …: рівно одна дія;
`data` понад 64 байти, дозволені Telegram, дає `ValueError` з назвою кнопки), `inline_keyboard(buttons, columns=…)` і
`reply_keyboard(buttons, columns=…, resize_keyboard=…)` з плаского списку, порізаного на рядки, або з готових рядків.
`pagination(page, pages, prefix=…)` — це рядок `«` `‹` `2/5` `›` `»`, чиї дані `f"{prefix}{page}"` розбирає
фільтр `prefix=`, а `page_of(items, page, per_page=…)` повертає елементи сторінки (сторінки нумеруються з 1).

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

## Callback query: автовідповідь і безпечне редагування { #callback-queries-auto-answer-and-safe-edits }

Telegram показує індикатор завантаження на натиснутій кнопці, доки бот не відповість на callback query. З
`auto_answer_callbacks=True` (типово), якщо запитові підійшов обробник, але не відповів на нього, бот надсилає
порожню відповідь після обробника (а якщо обробник кинув виняток — після обробника помилок); обробник, що відповідає сам,
текстом чи сповіщенням (alert), лишається як є. На запит, якому не підійшов жоден обробник, відповідь не
надсилається.

Методи-скорочення для редагування (`edit_text`, `edit_caption`, `edit_media`, `edit_reply_markup`) із `safe_edits=True`
(типово) вважають помилку Telegram «message is not modified» успіхом: саме таку помилку отримує кнопка, натиснута двічі.
`edit_text(..., fallback="send")` надсилає текст новим повідомленням, якщо старого вже немає або його більше не можна
редагувати. Згенеровані методи `edit_message_*` ніколи не змінюються.

```python
@bot.on_callback_query(prefix="catalog:")
def turn_page(callback_query: CallbackQuery) -> None:
    page = int(str(callback_query.data).removeprefix("catalog:"))
    if callback_query.message is not None:  # the middle button shows the same page again: "not modified", ignored
        bot.edit_text(callback_query.message, text=f"Catalog, page {page}", reply_markup=catalog(page), fallback="send")
    # no answer_callback(...) here: the bot answers after the handler
```

## Отримання файлів { #downloads }

`bot.download(file)` повертає байти отриманого файлу: `file_id`, `File` або будь-якого об'єкта з `file_id`
(`PhotoSize`, `Document`, …). `save_to=` (шлях або двійковий файловий об'єкт) натомість передає його туди потоком;
якщо це шлях, файл спершу записується в тимчасовий файл поруч і переміщується на місце, коли файл отримано повністю.
Після відповіді `429` на отримання файлу бот чекає й починає отримувати його знову, як і для будь-якого виклику
(`flood_retries=`, `max_retry_after=`). URL файлу містить токен, тому він створюється й використовується лише
всередині бота: ніколи не повертається, не пишеться в лог і не потрапляє у виняток.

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

## Фонова робота { #background-work }

`bot.run_in_background(function, *args)` запускає повільну роботу (отримання файлу, звіт, зовнішній API) поза
оновленням і одразу повертає керування: в `Bot` — `concurrent.futures.Future` (звичайна `def`, в окремому потоці), в
`AsyncBot` — `asyncio.Task` (`async def`). Обробник завершується, його воркер бере наступне оновлення, а блокування
стану користувача звільняється: в `AsyncBot` обробник, що оголошує `context`, тримає це блокування до кінця, тож
довгій роботі місце тут. Робота не отримує `context`; передайте їй те, що потрібно. Її виняток потрапляє до обробника
помилок з `update=None`. Зупинка polling чи вебхука, а також `close_client()` чекають на неї.

## Альбоми { #albums }

З `collect_albums=True` (типово) фото й відео, які користувач надсилає разом, надходять одним оновленням: частини
притримуються до 1 с після останньої (або до десятої), після чого `on_message` спрацьовує один раз — з першою
частиною в `message` і всіма частинами по порядку в `context.album` (`[message]` для повідомлення поза альбомом).
Обробник бере альбом, лише якщо кожна частина проходить його фільтри (`content="photo"`, а всередині відео — тоді
пробується наступний обробник). Таймерові потрібен процес, що працює довго: з `process_update` у короткоживучому
циклі подій на кожен запит альбом, якому вже час, чекає на наступне оновлення. Зупинка polling чи вебхука передає
обробникам усі притримані альбоми. За балансувальником навантаження кожен процес бачить лише свої частини альбому.

```python
@bot.on_message(content="photo")
def photos(message: Message, context: Context[Bot]) -> None:
    parts = context.album or [message]
    biggest = [part.photo[-1] for part in parts if part.photo]
    bot.reply_to(message, f"Saving {len(biggest)} photos")
    bot.run_in_background(save_photos, message.chat.id, biggest)
```

## Deep links { #deep-links }

`bot.deep_link(payload)` — це посилання `https://t.me/<bot username>?start=<payload>` (`group=True` — додати бота до
групи); payload — від 1 до 64 символів з `A-Z`, `a-z`, `0-9`, `_` і `-`. Хто його відкриє, той надішле
`/start <payload>`, і payload можна прочитати як `message.start_payload` (`None` для будь-якого іншого повідомлення).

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

## Розсилки { #broadcasts }

`bot.broadcast(chat_ids, send)` викликає `send(chat_id)` для кожного чату по черзі; `bot.broadcast(chat_ids,
copy=message)` натомість копіює заздалегідь підготовлене повідомлення (з медіа й кнопками). Розсилку завжди розподіляє в
часі обмежувач частоти надсилання, хай що каже `rate_limit=`, на `429` вона чекає весь вказаний час, повторює для того
чату до `flood_retries` разів і йде далі попри збої. Звіт, який вона повертає, містить списки `sent` і `blocked` з
ідентифікаторами чатів (бота заблоковано, користувача видалено, бота вилучено з чату, чат не знайдено; з `copy=`
ненайдений чат — це збій, бо бракувати може саме чату-джерела) і пари `failed` `(chat_id, error)`: інші помилки API й
мережі. Будь-який інший виняток (баг у `send`, Ctrl+C) зупиняє розсилку й поширюється далі зі звітом на той момент в
атрибуті `broadcast_report`, тож повторний запуск може пропустити чати з `error.broadcast_report.sent`. Надсилання, яке
Telegram виконав, але відповідь на яке не вдається декодувати (`UndecodableResult`), зараховується до `sent` із
попередженням. З обробника запускайте її через `bot.run_in_background(bot.broadcast, chat_ids, send)`.

```python
def send_news(chat_id: int) -> None:
    bot.send_message(chat_id, "Tea is 10% off today")


subscribers = [384719265, 528193746, 610245873]  # from your database
report = bot.broadcast(subscribers, send_news)
log.info("news: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))
```

## Обмеження частоти { #throttling }

`throttle=N` дозволяє обробникові спрацьовувати щонайбільше раз на `N` секунд для кожного користувача в кожному
чаті. Оновлення всередині цього вікна відкидається (інші обробники не пробуються); перше з кожного вікна потрапляє
до `@bot.on_throttled`, тож користувач почує «не так швидко» один раз, а не на кожне повідомлення. Без
`on_throttled` такі оновлення відкидаються мовчки, і `run_polling` / `run_webhook` під час запуску пишуть про це
попередження в лог. Вікна зберігаються в процесі.

```python
@bot.on_message(commands="report", throttle=30)
def daily_report(message: Message) -> None:
    bot.reply_to(message, "Today: 3 orders, 2 delivered")


@bot.on_throttled
def slow_down(message: Message) -> None:
    bot.answer_to(message, "One report per 30 seconds, please")
```

## В AsyncBot { #on-asyncbot }

Ті самі імена, з `await` там, де є виклик (`download`, `deep_link`, `broadcast`, методи надсилання);
`run_in_background` приймає `async def` і викликається без `await`, а `send` розсилки — це `async def`.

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
