<!-- source: index.md sha256:6c46be7cb02198c24400bd9b2a37164900ad7d72cf95abcf4df68758c1aba6e9 -->

# tgforge { #tgforge }

**Telegram Bot API для Python: увесь API, повністю типізований, який оновлюється в той самий день, коли Telegram випускає нову версію.**

**Документація:** [tgforge.riadov.app](https://tgforge.riadov.app): посібник, окрема сторінка для кожної теми, довідник
усіх імен і приклади; посібник і сторінки тем є також українською, російською та польською (меню мов у заголовку
сайту).

> ⚠️ Бібліотека на ранній стадії розробки (альфа): рукописний шар (імена й поведінка диспетчера, зручностей і
> допоміжних засобів) ще може змінюватися між релізами. Версія не є ознакою зрілості: `X.Y` — це версія Telegram Bot
> API (`10.5.0` — це Bot API 10.5, а не десятий реліз), а `Z` лічить релізи tgforge для неї. Що вже працює:
> усі методи й типи Bot API, згенеровані з документації, у синхронному `Bot` та асинхронному `AsyncBot`; надсилання
> файлів; типізовані помилки; методи-скорочення на кшталт `bot.reply_to(message, …)`; диспетчер (обробники з фільтрами,
> роутери, middleware, обробка помилок, long polling і вебхуки); контекст оновлення та стан користувача в пам'яті,
> SQLite або Redis; зручності (типові значення для всього бота, повтор після flood-обмеження, безпечне редагування,
> автоматична відповідь на callback query, поділ довгих текстів, допоміжні функції для HTML і клавіатур, альбоми, deep
> links, отримання файлів із Telegram, фонова робота, розсилки, обмеження частоти); `MockBot` для тестів; допомога для
> ШІ-агентів (посібник у складі пакета, `llms.txt`, офлайн-довідник `doc`, протестовані приклади) і сайт документації,
> а також щоденне автооновлення (нова версія Bot API стає pull request у день виходу).
> Дорожня карта: [docs/dev/ROADMAP.md](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/ROADMAP.md).

## Чому tgforge { #why }

- **Увесь Bot API.** Кожен метод і тип згенеровано з офіційної документації, тож нічого не бракує й нічого не
  відстає.
- **Оновлення в день релізу.** Щоденна задача помічає новий реліз Bot API, перегенеровує код і відкриває pull request.
- **Знайомі імена.** `sendMessage` → `bot.send_message`, параметри точно як в
  [офіційній документації](https://core.telegram.org/bots/api). Зручності надбудовано зверху, і базовий API вони
  ніколи не перейменовують.
- **Просто.** Один об'єкт `bot`, синхронний або асинхронний з тими самими іменами, фільтри як аргументи декоратора,
  жодної магії.
- **Створено для людей і ШІ-агентів.** Повні анотації типів, перевірені pyright у режимі strict, `py.typed`,
  docstrings з офіційної документації з написаним вручну й перевіреним тестами прикладом для кожного методу,
  [посібник для агентів, які пишуть ботів](https://tgforge.riadov.app/for-ai-agents/), що постачається в пакеті,
  [`llms.txt`](https://tgforge.riadov.app/llms.txt), офлайн-довідник `python -m tgforge doc <name>`,
  [`MockBot`](https://tgforge.riadov.app/testing/) для тестів без мережі та
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples), які перевіряються в CI.

## Встановлення { #install }

```bash
pip install tgforge
```

Python 3.11 або новіший. Єдині залежності — `httpx` і `msgspec`; `pip install "tgforge[redis]"` додає `redis` для
сховища стану користувачів у Redis.

## Повний бот { #a-complete-bot }

`bot.py`:

```python
import os

from tgforge import Bot
from tgforge.types import Message

TOKEN = os.environ["BOT_TOKEN"]  # the token @BotFather gave you
bot = Bot(TOKEN)


@bot.on_message(commands="start")
def start(message: Message) -> None:
    bot.reply_to(message, "Hi! I am a tgforge bot.")


bot.run_polling()
```

Запустіть його з токеном вашого бота в `BOT_TOKEN` (`$env:BOT_TOKEN = "123456:ABC…"` у PowerShell), потім надішліть
боту `/start` у Telegram; Ctrl+C зупиняє його:

```bash
BOT_TOKEN="123456:ABC…" python bot.py
```

## Що всередині { #whats-in-it }

- [Виклик API](https://tgforge.riadov.app/calling-the-api/): кожен метод Bot API в `Bot` і `AsyncBot`, типізовані результати й
  помилки, надсилання файлів.
- [Обробка оновлень](https://tgforge.riadov.app/handling-updates/): обробники з фільтрами, роутери, middleware, помилки, контекст,
  стан користувача, long polling і вебхуки.
- [Зручності](https://tgforge.riadov.app/conveniences/): типові значення для всього бота, повтори, допоміжні функції для HTML і
  клавіатур, довгі тексти, альбоми, отримання файлів, deep links, розсилки, обмеження частоти — кожну можна вимкнути.
- [Тестування](https://tgforge.riadov.app/testing/): `MockBot` і `AsyncMockBot`, бот, протестований без мережі.
- [Для ШІ-агентів](https://tgforge.riadov.app/for-ai-agents/), [структура пакета](https://tgforge.riadov.app/package-layout/)
  і [версіонування](https://tgforge.riadov.app/versioning/).

## Посилання { #links }

- [Сайт документації](https://tgforge.riadov.app/): усі сторінки вище, також українською, російською та польською.
- [Посібник для агентів, які пишуть ботів](https://tgforge.riadov.app/guide/), його також друкує `python -m tgforge agents`.
- [Довідник](https://tgforge.riadov.app/reference/bot-api-methods/) кожного методу, типу, помилки й допоміжної функції, також
  офлайн: `python -m tgforge doc <name>`.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) — документація для мовних моделей: зміст невеликих файлів, по одному на тему.
- [Приклади](https://tgforge.riadov.app/examples/): повні боти, кожен протестований у CI.
- [Журнал змін](https://github.com/riadovsystems/tgforge/blob/main/CHANGELOG.md).

## Ліцензія { #license }

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
