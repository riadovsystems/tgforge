# Changelog

Every release of tgforge, newest first. The version is `X.Y.Z`: `X.Y` is the Telegram Bot API version the code is
generated from, `Z` counts the tgforge releases for that Bot API version. The Bot API changes are written by the daily
update job; fixes, conveniences and deprecations by hand.

## Unreleased

- Hand-written usage examples in the docstrings (`python -m tgforge doc <name>`, the docs site) of 26 setup and bot
  profile methods: `get_updates`, the webhook methods, `get_me`, `log_out`, `close`, `set_my_settings`, the bot's
  commands, name, descriptions, profile photo, menu button and default administrator rights, and the managed-bot
  methods. The `set_my_profile_photo` example now uploads a new file, as Telegram requires (the generated one passed
  a file_id).
- Hand-written usage examples of 25 sending methods: forwarding and copying one or many messages, the `send_…` media
  and content methods from `send_live_photo` to `send_dice` (`send_paid_media`, `send_widget`, `send_shared_widget`
  included), `send_rich_message`, `send_message_draft`, `send_rich_message_draft`, `send_chat_action`,
  `set_message_reaction` and `get_file`. The rich-message examples now pass content (the generated ones passed an
  empty `InputRichMessage()`, which Telegram rejects), and forwards and copies go from one chat to another.
- Hand-written usage examples of 19 editing and deleting methods: `edit_message_caption`, `edit_message_media`,
  the live-location edits, `edit_message_checklist`, the widget-data edits, `edit_message_reply_markup`, `stop_poll`,
  the `edit_ephemeral_message_…` methods, the suggested-post answers, `delete_messages`, `delete_ephemeral_message`
  and the reaction deletions; `edit_message_text` now says which address it uses and what it returns. The examples
  now pass what makes the call do something (the generated ones removed no reaction without a `user_id`, edited no
  widget data, passed no new ephemeral caption or keyboard, and sent ephemeral edits to a private chat).
- Hand-written usage examples of 18 member and invite-link methods: `unban_chat_member`, `restrict_chat_member`,
  `promote_chat_member`, `set_chat_administrator_custom_title`, `set_chat_member_tag`, the sender-chat bans,
  `set_chat_permissions`, the invite-link and subscription-link methods, the join-request answers,
  `answer_chat_join_request_query` and `send_chat_join_request_web_app`; `ban_chat_member` now says what its
  `until_date` does and which right the bot needs. The examples name the administrator rights their calls need and
  restricts, promotes and tags in a supergroup (the generated ones used a private chat, where the docs name a group,
  a supergroup or a channel); the subscription link is for 30 days, the one period the docs allow (the generated one
  passed 1 second).
- Hand-written usage examples of 19 chat settings and info methods: the chat photo, title, description and sticker
  set, the pins, `leave_chat`, `get_chat`, `get_chat_administrators`, `get_chat_member_count`,
  `get_chat_share_theme_backdrops`, `get_user_personal_chat_messages`, the user's profile photos and audios,
  `set_user_emoji_status` and `get_user_chat_boosts`. The examples name the administrator rights their calls need and
  change and leave a supergroup (the generated ones changed the photo, title, description and sticker set of a
  private chat and left one, where the docs name a group, a supergroup or a channel, and a supergroup for the sticker
  set).
- Hand-written usage examples of 19 forum-topic and query methods: the 13 forum-topic methods, `answer_widget_query`,
  `answer_guest_query`, `answer_inline_query`, `answer_web_app_query`, `save_prepared_inline_message` and
  `save_prepared_keyboard_button`. The examples name the administrator rights their calls need and close, reopen and
  hide topics of a forum supergroup (the generated ones used a private chat, where the docs name a forum supergroup);
  `edit_forum_topic` now passes a new name (the generated one changed nothing) and `save_prepared_keyboard_button` a
  `request_users` button (the generated one saved a text button, where the docs allow only `request_users`,
  `request_chat` or `request_managed_bot`).
