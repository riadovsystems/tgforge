# Як писати Telegram-ботів із tgforge { #writing-telegram-bots-with-tgforge }

Посібник для ШІ-агентів (і людей), які пишуть бота **з** tgforge. Він постачається в пакеті, тож відповідає
встановленій версії: `python -m tgforge agents` виводить його на екран, а `python -m tgforge agents -o AGENTS.md`
записує в проєкт бота (як є, в UTF-8; `>` оболонки може змінити кодування, як це робить Windows PowerShell 5.1).
Кожен список нижче згенеровано зі встановленого коду, а блоки коду запускають власні тести tgforge.

## Модель роботи { #the-mental-model }

- **Один об'єкт `bot`.** `Bot` синхронний: обробники — звичайні `def`, і виконуються вони в робочих потоках.
  `AsyncBot` асинхронний: обробники — `async def`, а кожен виклик робиться з `await`. В обох ті самі імена й
  параметри; для кожного бота оберіть один із них.
- **Імена — з Bot API, у snake_case.** `sendMessage` → `bot.send_message`, параметри точно як у
  [документації Bot API](https://core.telegram.org/bots/api); перейменовано лише те, що конфліктує з Python (`from` →
  `from_user`). Спершу
  йде адресат, потім вміст, обидва позиційні; усе інше — лише за іменем:
  `bot.send_message(42, "Hi", disable_notification=True)`, `bot.ban_chat_member(chat_id, user_id)`. Метод з
  `inline_message_id` має вміст першим: `bot.edit_message_text("New", chat_id, message_id)` або
  `bot.edit_message_text("New", inline_message_id=id)`; відповідь теж позиційна:
  `bot.answer_callback_query(callback_query.id, "Done")`.
- **Отримані об'єкти — це звичайні типізовані дані.** `Message`, `CallbackQuery` та інші мають поля, але не методи.
  Щоб щось зробити з таким об'єктом, викличте бота: **метод-скорочення** приймає отриманий об'єкт і бере з нього
  ідентифікатор чату, повідомлення чи запиту (`bot.reply_to(message, "Hi")`,
  `bot.answer_callback(callback_query, text="Done")`, `bot.edit_text(message, text=…)`).
- **Обробники — це декоратори, а фільтри — їхні іменовані аргументи.** `@bot.on_message(commands="start")`,
  `@bot.on_callback_query(prefix="order:")`. Обробники одного типу перебираються в порядку реєстрації; оновлення
  обробляє перший, у якого пройшли всі фільтри. Обробник приймає вміст оновлення (`message`, `callback_query`, …) і,
  за бажанням, другий позиційний параметр — `context` (`context.state`, `context.data`, `context.user`,
  `context.chat`, `context.bot`).
- **Зручності типово увімкнені**, і кожну можна вимкнути: на callback query бот відповідає після обробника,
  скорочення для редагування ігнорують «message is not modified», альбоми надходять одним оновленням, а після
  flood-обмеження запит повторюється.

## Повний бот { #a-complete-bot }

Помістіть обробники у функцію, яка приймає бота, а справжнього бота створюйте під `__main__`. Тоді тести передають
цій самій функції `MockBot` (див. «Тестування»).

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

