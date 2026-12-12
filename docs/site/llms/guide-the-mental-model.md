# Writing Telegram bots with tgforge

A guide for AI agents (and people) writing a bot **with** tgforge. It ships inside the package, so it matches the
installed version: `python -m tgforge agents` prints it, `python -m tgforge agents -o AGENTS.md` writes it into a bot
project (as shipped, in UTF-8; a shell's `>` may re-encode it, as Windows PowerShell 5.1 does). Every list below is
generated from the installed code; the code blocks are run by tgforge's own tests.

## The mental model

- **One `bot` object.** `Bot` is sync: handlers are plain `def` and run in worker threads. `AsyncBot` is async: handlers
  are `async def` and every call is awaited. Both have the same names and parameters; pick one per bot.
- **Names are the Bot API's, in snake_case.** `sendMessage` → `bot.send_message`, parameters exactly as in the
  [Bot API docs](https://core.telegram.org/bots/api); only Python clashes are renamed (`from` → `from_user`). The
  target comes first, then the content, both positional; everything else is keyword-only:
  `bot.send_message(42, "Hi", disable_notification=True)`, `bot.ban_chat_member(chat_id, user_id)`. A method that
  takes an `inline_message_id` has the content first: `bot.edit_message_text("New", chat_id, message_id)` or
  `bot.edit_message_text("New", inline_message_id=id)`; an answer is positional too:
  `bot.answer_callback_query(callback_query.id, "Done")`.
- **Received objects are plain typed data.** `Message`, `CallbackQuery` and the rest have fields, no methods. To act
  on one, call the bot: a **shortcut** takes the received object and reads the chat, message or query id from it
  (`bot.reply_to(message, "Hi")`, `bot.answer_callback(callback_query, text="Done")`, `bot.edit_text(message, text=…)`).
- **Handlers are decorators with filters as keyword arguments.** `@bot.on_message(commands="start")`,
  `@bot.on_callback_query(prefix="order:")`. Handlers of a kind are tried in registration order; the first whose
  filters all pass handles the update. A handler takes the payload (`message`, `callback_query`, …) and optionally a
  second positional parameter, `context` (`context.state`, `context.data`, `context.user`, `context.chat`,
  `context.bot`).
- **Conveniences are on by default**, each with an off switch: callback queries answered after the handler, "message
  is not modified" ignored by the edit shortcuts, albums delivered as one update, flood waits retried.
