# Pisanie botów Telegrama z tgforge { #writing-telegram-bots-with-tgforge }

Przewodnik dla agentów AI (i ludzi) piszących bota **z użyciem** tgforge. Jest dołączony do pakietu, więc odpowiada
zainstalowanej wersji: `python -m tgforge agents` go wypisuje, a `python -m tgforge agents -o AGENTS.md` zapisuje go
w projekcie bota (tak jak jest dostarczony, w UTF-8; `>` powłoki może zmienić kodowanie, jak robi to Windows PowerShell
5.1). Każda lista poniżej jest generowana z zainstalowanego kodu; bloki kodu uruchamiają testy samego tgforge.

## Model działania { #the-mental-model }

- **Jeden obiekt `bot`.** `Bot` jest synchroniczny: handlery to zwykłe `def` i działają w wątkach roboczych. `AsyncBot`
  jest asynchroniczny: handlery to `async def`, a każde wywołanie jest z `await`. Oba mają te same nazwy i parametry;
  wybierz jeden na bota.
- **Nazwy pochodzą z Bot API, w snake_case.** `sendMessage` → `bot.send_message`, parametry dokładnie jak w
  [dokumentacji Bot API](https://core.telegram.org/bots/api); zmienione są tylko nazwy kolidujące z Pythonem (`from` →
  `from_user`). Pierwszy
  jest adresat, potem treść, oba pozycyjnie; wszystko inne jest przekazywane tylko po nazwie:
  `bot.send_message(42, "Hi", disable_notification=True)`, `bot.ban_chat_member(chat_id, user_id)`. Metoda z
  `inline_message_id` ma treść na pierwszym miejscu: `bot.edit_message_text("New", chat_id, message_id)` lub
  `bot.edit_message_text("New", inline_message_id=id)`; odpowiedź też jest pozycyjna:
  `bot.answer_callback_query(callback_query.id, "Done")`.
- **Odebrane obiekty to zwykłe dane z typami.** `Message`, `CallbackQuery` i pozostałe mają pola, bez metod. Aby coś
  z jednym z nich zrobić, wywołujesz bota: **metoda-skrót** przyjmuje odebrany obiekt i odczytuje z niego czat,
  wiadomość albo id zapytania (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, text="Done")`,
  `bot.edit_text(message, text=…)`).
- **Handlery to dekoratory z filtrami jako argumentami nazwanymi.** `@bot.on_message(commands="start")`,
  `@bot.on_callback_query(prefix="order:")`. Handlery jednego typu są sprawdzane w kolejności rejestracji; aktualizację
  obsługuje pierwszy, którego wszystkie filtry przechodzą. Handler przyjmuje zawartość aktualizacji (`message`,
  `callback_query`, …) i opcjonalnie drugi parametr pozycyjny, `context` (`context.state`, `context.data`,
  `context.user`, `context.chat`, `context.bot`).
- **Udogodnienia są domyślnie włączone**, każde z możliwością wyłączenia: odpowiedź na callback query po handlerze,
  ignorowanie „message is not modified” przez skróty edycji, albumy dostarczane jako jedna aktualizacja, ponawianie po
  ograniczeniu flood.

## Kompletny bot { #a-complete-bot }

Umieść handlery w funkcji przyjmującej bota; prawdziwego bota zbuduj pod `__main__`. Testy przekazują wtedy tej samej
funkcji `MockBot` (zob. „Testowanie”).

```python
"""Support bot: /start shows two buttons; "Ask a question" starts a one-step dialog."""

import os

from tgforge import Bot
from tgforge.context import Context
from tgforge.types import CallbackQuery, Message
from tgforge.utils.keyboards import button, inline_keyboard


def register(bot: Bot) -> None:
    @bot.on_message(commands="start")
    def start(message: Message) -> None:
        keyboard = inline_keyboard([button("Ask a question", data="ask"), button("Opening hours", data="hours")])
        bot.reply_to(message, "Hi! How can I help?", reply_markup=keyboard)

    @bot.on_callback_query(data="hours")
    def hours(callback_query: CallbackQuery) -> None:
        bot.answer_callback(callback_query, text="Mon-Fri, 9:00-18:00", show_alert=True)

    @bot.on_callback_query(data="ask")
    def ask(callback_query: CallbackQuery, context: Context[Bot]) -> None:
        context.state = "question"
        if callback_query.message is not None:
            bot.edit_text(callback_query.message, text="Send your question in one message.")
        # no answer_callback(...): the bot answers the query after the handler

    @bot.on_message(commands="cancel", state="*")  # before `question`: the first match wins
    def cancel(message: Message, context: Context[Bot]) -> None:
        context.state = None
        bot.answer_to(message, "Cancelled.")

    @bot.on_message(state="question", content="text")
    def question(message: Message, context: Context[Bot]) -> None:
        context.state = None  # the dialog is over
        context.data["last_question"] = message.text
        bot.reply_to(message, "Thanks! We answer within a day.")


if __name__ == "__main__":
    bot = Bot(os.environ["BOT_TOKEN"])
    register(bot)
    bot.run_polling()
