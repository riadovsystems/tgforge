<!-- source: index.md sha256:6c46be7cb02198c24400bd9b2a37164900ad7d72cf95abcf4df68758c1aba6e9 -->

# tgforge { #tgforge }

**Telegram Bot API для Python: весь API, полностью типизированный, с обновлением в тот же день, когда Telegram выпускает новую версию.**

**Документация:** [tgforge.riadov.app](https://tgforge.riadov.app): руководство, отдельная страница для каждой темы,
справочник по всем именам и примеры; руководство и страницы тем есть также на украинском, русском и польском (меню
языков в шапке сайта).

> ⚠️ Библиотека на ранней стадии разработки (альфа): рукописный слой (имена и поведение диспетчера, удобств и
> вспомогательных средств) ещё может меняться между релизами. Версия не признак зрелости: `X.Y` — это версия Telegram
> Bot API (`10.5.0` — это Bot API 10.5, а не десятый релиз), а `Z` считает релизы tgforge для неё. Что уже
> работает: все методы и типы Bot API, сгенерированные из документации, в синхронном `Bot` и асинхронном `AsyncBot`;
> отправка файлов; типизированные ошибки; методы-сокращения вроде `bot.reply_to(message, …)`; диспетчер (обработчики с
> фильтрами, роутеры, middleware, обработка ошибок, long polling и вебхуки); контекст обновления и состояние
> пользователя в памяти, SQLite или Redis; удобства (значения по умолчанию для всего бота, повтор после
> flood-ограничения, безопасное редактирование, автоматический ответ на callback query, разбиение длинных текстов,
> вспомогательные функции для HTML и клавиатур, альбомы, deep links, скачивание файлов из Telegram, фоновая работа,
> рассылки, ограничение частоты); `MockBot` для тестов; помощь для ИИ-агентов (руководство в составе пакета, `llms.txt`,
> офлайн-справочник `doc`, протестированные примеры) и сайт документации,
> а также ежедневное автообновление (новая версия Bot API становится pull request в день выхода).
> Дорожная карта: [docs/dev/ROADMAP.md](https://github.com/riadovsystems/tgforge/blob/main/docs/dev/ROADMAP.md).

## Почему tgforge { #why }

- **Весь Bot API.** Каждый метод и тип сгенерирован из официальной документации, поэтому ничего не упущено и ничего
  не отстаёт.
- **Обновления в день релиза.** Ежедневная задача обнаруживает новый релиз Bot API, перегенерирует код и открывает pull
  request.
- **Знакомые имена.** `sendMessage` → `bot.send_message`, параметры точно как в
  [официальной документации](https://core.telegram.org/bots/api). Удобства построены поверх базового API и
  никогда его не переименовывают.
- **Просто.** Один объект `bot`, синхронный или асинхронный с одними и теми же именами, фильтры как аргументы
  декоратора, никакой магии.
- **Для людей и ИИ-агентов.** Полные аннотации типов, проверенные pyright в режиме strict, `py.typed`, docstrings из
  официальной документации с написанным вручную и проверенным тестами примером для каждого метода,
  [руководство для агентов, которые пишут ботов](https://tgforge.riadov.app/for-ai-agents/), поставляемое в пакете,
  [`llms.txt`](https://tgforge.riadov.app/llms.txt), офлайн-справочник `python -m tgforge doc <name>`,
  [`MockBot`](https://tgforge.riadov.app/testing/) для тестов без сети и
  [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples), которые тестируются в CI.

## Установка { #install }

```bash
pip install tgforge
```

Python 3.11 или новее. Единственные зависимости — `httpx` и `msgspec`; `pip install "tgforge[redis]"` добавляет
`redis` для хранилища состояния пользователей в Redis.

## Полный бот { #a-complete-bot }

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

Запустите его с токеном вашего бота в `BOT_TOKEN` (`$env:BOT_TOKEN = "123456:ABC…"` в PowerShell), затем отправьте
боту `/start` в Telegram; Ctrl+C останавливает его:

```bash
BOT_TOKEN="123456:ABC…" python bot.py
```

## Что внутри { #whats-in-it }

- [Вызов API](https://tgforge.riadov.app/calling-the-api/): каждый метод Bot API в `Bot` и `AsyncBot`, типизированные результаты и
  ошибки, отправка файлов.
- [Обработка обновлений](https://tgforge.riadov.app/handling-updates/): обработчики с фильтрами, роутеры, middleware, ошибки,
  контекст, состояние пользователя, long polling и вебхуки.
- [Удобства](https://tgforge.riadov.app/conveniences/): значения по умолчанию для всего бота, повторы, вспомогательные функции для
  HTML и клавиатур, длинные тексты, альбомы, получение файлов, deep links, рассылки, ограничение частоты — каждое
  можно отключить.
- [Тестирование](https://tgforge.riadov.app/testing/): `MockBot` и `AsyncMockBot`, бот, протестированный без сети.
- [Для ИИ-агентов](https://tgforge.riadov.app/for-ai-agents/), [структура пакета](https://tgforge.riadov.app/package-layout/)
  и [версионирование](https://tgforge.riadov.app/versioning/).

## Ссылки { #links }

- [Сайт документации](https://tgforge.riadov.app/): все страницы выше, также на украинском, русском и польском.
- [Руководство для агентов, которые пишут ботов](https://tgforge.riadov.app/guide/), его также печатает `python -m tgforge agents`.
- [Справочник](https://tgforge.riadov.app/reference/bot-api-methods/) по каждому методу, типу, ошибке и вспомогательной функции,
  также офлайн: `python -m tgforge doc <name>`.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) — документация для языковых моделей: оглавление небольших файлов, по одному на тему.
- [Примеры](https://tgforge.riadov.app/examples/): полные боты, каждый протестирован в CI.
- [Журнал изменений](https://github.com/riadovsystems/tgforge/blob/main/CHANGELOG.md).

## Лицензия { #license }

[MIT](https://github.com/riadovsystems/tgforge/blob/main/LICENSE)