- Hand-written usage examples of the 16 sticker methods, from `send_sticker` to `delete_sticker_set`: the examples
  upload sticker files, build `InputSticker` objects and change sets whose names end in `_by_<bot_username>`, as the
  docs require (the generated ones created a set named `example`); `set_sticker_set_thumbnail` now passes a
  thumbnail and `set_sticker_mask_position` a mask position (the generated ones left them out, which, the docs say,
  drops the thumbnail and removes the mask position).
- Hand-written usage examples of the 12 payment, Telegram Stars, Telegram Passport and game methods: a Telegram Stars
  invoice and a subscription invoice link (currency "XTR", exactly one price, no provider token), the answers to
  shipping and pre-checkout queries, the bot's Star balance, its transactions paged by `offset`, refunds and
  subscription edits by `telegram_payment_charge_id`, Passport data errors with base64 hashes (the generated one
  passed `"example"`, which is no base64-encoded hash, as the docs ask for), and a game with its scores, set by chat
  and message or by inline message.
- Hand-written usage examples of the 30 business account, gift, story and verification methods and of the 9 shortcuts
  that had none (`edit_caption`, `edit_media`, `edit_reply_markup`, `answer_shipping`, `answer_pre_checkout`,
  `answer_widget`, `pin`, `unpin`, `react`), each naming the business bot right its call needs. Fixed against the
  docs: `gift_premium_subscription` passes 3 months for 1000 Stars (the generated one passed 1 and 1),
  `post_story` and `repost_story` an `active_period` of 86400 seconds (it passed 1), and the profile photo and
  story examples upload a new file (they passed a file_id, which the docs say can't be reused).
- Every Bot API method and shortcut now has a hand-written usage example in its docstring, run in the tests (the README
  and the guide say so); a method added by a later Bot API version gets one before it ships, not a generated
  placeholder.
- 5 more named errors, each with a hint saying what to do: texts whose field name the Bot API server takes from a
  default argument or passes on to a helper, `CantParseMessageIdsJsonObject`, `ParameterMediaIsRequired`,
  `ParameterChecklistIsRequired`, `ParameterPaidMediaIsRequired`, `ParameterExtendedMediaIsRequired`, a
  `BadRequest` each (they raised `BadRequest` itself). `InvalidUserIdSpecified`, a `BadRequest`, is raised by every
  method that reads a user_id (`ban_chat_member(user_id=0)`, …), not only for a BotCommandScopeChatMember.
- The guide's errors section (`python -m tgforge agents`) says what now holds: every error text found in the Bot API
  server's sources has a named class whose message ends with what to do (any other text raises the class for its
  code); catch the class, never match the text.
- `repost_story` now works with the Bot API server: it sends the story id as `story_id` too, the name the server
  reads (the docs name it `from_story_id`, which the server ignored, so every call failed with
  `InvalidStoryToRepostSpecified`).
- A "Can't parse <X>: …" error inside another one (a bad button of an inline query result, a bad price of a shipping
  option) now raises the outer class, the parameter the bot passed (`CantParseInlineQueryResult`,
  `CantParseShippingOption`), whatever the lengths of the names; `CantParseEntities` and `MessageTextIsEmpty` still
  take their texts inside any of them. The two keyboard button errors are named by where the button is:
  `CantParsePreparedKeyboardButton` (`save_prepared_keyboard_button`) and `CantParseReplyKeyboardButton` (a
  `ReplyKeyboardMarkup`). A text a named error of 10.5.0 caught raises it again wherever it comes, also inside
  "Can't parse entities: …" (a longer pattern by hand wins there again, as in 10.5.0).
- 29 more named errors, each with a hint saying what to do: a list parameter or field the Bot API server got as no
  JSON array (a single object or id where a list goes, a flat list of buttons where rows go) and a number it could
  not read as an integer, e.g. `ExpectedArrayOfReactionType`, `ExpectedArrayOfMessageIdentifiers`,
  `ExpectedArrayOfInlineKeyboardButton`, `CantParseMaxTipAmountAsNumber`, a `BadRequest` each, and
  `ExpectedArrayOfPageBlockTableCell` (a `CantParseInputRichBlock`) and `CantParseSuggestedTipAmountAsNumber` (a
  `CantParseSuggestedTipAmount`). Every error text of the catalogue now has a named class.