`run_polling()` працює до Ctrl+C або виклику `bot.stop_polling()` (у Windows Ctrl+C під час запиту long poll спрацьовує,
коли запит повертається, — у межах `timeout` опитування, типово 10 с; у Linux і macOS — одразу); `run_webhook(url)`
обслуговує вебхук за зворотним проксі, а `bot.process_update(body)` передає обробникам одне оновлення з вашого власного
вебфреймворку. Великий бот розносить обробники по модулях за допомогою `tgforge.router.Router` (ті самі декоратори) і
`bot.include(router)`; обробники роутера звертаються до бота через `context.bot`. Відкритий назовні порт `run_webhook`
тримайте за проксі: власні обмеження сервера (150 з'єднань з однієї адреси клієнта, 5 с на заголовки запиту) роблять
потік повільних з'єднань дешевшим, але не нешкідливим.

## Обробники й фільтри { #handlers-and-filters }

Мають пройти всі задані фільтри; список означає будь-яке з його значень. Хибне значення (`chat_type="privat"`) дає
помилку вже тоді, коли виконується декоратор, а не коли надходить оновлення. Для умови, якої не покриває жоден фільтр,
використовуйте `func=`.

- `chat_type=` — Тип чату, до якого належить оновлення (`"private"`, `"group"`, ...); оновлення без чату ніколи не
  проходить.
- `content=` — Вміст повідомлення: назва заданого поля `Message` (`"text"`, `"photo"`, ...).
- `commands=` — Команда бота, з якої починається текст повідомлення, без `/` (`"start"` підходить для `/start`, `/start
  payload` і `/start@<this bot>`, але не для `/start@<another bot>`).
- `text=` — Текст повідомлення, точний збіг (регістр і пробіли враховуються); підпис медіаповідомлення не перевіряється.
- `regexp=` — Шаблон (`str`, скомпільований без прапорців, або скомпільований `re.Pattern`), який `re.search` знаходить
  у тексті повідомлення; підпис медіаповідомлення не перевіряється.
- `state=` — Стан автора оновлення в його чаті (`context.state`): назва — саме цей стан, `""` — лише відсутність стану,
  `"*"` — будь-який заданий стан; оновлення без ключа стану (без користувача або надіслане від імені чату) ніколи не
  проходить.
- `admin_only=` — `True`: лише творець чату й адміністратори, через виклик `getChatMember` на кожну перевірку (без
  кешу); повідомлення, надіслане від імені самого чату, вважається їхнім, особистий чат ніколи не проходить, а помилка
  `getChatMember` поширюється далі; `False` — те саме, що не задавати його.
- `func=` — Об'єкт, який можна викликати: приймає той самий вміст оновлення, що й обробник (ніколи не `context`);
  обробник виконується, лише якщо він повертає істинне значення.
- `throttle=` — Секунди (додатне число): обробник виконується щонайбільше раз за стільки секунд для кожного користувача
  в кожному чаті.
- `data=` — Дані кнопки (callback data), точний збіг; запит без даних (гра) ніколи не проходить.
- `prefix=` — Рядок, з якого починаються дані кнопки (`"order:"` підходить для `"order:42:confirm"`); запит без даних
  ніколи не проходить.

Кожен декоратор приймає лише ті фільтри, що мають сенс для його типу:

| Декоратори | Фільтри |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Необов'язкові поля дорівнюють `None`, коли їх немає: `message.text` у повідомленні з фото, `message.from_user` у каналі,
`callback_query.message` для старого повідомлення. Перевіряйте їх перед використанням; з типів видно, які поля можуть
бути `None`.

## Стан { #state }

`context.state` (`str` або `None`) і `context.data` (`dict`) належать користувачеві, від якого надійшло оновлення, у
цьому чаті; вони зберігаються після завершення обробника (але не тоді, коли він кидає виняток), і з ними звіряється
фільтр `state=`: назва, список назв, `""` — без стану, `"*"` — будь-який стан. Поза обробником `bot.state(user_id=…)`
(`.get()`, `.set(...)`, `.clear()`, `.get_data()`, `.update_data(...)`) читає зі сховища й записує в нього напряму.
Типово стан живе в пам'яті; `storage=SqliteStorage("bot.sqlite3")` (з `tgforge.state`) зберігає діалоги між
перезапусками. Ключ зникає через 30 днів після останнього запису, а запис має щонайбільше 1 MiB (більший спричиняє
`StateTooLarge`): це змінюють `state_ttl=` / `max_state_size=` бота, `ttl=` / `max_record_size=` сховища переважають
їх, `None` вимикає кожне. Ключі `RedisStorage` (`tgforge.state.redis`) мають вигляд
`tgforge:<bot id>:<chat id>:<user id>`; пам'ять Redis обмежують через `maxmemory` сервера і
`maxmemory-policy noeviction`. `bot.data` — звичайний `dict` для об'єктів, спільних для всього бота (конфігурація, пул з'єднань із
базою даних); він ніколи не зберігається.

