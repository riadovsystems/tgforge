# Обробка оновлень { #handling-updates }

Обробники реєструють декораторами `on_<kind>`, по одному на кожен тип оновлення (`on_message`, `on_callback_query`,
`on_inline_query`, `on_chat_member`, …). Обробник отримує вміст оновлення: `Message`, `CallbackQuery` тощо. Фільтри —
це іменовані аргументи декоратора. Обробники одного типу перебираються в порядку реєстрації; оновлення обробляє перший,
у якого пройшли всі фільтри.

Приклади використовують `TOKEN` — токен вашого бота від @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, як у [повному
боті](index.md#a-complete-bot)), `CHAT_ID` і `USER_ID` — id чату й користувача, яких бот знає, і
`SECRET` — секретний токен вебхука, випадковий рядок, який ви обираєте самі.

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

Фільтри (мають пройти всі задані; список означає будь-яке з його значень):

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

Кожен декоратор приймає лише ті фільтри, що мають сенс для його типу (таблиця нижче), а хибне значення
(`chat_type="privat"`, порожній список) — це помилка вже тоді, коли виконується декоратор, а не коли надходить
оновлення.

| Декоратори | Фільтри |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Методи-скорочення на кшталт `bot.reply_to(message, …)` вище — це методи бота, що приймають отриманий об'єкт і беруть із
нього ідентифікатор чату, повідомлення чи запиту, тож ви передаєте лише те, що хочете сказати. Вони мають однакові
імена в `Bot` і `AsyncBot` та викликають один згенерований метод (`reply_to` → `send_message`), тому решта параметрів
цього методу теж доступна: позиційна частина скорочення — це те, що позиційна частина методу лишає після отриманого об'єкта (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` з необов'язковим текстом), решта — лише за іменем. Усі скорочення:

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

## Роутери { #routers }

`Router` має ті самі декоратори й фільтри; `bot.include(router)` додає його обробники в цьому місці порядку обробників. Роутеру
байдуже, чи його підключать до `Bot`, чи до `AsyncBot`, тож модуль з обробниками можна використовувати повторно.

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

Middleware обгортає обробку кожного оновлення, зокрема й тих, яким не підійшов жоден обробник. Він отримує `Update` і
`call_next`; якщо не викликати `call_next()`, оновлення буде пропущено. Перший зареєстрований middleware
обгортає всі інші.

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

## Помилки { #errors }

Виняток з обробника, фільтра чи middleware потрапляє разом з оновленням до обробника помилок, а обробка оновлень триває
далі. Якщо обробника помилок немає, виняток записується в лог разом із traceback (токен у логи ніколи не потрапляє).
Оновлення, яке ця версія не може декодувати, надходить як `UndecodableUpdate` із сирими даними. Виняток із роботи,
запущеної через `bot.run_in_background(...)`, надходить зі значенням `None` в `update` (і `context`): вона виконувалася
поза будь-яким оновленням.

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

Відповідь Telegram з помилкою стає винятком, підкласом `TelegramError` за її кодом (`BadRequest`, `Forbidden`, …).
Кожен текст помилки, знайдений у сирцях сервера Bot API, має власний клас, і його повідомлення закінчується порадою, що
робити (будь-який інший текст стає класом за кодом); ті, які боти отримують найчастіше:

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

## Контекст { #context }

Обробник, middleware чи обробник помилок, що оголошує ще один позиційний параметр, отримує контекст оновлення (тут він
названий `context`; підійде будь-яка назва, бо його передають за позицією): `context.bot`, `context.update` (увесь
`Update`) і його автора, `context.user` та `context.chat` (`None`, якщо в оновленні їх немає: у дописі каналу немає
користувача, в inline query — чату). Для функцій, які його не оголошують, нічого не створюється, а middleware,
обробник і обробник помилок одного оновлення отримують той самий об'єкт. Анотуйте його як `Context[Bot]` або
`Context[AsyncBot]`, щоб типізувати `context.bot`.

```python
from tgforge.context import Context


@bot.middleware
def audit(update: Update, call_next, context: Context[Bot]) -> None:
    if context.user is not None and context.chat is not None:
        log.info("update %s from user %s in chat %s", update.update_id, context.user.id, context.chat.id)
    call_next()
```

## Стан { #state }

Стан належить користувачеві в чаті: той самий користувач веде один діалог в особистих повідомленнях, а інший — у групі.
`context.state` — стан цього користувача в цьому чаті (`str` або `None`, якщо його не задано), а `context.data` —
`dict` з його даними; робота з ними — звичайні операції з атрибутом і `dict`, однакові в `Bot` і `AsyncBot`; вони
зберігаються один раз після завершення обробника й не зберігаються, якщо він кидає виняток. Фільтр `state=` вибирає
обробник для кроку: назва, список назв, `""` — без стану, `"*"` — будь-який стан.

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