- 40 more named errors, each with a hint saying what to do: a file the Bot API server takes only as a new upload or
  did not find in the request, a list over its limit, a field combination or chat type a method does not take, e.g.
  `ThereIsNoPhotoInRequest`, `StoryPhotoMustBeUploadedAsFile`, `TooManyMessageIdentifiersSpecified`,
  `TextIsTooLong`, `TextButtonsAreNotAllowedInInlineKeyboard`, `UserIsNotAdministrator`, a `BadRequest` each,
  `TerminatedByOtherSetWebhook` (a `Conflict`), and the classes nested under the "Can't parse <X>: …" errors, such as
  `TooManyEmojiSpecified` (a `CantParseEmojiList`) and `WrongSourceSpecified` (a `CantParsePassportElementError`).
- 57 more named errors, each with a hint saying what to do: a parameter, or a field of one, the Bot API server found
  missing, empty or of an unknown value, e.g. `UnsupportedParseMode`, `MessageIdentifierIsNotSpecified`,
  `ParameterPricesIsRequired`, `RichMessageMustBeNonEmpty`, `InvalidChatIdSpecified`, a `BadRequest` each, and the
  classes nested under the "Can't parse <X>: …" errors, such as `LabeledPriceLabelMustBeNonEmpty` (a
  `CantParseLabeledPrice`) and `ShippingOptionTitleMustBeNonEmpty` (a `CantParseShippingOption`).
- 41 more named errors, each with a hint saying what to do: a parameter, or an item of one, the Bot API server read
  as JSON of another type (an object, a list, a number or a str), e.g. `ObjectExpectedAsReplyMarkup`,
  `ObjectExpectedAsReplyParameters`, `CustomEmojiIdentifierMustBeOfTypeString`, `MessageIdentifierMustBeNumber`, a
  `BadRequest` each, and the classes nested under the "Can't parse <X>: …" errors, such as
  `InlineKeyboardButtonMustBeObject` (a `CantParseInlineKeyboardButton`), which now take their text also behind an
  inner "Can't parse <Y>: …" text (a bad table cell of a rich message block raises `RichBlockTableCellMustBeObject`).
- 31 more named errors, each with a hint saying what to do: an item of a list or an object the Bot API server could
  not read as its type ("Can't parse <X>: …"), e.g. `CantParseInputMedia`, `CantParseInlineKeyboardButton`,
  `CantParseInputSticker`, `CantParseMessageEntity`, `CantParseBotCommandScope`, a `BadRequest` each, and the classes
  nested under them, such as `StickerNotFound` (a `CantParseSticker`). A bad caption or message text inside such an
  item still raises `CantParseEntities` or `MessageTextIsEmpty`.
- 41 more named errors, each with a hint saying what to do: a parameter the Bot API server could not read as JSON
  (a str passed where tgforge expects one of its types or a list), e.g. `CantParseReplyKeyboardMarkupJsonObject`,
  `CantParseReplyParametersJsonObject`, `CantParseEmojiListJsonArray`, `CantParseStickerJsonObject`,
  `CantParseJsonEncodedInlineQueryResults`, `FailedToParseInputPollMedia`, a `BadRequest` each.
- 36 more named errors, each with a hint saying what to do: the errors of games, rich message blocks, dates in
  formatted text, member tags and a few raw Telegram codes, e.g. `WrongGameShortNameSpecified`, `GameScoreCantBeSet`,
  `InvalidSectionHeadingSizeSpecified`, `InvalidMapPropertiesSpecified`, `InvalidDateSpecified`, `TagInvalid`,
  `FrozenMethodInvalid`, a `BadRequest` each.
- 30 more named errors, each with a hint saying what to do: the errors of the bot's settings, commands and menu
  button, webhooks and polling, e.g. `InvalidLanguageCodeSpecified`, `CommandMustBeNonEmpty`,
  `CantUseSpecifiedScopeInPrivateChats`, `InvalidWebhookUrlSpecified`, `SecretTokenContainsIllegalCharacters`, a
  `BadRequest` each; `TerminatedBySetWebhookRequest`, a `Conflict`; `MethodNotFound`, a `NotFound`.
