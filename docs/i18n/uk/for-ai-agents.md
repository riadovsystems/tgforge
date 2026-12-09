<!-- source: for-ai-agents.md sha256:6556c3171888f1b6745a9e7b63e928faf5fca3e2a13f5b61c68345900f11e3de -->

# Для ШІ-агентів { #for-ai-agents }

Агент, який пише бота (або людина, що вперше бачить tgforge), має все потрібне офлайн, для встановленої версії:

- `python -m tgforge agents -o AGENTS.md` записує в проєкт бота посібник для агентів, які пишуть ботів
  ([посібник](https://tgforge.riadov.app/guide/), `src/tgforge/AGENTS.md` у пакеті): модель роботи бібліотеки,
  повний бот, прийняті патерни й те, чого робити не слід. `python -m tgforge agents` виводить його на екран.
- `python -m tgforge doc <name>` виводить сигнатуру, кожен параметр, приклад і посилання на документацію Bot API для
  методу (`send_message`, а також `sendMessage`), методу-скорочення, атрибута бота, декоратора, типу, переліку, помилки чи
  помічника; у разі одруку пропонує найближчі імена.
- [`llms.txt`](https://tgforge.riadov.app/llms.txt) — покажчик документації (llmstxt.org);
  [`llms-full.txt`](https://tgforge.riadov.app/llms-full.txt) — посібник, цей README і довідник усіх методів,
  методів-скорочень, типів, помилок і зручностей в одному файлі.
- [`examples/`](https://github.com/riadovsystems/tgforge/tree/main/examples) містить готових ботів (команди й
  клавіатури, діалоги зі станом, `AsyncBot`, маршрутизатори, альбоми й завантаження файлів, вебхуки, розсилки,
  inline-режим); кожного з них проганяє тест із `MockBot`, а pyright у режимі strict перевіряє їхні типи в CI.
- Повідомлення про помилку підказує, що робити (`ChatNotFound`: «The chat_id is wrong, or the bot is not in that chat; …»),
  а якщо ім'я атрибута написано з помилкою, названо правильне (`bot.sendMessage` → «did you mean bot.send_message?»).