```

`run_polling()` działa do Ctrl+C albo `bot.stop_polling()` (w Windows Ctrl+C w trakcie zapytania long poll zadziała, gdy
zapytanie wróci — w granicach `timeout` odpytywania, domyślnie 10 s; w Linuksie i macOS od razu); `run_webhook(url)`
obsługuje webhook za reverse proxy, a `bot.process_update(body)` przekazuje handlerom jedną aktualizację z twojego
własnego frameworka webowego. Duży bot dzieli swoje handlery na moduły za pomocą `tgforge.router.Router` (te same
dekoratory) i `bot.include(router)`; handlery routera sięgają do bota przez `context.bot`. Port `run_webhook` wystawiony
na zewnątrz trzymaj za proxy: własne limity serwera (150 połączeń z jednego adresu klienta, 5 s na nagłówki żądania)
sprawiają, że zalew wolnych połączeń jest tańszy, ale nie nieszkodliwy.

## Handlery i filtry { #handlers-and-filters }

Wszystkie podane filtry muszą przejść; lista oznacza dowolną z jej wartości. Błędna wartość (`chat_type="privat"`)
powoduje błąd już przy wykonaniu dekoratora, a nie po nadejściu aktualizacji. Dla warunku, którego nie pokrywa żaden
filtr, użyj `func=`.

- `chat_type=` — Typ czatu, do którego należy aktualizacja (`"private"`, `"group"`, ...); aktualizacja bez czatu nigdy
  nie przechodzi.
- `content=` — Zawartość wiadomości: nazwa ustawionego pola `Message` (`"text"`, `"photo"`, ...).
- `commands=` — Komenda bota, od której zaczyna się tekst wiadomości, bez `/` (`"start"` pasuje do `/start`, `/start
  payload` i `/start@<this bot>`, nie do `/start@<another bot>`).
- `text=` — Tekst wiadomości, dopasowywany dokładnie (liczą się wielkość liter i białe znaki); podpis wiadomości z
  multimediami nie jest dopasowywany.
- `regexp=` — Wzorzec (`str`, kompilowany bez flag, lub skompilowany `re.Pattern`), który `re.search` znajduje w tekście
  wiadomości; podpis wiadomości z multimediami nie jest dopasowywany.
- `state=` — Stan autora aktualizacji w jej czacie (`context.state`): nazwa pasuje do tego stanu, `""` tylko do braku
  stanu, `"*"` do każdego ustawionego stanu; aktualizacja bez klucza stanu (bez użytkownika lub wysłana w imieniu czatu)
  nigdy nie przechodzi.
- `admin_only=` — `True`: tylko twórca i administratorzy czatu, przez wywołanie `getChatMember` przy każdym sprawdzeniu
  (bez cache); wiadomość wysłana w imieniu samego czatu liczy się jako ich, czat prywatny nigdy nie przechodzi, a błąd
  `getChatMember` jest przekazywany dalej; `False` działa tak samo jak pominięcie filtra.
- `func=` — Obiekt wywoływalny przyjmujący to, co otrzymuje handler (nigdy `context`); handler uruchamia się tylko
  wtedy, gdy ten obiekt zwróci wartość prawdziwą.
- `throttle=` — Sekundy (liczba dodatnia): handler uruchamia się najwyżej raz na tyle sekund dla każdego użytkownika w
  każdym czacie.
- `data=` — Dane callback przycisku, dopasowywane dokładnie; zapytanie bez danych (gra) nigdy nie przechodzi.
- `prefix=` — Ciąg, od którego zaczynają się dane callback (`"order:"` pasuje do `"order:42:confirm"`); zapytanie bez
  danych nigdy nie przechodzi.

Każdy dekorator przyjmuje tylko te filtry, które mają sens dla jego typu:

| Dekoratory | Filtry |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Pola opcjonalne mają wartość `None`, gdy ich brak: `message.text` dla zdjęcia, `message.from_user` w kanale,
`callback_query.message` dla starej wiadomości. Sprawdź je przed użyciem; typy mówią, które pola mogą być `None`.

## Stan { #state }

`context.state` (`str` albo `None`) i `context.data` (`dict`) należą do użytkownika aktualizacji w danym czacie, są
zapisywane po powrocie z handlera (nie, gdy zgłasza wyjątek) i są dopasowywane przez filtr `state=`: nazwa, lista nazw,
`""` dla braku stanu, `"*"` dla dowolnego. Poza handlerem `bot.state(user_id=…)` (`.get()`, `.set(...)`, `.clear()`,
`.get_data()`, `.update_data(...)`) czyta i zapisuje magazyn stanu bezpośrednio. Domyślnie stan jest trzymany w
pamięci; `storage=SqliteStorage("bot.sqlite3")` (z `tgforge.state`) zachowuje dialogi między restartami. Klucz wygasa 30 dni
po ostatnim zapisie, a rekord ma najwyżej 1 MiB (większy powoduje `StateTooLarge`): zmieniają to `state_ttl=` /
`max_state_size=` bota, `ttl=` / `max_record_size=` magazynu wygrywają z nimi, `None` wyłącza każde z nich. Klucze
`RedisStorage` (`tgforge.state.redis`) to `tgforge:<bot id>:<chat id>:<user id>`; pamięć Redis ogranicza się przez
`maxmemory` serwera i `maxmemory-policy noeviction`. `bot.data` to
zwykły `dict` na obiekty całego bota (konfiguracja, pula połączeń z bazą danych), nigdy niezapisywany.

## Klawiatury i HTML { #keyboards-and-html }

`tgforge.utils.keyboards` buduje klawiatury: `button(text, data=…)` (albo `url=`, …), `inline_keyboard(buttons,
columns=…)`, `reply_keyboard(...)`, `pagination(page, pages, prefix=…)` i `page_of(items, page, per_page=…)`.
Callback `data` ma najwyżej 64 bajty: trzymaj w nim identyfikatory (`"order:42"`) i odczytuj je z powrotem przez
`prefix=`. `tgforge.utils.html` escapuje tekst użytkownika i buduje znaczniki dla `parse_mode="HTML"`.

```python
from tgforge.types import InlineKeyboardMarkup
from tgforge.utils import html
from tgforge.utils.keyboards import page_of, pagination