- 52 more named errors, each with a hint saying what to do: the errors of business connections and business
  messages, gifts and stories, e.g. `BusinessConnectionNotFound`, `ChatMustBePrivateChat`,
  `InvalidGiftIdentifierSpecified`, `WrongUpgradePriceSpecified`, `InvalidStoryActivePeriodSpecified`,
  `StoriesTooMuch`; each is a `BadRequest`.
- 32 more named errors, each with a hint saying what to do: the errors of inline and reply keyboard buttons, their
  URLs and the requests allowed in private chats only, ephemeral replies to callback queries and Mini Apps, e.g.
  `InlineKeyboardExpected`, `ButtonInChannelChat`, `InlineKeyboardButtonWebApp`, `KeyboardButtonTextMustBeNonEmpty`,
  `PhoneNumberCanBeRequestedInPrivateChatsOnly`, `BusinessMessagesCantBeSentAsEphemeralRepliesTo`; each is a
  `BadRequest`.
- 33 more named errors, each with a hint saying what to do: the errors of inline query results and their button,
  inline messages and widgets, e.g. `TooManyInlineQueryResultsSpecified`, `CantUseEmptyStartParameter`,
  `UnallowedDocumentMimeType`, `InvalidInlineMessageIdentifierSpecified`, `InvalidWidgetIdentifierSpecified`,
  `InvalidCacheTimeSpecified`; each is a `BadRequest`.
- 38 more named errors, each with a hint saying what to do: the errors of sticker sets, sticker files and formats
  and sticker emoji, e.g. `InvalidStickerSetNameIsSpecified`, `StickerSetNameIsAlreadyOccupied`, `StickersetInvalid`,
  `StickerFormatMustBeNonEmpty`, `WrongStickerFileSpecified`, `CantSendEmojiStickersInMessages`; each is a
  `BadRequest`.
- 39 more named errors, each with a hint saying what to do: the errors of invoices, prices, tips, shipping options,
  paid media and Telegram Stars, e.g. `TotalPriceMustBePositive`, `SuggestedTipAmountCantBeBiggerThanMaxTipAmount`,
  `ThereMustBeAtLeastOneShippingOption`, `InvalidMediaPriceSpecified`, `InvalidNumberOfPaidMediaSpecified`; each is a
  `BadRequest`.
- 23 more named errors, each with a hint saying what to do: the errors of banning and restricting members, of
  leaving chats, of invite links and of join requests, e.g. `CantBanMembersInPrivateChats`, `CantRestrictSelf`,
  `CantLeavePrivateChats`, `UserPrivacyRestricted`, `InviteLinkMustBeNonEmpty`, `ChatCantHaveJoinRequests`; each is a
  `BadRequest`.
- 40 more named errors, each with a hint saying what to do: the errors of promoting members, of chat owners and
  administrators' custom titles, of what a chat type can't take (polls, checklists, chat actions) and of albums, e.g.
  `CantPromoteSelf`, `CantRemoveChatOwner`, `NeedOwnerRightsInGroupChat`, `CustomTitleInvalid`,
  `NeedAdministratorRightsInChannelChat`, `NonAnonymousPollsCantBeSentToChannelChats`, `GroupSendFailed`; each is a
  `BadRequest`.
- 44 more named errors, each with a hint saying what to do: the errors of chat titles, descriptions and permissions,
  of pinning messages, of forum topics and of the topics of channel direct messages chats, e.g.
  `TitleMustBeNonEmpty`, `ChatNotModified`, `MessageToPinNotFound`, `ServiceMessagesCantBePinned`,
  `TheChatIsNotAForum`, `TopicNotModified`, `InvalidIconColorSpecified`, `ChannelDirectMessagesTopicMustBeSpecified`;
  each is a `BadRequest`.
- 53 more named errors, each with a hint saying what to do: the errors of chat and user identifiers, of chats and
  users the bot can't reach (unknown, private, upgraded or deleted groups, deleted users), of chat members and of
  list limits and offsets, e.g. `ChatIdIsEmpty`, `CantAccessChat`, `ChatIsDeactivated`, `ChannelPrivate`,
  `HaveNoAccessToUser`, `UserIsBot`, `MemberNotFound`, `ParameterOffsetMustBeNonNegative`; each is a `BadRequest`
  but `GroupChatWasDeleted` and `NotEnoughRightsToChangeUserEmojiStatus`, `Forbidden`.
