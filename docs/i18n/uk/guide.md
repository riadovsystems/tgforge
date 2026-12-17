<!-- source: guide.md sha256:482c6e8a31a1434bdee8bbd4927e144be33e3259d910d328e202f9d2d990d15b -->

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

<!-- generated: filters -->
<!-- /generated -->

Кожен декоратор приймає лише ті фільтри, що мають сенс для його типу:

<!-- generated: filter-kinds -->
<!-- /generated -->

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

<!-- generated: errors -->
<!-- /generated -->

Розрізняйте невдачі виклику за класом: `TelegramError` — Telegram відмовив, нічого не зроблено; `NetworkError` /
`TimedOut` (`TransportError`) — відповідь не надійшла, виклик міг бути виконаний; `BadResponse` (`TransportError`) —
відповів не Bot API, а щось інше; `UndecodableResult` — виклик виконано, але його результат не декодується (доповнення
Bot API, новіше за цей реліз): ніколи не повторюйте його, `error.raw` містить результат як звичайний JSON, так само як
його повертає `bot.call(...)`.

## Методи-скорочення { #shortcuts }

Методи бота, що приймають отриманий об'єкт; решта їхніх параметрів — ті самі, що й у методу, який вони викликають.

<!-- generated: shortcuts -->
<!-- /generated -->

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

<!-- generated: bot-options -->
<!-- /generated -->

Типово увімкнені зручності й те, як вимкнути кожну з них:

<!-- generated: switches -->
<!-- /generated -->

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
- [`llms.txt`](https://tgforge.riadov.app/llms.txt): зміст невеликих файлів, по одному на тему (розділ цього посібника, сторінка
  сайту, частина довідника), кожен не більше 48 КБ; [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) — усі вони в одному
  файлі.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples): готові боти (команди й клавіатури,
  діалоги зі станом, `AsyncBot`, роутери, альбоми й отримання файлів, вебхуки, розсилки, inline-режим),
  кожен протестований з `MockBot`. Щоб лишатися короткими, вони створюють `bot` на рівні модуля (їхні тести
  підміняють `tgforge.Bot`); у проєкті помістіть обробники в `register(bot)`, як вище.
