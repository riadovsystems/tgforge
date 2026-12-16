<!-- source: handling-updates.md sha256:f9dab5c8bcc53f5c6275c6621e7dacf9ccd06406829e629fa2cb1ab498bf4183 -->

# Обработка обновлений { #handling-updates }

Обработчики регистрируются декораторами `on_<kind>`, по одному на каждый тип обновления (`on_message`,
`on_callback_query`, `on_inline_query`, `on_chat_member`, …). Обработчик получает содержимое обновления: `Message`,
`CallbackQuery` и так далее. Фильтры — это именованные аргументы декоратора. Обработчики одного типа перебираются в
порядке регистрации; обновление обрабатывает первый, у которого сработали все фильтры.

Примеры используют `TOKEN` — токен вашего бота от @BotFather (`TOKEN = os.environ["BOT_TOKEN"]`, как в [полном
боте](https://tgforge.riadov.app/#a-complete-bot)), `CHAT_ID` и `USER_ID` — id чата и пользователя, которых бот знает, и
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

<!-- generated: filters -->
<!-- /generated -->

Каждый декоратор принимает только те фильтры, которые имеют смысл для его типа (таблица ниже), а неверное значение
(`chat_type="privat"`, пустой список) вызывает ошибку уже при выполнении декоратора, а не при получении обновления.

<!-- generated: filter-kinds -->
<!-- /generated -->

Методы-сокращения вроде `bot.reply_to(message, …)` выше — это методы бота, которые принимают полученный объект и
берут из него идентификатор чата, сообщения или запроса, так что вы передаёте только то, что хотите сказать. У них
одинаковые имена в `Bot` и `AsyncBot`, и каждый из них вызывает один сгенерированный метод (`reply_to` → `send_message`),
поэтому остальные параметры этого метода тоже доступны: позиционная часть сокращения — это то, что позиционная часть метода оставляет после полученного объекта (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, "Done")` с необязательным текстом), остальное — только по имени. Все
методы-сокращения:

<!-- generated: shortcuts -->
<!-- /generated -->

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

<!-- generated: errors -->
<!-- /generated -->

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