- 43 more named errors, each with a hint saying what to do: the errors of albums, editing media, paid media,
  thumbnails, locations and live locations, venues, contacts, dice and poll media, e.g.
  `TooManyMessagesToSendAsAlbum`, `CantBeMixedWithOtherMediaTypes`, `MessageMediaCantBeEdited`,
  `InvalidLocationSpecified`, `WrongLiveLocationPeriodSpecified`, `ThereIsNoLiveLocationInMessageToEdit`,
  `WrongVenueLocationSpecified`; each is a `BadRequest`.
- 41 more named errors, each with a hint saying what to do: the errors of file_ids and `get_file` (invalid or
  damaged file identifiers, failed downloads, file references), and of chat and profile photos, e.g.
  `WrongRemoteFileIdentifierSpecified`, `InvalidFileId`, `WrongFileIdOrFileIsTemporarilyUnavailable`,
  `CantUseFileOfType`, `CantChangePrivateChatPhoto`, `WrongMainFrameTimestampSpecified`; each is a `BadRequest`.
- 51 more named errors, each with a hint saying what to do: the errors of uploading files (empty files, upload
  failures, the file:// paths of a local Bot API server), of files given by URL, and of photo sizes and extensions,
  e.g. `InvalidFileHttpUrlSpecified`, `FileMustBeNonEmpty`, `FileOfSize`, `SizeOfPhotoIsTooBig`,
  `PhotoHasUnsupportedExtension`, `UserRestrictedReceivingOfVoiceNoteMessages`; each is a `BadRequest`.
- 57 more named errors, each with a hint saying what to do: the errors of polls and quizzes, checklists, reactions,
  message drafts, suggested posts and rich messages, e.g. `PollQuestionLengthMustNotExceed`,
  `CorrectQuizOptionListMustBeIncreasing`, `MessageWithPollToStopNotFound`, `ChecklistMustHaveAtLeast1Task`,
  `InvalidReactionTypeSpecified`, `TopicClosed`, `SuggestedPostsCanBeSentOnlyToChannelDirectMessages`,
  `RichTextUrlMustBeEncodedInUtf8`; each is a `BadRequest`.
- 29 more named errors, each with a hint saying what to do: the errors of copying, forwarding, editing and unpinning
  messages and of finding the message a method names, e.g. `MessageToCopyNotFound`, `MessageToForwardNotFound`,
  `CantCopyMessage`, `TooManyMessagesToForward`, `ThereIsNoCaptionInMessageToEdit`, `MsgIdInvalid`; each is a
  `BadRequest`.
- 59 more named errors, each with a hint saying what to do: the errors of sending and formatting messages (entities
  and their UTF-16 offsets, parse modes, link previews, send options such as message effects and paid messages, reply
  parameters and reply markup), e.g. `EntityBeginningAtUtf16Offset`, `QuoteTextInvalid`, `CantUseMessageEffectsInChat`,
  `ReplyMarkupIsTooLong`; each is a `BadRequest`. The 18 HTML and Markdown parser errors (`UnclosedStartTag`,
  `IsReservedAndMustBeEscapedWithPreceding`, …) are subclasses of `CantParseEntities`, so `except CantParseEntities`
  still catches them.
- **Changed default:** every built-in state storage (`MemoryStorage`, `SqliteStorage`, `RedisStorage`,
  `AsyncRedisStorage`) now expires a key 30 days after its last write (`tgforge.state.DEFAULT_STATE_TTL`); pass
  `ttl=None` to keep state forever, as before. Keys written by an earlier tgforge without an expiry (SQLite rows with
  `expires` NULL, Redis keys without a TTL) keep none until their next write; to clear such keys, delete them, or
  give them an expiry: SQLite `UPDATE tgforge_state SET expires = CAST(strftime('%s', 'now') AS REAL) + 2592000 WHERE
  expires IS NULL` (Unix seconds), Redis `EXPIRE <key> 2592000` for each key under your prefix (`tgforge:` by
  default) whose `TTL` is -1.
- State records have a size limit: `max_record_size=` on every built-in storage (bytes, 1 MiB by default,
  `tgforge.state.DEFAULT_MAX_RECORD_SIZE`; `None` for no limit). A larger record raises the new
  `tgforge.state.StateTooLarge` (a `ValueError`) before anything is written, from `bot.state(...)` or, for
  `ctx.state` / `ctx.data`, in `on_error`; a storage of your own gets the 1 MiB limit unless it has a
  `max_record_size` attribute.
- `Bot(..., state_ttl=, max_state_size=)` and the same on `AsyncBot`: the state's expiry (30 days by default) and
  record size limit (1 MiB) for the whole bot, `None` to turn each off. A value given to a built-in storage (`ttl=`,
  `max_record_size=`) wins over the bot's; bots sharing a storage must give the same values for the options it was
  not given, else a `ValueError` when the second bot is created. The docs say how Redis keys are built
  (`tgforge:<bot id>:<chat id>:<user id>`), to cap Redis memory with the server's `maxmemory` and
  `maxmemory-policy noeviction`, and to cover the prefix in a Redis ACL key pattern (`~tgforge:*`).
- The site is also in Polish, at `/pl/` (the language menu in the header remembers your choice), with a new About page
  (the publisher and the privacy note) and a favicon and logo in the colours of the Ukrainian flag.
- The README is a short front page (install, a complete bot in a dozen lines, what is in the library, the links);
  its reference sections are pages of the site at the same URLs, each saying where `TOKEN` and `CHAT_ID` come from. The
  docs now say that on Windows Ctrl+C during a long-poll request stops the bot when that request returns (up to the
  polling `timeout`, 10 s by default).
- `llms.txt` is a table of contents of small per-topic Markdown files at `/llms/<topic>.md` (a section of the guide, a
  page of the site, or a part of the reference by subject), each at most 48 KB, so a model reads only what it needs;
  `llms-full.txt` is all of them in one file.
- The site has a privacy policy page (`/privacy/`, in every language, linked from the footer): what the server logs,
  why, for how long (30 days), who processes it and your rights under the GDPR.

- **Breaking:** the argument order of every Bot API method and shortcut is now the target, then the content, the rest
  keyword-only (`bot.send_message(chat_id, "Hi")`, `bot.edit_message_text("new", chat_id, message_id)`,
  `bot.answer_callback(callback_query, "Done")`), by parameter names instead of Telegram's required flags; positional
  calls written for 10.5.0 (`bot.send_message("Hi", chat_id=42)`) now bind to other parameters or fail. Calls by
  keyword and `bot.call(...)` are unaffected. The daily update check names a method whose positional order would
  change.

- A misspelt bot attribute (`bot.send_mesage`) shows one "did you mean" suggestion in a printed traceback on Python
  3.12+, not tgforge's and Python's both.

- `bot.health(window=…)` on `Bot` and `AsyncBot`: the health of long polling (`tgforge.health.HealthStatus`:
  `running`, `last_poll_at`, `age`, `healthy`), for a health check or a watchdog.
- `run_polling(health_port=…)`: an optional HTTP health endpoint, `GET /health` answering 200 `ok <age>` or 503
  `stale <age>`; off by default, on `127.0.0.1` unless `health_host` is given (`health_window` sets the window).
- `run_webhook`'s server keeps at most 150 connections per client address (of 200 in all), drops a client that has
  not sent its request line and headers within 5 s, and logs a `WARNING` (at most one a minute) when all its
  connections are taken; an exposed port still belongs behind a reverse proxy.
- `AsyncBot` reads an `InputFile` from a path or a stream in a worker thread (`asyncio.to_thread`), so a large file or a
  slow `read()` no longer blocks the event loop; each file is still read once per request, `bytes` as they are.
- An `ok` answer whose result this release cannot decode (a Bot API addition newer than it) raises
  `tgforge.errors.UndecodableResult` instead of a raw `msgspec.ValidationError`: the call was done and is not repeated,
  `error.raw` holds the result as plain JSON; neither a `TelegramError` nor a `TransportError`.
- With `auto_answer_callbacks=True` a callback query answered by a middleware or a `func=` filter is no longer answered
  a second time after the handler (an extra request and a `WARNING`): it is tracked from the start of its dispatch.
- `split=True` no longer cuts a long word inside an emoji sequence (a ZWJ family, a flag, a skin tone, an emoji with
  U+FE0F, a subdivision flag) or between a letter and its combining accent: the cut moves back to the cluster's start.
- `process_update` and `run_webhook` skip an update Telegram sends again (its 200 lost) with a `DEBUG` record: they
  remember the `update_id` of the last 10 000 updates, so the handler does not run twice and an album part sent again
  does not start a second album. `MockBot` / `AsyncMockBot.feed_update` does the same: an update whose `update_id` was
  fed before is skipped, and the updates `feed_message` / `feed_callback_query` make have ids from 1 000 000 000 up.
- On Windows with Python 3.13 or older, Ctrl+C during `Bot.run_polling`'s pause after a failure (up to 30 s, or a
  `retry_after`) now stops polling within half a second instead of at the end of the pause.
