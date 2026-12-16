<!-- source: handling-updates.md sha256:f9dab5c8bcc53f5c6275c6621e7dacf9ccd06406829e629fa2cb1ab498bf4183 -->

# Obsługa aktualizacji { #handling-updates }

Handlery rejestruje się dekoratorami `on_<kind>`, po jednym na każdy typ aktualizacji (`on_message`, `on_callback_query`,
`on_inline_query`, `on_chat_member`, …). Handler otrzymuje zawartość aktualizacji: `Message`, `CallbackQuery` i tak
dalej. Filtry to argumenty dekoratora przekazywane po nazwie. Handlery jednego typu są sprawdzane w kolejności
rejestracji; aktualizację obsługuje pierwszy, którego wszystkie filtry przechodzą.

Przykłady używają `TOKEN`, tokenu twojego bota od @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, jak w [kompletnym
bocie](https://tgforge.riadov.app/#a-complete-bot)), `CHAT_ID` i `USER_ID`, id czatu i użytkownika, których bot zna,
oraz `SECRET`, sekretnego tokenu webhooka, losowego ciągu, który wybierasz sam.

```python
from tgforge import Bot
from tgforge.types import Message

bot = Bot(TOKEN)


@bot.on_message(commands="start")
def start(message: Message) -> None:
    bot.reply_to(message, "Hi! Send me an order number, like #17.")


@bot.on_message(text=["hi", "hello"], chat_type="private")
def greet(message: Message) -> None:
    bot.answer_to(message, "Hello!")


@bot.on_message(regexp=r"#\d+")
def order(message: Message) -> None:
    bot.reply_to(message, "Order #17 is ready", parse_mode="HTML")


@bot.on_message(commands="ban", chat_type=["group", "supergroup"], admin_only=True)
def ban(message: Message) -> None:
    bot.answer_to(message, "Only admins get here")
```

Filtry (muszą przejść wszystkie podane; lista oznacza dowolną z jej wartości):

<!-- generated: filters -->
<!-- /generated -->

Każdy dekorator przyjmuje tylko filtry, które mają sens dla jego typu (tabela poniżej), a błędna wartość
(`chat_type="privat"`, pusta lista) jest błędem już w chwili wykonania dekoratora, a nie dopiero gdy nadejdzie
aktualizacja.

<!-- generated: filter-kinds -->
<!-- /generated -->

Metody-skróty takie jak `bot.reply_to(message, …)` powyżej to metody bota, które przyjmują otrzymany obiekt i odczytują
z niego id czatu, wiadomości lub zapytania, więc przekazujesz tylko to, co chcesz powiedzieć. Mają te same nazwy w `Bot`
i `AsyncBot` i wywołują jedną wygenerowaną metodę (`reply_to` → `send_message`), więc pozostałe parametry tej metody
są dostępne: pozycyjna część skrótu to to, co pozycyjna część metody zostawia po otrzymanym obiekcie (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` z opcjonalnym tekstem), reszta tylko po nazwie. Wszystkie skróty:

<!-- generated: shortcuts -->
<!-- /generated -->

## Routery { #routers }

`Router` ma te same dekoratory i filtry; `bot.include(router)` dodaje jego handlery w tym miejscu kolejności.
Routerom jest obojętne, czy trafią do `Bot`, czy do `AsyncBot`, więc moduł z handlerami można użyć ponownie.

```python
from tgforge.router import Router
from tgforge.types import CallbackQuery

orders = Router()


@orders.on_callback_query(prefix="order:")
def order_button(callback_query: CallbackQuery) -> None:
    bot.answer_callback(callback_query, text="Confirmed")
    if callback_query.message is not None:
        bot.edit_text(callback_query.message, text="Order #17 confirmed")


bot.include(orders)
```

## Middleware { #middleware }

Middleware opakowuje obsługę każdej aktualizacji, także tych, do których nie pasuje żaden handler. Otrzymuje `Update`
i `call_next`; jeśli nie wywoła `call_next()`, aktualizacja zostaje pominięta. Pierwszy zarejestrowany middleware jest
najbardziej zewnętrzny.

```python
import logging
import time

from tgforge.types import Update

log = logging.getLogger("orders_bot")


@bot.middleware
def timing(update: Update, call_next) -> None:
    started = time.monotonic()
    call_next()
    log.info("update %s took %.3f s", update.update_id, time.monotonic() - started)
```

## Błędy { #errors }

Wyjątek z handlera, filtra lub middleware trafia razem z aktualizacją do handlera błędów, a obsługa aktualizacji toczy
się dalej. Bez handlera błędów wyjątek jest zapisywany w logu wraz z tracebackiem (token nigdy nie pojawia się
w logach). Aktualizacja, której ta wersja nie potrafi zdekodować, przychodzi jako `UndecodableUpdate` z surowymi
danymi. Wyjątek z pracy w tle uruchomionej przez `bot.run_in_background(...)` przychodzi z `update` (i `context`)
równym `None`: wykonywała się poza jakąkolwiek aktualizacją.

```python
from tgforge.errors import BotBlocked, UndecodableUpdate


@bot.on_error
def on_error(error: Exception, update: Update | None) -> None:
    if isinstance(error, BotBlocked):
        return  # the user blocked the bot
    if isinstance(error, UndecodableUpdate):
        log.warning("skipped an update tgforge cannot read yet: %r", error.raw)
        return
    log.error("update failed: %s", update, exc_info=error)
```

Odpowiedź Telegrama z błędem zgłasza wyjątek będący podklasą `TelegramError` dla jej kodu (`BadRequest`, `Forbidden`,
…). Każdy tekst błędu znaleziony w źródłach serwera Bot API ma własną klasę, a jej komunikat o błędzie kończy się
wskazówką, co zrobić (każdy inny tekst zgłasza klasę dla swojego kodu); te, które boty dostają najczęściej:

<!-- generated: errors -->
<!-- /generated -->

Rozróżniaj niepowodzenia wywołania po klasie: `TelegramError` — Telegram odmówił, nic nie zostało zrobione;
`NetworkError` / `TimedOut` (`TransportError`) — odpowiedź nie nadeszła, wywołanie mogło zostać wykonane; `BadResponse`
(`TransportError`) — odpowiedziało coś innego niż Bot API; `UndecodableResult` — wywołanie zostało wykonane, ale jego
wyniku nie da się zdekodować (dodatek Bot API nowszy niż to wydanie): nigdy go nie powtarzaj, `error.raw` zawiera wynik
jako zwykły JSON, tak jak zwraca go `bot.call(...)`.

## Kontekst { #context }

Handler, middleware lub handler błędów, który deklaruje jeszcze jeden parametr pozycyjny, otrzymuje kontekst
aktualizacji (tutaj nazwany `context`; każda nazwa zadziała, bo jest przekazywany pozycyjnie): `context.bot`,
`context.update` (całe `Update`) i jego autora, `context.user` oraz `context.chat` (`None`, gdy aktualizacja ich nie
ma: post na kanale nie ma użytkownika, inline query nie ma czatu). Dla funkcji, które go nie deklarują, nic nie jest
tworzone, a middleware, handler i handler błędów jednej aktualizacji otrzymują ten sam obiekt. Dodaj adnotację
`Context[Bot]` lub `Context[AsyncBot]`, aby otypować `context.bot`.

```python
from tgforge.context import Context


@bot.middleware
def audit(update: Update, call_next, context: Context[Bot]) -> None:
    if context.user is not None and context.chat is not None:
        log.info("update %s from user %s in chat %s", update.update_id, context.user.id, context.chat.id)
    call_next()
```

## Stan { #state }

Stan należy do użytkownika w czacie: ten sam użytkownik prowadzi jeden dialog na czacie prywatnym, a inny w grupie.
`context.state` to stan tego użytkownika w tym czacie (`str` lub `None`, gdy nie jest ustawiony), a `context.data` to
`dict` z jego danymi; oba obsługuje się zwykłymi operacjami na atrybucie i na `dict`, tak samo w `Bot` i `AsyncBot`,
a zapisywane są raz, po powrocie z handlera, i nie są zapisywane, gdy handler zgłosi wyjątek. Filtr `state=` wybiera
handler dla danego kroku: nazwa, lista nazw, `""` dla braku stanu albo `"*"` dla dowolnego stanu.

```python
@bot.on_message(commands="order")
def new_order(message: Message, context: Context[Bot]) -> None:
    context.state = "address"
    context.data["items"] = bot.data["menu"][:1]
    bot.reply_to(message, "Where should we deliver it?")


@bot.on_message(state="address", content="text")
def address(message: Message, context: Context[Bot]) -> None:
    context.data["address"] = message.text
    context.state = None  # the dialog is over; the data stays for the next order
    discount = context.data.get("discount", 0)
    bot.reply_to(message, f"{', '.join(context.data['items'])} to {message.text}, {discount}% off")


@bot.on_message(commands="cancel", state="*")
def cancel(message: Message, context: Context[Bot]) -> None:
    context.state = None
    bot.answer_to(message, "Cancelled")
```

`bot.state(...)` daje dostęp do stanu użytkownika tam, gdzie nie ma pod ręką aktualizacji: w narzędziu
administracyjnym, zaplanowanym zadaniu, innym wątku. Przekaż otrzymany obiekt (`bot.state(message)`,
`bot.state(callback_query)`) albo identyfikatory (samo `user_id=` to prywatny czat użytkownika, dla grupy dodaj
`chat_id=`). Jego metody, `get()`, `set(state)`, `clear()`, `get_data()`, `set_data(data)` i `update_data(**values)`,
od razu czytają z magazynu i zapisują do niego; w `AsyncBot` wywołuje się je z `await`.

```python
def give_discount(user_id: int, percent: int) -> None:
    """Called by an admin command or a scheduler."""
    bot.state(user_id=user_id).update_data(discount=percent)


give_discount(USER_ID, 10)
```

`bot.data` to zwykły `dict` współdzielony przez wszystkie handlery i middleware bota, trzymany w pamięci i nigdy nie
zapisywany: miejsce na konfigurację, pule połączeń z bazą danych i inne obiekty, które nie należą do pojedynczego
użytkownika.

```python
bot.data["menu"] = ["tea", "coffee"]
```

Przy `workers=` większym niż 1 dwie aktualizacje tego samego użytkownika w tym samym czacie, które korzystają ze stanu,
nigdy nie są obsługiwane jednocześnie: każda trzyma wewnątrzprocesową blokadę dla tego klucza, dopóki nie zostanie
obsłużona (łącznie z zapisem, a po błędzie także z handlerem błędów), podczas gdy inni użytkownicy są obsługiwani
równolegle. W `Bot` blokada jest zakładana przy pierwszym odczycie stanu (`context.state`, `context.data` lub
sprawdzenie `state=`); w `AsyncBot` — gdy tylko `context` zostanie przekazany do middleware, handlera lub handlera
błędów albo wykona się sprawdzenie `state=`, więc tam już samo zadeklarowanie `context` liczy się jako użycie stanu
i szereguje aktualizacje jednego użytkownika w jednym czacie (`context.state` to atrybut i nie może czekać z `await` na
blokadę trzymaną przez inną aktualizację). Długa praca powinna trafić do `bot.run_in_background(...)`, która nie trzyma
blokady, a handler, który potrzebuje tylko użytkownika, odczytuje `message.from_user` (`callback_query.from_user`, …)
zamiast deklarować `context`.
`bot.state(...)` nie zakłada blokady (handler może go wywołać dla własnego użytkownika): jego zapisy trafiają prosto do
magazynu, a jeśli akurat obsługiwana jest aktualizacja tego użytkownika, która zmienia `context.state` /
`context.data`, wygrywa jej zapis. Między procesami współdzielącymi jeden magazyn również wygrywa ostatni zapis.

## Magazyny stanu { #storages }

Stan znajduje się w magazynie bota, `storage=` w `Bot(...)` / `AsyncBot(...)`. Domyślny `MemoryStorage()` trzyma go
w procesie, więc ginie przy restarcie. `SqliteStorage` trzyma go w pliku bazy danych SQLite (biblioteka standardowa,
bez serwera), więc zrestartowany bot kontynuuje dialogi; plik może zawierać też twoje własne tabele. Oba działają
z oboma botami (`AsyncBot` uruchamia SQLite w wątku roboczym). Boty nigdy nie zamykają magazynu: robi to ten, kto go
utworzył (`close()` albo blok `with`).

Wygasanie jest domyślnie włączone: każdy wbudowany magazyn zapomina stan i dane klucza 30 dni po ostatnim zapisie
(`DEFAULT_STATE_TTL`), więc porzucone dialogi się nie gromadzą. `ttl=` (w sekundach) ustawia inny czas, `ttl=None`
wyłącza wygasanie: stan to stan dialogu, więc to, co ma żyć zawsze, trzymaj we własnej bazie danych albo przekaż
`ttl=None`. Zakodowany rekord stanu ma najwyżej 1 MiB (`DEFAULT_MAX_RECORD_SIZE`, `max_record_size=` w magazynie,
`None` bez limitu); większy powoduje `StateTooLarge` (z `tgforge.state`), zanim cokolwiek zostanie zapisane, więc
zapisany rekord zostaje bez zmian.

Bot ma te same dwa limity, `state_ttl=` i `max_state_size=` w `Bot(...)` / `AsyncBot(...)`, z tymi samymi wartościami
domyślnymi i `None`, by wyłączyć każdy z nich. Wartość podana magazynowi wygrywa z wartością bota, a wartość bota
z domyślną: bot przekazuje swoje wartości wbudowanemu magazynowi dla opcji, których magazynowi nie podano (także
`MemoryStorage`, który tworzy domyślnie). Boty współdzielące jeden magazyn muszą więc podać te same wartości, inaczej
drugi powoduje `ValueError` przy tworzeniu. Własny magazyn sam decyduje o swoim wygasaniu; `max_state_size=` i tak go
dotyczy.

```python
from tgforge.state import SqliteStorage

storage = SqliteStorage("bot_state.sqlite3", ttl=7 * 24 * 3600)  # forget dialogs untouched for 7 days
shop_bot = Bot(TOKEN, storage=storage, max_state_size=64 * 1024)  # the storage's ttl=, the bot's size limit
```

Redis wymaga extra, `pip install "tgforge[redis]"`, i ma własny moduł: `RedisStorage` przyjmuje klienta
`redis.Redis` (oba boty; `AsyncBot` uruchamia go w wątku roboczym), `AsyncRedisStorage` klienta
`redis.asyncio.Redis` (tylko `AsyncBot`). O wygasanie kluczy dba sam Redis (`SET … PX`).

```python
import redis
import redis.asyncio

from tgforge.state.redis import AsyncRedisStorage, RedisStorage

redis_bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(host="localhost"), ttl=24 * 3600))
async_redis_bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis(), prefix="shop:"))
```

Kilka botów może współdzielić jeden magazyn (jeden plik SQLite, jedną bazę Redis): każdy klucz zaczyna się od id bota,
czyli części tokena przed `:`, więc ich dialogi nigdy się nie mieszają. Token, który nie ma tam liczby całkowitej,
powoduje `ValueError` przy tworzeniu bota. W Redis klucz to `tgforge:<bot id>:<chat id>:<user id>`: id bota pochodzi
z tokena i nigdy się nie zmienia, w przeciwieństwie do username bota; `prefix=` zastępuje tylko `tgforge:`, id bota
zostaje.

Redis nie ma limitu pamięci dla pojedynczego prefiksu kluczy: ogranicz pamięć całego serwera przez `maxmemory`
i ustaw `maxmemory-policy noeviction`, by pełny serwer odmawiał zapisu (zapis kończy się błędem), zamiast po cichu
usuwać dialogi. Gdy użytkownik Redis projektu jest ograniczony wzorcem kluczy ACL, wzorzec musi obejmować prefiks,
np. `~tgforge:*` (albo ustaw `prefix=` pod wzorzec).

Własny magazyn to trzy metody operujące na bajtach, `get(key)`, `set(key, value)` i `delete(key)` (`async def` dla
`AsyncBot`): format rekordu i klucz należą do tgforge (`tgforge.state.Storage` / `AsyncStorage`).

## Long polling { #long-polling }

```python
bot.run_polling()
```

`run_polling()` działa do wywołania `bot.stop_polling()` (z handlera lub innego wątku) albo do Ctrl+C. Prosi Telegram
tylko o typy aktualizacji, które mają handlery (`allowed_updates=`, aby wybrać samemu), ponawia żądania po błędach sieci
i odpowiedziach `429` / `5xx` z rosnącym opóźnieniem, a zatrzymuje się z błędem przy złym tokenie (`Unauthorized`) lub
drugiej instancji (`Conflict`). Aktualizacje obsługuje jednocześnie `workers=2` wątków (`workers=1`, aby jedna po
drugiej); zatrzymanie czeka na trwające handlery i potwierdza obsłużone aktualizacje, więc żadna nie zostanie
dostarczona dwa razy. W Windows Ctrl+C w trakcie zapytania long poll zadziała, gdy zapytanie wróci — w granicach
`timeout` odpytywania (domyślnie 10 s); w Linuksie i macOS od razu.

`bot.health()` mówi, czy odpytywanie żyje (`running`, `last_poll_at`, `age`, `healthy`: domyślnie czy `getUpdates`
dostał odpowiedź w ciągu ostatnich `2 * (timeout + 30)` sekund). `run_polling(health_port=8080)` udostępnia go też pod
`GET /health` (200 `ok <age>`, w przeciwnym razie 503 `stale <age>`; nic więcej, żadnego tokenu) na `127.0.0.1`, co
wystarcza dla `healthcheck` Dockera, który działa wewnątrz kontenera. Obrazy slim nie mają `curl`; sprawdzaj
Pythonem:

```yaml
services:
  bot:
    build: .
    restart: always
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=5)"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Nigdy nie publikuj portu health; `health_host="0.0.0.0"` tylko dla sprawdzania z innego kontenera w jego sieci.