## Клавіатури й HTML { #keyboards-and-html }

`tgforge.utils.keyboards` будує клавіатури: `button(text, data=…)` (або `url=`, …),
`inline_keyboard(buttons, columns=…)`, `reply_keyboard(...)`, `pagination(page, pages, prefix=…)` і
`page_of(items, page, per_page=…)`. Callback-дані `data` — щонайбільше 64 байти: зберігайте в них ідентифікатори
(`"order:42"`) і діставайте їх назад через `prefix=`. `tgforge.utils.html` екранує текст користувача й формує розмітку
для `parse_mode="HTML"`.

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

## Помилки { #errors }

Відповідь Telegram з помилкою стає винятком — підкласом `TelegramError` (`tgforge.errors`) за її кодом (`BadRequest`,
`Forbidden`, …). Кожен текст помилки, знайдений у сирцях сервера Bot API, має власний іменований клас — підклас цього
класу, — і його повідомлення закінчується порадою, що робити (будь-який інший текст стає класом за кодом): таблиця
нижче перелічує ті, які боти отримують найчастіше, а довідник помилок — усі. Перехоплюйте клас і ніколи не порівнюйте
текст повідомлення. Виняток з обробника потрапляє до
`@bot.on_error` (`(error, update)` або `(error, update, context)`), а обробка оновлень триває далі; якщо обробника
помилок немає, виняток записується в лог.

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

