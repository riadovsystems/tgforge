# Как писать Telegram-ботов с tgforge { #writing-telegram-bots-with-tgforge }

Руководство для ИИ-агентов (и людей), которые пишут бота **с помощью** tgforge. Оно поставляется внутри пакета, поэтому
соответствует установленной версии: `python -m tgforge agents` выводит его, а `python -m tgforge agents -o AGENTS.md`
записывает в проект бота (как есть, в UTF-8; `>` оболочки может изменить кодировку, как это делает Windows PowerShell
5.1). Каждый список ниже сгенерирован из установленного кода, а блоки кода запускаются собственными тестами tgforge.

## Модель работы { #the-mental-model }

- **Один объект `bot`.** `Bot` синхронный: обработчики — обычные функции `def`, и выполняются они в рабочих потоках.
  `AsyncBot` асинхронный: обработчики — `async def`, и каждый вызов делается с `await`. У обоих одинаковые имена и
  параметры; для каждого бота выберите один из них.
- **Имена — из Bot API, в snake_case.** `sendMessage` → `bot.send_message`, параметры точно как в
  [документации Bot API](https://core.telegram.org/bots/api); переименовано только то, что конфликтует с Python
  (`from` → `from_user`). Сначала
  идёт адресат, потом содержимое, оба позиционно; всё остальное передаётся только по имени:
  `bot.send_message(42, "Hi", disable_notification=True)`, `bot.ban_chat_member(chat_id, user_id)`. У метода с
  `inline_message_id` содержимое идёт первым: `bot.edit_message_text("New", chat_id, message_id)` или
  `bot.edit_message_text("New", inline_message_id=id)`; ответ тоже позиционный:
  `bot.answer_callback_query(callback_query.id, "Done")`.
- **Полученные объекты — это обычные типизированные данные.** У `Message`, `CallbackQuery` и остальных есть поля, но
  нет методов. Чтобы что-то сделать с таким объектом, вызовите бота: **метод-сокращение** принимает полученный объект
  и берёт из него идентификатор чата, сообщения или запроса (`bot.reply_to(message, "Hi")`,
  `bot.answer_callback(callback_query, text="Done")`, `bot.edit_text(message, text=…)`).
- **Обработчики — это декораторы, а фильтры — их именованные аргументы.** `@bot.on_message(commands="start")`,
  `@bot.on_callback_query(prefix="order:")`. Обработчики одного типа перебираются в порядке регистрации; обновление
  обрабатывает первый, у которого сработали все фильтры. Обработчик принимает содержимое обновления (`message`,
  `callback_query`, …) и при необходимости второй позиционный параметр — `context` (`context.state`, `context.data`,
  `context.user`, `context.chat`, `context.bot`).
- **Удобства включены по умолчанию**, и каждое из них можно выключить: бот отвечает на callback query после
  завершения обработчика, методы-сокращения редактирования игнорируют ошибку «message is not modified», альбом
  приходит одним обновлением, а запросы, упёршиеся во flood-ограничение, повторяются.

## Полный бот { #a-complete-bot }

Поместите обработчики в функцию, которая принимает бота, а настоящего бота создавайте в блоке `__main__`. Тогда тесты
передадут той же функции `MockBot` (см. «Тестирование»).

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

`run_polling()` работает до Ctrl+C или до `bot.stop_polling()` (в Windows Ctrl+C во время запроса long poll срабатывает,
когда запрос возвращается, — в пределах `timeout` опрашивания, по умолчанию 10 с; в Linux и macOS — сразу);
`run_webhook(url)` обслуживает вебхук за обратным прокси, а `bot.process_update(body)` передаёт обработчикам одно
обновление, полученное вашим собственным веб-фреймворком. Большой бот разносит обработчики по модулям с помощью
`tgforge.router.Router` (те же декораторы) и `bot.include(router)`; обработчики роутера обращаются к боту через
`context.bot`. Открытый наружу порт `run_webhook` держите за прокси: собственные ограничения сервера (150 соединений с
одного адреса клиента, 5 с на заголовки запроса) делают поток медленных соединений дешевле, но не безвредным.

## Обработчики и фильтры { #handlers-and-filters }

Должны сработать все заданные фильтры; список означает любое из его значений. Неверное значение
(`chat_type="privat"`) вызывает ошибку уже при выполнении декоратора, а не при получении обновления. Для условия,
которое не покрывает ни один фильтр, используйте `func=`.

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

Каждый декоратор принимает только те фильтры, которые имеют смысл для его типа:

| Декораторы | Фильтры |
|---|---|
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type=`, `content=`, `commands=`, `text=`, `regexp=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `state=`, `func=`, `throttle=` |
| `on_deleted_business_messages`, `on_message_reaction_count`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type=`, `func=` |
| `on_message_reaction`, `on_inline_query`, `on_widget_query`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request` | `chat_type=`, `state=`, `func=`, `throttle=` |
| `on_callback_query` | `chat_type=`, `data=`, `prefix=`, `state=`, `admin_only=`, `func=`, `throttle=` |
| `on_poll` | `func=` |

Необязательные поля равны `None`, если их нет: `message.text` у фото, `message.from_user` в канале,
`callback_query.message` у старого сообщения. Проверяйте их перед использованием; типы показывают, какие поля могут
быть `None`.

## Состояние { #state }

`context.state` (`str` или `None`) и `context.data` (`dict`) принадлежат пользователю, от которого пришло обновление,
в этом чате; они сохраняются после завершения обработчика (но не тогда, когда он выбрасывает исключение), а с
состоянием сверяется фильтр `state=`: имя, список имён, `""` — без состояния, `"*"` — любое. Вне обработчика
`bot.state(user_id=…)` (`.get()`, `.set(...)`, `.clear()`, `.get_data()`, `.update_data(...)`) читает из хранилища и
пишет в него напрямую. По умолчанию состояние живёт в памяти; `storage=SqliteStorage("bot.sqlite3")` (из
`tgforge.state`) сохраняет диалоги между перезапусками. Ключ удаляется через 30 дней после последней записи, а запись
занимает не больше 1 MiB (бóльшая вызывает `StateTooLarge`): это меняют `state_ttl=` / `max_state_size=` бота,
`ttl=` / `max_record_size=` хранилища важнее их, `None` отключает каждое. Ключи `RedisStorage` (`tgforge.state.redis`)
выглядят как `tgforge:<bot id>:<chat id>:<user id>`; память Redis ограничивают через `maxmemory` сервера и
`maxmemory-policy noeviction`. `bot.data` — обычный `dict` для объектов, общих для всего бота
(конфигурация, пул соединений с базой данных); он никогда не сохраняется.

## Клавиатуры и HTML { #keyboards-and-html }

`tgforge.utils.keyboards` строит клавиатуры: `button(text, data=…)` (или `url=`, …), `inline_keyboard(buttons,
columns=…)`, `reply_keyboard(...)`, `pagination(page, pages, prefix=…)` и `page_of(items, page, per_page=…)`.
Callback `data` занимает не больше 64 байт: храните в нём идентификаторы (`"order:42"`) и получайте их обратно через
`prefix=`. `tgforge.utils.html` экранирует текст пользователя и строит разметку для `parse_mode="HTML"`.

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

## Ошибки { #errors }

Ответ Telegram с ошибкой выбрасывает исключение — подкласс `TelegramError` (`tgforge.errors`) по коду ошибки
(`BadRequest`, `Forbidden`, …). У каждого текста ошибки, найденного в исходниках сервера Bot API, есть собственный
именованный класс — подкласс этого класса, — и его сообщение заканчивается советом, что делать (любой другой текст
выбрасывает класс по коду): таблица ниже перечисляет те, что боты получают чаще всего, справочник ошибок — все.
Перехватывайте класс и никогда не сравнивайте текст сообщения об ошибке. Исключение в обработчике попадает в `@bot.on_error` (`(error, update)` или `(error, update, context)`), и
обработка обновлений продолжается; если обработчика ошибок нет, исключение пишется в лог.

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

## Методы-сокращения { #shortcuts }

Методы бота, которые принимают полученный объект; остальные их параметры — те же, что у метода, который они вызывают.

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

## Длинные тексты, рассылки, альбомы, ограничение частоты { #long-texts-mass-sends-albums-throttling }

- **Длинные тексты:** с `split=True` методы `send_message`, `send_<media>` с подписью и `reply_to` / `answer_to`
  отправляют текст длиннее 4096 символов (подпись длиннее 1024) несколькими сообщениями, разрезанными по абзацам, с
  закрытыми и заново открытыми HTML-тегами, и возвращают их список.
- **Рассылки:** `bot.broadcast(chat_ids, send)` вызывает `send(chat_id)` для каждого чата, а
  `bot.broadcast(chat_ids, copy=message)` копирует одно подготовленное сообщение; рассылка притормаживает, чтобы
  укладываться в лимиты Telegram, пережидает ответы `429`, продолжается после сбоев и возвращает отчёт (`sent`,
  `blocked`, `failed`). Запускайте её из обработчика через `bot.run_in_background`. `rate_limit=True` притормаживает и
  все остальные отправки бота (по умолчанию выключено; большинству ботов это никогда не понадобится).
- **Альбомы:** при `collect_albums=True` (по умолчанию) фото и видео, отправленные вместе, попадают в `on_message` один
  раз: первая часть — как `message`, а все части — в `context.album`.
- **Ограничение частоты:** `throttle=N` в декораторе запускает обработчик не чаще одного раза в `N` секунд для каждого
  пользователя в чате; первое отброшенное обновление в каждом таком окне попадает в `@bot.on_throttled`.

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

## Параметры бота { #bot-options }

Передаются один раз в `Bot(...)` / `AsyncBot(...)`; значения по умолчанию, такие как `parse_mode`, подставляются в
каждый вызов, где они не указаны, а явно переданный аргумент имеет приоритет.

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

Удобства, включённые по умолчанию, и как выключить каждое из них:

| Переключатель | По умолчанию | Чтобы отключить | Что делает |
|---|---|---|---|
| `safe_edits` | `True` | `False` | Методы-сокращения `edit_*` считают `MessageNotModified` (ничего не изменилось) успехом. |
| `auto_answer_callbacks` | `True` | `False` | Отвечать на callback query, к которому подошёл обработчик, но не ответил на него. |
| `collect_albums` | `True` | `False` | Обрабатывать альбом один раз, его части — в `context.album`. |
| `flood_retries` | `3` | `0` | Сколько раз заново отправляется вызов, отклонённый с `TooManyRequests` (`0`: выключено). |

## AsyncBot и долгая работа { #asyncbot-and-long-work }

В `AsyncBot` каждый обработчик — `async def`, и каждый вызов делается с `await`; никогда не блокируйте цикл событий
(никаких `time.sleep`, `requests` или синхронного драйвера базы данных в обработчике): вызывайте с `await` асинхронную
библиотеку или `asyncio.to_thread(...)`. Долгую работу (отчёт, скачивание большого файла, обращение к внешнему API)
выносите в `bot.run_in_background(function, *args)`, который есть у обоих ботов. Этот метод возвращает управление
сразу (его не вызывают с `await`), выполняет обычную функцию `def` в потоке (в `Bot`), а `async def` — как задачу
(в `AsyncBot`). Сама функция не получает `context` (передайте ей всё, что нужно), а её исключение попадает в
`on_error` с `update=None`. Обновления одного пользователя в одном чате, которые используют состояние, обрабатываются строго по
очереди, под блокировкой, которая удерживается до конца обработки обновления (вместе с обработчиком ошибок). В `Bot`
блокировка захватывается при первом чтении `context.state` / `context.data` или при проверке `state=`; в `AsyncBot` —
как только обработчик объявляет `context` или выполняется проверка `state=`. Долгая работа под этой блокировкой
задерживает следующее обновление пользователя — ещё одна причина вынести её из обработчика.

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

## Проверка состояния { #health-check }

`bot.health()` показывает, жив ли long polling; на обоих ботах это обычный метод (без `await`), который можно вызывать
из любого потока. Он возвращает замороженный `tgforge.health.HealthStatus`: `running` (`run_polling` в своём цикле),
`last_poll_at` (время UTC последнего ответа на `getUpdates`, `None` до первого), `age` (секунды с тех пор) и `healthy`
(`running` и `age` в пределах окна). Считается каждый ответ на `getUpdates`, и пустой тоже; неудачный или повторённый
запрос — нет. Окно по умолчанию — `2 * (timeout + 30)` секунд, 80 при стандартном long poll, так что сбой сети с
одной-двумя паузами между повторами не даёт ложных тревог; другое окно — `bot.health(window=…)`. У вебхуков состояния нет.

`run_polling(health_port=8080)` ещё и отдаёт его по HTTP, пока идёт опрашивание (по умолчанию выключено):
`GET /health` отвечает 200 `ok <age>`, когда всё хорошо, иначе 503 `stale <age>` (`stale never` до первого ответа);
любой другой путь — 404, любой другой метод — 405, и больше ничего не отдаётся (ни токена, ни обновлений). Его окно
задаёт `health_window=`. Он слушает на `127.0.0.1`, и этого достаточно для `healthcheck` Docker: тот выполняется внутри
контейнера. В slim-образах нет `curl`, так что проверяйте Python, чей `urlopen` падает на 503:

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

Тогда Docker показывает контейнер как unhealthy, но сам его не перезапускает; `restart: always` перезапускает
завершившийся процесс, как бывает, когда `run_polling` поднимает `Unauthorized` или `Conflict`. Никогда не публикуйте
порт health (ни записи в `ports:`, ни открытого порта в файрволе): никому вне контейнера он не нужен. Передавайте
`health_host="0.0.0.0"` только для проверки из другого контейнера в той же сети Docker: так он слушает на всех
интерфейсах контейнера, и ответ скажет любому, кто до него доберётся, опрашивает ли бот Telegram.

## Тестирование { #testing }

`tgforge.testing.MockBot` (`AsyncMockBot` для `AsyncBot`) — это настоящий бот поверх поддельного Bot API: ни один
запрос не выходит за пределы процесса. Каждый вызов записывается в `bot.calls` как `Call(method, params)` (`method` —
в snake_case, а метод-сокращение записывается под именем метода, который он вызывает) и получает правдоподобный ответ;
`bot.set_answer(method, result)` и `bot.set_error(method, error)` задают ответ, а `bot.set_file(file_id, data)` делает
файл доступным для скачивания (`get_file` и `bot.download`). `feed_message(text, user_id=…)`,
`feed_callback_query(data, user_id=…)` и `feed_update(data)` пропускают обновление через middleware, фильтры,
обработчики и удобства и возвращают управление, когда обработчик завершился (в `AsyncMockBot` их вызывают с `await`);
исключение обработчика выбрасывается из `feed_*`, если его не перехватит `on_error`. `flush_albums()` передаёт дальше
накопленные части альбомов. Как и с вебхуком, обновление с `update_id`, который уже подавали, пропускается:
давайте каждому написанному вручную обновлению свой id (те, что создают `feed_message` и `feed_callback_query`,
начинаются с 1 000 000 000). С pytest это обычные тестовые функции:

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

## Чего не делать { #what-not-to-do }

- Никаких методов у полученных объектов: не `message.reply(...)`, `message.answer(...)`, `callback_query.answer()`, а
  `bot.reply_to(message, ...)`, `bot.answer_to(message, ...)`, `bot.answer_callback(callback_query, ...)`.
- Никаких идиом aiogram или pyTelegramBotAPI: никаких `Dispatcher`, `@dp.message(...)`, `@bot.message_handler(...)`,
  фильтров `F` (`F.text == "hi"`), объектов-фильтров и импортов `types.Message` из других библиотек. Фильтры — это
  именованные аргументы (`text="hi"`); всё остальное — `func=`.
- Не ставьте содержимое перед адресатом там, где адресат позиционный, и не передавайте по позиции ничего за пределами
  позиционной части метода: `bot.send_message(text, chat_id=chat_id)` — ошибка; пишите `bot.send_message(chat_id,
  text)`, остальное — по имени. Проверяйте сигнатуру: `python -m tgforge doc <name>`.
- Никакого camelCase (`bot.sendMessage`, `message.from`): snake_case, `message.from_user`.
- Никаких коротких имён: не `ctx`, `msg`, `cb`, `query` в качестве параметров или переменных, а `message`,
  `callback_query`, `inline_query`, `update`, `error`, `context`.
- Никаких обработчиков `async def` в `Bot` и обработчиков на обычных функциях `def` в `AsyncBot` (это приводит к
  `TypeError` при применении декоратора).
- Никакой блокирующей работы в обработчике `AsyncBot` и никакой долгой работы ни в каком обработчике:
  `bot.run_in_background(...)`.
- Не разбивайте длинные тексты вручную (и не перехватывайте `MessageIsTooLong`, чтобы повторить отправку покороче):
  `split=True`.
- Никаких самописных циклов отправки во много чатов (`for chat_id in subscribers: bot.send_message(...)`): такой цикл
  упирается во flood-ограничения и останавливается на первом пользователе, заблокировавшем бота; `bot.broadcast(...)`.
- Никакого токена в коде, логах, сообщениях или исключениях: читайте его из окружения (`os.environ["BOT_TOKEN"]`) или
  из хранилища секретов; tgforge никогда не пишет его в лог.
- Не отвечайте на callback query только ради того, чтобы остановить индикатор загрузки, и не перехватывайте
  `MessageNotModified` вокруг `edit_text`: удобства делают и то и другое. Не разбирайте `/command` вручную: есть
  `commands=`, а для deep link — `message.start_payload`.
- Никакого `bot.call("sendMessage", ...)` для метода, который в tgforge есть; `bot.call` нужен для метода, который
  новее установленной версии. Никаких импортов из `tgforge._generated` или других приватных модулей.
- Никакого второго процесса с polling для того же токена (`TerminatedByOtherGetUpdates`): polling ведёт один процесс,
  иначе используйте вебхук.

## Где искать справку { #where-to-look-things-up }

- `python -m tgforge doc <name>`: сигнатура, все параметры, написанный вручную пример и ссылка на документацию для метода
  (`send_message`, а также `sendMessage`), метода-сокращения (`reply_to`), атрибута бота (`run_polling`), декоратора
  (`on_message`), типа (`Message`), перечисления (`ChatType`), ошибки (`ChatNotFound`) или вспомогательной функции (`html.bold`) —
  офлайн, для установленной версии.
- [`llms.txt`](/llms.txt): оглавление небольших файлов, по одному на тему (раздел этого руководства,
  страница сайта, часть справочника), каждый не больше 48 КБ; [`llms-full.txt`](/llms-full.txt) — все они в
  одном файле.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): готовые боты (команды и клавиатуры,
  диалоги с состоянием, `AsyncBot`, роутеры, альбомы и скачивание файлов, вебхуки, рассылки, inline-режим), каждый из
  них протестирован с `MockBot`. Ради краткости они создают `bot` на уровне модуля (их тесты подменяют
  `tgforge.Bot`); в проекте помещайте обработчики в `register(bot)`, как показано выше.