ORDERS = list(range(1, 12))  # order numbers, from your database
PER_PAGE = 4
PAGES = (len(ORDERS) + PER_PAGE - 1) // PER_PAGE


def orders_page(page: int) -> InlineKeyboardMarkup:
    numbers = page_of(ORDERS, page, per_page=PER_PAGE)
    rows = [[button(f"Order #{number}", data=f"order:{number}")] for number in numbers]
    return inline_keyboard([*rows, pagination(page, PAGES, prefix="orders:")])


def register_orders(bot: Bot) -> None:
    @bot.on_message(commands="orders")
    def orders(message: Message) -> None:
        name = message.from_user.first_name if message.from_user else "there"
        text = html.join(["Hi, ", html.bold(name), "! Your orders:"])  # the name is escaped
        bot.reply_to(message, text, parse_mode="HTML", reply_markup=orders_page(1))

    @bot.on_callback_query(prefix="orders:")
    def turn_page(callback_query: CallbackQuery) -> None:
        page = int((callback_query.data or "orders:1").removeprefix("orders:"))
        if callback_query.message is not None:  # the same page again: "not modified", ignored
            bot.edit_text(callback_query.message, text=f"Page {page}", reply_markup=orders_page(page))
```

## Błędy { #errors }

Odpowiedź Telegrama z błędem zgłasza wyjątek podklasy `TelegramError` (`tgforge.errors`) odpowiadającej jej kodowi
(`BadRequest`, `Forbidden`, …). Każdy tekst błędu znaleziony w źródłach serwera Bot API ma nazwaną klasę, podklasę
tamtej, której komunikat kończy się wskazówką, co zrobić (każdy inny tekst zgłasza klasę dla swojego kodu): tabela
poniżej wymienia te, które boty spotykają najczęściej, a dokumentacja referencyjna błędów — wszystkie. Przechwytuj
klasę, nigdy nie dopasowuj komunikatu o błędzie. Wyjątek w handlerze trafia do
`@bot.on_error` (`(error, update)` albo `(error, update, context)`), a obsługa aktualizacji trwa dalej; bez niego
wyjątek jest logowany.

```python
import logging

from tgforge.errors import BotBlocked, ChatNotFound
from tgforge.types import Update

log = logging.getLogger("support_bot")


def notify(bot: Bot, chat_id: int, text: str) -> bool:
    """Tell one customer that their order changed; False when the chat can no longer get messages.

    For many chats at once, use bot.broadcast(...) (see "Long texts, mass sends, albums, throttling").
    """
    try:
        bot.send_message(chat_id, text)
    except (BotBlocked, ChatNotFound):
        return False  # drop this subscriber
    return True


def register_errors(bot: Bot) -> None:
    @bot.on_error
    def on_error(error: Exception, update: Update | None) -> None:
        if isinstance(error, BotBlocked):
            return  # the user blocked the bot: nothing to tell them
        log.error("update %s failed", update.update_id if update else None, exc_info=error)