| Помилка | Базовий клас | Що каже Telegram | Що робити |
|---|---|---|---|
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | Неправильний chat_id, або бота немає в цьому чаті (його не додали або видалили); користувач має запустити бота, перш ніж бот зможе йому писати. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | user_id неправильний або невідомий ботові: беріть id з оновлень, які отримав бот, а не з інших ботів чи клієнтів. |
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | Група стала супергрупою: використовуйте error.migrate_to_chat_id як новий chat_id і зберігайте його замість старого. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | Новий текст, entities і reply markup такі самі, як поточні: пропускайте редагування, коли нічого не змінилося, або ігноруйте цю помилку. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | Повідомлення видалено, або пара chat_id / message_id неправильна: надішліть нове повідомлення замість редагування. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Боти можуть редагувати лише власні повідомлення (та inline-повідомлення, надіслані через них), з урахуванням обмежень editMessage\*: натомість надішліть нове повідомлення. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | Повідомлення вже видалено, або пара chat_id / message_id неправильна; під час прибирання це зазвичай можна спокійно ігнорувати. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | Повідомлення надто старе, щоб його видалити (48 годин для більшості повідомлень), або бот не має права адміністратора can_delete_messages у цьому чаті; див. deleteMessage. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | Повідомлення, на яке треба відповісти, видалено або воно в іншому чаті: перевірте reply_parameters або задайте allow_sending_without_reply=True, щоб усе одно надіслати. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Передайте непорожній текст: після застосування parse_mode у тексті має лишитися щонайменше один видимий символ. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Текст повідомлення обмежено 4096 символами (підпис — 1024) після розбору entities: надішліть його з split=True (send_message, send_&lt;media&gt; з підписом, reply_to, answer_to), і він піде кількома повідомленнями. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | Текст неприпустимий для parse_mode: екрануйте &lt;, &gt; і &amp; в HTML (спеціальні символи в MarkdownV2) і закривайте кожен тег; в описі помилки вказано зсув у байтах. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | На callback чи inline query відповіли надто пізно або більше одного разу: відповідайте одразу, до будь-якої повільної роботи, і лише раз. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | file_id має неправильний формат або належить іншому ботові, або Telegram не зміг завантажити URL: надішліть сам файл через InputFile. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data має займати 1-64 байти в UTF-8: скоротіть його або зберігайте дані деінде, а в кнопку кладіть лише ключ. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | Бот не має права, потрібного для цього виклику: зробіть його адміністратором із цим правом або розширте дозволи учасників чату. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | chat_id не вказує на чат, доступний ботові: беріть його з оновлення, яке отримав бот; користувач має спершу запустити бота, а бот має бути учасником групи чи каналу. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id не вказує на жодну гілку цього чату (видалену або з іншого чату): візьміть його з повідомлення в гілці або не задавайте, щоб надіслати в загальну гілку. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | Дозволи чату забороняють ботові такі повідомлення (текст, фото, ...): попросіть адміністратора їх дозволити або зробіть бота адміністратором. |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | Бот не може писати в цьому чаті (його обмежено, або дописувати можуть лише адміністратори): зробіть його адміністратором або зніміть обмеження. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | Для цього виклику бот має бути адміністратором чату: призначте його адміністратором із правом, яке вказано в документації методу. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Адміністраторів не можна обмежити чи заблокувати: спершу позбавте користувача прав адміністратора (бот може позбавити прав лише тих адміністраторів, яких призначив сам). |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | Цей метод працює лише в супергрупах, а не у звичайних групах: перетворіть групу на супергрупу й використовуйте її новий id чату. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” або “button_url_invalid” | url inline-кнопки — недійсне посилання: використовуйте абсолютну URL-адресу http://, https:// або tg:// без пробілів. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | message_id — не повідомлення цього чату: беріть id повідомлень з оновлень того самого чату. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | forward_message не може переслати повідомлення: воно має захищений вміст (has_protected_content чату або повідомлення; коли це стосується всього чату, про це сказано в тексті), це службове повідомлення чи медіа, що самознищується, або вміст, який бот не може надсилати в chat_id (фото, опитування, ... без відповідного права там). forward_messages і copy_messages відповідають "Messages can't be forwarded", коли жодне з повідомлень не можна надіслати. Бот усе ж може скопіювати захищений вміст через copy_message (MessageCantBeCopied перелічує, що скопіювати не можна); інакше надішліть вміст наново відповідним методом send_\*, якщо такий є, або дайте ботові це право в chat_id. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | Повідомлення не має тексту (фото, документ, ...): редагуйте його підпис через edit_message_caption або медіа через edit_message_media. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | Підпис обмежено 1024 символами після розбору entities: скоротіть його або надішліть решту окремим текстовим повідомленням. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile віддає файли до 20 МБ, тож бот не може завантажити цей файл із серверів Telegram: локальний сервер Bot API (base_url=) такого обмеження не має. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram не зміг завантажити URL, переданий як файл: зробіть його публічно доступним через HTTP(S) або надішліть сам файл через InputFile. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | Користувач заблокував бота: припиніть йому писати (позначте його неактивним), доки він не розблокує бота, про що повідомить оновлення my_chat_member. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | Бота видалено з цього чату: припиніть туди писати, доки його не додадуть знову, про що повідомить оновлення my_chat_member. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Спершу додайте бота до чату (адміністратором, щоб дописувати в канал), потім повторіть. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Боти не можуть писати першими: користувач має відкрити бота й натиснути «Розпочати» (надіслати /start), перш ніж бот зможе йому написати. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | Акаунт користувача видалено: приберіть його зі своїх одержувачів. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Боти не можуть писати іншим ботам: пропускайте id чатів ботів (User.is_bot) під час надсилання. |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Інший процес виконує polling з тим самим токеном: запускайте рівно один екземпляр бота або відкличте токен у @BotFather, якщо не знаєте, де працює інший. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | Для цього бота задано вебхук: викличте delete_webhook перед long polling або й далі отримуйте оновлення через вебхук. |

Решта іменованих помилок (945) з каталогу помилок Telegram — у [довіднику
помилок](/reference/errors/), кожна з порадою, що робити.