## AsyncBot { #asyncbot }

To samo z handlerami, middleware i handlerem błędów jako `async def` oraz z `await`; `workers` to zadania asyncio.

```python
import asyncio

from tgforge import AsyncBot
from tgforge.types import Message


async def main() -> None:
    async with AsyncBot(TOKEN) as bot:

        @bot.on_message(commands="start")
        async def start(message: Message) -> None:
            await bot.reply_to(message, "Hi!")

        @bot.on_message(content="photo")
        async def photo(message: Message) -> None:
            await bot.answer_to(message, "Nice photo", disable_notification=True)

        await bot.run_polling(workers=8)


asyncio.run(main())
```

## Webhook { #webhook }

`run_webhook(url)` obsługuje webhook za pomocą biblioteki standardowej i jest przeznaczony do pracy za reverse proxy
(nginx, Caddy), które terminuje HTTPS: domyślnie nasłuchuje na `127.0.0.1:8080`, wywołuje `setWebhook` z losowym
tokenem sekretnym i typami aktualizacji, które mają handlery, oraz odrzuca żądania bez tego sekretu. `stop_webhook()`
zatrzymuje go w ten sam łagodny sposób co polling. W `AsyncBot` wywołuje się go z `await`.

Port wystawiony na zewnątrz trzymaj za proxy, także z `host="0.0.0.0"` albo `ssl_context=`: własne limity serwera
(najwyżej 150 połączeń z jednego adresu klienta i 200 łącznie, 5 s na wiersz żądania i nagłówki) sprawiają, że zalew
wolnych połączeń łatwiej przetrwać, ale nie czynią go nieszkodliwym. Gdy wszystkie jego połączenia są zajęte, zapisuje
ostrzeżenie w logu.

```python
bot.run_webhook("https://bot.example.com/telegram", port=8080)
```

Z frameworkiem webowym sprawdź nagłówek z sekretem i przekaż treść żądania do `process_update` (z `await` w `AsyncBot`),
który uruchamia middleware, handlery i handler błędów dla tej aktualizacji:

```python
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token


def telegram_view(headers: dict[str, str], body: bytes) -> int:
    """The view of POST /telegram in your framework; returns the HTTP status."""
    if not check_secret_token(headers.get(SECRET_TOKEN_HEADER), SECRET):
        return 403
    bot.process_update(body)
    return 200
```

Webhook ustawia się raz przez `bot.set_webhook(url, secret_token=SECRET)`.