- Two `run_polling` (or `run_polling` and `run_webhook`) started at the same time on one bot, from two threads or two
  tasks, no longer both run: the second gets the `RuntimeError`, also while the first is still starting its health
  server.
- A `run_polling` or `run_webhook` started on another thread just as the previous run on the bot ended can be
  stopped again: the ending run no longer clears the new run's stop, which made `stop_polling()` / `stop_webhook()`
  do nothing (`AsyncBot`, and `run_webhook` on both bots).
- `Bot.run_webhook` raises the error of a port that cannot be bound at once, as `AsyncBot.run_webhook` does, instead
  of first waiting for the handlers in flight, the albums held and the background work of earlier calls.
- Named errors can now come from the catalogue of every error text the Bot API server sends: an error text gets its
  own class (a name made from the text or its MTProto code, `ChatIsNotAForum`, `BoostsRequired`) once it has a
  hand-written hint; the 38 named errors of 10.5.0 keep their names and what they catch. The table of named errors in
  the docs has one row per class, with all the descriptions it matches.
- Error hints corrected after a check against the Bot API server's sources (telegram-bot-api and tdlib at the
  commits pinned for Bot API 10.5): the causes, the methods named and the limits now follow the code; a text the
  server checks first says it comes only from a modified Bot API server, one tdlib checks only for user accounts
  says no Bot API method is known to cause it, and the "must be encoded in UTF-8" hints of fields inside object
  parameters name JSON text written outside tgforge (a str made with json.dumps) as the other cause.