Розрізняйте невдачі виклику за класом: `TelegramError` — Telegram відмовив, нічого не зроблено; `NetworkError` /
`TimedOut` (`TransportError`) — відповідь не надійшла, виклик міг бути виконаний; `BadResponse` (`TransportError`) —
відповів не Bot API, а щось інше; `UndecodableResult` — виклик виконано, але його результат не декодується (доповнення
Bot API, новіше за цей реліз): ніколи не повторюйте його, `error.raw` містить результат як звичайний JSON, так само як
його повертає `bot.call(...)`.

## Методи-скорочення { #shortcuts }

Методи бота, що приймають отриманий об'єкт; решта їхніх параметрів — ті самі, що й у методу, який вони викликають.

| Скорочення | Викликає | Приймає | Що робить |
|---|---|---|---|
| `reply_to` | `send_message` | `Message` | Надіслати текстове повідомлення в чат (і гілку) повідомлення як відповідь на нього. |
| `answer_to` | `send_message` | `Message` | Надіслати текстове повідомлення в чат (і гілку) повідомлення, не відповідаючи на нього. |
| `edit_text` | `edit_message_text` | `Message` або `InaccessibleMessage` | Відредагувати текст повідомлення. |
| `edit_caption` | `edit_message_caption` | `Message` або `InaccessibleMessage` | Відредагувати підпис повідомлення. |
| `edit_media` | `edit_message_media` | `Message` або `InaccessibleMessage` | Замінити медіа повідомлення (або перетворити текстове повідомлення на медіаповідомлення). |
| `edit_reply_markup` | `edit_message_reply_markup` | `Message` або `InaccessibleMessage` | Відредагувати inline-клавіатуру повідомлення. |
| `delete` | `delete_message` | `Message` або `InaccessibleMessage` | Видалити повідомлення. |
| `answer_callback` | `answer_callback_query` | `CallbackQuery` | Відповісти на callback query (натиснуту кнопку inline-клавіатури). |
| `answer_inline` | `answer_inline_query` | `InlineQuery` | Відповісти на inline query списком результатів. |
| `answer_shipping` | `answer_shipping_query` | `ShippingQuery` | Відповісти на shipping query (рахунок із гнучкою ціною запитав варіанти доставки). |
| `answer_pre_checkout` | `answer_pre_checkout_query` | `PreCheckoutQuery` | Відповісти на pre-checkout query (підтвердити чи відхилити замовлення перед оплатою). |
| `answer_widget` | `answer_widget_query` | `WidgetQuery` або `SharedWidgetQuery` | Відповісти на запит від віджета чи спільного віджета (за потреби — з даними для віджета). |
| `forward` | `forward_message` | `Message` або `InaccessibleMessage` | Переслати повідомлення в інший чат. |
| `copy` | `copy_message` | `Message` або `InaccessibleMessage` | Скопіювати повідомлення в інший чат, без посилання на оригінал. |
| `pin` | `pin_chat_message` | `Message` або `InaccessibleMessage` | Закріпити повідомлення в його чаті. |
| `unpin` | `unpin_chat_message` | `Message` або `InaccessibleMessage` | Відкріпити повідомлення в його чаті. |
| `react` | `set_message_reaction` | `Message` або `InaccessibleMessage` | Поставити (або, без реакції, прибрати) реакцію бота на повідомлення. |

## Довгі тексти, розсилки, альбоми, обмеження частоти { #long-texts-mass-sends-albums-throttling }

- **Довгі тексти:** `split=True` у `send_message`, у методах `send_<media>` з підписом і в `reply_to` / `answer_to`
  надсилає текст, довший за 4096 символів (підпис — за 1024), кількома повідомленнями: розрізає його на межах абзаців,
  закриває HTML-теги й знову відкриває їх у наступній частині, і повертає список надісланих повідомлень.