```

| Błąd | Klasa bazowa | Co mówi Telegram | Co zrobić |
|---|---|---|---|
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | chat_id jest błędny albo bota nie ma w tym czacie (nigdy nie został dodany lub został usunięty); użytkownik musi uruchomić bota, zanim ten będzie mógł do niego pisać. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | user_id jest błędny lub nieznany botowi: bierz id z aktualizacji, które bot otrzymał, a nie od innych botów czy klientów. |
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | Grupa stała się supergrupą: użyj error.migrate_to_chat_id jako nowego chat_id i zapisz go zamiast starego. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | Nowy tekst, encje i reply markup są takie same jak obecne: pomiń edycję, gdy nic się nie zmieniło, albo zignoruj ten błąd. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | Wiadomość została usunięta albo para chat_id / message_id jest błędna: zamiast edytować, wyślij nową wiadomość. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Boty mogą edytować tylko własne wiadomości (i wiadomości inline wysłane za ich pośrednictwem), w granicach limitów editMessage\*: zamiast tego wyślij nową wiadomość. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | Wiadomość została już usunięta albo para chat_id / message_id jest błędna; przy sprzątaniu zwykle można to bezpiecznie zignorować. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | Wiadomość jest zbyt stara, by ją usunąć (48 godzin dla większości wiadomości), albo bot nie ma w tym czacie uprawnienia administratora can_delete_messages; zob. deleteMessage. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | Wiadomość, na którą ma być odpowiedź, została usunięta lub jest w innym czacie: sprawdź reply_parameters albo ustaw allow_sending_without_reply=True, aby i tak wysłać. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Przekaż niepusty tekst: po zastosowaniu parse_mode tekst musi nadal zawierać co najmniej jeden widoczny znak. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Tekst wiadomości jest ograniczony do 4096 znaków (podpisy do 1024) po przetworzeniu encji: wyślij go z split=True (send_message, send_&lt;media&gt; z podpisem, reply_to, answer_to), co wysyła kilka wiadomości. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | Tekst nie jest poprawny dla parse_mode: w HTML escapuj &lt;, &gt; i &amp; (w MarkdownV2 znaki specjalne) i zamykaj każdy znacznik; opis podaje offset w bajtach. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | Na callback query lub inline query odpowiedziano za późno albo więcej niż raz: odpowiadaj od razu, przed jakąkolwiek powolną pracą, i tylko raz. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | file_id jest niepoprawny lub należy do innego bota albo Telegram nie mógł pobrać adresu URL: prześlij sam plik przez InputFile. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data musi mieć od 1 do 64 bajtów w UTF-8: skróć je albo trzymaj dane gdzie indziej, a w przycisku umieść tylko klucz. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | Botowi brakuje uprawnienia potrzebnego temu wywołaniu: zrób go administratorem z tym uprawnieniem albo rozszerz uprawnienia członków czatu. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | chat_id nie wskazuje czatu osiągalnego dla bota: weź go z aktualizacji, którą bot otrzymał; użytkownik musi najpierw uruchomić bota, a bot musi być członkiem grupy lub kanału. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id nie wskazuje żadnego tematu tego czatu (usuniętego lub z innego czatu): weź go z wiadomości w temacie albo pomiń go, aby wysłać do tematu „Ogólny”. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | Uprawnienia czatu nie pozwalają botowi na ten rodzaj wiadomości (tekst, zdjęcia, ...): poproś administratora, by na to zezwolił, albo zrób bota administratorem. |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | Bot nie może pisać w tym czacie (jest ograniczony albo publikować mogą tylko administratorzy): zrób go administratorem lub zdejmij ograniczenie. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | To wywołanie wymaga, by bot był administratorem czatu: awansuj go na administratora z uprawnieniem, które podaje dokumentacja metody. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Administratorów nie można ograniczać ani blokować: najpierw odbierz użytkownikowi uprawnienia administratora (bot może je odebrać tylko administratorom, których sam awansował). |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | Ta metoda działa tylko w supergrupach, nie w zwykłych grupach: przekształć grupę w supergrupę i użyj jej nowego id czatu. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” lub “button_url_invalid” | url przycisku inline nie jest poprawnym linkiem: użyj bezwzględnego URL http://, https:// lub tg:// bez spacji. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | message_id nie wskazuje wiadomości tego czatu: bierz id wiadomości z aktualizacji tego samego czatu. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | forward_message nie może przekazać tej wiadomości: ma ona chronioną zawartość (has_protected_content czatu lub wiadomości; gdy dotyczy to całego czatu, mówi o tym tekst), jest wiadomością serwisową lub samoniszczącymi się multimediami albo jest zawartością, której bot nie może wysłać do chat_id (zdjęcia, ankiety, ... bez tego uprawnienia w tym czacie). forward_messages i copy_messages odpowiadają "Messages can't be forwarded", gdy żadnej z wiadomości nie można wysłać. Bot może jednak skopiować chronioną zawartość przez copy_message (MessageCantBeCopied wymienia, czego nie można skopiować); w przeciwnym razie wyślij zawartość od nowa odpowiednią metodą send_\*, jeśli taka istnieje, albo nadaj botowi to uprawnienie w chat_id. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | Wiadomość nie ma tekstu (zdjęcie, dokument, ...): edytuj jej podpis przez edit_message_caption albo jej multimedia przez edit_message_media. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | Podpis jest ograniczony do 1024 znaków po przetworzeniu encji: skróć go albo wyślij resztę jako osobną wiadomość tekstową. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile udostępnia pliki do 20 MB, więc bot nie może pobrać tego pliku z serwerów Telegrama: lokalny serwer Bot API (base_url=) nie ma takiego limitu. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram nie mógł pobrać adresu URL przekazanego jako plik: udostępnij go publicznie przez HTTP(S) albo prześlij sam plik przez InputFile. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | Użytkownik zablokował bota: przestań do niego wysyłać (oznacz go jako nieaktywnego), dopóki go nie odblokuje, o czym informuje aktualizacja my_chat_member. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | Bot został usunięty z tego czatu: przestań tam wysyłać, dopóki nie zostanie dodany z powrotem, o czym informuje aktualizacja my_chat_member. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Najpierw dodaj bota do czatu (jako administratora, aby publikował na kanale), potem spróbuj ponownie. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Boty nie mogą pisać pierwsze: użytkownik musi otworzyć bota i nacisnąć „Rozpocznij” (wysłać /start), zanim bot będzie mógł wysyłać mu wiadomości. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | Konto użytkownika zostało usunięte: usuń go z listy odbiorców. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Boty nie mogą wysyłać wiadomości innym botom: przy wysyłaniu pomijaj id czatów botów (User.is_bot). |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Inny proces używa pollingu z tym samym tokenem: uruchom dokładnie jedną instancję bota albo unieważnij token w @BotFather, jeśli nie wiesz, gdzie działa ta druga. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | Dla tego bota jest ustawiony webhook: wywołaj delete_webhook przed long pollingiem albo dalej odbieraj aktualizacje przez webhook. |

Pozostałe nazwane błędy (945) z katalogu błędów Telegrama są w [dokumentacji referencyjnej
błędów](/reference/errors/), każdy ze wskazówką, co zrobić.

Rozróżniaj niepowodzenia wywołania po klasie: `TelegramError` — Telegram odmówił, nic nie zostało zrobione;
`NetworkError` / `TimedOut` (`TransportError`) — odpowiedź nie nadeszła, wywołanie mogło zostać wykonane; `BadResponse`
(`TransportError`) — odpowiedziało coś innego niż Bot API; `UndecodableResult` — wywołanie zostało wykonane, ale jego
wyniku nie da się zdekodować (dodatek Bot API nowszy niż to wydanie): nigdy go nie powtarzaj, `error.raw` zawiera wynik
jako zwykły JSON, tak jak zwraca go `bot.call(...)`.

## Skróty { #shortcuts }

Metody bota przyjmujące odebrany obiekt; pozostałe parametry są takie jak w metodzie, którą wywołują.

| Skrót | Wywołuje | Przyjmuje | Co robi |
|---|---|---|---|
| `reply_to` | `send_message` | `Message` | Wysyła wiadomość tekstową do czatu (i tematu) wiadomości, jako odpowiedź na nią. |
| `answer_to` | `send_message` | `Message` | Wysyła wiadomość tekstową do czatu (i tematu) wiadomości, bez odpowiadania na nią. |
| `edit_text` | `edit_message_text` | `Message` lub `InaccessibleMessage` | Edytuje tekst wiadomości. |
| `edit_caption` | `edit_message_caption` | `Message` lub `InaccessibleMessage` | Edytuje podpis wiadomości. |
| `edit_media` | `edit_message_media` | `Message` lub `InaccessibleMessage` | Zastępuje multimedia wiadomości (lub zamienia wiadomość tekstową w wiadomość z multimediami). |
| `edit_reply_markup` | `edit_message_reply_markup` | `Message` lub `InaccessibleMessage` | Edytuje klawiaturę inline wiadomości. |
| `delete` | `delete_message` | `Message` lub `InaccessibleMessage` | Usuwa wiadomość. |
| `answer_callback` | `answer_callback_query` | `CallbackQuery` | Odpowiada na callback query (naciśnięty przycisk klawiatury inline). |
| `answer_inline` | `answer_inline_query` | `InlineQuery` | Odpowiada na inline query listą wyników. |
| `answer_shipping` | `answer_shipping_query` | `ShippingQuery` | Odpowiada na shipping query (faktura z elastyczną ceną poprosiła o opcje wysyłki). |
| `answer_pre_checkout` | `answer_pre_checkout_query` | `PreCheckoutQuery` | Odpowiada na pre-checkout query (potwierdza lub odrzuca zamówienie przed płatnością). |
| `answer_widget` | `answer_widget_query` | `WidgetQuery` lub `SharedWidgetQuery` | Odpowiada na zapytanie z widżetu lub udostępnionego widżetu (opcjonalnie z danymi dla widżetu). |
| `forward` | `forward_message` | `Message` lub `InaccessibleMessage` | Przekazuje wiadomość do innego czatu. |
| `copy` | `copy_message` | `Message` lub `InaccessibleMessage` | Kopiuje wiadomość do innego czatu, bez linku do oryginału. |
| `pin` | `pin_chat_message` | `Message` lub `InaccessibleMessage` | Przypina wiadomość w jej czacie. |
| `unpin` | `unpin_chat_message` | `Message` lub `InaccessibleMessage` | Odpina wiadomość w jej czacie. |
| `react` | `set_message_reaction` | `Message` lub `InaccessibleMessage` | Ustawia (lub, bez reakcji, usuwa) reakcję bota na wiadomość. |

## Długie teksty, rozsyłki, albumy, ograniczanie częstotliwości { #long-texts-mass-sends-albums-throttling }

- **Długie teksty:** `split=True` w `send_message`, w metodach `send_<media>` z podpisem oraz w `reply_to` /
  `answer_to` wysyła tekst dłuższy niż 4096 znaków (podpis dłuższy niż 1024) jako kilka wiadomości, cięty na
  akapitach, z zamykanymi i ponownie otwieranymi znacznikami HTML, i zwraca ich listę.
- **Rozsyłki:** `bot.broadcast(chat_ids, send)` wywołuje `send(chat_id)` dla każdego czatu, a `bot.broadcast(chat_ids,
  copy=message)` kopiuje jedną przygotowaną wiadomość; tempo mieści się w limitach Telegrama, odpowiedzi `429` są
  przeczekiwane, niepowodzenia nie przerywają rozsyłki, a na koniec zwracany jest raport (`sent`, `blocked`,
  `failed`). Uruchamiaj ją z handlera przez `bot.run_in_background`. `rate_limit=True` ogranicza tempo także każdej
  innej wysyłki bota (domyślnie wyłączone; większość botów nigdy tego nie potrzebuje).
- **Albumy:** z `collect_albums=True` (wartość domyślna) zdjęcia i filmy wysłane razem trafiają do `on_message` raz:
  pierwsza część jako `message`, a każda część w `context.album`.
- **Ograniczanie częstotliwości:** `throttle=N` w dekoratorze uruchamia handler najwyżej raz na `N` sekund na
  użytkownika w czacie; pierwsza aktualizacja odrzucona w każdym oknie trafia do `@bot.on_throttled`.

```python
TERMS = "\n\n".join(f"{number}. " + "Orders ship within two days of payment. " * 30 for number in range(1, 6))
STAFF = {1001}  # user ids allowed to announce
SUBSCRIBERS = [1001, 1002, 1003]  # from your database


