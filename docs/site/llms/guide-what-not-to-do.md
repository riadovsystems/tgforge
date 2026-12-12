## What not to do

- No methods on received objects: not `message.reply(...)`, `message.answer(...)`, `callback_query.answer()`, but
  `bot.reply_to(message, ...)`, `bot.answer_to(message, ...)`, `bot.answer_callback(callback_query, ...)`.
- No aiogram or pyTelegramBotAPI idioms: no `Dispatcher`, `@dp.message(...)`, `@bot.message_handler(...)`, `F`
  filters (`F.text == "hi"`), filter objects or `types.Message` imports from other libraries. Filters are keyword
  arguments (`text="hi"`); anything else is `func=`.
- No content before the target where the target is positional, and nothing past a method's positional part by
  position: `bot.send_message(text, chat_id=chat_id)` is an error; write `bot.send_message(chat_id, text)`, the rest by
  keyword. Check the signature: `python -m tgforge doc <name>`.
- No camelCase (`bot.sendMessage`, `message.from`): snake_case, `message.from_user`.
- No short names: not `ctx`, `msg`, `cb`, `query` as parameters or variables, but `message`, `callback_query`,
  `inline_query`, `update`, `error`, `context`.
- No `async def` handler on `Bot` and no plain `def` handler on `AsyncBot` (a `TypeError` at decoration).
- No blocking work in an `AsyncBot` handler and no long work in any handler: `bot.run_in_background(...)`.
- No splitting long texts by hand (and no catching `MessageIsTooLong` to retry shorter): `split=True`.
- No hand-written loop sending to many chats (`for chat_id in subscribers: bot.send_message(...)`): it hits flood
  limits and stops at the first blocked user; `bot.broadcast(...)`.
- No token in code, logs, messages or exceptions: read it from the environment (`os.environ["BOT_TOKEN"]`) or a
  secret store; tgforge never logs it.
- No answering a callback query only to stop the spinner, and no catching `MessageNotModified` around `edit_text`: the
  conveniences do both. Parse no `/command` by hand: `commands=`, and `message.start_payload` for deep links.
- No `bot.call("sendMessage", ...)` for a method tgforge has; `bot.call` is for a method newer than the installed
  version. No imports from `tgforge._generated` or other private modules.
- No second polling process for the same token (`TerminatedByOtherGetUpdates`): one process polls, or use a webhook.