- **Розсилки:** `bot.broadcast(chat_ids, send)` викликає `send(chat_id)` для кожного чату, а
  `bot.broadcast(chat_ids, copy=message)` копіює одне підготовлене повідомлення; розсилка розподіляє виклики в часі в
  межах лімітів Telegram, перечікує `429`, іде далі попри збої й повертає звіт (`sent`, `blocked`, `failed`).
  Запускайте її з обробника через `bot.run_in_background`. `rate_limit=True` розподіляє в часі й усі інші надсилання
  бота (типово вимкнено; більшості ботів це взагалі не потрібно).
- **Альбоми:** з `collect_albums=True` (типово) фото й відео, надіслані разом, надходять до `on_message` один раз:
  перша частина — в `message`, а всі частини — в `context.album`.
- **Обмеження частоти:** `throttle=N` у декораторі дозволяє обробникові спрацьовувати щонайбільше раз на `N` секунд
  для кожного користувача в чаті; перше відкинуте в кожному вікні оновлення потрапляє до `@bot.on_throttled`.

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

## Параметри бота { #bot-options }

Передаються один раз у `Bot(...)` / `AsyncBot(...)`; типові значення, як-от `parse_mode`, підставляються в кожен
виклик, що їх пропускає, а явний аргумент має перевагу.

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
| `auto_answer_callbacks` | `True` | Відповідати на callback query, на який спрацював обробник, але не відповів. |
| `collect_albums` | `True` | Обробляти альбом один раз, з його частинами в `context.album`. |
| `storage` | `None` | Де `bot.state(...)` зберігає стан діалогів (типово — новий `MemoryStorage`). |
| `state_ttl` | `2592000` | Через скільки секунд після останнього запису стан втрачає чинність, якщо сховище не задає `ttl=` (`None`: ніколи). |
| `max_state_size` | `1048576` | Найбільший розмір закодованого запису стану в байтах, якщо сховище не задає власного (`None`: без обмеження). |
| `parse_mode` | `None` | Типовий `parse_mode` кожного виклику (`"HTML"`, `"MarkdownV2"`). |
| `link_preview` | `None` | `False` вимикає попередній перегляд посилань у кожному виклику. |
| `link_preview_options` | `None` | Типові `link_preview_options` кожного виклику (не разом із `link_preview`). |
| `protect_content` | `None` | Типовий `protect_content` кожного виклику. |
| `disable_notification` | `None` | Типовий `disable_notification` кожного виклику. |

Типово увімкнені зручності й те, як вимкнути кожну з них:

| Перемикач | Типово | Щоб вимкнути | Що робить |
|---|---|---|---|
| `safe_edits` | `True` | `False` | Методи-скорочення `edit_*` вважають `MessageNotModified` (нічого не змінилося) успіхом. |
| `auto_answer_callbacks` | `True` | `False` | Відповідати на callback query, на який спрацював обробник, але не відповів. |
| `collect_albums` | `True` | `False` | Обробляти альбом один раз, з його частинами в `context.album`. |
| `flood_retries` | `3` | `0` | Скільки разів знову надсилається виклик, відхилений з `TooManyRequests` (`0`: вимкнено). |

## AsyncBot і довга робота { #asyncbot-and-long-work }

В `AsyncBot` кожен обробник — `async def`, а кожен виклик робиться з `await`; ніколи не блокуйте цикл подій (жодних
`time.sleep`, `requests` чи синхронного драйвера бази даних в обробнику): чекайте через `await` на асинхронну
бібліотеку або на `asyncio.to_thread(...)`. Тривалій роботі (звіт, отримання великого файлу, зовнішній API) місце
в `bot.run_in_background(function, *args)`, що є в обох ботах. Цей метод одразу повертає керування (без `await`) і виконує
звичайну `def` в окремому потоці в `Bot`, а `async def` — як задачу в `AsyncBot`; робота не отримує `context`
(передайте їй те, що потрібно), а її виняток потрапляє до `on_error` з `update=None`. Оновлення одного користувача в
одному чаті, які використовують стан, обробляються по одному, під блокуванням, що тримається до кінця оновлення (разом
з обробником помилок): у `Bot` — від першого читання `context.state` / `context.data` чи перевірки `state=`; в
`AsyncBot` — щойно обробник оголошує `context` або виконується перевірка `state=`. Довга робота під цим блокуванням
затримує наступне оновлення користувача — ще одна причина винести її окремо.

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