def from_staff(message: Message) -> bool:
    return message.from_user is not None and message.from_user.id in STAFF


def send_announcement(bot: Bot, text: str) -> None:
    report = bot.broadcast(SUBSCRIBERS, lambda chat_id: bot.send_message(chat_id, text))
    log.info("announcement: %d sent, %d blocked, %d failed", len(report.sent), len(report.blocked), len(report.failed))


def register_more(bot: Bot) -> None:
    @bot.on_message(commands="terms")
    def terms(message: Message) -> None:
        bot.reply_to(message, TERMS, split=True)  # several messages, the reply on the first

    @bot.on_message(commands="announce", func=from_staff, throttle=60)
    def announce(message: Message) -> None:
        text = (message.text or "").removeprefix("/announce").strip()
        bot.run_in_background(send_announcement, bot, text)  # returns at once

    @bot.on_throttled
    def slow_down(message: Message) -> None:
        bot.answer_to(message, "One announcement a minute, please.")

    @bot.on_message(content="photo")
    def photos(message: Message, context: Context[Bot]) -> None:
        album = context.album or [message]
        bot.reply_to(message, f"Got {len(album)} photos")
```

## Opcje bota { #bot-options }

Podawane raz do `Bot(...)` / `AsyncBot(...)`; wartości domyślne, takie jak `parse_mode`, uzupełniają każde wywołanie,
które ich nie podaje, a jawny argument ma pierwszeństwo.

| Opcja | Domyślnie | Co robi |
|---|---|---|
| `token` | wymagana | Token od @BotFather. |
| `base_url` | `"https://api.telegram.org"` | Serwer Bot API: lokalny serwer Bot API, jeśli go uruchamiasz. |
| `client` | `None` | Twój własny `httpx.Client` (proxy, limity, timeouty); zamykasz go sam. |
| `transport` | `None` | `httpx.BaseTransport` dla własnego klienta bota (`httpx.MockTransport` w testach). |
| `connect_retries` | `3` | Ile razy jest ponownie wysyłane żądanie, które nigdy nie opuściło bota (`0`: wyłączone). |
| `connect_backoff` | `0.5` | Sekundy przed pierwszym takim ponowieniem, podwajane przed każdym kolejnym (najwyżej 30). |
| `flood_retries` | `3` | Ile razy jest ponownie wysyłane wywołanie odrzucone z `TooManyRequests` (`0`: wyłączone). |
| `max_retry_after` | `60.0` | Przy `retry_after` powyżej tylu sekund wyjątek jest zgłaszany od razu, bez czekania. |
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

Udogodnienia włączone domyślnie i sposób wyłączenia każdego z nich:

| Przełącznik | Domyślnie | Aby wyłączyć | Co robi |
|---|---|---|---|
| `safe_edits` | `True` | `False` | Skróty `edit_*` traktują `MessageNotModified` (nic się nie zmieniło) jako sukces. |
| `auto_answer_callbacks` | `True` | `False` | Odpowiada na callback query, na które pasujący handler nie odpowiedział. |
| `collect_albums` | `True` | `False` | Przekazuje album do obsługi raz, z jego częściami w `context.album`. |
| `flood_retries` | `3` | `0` | Ile razy jest ponownie wysyłane wywołanie odrzucone z `TooManyRequests` (`0`: wyłączone). |

## AsyncBot i długa praca { #asyncbot-and-long-work }

W `AsyncBot` każdy handler to `async def`, a każde wywołanie jest z `await`; nigdy nie blokuj pętli zdarzeń (żadnego
`time.sleep`, żadnego `requests`, żadnego synchronicznego sterownika bazy danych w handlerze): użyj `await` na
asynchronicznej bibliotece albo `asyncio.to_thread(...)`. Praca, która trwa długo (raport, pobieranie dużego pliku,
zewnętrzne API), trafia do `bot.run_in_background(function, *args)` w obu botach: wraca natychmiast (bez `await`),
uruchamia zwykłe `def` w wątku w `Bot` i `async def` jako zadanie w `AsyncBot`, nie dostaje `context` (przekaż jej to,
czego potrzebuje) i wysyła swój wyjątek do `on_error` z `update=None`. Aktualizacje jednego użytkownika w jednym czacie,
które używają stanu, są wykonywane po kolei, pod blokadą trzymaną do końca aktualizacji (łącznie z handlerem błędów):
w `Bot` od pierwszego odczytu `context.state` / `context.data` albo sprawdzenia `state=`; w `AsyncBot` od razu, gdy
handler deklaruje `context` albo wykonuje się sprawdzenie `state=`. Długa praca pod tą blokadą wstrzymuje następną
aktualizację użytkownika — kolejny powód, by ją wynieść.

```python
import asyncio