## 10.5.0 — 2026-12-10

The first generated release: the whole Telegram Bot API 10.5 (2026-11-22), generated from the official docs. Alpha
(`Development Status :: 3 - Alpha`): names and behaviour may still change between releases.

- Every Bot API method and type, fully typed (pyright strict, `py.typed`), on a sync `Bot` and an async `AsyncBot`
  with the same names; parameters exactly as in the docs, in snake_case. Docstrings from the docs with an example for
  every method. `tgforge.BOT_API_VERSION` is `"10.5"`.
- File uploads (`InputFile`) and typed errors (`tgforge.errors`, e.g. `BotBlocked`) with hints.
- Shortcuts that take a received object, such as `bot.reply_to(message, ...)`.
- The dispatcher: handlers with filters as decorator arguments, routers, middleware, error handlers, long polling
  (`run_polling`) and webhooks (`run_webhook`).
- The update's context and per-user state (conversations) in memory, SQLite or Redis (`tgforge[redis]`).
- Conveniences: bot-wide defaults, flood retry, safe edits, auto-answered callbacks, long texts split, HTML and
  keyboard helpers (`tgforge.utils`), albums, deep links, downloads, background work, broadcasts, throttling.
- Testing: `MockBot` / `AsyncMockBot` (`tgforge.testing`) record calls and never reach the network.
- For AI agents: a guide shipped in the package (`python -m tgforge agents`), the offline reference
  (`python -m tgforge doc <name>`), `llms.txt` / `llms-full.txt` and tested examples.
- The docs site, https://tgforge.riadov.app, in English, Ukrainian and Russian.

## 0.0.1 — 2026-12-07

The placeholder release reserving the name on PyPI.