## Перевірка стану { #health-check }

`bot.health()` показує, чи живе long polling; на обох ботах це звичайний метод (без `await`), який можна викликати з
будь-якого потоку. Він повертає заморожений `tgforge.health.HealthStatus`: `running` (`run_polling` у своєму циклі),
`last_poll_at` (час UTC останньої відповіді на `getUpdates`, `None` до першої), `age` (секунди відтоді) і `healthy`
(`running` і `age` в межах вікна). Рахується кожна відповідь на `getUpdates`, і порожня теж; невдалий чи повторений
запит — ні. Вікно за замовчуванням — `2 * (timeout + 30)` секунд, 80 зі стандартним long poll, тож збій мережі з
однією-двома паузами між повторами не дає хибних тривог; інше вікно — `bot.health(window=…)`. У вебхуків стану немає.

`run_polling(health_port=8080)` ще й віддає його по HTTP, поки триває опитування (за замовчуванням вимкнено):
`GET /health` відповідає 200 `ok <age>`, коли все добре, інакше 503 `stale <age>` (`stale never` до першої відповіді);
будь-який інший шлях — 404, будь-який інший метод — 405, і більше нічого не віддається (ні токена, ні оновлень). Його
вікно задає `health_window=`. Він слухає на `127.0.0.1`, і цього досить для `healthcheck` Docker: той виконується
всередині контейнера. У slim-образах немає `curl`, тож перевіряйте Python, чий `urlopen` падає на 503:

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

Тоді Docker показує контейнер як unhealthy, але сам його не перезапускає; `restart: always` перезапускає процес, що
завершився, як буває, коли `run_polling` піднімає `Unauthorized` чи `Conflict`. Ніколи не публікуйте порт health (ні
запису в `ports:`, ні відкритого порту у файрволі): нікому поза контейнером він не потрібен. Передавайте
`health_host="0.0.0.0"` лише для перевірки з іншого контейнера в тій самій мережі Docker: так він слухає на всіх
інтерфейсах контейнера, і відповідь скаже будь-кому, хто до нього дістанеться, чи бот опитує Telegram.

## Тестування { #testing }

`tgforge.testing.MockBot` (`AsyncMockBot` для `AsyncBot`) — це справжній бот поверх фіктивного Bot API: жоден
запит не виходить за межі процесу. Кожен виклик записується в `bot.calls` як `Call(method, params)` (`method` у
snake_case, а скорочення записується як метод, який воно викликає) і отримує правдоподібну відповідь;
`bot.set_answer(method, result)` і `bot.set_error(method, error)` задають її, а `bot.set_file(file_id, data)` робить
файл доступним для отримання (`get_file` і `bot.download`). `feed_message(text, user_id=…)`,
`feed_callback_query(data, user_id=…)` і `feed_update(data)` передають оновлення крізь middleware, фільтри, обробники
й зручності, а виклик повертається, коли обробник завершився (в `AsyncMockBot` їх викликають з `await`); виняток
обробника виходить із `feed_*`, хіба що його перехопить `on_error`. `flush_albums()` передає далі притримані частини
альбомів. Як і з вебхуком, оновлення з `update_id`, який уже подавали, пропускається: давайте кожному написаному
вручну оновленню свій id (ті, що створюють `feed_message` і `feed_callback_query`, починаються з 1 000 000 000). З
pytest це звичайні тестові функції:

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

## Чого не робити { #what-not-to-do }

- Жодних методів в отриманих об'єктів: не `message.reply(...)`, `message.answer(...)`, `callback_query.answer()`, а
  `bot.reply_to(message, ...)`, `bot.answer_to(message, ...)`, `bot.answer_callback(callback_query, ...)`.