`bot.state(...)` дає доступ до стану користувача там, де оновлення під рукою немає: в адмінському інструменті,
запланованій задачі, іншому потоці. Передайте отриманий об'єкт (`bot.state(message)`, `bot.state(callback_query)`)
або ідентифікатори (`user_id=` сам по собі — це особистий чат користувача, для групи додайте `chat_id=`). Його методи
`get()`, `set(state)`, `clear()`, `get_data()`, `set_data(data)` і `update_data(**values)` читають зі сховища й
записують у нього одразу; в `AsyncBot` їх викликають з `await`.

```python
def give_discount(user_id: int, percent: int) -> None:
    """Called by an admin command or a scheduler."""
    bot.state(user_id=user_id).update_data(discount=percent)


give_discount(USER_ID, 10)
```

`bot.data` — звичайний `dict`, спільний для всіх обробників і middleware бота; він живе в пам'яті й ніколи не
зберігається: місце для конфігурації, пулів з'єднань з базою даних та інших об'єктів, що не належать окремому
користувачеві.

```python
bot.data["menu"] = ["tea", "coffee"]
```

Якщо `workers=` більше за 1, два оновлення того самого користувача в тому самому чаті, які використовують стан, ніколи
не обробляються одночасно: кожне тримає внутрішньопроцесне блокування для цього ключа, доки його не оброблено (разом
зі збереженням, а після помилки — і з обробником помилок), а інші користувачі й далі обробляються паралельно. У `Bot`
блокування береться під час першого читання стану (`context.state`, `context.data` або перевірка `state=`); в
`AsyncBot` — щойно `context` передано middleware, обробникові чи обробникові помилок або виконується перевірка
`state=`, тож там уже саме оголошення `context` вважається використанням стану й робить оновлення одного користувача в
одному чаті послідовними (`context.state` — це атрибут, і він не може чекати через `await` на блокування, яке тримає
інше оновлення). Довгій роботі місце в `bot.run_in_background(...)`, що не тримає блокування, а обробник, якому
потрібен лише користувач, читає `message.from_user` (`callback_query.from_user`, …) замість того, щоб оголошувати `context`.
`bot.state(...)` блокування не бере (обробник може викликати його для свого ж користувача): його записи йдуть просто в
сховище, і якщо оновлення цього користувача саме обробляється й змінює `context.state` / `context.data`, перемагає
його збереження. Між процесами, що ділять одне сховище, теж перемагає останній запис.

## Сховища { #storages }

Стан живе в сховищі бота, `storage=` у `Bot(...)` / `AsyncBot(...)`. Типове `MemoryStorage()` тримає його в процесі,
і після перезапуску він втрачається. `SqliteStorage` зберігає його у файлі бази даних SQLite (стандартна бібліотека,
без сервера), тож перезапущений бот продовжує діалоги; у цьому файлі можуть бути й ваші власні таблиці. Обидва
працюють з обома ботами (`AsyncBot` виконує SQLite в робочому потоці). Боти ніколи не закривають сховище: це робить
той, хто його створив (`close()` або блок `with`).

Термін дії типово ввімкнено: кожне вбудоване сховище забуває стан і дані ключа через 30 днів після останнього
запису (`DEFAULT_STATE_TTL`), тож покинуті діалоги не накопичуються. `ttl=` (у секундах) задає інший час, `ttl=None`
вимикає термін дії: стан — це стан діалогу, тож те, що має жити вічно, тримайте у власній базі даних або передайте
`ttl=None`. Закодований запис стану має щонайбільше 1 MiB (`DEFAULT_MAX_RECORD_SIZE`, `max_record_size=` у сховищі,
`None` — без обмеження); більший спричиняє `StateTooLarge` (з `tgforge.state`) ще до будь-якого запису, тож збережений
запис лишається як був.

Бот має ті самі два обмеження, `state_ttl=` і `max_state_size=` у `Bot(...)` / `AsyncBot(...)`, з тими самими типовими
значеннями і `None`, щоб вимкнути кожне. Значення, задане сховищу, переважає значення бота, а значення бота — типове:
бот передає свої значення вбудованому сховищу для тих параметрів, яких сховищу не задали (і типовому `MemoryStorage`,
яке він створює). Тож боти, що ділять одне сховище, мають задати однакові значення, інакше другий спричинить
`ValueError` під час створення. Власне сховище керує своїм терміном дії саме; `max_state_size=` до нього все одно
застосовується.

```python
from tgforge.state import SqliteStorage

storage = SqliteStorage("bot_state.sqlite3", ttl=7 * 24 * 3600)  # forget dialogs untouched for 7 days
shop_bot = Bot(TOKEN, storage=storage, max_state_size=64 * 1024)  # the storage's ttl=, the bot's size limit
```

Для Redis потрібен extra, `pip install "tgforge[redis]"`, і він має окремий модуль: `RedisStorage` приймає клієнт
`redis.Redis` (обидва боти; `AsyncBot` виконує його в робочому потоці), `AsyncRedisStorage` — клієнт
`redis.asyncio.Redis` (лише `AsyncBot`). Термін дії ключів відстежує сам Redis (`SET … PX`).

