# Obsługa aktualizacji { #handling-updates }

Handlery rejestruje się dekoratorami `on_<kind>`, po jednym na każdy typ aktualizacji (`on_message`, `on_callback_query`,
`on_inline_query`, `on_chat_member`, …). Handler otrzymuje zawartość aktualizacji: `Message`, `CallbackQuery` i tak
dalej. Filtry to argumenty dekoratora przekazywane po nazwie. Handlery jednego typu są sprawdzane w kolejności
rejestracji; aktualizację obsługuje pierwszy, którego wszystkie filtry przechodzą.

Przykłady używają `TOKEN`, tokenu twojego bota od @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, jak w [kompletnym
bocie](index.md#a-complete-bot)), `CHAT_ID` i `USER_ID`, id czatu i użytkownika, których bot zna,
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

Każdy dekorator przyjmuje tylko filtry, które mają sens dla jego typu (tabela poniżej), a błędna wartość
(`chat_type="privat"`, pusta lista) jest błędem już w chwili wykonania dekoratora, a nie dopiero gdy nadejdzie
aktualizacja.

| Dekoratory | Filtry |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Metody-skróty takie jak `bot.reply_to(message, …)` powyżej to metody bota, które przyjmują otrzymany obiekt i odczytują
z niego id czatu, wiadomości lub zapytania, więc przekazujesz tylko to, co chcesz powiedzieć. Mają te same nazwy w `Bot`
i `AsyncBot` i wywołują jedną wygenerowaną metodę (`reply_to` → `send_message`), więc pozostałe parametry tej metody
są dostępne: pozycyjna część skrótu to to, co pozycyjna część metody zostawia po otrzymanym obiekcie (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` z opcjonalnym tekstem), reszta tylko po nazwie. Wszystkie skróty:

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