from tgforge import AsyncBot


async def build_report(bot: AsyncBot, chat_id: int) -> None:
    await asyncio.sleep(0)  # the slow part, awaited
    await bot.send_message(chat_id, "Report: 3 orders today")


def register_reports(bot: AsyncBot) -> None:
    @bot.on_message(commands="report")
    async def report(message: Message) -> None:
        await bot.reply_to(message, "Building the report...")
        bot.run_in_background(build_report, bot, message.chat.id)


async def main() -> None:
    async with AsyncBot(os.environ["BOT_TOKEN"]) as bot:
        register_reports(bot)
        await bot.run_polling()


if __name__ == "__main__":
    asyncio.run(main())
```

## Sprawdzanie stanu { #health-check }

`bot.health()` mówi, czy long polling żyje; na obu botach to zwykła metoda (bez `await`), którą można wywołać z
dowolnego wątku. Zwraca zamrożony `tgforge.health.HealthStatus`: `running` (`run_polling` jest w swojej pętli),
`last_poll_at` (czas UTC ostatniej odpowiedzi na `getUpdates`, `None` przed pierwszą), `age` (sekundy od niej) i
`healthy` (`running` i `age` w granicach okna). Liczy się każda odpowiedź na `getUpdates`, także pusta; nieudane lub
ponawiane żądanie nie. Domyślne okno to `2 * (timeout + 30)` sekund, 80 przy domyślnym long poll, więc awaria sieci z
jedną czy dwiema przerwami między ponowieniami nie daje fałszywych alarmów; inne okno: `bot.health(window=…)`. Webhooki
nie mają stanu.

`run_polling(health_port=8080)` udostępnia go też przez HTTP, dopóki trwa odpytywanie (domyślnie wyłączone):
`GET /health` odpowiada 200 `ok <age>`, gdy wszystko w porządku, w przeciwnym razie 503 `stale <age>` (`stale never`
przed pierwszą odpowiedzią); każda inna ścieżka to 404, każda inna metoda 405 i nic więcej nie jest udostępniane (ani
token, ani aktualizacje). Jego okno ustawia `health_window=`. Nasłuchuje na `127.0.0.1`, co wystarcza dla
`healthcheck` Dockera: działa on wewnątrz kontenera. Obrazy slim nie mają `curl`, więc sprawdzaj Pythonem, którego
`urlopen` zgłasza błąd przy 503:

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

Docker pokazuje wtedy kontener jako unhealthy, ale sam go nie restartuje; `restart: always` restartuje proces, który
się zakończył, jak wtedy, gdy `run_polling` zgłasza `Unauthorized` lub `Conflict`. Nigdy nie publikuj portu health
(żadnego wpisu w `ports:`, żadnego otwarcia w firewallu): nikt spoza kontenera go nie potrzebuje. Podawaj
`health_host="0.0.0.0"` tylko dla sprawdzania z innego kontenera w tej samej sieci Dockera: wtedy nasłuchuje na
wszystkich interfejsach kontenera, a odpowiedź powie każdemu, kto do niego dotrze, czy bot odpytuje Telegram.

## Testowanie { #testing }

`tgforge.testing.MockBot` (`AsyncMockBot` dla `AsyncBot`) to prawdziwy bot nad udawanym Bot API: żadne żądanie nie
opuszcza procesu. Każde wywołanie jest zapisywane w `bot.calls` jako `Call(method, params)` (`method` w snake_case,
skrót zapisywany jako metoda, którą wywołuje) i dostaje wiarygodną odpowiedź; `bot.set_answer(method, result)` i
`bot.set_error(method, error)` ją wybierają; `bot.set_file(file_id, data)` sprawia, że plik da się pobrać (`get_file` i
`bot.download`). `feed_message(text, user_id=…)`, `feed_callback_query(data, user_id=…)` i `feed_update(data)`
przepuszczają aktualizację przez middleware, filtry, handlery i udogodnienia i wracają, gdy handler skończy (z `await`
w `AsyncMockBot`); wyjątek handlera jest zgłaszany z `feed_*`, chyba że przejmie go `on_error`. `flush_albums()`
przekazuje do obsługi wstrzymane części albumów. Jak przy webhooku, aktualizacja z `update_id` podanym już wcześniej
jest pomijana: każdej aktualizacji pisanej ręcznie nadaj własne id (te tworzone przez `feed_message` i
`feed_callback_query` zaczynają się od 1 000 000 000). W pytest to zwykłe funkcje testowe:

```python
import io