```python
import redis
import redis.asyncio

from tgforge.state.redis import AsyncRedisStorage, RedisStorage

redis_bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(host="localhost"), ttl=24 * 3600))
async_redis_bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis(), prefix="shop:"))
```

Кілька ботів можуть ділити одне сховище (один файл SQLite, одну базу Redis): кожен ключ починається з id бота, тобто
частини токена до `:`, тож їхні діалоги ніколи не змішуються. Токен, у якого на цьому місці немає цілого числа,
спричиняє `ValueError` під час створення бота. У Redis ключ має вигляд `tgforge:<bot id>:<chat id>:<user id>`: id бота
береться з токена і ніколи не змінюється, на відміну від username бота; `prefix=` замінює лише `tgforge:`, id бота
лишається.

У Redis немає обмеження пам'яті для окремого префікса ключів: обмежте пам'ять усього сервера через `maxmemory` і
задайте `maxmemory-policy noeviction`, тож заповнений сервер відмовляє в записі (запис спричиняє помилку), а не мовчки
викидає діалоги. Якщо користувача Redis у проєкті обмежено шаблоном ключів ACL, шаблон має охоплювати префікс,
наприклад `~tgforge:*` (або задайте `prefix=` під шаблон).

Власне сховище — це три методи над байтами: `get(key)`, `set(key, value)` і `delete(key)` (`async def` для
`AsyncBot`); формат запису й ключ визначає tgforge (`tgforge.state.Storage` / `AsyncStorage`).

## Long polling { #long-polling }

```python
bot.run_polling()
```

`run_polling()` працює, доки не буде викликано `bot.stop_polling()` (з обробника чи іншого потоку) або натиснуто Ctrl+C.
Він запитує в Telegram лише ті типи оновлень, для яких є обробники (`allowed_updates=`, щоб вибрати самостійно),
повторює запити після мережевих збоїв і відповідей `429` / `5xx` з наростаючою затримкою, а на хибному токені
(`Unauthorized`) чи другому запущеному екземплярі (`Conflict`) зупиняється з помилкою. Оновлення обробляють одночасно
`workers=2` потоки (`workers=1` — по одному); зупинка чекає на обробники, що саме виконуються, і підтверджує оброблені
оновлення, тож жодне не буде доставлено двічі. У Windows Ctrl+C під час запиту long poll спрацьовує, коли запит
повертається, — у межах `timeout` опитування (типово 10 с); у Linux і macOS — одразу.

`bot.health()` показує, чи живе опитування (`running`, `last_poll_at`, `age`, `healthy`: за замовчуванням — чи була
відповідь на `getUpdates` за останні `2 * (timeout + 30)` секунд). `run_polling(health_port=8080)` ще й віддає його за
адресою `GET /health` (200 `ok <age>`, інакше 503 `stale <age>`; більше нічого, жодного токена) на `127.0.0.1` — цього
досить для `healthcheck` Docker, який виконується всередині контейнера. У slim-образах немає `curl`; перевіряйте
Python:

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

Ніколи не публікуйте порт health; `health_host="0.0.0.0"` — лише для перевірки з іншого контейнера в його мережі.

## AsyncBot { #asyncbot }

Те саме з обробниками, middleware й обробником помилок на `async def` та з `await`; `workers` — це задачі.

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

## Вебхук { #webhook }

`run_webhook(url)` обслуговує вебхук засобами стандартної бібліотеки й розрахований на роботу за зворотним проксі
(nginx, Caddy), що приймає HTTPS (TLS-термінація): типово він слухає `127.0.0.1:8080`, викликає `setWebhook` з випадковим секретним
токеном і типами оновлень, для яких є обробники, і відхиляє запити без цього секрету. `stop_webhook()` зупиняє його
так само плавно, як і polling. В `AsyncBot` його викликають з `await`.

Відкритий назовні порт тримайте за проксі, також із `host="0.0.0.0"` чи `ssl_context=`: власні обмеження сервера (не
більше 150 з'єднань з однієї адреси клієнта й 200 загалом, 5 с на рядок запиту й заголовки) роблять потік повільних
з'єднань легшим для витримки, але не нешкідливим. Коли всі його з'єднання зайняті, він пише попередження в лог.

```python
bot.run_webhook("https://bot.example.com/telegram", port=8080)
```

З вебфреймворком перевірте заголовок із секретом і передайте тіло запиту в `process_update` (з `await` в `AsyncBot`),
який запускає middleware, обробники й обробник помилок для цього оновлення:

```python
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token


def telegram_view(headers: dict[str, str], body: bytes) -> int:
    """The view of POST /telegram in your framework; returns the HTTP status."""
    if not check_secret_token(headers.get(SECRET_TOKEN_HEADER), SECRET):
        return 403
    bot.process_update(body)
    return 200
```

Вебхук встановлюють один раз: `bot.set_webhook(url, secret_token=SECRET)`.
