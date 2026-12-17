# Udogodnienia { #conveniences }

Warstwa nad Bot API, która nigdy nie zmienia w nim nazw: wygenerowane metody zachowują swoje nazwy i parametry, a każde
automatyczne udogodnienie można wyłączyć. Każde działa tak samo w `AsyncBot`, z `await` tam, gdzie jest wywołanie.

Przykłady używają `TOKEN`, tokenu twojego bota od @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, jak w [kompletnym
bocie](index.md#a-complete-bot)), `CHAT_ID`, id czatu, do którego bot może pisać, oraz `bot`,
`Bot(TOKEN)` z handlerami jak na stronie [Obsługa aktualizacji](handling-updates.md).

## Opcje bota: wartości domyślne, ponowienia, rate limit { #bot-options-defaults-retries-rate-limit }

Wartości domyślne podane raz w `Bot(...)` / `AsyncBot(...)` wypełniają parametr wszędzie tam, gdzie wywołanie go
pomija: `parse_mode`, `link_preview` (`False` wyłącza podglądy linków; `link_preview_options=` daje pełną kontrolę),
`protect_content` i `disable_notification`. Docierają do metod, metod-skrótów i `bot.call(...)`, a także do struktur
wysyłanych wewnątrz wywołania (podpisów grupy multimediów, tekstów wyników inline). Jawna wartość ma pierwszeństwo;
`parse_mode=""` wysyła jedno wywołanie jako zwykły tekst, a wywołanie z `entities=` nie dostaje domyślnego `parse_mode`.

```python
store_bot = Bot(TOKEN, parse_mode="HTML", link_preview=False, disable_notification=True, rate_limit=True)
store_bot.send_message(CHAT_ID, "<b>Tea</b> is back in stock: https://example.com/tea")
store_bot.send_message(CHAT_ID, "Write <b> for bold", parse_mode="")  # this one is plain text
```

Odpowiedź `429 Too Many Requests` oznacza, że Telegram nie przetworzył żądania, więc bot wysyła je ponownie dokładnie
po podanym w niej `retry_after`, zapisując ostrzeżenie w logu: najwyżej `flood_retries=3` razy, a przy `retry_after`
powyżej `max_retry_after=60` sekund od razu zgłaszany jest wyjątek, więc handler nigdy nie zawiśnie na godzinę. Nic
innego nie jest powtarzane: odpowiedź `5xx` może przyjść już po wykonaniu wywołania przez Telegram, więc zgłaszany jest
wyjątek (ponawiane jest tylko żądanie, które nigdy nie opuściło bota, `connect_retries=`).

`rate_limit=True` (domyślnie wyłączone) rozkłada w czasie wywołania wysyłające wiadomość do czatu, zanim zostaną
wysłane: najwyżej 1 na sekundę na czat, 20 na minutę na grupę lub kanał i 30 w dowolnej sekundzie na całego bota.
Limity są ścisłe, nigdy wyższe niż limity Telegrama (bez dodatkowych serii), i działają w obrębie procesu: kilka procesów
jednego bota nie koordynuje się ze sobą. Większość botów nigdy tego nie potrzebuje; `bot.broadcast(...)` i tak sam
rozkłada swoje wywołania w czasie.

Wszystkie opcje `Bot(...)`; `AsyncBot(...)` przyjmuje te same (`client=` to `httpx.AsyncClient`, `transport=` to
`httpx.AsyncBaseTransport`, `storage=` to `AsyncStorage` lub synchroniczny `Storage`):

| Opcja | Domyślnie | Co robi |
|---|---|---|
| `token` | wymagana | Token od @BotFather. |
| `base_url` | `"https://api.telegram.org"` | Serwer Bot API: lokalny serwer Bot API, jeśli go uruchamiasz. |
| `client` | `None` | Twój własny `httpx.Client` (proxy, limity, timeouty); zamykasz go sam. |
| `transport` | `None` | `httpx.BaseTransport` dla własnego klienta bota (`httpx.MockTransport` w testach). |
| `connect_retries` | `3` | Ile razy jest ponownie wysyłane żądanie, które nigdy nie opuściło bota (`0`: wyłączone). |
| `connect_backoff` | `0.5` | Sekundy przed pierwszym takim ponowieniem, podwajane przed każdym kolejnym (najwyżej 30). |
| `flood_retries` | `3` | Ile razy jest ponownie wysyłane wywołanie odrzucone z `TooManyRequests` (`0`: wyłączone). |
| `max_retry_after` | `60.0` | Przy `retry_after` powyżej tylu sekund wyjątek jest zgłaszany od razu, zamiast czekać, aż ten czas minie. |
| `rate_limit` | `False` | Rozkłada w czasie wysyłanie wiadomości, by mieściło się w limitach Telegrama: 1/s na czat, 20/min na grupę, 30/s łącznie. |
| `safe_edits` | `True` | Skróty `edit_*` traktują `MessageNotModified` (nic się nie zmieniło) jako sukces. |
| `auto_answer_callbacks` | `True` | Odpowiada na callback query, na które pasujący handler nie odpowiedział. |
| `collect_albums` | `True` | Przekazuje album do obsługi raz, z jego częściami w `context.album`. |
| `storage` | `None` | Gdzie `bot.state(...)` trzyma stan dialogu (domyślnie nowy `MemoryStorage`). |
| `state_ttl` | `2592000` | Po ilu sekundach od ostatniego zapisu stan wygasa, chyba że magazyn ma `ttl=` (`None`: nigdy). |
| `max_state_size` | `1048576` | Największy zakodowany rekord stanu w bajtach, chyba że magazyn ustawia własny (`None`: bez limitu). |
| `parse_mode` | `None` | Domyślny `parse_mode` każdego wywołania (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` wyłącza podglądy linków w każdym wywołaniu. |
| `link_preview_options` | `None` | Domyślne `link_preview_options` każdego wywołania (nie razem z `link_preview`). |
| `protect_content` | `None` | Domyślna wartość `protect_content` każdego wywołania. |
| `disable_notification` | `None` | Domyślna wartość `disable_notification` każdego wywołania. |

## Wyłączanie udogodnień { #switching-conveniences-off }

Te automatyczne udogodnienia są domyślnie włączone:

| Przełącznik | Domyślnie | Aby wyłączyć | Co robi |
|---|---|---|---|
| `safe_edits` | `True` | `False` | Skróty `edit_*` traktują `MessageNotModified` (nic się nie zmieniło) jako sukces. |
| `auto_answer_callbacks` | `True` | `False` | Odpowiada na callback query, na które pasujący handler nie odpowiedział. |
| `collect_albums` | `True` | `False` | Przekazuje album do obsługi raz, z jego częściami w `context.album`. |
| `flood_retries` | `3` | `0` | Ile razy jest ponownie wysyłane wywołanie odrzucone z `TooManyRequests` (`0`: wyłączone). |

Gdy wszystkie są wyłączone i nie ma wartości domyślnych, bot wysyła dokładnie te żądania, które opisują zwykłe
wywołania Bot API:

```python
plain_bot = Bot(TOKEN, safe_edits=False, auto_answer_callbacks=False, collect_albums=False, flood_retries=0)
```

## HTML { #html }

`tgforge.utils.html` tworzy znaczniki dla `parse_mode="HTML"`: `bold`, `italic`, `underline`, `strikethrough`,
`spoiler`, `code`, `pre`, `link`, `mention`, `blockquote`, `custom_emoji`, `escape` i `join`. Zwykłe argumenty `str`
są escapowane (`<name>` klienta pozostaje tekstem), a wyniki to ciąg `Html`, który nie jest escapowany ponownie, więc
funkcje pomocnicze można zagnieżdżać. `+` i f-stringi dają zwykły `str`: łącz je przez `html.join(...)`.

```python
from tgforge.utils import html

customer = "Taras <the tea lover>"
receipt = html.join([html.bold("Order #17"), " for ", customer, "\n", html.link("Track it", "https://example.com/17")])
bot.send_message(CHAT_ID, receipt, parse_mode="HTML")
```

## Długie teksty { #long-texts }

`split=True` w `send_message`, w metodach `send_<media>` z podpisem oraz w `reply_to` / `answer_to` wysyła tekst
dłuższy niż 4096 znaków (podpis dłuższy niż 1024) jako kilka wiadomości i zwraca ich listę. Tnie na granicy akapitu,
w przeciwnym razie zdania, a w ostateczności słowa (oznaczając to `...`), a w HTML zamyka znaczniki otwarte w miejscu
cięcia i otwiera je ponownie w następnej części. Odpowiedź (reply) trafia do pierwszej wiadomości, `reply_markup` do
ostatniej; każda część to jedno żądanie, z wartościami domyślnymi, ponowieniami i rate limitem. Dzielone są zwykły
tekst, HTML i `entities=`; Markdown daje `ValueError`. Jeśli wysłanie części się nie powiedzie, części przed nią
pozostają wysłane.

```python
TERMS = "\n\n".join(f"<b>{n}.</b> " + "Goods are delivered within two days of the order. " * 12 for n in range(1, 11))


@bot.on_message(commands="terms")
def terms(message: Message) -> None:
    parts = bot.reply_to(message, TERMS, parse_mode="HTML", split=True)  # a list of the messages sent
    log.info("terms sent in %d messages", len(parts))
```

## Klawiatury i paginacja { #keyboards-and-pagination }

`tgforge.utils.keyboards` buduje wygenerowane typy klawiatur: `button(text, data=…)` (lub `url=`, …: dokładnie jedna
akcja; `data` powyżej 64 bajtów dozwolonych przez Telegram daje `ValueError` z nazwą przycisku),
`inline_keyboard(buttons, columns=…)` i `reply_keyboard(buttons, columns=…, resize_keyboard=…)` z płaskiej listy
pociętej na wiersze lub z gotowych wierszy. `pagination(page, pages, prefix=…)` to wiersz `«` `‹` `2/5` `›` `»`,
którego dane `f"{prefix}{page}"` odczytuje filtr `prefix=`, a `page_of(items, page, per_page=…)` wycina elementy danej
strony (strony liczone są od 1).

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

## Callback query: automatyczna odpowiedź i bezpieczna edycja { #callback-queries-auto-answer-and-safe-edits }

Telegram pokazuje wskaźnik ładowania na naciśniętym przycisku, dopóki bot nie odpowie na callback query. Z
`auto_answer_callbacks=True` (domyślnie), gdy handler pasował do zapytania i na nie nie odpowiedział, bot wysyła pustą
odpowiedź po handlerze (i po handlerze błędów, jeśli handler zgłosił wyjątek); handler, który odpowiada sam, tekstem
lub alertem, pozostaje nietknięty. Na zapytanie, do którego nie pasuje żaden handler, odpowiedź nie jest wysyłana.

Skróty edycji (`edit_text`, `edit_caption`, `edit_media`, `edit_reply_markup`) z `safe_edits=True` (domyślnie)
traktują błąd Telegrama „message is not modified” jako sukces — właśnie to dostaje przycisk naciśnięty dwukrotnie.
`edit_text(..., fallback="send")` wysyła tekst jako nową wiadomość, gdy wiadomości już nie ma lub nie można jej już
edytować. Wygenerowane metody `edit_message_*` nigdy nie są zmieniane.

```python
@bot.on_callback_query(prefix="catalog:")
def turn_page(callback_query: CallbackQuery) -> None:
    page = int(str(callback_query.data).removeprefix("catalog:"))
    if callback_query.message is not None:  # the middle button shows the same page again: "not modified", ignored
        bot.edit_text(callback_query.message, text=f"Catalog, page {page}", reply_markup=catalog(page), fallback="send")
    # no answer_callback(...) here: the bot answers after the handler
```

## Pobieranie plików { #downloads }

`bot.download(file)` zwraca bajty odebranego pliku: `file_id`, `File` lub dowolnego obiektu z `file_id`
(`PhotoSize`, `Document`, …). `save_to=` (ścieżka lub binarny obiekt pliku) zamiast tego zapisuje go tam strumieniowo;
przy ścieżce dane trafiają najpierw do pliku tymczasowego obok, który po zakończeniu jest przenoszony na miejsce. Na
odpowiedź `429` przy pobieraniu bot odczekuje wskazany czas i zaczyna pobieranie od nowa, jak przy każdym wywołaniu
(`flood_retries=`, `max_retry_after=`). URL pliku zawiera token, więc jest budowany i używany tylko wewnątrz bota:
nigdy nie jest zwracany, zapisywany w logu ani umieszczany w wyjątku.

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

## Praca w tle { #background-work }

`bot.run_in_background(function, *args)` uruchamia powolną pracę (pobieranie pliku, raport, zewnętrzne API) poza
aktualizacją i od razu zwraca sterowanie: w `Bot` — `concurrent.futures.Future` (zwykła funkcja `def`, we własnym
wątku), w `AsyncBot` — `asyncio.Task` (`async def`). Handler kończy działanie, jego worker bierze następną
aktualizację, a blokada stanu użytkownika zostaje zwolniona: w `AsyncBot` handler deklarujący `context` trzyma tę
blokadę do końca, więc długa praca powinna trafić właśnie tutaj. Praca nie dostaje `context`; przekaż jej to, czego
potrzebuje. Jej wyjątek trafia do handlera błędów z `update=None`. Zatrzymanie pollingu lub webhooka, a także
`close_client()`, czekają na nią.

## Albumy { #albums }

Z `collect_albums=True` (domyślnie) zdjęcia i filmy, które użytkownik wysyła razem, docierają jako jedna aktualizacja:
części są wstrzymywane do 1 s po ostatniej (lub do dziesiątej), po czym `on_message` uruchamia się raz, z pierwszą
częścią jako `message` i wszystkimi częściami, po kolei, w `context.album` (`[message]` dla wiadomości spoza albumu).
Handler przyjmuje album tylko wtedy, gdy każda część przechodzi jego filtry (`content="photo"`, a w środku film:
próbowany jest następny handler). Timer wymaga długo działającego procesu: przy `process_update` w krótkotrwałej pętli
zdarzeń na każde żądanie album, na który już pora, czeka na następną aktualizację. Zatrzymanie pollingu lub webhooka
przekazuje handlerom wstrzymane albumy. Za load balancerem każdy proces widzi tylko swoje części albumu.

```python
@bot.on_message(content="photo")
def photos(message: Message, context: Context[Bot]) -> None:
    parts = context.album or [message]
    biggest = [part.photo[-1] for part in parts if part.photo]
    bot.reply_to(message, f"Saving {len(biggest)} photos")
    bot.run_in_background(save_photos, message.chat.id, biggest)
```

## Deep linki { #deep-links }

`bot.deep_link(payload)` to link `https://t.me/<bot username>?start=<payload>` (`group=True`: dodanie bota do
grupy); payload to od 1 do 64 znaków spośród `A-Z`, `a-z`, `0-9`, `_` i `-`. Kto go otworzy, wysyła
`/start <payload>`, odczytywane z powrotem jako `message.start_payload` (`None` dla każdej innej wiadomości).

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

## Rozsyłki { #broadcasts }

`bot.broadcast(chat_ids, send)` wywołuje `send(chat_id)` dla każdego czatu, jeden po drugim; `bot.broadcast(chat_ids,
copy=message)` zamiast tego kopiuje przygotowaną wiadomość (z zachowaniem multimediów i przycisków). Tempo rozsyłki
zawsze wyznacza ogranicznik częstotliwości wysyłania, niezależnie od `rate_limit=`; na `429` rozsyłka czeka pełny
wskazany czas, ponawia dla danego czatu do `flood_retries` razy i mimo niepowodzeń idzie dalej. Zwrócony raport zawiera
listy `sent` i `blocked` z identyfikatorami czatów (bot został zablokowany, użytkownik usunięty, bot wyrzucony, czat nie
znaleziony; przy `copy=` nieznaleziony czat to niepowodzenie, bo brakować może właśnie czatu źródłowego) oraz pary
`failed` `(chat_id, error)`: inne błędy API i sieci. Każdy inny wyjątek (błąd w `send`, Ctrl+C) przerywa rozsyłkę i jest
propagowany dalej z dotychczasowym raportem w atrybucie `broadcast_report`, więc ponowne uruchomienie może pominąć czaty
z `error.broadcast_report.sent`. Wysyłka, którą Telegram wykonał, ale której odpowiedzi nie da się zdekodować
(`UndecodableResult`), liczy się jako `sent`, z ostrzeżeniem. Z handlera uruchamiaj ją przez
`bot.run_in_background(bot.broadcast, chat_ids, send)`.

```python
def send_news(chat_id: int) -> None:
    bot.send_message(chat_id, "Tea is 10% off today")


subscribers = [384719265, 528193746, 610245873]  # from your database
report = bot.broadcast(subscribers, send_news)
log.info("news: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))
```

## Ograniczanie częstotliwości { #throttling }

`throttle=N` pozwala handlerowi uruchomić się najwyżej raz na `N` sekund dla każdego użytkownika w każdym czacie.
Aktualizacja w tym oknie jest odrzucana (żaden inny handler nie jest próbowany); pierwsza z każdego okna trafia do
`@bot.on_throttled`, więc użytkownik usłyszy „zwolnij” raz, a nie przy każdej wiadomości. Bez `on_throttled` takie
aktualizacje są odrzucane po cichu, a `run_polling` / `run_webhook` przy starcie zapisują o tym ostrzeżenie w logu.
Okna są przechowywane w procesie.

```python
@bot.on_message(commands="report", throttle=30)
def daily_report(message: Message) -> None:
    bot.reply_to(message, "Today: 3 orders, 2 delivered")


@bot.on_throttled
def slow_down(message: Message) -> None:
    bot.answer_to(message, "One report per 30 seconds, please")
```

## W AsyncBot { #on-asyncbot }

Te same nazwy, z `await` tam, gdzie jest wywołanie (`download`, `deep_link`, `broadcast`, metody wysyłające);
`run_in_background` przyjmuje `async def` i jest wywoływany bez `await`, a `send` rozsyłki to `async def`.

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