from tgforge.testing import AsyncMockBot, MockBot

USER_ID = 1001


def test_question_dialog() -> None:
    bot = MockBot()
    register(bot)
    bot.feed_message("/start", user_id=USER_ID)
    bot.feed_callback_query("ask", user_id=USER_ID)
    bot.feed_message("Do you deliver on Sundays?", user_id=USER_ID)
    assert [call.method for call in bot.calls] == [
        "send_message",
        "edit_message_text",
        "answer_callback_query",  # the auto-answer
        "send_message",
    ]
    assert bot.calls[-1].params["text"] == "Thanks! We answer within a day."
    assert bot.state(user_id=USER_ID).get() is None


def test_blocked_user_is_dropped() -> None:
    bot = MockBot()
    bot.set_error("send_message", BotBlocked)
    assert notify(bot, USER_ID, "Your order shipped") is False


def test_errors_reach_on_error() -> None:
    bot = MockBot()
    register(bot)
    register_errors(bot)
    bot.set_error("send_message", BotBlocked)
    bot.feed_message("/start", user_id=USER_ID)  # does not raise: on_error took it


async def test_report_in_background() -> None:
    bot = AsyncMockBot()
    register_reports(bot)
    await bot.feed_message("/report", user_id=USER_ID)
    await bot.close_client()  # waits for the background work
    assert [call.params["text"] for call in bot.calls] == ["Building the report...", "Report: 3 orders today"]


