# Обработка обновлений { #handling-updates }

Обработчики регистрируются декораторами `on_<kind>`, по одному на каждый тип обновления (`on_message`,
`on_callback_query`, `on_inline_query`, `on_chat_member`, …). Обработчик получает содержимое обновления: `Message`,
`CallbackQuery` и так далее. Фильтры — это именованные аргументы декоратора. Обработчики одного типа перебираются в
порядке регистрации; обновление обрабатывает первый, у которого сработали все фильтры.

Примеры используют `TOKEN` — токен вашего бота от @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, как в [полном
боте](index.md#a-complete-bot)), `CHAT_ID` и `USER_ID` — id чата и пользователя, которых бот знает, и
`SECRET` — секретный токен вебхука, случайная строка, которую вы выбираете сами.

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

Фильтры (должны сработать все заданные; список означает любое из его значений):

- `chat_type=` — Тип чата, к которому относится обновление (`"private"`, `"group"`, ...); обновление без чата никогда не
  проходит.
- `content=` — Содержимое сообщения: имя заданного поля `Message` (`"text"`, `"photo"`, ...).
- `commands=` — Команда бота, с которой начинается текст сообщения, без `/` (`"start"` подходит для `/start`, `/start
  payload` и `/start@<this bot>`, но не для `/start@<another bot>`).
- `text=` — Текст сообщения, точное совпадение (регистр и пробелы учитываются); подпись медиасообщения не проверяется.
- `regexp=` — Шаблон (`str`, скомпилированный без флагов, или скомпилированный `re.Pattern`), который `re.search`
  находит в тексте сообщения; подпись медиасообщения не проверяется.
- `state=` — Состояние автора обновления в его чате (`context.state`): имя — именно это состояние, `""` — только
  отсутствие состояния, `"*"` — любое заданное состояние; обновление без ключа состояния (без пользователя или
  отправленное от имени чата) никогда не проходит.
- `admin_only=` — `True`: только создатель чата и администраторы, через вызов `getChatMember` на каждую проверку (без
  кеша); сообщение, отправленное от имени самого чата, считается их сообщением, личный чат никогда не проходит, а ошибка
  `getChatMember` пробрасывается дальше; `False` — то же, что не задавать его.
- `func=` — Вызываемый объект, принимающий то, что получает обработчик (никогда не `context`); обработчик выполняется,
  только если он возвращает истинное значение.
- `throttle=` — Секунды (положительное число): обработчик выполняется не чаще одного раза за столько секунд для каждого
  пользователя в каждом чате.
- `data=` — Данные кнопки (callback data), точное совпадение; запрос без данных (игра) никогда не проходит.
- `prefix=` — Строка, с которой начинаются данные кнопки (`"order:"` подходит для `"order:42:confirm"`); запрос без
  данных никогда не проходит.

Каждый декоратор принимает только те фильтры, которые имеют смысл для его типа (таблица ниже), а неверное значение
(`chat_type="privat"`, пустой список) вызывает ошибку уже при выполнении декоратора, а не при получении обновления.

| Декораторы | Фильтры |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Методы-сокращения вроде `bot.reply_to(message, …)` выше — это методы бота, которые принимают полученный объект и
берут из него идентификатор чата, сообщения или запроса, так что вы передаёте только то, что хотите сказать. У них
одинаковые имена в `Bot` и `AsyncBot`, и каждый из них вызывает один сгенерированный метод (`reply_to` → `send_message`),
поэтому остальные параметры этого метода тоже доступны: позиционная часть сокращения — это то, что позиционная часть метода оставляет после полученного объекта (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` с необязательным текстом), остальное — только по имени. Все
методы-сокращения:

| Сокращение | Вызывает | Принимает | Что делает |
|---|---|---|---|
| `reply_to` | `send_message` | `Message` | Отправить текстовое сообщение в чат (и тему) сообщения как ответ на него. |
| `answer_to` | `send_message` | `Message` | Отправить текстовое сообщение в чат (и тему) сообщения, не отвечая на него. |
| `edit_text` | `edit_message_text` | `Message` или `InaccessibleMessage` | Отредактировать текст сообщения. |
| `edit_caption` | `edit_message_caption` | `Message` или `InaccessibleMessage` | Отредактировать подпись сообщения. |
| `edit_media` | `edit_message_media` | `Message` или `InaccessibleMessage` | Заменить медиа сообщения (или превратить текстовое сообщение в медиасообщение). |
| `edit_reply_markup` | `edit_message_reply_markup` | `Message` или `InaccessibleMessage` | Отредактировать inline-клавиатуру сообщения. |
| `delete` | `delete_message` | `Message` или `InaccessibleMessage` | Удалить сообщение. |
| `answer_callback` | `answer_callback_query` | `CallbackQuery` | Ответить на callback query (нажатую кнопку inline-клавиатуры). |
| `answer_inline` | `answer_inline_query` | `InlineQuery` | Ответить на inline query списком результатов. |
| `answer_shipping` | `answer_shipping_query` | `ShippingQuery` | Ответить на shipping query (счёт с гибкой ценой запросил варианты доставки). |
| `answer_pre_checkout` | `answer_pre_checkout_query` | `PreCheckoutQuery` | Ответить на pre-checkout query (подтвердить или отклонить заказ перед оплатой). |
| `answer_widget` | `answer_widget_query` | `WidgetQuery` или `SharedWidgetQuery` | Ответить на запрос от виджета или общего виджета (при необходимости — с данными для виджета). |
| `forward` | `forward_message` | `Message` или `InaccessibleMessage` | Переслать сообщение в другой чат. |
| `copy` | `copy_message` | `Message` или `InaccessibleMessage` | Скопировать сообщение в другой чат, без ссылки на оригинал. |
| `pin` | `pin_chat_message` | `Message` или `InaccessibleMessage` | Закрепить сообщение в его чате. |
| `unpin` | `unpin_chat_message` | `Message` или `InaccessibleMessage` | Открепить сообщение в его чате. |
| `react` | `set_message_reaction` | `Message` или `InaccessibleMessage` | Поставить (или, без реакции, убрать) реакцию бота на сообщение. |

## Роутеры { #routers }

У `Router` те же декораторы и фильтры; `bot.include(router)` вставляет его обработчики в общий порядок в точке
вызова. Роутеру всё равно, подключат его к `Bot` или к `AsyncBot`, поэтому модуль с обработчиками можно
использовать повторно.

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

Middleware оборачивает обработку каждого обновления, в том числе тех, которым не подошёл ни один обработчик. Он
получает `Update` и `call_next`; если не вызвать `call_next()`, обновление будет пропущено. Первый
зарегистрированный middleware оборачивает все остальные.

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

## Ошибки { #errors }

Исключение из обработчика, фильтра или middleware попадает вместе с обновлением в обработчик ошибок, а обработка
обновлений продолжается. Если обработчика ошибок нет, исключение пишется в лог вместе с traceback (токен в логи
никогда не попадает). Обновление, которое эта версия не может декодировать, приходит как `UndecodableUpdate` с сырыми
данными. Исключение из фоновой работы (`bot.run_in_background(...)`) приходит со значением `None` в `update`
(и `context`): она выполнялась вне какого-либо обновления.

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

Ответ Telegram с ошибкой выбрасывает исключение — подкласс `TelegramError` по коду ошибки (`BadRequest`, `Forbidden`, …).
У каждого текста ошибки, найденного в исходниках сервера Bot API, есть собственный класс, и его сообщение заканчивается
советом, что делать (любой другой текст выбрасывает класс по коду); те, что боты получают чаще всего:

| Ошибка | Базовый класс | Что говорит Telegram | Что делать |
|---|---|---|---|
| `ChatNotFound` | `BadRequest` (400) | “chat not found” | Неверный chat_id, или бота нет в этом чате (его не добавили или удалили); пользователь должен запустить бота, прежде чем бот сможет ему писать. |
| `UserNotFound` | `BadRequest` (400) | “user not found” | user_id неверный или неизвестен боту: берите id из обновлений, которые получил бот, а не из других ботов или клиентов. |
| `ChatMigrated` | `BadRequest` (400) | “group chat was upgraded to a supergroup chat” | Группа стала супергруппой: используйте error.migrate_to_chat_id как новый chat_id и храните его вместо старого. |
| `MessageNotModified` | `BadRequest` (400) | “message is not modified” | Новый текст, entities и reply markup совпадают с текущими: пропускайте редактирование, когда ничего не изменилось, или игнорируйте эту ошибку. |
| `MessageToEditNotFound` | `BadRequest` (400) | “message to edit not found” | Сообщение удалено, или пара chat_id / message_id неверна: отправьте новое сообщение вместо редактирования. |
| `MessageCantBeEdited` | `BadRequest` (400) | “message can't be edited” | Боты могут редактировать только свои сообщения (и inline-сообщения, отправленные через них), с учётом ограничений editMessage\*: вместо этого отправьте новое сообщение. |
| `MessageToDeleteNotFound` | `BadRequest` (400) | “message to delete not found” | Сообщение уже удалено, или пара chat_id / message_id неверна; при очистке это обычно можно спокойно игнорировать. |
| `MessageCantBeDeleted` | `BadRequest` (400) | “message can't be deleted” | Сообщение слишком старое для удаления (48 часов для большинства сообщений), или у бота нет права администратора can_delete_messages в этом чате; см. deleteMessage. |
| `ReplyMessageNotFound` | `BadRequest` (400) | “message to be replied not found” | Сообщение, на которое нужно ответить, удалено или находится в другом чате: проверьте reply_parameters или задайте allow_sending_without_reply=True, чтобы всё равно отправить. |
| `MessageTextIsEmpty` | `BadRequest` (400) | “message text is empty” | Передайте непустой текст: после применения parse_mode в тексте должен остаться хотя бы один видимый символ. |
| `MessageIsTooLong` | `BadRequest` (400) | “message is too long” | Текст сообщения ограничен 4096 символами (подпись — 1024) после разбора entities: отправьте его с split=True (send_message, send_&lt;media&gt; с подписью, reply_to, answer_to), и он уйдёт несколькими сообщениями. |
| `CantParseEntities` | `BadRequest` (400) | “can't parse entities” | Текст недопустим для parse_mode: экранируйте &lt;, &gt; и &amp; в HTML (специальные символы в MarkdownV2) и закрывайте каждый тег; в описании ошибки указано смещение в байтах. |
| `QueryIsTooOld` | `BadRequest` (400) | “query is too old” | На callback или inline query ответили слишком поздно или больше одного раза: отвечайте сразу, до любой медленной работы, и только один раз. |
| `WrongFileIdentifier` | `BadRequest` (400) | “wrong file identifier/http url specified” | file_id имеет неверный формат или принадлежит другому боту, или Telegram не смог скачать URL: загрузите сам файл через InputFile. |
| `ButtonDataInvalid` | `BadRequest` (400) | “button_data_invalid” | callback_data должен занимать 1-64 байта в UTF-8: сократите его или храните данные в другом месте, а в кнопку кладите только ключ. |
| `NotEnoughRights` | `BadRequest` (400) | “not enough rights” | У бота нет права, нужного для этого вызова: сделайте его администратором с этим правом или расширьте разрешения участников чата. |
| `PeerIdInvalid` | `BadRequest` (400) | “peer_id_invalid” | chat_id не указывает на чат, доступный боту: берите его из обновления, которое получил бот; пользователь должен сначала запустить бота, а бот должен быть участником группы или канала. |
| `MessageThreadNotFound` | `BadRequest` (400) | “message thread not found” | message_thread_id не указывает ни на одну тему этого чата (удалённую или из другого чата): возьмите его из сообщения в теме или не задавайте, чтобы отправить в тему для общих вопросов. |
| `NotEnoughRightsToSend` | `BadRequest` (400) | “not enough rights to send” | Разрешения чата запрещают боту такие сообщения (текст, фото, ...): попросите администратора разрешить их или сделайте бота администратором. |
| `NoWriteAccess` | `BadRequest` (400) | “have no write access to the chat” | Бот не может писать в этом чате (он ограничен, или публиковать могут только администраторы): сделайте его администратором или снимите ограничение. |
| `ChatAdminRequired` | `BadRequest` (400) | “chat_admin_required” | Для этого вызова бот должен быть администратором чата: назначьте его администратором с правом, которое указано в документации метода. |
| `UserIsAdministrator` | `BadRequest` (400) | “user is an administrator of the chat” | Администраторов нельзя ограничить или заблокировать: сначала лишите пользователя прав администратора (бот может лишить прав только тех администраторов, которых назначил сам). |
| `MethodForSupergroupsOnly` | `BadRequest` (400) | “method is available only in supergroups” | Этот метод работает только в супергруппах, а не в обычных группах: преобразуйте группу в супергруппу и используйте её новый id чата. |
| `ButtonUrlInvalid` | `BadRequest` (400) | “inline keyboard button url” или “button_url_invalid” | url inline-кнопки — недействительная ссылка: используйте абсолютный URL http://, https:// или tg:// без пробелов. |
| `MessageIdInvalid` | `BadRequest` (400) | “message_id_invalid” | message_id не указывает на сообщение этого чата: берите id сообщений из обновлений того же чата. |
| `MessageCantBeForwarded` | `BadRequest` (400) | “can't be forwarded” | forward_message не может переслать сообщение: у него защищённое содержимое (has_protected_content чата или сообщения; если это касается всего чата, об этом сказано в тексте), это служебное сообщение или самоуничтожающееся медиа, или содержимое, которое бот не может отправлять в chat_id (фото, опросы, ... без соответствующего права там). forward_messages и copy_messages отвечают "Messages can't be forwarded", когда ни одно из сообщений нельзя отправить. Бот всё же может скопировать защищённое содержимое через copy_message (MessageCantBeCopied перечисляет, что скопировать нельзя); иначе отправьте содержимое заново подходящим методом send_\*, если такой есть, или дайте боту это право в chat_id. |
| `NoTextToEdit` | `BadRequest` (400) | “there is no text in the message to edit” | У сообщения нет текста (фото, документ, ...): редактируйте его подпись через edit_message_caption или медиа через edit_message_media. |
| `CaptionIsTooLong` | `BadRequest` (400) | “message caption is too long” | Подпись ограничена 1024 символами после разбора entities: сократите её или отправьте остаток отдельным текстовым сообщением. |
| `FileIsTooBig` | `BadRequest` (400) | “file is too big” | getFile отдаёт файлы до 20 МБ, поэтому бот не может скачать этот файл с серверов Telegram: у локального сервера Bot API (base_url=) такого ограничения нет. |
| `FailedToGetUrlContent` | `BadRequest` (400) | “failed to get http url content” | Telegram не смог скачать URL, переданный как файл: сделайте его публично доступным по HTTP(S) или загрузите сам файл через InputFile. |
| `BotBlocked` | `Forbidden` (403) | “bot was blocked by the user” | Пользователь заблокировал бота: перестаньте ему писать (отметьте его неактивным), пока он не разблокирует бота, о чём сообщит обновление my_chat_member. |
| `BotKicked` | `Forbidden` (403) | “bot was kicked from” | Бота удалили из этого чата: перестаньте туда писать, пока его не добавят снова, о чём сообщит обновление my_chat_member. |
| `BotNotMember` | `Forbidden` (403) | “bot is not a member of” | Сначала добавьте бота в чат (администратором, чтобы публиковать в канале), затем повторите попытку. |
| `CantInitiateConversation` | `Forbidden` (403) | “bot can't initiate conversation with a user” | Боты не могут писать первыми: пользователь должен открыть бота и нажать «Старт» (отправить /start), прежде чем бот сможет ему написать. |
| `UserDeactivated` | `Forbidden` (403) | “user is deactivated” | Аккаунт пользователя удалён: уберите его из списка получателей. |
| `CantSendToBots` | `Forbidden` (403) | “bot can't send messages to” | Боты не могут писать другим ботам: пропускайте id чатов ботов (User.is_bot) при отправке. |
| `TerminatedByOtherGetUpdates` | `Conflict` (409) | “terminated by other getupdates request” | Другой процесс выполняет polling с тем же токеном: запускайте ровно один экземпляр бота или отзовите токен в @BotFather, если не знаете, где работает другой. |
| `WebhookActive` | `Conflict` (409) | “can't use getupdates method while webhook is active” | Для этого бота задан вебхук: вызовите delete_webhook перед long polling или продолжайте получать обновления через вебхук. |

Остальные именованные ошибки (945) из каталога ошибок Telegram — в [справочнике
ошибок](/reference/errors/), каждая с советом, что делать.

Различайте неудачи вызова по классу: `TelegramError` — Telegram отказал, ничего не сделано; `NetworkError` / `TimedOut`
(`TransportError`) — ответ не пришёл, вызов мог быть выполнен; `BadResponse` (`TransportError`) — ответил не Bot API, а
что-то другое; `UndecodableResult` — вызов выполнен, но его результат не декодируется (дополнение Bot API новее этого
релиза): никогда не повторяйте его, `error.raw` содержит результат как обычный JSON, так же как его возвращает
`bot.call(...)`.

## Контекст { #context }

Обработчик, middleware или обработчик ошибок, объявивший ещё один позиционный параметр, получает контекст обновления
(здесь он назван `context`; подойдёт любое имя, так как он передаётся позиционно): `context.bot`, `context.update`
(весь `Update`) и его автора — `context.user` и `context.chat` (`None`, если в обновлении их нет: у поста в канале нет
пользователя, у inline query — чата). Для функций, которые его не объявляют, ничего не создаётся, а middleware,
обработчик и обработчик ошибок одного обновления получают один и тот же объект. Аннотируйте его как `Context[Bot]`
или `Context[AsyncBot]`, чтобы типизировать `context.bot`.

```python
from tgforge.context import Context


@bot.middleware
def audit(update: Update, call_next, context: Context[Bot]) -> None:
    if context.user is not None and context.chat is not None:
        log.info("update %s from user %s in chat %s", update.update_id, context.user.id, context.chat.id)
    call_next()
```

## Состояние { #state }

Состояние принадлежит пользователю в чате: один и тот же пользователь ведёт один диалог в личных сообщениях и другой —
в группе. `context.state` — состояние этого пользователя в этом чате (`str` или `None`, если оно не задано), а
`context.data` — `dict` с его данными; работа с ними — обычные операции с атрибутом и `dict`, одинаковые в `Bot` и
`AsyncBot`; состояние и данные сохраняются один раз после завершения обработчика и не сохраняются, если он выбрасывает исключение.
Фильтр `state=` выбирает обработчик для шага: имя, список имён, `""` — без состояния, `"*"` — любое состояние.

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

`bot.state(...)` даёт доступ к состоянию пользователя там, где обновления под рукой нет: в админском инструменте,
запланированной задаче, другом потоке. Передайте полученный объект (`bot.state(message)`,
`bot.state(callback_query)`) или идентификаторы (`user_id=` сам по себе — это личный чат пользователя, для группы
добавьте `chat_id=`). Его методы `get()`, `set(state)`, `clear()`, `get_data()`, `set_data(data)` и
`update_data(**values)` читают из хранилища и пишут в него сразу; в `AsyncBot` их вызывают с `await`.

```python
def give_discount(user_id: int, percent: int) -> None:
    """Called by an admin command or a scheduler."""
    bot.state(user_id=user_id).update_data(discount=percent)


give_discount(USER_ID, 10)
```

`bot.data` — обычный `dict`, общий для всех обработчиков и middleware бота; он живёт в памяти и никогда не
сохраняется: место для конфигурации, пулов соединений с базой данных и других объектов, которые не относятся к
отдельному пользователю.

```python
bot.data["menu"] = ["tea", "coffee"]
```

Если `workers=` больше 1, два обновления одного и того же пользователя в одном и том же чате, которые используют
состояние, никогда не обрабатываются одновременно: каждое захватывает внутрипроцессную блокировку для этого ключа, пока
оно не обработано (вместе с сохранением, а после ошибки — и с обработчиком ошибок), а обновления других
пользователей по-прежнему обрабатываются параллельно. В `Bot` блокировка захватывается при первом чтении
состояния (`context.state`, `context.data` или проверка `state=`); в `AsyncBot` — как только `context` передан
middleware, обработчику или обработчику ошибок либо при проверке `state=`, поэтому там уже само объявление `context`
считается использованием состояния и делает обновления одного пользователя в одном чате последовательными
(`context.state` — это атрибут, и он не может через `await` дождаться блокировки, которую держит другое обновление).
Долгую работу стоит выносить в `bot.run_in_background(...)`, который блокировок не захватывает, а обработчик, которому
нужен только пользователь, читает `message.from_user` (`callback_query.from_user`, …) вместо того, чтобы объявлять
`context`.
`bot.state(...)` блокировку не захватывает (обработчик может вызвать его для своего же пользователя): его записи идут
прямо в хранилище, и если обновление этого пользователя как раз обрабатывается и меняет `context.state` /
`context.data`, в итоге остаётся то, что сохранит это обновление. Между процессами с общим хранилищем тоже побеждает
последняя запись.

## Хранилища { #storages }

Состояние живёт в хранилище бота, `storage=` у `Bot(...)` / `AsyncBot(...)`. По умолчанию используется
`MemoryStorage()`: оно хранит состояние в памяти процесса и теряет его при перезапуске. `SqliteStorage` хранит его в файле базы данных SQLite (стандартная
библиотека, без сервера), так что перезапущенный бот продолжает диалоги; в этом файле могут быть и ваши собственные
таблицы. Оба работают с обоими ботами (`AsyncBot` выполняет SQLite в рабочем потоке). Боты никогда не закрывают
хранилище: это делает тот, кто его создал (`close()` или блок `with`).

По умолчанию срок хранения ограничен: каждое встроенное хранилище забывает состояние и данные ключа через 30 дней
после последней записи (`DEFAULT_STATE_TTL`), так что брошенные диалоги не накапливаются. `ttl=` (в секундах) задаёт
другой срок, `ttl=None` отключает его: состояние — это состояние диалога, поэтому то, что должно жить вечно, храните
в своей базе данных или передайте `ttl=None`. Закодированная запись состояния занимает не больше 1 MiB
(`DEFAULT_MAX_RECORD_SIZE`, `max_record_size=` у хранилища, `None` — без ограничения); бóльшая вызывает
`StateTooLarge` (из `tgforge.state`) ещё до какой-либо записи, так что сохранённая запись остаётся прежней.

У бота есть те же два ограничения, `state_ttl=` и `max_state_size=` у `Bot(...)` / `AsyncBot(...)`, с теми же
значениями по умолчанию и `None`, чтобы отключить каждое. Значение, заданное хранилищу, важнее значения бота, а
значение бота важнее значения по умолчанию: бот передаёт свои значения встроенному хранилищу для тех параметров,
которые хранилищу не заданы (и `MemoryStorage`, которое он создаёт по умолчанию). Поэтому боты с общим хранилищем
должны задать одинаковые значения, иначе второй вызовет `ValueError` при создании. Собственное хранилище управляет
своим сроком хранения само; `max_state_size=` к нему всё равно применяется.

```python
from tgforge.state import SqliteStorage

storage = SqliteStorage("bot_state.sqlite3", ttl=7 * 24 * 3600)  # forget dialogs untouched for 7 days
shop_bot = Bot(TOKEN, storage=storage, max_state_size=64 * 1024)  # the storage's ttl=, the bot's size limit
```

Для Redis нужен extra, `pip install "tgforge[redis]"`, и он вынесен в отдельный модуль: `RedisStorage` принимает
клиент `redis.Redis` (оба бота; `AsyncBot` выполняет его в рабочем потоке), `AsyncRedisStorage` — клиент
`redis.asyncio.Redis` (только `AsyncBot`). Ключи по истечении срока удаляет сам Redis (`SET … PX`).

```python
import redis
import redis.asyncio

from tgforge.state.redis import AsyncRedisStorage, RedisStorage

redis_bot = Bot(TOKEN, storage=RedisStorage(redis.Redis(host="localhost"), ttl=24 * 3600))
async_redis_bot = AsyncBot(TOKEN, storage=AsyncRedisStorage(redis.asyncio.Redis(), prefix="shop:"))
```

Несколько ботов могут использовать одно хранилище (один файл SQLite, одну базу Redis): каждый ключ начинается с id бота,
то есть части токена до `:`, поэтому их диалоги никогда не смешиваются. Токен, у которого на этом месте нет целого
числа, приводит к `ValueError` при создании бота. В Redis ключ выглядит как `tgforge:<bot id>:<chat id>:<user id>`:
id бота берётся из токена и никогда не меняется, в отличие от username бота; `prefix=` заменяет только `tgforge:`,
id бота остаётся.

В Redis нет ограничения памяти для отдельного префикса ключей: ограничьте память всего сервера через `maxmemory` и
задайте `maxmemory-policy noeviction`, тогда заполненный сервер отказывает в записи (запись вызывает ошибку), а не
молча выбрасывает диалоги. Если пользователь Redis в проекте ограничен шаблоном ключей ACL, шаблон должен охватывать
префикс, например `~tgforge:*` (или задайте `prefix=` под шаблон).

Собственное хранилище — это три метода, работающих с байтами: `get(key)`, `set(key, value)` и `delete(key)` (`async def` для
`AsyncBot`); формат записи и ключ определяет tgforge (`tgforge.state.Storage` / `AsyncStorage`).

## Long polling { #long-polling }

```python
bot.run_polling()
```

`run_polling()` работает, пока не будет вызван `bot.stop_polling()` (из обработчика или другого потока) или пока не
нажмут Ctrl+C. Он запрашивает у Telegram только те типы обновлений, для которых есть обработчики (`allowed_updates=`,
чтобы выбрать самостоятельно), повторяет запросы после сетевых сбоев и ответов `429` / `5xx` с нарастающей задержкой, а
при неверном токене (`Unauthorized`) или втором запущенном экземпляре (`Conflict`) останавливается с ошибкой. Обновления
обрабатываются одновременно в `workers=2` потоках (`workers=1` — по одному); остановка дожидается обработчиков, которые
как раз выполняются, и подтверждает обработанные обновления, так что ни одно не будет доставлено дважды. В Windows
Ctrl+C во время запроса long poll срабатывает, когда запрос возвращается, — в пределах `timeout` опрашивания (по
умолчанию 10 с); в Linux и macOS — сразу.

`bot.health()` показывает, живо ли опрашивание (`running`, `last_poll_at`, `age`, `healthy`: по умолчанию — был ли
ответ на `getUpdates` за последние `2 * (timeout + 30)` секунд). `run_polling(health_port=8080)` ещё и отдаёт его по
адресу `GET /health` (200 `ok <age>`, иначе 503 `stale <age>`; больше ничего, никакого токена) на `127.0.0.1` — этого
достаточно для `healthcheck` Docker, который выполняется внутри контейнера. В slim-образах нет `curl`; проверяйте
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

Никогда не публикуйте порт health; `health_host="0.0.0.0"` — только для проверки из другого контейнера в его сети.

## AsyncBot { #asyncbot }

То же самое с обработчиками, middleware и обработчиком ошибок на `async def` и с `await`; `workers` — это задачи.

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

`run_webhook(url)` обслуживает вебхук средствами стандартной библиотеки и рассчитан на работу за обратным прокси
(nginx, Caddy), который терминирует HTTPS: по умолчанию он слушает `127.0.0.1:8080`, вызывает `setWebhook` со
случайным секретным токеном и типами обновлений, для которых есть обработчики, и отклоняет запросы без этого секрета.
`stop_webhook()` останавливает его так же корректно, как и polling. В `AsyncBot` его вызывают с `await`.

Открытый наружу порт держите за прокси, также с `host="0.0.0.0"` или `ssl_context=`: собственные ограничения сервера
(не больше 150 соединений с одного адреса клиента и 200 всего, 5 с на строку запроса и заголовки) делают поток
медленных соединений легче переносимым, но не безвредным. Когда все его соединения заняты, он пишет предупреждение в
лог.

```python
bot.run_webhook("https://bot.example.com/telegram", port=8080)
```

Если вы используете веб-фреймворк, проверьте заголовок с секретом и передайте тело запроса в `process_update` (с `await` в
`AsyncBot`), который запускает middleware, обработчики и обработчик ошибок для этого обновления:

```python
from tgforge.webhook import SECRET_TOKEN_HEADER, check_secret_token


def telegram_view(headers: dict[str, str], body: bytes) -> int:
    """The view of POST /telegram in your framework; returns the HTTP status."""
    if not check_secret_token(headers.get(SECRET_TOKEN_HEADER), SECRET):
        return 403
    bot.process_update(body)
    return 200
```

Вебхук устанавливается один раз: `bot.set_webhook(url, secret_token=SECRET)`.