- Жодних ідіом aiogram чи pyTelegramBotAPI: ні `Dispatcher`, ні `@dp.message(...)`, ні `@bot.message_handler(...)`,
  ні фільтрів `F` (`F.text == "hi"`), ні об'єктів-фільтрів, ні імпорту `types.Message` з інших бібліотек. Фільтри — це
  іменовані аргументи (`text="hi"`); усе інше — `func=`.
- Жодного вмісту перед адресатом, де адресат позиційний, і нічого за межами позиційної частини методу за позицією:
  `bot.send_message(text, chat_id=chat_id)` — помилка; пишіть `bot.send_message(chat_id, text)`, решту — за іменем.
  Перевіряйте сигнатуру: `python -m tgforge doc <name>`.
- Жодного camelCase (`bot.sendMessage`, `message.from`): лише snake_case, `message.from_user`.
- Жодних коротких імен: не `ctx`, `msg`, `cb`, `query` для параметрів чи змінних, а `message`, `callback_query`,
  `inline_query`, `update`, `error`, `context`.
- Жодного обробника на `async def` у `Bot` і жодного обробника на звичайній `def` в `AsyncBot` (`TypeError` під час
  застосування декоратора).
- Жодної блокувальної роботи в обробнику `AsyncBot` і жодної довгої роботи в будь-якому обробнику:
  `bot.run_in_background(...)`.
- Жодного поділу довгих текстів уручну (і жодного перехоплення `MessageIsTooLong`, щоб повторити коротшим текстом):
  `split=True`.
- Жодного написаного вручну циклу надсилання в багато чатів (`for chat_id in subscribers: bot.send_message(...)`): він
  наштовхується на flood-обмеження й зупиняється на першому користувачеві, що заблокував бота; `bot.broadcast(...)`.
- Жодного токена в коді, логах, повідомленнях чи винятках: читайте його зі змінних середовища
  (`os.environ["BOT_TOKEN"]`) або зі сховища секретів; tgforge ніколи не пише його в лог.
- Жодних відповідей на callback query лише для того, щоб прибрати індикатор завантаження, і жодного перехоплення
  `MessageNotModified` навколо `edit_text`: і те, і інше беруть на себе зручності. Не розбирайте `/command` вручну:
  `commands=`, а для deep links — `message.start_payload`.
- Жодного `bot.call("sendMessage", ...)` для методу, який у tgforge є; `bot.call` — для методу, новішого за
  встановлену версію. Жодних імпортів з `tgforge._generated` чи інших приватних модулів.
- Жодного другого процесу з polling для того самого токена (`TerminatedByOtherGetUpdates`): polling веде один процес,
  або ж використовуйте вебхук.

## Де шукати довідку { #where-to-look-things-up }

- `python -m tgforge doc <name>`: сигнатура, кожен параметр, написаний вручну приклад і посилання на документацію для методу
  (`send_message`, а також `sendMessage`), методу-скорочення (`reply_to`), атрибута бота (`run_polling`), декоратора
  (`on_message`), типу (`Message`), переліку (`ChatType`), помилки (`ChatNotFound`) чи допоміжної функції (`html.bold`), офлайн,
  для встановленої версії.
- [`llms.txt`](/llms.txt): зміст невеликих файлів, по одному на тему (розділ цього посібника, сторінка
  сайту, частина довідника), кожен не більше 48 КБ; [`llms-full.txt`](/llms-full.txt) — усі вони в одному
  файлі.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): готові боти (команди й клавіатури,
  діалоги зі станом, `AsyncBot`, роутери, альбоми й отримання файлів, вебхуки, розсилки, inline-режим),
  кожен протестований з `MockBot`. Щоб лишатися короткими, вони створюють `bot` на рівні модуля (їхні тести
  підміняють `tgforge.Bot`); у проєкті помістіть обробники в `register(bot)`, як вище.
