<!-- source: for-ai-agents.md sha256:6556c3171888f1b6745a9e7b63e928faf5fca3e2a13f5b61c68345900f11e3de -->

# Для ИИ-агентов { #for-ai-agents }

У агента, который пишет бота (или у человека, впервые видящего tgforge), всё нужное есть офлайн, для установленной
версии:

- `python -m tgforge agents -o AGENTS.md` записывает в проект бота руководство для агентов, которые пишут ботов
  ([руководство](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` в пакете): модель работы библиотеки,
  полноценный бот, принятые паттерны и то, чего делать не стоит. `python -m tgforge agents` выводит его на экран.
- `python -m tgforge doc <name>` выводит сигнатуру, все параметры, пример и ссылку на документацию Bot API для
  метода (`send_message`, а также `sendMessage`), метода-сокращения, атрибута бота, декоратора, типа, перечисления,
  ошибки или вспомогательной функции; при опечатке предлагает ближайшие имена.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) — указатель документации (llmstxt.org);
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) — руководство, этот README и справочник по всем методам,
  методам-сокращениям, типам, ошибкам и удобствам в одном файле.
- В [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) лежат готовые боты (команды и
  клавиатуры, диалоги с состоянием, `AsyncBot`, роутеры, альбомы и скачивание файлов, вебхуки, рассылки,
  inline-режим); каждый проверяется тестом с `MockBot`, а pyright в режиме strict проверяет их типы в CI.
- Сообщение об ошибке подсказывает, что делать (`ChatNotFound`: «The chat_id is wrong, or the bot is not in that chat;
  …»), а если имя атрибута написано с ошибкой, подсказывается правильное (`bot.sendMessage` → «did you mean
  bot.send_message?»).