def test_downloaded_file() -> None:
    bot = MockBot()
    bot.set_file("doc-1", b"name,qty\nsoap,3\n")  # get_file("doc-1") and bot.download of it now work
    assert bot.download("doc-1") == b"name,qty\nsoap,3\n"
    saved = io.BytesIO()
    bot.download("doc-1", save_to=saved)  # a path works too
    assert saved.getvalue() == b"name,qty\nsoap,3\n"
```

## Czego nie robić { #what-not-to-do }

- Żadnych metod na odebranych obiektach: nie `message.reply(...)`, `message.answer(...)`, `callback_query.answer()`,
  tylko `bot.reply_to(message, ...)`, `bot.answer_to(message, ...)`, `bot.answer_callback(callback_query, ...)`.
- Żadnych idiomów aiogram ani pyTelegramBotAPI: żadnego `Dispatcher`, `@dp.message(...)`, `@bot.message_handler(...)`,
  filtrów `F` (`F.text == "hi"`), obiektów filtrów ani importów `types.Message` z innych bibliotek. Filtry to argumenty
  nazwane (`text="hi"`); wszystko inne to `func=`.
- Żadnej treści przed adresatem, tam gdzie adresat jest pozycyjny, i niczego poza pozycyjną częścią metody pozycyjnie:
  `bot.send_message(text, chat_id=chat_id)` to błąd; pisz `bot.send_message(chat_id, text)`, resztę po nazwie.
  Sprawdź sygnaturę: `python -m tgforge doc <name>`.
- Żadnego camelCase (`bot.sendMessage`, `message.from`): snake_case, `message.from_user`.
- Żadnych krótkich nazw: nie `ctx`, `msg`, `cb`, `query` jako parametry czy zmienne, tylko `message`, `callback_query`,
  `inline_query`, `update`, `error`, `context`.
- Żadnego handlera `async def` w `Bot` i żadnego zwykłego handlera `def` w `AsyncBot` (`TypeError` przy dekorowaniu).
- Żadnej blokującej pracy w handlerze `AsyncBot` i żadnej długiej pracy w jakimkolwiek handlerze:
  `bot.run_in_background(...)`.
- Żadnego ręcznego dzielenia długich tekstów (ani przechwytywania `MessageIsTooLong`, by ponowić z krótszym):
  `split=True`.
- Żadnej ręcznie pisanej pętli wysyłającej do wielu czatów (`for chat_id in subscribers: bot.send_message(...)`):
  wpada w limity flood i zatrzymuje się na pierwszym użytkowniku, który zablokował bota; `bot.broadcast(...)`.
- Żadnego tokenu w kodzie, logach, wiadomościach ani wyjątkach: czytaj go ze zmiennych środowiskowych
  (`os.environ["BOT_TOKEN"]`) albo z magazynu sekretów; tgforge nigdy go nie loguje.
- Żadnego odpowiadania na callback query tylko po to, by zatrzymać kręcący się wskaźnik, i żadnego przechwytywania
  `MessageNotModified` wokół `edit_text`: udogodnienia robią jedno i drugie. Nie parsuj `/command` ręcznie:
  `commands=`, a dla deep linków `message.start_payload`.
- Żadnego `bot.call("sendMessage", ...)` dla metody, którą tgforge ma; `bot.call` służy do metody nowszej niż
  zainstalowana wersja. Żadnych importów z `tgforge._generated` ani innych modułów prywatnych.
- Żadnego drugiego procesu pollingu dla tego samego tokenu (`TerminatedByOtherGetUpdates`): aktualizacje pobiera jeden proces,
  albo użyj webhooka.

## Gdzie czegoś szukać { #where-to-look-things-up }

- `python -m tgforge doc <name>`: sygnatura, każdy parametr, napisany ręcznie przykład i link do dokumentacji dla metody
  (`send_message`, także `sendMessage`), skrótu (`reply_to`), atrybutu bota (`run_polling`), dekoratora (`on_message`),
  typu (`Message`), wyliczenia (`ChatType`), błędu (`ChatNotFound`) albo funkcji pomocniczej (`html.bold`), offline, dla
  zainstalowanej wersji.
- [`llms.txt`](/llms.txt): spis treści małych plików, po jednym na temat (sekcja tego przewodnika,
  strona witryny, część dokumentacji referencyjnej), każdy najwyżej 48 KB; [`llms-full.txt`](/llms-full.txt) to
  wszystkie w jednym pliku.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): kompletne boty (komendy i klawiatury,
  dialogi ze stanem, `AsyncBot`, routery, albumy i pobieranie plików, webhooki, rozsyłki, tryb inline), każdy
  przetestowany z `MockBot`. Budują `bot` na poziomie modułu, żeby były krótkie (ich testy podmieniają `tgforge.Bot`);
  w projekcie umieść handlery w `register(bot)`, jak wyżej.
