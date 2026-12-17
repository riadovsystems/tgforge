# Decisions

Each decision is written once, with the reason and the rejected alternatives. Changing a decision means a new entry
that says "replaces DEC-NNN"; old entries are not rewritten. Status: `active` · `replaced by DEC-NNN` · `open`.

---

## DEC-001. Generated core, hand-written conveniences — `active`

Every Bot API method and type is generated from a pinned machine-readable spec (`spec/bot_api.json`), which is itself
produced by our own parser of https://core.telegram.org/bots/api. Human-facing quality (shortcuts, enums, constraints,
examples, error names) comes from `spec/overrides.yaml`, also fed to the generator. Hand-written code is limited to the
transport, dispatcher, state and utilities.

**Reason.** Full coverage and same-day updates are the point of the project; hand-written wrappers are exactly why
other libraries lag behind Bot API releases.

**Rejected.** Hand-written API (lags, gaps); third-party spec repositories as a runtime/build dependency (we would
inherit their delays — they may be used only as a cross-check in tests).

**Consequence.** Generated files are committed and must be reproducible: regenerating without a spec change yields no
diff. A test checks that every method and type in the spec exists in the code.

## DEC-002. Package version follows the Bot API version — `active`

From the first generated release the version is `X.Y.Z`: `X.Y` = Telegram Bot API version the code is generated from,
`Z` = tgforge release counter within that Bot API version (fixes, conveniences, docs). Bot API 10.5 → `10.5.0`,
`10.5.1`…; Bot API 10.6 → `10.6.0`. `tgforge.BOT_API_VERSION` exposes `X.Y`. The placeholder release reserving the
name is `0.0.1`.

**Reason.** Users and agents see at a glance which Bot API they get; "upgrade to 10.6" means the same thing in
Telegram's changelog and in `pip`.

**Rejected.** Independent SemVer (needs a lookup table to know the Bot API version); CalVer (same problem).

**Consequence.** There is no major version reserved for tgforge's own breaking changes. Therefore: the generated layer
never breaks on its own (it mirrors Telegram); the convenience layer changes incompatibly only with a
`DeprecationWarning` for at least one previous Bot API minor version, and the change is listed in the changelog. If
Telegram ever removes something, tgforge follows Telegram.

## DEC-003. Runtime and typing choices — `active`

→ "Async first; a `SyncBot` next to `Bot`" is replaced in DEC-031 (sync `Bot`, async `AsyncBot`).

Python `>=3.11` (CI matrix up to the newest release); runtime dependencies: `httpx` (transport) and `msgspec`
(types: `msgspec.Struct(frozen=True, kw_only=True)`); `redis` only as an extra. Async first; a `SyncBot` is generated
next to `Bot`. Build: hatchling; development: uv; releases: PyPI Trusted Publishing from `release.yml`.

**Reason.** `msgspec` decodes updates several times faster than pydantic with one small dependency; users only touch
attributes, so the choice is invisible to them. 3.11 keeps the library usable outside the newest interpreters.

**Rejected.** pydantic v2 (heavier, slower; better known by agents, but agents use the attributes, not the library);
aiohttp (httpx gives one client for sync and async).

→ The redis storage, its client library (redis-py) and the `tgforge[redis]` extra are in DEC-071.

## DEC-004. Public repository language and process — `active`

Code, docstrings, README, docs, issues and commit messages are in English: the library is public and international.
Planning lives in `docs/dev/ROADMAP.md` (stages) and `docs/dev/BACKLOG.md` (next items); decisions — in this file.

→ Translated site text in `docs/i18n/{uk,ru}/` and the language configs' `nav` labels are an exception: DEC-142.

## DEC-005. Recorded docs fixture, stdlib-only fetcher — `active`

`codegen/fetch_docs.py` saves https://core.telegram.org/bots/api to `tests/fixtures/bot_api.html`; the recorded page
is committed, and parser tests read only that file. The fetcher is the single code path allowed to use the network
and runs only by hand (or in the daily update job). It uses `urllib` from the standard library, because `httpx` is a
runtime dependency of the library, not of build tooling, and is not installed yet.

**Reason.** Tests stay offline and deterministic; the fixture is a reviewable snapshot of what the parser was built
against. Refreshing it is an explicit, reviewable diff.

**Rejected.** Fetching in tests (flaky, network in CI); `httpx` in codegen (adds a dependency before stage 3).

## DEC-006. `spec/bot_api.json` format — `active`

The schema is `codegen/spec.py` (`msgspec` structs, `frozen=True, kw_only=True, forbid_unknown_fields=True`);
`encode()` / `decode()` are the only way the file is written and read. Top level:

- `version` — Bot API version string as published (`"9.2"`); `release_date` — ISO date (`"2025-08-15"`).
- `types` — `TypeDef {name, description, fields, members}`. A regular type has `fields` (possibly empty); an abstract
  type (`ChatMember`, `BotCommandScope`, …) has no fields and lists its concrete subtypes in `members`.
- `methods` — `Method {name, description, parameters, returns}`; `parameters` (possibly empty) use the same `Field`
  struct as type fields: `{name, type, required, description}`. Names are exactly as in the docs (`sendMessage`,
  `from`); renaming for Python is the generator's job.
- Type expressions are structured, never strings: objects tagged by `kind` — `primitive` (`name` is one of `Integer`,
  `Float`, `String`, `Boolean`, `True`), `type` (`name` of a documented type), `array` (`item`), `one_of` (`options`,
  flat, docs order). `InputFile` is a `type` reference, not a primitive: it is a documented type, and the generator
  maps it to the upload class.
- Lists keep the order of the official docs; formatting is `msgspec.json.format(indent=2)` plus a trailing newline,
  so the same spec always yields the same bytes.

**Reason.** A structured, validated schema lets the generator consume the spec without re-parsing docs text, and
`forbid_unknown_fields` catches parser/generator drift immediately. `True` stays distinct from `Boolean` because
methods returning `True` map to `Literal[True]`. One `Field` struct for fields and parameters keeps the generator's
type mapping and docstring code shared.

**Rejected.** Type expressions as raw strings (`"Array of PhotoSize"`) — every consumer would re-parse them; reusing a
third-party spec format (DEC-001); a separate `Parameter` struct — identical shape, no benefit.

**Consequence.** Until `msgspec` becomes a runtime dependency (DEC-003, needed from stage 2), it is in the `dev` group
for codegen; `codegen/` is importable in tests via `pythonpath = ["."]`. Later additions (e.g. discriminator values
for unions, constraints) must be new fields with defaults so older files still decode; a removal or rename is a new
DEC entry. Added so far: `Field.values` and `TypeDef.discriminator` (DEC-013).

→ Added: `Method.section` and `TypeDef.section`, the `###` section of the docs (DEC-177).

## DEC-007. Type-expression grammar — `active`

`codegen/type_expr.py` (`parse_type`) turns the docs "Type" column into DEC-006 type refs. Forms (all those in the
recorded docs): scalar (`Integer`, `Float`, `String`, `Boolean`, `True`; legacy `Float number` = `Float`), type name
(`[A-Z][A-Za-z0-9]*`), `Array of <expr>`, alternatives `A or B or C`, and the list form `A, B and C`. Any alternative
list is one flat `OneOf`. `Array of` binds the whole remainder: `Array of A, B and C` is `ArrayOf(OneOf(A, B, C))`
(the docs use this for `sendMediaGroup.media`), and `Integer or Array of String` is `OneOf(Integer, ArrayOf(String))`.

**Reason.** A single right-recursive rule matches how the docs read and needs no parentheses. Anything else — empty
text, lowercase words, `or`/`and` misplaced, stray punctuation — raises `TypeParseError` naming the expression, so a
docs change that adds a new form fails loudly instead of being guessed.

**Rejected.** Fuzzy matching or defaulting unknown words to a type name; a regex-per-form table (does not compose).

## DEC-008. Docs page parsing: stdlib `html.parser`, section walker, naming convention — `active`

`codegen/html_tree.py` builds a small element tree with the standard library `html.parser` (void elements never take
children; an end tag closes the nearest matching open element, stray end tags are ignored). `codegen/parser.py` cuts
`<div id="dev_page_content">` into `h3` chapters and `h4` sections (an `<hr>` ends a section: the page closes with a
sign-off paragraph), then classifies each `h4` by its title: `Message` (one capitalized word) is a type, `sendMessage`
(one lower-camel word) is a method, anything with spaces (`Formatting options`, dates) is prose. Types and methods
are found this way in every chapter, not only under "Available types" (`Update` lives in "Getting updates").

- Version and release date come from the newest "Recent changes" entry: its `h4` date and the `Bot API X.Y` line.
- A type with a `Field / Type / Description` table has fields; a field is optional when its description starts with
  `Optional.`, and that prefix is removed (the flag carries it).
- A type without a table whose list items are each exactly one link to a capitalized name is abstract; the list
  becomes `members` and is left out of the description. Other lists stay in the description.
- Alternatives stated only in prose are not members: `RichText` "can be either a String …, an Array of RichText, or
  any of the following types" gets only the listed types; the rest is for `overrides.yaml` / the generator.
- Anything else unexpected (a second table, a different header, a bad type expression, a row with the wrong cell
  count, duplicate types, a member that is not documented) raises `DocsParseError` naming the section.

**Reason.** The page is regular, server-rendered HTML; a few dozen lines of tree building avoid a new dependency, and
the parser stays runnable anywhere `codegen` runs (daily update job included). Classifying by heading name matches
how the docs themselves distinguish types from methods, so the method parser (next stage 1 item) plugs into the same
walker.

**Rejected.** `beautifulsoup4` / `lxml` as a dev dependency (convenient selectors, but more to install and pin for a
page we only walk linearly); regexes over raw HTML (break on nested markup in descriptions); the `/bots/api.md`
Markdown variant (not the page DEC-005 pinned as the fixture).

## DEC-009. Descriptions are plain text — `active`

Type, field (and later method and parameter) descriptions in `bot_api.json` are plain text: tags dropped, link and
emphasis text kept, HTML entities decoded, emoji images replaced by the emoji, other images dropped. Whitespace runs
collapse to one space; `<br>` and block boundaries become a line break, list items start with `- `, and blocks of a
section are separated by a blank line. Every line is stripped and empty lines are removed within a block.

**Reason.** Docstrings, `llms.txt` and the CLI `doc` command all want readable text; plain text is stable across
cosmetic markup changes on the page, so the daily diff shows only real changes. Links to other types are recoverable
by name (the generator can link known type and method names), and every type and method has a docs anchor derived
from its name.

**Rejected.** Raw HTML (every consumer would have to convert it); light Markdown markup (backticks, `*em*`, link
targets) — more surface to keep deterministic, little gain for docstrings now; it can be added later as a new field.

## DEC-010. Methods: parameter table and return type from the description — `active`

`codegen/parser.py` parses every `h4` classified as a method (DEC-008). A method has at most one table, with the
header `Parameter / Type / Required / Description`; `Required` is `Yes` or `Optional` (anything else raises), and the
parameter description is kept as is. A method without a table (`getMe`, `logOut`) has no parameters. The description
is every block except the table, as plain text (DEC-009).

The return type is extracted from the description prose (`parse_returns`): the text is split into sentences at
`.`/`!`/`?` followed by whitespace, and **exactly one** sentence must fully match one of a closed list of phrasings
(all forms in the recorded docs), where `T` is `(Array of )*Name` handed to `parse_type`:

- `Returns [a|an] T [object(s)] [on success].` — `Returns True on success.`, `Returns an Array of Update objects.`
- `Returns the [adjective] T [of the sent message] on success.` — `Returns the uploaded File on success.`
- `Returns (the|information about the) <words> (as|in the form of) [a|an] T [object(s)] [on success].` —
  `Returns the new invite link as String on success.`, `… in the form of a BotFullInfo object.`
- `On success, [a|an|the [adjective]] T [object(s)] [of the sent messages|that were sent] is returned.`
- `On success, returns [a|an] T [object(s)].`
- `On success, if the [edited] message is not an inline message, the [edited] T is returned; otherwise, U is
  returned.` → `OneOf(T, U)` (`editMessageText`, `setGameScore`).

No matching sentence, or more than one, raises `DocsParseError` naming the method and listing its sentences that
mention "return". Matching whole sentences makes prose like "Returns the gifts owned by a chat.", "will return error
429" or "Returns an error if …" harmless. As a second guard, `parse_docs` checks every type named in a return type is
a documented type.

**Reason.** Return types exist only in prose; a closed list of anchored phrasings is exact for today's docs, and a
new phrasing fails loudly in the daily update job instead of producing a wrong signature.

**Rejected.** Taking the first capitalized word after "return(s)" (misreads "Returns the amount of Telegram Stars …"
and drops `Array of` / the `Message or True` alternative); a fallback type such as `Any` for unknown phrasing; a
hand-written name → return-type table (goes stale silently; it remains possible as an `overrides.yaml` escape hatch).

## DEC-011. Spec writer: bytes in, bytes out — `active`

`python -m codegen.parser --html <file> --out <file>` reads the page as bytes, decodes it as UTF-8, parses it and
writes `spec.encode(...)` bytes with `Path.write_bytes`. No text-mode I/O on either side, so Windows never rewrites
line endings: the committed `spec/bot_api.json` is LF with one trailing newline. Parse errors print to stderr and
exit 1 without touching the output. `spec/` is part of the sdist so the staleness test runs from it.

**Reason.** A test compares fresh output to the committed file byte for byte; a stale spec (parser or fixture changed,
file not regenerated) fails CI.

**Rejected.** Writing with `write_text` (platform newline translation); sorting keys (lists already follow the docs
order, DEC-006).

## DEC-012. Cross-check against a third-party spec: PaulSonOfLars/telegram-bot-api-spec — `active`

`tests/test_cross_check.py` compares `spec/bot_api.json` with `tests/fixtures/telegram-bot-api-spec/api.json`, an
unmodified copy of `api.json` from https://github.com/PaulSonOfLars/telegram-bot-api-spec at commit
`dec1bc21faace4d2b34469f0a1d72fe730c8bb8a` (Bot API 10.5, November 22, 2026 — the same version as our docs
fixture). That repository is MIT-licensed (Copyright (c) 2020 Paul Larsen); its `LICENSE` is committed next to the
fixture with a README recording the source, commit and SHA-256. The file is test data only (DEC-001): it was
downloaded once by hand, nothing in `codegen/` or the library reads it, and tests never touch the network.

Compared: version and release date, the sets of type and method names, field/parameter names in order, required
flags, types (our refs flattened to the reference's `"Array of X"` alternative lists), union members and
`subtype_of`, and method return types. Descriptions are not compared (the reference keeps the `Optional.` prefix and
its own text cleanup). Intentional differences are listed in the test; nothing else is ignored:

- the reference spells the docs type `True` as `Boolean`; we keep `True` (DEC-006), so ours is compared as `Boolean`,
  and a guard test fails if the reference ever starts using `True`;
- `RichText`: the reference lists the prose alternatives `String` and `Array of RichText` as subtypes; we keep only
  the documented member types (DEC-008).

**Reason.** An independent scraper of the same page catches parser mistakes (missed fields, wrong optional flags,
misread type expressions or return phrasings) that tests written against our own reading of the page cannot. At
10.5 the two specs agree on everything except the two differences above; no parser bug was found.

**Rejected.** Using the reference at build time or as a source of truth (DEC-001); a reference without a
redistribution-friendly license or for a different Bot API version (differences would be noise); fetching it in
tests (network).

→ On a new Bot API version the daily auto-update PR may land with this cross-check red; the reference is refreshed on
the PR branch before the merge: DEC-143.

**Consequence.** When the docs fixture moves to a new Bot API version, the reference fixture is refreshed to the
commit for that version in the same change; a new difference is either a parser fix or a new, explained entry in the
test.

## DEC-013. Spec: union discriminators and closed value lists — `active`

Two fields with defaults extend the DEC-006 format, so older files still decode:

- `Field.values` (default `[]`) — the closed list of values a `String` field or parameter takes, in docs order, as
  stated in its description: `Chat.type` → `["private", "group", "supergroup", "channel"]`. Only `String` fields
  get values; integer lists (`createForumTopic.icon_color`) are left to `overrides.yaml`.
- `TypeDef.discriminator` (default `null`) — for an abstract type, the name of the field that tells its members
  apart (`ChatMember` → `status`). Each member's tag is the single entry of that field's `values`
  (`ChatMemberOwner.status` → `["creator"]`); the tag is not repeated on the member.

**Tags.** A field is a tag when its whole description is `<what>, always “x”` or `<what>, must be x` (`x` is
`[a-z][a-z0-9_]*`, `<what>` has no commas or quotes). A union is tagged when its members share exactly one tag field;
then every member must have it, otherwise `DocsParseError` names the member and how its field reads (a new phrasing
fails the daily update instead of producing an untagged union). A union where no member has a tag field is
untagged (`MaybeInaccessibleMessage`, `InputMessageContent`, discriminator `null`), unless a member has a field named
`type`, `status` or `source`, which then raises as an unknown tag phrasing. A type that is a member of several
tagged unions must have the same discriminator in all of them (one `msgspec` tag per class). A tag-form description
outside a union (`InputMediaVoiceNote.type`, "must be voice_note") still yields its one value.

**Value lists.** Otherwise the description is split into sentences (as in DEC-010) and one sentence must fully match
a closed list of phrasings, where a list is quoted values (`“x”` or `"x"`), each optionally followed by an
explanation in parentheses or `for …` / `if …` / `to …`, joined by `,`, `or`, `and`:

- `[<what>, |<what>; ][Currently, ][it ](can|must) be [either |one of ]LIST` — `Type of the chat, can be either …`,
  `Currently, it can be one of …`, `Must be one of “danger” (red), …`, `Must be either “approve” to allow …`;
- `[<what>, |<what>; ][Currently, ](one of|either) LIST` — `One of “forehead”, …`, `…, currently one of …`;
- `<what>, pass LIST` — `createNewStickerSet.sticker_type`;
- `<what without commas>, LIST[, defaults to “x”]` — `MIME type of the content of the video URL, “text/html” or
  “video/mp4”`, `Poll type, “quiz” or “regular”, defaults to “regular”`;
- `[<what>, ][Currently, ]always “x”` — `RefundedPayment.currency` → `["XTR"]`.

A list needs at least two values (only `always` gives one), so `Pass “XTR” for payments in Telegram Stars.` is not a
list. Sentences with `for example` / `e.g.` never count. Two matching sentences in one description raise. A string
whose description matches nothing simply has no values: free prose mentions quoted words too often for a miss to be
an error. At 10.5 this finds 27 tagged unions and 2 untagged ones, and 51 value lists on non-tag fields and
parameters.

**Reason.** The generator needs tags for `msgspec` tagged unions and value lists for `Literal[...]` aliases (ROADMAP,
"API rules" 2 and 4); both exist only in prose. Anchored phrasings, like DEC-010, are exact for today's docs and a
changed tag phrasing fails loudly. Keeping the tag inside `Field.values` avoids a second place for the same fact.

**Rejected.** Collecting every quoted word of a description (catches examples and "available only for …" prose); a
hand-written enum table (goes stale silently; `overrides.yaml` stays the escape hatch); a separate per-member
`tag {field, value}` struct (duplicates `values`).

**Consequence.** The spec records what the docs state; it does not decide strictness. Many lists are "currently"
lists on received objects (`MessageEntity.type`, `ReactionTypeEmoji.emoji`) and will grow, and tags are not unique
in every union (`InlineQueryResultAudio` and `InlineQueryResultCachedAudio` are both `audio`; the docs tell them
apart by other fields). How the generated types decode unknown values and such unions is decided in the `types.py`
item of stage 2.

## DEC-014. Generator: layout, output format, rename and annotation rules — `active`

→ Shortcuts are bot methods (DEC-034); whether they get their own `shortcuts.py` is settled by the stage 4 items.

→ They do not: shortcuts are rendered into `Methods` / `AsyncMethods` of `methods.py`, no `shortcuts.py` (DEC-036).

`python -m codegen.generator --spec spec/bot_api.json --out src/tgforge/_generated` decodes the spec (DEC-006),
renders every file in memory (`render(spec)` → relative path → bytes) and writes them with `Path.write_bytes`: UTF-8,
LF, one trailing newline, no text-mode I/O (as DEC-011). A bad spec prints to stderr and exits 1 without writing.
`msgspec` moves from the `dev` group to the runtime dependencies (DEC-003): the generated types are `msgspec`
structs.

**Layout.** `_generated/` is a flat package of the modules listed in the ROADMAP (`enums.py`, `types.py`,
`methods.py`, `updates.py`, `errors.py`, later `shortcuts.py`) plus `__init__.py` with `BOT_API_VERSION`; each module
is added to `render` by its own backlog item. Every file starts with the line `# Generated by codegen.generator from
spec/bot_api.json. Do not edit by hand.` (no version, so a Bot API bump does not touch unchanged modules). The writer
deletes a `.py` file in the output directory only if it starts with that line and is no longer rendered, so renamed
modules do not linger and a wrong `--out` loses nothing hand-written.

**Style.** Output must pass `ruff format --check` and `ruff check` with the project config as written, without
running ruff in the generator: string literals use double quotes unless that needs more escapes (ruff's rule);
docstrings are wrapped at spaces to the 120 line length (URLs and long words are never broken), keep DEC-009 line
breaks and blank lines, give `- ` list items a hanging indent, and escape backslashes and `"""`.

**Names.** Methods, fields and parameters are the docs name in snake_case (`sendMessage` → `send_message`; digits
stay with the preceding word, `Mpeg4Gif` → `mpeg4_gif`; an acronym run is one word). A name that is a hard Python
keyword is renamed: `from` → `from_user` (a fixed table, `RENAMES`, for names whose meaning is known), any other →
trailing `_` (PEP 8). Soft keywords (`type`) and builtins (`id`, `hash`, `format`) stay as they are: they are valid
attribute and parameter names and match the docs. The wire name is always kept next to a renamed one
(`msgspec.field(name="from")`, the request params dict). Two fields of one type or method mapping to the same Python
name fail generation. Type names stay as in the docs (`Message`).

**Annotations.** `Integer` → `int`, `Float` → `float`, `String` → `str`, `Boolean` → `bool`, `True` →
`Literal[True]`; a documented type → its class name (optionally module-qualified, `types.Message`); `Array of X` →
`list[X]`; `A or B` → `A | B` (duplicates dropped). `InputFile` → `InputFile`, the hand-written upload class (stage 3;
a placeholder comes with `types.py`): the spec type has no fields, so it is never generated as a struct.

**Docs links.** Every type and method links to `https://core.telegram.org/bots/api#<name in lower case>`, the
anchor the docs page uses; a test checks every anchor exists in the recorded page.

**Reason.** Names follow the docs (ROADMAP "API rules" 1); renaming only real keywords keeps the surface predictable,
and `from_user` is the name every Python Telegram library already uses. Writing bytes and matching ruff's style
directly keeps regeneration byte-identical on every platform and makes the "no diff after regenerating" check
(DEC-001) independent of having ruff at generation time.

**Rejected.** Running `ruff format` on the output from the generator (couples output bytes to a tool version and
needs ruff at generation time); trailing `_` for `from` (`from_` is awkward and unlike other libraries); renaming
builtin-shadowing names such as `id` (they are fine as attributes and the docs use them); `Sequence[X]` / `tuple`
for arrays (`list` is what `msgspec` decodes; parameter containers may be widened later by a new entry).

## DEC-015. `enums.py`: one `Literal` alias per field, shared by value set; lenient on received fields — `active`

**Which fields.** Every type field and method parameter with `values` (DEC-013) gets an alias, except union tag
fields (the `discriminator` field on a member of a tagged union): those become `msgspec` tags in `types.py`, not
attributes. A one-value field outside a union (`InputMediaVoiceNote.type`, `RefundedPayment.currency`) does get an
alias. At 10.5: 51 aliases, 34 distinct `Literal`s.

**Names.** `<Owner><Field>`: the type name, or the method name with its first letter capitalized, followed by the
field's snake_case parts capitalized — `Chat.type` → `ChatType`, `sendPoll.type` → `SendPollType`,
`setMySettings.callback_query_mode` → `SetMySettingsCallbackQueryMode`. Two aliases with the same name, or an alias
named like a spec type (or `Literal` / `TypeAlias`), fail generation. Order: type fields in docs order, then method
parameters in docs order; `__all__` is sorted.

**Sharing.** Fields whose *sets* of values are equal share one `Literal`: the first in the order above defines it
(`ChatType: TypeAlias = Literal[...]`, values in that field's docs order); every later one is still its own name,
bound to the first (`ChatFullInfoType: TypeAlias = ChatType`). Sets that only overlap (`ChatType` vs
`InlineQueryChatType`, which adds `"sender"`) are not merged.

**Use in generated code (binding for the `types.py` and `methods.py` items).**

- Type fields are annotated `Alias | str` (optional ones `Alias | str | None = None`), for every type, received or
  sent. `msgspec` accepts that union and decodes any string, so a value Telegram adds tomorrow (`MessageEntity.type`,
  `ReactionTypeEmoji.emoji`, any "currently" list) never fails decoding an update; editors still show and complete
  the documented values.
- Method parameters are annotated with the alias alone: a type checker catches typos in values the bot sends, and
  nothing is validated at runtime (Telegram answers an unknown value with an error, and a new value arrives with
  the same-day regenerated release). Passing a received value back (`send_poll(type=poll.type)`) needs a narrowing
  check or `cast` — accepted cost.
- Tags stay strict by construction: they are `msgspec` tags, and how an unknown tag or a non-unique tag is decoded is
  the `types.py` item's decision (DEC-013, "Consequence").

**Reason.** A name derived from `Owner.field` is predictable without a lookup (users and agents can write
`MessageEntityType` from the docs alone), and it never disappears when values change: if two lists become equal or
stop being equal, only what an alias is bound to changes, not which names exist. Sharing keeps one definition per
value list for readers and type checkers. Leniency belongs where data comes in (decoding), strictness where data
goes out (parameters).

**Rejected.** One alias per distinct value set named after its first owner only (`PollType` used for
`sendPoll.type`): a new earlier field or a changed list would rename or remove public names. Semantic names chosen
by hand (`ParseMode`, `ChatKind`) — they belong to `overrides.yaml` as additions, not as the generated base. Strict
`Literal` on received fields (a new value breaks decoding of the whole update); plain `str` on received fields (loses
the documented values); deciding strictness per type by reachability from `Update` or method parameters (types
change direction as the API grows, which would flip public annotations; many are both). `enum.StrEnum` (values must
be compared as strings on the wire anyway, and `Literal` costs nothing at runtime).

## DEC-016. `types.py`: structs, tags as class variables, union strategies, `InputFile` placeholder — `active`

→ What an unknown tag does to a `getUpdates` batch is replaced in DEC-029.

**Structs.** Every spec type with fields (or none) is `class X(_Struct, frozen=True, kw_only=True)`; the private base
`_Struct` adds `omit_defaults=True`, so optional fields (`X | None = None`) are left out when encoding and an encoded
object is exactly what Telegram sends or expects (no `null`s). Fields keep docs order; renamed fields keep the wire
name (`from_user: User | None = msgspec.field(default=None, name="from")`). Enum fields are `Alias | str`
(DEC-015). Each class has a docstring (description + docs link) and each field an attribute docstring (description,
prefixed with `Optional.` for optional fields). Unknown fields in received JSON are ignored (msgspec default), so a
field Telegram adds tomorrow never breaks decoding. `kw_only` is repeated on every class: msgspec applies it only to
the fields of the class that sets it.

**Tags.** A union member gets `tag_field` / `tag` (DEC-013) and its tag field becomes a class variable,
`status: ClassVar[Literal["creator"]] = "creator"`: readable as `member.status` (type checkers narrow on it), always
encoded by msgspec, never a constructor argument. A union with unique tags is a plain alias of its members
(`ChatMember: TypeAlias = ChatMemberOwner | …`), which msgspec decodes as a tagged union. An **unknown tag is a
`msgspec.ValidationError`** (strict, as DEC-015 states for tags): a new member kind arrives with the same-day
regenerated release, and stage 5 decides how the dispatcher reports an update it cannot decode.

**Unions that are not plain tagged unions** — the closed table `UNION_STRATEGIES` in `codegen/generator.py`:

| Union | Strategy | Why |
| --- | --- | --- |
| `MaybeInaccessibleMessage` | `inaccessible_date` | untagged; the docs say `InaccessibleMessage.date` is always 0 |
| `RichText` | `prose_alternatives` | tagged members plus "a String" and "an Array of RichText" stated in prose (DEC-008) |
| `InlineQueryResult` | `outgoing` | tags repeat (`InlineQueryResultAudio` and `…CachedAudio` are both `audio`, 7 pairs) |
| `InputMessageContent` | `outgoing` | untagged |

- `inaccessible_date` and `prose_alternatives` are **hook-decoded**: under `TYPE_CHECKING` the name is the real
  alias (`Message | InaccessibleMessage`; `str | list["RichText"] | RichTextBold | …`), at runtime it is a class whose
  metaclass makes `isinstance` check the members. msgspec sees that class as a custom type and calls the generated
  `dec_hook`: `date == 0` → `InaccessibleMessage`, otherwise `Message`; `RichText` → `msgspec.convert` to
  `str | list[RichText] | <tagged members>`. Every decoder of Bot API types takes `dec_hook=types.dec_hook` (stage 3
  transport does this once). The generator checks the docs still say "Always 0" / "a String … an Array of RichText".
- `outgoing` unions are plain aliases of their members; each member still encodes its own tag (`"type": "audio"`).
  msgspec cannot build a decoder for them, which is fine because Telegram never sends them: the generator computes
  the **received types** (reachable from `Update` and from every method's return type through fields and members)
  and fails if an `outgoing` union is among them.
- Any other union without a discriminator or with repeated tags fails generation, as does a field of a received type
  typed `A or B` with several structs that are not tagged by one field (an inline union msgspec could not decode).
  Outgoing types may have such fields (`InputRichMessageMedia.media`).

Decoding is guaranteed for received types (a test builds a decoder for each of them); outgoing-only types are
guaranteed to encode. Recorded update samples (hand-written, realistic payloads) live in `tests/fixtures/updates/`
and must decode, re-encode to the same JSON and decode again to an equal object.

**`InputFile` placeholder.** `src/tgforge/input_file.py` (hand-written, outside `_generated/`) defines an empty
`InputFile` class; generated modules import it from `tgforge.input_file` when an annotation needs it (at 10.5 only
method parameters do, so `types.py` does not import it yet). Stage 3 fills it in (path / bytes / stream, multipart,
`attach://`) at the same import path. A one-module home keeps generated code from depending on `bot.py`.

**Formatting.** Generated output stays ruff-clean without a per-file config: long class headers, field annotations
and union aliases are wrapped the way `ruff format` does, and docstrings wrap by display width (`display_width`
counts emoji and wide characters as 2, zero-width joiners and variation selectors as 0, never less than ruff's
`E501` does), because some descriptions list emoji.

**Reason.** Tagged unions are what msgspec decodes fastest and what type checkers narrow best; class-variable tags keep
the docs' `status` / `type` attributes without making users pass them. Hook decoding touches only two unions, keeps
their public names usable in annotations and `isinstance`, and needs no extra dependency on Python 3.11.

**Rejected.** Tags as regular fields with a default (would be constructor arguments and could be set wrong); a
fallback "unknown member" struct per union (new public names for a case the same-day release covers);
`typing_extensions.TypeAliasType` for recursive `RichText` (a new runtime dependency for one alias); guessing
`InputMessageContent` / `InlineQueryResult` members by field shape (heuristics for data Telegram never sends);
`InputFile` inside `_generated/` (generated-only) or in `bot.py` (circular imports once methods use it).

## DEC-017. `methods.py`: one mixin, wire-named params, abstract `_call`, `Sequence` for array parameters — `active`

**Shape.** `methods.py` defines one class, `Methods`, with one `async def` per spec method in docs order, named
`python_name(method)` (DEC-014). Required parameters come first in docs order (positional or keyword), then `*` and
the optional ones in docs order, each `X | None = None` (ROADMAP "API rules" 2). The return annotation is
`annotation(returns)` (`Message | Literal[True]` for `editMessageText`). The docstring is the description, a
`Parameters:` list in signature order (optional ones prefixed `Optional.`, as type fields in DEC-016) and the docs
link. Types, enum aliases and `InputFile` are imported by name, so hovers read `-> Message`, not `types.Message`.

**Body.** Every method builds `params = {"wire_name": python_name, …}` in docs order and returns
`await self._call("sendMessage", _drop_none(params), Message)`; methods without parameters pass `{}`. `_drop_none` is
a module-level helper (only `None` is dropped; `False`, `0` and `""` are sent). `return_type` is the same expression
as the return annotation, evaluated at runtime, so the transport can build (and cache) a `msgspec` decoder with
`dec_hook=types.dec_hook` from it. `_call(method, params, return_type)` is defined on the mixin and raises
`NotImplementedError` (no `ABCMeta`, so `Bot` keeps a free choice of metaclass); stage 3 implements it, and `MockBot`
can override it to record calls. A parameter named `self` or `params` (`METHOD_LOCALS`) fails generation; so does a
spec type named like an imported helper (`Any`, `Literal`, `Sequence`, `Methods`).

**Array parameters: `Sequence[X]`, except arrays of strings (settles the open point of DEC-014).** Method
parameters are input only, so they take the widest type the request can carry: `Sequence` is covariant, so
`results: list[InlineQueryResultArticle]` passes as `Sequence[InlineQueryResult]` and
`media: list[InputMediaPhoto]` as the media-group union, which `list[...]` (invariant) rejects under pyright strict
(the ROADMAP's typing bar for users and agents); tuples are accepted too. `Array of String` stays `list[str]`
(`list[Alias]` with values): a `str` is itself a `Sequence[str]`, so `allowed_updates="message"` would type-check and
fail at Telegram. Nested arrays apply the rule at each level (`Sequence[Sequence[X]]`). The value is passed through
as given; `msgspec` encodes lists and tuples (other sequence types are the transport's concern). Type fields keep
`list[X]` (DEC-014): they are what `msgspec` decodes.

**Sync.** The renderer takes `sync=`: the sync mixin (next item) differs only in `def` instead of `async def` and
`return self._call(...)` instead of `return await self._call(...)`; imports, signatures, docstrings and bodies come
from the same functions.

**Formatting.** Signatures are laid out as `ruff format` does: one line; else all parameters on one indented line;
else one per line with a trailing comma. The params dict is one line or one entry per line. Any other line over 120
characters fails generation rather than being emitted unformatted.

**Reason.** Wire names in a dict keep keyword renames (`from` → `from_user`) explicit and need no runtime
introspection; dropping `None` makes "not passed" and "left at default" the same request, which is what Telegram
expects. Passing the return type from the generated code keeps the transport generic.

**Rejected.** `**kwargs`-based bodies or `locals()` (hide the wire mapping, slower); module-qualified annotations
(`types.Message`, noisier hovers and docs); `abc.ABC` for the mixin (forces a metaclass on `Bot`); `Sequence[str]`
for string arrays (accepts a bare string); `list[X]` everywhere (invariance rejects correctly typed lists of union
members); `Iterable[X]` (generators are consumed once and are not encodable by `msgspec`).

→ `send_message` and the captioned `send<Media>` methods gain a non-Bot-API keyword `split` (DEC-088).

## DEC-018. Sync methods: `SyncMethods` in the same `methods.py` — `active`

→ The mixin names and their order in `methods.py` are replaced in DEC-031 (`Methods` sync, `AsyncMethods` async).

**Shape.** `methods.py` defines a second class, `SyncMethods`, after `Methods`, rendered by the same function with
`sync=True` (DEC-017): plain `def` methods and a plain `_call` that raises `NotImplementedError`. Names, order,
parameters, annotations, docstrings and request building are identical; only `async` / `await` differ. Signatures are
laid out per mixin, so a line that fits without `async ` may be one line in `SyncMethods` and wrapped in `Methods`.
`__all__` is `["Methods", "SyncMethods"]`; a spec type named `SyncMethods` fails generation like `Methods`. `SyncBot`
(stage 3) subclasses `SyncMethods` and implements a sync `_call`; `MockBot` can do the same for sync tests.

**Reason.** The ROADMAP layout lists one `methods.py`, and both mixins need exactly the same imports and the same
`_drop_none` helper; one module keeps them in one place and needs no new layout entry. The name follows the
`Bot` / `SyncBot` pair of DEC-003. Tests compare the two classes through `inspect` (names, signatures, type hints,
docstrings), not as text, because the wrapping may differ.

**Rejected.** A separate `sync_methods.py` (a second copy of the import block and helper, and a module not in the
ROADMAP layout); deriving the sync class at runtime by wrapping the async methods (loses static signatures for type
checkers and editors, needs an event loop per call); `MethodsSync` (reads worse next to `SyncBot`).

→ The two mixins' docstrings differ in the example's `await` (DEC-128).

## DEC-019. `updates.py`: kinds are the optional `Update` fields; unknown kind → `None` — `active`

**Shape.** `updates.py` defines, from the optional fields of `Update` in docs order (`update_id`, the only required
field, is not a kind):

- `UpdateKind: TypeAlias = Literal["message", "edited_message", …]` — kind names are the wire field names, unchanged
  (ROADMAP "API rules" 1); the stage 5 `on_*` decorators derive from the same list.
- `UPDATE_KIND_TYPES: Final[Mapping[UpdateKind, type[Any]]]` — kind → payload struct (`"callback_query"` →
  `CallbackQuery`), for runtime use (`isinstance`, docs, building `allowed_updates`).
- `UpdateKindPayload: TypeAlias = tuple[Literal["message"], Message] | …` — one tuple per kind.
- `update_kind_payload(update) -> UpdateKindPayload | None` — an `if update.<kind> is not None: return "<kind>",
  update.<kind>` chain in docs order. Telegram sets at most one field; if several were set, the first in docs order
  wins (no validation).

**Unknown kind → `None`.** A kind Telegram adds after the generated version decodes as an `Update` with only
`update_id` (unknown fields are ignored, DEC-016), and `update_kind_payload` returns `None` instead of raising: the
dispatcher (stage 5) can skip it, log it or pass the raw `Update` to a catch-all handler, and long polling must still
advance the offset past it. Raising would turn a routine API addition into an exception on the hot path of every
bot running an older release.

**Typing.** Kind and payload are correlated through the tuple union: `match item: case ("message", message):` and
`item[0] == "message"` narrow the payload to `Message` in pyright and mypy; unpacking first (`kind, payload = item`)
loses the correlation (payload is the union of all payload types). Overloads cannot help, the kind is a runtime value.

**Generator rules.** Every kind must carry a single struct type (not a union, an array, a primitive or `InputFile`),
so `UPDATE_KIND_TYPES` holds classes; a kind whose Python name differs from its wire name, an `Update` without
optional fields, or a spec type named like a name of the module (`UpdateKind`, `UpdateKindPayload`, the `typing`
imports) fails generation. `updates.py` is rendered only when the spec has an `Update` type, so small test specs
without one keep working; the real spec always has it.

**Rejected.** Raising on an unknown kind (above); a sentinel kind such as `"unknown"` (not a Bot API name, and it
would widen `UpdateKind` with a value no decorator can use); a kind enum class (`Literal` matches DEC-015);
`getattr` over `UPDATE_KIND_TYPES` at runtime (untyped; the generated chain is as fast and type-checks).

## DEC-020. `overrides.yaml` schema and `errors.py`: fixed hierarchy, named errors by substring, `error_for` — `active`

→ The `shortcuts` section and the duplicate-key check: DEC-035.

→ An error may name an entry of the error catalogue instead of a pattern (`entry`), its class named from the
catalogue; the docs' errors table has one row per class: DEC-185.
→ Every catalogue entry has its hint, so every error text of the catalogue has a named class: DEC-196.

**`spec/overrides.yaml`.** Schema in `codegen/overrides.py`: `msgspec` structs (`frozen`, `kw_only`,
`forbid_unknown_fields`), decoded with `msgspec.yaml`. Every section is a field with a default, so later stages
(shortcuts, constraints, examples) add sections without breaking older files; today there is `errors`, a list of
`{name, error_code, description, hint}`. Problems raise `OverridesError` naming the place: YAML syntax, unknown keys
and wrong types come from `msgspec` (with the path, `$.errors[0].error_code`), the rest from `_check_errors`:
`name` is `CamelCase` and unique, `error_code` is 100–599, `description` is non-empty lower-case text with single
spaces and unique per code, `hint` is one non-empty line. The generator CLI reads `--overrides`, by default
`overrides.yaml` next to `--spec`; `render(spec, overrides=None)` treats `None` as an empty file.

**YAML dependency: PyYAML in the `dev` group**, because `msgspec.yaml` needs it and only codegen reads the file; the
library itself never parses YAML, so it is not a runtime dependency.

**Hierarchy (fixed in the generator, `BASE_ERRORS`).** `TelegramError(Exception)` → `BadRequest` (400),
`Unauthorized` (401), `Forbidden` (403), `NotFound` (404), `Conflict` (409), `TooManyRequests` (429), `ServerError`
(500–599). `Unauthorized` is added to the stage 2 list: a revoked token answers 401, the most common start-up error.
A named error from `overrides.yaml` subclasses the class for its code (`ChatNotFound(BadRequest)`); a code without
one (`418`), a name used by the module itself, or a name of a Bot API type of the spec (`ChatMember`; it would
clash in re-exports) fails generation. At 10.5: 23 named errors (38 after DEC-127) (`ChatNotFound`,
`MessageNotModified`, `BotBlocked`, `ChatMigrated`, `TerminatedByOtherGetUpdates`, …), each a well-known
description with a hint.

**Instances.** `TelegramError(error_code, description, parameters=None)` keeps all three as attributes and copies
`retry_after` and `migrate_to_chat_id` from `ResponseParameters` (the generator checks the spec still has both
fields); `str(error)` is `"<description> (error_code <code>). <hint>"`, so a traceback says what to do. `hint` is a
class variable, also in the class docstring. `__reduce__` keeps errors picklable.

**Lookup.** `error_class(error_code, description)` walks `NAMED_ERRORS`, a generated tuple of `(code, pattern,
class)`: a row matches when the code is equal and the pattern is a **substring of the lower-cased description**
(Telegram's descriptions carry a `Bad Request: ` prefix and sometimes a `: details` suffix, and casing varies:
`BUTTON_DATA_INVALID`). Rows are sorted by code, then **longer pattern first**, then pattern text, so a specific
pattern beats one it contains and the order never depends on the file. No match → the class for the code, 500–599 →
`ServerError`, anything else → `TelegramError`. `error_for(error_code, description, parameters=None)` returns the
instance to raise; stage 3 passes the answer's `ResponseParameters` decoded with the generated types. `errors.py`
imports `ResponseParameters` only under `TYPE_CHECKING`, so it has no runtime import of `types.py`. Like `updates.py`
(DEC-019), it is rendered only when the spec has `ResponseParameters`.

**Reason.** Catching by meaning (`except BotBlocked`) and by class of failure (`except Forbidden`) both work; the
hint in the message serves people and agents reading a traceback (ROADMAP "For AI agents"). Taking `parameters` now
fixes the signature stage 3 needs, so the transport adds no API. Substring matching on fixed text is simple to read
and review in YAML.

**Rejected.** Regex patterns (harder to review, easy to over-match; nothing needs them yet); exact description match
(suffixes and prefixes vary); matching across codes (the same words under another code mean something else); file
order as lookup order (silent shadowing); base classes in `overrides.yaml` (the hierarchy mirrors HTTP codes and is not
a human edit); `tomllib` / JSON for overrides (no comments or long text as readable as YAML for hints, and the
ROADMAP layout names `overrides.yaml`); `ruamel.yaml` (heavier, `msgspec.yaml` already targets PyYAML).

## DEC-021. `_generated/__init__.py`: flat re-exports, one owner per name; CI rejects a stale package — `active`

→ What the top-level `tgforge` package exposes (left open here) is settled in DEC-033.

→ Shortcuts are bot methods (DEC-034); a `shortcuts` module is re-exported only if stage 4 creates one.

→ Stage 4 creates none: shortcuts live in the `methods.py` mixins (DEC-036).

**Re-exports.** `__init__.py` imports every public name (the `__all__` of each rendered module: `enums`, `errors`,
`methods`, `types`, `updates`, later `shortcuts`) with one explicit `from tgforge._generated.<module> import …` per
module, and defines `BOT_API_VERSION`, the spec's version (`"10.5"`). Its `__all__` is generated: those names plus
`BOT_API_VERSION`, sorted. The generator reads each module's `__all__` back from its rendered source (`ast`), so the
list cannot drift from the modules. A name exported by two modules (or equal to `BOT_API_VERSION`) fails generation
naming both modules; the per-module checks (enum alias vs type, DEC-015; error vs type, DEC-020; reserved names of
`methods.py` / `updates.py`) stay and give the more specific message first. Imported names are ordered as ruff's
isort does (`CONSTANTS`, `Classes`, then the rest), so the file is ruff-clean as written (DEC-014). `InputFile` is
hand-written and is not re-exported here. The top-level `tgforge` package is unchanged: what it exposes is decided
with `Bot` (stage 3 and later), and `tgforge.BOT_API_VERSION` stays `None` until the first generated release (DEC-002).

**Checks.** `tests/test_generated_package.py` regenerates into a temp dir and compares the bytes and file set with the
committed package, runs `ruff check` / `ruff format --check` on the committed package, checks every spec type and
method exists (`Methods` and `SyncMethods`) and every re-export is the module's object. The earlier per-module
"committed file is current" tests are folded into it. CI (`lint` job) regenerates and fails on `git diff --exit-code`
or untracked files under `src/tgforge/_generated/`; it needs no network (the spec is committed).

**Reason.** One import site (`from tgforge._generated import Message, Methods, BotBlocked`) for the hand-written layer
of later stages; explicit imports instead of `*` keep type checkers and ruff exact; one owner per name makes the flat
namespace safe as the spec grows.

**Rejected.** Re-exporting modules only (`from tgforge._generated import types`: shadows the stdlib name in user
code and pushes the clash problem to every caller); `from .module import *` (opaque to readers and some tools); no
`__all__` (F401 on every import and an unclear public set); lazy `__getattr__` imports (the package is imported as a
whole anyway, `methods.py` needs `types.py`).

→ The CI step and the reproducibility test cover every derived file (DEC-120).

## DEC-022. `Bot` core: constructor, client injection, `aclose`, decoder cache — `active`

→ The async class name (`AsyncBot`) and its close method (`close_client()`) are replaced in DEC-031.

**Constructor.** `Bot(token, *, base_url="https://api.telegram.org", client=None, transport=None)` in
`src/tgforge/bot.py`, subclassing `Methods` (DEC-017) and implementing `_call`. Requests are
`POST <base_url>/bot<token>/<method>` (trailing `/` of `base_url` stripped, so a local Bot API server is just
`base_url="http://localhost:8081"`), body `msgspec.json.encode(params)` with `Content-Type: application/json`:
structs encode without `None` fields and with their tag class variables (DEC-016); lists and tuples encode as arrays.
Other `Sequence` types are not converted (msgspec rejects them); multipart for `InputFile` is a later item.

**HTTP client.** By default the bot creates an `httpx.AsyncClient(timeout=DEFAULT_TIMEOUT)` (30 s, connect 10 s) and
owns it. `client=` takes the user's own `httpx.AsyncClient` (proxies, limits, timeouts): the bot uses its timeouts
and never closes it, because the caller may share it. `transport=` gives the bot's own client a custom
`httpx.AsyncBaseTransport` (`httpx.MockTransport` in tests); passing both raises `ValueError`. For `getUpdates` with a
`timeout`, the request's read timeout is the client's read timeout plus that `timeout` (unless the client has no read
timeout), so long polling is not cut off; other methods use the client's timeouts unchanged.

**Lifecycle: `aclose()`.** `async with Bot(token) as bot:` closes on exit; `await bot.aclose()` does the same by hand.
`close` and `log_out` are Bot API methods and keep their meaning; `aclose` is the `httpx` / `contextlib.aclosing`
name for closing an async resource. A test checks that no hand-written attribute of `Bot` (class or instance) shadows
a `Methods` name other than `_call`. `SyncBot` needs its own non-`close` name (its item decides it).

**Answers.** The body is decoded as an envelope struct (`ok`, `result` as `msgspec.Raw`, `error_code`,
`description`); `result` is then decoded into the `return_type` passed by the generated method with
`dec_hook=types.dec_hook`. Decoders are cached per return type (`functools.cache`; return types are hashable typing
objects such as `list[Update]` and `Message | Literal[True]`), so each type's decoder is built once per process.
`ok: false` raises `error_for(error_code, description)` for now; parameters, non-envelope answers, transport errors
and token redaction in errors are the next item.

**Token.** Kept in a private attribute; `repr(bot)` shows only the class and `base_url`.

**Reason.** One keyword per need (own client, test transport, local server) keeps the constructor small; ownership by
"who created it" is the `httpx` convention and avoids closing a shared client. Decoding the envelope first and the
result second keeps one generic `_call` for every method without a struct per return type.

**Rejected.** `close()` / `shutdown()` on `Bot` (`close` is a Bot API method; `shutdown` reads as stopping polling,
a stage 5 concern); always closing an injected client (breaks shared clients); a `timeout=` constructor argument (an
own `client=` already covers it); decoding the whole answer with a per-type generic envelope
(`Envelope[Message]`, one more generated-looking type per return type, same speed); a decoder built per call.

## DEC-023. Error answers and transport failures: `TransportError` outside `TelegramError`, token redaction, no retry — `active`

→ The `request` of chained `httpx` errors and the `httpx` / `httpcore` logs are now covered too (DEC-032).

→ "No automatic retry" is replaced for requests that failed before they were sent: those are retried (DEC-045).

**Error answers.** The envelope struct of DEC-022 gains `parameters: ResponseParameters | None`, decoded with the
envelope. `ok: false` raises `error_for(error_code, description, parameters)` (DEC-020), so `retry_after` and
`migrate_to_chat_id` are set on the exception. An error envelope without `error_code` (not seen from Telegram, possible
from a proxy imitating it) uses the HTTP status instead of `0`, so it still gets a class by code.

**Transport failures: `tgforge/transport.py`, hand-written.** `TransportError(Exception)` with `method` (the Bot API
method name) and `detail`, a class-level `hint` appended to the message like DEC-020 errors, and `__reduce__` for
pickling. Subclasses:
- `NetworkError` — `httpx.RequestError` (connect, read, write, proxy, protocol errors); the `httpx` error is chained
  as `__cause__`. The hint warns that the request may or may not have reached Telegram (no answer ≠ not sent).
- `TimedOut(NetworkError)` — `httpx.TimeoutException`; a timeout is a network failure, so `except NetworkError`
  covers both.
- `BadResponse` — an answer arrived but is not a Bot API envelope: not JSON (an HTML page from a proxy, a 502 without
  JSON), an empty body, JSON of another shape, or `ok: true` without `result`. Keeps `status_code` and `body`, the
  first 200 characters of the body (with `…` when cut); the `msgspec` decode reason is in the message and the decode
  error is not chained (`from None`: it adds nothing to the reason).
A 5xx answer **with** an envelope is still a `ServerError` (a Bot API answer); only answers that are not envelopes are
`BadResponse`. Decoding `result` into the return type keeps raising `msgspec` errors (a wrong `return_type` or an
unknown union tag is a library/spec problem, not transport; the `getUpdates` item handles the latter).

**Token redaction.** The request URL contains the token, and `httpx` errors, custom transports or proxies can repeat
it. Before raising, `redact_token` replaces the token (as is and URL-quoted) with `<token>` in: the `description` of
error answers, the body excerpt and reason of `BadResponse`, the message of `NetworkError`, and — in place — the
string `args` and `__notes__` of the chained `httpx` error and of every exception reachable from it through
`__cause__` / `__context__` (`redact_exception`, cycle-safe). A traceback therefore never prints the token. Not
covered: the `request` object attached to the `httpx` error (its URL keeps the token, as the `httpx` client does
itself); it is not part of any message.

**No automatic retry.** Every failure is raised after one request. Retrying on `retry_after`, backoff on 5xx and the
rate-limit queue are stage 7 conveniences (ROADMAP); a hidden retry could also send a message twice after a
`NetworkError`.

**Reason.** DEC-020 ties `TelegramError` and its subclasses to Bot API error answers by HTTP code; a network failure
has no `error_code` or `description`, and putting it under `TelegramError` would make `except TelegramError` mean two
things. A separate root lets code catch "Telegram said no" and "Telegram could not be reached" apart, or both with
`except (TelegramError, TransportError)`. The module lives outside `_generated/` because nothing in it comes from the
spec; the package surface item decides how these names are exported.

**Rejected.** Subclassing `TelegramError` or `ServerError` for transport failures (replaces DEC-020; a 502 HTML page
would pretend to be a Bot API answer); letting `httpx` exceptions escape (users would depend on the HTTP library, and
their messages may carry the token); wrapping by building new copies of the chained `httpx` errors (loses the
original types and attributes; redacting in place keeps them); one `TransportError` class without subclasses
(timeouts and non-envelope answers need different handling: wait vs. check the proxy).

→ Retry on `retry_after` for ordinary calls is in DEC-085.
→ Backoff on 5xx for API calls is dropped, not deferred (DEC-085).

## DEC-024. `SyncBot`: shared `_BotCore`, `httpx.Client`, `close_client()` — `active`

→ The class name (`SyncBot` is now `Bot`) and "`Bot` keeps `aclose`" are replaced in DEC-031.

**Shape.** `SyncBot` lives in `src/tgforge/bot.py` next to `Bot` and subclasses `SyncMethods` (DEC-018). Both bots
subclass a private `_BotCore` (first in the MRO) that holds the token, `base_url` and client ownership and does all
work without I/O: `_request` (URL, `msgspec` JSON body, headers, the `getUpdates` read timeout of DEC-022), `_parse`
(envelope, `error_for`, `BadResponse`, cached result decoders) and `_network_error` (token redaction, `NetworkError` /
`TimedOut`, DEC-023). Each `_call` is four lines: build the request, `post` it with its own client (`await` in `Bot`),
map an `httpx.RequestError`, parse. Later transport items (multipart, `attach://`, `call()`, per-update decoding of
`getUpdates`) extend `_BotCore`, so both bots get them at once.

**Constructor and client.** The same keywords as `Bot`: `SyncBot(token, *, base_url=…, client=None, transport=None)`,
with `client=` an `httpx.Client` (the bot never closes it) and `transport=` an `httpx.BaseTransport` for the bot's own
`httpx.Client(timeout=DEFAULT_TIMEOUT)`; both at once raise `ValueError`. Answers, exceptions and the token-free `repr`
are the same code as `Bot`'s.

**Lifecycle: `close_client()`.** `with SyncBot(token) as bot:` closes on exit; `bot.close_client()` does the same by
hand and, like `aclose`, leaves an injected client open. `close` is the Bot API method (it closes the bot instance on
the Bot API server) and `aclose` would wrongly suggest a coroutine, so the name says what is closed. `Bot` keeps
`aclose` (DEC-022). The no-shadowing test covers every hand-written class in each bot's MRO.

**Tests.** The `flavor` fixture in `tests/conftest.py` runs every `Bot` core and error test against both classes with
the same `httpx.MockTransport` fake, hiding `await` behind `Flavor.run`.

**Reason.** The backlog item forbids duplicated encoding or decoding; a mixin without I/O is the smallest shape that
shares everything except the one `post` call, and keeps the generated mixins (DEC-017, DEC-018) unchanged.

**Rejected.** `SyncBot` wrapping a `Bot` and running each call in an event loop (a loop per call or a background
thread; breaks inside a running loop and hides `httpx.Client` options); a sans-I/O generator driven by both `_call`s
(more machinery than one shared request/parse pair); `close()` on `SyncBot` (shadows the Bot API method);
`shutdown()` (DEC-022: reads as stopping polling); `disconnect()` (suggests a network session the Bot API does not
have); a separate `sync_bot.py` (the shared core would need a third module).

## DEC-025. `InputFile` (path / bytes / stream) and multipart for top-level file parameters — `active`

**Constructor.** `InputFile(source, *, filename=None, content_type=None)` in `src/tgforge/input_file.py` (the import
path of DEC-016), one positional `source`:
- a path, `str` or `os.PathLike`: must be an existing file when the `InputFile` is built (`FileNotFoundError`
  otherwise, with a hint that a `file_id` or URL is passed as a plain `str`), so a wrong path or a `file_id` wrapped
  by mistake fails where it was written, not inside a request;
- `bytes`, `bytearray` or `memoryview`: copied to `bytes` at once, so later changes to a buffer are not sent;
- a binary file-like object (anything with a callable `read`): kept as is. A text stream (`io.TextIOBase`) raises
  `TypeError` at once; a `read()` that returns `str` raises `TypeError` when sent.
Anything else raises `TypeError`. `filename` and `content_type` are public attributes; `repr` shows only them, never
the contents.

**Filename and content type.** `filename` defaults to the path's name; for a stream, to the name of its `name`
attribute when that is a path (an `open(..., "rb")` file); otherwise `"file"`. `content_type` defaults to the type of
the filename's extension from the **built-in** `mimetypes` table (a private `mimetypes.MimeTypes()` instance, which
does not read the Windows registry or `/etc/mime.types`), so the same filename gets the same type on every machine;
an unknown extension gives `application/octet-stream`. Telegram detects media by content, so the type is a hint.
→ extension table pinned per Python version in DEC-030.

**When files are read.** Contents are read when the request is built, right before it is sent (`_BotCore._request`,
private `InputFile._read`): a path is opened, read whole and closed then, so the file on disk at send time is
uploaded; a stream is read from its current position to the end and **never closed** (the caller opened it and closes
it; `with open(...) as f: await bot.send_document(InputFile(f))` works). Sending the same stream `InputFile` again
reads what is left (usually nothing); paths and bytes can be sent any number of times. Contents are held in memory for
the request: Bot API uploads are at most 50 MB on the public server, and one read keeps the multipart body's length
known and the `Bot` / `SyncBot` code identical. Streaming large uploads from a local Bot API server can be added later
without changing this API.
→ `AsyncBot` reads paths and streams in a worker thread: DEC-160.

**Multipart.** `_BotCore._request` (DEC-024, both bots) checks the top-level parameter values: with no `InputFile` the
request is the JSON body of DEC-022; with one or more it is `multipart/form-data` built by `httpx` (`data=` / `files=`;
`httpx` sets the `Content-Type` with its boundary). Each `InputFile` is a part named after its wire parameter name,
with its `filename` and `content_type`. Every other parameter is a form field: a `str` as it is, anything else as its
`msgspec` JSON text — integers `384719265`, booleans `true` / `false`, structs (`reply_markup`) and lists
(`caption_entities`) as JSON — which is how the Bot API reads form fields. `None` values were already dropped by the
generated methods. `InputFile` nested in structs (`InputMedia*`, `attach://`) is a later item; until then such a value
is not encodable and `msgspec` raises.
→ done in DEC-027.

**Reason.** One class with one argument matches the docs' single `InputFile` type and the generated annotations
(`InputFile | str`); type-based dispatch is unambiguous because a `str` means a path only inside `InputFile`, while a
`file_id` or URL is a `str` passed directly. Checking a path early and reading late gives an early error and the
current file. Leaving streams open follows "who opened it closes it", like the injected HTTP client (DEC-022).

**Rejected.** Separate classes or constructors per source (`FSInputFile` / `BufferedInputFile`, `InputFile.from_path`;
more names for no extra safety); reading paths and streams in the constructor (a stream would be consumed before the
request, and a large file held in memory from construction); passing open files to `httpx` to stream them (`httpx`
seeks the file to 0, ignoring the caller's position, and an opened path would need closing around both `post` calls);
the global `mimetypes.guess_type` (machine-dependent results); JSON-quoting string fields (the Bot API would see
`"text"` with quotes); closing streams after sending (breaks a caller's `with` block reuse and other readers).

## DEC-026. `attach://` fields are `InputFile | str`, by a generator rule — `active`

**Rule.** A type field whose description offers `attach://<file_attach_name>` is annotated `InputFile | str` in
`types.py` (optional ones `InputFile | str | None = None`), so a local file goes straight into a media group:
`InputMediaPhoto(media=InputFile("a.jpg"))`. A `str` is still a `file_id`, a URL or a hand-written `attach://name`.
The rule lives in `codegen/generator.py` (`attach_fields`); the spec keeps the docs' `String` type. At 10.5 it covers
25 fields: `InputMedia*.media` / `thumbnail` / `cover` / `photo`, `InputPaidMedia*`, `InputSticker.sticker`,
`InputProfilePhoto*`, `InputStoryContent*` (the list is in a test). `types.py` now imports `InputFile` from
`tgforge.input_file` (DEC-016 expected only method parameters to need it at first).

**Closed wording list.** Every `attach://` in a field description must sit inside one of `ATTACH_PHRASINGS`, as
DEC-013 does for tags: `pass “attach://<file_attach_name>” to upload a new … using multipart/form-data under
<file_attach_name> name` and `you can pass “attach://<file_attach_name>” if the … was uploaded using
multipart/form-data under <file_attach_name>`. An `attach://` outside them fails generation (a new wording is read by
a person once, not guessed). Generation also fails when such a field is not a plain `String` (or already `InputFile or
String`), has a value list, or belongs to a received type (DEC-016): Telegram never sends an `InputFile`, and a
received `InputFile | str` field could not be decoded. Method parameters are not touched: the docs already type file
parameters `InputFile or String`.

**Reason.** The fact is in the docs prose, the decision how to type it is the generator's, like `UNION_STRATEGIES`
(DEC-016): one rule derived from the docs covers new `InputMedia*`-like types on the day they appear, and the closed
wording list makes a changed phrasing fail loudly instead of silently dropping a field back to `str`.

**Rejected.** A spec flag (`Field.attach: bool` in `bot_api.json`): the spec records what the docs state (DEC-013,
"Consequence"), and `attach://` is a transport convention, not a type the docs give; a parser change for an
annotation-only choice also widens the spec format. Listing the fields in `overrides.yaml`: 25 hand-kept entries that
go stale when Telegram adds a media type, while the docs wording already identifies them. Typing them `InputFile`
only: a `file_id` or URL in a media group would no longer type-check.

**Consequence.** Until the `attach://` upload item lands, encoding a struct that holds an `InputFile` still raises
(DEC-025); that item turns each nested `InputFile` into `"attach://<name>"` plus a multipart part.
→ done in DEC-027.

## DEC-027. `attach://` uploads: nested `InputFile` encoded by an `enc_hook`, parts `file1`, `file2`, … — `active`

Fulfils the pending consequence of DEC-025 (nested `InputFile` not encodable) and DEC-026 (`attach://` fields
without transport support).

**Encoding.** `_BotCore._request` (DEC-024, both bots) builds a private `_Attachments` per request: a
`msgspec.json.Encoder` whose `enc_hook` turns every `InputFile` it meets inside a value (structs, lists, at any depth)
into the string `"attach://<name>"` and keeps the file under `<name>`. No walk over the params and no copy of the
frozen structs: `msgspec` calls the hook exactly where an `InputFile` sits. Any other unsupported object still raises
`TypeError` (`Encoding objects of type … is unsupported`, as `msgspec` words it) before anything is sent.

**Body.** Without a top-level `InputFile` the params are first encoded as the JSON body; if the hook met no file, that
JSON body is sent as before (DEC-022). Otherwise the request is `multipart/form-data` as in DEC-025: each non-file
parameter is a form field (`str` as is, anything else as JSON encoded by the same hook, so `media` holds the
`attach://` references), each file a part with its `filename` and `content_type`. Top-level files come first, in
parameter order, then nested ones in encoding order. Files are read when the request is built (DEC-025).

**Names.** Nested files are named `file1`, `file2`, … in the order met, skipping any name that is a parameter of the
request (a form field and a part with one name would be ambiguous) or already taken. Names are per request, so the
same media sent twice gets the same names. **One object, one read:** the hook keys nested files by object identity, so
an `InputFile` used twice inside structs (two `InputMedia` items) is one part and every use points to it. Every
top-level file parameter is its own part named after the parameter, even when two parameters get the same object
(`document` and `thumbnail`): the Bot API looks each one up by its own name. A nested use of an object that is also a
top-level parameter points to the first such parameter (`attach://thumbnail`). Contents are read once per object per
request and reused for all its parts, which matters for streams that can be read only once (DEC-025). Two distinct `InputFile` objects with the same
contents are two parts: comparing contents would need reading everything first.

**Reason.** The `enc_hook` is the one place where `msgspec` already visits every value, so nested files of any
current or future `InputMedia*`-like type (DEC-026) work without a list of types or fields in the transport. Short
generic names keep the body readable and are valid multipart names; reserving the parameter names keeps the Bot API's
lookup by part name unambiguous.

**Rejected.** Walking the params with `msgspec.structs.replace` to swap files for strings (a second traversal that
must know every container type); a list of attach-capable fields in the transport (duplicates DEC-026 and goes stale);
random or UUID part names (non-deterministic bodies, harder tests, no benefit inside one request); naming parts after
the files' `filename` (not unique, may hold characters that need escaping); sending a repeated `InputFile` once per use
(a stream would be empty the second time); one part for two top-level parameters with the
same object (the second parameter would be missing).

## DEC-028. Escape hatch `call(method, /, **params)`: shared `_call`, plain JSON result, checked name — `active`

ROADMAP "API rules" 10. `Bot.call` (`async`) and `SyncBot.call` take the method name as in the docs (`"sendMessage"`)
and the parameters by their wire names; parameters left at `None` are dropped by the generated `_drop_none`, exactly
like a generated method. The call goes through the same `_call` → `_BotCore._request` / `_parse` (DEC-022, DEC-024), so
the JSON or multipart body, top-level and `attach://` uploads (DEC-025, DEC-027), `getUpdates` timeouts, error classes
and token redaction (DEC-020, DEC-023) are the generated methods' own: `call("sendMessage", …)` sends the same bytes as
`send_message(…)`.

**Result.** `result` is decoded with return type `Any`: plain JSON (`dict`, `list`, `str`, `int`, `float`, `bool`). The
bot cannot know the type of a method it was not generated for, and guessing a type by name for known methods would make
the result's shape depend on the release. Use the generated method for a typed result.

**Signature.** `method` is positional-only, so a Bot API parameter named `method` can still be passed as a keyword.
The name must be an ASCII identifier, else `ValueError` before anything is sent: it becomes the last URL segment, and
`/`, `?` or spaces would reach another endpoint. No check against the spec: the point is calling methods it lacks.

**Name.** `call` is not a Bot API method (a test checks the spec, `Methods` and `SyncMethods`), so it does not shadow
one; the existing shadowing test of hand-written `Bot` attributes covers it as well.

**Rejected.** `call(method, params: dict)` (differs from ROADMAP's `**params` and from the generated methods); a
`return_type=` argument (a second way to get typed results, not needed while generated methods exist; can be added
later without breaking callers); snake_case method names (`call("send_message")`) — the escape hatch is for names the
library does not know, so it cannot map them.

## DEC-029. `getUpdates` decodes per update: an undecodable one is kind-less, logged and handed to a hook — `active`

→ The private `_on_undecodable_update` hook is replaced: undecodable updates reach `@bot.on_error` as
`UndecodableUpdate` (DEC-044, DEC-060). Per-update decoding and the `WARNING` stand.

Replaces the strictness part of DEC-016 for `getUpdates` (the rest of DEC-016 stands). Under DEC-016 an unknown union
tag (a `ChatMember.status` newer than the release) fails decoding, and since `getUpdates` returned `list[Update]`
decoded in one go, one such update failed the whole batch: long polling could never confirm it with a higher `offset`
and the bot would get the same batch forever.

**Rule.** `_BotCore._parse` decodes a `list[Update]` result (only `getUpdates` has it) as `list[msgspec.Raw]` and then
each entry with the `Update` decoder (`dec_hook` as usual). For an entry that fails:

- its `update_id` is read alone (a struct with only `update_id: int`); the entry becomes `Update(update_id=…)` without
  a kind, which the dispatcher already handles like an unknown kind (DEC-019: `update_kind_payload` → `None`), so the
  offset advances past it;
- if `update_id` cannot be read (missing, not an integer, the entry not an object) the entry is left out; the offset
  still advances when another `update_id` of the batch is higher;
- either way a `WARNING` goes to the `tgforge.bot` logger with the `update_id` (when known) and the msgspec error,
  token redacted; the payload itself is not logged (user data);
- the raw entry (decoded as plain JSON, normally a `dict`) and the `msgspec.ValidationError` go to
  `_BotCore._on_undecodable_update(raw, error)`, a private no-op that the stage 5 dispatcher overrides to report it.
  It is called for skipped entries too, so no payload is lost. Exceptions from the hook are logged and contained; the
  batch is still returned (`BaseException` such as `KeyboardInterrupt` still propagates).

A result that is not a JSON array still raises, as for any method. `call("getUpdates")` returns plain JSON (DEC-028)
and is not affected. The hook is synchronous for both bots: it runs inside the shared, I/O-free `_parse` (DEC-024).

**Reason.** A routine Bot API addition must not stop every bot on an older release (the argument of DEC-019); the
same-day regenerated release still brings the typed member, and until then the update is visible, not dropped silently.

**Rejected.** A fallback "unknown member" struct per union (DEC-016's rejection holds: new public names); retrying the
whole batch with lenient types (two decoders per type for a rare case); dropping undecodable updates silently (the
dispatcher could not report them); raising after returning the good ones (no way to do both); a public hook or callback
argument now (the dispatcher API is stage 5's to design).

## DEC-030. Content types of Telegram upload extensions are pinned, not taken from the Python version — `active`

DEC-025's "same type on every machine" did not hold across Python versions: the built-in `mimetypes` table only knows
`.webp` from 3.13 on, so CI on 3.11 / 3.12 sent stickers as `application/octet-stream`. `tgforge.input_file` now adds
a fixed table for the extensions Telegram uploads use (`.webp`, `.webm`, `.tgs`, `.ogg`, `.oga`, `.opus`, `.m4a`,
`.mp3`, `.mp4`, `.jpg`, `.jpeg`, `.png`, `.gif`) to its private `MimeTypes()` instance; other extensions still come
from the built-in table.

**Reason.** The content type is part of what tests compare and what users see in multipart bodies; it must not depend
on the interpreter. The supported range is 3.11+ (DEC-003), and local runs use the newest Python, so a version gap
went unnoticed until CI.

**Consequence.** Local checks before merging also run the test suite on the oldest supported Python (3.11).

## DEC-031. Sync-first naming: `Bot` is sync, `AsyncBot` is async, one API on both — `active`

Maintainer decision (2026-12-07). Replaces the naming parts of DEC-003 ("async first, `SyncBot` next to `Bot`"),
DEC-018 (mixin names and order), DEC-022 (`Bot` is async, `aclose`) and DEC-024 (`SyncBot`, "`Bot` keeps `aclose`");
everything else in those entries stands.

→ Dispatcher registration members (`on_<kind>`, `include`, `middleware`, `on_error`) and `stop_polling` are plain
methods on both bots; the coroutine check exempts them (DEC-041, DEC-046).

**Names.** `tgforge.bot.Bot` is the sync client (`httpx.Client`, `with Bot(token) as bot:`); `tgforge.bot.AsyncBot` is
the async one (`httpx.AsyncClient`, `async with AsyncBot(token) as bot:`). The generated mixins follow: `Methods` holds
the plain methods (subclassed by `Bot`) and `AsyncMethods` the `async` ones (subclassed by `AsyncBot`); `methods.py`
renders `Methods` first, `__all__ = ["Methods", "AsyncMethods"]`, and a spec type named `AsyncMethods` fails
generation like `Methods`. The generator constants are `METHODS_CLASS` and `ASYNC_METHODS_CLASS`. Older entries
(DEC-017, DEC-028, DEC-029, …) that say `Bot` for the async class or `SyncBot` for the sync one are read with these
names.

**One API, `await` aside.** Every public member has the same name and signature on both classes: the generated
methods, `call()` and the client-closing method `close_client()` (awaited on `AsyncBot`; `aclose` is gone). The
constructors take the same parameters; only the `httpx` client and transport classes in `client=` / `transport=`
differ. The context manager is `with` on `Bot` and `async with` on `AsyncBot`. A test compares the public names and
signatures of both classes and checks that every public member of `AsyncBot` is a coroutine function and none of
`Bot` is. `close_client` keeps DEC-024's reason: `close` and `log_out` are Bot API methods.

**Reason.** Most first bots and scripts (and agents writing them) run without `asyncio`; the short name should be the
one that works in a plain script, and `Async*` is the usual prefix for the async twin (`httpx.Client` /
`httpx.AsyncClient`). One shared close name means switching flavour is adding or removing `await`, nothing else.

**Rejected.** Keeping async `Bot` + `SyncBot` (the maintainer chose sync-first); `aclose()` on `AsyncBot` next to
`close_client()` on `Bot` (two names for one action); `close_client()` plus an `aclose()` alias (two names again);
renaming only the bots and keeping `Methods` async (the mixin name would mean the opposite of the bot name).

→ The runtime of both bots from one async source, the sync one generated: DEC-162.

## DEC-032. The token never leaks: a filter on the HTTP libraries' loggers, redacted `request` on errors — `active`

Maintainer request. Extends DEC-023 (which left the `request` of chained `httpx` errors out) to logs.

**Where the token leaked.** Every request URL is `<base_url>/bot<token>/<method>`. `httpx` logs each request at `INFO`
on the `httpx` logger (`HTTP Request: POST https://api.telegram.org/bot<token>/getMe "HTTP/1.1 200 OK"`), so a bot whose
app sets `logging.basicConfig(level=logging.INFO)` printed its token on every call. `httpcore` logs at `DEBUG` on
`httpcore.connection` / `http11` / `http2` / `proxy` / `socks` (today without the URL, but nothing promises that). Over
HTTP/2 (a user `client=httpx.Client(http2=True)`), `hpack` logs header bytes at `DEBUG` on `hpack.hpack` (`Adding
b':path'=b'/bot<token>/getMe'`) and `hpack.table` (evictions). And the `httpx` error chained to a `TransportError` (or
raised by an event hook of the user's client, e.g. `raise_for_status()`) keeps `request.url`.

**Logs: a filter on the HTTP loggers.** `tgforge.transport.protect_token(token)` adds a token to a process-wide registry
and one `logging.Filter` to each of the loggers `httpx`, `httpcore`, `httpcore.connection` / `http11` / `http2` /
`proxy` / `socks`, `hpack`, `hpack.hpack` and `hpack.table` (`_HTTP_LOGGERS`; a logger's filter only sees records of
that very logger, so each name is listed). The filter formats a record's message (`bytes` arguments render as `b'…'`, so
a token inside them is plain text too), and when it contains a registered token, as is or with `:` URL-quoted, replaces
`msg` with the redacted text and drops `args`; an attached `exc_info` exception is redacted in place. It never drops a
record and does not touch levels, handlers, propagation, the root logger or the record factory.

**Cost does not grow with the number of tokens.** The registry keeps the secrets by bot id (a dict changed under a lock,
read lock-free). The filter scans the message once with a regex for `<digits>:` / `<digits>%3A` followed by a secret
(the secret in a lookahead, so `12:345:secret` cannot hide a token) and looks each candidate's id suffixes up in the
dict: about 10 µs per record with 10,000 tokens. Tokens of another shape (tests, custom servers) are kept apart and
replaced one by one; normally there are none.

**Registration.** Every bot calls `protect_token` when created and before each request (`addFilter` ignores duplicates),
so a filter removed by reconfiguring logging comes back with the next call. Tokens stay registered for the life of the
process: a token is a secret after its bot is closed too.

**Exceptions.** `redact_exception` also replaces the `request` of every `httpx.HTTPError` in the chain (and the
`response.request` of an `HTTPStatusError`) with a copy whose URL is redacted (`bot%3Ctoken%3E`: `httpx` quotes `<` and
`>`); method and headers are kept, the body is dropped. Besides `httpx.RequestError` (wrapped in `NetworkError`), any
other exception raised while sending (an event hook, a custom transport) is redacted in place and re-raised unchanged.

**User `client=` (DEC-022).** Covered: its `httpx` / `httpcore` / `hpack` log records (the filter works by token, not by
client) and exceptions raised from it during a bot call. Not covered: what the user's own code sees — event hooks and
custom transports receive the real request, and other libraries (a proxy layer, an APM agent, `requests` logs) log on
their own loggers. Also not covered for any client: local variables of traceback frames (debuggers, error trackers that
capture locals see the URL and the bot's private `_token`).

**Rule for later stages.** The library never returns, stores in a public attribute, puts in an exception or logs a URL
that contains the token. Stage 7 `bot.download()` returns bytes or a stream and does not expose
`<base_url>/file/bot<token>/<file_path>`; anything that needs such a URL builds it inside the transport and lets it pass
through `httpx` only. New logging in the library uses `redact_token` like DEC-029. Tests capture the `httpx` /
`httpcore` / `hpack` loggers at `DEBUG` (`tests/test_token_safety.py`).

**Reason.** The filter is the one option that covers every client the bot may use, the user's included, without changing
how `httpx` sends requests. It is scoped to the HTTP libraries' own loggers and only rewrites text that contains a
registered token, so the user's logging setup (levels, handlers, format) works as before.

**Rejected.** One compiled regex alternating every form of every token (recompiled on each registration: quadratic, and
Python's `re` tries alternatives one by one, so each record still costs per token); a quote/replace pass per token
(about 44 ms per record at 10,000 tokens); a custom transport that sends a token-free URL through the client and inserts
the token below it (the client then logs no token): it only wraps the transport the bot creates, not a user `client=`,
and the proxy transports `httpx` mounts from `HTTPS_PROXY` would receive the placeholder URL; raising the `httpx` logger
level to `WARNING` (changes the user's logging config and hides useful records); a filter on the root logger or its
handlers (handlers are the user's, and records of child loggers would be rewritten everywhere);
`logging.setLogRecordFactory` (process-global, replaces a factory the user may have set); dropping the `request` from
`httpx` errors (`httpx` raises `RuntimeError` on access, breaking code that reads `exc.request.method`).

## DEC-033. Package surface: clients at the top level, everything else in public submodules — `active`

→ Shortcuts are methods of the bots, not of the types they read (DEC-034); they add no public names to the submodules.

Maintainer decision (2026-12-07, rule (b) of the options listed in the backlog). Settles what DEC-021 deferred.

**Top level.** `tgforge.__all__` is exactly `Bot`, `AsyncBot`, `InputFile`, `__version__` and `BOT_API_VERSION` (still
`None` until the first generated release, DEC-002). The package also imports its public submodules as attributes
(`from tgforge import types as types`, …), so `import tgforge` then `tgforge.errors.BotBlocked` works; they are not
in `__all__`, so `from tgforge import *` gives only the five names.

**Public submodules.** `tgforge.types` (every Bot API type and `dec_hook`), `tgforge.enums` (the `Literal` aliases),
`tgforge.updates` (`UpdateKind`, the kind → payload mapping, `update_kind_payload`) and `tgforge.errors` (the
generated `TelegramError` hierarchy with `error_for` / `error_class`, plus the transport errors `TransportError`,
`NetworkError`, `TimedOut`, `BadResponse` of `tgforge.transport`). Each is a short hand-written module:
`from tgforge._generated.<module> import *` and `__all__ += <module>.__all__` (plus the explicit transport names in
`errors`), so its public set is the defining module's `__all__` and cannot drift as the spec grows; objects are
re-exported unchanged, so `isinstance` and `except` work with either import path and an IDE jumps to the definition.
`__all__ += module.__all__` is a form type checkers (pyright) understand for re-exports. Not public: the generated
mixins `Methods` / `AsyncMethods` (reach them through the bots), `tgforge.transport`'s token helpers, and
`tgforge._generated` itself (internal; its flat namespace stays the import site of the hand-written layer, DEC-021).
`InputFile` stays at the top level only (`tgforge.input_file` remains its defining module, DEC-016). Later stages put
new public names in the matching submodule (e.g. shortcuts on the types they extend) or add a submodule; the top level
grows only by maintainer decision.

**Checks.** `tests/test_package.py`: the top level's `__all__` is exactly the agreed names; every submodule's `__all__`
is the union of its defining modules' `__all__` with no duplicates, and each name (also via `import *`) is the very
object of its defining module; internal names stay out. `tests/test_end_to_end.py`: `with Bot(...)` and
`async with AsyncBot(...)` send a message with an inline keyboard, a photo upload and get a `ChatNotFound`, using only
public imports, over `httpx.MockTransport`.

**Reason.** The Bot API has 400+ types and 30+ errors; a flat top level would mix them with the clients and make every
new Bot API type a top-level name. Submodules group names by role, as in the Bot API docs, and keep the top level
stable. Star imports from the generated modules keep the hand-written files constant across Bot API versions.

**Rejected.** (a) A flat `tgforge` with every generated name (the maintainer chose (b)); (c) only the clients now and
the rest later (users need the types today for keyboards and media); explicit name lists in the public modules
(426 type names copied by hand, drifting at every Bot API release) or generated into `src/tgforge/` (the generator
would write outside `_generated/` for no gain over `__all__ +=`); `tgforge.types` re-exporting `InputFile` (one name,
one public place).

→ `tgforge.router` (`Router`) is a public submodule from stage 5, imported as an attribute of the package and not
in the top level's `__all__` (DEC-058).

## DEC-034. Shortcuts live on the bot and take the object: `bot.reply_to(message, "text")` — `active`

Maintainer decision (2026-12-07). Replaces the `msg.reply/answer/edit/delete`, `cb.answer` form the ROADMAP gave for
stage 4 and the "shortcuts on the types they extend" example of DEC-033.

**Rule.** A shortcut is a method of the bot (pyTelegramBotAPI style) whose first, positional-only argument is a decoded
object (`Message`, `CallbackQuery`, …); it reads the target of the call from that object and passes the remaining
arguments to one generated Bot API method: `bot.reply_to(message, "text")`, not `message.reply("text")`. Decoded
types stay plain frozen `msgspec` structs (DEC-016) with no bot reference and no methods that send anything.
Shortcuts exist under the same names and signatures on `Bot` and `AsyncBot`, awaited on `AsyncBot` (DEC-031).
Their parameters follow ROADMAP "API rules" 2 like every method: the object, then the underlying method's required
parameters, then every optional one keyword-only (`bot.answer_callback(callback_query, text="Done")`). Making an
optional parameter positional (`bot.answer_callback(callback_query, "Done")`) was considered as an exception to
rule 2 and is left to the maintainer; until decided, there is none.

**Names.** A shortcut name is never the snake_case name of a Bot API method of the spec and never a hand-written
member of the bots (`call`, `close_client`, …), so it can neither shadow nor rename a Bot API method (ROADMAP "API
rules" 1); generation fails on such a clash, also when a later Bot API version adds a clashing method (then the
shortcut is renamed with a deprecation period, DEC-002). The concrete names, how shortcuts are declared in
`spec/overrides.yaml` and generated, and how object fields map to parameters are settled by the stage 4 items in
their own entries.

**Reason.** The call says who sends (the bot), where (read from the object) and what (the arguments). Structs without
a bot reference decode, compare, pickle and get built by hand (tests, admin tools, a message stored earlier) like any
data, and a shortcut works on a hand-built object as well as on a received one. Methods of the bot get the sync /
async split for free: the same generated code path renders both mixins (DEC-018, DEC-031), so no generic types or
per-flavour copies of the types are needed.

**Rejected.** Methods on the types (`msg.reply()`): every decoded object would need a reference to the bot that
received it (set by the dispatcher, missing on hand-built objects), and the return type differs between `Bot` and
`AsyncBot`, so the types would need a generic parameter or two copies; a bound helper object
(`bot.on(msg).reply(...)`): a second way to spell the same call, nothing gained over a plain method.

→ Optional parameters stay keyword-only everywhere, shortcuts included: DEC-051.
→ Read-only properties computed from a type's own fields are allowed (`Message.start_payload`, DEC-090).
→ The parameters after the object (the content part positional): DEC-161.

## DEC-035. `shortcuts` in `overrides.yaml`: schema, fill grammar, spec checks, name rule — `active`

**Schema** (`codegen/overrides.py`). `shortcuts` is a list of `{name, method, target, fill, doc}`: `name` the bot
method (snake_case, not a keyword, unique), `method` the docs name (`sendMessage`), `target` one type name or a list
of them (`[Message, InaccessibleMessage]`, no repeats), `fill` a non-empty mapping from a parameter of the method
(docs name) to its source, `doc` one line. There is no option to make an optional parameter positional (DEC-034):
the unfilled parameters keep the method's order and defaults (ROADMAP "API rules" 2). An optional `omit` list of
optional parameters the shortcut does not offer was added by DEC-038.

**Fill grammar (closed).** A value is one of:
- a dotted field path of the target, docs names (`chat.id`, `direct_messages_topic.topic_id`); the value is `None`
  when an optional field on the way is `None`;
- `{path: P, if: G}` — `P` sent only when the field at path `G` is true, else `None`
  (`{path: message_thread_id, if: is_topic_message}`); `{path: P}` alone equals `P`;
- `{struct: T, fields: {f: P, …}}` — the spec type `T` built from paths (`ReplyParameters(message_id=…)`).
Anything else (both forms in one mapping, `if` without `path`, an empty `fields`, a path that is not dotted
snake_case) fails in `decode`. `fills(shortcut)` gives the normalized `(parameter, PathFill | StructFill)` pairs.

**Duplicate keys.** PyYAML keeps the last value of a key given twice, so a parameter filled twice
(`{chat_id: chat.id, chat_id: chat.username}`) would pass unseen. `decode` therefore composes the YAML once more and
rejects any repeated key in any mapping of the file, naming the key and line. This is where "a parameter is filled
once" is enforced: after decoding, `fill` is a mapping and cannot hold a parameter twice.

**Spec checks** (`codegen.generator.shortcut_plans(spec, overrides)`, called by `render`, so a bad shortcut fails
generation; returns one `ShortcutPlan` per shortcut for the renderer). The method and the target types exist; a
target has fields (an abstract type fails with a hint to list its members). Each filled parameter exists. Per target
type each source resolves: every field on the way exists and every inner one is a type with fields; the value is
assignable to the parameter — equal spec types, a `OneOf` option (`Chat.id` `Integer` → `chat_id` `Integer or
String`), `True` → `Boolean`, `Integer` → `Float`, a member → its abstract union, arrays item-wise — and, when the
parameter takes closed values (DEC-013), the field's values are a subset. A guard is a `Boolean` or `True` field
(`Message.is_topic_message` is `True` at 10.5). A struct is a spec type with fields, assignable to the parameter;
its fields exist, take assignable values, and every required one is given from a path that cannot be `None`.
A source missing on some members of a union target (a field `InaccessibleMessage` lacks) means `None` for those
members and is allowed only for an optional parameter; missing on every member fails, listing why per member. A
required parameter also rejects a source that may be `None` (an optional field on the way, or a guard).

**Name rule** (ROADMAP "API rules" 1 and 11). Besides the structural rule above, a name is not `python_name` of any
spec method (`send_message`), not a hand-written public member of `Bot` / `AsyncBot` (`BOT_MEMBERS` in the
generator: `call`, `close_client`; a test keeps it equal to the bots' public members minus the generated mixins'),
and not in `METHOD_LOCALS`. Dunders and private names cannot clash: a snake_case name has no leading underscore.
When a new Bot API version adds a method whose snake_case name is a shortcut's, generation fails: the method owns
the name (rule 1), so the shortcut is renamed. The old name cannot outlive the Bot API version that takes it, so the
deprecation of DEC-002 runs on the previous one: a release `X.Y.z+1` adds the new name and makes the old one warn
(`DeprecationWarning`), and the release generated from the new version drops it. How the deprecated name is emitted
is settled when the first rename happens.

**Reason.** A closed grammar covers every mapping the stage 4 shortcuts need (ids, guarded topic ids, a reply
struct) and is checked completely against the spec, so a renamed field or a changed type at a Bot API update fails
generation instead of producing a shortcut that sends wrong requests. Checking per union member lets one
`edit_text` serve `Message` and `InaccessibleMessage` without narrowing.

**Rejected.** Python expressions or lambdas in YAML (unchecked against the spec, a second language in the file);
`positional:` for optional parameters (DEC-034); spec checks in `overrides.py` (it would need the spec, and the
errors section already keeps spec-dependent checks in the generator, DEC-020); a fill list of `{param, from}`
items (wordier than a mapping; duplicate keys are rejected anyway).

## DEC-036. Shortcuts are rendered into `Methods` / `AsyncMethods`; signature, body and docstring rules — `active`

Settles the rendering left open by DEC-034 and DEC-035.

**Where.** Each shortcut of `overrides.yaml` becomes a method of the existing mixins in `methods.py`: `Methods` (plain)
and `AsyncMethods` (`async`), after the API methods, in file order, rendered by one function with `sync=` (DEC-018).
No `shortcuts.py`: the ROADMAP layout drops it. The bots need no change; with an empty `shortcuts` section `methods.py`
is byte-identical to before (the mixin docstring gains a sentence about shortcuts only when there are some). The target
types and the structs a shortcut builds join the module's type imports.

**Signature.** `self`, the object positional-only, then the method's parameters that are not in `fill`, with the
method's own annotations, defaults and order (required ones positional-or-keyword, `*`, the rest keyword-only — ROADMAP
"API rules" 2, DEC-017), so a new Bot API parameter reaches the shortcut by regenerating. The object is named after the
first target type in snake_case (`message`, `callback_query`; `[Message, InaccessibleMessage]` → `message`) and
annotated with the targets joined by `|`; a name equal to a parameter of the method (after renames) fails generation.
The return annotation is the method's.

**Body.** A plain value (one expression for every target, no `None` check) is passed inline: `chat_id=message.chat.id`,
`reply_parameters=ReplyParameters(message_id=message.message_id)`. Anything conditional — an optional field on the way,
a guard, a source missing on some union member — becomes a local named like the parameter, set to `None` and then
assigned under `if` (`if message.is_topic_message:`, `if message.direct_messages_topic is not None:`,
`if isinstance(message, Message):`). DEC-035 lets only optional parameters have such sources (a missing member, an
optional field on the way, a guard), so this `None` start is valid for the parameter's type. One fill path serves every
target, so targets differ only in which conditions apply; an `isinstance` check is added only when a branch covers
some of the targets. An optional struct field read through an optional field is an inline conditional expression, so
a struct can differ per target while every target has a value; such a parameter may be required
(`permissions: {struct: ChatPermissions, …}` on `[Message, CallbackQuery]`), so it is branched with `if isinstance` /
`else` and never starts at `None`. A struct assignment too long for one line is wrapped as `ruff format` does. The body ends with one call of the generated method,
every parameter by keyword in signature order (`return self.send_message(text=text, …)`, `return await …` in
`AsyncMethods`), so request building, `_drop_none`, uploads and errors stay in the API method. Lines are laid out as
`ruff format` does (as DEC-017); a line that cannot fit fails generation.

**Docstring.** The `doc` line; ``From ``message``:`` with one line per filled parameter naming its source
(`message.chat.id`, `… if message.is_topic_message`, `… for Message; None for InaccessibleMessage`); `Parameters:` with
the method's descriptions of the remaining parameters; a last line naming the called method and its docs link.

**Reason.** Shortcuts call `self.<method>`; inside the same class a type checker knows that method's signature with no
protocol or extra base class, and the import block and `_drop_none` already exist there. A separate mixin pair would
have to subclass `Methods` / `AsyncMethods` (or declare them as protocols), change the bots' bases and add a module and
a re-export entry, with no gain for the user, who sees only `bot.reply_to`. Locals assigned under `if` instead of long
conditional expressions keep lines short and narrow cleanly under pyright strict (checked on a rendered sample).

**Rejected.** A `shortcuts.py` mixin pair (above); reading the object's fields through `**kwargs` or `getattr` at
runtime (no static signature, unchecked); one call per `isinstance` branch (repeats the long argument list); naming a
union-target object after the union (`maybe_inaccessible_message`) or a fixed `obj` (less readable than the first
target's name).

→ The two mixins' docstrings differ in the example's `await` (DEC-128).

## DEC-037. `reply_to` and `answer_to`: `sendMessage` into a message's chat, topic and business connection — `active`

**Names.** `bot.reply_to(message, text, …)` sends a text message into the message's chat as a reply to it
(`reply_parameters=ReplyParameters(message_id=message.message_id)`, pyTelegramBotAPI's `reply_to`);
`bot.answer_to(message, text, …)` sends into the same place without replying (aiogram's `message.answer`). Neither is
a spec method name at 10.5. `answer_to` keeps `reply_parameters` as a keyword-only parameter, so a reply to another
message, a quote or `allow_sending_without_reply` stay possible; `reply_to` fills it, so a custom quote goes through
`answer_to(message, …, reply_parameters=ReplyParameters(message_id=…, quote=…))` or `send_message`.

**Fill** (both, checked against the 10.5 docs text of each `sendMessage` parameter and `Message` field):
- `chat_id` ← `chat.id` — "Chat the message belongs to".
- `message_thread_id` ← `message_thread_id` only if `is_topic_message`. The parameter is "for forum supergroups and
  private chats of bots with forum topic mode enabled only", and `is_topic_message` is "True, if the message is sent
  to a topic in a forum supergroup or a private chat with the bot". `Message.message_thread_id` is also set on replies
  in a non-forum group ("message thread"), where sending it back as a topic would be wrong, hence the guard.
- `direct_messages_topic_id` ← `direct_messages_topic.topic_id` — "required if the message is sent to a direct
  messages chat"; `None` (dropped) when the message has no such topic.
- `business_connection_id` ← `business_connection_id` — a message received through a business connection "belongs to
  a chat of the corresponding business account", so the answer must go out through the same connection; `None`
  otherwise.

`ephemeral_message_parameters`, `suggested_post_parameters` and the rest stay keyword-only parameters of the
method (DEC-034); the shortcuts guess nothing beyond where the message lives.

**Rejected.** `reply` / `answer` (read as methods of the message, which DEC-034 rules out, and `answer` is too close to
the `answer*` Bot API methods); one shortcut with a `quote: bool` flag (a hand-written option outside the fill grammar
and a second way to set `reply_parameters`); filling `message_thread_id` unguarded (wrong for reply threads of
non-forum groups).

## DEC-038. Edit and delete shortcuts on `Message | InaccessibleMessage`; `omit` for contradicting parameters — `active`

**Names.** `bot.edit_text(message, …)` (`editMessageText`), `bot.edit_caption(message, …)` (`editMessageCaption`),
`bot.edit_media(message, media, …)` (`editMessageMedia`), `bot.edit_reply_markup(message, …)`
(`editMessageReplyMarkup`) and `bot.delete(message)` (`deleteMessage`). None is a spec method name at 10.5. The
target is `[Message, InaccessibleMessage]`, so `callback_query.message` (`MaybeInaccessibleMessage`) passes without
narrowing: a button under a message older than 48 hours still edits or deletes it by chat and id. Return types stay the
methods' (`Message | Literal[True]` for the edits, `Literal[True]` for `delete`). `edit_text` has no positional
parameter: at 10.5 `text` is optional ("required if rich_message isn't specified"), so it is keyword-only like every
optional parameter (`bot.edit_text(cb.message, text="Done")`, DEC-034); `media` of `edit_media` is required and stays
positional.

**Fill** (checked against the 10.5 docs text): `chat_id` ← `chat.id` and `message_id` ← `message_id` on both members
(`InaccessibleMessage` has both, "Chat the message belonged to"); `business_connection_id` ← `business_connection_id`
for the four edits ("Unique identifier of the business connection on behalf of which the message to be edited was
sent"), `None` for `InaccessibleMessage`, which has no such field. `deleteMessage` takes no business connection, so
`delete` fills only the ids.

**`omit` (schema addition to DEC-035).** A shortcut may list optional parameters of its method in `omit: [...]`; they
leave the signature and the call (never sent), and the docstring says ``Not offered (never sent): …``. The edits omit
`inline_message_id`: it is the alternative to `chat_id` + `message_id` ("Required if chat_id and message_id are not
specified"), which the shortcuts always fill, so offering it would only allow a request Telegram rejects. Rules: the
names are docs names, unique, not also in `fill` (`overrides.py`); each is a parameter of the method and optional
(`shortcut_plans`). Only the filled parameters dropping out of the signature was not enough, because the contradicting
one is a different parameter; hand-editing the generated code is ruled out (AGENTS.md), and a generator rule keyed on
`inline_message_id` would hide a per-shortcut choice in code.

**Left to the generated methods.** Inline messages (a callback query from an inline message has `inline_message_id`
and no `message`): `bot.edit_message_text(inline_message_id=cb.inline_message_id, text=…)`. Deleting business
messages: `deleteBusinessMessages(business_connection_id, message_ids)`. Safe edits (ignoring "message is not
modified", `fallback=`) are stage 7.

**Rejected.** A target of `Message` only (every callback handler would need an `isinstance` before editing);
`MaybeInaccessibleMessage` as the target (an abstract type without fields, DEC-035 asks for its members); `text`
positional on `edit_text` (an exception to ROADMAP "API rules" 2, which DEC-034 leaves to the maintainer); one
`edit(message, text=…, caption=…, media=…)` dispatching to four methods (not one Bot API method per shortcut, and the
parameters of the four methods would mix).

→ Safe edits (`safe_edits=`, `fallback="send"` on `edit_text`) are in DEC-086.

## DEC-039. Query-answering shortcuts: `answer_callback`, `answer_inline`, `answer_shipping`, `answer_pre_checkout` — `active`

→ `answer_widget` (`answerWidgetQuery`) was approved by the maintainer (2026-12-07) as a stage 5 item; added in DEC-049.

**Names.** `bot.answer_callback(callback_query, *, text=…, show_alert=…, url=…, cache_time=…)`
(`answerCallbackQuery`), `bot.answer_inline(inline_query, results, *, …)` (`answerInlineQuery`),
`bot.answer_shipping(shipping_query, ok, *, shipping_options=…, error_message=…)` (`answerShippingQuery`) and
`bot.answer_pre_checkout(pre_checkout_query, ok, *, error_message=…)` (`answerPreCheckoutQuery`). The method name
without the `Query` suffix: the object already says it is a query, and the four stay distinct from the spec methods
(`answer_callback_query`, …), none of which they equal at 10.5. Each fills only the `*_query_id` parameter from the
query's `id` ("Unique identifier for the query to be answered" in all four methods, `id` "Unique identifier for this
query" in all four types). Everything else follows ROADMAP "API rules" 2 as generated: required `results` / `ok`
positional, optional ones keyword-only (`bot.answer_callback(cb, text="Done")`, `bot.answer_pre_checkout(q, True)`).
`error_message` ("Required if ok is False") stays optional as in the docs: the shortcuts add no checks the methods lack.

**Left to the generated methods.** `answerWebAppQuery` (the `web_app_query_id` arrives in a Web App's init data, not in
an update object), `answerGuestQuery` (`Message.guest_query_id` is optional, so it cannot fill a required parameter,
DEC-035) and `answerChatJoinRequestQuery` (`ChatJoinRequest.query_id` is optional, so it cannot fill the required
`chat_join_request_query_id`, DEC-035). `answerWidgetQuery` has an object
(`WidgetQuery.id`), but stage 4 lists only the four shortcuts above; a widget shortcut is a later backlog item if wanted,
under the same naming rule (`answer_widget`).

**Rejected.** `answer` alone, dispatching on the query type (not one Bot API method per shortcut, DEC-034, and the
methods' parameters differ); `answer_callback_query` and the like (the spec methods own those names, API rule 1);
`text` positional on `answer_callback` (optional at 10.5, an exception to API rule 2 that DEC-034 leaves to the
maintainer).

## DEC-040. Message actions: `forward`, `copy`, `pin`, `unpin`, `react` — `active`

**Names.** `bot.forward(message, chat_id, *, …)` (`forwardMessage`), `bot.copy(message, chat_id, *, …)`
(`copyMessage`), `bot.pin(message, *, disable_notification=…)` (`pinChatMessage`), `bot.unpin(message)`
(`unpinChatMessage`) and `bot.react(message, *, reaction=…, is_big=…)` (`setMessageReaction`). The verb alone, as
`delete` (DEC-038): the object says it is a message. None is a spec method name at 10.5 (those are `forward_message`,
`copy_message`, `pin_chat_message`, `unpin_chat_message`, `set_message_reaction`). The target is
`[Message, InaccessibleMessage]` like the edits, so `callback_query.message` passes without narrowing; every method
needs only the chat and the message id, which `InaccessibleMessage` has.

**Fill** (checked against the 10.5 docs text). For `forward` and `copy` the message is the *source*:
`from_chat_id` ← `chat.id` ("the chat where the original message was sent") and `message_id` ← `message_id`
("Message identifier in the chat specified in from_chat_id"). The destination `chat_id` is the method's first required
parameter and stays positional (`bot.forward(message, admin_chat_id)`); the destination's `message_thread_id` and
`direct_messages_topic_id` stay keyword-only and are not read from the message, which describes the source, not where
it goes. `pin` and `unpin` fill `chat_id` ← `chat.id`, `message_id` ← `message_id` and `business_connection_id` ←
`business_connection_id` ("on behalf of which the message will be pinned / unpinned"; `None` for
`InaccessibleMessage`). `unpinChatMessage.message_id` is optional ("If not specified, the most recent pinned message
… will be unpinned"); the shortcut always sends it, so it unpins the given message; unpinning the latest pinned one
stays `bot.unpin_chat_message(chat_id)`. `react` fills `chat_id` and `message_id`; `setMessageReaction` takes no
business connection at 10.5.

**`reaction` is keyword-only.** It is optional at 10.5 (an empty or missing list removes the bot's reaction), so
`bot.react(message, reaction=[ReactionTypeEmoji(emoji="👍")])` per ROADMAP "API rules" 2; making it positional is an
exception DEC-034 leaves to the maintainer. A one-emoji convenience (`react(message, "👍")`) would be a hand-written
option outside the fill grammar and is not added.

**Rejected.** `forward_to` / `copy_to` (the destination is already the first positional argument, and `reply_to` /
`answer_to` read the chat from the message, so `_to` would suggest the wrong direction); a `Message`-only target (see
DEC-038); filling the destination topic from the source message (it belongs to the source chat).

## DEC-041. Dispatcher: one `on_<kind>` per `Update` field, handler kind checked at registration, first match wins — `active`

Maintainer decision (2026-12-07), for stage 5.

→ The generated module (`_generated/handlers.py`), the registry (`tgforge.dispatcher`) and the registration checks are
in DEC-052.

**Decorators.** `@bot.on_<kind>(...)` for every kind of DEC-019 (`on_message`, `on_edited_message`,
`on_callback_query`, `on_widget_query`, …), with identical names on `Bot`, `AsyncBot` and `Router`. The name is the
`Update` field name, never a shorter alias: `on_callback_query`, not `on_callback` (ROADMAP "API rules" 1; the old
ROADMAP wording is corrected). The decorators are generated from the `Update` fields like `updates.py`, so a new kind
gets its decorator by regenerating, and each is typed with its payload: `on_message` takes a handler of `Message`.
Filters are keyword arguments of the decorator (DEC-042). Registration members are plain methods on both bots (they
do no I/O); DEC-031's "every public member of `AsyncBot` is a coroutine function" check exempts them by an explicit list.

**Handler.** The handler receives the update's payload (`def h(message)`), not the `Update`. `ctx` as an optional
second argument is stage 6 (ROADMAP "API rules" 8); until then a handler that needs more than one positional argument
is rejected at registration.

**Handler kind.** `Bot` accepts only plain `def` handlers, `AsyncBot` only `async def` ones (likewise middleware and
error handlers). The wrong kind raises `TypeError` when the decorator runs, naming the handler and the expected kind,
not when an update arrives. A `Router` does not know its flavour; its handlers are checked when it is included into a
bot, still before any update is dispatched.

**Matching.** Handlers of a kind are tried in registration order; the first whose filters all pass handles the update
and no other handler is tried. Different filter arguments of one decorator combine with AND; a list value of one filter
means OR (`chat_type=["private", "group"]`). An update without a kind (DEC-019, DEC-029) or without a matching handler
is skipped (logged at `DEBUG`); middleware still sees it (DEC-043).

**Reason.** One decorator per Bot API field is what an agent can derive from the docs without guessing; the
registration-time kind check turns the most common async mistake (a coroutine that is never awaited, or a blocking
call in the event loop) into an immediate error; first-match keeps behaviour predictable (pyTelegramBotAPI's model).

**Rejected.** `on_callback` / `on_inline` aliases (two names for one thing, not Bot API names); accepting both kinds on
both bots (a sync handler would block `AsyncBot`'s loop, an async one on `Bot` needs a hidden event loop); checking the
kind at dispatch (the error would appear only when the first such update arrives); running every matching handler
(order-dependent side effects, and one update answered twice).

→ `Router` and `include` (the router's mixin, include-time kind checks, order, closed routers) are in DEC-058.
→ `ctx` as an optional extra positional argument of handlers, middleware and `on_error` is in DEC-067.
→ Album parts are collected and handled once, matching only when every part passes (DEC-089).

## DEC-042. Filters v1: `commands`, `chat_type`, `content`, `func`, `data`, `prefix`, `admin_only` — `active`

Maintainer decision (2026-12-07).

**Set.** Stage 5 ships exactly these decorator arguments:
- `commands=` — bot commands of a message (`"start"` or a list), `/start@<bot username>` included, other bots'
  commands excluded;
- `chat_type=` — the `Chat.type` values (`ChatType` of `enums.py`) of the chat the update belongs to;
- `content=` — the content of a message (`"text"`, `"photo"`, …), names taken from `Message` fields;
- `func=` — any callable taking the payload and returning a truth value (a plain `def` on `Bot`, `def` or
  `async def` on `AsyncBot` is settled by its item: DEC-052, both kinds on `AsyncBot`);
- `data=` and `prefix=` — the callback data of a callback query, exact match and string prefix;
- `admin_only=` — the author of the update is an administrator or the creator of the chat (a `getChatMember` call).
Each decorator accepts only the filters that make sense for its payload type; that per-kind list is generated, so a
wrong filter is a `TypeError` from the signature and an IDE error. `state=` is stage 6 (ROADMAP "API rules" 7) and
typed callback data (`data=("del", order_id)`) stage 7.

**Deferred, not rejected.** `text=` and `regexp=` are not in v1: `func=lambda m: m.text == "hi"` covers them. They may
be added later as additive arguments without breaking anything.

**Reason.** A small, closed set keeps the generated signatures readable and every filter tested; `func=` is the escape
hatch for the rest.

**Rejected.** Filter objects (`F`, `Command`; ROADMAP "API rules" 7); one decorator signature with every filter for
every kind (a meaningless `data=` on `on_message` would be accepted silently).

→ `text=` and `regexp=` moved into v1 by DEC-050.
→ The filter engine, `chat_type=` and `content=` (per-kind tables, `MessageContent`) are in DEC-053.
→ `commands=` (matching, case rules, the cached `get_me()`) is in DEC-054.
→ `admin_only=` (private chats, anonymous admins, no cache, errors) is in DEC-057.
→ `state=` (names, `""` no state, `"*"` any state) is in DEC-069.
→ Typed callback data is dropped from stage 7; callback data stays a string (DEC-096).

## DEC-043. Middleware wraps every update: `@bot.middleware` with `call_next` — `active`

Maintainer decision (2026-12-07).

**Rule.** `@bot.middleware` registers a wrap-around function that receives the `Update` and a `call_next` that runs
the rest of the chain (the next middleware, then handler matching and the handler). It sees every update, including
kind-less ones and those no handler matches; it may skip an update (not calling `call_next`), time it, log it, or
catch around it. Middleware runs in registration order, the first registered outermost. Its kind follows the bot
(DEC-041): `def` on `Bot`, `async def` with `await call_next()` on `AsyncBot`. An exception escaping a middleware goes
to the error handler like a handler's (DEC-044). Middleware is bot-level; routers carry handlers only in stage 5.

**Reason.** One wrap-around form covers before, after and skip without separate pre/post hooks, and is the shape
people know from web frameworks and aiogram's outer middleware.

**Rejected.** Separate `before_update` / `after_update` hooks (no way to time or skip with one function); middleware
that may replace the update object (decoded types are frozen; changing what a handler sees belongs to `ctx`, stage 6).

→ Registration, `call_next` and the checks are in DEC-059.
→ Middleware may take `ctx` as an optional third positional argument (DEC-067).

## DEC-044. Errors: `@bot.on_error(error, update)`; default log and continue; `UndecodableUpdate` — `active`

Maintainer decision (2026-12-07). Replaces the private hook of DEC-029 (`_on_undecodable_update`); per-update decoding
of DEC-029 stands.

**Rule.** `@bot.on_error` registers one handler called with `(error, update)` for an exception escaping a handler, a
filter or a middleware. Without one, the error is logged with its traceback on the `tgforge` dispatcher logger (token
redacted, DEC-032) and dispatching continues with the next update. An exception raised by the error handler itself is
logged and contained. `BaseException` that is not an `Exception` (`KeyboardInterrupt`, `SystemExit`) is never caught.

**`UndecodableUpdate`.** An update that cannot be decoded (DEC-029; also a webhook body) reaches the error handler as an
`UndecodableUpdate` exception carrying the raw payload and chaining the `msgspec` error; `update` is the kind-less
`Update(update_id=…)`, or `None` when the `update_id` could not be read. Without an error handler it is logged as in
DEC-029, never silently dropped. The synchronous `_parse` collects these for the dispatcher, which reports them after
the batch, so `AsyncBot` can await its error handler.

**Reason.** One place for failures keeps the bot alive by default and still lets the author alert or reply; routing
undecodable updates there makes them visible without a second public hook.

**Rejected.** Stopping the bot on a handler error (one bad update would take the bot down); a separate
`on_undecodable` decorator (a second error channel for a rare case); several error handlers with filters (not needed
for v1; `isinstance` inside the one handler does it).

→ Registration, where errors are caught, logging and how `UndecodableUpdate` reaches the dispatcher are in DEC-060.

## DEC-045. Requests that failed before they were sent are retried; nothing else is — `active`

Maintainer decision (2026-12-07). Replaces the "No automatic retry" part of DEC-023 for this one case; retry on
`retry_after`, backoff on 5xx and the rate-limit queue for ordinary calls stay stage 7.

**Rule.** For every API call (generated methods, shortcuts, `call()`, `getUpdates`), a request that failed **before
it reached the server** is retried with backoff, a bounded number of times: connection refused or reset while
connecting, connect timeout, pool timeout (no connection became free), DNS resolution failure — in `httpx` terms
`ConnectError`, `ConnectTimeout` and `PoolTimeout`. Such a request was never sent, so a retry cannot duplicate a
message. Never retried: read and write timeouts, a connection dropped mid-request or mid-response, protocol errors,
any answer from Telegram (`TelegramError`) and `BadResponse` — the request may have been processed. The retry reuses
the already built request body (DEC-025: streams are read once). The number of attempts and the backoff are
configured on the bot and can be switched off; after the last attempt the usual `NetworkError` / `TimedOut` is
raised. The docs list exactly which errors are retried.

**Reason.** Connection failures are the most common transient error and are safe to repeat; anything later is not,
since Telegram may already have sent the message.

**Rejected.** Retrying every `NetworkError` (a read timeout after a sent `sendMessage` would post it twice); leaving
all retries to the caller (every bot would rewrite the same loop for a safe case); retrying in a custom `httpx`
transport (`httpx`'s own `retries=` covers only connect errors of some backends and is not configurable per error).

→ A `TooManyRequests` answer is retried after `retry_after` too (DEC-085).
→ Backoff on 5xx for ordinary calls is dropped: a 5xx may follow an executed call (DEC-085).

## DEC-046. Long polling: `run_polling()` / `stop_polling()`, computed `allowed_updates`, retry, stop on 401/409 — `active`

Maintainer decision (2026-12-07).

**API.** `bot.run_polling(...)` (awaited on `AsyncBot`) loops `getUpdates` with a long-poll `timeout` and the offset,
dispatching each update; it returns after `bot.stop_polling()` (a plain method on both bots, callable from a handler,
another thread or task) or `KeyboardInterrupt`, with a graceful shutdown (DEC-047).

**`allowed_updates`.** Computed from the registered handlers' kinds (routers included) unless given explicitly. With
no handler for a kind Telegram does not send it, which also makes opt-in kinds (`chat_member`, `message_reaction`, …)
work as soon as a handler exists.

**Failures.** Network errors (`NetworkError`, `TimedOut`, `BadResponse`), `ServerError` (5xx) and `TooManyRequests`
are retried with capped exponential backoff, honouring `retry_after` exactly; the backoff resets after a successful
call. `getUpdates` with the same offset is safe to repeat, so polling retries more than DEC-045 allows for other
calls. `Unauthorized` (401, wrong or revoked token) and `Conflict` (409: another `getUpdates` instance or an active
webhook) stop polling by raising that error from `run_polling`; its hint says what to do.

**Reason.** Polling must survive network blips forever but must not loop on errors that only a human can fix.

**Rejected.** Fixed `allowed_updates` defaults (opt-in kinds silently missing); deleting an active webhook
automatically (it may belong to another deployment); retrying 401/409 (would spin forever, or fight another instance).

→ Defaults, the backoff numbers, what else stops polling and how `stop_polling()` lands are in DEC-062.

## DEC-047. Concurrency: `workers=2` by default; graceful shutdown waits for in-flight handlers — `active`

Maintainer decision (2026-12-07).

**Rule.** Updates are handled concurrently, at most `workers` at a time (default 2, like pyTelegramBotAPI's
`num_threads`; `workers=1` is strictly sequential), a parameter of `run_polling` and `run_webhook`. `Bot` runs handlers
in a thread pool; `AsyncBot` runs them as tasks bounded by a semaphore. When all workers are busy, fetching waits
(no unbounded queue). With `workers > 1` the order of handling updates of one chat is not guaranteed; the docs say so.
`process_update` (DEC-048) handles one update in the caller's own thread or task.

**Graceful shutdown.** On `stop_polling()` / `KeyboardInterrupt` / server stop, no new updates are taken, in-flight
handlers run to completion, and for polling the offset of the handled updates is confirmed with a final `getUpdates`
(`timeout=0`), so they are not delivered again.

**Reason.** One slow handler must not stall the bot, but unbounded concurrency surprises people with rate limits and
shared state; 2 is a safe default that still shows concurrency early.

**Rejected.** Sequential by default (one slow API call blocks everyone); unbounded tasks (no backpressure); per-chat
ordering queues in v1 (more machinery than the default needs; may come later).

→ Updates of one state key are not interleaved: a per-key in-process lock (DEC-072).
→ Graceful shutdown also flushes pending albums (DEC-089) and waits for background work (DEC-094).

## DEC-048. Webhook: `process_update` + secret-token check, and a stdlib `run_webhook` — `active`

Maintainer decision (2026-12-07). Moves `bot.run_webhook(url=…)` from the ROADMAP "Later" list into stage 5.

**Building blocks.** `bot.process_update(data)` (awaited on `AsyncBot`) takes the raw body bytes, a decoded `dict` or an
`Update` and dispatches it through middleware, handlers and the error handler; an undecodable body becomes
`UndecodableUpdate` (DEC-044). A secret-token helper compares the `X-Telegram-Bot-Api-Secret-Token` header with the
expected value in constant time. Together they plug the bot into any framework (FastAPI, Flask, aiohttp).

**Built-in server.** `bot.run_webhook(url=…, …)` uses the standard library only, no new runtime dependency: `Bot` serves
with `http.server.ThreadingHTTPServer`, `AsyncBot` with `asyncio` streams and a minimal HTTP/1.1 POST handler. It
calls `setWebhook` with `secret_token` (generated when not given) and the computed `allowed_updates` (DEC-046), checks
the secret on every request, accepts an optional `ssl.SSLContext`, and is meant to run behind a reverse proxy.
Shutdown follows DEC-047.

**Reason.** Most small bots want a one-line webhook; most production setups already have a web framework. Offering
both covers them without making `aiohttp` or another server a dependency of every install.

**Rejected.** Building blocks only (every user writes the same server); depending on `aiohttp` / `starlette`
(DEC-003: the runtime dependencies are `httpx` and `msgspec`); a full HTTP server implementation (only one POST endpoint is needed).

→ `process_update`, the decoding of bodies and `tgforge.webhook.check_secret_token` are in DEC-064; `run_webhook` is
in DEC-065.
Amended by DEC-168: `process_update` (and so `run_webhook`) skips an update whose `update_id` it took before.

## DEC-049. `answer_widget`: `answerWidgetQuery` on a `WidgetQuery` or `SharedWidgetQuery` — `active`

Maintainer approval (2026-12-07), naming per DEC-039.

**Name and signature.** `bot.answer_widget(widget_query, *, data=…)` (`answerWidgetQuery`): the method name without
the `Query` suffix, like the other query answers; it is not a spec method name at 10.5 (that is
`answer_widget_query`). `data` is optional at 10.5 ("Data to be returned to the widget, 0-1024 bytes"), so it stays
keyword-only as generated (ROADMAP "API rules" 2, DEC-034); nothing else is offered or omitted.

**Fill** (checked against the 10.5 docs text).

| Parameter | Source | Docs |
| --- | --- | --- |
| `widget_query_id` | `id` (`WidgetQuery` and `SharedWidgetQuery`) | parameter: "Unique identifier for the query to be answered"; field (both types): "Unique identifier for this query" |

**Why the target is `[WidgetQuery, SharedWidgetQuery]`.** Both are objects the bot receives
(`Update.widget_query`, `Update.shared_widget_query`), both descriptions say "Use answerWidgetQuery to answer the
query", and both have a required `id`, so it can fill the required parameter (DEC-035). A list target follows the
`[Message, InaccessibleMessage]` precedent (DEC-038): one shortcut answers either query without narrowing. The query
is answered the same way wherever the widget sits (a chat message, an inline message or a forwarded shared widget),
so `chat`, `message_id`, `inline_message_id` and `widget_id` play no part.

**`data` is not filled.** `WidgetQuery.data` / `SharedWidgetQuery.data` ("Data of the query, 1-64 bytes") is what the widget sent to the bot;
the method's `data` is the bot's answer to the widget. Same name, opposite directions: filling one from the other
would echo the query back, so the answer's `data` stays the caller's argument.

**Rejected.** `answer_widget_query` (the spec method owns the name, API rule 1); a separate `answer_shared_widget`
(same method, same fill); `data` positional (optional at 10.5,
an exception DEC-034 leaves to the maintainer).

## DEC-050. `text=` and `regexp=` filters are in v1 — `active`

Maintainer decision (2026-12-07). Reverses the deferral of `text=` and `regexp=` in DEC-042; the rest of DEC-042 stands.

**Set.** Two more decorator arguments in stage 5, on the decorators whose payload has a text:
- `text=` — exact match of the message text; a `str`, or a list of them meaning OR (DEC-041);
- `regexp=` — `re.search` on the message text with a `str` pattern or a compiled `re.Pattern`; a list means OR.
A message with neither text nor caption (a sticker) never matches either filter.
They combine with the other filters by AND.

**Left to the item's own DEC entry.** Whether the caption of a media message is matched too, regexp flags for a `str`
pattern, and which decorators accept the filters. Stage 5 backlog: item "`text=` and `regexp=`".

**Reason.** Matching a literal or a pattern is the most common handler filter; `func=lambda m: m.text == "hi"` works
but hides the intent from readers and from agents (ROADMAP goals 3 and 4). Both are additive arguments, so they cost
nothing later and nothing now beyond one tested matcher each.

**Rejected.** Keeping them deferred (DEC-042): every bot would repeat the same lambdas.

→ Captions, `str` pattern flags and the decorators that take them are settled in DEC-055.

## DEC-051. Optional parameters are keyword-only everywhere, shortcuts included — `replaced by DEC-161`

Maintainer decision (2026-12-07). Confirms ROADMAP "API rules" 2 and DEC-034, and closes the exception DEC-034 left
open.

**Rule.** Required parameters are positional, every optional parameter is keyword-only, in generated methods and in
shortcuts alike, including the main optional argument of a shortcut (`bot.answer_callback(callback_query, text="Done")`,
`bot.react(message, reaction=...)`). There is no option to make an optional parameter positional.

**Reason.** Telegram inserts new optional parameters in the middle of a method's list, and tgforge keeps the order of
the spec. A positional optional argument would silently change meaning after a Bot API upgrade; keyword-only ones
cannot.

**Rejected.** All optional parameters positional (shifts on upgrade); the main argument of a shortcut positional
(the same risk for one argument, and two spellings of the rule); a fixed order of our own, to make positional calls
safe (it would mean appending new parameters forever and diverging from the docs).

→ Superseded by DEC-161 (2026-12-11): the address part, then the content part, by names; the rest keyword-only.

## DEC-052. Dispatch core: `_generated/handlers.py`, a registry in `tgforge.dispatcher`, `func=` kinds — `active`

Implements DEC-041 for stage 5 (backlog item "Dispatch core"); filters other than `func=` come with their own items.

**Generated decorators: `_generated/handlers.py`.** One generator path (`_handlers_class(..., sync=...)`, like
`methods.py`, DEC-018) renders two mixins, `Handlers` (subclassed by `Bot`) and `AsyncHandlers` (by `AsyncBot`), with
one `on_<kind>` per update kind of DEC-019 in docs order: `@bot.on_message()`, `@bot.on_callback_query()`, …. Each is a
plain method (both bots, DEC-031 exempts them by an explicit list in the identical-API test) with keyword-only filters
(DEC-051), today only `func: Callable[[<Payload>], object] | None = None`, returning
`Callable[[_<Payload>Handler], _<Payload>Handler]`: a private `TypeVar` per payload type, bound to
`Callable[[<Payload>], object]` in `Handlers` and `Callable[[<Payload>], Awaitable[object]]` in `AsyncHandlers`, so the
decorated function keeps its own type and a type checker sees the payload type in the handler. The body is one call,
`return self._register("<kind>", func=func)`; `_register` is abstract in the mixins like `_call` in `methods.py`. The
module is rendered only when the spec has `Update` (as `updates.py`); a spec type named like a name of the module, or a
Bot API method whose Python name equals a decorator name, fails generation; so does a shortcut named like a decorator.
The decorator always takes parentheses: a bare `@bot.on_message` is a `TypeError` from the signature (one positional
parameter, `self`); accepting both forms needs overloads per decorator for little gain.

**Hand-written registry: `src/tgforge/dispatcher.py`.** `_Dispatcher` keeps `kind → [handler, …]` per bot instance
(created in `_BotCore.__init__` through `super().__init__()`; MRO `Bot(_BotCore, _SyncDispatcher, Methods, Handlers)`
and `AsyncBot(_BotCore, _AsyncDispatcher, AsyncMethods, AsyncHandlers)`). `_register` checks the filters when the
decorator is called and returns the function that checks and appends the handler when it is applied. `_dispatch(update)`
(awaited on `AsyncBot`, private until `run_polling` / `process_update` call it) takes the kind and payload from
`update_kind_payload`, tries the handlers of that kind in registration order, runs the first whose filters pass with the
payload and returns whether one ran. A kind-less update and an update no handler matches are skipped with a `DEBUG`
record on the `tgforge.dispatcher` logger (`update <id> has no kind known to this version, skipped`,
`update <id> (<kind>) matched no handler, skipped`). Exceptions from handlers and filters propagate for now; DEC-044's
`on_error` item routes them. The module is not a public submodule (DEC-033): users reach it only through the bots.

**Registration checks** (all `TypeError` when the decorator runs, naming the callable by `__qualname__`):
- handler kind: `Bot` rejects an `async def` handler, `AsyncBot` a plain `def` one. "Async" is
  `inspect.iscoroutinefunction` of the callable (it sees through `functools.partial`) or of its class's `__call__`
  (callable objects).
- arity: the handler has exactly one positional parameter (positional-only or positional-or-keyword, with or without a
  default), no `*args`, and no required keyword-only parameter. A second positional parameter is rejected even with a
  default: it is reserved for `ctx` (stage 6, ROADMAP "API rules" 8), which will be passed when declared. A callable
  without a readable signature (some builtins) is accepted.
- `func=` must be callable; checked when `on_<kind>(func=…)` is called, before any handler.

**`func=` kinds.** On `Bot`, `func=` must be a plain `def`: an `async def` is rejected at registration (its call
returns a coroutine, which is always true, so the filter would pass every update and the coroutine would never be
awaited); a plain callable that still returns an awaitable (`lambda m: check(m)` with an `async def check`) raises
`TypeError` at dispatch, after closing the coroutine. A handler on `Bot` that returns an awaitable is treated the same.
On `AsyncBot`, `func=` may be a plain `def` or an `async def`: an awaitable result is awaited, then tested for truth.
Async filters are where an async bot does I/O (a database, a cache) to decide; refusing them would push that check into
the handler and lose first-match fall-through to the next handler. A sync `func=` on `AsyncBot` is accepted like any
sync code the user calls inside an async handler: it must not block. The annotation is `Callable[[Payload], object]` on
both bots (it admits coroutine functions too), so the parameters stay identical (DEC-031); the runtime check is what
rejects an `async def` on `Bot`.

**Reason.** Decorators generated from `Update` follow every Bot API release with no hand edits (DEC-041); `TypeVar`
returns keep handlers fully typed for agents and IDEs. A per-kind registry makes dispatch a dictionary lookup plus the
handlers of one kind. Checking kind and arity at decoration turns the usual mistakes into an error at import time.

**Rejected.** Hand-written decorators (drift from the spec); one flavour-neutral mixin typed `Callable[[Payload], Any]`
(an `async def` handler on `Bot` would type-check silently, and the decorated function would lose its type); returning
`Callable[[Payload], object]` instead of a `TypeVar` (the decorated name would lose its signature); the registry in
`bot.py` (the router, middleware and polling items extend it; `bot.py` is the transport); a public `dispatch()` now
(DEC-046 / DEC-048 define the public entry points); accepting a second positional parameter with a default (stage 6
would start passing `ctx` to it and change its meaning); rejecting `async def` filters on `AsyncBot` (above).

→ A third mixin, `RouterHandlers`, renders the same decorators for `Router` (DEC-058); `include` joins the plain
registration members of DEC-031's identical-API test.

→ The second positional parameter is now `ctx`, passed when declared (DEC-067).

## DEC-053. Filter engine, `chat_type=` and `content=`: generated per-kind tables, builders in `tgforge.filters` — `active`

Implements DEC-041's AND / OR and the first two payload filters of DEC-042 (backlog item "Filter engine and payload
filters"); `commands=`, `text=` / `regexp=`, `data=` / `prefix=` and `admin_only=` plug into the same engine in their
own items.

**Engine: `src/tgforge/filters.py`** (internal like `tgforge.dispatcher`, DEC-033; the ROADMAP layout's `filters.py`).
Each filter has a builder registered under its argument name; the registry's order is the check order. When
`on_<kind>(...)` is called, `_register` calls `build_checks`: a filter the kind does not take is a `TypeError`
(the signature already rejects it; the check guards `Router` and direct `_register` calls), `None` means not given,
and every given filter becomes one `Check(name, test)`. A handler stores its checks and runs only if all pass, tried in
order up to the first that fails (AND). A check returns a truth value or, for `func=` on `AsyncBot` and later I/O
filters, an awaitable: `AsyncBot` awaits it, `Bot` raises `TypeError` as DEC-052 already does for `func=`. Builders get
the bot (`Owner`: today only `_is_async`), the kind and the value, so `commands=` (the bot's username) and
`admin_only=` (`getChatMember`) need no change to the engine. Check order: `chat_type`, `content`, then `func` last, so
the user's callable (which may do I/O) only sees payloads the cheap filters let through; later items insert their
filters before `func`.

**Values.** A string filter takes one `str` or a non-empty sequence of `str` (a list or tuple; OR); `bytes`, sets and
other types are a `TypeError`, an empty list a `ValueError` (it would match nothing, surely a bug: leave the filter out
to match all), a value outside the annotation's `Literal` (`chat_type="privat"`) a `ValueError` — all when the
decorator is called. The annotation is `Alias | Sequence[Alias] | None`.

**`chat_type=`: where each payload carries its chat** (generated, `chat_type_plans` in the generator). Sources of a
payload type, in this order: a field `chat` of type `Chat` → `chat.type`; a field `message` whose type, or every member
of whose union, has such a `chat` → `message.chat.type` (`CallbackQuery`: `InaccessibleMessage` carries its chat too);
a field `chat_type` with a closed value list → `chat_type` (`InlineQuery`). The first source whose value is not `None`
decides; no value (a callback query from an inline message) never matches. Other chats of a payload (`voter_chat` of
`PollAnswer`, `actor_chat` of `MessageReactionUpdated`, `user_chat_id` of `BusinessConnection`) are not the chat the
update belongs to and play no part. The annotation is the enum alias of a source whose values include all the others'
(otherwise generation fails): `ChatType` for `Chat.type`, `InlineQueryChatType` for inline queries — so
`chat_type="sender"` (the docs' value for a private chat with the inline query sender) is accepted there and matched
exactly; no value is translated. `WidgetQuery` has both `chat` (widget in a chat message) and `chat_type` (widget in an
inline message), so `on_widget_query` tries `chat.type`, then `chat_type`, annotated `WidgetQueryChatType`.

**`content=`: `MessageContent` in `enums.py`.** A `Literal` of the `Message` fields that are a content, in docs order:
every field from `text` on except a closed list of fields that modify a content (`entities`, `link_preview_options`,
`suggested_post_info`, `effect_id`, `caption`, `caption_entities`, `show_caption_above_media`, `has_media_spoiler`,
`reply_markup`; `NOT_CONTENT_FIELDS` in the generator). It covers media (`photo`, `sticker`, …), `poll`, `location`, …
and service messages (`new_chat_members`, `pinned_message`, …), 81 values at 10.5. A message has the content `x` when
its field `x` is not `None`; a list matches any. Only the decorators whose payload is `Message` take it (a callback
query is not filtered by the content of its message: `func=` does that). The fields before `text` describe the message
(sender, chat, reply, forward), not its content. A new `Message` field after `text` becomes a value when regenerated —
right for new media and service messages, which is what Telegram adds; a new modifier field shows up in the reviewed
diff of `enums.py` and is added to `NOT_CONTENT_FIELDS`; a name of that list missing from the spec fails generation.
`MessageContent` is public through `tgforge.enums` (DEC-033) for typing handler code; its name follows
`<Owner><Field>` and a clash with a spec type or alias fails generation.

**Generated per-kind tables** (in `_generated/handlers.py`, not in its `__all__`): `KIND_FILTERS` (kind → filters of
its decorator, in signature order), `CHAT_TYPE_PATHS` (kind → attribute paths) and `CHAT_TYPE_VALUES` (kind → accepted
values, `get_args` of the alias). The decorator passes each of its filters by name to `_register`. At 10.5:

| Decorators | Filters |
| --- | --- |
| `on_message`, `on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message` | `chat_type` (`chat.type`), `content`, `func` |
| `on_deleted_business_messages`, `on_message_reaction`, `on_message_reaction_count`, `on_my_chat_member`, `on_chat_member`, `on_chat_join_request`, `on_chat_boost`, `on_removed_chat_boost`, `on_stopped_message_generation` | `chat_type` (`chat.type`), `func` |
| `on_callback_query` | `chat_type` (`message.chat.type`), `func` |
| `on_inline_query` | `chat_type` (`chat_type`, `InlineQueryChatType`), `func` |
| `on_widget_query` | `chat_type` (`chat.type`, then `chat_type`; `WidgetQueryChatType`), `func` |
| `on_business_connection`, `on_chosen_inline_result`, `on_shared_widget_query`, `on_shipping_query`, `on_pre_checkout_query`, `on_purchased_paid_media`, `on_poll`, `on_poll_answer`, `on_managed_bot`, `on_subscription` | `func` |

**Reason.** Tables generated from the spec keep each decorator's filters in step with the payload types, so a new kind
or a new chat-carrying field needs no hand edit (DEC-042); builders keyed by name let each later filter be one function
with its tests. Exact matching against the field's own value list keeps `chat_type=` a plain reading of the docs.

**Rejected.** Mapping inline `"sender"` to `"private"` (a value the docs keep distinct; `chat_type=["sender",
"private"]` says it); `chat_type` from `PollAnswer.voter_chat` or `MessageReactionUpdated.actor_chat` (they are who
acted, not where); `content=` on `on_callback_query` (filters the message, not the query); content values for the
modifier fields (`caption` would match any captioned media; `func=` covers it, and `text=` matching captions is
DEC-050's item); an empty list meaning "match nothing" silently; a hand-written per-kind filter table (drifts from the
spec); the content list in `overrides.yaml` (a second schema for one closed list the generator already checks).

→ `commands=` joins the `Message` decorators (after `content=`, before `func=`) in DEC-054.
→ `text=` and `regexp=` join them (after `commands=`, before `func=`) in DEC-055.
→ `data=` and `prefix=` join `on_callback_query` (after `chat_type=`, before `func=`) in DEC-056.
→ `admin_only=` joins the `Message` decorators and `on_callback_query` (last before `func=`), and builders may return
`None` for a value that filters nothing (`admin_only=False`), in DEC-057.

## DEC-054. `commands=`: the text's leading command entity, case-insensitive, one lazy cached `get_me()` — `active`

Implements `commands=` of DEC-042 (backlog item "`commands=`") on the engine of DEC-053.

**Match.** A message matches when its `text` has a `bot_command` entity at offset 0 (Telegram's own parse; a `/start`
that Telegram did not mark, or a command later in the text, does not match) whose command, without the `/` and the
`@<username>` part, is one of the values. The entity is cut from the text by its UTF-16 offset and length (the entity
units). `/start payload` matches `start`; the payload is the handler's to read. Without `@`, the command is for this bot
(in a group Telegram only delivers it to bots that may see it). With `@name`, it matches only when `name` is one of the
bot's usernames: `username` and `active_usernames` of `get_me()` (a bot may own several collectible usernames). A
command for another bot never matches, so the next handler is tried.

**Case.** Values are validated as `setMyCommands` takes commands: 1-32 lowercase English letters, digits and underscores
(`ValueError` otherwise, when the decorator is called). A leading `/` is a `ValueError` naming the fixed value
(`commands="start"`), and so is an `@` (the bot recognises its own username). The incoming command and username are
compared ignoring case: clients send `/START` or `/start@Order_Desk_Bot` as typed, Telegram usernames ignore case, and
a lowercase value cannot be meant to exclude them.

**Text only, not captions.** A command is a text message (the command menu and `/` hints send text). pyTelegramBotAPI
and python-telegram-bot's `CommandHandler` also look only at the text; a captioned photo with `/start` is reachable
with `content="photo"` and `func=` reading `caption_entities`. Whether `text=` / `regexp=` look at captions stays with
their own item (DEC-050); this choice does not bind it.

**`get_me()`: lazy, once, only when needed.** The usernames come from one `get_me()` per bot, made the first time a
command naming a bot (`/cmd@name`) reaches a `commands=` check whose command matches, and cached on the bot for its
lifetime. A bot that never sees `@`-addressed commands never calls it, registration does no I/O (DEC-041), and no run
entry point (polling, webhook, `process_update`) has to remember to prime it. Concurrent first checks share one call
(`threading.Lock` on `Bot`, `asyncio.Lock` on `AsyncBot`, DEC-047). A failed `get_me()` is not cached: the error
propagates from the filter (DEC-044 routes it) and the next such command retries. A username change while the bot runs
is not noticed until restart. On `AsyncBot` the check returns a bool when it can decide without the usernames or they
are cached, and an awaitable only for the first `@`-addressed match; `Bot` calls `get_me()` synchronously. Builders reach
it through `Owner._bot_usernames()`, implemented by the two dispatchers.

**Where.** On the decorators whose payload is `Message` (the same as `content=`: `on_message`, `on_edited_message`,
`on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message`),
annotated `str | Sequence[str] | None`, keyword-only (DEC-051), checked after `content=` and before `func=`.

**Rejected.** Matching captions (above); `get_me()` at registration (I/O in a decorator, and a network failure at
import time) or at run start only (`_dispatch` / `process_update` used without polling would have no username);
case-sensitive matching of the text (`/Start` typed by a user would silently miss); accepting `"/start"` and stripping
the `/` (two spellings for one value); prefix matching that accepts `/starter` for `start`; a `Command` filter object
with options (DEC-042: filters are decorator arguments; `func=` covers the rest).

→ `text=` / `regexp=` also match the text only, for their own reasons: DEC-055.

## DEC-055. `text=` and `regexp=`: the message text only, a `str` pattern with no flags, the `Message` decorators — `active`

Implements DEC-050 (backlog item "`text=` and `regexp=`") on the engine of DEC-053 and settles what DEC-050 left open.

**Match.** `text=` passes when `Message.text` equals one of the values exactly: case, whitespace and Unicode form count,
nothing is stripped or folded (`text="Yes"` does not match `"yes"` or `"Yes "`; `regexp="(?i)^yes$"` does). `regexp=`
passes when `re.search` of one of the patterns finds a match anywhere in the text (anchors such as `^` and `$`
belong in the pattern). A message without `text` never matches either filter, whatever the pattern (`regexp=".*"` and
`regexp=""` do not match a sticker). Neither filter reads entities or calls the API.

**Text only, not captions** — the same choice as `commands=` (DEC-054), for its own reasons: a filter named `text=`
reading `caption` would make `text="Yes"` fire on a photo captioned "Yes", which the handler (written for text) does not
expect; python-telegram-bot (`filters.Regex` vs `filters.CaptionRegex`) and aiogram (`F.text` vs `F.caption`) keep them
apart too. A caption is filtered with `content="photo", func=lambda m: ...` reading `m.caption`; a `caption=` /
`caption_regexp=` pair can be added later without changing these two (additive arguments).

**`str` patterns: compiled once with no flags**, when the decorator is called. Flags go inline (`"(?i)hello"`) or on a
compiled pattern (`re.compile("hello", re.IGNORECASE)`), which is used as given. No `flags=` argument and no default
flag (`IGNORECASE` by default would silently differ from `re.search` and from `text=`'s exact match). An invalid pattern
is a `ValueError` naming it, chained from the `re.error`; a `bytes` pattern (as a value or a compiled `re.Pattern[bytes]`)
is a `TypeError` (the text is a `str`).

**Values.** `text=` takes one `str` or a non-empty list / tuple of them, like the other string filters (DEC-053); an
empty string is a `ValueError` (Telegram never sends an empty text, so it could never match). `regexp=` takes one `str`
or `re.Pattern[str]`, or a non-empty list / tuple mixing them; a list is OR, an empty list a `ValueError`. Annotations:
`text: str | Sequence[str] | None`, `regexp: str | re.Pattern[str] | Sequence[str | re.Pattern[str]] | None`
(`_generated/handlers.py` imports `re`), keyword-only (DEC-051).

**Where.** On the decorators whose payload is `Message` — the same as `content=` and `commands=`: `on_message`,
`on_edited_message`, `on_channel_post`, `on_edited_channel_post`, `on_business_message`, `on_edited_business_message`,
`on_guest_message`. Checked after `commands=` and before `func=` (order: `chat_type`, `content`, `commands`, `text`,
`regexp`, `func`): both are cheap, and `func=` stays last. Other payloads with a free-text field (`InlineQuery.query`,
`ChosenInlineResult.query`) are not a message text and do not take them; `func=` filters those.

**Rejected.** Matching the caption when there is no text (above); stripping or case-folding for `text=` (a second,
hidden rule; `regexp=` says it explicitly); a default `IGNORECASE` or a `flags=` argument (inline flags and compiled
patterns cover it without a new parameter); `re.match` or `re.fullmatch` (DEC-050 says `re.search`; anchors are in the
pattern); compiling patterns at each update (an invalid pattern would fail on the first message instead of at import);
`text=` / `regexp=` on `on_inline_query` reading `query` (a different field under the same name; it can be its own
argument later if wanted).

## DEC-056. `data=` and `prefix=`: `CallbackQuery.data` only, exact and `str.startswith`, 1-64-byte values — `active`

Implements `data=` and `prefix=` of DEC-042 (backlog item "`data=` and `prefix=` for callback queries") on the engine
of DEC-053.

**Match.** `data=` passes when `CallbackQuery.data` equals one of the values exactly (case and whitespace count, like
`text=`); `prefix=` when it starts with one of them (`str.startswith`, so `prefix="order:"` matches
`"order:42:confirm"`, and a value matches itself). A list is OR; both given are AND, like any two filters. A query
without `data` (a game button: `game_short_name` instead) never matches either; `func=` filters it. Neither reads the
originating message, so a query from an inaccessible or inline message is matched by its data alone. No I/O.

**Values.** One `str` or a non-empty list / tuple of them (DEC-053's string-filter rule), annotated
`str | Sequence[str] | None`, keyword-only (DEC-051). Since `callback_data` is 1-64 bytes, an empty string is a
`ValueError` (`data=""` could never match, and `prefix=""` would match every query with data — said with
`func=lambda q: q.data is not None`), and so is a value longer than 64 bytes in UTF-8 (it could never match). Checked
when the decorator is called.

**Where.** Only on the decorator whose payload is `CallbackQuery` (`on_callback_query`), checked after `chat_type=` and
before `func=` (engine order: `chat_type`, `content`, `commands`, `text`, `regexp`, `data`, `prefix`, `func`). The
generator adds them by payload type (`CALLBACK_QUERY_TYPE`) and fails generation if `CallbackQuery.data` stops being an
optional `String`, so a spec change cannot silently leave the filter reading a missing field.
`WidgetQuery.data` and `SharedWidgetQuery.data` ("data of the query", sent by a widget, not a button's callback data)
do not take them: the item and ROADMAP scope these filters to callback queries, and widget queries carry a `type`
union a data filter would have to account for. Adding them later is additive (new keyword arguments on two
decorators); `func=` covers them until then.

**Rejected.** Regular expressions on the data (`regexp=` stays a message-text filter, DEC-055; `func=` or a structured
callback-data helper can come later); stripping or case-folding; `prefix=""` meaning "has data" (a hidden special
case); a separate `data_prefix=` name (ROADMAP fixes `prefix=`); parsing the data (`"order:42"` → fields), which is
a callback-data factory, not a filter.

## DEC-057. `admin_only=`: `getChatMember` per check, no cache, the chat itself counts, private never, errors propagate — `active`

Implements `admin_only=` of DEC-042 (backlog item "`admin_only=`") on the engine of DEC-053.

**Match.** `admin_only=True` passes when the author of the update is the creator or an administrator of the chat the
update belongs to: `getChatMember(chat_id, user_id)` answers `ChatMemberOwner` (`"creator"`) or
`ChatMemberAdministrator` (`"administrator"`). `member`, `restricted`, `left` and `kicked` do not match, so the next
handler is tried (a "you are not an admin" fallback is an ordinary handler after it). The author is `Message.from_user`
with `Message.chat`, and for a callback query the user who pressed the button (`CallbackQuery.from_user`) with the chat
of its message (`message.chat`, also for an `InaccessibleMessage`).

**Decided without a request:**
- *Private chats* never match (also business messages, whose chat is private): a private chat has no administrators,
  and `admin_only=` guards admin commands, so it fails closed rather than letting anyone in via a private chat.
- *Sent on behalf of a chat* (`Message.sender_chat` set): it matches when `sender_chat` is the message's own chat — an
  anonymous group administrator (`from` is `GroupAnonymousBot`) and a channel post, which only a chat's administrators
  can send — and never otherwise (a linked channel's automatic forward, a user writing as one of their channels): asking
  `getChatMember` about the placeholder `from` user would be meaningless.
- *No chat* (a callback query from an inline message) or *no author* never matches.

**No cache.** Every check that gets this far makes one `getChatMember` call. Admin rights are a security decision: a
cached answer would keep a demoted administrator's powers (or deny a new one) until it expires, and Telegram sends no
update about other users' rights unless the bot is an administrator receiving `chat_member` updates. The cost is kept
small by order instead: `admin_only=` is checked after every cheap filter (`chat_type`, `content`, `commands`, `text`,
`regexp`, `data`, `prefix`) and before `func=`, so `@bot.on_message(commands="ban", admin_only=True)` asks only for
`/ban` messages. A cache (a TTL option on the bot) can be added later without changing this argument's meaning; two
`admin_only=` handlers tried for one update make two calls.

**Errors propagate.** A `getChatMember` error (the bot is not in the chat, has no right to see members, `chat not
found`, a network failure) is raised from the filter like `get_me()` in `commands=` (DEC-054): no handler runs, later
handlers included, and DEC-044's `on_error` receives it. Treating an error as "not an admin" would hide a misconfigured
bot behind a fallback handler that answers as if the user were not an administrator.

**Values.** `admin_only: bool | None = None`, keyword-only (DEC-051) like every filter parameter: `True` filters, and
`False` is the same as leaving it out (no check is built; builders may return `None` for such a value). Any other type
(`"yes"`, `1`) is a `TypeError` when the decorator is called. `False` does not mean "only non-administrators": that is
a later handler, or `func=`.

**Where.** On the decorators whose payload is `Message` (`on_message`, `on_edited_message`, `on_channel_post`,
`on_edited_channel_post`, `on_business_message`, `on_edited_business_message`, `on_guest_message`) and on
`on_callback_query`, last before `func=` (engine order: `chat_type`, `content`, `commands`, `text`, `regexp`, `data`,
`prefix`, `admin_only`, `func`). The generator adds it by payload type (`ADMIN_ONLY_FIELDS`) and fails generation if
`Message.chat` / `from` / `sender_chat` or `CallbackQuery.from` / `message` change type or disappear. Other payloads
with an actor and a chat (`ChatMemberUpdated`, `MessageReactionUpdated`, …) do not take it: the item scopes it to
messages and button presses, and adding it later is additive; `func=` covers them. The request goes through
`Owner._is_chat_admin(chat_id, user_id)`, implemented by both dispatchers (awaited on `AsyncBot`).

**Rejected.** Caching for a fixed time (above); `getChatAdministrators` per chat (one larger answer, the same
staleness question, and it needs a cache to pay off); private chats always matching (fail open); errors as "not an
admin" (above); calling `getChatMember` for the placeholder author of a message sent on behalf of a chat; `admin_only:
bool = False` (every filter parameter defaults to `None`, DEC-051 / DEC-053); `False` meaning non-administrators only (a
second filter under one name, with its own private-chat and error questions).

→ Answers are remembered for one dispatch, by `(chat_id, user_id)`, so an album asks once (DEC-109); still nothing is
cached across updates.

## DEC-058. `Router` + `include`: a third generated mixin, kinds checked at include, a snapshot and a closed router — `active`

Implements `Router` of DEC-041 and ROADMAP "API rules" 6 (backlog item "`Router` + `include`").

**Decorators.** `_generated/handlers.py` gets a third mixin, `RouterHandlers`, from the same generator path as
`Handlers` / `AsyncHandlers` (`_handlers_class(..., flavour="sync" | "async" | "router")`): the same `on_<kind>` names,
filters and parameters, so a router reads exactly like a bot. Its handler `TypeVar`s are the sync ones, bound to
`Callable[[Payload], object]`, which admits a plain `def` and an `async def` alike (the router does not know its
flavour); the docstrings say that the kind is checked when the router is included. `RouterHandlers` is internal like
the other mixins.

**Public name.** `Router` lives in `tgforge.router` (the ROADMAP layout's `router.py`), its defining module, with
`__all__ = ["Router"]`; the package imports `router` as an attribute like `types` / `errors` (DEC-033), and the top level
does not grow. Usage: `from tgforge.router import Router`.

**Registration on a router.** `router.on_<kind>(...)` checks the filter values when it is called, exactly as on a bot
(`build_checks` with a flavour-neutral owner that accepts both kinds of `func=`; the built checks are thrown away); the
decorator checks that the handler is callable and takes one positional argument (DEC-052), and records
`(kind, filter arguments, handler)`. The handler's kind and an `async def` `func=` cannot be checked yet.

**`include`.** `bot.include(router)` and `router.include(router)` take the router positionally (one required parameter,
DEC-051) and return `None`; `include` is a plain method on both bots (no I/O), listed with the decorators in DEC-031's
identical-API test, and in the generator's `BOT_MEMBERS` (no shortcut may take the name). `bot.include(router)`:
- checks every recorded handler's kind against the bot (`TypeError` naming the handler and `(included from <Router with
  N handlers>)`) and builds each handler's filters with the bot as their owner, so `func=` of the wrong kind
  (`async def` on `Bot`) is rejected here, and `commands=` / `admin_only=` ask this bot's `getMe` / `getChatMember`;
- all or nothing: if any handler fails, the bot is unchanged and the router stays open;
- appends the handlers at the point of the call: after the bot's handlers registered before it, before those registered
  after it, in the router's own order, kind by kind (first match, DEC-041);
- `router.include(other)` copies `other`'s handlers into `router` at that point, so nesting keeps one order; the kind is
  checked only when the outermost router reaches a bot.

**Twice and cycles.** Each bot and router remembers every router included into it, nested ones too. Including a router
that is already there, directly or inside another router (`bot.include(a); bot.include(outer_with_a)`), is a
`ValueError`: its handlers would be tried twice and the second copy could never run. Including a router into itself, or
into a router it already contains, is a cycle (`ValueError`). The same router may be included into several bots (each
builds its own checks) and into several routers.

**Handlers added after `include` do not count: the router is closed.** `include` takes a snapshot, and from then on the
included router refuses new handlers and new routers (`RuntimeError` from `on_<kind>(...)`, from a decorator taken
earlier and applied later, and from `include` into it). A live view (the bot reading the router at every update) would
let a handler skip the include-time kind check, and a silent snapshot would drop handlers registered after the include
without a word; closing makes the order of module-level code explicit ("register, then include") and the mistake loud.

**Reason.** Generating the router's decorators from the same path keeps them identical to the bots' for every Bot API
release; checking kinds at include keeps DEC-041's "before any update" guarantee for code that does not know its bot.

**Rejected.** `Router` subclassing `Handlers` (its docstrings would promise plain `def` handlers only); a generic
flavour parameter (`Router[Sync]`), which would make every router declare what DEC-041 says it does not know; checking
kinds at dispatch (DEC-041); a live router (above); silently ignoring handlers added after `include` (above); a second
include of the same router being a no-op (hides a wiring mistake); router-level middleware or error handlers (DEC-043:
routers carry handlers only in stage 5); `Router` at the top level (DEC-033: the top level grows only by maintainer
decision); a `name=` for routers (error messages name the handler, which is enough to find it).

## DEC-059. Middleware: `bot.middleware(fn)`, a no-argument `call_next` called at most once, checked at registration — `active`

Implements DEC-043 (backlog item "Middleware").

**Registration.** `middleware` is a plain method of both bots, hand-written in `tgforge.dispatcher` (`_Dispatcher`),
used as a bare decorator `@bot.middleware` (it takes the function positionally, DEC-051, and returns it unchanged).
There are no options, so no parentheses form. It is a registration member like `on_<kind>` and `include`: listed in
DEC-031's identical-API test and in the generator's `BOT_MEMBERS`. Its parameter is one private `TypeVar` bound to
`Callable[[Update, Callable[[], Any]], object]` on both bots, so the parameters are identical (DEC-031) and the
decorated function keeps its type. `Router` has no `middleware` (DEC-043).

**Checks at registration** (`TypeError`, naming the function): callable; kind as handlers (DEC-041: plain `def` on
`Bot`, `async def` on `AsyncBot`); exactly two positional parameters (`update`, `call_next`), no `*args`, no required
keyword-only parameter (the same rule as DEC-052's handler arity, with two instead of one).

**Chain.** `_dispatch(update)` takes a snapshot of the middleware list and calls the first with `(update, call_next)`;
the `call_next` of the last runs handler matching (`_handle`, the former `_dispatch`). Middleware therefore sees
kind-less and unmatched updates; their `DEBUG` records are written inside the innermost `call_next`. `_dispatch` still
returns whether a handler ran (`False` when a middleware skipped). Middleware registered after handlers still wraps them:
the order of middleware is its own, independent of handler registration.

**`call_next`.** It takes no arguments (DEC-043: the update is not replaced) and returns `None` on `Bot`, a coroutine
resolving to `None` on `AsyncBot` (`await call_next()`). Calling it a second time for the same update is a
`RuntimeError` naming the middleware: a second call would run the rest of the chain, the handler included, twice, which
DEC-041's "one update, one handler" excludes. A middleware's return value is ignored; on `Bot` an awaitable result (a
plain callable that returns a coroutine) is a `TypeError` at dispatch, as for handlers (DEC-052).

**Errors.** Exceptions from middleware, `call_next` and below propagate from `_dispatch` for now; a middleware may catch
around `call_next`. DEC-044's item routes what escapes to `on_error`.

**Reason.** A bare decorator matches DEC-043's `@bot.middleware` and has nothing to configure; checking at registration
keeps DEC-041's "before any update" guarantee for middleware too; a once-only `call_next` turns a retry loop around a
handler (which would repeat its side effects) into a loud error.

**Rejected.** `@bot.middleware()` with parentheses (nothing to pass; two forms would need overloads); `call_next(update)`
(DEC-043 rejects replacing the update); a `call_next` returning whether a handler ran (a public contract nobody asked
for; can be added later without breaking); allowing repeated `call_next` (above); middleware on routers (DEC-043).

→ What escapes the middleware now goes to `on_error` (DEC-060).
→ A third positional parameter, `ctx`, is accepted (DEC-067).

## DEC-060. `on_error`: one handler, `_dispatch` routes errors, `UndecodableUpdate` travels with the batch — `active`

Implements DEC-044 (backlog item "Errors"); replaces the `_on_undecodable_update` hook of DEC-029.

**Registration.** `on_error` is a plain method of both bots, hand-written in `tgforge.dispatcher` like `middleware`
(DEC-059): a bare decorator `@bot.on_error` taking the function positionally (DEC-051: one required parameter, nothing
optional) and returning it unchanged. Its parameter is a private `TypeVar` bound to
`Callable[[Exception, Update | None], object]` on both bots (identical parameters, DEC-031). It is listed in DEC-031's
identical-API test and in the generator's `BOT_MEMBERS`; the generator now also fails if a decorator name is in
`BOT_MEMBERS` (a future kind `error` would generate `on_error`). `Router` has no `on_error` (DEC-058). Checks
(`TypeError` naming the function): callable; kind as handlers (DEC-041); exactly two positional parameters
(`error`, `update`) by DEC-059's rule. **A second `on_error` on the same bot is a `ValueError`** naming both functions:
DEC-044 says "one handler", and silently replacing the first would hide a wiring mistake (the same reasoning as
DEC-058's second include).

**Where errors are caught.** `_dispatch(update)` runs the middleware chain (`_run_chain`, the former body) inside
`try` / `except Exception`; what escapes the outermost middleware — from a middleware, `call_next`, a filter (the
`get_me()` of `commands=`, the `get_chat_member()` of `admin_only=`, `func=`, an awaitable from a sync callable) or a
handler — goes to `_report(error, update)` and `_dispatch` returns `False`. A middleware catching around `call_next`
sees the error first, as DEC-059 allows; `on_error` gets only what it lets through. `BaseException` that is not an
`Exception` (`KeyboardInterrupt`, `SystemExit`, `asyncio.CancelledError`) is never caught.

**`_report`.** With an error handler: it is called with `(error, update)` (awaited on `AsyncBot`; on `Bot` an awaitable
result is DEC-052's `TypeError`, closed). An exception it raises is logged at `ERROR` with its traceback on
`tgforge.dispatcher` (`error handler <name> raised <Type> while handling <Type> of update <id>; dispatching
continues`) and contained. Without one: the error is logged at `ERROR` with its traceback (`update <id> raised <Type>;
dispatching continues`). Before logging, `redact_exception` removes the token from the exception and its chain in
place (DEC-032; user exceptions can carry a URL with the token); the record's own text never contains it. Since user
exceptions are arbitrary, `redact_exception` now also visits the sub-exceptions of an exception group (a `TaskGroup`
in an async handler) and the `strerror` / `filename` / `filename2` of an `OSError`, which `str()` reads instead of
`args`. What cannot be changed in place (an exception group's own message is read-only) is covered by the record:
the dispatcher builds it with `makeRecord`, keeps `exc_info` (tools that read the exception still get it) and
pre-fills `exc_text` with the traceback as a default `logging.Formatter` formats it, token redacted; a `Formatter` uses
a pre-filled `exc_text` instead of formatting `exc_info` again. A `logging.Filter` on the dispatcher logger was rejected
for this: logging reconfiguration can remove it. The error handler receives the exception unredacted, as the user's
code raised it.

**`UndecodableUpdate`.** Defined in `tgforge.dispatcher` (`__all__ = ["UndecodableUpdate"]`) and re-exported by
`tgforge.errors` with the transport names, so DEC-033's "defining module" check covers it; a plain `Exception` (not a
`TelegramError` or `TransportError`: Telegram answered fine). Attributes `raw` (plain decoded JSON), `update` (the
kind-less `Update(update_id=…)` placed in the batch, the same object, or `None`) and `reason` (the redacted `msgspec`
message); `__cause__` is the `msgspec.ValidationError`; the message names the update and the reason and ends with a hint
(upgrade tgforge), never the payload; it pickles. It is constructed, never raised.

**How it reaches the dispatcher: with the batch, not on the bot.** `_decode_updates` returns `_UpdateBatch`, a private
`list[Update]` subclass whose `undecodable` list holds the `UndecodableUpdate` of every entry that failed (skipped
entries included). `_dispatch_updates(updates)` (awaited on `AsyncBot`; private until DEC-046's `run_polling` calls it)
dispatches the batch's updates in order and then reports each `undecodable` entry (`getattr`, so a plain list has none)
to `_report(error, error.update)`; the kind-less update itself went through middleware like any update. A pending list
on the bot was rejected: a user calling `bot.get_updates()` by hand would grow it forever, and concurrent fetches would
mix batches. The return type stays `list[Update]` for callers.

**Logging without an error handler.** The `WARNING` that `_decode_updates` writes on `tgforge.bot` (DEC-029, unchanged:
`bot.get_updates()` called by hand still reports bad entries) is the default report of an `UndecodableUpdate`; the
dispatcher does not log it again, so a bad update gives one record, not two. Any later decoding step (the webhook's
`process_update`, DEC-048) writes the same kind of `WARNING` when it builds the exception.

**Reason.** Catching in `_dispatch` gives `run_polling`, `process_update` and `run_webhook` one entry point that
already honours DEC-044; carrying undecodable updates on the result keeps `_parse` I/O-free and stateless (DEC-024)
while letting `AsyncBot` await its error handler.

**Rejected.** Replacing the first error handler silently (above); several error handlers (DEC-044); catching inside
`_handle` only (middleware errors would escape, and a middleware could no longer observe handler errors); redacting the
exception before passing it to the error handler (the user's own exception, and the library's are already redacted,
DEC-023 / DEC-032); a pending list or callback on the bot for undecodable updates (above); logging an
`UndecodableUpdate` a second time from the dispatcher (duplicate records); making `UndecodableUpdate` a `TransportError`
(the answer was a valid envelope).

→ A third positional parameter, `ctx` (`None` when there is no update), is accepted (DEC-067).

## DEC-061. Unsent-request retry: `connect_retries=3`, `connect_backoff=0.5`, one built `httpx.Request` — `active`

Implements DEC-045 (backlog item "Retry of requests that were never sent").

**Options.** Both bots take `connect_retries: int = 3` and `connect_backoff: float = 0.5`, keyword-only (DEC-051), with
the same names and defaults (`DEFAULT_CONNECT_RETRIES`, `DEFAULT_CONNECT_BACKOFF` in `tgforge.bot`). `connect_retries`
counts retries after the first attempt, so a request is tried at most `connect_retries + 1` times; `0` switches
retries off. The pause before retry `n` is `connect_backoff * 2 ** (n - 1)`, at most 30 seconds (private
`_MAX_CONNECT_DELAY`): 0.5, 1 and 2 s by default, 3.5 s in all, well under the default 10 s connect timeout of one
attempt. A negative, non-finite, `bool` or non-number value is a `ValueError` at construction. "connect" in the names
because a failed connection is what they are about; the docstrings say that `PoolTimeout` counts too.

**What is retried.** Exactly `httpx.ConnectError` (refused, reset while connecting, DNS failure), `httpx.ConnectTimeout`
and `httpx.PoolTimeout`, the private `_UNSENT_ERRORS`, as DEC-045 lists them. Not `httpx.ProxyError` (a proxy refusing
the tunnel is a setup problem), not `UnsupportedProtocol` (a wrong `base_url` does not heal), not other `RequestError`s,
not other exceptions (event hooks), not answers.

**One built request.** `_call` builds the `httpx.Request` once (`client.build_request(...)` with the `_Request` fields,
then `client.send(request)` instead of `client.post(...)`) and sends that object again on a retry: the same bytes,
multipart boundary included; files were read once into the request (DEC-025), so a stream `InputFile` is never read
twice. `post` is `build_request` + `send` in `httpx`, so hooks, auth and the user client's settings work as before.

**Reporting.** Each retry writes a `WARNING` on `tgforge.bot` (`getMe: the request was not sent (ConnectError: …); retry
1 of 3 in 0.5 s`, the `httpx` message token-redacted, DEC-032). When the retries run out, the last failure raises the
usual `NetworkError` / `TimedOut`, chaining only that last `httpx` error, with `(after N attempts)` appended to
`detail` when there was more than one attempt; the class hint is unchanged.

**Tests.** The pauses go through the module globals `tgforge.bot._sleep` (`time.sleep`) and `_async_sleep`
(`asyncio.sleep`), looked up at call time; an autouse `retry_sleeps` fixture in `tests/conftest.py` replaces both and
records the delays, so no test waits.

**Reason.** Three quick retries cover a dropped Wi-Fi or a restarting proxy without hiding a real outage for long;
reusing the built request is what makes "never read a stream twice" true by construction.

**Rejected.** Random jitter (one bot's retries do not stampede a server, and fixed delays keep the behaviour and tests
deterministic); an options object or a callback policy (two numbers cover DEC-045; stage 7 retries on `retry_after`
will need their own options anyway); counting attempts instead of retries (`connect_retries=0` reads naturally as
"off"); re-encoding the parameters per attempt (would read streams again); a pause without an upper bound (with large
`connect_retries` the doubling would reach minutes).

→ The flood retry on `retry_after` has its own options, `flood_retries` and `max_retry_after` (DEC-085).

## DEC-062. Long polling: `timeout=10`, 1-30 s backoff, every other error raised, a stop between batches — `active`

Implements DEC-046 (backlog item "Long polling"). Concurrency and the graceful shutdown of DEC-047 are the next item;
here batches are dispatched one update after another.

**Signature.** `run_polling(*, timeout: int = 10, allowed_updates: Sequence[str] | None = None)` on both bots (awaited
on `AsyncBot`), everything keyword-only (DEC-051); `stop_polling()` is a plain method on both, listed with the other
plain members in DEC-031's test and in the generator's `BOT_MEMBERS`. Both live in `tgforge.dispatcher` next to
`_dispatch_updates`, which they call per batch (DEC-060), so undecodable updates reach `on_error`. `timeout` is the
long-poll `timeout` of `getUpdates` in seconds (an `int >= 0`, otherwise `ValueError`); 10 like aiogram and
python-telegram-bot: short enough that a sync `stop_polling()` from another thread lands soon, long enough that an
idle bot sends six requests a minute. The request's read timeout already adds it (DEC-022). Other `getUpdates`
options (`limit`, dropping pending updates) are not offered yet; they can be added as keywords later.

**`allowed_updates`.** `None` (the default) computes the kinds that have at least one handler, routers included (they
are in the registry after `include`, DEC-058), in the order of the `Update` fields, once when `run_polling` starts. No
handler at all gives `[]`, which Telegram reads as its default set: a bot with only middleware still receives the usual
kinds. A given value (any iterable: a list, a tuple, a set, a generator) is read once into a list and sent as that
list; a `str` / `bytes` (the `allowed_updates="message"` slip) or a non-`str` item is
a `TypeError`. Names are not checked against `UPDATE_KIND_TYPES`: a kind newer than the release must still be
requestable. It is sent with every `getUpdates`, not just the first.

**Offset.** Starts unset (Telegram's earliest unconfirmed update) and becomes the highest `update_id` of each non-empty
batch plus one, set before the batch is dispatched; kind-less updates (DEC-029) count. The next `getUpdates` confirms
the batch. A non-empty batch that does not move the offset (only entries whose `update_id` cannot be read: they are
left out of the batch and reported as `UndecodableUpdate`, DEC-060) would be fetched again at once forever; after
dispatching it, polling takes the usual backoff pause (1 s doubled per such batch in a row, at most 30 s, counted with
the failures below, logged as a `WARNING`) before the next `getUpdates`. Telegram is not known to send such entries;
the pause only keeps a malformed answer from turning into a tight loop.

**Failures.** Retried: `NetworkError` (so `TimedOut`), `BadResponse`, `ServerError`, `TooManyRequests` — the private
`_RETRIED_POLLING_ERRORS`. The pause is `retry_after` exactly when a `TooManyRequests` carries it (not capped: Telegram
asked for it), otherwise 1 s doubled per failure in a row, at most 30 s (the same cap as DEC-061), reset by a successful
`getUpdates`. Each retry is a `WARNING` on `tgforge.dispatcher` (`getUpdates failed (ServerError: …); polling again in
2.0 s`, token redacted). Retries are endless: polling must outlive an outage. DEC-061's connect retries still happen
inside each `getUpdates` call before this backoff. **Every other exception is raised from `run_polling`**, not only
`Unauthorized` and `Conflict` (DEC-046): any other error answer of `getUpdates` (`BadRequest` for a bad
`allowed_updates`, `NotFound` for a wrong `base_url`, `Forbidden`) will not heal by waiting either, and an exception
that is not a Bot API or transport error (a user client's event hook) is a bug to show, not to loop on. Exceptions of
handlers never get here: `_dispatch` reports them (DEC-060).

**Stopping.** `stop_polling()` makes `run_polling` return before its next `getUpdates`: the batch being dispatched is
finished (the updates were already taken, and leaving some unhandled while the next start would deliver them again
mixes up order for nothing), a backoff pause ends at once (`threading.Event.wait` on `Bot`; on `AsyncBot` an
`asyncio.Event`, set in the loop directly or with `call_soon_threadsafe` from another thread, next to a plain flag the
loop reads so a stop from another thread is seen even if the loop never yields). A `getUpdates` in progress is waited
for (at most `timeout` seconds); interrupting it, `KeyboardInterrupt` and confirming the offset belong to DEC-047's
graceful shutdown, the next item. `stop_polling()` when the bot is not polling does nothing, so a stop cannot leak into
a later run. A second `run_polling` while one runs on the same bot is a `RuntimeError`; after `run_polling` returned or
raised it can be called again (the offset starts over, so unconfirmed updates come again).

**Tests.** The pauses go through the module globals `tgforge.dispatcher._polling_wait` and `_async_polling_wait`, which
the autouse `retry_sleeps` fixture replaces like DEC-061's, recording the delays in the same list.

**Rejected.** Raising only on 401/409 and retrying other error answers (a `BadRequest` would spin forever, logging a
warning a second); capping `retry_after` (Telegram would answer 429 again); a jittered backoff (one bot does not
stampede, and fixed delays keep tests deterministic); options for the backoff numbers (none asked for; easy to add as
keywords); stopping in the middle of a batch (above); recomputing `allowed_updates` per request (handlers are not
expected to be registered while polling, and `include` after start would make the requests drift).
Amended by DEC-169: on `Bot` the pause waits in steps of `_TICK`, so Ctrl+C is seen on Windows within a tick.
Amended by DEC-170: the "already running" check and the setting of the flag are one step (a lock on `Bot`, no `await`
between them on `AsyncBot`), taken before the health server binds and undone on every exit.

## DEC-063. Workers and graceful shutdown: daemon threads / bounded tasks, a confirming `getUpdates(limit=1)` — `active`

Implements DEC-047 (backlog item "Concurrency and graceful shutdown") and the parts of stopping that DEC-062 left to
it.

**Signature.** `run_polling(*, timeout=10, allowed_updates=None, workers=2)` on both bots; `workers` is an `int >= 1`
(a `bool`, a float or a string is a `ValueError`, checked before any request).

**Workers.** `Bot`: a private `_WorkerPool` of `workers` **daemon** threads (`tgforge-worker-N`) fed by a queue, with a
semaphore of `workers` slots; not `concurrent.futures.ThreadPoolExecutor`, whose threads are joined at interpreter
exit, so a handler stuck forever would keep the process alive after a second Ctrl+C. `AsyncBot`: `_AsyncWorkers`, a
task per update bounded by an `asyncio.Semaphore`. Each update of a batch, then each `UndecodableUpdate` report of the
batch (DEC-060), is handed out in order; handing out takes a slot (waits for a free worker), and before each
`getUpdates` the loop also waits for a free worker. So at most `workers` updates run, at most one batch is held, and
`workers=1` is strictly sequential: an update starts after the previous one finished, and the next `getUpdates` is
sent after the batch is done. Middleware, filters, the handler and `on_error` of one update run in its worker. Already
safe under concurrency (DEC-054): the one `get_me()` of `commands=` (a `threading.Lock` / `asyncio.Lock` with a second
check); the middleware list, the error handler and the handlers are read, not changed, while polling. On `Bot` the
polling thread waits for slots and threads in steps of 0.5 s (`_TICK`) so Ctrl+C is seen on Windows, where a bare lock
wait may not be interrupted; the wait still ends as soon as a worker is free.

**Stopping.** Three triggers: `stop_polling()`; Ctrl+C — `KeyboardInterrupt` in the polling thread on `Bot`, the
polling task cancelled on `AsyncBot` (what `asyncio.run` does on SIGINT before raising `KeyboardInterrupt` itself;
any other cancellation of the task is treated the same); and a `BaseException` that is not an `Exception` raised in a
worker (a handler's `sys.exit()`, `KeyboardInterrupt`; `_dispatch` contains every `Exception`, DEC-060), which is kept
(the first one) and stops polling like `stop_polling()`. Then: no new update is taken — after `stop_polling()` the
batch in hand is still handed out (DEC-062), after Ctrl+C it is not; a batch answered after the stop was asked for is
left unhandled and unconfirmed (it comes again on the next run). On `AsyncBot` `stop_polling()` also interrupts a
`getUpdates` in progress (the request task is cancelled); on `Bot` it is waited for, at most `timeout` seconds — a
blocking `httpx` call cannot be cancelled from another thread without closing the client the handlers share. Then the
handlers in flight run to completion, and the offset is confirmed. `run_polling` then returns (`stop_polling()`) or
raises the `KeyboardInterrupt` / cancellation / kept `BaseException`. A second Ctrl+C stops the waiting: on `AsyncBot`
the handler tasks are cancelled; on `Bot` the exception leaves `run_polling` and the daemon workers end with the
process. An error that ends polling (`Unauthorized`, `Conflict`, …, DEC-062) is raised after the handlers in flight
finish (so a `with Bot(...)` block does not close the client under them), without confirming: the API is failing.

**Confirming.** `_Offset` keeps `next` (one past the highest `update_id` handed to a worker; it moves per update, so a
Ctrl+C in the middle of a batch confirms only the updates that were started) and `confirmed` (the offset carried by
the last `getUpdates` that succeeded; an interrupted or failed one does not count). If they differ, the last request is
`getUpdates(offset=next, limit=1, timeout=0, allowed_updates=<the same list>)`: `limit=1` because its answer is thrown
away (those updates are above the offset, not confirmed, and come again next run), the same `allowed_updates` so the
stored setting does not change. A failure of that request is a `WARNING` (token redacted) and is not raised: the
updates may come again, and raising would hide why polling stopped. Note that with `workers > 1` a `getUpdates` sent
while handlers are still running already confirms their updates (as in DEC-062, the offset moves when a batch is taken);
an update whose handler is cut off by killing the process is then not delivered again. The confirmation only covers a
clean stop.

**Cancellation hygiene (`AsyncBot`).** After the polling task caught its cancellation, the shutdown runs in a task of
its own (`_in_own_task`): awaiting in the cancelled task works, but the last `getUpdates` must not run in a task with a
pending cancellation count (cancel scopes such as `anyio`'s, under `httpx`, may read it), and awaiting a separate task lets a second
cancellation reach it (then `asyncio.gather` cancels the handler tasks). `CancelledError` from a handler task is not
kept as a failure.

**Tests.** Barriers (`threading.Barrier`, `asyncio.Barrier`) prove that `workers` handlers run at once, an `Active`
counter that never more do, and a barrier action that no `getUpdates` was sent while all workers were busy; waiting at
shutdown is proved by handlers that finish only after the workers' `join` started (patched to set an event). Ctrl+C is
a real `signal.raise_signal(SIGINT)` from the fake transport. Timeouts on barriers and events only turn a hang into a
failure.

**Rejected.** Running `workers=1` inline in the polling thread (two code paths; the pool of one keeps the same
semantics); an unbounded queue or fetching ahead of free workers (DEC-047: backpressure); `ThreadPoolExecutor` (above);
swallowing `KeyboardInterrupt` and returning normally (code after `run_polling` would run as if `stop_polling()` had
been called; DEC-044 never catches it); confirming with no `limit` (up to 100 updates fetched for nothing); confirming
after an error that ended polling; per-chat ordering (DEC-047).
Amended by DEC-169: the backoff and stall pauses of `run_polling` wait in ticks of `_TICK` too; the list of the
main-thread waits checked is in DEC-169.

## DEC-064. Webhook building blocks: `process_update(data, /)`, `tgforge.webhook.check_secret_token` — `active`

Implements the building blocks of DEC-048 (backlog item "Webhook building blocks"); `run_webhook` is the next item.

**`process_update`.** `bot.process_update(data, /)` on both bots (awaited on `AsyncBot`), hand-written in
`tgforge.dispatcher` next to `run_polling`, listed in the generator's `BOT_MEMBERS`; DEC-031's identical-API test covers
it as an awaited member. `data` is one required positional-only parameter (DEC-051; like `include` and `middleware`):
`bytes` or `bytearray` (the body as frameworks give it: Flask `request.get_data()`, Starlette `await request.body()`,
aiohttp `await request.read()`, Django `request.body`), `str` (a body some framework already decoded as text), a
`dict` (the body decoded as JSON, `request.json`) or an `Update`. Any other type is a `TypeError` (a bug in the view,
not a bad body); `memoryview` and other `Mapping`s are not taken, to keep the annotation short and exact. It returns
`None`: whether a handler ran is not a public contract (as DEC-059 decided for `call_next`), and a view answers 200
either way.

**Decoding.** Bytes and `str` (encoded as UTF-8; a lone surrogate passes through as invalid input) and a `dict` (encoded
back to JSON with `msgspec`) all go through the very decoder of `getUpdates` entries: `_BotCore._decode_update`, split
out of `_decode_updates`, so a webhook update and a polled one can never be read differently. A `dict` that
`msgspec` cannot encode back to JSON (an object it does not know, a `str` with a lone surrogate, which `json.loads`
gives for `"\ud83d"`) is undecodable like a bad body (below): the `UndecodableUpdate` carries the `dict` as `raw`, the
encoder's `TypeError` / `ValueError` (`UnicodeEncodeError`) as `__cause__`, and the kind-less update when
`data["update_id"]` is an `int` (not a `bool`). Values `msgspec` does encode (`datetime`, `bytes`, `set`, …) are encoded
and then decoded like any body. An `Update` is dispatched as it is.

**Undecodable bodies.** As a `getUpdates` entry (DEC-029, DEC-060): a `WARNING` on `tgforge.bot` prefixed
`process_update:`; when the `update_id` can be read, the kind-less `Update(update_id=…)` is dispatched through
middleware first, then the `UndecodableUpdate` is reported to `on_error` with it, otherwise only the report with
`None`. New for bodies: malformed JSON (`msgspec.DecodeError`, not only `ValidationError`) is undecodable too, and then
`UndecodableUpdate.raw` is the body exactly as given (`bytes` / `str`), since there is no decoded JSON. Without an error
handler the warning is the one report (DEC-060). Handler exceptions are contained by `_dispatch` (DEC-044), so
`process_update` raises only for a wrong `data` type and `BaseException`s; the view can answer 200 and Telegram does
not redeliver.

**Where it runs.** In the caller's thread (`Bot`) or task (`AsyncBot`), no workers and no queue (DEC-047): the web server
already has its own concurrency, and the call returns when the handler is done, so a framework's request timeout
covers the handler. Concurrent calls from several server threads share only state that is already safe (DEC-063: the
`get_me()` lock, read-only registries).

**Secret token.** A new public submodule `tgforge.webhook` (DEC-033: later stages may add a submodule; the top level
is unchanged; it is imported as an attribute of the package like `tgforge.router`), `__all__ = ["SECRET_TOKEN_HEADER",
"check_secret_token"]`. `SECRET_TOKEN_HEADER = "X-Telegram-Bot-Api-Secret-Token"`.
`check_secret_token(header, secret_token) -> bool`: both required, positional (DEC-051); `header` is the header value
as `str`, `bytes` (raw ASGI headers) or `None` (no header), `secret_token` the value given to `setWebhook`. Compared as
bytes with `hmac.compare_digest` (constant time; `str` header encoded as UTF-8 so a non-ASCII header is a plain
mismatch, not the `TypeError` `compare_digest` raises for non-ASCII `str`). A missing header is `False`. A
`secret_token` `setWebhook` would reject (not 1-256 characters of `A-Za-z0-9_-`) is a `ValueError` whose message does not
include the value; a non-`str` secret or a `header` of another type is a `TypeError`. Header lookup (case-insensitive)
is the framework's job. The name follows the Bot API parameter `secret_token`; a function, not a bot method, because
the bot does not know the secret when the user calls `set_webhook` themselves (`run_webhook` will use the same
function with the secret it sets). `tgforge.webhook` is also where `run_webhook`'s server code can live.

**Reason.** One decoding path for polling and webhooks keeps DEC-029 / DEC-044 true for both; returning nothing and
containing handler errors makes the obvious view (check, process, answer 200) correct; a module-level check works
with any framework and with secrets the bot never saw.

**Rejected.** A `secret_token=` parameter on `process_update` (mixes transport checks into dispatch; the view must
answer 403 itself anyway); a bot method `bot.check_secret_token(...)` (the bot does not hold the secret); returning
whether a handler ran (above); `msgspec.convert` for a `dict` (a second decoding path that could disagree with the
JSON one); raising for a malformed body (a 500 makes Telegram resend the same bad body); running `process_update`
in the polling workers (DEC-047 says the caller's thread or task).

## DEC-065. Built-in `run_webhook`: `127.0.0.1:8080`, answered 200 once a worker takes the update, `stop_webhook()` — `active`

Implements the built-in server of DEC-048 (backlog item "Built-in `run_webhook`").

**Signature.** `run_webhook(url, *, host="127.0.0.1", port=8080, path=None, secret_token=None, allowed_updates=None,
workers=2, ssl_context=None)` on both bots (awaited on `AsyncBot`); `url`, the address given to `setWebhook`, is the one
required argument, the rest keyword-only (DEC-051). `stop_webhook()` is its plain counterpart, like `stop_polling()`
(DEC-046): callable from a handler, another thread or task; it does nothing when no webhook is served. Both are in
`BOT_MEMBERS`, and `stop_webhook` among DEC-031's plain members. `host` defaults to the loopback address because the
server is meant to sit behind a reverse proxy that terminates HTTPS (DEC-048); `"0.0.0.0"` is one keyword away. `path`
is the path served, by default the path of `url` (`/` without one); a proxy that rewrites paths passes its own. Options
are checked before anything happens (`TypeError` / `ValueError`; an invalid `secret_token` without its value in the
message); `allowed_updates` and `workers` exactly as `run_polling` (DEC-062, DEC-063). `run_webhook` while `run_polling`
runs on the same bot (or the reverse, or a second `run_webhook`) is a `RuntimeError`. Not offered yet (keywords later if
asked): `setWebhook`'s `drop_pending_updates`, `max_connections`, `ip_address`, `certificate`, and the body and
connection limits.

**Order.** The port is bound first, then `setWebhook(url, allowed_updates=…, secret_token=…)` is called, then requests
are served: a port in use fails before Telegram's setting changes, and once `setWebhook` returns the socket already
queues Telegram's first connections. `secret_token` defaults to `secrets.token_urlsafe(32)` (256 bits, 43 characters of
`A-Za-z0-9_-`), new per run. Errors of `setWebhook` (a non-HTTPS `url` is `BadRequest`) and of binding are raised, after
the server is closed.

**Requests.** One endpoint, the same rules on both servers (`tgforge.webhook._Endpoint`): a wrong path is 404 (the query
string is ignored), a method other than `POST` 405 with `Allow: POST`, a missing, wrong or repeated secret header 403
(`check_secret_token`, DEC-064), `Transfer-Encoding` or no `Content-Length` 411 (chunked bodies are not read; Telegram
sends a length), a malformed or repeated `Content-Length` 400, more than 1 MiB 413 (an update is a few KiB). All of that
is decided from the request line and headers, before any body byte is read. A client has 10 s for the whole request
(the TLS handshake included); after that, or if it closes early, the connection is dropped without an answer. Every
answer has no body, `Content-Length: 0` and `Connection: close`: one request per connection, so no idle keep-alive
connection holds a thread or a shutdown. After the answer the server sends `FIN` and reads and drops input for at most
1 s before closing: closing a socket with unread input resets the connection, and the client could lose a 403 it has
not read yet (seen in the loopback test on Windows). Answers are logged at `DEBUG` on `tgforge.webhook` with the target
token-redacted (the path may hold the token, DEC-032); nothing is printed to stderr.

**Hand-over and the 200.** A body that passed the checks is handed to a worker as `process_update(body)` (DEC-064: the
same decoding and `UndecodableUpdate` path as any webhook view) and answered 200 at once, before its handler runs: a
slow handler must not make Telegram time out and send the update again. Handing over takes a worker slot and waits
while all `workers` are busy (DEC-047 backpressure; Telegram's own `max_connections` bounds the waiting requests), so
200 means "taken", not "handled". Workers are the polling ones: `_WorkerPool` / `_AsyncWorkers` with a new `offer(call,
stop)` that gives up when the stop comes first.

**Request head.** Both servers read the request line and the headers through one private parser (`_Head`, fed a line
at a time), so a request one refuses the other never accepts: the request line is `METHOD target HTTP/1.1` (or `1.0`)
with a token method and a target without spaces or control characters; a header line is a token name directly followed
by `:` (so `Transfer-Encoding : chunked` and a name with spaces or other non-token characters are 400), a line that
starts with a space or tab (obsolete folding) is 400, a CR or NUL inside a line is 400; a line over 64 KiB is 414 (the
request line) or 431 (a header), more than 100 headers 431. `http.server`'s own `parse_request` is not used: its
email-style header parser let `Transfer-Encoding : chunked` and folded lines through (to a 200) where the `asyncio`
parser answered 400, and it sends `100 Continue` before any check of ours. Neither server ever sends `100 Continue`;
a client that asks for it gets the final answer (403 for a wrong secret) or, after a short wait, sends its body anyway.

**Connection limit.** Each server keeps at most 200 connections open (`_MAX_CONNECTIONS`, private; Telegram opens 40 by
default and at most 100); one more is closed at once, without an answer, before a thread or task is spent on it:
`Bot` takes a non-blocking slot of a semaphore in `process_request` and gives it back when the connection's thread
ends, `AsyncBot` counts its connection tasks. A flood of idle connections then costs at most 200 threads for at most
10 s each, and the requests Telegram sends meanwhile are retried by Telegram. If a connection's thread cannot be
started (`RuntimeError: can't start new thread`), `process_request` takes the thread out of the set (so shutdown never
joins a thread that did not start), gives the slot back, closes the connection and re-raises; `socketserver` logs it
through `handle_error` and the server goes on.
Amended by DEC-159: also at most 150 per client address (a shared `Slots` replaces the semaphore and the task
count), 5 s for the request line and headers, and a `WARNING` when the total is full.

**`Bot`.** A `http.server.ThreadingHTTPServer` subclass with a plain `socketserver.StreamRequestHandler`: a daemon
thread per connection (kept in a set to be waited for at shutdown), served by a loop of `handle_request()` every 0.5 s
(a stop or Ctrl+C is seen within a tick, Windows included), not `serve_forever`, so `stop_webhook()` only sets an event.
The FQDN lookup of `HTTPServer.server_bind` is skipped (it can take seconds); `SO_REUSEADDR` is off on Windows, where it
would let a second server take the same port. The 10 s deadline is a socket timeout per read plus a timer that cuts the
connection off; cutting off is `shutdown(SHUT_RDWR)` on the raw socket (bypassing the `ssl` layer the reading thread
uses), and on Windows, where `shutdown` does not wake a read already blocked, also the C-level close of the handle
(`socket.close` would wait for the handler's `makefile` files). Cutting off (by the deadline or by shutdown) and
finishing the read are decided under one lock: the server's set of connections still reading. `abort_reading` cuts a
connection off only while it is in the set, and `stop_reading`, called once the body is read, tells whether it still
was; if not, the update is not handed to a worker. So a request is either cut off or handed over and answered, never
handed over on a dead connection (a 200 Telegram never sees would make it send the update again, a duplicate). With
`ssl_context` the listening socket is wrapped with `do_handshake_on_connect=False` and each connection's thread does the
handshake under its deadline, so a slow handshake never blocks accepting.

**`AsyncBot`.** `asyncio.start_server` (with `ssl=` and `ssl_handshake_timeout=10` when given, reader limit 64 KiB),
the head parser above fed by `readuntil(b"\n")`, then `readexactly(Content-Length)`, all under one `wait_for` of 10 s.
One thread runs every connection, so cutting off and handing over cannot race.

**Shutdown (DEC-047).** Triggers: `stop_webhook()`; Ctrl+C (`KeyboardInterrupt` on `Bot`, the task cancelled on
`AsyncBot`); a `BaseException` from a handler (kept by the workers, as in polling). Then no update is taken any more:
the server stops listening, connections still reading their request are dropped (on `AsyncBot` their tasks are
cancelled), a request already read but waiting for a worker is answered 503 (Telegram sends it again), answers being
written are finished, and the handlers in flight run to completion. `run_webhook` then returns (`stop_webhook()`) or
raises the interrupt / cancellation / kept exception; a second Ctrl+C stops the waiting as in DEC-063. The webhook is
not deleted (DEC-048): Telegram keeps the updates until a server is back, and the docstring says to call
`delete_webhook()` to switch to polling. Nothing needs confirming: each update was answered 200 when it was taken.

**Where.** The server code is private in `tgforge.webhook` (DEC-064 left room for it); the bot methods live in
`tgforge.dispatcher` next to `run_polling`. No new runtime dependency (DEC-003); a test pins `pyproject.toml`'s
`dependencies`.

**Tests.** Raw requests are fed in memory to both handlers (`BytesIO` files for `Bot`'s, a `StreamReader` and a fake
writer for `AsyncBot`'s); one loopback smoke test per bot runs `run_webhook(port=0)` on `127.0.0.1` with the Bot API
side on `httpx.MockTransport` (the bound address is read from the private `_webhook_address`); the TLS wrapping is
checked with a recording `SSLContext` subclass (`Bot`) and a patched `asyncio.start_server` (`AsyncBot`), as making a
certificate would need a new test dependency.

**Rejected.** Answering 200 after the handler finished (a slow handler makes Telegram resend; frameworks with
`process_update` can do that if they want); an unbounded queue in front of the workers (DEC-047); `0.0.0.0` by default
(exposes plain HTTP); reusing `stop_polling()` for the webhook (one name meaning two things); deleting the webhook on
stop (DEC-048); keep-alive connections (an idle connection holds a thread and the shutdown, for a saving Telegram's rate
does not need); `serve_forever` + `shutdown()` (`shutdown()` blocks and deadlocks if called from the serving thread);
the TLS handshake in `accept()` (one slow client blocks every other); reading chunked bodies (Telegram does not send
them; a smaller parser has fewer ways to be wrong).
Amended by DEC-170: the "already running" check against `run_polling` and another `run_webhook` and the setting of the
flag are one step, taken before the port is bound and undone on every exit.

## DEC-066. README examples are executed by the tests — `active`

Stage 5 closure (backlog item "Stage closure" of stage 5).

**Rule.** `tests/test_readme.py` runs every `python` code block of `README.md` in order in one namespace, like a
doctest session, with `TOKEN`, `CHAT_ID` and `SECRET` defined and `tgforge.Bot` / `tgforge.AsyncBot` replaced by
subclasses over a fake Bot API (`httpx.MockTransport`, recorded answers). `getUpdates` answers one batch that reaches
the README's handlers and then stops the bot, so `run_polling()` returns; `run_webhook` only records its arguments (no
port is bound). The test checks the replies the handlers sent and fails on any logged warning or error, so a renamed
method, a wrong parameter, a filter that no longer exists or a handler that raises shows up as a failing test. A
framework view in the README is written as a plain function (headers, body → status) so it runs without a framework.

**Consequence.** README examples share state from block to block (`bot` from "Handling updates" is the one the
"Routers", "Middleware", "Errors", "Long polling" and "Webhook" blocks use), and every block must run offline as
written. Placeholders are the three names above.

**Rejected.** Compiling the blocks only (catches syntax, not a wrong keyword or a removed method); one self-contained
script per block (repeats the setup in every example and makes the README longer).

→ Stage 6 closure: `USER_ID` joins the placeholders (`bot.state(user_id=…)`). Workers give no ordering (DEC-047), so
the fake answers a sync bot's second `getUpdates` with the second step of the README's dialog only after the bot sent
the first step's reply; the state left in the README bot's storage is checked. `import redis` / `import redis.asyncio`
give small in-memory stand-in clients while the README runs (redis-py is not a dev dependency, DEC-080), so the Redis
example runs as written; the README's `SqliteStorage` is closed by the test, since the bots never close a storage.

→ Stage 7 closure: the "Conveniences" section registers its handlers on the README's `bot` after `run_polling()` has
returned, so the test sends their updates through `bot.process_update(...)` after the blocks ran (no second polling
run in the README) and checks the requests; module-level examples (a broadcast, an `AsyncBot` with defaults) are
checked from the requests they made. The fake answers by request: a repeated identical `editMessageText` gets "message
is not modified" (the safe edit), a send to one subscriber gets `BotBlocked` (the broadcast report), a GET is the file
of `bot.download`. The album is flushed by the bot's own 1 s timer (the test waits for its reply, at most 10 s): the
README shows the real behaviour, not a test clock. Rate-limit waits pass through the patched `_sleep` of
`tests/conftest.py`, so `rate_limit=True` in the README costs no time. No new placeholder: the broadcast's chat ids are
literals in the README ("from your database").

## DEC-067. `ctx` by signature: an optional extra positional argument of handlers, middleware and `on_error` — `active`

Maintainer decision (2026-12-07), for stage 6. Implements ROADMAP "API rules" 8.

**Rule.** A handler takes `(payload)` or `(payload, ctx)`; a middleware `(update, call_next)` or
`(update, call_next, ctx)`; the error handler `(error, update)` or `(error, update, ctx)`. `ctx` is passed by position
and only when the function declares the extra parameter (DEC-052's arity rule, with one more positional parameter
allowed, still without a default and without `*args`); it is never found by parameter name (no dependency injection).
`ctx` is a `tgforge.context.Context`, one per update, shared by the middleware, the handler and the error handler of that
update, and built only when something declared it. The error handler gets `None` for `ctx` when there is no update
(an `UndecodableUpdate` whose `update_id` could not be read, DEC-060). `func=` filters do not get `ctx`: they keep one
argument, the payload; state checks use `state=` (DEC-069).

**Reason.** One optional argument keeps the simple form simple (requirement 6) and gives middleware the place DEC-043
reserved for changing what a handler sees; the same object across the chain lets a middleware prepare data for the
handler.

**Rejected.** Injection by parameter names (ROADMAP "API rules" 8); a `ctx` for handlers only (middleware could not
pass anything on); a `ctx` argument for `func=` (two filter signatures; `state=` covers the common need); an implicit
current update in contextvars (ROADMAP "API rules" 9).

→ Implemented by DEC-073.

## DEC-068. State belongs to a user in a chat — `active`

Maintainer decision (2026-12-07), for stage 6.

**Key.** A state key is `(chat_id, user_id)`: the author of the update in the chat the update belongs to. In v1
neither the forum topic (`message_thread_id`) nor the business connection is part of the key. An update with an author
but no chat (an inline query, a callback query from an inline message, …) uses the user's private chat
(`chat_id = user_id`). An update with no user (a channel post, a message sent on behalf of a chat without `from`, a
`message_reaction_count`, …) has no state: `ctx.state` and `state=` are not available for it (`state=` is not offered on
kinds whose payload never has a user). Where the author and the chat are read is a generated per-kind table, like
`CHAT_TYPE_PATHS` (DEC-053). `bot.state(user_id=…, chat_id=…)` addresses a key directly; `user_id` alone means the
user's private chat.

**Reason.** "User in chat" is what a dialog is: the same user in a group and in private keeps two independent dialogs,
and two users in one group do not share a step. It is also what ROADMAP "API rules" 9 (`user_id=…, chat_id=…`)
describes.

**Rejected.** Per user (a group dialog would leak into private); per chat (users of a group would overwrite each
other's step); a key strategy chosen on the bot (one more option to explain for no common need; can be added later);
topics and business connections in the key (rare; additive later).

→ The key is computed by `tgforge.dispatcher._state_key_parts`; a message sent on behalf of a chat (`sender_chat`
set: an anonymous group admin, a channel, an automatic forward) has no key (DEC-073).

→ The key also carries the bot id, so bots sharing a storage do not share state (DEC-082).

## DEC-069. State is `str | None`, data a JSON dict; `state=` matches by name, `""` no state, `"*"` any state — `active`

Maintainer decision (2026-12-07), for stage 6.

**Values.** A state is a `str` (a `StrEnum` member works, being a `str`) or `None` (no state); `""` is not a stored
state (setting it is the same as clearing). The data of a key is a `dict[str, Any]` that JSON can carry (it is stored
by the sqlite and redis storages); anything else is a `TypeError` when written, not when read back.

**`state=` filter.** A `str` or a list of them (OR, DEC-041): a name matches that state; `state=""` matches only when
no state is set; `state="*"` matches any set state. A handler without `state=` matches in any state, set or not
(DEC-053: an absent filter filters nothing). An empty list is a `ValueError`, a non-string a `TypeError`, at
decoration time.

**Reason.** Strings are what every storage can keep and what an agent writes without an import (requirement 5);
`""` and `"*"` give the two common special cases without a sentinel import, while `None` keeps meaning "no filter" like
every other filter parameter (DEC-051, DEC-053).

**Rejected.** State-group classes (aiogram's `StatesGroup`: an import and a class per dialog); `state=None` meaning "no
state" (it would break DEC-053's meaning of `None`); arbitrary picklable data (unsafe and not portable between storages).

→ The `state=` filter: DEC-077.

## DEC-070. `ctx.state` / `ctx.data` are a session saved after the handler; `bot.state(...)` the explicit handle; `bot.data` a plain dict — `active`

Maintainer decision (2026-12-07), for stage 6. Implements ROADMAP "API rules" 9.

**Session.** `ctx.state` and `ctx.data` are the state and the data of the author of the current update (DEC-068). The
record is loaded lazily, at most once per update, the first time `state=` or `ctx` needs it; `ctx.state = "step"` and
changes to `ctx.data` are plain attribute and dict operations (no `await`, the same on both bots) and are written back
once after the handler returns. When the handler raises, nothing is written. Reading `ctx.state` for an update without
a user is a `RuntimeError` naming the kind.

**Explicit handle.** `bot.state(obj, /)` (a payload with an author) or `bot.state(*, user_id=…, chat_id=…)` returns a
handle with `get()`, `set(state, /)`, `clear()`, `get_data()`, `set_data(data, /)` and `update_data(**values)` — plain
methods on `Bot`, coroutines on `AsyncBot` (DEC-031). It works anywhere (admin tools, schedulers, another thread) and
reads and writes the storage directly.

**`bot.data`.** A plain in-process `dict`, the same object for the bot's lifetime, never persisted and not locked: it
holds shared objects (database pools, configuration), which often cannot be serialized.

**Reason.** A session keeps dialog code free of storage calls and identical on `Bot` and `AsyncBot` (property access
cannot be awaited); not saving after an exception keeps a failed step from half-advancing the dialog.

**Rejected.** Awaited methods on `ctx` (`await ctx.state.set(...)`: two spellings between bots, more noise); saving
after a raising handler; a persisted `bot.data` (non-serializable contents are its main use).

## DEC-071. Storages: memory, sqlite (stdlib) and redis (redis-py extra); optional `ttl=`, off by default — `active`

Maintainer decision (2026-12-07), for stage 6.

**Storages.** `MemoryStorage` and `SqliteStorage` (standard library `sqlite3`) need no new runtime dependency;
`RedisStorage` (a sync `redis.Redis`) and `AsyncRedisStorage` (a `redis.asyncio.Redis`) use redis-py, installed by the
optional extra `tgforge[redis]` (DEC-003). Storages keep opaque records under a bare key (no prefix; only the redis
storages add `prefix=`, default `"tgforge:"`, since a Redis database is often shared); tgforge owns the record format,
which leaves room for the persisted dialog step of a later `ctx.ask` (ROADMAP "Later").

**Sync and async.** There is a sync `Storage` and an `AsyncStorage` protocol. `Bot` accepts only a sync `Storage` (an
`AsyncStorage` is a `TypeError` at construction). `AsyncBot` accepts an `AsyncStorage`, called directly, or a sync
`Storage`, which it runs through `asyncio.to_thread` unless the storage declares itself non-blocking (`MemoryStorage`),
then it calls it directly. So `MemoryStorage` and `SqliteStorage` are sync storages usable by both bots, `RedisStorage`
by both (on `AsyncBot` through a thread) and `AsyncRedisStorage` by `AsyncBot` only.

**`ttl=`.** Expiry is a storage constructor option only: `ttl=` (seconds, a positive number) after which a key's state
and data expire; the default `None` means no expiry. `set()` takes no TTL, so a custom storage stays three methods.
Storages that measure time themselves (`MemoryStorage`, `SqliteStorage`) take an injectable `clock=`.

**Tests.** One conformance suite runs on every storage, its TTL checks with a patched clock. Redis is tested offline
over a small hand-written in-memory fake client (sync and async, with its own injectable clock) implementing only the
commands used; no Redis server and no `fakeredis` dependency.

**Reason.** Memory for development and tests, sqlite for a single-process bot that survives restarts without a server,
redis for deployments that already have one; expiry is a common need for abandoned dialogs but surprising as a default.

**Rejected.** Redis as a hard dependency (DEC-003); `fakeredis` (a large dev dependency for a few commands); expiry on
by default (a dialog would silently disappear); a per-call TTL in `set()` (every storage would have to support it, for
no use the constructor option does not cover); only async storages on `AsyncBot` (sqlite and a sync redis client would
need a second implementation each).

→ The protocols, the record format, the key and `MemoryStorage` are in DEC-074.
Amended by DEC-179: expiry is on by default (30 days after the last write, `DEFAULT_STATE_TTL`), `ttl=None` turns it
off; every built-in storage takes `max_record_size=` (1 MiB by default).

## DEC-072. Updates of one state key are not interleaved: a per-key in-process lock — `active`

Maintainer decision (2026-12-07), for stage 6. Narrows DEC-047's "no ordering guarantee" for state.

**Rule.** With `workers > 1`, two updates of the same author in the same chat (DEC-068) that use state do not run
their load → handler → save at the same time: the update holds an in-process lock for its key from the first state read
until the write-back. Updates of different keys, and updates that do not use state, stay concurrent. Across processes
(several bot instances on one redis) the rule is last write wins, and the docs say so.

**`bot.state(...)` does not take the lock.** Its reads and writes go straight to the storage: a handler calling
`bot.state(...)` for its own key while its session holds the lock would otherwise deadlock. So a write through
`bot.state(...)` (from a handler, another thread or a scheduler) races with a session like a write from another
process: when the session then saves (it changed `ctx.state` / `ctx.data`), the session's record wins; when it changed
nothing it writes nothing, and the `bot.state(...)` write stays. The docs say this too.

**Reason.** Without it two fast messages of one user read the same step and the second save overwrites the first, a
bug that appears only under load.

**Rejected.** Last write wins in one process (the bug above); per-chat ordering queues for every update (DEC-047);
compare-and-set versions in the storages (every storage gets harder to write; a cross-process need is not in v1);
`bot.state(...)` taking the lock (the deadlock above; a re-entrant lock would not help across threads).

→ Implemented by DEC-078.

## DEC-073. `Context`: a generic read-only holder in `tgforge.context`, built lazily per update from generated author tables — `active`

Implements DEC-067 (backlog item "`ctx` by signature and the `Context` object").

**Public name.** `Context` lives in `tgforge.context` (`__all__ = ["Context"]`), imported by the package as an
attribute like `router` (DEC-033); the top level does not grow. It is `Generic` in the bot it comes from:
`ctx: Context[Bot]` / `ctx: Context[AsyncBot]` types `ctx.bot`; an unannotated `ctx` works the same. Attributes are
read-only properties over `__slots__`: `bot`, `update` (the whole `Update`, also in a handler that got the payload),
`user` (`User | None`) and `chat` (`Chat | None`). The constructor is `Context(bot, update, user, chat, /)`: the bot
builds it, user code does not; later items add the session to it.

**Author and chat: generated tables.** `_generated/handlers.py` gets two tables beside `CHAT_TYPE_PATHS` (DEC-053):
`USER_PATHS` (kind → attribute paths to a `User`) and `CHAT_PATHS` (kind → paths to a `Chat`), tried in order, the
first value that is not `None` winning; a kind without a source is absent and gives `None`. Generator rules: the
author is the payload field `from` (Python `from_user`) of type `User`, else `user` of type `User` (a reaction, a poll
answer, a business connection, a managed bot, a subscription); other users of a payload (`via_bot`,
`new_chat_members`, `sender_business_bot`) are not the author. The chat is the payload's `chat` of type `Chat`, then
`message.chat` when every member of the `message` type has one (`CallbackQuery`) — the sources of `chat_type=`
without `InlineQuery.chat_type`, which is a string, not a chat (one helper `_has_chat` serves both). So a channel
post has `user=None` (no `from`), an inline query and a callback query from an inline message `chat=None`, a
`chat_boost` / `poll` no user. The dispatcher reads the tables (`_build_context`); an update of a kind this version
does not know gets `user=None`, `chat=None`. The tables are not in `__all__`.

**Placeholder authors and the state author.** A message sent on behalf of a chat (an anonymous group admin, a channel,
an automatic forward from a linked channel) has `sender_chat` set and a placeholder `from` (`GroupAnonymousBot`,
`777000` "Telegram"). `ctx.user` stays a plain mirror of the author field, so it may be that placeholder; check
`ctx.update` / the payload's `sender_chat` when it matters. State needs a real author (DEC-068), so a third generated
table, `SENDER_CHAT_PATHS` (kind → the payload's own `sender_chat` of type `Chat`: the `Message` kinds; a callback
query on such a message is pressed by a real user and is not affected), marks those updates, and the private helper
`tgforge.dispatcher._state_key_parts(update) -> (chat_id, user_id) | None` is the one source of the state key for the
state items: `None` without an author or with a sender chat set; otherwise the chat of `ctx.chat`, or the user's
private chat (`chat_id = user_id`) when the update has none.

**Built only when declared, one per update.** Registration records whether the function declared `ctx`
(`_Handler.takes_ctx`, `_Wrapper` for middleware, `_error_takes_ctx`), so dispatch never inspects signatures.
`_dispatch` creates a `_ContextSlot` per update that builds the `Context` the first time a middleware, the matched
handler or the error handler asks for it, and returns the same object afterwards; nobody asking means nothing is
built. The error handler of an error escaping the chain gets the update's slot (the very object its middleware and
handler had); an `UndecodableUpdate` reported after a batch or by `process_update` is a separate event and gets a
`Context` of its kind-less update (built when declared), or `None` when there is no update.

**Signature rule** (`_takes_ctx`, replaces DEC-052's / DEC-059's / DEC-060's exact count): `n` positional parameters
(the payload; `update, call_next`; `error, update`) or `n + 1`, where the extra last one has no default; no `*args`,
no required keyword-only parameter. A defaulted extra parameter is a `TypeError` that says why ("ctx is passed only
when declared, so it takes no default"): with a default, whether `ctx` arrives would be invisible at the call site.
A callable without a readable signature is accepted as before and gets no `ctx`. `Router` checks the same at
decoration and the bot computes `takes_ctx` again at include.

**Typing.** The handler `TypeVar`s of the three generated mixins are bound to two generic aliases in
`handlers.py`: `_Handler[Payload] = Callable[[Payload], object] | Callable[[Payload, Context[Any]], object]` (`Bot`,
`Router`) and `_AsyncHandler[Payload]` with `Awaitable[object]` results (`AsyncBot`); `Context[Any]` because the
generated module cannot import the bots (they import it), and any `Context[...]` annotation is accepted. `handlers.py`
imports `tgforge.context` at runtime, so `context.py` imports nothing from the package outside `TYPE_CHECKING`. The
bounds of `middleware` and `on_error` are unions of both shapes the same way. `func=` keeps one argument (DEC-067).

**Reason.** A per-update slot gives "same object everywhere" and "nothing built unless declared" with one attribute
check per call; generating the author tables keeps `ctx.user` / `ctx.chat` right for new kinds with no hand edits,
like `chat_type=`, and gives the state items (DEC-068) their key source.

**Rejected.** `Context` computing its author itself (it would import the generated tables, which import it: a
cycle); a non-generic `Context` with `bot: Bot | AsyncBot` (every `ctx.bot.send_message` would type as a union of a
result and a coroutine); reading `ctx`'s need from the signature at every update (slow, and the checks belong at
registration); a defaulted `ctx` meaning "pass it" (above); the author as the first `User` field of any name (a
message's `via_bot` or `new_chat_members` would win for some kinds); `ctx.chat` falling back to `InlineQuery.chat_type`
(a string, not a `Chat`); the tables in `updates.py` (they serve the dispatcher, like `CHAT_TYPE_PATHS`).

→ `Context` gains `album`, the parts of a collected album (DEC-089, DEC-109).

## DEC-074. `tgforge.state`: three-method storage protocols, a versioned JSON record, `MemoryStorage` — `active`

Implements DEC-068, DEC-069 and DEC-071 (backlog item "Storage protocol and the memory storage").

**Module.** `tgforge.state` is a public package (imported by `tgforge` as an attribute, not in the top level's
`__all__`, DEC-033) re-exporting the `__all__` of its private modules: `_storage` (`Storage`, `AsyncStorage`) and
`_memory` (`MemoryStorage`); the later storages add their modules the same way (`tgforge.state.redis` stays a separate
public submodule, it needs the extra). The record codec, `tgforge.state._record`, is private: users never see a record.

**Protocols.** `Storage` and `AsyncStorage` are `typing.Protocol`s of three positional-only methods over opaque
records: `get(key, /) -> bytes | None` (`None` when missing or expired), `set(key, value, /)`, `delete(key, /)` (a
missing key is not an error); awaited on `AsyncStorage`. They are not `runtime_checkable`: `isinstance` could not tell a
sync storage from an async one (same method names), so the bots tell them apart by whether `get` is a coroutine
function. Non-blocking is a class attribute `nonblocking = True`, read with `getattr(storage, "nonblocking", False)`
and deliberately not a protocol member, so a custom storage stays three methods and counts as blocking unless it says
otherwise.

**Key.** `state_key(chat_id, user_id)` gives `"<chat_id>:<user_id>"` (the chat first, as in the `(chat_id, user_id)` of
DEC-068), with no prefix; only the redis storages add theirs.

**Record.** A `msgspec.Struct` `Record(state, data, step, extra)` encoded by `dump_record` as compact JSON
`{"v": 1, "state": ..., "data": {...}}` plus `"step"` only when set. `v` (`RECORD_VERSION`) grows only for a change
an older tgforge could not read correctly; an additive field keeps the version. `load_record` keeps the fields it does
not know in `extra` and `dump_record` writes them back (known fields win), so an older tgforge sharing a storage with a
newer one does not erase the newer one's fields; a record with `v` above `RECORD_VERSION` is a `ValueError` saying the
record was written by a newer tgforge and to upgrade; bytes that are not a record (not JSON, not an object, no valid
`v`, a wrong-typed `state` / `data`) are a `ValueError` too. `step` is the reserved slot for the persisted dialog step
of a later `ctx.ask` (ROADMAP "Later"): `None` today, JSON-checked like `data`. `state=""` and a `StrEnum` state are
written as `null` and as the plain string value (DEC-069).

**What JSON can carry.** Checked at write, recursively, before encoding: `dict` (subclasses too) with `str` keys,
`list`, and exactly `str`, `int`, `float`, `bool`, `None`; an enum member that is a `str` / `int` / `float`
(`StrEnum`, `IntEnum`) passes, as a value or a key, and is written as its plain value. Everything else is a `TypeError`
naming the path (`data['cart'][1] is a tuple`), as DEC-069 says: a `tuple`, `set`, `bytes`, `datetime`, a non-`str`
key, a non-enum subclass of `str` / `int` / `float` (it would come back as the base type, and `msgspec`'s own error
would not say where it is), a non-finite float (`nan`, `inf`) and a container that contains itself — even where
`msgspec` would encode it, because it would come back as something else (a `list`, a base64 `str`, an ISO `str`, a
`str` key). A rejected write leaves the stored record unchanged.

**`ttl=`.** One shared check, `_check_ttl`: `None`, or a positive finite `int` / `float` (`ValueError` for zero,
negative, `nan`, `inf` — "no expiry" is `None`; `TypeError` for a `bool` or a non-number). A key expires `ttl`
seconds after its last write, i.e. when `clock() >= written + ttl`; every write restarts the countdown.

**`MemoryStorage(*, ttl=None, clock=time.monotonic)`.** A dict of `key -> (bytes, expiry time or None)` behind one
`threading.Lock` held only for the dict operation; `nonblocking = True`. Expiry is checked on read (an expired key is
removed and reads as `None`); with `ttl` set, expired keys nobody reads are swept on write, a full sweep at most once
per as many writes as keys it left (amortised O(1) per write), so abandoned dialogs do not keep memory. A non-`str`
key or a non-`bytes` value is a `TypeError`. No `__len__` (an empty storage must not be falsy) and no `close()`.

**Conformance suite.** `tests/storage_contract.py` (a helper module; its asserts are rewritten via
`pytest.register_assert_rewrite` in `conftest.py`): `CASES` (name → `async def case(harness)`), `run_sync_case` and
`run_async_case` (each case in its own `asyncio.run`, so async clients bind to that loop), a `FakeClock`, and a
factory `make(*, ttl, clock)` per storage; storages with `close()` (plain or async) are closed after the case. Records
go through the real codec. `MemoryStorage` runs it with both runners (the async one through a thin `AsyncStorage`
wrapper, which also checks the runner itself).

**Reason.** Bytes and a bare key are the smallest contract that sqlite, redis and a user's own storage can all meet;
keeping the format, the key and the validation in one private codec means a format change (the `ctx.ask` step) never
touches a storage, and an older tgforge neither corrupts nor drops a newer one's records.

**Rejected.** Storages receiving a `Record` or a dict (each would serialize on its own, and a custom one could get the
format wrong); `msgspec`'s permissive encoding of `tuple` / `set` / `datetime` (a value that changes type on the way
back is a bug found late); dropping unknown fields on read (an older instance would erase a newer one's data); a
`nonblocking` protocol member (every custom storage would need it); a sweeping background thread in `MemoryStorage`
(a thread per storage for a cleanup that writes can do).

→ The key format is `"<bot_id>:<chat_id>:<user_id>"` (DEC-082).

## DEC-075. `bot.state(...)`: a stateless handle per key, `storage=` adapted once per bot — `active`

Implements DEC-068, DEC-070, DEC-071 (backlog item "`bot.state(...)`").

**Call.** `bot.state(obj=None, /, *, user_id=None, chat_id=None)` is a plain method on both bots (it does no I/O; it
joins `BOT_MEMBERS` and the plain members of DEC-031's identical-API test) and returns `tgforge.state.StateHandle`
(`Bot`) or `tgforge.state.AsyncStateHandle` (`AsyncBot`), both public in `tgforge.state.__all__` so they can be
annotated. `obj` is a payload of an update: its kind is the first kind of `UPDATE_KIND_TYPES` whose type it is
(`tgforge.dispatcher._payload_kind`), and the key comes from `_payload_state_key_parts(kind, obj)`, the body of
`_state_key_parts` (DEC-073), so both read the same generated tables; kinds sharing a payload type share their paths (a
test checks it). Errors: a payload and ids together, `chat_id` without `user_id`, nothing at all, an object that is no
payload type, a non-`int` (or `bool`) id → `TypeError`; a payload with no key (no user, `sender_chat` set) →
`ValueError` saying it has no state. `user_id` alone is the private chat (`chat_id = user_id`). Ids are not
range-checked.

**Handle.** It holds the storage and the key string only: every method reads (and writes) the storage there and then,
nothing is cached, so two handles of one key always agree; no lock (DEC-072). `set(state)` / `set_data(data)` /
`update_data(**values)` are read-modify-write of the record, keeping the other part and the record's unknown fields
(DEC-074); `set` checks `str | None` before reading (`TypeError`), `set(None)` and `set("")` clear the state and keep
the data (DEC-069's "the same as clearing" is read as clearing the state; `clear()` removes both). A write that
leaves nothing (no state, empty data, no `step`, no unknown fields) deletes the key instead of storing an empty
record, so the storage does not fill with empty records and a read gives the same answer. `clear()` is one
`delete`. `get_data()` returns the freshly decoded dict (changing it changes nothing stored). `update_data` returns
`None` like `set_data`. `repr` shows the key.

**`storage=`.** Last keyword option of both constructors, default `None` = a new `MemoryStorage` per bot. Sync or
async is told by whether `get` / `set` / `delete` are coroutine functions (DEC-074); an object missing one of them,
or mixing coroutine and plain methods, is a `TypeError` at construction on both bots; `Bot` rejects an async one.
`AsyncBot` adapts the storage once at construction into an `AsyncStorage`: itself, a private `_DirectStorage`
(sync, `nonblocking` truthy: called in the loop's thread) or `_ThreadedStorage` (`asyncio.to_thread` per call), so the
handle and the later session only ever await three methods. The storage is kept privately (`_storage`); no public
`bot.storage` member.

**Reason.** A handle without a cache cannot go stale between calls made from different places (a scheduler, another
thread), which is what `bot.state(...)` is for (DEC-070); adapting once keeps the per-call cost to one attribute
lookup and one place that knows the three storage flavours.

**Rejected.** A handle caching the record (stale across handles); `set("")` clearing the data too (a dialog step
reset would lose collected answers; `clear()` does that); storing an empty record (storage clutter, and an empty record
and a missing key would then be two forms of one value); accepting an `Update` or a `User` as `obj` (not in the API
rule; additive later); detecting the storage flavour with `isinstance` on the protocols (they are not
`runtime_checkable`, DEC-074).

## DEC-076. The `ctx.state` / `ctx.data` session: made with the `Context`, read once, saved after the chain if changed — `active`

Implements DEC-070 (backlog item "`ctx.state`, `ctx.data` and `bot.data`").

**Where it lives.** A private session (`tgforge.state._session`: `SyncSession` for `Bot`, `AsyncSession` for
`AsyncBot`) is made by the update's `_ContextSlot` together with the `Context` and attached to it (a private slot);
`Context.state` (read and assign) and `Context.data` (read-only attribute, a plain mutable `dict`) delegate to it. The
key is `_payload_state_key_parts` of the update (DEC-073) through `state_key` (DEC-074) and the storage is the bot's
adapted `_storage` (DEC-075), so the session, `bot.state(...)` and the storages share one key and one record codec.
No `Context` built (nobody declared `ctx`) means no session and no storage access. A `Context` built by hand has no
session: `ctx.state` is a `RuntimeError`.

**When it is read.** At most once per update, lazily: the first time `ctx.state` or `ctx.data` is used, so a `ctx`
used only for `ctx.user` reads nothing. That holds on `Bot` and on `AsyncBot` over a non-blocking sync storage
(`MemoryStorage`, `nonblocking = True`: the session calls the sync storage directly, unwrapping the bot's
`_DirectStorage`). On `AsyncBot` over an `AsyncStorage` or a blocking sync storage (run in a worker thread) a property
cannot await, so there, as a technical consequence only, the record is read (awaited) when the `ctx` is first handed
to a middleware, the handler or the error handler, for an update that has a key: one read per such update whose
`ctx` is declared. If that read fails for the error handler's `ctx` (often the error being reported), the error
handler still runs with the `ctx`, whose `ctx.state` / `ctx.data` then raise `RuntimeError`; the read is not
retried before it. An update without a
key (no user, `sender_chat` set, a kind this version does not know) is never read; `ctx.state` / `ctx.data` on it is
a `RuntimeError` naming the kind.

**When it is saved.** Once, after the whole middleware chain and the handler returned without an exception, so changes
a middleware makes before or after `call_next()` are saved with the handler's (also when no handler matched). Nothing
is saved when a middleware, a filter or the handler raises; the error handler sees the unsaved values and its own
changes are not saved either. A session never read is not saved. "Changed" is decided by encoding: the record is
encoded at load and again at save, and equal bytes mean no write, so in-place changes deep inside `ctx.data` count
and assigning the same values does not. A record left empty (no state, empty data, no `step`, no unknown fields) is
deleted, like `bot.state(...)` (DEC-075). Data JSON cannot carry is the record codec's `TypeError` at save; it goes
to the error handler and the stored record stays as it was. Assigning `ctx.state` checks `str | None` at once
(`TypeError`); `""` clears it (DEC-069).

**`bot.data`.** A read-only property of `_BotCore` returning one `dict` made in the constructor (the attribute cannot
be replaced, the dict is changed in place); in `BOT_MEMBERS`, and DEC-031's identical-API test checks it as a
property shared by both bots.

**Reason.** Making the session with the `Context` keeps "nothing unless declared" from DEC-067 and gives the later
`state=` filter and per-key lock (DEC-072) one place to read and hold the record; comparing encodings is exact for
nested changes without wrapping the dict; saving after the chain lets a middleware own part of the data.

**Rejected.** Reading on `AsyncBot` early for every storage (a handler not using state would read a `MemoryStorage`
for nothing; the maintainer chose lazy plain attributes); reading lazily in the property from an `AsyncStorage` or a
threaded one (it cannot await);
saving right after the handler, inside the chain (a middleware's changes after `call_next()` would be lost, or saved
even when the middleware then raises); a dirty flag set by `ctx.state` assignment and a wrapped `dict` (nested
changes such as `ctx.data["cart"].append(...)` would be missed); a `ctx.data` setter (a dict changed in place is
enough; additive later).

→ The state= filter makes the session without a Context and may read the storage: DEC-077.
→ The session holds the per-key lock of DEC-072: DEC-078.

## DEC-077. `state=`: a filter on every kind with an author, reading the update's session, after the cheap filters — `active`

Implements the `state=` filter of DEC-069 (backlog item "`state=` filter") on the engine of DEC-053 and the session of
DEC-076.

**Where.** On every decorator whose payload has an author: the kinds of the generated `USER_PATHS` (DEC-073), so the
generator adds it with no list of its own (`kind_filters`). At 10.5 that is the `Message` kinds, `business_connection`,
`message_reaction`, `inline_query`, `chosen_inline_result`, `callback_query`, `widget_query`, `shared_widget_query`,
`shipping_query`, `pre_checkout_query`, `purchased_paid_media`, `poll_answer`, `my_chat_member`, `chat_member`,
`chat_join_request`, `managed_bot` and `subscription`; not `poll`, `message_reaction_count`, `chat_boost`,
`removed_chat_boost`, `deleted_business_messages` or `stopped_message_generation` (DEC-068: no state where the payload
never has a user). The table is by payload type, not by kind name, so `on_channel_post` takes it too although a
channel post has no `from` and never matches: special-casing kind names would be a hand list beside the generated
ones, and the rule below already gives the right answer. Annotated `str | Sequence[str] | None`, keyword-only
(DEC-051); a `StrEnum` member is a `str` and is kept as its plain value, as the storage keeps it (DEC-074).

**Match** (DEC-069). A name matches that state; `""` only when no state is set; `"*"` any state that is set; a list
is any of its values (`["", "*"]` matches every update that has a key). An update without a state key — no author, a
message sent on behalf of a chat, the same rule as `ctx.state` (`_payload_state_key_parts`, DEC-073) — matches no
`state=`, not even `""`, and reads nothing: "no state" would otherwise hide that the update cannot have one. Values
are checked with DEC-053's string-filter rule when the decorator is called: an empty list is a `ValueError`, a
non-`str` (`bytes`, a set, a number, `bool`) a `TypeError`. `"*"` and `""` are reserved by the filter only; storing them
as a state is not this item's concern (`""` already clears, DEC-069).

**Check order.** `chat_type`, `content`, `commands`, `text`, `regexp`, `data`, `prefix`, `state`, `admin_only`, `func`:
after every payload filter (no I/O), before `admin_only=` (one request per check) and `func=` (the user's callable). A
storage read is cheaper than a Bot API request and a dialog handler usually narrows by state first, so `admin_only=`
runs only for updates in the right step; a `commands=` or `content=` miss never reads the storage.

**One read per update, shared with `ctx.state`.** A `Check` gets a `takes_state` flag; the dispatcher calls such a
check with the update's session instead of the payload. The session is made by the update's `_ContextSlot` on first
use, on its own when no `ctx` is declared (no `Context` is built for a filter) and given to a `Context` built later, so
however many `state=` handlers are tried, and whatever `ctx.state` reads afterwards, the record is read at most once
and is the same record the handler changes. On `Bot`, and on `AsyncBot` over a non-blocking storage (`MemoryStorage`),
the check reads it lazily through the session; on `AsyncBot` over an `AsyncStorage` or a blocking sync storage the
dispatcher awaits the session's `load()` before the first `state=` check (DEC-076's eager awaited read, moved to the
first point it is needed). A session read only by the filter is unchanged and so not written (DEC-076's encoding
comparison); a middleware assigning `ctx.state` before `call_next()` steers which `state=` handler matches, since both
read one session.

**Errors.** A failed read is raised from the filter like `admin_only=`'s request (DEC-057): no handler runs, later
handlers included, and the error handler gets it; on `AsyncBot` over an awaited storage the read is not retried for the
error handler's `ctx` (DEC-076). Treating a failed read as "no state" would run the first step of a dialog over a user
who is in the middle of one.

**No storage, no registration error.** Every bot has a storage (`MemoryStorage()` by default, DEC-075), so `state=` is
never without one and registration checks nothing about it; a `Router` does not know its bot and checks only the values.
The per-key lock of DEC-072 (its own item) will be taken at the session's first read, which this filter shares.

**Reason.** Reading the state through the session keeps one read per update and one source of truth between the filter
and `ctx.state`, and the flag keeps every other check a plain function of the payload (`func=` still never gets `ctx`,
DEC-067).

**Rejected.** A `state=` check calling `bot.state(...)` (a second read, and a record that can differ from `ctx.state`'s
within one update); building a `Context` for the filter (nothing unless declared, DEC-067); `state=` before the
payload filters (a storage read for updates a `commands=` would drop) or after `admin_only=` (a request for updates in
the wrong step); `state=""` matching updates without a key; a registration error when the storage is missing (there is
always one); the kinds of `state=` as a hand list in the generator (drifts from `USER_PATHS`).

→ The lock is taken where the filter gets the session: DEC-078.

## DEC-078. The per-key state lock: held by the session from its first read to the end of the dispatch — `active`

Implements DEC-072 (backlog item "Concurrency safety under `workers=`").

**Table.** Each bot has a private table of per-key locks (`tgforge.state._lock`: `SyncKeyLocks` of `threading.Lock`
on `Bot`, `AsyncKeyLocks` of `asyncio.Lock` on `AsyncBot`; `bot._state_locks`). A key's lock is made by the first update
that needs it and dropped when the last one holding it or waiting for it releases it (a count per key, changed under one
short-held mutex on `Bot`; on `AsyncBot` only the loop's thread touches the table), so the table is empty whenever no
update uses state and never grows with the number of users. A wait that ends in an exception (a cancelled task, a
`KeyboardInterrupt`) takes its count back. The key is the session's key (DEC-076), the same string the storage
gets.

**When it is taken.** By the update's session (DEC-076), at most once per update:

- On `Bot`: at the session's first read, i.e. the first `ctx.state` / `ctx.data` or `state=` check (a blocking wait in
  the worker thread). A handler that never touches state, or uses `ctx` only for `ctx.user`, takes nothing. A failed
  read keeps the lock, so the error handler reading `ctx.state` does not wait for its own update.
- On `AsyncBot`: awaited when the update's `ctx` is handed to a middleware, the handler or the error handler, or the
  session to a `state=` check, for an update that has a key, whatever the storage. A property cannot await, and with a
  non-blocking storage (`MemoryStorage`) the record is still read lazily in the property (DEC-076), which could not wait
  for a lock held by another task. So on `AsyncBot` "uses state" means "declares `ctx` or meets a `state=` check": a
  handler declaring `ctx` only for `ctx.user` waits for another update of the same key, a technical consequence of the
  same kind as DEC-076's early read. An uncontended `asyncio.Lock` is taken without yielding, so the cost without
  contention is a dict lookup.

An update without a key (no user, `sender_chat` set, an unknown kind) never takes a lock.

**When it is released.** In a `finally` at the end of `_dispatch`: after the save, or after the error handler when the
chain raised (the error handler sees the update's unsaved session, DEC-076, and must not race a second update reading
the stored one), and on a `BaseException` too. An error handler called for an event outside a dispatch
(`UndecodableUpdate`) gets a slot of its own, released after it.

**After the update.** The release also finishes the session: from then on `ctx.state` / `ctx.data` (read or assigned)
on a `ctx` kept past its update (a timer, another thread) is a `RuntimeError` ("used after the update was handled"),
whether or not the record was read during the update. Otherwise a first read there would take the key's lock after the
release and nothing would ever let it go, hanging every later update of that author; and nothing done there would be
saved anyway. `bot.state(...)` is the way to reach state outside the handling of an update. On `Bot` the session's
first read and its release are serialized by a small per-session mutex, so a read racing the release either finishes
under the lock (released by the release) or raises. A wait for the key's lock that ends in an exception (a
`KeyboardInterrupt`, a cancelled task) leaves neither the lock held nor the session marked as holding it.

**`bot.state(...)`.** Takes no lock (DEC-072): a handler may call it for its own key without waiting for itself; what it
writes while a session holds the key is overwritten by that session's save when the session changed something, kept
when it did not (the session writes nothing then, DEC-076). The `Bot.state`, `Context.state` and `run_polling`
docstrings say it, and that between processes the last write wins.

**Not guarded.** A handler that dispatches another update of its own key in its own thread or task
(`process_update(...)` called from a handler) waits for itself; nothing in tgforge does that.

**Reason.** Taking the lock in the session keeps it in the one place that reads and saves the record, so the filter,
the middleware and the handler share one acquisition; a count per key drops locks without a sweep; on `AsyncBot` the
handover is the last point where waiting is possible.

**Rejected.** One lock per update for every update with a key (serializes updates that use no state; DEC-072); weak
references to drop free locks (a lock nobody refers to while a waiter is about to take it could be replaced, two
holders at once); a sweep of free locks (work proportional to the users); on `AsyncBot` trying the lock without waiting
in the property (a contended key would have to fail or block the loop); on `AsyncBot` reading every storage early to
take the lock at a read (the maintainer chose lazy reads for `MemoryStorage`, DEC-076); releasing before the error
handler (a second update could read the stored record while the error handler still looks at the unsaved one, and on
`Bot` the error handler's own lazy read would take the lock again).

→ DEC-083 (a lazy lock on `AsyncBot`) was withdrawn; the handover-time lock above stands (DEC-097).

## DEC-079. `SqliteStorage`: one lazily opened connection behind a lock, one table checked by its columns, expiry stored per row — `active`

Implements DEC-071 (backlog item "SQLite storage").

**Shape.** `SqliteStorage(path, *, ttl=None, clock=time.time)` in `tgforge.state` (module `_sqlite`): `path` a `str` or
an `os.PathLike` of `str` (a `bytes` path is a `TypeError`), `":memory:"` included (a database of that storage only).
A sync `Storage` that counts as blocking (`nonblocking = False`, spelled out): `Bot` calls it in its worker threads,
`AsyncBot` through `asyncio.to_thread` (DEC-075). Only the standard library `sqlite3`; runtime dependencies unchanged.

**Connection.** Nothing is opened at construction (a bot module can build its storage at import without creating a
file); the first `get` / `set` / `delete` opens one connection (`check_same_thread=False`, `isolation_level=None`)
shared by all threads behind one `threading.Lock`, held for one statement or one write transaction. A failed open (a
bad path, an incompatible table) closes the connection and raises; the next call tries again. Default journal mode
(no WAL: it would leave `-wal` / `-shm` files next to the user's database and changes a database-wide setting) and
`sqlite3`'s default 5 s busy timeout for another process holding the file.

**Schema.** One table `tgforge_state (key TEXT PRIMARY KEY NOT NULL, value BLOB NOT NULL, expires REAL) WITHOUT ROWID`
and a partial index on `expires` (rows with an expiry only), created in a `BEGIN IMMEDIATE` transaction on first use
when the database has no such table, so the file may hold the application's own tables. The schema's version is its
column list, checked on open (`PRAGMA table_info`): a table of another shape is a `RuntimeError` naming both column
lists. `PRAGMA user_version` is not used: it belongs to the whole database, and an application sharing the file may use
it for its own migrations. A later layout change adds a migration keyed on the old column list.

**Expiry.** `expires` is the absolute time (`clock() + ttl`) stored with the row, `NULL` without `ttl`; so a row keeps
the expiry it was written with whatever `ttl` a later storage on the file has. A row with `clock() >= expires` reads as
missing (not deleted on read: a read stays a read); every write (`set` or `delete`) removes the expired rows in the same
`BEGIN IMMEDIATE` transaction as the write, through the index, so abandoned dialogs do not pile up and a failed sweep
rolls the write back. `clock=` defaults to `time.time`, not `time.monotonic` (MemoryStorage's): the stored time must
mean the same to the next process.

**Failed transactions.** A write transaction never outlives the call: a failed `COMMIT` (`database is locked` while another
process keeps reading past the busy timeout) leaves it open in SQLite, holding the write lock and making every later
write fail, so it is rolled back before the error is raised; `ROLLBACK` is issued only while `in_transaction`, since
SQLite rolls some errors back itself and a second `ROLLBACK` would replace the original error.

**Closing.** `close()` (idempotent) and a context manager; any use after `close()` is a `RuntimeError`, even when the
storage was never opened. The bots never close a storage: the application that made it does.

**Reason.** One connection behind a lock is the simplest way to be safe across `Bot`'s workers and `to_thread` with
`sqlite3` (a connection per thread would leak with `to_thread`'s pool); SQLite serializes writers anyway.

**Rejected.** A connection per thread (threads of `asyncio.to_thread` come and go, closing their connections needs
bookkeeping); deleting expired rows on read (a read would write, and take the write lock); a sweep only every N writes
(the index makes each sweep proportional to what it removes); `user_version` for the schema version (shared with the
application); WAL mode by default.

## DEC-080. Redis storages: duck-typed redis-py clients told apart by `execute_command`, expiry by `SET … PX` rounded up — `active`

Implements DEC-071 (backlog item "Redis storage").

**Shape.** `RedisStorage(client, *, prefix="tgforge:", ttl=None)` and `AsyncRedisStorage(client, *, prefix="tgforge:",
ttl=None)` in `tgforge.state.redis`, a public module of its own that `tgforge` and `tgforge.state` never import (so
neither needs redis-py); the module imports `redis` only to fail early: without the extra it raises `ImportError` with
the `pip install "tgforge[redis]"` hint, chained to the original error. The extra is `redis = ["redis>=5"]` in
`[project.optional-dependencies]` (redis-py 5 has `redis.asyncio` built in); runtime dependencies are unchanged.
`RedisStorage` is a sync `Storage` that counts as blocking (`nonblocking = False`): `Bot` calls it in its workers,
`AsyncBot` through `asyncio.to_thread` (DEC-075). `AsyncRedisStorage` is an `AsyncStorage`, so `Bot` rejects it.
Neither takes `clock=`: Redis keeps the time. Neither closes the client: the application that made it does.

**Client check.** The client is duck-typed, not checked with `isinstance`: it needs callable `get`, `set`, `delete` and
`execute_command`; it is async when `execute_command` is a coroutine function (true of `redis.asyncio.Redis` and
`redis.asyncio.RedisCluster`, false of `redis.Redis` and `redis.cluster.RedisCluster`; the command methods themselves
are plain functions in both). The wrong kind, or an object without those methods, is a `TypeError` at construction
naming the client's class with its module (`redis.client.Redis` vs `redis.asyncio.client.Redis`). A client that
reports `decode_responses=True` through `get_connection_kwargs()` is a `TypeError` too (records are bytes); a `str`
reply that slips past (a client without that method) is a `TypeError` at read, never a corrupt record.

**Keys.** `prefix + key`, the prefix a `str` (`""` allowed: no prefix); only these storages add one (DEC-071).

**Expiry.** `ttl` is validated like the other storages' (`_check_ttl`: a positive finite number, fractions allowed) and
sent as `SET key value PX ms` with `ms = ceil(ttl * 1000)`, a separate keyword argument only when there is a `ttl`
(`set(name, value)` otherwise), so Redis expires the key itself and a write restarts the countdown. Milliseconds keep a
fractional `ttl` exact to the millisecond, and rounding up means a key never expires before its `ttl` (and `ttl=0.0001`
is 1 ms, never the invalid `PX 0`). A `ttl` over 2**62 ms (about 146 million years) is a `ValueError` at construction:
Redis refuses an expiry that does not fit a signed 64-bit millisecond time, so every write would fail; the fixed cap
leaves room for the current time added to it.

**Tests.** Offline, as DEC-071 asks: the conformance suite over a hand-written fake client (sync, and async over the
same core) implementing `get` / `set(ex=, px=)` / `delete` with its own injectable clock, expiring a key only when the
time is strictly past its expiry as Redis does (the suite, which expects a key gone at exactly `ttl`, lets the fake's
reads arrive 1 ms later: Redis's resolution), plus `RedisStorage` as
`AsyncBot` adapts it; the `PX` value sent and absent; prefixes; client kinds; the import hint with `redis` hidden in
`sys.modules`; `tgforge` and `tgforge.state` imported in a subprocess with `redis` blocked. redis-py is not a dev
dependency: when it is missing, the test module imports `tgforge.state.redis` with an empty stand-in `redis` module;
one test runs only when redis-py is installed and checks that real `redis.Redis` / `redis.asyncio.Redis` clients (made,
never connected) are told apart.

**Rejected.** `SET … EX` with whole seconds (a fractional `ttl` would be rounded to a different lifetime, and `ttl=0.5`
would need a special case to avoid `EX 0`); `isinstance` checks against redis-py's classes (they would reject cluster
clients, wrappers and the test fakes, and tie the check to class names); `fakeredis` or redis-py as dev dependencies
(DEC-071); re-exporting the storages from `tgforge.state` (importing it would need redis-py).
Amended by DEC-179: `ttl=` defaults to 30 days (a default write is `SET … PX 2592000000`), `ttl=None` is a plain `SET`;
both storages take `max_record_size=`.

## DEC-081. Examples and docs name parameters in full: `message`, `callback_query`, `context` — `active`

Maintainer decision (2026-12-08), for stage 7 and later.

**Rule.** README, docstrings, `docs/`, `examples/` and `AGENTS.md` write handler parameters as full words: `message`,
`callback_query`, `inline_query`, `update`, `error`, `context` — never `msg`, `cb`, `q` or `ctx`. Handler parameters are
positional (DEC-052, DEC-067), so users still name them as they like; nothing in the library reads a parameter name.
The `Context` class, the concept of the optional extra argument and the names of internal code stay; only how examples
spell the parameter changes. Existing README examples are renamed at the stage 7 closure; DEC entries are not
rewritten (they keep `ctx` as shorthand for the concept).

**Reason.** Examples are copied by people and agents; full words read without a glossary and match the payload type
names (`callback_query` is a `CallbackQuery`), which is what ROADMAP "API rules" 1 does for the API itself.

**Rejected.** Short names in examples (`cb`, `msg`: one more mapping to learn, and agents copy them into new code);
renaming the concept or `Context` (nothing gained; the class name is not what users type).

→ Stage 7 closure: the README and the `tgforge` / `tgforge.bot` docstrings are renamed (`tests/test_readme.py` checks
that no README block spells `ctx`, `msg`, `cb` or `query`). The docstrings of the other modules (`tgforge.context`,
`tgforge.dispatcher`, …) still spell `ctx` / `query` in their examples; they are not in the closure item and are left
for the stage 8 pass over docs for agents.

→ The name check covers bare names and handler parameters only; Bot API fields and keywords (`inline_query.query`,
`query=`) are allowed (DEC-121).

## DEC-082. The state key carries the bot id: `"<bot_id>:<chat_id>:<user_id>"` — `active`

Maintainer decision (2026-12-08), first item of stage 7. Extends DEC-068 and replaces the key format of DEC-074.

**Rule.** The storage key of a state is `"<bot_id>:<chat_id>:<user_id>"`, where `bot_id` is the bot's numeric id: the
part of the token before the first `:` (public; the secret part never enters a key, DEC-032). It applies to every
storage, to `bot.state(...)`, to the `ctx.state` / `ctx.data` session, to `state=` and to the per-key lock alike; the
redis storages keep their `prefix=` in front (`tgforge:<bot_id>:<chat_id>:<user_id>`). The state is still the state of
a user in a chat (DEC-068) — of one bot. A token without an integer id is rejected (when exactly is the item's own
entry). Keys written by stage 6 (`"<chat_id>:<user_id>"`) are not migrated: nothing was released with them.

**Reason.** Two bots sharing one SQLite file or one Redis database (a common deployment: several bots, one server)
would otherwise read and overwrite each other's dialogs for the same user in the same chat.

**Rejected.** A `prefix=` on every storage left to the user (easy to forget, and the default would still collide);
the whole token in the key (a secret in the database); the bot's username (changes; needs `get_me()` before the first
state access).

## DEC-083. `AsyncBot` takes the per-key state lock lazily, like `Bot` — `replaced by DEC-097`

Maintainer decision (2026-12-08), first item of stage 7. Replaces the `AsyncBot` part of DEC-078's "When it is taken";
everything else in DEC-070, DEC-072, DEC-076 and DEC-078 stands.

**Rule.** On `AsyncBot` the per-key lock is taken only at a real state access — the first `ctx.state` / `ctx.data`
read or assignment, or a `state=` check — not when `ctx` is handed to a middleware, handler or error handler. A handler
that declares `ctx` only for `ctx.user` never waits for another update of the same author. Once taken, the lock is held
to the end of the dispatch as before; the save after a successful chain and no save after an exception stay (the
maintainer wants the rollback on failure); long work belongs in `bot.run_in_background()` (DEC-094), which holds no
lock. How a property waits for a lock held by another task (it cannot `await`) is settled by the item's own entry;
DEC-072's guarantee (two state-using updates of one key never interleave) must not weaken.

**Reason.** "Uses state" should mean the same on both bots; serializing every update that merely declares `ctx` turns
the optional argument into a hidden performance switch.

**Rejected.** Keeping DEC-078's handover-time lock on `AsyncBot` (above); dropping the lock or the rollback (DEC-072,
DEC-070).

→ Withdrawn: no sound lazy lock exists on `AsyncBot` without a new dependency; DEC-078 stands (DEC-097).

## DEC-084. Bot defaults: `parse_mode`, `link_preview`, `link_preview_options`, `protect_content`, `disable_notification` — `active`

Maintainer decision (2026-12-08), for stage 7 (ROADMAP "Core": defaults set once in `Bot(...)`).

**Options.** Both bots take, keyword-only and `None` by default (no default): `parse_mode` (a `str`, as the generated parameter),
`link_preview` (`False` = `LinkPreviewOptions(is_disabled=True)`, a convenience; `True` = not set),
`link_preview_options` (a `LinkPreviewOptions` for full control; together with `link_preview=` a `ValueError`),
`protect_content` and `disable_notification`. Names are the Bot API parameter names except the `link_preview` bool.

**Where they apply.** Wherever a call leaves the parameter out (`None`, DEC-017): every method that takes it at the top
level — generated methods, shortcuts and `call()` alike, since all go through `_call` — and the nested structures that
carry the field (`InputMedia*`, `InputPaidMedia*`, `InputTextMessageContent`, `InlineQueryResult*`), filled while the
params are encoded, never by changing the caller's frozen structs. The method / field table is generated from the
spec. `parse_mode` is not applied where `entities` / `caption_entities` is given.

**Per-call opt-out.** `parse_mode=""` (no formatting for this call) or `entities=`; an explicit value always wins.

**Reason.** One line in the constructor replaces the same keyword in every call; nested structures included, so a media
group's captions are formatted like a single photo's.

**Rejected.** A `Defaults(...)` object (one more class and import for five keywords); top-level only (captions in media
groups and inline results would silently differ); a sentinel for "no default" in the generated signatures (breaks
ROADMAP "API rules" 2's `X | None = None`).

## DEC-085. Retry on `retry_after` is on; the rate-limit queue is opt-in; `broadcast()` paces itself — `active`

Maintainer decision (2026-12-08). Extends DEC-045 to answers that say the request was not processed; replaces the
"retry on `retry_after` … stage 7" deferral of DEC-023 and DEC-061.

**Flood retry.** A `TooManyRequests` answer (429) to any call except `getUpdates` (which polling retries, DEC-062) means
Telegram refused the request without processing it, so the same built request is sent again after exactly
`retry_after` seconds: `flood_retries=3` times at most (`0` = off), and a `retry_after` above `max_retry_after=60`
seconds is raised at once, so a handler never hangs for an hour. Both options on both bots. This is the only retry
layer of a call besides DEC-061's connect retry; `broadcast()` replaces it with its own (DEC-092).

**No 5xx backoff.** DEC-023 and DEC-045 left "backoff on 5xx" to stage 7; it is dropped for API calls: a `ServerError`
answer may come after Telegram executed the call (the message was sent, the answer failed), so a retry could
duplicate it. A `ServerError` is raised after one answer; the pre-send connect retry of DEC-061 stays as it is, and
`getUpdates` keeps polling's own backoff (DEC-062: repeating it is safe).

**Rate-limit queue.** `rate_limit=False` by default; `rate_limit=True` enables an in-process limiter before each
request that sends a message into a chat: 1/s per chat, 20/min per group or channel, 30/s per bot, with a short burst
allowed. It does not coordinate several processes. `bot.broadcast()` (DEC-092) always paces itself with the same
limiter, whatever `rate_limit=` says.

**Reason.** A 429 is safe to repeat and every bot would write the same loop; a proactive queue adds delays a small bot
never needs, so it is a switch for bots that send in bulk, while the one bulk path tgforge owns paces itself.

**Rejected.** The queue on by default (latency for every bot to protect a few); no cap on `retry_after` (a handler
blocked for as long as Telegram asks); retrying a 429 forever; backoff on 5xx for API calls (above: a duplicate
message is worse than a raised `ServerError`, which the caller may retry knowingly).

## DEC-086. Safe edits: `safe_edits=True` ignores "message is not modified" in the edit shortcuts; `fallback="send"` on `edit_text` only — `active`

Maintainer decision (2026-12-08). Settles what DEC-038 left to stage 7.

**Rule.** With `safe_edits=True` (the default, on both bots), the shortcuts `edit_text`, `edit_caption`, `edit_media`
and `edit_reply_markup` treat `MessageNotModified` as success and return the message they were given (`True` for an
`InaccessibleMessage`). `safe_edits=False` lets the error through. `edit_text(..., fallback="send")` — off unless passed
— sends the text as a new message into the same chat when the edit fails because the message is gone or cannot be
edited, and returns the new message. The generated `edit_message_*` methods never change (ROADMAP "API rules" 1).

**Reason.** "Not modified" is the most common edit error and almost never a bug (a button pressed twice); a fallback for
captions or media would re-upload files, which is not an edit any more.

**Rejected.** `fallback=` on `edit_caption` / `edit_media` (above); fallback on by default (a silent new message where
the author expected an edit); safe behaviour in the generated methods (API rule 1).

## DEC-087. `auto_answer_callbacks=True`: an empty answer after a matched handler that did not answer — `active`

Maintainer decision (2026-12-08).

**Rule.** When a handler matched a `callback_query` update and its chain ended (returned or raised), and the query was
not answered during the update (by the shortcut, the generated method or `call()`), the bot sends an empty
`answerCallbackQuery`. When no handler matched, nothing is sent. `auto_answer_callbacks=False` on either bot switches
it off. A failure of the automatic answer is logged as a warning, never raised or sent to `on_error`.

**Reason.** Answering after the handler keeps the handler's own `text=` / `show_alert`; a button without a handler is
a wiring question the bot author should see, not something to hide.

**Rejected.** Answering before the handler (the handler could not show its own text); answering when no handler
matched (the maintainer chose not to).
Amended by DEC-166: "answered during the update" means by anything in it, a middleware or a filter included, not only
the handler and the error handler.

## DEC-088. Splitting long texts: a per-call `split=True` on `send_message` and the captioned `send<Media>` methods — `active`

Maintainer decision (2026-12-08). An exception to ROADMAP "API rules" 1 for one keyword; no bot-level switch.

**Rule.** `send_message` and every `send<Media>` method with a top-level `caption` (a generated rule) gain a keyword
`split: bool = False`, also on the shortcuts built on them (`reply_to`, `answer_to`). Without it nothing changes and
Telegram's limits raise as before. With `split=True` the call returns `list[Message]` (typed with overloads): a text
over 4096 characters goes out in several messages; a caption over 1024 sends the media with the first part as its
caption and the rest as text messages after it. Reply parameters go on the first message, the reply markup on the last.

**How it cuts.** At a paragraph, else a sentence, else a word, else a character; a word or character cut ends the part
with `...` and starts the next with `...`. With `parse_mode="HTML"` tags open at a cut are closed at the end of a part
and reopened at the start of the next; with `entities=` offsets are recomputed per part; Markdown parse modes are not
split (`ValueError` with `split=True`).

**Effective `parse_mode`.** Splitting happens before the params are encoded, so it resolves the parse mode first:
the call's `parse_mode` when given (`""` = plain text), otherwise the bot's default (DEC-084), with `entities=` /
`caption_entities=` meaning entity splitting. A bot whose default is `"MarkdownV2"` (or `"Markdown"`) makes
`split=True` without a per-call `parse_mode` a `ValueError`, exactly as an explicit one does; a default of `"HTML"`
splits as HTML. Each part is then sent with that same resolved parse mode.

**Reason.** Splitting turns one call into several messages, which must be the caller's visible choice; a per-call flag
shows it at the call site and lets the return type say so. A Bot API parameter named `split` would fail generation, so
the name cannot silently clash.

**Rejected.** A bot-level switch splitting every send (hidden multi-message calls); splitting only in the shortcuts
(`send_message` and captions are where long texts are sent); a separate `send_long` method (a second name for
`sendMessage`).
Amended by DEC-167: a character cut moves back to the cluster start.

## DEC-089. Albums are collected before dispatch and handled once by `on_message`; `context.album` — `active`

Maintainer decision (2026-12-08). Replaces the ROADMAP's `@bot.on_album`; narrows DEC-041's "one update, one handler"
for album parts.

**Rule.** With `collect_albums=True` (the default, on both bots), messages with a `media_group_id` of the non-edited
`Message` kinds are collected per `(chat_id, media_group_id)`: flushed 1.0 s after the last part arrived (debounce),
at once at 10 parts (Telegram's album maximum) and at graceful shutdown; sorted by `message_id`. The album is then
dispatched once, as the first part's update: the handler's payload is the first part and `context.album` holds every
part in order (`[message]` for a message outside an album; `None` for other kinds). A handler and its filters match an
album only when every part passes the filters (`content="photo"` and a video part: not matched, the next handler is
tried). A timer only triggers the flush; the album's dispatch (the handler call) is handed to the worker pool like any
update. Errors go to `on_error`; `process_update` collects the same way.
`collect_albums=False` dispatches the parts one by one. Several processes receiving parts of one album (webhook
behind a load balancer) each see their own parts; the docs say so.

**Reason.** One reply per album is what a bot means almost always; collecting under the normal decorator keeps one
way to handle messages, and "every part passes" keeps filters honest for mixed albums.

**Rejected.** A separate `@bot.on_album` (a second decorator for the same messages); a filter that sees only the first
part (a mixed album would reach a photo-only handler); no collection by default (every bot repeats the timer logic).

→ Implemented by DEC-109.
Amended by DEC-168: a part sent again after its album was dispatched is skipped by its `update_id`, not collected anew.

## DEC-090. `message.start_payload`: a read-only property generated on `Message` — `active`

Maintainer decision (2026-12-08). Refines DEC-034: decoded types may carry read-only properties computed from their
own fields; they still have no bot reference and nothing that sends.

**Rule.** `Message.start_payload` is the payload of a `/start <payload>` text (read from the leading `bot_command`
entity like DEC-054, `/start@name payload` included), `None` otherwise. It is generated from a new `overrides.yaml`
section (the generated code is never hand-edited). `bot.deep_link(payload=None, *, group=False)` (awaited on
`AsyncBot`) builds the matching `t.me` link from the cached `get_me()` username.

**Reason.** Reading the payload is the first thing every referral or deep-link bot does; a property needs no import
and is plain data access.

**Rejected.** A function in a utils module (an import for one field); `ctx.start_payload` (only reachable when `ctx` is
declared).

## DEC-091. `bot.download(file, *, save_to=None)`: bytes, or streamed to a path or file — `active`

Maintainer decision (2026-12-08). Follows DEC-032's rule for later stages.

**Rule.** `bot.download(file, /, *, save_to=None)` (awaited on `AsyncBot`) takes a `file_id`, a `File` or a received
object with `file_id`. Without `save_to` it returns the file's `bytes`; with `save_to` (a path or a binary file object)
it streams the body there in chunks and returns `None`. The file URL, which contains the token, is built inside the
transport and never returned, stored, logged or put in an exception. Downloading many files in parallel is not a
separate API: `run_in_background()` or `asyncio.gather` do it.

**Reason.** One name covers both needs; `save_to=` keeps large files out of memory.

**Rejected.** A separate `download_to` (two names); a stream context manager (more ceremony for the common case);
returning the file URL (DEC-032).

→ Implemented by DEC-111.

## DEC-092. `bot.broadcast(chat_ids, send)` or `bot.broadcast(chat_ids, copy=message)` with a report — `active`

Maintainer decision (2026-12-08).

**Rule.** `bot.broadcast(chat_ids, send=None, /, *, copy=None)` (awaited on `AsyncBot`) takes exactly one of `send`, a
function of `chat_id` doing any send (plain `def` on `Bot`, `async def` on `AsyncBot`), or `copy`, a prepared message
copied with `copy_message` to every chat (media and buttons kept). It paces itself (DEC-085), waits out a 429 and
retries that chat, records blocked or gone users (`BotBlocked`, `UserDeactivated`, `BotKicked`, `ChatNotFound`,
`CantInitiateConversation`) and other API or transport failures, and goes on; an exception that is not an API or
transport error stops it. It returns a report with the lists `sent`, `blocked` and `failed`.

**429 inside a broadcast.** A broadcast is a bulk background job, so it waits the full `retry_after` of a 429, with no
`max_retry_after` cap, and sends to the same chat again, up to the bot's `flood_retries` times; a chat that still gets
429 goes to `failed` and the broadcast goes on with the next chat. There is one retry layer per call: the requests a
broadcast makes (its `send` function's calls included) skip the ordinary `_call` flood retry of DEC-085, which would
otherwise wait and retry again under the broadcast's own loop (and cap waits the broadcast must take in full).

**Reason.** A function covers every kind of message; `copy=` is the common "send this post to everyone" case without a
lambda.

**Rejected.** Text only (no photos or keyboards); a user database inside `broadcast()` (a separate, later module,
DEC-096).

## DEC-093. `throttle=N` filter and one `@bot.on_throttled` — `active`

Maintainer decision (2026-12-08). Replaces the ROADMAP's `@throttle(n)` decorator (requirement 5: filters are decorator
arguments, no extra imports).

**Rule.** `throttle=N` (seconds) on every decorator whose payload has an author: per handler and per user in that chat,
the handler runs at most once per N seconds. An update that passed every other filter but falls inside the window is
skipped: no other handler is tried. `@bot.on_throttled` (a bare decorator, one per bot, like `on_error`; not on
`Router`) is called with the payload, and `context` when declared, for the first throttled update of each window;
later ones in that window are skipped silently. When `throttle=` is used and no `on_throttled` is registered, updates
are skipped silently and `run_polling` / `run_webhook` log one warning at start saying so. In-process only.

**Reason.** A filter argument reads like the others; telling the user "slow down" once per window, not for every
message, avoids answering spam with spam.

**Rejected.** A separate `@throttle(n)` decorator (an import, and it sits outside the filter order); passing throttled
updates to the next handler (the maintainer chose skipping, with `on_throttled` as the one place to react).

→ Implemented in DEC-114.

## DEC-094. `bot.run_in_background(function, *args, **kwargs)` — `active`

Maintainer decision (2026-12-08). New convenience in stage 7.

**Rule.** A plain method on both bots. `Bot` runs a plain `def` in its own background thread pool and returns a
`concurrent.futures.Future`; `AsyncBot` runs an `async def` as an `asyncio.Task` and returns it; the wrong kind is a
`TypeError` (DEC-041). The work runs outside the update: no state lock, no `context`. An exception goes to `on_error`
with no update (and stays the future's / task's exception). Graceful shutdown (DEC-047) and `close_client()` wait for
pending background work.

**Reason.** The per-key state lock is held for the whole handler (DEC-083); slow work (reports, downloads, external
APIs) must leave the handler without the user managing threads or tasks and without losing errors.

**Rejected.** Running background work in the update workers (it would take `workers` slots from updates); fire and
forget without error reporting (failures would vanish).

## DEC-095. `tgforge.utils`: `html` (a `str` subclass for markup) and `keyboards` (functions returning generated types) — `active`

Maintainer decision on keyboards (2026-12-08); the module layout and the `html` shape follow ROADMAP's `utils/` and
DEC-033.

**Modules.** `tgforge.utils.html`, `tgforge.utils.keyboards` and `tgforge.utils.broadcast` (`BroadcastReport`) are public
submodules with their own `__all__`, imported as attributes of the package; the top level does not grow (DEC-033).

**`html`.** `escape` and one function per HTML tag the Bot API documents (`bold`, `italic`, `link`, `mention`, `pre`, …).
They escape plain `str` arguments and return `Html`, a `str` subclass they never escape again, so nesting escapes once
and the result goes anywhere a `str` does.

**`keyboards`.** Functions, no builder class: `inline_keyboard(buttons, *, columns=1)`, `reply_keyboard(...)`,
`button(text, *, data=None, url=None, …)` and `pagination(page, pages, *, prefix)` return the generated markup and
button types. `button()` raises a `ValueError` naming the size when `data` is over 64 bytes in UTF-8. Pagination data
is `f"{prefix}{page}"`, read with the existing `prefix=` filter.

**Beyond the maintainer's list.** `reply_keyboard(...)` and `page_of(items, number, *, per_page)` are orchestrator
additions to the maintainer's answer (which named `inline_keyboard`, `button` and `pagination`): reply keyboards are a
basic Telegram need, and `page_of` is the slice that goes with `pagination`. Both are kept in stage 7.

**Reason.** Plain functions over the generated types add nothing to learn; a `str` subclass is the only shape where
escaping is automatic and nesting still works.

**Rejected.** A builder class (two ways to build one markup); helpers that always escape (nesting would escape twice);
helpers that never escape (ROADMAP: "with escaping"); a flat `tgforge.html` (ROADMAP layout puts helpers in `utils/`).

## DEC-096. Stage 7 scope: no `on_blocked`, no typed callback data; a user database is "Later" — `active`

Maintainer decision (2026-12-08). Changes the ROADMAP "Conveniences" lists.

**Dropped from stage 7.** `@bot.on_blocked` (`on_my_chat_member` and the `broadcast()` report cover it); typed callback
data classes (`data=("del", order_id)`): callback data stays a string matched by `data=` / `prefix=` (DEC-056), and
only `button()` checks the 64-byte limit (DEC-095). `@bot.on_album` is replaced by album collection (DEC-089),
`@throttle(n)` by `throttle=` (DEC-093). Added: `bot.run_in_background()` (DEC-094) and `@bot.on_throttled`.

**Later.** A user database module (`tgforge.users`: users who interacted with the bot, CSV export, filters by start
payload, a random sample, stats), opt-in, after the pilot bot (stage 11). Not part of `broadcast()`.

**Reason.** Fewer, sharper conveniences; the dropped ones are covered by existing parts.

## DEC-097. DEC-083 withdrawn: `AsyncBot` keeps the handover-time state lock of DEC-078 — `active`

Orchestrator decision (2026-12-08), reported to the maintainer; first item of stage 7. Replaces DEC-083; DEC-078 stands as written.

**Rule.** On `AsyncBot` the per-key state lock is still awaited when the update's `ctx` is handed to a middleware, the
handler or the error handler, or its session to a `state=` check (DEC-078): declaring `ctx` serializes the updates of
one author in one chat. This is documented where users meet it (the README lock paragraph and the `Context`
docstring), with the ways out: long work goes to `bot.run_in_background()` (DEC-094), which holds no lock, and a handler
that needs only the user reads `message.from_user` (`query.from_user`, …) instead of declaring `ctx`.

**Reason.** `ctx.state` / `ctx.data` are attributes, so they cannot `await`. On `AsyncBot` the property runs on the
event loop; when another task holds the key's lock it can only block the loop (a deadlock: the holder needs the loop),
fail, or go on without the lock. At handover it is unknown whether the handler will touch state. Over an `AsyncStorage`
or a blocking storage the record is also read at handover (DEC-076); a lazy lock would need a lazy read, which an
attribute cannot do either, and a read at handover without the lock may be stale. So every lazy design either weakens
DEC-072 (two state-using updates of one key never interleave) or needs a new dependency.

**Rejected.** A `greenlet` bridge (the chain runs in a greenlet and an attribute switches to the loop to await the lock
and the read: sound and transparent, but a required C-extension dependency and a harder dispatch); failing the update
when the lock is contended (no interleaving, but the update is lost; DEC-078 rejected it); restarting the update after
waiting (whatever the handler did before touching state, such as a sent message, happens twice); an opt-in declaration
such as `uses_state=True` on the handler (a public API change, and an undeclared access would still have to fail);
guessing from the handler's code whether it uses state (`ctx` passed to helpers escapes it).

## DEC-098. The bot id is read from the token when the bot is created — `active`

Implements DEC-082 (backlog item "State fixes").

**Rule.** `Bot(...)` and `AsyncBot(...)` read the bot id when they are constructed, whether or not state is ever used:
the part of the token before the first `:`, ASCII digits only (no sign, no spaces), kept as an `int` in the private
`_bot_id`. A token without a `:` or without such an id is a `ValueError`, a token that is not a `str` a `TypeError`;
neither message contains the token (DEC-032). The secret part after `:` is not checked (it may even be empty).
`tgforge.state._record.state_key(bot_id, chat_id, user_id)` builds every key: the session's, `state=`'s, the per-key
lock's and `bot.state(...)`'s. No public `bot_id` attribute is added (`get_me().id` is the API's own).

**Reason.** Checking only at the first state access would let a mistyped token pass until a user reaches a dialog,
then fail inside a handler; every real token has the id, so the early check costs nothing. A malformed token would fail
at the first request anyway.

**Rejected.** Checking lazily at the first state access (late, inside a handler); `int()` on the id part (accepts
`" 12"`, `"+12"`, `"1_2"` and non-ASCII digits, so two spellings of one id could make two keys); a public `bot_id`
property (an API addition not asked for).

## DEC-099. Bot defaults: generated tables, filled in `_request`, nested structs sent as dicts — `active`

Implements DEC-084 (backlog item "Bot defaults").

**Tables.** The generator (`defaults_plan`) writes three `Final` dicts into `_generated/methods.py`, in docs order:
`DEFAULTABLE` (method → its optional parameters among `parse_mode`, `link_preview_options`, `protect_content`,
`disable_notification`), `DEFAULTABLE_FIELDS` (type → the same for the optional fields of types *sent* to Telegram:
reachable from method parameters, so `Message.link_preview_options` is never touched) and `PARSE_MODE_ENTITIES` (owner of
a defaultable `parse_mode` → the entities field given instead of it). That field is `entities` or `<x>_entities` of type
`Array of MessageEntity` without its own `<x>_parse_mode` (`InputChecklist.title_entities`, while `sendPoll`'s
`question_entities` pairs with `question_parse_mode`, which no default fills: only the exact Bot API names apply).
Generation fails if `sendMessage` lacks one of the four parameters with its type (a rename), if one of the names has
another type anywhere, or if an owner of `parse_mode` has not exactly one such entities field. In Bot API 10.5 the
nested owners are `InputMedia*`, `InlineQueryResult*` with a caption, `InputTextMessageContent`, the widget message
contents and `InputChecklist` / `InputChecklistTask`; `InputPaidMedia*` carry none of the fields, so nothing applies to
them.

**Where.** `_BotCore._request` (both bots; generated methods, shortcuts and `call()` all reach it through `_call`) fills
the params before encoding: a top-level parameter of `DEFAULTABLE[method]` that the call left out gets the default
(`parse_mode` not when the entities field is in the params); for `call()` with a method unknown to the spec nothing is
filled. A struct of `DEFAULTABLE_FIELDS` found in a parameter (in lists, tuples and other structs, at any depth) with a
defaultable field at `None` is replaced *in the request only* by a dict encoded exactly as `msgspec` encodes the struct
(tag first, wire names, `None` fields left out) with the default in place; the caller's frozen struct is neither
mutated nor rebuilt, and `InputFile` values stay the same objects, so `attach://` naming (DEC-027) is unchanged. Without
defaults, or when nothing was filled, the params are the caller's objects and the body is byte-identical to before.

**`parse_mode=""`.** Verified against the Bot API server (`tdlib/telegram-bot-api`, `Client::get_formatted_text`): the
parse mode is lower-cased and parsing happens only when it is non-empty and not `"none"`; an absent parameter is read
as an empty string. So `""` is exactly "no parse mode" and is sent as given. The same function ignores the entities
whenever a parse mode is set, which is why a default `parse_mode` must stay out when entities are given.

**Options.** `TypeError` for a value of the wrong type (`parse_mode` not a `str`, `link_preview` / `protect_content` /
`disable_notification` not a `bool`, `link_preview_options` not a `LinkPreviewOptions`); `ValueError` for
`link_preview=` with `link_preview_options=`. `link_preview=False` is stored as `LinkPreviewOptions(is_disabled=True)`,
`True` as nothing.

**Rejected.** `msgspec.structs.replace` copies of the caller's structs (DEC-084 rules out rebuilding them); an
`enc_hook` (msgspec never calls it for structs); walking only a generated list of parameters that can hold such structs
(a second table to keep right; the walk runs only when `parse_mode` or a link-preview default is set and is cheap);
a hand-written list of methods (misses new ones after a Bot API upgrade).

## DEC-100. Flood retry: `flood_retries=3`, `max_retry_after=60`, a loop around the connect retry — `active`

Implements the flood retry of DEC-085 (backlog item "Retry on `retry_after`").

**Options.** Both bots take `flood_retries: int = 3` and `max_retry_after: float = 60.0`, keyword-only (DEC-051),
`DEFAULT_FLOOD_RETRIES` / `DEFAULT_MAX_RETRY_AFTER` in `tgforge.bot`, validated like DEC-061's (`ValueError` for a
negative, non-finite, `bool` or non-number value). `flood_retries` counts retries after the first answer; `0` switches
the flood retry off. A `retry_after` equal to `max_retry_after` is waited, one above it is raised at once.

**What is retried.** Exactly a `TooManyRequests` raised by `_parse` (any 429 answer), for every method that goes through
`_call` (generated methods, shortcuts, `call()`) except `getUpdates` (private `_NOT_FLOOD_RETRIED`; polling, DEC-062).
A 429 without `retry_after` is raised at once: there is nothing to wait on, and guessing a pause is what the caller
can do knowingly. The pause is exactly `retry_after` seconds, no jitter or margin (DEC-061's reasoning), through the
same patched `_sleep` / `_async_sleep`. After the last retry the last `TooManyRequests` is raised as it is.

**Structure.** `_call` builds the `httpx.Request` once and loops: `_send` (the DEC-061 connect-retry loop, unchanged)
returns an answer, `_parse` decodes it, a `TooManyRequests` goes to `_flood_delay`. Each send of the request has its own
connect retries (the connect backoff starts again at `connect_backoff` after a 429): a 429 is an answer, so the network
worked, and a later connect failure is a new event. The worst case is bounded: `(flood_retries + 1) * (connect_retries
+ 1)` sends. The same `httpx.Request` object is sent again: its body is bytes held by the request (DEC-025), so an
upload is byte-identical, boundary included.

**Reporting.** Each wait is a `WARNING` on `tgforge.bot`: `sendMessage: flood control (<description>); retry 1 of 3 in 7
s`; the description is the token-redacted one of the error (DEC-032).

**Rejected.** One attempt counter shared by both retries (a 429 would use up the connect retries, and the messages
"retry n of m" would mix two options); retrying a 429 without `retry_after` after a fixed pause (a guess, and Telegram
always sends it for flood control); a cap on the sum of all waits (one more option; `flood_retries *
max_retry_after` already bounds it at 3 minutes by default).

## DEC-101. Rate limiter: GCRA per chat and group, a sliding window per bot, booked under a lock — `active`

Implements the rate-limit queue of DEC-085 (backlog item "Rate-limit queue, opt-in").

**Option.** Both bots take `rate_limit: bool = False`, keyword-only (DEC-051); anything but a `bool` is a `TypeError`.
Every bot object owns one private `_RateLimiter` in `tgforge.bot` whatever the option says, so `broadcast()` (DEC-092)
paces itself with the same instance that `rate_limit=True` uses and the two never book past each other.

**What is paced.** The generated `RATE_LIMITED_METHODS` in `_generated/methods.py` (generator `rate_limited_methods`):
methods named `send…`, `copy…` or `forward…` that take `chat_id`, except `sendChatAction` (a status, not a message)
and `sendMessageDraft` / `sendRichMessageDraft` (a streamed draft of one message, which would otherwise be slowed to
1 update/s), listed in `NOT_RATE_LIMITED`. `sendMessage` losing `chat_id` fails generation. Shortcuts and
`call("sendMessage", …)` are paced too: the check is in `_call`, by method name. A call is booked once, before its first
send; flood retries (DEC-100) of the same call are not booked again (their pause is Telegram's own). A call without a
`chat_id` (`sendGift` to a `user_id`) gets the bot-wide limit only. One request counts as one message, also for
`sendMediaGroup`, `copyMessages` and `forwardMessages` (Telegram does not document how albums count; a 429 that gets
through is still retried).

**Chat keys.** A `str` `chat_id` that is an integer (`"-100123"`) is the same chat as the `int`; an `@username` stays a
`str` key and is always a group or channel (only channels and supergroups have one). A negative `int` is a group or
channel.

**Limits never exceed Telegram's.** A GCRA bucket of `interval` and `burst` lets through at most
`burst - 1 + W / interval` messages in any window of `W` seconds, so the settings keep that within the limit:
- per chat: interval 1 s, burst 1 — at most 1 in any second (Telegram tolerates short bursts per chat, but does not say
  how many, so none is taken);
- per group or channel: interval 60/18 s, burst 3 — at most 3 - 1 + 18 = 20 in any minute; the per-chat limit still
  spaces those three 1 s apart;
- per bot: a sliding window, at most 30 booked moments in any window `[s, s + 1)`; 30 may go at once.

**Bot-wide window, not a bucket.** A single bot-wide next-free time would book every message after the latest one, so a
backlog in one group (booked up to minutes ahead) would push every other chat behind it. The limiter keeps the sorted
moments booked in the last second and the future instead, and a message takes the earliest moment, from the one its
chat allows on, at which every one-second window `[s, s + 1)` holding it has room. Such a window is full exactly when it
holds 30 consecutive booked moments `x[i] … x[i + 29]` with `x[i + 29] < x[i] + 1`, and that run lies in a window
holding `t` exactly when `x[i + 29] - 1 < t < x[i] + 1`. So each full run blocks one open interval; the limiter keeps
their union as sorted, merged intervals (intervals that only touch stay apart: the common end is free). The answer is
`start`, or the end of the blocked interval holding it: one bisection. A new moment can only fill the at most 30 runs
that contain it, so a booking adds at most 30 intervals. Each booking costs `O(log n)` plus list inserts, so a mass
send of 10 000 messages books in milliseconds (the first version tried every `x + 1` from `start` on: quadratic, 19 s
for 6000 back-to-back sends, under the lock and in the event loop). Run ends are compared as `x[i + 29] < x[i] + 1`,
not as a difference: `(x + 1) - x` may round below 1. Moments older than a second and intervals ending by now are
dropped on every booking. A test checks the result against a brute-force search in exact (dyadic) arithmetic.

**Algorithm per key.** GCRA ("virtual scheduling"): a key keeps the moment it is next free; a message may go when that
moment is at most `(burst - 1) * interval` ahead, and moves it `interval` later. A message is booked at the earliest
moment its chat and group keys and the bot window all allow, in all of them, and the caller waits `moment - now`. Keys
whose moment has passed are equal to unknown ones and are dropped when the table passes 1024 keys (then twice the live
count), so memory follows recent chats.

**Concurrency.** Booking is pure arithmetic under a `threading.Lock`, on both bots: it never awaits or does I/O, so it
is safe in the event loop and across threads (an `AsyncBot` used from several loops too). The wait happens after the
lock is released, with `_sleep` / `_async_sleep` (patched in tests); the clock is `_monotonic`, looked up at call time.
Concurrent callers are booked one after another, so they never exceed the limits together. A booking is not returned
when the caller gives up (a task cancelled while waiting): the limiter errs on the slow side.

**Rejected.** A queue with a worker thread or task (one more lifecycle to start and stop, and the async one bound to a
loop); bursts above the limit (the first version let 22 a minute into a group and 39 a second through the bot; Telegram
answers those with 429); a GCRA bucket for the bot-wide limit (a backlog in one chat delays all others); a sliding
window for every key (the per-chat and per-group keys only ever book in order, where GCRA is exact and keeps one number
per key); holding the lock while sleeping (serializes unrelated chats); counting a media group as its item count (not
documented by Telegram); limiting `sendChatAction` and the drafts (no message is sent).

## DEC-102. Safe edits: `ignore` and `fallback` keys of a shortcut, a `_safe_edits` flag on the mixins — `active`

Implements DEC-086 (backlog item "Safe edits").

**Schema.** A shortcut in `overrides.yaml` may carry `ignore: [<named error>]` and `fallback: {method, errors, fill,
carry}`; error names must be in the file's `errors` section (checked while decoding), so a renamed error class fails
generation. `fallback.fill` is planned against `fallback.method` exactly like a shortcut's `fill` (same checks, same
`isinstance` branches); `carry` lists parameters the shortcut offers (not filled, not omitted) that are passed on by
name, each checked to exist in both methods with an assignable type. Generation fails when the fallback's return type
does not fit the shortcut's, when a required parameter of the fallback method is neither filled nor carried, or, for
`ignore`, when a target type is not in the method's return type and `True` is not either.

**Generated code.** The shortcut's call goes into a `try`. `except <ignored>`: re-raised unless `self._safe_edits`,
else returns the object for target types the method returns (`Message`) and `True` for the others
(`InaccessibleMessage`). `except <fallback errors>`: re-raised unless `fallback` was passed; otherwise the fallback
method is called after the `try` (not inside the handler, so an error of the fallback call is not chained to the edit
error) with locals prefixed `fallback_`. The mixins declare `_safe_edits: bool = True` (only when a shortcut has
`ignore`); `_BotCore` sets it from `safe_edits=` (keyword-only, `TypeError` for a non-`bool`).

**`fallback=` argument.** `fallback: Literal["send"] | None = None`, the last keyword of `edit_text`. Checked before
anything is sent: a value other than `"send"` is a `ValueError`; so is `fallback="send"` without a parameter the
fallback method requires (`text`; `editMessageText` takes `rich_message` instead) or with a parameter the fallback
cannot pass (`rich_message`, which `sendMessage` lacks): nothing given is silently dropped. The `except` clause tests
the needed parameters again (`if fallback is None or text is None: raise`), which narrows their type for the call.
The fallback `sendMessage` goes through `_call` like any call: bot defaults, flood retry and the rate limiter apply.
`MessageNotModified` with `fallback="send"` is still the ignored error (no message is sent).

**Rejected.** A hand-written wrapper in `tgforge.bot` around the generated shortcuts (two copies of each signature to
keep in step, and the "Calls" docstring would lie); catching the errors inside the generated `edit_message_*` methods
(API rule 1, DEC-086); `fallback=True` (a bool cannot grow another mode; `"send"` is what DEC-086 names); dropping
`rich_message` silently on fallback; reading `safe_edits` through `getattr` with a default (the class attribute keeps
the mixins usable alone and type-checkable).

## DEC-103. Auto-answer: tracked in `_call` by query id while the handler runs, sent after the error handler — `active`

Implements DEC-087 (backlog item "Auto-answered callback queries").

**Option.** `auto_answer_callbacks: bool = True`, keyword-only on both bots (`TypeError` for a non-`bool`), stored on
`_BotCore` next to `safe_edits`.

**Tracking.** When `_handle` has found the handler that will run for a `callback_query` update (all its filters
passed) and the option is on, the query id is stored on the update's `_ContextSlot` and registered in
`_BotCore._pending_answers` (`dict[str, bool]`, guarded by a `threading.Lock`, so worker threads of `Bot` and the tasks
of `AsyncBot` share it safely). Every `_call` that returns a result for `answerCallbackQuery` (the shortcut, the
generated method and `call()` all end there) marks its `callback_query_id` answered when that id is registered;
nothing is recorded for ids that are not, so calls outside dispatch leave nothing behind. Only a successful answer
counts: when the handler's own answer fails, the automatic one is still tried (after a network failure it may be the
one that stops the spinner; otherwise it fails too and is only logged). At the end of `_dispatch` the entry is popped
(in `finally`, so a `BaseException` leaves nothing behind either) and, unless it was answered, the empty
`answerCallbackQuery` is sent.

**Order.** The answer is sent after the middleware chain, the session write-back, the error handler and the release of
the state lock, outside them: an error handler may answer itself (`show_alert` with an apology) and then no second
answer is sent; a waiting update of the same user is not held up by the request. It is skipped when a `BaseException`
(cancellation, `KeyboardInterrupt`) ends the dispatch. "Matched" means a handler was called: an update that a middleware
skips, or whose filters raised before a handler was chosen, is not answered (DEC-087: nothing without a handler).

**Failure.** Any `Exception` from the automatic call is a `WARNING` on `tgforge.dispatcher` (`auto-answer of callback
query <id> of update <id> failed with <Type>: <message>; dispatching continues`, token redacted), never raised or sent
to `on_error`. The call goes through `_call`, so flood and connect retries apply as to any call.

**Tests.** `tests/conftest.py` now blocks real network access for every test (`httpx.HTTPTransport` and
`AsyncHTTPTransport` raise, and the test fails afterwards with the attempts listed even when library code caught
the error; `tests/test_no_network.py` proves it in an inner `pytester` session), since a bot without `transport=` would otherwise send the automatic answer to
api.telegram.org; dispatch tests that are not about auto-answering create their bots with
`auto_answer_callbacks=False`.

**Rejected.** Recording answers per update through a context variable (`Bot` handlers may call the API from threads
they start; a shared dict keyed by query id covers them); marking a query answered when the request is sent rather
than when it succeeds (a failed handler answer would leave the spinner); answering inside `_handle` right after the
handler (the error handler could no longer answer itself); routing a failed auto-answer to `on_error` (DEC-087).
Amended by DEC-166: tracking starts when the dispatch of a `callback_query` update starts, not when `_handle` has
found the handler; "matched" is a separate flag on the slot.

## DEC-104. HTML helpers: escape `&`, `<`, `>` in text and also `"` in attributes; requests encode `str` subclasses — `active`

Orchestrator decision (2026-12-08), item "HTML helpers" of stage 7. Details of DEC-095's `html`.

**Escaping.** Text gets exactly what the Bot API's "HTML style" asks: `&` → `&amp;`, `<` → `&lt;`, `>` → `&gt;`
(`&` first). Quotes stay as they are in text (not `html.escape(quote=True)`, whose `&#x27;` is valid but needless), so
the escaped text parses back to the text itself. Attribute values (`link`'s URL, `pre`'s language, `custom_emoji`'s id)
are always in `"…"` and are escaped like text plus `"` → `&quot;` (a named entity the API supports), even when passed as
`Html`: an attribute is never markup. `mention` takes an `int` id (not `bool`) and writes it as digits.

**Tags.** One helper per entity, emitting the short tag of the docs list (`b`, `i`, `u`, `s`, `tg-spoiler`, `code`,
`pre`, `pre > code class="language-…"`, `a href`, `blockquote [expandable]`, `tg-emoji emoji-id`); the aliases
(`strong`, `em`, `ins`, `strike`, `del`, `span class="tg-spoiler"`) get no helper. `tg-time` (date-time entities) is in
the docs but not in the stage 7 list and has no helper yet; the test that reads the docs' tag list names it as the one
uncovered tag, so a new tag in a future Bot API version fails the test.

**`Html`.** A `str` subclass with `__slots__ = ()` and a `Html('…')` repr; no operator overrides, so `+`, `.format` and
f-strings return a plain `str` (documented: combine with `join(parts, separator="")`, which escapes the plain parts and
the separator). `escape(Html)` returns the same object; a non-`str` argument raises `TypeError` (no silent `str(42)`),
and `join("abc")` raises rather than joining characters. `Html("<b>x</b>")` marks hand-written markup.

**Encoding.** msgspec refuses `str` subclasses, so the request encoder's `enc_hook` (`_Attachments`) turns any `str`
subclass into a plain `str`: `Html` works as `text=`, `caption=` and inside structs; multipart form fields already pass
any `str` through. State data (DEC-069) is unchanged.

**Rejected.** `html.escape` from the standard library (escapes quotes in text too); overriding `__add__` / `__radd__`
on `Html` to escape the other side (`"a<" + bold(x)` silently escaping is surprising, and `str.join` / f-strings would
still bypass it); escaping inside `bot.send_message` when the text is not `Html` (the library would have to guess the
parse mode); helpers for the aliases (two names for one entity, ROADMAP "API rules").

## DEC-105. Long-text splitter: UTF-16 units of the visible text, cuts at whitespace runs, HTML re-rendered — `active`

Orchestrator decision (2026-12-08), item "Long text splitter" of stage 7. Details of DEC-088's "How it cuts"; the
internal module `tgforge._split` (`split_text`, `split_html`, `split_entities`), pure functions for the `split=True`
item.

**Counting unit.** UTF-16 code units of the text after entity parsing (the visible text, never the markup): the unit
of entity offsets, and at least the code point count, so a part that fits by it fits whatever Telegram counts. The
markers `...` count in the limit; a limit below 8 (two markers and one astral character) is a `ValueError`.

**Cuts.** Every cut is at a run of breakable whitespace (`\s` except the non-breaking spaces U+00A0, U+2007 and
U+202F, which are never cut), dropped at the cut (Telegram trims a message's ends anyway), or between two code points
(a surrogate pair is never split). Within the longest prefix that fits (the window), the candidate breaks are the last
run with two or more line breaks (paragraph), the last run that contains a line break or follows `.`, `!`, `?`, `…`
(also `。！？`), maybe behind closing quotes or brackets (sentence), and, with room left for the end marker, the last
run (word).

**Fill floor.** DEC-088's order is a preference between kinds of break, not "any position": a break counts only when
it starts in the last half of the window (in UTF-16 units). The first kind in the order paragraph, sentence, word whose
last break is in the last half is taken; if none of them is, the cut keeps the plain order over the whole window
(paragraph, else sentence, else word, else as many code points as fit). So `"Title\n\n"` followed by 8000 characters
of sentences does not send the title alone: the first part ends at the last sentence that fits. Only word and
character cuts add `...` (end of the part and start of the next).

**HTML.** The markup is parsed into visible text and tag ranges (tags `<name …>` / `</name>`, case-insensitive, a
quoted attribute value may hold `>`; the four named references and every numerical one are one character; any other
`<` or `&` is text). An unclosed tag, a
closing tag that does not match the innermost open one, or a reference to a surrogate or beyond U+10FFFF is a
`ValueError` (Telegram would reject the text). A text that fits is returned as given; otherwise each part is rendered
again: text escaped as in DEC-104 (`&`, `<`, `>`), each tag covering part of it opened with its original opening tag
(attributes kept) and closed as `</name>`, outer tags outside, tags left with no text in the part dropped. So no tag or
character reference can be cut, and the markers stay outside every tag.

**Entities.** Each entity is clipped to every part it covers (in UTF-16 units) and shifted by the part's start and the
leading marker, a copy made with `msgspec.structs.replace`; an entity spanning a cut appears in both parts.

**Rejected.** Cutting the original markup in place (needs tracking of every reference and tag boundary, and closing
tags by hand anyway); keeping the whitespace at a cut in one of the parts (Telegram trims it, and it would count in the
limit); counting code points (below Telegram's entity unit for astral characters); taking the last paragraph break
wherever it falls (a heading alone in a message and one more send).
Amended by DEC-167: a character cut moves back to the cluster start.

## DEC-106. `split=True`: generated overloads and `SPLITTABLE`, requests planned in `_BotCore`, one `_call` per part — `active`

Orchestrator decision (2026-12-08), item "`split=True` per call" of stage 7. Implements DEC-088 with the splitter of
DEC-105.

**Which methods.** The generator (`split_methods`) picks `sendMessage` (its `text`, limit 4096) and every method named
`send…` that returns `Message` and takes an optional `String` `caption` (limit 1024): in Bot API 10.5 `sendPhoto`,
`sendLivePhoto`, `sendAudio`, `sendDocument`, `sendVideo`, `sendAnimation`, `sendVoice`, `sendWidget`,
`sendSharedWidget` and `sendPaidMedia`. Not `copyMessage` (not `send…`, returns `MessageId`), `postStory` (a `Story`)
or `sendMediaGroup` (captions inside the media). Generation fails when such a method has a parameter named `split`,
lacks `parse_mode` or the entities parameter (`entities` / `caption_entities`), or when the field's description no
longer says `-4096 characters` / `-1024 characters` (Telegram changed the limit). The table `SPLITTABLE` (method →
field, entities parameter, limit) and `SEND_MESSAGE_PARAMETERS` go into `_generated/methods.py`.

**Signatures.** Each such method, and each shortcut built on one (`reply_to`, `answer_to`; a shortcut with `ignore` or
`fallback` and a splittable method fails generation), gets `split: bool = False` as its last keyword and two
`@overload` stubs before it: `split: Literal[False] = False` → `Message` and `split: Literal[True]` → `list[Message]`;
the implementation returns `Message | list[Message]`. A plain `bool` argument is expanded by type checkers to both
literals and gives the union. With `split` true the body calls `self._call_split(method, params)` (an abstract mixin
method like `_call`) instead of `_call`; shortcuts pass `split=split` on.

**Planning (`_BotCore._split_requests`).** Everything is decided before the first request, so a `ValueError` sends
nothing. The parse mode is the call's `parse_mode`, else the bot default when the entities parameter is not given;
lower-cased as the server does, `""` and `"none"` are plain text, `"html"` is HTML, anything else (`Markdown`,
`MarkdownV2`, an unknown mode) is a `ValueError`, also for a short text, so the error does not depend on the length.
`parse_mode="HTML"` together with entities is a `ValueError` (Telegram would ignore the entities). A text or caption
that fits, and a call without a caption, is one request with the caller's params unchanged (byte-identical to the
call without `split`), returned as a one-element list. Otherwise the first request is the method itself with the
first part (all its params except `reply_markup`); each next part is a `sendMessage` carrying exactly the call's
params that `sendMessage` takes (chat, topic, business connection, ephemeral parameters, `link_preview_options`,
`disable_notification`, `protect_content`, `allow_paid_broadcast`), never the media-only ones
(`show_caption_above_media`, `has_spoiler`, …). `reply_parameters`, `message_effect_id` and
`suggested_post_parameters` go on the first message only (one reply, one effect, one suggested post), `reply_markup` on
the last only. Every part carries the resolved `parse_mode` explicitly (a bot default included) or, with entities, its
own entities list, an empty one too, so that a default `parse_mode` never applies to a part split by entities.

**Sending.** `Bot._call_split` / `AsyncBot._call_split` call `_call` for each planned request in order, so bot
defaults, the rate limiter and the flood and connect retries apply to each part as to any call. A failing part raises
its error; the parts before it stay sent (no rollback: deleting sent messages could fail too, and the caller sees
which error stopped it).

**Types check.** No type checker is a dev dependency; a test checks the overloads with `typing.get_overloads` (both
mixins, methods and shortcuts), and a pyright test runs when `pyright` is on `PATH`.

**Rejected.** A hand-written wrapper around the generated methods (a second copy of each signature); splitting in the
generated code (it does not know the bot default `parse_mode`); `@overload` with a third `split: bool` stub (type
checkers already expand `bool`); sending the effect, the suggested post or the reply on every part (several effects,
several paid posts, several replies to one message); carrying the media's own parameters to the text parts (they are
not `sendMessage` parameters).

→ pyright becomes a `dev` dependency with strict CI in stage 8, and the pyright test always runs (DEC-116).
→ A third `split: bool` overload after all: pyright's `bool` expansion stops at its limit (DEC-123).

## DEC-107. Keyboard helpers: keywords are the Bot API fields, `data` checked for 1-64 bytes, rows or a flat list — `active`

Orchestrator decision (2026-12-08), item "Keyboard helpers" of stage 7. Details of DEC-095's `keyboards`.

**`button(text, *, data=None, …)`.** The keywords are the fields of `InlineKeyboardButton` with their generated types,
`callback_data` spelled `data` (DEC-095); a test compares the signature with the struct's fields, so a field added in a
future Bot API version fails it. Exactly one action, as the docs require (every field other than `text`,
`icon_custom_emoji_id` and `style`, `disabled` included); `pay` is a `bool = False` that counts only when `True`
(`pay=False` is no action), every other action counts when not `None` (`switch_inline_query=""` is a valid action).
`data` outside 1-64 bytes in UTF-8 is a `ValueError` naming the size and the button's text, never the data; the empty
string is rejected too (the docs' range starts at 1). Other values (`copy_text`, `web_app`, …) are the generated
structs, not strings: one shape per field.

**Rows.** `inline_keyboard` and `reply_keyboard` take either a flat iterable of buttons, cut into rows of `columns`
(the last row shorter), or an iterable of `list` / `tuple` rows, kept as given; a mix, or a row holding a foreign
item (a `KeyboardButton` in an inline keyboard, a `str`), is a `TypeError`. `columns` other than `1` with rows is a
`ValueError` (it would be silently ignored); `columns` must be a positive `int` (`bool` rejected). An empty list gives
an empty keyboard. A bare `str` or `bytes` as `buttons` is a `TypeError` (iterating it would make one button per
letter, `reply_keyboard("Yes")`).

**`reply_keyboard`.** A button is a `KeyboardButton` or a `str` (its text, as the docs allow for simple buttons),
turned into `KeyboardButton(text=…)` so the result is the plain generated type. Its options are exactly the
`ReplyKeyboardMarkup` fields other than `keyboard`, all `None` by default (Telegram's defaults, DEC-017): no
`resize_keyboard=True` by default, so the helper adds no behaviour the Bot API lacks. A test compares the options with
the struct's fields.

**Rejected.** `resize_keyboard=True` by default (popular, but a value the user did not pass and the API does not
default to); `copy_text="…"` or `web_app="https://…"` as strings (a second shape per field); `columns=` reflowing
explicit rows; counting `None` / `False` alike for every action (`switch_inline_query=""` would be lost).

## DEC-108. Pagination: a 1-based row of `«` `‹` `page/pages` `›` `»`, `[]` for one page, `page_of` slices — `active`

Orchestrator decision (2026-12-08), item "Pagination" of stage 7. Details of DEC-095's `pagination` and `page_of`.

**`pagination(page, pages, *, prefix)`.** Returns a row (`list[InlineKeyboardButton]`) to put into
`inline_keyboard([...rows, row])`, not a markup, so it joins the item buttons. Pages count from 1. Labels are `«`
(first), `‹` (previous), `page/pages`, `›` (next), `»` (last): no words, so no language to choose. Each button's data
is `f"{prefix}{n}"`, the page it leads to; the middle one carries the current page (every inline button needs an
action, DEC-107). "Leading nowhere" is taken literally: first and previous are left out on page 1, next and last on
the last page; on page 2 first and previous both lead to page 1 and both stay (a stable layout). One page gives `[]`
(the caller leaves the row out). `page` outside `1..pages` and `pages < 1` are `ValueError`; non-`int` (or `bool`)
is a `TypeError`; an empty `prefix` is a `ValueError` (the `prefix=` filter needs 1-64 bytes, DEC-056); data over 64
bytes fails in `button()` with its message.

**`page_of(items, number, *, per_page)`.** `items[(number - 1) * per_page : number * per_page]`, so the result has
the sequence's own type. A page past the end is empty rather than an error (a stale button after the list shrank);
`number` or `per_page` below 1 is a `ValueError`. No page-count helper: the module docstring shows the rounded-up
division.

**Rejected.** Returning an `InlineKeyboardMarkup` (could not be combined with item buttons); a no-op middle button
without data (impossible: one action required); dropping first/last when they repeat previous/next (layout jumps
between pages); 0-based pages (the label shows `1/5`).

## DEC-109. Albums: held where a part is received, a timer that only hands over, drained before the shutdown's confirmation — `active`

Orchestrator decision (2026-12-08), item "Album collection on `on_message`" of stage 7. Implements DEC-089.

**Option and kinds.** `collect_albums: bool = True`, keyword-only on both bots (`TypeError` for a non-`bool`), stored
on `_BotCore`. Collected kinds (`_ALBUM_KINDS`): the kinds whose payload is `Message` and whose name does not start with
`edited_` — `message`, `channel_post`, `business_message`, `guest_message` at 10.5 — read off `UPDATE_KIND_TYPES`, so a
new `Message` kind is collected without a hand edit. The key is `(kind, chat.id, media_group_id)`: the kind is added to
DEC-089's pair so that one dispatch never mixes kinds (the first part's kind picks the handlers).

**Holding (`_Albums`).** One `threading.Condition` guards the parts of every pending album (by `message_id`, so a part
sent twice — a webhook request Telegram repeats — is kept once) and its deadline, the last arrival plus 1.0 s. The tenth
part flushes the album at once. A part that finds its album overdue (the timer has not run yet) flushes that album and
starts a new one: what is grouped depends on the clock, never on thread scheduling. Every collect (every update the
bot receives while albums are held, not only album parts) also takes every overdue album and dispatches it first, in
the same worker or call: an album is never stranded when its timer is gone — a short-lived event loop
(`asyncio.run(bot.process_update(...))` per request) cancels the timer task with the loop. Album collection still needs
a long-lived process or loop to flush on time: with a loop per request an album waits for the next update, and the
`process_update` docstrings say so. Every album leaves at its deadline (or at the next update after it), so memory is
bounded by the albums of about the last second.

**Where a part is held.** `_receive(update)` replaces `_dispatch` as the entry point of `_batch_work` (the polling
workers) and `process_update` (the webhook workers and framework views); `_dispatch(update, album=None)` dispatches one
update or one album. A part is held by the worker or call that received it, and an album completed by that part (tenth,
overdue) is dispatched right there: the worker already holds its slot (handing it to its own pool would deadlock with
`workers=1`), and `process_update` keeps DEC-064's "in the caller's thread". Polling offsets are unchanged (DEC-063):
a held part counts as taken, and the next `getUpdates` confirms it; holding the offset back would make Telegram send the
parts again in the same run. As for updates in flight (DEC-063), killing the process loses a held album.

**The timer.** `Bot`: one daemon thread (`tgforge-albums`) per bot, started when a part is held and none runs, waiting on
the condition until the earliest deadline and ending when nothing is held (decided under the condition, so a part held
next starts a new one). `AsyncBot`: a task in the running loop with the same lifetime, woken by an `asyncio.Event`. It
only hands a due album over: to `submit` of the workers of the running `run_polling` / `run_webhook` (bounded by
`workers`, DEC-063), otherwise — `process_update` in a framework's view, where tgforge has no workers — to a daemon
thread (`tgforge-album`) or a task of its own. The clock is the module global `_album_clock` (tests replace it).

**Shutdown.** On every exit of `run_polling` / `run_webhook` (stop, Ctrl+C, an error ending polling), before the
workers are joined: the timer is held (no more hand-overs; one in progress is waited for), the workers finish what they
run (`_WorkerPool.wait_idle`, `_AsyncWorkers.join`; they may still hold parts), every album held is handed to them, and
they finish. Then DEC-063's confirming `getUpdates` runs, so a clean stop confirms only handled albums. A second
interruption during this (Ctrl+C on `Bot`, a second cancellation on `AsyncBot`) keeps DEC-047's promise: on `AsyncBot`
the timer task is cancelled first when a hand-over is in progress (blocked in `submit` while every worker is busy, it
would start a handler as soon as a slot frees), then the handler tasks are cancelled (`_AsyncWorkers.cancel()`) and
awaited, again until none is left, before the cancellation is re-raised; on both, the albums the timer took but did not
hand over (`_album_ready`), drained or still held are named in one `WARNING` ("shutdown interrupted: N
album(s) held were not dispatched (update …)") instead of vanishing. Afterwards the
timer is released and hands albums to threads or tasks again. A bare `process_update` has no shutdown hook: an album
still held when the process exits (or its event loop closes) is lost, at most a second after its last part.

**Dispatch.** The album goes through middleware once, as the first part's update. Filters are tried check by check,
each over every part before the next check (the cheap ones reject a mixed album before `func=` sees a part), a `state=`
check once (it reads the session, not a part). `admin_only=` answers are remembered for the filter checks of one
dispatch by `(chat_id, user_id)` (a context variable `_admin_answers`, set by `_handle` around the checks only, so the
handler and other updates never see it): the parts of an album share chat and sender, so an album asks
`getChatMember` once, and so do two `admin_only=` handlers tried for one update. Nothing is cached across updates
(DEC-057). `Context` takes the parts as a fifth positional argument
(default `None`); `ctx.album` is the parts, `[message]` for any other `Message` payload (edited, not collected,
`collect_albums=False`) and `None` for other kinds. Errors reach `on_error` with the first part's update.

**Tests.** A fake `_album_clock`; `advance` moves it, wakes the timer and waits until no album is due and no hand-over
is in progress (the condition on `Bot`, a loop of `asyncio.sleep(0)` on `AsyncBot`), then for the albums' threads or
tasks. No real sleep. The shutdown drain is tested through `run_polling` and through `run_webhook` on both bots, and a
second cancellation on `AsyncBot` during the drain (`workers=1`, two held albums: the first cancelled, the second
logged) and while the timer waits in `submit` for the only worker (no album handler starts afterwards). A test that
moves the clock first waits until the parts are held, and `tick` holds the timer, so no outcome depends on when the
`Bot` timer thread, which waits in real time against the fake clock, happens to wake.

**Rejected.** The timer running handlers itself (a slow handler would delay every other album's flush); the last
`process_update` call waiting out the second and dispatching (a single-threaded web server would never see the next
part in time, splitting every album); collecting in the polling thread only (`process_update` would need a second
path); holding the polling offset for held parts (redelivery within the run, duplicates); a sweep of stale albums
(every album already has a deadline).

## DEC-110. Deep links: a `properties` section calling `tgforge._properties`, one cached `get_me()`, `?startgroup` — `active`

Implements DEC-090 (backlog item "Deep links").

**Generated properties.** `overrides.yaml` gains `properties`: a list of `{type, name, returns, doc}`. The generator
adds to the struct `type` a read-only `@property` `name` annotated `returns` whose body is
`return _properties.<name>(self)`, and `types.py` imports `from tgforge import _properties` only when the section is
not empty. The logic lives in the hand-written leaf module `tgforge._properties` (it imports no generated module at
runtime, so `types.py` can import it), where it is tested like any code; the generated part is a fixed one-line body,
so nothing generated is edited by hand and the YAML carries no Python code. Checks: `overrides.py` (snake_case name,
`CamelCase` type, a simple annotation, one-line doc, no duplicate) and `generator.property_plans` (the type is a
generated struct, not a union or `InputFile`; the name is not one of its fields). A property is a class attribute of
the `msgspec` struct: it is not a field, so it is never encoded or decoded.

**`start_payload`.** `tgforge._properties.leading_command` is the one parser of the leading `bot_command` entity
(UTF-16 units), shared with `commands=`: `(command, username, rest)`. `start_payload` is `rest.strip()` when the
command is `start` (case-insensitive), `None` when the rest is empty, the command is another one, or there is no
leading entity. `/start@name payload` gives the payload whatever `name` is: the message has no bot to compare with
(DEC-034); `commands="start"` already keeps commands for other bots away. The payload is returned as sent, not checked
against the link alphabet: a user may type `/start` with anything after it.

**`deep_link`.** The payload is checked first (`TypeError` for a non-`str`, `ValueError` outside `[A-Za-z0-9_-]{1,64}`),
so a bad call makes no request. The username comes from `_bot_me()`: the dispatcher now caches the `BotFullInfo` of the
one `get_me()` (`_me`, under the former usernames lock) and `commands=` derives its usernames from it, so a bot that
uses both makes one `getMe`. `username` (the primary one), not an `active_usernames` entry, is used. Without a payload
the link is `https://t.me/<username>` (opens the bot), or `?startgroup` with `group=True` (picks a group). A bot without
a username (never for a real bot) is a `RuntimeError`.

**Rejected.** Python code for the property body in YAML (unchecked code in a data file); a closed list of property
kinds in the generator (the logic would live in the generator, untestable as library code); a second `get_me()` cache
for `deep_link`; checking the payload in `start_payload` (it reads what was sent, it does not judge it).

## DEC-111. `download()`: a streamed GET through `_send`, a `.part` file beside the path, no flood retry — `active`

→ The "no flood retry" of the download is replaced in DEC-136: a 429 to the file GET is waited out like a call's.

Implements DEC-091 (backlog item "`bot.download()`").

**Input.** `file` is a `file_id` `str`, a `File` (its `file_path` is used as is, no second `getFile`; a `File` without
one gets a `getFile`) or any object with a `str` `file_id` (`PhotoSize`, `Document`, …; duck-typed through a private
`Protocol`, since the received types share no base class). `save_to` is `None`, a `str` / `os.PathLike[str]` path or
an object with `write` that is not an `io.TextIOBase`. Anything else is a `TypeError` before any request.

**Request.** `_BotCore._file_url` builds `<base_url>/file/bot<token>/<file_path>` (the path URL-quoted, `/` kept) and
the bot sends a GET through the same `_send` as every call, now with `stream=True`: the connect retries of DEC-061
apply and an `httpx` failure becomes `NetworkError` / `TimedOut` with the token redacted. The URL lives only in that
local request; nothing on the bot keeps it. Errors are reported with `method="download"` (no Bot API method is
called). A failure while the body arrives (read timeout, dropped connection) maps the same way, after one attempt.

**Answers.** A 2xx body is the file. Any other status: the body is read and `_parse` raises the `TelegramError` of an
error envelope (`NotFound` for Telegram's 404) or `BadResponse` for anything else (an `ok` envelope with an error
status too). **No flood retry**: the item asks for connect retries only, a file request is not a Bot API method call
(DEC-085's retry is about `_call`), and Telegram does not rate-limit file downloads with 429 in practice; a 429 is
raised as `TooManyRequests` for the caller to decide. The rate limiter does not apply either (not a message send).

**Writing.** Without `save_to` the body is read whole (`bytes`; Telegram serves at most 20 MB). A path is written in
64 KiB chunks to `<path>.<8 hex>.part` (opened with `"xb"`, so the usual permissions, unlike `mkstemp`'s `0600`) in the
same directory and moved over the path with `os.replace` once complete: a failure or cancellation removes the `.part`
file and leaves an existing file at the path untouched. A missing directory is the `OSError` of `open`. A file object
gets each chunk as it arrives; after a failure it may hold part of the file (it is the caller's object; documented).
On `AsyncBot` opening, writing, closing and replacing run in `asyncio.to_thread`, except writes into an `io.BytesIO`
(in memory, so in the loop); the cleanup after a failure runs in the loop, so a cancelled task does not await again
before removing its `.part` file. A cancelled `await asyncio.to_thread(...)` leaves its thread running, so the
cleanup may run while a thread is still inside `open` or `commit`: `_PartFile` keeps a `discarded` flag under a
`threading.Lock`, a late `open` removes the file it just created and a late `commit` does not move it over the path.

**Local Bot API server.** With `base_url=` pointing to one, relative paths download over HTTP as usual. A server
started with `--local` returns an absolute path on its own disk (`/var/lib/telegram-bot-api/<token>/…`): that is a
`ValueError` saying to read the file from the disk. The path is not in the message: it contains the token.

**Rejected.** A temporary file from `tempfile` in the system temp directory (moving it may cross file systems, and a
`mkstemp` file is `0600`); writing straight to the path and deleting it on failure (an existing file at the path would
be lost); the flood retry of `_call` (above); reading a `--local` path from disk (the server's disk is often not the
bot's; left for later); a separate `method` per file (`TransportError.method` names the operation, and the file path
could identify the user's file in logs).

## DEC-112. `run_in_background()`: a daemon thread per call, reported then failed, waits that skip their caller — `active`

Implements DEC-094 (backlog item "`bot.run_in_background()`").

**`Bot`.** Each call starts a daemon thread of its own (`tgforge-background`), never an update worker (DEC-094), as the
album threads do: a `ThreadPoolExecutor`'s threads are joined at interpreter exit, so stuck work would keep the process
alive after a second Ctrl+C (DEC-063). The returned `Future` is made by the bot and kept in a thread-local while the
work runs, so the thread knows which piece of work it runs: a wait for background work started from inside one (such
as `close_client()` called by the work) does not wait for itself and cannot deadlock. The function runs in a copy of
the caller's `contextvars` context, as `asyncio.to_thread` and a task do. A `Future` cancelled before its thread starts
it does not run. `close_client()` only waits; nothing is left to shut down.

**`AsyncBot`.** A task of the running loop, kept in a set until done; outside a running loop a `RuntimeError` names
what to do. A done callback retrieves the task's exception, so a task nobody awaits is not logged again by asyncio as
"never retrieved" (the error handler had it). The waits of shutdown and `close_client()` take the tasks of the current
loop only, never the calling task; cancelled (a second cancellation of a shutdown, DEC-047), they cancel the tasks
and wait for them before re-raising, also when the cancellation comes while the albums are still being flushed.

**Errors.** An `Exception` goes to `_report(error, None, source=…)` before the future / task is done, so whoever waits
for the result sees the report made; the default log record and the record of a failing error handler name
`background function <qualname>` instead of an update. A `BaseException` that is not an `Exception` is only the
future's / task's exception (the work runs outside polling: it does not stop it).

**Waiting.** Graceful shutdown waits after the handlers in flight and the albums held (DEC-089), before the last
`getUpdates` confirmation, also when polling ends with an error; the wait repeats until nothing is pending, so work
started by background work is waited for too. On `Bot` it waits in ticks of `_TICK` (Ctrl+C is seen; a second one stops
the waiting, DEC-063). The parameter annotations differ by bot (`Callable[P, T]` → `Future[T]`, `Callable[P,
Coroutine[Any, Any, T]]` → `Task[T]`), so DEC-031's identical-API test compares this member's parameters by name, kind
and default.

**Rejected.** The update workers (DEC-094); a `ThreadPoolExecutor` (non-daemon threads, above); a module-wide pool
shared by bots (one bot's shutdown would wait for another's work); an `update=` placeholder in the error handler's call
for background errors (DEC-094 says no update).

## DEC-113. `broadcast()`: a context variable switches pacing on and the `_call` flood retry off; `blocked` holds ids — `active`

Implements DEC-092 (backlog item "`bot.broadcast()`").

**One retry layer, one booking.** While a bot's `broadcast()` runs, a private `contextvars.ContextVar` in `tgforge.bot`
holds a per-broadcast `_BroadcastScope` (the bot and an `active` flag the broadcast clears in its `finally`).
`_call` reads it (`scope is not None and scope.bot is self and scope.active`): `_rate_delay` books every `RATE_LIMITED_METHODS` call in the bot's own
`_RateLimiter` even with `rate_limit=False`, and `_flood_delay` raises a `TooManyRequests` at once, so the broadcast's
loop is the only one that waits and retries. A context variable reaches exactly the calls the broadcast makes:
`copy_message` and whatever the `send` function sends, by any method, shortcut or `call()`, and on `AsyncBot` the tasks
it starts (they copy the context); calls from other threads, handlers or tasks running meanwhile keep the bot's usual
behaviour, and the variable is reset when the broadcast ends, raised or not. The flag matters for work that copied the
context and outlives the broadcast (`run_in_background` started from `send`): the copy still holds the scope, but
inactive, so that work is not paced and gets the usual flood retry (review round 1: a bare bot in the variable leaked). Pacing per request (not one booking per
chat) means a `send` of a photo and a text is paced as two messages, and with `rate_limit=True` a message is still
booked once. Calls that send no message (`getChat` inside `send`) are not paced, as with `rate_limit=True`.

**The loop.** Chats are sent one after another, in the order of `chat_ids` (any iterable, read once). A
`TooManyRequests` with a `retry_after` is waited in full (`_sleep` / `_async_sleep`), logged as a `WARNING` on
`tgforge.bot` (`broadcast: flood control (<description>); retry 1 of 3 in 120 s`), and the same chat is tried again,
calling `send` again from the start (documented: a `send` of several messages may repeat the ones before the refused
one); after `flood_retries` retries, or at once without `retry_after`, the chat goes to `failed`. `flood_retries=0`
means no retry. `_GONE` errors (`BotBlocked`, `UserDeactivated`, `BotKicked`, `ChatNotFound`,
`CantInitiateConversation`) go to `blocked`; any other `TelegramError` or `TransportError` to `failed`. With `copy=`,
`ChatNotFound` goes to `failed` with the error instead (orchestrator decision): the bot may have lost access to the
source chat, and then every copy answers "chat not found", which must not mark the whole audience blocked. Telegram's
"message to copy not found" (the source message deleted) has no class of its own in the error table, so it is a plain
`BadRequest` and goes to `failed` for every chat; a dedicated class that stops the broadcast as fatal is left for when
the table gets one. Any other exception (a bug in `send`, Ctrl+C, a cancellation) propagates, never swallowed, with the
report so far set as its `broadcast_report` attribute and a note `broadcast stopped after <n> sent` (`add_note`), so a
retry can skip chats that already got the message (orchestrator decision; caught as `BaseException`, so cancellation
is covered). On `Bot`, a `send` returning an awaitable is the `TypeError` of `_sync_result`; the function's kind is
checked by `_check_kind` (DEC-041) before anything is sent.

**Report.** `tgforge.utils.broadcast.BroadcastReport`, a plain mutable `dataclass` (a public submodule, DEC-033):
`sent` and `blocked` are lists of chat ids, `failed` a list of `(chat_id, error)` pairs. `blocked` holds ids only: what
to do with them is the same for all five errors (stop sending), and a plain list goes straight to a database update;
`failed` needs the error to decide on a resend. Each chat id given is in exactly one list, a repeated id once per time.

**API checks.** `broadcast`'s `send` annotation names the bot's kind of function, so DEC-031's identical-API test
compares it by parameter name, kind and default, as `run_in_background` (DEC-112). The docstring points to
`bot.run_in_background(bot.broadcast, ...)` for a broadcast started from a handler.

**Rejected.** Booking one limiter slot per chat in the loop (a `send` of two messages would go through at twice the
limit, and with `rate_limit=True` every message would be booked twice); a flag argument passed down to `_call` (the
`send` function's calls do not go through the broadcast's code); concurrent sends (not asked for by DEC-092; one chat
at a time keeps the order, the retry and the report simple); `blocked` as `(chat_id, error)` pairs (above).

## DEC-114. `throttle=`: a last check holding per-handler windows by state key; `on_throttled` called like a handler — `active`

Implements DEC-093 (backlog item "`throttle=` and `@bot.on_throttled`").

**Where.** On every decorator whose payload has an author (the kinds of `USER_PATHS`, like `state=`, DEC-077), last in
the signature and last in the check order: `..., admin_only, func, throttle`. `KIND_FILTERS` keeps signature order
equal to check order (DEC-053), so `func=` is no longer the last name of those kinds. Annotated `float | None`; a
positive finite `int` or `float`, checked when the decorator is called: `bool` or a non-number is a `TypeError`, zero,
a negative, `nan` or `inf` a `ValueError` (zero would throttle nothing: leave it out). The generator now splits a
`KIND_FILTERS` entry over several lines when it is too long for one, as ruff does.

**Mechanism.** The builder returns a `Check` carrying a `Throttle` (`tgforge.filters`); the dispatcher takes it out of
the handler's checks (`_Handler.throttle`) and asks it once every other check passed for the update (for every part
of an album, which is one dispatch and so one hit, DEC-089/DEC-109). Only updates that would otherwise run the handler
count. `Throttle.hit(key)` answers `run` (no open window: one starts now), `notify` (the first update inside the
window) or `skip` (later ones). The window starts when the handler is let run and lasts N seconds; a run inside it is
impossible, so the next run starts the next window. The key is the state key (DEC-068 with the bot id, DEC-082);
an update without one (no author, sent on behalf of a chat, a channel post) is never throttled: there is nobody to
slow down, and "match nothing" would silently disable the handler. Windows are per handler: each registration, and
each `include` of a router into a bot, gets its own `Throttle`.

**Memory and concurrency.** The windows are an `OrderedDict` in start order (a new window is inserted at the end), so
each hit pops the windows that ended from the front: memory holds only the keys whose window is open, at O(1)
amortised per hit. A `threading.Lock` guards it; nothing inside awaits, so it serves `Bot`'s worker threads and
`AsyncBot`'s tasks alike. The clock is `tgforge.filters._throttle_clock` (`time.monotonic`), looked up at call time so
tests replace it, as `_album_clock` (DEC-109). In-process only (DEC-093).

**Throttled update.** `_handle` returns `False` (no handler ran) and tries no other handler; a `DEBUG` record names
the handler. On `notify` with an `on_throttled` registered it is called like a handler: `(payload)` or
`(payload, ctx)` (DEC-067), a plain `def` on `Bot`, an `async def` on `AsyncBot`, checked at registration like
`on_error` (`TypeError` for the wrong kind or arity; a second one a `ValueError`); its exceptions go to the error
handler. A throttled callback query is answered by `auto_answer_callbacks` like a matched one (DEC-087, DEC-103): the
button's spinner stops, and an `on_throttled` that answers ("slow down") suppresses the empty answer.

**Start warning.** `_receiving_options`, which `run_polling` and `run_webhook` of both bots call once at start, logs
one `WARNING` on `tgforge.dispatcher` naming the throttled handlers when there is no `on_throttled`.
`process_update` alone logs nothing (no start to log at).

**Rejected.** Making `throttle=` an ordinary payload test (it needs the key, and it must count only updates that
passed everything else, which a test in the middle of the list cannot know); recording the hit after the handler
returned (two concurrent updates would both run); a periodic sweep thread or a size cap for stale windows (the
in-order pruning bounds memory with no thread); throttling author-less updates by chat (not what "per user" says);
leaving throttled callback queries unanswered (the client spins until it times out).

## DEC-115. `tgforge.testing`: `MockBot` / `AsyncMockBot` subclass the bots; `calls`, `feed_*`, answers — `active`

Maintainer decision (2026-12-08, option (a) of the stage 8 split).

**Shape.** `MockBot(Bot)` and `AsyncMockBot(AsyncBot)` in the public module `tgforge.testing` (own `__all__`, DEC-033;
not imported by `import tgforge`, like `tgforge.state.redis`). They are the real bots with every method, decorator and
option, over an in-process fake transport with a fixed fake token: no request leaves the process. One flat object, as
`bot` is in the library:

```python
from tgforge.testing import MockBot

bot = MockBot()


@bot.on_message(commands="start")
def start(message):
    bot.reply_to(message, "Hi")


bot.feed_message("/start", user_id=1)
assert bot.calls[-1].method == "send_message"
assert bot.calls[-1].params["text"] == "Hi"
```

**Calls.** Every request through `_call` is recorded in order in `bot.calls` as `Call(method, params)`, `method` in
snake_case (the name users call; shortcuts are recorded as the method they send), `params` as sent (bot defaults
applied). **Answers.** `set_answer(method, result, *, once=False)` and `set_error(method, error, *, once=False)`:
by default the answer holds for every later call of the method; `once=True` queues it for the next call only (queued
answers are used first, in order, then the standing one). Without one, `True`, a synthesized
`Message` (chat and text from the params) or a `MessageId` where the return type allows, otherwise a `LookupError`
naming `set_answer` (a silent placeholder would let a wrong test pass). **Updates.** `feed_message`,
`feed_callback_query` and `feed_update` build plausible updates and dispatch them in the caller's thread / task, the
handlers finished when the call returns; a handler exception without `on_error` is raised out of `feed_*`. The
exact synthesized values go to the item's DEC entry.

**Reason.** Tests read like the bot they test; agents learn one object. `examples/` and the guide are run against it
by replacing `tgforge.Bot` with `MockBot`.

**Rejected.** (b) a separate fake Telegram passed as `transport=` (two objects and a token in every test); (c) a
call recorder only (every test builds update JSON by hand).

→ Calls, answers and the synthesized answers: DEC-125. Feeding updates: DEC-126.

## DEC-116. Typing: `pyright[nodejs]` in `dev`, strict over `src/` and `examples/`, a `typecheck` job — `active`

Maintainer decision (2026-12-08, option (a)). Replaces DEC-106's "no type checker is a dev dependency".

`pyright[nodejs]` (the PyPI package with Node.js in a wheel, so `uv run pyright` works the same locally and in CI)
joins the `dev` group pinned to an exact version (`pyright[nodejs]==X.Y.Z`, the version in `uv.lock` the same), so
a new pyright release never turns CI red by itself; it is updated deliberately, in its own commit with the fixes it
needs. `[tool.pyright]` in `pyproject.toml` sets `strict` over `src/` and `examples/` and
`pythonVersion = "3.11"`. `tests/` is not under strict except `tests/typing/`, snippet files with `assert_type` that pin
the public typing contract. A `typecheck` job in `ci.yml` runs it on one Python version. Generated code is made clean
by the generator (DEC-001), never by hand; a `# type: ignore` needs the pyright rule and the reason in a DEC entry.

**Reason.** It is the checker users already run (Pylance in VS Code), and agents rely on what it reports.

**Rejected.** (b) `basedpyright` (a fork with other rules than the users' Pylance); (c) a CI-only action (no check
before a commit).

→ The snippet directory is `tests/typecheck/` (not `tests/typing/`, which would shadow the stdlib `typing` if `tests/`
lands on `sys.path`), and an `async def` handler on `Bot` is not a type error: DEC-124.
→ `tests/test_agent_style_end_to_end.py` also joins `include` and `strict`: DEC-135.

## DEC-117. The guide for agents writing bots ships in the package: `python -m tgforge agents` — `active`

Maintainer decision (2026-12-08, option (a)).

The guide is `src/tgforge/AGENTS.md`, in the wheel, so it always matches the installed version; `python -m tgforge
agents` prints it (`python -m tgforge agents > AGENTS.md` puts it into a bot project). It is the first part of
`llms-full.txt` (DEC-118) and linked from the README. Its lists are generated blocks (DEC-120); its `python` blocks run
against `MockBot` like the README's (DEC-066). The root `AGENTS.md` stays the guide for agents working on tgforge and
points to it.

**Reason.** An agent in a user's project never sees the repository's root file; one offline command gives it the
right text for the installed version.

**Rejected.** (b) a repository file only (needs a network and may not match the installed version); (c) replacing the
root `AGENTS.md` (agents working on the library would read instructions for bot authors).

## DEC-118. `llms.txt` (index) and `llms-full.txt` (all documentation in one file) at the repository root — `active`

Maintainer decision (2026-12-08, option (a)).

**Meaning of "full".** By the llmstxt.org convention `llms.txt` is the short index (summary plus links) and
`llms-full.txt` is the whole documentation in one file. "Full" means all docs, not the complete raw spec: the
per-parameter descriptions of ~170 methods would double the size for text agents rarely need, and
`python -m tgforge doc <name>` gives them for the installed version. Both files start with a header line saying so.

**Content.** `llms.txt`: title, one-paragraph summary, links to the guide, the README sections, `llms-full.txt` and
`examples/`. `llms-full.txt`: the guide (DEC-117), every README section, then the reference: every method and shortcut
with its signature and one-line description, every type with its fields, every named error with its hint, the
conveniences with their options. Generated by `codegen/llms.py` as a step of `python -m codegen` (DEC-120),
deterministic bytes, committed, covered by the CI freshness check. Links point to the GitHub repository until the docs
site (stage 9), which publishes the same files. Not in the wheel (the guide and `doc` are there).

**Rejected.** (b) every parameter description inline (~1 MB, a copy of the spec that does not fit a context window);
(c) waiting for the docs site (agents need it before stage 9).

→ Size (first version, Bot API 10.5): `llms-full.txt` is ~396 KB (~11,900 lines: the guide ~34 KB, the README ~50 KB,
the reference ~310 KB, most of it the 426 types with their fields), `llms.txt` ~8 KB. Format details: DEC-134.
→ The docs site publishes both files at its root, and the GitHub links of `llms.txt` move to the site: DEC-139.
→ `llms.txt` becomes a table of contents of per-topic files under `llms/`, `llms-full.txt` their concatenation:
DEC-163.
→ The per-topic files, the table of `llms.txt` and `llms-full.txt` as their concatenation, as built: DEC-177.

## DEC-119. A usage example for every method and shortcut: generated, overridden for common ones — `active`

Maintainer decision (2026-12-08, option (b): all methods, not only the common ones). Implements ROADMAP "API rules" 3
("example"); `MaxLen` constraints (rule 2) stay out of stage 8.

**Generated default.** The generator writes an `Example::` block for every method and shortcut of `Methods` /
`AsyncMethods` (awaited on the async one): one call with the required parameters filled from a value table keyed by
parameter name first, then by type, full parameter names (DEC-081):

| Rule | Value |
| --- | --- |
| `chat_id`, `from_chat_id` | `123456789` |
| `user_id` | `987654321` |
| `message_id` / `message_ids` | `42` / `[42, 43]` |
| `text`, `caption` | `"Hello"` |
| `url` (and names ending in `_url`) | `"https://example.com"` |
| `callback_query_id` and the other `…_query_id` | `"4382bfdwdsb323b2d9"` |
| a file parameter (`InputFile` or `String`) | a `file_id`-like string, `"AgACAgIAAxkBAAIBOWZ"` |
| a shortcut's object | the payload name: `message`, `callback_query`, `inline_query`, … |
| `Integer` / `Float` / `Boolean` / `String` | `1` / `1.0` / `True` / `"example"` |
| a `Literal` alias | its first value |
| `Array of X` | a one-element list of X's value |
| a struct | built from its own required fields by the same rules |
| a union | its first member |

Names win over types. A type no rule covers, or a struct whose required fields lead back to itself, fails generation
naming the method and parameter, so a new Bot API method gets an example the day it appears or a new rule. New name
rows may be added later without a new DEC.

**Hand-written override.** An `examples` section in `overrides.yaml` (name → code block) replaces the default for the
common methods and shortcuts; the generator checks the name and that the block calls its method. A hand-written
example may make other calls too (send first, then edit).

**Checks.** Every example, generated or hand-written, sync and async, runs in the tests against `MockBot` /
`AsyncMockBot` (DEC-115): a generated example makes exactly its own call, a hand-written one makes its own call
among any others; `tests/test_docstring_calls.py` binds each call to the signature.

**Reason.** Agents copy the example next to the method; generating the default keeps ~170 examples correct across Bot
API versions, and the override spends human effort only where it pays.

**Rejected.** (a) examples for ~15 methods only (the maintainer wants all); hand-writing all ~170 (template work that
drifts with every Bot API release); (c) none.

→ Amended by DEC-198: every method and shortcut has a hand-written example; `python -m codegen` fails on one without,
printing the generated default as a draft to start from, which no committed docstring holds any more.

## DEC-120. One command regenerates every derived artifact; CI fails on any diff; lists in docs are generated — `active`

Maintainer decision (2026-12-08).

**Command.** `uv run --group dev python -m codegen` (`codegen/__main__.py`, on the existing codegen entry points, no new
tool) regenerates, from the committed spec, `overrides.yaml` and code, without network: `src/tgforge/_generated/` (its
docstring examples included, DEC-119), the generated blocks of the README and the guide (DEC-117), `llms.txt` /
`llms-full.txt` (DEC-118), and any later derived file. Fetching and parsing the docs page stay separate commands
(`codegen.fetch_docs`, `codegen.parser`): they touch the network or the recorded fixture, not the derived files.

**Generated blocks.** In hand-written Markdown, every list that can be derived from code or spec is a marked block
filled by the command: the options of `Bot(...)` / `AsyncBot(...)`, the filter arguments per decorator, the named
errors with their hints, the convenience switches, the shortcuts (name, the method it calls, the object it takes).
Hand-written prose is kept for explanations only. The marker
syntax is fixed in the item that adds it.

**Freshness.** The CI `lint` job runs the command and fails on any diff or untracked file in the repository; the
reproducibility test of DEC-021 is generalised to all derived files. Hand-written prose stays protected by tests: README
and guide code is executed (DEC-066), docstring calls are bound to signatures, `examples/` run against `MockBot`, and a
test checks that every public bot option and filter argument is mentioned in the README or the guide.

**Later stages.** The docs site (stage 9) builds from the same sources and runs the same command first; the daily
spec-update Action (stage 10) runs this one command after the parser and opens its PR with the result.

**Reason.** Derived documentation can never go stale relative to the spec, the overrides or the code, and there is one
thing to remember (documented in the root `AGENTS.md` and ROADMAP).

**Rejected.** One command per artifact (one forgotten step leaves stale docs); hand-written option lists checked only by
a mention test (lists drift in wording and defaults); a separate docs tool (a second entry point to keep in sync).

→ The steps, the marker syntax, the block names and their sources are fixed in DEC-122.
→ The generated sync runtime `src/tgforge/_sync/` (from `src/tgforge/_async/`): DEC-162.

## DEC-121. The DEC-081 name check: bare names and handler parameters, not Bot API fields — `active`

Orchestrator decision (2026-12-08, stage 8 split review). Clarifies how DEC-081 is checked; DEC-081 is unchanged.

The checks of README, guide, docstring and example code (`ctx`, `msg`, `cb`, `query`) look at bare names only: function
parameters (handlers, middleware, error handlers) and names read or assigned (AST `Name` / `arg` nodes). Attribute
access and keywords are allowed, because they are Bot API names (ROADMAP "API rules" 1): `inline_query.query`,
`answer_inline_query(..., query=...)` and the like. The README check of `tests/test_readme.py` moves to the same AST
rule in the stage 8 docstring item.

**Rejected.** A word regex over the code (rejects `inline_query.query`, a Bot API field); exempting `query` entirely
(lets `def handle(query)` back in).

## DEC-122. `python -m codegen`: steps in fresh processes; `<!-- generated: name -->` blocks; option lists from `Args:` — `active`

Stage 8 item "One regeneration command and generated lists in the docs" (DEC-120).

**Command.** `codegen/__main__.py` runs the modules of `STEPS` in order, each as `python -m <module> <args>` in a fresh
process started in the repository root with `src/` and the root first on `PYTHONPATH` (so a copy of the repository
regenerates itself, not the installed checkout), and stops at the first failing step with its exit code. Today:
`codegen.generator` (into `src/tgforge/_generated/`), then `codegen.docs`. Every step, the generator included, gets a
fresh process, so each one reads what the earlier ones wrote; a new derived file is one entry in `STEPS`.

**Markers.** A generated block is a line `<!-- generated: NAME -->` and a line `<!-- /generated -->` (each alone on its
line, `NAME` lower-case letters, digits and `-`); the command replaces what lies between them with a blank line, the
rendered list and a blank line, and keeps everything else byte for byte. An unknown name, an unclosed block, a closing
marker without an opening one, a block inside a block and any other line containing `<!-- generated` / `<!--
/generated` fail the step naming the file and line, and nothing is written. The documents are listed in
`codegen.docs.DOCUMENTS` (the README today; the guide joins it), the renderers in `codegen.docs.BLOCKS`:
`bot-options`, `switches`, `filters`, `filter-kinds`, `errors`, `shortcuts`.

**Sources.** `bot-options`: the parameters of `Bot.__init__` (name, default) and a Google-style `Args:` section at the
end of the `Bot` docstring, one entry per parameter in signature order (the step fails otherwise); `AsyncBot` has its
own `Args:` section and must take the same options with the same defaults, its type differences are prose. `switches`:
`tgforge.bot._OFF_SWITCHES`, the conveniences on by default with their off value (`tests/test_off_switches.py` checks
it against its scenario). `filters`: the first sentence of each filter's description in the generated `on_<kind>`
docstrings, from the first kind (in `KIND_FILTERS` order) that takes it, DEC references dropped; `filter-kinds`: the
decorators grouped by equal filter sets of `KIND_FILTERS`. `errors`: `NAMED_ERRORS` of `tgforge.errors` with each
class's base, description and `hint`. `shortcuts`: the `shortcuts` section of `overrides.yaml` (name, method in
snake_case, targets, `doc`). reST literals become Markdown code spans; bullet lists wrap at 120 columns, tables do not
wrap.

**Checks.** `tests/test_regenerate.py` (DEC-021 generalised): the committed docs blocks are what `fill` renders; a copy
of `codegen/`, `spec/`, `src/` and the documents, made stale (a block, an edited and a deleted generated module),
regenerated twice by `python -m codegen` gives identical bytes equal to the committed files; marker errors; the mention
test (every keyword-only option of `Bot` / `AsyncBot` and every filter argument appears as `` `name=`` or `` `name` ``
in the documents); the CI step. CI's `lint` job runs the command, then `git diff --exit-code` and an empty
`git ls-files --others --exclude-standard` over the whole repository.

**Rejected.** Running the docs step in the command's own process (it would import the package as it was before the
generator rewrote it); option descriptions from the prose of the class docstring (no stable one-liner to cut);
a hand-written description table in `codegen/` (a second place to keep in step with `Bot`); HTML comments carrying
attributes (`<!-- generated: errors columns=… -->`): nothing needs them yet.

→ Review round 1: the docs show one description per filter, so its first sentence must be the same in every
`on_<kind>` docstring that has the filter (the step fails naming both kinds otherwise); kind-specific details go in a
later sentence. `func=` now reads "A callable taking the handler's payload (never `context`)…", the payload type in
the second sentence.

## DEC-123. pyright over the generated package: pinned `1.1.414`, a third `split: bool` overload, `"date" in obj` — `active`

Stage 8 item "pyright strict over the generated package" (DEC-116).

**Setup.** `pyright[nodejs]==1.1.414` in the `dev` group (the wheel bundles the pyright npm package and Node.js, so
it runs offline). `[tool.pyright]`: `include = ["src"]`, `strict = ["src"]`, `pythonVersion = "3.11"`; `examples/`
joins both when it exists. Tests run it as `python -m pyright --pythonpath <sys.executable>` of the running
interpreter (`tests/conftest.py::run_pyright`), not from `PATH`, so it is the pinned pyright under `uv run` and in the
3.11 environment alike, with `PYRIGHT_PYTHON_IGNORE_WARNINGS=1` (the wrapper's version check would ask PyPI).
`tests/test_pyright.py` checks `src/tgforge/_generated/` with zero errors; the hand-written modules are the next item.

**Generator fixes.** No `# type: ignore` was needed.
- Splittable methods get a third `@overload`, `split: bool = False` → `Message | list[Message]`, after the two
  literal ones. pyright expands a `bool` argument to `Literal[True]` / `Literal[False]` only while the expansion of
  the call's other union-typed arguments stays under its limit; `reply_to` / `answer_to` pass about a dozen optional
  values and a plain `bool` `split` on, and failed with "No overloads match". A user's call with several `X | None`
  variables fails the same way, so the stub is part of the public typing, not a workaround for generated code. This
  reverses DEC-106's rejection of the third stub.
- `dec_hook` tests `isinstance(obj, dict) and "date" in obj and obj["date"] == 0`: `obj.get(...)` on the `dict`
  narrowed from `Any` is partially unknown under strict (`reportUnknownMemberType`); `in` and `[]` are not, and
  the result is the same.

**Rejected.** An `if split: … split=True … else: … split=False` branch in each shortcut (two copies of every long call
and still the user-side failure); `cast("dict[str, Any]", obj)` (one more import for one line); running pyright via
`uv run pyright` from a test (spawns `uv`, which may sync another environment).

## DEC-124. pyright strict over the hand-written code: rule-named ignores only, internals in internal modules — `active`

Stage 8 item "pyright strict over the hand-written code and the public typing contract" (DEC-116, DEC-123).

**Config.** `[tool.pyright]`: `include` and `strict` are `["src", "tests/typecheck"]` (`examples/` joins both when it
exists); `enableTypeIgnoreComments = false`, so a bare `# type: ignore` (which pyright reads as "ignore everything on
the line") suppresses nothing, and `reportUnnecessaryTypeIgnoreComment = "error"`, so a `# pyright: ignore[rule]` that
suppresses nothing fails. The ~50 mypy-style `# type: ignore[...]` of the hand-written code are gone, replaced by real
types. A suppression names its rule and its reason (`# pyright: ignore[rule]  # why`); `tests/test_pyright.py` checks
that for every line of `src/` and that generated code has none. There are five, all `reportPrivateUsage` for
package-internal access to a protected member of a public class: `InputFile._read` by the bot (DEC-025),
`Context._session` set by the dispatcher (DEC-076), and `Router._tree` / `_registrations` / `_close` read by
`bot.include` (DEC-058). Making these public would add names to public classes; a constructor argument for the
session would too.

→ `tests/test_agent_style_end_to_end.py` also joins `include` and `strict`: DEC-135.

**Module-level internals have plain names in internal modules.** `reportPrivateUsage` also flags `from m import _x`
across modules (and `reportUnusedFunction` the definition). The package already names internals plainly in internal
modules (`tgforge._split`, `tgforge.filters`, `tgforge.transport`), so the shared helpers lose their underscore where
the module is not public (DEC-033): `tgforge.dispatcher` (`SyncDispatcher`, `AsyncDispatcher`, `payload_kind`,
`payload_state_key_parts`, `state_key_parts`, `sync_result`, `check_arity`), `tgforge.state._storage` /
`_handle` / `_session` (`check_key`, `check_ttl`, `check_value`, `sync_storage`, `async_storage`, `DirectStorage` and
its `storage`, `Session`) and the generated `drop_none` (by the generator). The public set stays each module's
`__all__`. The server code of `run_webhook` moves from the public `tgforge.webhook` to the internal
`tgforge._webhook_server` (amends DEC-065's "Where"; its logger is still `tgforge.webhook`); it checks a given secret
with the public `check_secret_token(None, secret)`. `tgforge.webhook` keeps exactly `SECRET_TOKEN_HEADER` and
`check_secret_token`.

**Runtime checks of typed arguments.** An `isinstance` on an argument whose annotation already says the type is
`reportUnnecessaryIsInstance`, but the checks are wanted (untyped callers get a clear `TypeError` before any request).
They go through `tgforge._checks`: `is_instance(value, kind)`, `is_int` (not `bool`) and `is_number` (`int` or `float`,
not `bool`), which take `object`. Same behaviour, same messages.

**Mixins.** `_Dispatcher` declares what `_BotCore` sets or defines (`_bot_id`, `_token`, `_auto_answer_callbacks`,
`_collect_albums` as annotations; `_expect_answer`, `_take_answer`, `_decode_update`, `_undecodable_update` and the
per-flavour `_receive`, `_report`, `_ensure_album_timer` as stubs under `if TYPE_CHECKING:`, so the runtime MRO is
unchanged). The generated Bot API methods are reached through `self._api`, a property casting the dispatcher to
`Methods` / `AsyncMethods`: stubs of public methods in the dispatcher would come before `Methods` in the MRO and become
the bots' public signatures. The filter engine's `Owner` is a `NamedTuple` the bot builds (`name`, `is_async`,
`bot_usernames`, `is_chat_admin`) instead of a protocol of the bot's protected members; a router uses one that fails if
called.

**Typing changes users see.** `RedisStorage` / `AsyncRedisStorage` take any client with `get`, `set(px=)` and
`delete` (private protocols; DEC-080 already duck-types them) instead of `redis.Redis` / `redis.asyncio.Redis`, and
the module imports redis-py with `importlib.import_module`, so it type-checks without the extra installed (redis-py is
not a dev dependency, DEC-080); redis-py 8's own overloads satisfy the protocols, a sync client is rejected where an
async one is expected. `broadcast(chat_ids, send)` is generic in the chat id type (`_ChatIdT`, bound `int | str`), so
a `send(chat_id: int)` type-checks with a list of `int` ids.

**`Any` left in the public surface**, all at the JSON boundary or the bot type of a handler: `bot.call(**params: Any)
-> Any` (a method tgforge does not know); `context.data`, `StateHandle.get_data` / `set_data` / `update_data` and their
async twins (`dict[str, Any]`, JSON values); `UndecodableUpdate.raw` (decoded JSON); `Context[Any]` in the generated
handler bounds (the handler's own annotation, `Context[Bot]` or a subclass's, decides; `Context` is invariant).

**Typing contract.** `tests/typecheck/` holds snippet files that are never run: `handlers.py` (decorators return the
function unchanged, kept parameters and return type; `(message)` and `(message, context)`; a plain `def` on
`AsyncBot` and a handler of another payload are errors), `context.py` (`Context[Bot]` / `Context[AsyncBot]`
attributes, `bot.state(...)` handles), `methods.py` (`split=` overloads, `download` overloads, `call` → `Any`,
`broadcast`), `utils.py` (`tgforge.utils` return types). An expected error is a line with `# pyright: ignore[rule]`,
which fails as unnecessary once the error is gone. `tests/test_pyright.py` runs pyright over `src/` and
`tests/typecheck/` (zero errors), checks the config, and checks that a broken `assert_type` and a vanished expected error
fail. The CI `typecheck` job runs `uv run --group dev pyright` on Python 3.11.

**`async def` handler on `Bot`: a runtime check, not a type error.** Maintainer decision (2026-12-08, option (c)),
amending the item's contract. `Bot`'s handler bounds keep `Callable[[<Payload>], object]`: no type can express "any
return value except a coroutine"; requiring `None` would flag common early exits such as `return bot.reply_to(...)`
and lambda handlers, and a `@deprecated` overload for coroutine functions is not an error by default (pyright reports
it only with `reportDeprecated` on, off even under strict). The guard stays the `inspect` check at decoration time, a
`TypeError` naming the handler (DEC-041; `tests/test_dispatch.py`). The snippet directory is `tests/typecheck/`, not
`tests/typing/`, which would shadow the stdlib `typing` if `tests/` lands on `sys.path`.

**Rejected.** Turning `reportPrivateUsage` / `reportUnnecessaryIsInstance` off (they catch real mistakes in user code
and `examples/`); dropping the runtime checks; `cast("Bot", self)` in the dispatcher (still a protected access from
outside `_BotCore`); redis-py as a dev dependency (DEC-080).

## DEC-125. `MockBot` calls and answers: recorded in `_call`, answered through a fake transport, defaults by return type — `active`

→ `set_file(file_id, data)` answers `get_file` and the file GET of `download()` for that file id (DEC-136).

Stage 8 item "`tgforge.testing.MockBot`, calls and answers" (DEC-115).

**Construction.** `MockBot(token=None, /, **options)` / `AsyncMockBot(...)` take an optional positional-only token,
ignored (so `examples/` and the guide run by replacing `tgforge.Bot` with `MockBot` in
`Bot(os.environ["BOT_TOKEN"])`, DEC-115;
the fixed fake token keeps the bot id and `get_me()` consistent), and every keyword option of `Bot` / `AsyncBot`
except `client=` and `transport=`; they always use the fixed fake token `1234567890:MockBot-fake-token` (bot id
`1234567890`). The bot's own `httpx` client gets an in-process transport (`httpx.BaseTransport` /
`AsyncBaseTransport`) that answers from the prepared answer and never opens a socket; a request it has no answer for
(the file GET of `download()`) raises `LookupError`. Both share a plain mixin `_MockCore` (`calls`, `set_answer`,
`set_error`) placed before the bot class in the MRO.

**Recording.** The mock bots override `_call` (the one place every generated method, shortcut, `call()`, `split=True`
part and convenience sends through): the call is appended to `bot.calls` as `Call(method, params)` (a `NamedTuple`,
so `method, params = bot.calls[-1]` works) before it is answered, so a call that raises is recorded too. `method` is
the docs name in snake_case (`call("anyNewMethod")` → `"any_new_method"`); `params` is a copy of
`_with_defaults(...)`: what `_request` encodes, the bot defaults filled in, a nested struct that got a default as the
dict that is sent, an `InputFile` as the object.

**Answers go through the real path.** The answer is encoded as a `{"ok": true, "result": …}` envelope and handed to the
fake transport through a context variable (per thread and per task, so concurrent handlers do not mix answers); the
real `Bot._call` then parses and decodes it into the method's return type, so a set answer may be a typed object or
the same JSON as a `dict`, `call()` returns plain JSON as against Telegram, and `_note_answer` (auto-answer), the rate
limiter and `split=True` run as in production. An answer that does not decode into the return type raises `TypeError`
naming the method; one that cannot be encoded too. `set_answer(method, result)` takes a value or a function of the
params (a plain `def` on both bots); `set_error(method, error)` an exception instance (raised as it is) or class: a
`TelegramError` class is built as from an answer, `error_code` from `NAMED_ERRORS` / `ERROR_CLASSES` and the
description `"<status>: <pattern>"` (`ChatNotFound` → 400, `"Bad Request: chat not found"`), any other class is
created without arguments (checked when set: `TypeError` asking for an instance otherwise). Errors are raised before
the send, so they are never flood- or connect-retried. Method names must be snake_case (`ValueError` suggesting it for
`"sendMessage"`); unknown names are allowed for `call()`. `once=True` answers wait in a per-method queue used before
the standing answer. `Call.params` and the params an answer function gets are `dict[str, Any]`: the parameters as sent,
the JSON boundary of DEC-124; `tests/typecheck/testing.py` pins the types (a `MockBot` is a `Bot`, no `client=`).

**Defaults by return type** of the call (`return_type` passed to `_call`): `Literal[True]` → `True`; `Message` → a
synthesized message; `Message | Literal[True]` (the edits) → `True` with `inline_message_id`, else a message;
`MessageId` → a new id; `BotFullInfo` (`get_me()`) → the bot user `MockBot` (id `1234567890`, `can_join_groups` on,
every other capability off), so `commands=` matching `/start@MockBot` and `deep_link()` work. Anything else, `Any` of
`call()` included, raises `LookupError` naming `bot.set_answer('<method>', result)`. A synthesized message has an
increasing `message_id` per bot (shared with `MessageId`; an edit keeps the `message_id` of its params), `from` the bot
user, `date` the current time, `chat` from `chat_id` (positive: `private`; `-100…`: `supergroup`; other negative:
`group`; `"@name"`: a `channel` with that username and the id `-1001000000000`; none: id 0), and `message_thread_id`,
`text` and `caption` copied from the params as sent (markup not parsed, no entities).

**Rejected.** Answering in `_call` without the transport (the decoding, `call()`'s plain JSON and `_note_answer` would
be re-implemented); recording in the transport (`InputFile` objects and defaults-as-sent are lost on the wire); a
silent placeholder for unknown return types (DEC-115).

## DEC-126. `MockBot` feeding updates: built as JSON, through `process_update`, uncaught errors collected and raised — `active`

Stage 8 item "`MockBot`: feeding updates" (DEC-115).

**Shape.** `feed_message(text, *, user_id=42, chat_id=None, chat_type="private", first_name="User", username=None)`,
`feed_callback_query(data, *, message=None, user_id=42, chat_id=None, chat_type="private", first_name="User",
username=None)`, `feed_update(data, /)` and `flush_albums()` on `MockBot`, the same awaited on `AsyncMockBot`; all
return `None`, like `process_update` (DEC-064): a test reads what happened from `bot.calls`. `text` / `data` are
required and positional, the rest keyword-only (DEC-051). `chat_type` is `Literal["private", "group",
"supergroup"]` (a private alias): a channel post has no author and is a `channel_post` update, fed with
`feed_update`; any other value is a `ValueError` saying so. Wrong argument types (`text` / `data` not a `str`, a
`bool` or non-`int` id, `message=` not a `Message`) are `TypeError`s naming the argument, before anything is
dispatched; an empty text is a `ValueError` (Telegram never sends one, and `text=""` is rejected by the filter,
DEC-055). A chat id whose sign contradicts `chat_type` is a `ValueError` too: a private chat's id is the user's,
positive (`chat_id=`, or `user_id` when it stands for the chat), a group's or supergroup's negative; such an update
would be a test passing on a chat Telegram never sends.

**Synthesized updates** are built as plain JSON and handed to `process_update` as a `dict`, so they go through the one
decoding path of polled and webhook updates (DEC-064) and a malformed synthesized update could never pass silently.
`update_id` counts from 1 per bot; a fed message takes its `message_id` from the bot's shared counter (DEC-125), so
fed and sent messages never share an id; `date` is the current time. `from` is a user (`is_bot` false, `first_name`,
`username` when given). The chat is the user's private chat (`id` = `user_id` unless `chat_id=` is given, with the
user's `first_name` / `username`) or, for `group` / `supergroup`, a chat titled `"Group"` / `"Supergroup"` with the
default id `-123456789` / `-1001234567890` (the shapes the synthesized replies of DEC-125 give back for these ids).
A leading `/command` or `/command@name` (`/[A-Za-z0-9_]{1,32}(@[A-Za-z0-9_]{1,32})?`) gets a `bot_command` entity at
offset 0, as Telegram adds; a command later in the text gets none (the `commands=` filter only reads a leading one,
DEC-054). A callback query has an increasing `id` (`"1"`, `"2"`, …), `chat_instance` the chat id as a string, `data`,
and `message`: the `Message` given (e.g. what `bot.send_message` returned; encoded with `msgspec.to_builtins`), else a
message of the bot user `MockBot` in the chat described by `chat_id` / `chat_type` with one inline button carrying
`data` (so `edit_text(callback_query.message, …)` and keyboards read naturally).

**Uncaught errors are raised out of `feed_*`.** `feed_update` sets a context variable holding a list for the duration
of `process_update`; the mock bots override `_report` (sync and async), and when that list is set, no `on_error` is
registered and the error comes from an update (`source` is `None`; background work of DEC-112 is still logged), the
error is appended instead of logged. After `process_update` returns, the first collected error is raised. So the
dispatch completes exactly as in production first — the state session is not saved, the per-key lock is released, the
auto-answer of a matched callback query is still sent (DEC-103) — and only then does the test see the exception. An
`UndecodableUpdate` (`feed_update(b"{")`) is raised the same way, after its `WARNING` (DEC-029). With `on_error` the
error goes there as usual, and an error handler's own exception is logged as usual (DEC-060). `process_update` called
directly on a mock bot behaves as on a real one (contained, logged). Raising from `_report` directly was rejected: it
would skip the auto-answer and could leave the dispatch half-done.

**Albums: `flush_albums()` is the item's "injectable clock".** While a `feed_*` call runs, the mock bots do not start
the album timer (thread or task, DEC-109): nothing a test fed runs in the background. Album parts are held as on a
real bot; a held album is dispatched in the caller's thread / task by the `feed_*` call that brings its tenth part, or
by `bot.flush_albums()`, which takes every album held (`_Albums.drain()`, oldest first) and dispatches each as its
first part's update with `context.album` in `message_id` order (DEC-089), errors collected and raised as by `feed_*`.
On a real bot the album goes to the handler one second after its last part; `flush_albums()` stands for that second
passing. It is the flat form of a test-driven clock: a clock the test moves (`bot.advance(1)`, or a `clock=` option)
would expose DEC-109's timing to every test, need a further `feed_*` or a hand-over to dispatch the due album, and add
a second time source beside the module's `_album_clock`; what a test wants to say is only "the album is complete
now". Throttling (DEC-114) needs nothing: it runs in the dispatch, on its own clock.

**A default-answer fix.** The auto-answer calls `_call("answerCallbackQuery", …, bool)` (DEC-103), not the generated
method with `Literal[True]`, so DEC-125's defaults gave it a `LookupError` and a logged warning; `bool` now also
answers `True`.

**README.** A "Testing" section shows the pattern for both bots: handlers registered by a function that takes the
bot, given a `MockBot` / `AsyncMockBot` in `test_*` functions; `tests/test_readme.py` calls those functions after the
blocks run (async ones in their own loop).

**Rejected.** Returning the built `Update` from `feed_*` (a second way to read results besides `bot.calls`, and
`feed_update(b"{")` would have none); building `Update` structs directly (skips the real decoding); a clock on the mock
bot moved by the test (above: `flush_albums()` says the same in one call); keeping the album timer (handlers would run
in another thread after `feed_*` returned, their errors logged rather than raised).

## DEC-127. Errors that say what to do: 15 more named errors, hand-written messages with the fix, "did you mean" — `active`

→ Every catalogue entry has its hint, so every error text of the catalogue has a named class: DEC-196.

Stage 8 item "Exceptions that say what to do" (ROADMAP "For AI agents"). Extends DEC-020; its hierarchy and lookup are
unchanged.

**The list (38 named errors at 10.5).** Added to `spec/overrides.yaml`, each with a hint naming the fix, for the
answers bots meet most. Every pattern was checked against the server sources (review round 1): tdlib/telegram-bot-api
`Client.cpp` and tdlib/td `td/telegram/*.cpp`. Client.cpp sends a td error as `Bad Request: ` / `Forbidden: ` plus the
text with a lower-case first letter; matching is case-insensitive.

| Class | Code | Pattern | Source text (file:line) |
| --- | --- | --- | --- |
| `PeerIdInvalid` | 400 | `peer_id_invalid` | MTProto code passed through raw as 400 by other methods; on sending, td turns it into 403 (MessageQueryManager.cpp:4952: "Bot can't initiate conversation with a user", `CantInitiateConversation`, for a user chat; else the code as `Forbidden`) |
| `MessageThreadNotFound` | 400 | `message thread not found` | "Bad Request: message thread not found" (Client.cpp:9493; Client.cpp:7959) |
| `NotEnoughRightsToSend` | 400 | `not enough rights to send` | "Not enough rights to send text messages to the chat" (MessageContent.cpp:6918; photos, videos, … at 6799-6965) |
| `NoWriteAccess` | 400 | `have no write access to the chat` | "Have no write access to the chat" (DialogManager.cpp:1424, 1567) |
| `ChatAdminRequired` | 400 | `chat_admin_required` | MTProto code passed through raw |
| `UserIsAdministrator` | 400 | `user is an administrator of the chat` | "user is an administrator of the chat" (Client.cpp:132) |
| `MethodForSupergroupsOnly` | 400 | `method is available only in supergroups` | "Bad Request: method is available only in supergroups" (Client.cpp:16919, 16940, 17312) |
| `ButtonUrlInvalid` | 400 | `button_url_invalid`, `inline keyboard button url` | MTProto code passed through raw; td rejects a malformed URL first: "Inline keyboard button " + the link error, "URL '…' is invalid: Wrong HTTP URL" (InlineKeyboardButton.cpp:254), or "Inline keyboard button URL must be encoded in UTF-8" (:259) |
| `MessageIdInvalid` | 400 | `message_id_invalid` | MTProto code passed through raw |
| `MessageCantBeForwarded` | 400 | `can't be forwarded` | "Messages can't be forwarded" (Client.cpp:7409); "Message has protected content and can't be forwarded" (MessagesManager.cpp:24558) |
| `NoTextToEdit` | 400 | `there is no text in the message to edit` | "There is no text in the message to edit" (MessagesManager.cpp:23444) |
| `CaptionIsTooLong` | 400 | `message caption is too long` | td renames `MEDIA_CAPTION_TOO_LONG` to "Message caption is too long" (MessageQueryManager.cpp:4942; MessageContent.cpp:5827) |
| `FileIsTooBig` | 400 | `file is too big` | "Bad Request: file is too big" (Client.cpp:9922, 17821; getFile over 20 MB) |
| `FailedToGetUrlContent` | 400 | `failed to get http url content` | "Failed to get HTTP URL content" (Client.cpp:117) |
| `CantSendToBots` | 403 | `bot can't send messages to` | "The bot can't send messages to the bot" (MessageQueryManager.cpp:4950, `USER_IS_BOT` as 403) |

**Schema: `also_descriptions`.** One error can be worded two ways (`ButtonUrlInvalid` above), so an entry takes an
optional list of further patterns; each is checked like `description` (lower-case, unique per code), becomes its own
row of `NAMED_ERRORS` (and of the README table), and the class docstring lists them joined by "or".

**Pattern choices.** `message caption is too long` does not contain `message is too long` ("Message is too long",
MessageQueryManager.cpp:4940, stays `MessageIsTooLong`). `bot can't send messages to` keeps the stable core of the
td text. The three raw MTProto codes (`PEER_ID_INVALID`, `MESSAGE_ID_INVALID`, `CHAT_ADMIN_REQUIRED`) are not
written in these sources: they are server error codes that the Bot API server passes on unchanged, so they can only
be checked against a recorded answer; a wrong pattern only means the answer falls back to `BadRequest` with the
generic hint. A recorded answer that disagrees replaces a pattern without a new DEC. Each source text is a test case
of `tests/test_error_hints.py`.

**`NotEnoughRightsToSend` takes the sending case from `NotEnoughRights`.** The longer pattern wins (DEC-020), so
"not enough rights to send text messages to the chat" now raises `NotEnoughRightsToSend`, a `BadRequest` beside
`NotEnoughRights`, not a subclass of it (named errors subclass the class of their code only). Code catching
`NotEnoughRights` for a send no longer catches it; `BadRequest` still does. Accepted before the first generated release:
the fix differs (chat permissions for members vs. an administrator right).

**Hand-written messages.** Every `TypeError` / `ValueError` raised at registration and call time names the argument
and the fix; most already did (async handler on `Bot` and the reverse, `split=True` with MarkdownV2, …). Changed: an
unknown filter of `build_checks` names the closest filter and lists the ones the kind takes (the generated decorators
reject unknown keywords first, Python's own message; `build_checks` guards router registrations); an unknown value of
a string filter (`content="photos"`) names the closest value; `data=` / `prefix=` over 64 bytes and `button(data=…)`
over 64 bytes say to put a short key into the data and keep the payload elsewhere; the `html` helpers and keyboard
rows say what they take.

**"Did you mean" on the bots.** `_BotCore.__getattr__` (called only for a missing attribute) raises `AttributeError`
with the closest public member: the snake_case form of a camelCase name if it is a member (`bot.sendMessage` → "did
you mean bot.send_message?"), else `difflib.get_close_matches` over the public names of `dir(bot)` (`bot.reply` →
`bot.reply_to`). Names starting with `_` get the plain message at once, so `copy`, `pickle` and `hasattr` probes of
dunders cost nothing. It is defined under `if not TYPE_CHECKING:`, so pyright still reports the typo (pinned in
`tests/typecheck/methods.py`); `dir(bot)` is unchanged. The helper `closest()` lives in `tgforge._checks`.

**Rejected.** A subclass of `NotEnoughRights` for the send case (named errors subclass their code's class only,
DEC-020; a two-level named hierarchy is a new rule for one case); patterns for every rights message (one class per
content kind, the same fix each); a `__dir__` listing Bot API names in camelCase (would change `dir(bot)` and invite
the wrong names); relying on Python's own suggestion (3.12+ only, shown in a printed traceback but not in
`str(error)`, which agents and logs read, and by edit distance only).

Amended by DEC-171: Python 3.12+ added its own "Did you mean" to a printed traceback on top of this hint; it is
suppressed (`error.name` / `error.obj` set to `None`), so the hint shows once, in the message.

## DEC-128. Generated examples: keyword arguments, conditionally required parameters, ruff's wrapping — `active`

Stage 8 item "Generated usage examples for every method and shortcut" (DEC-119). Amends DEC-018 / DEC-036 on one
point: the sync and async docstrings now differ in the example's `await`.

**Shape.** Every method and shortcut docstring of `Methods` / `AsyncMethods` holds an `Example::` block before its last
paragraph (the docs link, or the shortcut's "Calls :meth:" line): one call `bot.<name>(...)`, `await bot.<name>(...)`
in `AsyncMethods`. The shortcut's object is passed positionally under its payload name (`bot.edit_text(message,
text="Hello")`); every other argument is passed **by keyword**, required ones too (they are positional-or-keyword,
DEC-051): with literal values, `bot.ban_chat_member(chat_id=123456789, user_id=987654321)` says what each number is,
where `bot.ban_chat_member(123456789, 987654321)` does not. The struct classes an example builds
(`ReplyParameters(...)`, `InputFile(b"example")`) are used without imports, as in the rest of the docstrings.

**Which parameters.** The required ones, plus an optional one the docs make required in the example's case, so the
call has the shape Telegram expects, not only one `MockBot` takes (`send_message` without `chat_id` is legal in the
signature but rejected unless the message is an ephemeral reply). The values are placeholders: a generated call is
not always valid as is (`send_media_group` with a one-item list, ids that exist nowhere); the hand-written examples of
the next item replace the generated one where that matters. The phrasings are a closed list
(`EXAMPLE_CONDITIONS`): "required unless <a case>" → passed (`sendMessage.chat_id`); "Required if <a and b> are not
specified" → passed unless one of them is (`editMessageText.chat_id`, `message_id`, `text`; not `inline_message_id`
or `rich_message`; `sendGift.user_id`, not `chat_id`); "Required if <flag> is True" → passed when the flag is a
passed `Boolean` (`answerShippingQuery.shipping_options`). Any other condition leaves it out ("required if the message
is sent to a direct messages chat", "Required if business_connection_id is specified").

**Value rules: additions to DEC-119's table.** Name rules apply only where the type takes the value (a `chat_id` typed
`String` gets `"example"`); name rows `action` → `"typing"` (`sendChatAction` lists its values in prose only) and
`currency` → `"XTR"` (an ISO 4217 code or `XTR`, so not `"example"`); suffix rules `_url` and `_query_id` follow the exact names. A field of a type that takes
`attach://` (DEC-026, `InputMediaPhoto.media`) is a file and gets the `file_id`-like string. A parameter that takes
only an upload (`uploadStickerFile.sticker`, `setChatPhoto.photo`) gets `InputFile(b"example")`: the contents, so the
example runs without a file on disk. A tag field of a union member is a class variable (DEC-016) and is not passed; a
field renamed in Python is passed under its Python name (`from_user=`). A type no rule covers, or a struct whose
required fields lead back to itself (directly or through an array), raises `GenerationError` naming
`<method>.<parameter>` (`codegen.generator.example_value`).

**Formatting.** The example is formatted as ruff formats code at its column (12: docstring and block indent), i.e.
`docstring-code-line-length = "dynamic"` at line length 120: one line; else the arguments on one indented line; else
one per line with a trailing comma, each item wrapped the same way; a lone item in brackets (a one-element list) is
wrapped itself, without a trailing comma. Values are kept as a small tree (`ExampleCode`) for this. `docstring()` keeps
a line that starts with a space verbatim (never wrapped or stripped; too long is a `GenerationError`); spec text never
starts a line with a space (DEC-009), so nothing else changed. A test runs `ruff format --diff` at width 108 over all
examples.

**Checks.** `tests/test_method_examples.py`: table tests of the value and parameter rules, the generation errors, and
every example of both mixins executed against `MockBot` / `AsyncMockBot` with the method's answer set to the smallest
valid value of its return type (required fields only, first member or option, `[]`; built from the spec) and a
shortcut's object built the same way, asserting that the example made exactly one call, its own method's.
`tests/test_docstring_calls.py` now binds the generated examples to the signatures too. The tests comparing the two
mixins compare the docstrings without the example and the examples modulo `await`.

**Rejected.** Positional required arguments (`bot.send_message("Hello", chat_id=123456789)`, the README's style): fine
with names in variables, opaque with literal values; required parameters only (`bot.send_message(text="Hello")` and
`bot.edit_message_text(text="Hello")` would be examples Telegram rejects); parsing every "required if" clause (most
name a situation, not a parameter); a file path for uploads (`InputFile("photo.jpg")`, fails when run).

## DEC-129. Hand-written examples: sync code in `overrides.yaml`, awaited by the AST, payloads in scope — `active`

Stage 8 item "Hand-written examples for the common methods and shortcuts" (DEC-119). Builds on DEC-128.

**Section.** `examples` in `spec/overrides.yaml` maps a method or shortcut name (snake_case, as on the bot:
`send_message`, `reply_to`) to a YAML literal block of **sync** code. `codegen.overrides` checks what needs no spec: a
snake_case name; the code starts unindented on its first line, has no tabs and no trailing spaces, parses as Python,
holds no `await` and calls `bot.<name>(...)` somewhere (other calls are allowed: send first, then edit).
`codegen.generator.example_overrides` checks the name against the spec's methods and the shortcuts of the same file
(an unknown name fails generation). The block replaces the generated `Example::` in both mixins.

**Async variant.** `written_example` inserts `await ` before every `bot.<name>(...)` call found in the AST (by line and
UTF-8 column, so nested calls and calls inside `if` blocks are covered); other calls (`keyboards.button(...)`,
`html.bold(...)`) stay as written. A line wider than the example's column allows (108, DEC-128), sync or async, fails
generation; ruff-format cleanliness of both variants stays a test (`test_examples_are_ruff_format_clean`), not a
generator rule. Blank lines are allowed inside the block (ruff wants one after an import); the docstring keeps them
empty.

**What an example may assume.** Like the generated examples: the Bot API types and `InputFile` without imports
(as in the rest of the docstrings). In addition, the handler payloads `message`, `callback_query` and `inline_query`,
as if written inside a handler: the common methods are called there, and a literal `callback_query_id` would teach
the wrong thing. `tgforge.utils` modules are imported in the example (`from tgforge.utils import keyboards`), because
an agent copying it would not guess where `keyboards` lives. Arguments by keyword as in DEC-128 (`text=` too, unlike
the README's positional style), full names (DEC-081 / DEC-121), realistic values: `parse_mode="HTML"` with markup,
keyboards from `tgforge.utils.keyboards`, a negative supergroup id (`-1001234567890`) for group actions, uploads by
path (`InputFile("photo.jpg")`) next to reuse by `file_id`, an album of three items (2–10, the generated one-item call
is not valid).

**List.** `send_message`, `send_photo`, `send_document`, `send_media_group`, `edit_message_text`, `delete_message`,
`answer_callback_query`, `get_chat_member`, `set_my_commands`, `ban_chat_member`, `reply_to`, `answer_to`,
`edit_text`, `delete`, `answer_callback`, `answer_inline`, `copy`, `forward` (DEC-119's list; it may grow without a
new DEC, the test `COMMON` set holds the minimum).

**Checks.** `tests/test_method_examples.py` runs every example of both mixins against `MockBot` / `AsyncMockBot` in a
temporary working directory where the files named by `InputFile("…")` exist; a generated example makes exactly its
own call, a hand-written one its own call among any others; the hand-written album sends 2–10 items; the docstring
code equals the section's code (sync) and its awaited form (async). `awaited_alike` (tests) now compares any
statements: every `bot.` call awaited, nothing else, and the rest identical. Schema tests cover each rejection above
and the unknown name. `test_empty_shortcuts_render_no_shortcuts` compares the committed module with a render that has
the methods' hand-written examples.

**Rejected.** Writing both variants by hand (they drift; the `await` is mechanical); a textual `bot.` → `await bot.`
replacement (would hit strings and comments); running ruff inside the generator (the generator stays free of
subprocesses; the test catches a format difference); names without imports for `tgforge.utils` (`keyboards`
unexplained).

→ Amended (stage 11, hand examples batch 1): `codegen.overrides` also rejects reading an attribute or item of a call
(`bot.get_me().username`, `bot.get_updates()[0]`), whose async variant would await the attribute: read it from a variable.

## DEC-130. `python -m tgforge doc`: names from the public modules, Bot API links from the docstrings, plain text — `active`

Stage 8 item "Offline reference `python -m tgforge doc <name>`" (ROADMAP "For AI agents").

**Command.** `src/tgforge/__main__.py`, stdlib `argparse` with a required subcommand (`doc` now, `agents` with the
guide item); `main(argv) -> int` is the entry point, `python -m tgforge` its only door (no console script). Everything
is read from the imported package with `inspect`: nothing generated for it, so no `python -m codegen` step.

**Names.** In lookup order, the first owner of a name wins: the public members of `Bot` / `AsyncBot` (methods,
shortcuts, decorators, properties, also as `bot.x`, `Bot.x`, `AsyncBot.x`), then the `__all__` of `tgforge.types`
(types, the unions of types such as `ChatMember` and `InputMedia` included: objects with a `typing.get_origin`, linked
by the last Bot API link of their docstring, `#chatmember`), `tgforge.enums` and `tgforge.updates` (type aliases),
`tgforge.errors` (classes and the functions `error_for` / `error_class`), the classes and functions of `tgforge`,
`tgforge.context`, `tgforge.router`, `tgforge.state`, `tgforge.webhook`, `tgforge.testing` and `tgforge.updates`, and
`tgforge.utils.html` / `keyboards` / `broadcast` as `html.bold` (each also by its full dotted name,
`tgforge.types.Message`). Module constants are not names. A blank name (`doc ""`) is no name. A name not found as given
is tried in snake_case when it starts lower-case (`sendMessage` → `send_message`). A member of the generated `Methods`
is a "Bot API method" when its docstring's Bot API anchor is its own name without underscores, otherwise a "shortcut";
the first line says so, with `awaited on AsyncBot` for a coroutine on `AsyncBot` and `on Bot only` / `on AsyncBot only`
where it applies. An unknown name prints `difflib`'s up to five close matches of the name and of its snake_case form on
stderr and exits 2; `doc` without a name prints its help (with one example per kind) and `tgforge <version>, Bot API
<version>` and exits 0; no subcommand is argparse's usage error (exit 2).

**Bot API version.** The help prints the generated code's version, `tgforge._generated.BOT_API_VERSION`:
`tgforge.BOT_API_VERSION` is `None` until the first generated release (DEC-002), and the spec version is what the
installed methods follow.

**Output.** `<name> - <kind>`, the signature, the docstring (`inspect.getdoc`, unchanged) and `Docs: <link>`, blocks
separated by a blank line, plain text, no colours. A signature longer than 120 characters goes one parameter per line,
like ruff; `self` is dropped and a bot member is shown as `bot.name(...)`. Annotations are printed as written in the
source (postponed annotations are strings) or, for evaluated ones (msgspec types), without their `tgforge.…`, `typing.`
and `collections.abc.` qualifiers. A class shows `class Name(Bases)` with only bases `doc` itself knows (not
`SyncDispatcher` or `msgspec.Struct`), then its constructor; an error only the class line (users catch errors, they do
not build them); a property `bot.name: type`; an alias `Name = value`, a long union one member per line. The docstring
of an alias is the string literal after its assignment in `tgforge._generated.enums` / `updates`, read with `ast` from
the installed source (none when the source is missing); a union's, after it in `tgforge._generated.types`. Characters
the console cannot encode are written as backslash escapes instead of failing.

**Links.** A method, shortcut, type or generated decorator: the last `https://core.telegram.org/bots/api#…` of its
docstring (a generated docstring ending in it alone loses that line, so the link is printed once, last); an enum
alias: the anchor of the first ``` ``Owner.field`` ``` its docstring names (`ChatType` → `#chat`, `SendPollType` →
`#sendpoll`); everything else (hand-written bot members, errors, utils, other classes): the repository,
`https://github.com/riadovsystems/tgforge`, until the docs site (stage 9) gives each name a page.

**Checks.** `tests/test_cli_doc.py` calls `main(argv)` with captured output for each kind of name, `sendMessage` and
`bot.send_message` giving the `send_message` output, the filter arguments of `on_message` (from `KIND_FILTERS`) in its
signature and docstring, every known name rendering, the suggestions and exit code 2, the help with the versions, and
runs `python -m tgforge doc send_message` once in a subprocess.

**Rejected.** A console script (`tgforge doc`; the ROADMAP and the item say `python -m`, which also picks the
interpreter of the project); reading the spec or a generated reference file (could differ from the installed code,
and the spec is not in the wheel); colours or Markdown (agents read the output); printing `None` for
`tgforge.BOT_API_VERSION`; bare `tgforge.utils` names (`bold`): `html.bold` is how the code calls them and leaves no
collision with bot members; constants (`SECRET_TOKEN_HEADER`, `UPDATE_KIND_TYPES`): a value is not a reference page.

→ A name without a Bot API link now links its entry on the docs site (`SITE_URL`), not the repository: DEC-140.

## DEC-131. `examples/`: plain scripts imported with `MockBot` in place of `Bot`, a `test_<name>` each, strict pyright — `active`

Stage 8 item "`examples/` and their CI: a harness and the first examples" (DEC-115, DEC-116, ROADMAP "For AI agents").

**Scripts.** Each example is one script a user would write and run as `BOT_TOKEN=… python examples/<name>.py`: a module
docstring saying what it shows, `bot = Bot(os.environ["BOT_TOKEN"])` (or `AsyncBot`, with options such as
`storage=`) at the top, typed handlers with parameters named in full (DEC-081, DEC-121), and
`if __name__ == "__main__":` with `bot.run_polling()` (or `run_webhook`) as the last statement. `examples/` has no
`__init__.py` and is not imported by the package or the tests' path; a larger example may be a directory (the next
item's `routers/`). Files an example creates (the SQLite database of `dialog_with_state.py`) are relative to the working
directory. First examples: `echo.py`, `commands_and_keyboard.py` (commands, an inline keyboard, callback queries with
the auto-answer, a safe edit, an answer with a text), `dialog_with_state.py` (`context.state` / `context.data`,
`SqliteStorage`).

**Harness.** `tests/test_examples.py` loads an example by path with `importlib.util.spec_from_file_location` as a fresh
module (a new name per load, so a test can load it twice: the "restarted bot" of `dialog_with_state`), after
`monkeypatch` replaced `tgforge.Bot` / `tgforge.AsyncBot` with `MockBot` / `AsyncMockBot` (their positional token is
ignored, DEC-125), set `BOT_TOKEN` and changed into `tmp_path`. `__name__` is not `"__main__"`, so polling never starts.
The test feeds updates with `feed_*` and checks `bot.calls`; the fixture closes the bots and a module-level `storage`
afterwards. The example code is unchanged for the test: no hook, no `main(bot)` function, nothing a user would not
write.

**Checks.** Every entry of `examples/` (a `*.py` file or a directory) has a `test_<name>` in `tests/test_examples.py`;
every script has a docstring, no `type: ignore` / `pyright:` comment, and the top-level shape above; the DEC-081 name
check runs over the scripts. `[tool.pyright]` `include` and `strict` are `["src", "examples", "tests/typecheck"]`, so
the CI `typecheck` job (`uv run --group dev pyright`) and `tests/test_pyright.py` check `examples/` strict. The sdist
includes `examples/`, since its tests import them. Examples feed no derived file or generated block, so `python -m
codegen` has no step for them.

**Rejected.** A `register(bot)` function per example called by the test with a `MockBot` (the README "Testing"
pattern; a first-time user's script builds `bot` at module level, which is what examples should show); running each
script in a subprocess with a patched `tgforge` (no `bot.calls` to read back without a side channel); a separate CI job
for the examples (they are ordinary tests in the `test` matrix, and pyright already runs in `typecheck`).

## DEC-132. More examples: a directory example runs `main.py`, router modules use `context.bot`, downloads served by the test — `active`

→ `test_media_and_albums` now serves its downloads with `bot.set_file` instead of wrapping `_respond` (DEC-136).

Stage 8 item "More examples" (DEC-131). Six more entries of `examples/`, each driven by a `test_<name>`:
`async_bot.py` (a booking dialog on `AsyncBot`, default `MemoryStorage`), `routers/` (a bot split into modules),
`media_and_albums.py` (albums through `context.album`, `bot.download` with and without `save_to=`, uploads with
`InputFile` from a path and from bytes, `send_media_group`), `webhook.py` (`run_webhook` under `__main__`, a
`telegram_view(headers, body) -> int` around `check_secret_token` and `process_update`), `admin_broadcast.py`
(`admin_only=` with a fallback handler for everyone else, `throttle=` with `@bot.on_throttled`,
`bot.broadcast(..., copy=post)` started with `bot.run_in_background`) and `inline_mode.py` (`answer_inline` with
articles, `next_offset` paging, a results button read back as `message.start_payload`).

**A directory example.** `examples/routers/` is run as `python examples/routers/main.py`: Python puts that directory
on `sys.path`, so the modules beside `main.py` import by plain name (`import catalog`), with no `__init__.py` and no
package install; pyright resolves them the same way. `main.py` is the entry point and has the script shape of DEC-131
(the shape test checks it; the other modules need only a docstring). The harness loads `main.py` with the directory
prepended to `sys.path` and drops the modules imported from it before each load and after the test, so every load
imports them afresh. Router modules do not import `main.py` (an import cycle, and the router would no longer be
reusable): their handlers declare `context: Context[Bot]` and call `context.bot`.

**Downloads in the test.** `MockBot` answers Bot API calls only; a file download (a GET of `/file/bot<token>/…`)
raises `LookupError` (DEC-125). `test_media_and_albums` serves downloads itself by wrapping `tgforge.testing._respond`,
the mock bots' fake transport, so the example's real `download()` path (`get_file`, the streamed GET, the `.part`
file) runs unchanged. A public `MockBot` way to answer downloads (such as `bot.set_file(file_id, data)`) is a public API
addition, left for a later item if bots' tests need it.

**Other choices.** `async_bot.py` ends in `asyncio.run(bot.run_polling())`, the shape DEC-131 checks, rather than an
`async def main()` with `async with bot`. `webhook.py` takes the secret from `WEBHOOK_SECRET`, since a framework view
and `setWebhook` must share one (the built-in server would otherwise pick a random one). The subscribers of
`admin_broadcast.py` are a module-level `set` under a `threading.Lock` (handlers run in worker threads, the broadcast in
a thread of its own), with a comment that a real bot keeps them in its database. Updates `feed_message` cannot build
(a group message replying to another, an inline query, a photo, a document) are fed as dicts through `feed_update`.
`texts(bot)` of the tests now reads only `send_message` calls.

**Rejected.** A `handlers/` package under `routers/` (an `__init__.py`, or a namespace package, for no gain at this
size); importing `bot` from `main.py` in the router modules (circular, and a router could not go into another bot);
adding `set_file` to `MockBot` in this item (public API outside the item).

**Review round 1.** `/announce` of `admin_broadcast.py` answers only in `STAFF_GROUP_ID` (`func=in_staff_group` on both
handlers): `admin_only=` alone lets the administrator of any group, one anybody can create, broadcast to every
subscriber. Numbers typed by users or sent by clients (the guests of `async_bot.py`, the age of `dialog_with_state.py`,
the inline `offset`) are checked with `str.isdecimal()`, not `isdigit()`, which accepts `"²"` that `int()` refuses.
`media_and_albums.py` takes `content=["photo", "video"]`: an album's parts must all pass a handler's filters (DEC-089),
so with `content="photo"` a mixed album reached no handler. The webhook example names the sync frameworks its view fits
(Flask, Django) and sends async ones to `AsyncBot` and `await bot.process_update(...)`. `tests/test_docstring_calls.py`
also checks calls on received objects named in full (the payload of each update kind, `update`, `context`) in the
docstrings and the README: the called name must be an attribute of the type, which caught `message.reply_text(...)` in
the `on_throttled` docstring (decoded types are plain data, ROADMAP "API rules" 11).

## DEC-133. The guide: handlers in `register(bot)`, blocks run in one namespace, `agents` prints UTF-8 bytes — `active`

Stage 8 item "Guide for agents writing bots with tgforge" (DEC-117).

**File.** `src/tgforge/AGENTS.md`, in the wheel (hatchling ships every file of `src/tgforge`), read by `python -m
tgforge agents` with `importlib.resources`. It joins `codegen.docs.DOCUMENTS`, so `python -m codegen` fills its blocks
(all six of `BLOCKS`: `filters`, `filter-kinds`, `errors`, `shortcuts`, `bot-options`, `switches`) and the mention test
of DEC-122 reads it with the README. Sections: the mental model, a complete bot, handlers and filters, state, keyboards
and HTML, errors, shortcuts, bot options, `AsyncBot` and long work, testing, what not to do, where to look things up
(`python -m tgforge doc`, `llms-full.txt` and `examples/` on GitHub until the docs site). The root `AGENTS.md` points
to it now (its "comes in stage 8" line replaced), since the item says it does.

**Pattern.** The guide's bot puts its handlers in `register(bot: Bot)` and builds the real bot under `__main__`, so a
test gives the same function a `MockBot` (the README "Testing" pattern). `examples/` build `bot` at module level
(DEC-131) because their tests import them with `tgforge.Bot` patched; a bot project's own tests cannot do that
cleanly, and the guide is what agents copy into projects, so it shows the testable shape and says routers reach the
bot as `context.bot`.

**Checks.** `tests/test_guide.py` executes every `python` block in order in one namespace with `__name__` set to
`"guide"` (the `__main__` blocks do not run, nothing is patched), calls the guide's own `test_*` functions (an `async
def` one in its own loop) and drives the other sections' handlers with `feed_*`; the DEC-081 / DEC-121 AST name check
over the blocks; every block name of `BLOCKS` used; `main(["agents"])` and one `python -m tgforge agents` subprocess
printing the packaged bytes; `uv build --wheel --offline` into a temporary directory containing `tgforge/AGENTS.md`
with the same bytes (skipped when `uv` is not on `PATH`; hatchling is in uv's cache once the project was synced). The
guide's code was also checked once under pyright strict; it is not a permanent pyright target (no file of its own).

**Output.** `agents` writes the file's UTF-8 bytes to `sys.stdout.buffer` (the text when the stream has none), not
`print` with `backslashreplace` like `doc`: `> AGENTS.md` on a Windows console would otherwise be written in the ANSI
code page with escapes instead of `→` and the curly quotes of the errors table, and with `\r\n` line ends. That
fixes `cmd.exe`, not the shell: Windows PowerShell 5.1 decodes a native command's output in its console code page and
`>` re-encodes it as UTF-16 (5.1) or with a BOM and `\r\n`, so the guide's first paragraph shows `python -m tgforge
agents -o AGENTS.md`, which writes the packaged bytes itself (an existing file replaced; an unwritable path is exit
code 1 with the reason on stderr).

**Review round 1.** The guide gained "Long texts, mass sends, albums, throttling" (`split=True`, `bot.broadcast`,
`rate_limit=True`, `context.album`, `throttle=` with `@bot.on_throttled`, a block run by the tests) and two "What not
to do" bullets (no hand splitting, no hand-written mass-send loop); `notify()` is now one customer's notification
pointing to `broadcast`. The `MessageIsTooLong` hint in `overrides.yaml` now names `split=True` instead of "split it
into several messages". The lock sentence states both bots, as `tgforge.dispatcher` implements it: on `Bot` the lock
is taken at the first read of `context.state` / `context.data` or a `state=` check, on `AsyncBot` when `context` is
handed to a function or a `state=` check runs; either way it is held to the end of the update. The `examples/` link
says why they build `bot` at module level and that a project uses `register(bot)`.

**Rejected.** Module-level `bot` in the guide (its tests would have to patch `tgforge.Bot` before importing the bot
module); executing each block alone (the sections build on the first block's imports and `register`, as in the
README); checking the wheel by listing `src/tgforge` (the item asks for the built wheel); wrong code in `python`
blocks for "what not to do" (it would be executed and name-checked; it is prose with code spans).

## DEC-134. `llms.txt` / `llms-full.txt`: the reference is `doc`'s names and signatures, raw link, header under the title — `active`

Stage 8 item "`llms.txt` and `llms-full.txt`" (DEC-118).

**Step.** `codegen/llms.py`, the third entry of `STEPS` (`python -m codegen.llms`), after the generator and the docs
blocks, in its own process: it reads the regenerated package and the filled README and guide. It writes `llms.txt` and
`llms-full.txt` at the repository root (UTF-8, LF, one final newline, only when the bytes change); a spec method or
type that is not a public name of the package, or an example without a docstring, fails the step.

**Header line.** llmstxt.org requires the `# title` first, so in both files the header line of DEC-118 is the line
right under the title, a blockquote: what the file is, and that "full" means all docs, not the raw spec, with
`python -m tgforge doc <name>` for every parameter's description. In `llms.txt` the one-paragraph summary follows it
(hand-written in `codegen/llms.py`; the counts of methods and types and the Bot API version come from the spec).

**`llms.txt`.** Sections `Docs` (the guide, `llms-full.txt`, the README, `examples/`), `Guide` (a link per `##` of the
guide), `README` (a link per `##`, its `###` indented under it) and `Examples` (a link per example with the first line
of its docstring; a directory example by its `main.py`, DEC-132), only link lists, as llmstxt.org describes. Anchors
are GitHub's (lower case, punctuation dropped, spaces as `-`, a repeated heading numbered `-1`, `-2`), headings inside
code blocks skipped.

**`llms-full.txt`.** The title and header, the guide, the README (both as committed, the `<!-- generated -->` marker
lines dropped, the blocks kept), then `# Reference`: `## Bot API methods` in spec order, `## Shortcuts` in
`overrides.yaml` order, `## Other bot members and decorators`, `## Types` in spec order (then any other public type),
`## Enums and other type aliases`, `## Errors` (every class of `tgforge.errors` and its functions), `## Conveniences`
(the `bot-options` and `switches` tables of DEC-122, then the `tgforge.utils` helpers) and `## Other classes and
functions`. Each name is a `### \`name\`` entry: `doc`'s kind line and the first sentence of the docstring's first
paragraph (reST roles and literals as Markdown code, DEC references dropped, no cut after `e.g.` / `i.e.`, a closing
`::` as `:`), `What to do: <hint>` for an error, and `doc`'s signature in a `python` block (a long one one parameter
per line; a type's constructor is its fields). The names, kinds and signatures are those of `tgforge.__main__`
(`_entries`, `_signature_text`), so the reference and `python -m tgforge doc` always agree; no per-entry docs link (the
header points to `doc`, which prints it).

**Same bytes on every Python.** The signatures of the types are evaluated annotations (msgspec), which Python before
3.14 prints as `Optional[X]` / `Union[X, Y]` and 3.14 as `X | None`, and a dataclass on 3.11 as `ForwardRef('str')`.
`tgforge.__main__._annotation` now formats them itself (unions as `|`, `Literal[...]`, a generic's arguments alike,
a forward reference as its string), so `llms-full.txt` and `doc` print the same on 3.11 and 3.15
(`tests/test_cli_doc.py`; the committed file is checked on both).

**Links.** Pages on GitHub (`blob/main/...`, `tree/main/examples`); `llms-full.txt` itself as the raw file
(`https://raw.githubusercontent.com/riadovsystems/tgforge/main/llms-full.txt`), in `llms.txt` and in the guide, since
an agent fetches it as text and GitHub does not render a ~400 KB file in its page.

**Checks.** `tests/test_llms.py`: the committed files equal the rendering, which is deterministic; `main` writes both
into a copy; the header line under the title in both; `llms.txt` has only link lists, links to the guide, every README
`##` / `###` section, `llms-full.txt` and every example; `llms-full.txt` contains the guide and README and every
heading of both, no marker, every spec method (first, in spec order), every shortcut (next, in order), every spec type
and every named error with its hint; the conveniences tables; the guide's link. `tests/test_regenerate.py` runs
`python -m codegen` twice on a copy (with `examples/`, `llms.txt` stale and `llms-full.txt` missing) and compares
both files too; `tests/test_guide.py` checks the wheel holds no `llms` file.

**Rejected.** Signatures from the spec (they would differ from the installed code: overloads, `split=`, the
`from_user` rename); one-line signatures (unreadable with ~20 parameters, and not what `doc` prints);
the Bot API link per entry (~45 KB for what `doc` prints); the header line before the title (not llmstxt.org);
`examples/` sources in `llms-full.txt` (DEC-118 lists the guide, the README and the reference; the index links them).

→ The GitHub and raw links of both files are replaced by the site's (`SITE_URL`, DEC-137), and the reference's
reST-to-Markdown conversion is shared with the site's reference pages: DEC-139.
→ The sections of `llms.txt` and the `# Reference` of `llms-full.txt` give way to the per-topic files (entries as `##`
headings in them): DEC-177.

## DEC-135. Stage 8 closure: the end-to-end test is written as a user would and checked by pyright strict — `active`

Stage 8 item "Stage closure".

**The test.** `tests/test_agent_style_end_to_end.py` is a bot in the guide's style (DEC-133): the handlers in
`register(bot)` / `register_async(bot)` taking `Bot` / `AsyncBot`, typed parameters with full names (DEC-081), public
imports only (DEC-033). Each test gives the function a `MockBot` / `AsyncMockBot` and goes through `/start` (a reply
with an inline keyboard from `tgforge.utils.keyboards`), a button press (a safe edit, then the auto-answer), a dialog
step (`context.state` / `context.data`, read back with `bot.state(user_id=…)`), and `set_error("send_message",
BotBlocked, once=True)` reaching `on_error` with the named error and its hint, after which sending works again.

**Strict.** The file joins `include` and `strict` of `[tool.pyright]` by name, so the `typecheck` job and
`tests/test_pyright.py` check it like `examples/`: it shows that a bot and its tests written the guide's way are clean
under strict. The rest of `tests/` stays outside strict (DEC-124): fixtures and helpers use `Any` on purpose.

**Rejected.** A `# pyright: strict` comment in the file (the CI `typecheck` job, which runs the config's `include`,
would not see it); moving the test into `tests/typecheck/` (that directory holds snippets that are checked, never run).

## DEC-136. `download()` flood retry and `MockBot.set_file`: the call's retry around the file GET, files by fake path — `active`

Stage 9 item "Download flood retry and `MockBot.set_file`". Maintainer decision (2026-12-08): `bot.download` honours
the same global flood handling as API methods, and the mock bots get a public way to serve files. Replaces the "no
flood retry" of DEC-111 and the test-side serving of DEC-132.

**Flood retry of the download.** `Bot._download_response` / `AsyncBot._download_response` loop around the streamed GET
(the same built `httpx.Request` each time, through `_send`, so the connect retries of DEC-061 apply per send as in
`_call`): a 2xx answer is returned for reading; any other answer has its body read and turned into an error by
`_BotCore._download_error`; a `TooManyRequests` goes to the same `_flood_delay` as a call (method name `download` in
the warning), so `flood_retries` (`0` = off), `max_retry_after` (a larger `retry_after` raised at once), a 429 without
`retry_after` raised at once and the broadcast scope of DEC-113 (no retry inside this bot's `broadcast()`) all hold as
for API calls. The pause goes through the patched `_sleep` / `_async_sleep`. A 429 comes before any body, so nothing
was written yet: the retry restarts the download from scratch, and a `save_to=` path still gets its `.part` file only
once a 2xx answer arrived (removed on failure as before). The `getFile` step is a `_call` and was already retried; it
is not repeated when the file GET is.

**Where `retry_after` comes from.** The JSON envelope's `parameters.retry_after` first; when it is missing (or the body
is not an envelope), a `Retry-After` header of whole seconds (digits only; an HTTP date or anything else is ignored:
Telegram counts in seconds). With such a header, a 429 whose body is not an envelope is a `TooManyRequests` (description
`"Too Many Requests: retry after N"`, `retry_after` N) rather than `BadResponse`, so it can be retried and, when the
retries give up, the caller catches the same class as for a call. Without either, today's errors stay: an envelope's
`TooManyRequests` without `retry_after`, or `BadResponse`.

**`MockBot.set_file(file_id, data)`**, the same plain method on `AsyncMockBot` (like `set_answer`, DEC-125), in
`_MockCore`. `file_id` is a non-empty `str` and `data` `bytes` (`TypeError` otherwise; a `str` must be encoded by the
test, which knows the encoding). Each new file id gets the fake `file_path` `mock_files/file_<n>` (n counts the file
ids set on this bot); setting it again replaces the bytes and keeps the path. `get_file` of a set file id answers
`{"file_id", "file_unique_id": "file_<n>", "file_size": len(data), "file_path"}` as the default answer of DEC-125: an
answer set with `set_answer` / `set_error` for `get_file` comes first, and a file id nobody set still raises the
`LookupError` naming `set_answer`. The fake transport now also serves a GET whose path contains
`/file/bot<fake token>/` followed by a set `file_path` (any `base_url`), with the bytes as a 200 answer; any other
request without a prepared answer keeps the `LookupError`, whose message now names `set_file`. So `download()` runs its
real path (`get_file`, the streamed GET, chunks, the `.part` file) for a file id, its `File` or a received object.
The `get_file` call is recorded in `calls`; the file GET is not (not a Bot API call, as before).

**Rejected.** Retrying the download inside `_call` (a GET without an envelope, streamed, and not a Bot API method);
also honouring an HTTP-date `Retry-After` (Telegram never sends one; one more parse path); a separate
`download_retries` option (the maintainer asked for the global flood handling); `set_file` returning the `File` (a
second way to get what `get_file` answers, and `set_answer` returns `None`); accepting `str` data (an encoding guess);
keying the served files by a path derived from the file id (file ids may hold characters that change under URL
quoting; a counter is predictable).

## DEC-137. Docs site: Zensical in its own `docs` group, one version, at `https://tgforge.riadov.app` — `active`

Maintainer decision (2026-12-08, stage 9 split, questions 1, 3 and 4). Replaces ROADMAP's "MkDocs Material": Material
for MkDocs entered maintenance mode on 2025-11-05 with fixes promised until 2026-11-05; its authors' successor is
Zensical, which reads `mkdocs.yml` and looks the same.

**Engine.** Zensical, pinned to an exact version (like pyright, DEC-116: a new release never turns CI red by itself),
in a `docs` dependency group of its own, so `dev` (tests, lint, typecheck) does not install it; only the `docs` job of
`ci.yml` (build only) and the deploy script (DEC-138) do. The configuration is a plain `mkdocs.yml` and the pages are
plain Markdown (DEC-139), so changing the engine is a dependency and a few theme keys, not a rewrite.

**Address.** `https://tgforge.riadov.app`, served by the maintainer's VPS as plain static files. It lives in one
`SITE_URL` constant (equal to `site_url` of `mkdocs.yml`, a test keeps them equal): moving the site is that constant,
`site_url` and `python -m codegen`.

**One version.** The site describes the release it was built from; each deploy replaces it. An older installed version
has `python -m tgforge doc` and `python -m tgforge agents`, which always match it (DEC-117, DEC-130).

**Rejected.** MkDocs Material (no more fixes); MkDocs Material with `mkdocstrings` (a second renderer of the reference
that would disagree with `doc` and `llms-full.txt`, DEC-134; our docstrings are not Google or NumPy style); GitHub
Pages and Read the Docs (the maintainer serves it himself); versioned docs with `mike` (a version switcher to maintain
for versions few people stay on).

Amended by DEC-193: the `dev` group includes the `docs` group, so the tests install Zensical too; it is still pinned
once, in `docs`, and the build and the deploy script use `docs` alone.

## DEC-138. Docs deploy: by hand on the VPS with `scripts/deploy_site.py`; nothing in GitHub — `active`

Maintainer decision (2026-12-08, stage 9 split, question 2).

**Flow.** The maintainer pushes, then runs `python3 scripts/deploy_site.py [--ref REF] [--root DIR] [--rollback]` by
hand in the repository checkout on the VPS. No workflow deploys, no Pages permissions, no secrets or SSH keys in
GitHub; agents never run the script on the VPS.

**Script.** Stdlib Python (testable offline on any OS with git, unlike a shell script). It refuses a dirty checkout;
`git fetch --tags origin`; checks out (detached) `--ref` or by default the newest `v*` tag in version order (no tag
and no `--ref` is an error). A ref without `mkdocs.yml` is refused naming `--ref main`: the only tag today, `v0.0.1`,
is older than the site, so the first deploy is `--ref main` (or a commit) until a release tag contains it. The build
is DEC-139's strict command under `uv run --group docs` into `build/site/`, then copied into
`<root>/releases/<commit>.tmp-<pid>/` and renamed to `<root>/releases/<commit>/` only when complete; an existing
`releases/<commit>/` is reused without building. A failure deploys nothing and removes only its own `.tmp-<pid>`
directory. A ref whose commit is already `current` is reported and left alone (idempotent). No network beyond `git
fetch` and `uv`. The one-time VPS setup (checkout, `uv`, root directory, static server, tunnel to `<root>/current`),
the first deploy and rollback are in `docs/dev/DEPLOY.md`.

**Pointer.** `<root>/current`, which the static server and the Cloudflare tunnel serve, is a symlink replaced
atomically (a new symlink renamed over it with `os.replace`), so a visitor never sees a half-copied site. The switch
is one small function, so the tests run on every OS with a fake pointer; only the real-symlink test is skipped, and
only when an `os.symlink` probe in a temporary directory fails (Windows without the privilege), not by platform name.

**Retention and rollback.** Only two releases are kept: the one `current` points to and the one before it; the release
`current` points to is never deleted. After a deploy the older ones are removed. `--rollback` swaps `current` and the
previous release, so a second `--rollback` swaps back (a toggle, never a deletion); with no previous release it is an
error and nothing changes.

**Rejected.** A GitHub workflow deploying over SSH (a key with write access to the server stored in GitHub); deploy on
every push or tag (the maintainer deploys by hand); building into the served directory in place (visitors would see a
half-built site, and a failed build would break it); two directory renames instead of a symlink (not atomic).

**Implementation** (deploy script item). `deploy()` and `rollback()` take the build command and the pointer functions
(`switch_pointer`, `read_pointer`) as keyword arguments, so the tests pass a fake build command (a real subprocess,
so the exit-code check is the real one) and a fake pointer; `main()` uses the real ones. Choices the item left open:
- The default root is `/srv/tgforge-site`; the symlink target is relative (`releases/<commit>`), so the root can move.
- "Newest `v*` tag" compares the tags of the form `vN(.N)*` as integer tuples (DEC-002 versions), not by string
  (`v0.10.0` after `v0.9.0`); other `v*` names are ignored. No dependency on git's `versionsort` configuration.
- A `--ref` naming a branch is resolved as `refs/remotes/origin/<ref>` first, then as given: after `git fetch` the
  local branch of the checkout is stale (the checkout is always detached), so `--ref main` deploys what was pushed.
- The `mkdocs.yml` check is `git cat-file -e <commit>:mkdocs.yml` before any checkout, and the "already current"
  check comes before the checkout too, so a refusal or a no-op leaves the checkout where it was.
- `build/site/` is removed before the build, and a build exiting 0 without `build/site/index.html` is a failure too.
- The previous release is the only other complete directory in `releases/` (names without `.tmp-`); retention keeps
  at most two, so `--rollback` needs no state file. More than one other release (left by hand) is an error.
- Retention removes only complete releases, never a `.tmp-<pid>` directory, which may belong to another run. A
  release is a directory whose name is a full SHA-1 commit id (`[0-9a-f]{40}`); anything else in `releases/` (a
  `.tmp-` copy, a directory put there by hand) is ignored by retention and by `--rollback`'s "other release" count.
  A SHA-256 repository would need the pattern widened.
- The refusals (no tag, a ref without `mkdocs.yml`) say `--ref <a pushed branch or commit that has mkdocs.yml>`, not
  `--ref main`: while `main` is unpushed that advice would be circular. The first deploy from an unpushed `main` goes
  through a pushed temporary branch (`site-preview`, `docs/dev/DEPLOY.md`), checked out on the VPS before the run,
  since the checkout's own copy of the script is the one that runs.
- `DEPLOY.md`'s Caddy site address is `http://:8080` with `bind 127.0.0.1`, not `http://127.0.0.1:8080`: a host in
  the address adds a Host matcher, and cloudflared forwards `Host: tgforge.riadov.app`. The site joins the
  maintainer's existing tunnel (an ingress rule before its catch-all, a DNS route, a restart), not a new one.
- The real-symlink test's probe creates two directory symlinks and renames one over the other with `os.replace`, the
  operations `switch_pointer` makes: Windows refuses `os.replace` over a directory symlink (`WinError 5`) even when
  `os.symlink` is allowed, so a probe of `os.symlink` alone would not decide whether the test can run there.
- `scripts/` is under pyright strict (`[tool.pyright]`, `tests/test_pyright.py`).

## DEC-139. Docs site sources: every page generated by `python -m codegen` into `docs/site/`, the reference ours — `active`

Stage 9 split (orchestrator), from DEC-118, DEC-120, DEC-130 and DEC-134.

**One command.** `codegen/site.py` is the fourth step of `python -m codegen` (DEC-120, DEC-122), after `codegen.llms`,
in its own process. It writes every file under `docs/site/` (the engine's `docs_dir`), committed, covered by the CI
freshness check, and removes any file there it did not write. The only hand-written site file is `mkdocs.yml` at the
root (theme, `nav`, `site_url`); a test keeps `nav` and the pages in step. `docs/dev/` is never published. The build
goes to `build/site/` (ignored by git). The skeleton item fixes the exact strict build command, used by the `docs` job
and the deploy script alike, after checking what the pinned Zensical's strict mode fails on (a broken link, an unknown
anchor, a page outside `nav`) and where it writes its output, and records both here; whatever strict mode does not
catch, the offline link checker is the guard.

**Sources.** The index from the README's title, tagline and "Why"; one page per `##` of the README; the guide
(`src/tgforge/AGENTS.md`) as one page; one page per section of the reference; the examples (index and a page each,
the source byte for byte); `llms.txt` and `llms-full.txt` copied to the site root (DEC-118: the site publishes the same
files). The README and the guide stay the sources: GitHub and PyPI show the README, the wheel ships the guide.
README-internal anchors are rewritten to the page that now holds the heading.

**The reference is ours, not `mkdocstrings`.** The reference pages come from the entries of `tgforge.__main__` like
`llms-full.txt` (DEC-134), so the site, `llms-full.txt` and `python -m tgforge doc` always show the same names, kinds
and signatures. The docstring is converted to Markdown by one function shared with `codegen/llms.py`, extracted from its
`_role` and `_one_line` (which convert only the first sentence) and extended to whole docstrings (`Parameters:` lists,
`Example::` blocks, links between entries); `llms-full.txt` keeps its first-sentence output. Each entry heading carries
an explicit anchor, the name (`### \`send_message\` { #send_message }`, attr_list), so links never depend on the
engine's slug rule. Hand-written names get their site anchor as their docs link (DEC-130 said "until the docs site");
Bot API names keep the `core.telegram.org` link.

**Checks.** An own offline link checker in `tests/test_site.py` (relative links name a page, anchors a heading or an
explicit anchor of it), because the test jobs do not install the engine; the `docs` job of `ci.yml` runs the strict
build, which fails on a broken link or an unknown anchor (see "Build" below: not on a page outside `nav`), and then
`uv run --group dev --group docs pytest -q tests/test_site.py` with `TGFORGE_REQUIRE_ZENSICAL=1`, under which the
engine tests fail instead of skipping, so the engine's findings and anchor rule are checked in CI, not only locally.

**Build** (skeleton item, checked against the pinned Zensical 0.1.6). The command, for the `docs` job and the deploy
script alike, run in the repository root: `uv run --group docs zensical build --strict` (it finds `mkdocs.yml` in the
current directory). It writes the site into `site_dir`, `build/site/` (resolved against the directory of
`mkdocs.yml`, refused outside it), emptying it first, and keeps a cache in `.cache/` at the root (which ignores itself
with its own `.gitignore`). `--strict` turns warnings into exit code 1 (a `RuntimeError` traceback after the list of
issues). It fails on: a link to a missing `.md` page; an unknown `#anchor` on the same page or another page (explicit
`{ #name }` anchors of `attr_list` count); an unknown key in `mkdocs.yml`. It does not fail on: a page outside `nav`;
a `nav` entry naming a missing page; a link to a missing non-Markdown file (`missing.txt`). So the `nav` test of
`tests/test_site.py` checks both directions of `nav`, and the link checker must cover non-page links too. A failed
strict build still leaves a (partial) `build/site/`: only the exit code says it failed, and the deploy script must
check it. `tests/test_site.py` pins these findings with the real engine where the `docs` group is installed (always
in the `docs` job, see "Checks"; skipped in the test jobs), so a Zensical upgrade that changes them fails CI.
Amended by DEC-193: the test jobs install the `docs` group with `dev` and run them too.

→ One build command for every language: DEC-142.

**Site settings.** English (DEC-004); the engine's default theme with a light / dark toggle and its built-in search;
no external fonts, analytics or other third-party requests (a static site that tracks nobody). With Zensical 0.1.6
that means `theme.font: false` (the default theme loads Inter and JetBrains Mono from Google Fonts) and no `repo_url`:
the theme's repository widget fetches stars, forks and the latest release from `api.github.com` in the visitor's
browser, so the repository is a plain link in the footer (`extra.social`) instead. `extra.generator: false` drops the
"Made with Zensical" line. The theme's script loads polyfills, Mermaid, a lightbox or Pyodide from CDNs only when a page
uses those features; our pages do not, and a test of the built index finds no third-party `src` / `href` on `link`,
`script`, `img` or `iframe`.

**Pages from the README and the guide** (pages item). The README is split at its `##` headings outside code blocks. The
index is the top (title, tagline, the note under it), "Why" and "License" (its last section: the theme's footer is
`mkdocs.yml`'s `copyright`, which would be a hand-written copy of the README line). Every other section is a page named
after its heading's id (`## Calling the API` → `calling-the-api.md`), with every heading one level up, so the section
heading is the page's `#` title; the heading ids do not change with the level. A section whose page name is taken
(`index.md`, `guide.md`, a repeated title) is an error, as is a README link to an anchor no heading has. The guide is
`guide.md` as it is. The `<!-- generated -->` marker lines are dropped (`without_markers`, as in `llms-full.txt`). A
README link `#x` points to the first page, in README order, with a heading of id `x`: the bare page when it is that
page's title (`testing.md`), `page.md#x` otherwise (`conveniences.md#long-texts`), `#x` on the same page. A GitHub link
to a repository file the site holds becomes the site file (`FILE_PAGES` of `codegen/site.py`: the guide, and since the
llms item `llms.txt` and `llms-full.txt`), so no link points to a page of the site that does not exist yet. The nav lists the README pages in order, the guide after "For AI agents".

**Anchor rule.** `codegen.site.anchors` is the engine's: Python-Markdown's `toc` with its default `slugify` (Zensical
0.1.6 enables `toc` with `permalink` and `attr_list` by default). Headings are found as Python-Markdown finds them:
outside fenced code and after any blockquote `>` prefix, a line starting with `#` to `######` (trailing `#` dropped) or
a setext heading (a non-blank line over a line of `=` or `-`); an indented line is code. Ids given explicitly by
`attr_list` (`{ #name }` at the end of a heading) are reserved first, as `toc` collects every existing id before
slugging. Every other heading's id is its rendered text (code spans' content as written; elsewhere links as their
text, inline HTML tags dropped, `_emphasis_` and backslash escapes resolved, entities decoded), NFKD, ASCII only,
every character but word characters, spaces and `-` dropped, lower case, runs of spaces and `-` one `-`
(`` `send_message` — the call `` → `send_message-the-call`), made unique by `toc.unique`: an id that is taken or empty
gets the next free `_n`, counting on from an `_n` it already ends in (`foo_1` again → `foo_2`, a heading of no ASCII
letters → `_1`), so an explicit `{ #state }` later on the page pushes an earlier `## State` to `state_1`. This is not
GitHub's rule
(`codegen.llms.slug`, which keeps every `-` and numbers repeats `-1`); the README's own anchors are the same under
both for its headings. `tests/test_site.py` builds the site with the real engine (where the `docs` group is installed)
and requires the built heading ids of every page and of a page of tricky headings to equal `anchors`, so a Zensical
upgrade that changes the rule fails a test. The link checker (`link_problems` in `tests/test_site.py`): every link
without a scheme on a Markdown page names an existing file of the site relative to its page (any file, so
`missing.txt` fails too), and its `#anchor` one of `anchors` of the target Markdown page. It reads the links with
`codegen.site.map_links`, the function the step rewrites them with, so both see the same links: inline links (with a
title, `<url>`, images), reference definitions (`[r]: url`), and angle-bracket links (`<https://…>`, or a path with an
extension, `<c.txt>`), never inside fenced code or code spans.

**Reference pages** (reference item). One page per section of the `# Reference` of `llms-full.txt`, in a directory
of their own, `reference/<slug of the title>.md` (`reference/bot-api-methods.md` …
`reference/other-classes-and-functions.md`, listed under "Reference" in `nav`), so no name can collide with a README
page. Both files take their sections and
entries from one function, `codegen.llms.reference_sections(root)` (the `Section`s: title, intro, entries of
`tgforge.__main__._entries`), so the site, `llms-full.txt` and `doc` show the same names in the same order. An entry:
`### \`name\` { #name }`, the kind line (`Bot API method sendMessage; awaited on AsyncBot.`), `doc`'s signature in a
`python` block, the docstring as `doc` prints it (`tgforge.__main__._docstring`: a final line that is the docs link
dropped) converted to Markdown, `What to do: <hint>` for an error, `[Bot API docs](…)` when `doc`'s link is a
`core.telegram.org` one (the hand-written names get their site link with the next item).

The conversion is `codegen.rest.markdown(doc, link=..., first_sentence=...)`, one function; `llms-full.txt` calls it
with `first_sentence=True` (no linker), the site without. Blocks: paragraphs (lines joined), `- ` lists (an item's
indented lines joined; a list right under its label line, `Parameters:`, gets the blank line Python-Markdown needs; a
`- name: text` item shows `name` as code), a paragraph ending in `::` as `:` (`text ::` and a bare `::` drop it, as in
reST) followed by its indented literal block as a fenced block, `python` for `Example::` and for any block that
parses, else `text` (today every block parses). Inline: double-backquoted literals and single-backquoted text as code
spans, roles as code spans (with `~` the last dotted part), bare URLs as `<url>`, DEC references dropped (`(DEC-n)`,
`, DEC-n)` and now `, DEC-n;`), and plain text escaped so it renders as written: `\`, `*`, `[`, `]`, `{`, `}` and a
non-intraword `_` backslash-escaped, `<` as `&lt;`, `&` before an entity name as `&amp;`, a block starting with `#`,
`>`, `+` or `1.` escaped. `llms-full.txt` is read raw by LLMs, so it calls
`markdown` with `escape=False` and keeps plain text as written (`<p>`). An underscore counts as intraword only between
letters or digits, so a bare dunder (`__init__`) is escaped whole and never renders as emphasis.

Links between entries (`codegen.site._linker`): a role links to the entry of any name `doc` knows for it
(`send_message`, `Bot.send_message`, `tgforge.types.Message`), a `tgforge.` path also by its last part
(`tgforge.bot.Bot`), and inside a `tgforge.utils` helper by its module (`join` in `html.Html` → `html.join`). A
literal links only when it is exactly such a name and reads as one: capitalised, dotted or with an underscore
(``` ``Message`` ```, ``` ``bot.send_message`` ```, ``` ``get_file`` ```); single lower-case words (``` ``data`` ```,
``` ``close`` ```, ``` ``delete`` ```) are as often plain words and stay code. In the docstring of a class other than
`Bot` / `AsyncBot`, an undotted lower-case name is that class's own member (`:meth:\`close\`` of `SqliteStorage`,
`:attr:\`state\`` of `Context`), never the bot member of that name. No entry links to itself; a name that is not an
entry (`:attr:\`Message.text\``, `:meth:\`set_answer\`` of `MockBot`) stays code. A link is `#name` on the same page,
`page.md#name` otherwise; the link checker covers them all.

Size (Zensical 0.1.6): the methods page is ~290 KB of Markdown and ~0.9 MB of HTML, the types page ~220 KB and ~1.2 MB
(~100 KB each gzipped: the highlighted signatures), `search.json` ~0.95 MB; the strict build of the whole site takes
about 4 s. One page per name was rejected above; splitting the two large sections further would break "one page per
section" for no measured need.

`docs/site/` is excluded from ruff (`extend-exclude` in `pyproject.toml`): ruff 0.17 formats the `python` blocks of
Markdown files and would reflow the docstring examples (wrapped for a docstring's indentation), so the pages would no
longer equal what `python -m codegen` writes nor the docstrings (`tests/test_site.py` requires every `Example::` byte
for byte). Derived files are formatted by their generator, not by ruff.

**Examples pages** (examples item). The step and `llms.txt` read the examples through one function,
`codegen.llms.examples(root)` (`Example`: name, GitHub link, files, docstring): every `*.py` of `examples/` and every
directory with a `main.py`, in file name order, a directory's files `main.py` first and then by name, so the site
index and the `Examples` list of `llms.txt` show the same examples with the same first docstring line. Pages, in
`examples/` of the site: `examples/index.md` (a sentence linking `examples/` on GitHub, then `- [\`echo.py\`](echo.md):
<first line>`), and `examples/<name without .py>.md` per example (`routers/` → `examples/routers.md`): the title
`` # `echo.py` `` (`` `routers/` `` for a directory), the entry point's docstring as prose, then for a script
`` [`examples/echo.py`](…blob…) on GitHub: `` and the source; for a directory a line linking its tree, then a
`` ## `main.py` `` section per file with its link and source. The source is the file's text exactly, in a ```` ```python ````
block (no ruff, no dedent); a source with a line Python-Markdown would read as a fence (`` ``` `` or `~~~` at a line
start, which would end the block early), with a tab (the engine expands tabs to spaces, so the page would not show it
byte for byte) or without a final newline is an error of the step, as is an example whose page is taken (`index.py`,
or `echo.py` beside a directory `echo/`), rather than a page that silently differs. The docstrings of the examples
are Markdown, not reST (an indented block after a plain `:` paragraph is a command line or a Flask snippet), so
`markdown` would join their code into a paragraph and escape their Markdown; they go through `codegen.rest.prose`,
which leaves them as written: an indented block is a fenced block (`python` when it parses, else `text`, the rule of
`::` blocks); in every other paragraph the lines are joined, each list item (`- `, `* `, `+ `, `1. `) kept on a line
of its own, links, emphasis and code spans untouched, nothing escaped, and a bare URL outside them becomes `<url>`.
The index shows each first line the same way. `mkdocs.yml` lists them under "Examples" after "Guide for
agents", the index first, each by its shown name; a new example's page fails the `nav` check until it is listed. Links
to the source files stay on GitHub (later items move only the docs links to the site) and point to `main`: the pages
are generated, committed and checked for freshness, so the ref a deploy builds from cannot be written into them at
generation time. Under the engine a page
`examples/index.md` is served as `examples/index.html` (not `examples/index/index.html`), which the engine anchor test
now knows.

**`llms.txt` and `llms-full.txt` on the site** (llms item). The step copies both from the repository root into
`docs/site/` as they are (`LLMS_FILES`, `codegen.site.llms_files`: read as UTF-8 and written back, so byte for byte;
a missing root file is an error of the step, which runs after `codegen.llms`); the root files stay the sources. The
pinned Zensical copies a non-Markdown file of `docs_dir` unchanged to the same path of `site_dir` (no page, no
sitemap entry), so they are served at `https://tgforge.riadov.app/llms.txt` and `/llms-full.txt`. The README's and the
guide's GitHub links to them (`blob/main/llms.txt`, `raw.githubusercontent.com/.../llms-full.txt`) become the
relative site links through `FILE_PAGES`, which the strict build and the link checker resolve. Checked by tests (the
copies equal the root files; with the engine, the built `build/site/llms.txt` and `llms-full.txt` equal them byte for
byte) and by a `cmp` step of the `docs` job after the strict build. The links of `llms.txt` itself and of `doc` move
to `SITE_URL` with the next item.

**Rejected.** Hand-written site pages (a second copy of the README and the guide that drifts); `mkdocstrings`
(DEC-137); generating the pages only at build time, uncommitted (a site change would be invisible in review, and the
stage 10 update PR would not show it; DEC-120 commits every derived file); a page per name (~800 files for what an
anchor gives).

→ The README's reference sections become hand-written pages of `docs/pages/`, the README a front page: DEC-163.

## DEC-140. Links move to the site: one `SITE_URL`, hand-written names link their reference entry, `llms.txt` the pages — `active`

Stage 9 item "Links move to the site", from DEC-130, DEC-134, DEC-137 and DEC-139.

**One constant.** `tgforge.__main__.SITE_URL = "https://tgforge.riadov.app"` (in the package, since `doc` prints it;
`codegen.llms` imports it, `codegen.site` through it), equal to `site_url` of `mkdocs.yml` without its final `/`
(`tests/test_site.py`). One function turns a file of `docs/site/` into its URL, `tgforge.__main__._site_link(path,
anchor="")`, as the engine serves it with its default directory URLs: `reference/types.md` → `/reference/types/`,
`examples/index.md` → `/examples/`, `index.md` → `/`, any other file at its path (`/llms.txt`).

**`doc`.** A name without a Bot API link (hand-written bot members and decorators, errors, the `tgforge.utils`
helpers, the other classes and functions, a type outside the spec) links its entry on the site,
`SITE_URL/reference/<section>/#<name>` (`html.bold` → `…/reference/conveniences/#html.bold`). The package has no spec
or `overrides.yaml`, so `tgforge.__main__._reference_page(entry)` sorts an entry into its section by its kind, the
rule `codegen.llms.reference_sections` follows (bot members, then any class of the generated types module, which
puts `InputFile`, a spec type exported only at the top level, among the types); the site step fails when an entry's
link is not the page and anchor it writes the entry on, so the two can never drift silently. Bot API names keep
their `core.telegram.org` link.

**`llms.txt`.** Every link is a site URL: the guide page, `llms-full.txt` at the site root (`FULL_URL`, also in the
README and the guide), the index for the README, the examples index; the `Guide` and `README` lists link each `##` /
`###` heading where the site shows it (`codegen.site.readme_headings` / `guide_headings`: a README section's heading
is its page, `…/testing/`; any other heading its page and the engine's anchor, `…/conveniences/#long-texts`,
`…/#why` for the sections the index keeps); the `Examples` list links each example's page. GitHub's anchor rule
(`codegen.llms.slug`) is no longer used and is removed.

**README and guide.** Their "where to look things up" links (`llms.txt`, `llms-full.txt`, the guide in "For AI
agents") are `SITE_URL` links, so GitHub and PyPI readers reach the site. On the site the step rewrites every
`SITE_URL` link of a README or guide page to the relative link of the file it names (`codegen.site._relative`), so
the strict build and the offline link checker check it; a `SITE_URL` link to no file of the site is an error of the
step. Links to source files stay on GitHub: `examples/` and its files, `docs/dev/`, `LICENSE`.

**Checks.** `tests/test_cli_doc.py`: every link is a Bot API link or `SITE_URL/reference/…/#<name>`, examples per
kind. `tests/test_site.py`: every `doc` link and every `llms.txt` link names a generated page (or file) of
`docs/site/` and an anchor of it (`site_link_problems`, offline: the site is not deployed yet, so nothing is
fetched), the relative rewrite, the drift guard, `SITE_URL` equal to `site_url`, no absolute site link left on a
page. `tests/test_llms.py`: the index links only site URLs, one per guide / README heading and example, in order.

**Rejected.** A copy of `SITE_URL` in `codegen` (two addresses to move); `doc` importing `codegen` for the sections
(not in the wheel); a page per name (DEC-139); keeping absolute `SITE_URL` links on the site pages (neither the strict
build nor the link checker would check them).

## DEC-141. Stage 9 closure: the sdist excludes `/docs`, the command restores the site end to end, deploys stay the maintainer's — `active`

Stage 9 item "Stage closure".

**README and package docstring.** A `**Documentation:**` line with the `SITE_URL` link right under the tagline, before
the note, so GitHub and PyPI readers find the site first; the note lists the docs site among what works and only the
daily auto-update as missing. The line belongs to the README's top, so the site's index shows it too, as a link to
itself (`index.md`, by DEC-140's relative rewrite): harmless, and cheaper than a special case in `codegen/site.py`. The
`tgforge` docstring points to the site instead of "`llms.txt` / `llms-full.txt` in the repository".

**The sdist.** The item asked for the sdist `include` unchanged and no site in the sdist. Building it showed that the
two did not hold together: hatch's include patterns are gitignore-style, so `"examples"` matched
`docs/site/examples/` as well, and the sdist carried the ten examples pages. The `include` stays as it was and
`exclude = ["/docs"]` (anchored, the whole `docs/` tree: `docs/dev/` was never in it either) takes them out; anchoring
every include pattern (`"/examples"`) would have fixed it too, but would change the list the item fixed.
`tests/test_site.py` builds both packages offline (`uv build --offline`, as the guide's wheel test) and requires no
`docs/`, `scripts/`, `build/`, `mkdocs.yml` or `llms*.txt` in either.

**End to end.** `tests/test_site.py` copies what `python -m codegen` reads and writes, with the committed
`docs/site/`, makes a reference page stale and deletes an examples page, runs the command, and requires the site equal
to the committed one, the offline link checker green over every page and `nav` matching the pages. (The command's
own reproducibility test in `tests/test_regenerate.py` starts without `docs/site/`; this one starts from a damaged
copy of it.)

**Rules for agents.** The root `AGENTS.md`: `docs/site/` is derived (written by `codegen/site.py`, never by hand),
`mkdocs.yml` is hand-written and its `nav` lists every page, the strict build checks a site change, and the deploy is
the maintainer's alone (`scripts/deploy_site.py`, `docs/dev/DEPLOY.md`): agents change and test the script offline,
never run it against the VPS.

**Publishing (not done by an agent).** At closure the stage's commits are merged into the local `main`, not pushed:
the maintainer pushes after the first deploy works. That deploy goes from a temporary pushed branch, `site-preview`
(`git push origin HEAD:site-preview` from his machine), after the one-time VPS setup of `docs/dev/DEPLOY.md`
(checkout, `uv`, root directory, Caddy on `127.0.0.1:8080`, an ingress rule and DNS route on the existing tunnel); on
the VPS the checkout is moved to `origin/site-preview` first and `python3 scripts/deploy_site.py --ref site-preview`
deploys it, since the only tag, `v0.0.1`, has no `mkdocs.yml`. Then `main` is pushed, `site-preview` deleted, and later
deploys use `--ref main` until a release tag contains the site.

→ Done on 2026-12-09 by Claude at the maintainer's request. The real VPS has no Caddy, no host Python 3.11 and no uv:
the stack's `nginx` container serves the root `/opt/stack/sites/tgforge.riadov.app` through a vhost in the stack
repository, the tunnel already routes `*.riadov.app` (no ingress or DNS change), and the script runs in the
`ghcr.io/astral-sh/uv` image. `docs/dev/DEPLOY.md` now describes that setup.

## DEC-142. The site in Ukrainian and Russian, a Ukrainian flag by the logo; translations an exception to DEC-004 — `active`

Maintainer decisions (2026-12-09), fixed; the engine question below was settled with evidence by the first item of
the split (stage 9, "Multilingual build skeleton …"), which made this entry `active`.

**Languages.** English at `/`, Ukrainian at `/uk/`, Russian at `/ru/`, with a language switcher on every page. Only the
hand-written pages are translated: the index (from the README's title, tagline, "Why" and "License"), the README pages
(`calling-the-api.md`, `handling-updates.md`, `conveniences.md`, `testing.md`, `for-ai-agents.md`,
`package-layout.md`, `versioning.md`) and the guide (`guide.md`). The reference, the examples pages and `llms.txt` /
`llms-full.txt` stay English only; translated pages link to the English ones. The theme UI (nav labels, search,
buttons, `<html lang>`) is in the page's language where the engine allows.

**Exception to DEC-004.** The repository stays English, except the translated site text: `docs/i18n/uk/` and
`docs/i18n/ru/`, one file per hand-written page, and the translated `nav` labels of the language configs. Nothing else
(code, docstrings, README, `docs/dev/`, commit messages) changes language.

**Maintained by hand, checked offline.** The agent who changes an English hand-written page (the README or the guide)
updates both translations in the same commit. Each translation records a fingerprint (sha256) of its English source;
a test fails when the source changed and the translation did not. No code, test or CI job calls a translation service
or an LLM, and nothing touches the network. The fingerprint leaves out the bodies of `<!-- generated -->` blocks
(translations take those blocks from English when placed), so a regenerated list does not make a translation stale.
The daily auto-update (stage 10) changes only the spec, the generated code and the English reference (and at most
generated blocks), so it never invalidates a translation and never needs one.
Amended by DEC-200: a translated page shows each generated block in its language (headers from `BLOCK_TEXTS` of
`codegen/docs.py`, descriptions from `docs/i18n/<lang>/generated.yaml`, English where an entry is missing or stale).

**Placement.** `python -m codegen` (`codegen/site.py`) places the translations into `docs/site/uk/…` and
`docs/site/ru/…` with the same link rewriting as English; they are derived like the rest of `docs/site/` (DEC-139).
The site tests (link checker, `nav`, stray pages, the engine's strict build) cover every language. Translated headings
carry explicit anchors equal to the English ones: Python-Markdown's default slug, the engine's (DEC-139), drops
Cyrillic, and equal anchors keep links and the switcher stable.

**Engine** (skeleton item, checked by building with the pinned Zensical 0.1.6). It has no multilingual build: no
i18n plugin, and `zensical build` takes one configuration (`--config-file`). So the site is one strict build per
language into one output:
- **Configurations.** `mkdocs.yml` (English) and the hand-written `mkdocs.uk.yml` / `mkdocs.ru.yml` at the root,
  each `INHERIT: mkdocs.yml` (the engine's `_merge_inherited`: mappings merged, lists and scalars replaced) with its
  own `site_url` (`https://tgforge.riadov.app/uk/`), `docs_dir` (`docs/site/uk`), `site_dir` (`build/site/uk`),
  `theme.language`, `theme.palette` (the list is replaced, so it is repeated with the toggle names translated) and
  `nav` (labels translated). The engine requires `site_dir` and `docs_dir` inside the configuration's directory and
  not inside one another, which this layout meets. Inherited unchanged: the theme, `font: false`, `extra.social` and
  the switcher, so it cannot differ between languages (`tests/test_site.py` checks the merged configs).
- **The English build ignores the translations** with `exclude_docs: /uk/ /ru/` (gitignore-style, anchored at
  `docs_dir`): no page, no sitemap entry, no search entry from them.
- **Build order.** The English build empties `site_dir` (`build/site/`, so `build/site/uk/` too) before writing; a
  translated build empties only its own `build/site/<lang>/`. So English first, then `uk`, then `ru`. The shared
  `.cache/` gives correct output across the three builds.
- **One build command:** `uv run --group docs python scripts/build_site.py` (stdlib; `LANGUAGES` there, in
  `scripts/deploy_site.py` and `codegen.site.LANGUAGES` kept equal by tests). It runs the three strict builds in that
  order with `--config-file` and stops at the first failure with its exit code. The `docs` job runs it (then checks
  `index.html` of every language and `<html lang="uk">` / `"ru"`), so does `BUILD_COMMAND` of the deploy script,
  whose build check now requires `build/site/<lang>/index.html` of every language. The container command of
  `docs/dev/DEPLOY.md` is unchanged (the image has `uv`). A commit older than the script fails at the build step,
  nothing deployed (rollback needs no build).
- **Links from a translated page to an English page.** A relative link out of the language's `docs_dir`
  (`../reference/types.md`) fails the strict build ("page does not exist"); `../index.md` does not fail but is taken
  as the language's own `index.md` (its anchors are checked against that page) while the HTML says `../`: misleading.
  A path from the site root (`/reference/types/#Message`, `/` for the English home) and an absolute `SITE_URL` link are
  left alone by the build. The site uses the root path (`codegen.site.english_link`, from `_site_link`): it works on
  any host serving `build/site/` (a local preview too) and matches the switcher's links. The engine does not check it,
  so the offline link checker does: a link starting with `/` must name a file served there (the directory-URL rule of
  DEC-140) and its anchor; a relative link of a translated page must stay in its language's directory.
- **The switcher** is the theme's `extra.alternate` (English `/`, Українська `/uk/`, Русский `/ru/`), defined once in
  `mkdocs.yml`: a `md-select` menu in the header of every page plus `<link rel="alternate" hreflang>` in its head.
  The links are plain site paths. The theme's script (read from `bundle.*.min.js`, not exercised in a browser) fetches
  each alternate's `sitemap.xml` and, on a click, opens the current page's path under the target language if that
  sitemap lists it, else the target's home. With English at the root that works only from English to a translated
  language, and not reliably: the English prefix (`https://tgforge.riadov.app`) also matches `/uk/` links, so which
  language a click is matched to depends on which sitemap arrived first. From a translated page to English, and on a
  page English only has (the reference, the examples), the switch went to the target language's home. **Fixed by the
  translation-sources item** without touching the theme's script: the hand-written
  `docs/overrides/partials/alternate.html`
  (`theme.custom_dir: docs/overrides` in `mkdocs.yml`, inherited by every language; the engine resolves it against the
  configuration's directory and puts it before the theme) is the theme's partial with a link per page:
  `alt.link ~ page.url` (`/uk/testing/`, English always the plain path `/testing/`) where every language has the page,
  the language's home (`/uk/`) on a page in a top-level directory of `extra.english_only` (`[reference, examples]`,
  equal by a test to the directories of English-only pages). The `<link rel="alternate" hreflang>` of the head stay the
  language homes, which is what the script fetches sitemaps from. The script then either does not intercept the click
  (a link under the English prefix while the page is under it too: always the case on English and from a translated
  page to English) and the per-page link is followed, or intercepts it and computes the same page from the sitemap,
  which now lists every hand-written page in every language: same result either way. Checked in a browser on
  `build/site/` served by `python -m http.server`: `/testing/` → Українська `/uk/testing/` → Русский `/ru/testing/` →
  English `/testing/`, `/reference/types/` → Українська `/uk/`; pinned by `tests/test_site.py` on the built HTML of
  every page of every language (`switcher_links`). The 404 page links each language's home.
- **The flag by the logo** (stage 9 item). The engine's logo is `partials/logo.html` (the configured image, else the
  icon `theme.icon.logo`, here the theme's default book), included inside the logo link of the header
  (`partials/header.html`) and of the navigation drawer's title (`partials/nav.html`). The override point is that
  partial: the hand-written `docs/overrides/partials/logo.html` is the theme's partial (its logic copied, five lines)
  followed by an inline SVG flag, so the flag stands beside the logo wherever the theme puts it (in the header on wide
  screens; on narrow screens, below 76.25em, the theme hides the header logo and the flag appears in the drawer next to
  the logo) and in every language, with no copy of the larger header template. The style is in
  `docs/overrides/main.html` (`{% extends "base.html" %}`, a `<style>` in the `extrahead` block, once per page rather
  than in the partial included twice; not `extra_css`, which the language configs must not set): the logo link becomes
  an inline flex row only inside the theme's own breakpoints (the header's from 76.25em, the drawer's below), and the
  shared rule is `:where(.md-logo):has(.tg-flag)` with no `display`, so the theme's layout (its header logo hidden on
  narrow screens, a review finding of a first version that showed it) is kept; the flag is twelve vertical slices of
  the two stripes (`#0057B7` over `#FFD700`) that rise and fall one after another (a 3.2 s ease-in-out `translateY`, its
  amplitude growing from the hoist, still, to the fly) with a white sheen whose opacity follows the wave, so it waves
  by CSS only, with no SVG `id` (the partial is rendered twice per page) and no SMIL (which a media query cannot stop).
  Under `prefers-reduced-motion: reduce` the animations are paused: each slice keeps its delayed phase, so the flag is
  still, gently curved. `role="img"`, `aria-label` and a `<title>` (the hover tooltip) carry the label in the page's
  language (`config.theme.language`: "Flag of Ukraine", «Прапор України», «Флаг Украины»); the enclosing logo link
  keeps its own name (`aria-label="tgforge"`), which screen readers announce for the link. These three labels are
  the one non-English text of the override, under the DEC-004 exception of this entry. A faint drop shadow keeps the
  yellow edge visible on the white header; the dark palette needs nothing more. Checked in a browser on `build/site/`
  served by `python -m http.server`: 1280, 900 and 375 px wide, light and dark, the drawer, all three languages.
  Pinned by `tests/test_site.py` (the override files, no URL but `data:`, the labels, both colours, the reduced-motion
  rule; the flag twice and labelled on every built page of every language) and by a step of the `docs` job.
  → The flag beside the logo is replaced by the logo itself in the flag's colours (DEC-151): no flag, labels or
  `main.html`.
- **Search** is per build: each language has its own `search.json` (`"lang":["uk"]`) over its own pages only. The
  reference and the examples are searched on the English site.
- **Theme UI.** `theme.language` sets `<html lang>` and the theme's strings (search, the switcher's label, the table of
  contents, the header) from `partials/languages/uk.html` / `ru.html`; the toggle names and the nav labels come from
  the language config. Still English: the heading permalink's title ("Permanent link", `toc`'s `permalink_title`, a
  Markdown extension setting not changed per language) and `site_description`.
- **Until the translations exist** (the skeleton item), `codegen/site.py` wrote a stub `docs/site/<lang>/index.md`
  per language; the translation-sources item replaced it (below). The 404 page is English: nginx serves `/404.html`
  for every path (`docs/dev/DEPLOY.md`).

**Translation sources, fingerprints and placement** (stage 9 item, `codegen/site.py`, `tests/test_i18n.py`):
- **Files.** `docs/i18n/<lang>/<page>`, one per hand-written page (`index.md`, the README pages, `guide.md`; the set
  is the pages `codegen/site.py` cuts from the README and the guide, not a list of its own) and language, written by
  hand. Any other file there (another language, a page that is not hand-written) fails `python -m codegen`.
- **The English source and its fingerprint.** `codegen.site.source_pages`: the page as `codegen/site.py` cuts it, before
  any link rewriting: the index is the README's top, "Why" and "License" joined by one blank line; a README page is its
  `##` section with every heading one level up; the guide is the whole file, trailing newlines made one. The
  `<!-- generated: name -->` and `<!-- /generated -->` lines are kept and everything between a pair is removed, so they
  are two adjacent lines. The fingerprint is the sha256 of that text as UTF-8 (LF line ends, as committed), written as
  the translation's first line `<!-- source: <page> sha256:<hex> -->`, then one blank line and the translated page.
  So a regenerated block (or the stage 10 auto-update) never makes a translation stale; adding or removing a block
  does, as the translation must then add or remove its markers. `uv run --group dev python -m codegen.site --source
  <page> -o <path>` writes the fingerprint line and the source (UTF-8, no BOM, LF; without `-o` it prints them): the
  start of a translation, and the way to refresh the line. Not a shell redirect: PowerShell's `>` adds a BOM (pwsh)
  or writes UTF-16 (Windows PowerShell 5.1), so a translation file that is not UTF-8 without a BOM fails
  `python -m codegen` with an error naming the file and the `-o` form.
- **Placement.** `codegen.site.translated_pages`: the fingerprint line dropped; each block, kept with its English
  name and an empty body in the English order, filled with the English block (another name, order or a body is an
  error); the marker lines dropped; then the English page's link rewriting (a README anchor to the page that holds the
  heading, using the English owners since the anchors are equal; GitHub file links to site pages; `SITE_URL` links to
  relative ones); finally every relative link to a page the language does not have (the reference, the examples,
  `llms.txt`) becomes its site path (`english_link`: `/reference/types/#Message`, `/llms.txt`), relative links between
  hand-written pages stay relative. Until the closure, a page with no translation was the English page with a
  one-line note in the language (`FALLBACK_NOTES`); the closure removed it (below), so every language has every
  hand-written page, from its translation, and its `nav` lists them in the English order (labels translated).
- **Rules** (`tests/test_i18n.py`, offline, no LLM or network): the fingerprint line equals the current one (else the
  failure names the page and the new line); every heading of a translation has an explicit anchor (`{ #anchor }`) and
  the anchors equal the English source's in order; every fenced code block (fences included) equals the English
  source's in order. Placement does not check freshness (a stale translation is still placed), so `python -m codegen`
  never fails on an English change; the test does.

**Terms** (Ukrainian README item; the guide and the Russian items reuse them, one term per concept on every page;
revised by the maintainer on 2026-12-09, as marked: «роутер», «отримання файлу», «обмежувач частоти надсилання»,
«допоміжна функція»; shortcut, defaults, worker and the Latin terms unchanged).
Code, names in backticks, file names, URLs, the library's own English messages and the code blocks stay as they are;
prose quotes are «…», the apostrophe is `'`, spelling the 2019 Ukrainian orthography. A heading is translated, its
anchor is the English one (`## Роутери { #routers }`). Ukrainian:
- update → оновлення (update kind → тип оновлення); handler → обробник; error handler → обробник помилок;
  filter → фільтр; dispatcher → диспетчер; router → роутер (`Router` in code; 2026-12-09, as in Russian,
  was «маршрутизатор»; роутера, роутери, роутерів…); middleware → middleware (Latin, masculine: «перший
  зареєстрований middleware»);
- shortcut → метод-скорочення at its first mention on a page, скорочення after; convenience → зручність; context → контекст; state → стан; storage → сховище;
  lock → блокування; worker → воркер (`workers=` in code); background work → фонова робота (задача only for an asyncio task or a job);
- long polling → long polling (Latin, also a heading; "polling" alone where English says it); webhook → вебхук;
  callback query → callback query (Latin, as in the Bot API); inline query → inline query; inline mode → inline-режим;
  inline keyboard → inline-клавіатура; button → кнопка; keyboard → клавіатура; pagination → пагінація;
- rate limit → rate limit (Latin; the limiter → обмежувач частоти надсилання, 2026-12-09, was «обмежувач
  швидкості»); throttling → обмеження частоти; retry → повтор;
  defaults → типові значення («типово» for "by default"); safe edits → безпечне редагування;
- album → альбом; deep link → deep link (Latin, also the heading); payload → payload; broadcast → розсилка;
  download → отримання файлу (from Telegram; 2026-12-09, was «завантаження файлу», which also reads as uploading:
  «отримати файл», «повертає байти отриманого файлу»; «індикатор завантаження» of a button is a loading spinner and
  stays); upload → надсилання файлу (to Telegram);
- AI agent → ШІ-агент; guide → посібник; reference → довідник; example → приклад; extra (pip) → extra;
  raise → кидати виняток; awaited → з `await`; keyword-only → передаються лише за іменем; release → реліз;
  pull request → pull request; type hints → анотації типів; pyright strict → pyright у режимі strict.
- added with the guide: mental model → модель роботи; worker thread → робочий потік; flood wait → flood-обмеження;
  error response → відповідь Telegram з помилкою, its text → повідомлення про помилку; bot member → атрибут бота;
  enum → перелік; helper → допоміжна функція (2026-12-09, was «помічник»; every helper the pages name is a
  function of `tgforge.utils`: `html.bold` and its siblings, the keyboard builders, the `doc` lookup's example; a
  helper that is a class, such as `Html`, would be «допоміжний клас»); payload of an update → вміст оновлення; short names → короткі імена.

Russian (Russian README item; the Russian guide reuses them). Same rules: translated from the English source, not from
the Ukrainian; prose quotes «…», dashes —, «ё» written everywhere it belongs (ещё, всё, передаёт). The same concepts:
- update → обновление (update kind → тип обновления); handler → обработчик; error handler → обработчик ошибок;
  filter → фильтр; dispatcher → диспетчер; router → роутер (`Router` in code; the word Russian-speaking Python
  developers use, not «маршрутизатор»); middleware → middleware (Latin, masculine: «первый зарегистрированный
  middleware»);
- shortcut → метод-сокращение everywhere, bare «сокращение» only right after the full term (not the slang «шорткат»);
  convenience → удобство; context → контекст; state → состояние; storage → хранилище; lock → блокировка;
  worker → воркер (`workers=` in code); background work → фоновая работа (задача only for an asyncio task or a job);
- long polling → long polling (Latin, also a heading; "polling" alone where English says it); webhook → вебхук;
  callback query → callback query (Latin); inline query → inline query; inline mode → inline-режим;
  inline keyboard → inline-клавиатура; button → кнопка; keyboard → клавиатура; pagination → пагинация;
- rate limit → rate limit (Latin; the limiter → ограничитель частоты отправки; to pace → притормаживать);
  throttling → ограничение частоты; album parts held → части накапливаются (not «придерживаются»); retry → повтор; defaults → значения по умолчанию («по умолчанию» for "by default"); safe edits → безопасное
  редактирование;
- album → альбом; deep link → deep link (Latin, also the heading); payload → payload; broadcast → рассылка;
  download → скачивание файла (from Telegram; «загрузка» is ambiguous in Russian); upload → отправка файла (to
  Telegram);
- AI agent → ИИ-агент; guide → руководство; reference → справочник; example → пример; extra (pip) → extra;
  raise → выбрасывать исключение; awaited → с `await`; keyword-only → передаются только по имени; release → релиз;
  pull request → pull request; type hints → аннотации типов; pyright strict → pyright в режиме strict;
- for the guide: mental model → модель работы; worker thread → рабочий поток; flood wait → flood-ограничение;
  error response → ответ Telegram с ошибкой, its text → сообщение об ошибке; bot member → атрибут бота;
  enum → перечисление; helper → вспомогательная функция (2026-12-09, was «помощник»; as in
  Ukrainian, a class would be «вспомогательный класс»); payload of an update → содержимое обновления; short names → короткие имена.

**Closure** (stage 9's last item). Every hand-written page has both translations, so the fallback is gone:
`translated_pages` raises `SiteError` when a translation is missing, naming every missing file and the command that
starts the first one (`python -m codegen.site --source <page> -o docs/i18n/<lang>/<page>`); the site step of
`python -m codegen` then fails and writes nothing under `docs/site/` (the earlier steps have already run). A missing translation fails the step rather than only a test because nothing else could
stand in for it: an English page under `/uk/` is what the fallback did, and a page left out would break the language's
`nav` and the switcher. A stale one still fails only the test (`tests/test_i18n.py`), as above, so an English edit
regenerates and the test names both translations to update. `codegen/site.py` now holds no non-English text; the
exception to DEC-004 is `docs/i18n/` and the language configs' `nav` labels and palette toggle names, plus the flag's
three labels in `docs/overrides/`. The rule for agents is in the root `AGENTS.md`: an agent who changes an English
hand-written page (the README or the guide) updates both translations and their fingerprint lines in the same commit,
by hand, never by code or CI; a new hand-written page (a new `##` section of the README) gets both translations
before `python -m codegen` passes. Checked by an end-to-end test on a copy of the repository (`tests/test_i18n.py`):
a changed README sentence makes both translations of its page stale until each is updated, then `python -m codegen`
restores a deleted `docs/site/uk/` page and the link checker is green over every language. `docs/dev/DEPLOY.md`
matches the build: its container command runs `scripts/deploy_site.py`, whose `BUILD_COMMAND` is the one build of
every language (`uv run --group docs python scripts/build_site.py`, the `docs` job's command, equal by a test).

**Build and deploy.** One build command covers every language (it replaces the single `zensical build --strict` of
DEC-139 if several builds are needed); the `docs` job and `BUILD_COMMAND` of `scripts/deploy_site.py` run it, so the
maintainer's VPS deploy (DEC-138, `docs/dev/DEPLOY.md`) stays one command; the script's build check requires every
language's `index.html`.

**The flag.** A small Ukrainian flag beside the site logo, waving subtly (inline SVG and CSS animation, emoji-sized), a
light hint of who the developer is: no external request, an accessible label in the page's language, static under
`prefers-reduced-motion`, legible in the light and dark palettes; from a hand-written theme override outside the
derived `docs/site/`.

**Rejected.** Translating the reference and examples (they change with every Bot API release and would always lag);
machine translation in code or CI (network, keys, unreviewed text); translations outside the library repository (they
would drift from the English source with nothing to notice); a third-party i18n plugin (the engine is pinned, DEC-137,
and the site makes no request a visitor did not ask for).

## DEC-143. Auto-update: a daily job opens one PR; `CHANGELOG.md` the one source of notes; releases stay the maintainer's — `active`

Maintainer decisions (2026-12-09, stage 10 split), made `active` by the stage closure with its findings (the last
part).

**The daily job.** `.github/workflows/update.yml`, on a daily `schedule` and `workflow_dispatch`, only in
`riadovsystems/tgforge`. `python -m codegen.update` fetches the docs page (`codegen.fetch_docs`, DEC-005) and parses
it (`codegen.parser`). Three outcomes: the spec is byte for byte the committed one → nothing is done, and a page that
changed without changing the spec is not committed; the spec changed → the recorded page and the spec are written,
`python -m codegen` runs (DEC-120), the spec diff goes into `CHANGELOG.md`, then ruff, pytest, pyright and the site
build run and one PR on the fixed branch `auto/bot-api-update` is opened or updated, with the changelog in its body;
the parser raised `DocsParseError` (Telegram changed the page layout) → no PR, one open issue (label
`bot-api-parser`) is opened or commented, and closed on the next good run. A failing fetch (network) fails the run;
GitHub notifies the maintainer. No API keys and no LLM calls in CI; no Telegram notification (the maintainer follows
@BotNews and gets GitHub notifications).

**A PR with failing checks is still opened, as a draft.** Only the parser failure gives an issue, because then there
is no spec to review. Any later failure (a test pinned to the old page, the DEC-012 cross-check on a new Bot API
version until the reference is refreshed, a generator rule a new construct breaks) is fixed on the PR branch, so the
PR is opened as a draft with each check's result in its body.

**The branch.** Rebuilt from `main` on every run, so the body always describes `main` → the newest docs. It is
force-pushed only when all its commits since `main` are the job's; once someone has committed on it, the job pushes
nothing and comments on the PR that a newer change exists.

**Security.** The repository is public: top-level `permissions: {}`, the one job `contents: write`,
`pull-requests: write`, `issues: write`; only the default token (`github.token`), no other secret; every `uses:` of
every workflow pinned to a full commit SHA with a version comment; no event or step-output expression inside a `run:`
script (passed through `env:`); no `pull_request_target` or `workflow_run`. A PR opened with the default token starts
no `pull_request` workflow, so `ci.yml` gains `workflow_dispatch` and the job itself dispatches it on the branch
after each push (`gh workflow run`, `actions: write`, the default token, no secret), so the PR shows the real CI. One
repository setting is the maintainer's: "Allow GitHub Actions to create and approve pull requests".

**The 60-day pause.** GitHub disables scheduled workflows in a public repository after 60 days without repository
activity. The job does not keep itself alive (that would need commits of its own or another token); the runbook says
how to notice it (the last run in the Actions tab, GitHub's notice e-mail) and re-enable it (`gh workflow enable
update.yml`).

**Maintainer answers (2026-12-09).** Confirmed: the PR with failing checks is opened as a draft, the first release
is `Development Status :: 3 - Alpha`, the update PR is merged with squash. The maintainer enables "Allow GitHub
Actions to create and approve pull requests" in the repository settings.

**The changelog.** `CHANGELOG.md` at the root is the one source: the spec diff (`python -m codegen.changelog diff`,
deterministic, one line per change in docs order) is added under `## Unreleased` by the job, and the PR body carries
the same block byte for byte; hand-written lines (conveniences, fixes, deprecations, DEC-002) go under `## Unreleased`
too; `python -m codegen.changelog release X.Y.Z` turns `Unreleased` into `## X.Y.Z — DATE` and sets
`project.version`; the release workflow takes the GitHub Release notes from that section (`notes X.Y.Z`). So the PR
body, the file and the release notes cannot disagree.

**Releases.** DEC-002 numbering, checked by the tools: `X.Y` equal to the spec version, `Z` = 0 for a new Bot API
version, else the previous `Z` + 1. A `vX.Y.Z` tag runs `release.yml`: the existing Trusted Publishing to PyPI, plus
`twine check --strict`, the notes check, and a GitHub Release with the notes and the built files (the only job with
`contents: write`). The first generated release is `X.Y.0` of the spec version at the time (10.5.0 today),
`Development Status :: 3 - Alpha`; the agents prepare it and its checklist; the tag and the upload are the
maintainer's. Agents never tag or publish.

**The runbook.** `docs/dev/UPDATING.md`: what the job does, the one-time setting, the 60-day pause, and a
ready-to-paste prompt for Claude Desktop (the Code tab, the same Claude Code agent) used when the auto PR appears (review; examples, shortcuts, error hints and guide / README text for new
methods and types; translations in sync, DEC-142; the full checks). Claude alone: review, local edits and commits, the
checks. The maintainer's OK: every push, the merge, the release commit, the tag (which publishes), and the site
deploy after the release (`docs/dev/DEPLOY.md`, `ssh vps`; with no `ARGS` the script deploys the newest tag,
DEC-138).

**Rejected.** A Telegram notification (not needed); an LLM writing the changelog or reviewing in CI (keys, cost,
unreviewed text); a broken PR when the parser fails (nothing to review); a new branch per run (several PRs for one
update); GitHub Release notes generated from commits or PR titles (would disagree with the file); `CHANGELOG.md`
regenerated by `python -m codegen` from the spec at the last tag (needs git history in the sdist and in tests); a
personal access token or a GitHub App for the PR (a secret in a public repository, only to let CI start by itself);
a keep-alive commit by the job (noise in the history, and it needs pushes to `main`).

**Stage closure (findings).** Built as decided, in DEC-144 … DEC-150. What the work showed:

- The parts are tested separately and together: `tests/test_update_end_to_end.py` sends the recorded page with an
  added method and an added `Message` field through `python -m codegen.update --html …` on a copy of the repository
  with the real `python -m codegen` (spec, `_generated/`, the docs blocks, `llms*.txt` and `docs/site/` follow; the
  `CHANGELOG.md` block equals the body's byte for byte; a second `python -m codegen` changes nothing), then
  `scripts/update_pr.py` on those outputs with a recording runner. A new method needs no hand-written example to
  regenerate cleanly, so a plain Bot API addition gives a ready (non-draft) PR; examples, shortcuts and guide text
  are the review session's.
- The job adds the spec diff only; the hand-written side of a release (conveniences, fixes) relies on agents adding a
  line under `## Unreleased`, now a rule of the root `AGENTS.md`.
- The site follows releases, not `main`: after `v10.5.0` every deploy is the no-`ARGS` one of the newest tag
  (`docs/dev/DEPLOY.md`, "Deploys"); `--ref main` stays for a docs fix between releases.
- The repository setting "Allow GitHub Actions to create and approve pull requests" was enabled before the closure
  (2026-12-10, checked with `gh api repos/riadovsystems/tgforge/actions/permissions/workflow`). Not verified offline,
  and the maintainer's: the first scheduled run on GitHub and the first release. At closure `10.5.0` is prepared on `main`
  (version, `CHANGELOG.md`, `uv.lock`, a clean `twine check --strict`), not tagged and not on PyPI; the steps are
  "First release" in `docs/dev/UPDATING.md`.

## DEC-144. The spec diff text: fixed sections of one-line changes, docs order, descriptions only named — `active`

`python -m codegen.changelog diff --old <spec> --new <spec> [-o FILE]` (DEC-143) prints `spec_diff(old, new)`, a
pure function over two `codegen.spec.Spec` values: specs read as bytes, the text written as UTF-8 bytes with LF (as
DEC-011), so two runs give the same bytes. Equal specs give an empty text and exit 0. Otherwise the blocks are
separated by one blank line:

- the version line: `Bot API 10.5 → 10.6 (2027-01-15)` (the new date); `Bot API 10.5 (2026-11-22 → 2026-12-01)`
  when only the date changed; `Docs revised, Bot API 10.5` when both are the same;
- then, each only when it has lines, a `Title:` line and its `- ` lines: `Added methods` (`` `sendX` → `bot.send_x` ``,
  the name of `codegen.generator.python_name`), `Removed methods` (`` `sendX` (was `bot.send_x`) ``), `Changed
  methods`, `Added types`, `Removed types`, `Changed types`;
- a last line `Descriptions changed: `a`, `B`.` naming the methods, then the types, present in both specs whose
  description or a parameter's or field's description changed, without the text.

A change line is `` - `Owner`: <change> ``: `parameter` / `field` `x` `added (`Type`, optional)`, `removed`,
`now required` / `now optional`, `` type `A` → `B` ``, `` value `v` added `` / `removed` (for parameters too: they
carry `Field.values` like fields); `` returns `A` → `B` ``; `` member `X` added `` / `removed`; `` discriminator `a` → none ``.
Types are spelled as in the docs (`Array of PhotoSize`, `Integer or String`). Order: added items in the new spec's
order, removed ones in the old spec's order, changed owners in the new order; within an owner, the new
parameters / fields in order (removed ones after them, old order), then the return type, members, discriminator.
A field that only moved is not reported.

**Reason.** The text is the one source of the PR body, `CHANGELOG.md` and the release notes (DEC-143), so it must be
deterministic and readable by a reviewer as is; fixed headings keep it scannable and Markdown-valid under
`### Bot API changes`. Description text changes are long and mostly rewording: naming the owner is enough to look.

**Rejected.** A unified text diff of the JSON (unreadable); the description text in the changelog (noise); sorting
by name (docs order follows the page a reviewer compares with).

## DEC-145. `CHANGELOG.md`: `## X.Y.Z — DATE` sections under one `## Unreleased`, checked by the tools — `active`

`CHANGELOG.md` (DEC-143) is a short preamble, then `## Unreleased`, then one `## X.Y.Z — YYYY-MM-DD` section per
release, newest first (an em dash, an ISO date). Only `## ` lines split it; a section's body is the lines up to the
next `## `, without leading and trailing blank lines, so `###` headings and the DEC-144 lines live inside a body. The
tools rewrite the file in one form (one blank line between blocks, UTF-8, LF, one final newline), so their output is
the same bytes on every run. `codegen.changelog` has pure functions over strings (`add_unreleased`, `release_notes`,
`release`, `set_project_version`) and a thin CLI: `notes` and `release` read the repository's `CHANGELOG.md`,
`spec/bot_api.json` and `pyproject.toml` unless `--changelog` / `--spec` / `--pyproject` name other files (the tests'
copies), and a failed check prints `error: ...`, exits 1 and writes nothing (both new texts are computed first, each
written to a `.tmp` file next to its target and `os.replace`d in turn; a failed replace puts back the original bytes).
A version is canonical: each of `X`, `Y`, `Z` is `0` or has no leading zero (`10.05.1` refused), so the file, the tag
and PyPI's normalised version agree.

The checks: `X.Y` of the version equal to the spec's `version`; for `release`, `Z` = 0 when the file has no release
of that `X.Y`, else the highest `Z` of it + 1 (a repeated or skipped `Z` is refused), and a non-empty `Unreleased`
(a release always says what changed); for `notes`, the section exists and is not empty, the `X.Y` check waived for
the `0.0.x` placeholders. `project.version` is set by replacing the one line matching `version = "..."` exactly; none
or several is an error, not a guess. `release` does not run `uv lock` (it prints it as the next step): the tool stays
offline and edits only text files.

**Reason.** The release workflow and the update job need the same parse; a strict format with exact checks makes a
wrong version or an empty release fail before a tag, not on PyPI.

**Rejected.** A TOML parser/writer for `pyproject.toml` (loses comments and layout); "Keep a Changelog" brackets and
link references (more format for no reader gain); `release` choosing the next version itself (the maintainer types
it, the tool checks it).

## DEC-146. `codegen.update`: three outcomes exit 0, a fetch failure exits 1, the codegen result is an output — `active`

→ The error sources checked by the same run (a fetch failure of them fails it too): DEC-186.

`python -m codegen.update [--html FILE] [--body FILE]` (DEC-143) is the local part of the daily job. The page is
fetched by `codegen.fetch_docs.fetch` into a temporary file (or `--html` is read) and given to
`codegen.parser.render_spec`. A `DocsParseError` (or a page that is not UTF-8) is `parser-failed`: the body file gets
the error in a `text` code block, the repository is not touched. Byte-equal spec → `unchanged`: nothing is written, the
body file neither. Otherwise `changed`, in this order: the page to `tests/fixtures/bot_api.html`, the spec to
`spec/bot_api.json`, the injected codegen run (`python -m codegen`), then `### Bot API changes`, a blank line and the
DEC-144 text added with `add_unreleased`. The body is `Bot API X.Y: <n> change(s)`, a blank line, that block byte for
byte, then `### Checks` and the placeholder line `<!-- checks -->`, which `scripts/update_pr.py` replaces with each
check's result. `<n>` counts the `- ` lines plus each name on the `Descriptions changed:` line, so a docs-only
revision does not say "0 changes".

`outcome`, `version` (the new spec's, else the committed one) and `codegen` (`success` / `failure` / `skipped`) are
appended to `$GITHUB_OUTPUT` when it is set, else printed as the same `key=value` lines. The three outcomes exit 0, so
the workflow goes on to `scripts/update_pr.py`; only a failed fetch (`OSError`, `http.client.HTTPException`) prints
`error: ...` and exits 1, failing the scheduled run (GitHub notifies). A failing codegen run is not fatal: the PR is
still opened, as a draft, and the failure is fixed on its branch (DEC-143). The tests' network guard (`no_network`
in `tests/conftest.py`) also refuses `urllib.request.urlopen`, the one network call of `codegen`.

**Missing tables fail the parser** (review round 1). A page with its tables gone used to parse into a spec with
no parameters and fields, so the job reported `changed` with thousands of "removed" lines. Now a method section
without a parameter table must say "Requires no parameters" (all 9 such methods do), and a type section with neither
a field table nor a list of subtypes must say it "holds no information" (9 types) or be `InputFile`; anything else
raises `DocsParseError`, so the outcome is `parser-failed`.

**Reason.** The workflow needs the outcome to pick the next step, and a codegen failure is one more check to show in
the draft PR, not a reason to drop the update. A fetch failure is the only case with nothing to report.

**Rejected.** A non-zero exit for `parser-failed` (the issue step would then need `if: failure()` and could not tell
it from a network failure); aborting on a failing codegen (no PR, no record of the change).

## DEC-147. `scripts/update_pr.py`: one runner, the bot's branch only, the PR state follows the checks — `active`

`python scripts/update_pr.py --outcome OUTCOME [--body FILE] [--check NAME=RESULT ...]` (DEC-143) is the GitHub side of
the daily job, after `python -m codegen.update` (DEC-146), in the checkout on `main`. Standard library, pyright strict;
every `git` and `gh` call goes through one injected runner (`(args, stdin) -> Completed`), so the tests record the
calls or run real `git` against a temporary bare `origin`, and never call `gh`. Texts reach `gh` on standard input
(`--body-file -`), never as an argument. A non-zero exit of any call stops the run with `error: ...` and exit 1.

`changed`: `git checkout -B auto/bot-api-update` from `main`, `git add --all` (so the body file must live outside the
checkout, e.g. `$RUNNER_TEMP`), one commit with author and committer `github-actions[bot]`
(`41898282+github-actions[bot]@users.noreply.github.com`, the identity GitHub shows as the Actions bot), its subject
the body's title line. The remote branch is read with `git ls-remote` and fetched; "the bot's" means every commit
of `main..branch` has the bot's author e-mail. The push is `--force-with-lease` on the commit just inspected (empty
when the branch was absent), so a push by someone else between the check and the push fails the run instead of being
overwritten. In a shallow clone (`actions/checkout` defaults to `fetch-depth: 1`) `main..branch` would
list old commits of `main` once `main` moved on, so the script runs `git fetch --unshallow` first when
`git rev-parse --is-shallow-repository` says `true` (review round 1); the workflow should use `fetch-depth: 0` anyway. With someone else's commit and an open PR: one PR comment, nothing pushed, the PR untouched. With
someone else's commit and **no** open PR, the branch is overwritten: nobody is working on it (a closed PR keeps its
commits under `refs/pull/N/head`), and refusing would block every later run. The PR title is the body's first line,
its body the rest with `<!-- checks -->` replaced by one `` - `name`: result `` line per `--check` (in the given
order; none → `- none ran`). A check whose result is not `success` (`failure`, `cancelled`, `skipped`) makes the PR a
draft: on creation `--draft`, on an existing PR `gh pr ready` / `gh pr ready --undo`, so the draft state always
follows the newest checks. A `changed` run is a good parser run too, so it closes the parser issue like `unchanged`.

`parser-failed`: the open issue with label `bot-api-parser` (first of `gh issue list --label ... --state open`) is
commented with the body file and the run link, else created with title "The Bot API docs parser failed". Labels are
created with `gh label create --force` (colour and description fixed in `LABELS`) right before first use. The run
link is built from `GITHUB_SERVER_URL`, `GITHUB_REPOSITORY` and `GITHUB_RUN_ID` when set.

**Reason.** One runner keeps the script testable without GitHub; the lease closes the race the author check leaves;
following the checks on every push keeps a fixed-then-regenerated PR from staying a draft (or a broken one ready).

**Rejected.** Comparing committer instead of author (a rebase by a human rewrites the committer, a cherry-picked bot
commit keeps the author: the author is who wrote it); the GitHub REST API through `urllib` (a token in the script, more
code than `gh`, which the runner has); a new issue per parser failure (noise); keeping someone's commits on a branch
without an open PR (blocks the job forever).

**Amendment (stage 11 audit, the token's reach).** The script runs in the current directory (the checkout), not in the
directory above its own file, so the workflow can run a copy kept outside the checkout (DEC-148). The real runner
(`subprocess_runner`) puts `GIT_OPTIONS` right after `git` in every `git` call: `-c core.hooksPath=/dev/null` (no hook
of the checkout runs: `pre-commit`, `commit-msg`, `pre-push`, ...), `-c core.fsmonitor=false` (no fsmonitor command
on `git add`), and `-c credential.helper=` followed by `-c credential.helper=!gh auth git-credential`: the empty
value drops every helper configured before it (the checkout's `.git/config` included), so the push asks only `gh`,
which answers with the step's `GH_TOKEN`. This is the equivalent of `gh auth setup-git` the audit item allows, scoped
to the script's own `git` calls instead of a global `~/.gitconfig` entry that every later command would see. The fake
runners of the tests see the plain commands; `tests/test_update_pr.py` checks the options on the real runner, pushes
through it in a temporary repository whose hooks would fail and leave a marker, and runs `git credential fill`
through it with a failing marker helper in the checkout's `.git/config` and a fake `gh` first on `PATH`: the answer is
the fake's, the marker never appears (a push to a local path asks no helper, so the push test alone proves nothing
about helpers; review round 1).

## DEC-148. `update.yml` and the pins: the newest release of each action, checks as step outcomes — `active`

→ The token also in the fetch of the error sources, a step before anything is generated: DEC-199.

`.github/workflows/update.yml` (DEC-143) runs daily at 05:37 UTC (off the hour, when GitHub's scheduler is least
loaded) and on `workflow_dispatch`, one job with Python 3.13 (as the `docs` job of `ci.yml`) and
`actions/checkout` with `fetch-depth: 0` (DEC-147's branch check). `python -m codegen.update` writes the body to
`$RUNNER_TEMP/update-body.md`, outside the checkout, so `git add --all` never commits it. The checks (`ruff format
--check`, pytest, pyright, the site build, the last one the exact `BUILD_COMMAND` of `scripts/deploy_site.py`) run
only on `changed`, each `continue-on-error`, and their `steps.<id>.outcome` (`success` / `failure`, `skipped` when not
run) reach `scripts/update_pr.py` through `env:` together with the `codegen` output of DEC-146; the script runs on
every outcome (`unchanged` closes the parser issue). `ruff check` is not a separate check: the generated code is
formatted by `python -m codegen` and the hand-written code did not change. After each push the script dispatches
`ci.yml` on the branch (`gh workflow run ci.yml --ref auto/bot-api-update`, `CI_WORKFLOW`); nothing pushed, nothing
dispatched.

**The pins** (2026-12-10): every `uses:` of the three workflows is the commit of the newest release tag of its action,
annotated tags dereferenced, with the tag as a `# vX.Y.Z` comment: `actions/checkout` v7.0.1,
`astral-sh/setup-uv` v10.4.2, `actions/upload-artifact` v7.0.2, `actions/download-artifact` v8.0.2,
`pypa/gh-action-pypi-publish` v1.14.3. This moves the floating majors (`@v4`, `@v6`, `@release/v1`) to the current
ones (node24 runtime; the inputs used, `python-version`, `fetch-depth`, `name`, `path`, are unchanged). An action
named in several workflows has one pin (`tests/test_workflows.py`). To refresh: read the tag's commit with `gh api
repos/OWNER/REPO/git/ref/tags/TAG` (and `git/tags/SHA` for an annotated tag) and update the SHA and the comment
together.

**Rejected.** Floating tags (a moved tag runs new code with `contents: write`); the newest patch of the old majors
(node20 runtimes, deprecated on GitHub's runners); Dependabot for the pins (a repository setting, and its PRs are one
more thing for the maintainer; the runbook can name it later).

**Amendment (stage 11 audit, the token's reach).** The steps after `codegen.update` run code generated minutes ago
from a page fetched from the internet (pytest imports it, the site build renders its docstrings), so the token lives in the last
step only, and in the fetch of the error sources before anything is generated (DEC-199). What each step can reach:

- checkout: `persist-credentials: false`, so no token is written to `.git/config` (no `http.extraheader`) for any
  later step to read; no job-level `env`, so no step but the last has `GH_TOKEN`.
- setup-uv, then one step `cp scripts/update_pr.py "$RUNNER_TEMP/update_pr.py"`: the script as committed on `main`,
  copied before any generated code runs.
- `codegen.update` and the four checks: no token at all; they can change the checkout (its files, `.git/config`,
  `.git/hooks`, `pyproject.toml`), which the last step does not trust.
- the last step (`GH_TOKEN: ${{ github.token }}` in its own `env`, the only `github.token` of the file but
  DEC-199's fetch step, which runs before any generated code):
  `/usr/bin/python3 -I "$RUNNER_TEMP/update_pr.py"`, the runner image's system Python (root-owned, always present on
  `ubuntu-latest`; the script is standard library only and runs on 3.11+). Not `uv run --no-project`: uv still picks
  the checkout's `.venv`, made by the earlier `uv run --group dev` steps and writable by the generated code, and a
  `.pth` file in its site-packages runs even under `-I` (review round 1). `-I` keeps Python from the current
  directory, `PYTHON*` variables and the user site; its `git` calls carry DEC-147's `GIT_OPTIONS` (no hook, no fsmonitor, no credential
  helper but `gh`'s), and `gh` reads the token from the environment and the repository from `GH_REPO: ${{
  github.repository }}`, not from the checkout's remotes. `gh`'s credential helper gives the token to `github.com`
  only, and the token itself reaches this repository only, so a remote URL rewritten in `.git/config` gets nothing.

**Residual risk**, accepted: the earlier steps run as the same user on the same runner (with passwordless `sudo` on
GitHub's hosted runners), so code planted in the generated output could still overwrite the copy in `$RUNNER_TEMP`,
replace `uv`, `python`, `git` or `gh`, or set variables and `PATH` entries for the last step through `$GITHUB_ENV` /
`$GITHUB_PATH`; a `.gitattributes` filter defined in the checkout's config would still run on `git add`. What the
change removes is the direct reach (the token in every step's environment and in `.git/config`) and the ordinary
paths (the checkout's hooks, credential helpers, `.venv` and config, a modified `scripts/update_pr.py`). The generated code
comes from the official Bot API page through the parser and generator, never from a pull request, and every PR is
reviewed by the maintainer before it is merged (DEC-143). Closing the rest needs a second job with the token that
receives only an artifact (a patch and the outcomes) from a job without one; rejected for now as more moving parts
than the risk warrants, and the way to go if the job ever runs code from a less trusted source.

## DEC-149. `release.yml`: notes and `twine check` in `build`, the GitHub Release last — `active`

A `vX.Y.Z` tag (DEC-143) runs three jobs in a chain. `build` (`contents: read`): the tag equal to `project.version`;
`python -m codegen.changelog notes "${GITHUB_REF_NAME#v}"` into `notes/notes.md` (the tag has a `v`, `notes` takes
`X.Y.Z`, so the shell strips it; the CLI stays as DEC-145 has it), before the tests, so a tag without its
`CHANGELOG.md` section or with a wrong `X.Y` fails in seconds and before anything is published; pytest; `uv build`;
`uvx twine==7.0.0 check --strict dist/*` (the newest twine on 2026-12-10, pinned like the actions; refresh it with
them). `notes/` is a second artifact, `notes`, not a file in `dist/`: the PyPI action uploads every file of `dist/`,
and `twine check dist/*` would read it too. `publish` is unchanged (environment `pypi`, `id-token: write` only there,
downloads `dist` only). `github-release` runs after `publish`, the only job with `contents: write`, without a checkout:
`GH_TOKEN` is `github.token` and `GH_REPO` names the repository, and `gh release create "$GITHUB_REF_NAME" --verify-tag
--notes-file notes/notes.md dist/*` makes the Release titled with the tag, holding the sdist and the wheel. The tag is
read from `GITHUB_REF_NAME` in every `run:`, never `${{ }}`.

**Reason.** Checks that need no network come first; a Release only exists for a version that is on PyPI, and a
failed Release step is rerun alone (the PyPI upload is not repeated).

**Rejected.** `softprops/action-gh-release` (one more third-party action with `contents: write`; `gh` is on the
runner); the Release before `publish` (a Release for a version PyPI refused); `notes` accepting a `v` prefix (a second
spelling of a version in the tool, for one caller).

## DEC-150. The first generated release: `__version__` written by `release`, `BOT_API_VERSION` the generated one — `active`

The first generated release is `10.5.0` (DEC-002, DEC-143), prepared with the runbook's own commands
(`python -m codegen.changelog release 10.5.0`, then `uv lock`), so the version, `CHANGELOG.md` and `uv.lock` are
exactly what the maintainer tags; the tag, the upload and the site deploy stay his ("First release" in
`docs/dev/UPDATING.md`).

**`tgforge.__version__`.** It stays a literal in `src/tgforge/__init__.py`, and `release` now rewrites it with
`project.version`: `set_package_version` replaces the one whole line `__version__ = "..."` (none or several is an
error, as `set_project_version`), and the three files (`CHANGELOG.md`, `pyproject.toml`, `__init__.py`, the last one
`--init FILE` for the tests' copies) are written all or none (DEC-145). `tests/test_release.py` checks
`project.version`, `uv.lock`, `__version__` and the newest `CHANGELOG.md` section agree.

**`tgforge.BOT_API_VERSION`** is no longer `None` (DEC-021, DEC-033, DEC-117 said so "until the first generated
release"): the top level imports `tgforge._generated.BOT_API_VERSION`, the spec's version, so it can never disagree
with the generated code; the tests check it equals `X.Y` of `__version__`.

**What PyPI shows.** Classifier `Development Status :: 3 - Alpha` (the maintainer's answer, DEC-143),
`project.urls` `Documentation` = `SITE_URL`. The README is PyPI's description as is, without the site's link
rewriting (DEC-139), so its two in-page anchors (`#for-ai-agents`, `#testing`) became site URLs, which the site step
still turns into relative links on the site; `tests/test_release.py` fails on any README link that is not `https://`
and checks the built wheel's `METADATA` (an offline `uv build`). The banner says "Early development (alpha)" instead of
"not released yet"; the "Not there yet" line is the stage closure's.

**Rejected.** `__version__` read from `importlib.metadata` (a wrong or missing answer for a source checkout on
`PYTHONPATH`, and an import-time cost); a dynamic hatch version read from `__init__.py` (`project.version` must stay a
literal line, DEC-145); a test alone, leaving the edit to the maintainer (a release commit that fails CI after the
fact).

## DEC-151. The logo in the colours of the Ukrainian flag instead of a flag beside it — `active`

The maintainer (2026-12-10): the flag beside the logo looked out of place; colour the book itself instead, the top
half blue and the bottom half yellow, in its lines. Replaces "The flag by the logo" of DEC-142.

**How.** `docs/overrides/partials/logo.html` stays the theme's partial (a configured image unchanged); for the icon
(the theme's book, `lucide/book-open`, drawn with a `currentcolor` stroke) it includes the theme's own SVG, turns its
`<svg>` tags into `<g>` (`replace`: the engine's template language has no string `split`), keeping its fill and stroke
attributes, and draws it twice in one inline `<svg class="tg-logo" viewBox="0 0 24 24">`: a group with
`color: #0057B7; clip-path: inset(0 0 50% 0)` and one with `color: #FFD700; clip-path: inset(50% 0 0 0)` (halves of
the icon's own box, so the split is at its middle). A faint drop shadow keeps the yellow visible on the white header,
as the flag's did. `aria-hidden`: the logo link keeps its own name (`aria-label="tgforge"`).

**Rejected.** Nested `<svg>` halves clipped by their viewports: the theme's `.md-logo svg` rules (`width: auto`,
`height: 1.2rem`) reach them, and inline CSS sizes on a nested `<svg>` were ignored by Chrome in a browser check, so
the halves were not clipped; a gradient fill or a `clipPath` (an SVG `id`, rendered twice per page, the header one
hidden on narrow screens); a copy of the icon's path in the override (the theme's icon would no longer be the source).
The flag's labels, `main.html` and its CSS animation are gone with the flag. Checked in a browser on `build/site/`
served by `python -m http.server`: dark and light, header and drawer. Pinned by `tests/test_site.py` (the partial; the
logo twice on every built page of every language, two copies of the icon and no nested `<svg>`) and by a step of the
`docs` job.

**The tab icon (2026-12-11).** The same book is the favicon: `docs/overrides/assets/images/favicon.svg` (hand-written,
so `docs/site/` stays derived; a file of `theme.custom_dir` overrides the theme's asset of the same path and is copied
into every language's build), named by `theme.favicon: assets/images/favicon.svg` in `mkdocs.yml` (inherited by the
language configs; the theme links it relative to each page). A standalone SVG cannot use the logo's CSS `clip-path`
trick without ids, and here ids are fine (one per file): the path is defined once, drawn twice through `<use>`, each
copy in a group clipped by a `<rect>` half of the 24x24 box (`#0057B7` top, `#FFD700` bottom), stroke 2.4 instead of 2
for legibility at 16 px, no background, no external request. Pinned by `tests/test_site.py` (the file, the config key,
the icon link and the copied file in every language's build); checked in a browser.

## DEC-152. Health status: `bot.health(window=…)` returns a frozen `HealthStatus`; the window follows the long poll — `active`

Stage 11 (the maintainer's re-plan of 2026-12-10/11): the pilot bot replaces its own `/health` (fed by wrapping
`get_updates`) with the library's. This entry fixes the status; the HTTP endpoint (`run_polling(health_port=…)`) is
the next item and adds its own part here.

**API.** `bot.health(*, window: float | None = None) -> HealthStatus` on `Bot` and `AsyncBot`, a plain method on both
(never awaited, like `stop_polling()`, DEC-046), defined once on the shared dispatcher and listed in `BOT_MEMBERS`.
Not a Bot API name, so no clash rule applies (ROADMAP "API rules" 1); `health` because the item, the endpoint
(`/health`) and the bot it replaces all say so. `HealthStatus` lives in a new public submodule `tgforge.health`
(DEC-033: the top level keeps only the clients), as `BroadcastReport` lives beside `broadcast`; the endpoint's code
joins it. A frozen `kw_only` dataclass (it is our value, not a Bot API type, so not a `msgspec.Struct`; equality and a
readable `repr` for tests and logs) with four fields:

- `running: bool` — `run_polling` is in its loop: set as the loop starts, cleared by `stop_polling()` at once (not
  when the graceful shutdown ends: a health check should see a stopping bot as not running) and when the loop ends for
  any reason (`Unauthorized`, `Conflict`, any other error raised, a handler's `KeyboardInterrupt`, a cancellation).
- `last_poll_at: datetime | None` — the wall time (aware, UTC) of the last answered `getUpdates` of the polling loop.
  A `datetime`, not a Unix number: it is for people and logs, and an aware UTC value cannot be misread as local time.
- `age: float | None` — seconds since that answer from `time.monotonic()` (a clock change does not move it), never
  negative; `None` before the first answer.
- `healthy: bool` — `running and age <= window`; false before the first answer.

**What counts.** Every `getUpdates` of the polling loop that is answered and used: an empty batch, a full one, a batch
of undecodable updates; never a failed one (network, `BadResponse`, 5xx, 429, which the loop retries), never the
confirming `getUpdates(limit=1)` of the shutdown, never an answer that arrives after `stop_polling()` (its updates are
left for the next run, DEC-047; `AsyncBot` abandons that request anyway, so both bots agree). The last answer is kept
after polling stops and across runs of `run_polling` on one bot: a restarted loop is healthy at once if the last
answer is recent, which is true. Webhooks have no status (Telegram pushes; nothing of ours to watch).

**Window.** Default `None` = `2 * (timeout + 30)` seconds, `timeout` being the long-poll timeout of the current or
last `run_polling` (10 before any): 80 s by default. Between two answers a healthy loop waits up to `timeout` (an empty
long poll) plus its backoff pause, at most 30 s (`_MAX_POLLING_DELAY`, DEC-062) after a few failures in a row; a window
below `timeout + 30` would flap on an ordinary network hiccup, twice that tolerates a second capped pause and still
reports a dead network within about a minute and a half. A `retry_after` beyond that makes it unhealthy, as it should
(the bot takes no updates). So does a pool whose workers are all busy (fetching waits for one, DEC-047): a bot stuck in
its handlers is not taking updates. An explicit `window` is any finite number > 0 (else `ValueError`; `bool` and
strings refused like the other numeric options); a smaller one than `timeout + 30` is the caller's choice, documented.

**Thread safety.** The state is a small `PollHealth` object (not exported) behind a `threading.Lock` on both bots:
written by the polling loop (a worker thread may call `stop_polling()` on `Bot`; on `AsyncBot` `stop_polling()` may come
from another thread) and read by `health()` from anywhere (a health server thread next). The lock covers assignments
only, never I/O or an await. The clocks (`tgforge.health._monotonic`, `_wall_clock`) are looked up at call time so
tests replace them with a fake clock, as `_album_clock` (DEC-089).

**Rejected.** An `async def health()` on `AsyncBot` (nothing to await; a sync health server thread could not call
it); a `health` property (it takes `window`); `last_poll_at` as a float (Bot API dates are ints, but this is not a Bot
API value and a float invites `time.localtime` mistakes); a fixed default window (wrong for `timeout=50`); counting
failed calls as "alive" (a bot that cannot reach Telegram is exactly what the check is for); a callback hook per poll
(the earlier "polling hook" gap item, covered by this read-side status).

**Endpoint (the next item of stage 11).** `run_polling(*, …, health_port: int | None = None, health_host: str =
"127.0.0.1", health_window: float | None = None)` on both bots; `health_` prefixes keep them apart from the polling
options (`timeout` is the long poll's, not the window) and group them in completion. Off by default (`None`): nothing
listens unless asked. `health_window` is passed to `health(window=…)` on every request, so its default follows the
running poll's `timeout` as `health()` does; it is checked like `window` up front. `health_port` is an int 0 … 65535
(`0`: the system picks a free port, as tests use; the address is logged at `INFO` on `tgforge.health`), `health_host`
a non-empty str. The code is the internal `tgforge._health_server` (DEC-124), reusing the request-line rule and the
linger of the webhook server (made module-public there, still internal).

- Served: exactly `GET /health` (the query string ignored, as for the webhook path): 200 `ok <age>\n` when healthy,
  else 503 `stale <age>\n`, the age in seconds with one decimal, `never` before the first answer; `text/plain`,
  `Cache-Control: no-store`, `Connection: close`, one request per connection. Any other path 404, another method on
  `/health` 405 with `Allow: GET` (`HEAD` included: probes use `GET`), a line that is not HTTP 400, a head over 4 KiB
  431; those answers have no body. The bodies are a few bytes and hold no token, no update, no chat id: only the
  word and the age, so the answer leaks nothing a probe should not see.
- Limits: the whole request head must arrive within 2 s (a total deadline, not per read: a client trickling bytes is
  dropped too), at most 16 connections at a time (more closed at once); no request is logged (only a `DEBUG` record
  of a failed connection), no traceback reaches stderr.
- `Bot`: a stdlib `ThreadingHTTPServer` subclass served by a daemon thread (`serve_forever`), a daemon thread per
  connection; `AsyncBot`: `asyncio.start_server` in the bot's loop, connection tasks cancelled at close. Both bind in
  `run_polling` after its options are checked and before the first `getUpdates`: a port in use raises `OSError`
  naming `host:port` (its `errno` kept, the original chained) and polling never starts. Closed in a `finally` once
  `run_polling` returns or raises (`stop_polling()`, `Unauthorized`, `Conflict`, Ctrl+C), after the graceful shutdown;
  during that shutdown it answers 503 (`running` is already false). Webhooks get none (no status to serve).

**Security.** The default host is loopback: only this machine reaches it. Inside a container a probe that is not the
container's own (`docker compose`'s `healthcheck` runs inside it, so loopback is enough there) needs `"0.0.0.0"` (or
`"::"`), which must be written out: `health_host=""`, which the socket layer reads as every interface, is refused with
a hint. Binding every interface exposes the endpoint to whatever reaches the host or the container network: the
answer is the word and the age only, but the port must never be published (`ports:`) or opened in a firewall; anyone
reaching it learns only whether the bot polls. No authentication: a token on a health URL would be one more secret
in probe configs, and the answer is not worth protecting beyond the bind.

**Tests.** On real loopback sockets, `127.0.0.1` port `0`, as `run_webhook`'s tests (the `no_network` guard covers
`httpx` and `urllib`, not loopback sockets; it is not widened for this), plus `answer()` driven without a socket.
Telegram stays an `httpx.MockTransport` that probes the endpoint before each scripted `getUpdates` answer, so the codes
and ages are checked at known moments of the fake clock; that the server is gone is checked by binding its port
again.

**Rejected.** A separate `bot.serve_health(port)` (one more lifecycle to get wrong; the endpoint belongs to polling);
a JSON body with `last_poll_at` and `running` (more than a probe needs, and a stable format to keep); `HEAD` support
(no probe needs it, and "exactly GET" is simpler to audit); `http.server.BaseHTTPRequestHandler` (it logs every request
to stderr and reads headers without a total deadline).

## DEC-153. The site also in Polish, at `/pl/` — `active`

The maintainer (2026-12-11): add a Polish version of the site. It is one more translated language under DEC-142, with
nothing changed in how translations work: `pl` is the third entry of `LANGUAGES` (`codegen.site`, and the copies in
`scripts/build_site.py` and `scripts/deploy_site.py`), `mkdocs.pl.yml` inherits `mkdocs.yml` like the other language
configs (`theme.language: pl`, the toggle names and `nav` labels in Polish), the English build excludes `/pl/`, the
switcher lists Polski after Русский, and every hand-written page has a translation in `docs/i18n/pl/`, by hand, with
its fingerprint line. The exception to DEC-004 now covers `docs/i18n/pl/` and the Polish labels of `mkdocs.pl.yml`.
An agent who changes the README or the guide updates all three translations in the same commit (root `AGENTS.md`).
The `docs` job checks `build/site/pl/index.html` and `<html lang="pl">`; nginx serves `/pl/` from the same `current`
with no change to the vhost (`docs/dev/DEPLOY.md`).

**Terms.** As for Ukrainian and Russian: translated from the English source; code, names in backticks, file names,
URLs and the library's own English messages stay as they are; a heading is translated, its anchor is the English one
(`## Routery { #routers }`); quotes „…”, dashes —. Polish:
- update → aktualizacja (update kind → typ aktualizacji); handler → handler (Latin, masculine); error handler →
  handler błędów; filter → filtr; dispatcher → dispatcher; router → router; middleware → middleware (masculine,
  indeclinable);
- shortcut → metoda-skrót at its first mention on a page, skrót after; convenience → udogodnienie; context → kontekst;
  state → stan; storage → magazyn (stanu); lock → blokada; worker → worker; background work → praca w tle (zadanie only
  for an asyncio task or a job);
- long polling, webhook, callback query, inline query, deep link, payload, rate limit, extra, pull request stay Latin;
  inline mode → tryb inline; inline keyboard → klawiatura inline; button → przycisk; keyboard → klawiatura;
  pagination → paginacja;
- the limiter → ogranicznik częstotliwości wysyłania; throttling → ograniczanie częstotliwości; retry → ponowienie;
  defaults → wartości domyślne („domyślnie” for "by default"); safe edits → bezpieczna edycja; album → album;
  broadcast → rozsyłka; download → pobieranie pliku (from Telegram); upload → wysyłanie pliku (to Telegram);
- AI agent → agent AI; guide → przewodnik; reference → dokumentacja referencyjna; example → przykład;
  raise → zgłaszać wyjątek; awaited → z `await`; keyword-only → przekazywane tylko po nazwie; release → wydanie;
  type hints → adnotacje typów; pyright strict → pyright w trybie strict;
- mental model → model działania; worker thread → wątek roboczy; flood wait → ograniczenie flood; error response →
  odpowiedź Telegrama z błędem, its text → komunikat o błędzie; bot member → atrybut bota; enum → wyliczenie;
  helper → funkcja pomocnicza (a class: klasa pomocnicza); payload of an update → zawartość aktualizacji.

**Rejected.** Translating from the Ukrainian or Russian text (errors would compound; English is the source the
fingerprints track); a separate Polish site or domain (the switcher and one build cover it).

## DEC-154. The site remembers the chosen language: one inline script, `localStorage` only — `active`

The maintainer (2026-12-11): opening `tgforge.riadov.app` always showed English, even after choosing another language.
He rejected analytics (GA4); DEC-139 and DEC-142 stay: no third party, no cookie, nothing sent anywhere. This is the
one exception to "no script of our own" in the theme override.

**How.** `docs/overrides/main.html` (the theme's `main.html`, `{% extends "base.html" %}`) appends one inline
`<script>` to the head's `site_meta` block, after the charset and before any stylesheet, so a redirect happens before
the page is drawn (no flash of English). It does two things:
- a click on a link of the language switcher (`a.md-select__link[hreflang]`, the links of
  `partials/alternate.html`, by event delegation on `document`) stores that link's `hreflang` under the
  `localStorage` key `tgforge.language`; choosing English removes the key, so English is the default again;
- on load, if a stored language is in the page's own table of targets, `location.replace()` goes there, keeping the
  `#anchor` (the translated pages keep the English anchors, DEC-142). The table is written by the template: on an
  English page with a canonical URL (every page but the 404 page) outside `extra.english_only` it is the switcher's
  own per-page links of the other languages (`alt.link ~ page.url`; such a page exists in every language, pinned by
  `tests/test_site.py`); on every other page it is empty.

So: nothing happens without a stored choice (the browser's language is never read); English-only pages (the
reference, the examples) and the 404 page never redirect; a translated page never redirects, so there is no loop;
`replace()` adds no history entry, so Back does not bounce. `localStorage` errors (storage disabled) are swallowed and
the site stays as it was. The key is global (not scoped by the theme's `__md_scope`, which differs per language
build). The script contains no URL, only site paths of the switcher; no `document.cookie`, no request, no
`navigator`.

**Rejected.** Redirecting by `navigator.language` or `Accept-Language` (the maintainer asked to remember a choice,
not guess one; a guess also hides English from people who want it); a cookie or an nginx rule (a cookie is sent to
the server on every request, and the deploy stays a static copy, DEC-138); a script in the switcher partial (it is in
the body, so English would flash before the redirect); reading the sitemap to know whether a page exists (a request,
and asynchronous); storing the language on every visit of a translated page (only an explicit pick counts).

Pinned by `tests/test_site.py` (the partial; the script once, before the stylesheets, on every built page of every
language, with the redirect table the switcher implies and no cookie). Checked in a browser on `build/site/` served
by `py -3 -m http.server`: pick Українська, open `/` → `/uk/`, `/testing/#mockbot` → `/uk/testing/#mockbot`;
`/reference/types/` and `/404.html` stay; pick English on `/uk/testing/` → the key is removed and `/` stays English.

## DEC-155. The publisher and the privacy note: a footer line and a page of the site's own, `docs/pages/about.md` — `active`

The maintainer (2026-12-11): the site names its publisher, with the legal details from riadov.systems, and says what
it does with visitors' data.

**The footer.** `copyright` of `mkdocs.yml`, which the theme shows on every page: "© Riadov Systems Vladyslav Riadov ·
support@riadov.systems · About this site", the email a `mailto:` link and the last part a link to the page below by
its site path (`/about/`). Each language config repeats the key (a scalar, so `INHERIT` would give the English one)
with its own path and label (`/uk/about/` "Про сайт", `/ru/about/` "О сайте", `/pl/about/` "O tej stronie"), the
label the page's `nav` title. The theme renders the value as HTML, unescaped (checked in the built pages); the link
is a site path because `copyright` is not Markdown, so the engine does not check it: `tests/test_site.py` pins the
line of every config and finds it once in every built page of every language.

**The page.** `about.md` ("About this site"): the publisher (Riadov Systems Vladyslav Riadov, ul. Jana Ostroroga
1a/28, 64-100 Leszno, Polska, NIP 6972395549, REGON 526790012, support@riadov.systems) and the privacy note, true to
the site as it is: no cookies, no analytics, no third-party requests (DEC-139); `localStorage` holds at most the
theme's colour scheme (the theme's `__palette`, written on every visit, even without a use of the toggle: checked in
a browser after clearing the storage) and the chosen language (`tgforge.language`, DEC-154, written only when one
is picked); nginx on the maintainer's server keeps standard access logs (its `main` format: IP
address, time, request, status and size, referrer, user agent), and the site is reached through Cloudflare's network
(the stack's Cloudflare Tunnel), which carries every request. No retention period is stated: that is the host's
policy, not the site's. The other storage keys of the theme (`__consent`, `__announce`, `__tabs`, `__outdated`,
`__source`) belong to features the site does not use (cookie consent, announcement bar, linked content tabs,
versioning, `repo_url`). A change to any of this (a new script, a stored key, a new host) changes the page in the
same commit.

**Where the page lives.** It is neither README text (the README is also the PyPI page) nor the guide, so the site gets
hand-written pages of its own: every `docs/pages/<page>.md` is the page `<page>.md` at the site root
(`codegen.site.PAGES_DIR`, `site_pages`), read by `python -m codegen` with the README and the guide and translated
like them (DEC-142, DEC-153): `docs/i18n/<lang>/about.md` by hand, with its fingerprint (`--source about.md`), its
headings' anchors the English ones. Its links are rewritten as the guide's: its own anchors only, `SITE_URL` links
relative. A name the README or the guide already gives a page is an error. `nav`: after "Versioning" in every
language (the reference stays last in English, as `tests/test_site.py` requires). `docs/site/` stays derived; the
sdist leaves out `docs/` already (DEC-141).

**Rejected.** A `## About this site` section of the README (it would be on GitHub and PyPI too, and change the
README's pages); a hand-written page under `docs/site/` (derived, DEC-139); a footer partial in `docs/overrides/`
(`copyright` is the theme's own place for this line, and each language config can translate it); a link to an
external Impressum on riadov.systems (a visitor should not need another site, and the details are short).

→ The privacy notice becomes a page of its own, `docs/pages/privacy.md`, linked from the footer: DEC-164.

## DEC-156. The error catalogue's sources: Client.cpp and td's `td/telegram` sources, one pin, fetched by hand — `active`

→ The daily job moves the pin to the newest commit and re-extracts: DEC-186.

→ The REST API calls carry a token when one is set, in the daily job its default token: DEC-199.

→ What is read from the sources, what is left out and the real counts: DEC-157.

Stage 11 (the maintainer, 2026-12-10/11): every error text the Bot API server can send gets a named class and a
hand-written hint. This entry fixes where the texts come from; the extraction rules, the naming and the hints are
the next items' entries. Extends DEC-020 / DEC-127, whose patterns were checked by hand against the same sources.

**The sources.** tdlib/telegram-bot-api `telegram-bot-api/Client.cpp` (its own texts, `fail_query(…)` and
`Status::Error(…)`, and `fail_query_with_error`, which maps td's codes to 400 / 403 and adds the `Bad Request: ` /
`Forbidden: ` prefix, DEC-127) and every `td/telegram/*.cpp` and `td/telegram/files/*.cpp` of tdlib/td
(`Status::Error(…)`, `promise.set_error(…)`, renamed MTProto codes, the UPPER_CASE MTProto codes compared against).
`files/` is taken beside the backlog's `td/telegram/*.cpp` because it holds the `file_id` and upload errors
("Invalid file identifier", "Wrong remote file identifier specified: …"); the other subdirectories, `net/` (the MTProto
transport) and `logevent/` (the local database), hold no answer a bot method gets.
The td commit is the one the telegram-bot-api commit's `td` submodule points to, so **one pin covers both**: the
server built from that commit runs exactly that td.

**The pin: `spec/error_sources.json`.** `{repository, commit, submodules: {td: {repository, commit}}, files}`;
`files` maps each path, relative to a checkout of telegram-bot-api with its submodule (`telegram-bot-api/Client.cpp`,
`td/td/telegram/MessagesManager.cpp`), to its SHA-256; sorted keys, two-space JSON, LF. At 10.5: telegram-bot-api
`5df614c` ("Update version to 10.5."), td `f10611e`, 367 files (Client.cpp, 344 + 22 td files, about 14 MB).

**The fetcher: `codegen/fetch_errors.py`**, like `fetch_docs.py` (DEC-005): stdlib `urllib`, `https` to
`raw.githubusercontent.com` / `api.github.com` only, no token, run by hand (and by the daily job, a later item), never
by `python -m codegen` and never in tests (the `no_network` guard refuses it; tests pass a fake opener). `python -m
codegen.fetch_errors` downloads the pinned files into `build/error_sources/` (ignored by git, the checkout layout),
keeps a file already there with the pinned digest, and fails naming the file on a mismatch without writing it; `--pin
COMMIT` (a full hash only, no branch names: the pin says exactly what was read) asks the GitHub REST API for the
submodule commit (`contents/td?ref=`) and lists `td/telegram` and `files/` by walking the git tree one level at a time
(five small unauthenticated calls, far under the limit of 60 an hour; a `truncated` listing fails), then downloads and
hashes every file and rewrites the pin. The sources are never committed (about 14 MB of another project's code); the pin
and, from the next item, the extracted `spec/bot_api_errors.json` are. Tests read trimmed excerpts under
`tests/fixtures/error_sources/` (the same layout, the license header kept, each excerpt marked with its line range at
the pinned commit): `fail_query_with_error` and the DEC-127 source texts, for this item's fetch tests and the
extractor's table tests.

**The measured size (raw scan of the pinned sources, before the next item's inclusion rules).** 2245 distinct
literal texts in 163 files: Client.cpp 240 (about 110 of them request parsing: "Can't parse … JSON object",
"… is empty", "… must be …"), MessagesManager 279, LinkManager 105, GroupCallManager 86, ChatManager 85,
MessageContent 82, DialogParticipantManager 74, StickersManager 69, NotificationManager 68, DialogManager 66,
UserManager 65, FileManager 60, StoryManager 53, MessageQueryManager 52, …; plus 123 UPPER_CASE MTProto codes
compared against. About 735 are only in files a bot never reaches (authorization, secret chats, calls, group calls,
notifications, language packs, passport storage, chat folders, TON wallet, quick replies, internal links, …), which
leaves about 1510 in the bot's files; by area (file, then words of the text): chats and members 368, messages 288,
media and files 258, business/gifts/stories 134, inline/callbacks/web apps 126, stickers 107, payments 87, the rest
83, forum topics 59.
The mixed files (MessagesManager, ChatManager, UserManager, …) also hold user-only paths, so the catalogue will be
smaller, roughly 800–1000 texts. **The hint batches are re-split** in BACKLOG on that basis: about 0.6 of each
area's upper bound survives (800–1000 of about 1510), and every area gets enough batches that none should pass about
60 hints: chats and members 4 (368 → about 220), messages 3 (288 → about 175), media and files 3 (258 → about 155),
business/gifts/stories, inline/callbacks/web apps and stickers 2 each (about 80, 76, 64), payments, the rest and
forum topics 1 each (about 52, 50, 35); Client.cpp's request-parsing texts, all reachable, get 2 batches of their own
(about 110). Once the extraction item writes the real counts, a batch under about 30 may be merged with its
neighbour and a batch over about 60 is split, both without a new DEC.

**Rejected.** Committing the sources (size, another project's code in the repository, a diff nobody reviews); a git
clone with submodules (needs git and a few hundred MB for 367 files); every td file, `.h` included (no error texts sent
to a bot); scraping github.com's HTML for the submodule commit (the REST API answer is stable JSON); a token (not
needed for five calls a day, and one more secret in CI); a branch name in the pin (moves without a diff).

## DEC-157. The error catalogue's extraction: the sending forms, the code as sent, reachability from a request — `active`

→ The names of the entries and the pairs a hand-named error matches (`MessageIdInvalid` and
`REPLY_MESSAGE_ID_INVALID`): DEC-185. A field name left to its default in `Client.h`, or passed on from a caller's own
parameter, is read since DEC-197.

Stage 11 item "Error catalogue: extraction". `codegen/errors_catalogue.py` reads the sources pinned by DEC-156 from
`build/error_sources/` and writes the committed `spec/bot_api_errors.json`; like `codegen.parser` it runs by hand
(`python -m codegen.errors_catalogue`, about 7 s) and later in the daily job, never in `python -m codegen` (the
sources are not committed). The scanner is a small C++ reader of its own, not a parser: comments, literals and
preprocessor lines blanked, braces counted into blocks classified by the text before them (namespace, class,
function, lambda, `if`, other control); a lambda belongs to the function it is written in.

**The file.** `{sources: {repository, commit, submodules}, errors: [...]}` (the pin's commits), each error
`{area, error_code, pattern, [mtproto: true], sources, texts}`: the HTTP code a bot gets, the lower-case pattern
(DEC-020 matching, the identity of the entry with the code), the places (`path:line` at the pin, the paths of the
pin file), the texts as sent with `…` for a part built at run time, `mtproto` when the text is an UPPER_CASE MTProto
code. Sorted by code and pattern, sources by path and line, two-space JSON, LF: two runs give equal bytes. Texts that
differ only in case share one entry (the pattern is lower-case).

**What is read.** The literal message of `Status::Error(code, …)`, `promise.set_error(code, …)`, `make_error(code,
…)` (SynchronousRequests: `parseTextEntities`, where "Can't parse entities: …" comes from), `send_error_raw(id, code,
…)` (also in Requests.cpp's macros) and, in Client.cpp, `fail_query(code, …)` (its own final code and text),
`fail_query_with_error(query, code, …)` (its fourth argument, the default message, when given) and
`fail_query_conflict(…)`. A message given as a variable is read where the function sets it from literals
(`message = "Conflict: terminated by other getUpdates request; …"`). A message built with `PSLICE() << …` keeps its
literal parts; when its one built part is a parameter of its function, it is read once per string literal the calls
of that function in the same file pass for it (`PSLICE() << message_type << " not found"` in `check_message` →
"message to edit not found", "message to delete not found", "message to pin not found", …), the placeholder form kept
only when a call passes something else. With more built parts, the first that is a parameter is substituted and the
others stay `…` (review round 1: `get_array` / `get_array_generic`'s `"Can't parse " << class_name << ": " <<
r_item.error().message()` → "Can't parse BotCommand: …", "Can't parse KeyboardButton: …", "Can't parse InputSticker:
…", …, matched by "can't parse botcommand"; a call with template arguments, `get_array_generic<T>(…)`, counts). Not
expanded (until DEC-197): a parameter the callers leave to its default, declared in `Client.h`, which is not fetched
(`get_message_ids(query, 100)`: "Can't parse … JSON object" stays out as "core too short"; the field name is not
guessed). The renames: an `if (error_message == "CODE" …) { [error_code = N;]
error_message = "text"; }` branch gives its texts with its code, Client.cpp's (in `fail_query_with_error`, also its
`PSTRING() << "TAG" << error_message.substr(4)` → `TAG_INVALID`, `CUSTOM_TITLE_INVALID`, …) and td's
(MessageQueryManager's send errors: "Message is too long", 403 "Bot can't initiate conversation with a user", …).
The raw MTProto codes: every UPPER_CASE string with an underscore compared with `==` / `!=` (a `begins_with` prefix is
not a code), as 400.

**The code and the text as sent** (Client.cpp's `fail_query_with_error`, DEC-127): td's 400 and 403 stay, its 404 is
sent as 400, an UPPER_CASE text of a 403 as 400; Client.cpp's renames apply (and a code they rename never reaches a
bot raw); the prefix (`Bad Request: `, `Forbidden: `, `Not Found: `, `Conflict: `) is added unless the text has it,
with the first letter lower-cased unless the second is `_` or upper case. Client.cpp's own `fail_query` texts are
sent as written.

**The pattern.** A literal text is its own pattern, lower-cased, without the prefix. A built text is matched by its
first literal part when it has at least 3 words (stripped of edge punctuation: "wrong remote file identifier
specified", "can't parse entities", "inline keyboard button"), else by its longest literal part with 3 words. Left out
with a shorter core ("core too short", 10 sites): `"Can't parse " << field << " JSON object"`, `"Bad Request: " <<
error_message`, `'type "' << type << '" is unsupported'`, … — a two-word core ("can't parse", "not found") would
match every text of a family under one hint; the literal texts of those families have entries of their own (the `get_message_ids` family
excepted, above). A literal
text under 2 words or 10 characters ("Not Found", "Unsupported") is left out as too generic, an MTProto code never.

**What a bot cannot get, left out** (each rule tested on recorded excerpts or on small sources in the test):

- *Codes.* td's codes other than 400 / 403 / 404: 0 and negative (local states of the file loaders and parsers, and
  inner messages Client.cpp wraps into a 400 text, "media not found" inside "Can't parse InputMedia: …"), 200 (local
  results), 401 (authorization), 406 (requests td drops itself), 429 (`retry_after`, `TooManyRequests`), 5xx (server
  failures: `ServerError`, one class and one retry hint for all); Client.cpp's own 500.
- *Files* (`USER_ONLY_FILES`, 136 names, each a pinned file): authorization and the account, secret chats and
  calls, notifications, the TDLib client itself (`Td.cpp`: its parameters, which the server sets), its options and
  local databases, and the features of user accounts only (Passport storage, chat folders, quick replies, internal
  links, attachment menu, saved messages, wallpapers and themes, sponsored messages, statistics, recommendations, TON
  wallets, …). The categories of DEC-156's measure, as file names.
- *Branches.* A text inside `if (!td_->auth_manager_->is_bot()) { … }` ("user-only branch"), and every text of a
  function after a statement of its own body that stops bots: `if (td_->auth_manager_->is_bot()) { return … }`,
  `CHECK_IS_USER()`, `CHECK(!…is_bot())` ("function rejects bots", the guard's text included); in a macro, the same
  conditions on its own lines (`CHECK_IS_USER_OR_BUSINESS`: Client.cpp sends those requests with a business
  connection). A local `is_bot` counts only in a function that sets it from `td_->auth_manager_->is_bot()`; elsewhere
  it may be another user's flag.
- *Reachability* ("not reached from a request", the rule that removes most of the mixed files' user paths). The roots:
  every function of Client.cpp, and `Requests::on_request` / `SynchronousRequests::do_request` of each `td_api`
  request Client.cpp makes (`make_object<td_api::X>`), except its own start-up requests (`setTdlibParameters`,
  `checkAuthenticationBotToken`, `getOption`) and its authorization functions (`Client::log_out`,
  `Client::on_update_authorization_state`, whose texts are no answer to a method). From a function: every function
  named with its class (`Class::name`, `&Class::name` given to `send_closure`), every function of a name it calls
  when at most `MAX_NAME_DEFINITIONS` (10) functions have that name, and the methods written in the body of a class of
  the sources (the query and request classes) where it names the class (`create_handler<SendMessageQuery>`). The
  names defined everywhere (`send`, `on_result`, `on_error`, `do_run`, `parse`, `store`) are not followed by name:
  followed, they connect every file to every other; their classes are reached by name instead. The result is stable
  around the limit (1023 entries at 3, 1030 at 10, 1037 at 100, 1068 with no limit, before the secret-chat rule) and
  over-approximates:
  a call by name may reach a function of the same name a bot never runs, so some user paths stay (the hints of those
  are short), but nothing a request reaches is dropped.
- *Secret chats.* A text about secret chats, wherever it is: a bot has none, and the Bot API cannot name one.

**The named errors (DEC-020 / DEC-127).** `match_named` gives each of the 38 named errors of `spec/overrides.yaml`
the entries whose texts the lookup gives it (the longest matching pattern of the code). Every one has entries except
`ButtonDataInvalid` and `ChatAdminRequired`: raw MTProto codes no source compares against, kept as they are (DEC-127).
`MessageIdInvalid` (`message_id_invalid`) matches the entry of `REPLY_MESSAGE_ID_INVALID`, a substring; the naming item
settles such pairs. The extractor does not read the overrides; `tests/test_errors_catalogue.py` checks the matching on
the committed file.

**The real counts at 10.5** (`5df614c` / td `f10611e`): 1036 entries (1019 with code 400, 12 with 403, 1 with 404, 4
with 409; 60 MTProto codes), against DEC-156's estimate of 800–1000. By area: messages 163, media and files 150,
chats and members 180, forum topics 23, payments and Stars 41, stickers 41, inline/callbacks/web apps 69,
business/gifts/stories 55, request parsing of Client.cpp 246 (its functions returning `td::Result` / `td::Status`,
templates included;
DEC-156 counted only the "Can't parse" / "is empty" / "must be" families, about 110, and the parameter expansion adds
the texts per field and per class), bot settings/webhooks/misc 68. Left out: 1362 sites in user-only files, 1010 not reached, 164
in branches and functions that stop bots, 205 by code, 30 renamed by Client.cpp, 14 about secret chats, 11 with no
usable core. The area of a text: Client.cpp's request parsers → request parsing; a td file by the start of its name
(`FILE_AREAS`: `Sticker…` → stickers, `ForumTopic…` → forum topics, …); the mixed files (MessagesManager,
MessageQueryManager, MessageContent, ChatManager, DialogManager, UserManager, Requests, …) and the rest by the words of
the text and its function (`WORD_AREAS`, first match wins); an entry takes the area most of its sources give.

**The hint batches, re-split by DEC-156's rule** (under about 30 merged with a neighbour, over about 60 split, no new
DEC): messages 3 (about 54 each), media 3 (about 50), chats and members 4 with forum topics (23) merged into 3b (203,
about 51 each), payments 1 (41), stickers 1 (41, 6a and 6b merged), inline/callbacks/web apps 2 (about 35), business
1 (55, 8a and 8b merged), the rest 2 (68: 9a, 9b), request parsing 5 (246: 10a–10e, about 49). The batches within an
area go by subject, as BACKLOG names them; the counts per batch are the area's divided, not a classification.

**Rejected.** A real C++ parser (libclang: a native dependency for one codegen step, and td's sources need its build
for headers); every text of the bot's files without reachability (1389 entries, about 380 of them in functions no
request reaches); following every class named, the managers' too (`MessagesManager` named anywhere reached all of
it: about 1360 entries); reachability as the only
rule (the guarded functions and `!is_bot` branches are in reached functions); reading the overrides in the extractor
(the catalogue is derived from the sources only; the naming item joins them); a field per batch in the JSON (the
batches are a plan of the backlog, the area is a fact of the source).

## DEC-158. `uv run --locked` in the workflows: the flag on every project command, `uv build` and `--no-project` unchanged — `active`

Stage 11 item "Audit: `uv run --locked`". A `uv run` of the project resolves and, when `pyproject.toml` and `uv.lock`
disagree, silently rewrites the lock in the runner; CI then tests dependencies no commit contains. Every
`uv run --group …` of `ci.yml`, `update.yml` and `release.yml` now reads `uv run --locked --group …`: a stale
`uv.lock` fails the job with uv's own message ("The lockfile at `uv.lock` needs to be updated"), and `uv lock` is the fix.

**The form: the flag, not `UV_LOCKED: "1"`.** One form everywhere, visible on the line that runs (a reader of a step sees
it, the test greps the line), and it does not reach `uvx twine` or the `--no-project` call of `release.yml`, which use no
lock. The environment variable would apply to every uv call of the job, present and future, but silently.

**Unchanged.** `uv run --no-project python -c …` (reads `pyproject.toml` with `tomllib`, uses no project environment);
`uvx twine==7.0.0` (a tool, pinned by itself); `uv build` (uv 0.13 has no `--locked` for it: it builds in an isolated
environment from the sdist and the build requirements of `pyproject.toml`, never from `uv.lock`; the tests before it
already ran `--locked`). `python -m codegen.update` does not edit `pyproject.toml` or `uv.lock` (it rewrites the spec and
derived files only), so no step of `update.yml` fails under `--locked`; the release commit already runs `uv lock` after
`codegen.changelog release` (the project version is in the lock), so the tag's lock is current.

`tests/test_workflows.py` fails on a project `uv run` without `--locked` (or `--no-project`) in any workflow.
`AGENTS.md` and `docs/dev/UPDATING.md` say: after a dependency change run `uv lock` and commit it.

The deploy script's `BUILD_COMMAND` (`scripts/deploy_site.py`) carries `--locked` too, as it must equal the docs job's command (DEC-142).

## DEC-159. The webhook server against slow connections: 150 per client address, 5 s for the head, one warning a minute — `active`

Stage 11 item "Audit: webhook against slow connections". Amends DEC-065 ("Connection limit", the deadlines of `Bot` and
`AsyncBot`). Before it, each server kept 200 connections (`_MAX_CONNECTIONS`) and a connection could hold its slot for the
10 s request deadline plus 1 s of linger, so one client opening slow connections again and again kept Telegram out of a
server bound to all interfaces without a proxy.

**A cap per client address: 150** (`_MAX_PER_ADDRESS`, private), under the total of 200, which stays. It leaves
headroom over Telegram's largest `max_connections` (100) rather than matching it: a slot is given back only after the
linger (up to 1 s) and the end of the connection's thread or task, while Telegram counts the connection free as soon as
it has read the answer, so at 100 its next connection under full load could be refused (and the update delayed by a
retry). Behind a reverse proxy every connection comes from one address (usually `127.0.0.1`), so Telegram's connections
share the cap with health checks and whatever else the proxy forwards: 50 slots over Telegram's 100 for both. One
client then takes three quarters of the server at most; the other 50 slots stay for everyone else. (Review round 1
raised it from 100.)
The address counted is the client's IPv4 address (an IPv4-mapped IPv6 one as its IPv4 address, for a dual-stack bind) or
the `/64` of an IPv6 one, as one host is usually given a whole `/64` and could otherwise use a new address per
connection; anything else (no address) counts as one key. Both servers share one private class, `Slots` (a lock, the
total and a count per address), so they count alike: `Bot` takes a slot in `process_request` (the client address of
`socketserver`) instead of the former semaphore, `AsyncBot` in `serve_connection` (the writer's `peername`) instead of
counting its tasks; a connection over either limit is closed at once, without an answer, before a thread or a task reads
it, as before.

**The head deadline: 5 s** (`HEAD_TIMEOUT`) for the request line and headers, inside the 10 s for the whole request
(`REQUEST_TIMEOUT`, unchanged, as a body of up to 1 MiB may still need it). Telegram sends a head in one packet;
5 s leaves room for a TLS handshake (included on `Bot`, where the deadline starts at the accept, as before) across the
world. A slow-head client is then cut off after 5 s instead of 10. `Bot` runs a second timer that `serve` cancels once
the head is read; `AsyncBot` reads under `asyncio.timeout_at` and reschedules it to the request deadline after the head.
`AsyncBot`'s `ssl_handshake_timeout` (the handshake happens before `serve_connection` runs) is the head deadline too.
Not lowered: the linger (1 s, needed for the answer to arrive, DEC-065).

**The warning.** A server whose total is full logs one `WARNING` on `tgforge.webhook` ("all 200 connections are taken,
new ones are closed; a port open to the internet belongs behind a reverse proxy"), then at most one a minute
(`_FULL_WARNING_INTERVAL`); the other refusals stay `DEBUG`, as does a refusal by the cap per address (expected under a
flood from one client, and a record each would itself be a flood). Only the total warns: that is the moment Telegram
can be kept out.

**Not done.** No new keyword of `run_webhook` for these numbers (DEC-065 left limits for later, if asked); no limit on the
rate of new connections (a proxy's job). The README "Webhook" section and the guide say an exposed port belongs behind
a reverse proxy: these limits make a flood cheaper to survive, not harmless.

Verified by loopback tests on both servers (`tests/test_run_webhook.py`): a second connection of `127.0.0.1` over the
cap closed while one from `127.0.0.2` is served (driven through `Slots` without a socket where `127.0.0.2` cannot be
used), a head sent byte by byte dropped at the head deadline, a quick head with a slow body still answered 200, the
warning once for three refusals; and `client_key` / `Slots` table tests.

→ Amended by DEC-183: `Bot`'s deadlines are the connection thread's own socket timeouts, no timer threads.

## DEC-160. `AsyncBot` reads uploads in a worker thread (`asyncio.to_thread`), whole, once per request — `active`

Stage 11 item "Audit: `AsyncBot` reads uploads off the event loop". Amends DEC-025 ("When files are read"). Before it,
`_BotCore._request` read every `InputFile` while building the request, which on `AsyncBot` ran in the event loop: a
large file, a slow disk or network share, or a stream whose `read()` waits blocked every other task (polling, other
handlers, the webhook server) for as long as the read took.

**Where.** `_BotCore._request` no longer reads: it returns the request and, for a multipart one, its `_Attachments`.
`_Attachments.read()` reads each `InputFile` object once (by `id`, as before) and `parts(contents)` builds the multipart
parts from that. `Bot._call` calls `read()` in its own thread, unchanged in effect. `AsyncBot._call` runs it through
`asyncio.to_thread` (one worker-thread call for all files of the request, in the default executor, the context copied
as `to_thread` does), unless every file is `bytes` already (`InputFile._in_memory`): then it reads in the loop, as there
is nothing to wait for and no thread is worth starting.

**What stays.** Files are still read once, when the request is built, before the rate limiter's pause and the first
attempt, so every retry (connect, flood) sends the same body byte for byte (DEC-025, DEC-045, DEC-061, DEC-085). A stream
is still read from its position to the end and never closed. Contents are still read whole into memory: streaming an
upload to `httpx` is not in scope (DEC-025's reasons stand: a known body length, identical retries, `httpx` seeking a
file to 0); this item only moves the read off the loop. Errors of the read (`OSError`, the `TypeError` of a `read()`
returning `str`) are raised from the call as before.

**Cancellation.** A call cancelled while the worker thread reads does not stop the read: a thread cannot be interrupted,
so it finishes and its result is dropped; the stream is left wherever `read()` left it. As with any cancelled upload,
the caller should not reuse a half-sent stream.

**Rejected.** `loop.run_in_executor` with a private executor (a thread pool to own and shut down, for what the default
executor already does); reading each file in its own `to_thread` call (more thread hops, no gain: they are read one
after another anyway); reading in a thread always, `bytes` included (a thread hop for a copy that is already done);
async file I/O libraries (a dependency, and a user's stream has a blocking `read()` anyway).

Verified by tests on `AsyncBot` over `httpx.MockTransport` (`tests/test_input_file.py`): a stream whose `read()` waits
on a `threading.Event` set by another task of the same loop (the call completes, so the loop was free), `read()` run in
a thread other than the loop's, a path / stream / `bytes` file used twice in one request and sent again after a 429
read once (`bytes` in the loop), the two bodies equal; the existing upload tests unchanged.

## DEC-161. Argument order: the target first, then the content, the rest keyword-only; by names, not required flags — `active`

Maintainer decision (2026-12-11), from the external audit of 2026-12-11 ("`send_message(text, chat_id=...)` goes against
the habit of models and of other libraries; the order depends on what Telegram marks required, so it can change with a
new Bot API version"). Replaces DEC-051 and ROADMAP "API rules" 2 ("required parameters first"); amends DEC-034 (the
parameters of a shortcut after its object). Bot API 10.5 made `sendMessage.chat_id` optional (an ephemeral reply to a
callback query has no `chat_id`), which turned `bot.send_message(chat_id, text)` into `bot.send_message(text,
chat_id=...)`: exactly the drift the old rule allowed.

**Rule.** Every generated Bot API method takes, positionally and in this order, its *address part*, then its *content
part*; every other parameter is keyword-only (after `*`). Which parameter belongs to which part is decided by its name
and the method's name, never by Telegram's `required` flag, so a flag change never moves an argument; the target comes
first as in pyTelegramBotAPI and python-telegram-bot (`bot.send_message(chat_id, text)`, `bot.ban_chat_member(chat_id,
user_id)`).
- *Address part*: the parameters named `chat_id`, `from_chat_id`, `user_id`, `receiver_user_id`, `message_id`,
  `message_ids`, `ephemeral_message_id`, and any name ending in `_query_id` (`callback_query_id`, `inline_query_id`,
  `shipping_query_id`, `pre_checkout_query_id`, `web_app_query_id`, …), in the method's spec order
  (`forward_message(chat_id, from_chat_id, message_id)`, `edit_ephemeral_message_text(chat_id, receiver_user_id,
  ephemeral_message_id, text)`); also `message_thread_id` in the forum-topic methods (names containing `ForumTopic`),
  and `business_connection_id` in a method that has neither `chat_id` nor `user_id` (the business-account methods,
  `post_story`, `transfer_gift`, …). `inline_message_id` is never positional: it is the alternative to `chat_id` +
  `message_id`, given by keyword (`bot.edit_message_text(inline_message_id=..., text="...")`).
- *Content part*: the parameter named by the method name's trailing words, longest match first (`sendPhoto` → `photo`,
  `sendVideoNote` → `video_note`, `sendRichMessage` → `rich_message`, `editMessageCaption` → `caption`,
  `editMessageReplyMarkup` → `reply_markup`, `setChatTitle` → `title`, `setMyCommands` → `commands`, `sendChatAction` →
  `action`); for a method ending in `Message` or `Text` with no such parameter, `text` (`sendMessage`,
  `editMessageText`, `editEphemeralMessageText`). None otherwise.
- *Exceptions*: `positional:` in `spec/overrides.yaml`, method → the full ordered list of positional names (for instance
  `sendLocation: [chat_id, latitude, longitude]`, `sendPoll: [chat_id, question, options]`, `sendMessageDraft: [chat_id,
  draft_id, text]`). The generator checks every name exists, no name twice, and that an override differs from what the
  rule gives (a redundant one fails, so the table stays the list of real exceptions). The implementing item goes through
  all 194 methods and adds an override wherever the rule's result reads badly; the whole computed table is pinned by a
  test, so every later change to it is a reviewed diff.

**Types and defaults.** A positional parameter the spec marks optional is typed `X | None`; it has the default `None`
only when every positional parameter after it has one too, otherwise it has no default (it must be passed, `None`
allowed). So `bot.send_message(123, "hi")` type checks, the ephemeral reply is `bot.send_message(None, "hi",
ephemeral_message_parameters=...)` (or all by keyword), `bot.edit_message_text(chat_id, message_id, "new")`
and `bot.edit_message_text(inline_message_id=..., text="new")` both work (all three positional parameters of an edit are
optional, so all have defaults). A keyword-only parameter has no default when required, `= None` otherwise. No extra
overloads for the alternatives: one signature per method, plus the existing `split=` overloads (DEC-088), which repeat
the same positional part. Rejected: overloads per alternative address (`(chat_id, text)` / `(*, text,
ephemeral_message_parameters)`): they double the `split=` overloads and give an agent several signatures to choose from
for one call.

**Shortcuts** (amends DEC-034, DEC-051). The object stays first and positional-only and replaces the address part it
fills; then the underlying method's content part not filled by the object, positional; the rest keyword-only
(`bot.reply_to(message, "text")`, `bot.edit_text(message, "new")`, `bot.answer_callback(callback_query, text="Done")`:
`answerCallbackQuery` has no content part).

**Upgrades.** Telegram's new optional parameters, inserted anywhere, never become positional unless named as above, so
DEC-051's reason (an inserted parameter shifting a positional call) still holds. A new parameter with an address or
content name in an existing method would move positions: `codegen.update` (the daily job, DEC-146) compares the computed
positional lists of the old and new spec and fails the run's check naming the method, so the maintainer pins the old
list with an override in the update PR; a new method gets its list from the rule (and an override if it reads badly).

**No transition.** tgforge is alpha and the maintainer is its only user: the old order breaks without a
`DeprecationWarning` or a shim, an exception to DEC-002's deprecation period for this one change, marked by one line
under `## Unreleased` of `CHANGELOG.md` (a breaking change: positional calls written for 10.5.0 bind to other
parameters). `bot.call(...)` (keywords only) is unaffected.

**Rejected.** Keeping DEC-051 (models and people write `send_message(chat_id, text)` first, and the order changed with
Bot API 10.5 already); required flags as the source of the order (the drift above); a hand-written positional list for
every method (194 entries kept by hand for what a name rule gets right in most cases); only `chat_id` moved first (the
edit, member and answer methods would keep the old inconsistency).

→ The review of all 194 methods, the counts and two refinements (a shortcut's positional part): DEC-172.
→ Amended by DEC-173: content before an alternative address (the edits), answers and required content positional.
→ Rendered by DEC-174: the signatures, the generated examples, the update check, every call site.

## DEC-162. Sync and async from one source: sans-IO helpers, the async runtime hand-written, the sync one generated — `active`

Maintainer decision (2026-12-11), from the external audit ("~1000+ lines exist in two near-identical sync / async
copies; every fix must be made twice"; `dispatcher.py` 2610 lines, `bot.py` 2029). Amends DEC-031 (one API on both bots,
still true) and DEC-120 (a new derived directory). Done in stage 11, before release 10.5.1; behaviour does not change,
and the existing tests that run on both `Bot` and `AsyncBot` are the safety net.

**Step 1: sans-IO.** Every piece of runtime logic that does no I/O (no socket, no HTTP call, no sleep or wait, no thread
or task) moves into shared private modules under `src/tgforge/_core/`, written once and used by both flavours: building
a request and its attachments, the timeouts, decoding the envelope and the result, the retry decision (a pure function
from the answer and the attempt to "result / retry after N s / raise"), the rate limiter's bookkeeping (when the next
request may go, not the wait), the polling offset, backoff and batch handling, the handler registry and the registration
checks, filter evaluation where it is synchronous, context building, album grouping, the update-id window, and the HTTP
head parsing and answers of the webhook and health servers. Each flavour keeps only the calls that wait.

**Step 2: one async source.** The remaining runtime (request and retry, downloads, broadcast, the dispatch chain, the
polling loop, workers, the webhook and health servers, shutdown, state handles and sessions, the mock bots' cores) is
hand-written only as async code under `src/tgforge/_async/`, and its sync version under `src/tgforge/_sync/` is
generated from it: async → sync is the reliable direction (removing `async` / `await` is mechanical, adding them is
not). The few primitives that genuinely differ (an event, a lock, a stoppable sleep, starting a worker, a listening
socket and a connection's reader / writer, running a blocking call) are a pair of small hand-written modules with the
same names, `src/tgforge/_io/aio.py` (over `asyncio`) and `src/tgforge/_io/sync.py` (over `threading`, `socket`,
`socketserver`), the pattern httpcore uses; the rewriter maps the one to the other. A test checks the two export the
same names with the same signatures (minus `async`). These two are the only parallel hand-written runtime code. The
public classes stay where users import them (`tgforge.Bot`, `tgforge.AsyncBot`, `tgforge.testing`), assembled from
`_sync` / `_async` and the generated mixins.

**The rewriter: our own, `codegen/unasync.py`.** A `tokenize`-based rewriter of the standard library (comments and
layout kept): it drops `async` before `def` / `with` / `for` and every `await`, renames by one table (`AsyncBot` →
`Bot`, `AsyncDispatcher` → `SyncDispatcher`, `AsyncMockBot` → `MockBot`, `__aenter__` → `__enter__`, `__aexit__` →
`__exit__`, `__aiter__` → `__iter__`, `__anext__` → `__next__`, `StopAsyncIteration` → `StopIteration`, `AsyncIterator`
→ `Iterator`, `tgforge._io.aio` → `tgforge._io.sync`, `tgforge._async` → `tgforge._sync`, …) and fails on any `asyncio`
name left in the output, so a missing table entry is loud. Each output file starts with a line saying it is generated
from `src/tgforge/_async/<file>` by `python -m codegen` and must not be edited; the output is then formatted by `ruff
format` (ruff pinned to one version in `pyproject.toml`, so the bytes are the same everywhere). One entry in `STEPS`,
before the docs steps (they import the package). The files are derived (DEC-120): never edited by hand, the CI diff
check covers them, pyright strict covers them (`src` is strict). Rejected: the `unasync` package (the same token
approach, but a new dependency for about a hundred lines whose real content is our own rename table); an `ast` rewriter
(`ast.unparse` drops comments and changes the layout); generating async from sync (adding `await` needs to know which
calls are coroutines); keeping two hand-written copies (the audit's finding).

**Modules.** `dispatcher.py` and `bot.py` are split along the same lines into cohesive modules (the registry and checks,
the dispatch chain, albums, polling, workers, webhook, the request core, the rate limiter, downloads, broadcasts), none
of them a catch-all; the private names tests import are updated with them. The repository's `AGENTS.md` says where the
runtime lives and that `_sync/` is generated.

**Order.** Sans-IO first (each step leaves both flavours hand-written and the suite green), then the rewriter on a small
module as its proof, then the runtime module by module from the leaves up (state, request core, dispatch chain, polling
and workers, the servers), then the split's last pieces and the docs. Each item leaves the suite green on both bots with
no test changed in what it asserts.

Amended by DEC-178: the rewriter's rules, its table and the first `_io` primitives, from the state layer.

Amended by DEC-180: the request core from one source, the rewriter's `Awaitable[X]` rule and unused-import removal.

Amended by DEC-181: the dispatch chain from one source, `ContextSlot` in `_core`, two more `_io` primitives.

Amended by DEC-182: polling, its workers, the album timer, background work and the shutdown from one source.

Amended by DEC-183: the webhook and health servers from one source over the `_io` pair's `listen` / `Server` /
`Connection`.

Amended by DEC-184: the final module map, the mock bots and the redis storages from one source, the twin check.

## DEC-163. Docs size: a short README, the reference on site pages, `llms.txt` a table of contents of per-topic files — `active`

Maintainer decision (2026-12-11), from the external audit ("the README at 940 lines has become a reference; no install
section and no complete bot in 10 lines; `TOKEN` never defined; `run_polling()` first at line ~410"; "`llms-full.txt` is
~100k tokens, with nothing between it and the short index"). Amends DEC-118 / DEC-134 (the llms files), DEC-139 /
DEC-142 (where the site's README pages come from) and DEC-155 (hand-written site pages); replaces the planned
`llms-medium.txt` of the stage 11 audit item "a middle llms file".

**The README** (also the PyPI page) becomes a front page: the title and one-paragraph intro, the status note (alpha, and
what `X.Y.Z` means, from the item "README stale lines and the version"), **Install** (`pip install tgforge`, Python
3.11+, the `redis` extra), **A complete bot**: one runnable file of about 10 lines (`import os`, `TOKEN =
os.environ["BOT_TOKEN"]`, `bot = Bot(TOKEN)`, one handler, `bot.run_polling()`) and how to run it, then a short "What's
in it" list and the links: the site's pages, the guide, `llms.txt`, examples, the changelog. Its links are absolute site
URLs (PyPI renders it out of the repository). "Why" stays as a few lines of the intro if it fits.

**The reference sections move to site pages.** Every other `##` section of today's README (Calling the API, Handling
updates, Conveniences, Testing, For AI agents, Package layout, Versioning) becomes a hand-written page
`docs/pages/<page>.md` (DEC-155's mechanism), under the same file name, so every site URL stays; its generated blocks
(DEC-122) move with it (the block's target file in `codegen/docs.py`), and its translations `docs/i18n/<lang>/<page>`
keep their text and take the new source in their fingerprint line (`--source <page>.md`). The README's own page
(`index.md`) and its translations are rewritten for the new front page. `tests/test_readme.py` runs the code of the
README and of every page (DEC-066 unchanged in substance), and the mention test of DEC-120 (every bot option and filter
in the docs) reads the pages too.

**`llms.txt` becomes a table of contents** of small per-topic files, so a model reads only what it needs:
`llms/<topic>.md` at the repository root, derived (DEC-120) by `codegen/llms.py`, published by the site at
`/llms/<topic>.md` and linked from `llms.txt` by site URL with one line each saying what is in it. Topics: one file per
`##` section of the guide, one per site page of the old README, the reference split by subject (methods grouped by the
Bot API docs' `###` sections, which the parser records as a new spec field with a default, DEC-006, from the committed
fixture; shortcuts; types by the same groups, a type in the group of the first method that returns or takes it, the rest
in a "types: other" file split alphabetically if needed; errors by the catalogue's `area`; conveniences and
`tgforge.utils`; testing). Every file is at most 48 KB (about 12k tokens), checked by the step, which splits a group in
order ("… (2)") rather than fail; every public name is in exactly one file. `llms-full.txt` stays, the concatenation of
the same files in the table's order (for agents with a large context and for the llmstxt.org convention); its header
says the per-topic files are the better start.

**Rejected.** `llms-medium.txt` (one more fixed cut, still ~22k tokens, and the reference left in the 100k file);
dropping `llms-full.txt` (some agents fetch exactly that name); the reference only through `python -m tgforge doc`
(needs the package installed, not for an agent reading the site); a long README with a table of contents (PyPI and
GitHub show the whole page, the audit's finding stands).

→ Amended by DEC-175: what the move of the README's sections settles (the pages, anchors, links, `llms` lists, tests).
→ Amended by DEC-177: the per-topic files as built (errors one file, the site serving `llms/` by a copy).

## DEC-164. A privacy policy page of its own: `docs/pages/privacy.md`, linked from the footer — `active`

Maintainer decision (2026-12-11). Amends DEC-155 (the footer line and the privacy note of `about.md`).

**The page.** `docs/pages/privacy.md` ("Privacy policy"), a notice under Art. 13 GDPR, true to the site as it is
(DEC-155's facts, which a change of the site still updates in the same commit): the controller (Riadov Systems Vladyslav
Riadov, ul. Jana Ostroroga 1a/28, 64-100 Leszno, Polska, NIP 6972395549, REGON 526790012, support@riadov.systems); what
is processed (the web server's access logs: IP address, time, requested URL, status and size, referrer, user agent; no
cookies, no analytics, no third-party requests; `localStorage` only for the colour scheme and the language, never sent);
the purpose and legal basis (operating and securing the site, Art. 6(1)(f) GDPR, the legitimate interest named);
retention (30 days, the nginx `logrotate` setting, checked in the stack's configuration by the item, not assumed);
recipients and processors (Cloudflare, which carries every request through its network, and the provider hosting the
VPS, named from a committed source the item finds, such as the stack repository's documentation; if no source names it,
the item stops and asks the maintainer rather than guess); transfers outside the EEA where Cloudflare's network implies
them, with the safeguard Cloudflare's data processing addendum names (read by the item from Cloudflare's published
terms, not assumed); no automated decisions or profiling; the data subject's rights (access, rectification, erasure,
restriction, objection, Art. 15–21) and the right to lodge a complaint with the Prezes Urzędu Ochrony Danych Osobowych
(ul. Stawki 2, 00-193 Warszawa, uodo.gov.pl); the contact; the date of the version.

**Placement.** A page of its own rather than a longer `about.md`: a privacy policy is the document visitors and
reviewers look for by that name, linked on every page. The footer (`copyright` of `mkdocs.yml` and each language config)
gets "Privacy" after "About this site", translated like the about label ("Конфіденційність", "Конфиденциальность",
"Prywatność"); `about.md` keeps the publisher and a short privacy summary linking to the page; `nav` after "About this
site" in every language; translations `docs/i18n/<lang>/privacy.md` by hand with fingerprints (DEC-142, DEC-153). The
texts are information, not legal advice from an agent: the maintainer reviews them before the deploy.

**Rejected.** Expanding `about.md` into the notice (the publisher's page and the legal notice mixed; no stable URL for
"privacy"); a cookie banner (no cookies, nothing to consent to); an external policy on riadov.systems (DEC-155: a
visitor should not need another site).

**Amended (maintainer review, 2026-12-17): the one third-party request.** The theme's bundle has built-in loads from
unpkg.com and cdn.jsdelivr.net; all but one serve features the site does not use (mermaid, ace, pyodide, lightbox, the
`repo_url` counter). The exception: in a browser without `ResizeObserver` (before about 2020) the bundle loads
`https://unpkg.com/resize-observer-polyfill` before it observes any element. The pages (`privacy.md`, the summary of
`about.md`) say "no third-party requests from a modern browser" and name that one script. Rejected: an override
defining a no-op `ResizeObserver` (the theme sizes the header, sidebars and tabs with it, so old browsers would lose
that layout, worse than one request) and a self-hosted polyfill (the URL is in the theme's bundle, not configurable).
The translated `about.md` keep the English URL `https://tgforge.riadov.app/privacy/` in their source: `codegen/site.py`
rewrites a site URL into a relative link within the page's language (`privacy.md`), so `/uk/about/` already links to
`/uk/privacy/`, and a `/uk/…` URL is refused as no page of the site.

**Amended (2026-12-17, later): the polyfill is blocked by the site's CSP.** The bundle loads the polyfill by appending a
`<script src="https://unpkg.com/resize-observer-polyfill">` element to `<head>`. The site's nginx vhost on the VPS
(kept in the maintainer's stack repo, not here) sends `Content-Security-Policy` with `script-src 'self'
'unsafe-inline'` on every response, so the browser refuses that script before any request: no request reaches
unpkg.com (checked live with `curl -I`). `privacy.md` now says so (the theme's script would add the polyfill, the CSP
blocks it); `about.md` keeps "no requests to third parties from a modern browser", still true. The maintainer kept the
CSP as it is rather than allowing unpkg.com. The claim rests on that vhost: if its CSP ever allows another script source
(or is removed), `privacy.md` and its translations must change in the same deploy (DEC-155).

## DEC-165. A result that cannot be decoded raises `UndecodableResult`: done on Telegram's side, the answer unreadable — `active`

Stage 11 item "Audit: a result that cannot be decoded". Before it, an `ok` answer whose `result` did not decode into
the method's return type (a type variant newer than this release, e.g. an unknown `forward_origin` type of a sent
message, DEC-016) raised a raw `msgspec.ValidationError` from the call. `getUpdates` already handled this per update
(DEC-029, DEC-044); every other method did not, and the caller could not tell "Telegram refused" from "done, but the
answer is unreadable", which decides whether repeating the call sends a message twice.

**The class.** `UndecodableResult(Exception)`, defined in `tgforge.transport` next to the other non-`TelegramError`
failures and re-exported from `tgforge.errors`; deliberately neither a `TelegramError` nor a `TransportError`, so an
`except TransportError` meant for "maybe not done, retry later" never catches a call that was done. Attributes:
`method`, `raw` (the result decoded as plain JSON with the same decoder `bot.call(...)` uses, so it equals what
`bot.call` would have returned) and `reason` (the `msgspec` message, token redacted); the `msgspec` error is
`__cause__`; the message names the method and the reason, never the result (user data); it pickles like the other
errors. Its `hint` says the call succeeded on Telegram's side and must not be repeated, and that upgrading tgforge or
`bot.call(...)` gets the result. The four outcomes by class: `TelegramError`, refused, nothing done; `NetworkError` /
`TimedOut`, unknown; `BadResponse`, no Bot API answer; `UndecodableResult`, done.

**Where.** `_BotCore._parse` wraps the final decoding (the typed result, and the outer list of a `getUpdates` result,
whose single updates keep DEC-029) and raises it; a malformed envelope is still `BadResponse`. `_call` of both bots
treats it as the success it is before raising: a tracked `answerCallbackQuery` is marked answered (no second, empty
auto-answer, DEC-087), and the rate limiter's booking, made before sending, stays. It is never retried (only
`TooManyRequests` is, DEC-085). A `split=True` call raises it from the failing part with the earlier parts sent
(DEC-088), as with any error. `MockBot` / `AsyncMockBot` keep turning a set answer that does not decode into their
`TypeError` naming the method (DEC-115), now from `UndecodableResult`.

**Broadcasts.** `bot.broadcast` catches `UndecodableResult` from a chat's send (`copy=` or the `send` function) and
puts the chat in `sent` with a warning on `tgforge.bot`, then goes on: the message was delivered, so a run resumed from
`report.sent` must skip it (before review round 1 it stopped the broadcast and left the chat out of the partial report,
so a resumed run sent it twice). Not `failed`: that list means "not delivered, may be retried".

**Rejected.** Returning the raw JSON in place of the typed object (a return type that lies to the type checker);
returning a partly decoded object or dropping the unknown field (silent data loss, and msgspec cannot do it per field);
a `TransportError` or `BadResponse` subclass (code that retries those would repeat a done call); letting
`msgspec.ValidationError` through (no hint, no method, and callers must import `msgspec` to catch it).

Verified by tests on both bots over `httpx.MockTransport` (`tests/test_bot_errors.py`, `tests/test_auto_answer.py`):
a `sendMessage` answer with an unknown `forward_origin` type raises `UndecodableResult` with the raw result and the
`msgspec` cause, after one request, not an instance of `TelegramError` or `TransportError`; an `answerCallbackQuery`
answered with an undecodable result counts as answered; the error pickles.

## DEC-166. Auto-answer: the callback query tracked from the start of its dispatch, answered only once — `active`

Stage 11 item "Audit: callback query answered once". Amends DEC-087 and DEC-103. Before it, a `callback_query` update
was registered in `_BotCore._pending_answers` only when `_handle` had chosen its handler, after the middleware had run
up to `call_next()` and after the filters: an `answerCallbackQuery` made by a middleware (a "please wait" toast before
`call_next()`) or by a `func=` filter was not seen, and the bot answered again after the handler, a second request
that Telegram refuses ("query is too old" / already answered) and a `WARNING`.

**Rule.** With `auto_answer_callbacks=True`, `_dispatch` of both bots registers the query id (`_track_answer`) right
after making the update's `_ContextSlot`, before the middleware chain; `_handle` only sets `slot.answer_matched = True`
where it used to register the id (after the filters passed, before the throttle check, so a throttled query is still
answered, as before). At the end of the dispatch (`_unanswered`, in `finally`) the id is always popped, and the empty
answer is sent only when a handler matched and no successful `answerCallbackQuery` for that id was made during the
update by anything: a middleware, a filter, the handler, the throttled handler or the error handler, however called.
Unchanged: no matching handler (or a middleware that skips `call_next()`), nothing is sent; only a successful answer
counts (an `UndecodableResult` one counts, DEC-165); the answer goes after the error handler and the state lock.

**Rejected.** Registering at the start only when some handler of the kind exists (no gain: the entry is popped at the
end in every case, and a middleware may answer either way); letting a middleware's answer count only when it calls
`call_next()` (an answer is an answer: a second one is refused by Telegram whatever came after it).

Verified by tests on both bots on `MockBot` / `AsyncMockBot` (`tests/test_auto_answer.py`): a middleware answering
before `call_next()` → one `answerCallbackQuery`; a `func=` filter answering → one; a handler answering → one; nobody
answering → the empty auto-answer; an update no handler matches → none, and nothing left tracked.

## DEC-167. Long-text splitter: a character cut never falls inside a grapheme cluster — `active`

Stage 11 item "Audit: long texts never cut inside an emoji" (the external audit of 2026-12-11). Amends DEC-088 and
DEC-105. Before it, a character cut (taken when no whitespace break is in the window) ended a part at the last code
point that fit, so it could split a ZWJ family, a flag, an emoji from its skin tone or U+FE0F, or a letter from its
combining accent: Telegram showed broken halves in two messages.

**Rule.** The character cut moves back from the last code point that fits to the nearest position not inside a
grapheme cluster (`_inside_cluster` in `tgforge._split`), so the cluster goes whole to the next part. A position is
inside one when the code point after it is a combining mark (Unicode category `M*`, which also takes a keycap's
U+20E3), a variation selector (U+FE00–U+FE0F, so U+FE0E / U+FE0F), a skin-tone modifier (U+1F3FB–U+1F3FF), a ZWJ
(U+200D) or a tag character (U+E0020–U+E007F, a subdivision flag), when the code point before it is a ZWJ, or when it
falls between two regional indicators after an odd number of them (the two halves of a flag; between two flags is a
boundary). The regional indicators are counted back only to the part's start, which is already a cluster boundary, so
a long run of flags costs linear time, not quadratic. A cluster longer than the part (moving back would reach the
part's start) is still cut at the last code point that fits: it cannot fit anywhere. Whitespace cuts are unchanged.

**Reason.** Standard library only (`unicodedata.category` and fixed ranges): it covers what users send (emoji and
accented letters) at the cost of a few lines, with no new dependency and no Unicode tables of our own to keep current.

**Rejected.** A grapheme library dependency (`grapheme`, `regex`'s `\X`): a runtime dependency for one rare cut in an
internal module; full UAX #29 by hand (Hangul jamo, Indic conjuncts, extended pictographic tables): far more code and
data to maintain for scripts whose long unbroken runs are rare, while a cut there still keeps every part valid.

## DEC-168. Webhook: an update sent again is skipped by its `update_id` (a window of the last 10 000) — `active`

Stage 11 item "Audit: a re-sent webhook update is not dispatched again" (the external audit of 2026-12-11). Amends
DEC-048 and DEC-089. Telegram sends a webhook update again when it did not get the 200 (a connection cut after the
handler was handed the update, a proxy timeout). Before it, `process_update` dispatched such an update a second time
(a second reply); an album part sent again was kept once only while its album was held (`_Albums.add`), so one sent
after the album's second started a new album of one part.

**Rule.** `process_update` of both bots (and so `run_webhook`, whose workers call it) remembers the `update_id` of every
update it takes, the kind-less `Update(update_id=…)` of an undecodable body included, in `_SeenUpdates`: a set and a
deque of the last `_SEEN_UPDATES = 10_000` ids, the oldest forgotten first, under a `threading.Lock` (a framework may
call `Bot.process_update` from many threads; the lock is held for a few set operations, no `await`, so `AsyncBot` uses
it too). An update whose id is in the window is skipped before anything runs (middleware, handlers, the album
collection, the error handler) with a `DEBUG` record "update N was received before, skipped (sent again)". It is
remembered when taken, not when its handler ends, so a copy arriving while the first still runs is skipped too. A body
without a readable `update_id` is never skipped. Polling does not use the window: the `getUpdates` offset already
confirms what was taken.

**Size.** Ids, not bodies: about 100 bytes each in the set and the deque, so about 1 MB at most. Telegram resends to a
webhook within minutes while it keeps the update (24 h at most); 10 000 updates cover minutes of a busy bot (tens of
updates a second) and hours of an ordinary one. A window of ids, not "the highest id so far": with several webhook
connections updates arrive out of order, and a lower id is not a repeat.

**`MockBot` / `AsyncMockBot`.** `feed_update` goes through `process_update`, so a body fed twice is skipped like in
production (a change for users' tests, so the guide's testing section and the CHANGELOG say it). The ids the mocks
make up for `feed_message` / `feed_callback_query` start at `_FIRST_UPDATE_ID = 1_000_000_000` (and skip an id already
in the window), far from the small ids of hand-written updates (fixtures commonly use 1), so a test mixing the two, in
either order, does not have one of them skipped. Review round 1: stepping past ids already fed alone was not enough, a
made-up id 1 fed first made a later hand-written update 1 a repeat.

**Rejected.** Comparing with the highest id taken (out-of-order delivery would be dropped); keeping it in the state
storage (a lookup per update for a rare event, and several processes behind a load balancer would still need a shared
store, which the bot author can add as a middleware); an option to turn it off (an update is never meant to be handled
twice; `update_id` is unique per bot).

## DEC-169. `Bot.run_polling`: the pauses after a failure wait in ticks, so Ctrl+C is seen on Windows — `active`

Stage 11 item "Audit: Ctrl+C on Windows during polling's waits" (the external audit of 2026-12-11). Amends DEC-062 and
DEC-063. Before it, the backoff and stall pauses of `Bot.run_polling` (`_polling_wait`, up to 30 s or a `retry_after`)
were one bare `threading.Event.wait(delay)`, which Ctrl+C does not interrupt on Windows before Python 3.14: the
`KeyboardInterrupt` waited for the end of the pause.

**Rule.** `_polling_wait(stop, delay)` waits in steps of `_TICK` (0.5 s): `stop.wait(min(left, _TICK))`, `left` less a
tick after each, until the delay is used up or the wait returns `True`. The total is the same (each wait lasts at least
its timeout), a `stop_polling()` still ends the pause at once (the event is set), and Ctrl+C is seen within a tick.
`AsyncBot`'s pause (`asyncio.wait_for` on the stop event) is unchanged: the cancellation reaches it at once.

**The main-thread waits of `Bot.run_polling` / `Bot.run_webhook`, checked.**
- In ticks already (DEC-063, DEC-065, DEC-094, DEC-089): a free worker (`_acquire` in `wait_free`, `submit`,
  `wait_idle`), the workers' `join`, the background work (`concurrent.futures.wait(..., timeout=_TICK)`), the album
  timer's delivery in `_flush_albums` (`condition.wait(_TICK)`), the webhook loop (`handle_request` with a 0.5 s
  timeout) and the webhook server's `close` (`thread.join(_TICK)`); now the polling pauses too.
- Bounded by one tick, left as they are: the health server's `close` (`shutdown()` and the thread's `join`, both over
  within `serve_forever`'s `poll_interval` of 0.5 s) and taking the albums' condition (held by the timer thread for a
  few operations, never while it delivers).
- Interruptible on Windows: the request layer's retry pauses (`time.sleep`, DEC-061 / DEC-085; Python's `time.sleep`
  waits on the Ctrl+C event on Windows).
- Not interruptible on Windows, on any Python, and not changed here: a request in progress (a blocking socket connect
  or read: the `getUpdates` long poll, the last confirming `getUpdates`, `setWebhook`). Ctrl+C is seen when the request
  ends: a long poll answered by Telegram within its `timeout` (10 s by default), a server that never answers at the
  read timeout (`timeout` + 30 s), a refused connection after Windows' own connect retries (about 2 s). On POSIX the
  read is interrupted at once. Ending it on Windows would mean sending `getUpdates` from another thread while the main
  thread waits in ticks, a design change of DEC-063 (a request left running on the client the handlers share), not made
  by this item.

**Reproduced (Windows 11, offline).** A child process started with `CREATE_NEW_PROCESS_GROUP` (Ctrl+C turned back on
with `SetConsoleCtrlHandler(None, False)`) runs a polling `Bot` against a local server or an unreachable `base_url`; the
parent sends a real `CTRL_C_EVENT` (`os.kill(pid, signal.CTRL_C_EVENT)`) and measures the time until
`KeyboardInterrupt` leaves `run_polling` (after the graceful shutdown).
- A local server answering every `getUpdates` 429 with `retry_after=30` (a 30 s pause), Ctrl+C 3 s into the pause:
  Python 3.11.18 before the change 27.2 s (the rest of the pause: the reported hang), after it 0.34 s; 3.14.6 and
  3.15.2 0.04-0.06 s before the change already (`Event.wait` is interrupted there). 3.12 and 3.13 were not installed,
  not tried.
- `base_url="http://127.0.0.1:1"` (connection refused): Ctrl+C during a connect retry pause 0.04 s (3.11, 3.15); during
  the connect itself 1.45 s (3.11, the connect's end); after the change, during the 1 s polling pause, 0.53 s (3.11).
- A local server that accepts and never answers, `timeout=20`, Ctrl+C 2 s into the long poll: 48 s on 3.11 and on
  3.15 (the read timeout of 50 s): the request in progress above, a second cause of a slow shutdown on Windows.
- `AsyncBot` under `asyncio.run` on 3.11, both the 30 s pause and the silent server: 0.05 s.

**Tests.** `_polling_wait` with a fake event that records its waits and never blocks: 1.2 s is three waits of 0.5, 0.5
and 0.2 s, 30 s sixty, 0 none; set during the second tick of an hour-long pause, it stops after two. The existing
`stop_polling()`-ends-the-pause tests keep running on the real functions. A real Ctrl+C is not in the suite (a console
process group per test, and Windows only); the run above is the manual check.

**Rejected.** `time.sleep` in a loop polling the event (a stop would wait up to a tick); `signal.set_wakeup_fd` or a
console control handler of tgforge's own (global process state a library should not take over); waiting in ticks only on
Windows (one code path; a tick costs nothing).

→ Amended by DEC-176: the long-poll request's delay on Windows is accepted and documented.

→ Amended by DEC-182: the waits in ticks moved to `tgforge._io.sync` (`pause`, `Workers`, `Wake`, `Background`).

## DEC-170. `run_polling` / `run_webhook`: the "already running" check and the flag are one step — `active`

Stage 11 item "Audit: `run_polling` / `run_webhook` running check is atomic" (the external audit of 2026-12-11). Amends
DEC-062 and DEC-065. Before it, the check ("neither `_polling` nor `_webhook` is set", in `_receiving_options`) and the
setting of the flag were apart: `run_polling` set `_polling` only in `_run_polling`, after the health server (DEC-152)
was bound and started (on `AsyncBot` after an `await` of its start), and `Bot.run_webhook` set `_webhook` a few lines
after the check, with nothing guarding them. Two threads starting `run_polling` on one `Bot` at once (or two tasks on
one `AsyncBot` with a health port, or polling against a webhook) both passed the check and both ran: two loops sharing
one offset and one `_album_sink`, `Conflict` from Telegram at best.

**Rule.** `_start_receiving(webhook, prepare)` on the shared dispatcher: under `_receiving_lock` (a `threading.Lock` of
the bot), it checks both flags (`_check_not_receiving`, the same two `RuntimeError` messages as before), calls
`prepare()` and sets `_webhook` or `_polling`. On `AsyncBot` nothing is awaited between the check and the flag, so it
is atomic among the tasks of one loop as well (the lock, never held across an `await`, also covers threads running two
loops). It is called after every option is checked and before anything is bound: the health server of `run_polling`,
the port of `run_webhook`. A `try` / `finally` right after it clears the flag on every exit path, a health port in use
(`OSError`) and a cancellation during the health server's start included; the flag is cleared after the health server
is closed, so a next run can bind the same port. `_receiving_options` still checks early (without the lock), so a
second start fails before the `throttle=` warning is logged; the check under the lock is the one that decides.

**`prepare`: the stop event before the flag.** `stop_polling()` / `stop_webhook()` act once the flag (or the stop
event) is visible; since the flag is now set before the health server starts, the run's stop event is put in place
in the same step: `Bot.run_polling` clears `_polling_stop` there (no longer in `_run_polling`, where it would undo a
`stop_polling()` made while the health server starts), `AsyncBot.run_polling` creates its `asyncio.Event`, stores it
with its loop and resets `_polling_stopping` there (`_run_polling` takes the event as an argument), and both
`run_webhook`s store their stop event there. A stop made after the flag is seen is never lost; clearing the event
before the lock would clear a running poll's stop, so it is inside.

**Tests** (`tests/test_running_check.py`). The health server's start is slowed by 0.2 s (`HealthServer` and
`AsyncHealthServer.start` patched), the window the second start falls into. Two threads behind a `threading.Barrier`
starting on one `Bot` (polling twice, polling against the webhook, the webhook against polling) and two tasks under
`asyncio.gather` on one `AsyncBot` (the same three): exactly one gets the `RuntimeError`, the other calls Telegram
(`getUpdates` or `setWebhook`), the loser then stops it, and both flags end cleared. Against the code before the change
the runs never stop (both ran). A health port in use leaves the flag cleared and a next `run_polling` runs.

**Rejected.** An `asyncio.Lock` on `AsyncBot` (not needed with no `await` between check and flag, and bound to one
loop); setting the flag first and checking after (a second start would clear the first one's flag on its way out);
binding the health server or the port before the check (a second start would bind, then fail, and a port in use would
be reported instead of the `RuntimeError`).

## DEC-171. The "did you mean" hint of a misspelt bot attribute is shown once — `active`

Stage 11 audit item. Amends DEC-127 ("Did you mean" on the bots). On Python 3.12 and newer the interpreter sets
`name` and `obj` on an `AttributeError` that leaves `__getattr__` and the printed traceback adds its own "Did you
mean" line, so a typo showed two: tgforge's in the message and Python's after it (`… did you mean
bot.send_message?. Did you mean '.send_message' instead of '.send_mesage'?` on 3.15; 3.11 shows only tgforge's).

**Decision.** tgforge's hint stays in the message (`str(error)`, also what logs and agents read, where Python's is
absent), and Python's is suppressed: `_BotCore.__getattr__` sets `error.name` and `error.obj` to `None` on the
error it raises with a hint, which the traceback module takes as "nothing to suggest". A name with no close member
raises the plain message as before, so Python's own suggestion is not suppressed where tgforge has none to give.

**Rejected.** Dropping tgforge's hint and relying on Python's (absent from `str(error)` and on 3.11, DEC-127);
editing the message to strip Python's text (it is added at print time, not in the message).

Verified by `tests/test_error_hints.py` (`traceback.format_exception` names `send_message` once and `str(error)`
names it) on the whole CI matrix.

## DEC-172. Argument order, the review: 132 methods by the rule, 62 by override; a shortcut keeps what it does not fill — `active`

Stage 11 item "Argument order, 1 — the rule in the generator". Amends DEC-161 (its counts and two refinements found in
the review); the rule's name lists are unchanged.

**Where it lives.** `codegen/generator.py` computes the table: `rule_positional(method)` (the address part, then the
content part, from names only), `positional_parts(spec, overrides)` (the rule or the override, for every method) and
`positional_parameters` (each positional parameter with its default: `None` only when it and every positional one after
it are optional). The `positional:` section of `spec/overrides.yaml` is decoded and checked in `codegen/overrides.py`
for what needs no spec (a method name as in the docs, parameter names as in the docs, no name twice); the checks that
need the spec (the method and every name exist, the list differs from the rule's) are in `positional_parts`, as for the
`examples:` section (DEC-129), and `render` runs them, so `python -m codegen` fails on a bad override although nothing
is rendered from the table yet (the next item renders it; `_generated/` is unchanged here). An override may reorder
(`setStickerSetThumbnail: [name, user_id, format, thumbnail]`, the content last so it keeps its default) and may be
empty.

**The printer.** `python -m codegen.positional` (a module of its own, not a flag of the generator: it only reads)
prints one line per method (spec order) with `rule` / `override` and the call's positional names (`name` required,
`name?` optional without a default, `name=None` with one), then the shortcuts. `-o FILE` writes UTF-8 with LF (a
PowerShell redirect would write UTF-16). The output is pinned in `tests/fixtures/positional.txt` by
`tests/test_positional.py`; a change to the table is rewritten with `-o` and reviewed as a diff.

**Counts** (Bot API 10.5, 194 methods): 132 by the rule, 19 of them with no positional part (`get_me()`,
`get_updates()`, `set_my_settings()`, …); 62 by override.

**The overrides**, by reason (each list in `spec/overrides.yaml`):
- Content of several values, or one the method name does not name: `setWebhook` (`url`), `sendLivePhoto` (`live_photo,
  photo`), `sendWidget` (`html`), `sendSharedWidget` (`widget_id`), `sendPaidMedia` (`star_count, media`, the docs'
  order), `sendMediaGroup` (`media`), `sendLocation` (`latitude, longitude`), `sendVenue` (`latitude, longitude, title,
  address`), `sendContact` (`phone_number, first_name`), `sendPoll` (`question, options`), `sendGame`
  (`game_short_name`), `sendInvoice` and `createInvoiceLink` (`title, description, payload, currency, prices`; the rule
  made `create_invoice_link`'s optional `business_connection_id` positional), `editMessageLiveLocation` (`latitude,
  longitude` after `chat_id?, message_id?`, which then have no default, like `edit_message_media`).
- Drafts: `sendMessageDraft` (`chat_id, draft_id, text`), `sendRichMessageDraft` (`chat_id, draft_id, rich_message`).
- A business account's own message, where the connection is part of the address although `chat_id` is given:
  `sendChecklist`, `editMessageChecklist`, `readBusinessMessage` (`business_connection_id` first, as in the docs).
- Other ids that address what the method acts on: `getFile` (`file_id`), `restrictChatMember` (`+ permissions`),
  `banChatSenderChat` / `unbanChatSenderChat` (`sender_chat_id`), `setChatStickerSet` (`sticker_set_name`),
  `createForumTopic` / `editGeneralForumTopic` (`name`), `setBusinessAccountName` (`first_name`), `getUniqueGift`
  (`name`), the owned-gift methods `convertGiftToStars` / `upgradeGift` / `deleteBusinessAccountGift` (`owned_gift_id`)
  and `transferGift` (`owned_gift_id, new_owner_chat_id`), the stories (`postStory`: `content`; `editStory`: `story_id,
  content`; `deleteStory`: `story_id`; `repostStory`: `from_chat_id, from_story_id`), `editSharedWidgetData`
  (`widget_id, public_data`), `refundStarPayment` / `editUserStarSubscription` (`telegram_payment_charge_id`).
- `sendGift: [user_id, gift_id]`: the rule gave `send_gift(user_id=None, chat_id=None)` with the gift by keyword;
  `chat_id` is the alternative recipient (a channel), keyword-only like `inline_message_id`.
- `setGameScore: [user_id, score]`: the rule gave `(user_id, chat_id?, message_id?, score)`, so an inline game's score
  needed two `None`s; the message is given by keyword (`chat_id` + `message_id`, or `inline_message_id`).
- Answers whose answer is the content: `answerInlineQuery` (`results`), `answerWebAppQuery`, `answerGuestQuery`,
  `answerChatJoinRequestQuery`, `savePreparedInlineMessage` (`result`), `sendChatJoinRequestWebApp` (`web_app_url`).
  Not overridden: `answerCallbackQuery` (no content part, DEC-161), `answerShippingQuery` / `answerPreCheckoutQuery`
  (`ok=` reads better by keyword than a bare `True`), `answerWidgetQuery` (`data` optional).
- Stickers, a sticker addressed by its file id (`sticker`) and a set by its `name`: `getStickerSet`,
  `getCustomEmojiStickers`, `uploadStickerFile`, `createNewStickerSet`, `addStickerToSet`, `setStickerPositionInSet`,
  `deleteStickerFromSet`, `replaceStickerInSet`, `setStickerEmojiList`, `setStickerKeywords`,
  `setStickerMaskPosition`, `setStickerSetTitle`, `setStickerSetThumbnail`, `setCustomEmojiStickerSetThumbnail`,
  `deleteStickerSet`.

Rejected: widening the rule to cover these (a `sticker` / `name` address in the sticker methods, `*_id` of the acted-on
object): each extra name would also move parameters of methods it was not meant for on a later Bot API version, which
the update check would then have to catch; the overrides keep the rule to DEC-161's lists and the exceptions visible.

**Refinements of DEC-161.**
- *A shortcut's positional part* is the method's positional list (rule or override) without the parameters the object
  fills and those the shortcut omits, not only the content part: `bot.forward(message, chat_id)` and
  `bot.copy(message, chat_id)` keep the target chat positional (the content part of `forwardMessage` is empty, so the
  literal reading of DEC-161 would have made it `chat_id=`); `answer_inline(inline_query, results)` follows its
  override. The other shortcuts are as DEC-161 states (`reply_to(message, text)`, `edit_text(message, text=None)`,
  `answer_callback(callback_query)`, `react(message, reaction=None)`).
- *The trailing-words match* skips the leading verb alone (a method named `close` with a parameter `close` would not
  match) and never picks a parameter already in the address part.

→ Amended by DEC-173: the counts (124 by the rule, 70 by override) and the overrides of the edits, `sendGift`,
`setGameScore` and the answers.

## DEC-173. Argument order, the maintainer's review: content before an alternative address; answers and required content positional — `active`

Maintainer decision (2026-12-11), on the table of DEC-172. Amends DEC-161 (the rule, the edit examples) and DEC-172
(its counts and several overrides).

**Rule addition** (`codegen/generator.py`, `INLINE_ALTERNATIVE` / `INLINE_ADDRESS`). In a method that takes
`inline_message_id`, its `chat_id` and `message_id` follow the content part instead of leading it; any other address
parameter keeps its place. By names only, like the rest of the rule. So, as in pyTelegramBotAPI and
python-telegram-bot, `edit_message_text(text=None, chat_id=None, message_id=None)`: `bot.edit_message_text("new",
chat_id, message_id)` and `bot.edit_message_text("new", inline_message_id=x)` both work without `None, None`. Likewise
`edit_message_caption(caption=None, …)`, `edit_message_media(media, chat_id=None, message_id=None)`,
`edit_message_reply_markup(reply_markup=None, …)`, `stop_message_live_location(chat_id=None, message_id=None)`,
`edit_message_widget_data(chat_id=None, message_id=None)`, `set_game_score(user_id, score, chat_id=None,
message_id=None)` (now by the rule; its DEC-172 override removed) and `get_game_high_scores(user_id, chat_id=None,
message_id=None)` (unchanged). `editMessageChecklist` has no `inline_message_id` and keeps its override
(`business_connection_id, chat_id, message_id, checklist`).

**Overrides changed or added:**
- `editMessageLiveLocation: [latitude, longitude, chat_id, message_id]` (the alternatives last, as the rule does).
- `sendGift: [gift_id, user_id, chat_id]`: the gift first, then the two alternative recipients, both defaulting to
  `None`.
- Answers take their content positionally: `answerCallbackQuery: [callback_query_id, text]`, `answerShippingQuery:
  [shipping_query_id, ok]`, `answerPreCheckoutQuery: [pre_checkout_query_id, ok]`, `answerWidgetQuery: [widget_query_id,
  data]` (this replaces DEC-161's `answer_callback(callback_query, text="Done")`: `text` is now positional, in the
  shortcut too, `answer_callback(callback_query, "Done")`).
- Required parameters that are the content stay positional: `transferBusinessAccountStars` (`star_count`),
  `giftPremiumSubscription` (`month_count, star_count`), `createChatSubscriptionInviteLink` (`subscription_period,
  subscription_price`), `setManagedBotAccessSettings` (`is_access_restricted`), and from the sweep of all 194 methods
  for a required parameter left keyword-only: `setBusinessAccountGiftSettings` (`show_gift_button,
  accepted_gift_types`), `editUserStarSubscription` (`+ is_canceled`), `postStory` and `repostStory` (`+
  active_period`). The one required parameter still keyword-only is `getUserPersonalChatMessages.limit`, a query
  option rather than content.

**Unchanged:** `business_connection_id` first where the method requires it beside `chat_id` (checklists,
`readBusinessMessage`); a shortcut keeps the positional parameters its object does not fill (`forward(message,
chat_id)`, `copy(message, chat_id)`, DEC-172).

**Counts** (Bot API 10.5, 194 methods): 124 by the rule (19 of them with no positional part), 70 by override.

## DEC-174. Argument order, rendered: the signatures, the examples and the update check — `active`

Stage 11 item "Argument order, 2 — rendered, every call site". Implements DEC-161 with the table of DEC-172 / DEC-173
(unchanged: `tests/fixtures/positional.txt` is the same).

**Signatures.** `Methods` / `AsyncMethods`, their `split=` overloads (DEC-088) and the shortcuts take the positional
part in the table's order, then `*` and the rest: the required keyword-only parameters first (no default), then the
optional ones (`= None`), each group in docs order, as the keyword-only part was ordered before. A shortcut's object
stays positional-only; the method's positional parameters it does not fill or omit follow it (DEC-172); its call of
the method and of its fallback stays by keyword. `Methods`' docstring states the rule.

**Generated examples** (DEC-119) pass the positional parameters bare, in order, as long as the example passes every
positional parameter before them; from the first one it leaves out, the rest go by keyword
(`bot.edit_message_caption(chat_id=123456789, message_id=42)`: the optional `caption` is left out). The hand-written
`examples:` of `overrides.yaml` were rewritten in the same style; they bound before too, by keyword.

**The update check** (amends DEC-146). On `changed`, `codegen.update` compares each method's positional names (rule or
override, the overrides read without codegen's checks, which codegen reports) in the committed and the new spec. A
method of both whose list differs is listed under `### Positional order changed` in the PR body with its old and new
call, and a new output `positional` (`success` / `failure`, `skipped` on the other outcomes) becomes the PR's
"positional order" check, so the PR is a draft (DEC-147); `docs/dev/UPDATING.md` says to pin the old list with an
override. Only the names are compared: a parameter turning optional changes a default, not what a positional argument
binds to. A new method is not compared.

**Call sites.** Every call that relied on the old order (a positional argument bound by "required first", mostly
`send_message(text, chat_id=...)` and the other `send_*` methods whose `chat_id` became optional in 10.5) was rewritten
in `src/` docstrings, `examples/`, `tests/`, the README, the guide and the translations' code blocks; calls by keyword
were left as they are. No shim (DEC-161).

Rejected: the keyword-only rest in plain docs order (required keyword-only parameters scattered among the optional ones
in a long signature); examples entirely by keyword (they would not show the order DEC-161 introduces); failing the
`codegen` output instead of a check of its own (codegen did not fail, and the body would not say why).

## DEC-175. The README a front page: its sections are `docs/pages/`, each page links its own anchors only — `active`

Stage 11 item "Docs size, 1 — the README a front page". Amends DEC-163 (what the move settles), DEC-139 / DEC-142 (where
the site's hand-written pages come from), DEC-140 (the `llms.txt` lists) and DEC-066 (what `tests/test_readme.py` runs).

**The README** is the site's index as it is (no split): the title, the documentation line, the status note, "Why" (kept:
six lines, and `/#why` stays a working anchor), **Install**, **A complete bot** (`bot.py`, `TOKEN =
os.environ["BOT_TOKEN"]`, one `/start` handler, `bot.run_polling()`, how to run it with the token in the environment),
"What's in it" (a line per topic page), "Links" (the site, the guide, the reference, `llms.txt`, the examples, the
changelog) and "License"; under 100 lines. Every link is absolute (PyPI), site links as `SITE_URL` links.

**The topic pages.** Calling the API, Handling updates, Conveniences, Testing, For AI agents, Package layout and
Versioning are `docs/pages/<page>.md` with the names they had as README sections, each heading one level up as the site
showed it (`# Testing`, `## Routers`), byte for byte the page the site built, so the anchors, every page URL of 10.5.0
(checked in every language, `tests/test_site.py`) and the fingerprints of the unchanged pages (package layout,
versioning) stay. Their reading order is `codegen.docs.TOPIC_PAGES` (`llms.txt`, `llms-full.txt`, the order the pages'
code runs in); `codegen.docs.DOCUMENTS` lists them after the README and the guide, so their generated blocks
(`filters`, `filter-kinds`, `shortcuts`, `errors` on Handling updates; `bot-options`, `switches` on Conveniences) are
filled there and the mention test of every option and filter reads them. A page with examples says once, at its top,
where `TOKEN`, `CHAT_ID` (and `USER_ID`, `SECRET`, `bot`) come from, linking the README's complete bot.

**Links.** With the README no longer split, the cross-page anchor rewriting (a README `#long-texts` sent to the page
holding it) is gone: every hand-written page (the README, the guide, `docs/pages/`) links its own headings by `#anchor`
only, and any other page by its `SITE_URL` link, made relative on the site as before (DEC-140); `llms-full.txt` copies
the pages as written, so their links work there too. A page of `docs/pages/` named `index.md` or `guide.md` is an error.

**`llms.txt` / `llms-full.txt`** (until "Docs size, 2" replaces them): the `README` list is `Pages`, the README's `##` /
`###` headings and then each topic page, its title a link to the page and its `##` sections under it (the URLs of the
old list); `llms-full.txt` is the guide, the README, the topic pages in order, then the reference.

**Tests.** `tests/test_readme.py` runs the README's bot with `BOT_TOKEN` set against a fake Bot API (it answers
`/start`, polling ends) and every `python` block of the topic pages in order in one namespace, as it ran the README's;
`tests/test_docstring_calls.py` binds the calls of the README and the pages.

**Rejected.** Keeping the README split at `##` (its new sections would each become a page); topic pages in their own
directory (`docs/pages/topics/`, a second place for the same kind of page, and DEC-155 places a file at the root by its
name); defining `TOKEN` in every page's first code block (the README's bot does it once; the pages' blocks stay the
snippets that run in one namespace).

## DEC-176. Ctrl+C during the long-poll request on Windows: accepted, documented — `active`

Maintainer decision (2026-12-11). Amends DEC-169, which left it. On Windows a Ctrl+C while `Bot.run_polling` waits for a
`getUpdates` long poll takes effect when the request returns, within the polling `timeout` (10 s by default); on Linux
and macOS at once, and polling's own waits react within 0.5 s (DEC-169). It is not worked around (a request from
another thread would be a design change of DEC-063); it is said in one sentence where stopping the bot is described:
the "Long polling" section of Handling updates, the guide's complete bot, `Bot.run_polling`'s docstring (the
reference), with the translations.

## DEC-177. `llms.txt` a table of contents of per-topic files: what goes where, how the site serves them — `active`

→ The errors tables of the guide and of `handling-updates.md` list the hand-named errors only: DEC-188.

Stage 11 item "Docs size, 2 — `llms.txt` a table of contents of per-topic files". Implements DEC-163; amends DEC-118 /
DEC-134 (the shape of `llms.txt` and `llms-full.txt`), DEC-175 (their lists until this item) and DEC-006 (a new field).

**The spec.** `Method.section` and `TypeDef.section` (default `""`, DEC-006) hold the title of the `h3` chapter of the
docs the entry is in (`"Available methods"`, `"Stickers"`); the parser records it, the committed fixture re-parsed
changes nothing else. Nothing but `codegen/llms.py` reads it.

**The files.** `codegen/llms.py` writes `llms/<topic>.md` at the repository root (and removes any other file there),
then `llms.txt` and `llms-full.txt`, in this order of topics: the guide, one file per `##` section (`guide-state.md`;
its title and introduction go with the first), the README (`readme.md`) and each topic page (`handling-updates.md`),
both copied as written (marker lines dropped), then the reference (`reference-*.md`): the Bot API methods by `section`
in spec order, the shortcuts, the other bot members, the types by the section of the first method in spec order that
takes one as a parameter or returns it (a type named inside `Array of` / `or` counts; a union's members go with it),
the rest ("Types: other", by name, with any public type outside the spec), the enums and aliases, the errors, the
conveniences with the options tables and `tgforge.utils`, the other names. A reference file is `# <title>`, its intro,
then the entries of `doc` as `## \`name\`` (kind line, first sentence, hint, signature, as DEC-134). Each file is at
most 48 KB (49,152 bytes): a reference group over it is split in order, the next part `<title> (2)` in
`reference-<name>-2.md` with no intro (the first part keeps its name and link as a group grows); a hand-written page
over it is cut at its `##` headings, a `##` section alone over it is an error. As built for Bot API 10.5: 49 files,
the largest 49,084 bytes; "Available methods" and "Types: other" are split in two, "Types: Available methods" too.

**Errors in one file**, not one per area of the catalogue as DEC-163 proposed: the 54 classes take 17 KB, and a file
per area would be a dozen small files a model must choose among; the area split is the rule's fallback only if the file
outgrows the cap (it would then be split in order like any group).

**`llms.txt`.** The title, the header line (a table of contents of files of at most 48 KB; all of them is
`llms-full.txt`; "full" means all docs), the summary, then link lists only: `Guide`, `Pages`, `Reference` (each with a
one-line intro), a link per file by its site URL (`https://tgforge.riadov.app/llms/<topic>.md`) with what is in it: for
the guide's sections and the pages a hand-written line (`GUIDE_ABOUT`, `PAGE_ABOUT` of `codegen/llms.py`; a section or
page without one fails the step, so a new one gets its line), for the reference a fixed phrase and every name it holds,
so an agent finds the file of a name in the table (~29 KB, most of it the names). Then `Examples` (as before) and
`Optional` (`llms-full.txt`, the examples page), the llmstxt.org section an agent may skip.

**`llms-full.txt`** is the title, its header (it is the per-topic files of `llms.txt` in that order, which are the
better start) and every file in the table's order, separated by a blank line: the guide, the README and the pages
appear byte for byte as written.

**The site.** `codegen/site.py` copies `llms/` to `docs/site/llms/` like `llms.txt`. The engine turns every `.md` file
of its `docs_dir` into an HTML page, and an `exclude_docs` file is not copied at all, so `mkdocs.yml` excludes `/llms/`
and `scripts/build_site.py` copies `docs/site/llms/` into `build/site/llms/` after the strict builds; the files are
served as they are at `/llms/<topic>.md`, outside the sitemap and the search. The `docs` job compares them with `diff
-r llms build/site/llms`; `tests/test_site.py` checks the copy in the build of every language and keeps them out of the
`nav` checks.

**Rejected.** Serving them as `.txt` (DEC-163 names `.md`, and llmstxt.org links Markdown); the theme's `custom_dir`
(it copies static files, `.md` too, but it is hand-written, and the step must own what it writes); a heading added to
each guide or page file (the hand-written text would no longer appear in `llms-full.txt` as written); the reference's
`###` entries under a `# Reference` heading (each file stands alone, so its title is its `#`); a part number on the
first part of a split group (its link would change as the group grows).

## DEC-178. The rewriter and its first module: the state layer from one source, three `_io` primitives — `active`

Sync/async, 3 (DEC-162). What the first module, the state layer, settled.

**The rewriter** (`codegen/unasync.py`, `python -m codegen.unasync`, the step after `codegen.generator` and before the
docs steps). Every `.py` file under `src/tgforge/_async/` becomes the file of the same name under `src/tgforge/_sync/`;
a `.py` file there that the step did not write is removed. On the tokens of `tokenize`, edited by offset into the
source text, so everything else stays byte for byte: `async` is dropped before `def` / `with` / `for` (comprehensions
included) and anywhere else is an error; every `await` is dropped; with each, the spaces after it up to the next token
(a line break inside brackets stays). A name of `RENAMES` is renamed wherever it is a name token, an attribute included
(`self.AsyncBot`), never inside a longer name; a dotted key (`tgforge._io.aio`, `tgforge._async`) where its parts
follow one another, also as the start of a longer dotted name. Strings, f-strings and comments are never changed; the
replacement fields of an f-string (or t-string) are not entered either, the same on every Python (3.11 tokenizes an
f-string as one token, 3.12+ as many), so an `await`, an `async for`, a name of `RENAMES` or a forbidden name inside
one fails the step naming the file and the line (read on 3.11 by parsing the literal with `ast`). Offsets into the
source are counted per `"\n"` line, as `tokenize` counts them (`str.splitlines` also breaks at `\x0c`, `\u2028`, …). A
docstring is copied as written, so the runtime's docstrings are written for both bots (`bot.state(...)`, "on `AsyncBot`
…"). An `asyncio` name left, or the last part of a dotted key on its own (`aio`, `_async`: `from tgforge._io import
aio` would bring the async primitives into the sync code), fails the step naming the file and the line. The output
starts with ``# Generated from src/tgforge/_async/<file> by `python -m codegen` (codegen.unasync). Do not edit by
hand.``, then its imports are sorted again (`ruff check --select I --fix`: a renamed name sorts elsewhere,
`async_direct_storage` → `sync_direct_storage`, and the CI `ruff check` would fail) and it is formatted by `ruff
format`, both with the repository's `pyproject.toml` (`--config`, so a copy of the repository in a test gives the
same bytes); ruff is pinned `==0.17.6` in the dev group. The step imports no part of the package, so a broken
`_sync/` does not stop its regeneration. `__all__` of an `_async/` module is empty (a string is not renamed); the
public names are exported by the hand-written modules that import them (`tgforge.state._handle`).

**The table** starts with DEC-162's entries plus the state layer's: `AsyncStorage` → `Storage`, `AsyncStateHandle` →
`StateHandle`, `AsyncSession` → `SyncSession`, `AsyncKeyLocks` → `SyncKeyLocks`, `async_direct_storage` →
`sync_direct_storage`, and `AsyncIterable` → `Iterable`. A pair of plain functions with a renamed name is how two
flavours differ in what is not I/O (`async_direct_storage` gives the sync storage an `AsyncBot` session may read in a
property, or `None`; `sync_direct_storage` gives `Bot`'s own storage), written next to each other in the sans-IO
module (`tgforge.state._session`).

**The primitives** (`tgforge._io.aio` / `tgforge._io.sync`, the same names and signatures, checked by
`tests/test_unasync.py`): `Lock` (held across waits: over `asyncio.Lock` / `threading.Lock`, `acquire()` returning
`True`); `Mutex` (a short-held guard of state shared between threads, entered with `with`: nothing on `AsyncBot`, whose
code runs in the event loop's one thread, a `threading.Lock` on `Bot`; the per-key lock table and the session's guard
use it, so the async source carries the sync code's thread safety at no cost); `wait_in_property(wait)` (a property
cannot await: on `AsyncBot` the caller awaited `wait` before handing the object out, DEC-078, so it does nothing; on
`Bot` it calls `wait()`). The last one keeps DEC-076 / DEC-078 as they were: a `Bot` session takes its key's lock in
the first `context.state` read, an `AsyncBot` session has `lock()` / `load()` awaited by the dispatcher first; the
generated `SyncSession` has `lock()` / `load()` too, `load()` doing nothing (its storage is always read in place).

**The state layer.** `tgforge._async.state` holds `AsyncKeyLocks`, `AsyncStateHandle` and `AsyncSession` once;
`tgforge.state._session` keeps the sans-IO part (the base `Session`, `check_state`, `check_data`, `is_empty`,
`DirectStorage`, the two `*_direct_storage`); `tgforge.state._handle` exports both handles and adapts `storage=`;
`tgforge.state._lock` is gone (its classes are in `_async.state` / `_sync.state`). `tgforge.state` re-exports handles
defined in `_async` / `_sync`, which import modules of `tgforge.state`: `tgforge._async/__init__.py` imports
`tgforge.state` first, so either side may be imported first. Behaviour is unchanged; the state tests on both bots are
unchanged but for the import of the lock classes. The handles' docstrings became one text for both bots.

**Rejected.** A flag in `_io` telling the flavour (code that branches on it is two copies again); taking the lock
eagerly on `Bot` too, so one `_get` fits both (it would change DEC-078's behaviour on `Bot`); renaming inside strings
(a docstring naming a class would change silently, and `__all__` would need it while nothing else does); `ruff format`
alone (the import order after a rename fails `ruff check`).

## DEC-179. State limits in the storages: expiry on by default (30 days) and a record size limit (1 MiB) — `active`

Maintainer decisions (2026-12-11), State limits, 1. Amends DEC-071 and DEC-080.

**Expiry by default.** Every built-in storage (`MemoryStorage`, `SqliteStorage`, `RedisStorage`, `AsyncRedisStorage`)
expires a key 30 days after its last write unless told otherwise: one constant `DEFAULT_STATE_TTL = 30 * 24 * 3600` in
`tgforge.state._storage`, exported by `tgforge.state`; an explicit `ttl=None` turns expiry off, an explicit `ttl=` is
kept. One meaning of "the default" whatever the storage, so a bot moved from memory to sqlite to redis keeps its
behaviour; memory and sqlite grow without bound from abandoned dialogs of a long-running bot as redis does. State is
dialog state, not a user database: the docs say to pass `ttl=None` for state that must live forever. DEC-071's
objection ("a dialog would silently disappear") is answered by 30 days being far beyond any dialog. Keys written
before this change without an expiry (`SqliteStorage` rows whose `expires` is NULL, Redis keys without a TTL;
`MemoryStorage` loses its keys on restart anyway) keep none until their next write, which sets one: tgforge does not
migrate stored keys. To clear them, delete them, or give them an expiry by hand: SQLite `UPDATE tgforge_state SET
expires = CAST(strftime('%s', 'now') AS REAL) + 2592000 WHERE expires IS NULL` (the column holds Unix seconds, the
storage's default clock is `time.time`), Redis `EXPIRE <key> 2592000` for each key under the prefix whose `TTL` is -1.
The CHANGELOG line says so.

**Record size limit.** `max_record_size=` (bytes, a positive `int`; `None` for no limit) on every built-in storage,
default `DEFAULT_MAX_RECORD_SIZE = 1024 * 1024` (exported too), a read-only property. It is enforced in one place, the
record encoder: `dump_record(record, *, max_size, key=None)` measures the encoded bytes and raises `StateTooLarge` (a
`ValueError` subclass exported by `tgforge.state`; the message gives the key, the size, the limit and the way to raise
it) before anything is written. `max_size` is a required keyword, so no write path forgets the limit; `key` is only for
the message (the bytes do not know their key). The session's copy of the record as read (`_before`, the comparison
base) is encoded with no limit, and so is the record at write-back: it is compared with `_before` first and the limit
(`check_record_size`) checked only when it changed, so a record stored before a limit was lowered (or by an older
tgforge) still loads and is never refused while a handler only reads it; only a changed record over the limit is
refused.
The storages' `set()` stays bytes-only and never checks the size (DEC-082: tgforge owns the record), so a custom
storage stays three methods.

**Where the limit comes from.** Each bot reads it once at construction from the storage it was given, before wrapping
it for `AsyncBot` (`DirectStorage`, `_ThreadedStorage` have no such attribute): `record_size_limit(storage)` =
`getattr(storage, "max_record_size", DEFAULT_MAX_RECORD_SIZE)`, validated like the option, so a storage of your own
gets the default and may declare its own limit by the attribute. The bot passes it to every `StateHandle` /
`AsyncStateHandle` (a third positional argument) and every session (a fifth; the base `Session` keeps it). Bot options
(`state_ttl=`, `max_state_size=`) are State limits, 2.

**Unset sentinel.** The constructors' `ttl=` and `max_record_size=` default to a private `UNSET` (an enum member, typed
`Unset`, shown as `<unset>` in signatures), not to the value: the storage records which options were left unset
(`_unset`) so State limits, 2 can fill them from the bot. The `ttl` / `max_record_size` properties and `repr` show the
value in force (`MemoryStorage(ttl=2592000.0, max_record_size=1048576)`).

**Tests.** The conformance suite (`tests/storage_contract.py`) passes a case's options to the factory only when given,
so a storage's own defaults are tested: the default ttl is 30 days and a key is gone at 30 days on the patched clock,
explicit `ttl=None` never expires, explicit `ttl=` kept, the properties and `repr`, the size option's validation, and
that a storage keeps any bytes (the limit is the encoder's). `tests/test_state_record.py`: a record of exactly the limit
is written, one byte more raises and nothing reaches the storage, `None` writes any size.
`tests/test_ctx_state.py` on both bots: an oversized session record reaches `on_error` and the stored record is
unchanged, an oversized `bot.state(...)` write raises, a storage of your own gets the default limit.

**The bot's options (State limits, 2).** `Bot(..., state_ttl=, max_state_size=)` and the same on `AsyncBot` (and the
mock bots), keyword-only after `storage=`, default `DEFAULT_STATE_TTL` and `DEFAULT_MAX_RECORD_SIZE`, `None` turning
each off; validated like the storage options, the message naming the bot's option. The priority is "explicit in the
storage > on the bot > the default", said in the docstrings of both bots and of the four storages. The built-in
storages share one private base, `BotLimits` in `state/_storage.py`, whose hook is two methods: `_check_bot_limits`
(refuses, changing nothing) and `_take_bot_limits` (fills only the options in `_unset`). The bot calls
`check_bot_limits(storage, state_ttl=, max_state_size=)` before the base constructor and `take_bot_limits(storage,
limits)` after it succeeded, getting back the limit it checks, so a bot that fails to build (a bad token, conflicting
options) leaves a shared storage unchanged (review round 1); the default `MemoryStorage` the bot makes takes them too. The storage remembers what a bot filled
(`_from_bot`): a second bot on it with another value for an unset option is a `ValueError` at its construction, naming
the option and both values, and nothing changes; the same values are fine, and an option given to the storage is never
compared. The Redis storages check the bot's ttl against Redis's `PX` range before taking it and recompute `PX`. A
storage of your own has no hook: its expiry is its own (said in the `Storage` docstring, no error), and its record
limit is its `max_record_size` attribute or else the bot's `max_state_size`. The `StateTooLarge` message names both
`max_state_size=` and `max_record_size=`. The Redis key stays `prefix` + `<bot id>:<chat id>:<user id>`
(`tgforge:<bot id>:…` by default; `prefix=` replaces only `tgforge:`, stays on the Redis storages only, and the bot id,
from the token, never changes, unlike the username). A Redis memory cap is the server's `maxmemory` with
`maxmemory-policy noeviction` (Redis has no per-prefix limit), and an ACL key pattern must cover the prefix
(`~tgforge:*`): docs only. Tests: `tests/test_bot_state.py` (the priority table on both bots over memory and sqlite,
the default `MemoryStorage`, expiry and the size limit from the bot, two bots on one storage, a storage of your own),
`tests/test_state_redis.py` (a bot's write: the key and `PX` from `state_ttl`).
Rejected for the bot's options: the bot overriding a storage's explicit value (the storage is the more specific
place); last bot wins on a shared storage (the first bot's dialogs would silently get the second bot's limits); a
public setter on the storages (one more public name for what only the bot needs); per-prefix memory limits in tgforge
(Redis keeps no per-prefix accounting; counting keys client-side would be a second, racy source of truth).

**Rejected.** Expiry by default only in Redis (the default would mean different things per storage); checking the size
in each storage's `set()` (four copies, and a custom storage would have to do it too); a default of the value itself in
the signature (the storage could not tell "not given" from "given the default", which State limits, 2 needs);
measuring the size of the data before encoding (the encoded bytes are what the storage keeps).

## DEC-180. The request core from one source: `AsyncBotBase` / `BotBase`, the waits in `_io`, `Awaitable[X]` → `X` — `active`

Sync/async, 4 (DEC-162). What the request core settled.

**The module.** `tgforge._async.bot` holds `AsyncBotBase(BotCore, AsyncDispatcher, AsyncMethods)` once, generated
into `tgforge._sync.bot` as `BotBase(BotCore, SyncDispatcher, Methods)`: the context manager, `close_client`,
`_call` (the request built once, uploads read, the rate limiter's wait, the flood waits), `_call_split`, `_send` (the
connect retries), `call`, `broadcast`, `deep_link`, `download` and its flood retry. `tgforge.bot` keeps per flavour
what differs in signature or text: the class docstrings, the constructors (the `httpx` client and transport classes,
the storage adapters, the DEC-179 check-then-apply around `super().__init__`) and `state` (the handle class), and
assembles `Bot(BotBase, Handlers)` / `AsyncBot(AsyncBotBase, AsyncHandlers)`; the MRO is the old one with the base in
front (`BotCore`, the dispatcher, the methods, the handlers). The base inherits the dispatcher so the request code
type-checks without stubs of `_bot_me` / `_wait_background` / `_check_kind`. `__enter__` / `__aenter__` return
`Self`. The docstrings are `Bot`'s, which the docs show, each ending with what differs on `AsyncBot` (awaited, an
`async def` `send`, file writes in a worker thread); `AsyncBot`'s shorter "as `Bot.download`, awaited" texts are gone.
The public signatures are unchanged on both bots (DEC-031's test, the rendered reference).

**The primitives** (`_io` pair) grow by three: `sleep(seconds)` (`asyncio.sleep` / `time.sleep`), `run_blocking
(function, *args, **kwargs)` (`asyncio.to_thread` / a direct call: the upload read of DEC-160 and the `.part` file
writes) and `function_result(value, what)` (the result of the user's `send`: awaited / `sync_result`'s check that a
plain function did not return an awaitable). The runtime calls them as `primitives.<name>` (`import tgforge._io.aio
as primitives`), looked up at call time, so a test replaces `tgforge._io.sync.sleep` / `tgforge._io.aio.sleep` for
every retry, flood and pacing pause (they replace `tgforge.bot._sleep` / `_async_sleep`). The limiter's clock is one
module attribute for both, `tgforge._core.limiter.monotonic` (it replaces `tgforge.bot._monotonic`); it does not
differ between the flavours, so it is not in the pair. On `Bot` the generated code keeps a branch `AsyncBot` needs
(`in_memory()` before reading uploads, an `io.BytesIO` written directly): each does on `Bot` what it did before.
`PartFile` (the `.part` file of DEC-111, blocking calls both flavours make) moved to `tgforge._io.files`, which is
not a pair: written once.

**The rewriter** grows by two rules. A subscripted bare `Awaitable[X]` becomes `X` (its brackets matched; not after a
dot, not unsubscripted), so `send: Callable[[_ChatIdT], Awaitable[object]]` is `Callable[[_ChatIdT], object]` on
`Bot`, as before. The import step is `ruff check --select I,F401 --fix`, so an import the rewrite left unused (the
unwrapped `Awaitable`) is removed instead of failing the CI `ruff check`. The table gains `AsyncBotBase` → `BotBase`,
`AsyncMethods` → `Methods`, and httpx's async names `AsyncClient` → `Client`, `aclose` → `close`, `aread` → `read`,
`aiter_bytes` → `iter_bytes`.

**Rejected.** Keeping `broadcast` / `download` per flavour as thin wrappers for their docstrings and annotations (two
copies of every signature again); a type alias of the `_io` pair for the callback's result (the rendered `Bot`
signature would show the alias, not `object`); keeping the patch points in `tgforge.bot` (the generated module would
import `tgforge.bot`, which imports it); the clock in the `_io` pair (the same function twice, patched twice).

## DEC-181. The dispatch chain from one source: `AsyncDispatchChain` / `DispatchChain`, `ContextSlot` in `_core` — `active`

Sync/async, 5 (DEC-162). What the dispatch chain settled.

**The module.** `tgforge._async.dispatch` holds `AsyncDispatchChain(DispatcherCore)` once, generated into
`tgforge._sync.dispatch` as `DispatchChain`: `_api`, the one `get_me()` (`_bot_me`, `_bot_usernames`), `admin_only=`'s
`_is_chat_admin`, `process_update` with the window of updates sent again (DEC-168), `_dispatch_updates`, `_receive`
(an album part held, an album it completes dispatched, DEC-089), `_dispatch_parts`, `_dispatch` (the slot, the
callback tracking, the write-back, the key's lock released, the auto-answer), `_auto_answer`, `_report`, `_run_chain`
and `_handle` (filters, `throttle=` and `on_throttled`, the handler). `SyncDispatcher(DispatchChain)` and
`AsyncDispatcher(AsyncDispatchChain)` in `tgforge.dispatcher` keep polling, the webhook server, the workers, the album
timer with its hand-over and the shutdown flush, and background work, for Sync/async, 6 and 7: the album timer and the
flush are a thread with a `threading.Condition` and a `delivering` count on `Bot`, a task with an event, a delivery
future and a second-cancellation path on `AsyncBot`, entangled with the workers' `submit` / `wait_idle` / `join` and the
shutdown order; written once they need the worker and task primitives of Sync/async, 6, so they move with it (the
timer's logic that does no I/O, `Albums`, is shared already). The public `process_update`'s docstring is `Bot`'s,
ending with what differs on `AsyncBot` (awaited, the calling task, the timer needing a long-lived loop); `AsyncBot`'s
shorter text is gone, as DEC-180 did for `download` / `broadcast`.

**`ContextSlot`** (the update's `Context` and session, DEC-067, DEC-076, DEC-077) does no I/O, so it moved to
`tgforge._core.context`; its two waiting methods (`aget`, `aget_session`) became functions of the chain module,
`_ready_session` / `_ready_context` / `_error_context` (the former `_async_error_context`), which wait through the
`_io` pair. `_once` is `call_next_once` in `tgforge._core.registry`; `sync_passes` is gone (the chain's `_passes` serves
both: on `Bot` it tries the checks in the same order and stops at the same first failure).

**The primitives** grow by two. `wait_before_property(wait)`: `await wait()` on `AsyncBot`, nothing on `Bot` — the
mirror of DEC-178's `wait_in_property`, so the chain awaits the session's `lock()` / `load()` before a `context` or a
`state=` check gets the session on `AsyncBot` (DEC-078), while a `Bot` session still takes its key's lock at the first
`context.state` read, never earlier (a `Bot` handler that declares `context` and never touches state takes no lock, as
before). `filter_result(value, what)`: a filter's result, awaited when awaitable on `AsyncBot` (a `func=` of either
kind, DEC-052), `sync_result`'s `TypeError` on `Bot`. The user's handlers, middleware, `on_throttled` and error handler
are called through DEC-180's `function_result` (awaited / `sync_result`), with the same `what` texts `Bot` had; the
`getMe` lock is the pair's `Lock` (`asyncio.Lock` / `threading.Lock`, acquired and released in `try` / `finally`). The
rewriter's table gains `AsyncDispatchChain` → `DispatchChain`; `_api`'s `cast` names `AsyncMethods` itself, not as a
string (a string is never renamed), so the methods mixin is imported at run time.

**Behaviour** is unchanged on both bots: the same order of calls, waits, exceptions, log records and texts; the
dispatch, middleware, filter, state, album, auto-answer, throttle and error-dispatch tests run unchanged. On
`AsyncBot` the `what` text of a call is now built before the call is awaited (a string, unused unless `Bot`'s check
fails).

**Rejected.** Taking the key's lock eagerly on `Bot` too, so one call fits both (DEC-178 rejected it: it changes
DEC-078's behaviour on `Bot`); `ContextSlot` in the generated module (two classes of one sans-IO logic); a flag
telling the flavour (DEC-178); moving the album timer now on primitives made for it alone (the worker primitives of
Sync/async, 6 decide its shape; one timer primitive now and another then would be two designs).

→ Amended by DEC-182: the album timer, its hand-over and the shutdown flush written once.

## DEC-182. Polling, workers and shutdown from one source: `AsyncReceiver` / `Receiver`, the run's primitives in `_io` — `active`

Sync/async, 6 (DEC-162). What polling, the workers, the album timer and the shutdown settled.

**The module.** `tgforge._async.receiving` holds `AsyncReceiver(AsyncDispatchChain)` once, generated into
`tgforge._sync.receiving` as `Receiver(DispatchChain)`: `run_polling` (the running check, the health endpoint, the
stop), `_run_polling`, `_poll`, `_finish` (the confirming `getUpdates`), `stop_polling`, the album timer
(`_ensure_album_timer`, `_album_timer`, `_deliver_album`), the shutdown (`_flush_albums`, `_cancel_albums`,
`_release_albums`, `_drain`) and the background work's waits (`_wait_background`, `_cancel_background`,
`_background_report`). `SyncDispatcher(Receiver)` / `AsyncDispatcher(AsyncReceiver)` in `tgforge.dispatcher` keep the
webhook server for Sync/async, 7 (now on the same `Signal` and `Workers`, its shutdown the shared `_drain`) and
`run_in_background` itself: its signature differs in kind (`Callable[_P, _T]` → `Future[_T]` /
`Callable[_P, Coroutine[Any, Any, _T]]` → `asyncio.Task[_T]`, rendered in the reference), so, as `state` in DEC-180,
each flavour keeps the public method (docstring, `_check_kind`) and calls the shared `_background_report` and the
pair's `Background.start`. `run_polling`'s and `stop_polling`'s docstrings are `Bot`'s, ending with what differs on
`AsyncBot`. `dispatcher.py` 1253 → 436 lines.

**The primitives** (the `_io` pair, the same names and methods, private ones included, as the pair test checks): the
run's stop `Signal` (`is_set` at once from any thread; `AsyncBot`'s is made in the running loop and woken through it,
DEC-170's `prepare` stores it); `pause(stop, delay)` (the former `_polling_wait` in ticks of `_TICK` / `asyncio.wait_for`,
DEC-169; tests replace it); `unless_stopped(stop, call)` (`AsyncBot` abandons a `getUpdates` in progress at a stop and
gets `None`; `Bot` cannot, DEC-176, and just calls); `interrupted(error)` (what stops a run gracefully: Ctrl+C on `Bot`,
the task's cancellation on `AsyncBot`), `in_own_task` (an awaitable in a new task, free of a cancellation already
delivered; on `Bot` the value as it is), `start_health_server` (until Sync/async, 7 puts both servers on `_io` streams);
`Workers` (the former `_WorkerPool` / `_AsyncWorkers`: `wait_free`, `submit`, `offer`, `wait_idle`, `join`, and `cancel`,
which cancels the tasks in flight until none is left on `AsyncBot` and does nothing on `Bot`, whose threads cannot be
cancelled); `Wake` (the album timer's wake: called with the albums' condition held; on `Bot` it is `condition.wait`, a
tick at most, and `notify_all`; on `AsyncBot` an `asyncio.Event` waited for with the condition let go meanwhile and set
through its loop); `Task` (the timer: a daemon thread / a task of the running loop, `running_here`, `done`, `stop`, which
cancels it on `AsyncBot` and does nothing on `Bot`); `detach` (an album dispatched outside the workers: a daemon thread /
a task kept in `_album_tasks`); `Background` (`run_in_background`'s work: futures of daemon threads with the thread-local
own future / tasks of the running loop; `start`, `wait`, `cancel`, `len`).

**The album timer** is one loop on both: under the albums' condition it takes what is due (nothing while `held`),
waits on the `Wake` for the next deadline, or decides to end (`timer_running` cleared under the condition, so a part
added next starts a new timer); a hand-over counts in `delivering` and is `_album_delivery` (the albums in hand, `None`
when none: on `AsyncBot` what a stopped timer had left is logged). The flush sets `held`, waits on the `Wake` while
`delivering`, waits for the workers to be idle, hands out every album held, then joins the workers. `AsyncBot`'s timer
now also keeps `timer_running` (with `running_here`: a timer of a loop that has ended is replaced), and the hand-over
future of DEC-181 became the `delivering` count with the `Wake`.

**The shutdown** is one order on both: on a graceful stop, Ctrl+C or a cancellation, the albums held and the handlers in
flight (`_flush_albums`), then the background work, then the confirming `getUpdates`; any other error leaves after the
first two steps. A second Ctrl+C / cancellation logs the albums not dispatched; on `AsyncBot` it also stops the timer,
cancels the handlers and the background tasks, as before.

**Behaviour** is unchanged on both bots but for one detail made the same: a `KeyboardInterrupt` or `SystemExit` raised
by a `Bot` handler now stops polling through `stop_polling()` (as on `AsyncBot`), so `health()` reports polling stopped
at once instead of once the `getUpdates` in progress returns. Invisible: `Bot`'s timer thread waits a tick at most at a
time (it checks again), `AsyncBot`'s timer task is named `tgforge-albums`, and its hand-over errors are logged as on
`Bot`. The polling, worker, album, background, health, running-check and webhook tests run unchanged in what they
assert; only the private patch points moved (`tgforge._io.sync.pause` / `tgforge._io.aio.pause`, `_io.sync.Workers` /
`_io.aio.Workers`, `_io.sync._TICK`, `_io.sync.HealthServer`), and the "waiting for the handlers" fixture also wraps
`AsyncBot`'s `wait_idle`. A manual Ctrl+C of a polling `Bot` on Windows (DEC-169's set-up) leaves `run_polling` 0.55 s
into a 30 s `retry_after` pause on Python 3.11.18 (0.04 s on 3.15.2), and with a second Ctrl+C 1.08 s after the first
while a handler sleeps 30 s.

**A run's end clears only its own stop** (review round 1): `run_polling` / `run_webhook` clear their stop
(`_polling_stop` / `_webhook_stop`) only when it is still theirs, and before their flag, outside `_receiving_lock` as
before. Cleared after the flag, a run started on another thread in between (DEC-170: it may start once the flag is
clear) had its stop replaced by `None`, so its `stop_polling()` / `stop_webhook()` did nothing: a fault of the old
`AsyncBot` polling and of both webhooks, which `Bot`'s one reused polling event had not. `tests/test_running_check.py`
simulates the interleaving on both bots.

**Rejected.** A flag telling the flavour (DEC-178); keeping `run_in_background`'s public method in the generated module
(its two signatures; a type alias would show in the rendered reference, DEC-180); the album timer on a plain event on
`Bot` (the timer would no longer wait on the albums' condition, so a notification of it, as the tests' clock moves, would
not wake it); holding the albums' condition across an `await` on `AsyncBot` (a timer task left in an ended loop would
keep it, and another thread's `asyncio.run` would block on it).

→ Amended by DEC-183: `run_webhook`, `stop_webhook` and both servers written once.

## DEC-183. The webhook and health servers from one source: `listen`, `Server` and `Connection` in `_io` — `active`

Sync/async, 7 (DEC-162). What the two servers settled.

**The modules.** `tgforge._async.webhook_server` holds `run_webhook`'s server once (`listen_webhook`, and
`serve_connection`: one request read within its deadlines, handed over, answered), `tgforge._async.health_server` the
health endpoint (`AsyncHealthServer` with `start` / `close` / `address`, its connection served the same way); both
generated into `tgforge._sync` (`AsyncHealthServer` → `HealthServer`, a new entry of the rewriter's table).
`run_webhook`, `_close_webhook` and `stop_webhook` moved into `AsyncReceiver` / `Receiver` (`tgforge._async.receiving`)
beside `run_polling`, on the same `Signal`, `Workers` and `_drain`; their docstrings are `Bot`'s, ending with what
differs on `AsyncBot`, as DEC-182 did for polling. `tgforge.dispatcher` keeps only `run_in_background` per flavour
(436 → 231 lines). `tgforge._webhook_server` (354 lines) and `tgforge._health_server` (233) are gone. The numbers
moved to `_core`: `REQUEST_TIMEOUT`, `HEAD_TIMEOUT` and `LINGER` to `tgforge._core.webhook`, the health endpoint's
`REQUEST_TIMEOUT` and `MAX_CONNECTIONS` (now counted by `HealthSlots`, the `take` / `give` of `Slots`) to
`tgforge._core.health`; the shared code reads them at each use, so tests replace them there.

**The primitives** (the `_io` pair, the same names and methods, the pair test unchanged): `listen(host, port, serve,
slots, name, *, timeout, line_limit, ssl_context, handshake_timeout, in_background)` returns a listening `Server`
(`OSError` when the port cannot be bound): on `AsyncBot` `asyncio.start_server` in the running loop (`ssl=` and
`ssl_handshake_timeout=` passed as before), a task per connection; on `Bot` a `socketserver.TCPServer` used for its
listening socket and accept loop only (`handle_request`, a tick at most, so Ctrl+C is seen on Windows), its listening
socket wrapped for TLS with the handshake left to the connection, a daemon thread `tgforge-<name>` per connection. A
connection takes a slot of `slots` before its thread starts (`Bot`) or first in its task (`AsyncBot`); without one it
is closed at once, unread, as before. `Server.serve_until(stop)` waits for the stop (`AsyncBot`) or accepts in the
calling thread until it (`Bot`); `in_background` gives `Bot` a daemon accept thread instead (the health endpoint).
`Server.close(finish)`: with `finish` the connections still reading are cut off and the others answered and waited for
(`run_webhook`); without it they end on their own (`Bot`) or are cancelled (`AsyncBot`), as the health endpoint did.
`start_reading` / `stop_reading` / `abort_reading` keep DEC-065's rule that a request is cut off or handed over,
never both. `Connection` is the reader / writer of one connection: `reading(head_timeout, request_timeout)` (a context
manager; `head_read()` moves the deadline from the head's to the request's; `cut_off` says, at its end, that a
shutdown cut the connection off as the request was read, which only `Bot` can see), `read_line()` (`None` past
`line_limit`), `read(size)`, `read_exactly(size)`, `answer(data)`. Where the flavours always differed, each keeps its
own: at the end of the stream `Bot` returns the short read and the shared code ends silently, `AsyncBot` raises
`IncompleteReadError` (a `DEBUG` "connection dropped" record, as before); a failed write raises on `Bot` (the same
record) and is dropped silently on `AsyncBot`; `Bot` lingers when a connection ends whatever ended it, `AsyncBot`
after an answer. `start_health_server` is gone (the health endpoint is shared code now).

**`Bot`'s deadlines without timer threads.** Before, `Bot` started two `threading.Timer`s per connection (the head
and the request deadline), which aborted the socket from their threads. Now each read in the connection's thread sets
the socket's timeout to what is left of the deadline (`TimeoutError` once it has passed), so a client sending a byte at
a time cannot stretch it, and the TLS handshake runs under what is left of the head deadline (CPython's handshake timeout
bounds the whole handshake). A connection is one thread, not three; a shutdown still aborts a read in progress from the
closing thread (`shutdown`, and the handle closed on Windows). The `DEBUG` record of a connection dropped at its deadline
now names `TimeoutError` on every platform (it named what the aborted read raised, or nothing on Linux, where an aborted
read could end as an end of stream).

**Behaviour** is otherwise unchanged on both bots: the DEC-159 limits (the total, the cap per address, the warning, the
head deadline counted from the accept), the secret check, the answers and their codes, TLS, the linger, the loopback
default binds, the health endpoint's output and records. Two details changed. A port that cannot be bound is now raised
by `run_webhook` before its workers are made, on both bots: `Bot` used to start its workers first and, on the
`OSError`, run the graceful shutdown (handlers, albums held, background work) before raising; `AsyncBot` never did, and
nothing was received in a run that never listened. On `Bot` a refusal answered from the head (404, 403, …) is written
after the read deadlines end, under the write timeout, as `AsyncBot` did; before, the request timer still ran during
the write. The health endpoint's connection threads on `Bot` are named `tgforge-health` (they had the default names).
The webhook and health tests run unchanged in what they assert; only private patch points moved (the constants in
`_core`, the servers made by `listen_webhook` / `HealthServer.start` or by `Server(...)` without a socket, `Bot`'s
in-memory exchange over a socket pair through `Server.handle`, `server.listener.handle_request()`, `server.threads`,
`server.reading`, `server.tasks`).

**Rejected.** Keeping the slot check in the shared code (on `Bot` a refused connection would cost a thread, and it
would be read in it, against DEC-159's "closed at once"); a deadline watcher thread per server (a new thread the old
servers did not have); the timers kept (two threads per connection, and the health endpoint would gain them); a flag
telling the flavour (DEC-178).

## DEC-184. The split's end: the final module map, the mock bots and the redis storages from one source, the twin check — `active`

Sync/async, 8 (DEC-162). Amends DEC-162's "Modules" with the final map; DEC-162's text stays as written.

**The module map.** Hand-written, written once: `tgforge.bot` (the public `Bot` / `AsyncBot`: the class docstrings and
the constructors), `tgforge.dispatcher` (`UndecodableUpdate`, `run_in_background` per flavour, DEC-182),
`tgforge.testing` (`MockBot` / `AsyncMockBot`: the class docstrings and the constructors), `tgforge.state.redis`
(`RedisStorage` / `AsyncRedisStorage`: the import check, the class docstrings and the constructors with their client
checks); `tgforge._core` the sans-IO logic (`bot`, `dispatcher`, `registry`, `context`, `albums`, `updates`,
`receiving`, `requests`, `defaults`, `splitting`, `answers`, `retry`, `limiter`, `broadcast`, `downloads`,
`deep_links`, `webhook`, `health`, `log`, `checks`, and now `mock`), with `tgforge.state._session` and
`tgforge.state._redis` beside the state layer; `tgforge._async` the runtime that waits (`bot`, `state`, `dispatch`,
`receiving`, `webhook_server`, `health_server`, and now `mock` and `redis`), generated into `tgforge._sync`; the
`tgforge._io` pair (`aio`, `sync`) and `tgforge._io.files`. No hand-written module is over 800 lines (the largest,
`_io/sync.py`, 746). Public names, import paths and signatures are unchanged (DEC-031).

**The mock bots.** What both share that does no I/O moved from `tgforge.testing` to `tgforge._core.mock` (`MockCore`,
the answers and defaults, the made-up updates, `Call`, the fake transport's answer; `FIRST_UPDATE_ID`, which a test
reads, there too). `tgforge._async.mock` holds `AsyncMockBase(MockCore, AsyncBot)` once (`feed_message`,
`feed_callback_query`, `feed_update`, `flush_albums`, `_report`, `_ensure_album_timer`, `_call`) and
`AsyncFakeTransport`, generated as `MockBase(MockCore, Bot)` / `FakeTransport`; their docstrings are `MockBot`'s,
ending with what differs on `AsyncMockBot` (awaited, the calling task), as DEC-180 did. The rewriter's table gains
`AsyncMockBase`, `AsyncFakeTransport`, `AsyncRedisCommands`, `AsyncRedisClient` and httpx's `AsyncBaseTransport` →
`BaseTransport`, `handle_async_request` → `handle_request`. `python -m tgforge doc MockBot` shows the public classes a
class is built on through a private base (`class MockBot(Bot)`, as before), the one change of `__main__`.

**The redis storages.** Their options (`prefix`, `ttl` and its `PX`, `max_record_size`, the bot's limits) and the client
checks are `tgforge.state._redis.RedisCore`, which imports no redis-py; `get` / `set` / `delete`, the `repr` and the
client's protocol are written once in `tgforge._async.redis` (`AsyncRedisCommands`, `AsyncRedisClient`), generated as
`RedisCommands` / `RedisClient`; the constructors import the protocols under their old private names, so the rendered
signatures are unchanged. `bot.state(...)` moved into `AsyncBotBase` / `BotBase` (one body, the handle class renamed),
its docstring `Bot`'s ending with `AsyncBot`'s difference.

**The twin check.** `tests/test_parallel_code.py` makes every hand-written function sync the way the rewriter does
(on its AST, the function's own name renamed too, so `__aexit__` meets `__exit__`) and fails on two that are then the
same and are methods of twin classes (`AsyncX` / `X`, a pair of the table, or one class name in two modules), or
module-level functions that differed before; stubs are no code. Methods of unrelated classes are never twins, by the
owners rather than by the size of the body (review round 1: `AsyncBotBase.__aenter__` and `SqliteStorage.__enter__`
are both `return self`). The one pair allowed is `_io/aio.py` / `_io/sync.py`. Before stage 11 (7f4cb2c) it finds 41
groups, 593 lines, outside `_io`; now none
(inside the pair: `Lock.acquire` / `Lock.release`, 10 lines). What stays per flavour on purpose is a public signature
that differs in kind (the constructors, `run_in_background`), which the check does not count.

**Rejected.** Leaving `testing.py` as it was (862 lines, seven methods written twice); `type(self).__name__` in the
redis `repr` (a subclass would change it); keeping `state` per flavour for its docstring (DEC-180's reason, since
superseded by the docstrings written for both bots); a check by line similarity (noisy, and it would flag the `_io`
pair's different bodies).

## DEC-185. Named errors from the catalogue: names by fixed rules over every entry, a hint each, the hand names kept — `active`

→ Every entry without a hint is listed in `spec/error_hints_pending.txt`, any other fails generation: DEC-186.
→ An error whose text wraps another's ("Can't parse entities: …") and the classes nested under it: DEC-187.
→ The docs table lists the hand-named errors only, the classes from the catalogue in the errors reference: DEC-188.
→ Rule 4's last step: entries the other steps leave alike get hand names in their hints, never a number: DEC-191.
→ A hint with `inside:` instead of `name:`: an entry sent only inside another wrapper's text, no class: DEC-192.
→ Every entry has its hint; the pending list is gone, an entry without a hint fails generation: DEC-196.

Stage 11 item "Error catalogue: named classes". Extends DEC-020 / DEC-127 (the hierarchy, the lookup and the 46
hand-named classes unchanged) and DEC-157 (the catalogue it reads).

**The schema.** An item of `errors:` in `spec/overrides.yaml` is one of two forms: by hand, `{name, error_code,
description, [also_descriptions], hint}` (the 38 named errors of DEC-020 / DEC-127; DEC-020's checks kept), or a hint
for a catalogue entry, `{entry, error_code, name, hint}`, where `entry` is the entry's pattern (its identity with the
code, DEC-157) instead of a pattern repeated by hand, and `name` the class name the rules below gave it when the hint
was written (a hint without one fails generation, saying `add name: X`). `entry` with `description` fails; an entry
given twice fails; names are unique across both forms. `ErrorDef` keeps its fields with `""` defaults, so the code
that reads hand names is unchanged; a shortcut's `ignore` / `fallback.errors` (DEC-086) may name hand-named errors
only.

**What gets a class.** The generator reads `spec/bot_api_errors.json` (`--errors`, by default next to the spec; a
missing file fails generation). An entry a hand-named error matches (`match_named`, DEC-157: 92 entries at 10.5) is
*covered*: it gets no class of its own, ever, and a hint for it fails generation, so what a hand-named class catches
never shrinks. Every other entry has a name; the entries with a hint become classes (the base for the code, the hint,
a docstring naming the pattern and the texts as sent), after the hand-named ones in `errors.py`, by code and pattern,
with a row each in `NAMED_ERRORS` (still longest pattern first, DEC-020). The generator fails when a hint names no
entry, and when a hinted pattern would take a source text from another named error: every source text of a hinted
entry must find its own class, and every text a hand-named error matched must still find it. At 10.5: 1036 entries,
92 covered, 0 with a hint, 944 without (`python -m codegen` prints the counts, on stderr: the daily job reads `codegen.update`'s stdout); the hint batches of stage 11 add the
classes, and the item "Error catalogue complete" makes a missing hint fail.

**Pairs a hand-named pattern matches.** `MessageIdInvalid` (`message_id_invalid`) also matches
`REPLY_MESSAGE_ID_INVALID` (DEC-157), `NotEnoughRights` 24 entries ("not enough rights to change chat title", "have
not enough rights", …), `ChatNotFound` "private chat not found". They stay covered: each hint fits (the message id of
the reply is not a message of the chat, the right is missing), and a class of their own would change what a released
class catches (`except MessageIdInvalid` would stop catching the reply case). A hand pattern is changed only by its
own DEC.

**The names** (`codegen/error_names.py`), computed for every uncovered entry, hint or not, so adding a hint never
renames another class; every rule depends on the set of entries (and the kept names, rule 6) only, never on the order
of a file:

1. Words: an MTProto code split at `_` (`REPLY_MARKUP_INVALID` → `ReplyMarkupInvalid`, never shortened); a text taken
   as sent (the part its pattern matches, in the first text's case), `'s` and apostrophes dropped (`can't` →
   `Cant`), split at anything not a letter or digit; one-case words capitalized (`URL` → `Url`, `UTF-8` → `Utf8`),
   mixed-case words keep their capitals (`botCommandScope` → `BotCommandScope`, `InputFile`). A name starting with
   a digit starts with `Error`.
2. Stopwords: the articles `a`, `an`, `the`, dropped from texts. The hand names keep `To`, `Is`, `Be`
   (`MessageToEditNotFound`, `MessageIsTooLong`, `MessageCantBeEdited`), and so do these: dropping more made names
   that read badly (`AnimationMustNonEmpty`).
3. Length cap: over 50 characters, a name is cut at the end of its first clause (before `;`, `:`, `,`, `.` and a space)
   if that leaves two words or more, then after the last whole word that fits (`CantRestrictMembersInChat`,
   `TextContainsInvalidUnicodeCharactersAfterDecoding`). 24 names at 10.5.
4. Collisions between entries, any codes: the colliding names take their next words one at a time until they differ
   (three "wrong remote file identifier specified…" entries → `WrongRemoteFileIdentifierSpecified`,
   `…SpecifiedCantUnserializeIt`, `…SpecifiedCantUnserializeItWrong`); then the entries of a code other than the
   group's lowest get their code's class appended (`…Forbidden`; none at 10.5); then a group of one code takes its
   words with the stopwords ("chat is not a forum" / "the chat is not a forum" → `ChatIsNotAForum` /
   `TheChatIsNotAForum`, and `FailedToReuploadFile` / `FailedToReuploadTheFile`); then, by pattern, the second and
   later get `2`, `3`, … ("can't parse keyboard button" / "can't parse KeyboardButton" → `CantParseKeyboardButton` /
   `CantParseKeyboardButton2`, the one case at 10.5).
5. Names taken: the 38 hand names (they win), the names `errors.py` defines, and every public name of the other
   generated modules (the Bot API types, the enums, `Methods`, …) get `Error` appended: `InlineKeyboardButtonError`
   ("inline keyboard button …"), `MenuButtonWebAppError`, the two cases at 10.5. A name still taken, or two entries
   still named alike, fails generation (never at 10.5).

6. Names that exist never change (ROADMAP API rule 1, review round 1). Rules 1-5 alone would rename a class when
   the catalogue changes: a new "can't parse keyboard-button" renumbers `CantParseKeyboardButton2`, a newcomer sorting
   first takes the bare name, a newcomer of a lower code pushes `Forbidden` onto the old one, a longer newcomer or one
   with fewer stopwords makes the old one take more words, a removed entry gives its collider the short name back, a
   new Bot API type adds `Error`. So the name of a class is kept in its hint (`name:`) and is an input from then on:
   in rules 4 and 5 a kept name never takes more words, a suffix, its stopwords or a number; the newcomers do (the
   next free number, their own code's class, their own more words). The hand names were always so.

**Failing loudly.** A kept name that becomes taken (a new Bot API type or generated name equal to it) fails
generation, naming the class: renaming would break user code, so the maintainer decides (a DEC). A hinted entry that
leaves the catalogue (the server no longer sends the text) fails too, with what to do: remove the hint, and so the
class, with a CHANGELOG line, or point the hint at the entry that replaces it (a reworded text), keeping the name. A
deprecated alias kept without an entry was rejected: it would catch nothing, silently.

**Why in the hint.** The names already given are kept where they are reviewed, beside their hints, in a file the
generator already reads: offline and an input, as DEC-120 wants. Rejected: reading the committed `errors.py` back
(a derived file as its own input; deleting it would rename classes, and regenerating from a clean checkout would not
be the same), and a separate pinned-names list (a second key for every hint, written by a tool, that could drift from
the hints).

**The docs table.** The `errors` block (`codegen/docs.py`) has one row per named class, in `errors.py`'s order, its
patterns joined by "or" (`ButtonUrlInvalid` was two rows); a generated block, so no translation changes.

**Rejected.** Names from the lower-case pattern (loses `InputFile`, `BotCommand`); a wider stopword list (above);
a hard cut at a word count (cuts in mid-clause where the first clause reads well); resolving collisions by the
order of the catalogue or of `overrides.yaml` (a new entry or hint would rename others); names computed over the
hinted entries only (the same); accepting a rename when the catalogue changes (breaks user code, rule 6); giving a
covered entry its own class (narrows a released class); names chosen freely for catalogue entries (the `name:` of a
hint is what the rules gave, written down, one more thing to review otherwise); an `Error` suffix on every name
(`ChatNotFoundError` beside `ChatNotFound`; the hand names have none).

## DEC-186. The error catalogue in the daily job: the pin follows the newest commit, a new text fails codegen until hinted — `active`

→ `spec/error_hints_pending.txt` and `--pending` are gone: every entry has its hint, one without fails: DEC-196.

→ The sources are fetched by an earlier step with the token, `codegen.update --error-sources` reads them: DEC-199.

Stage 11 item "Error catalogue in the daily job". Extends DEC-146 (`codegen.update`), DEC-156 (the pin), DEC-185 (the
names, which it leaves as they are).

**The check.** After the docs page, `codegen.update` asks the GitHub REST API for the newest commit of
tdlib/telegram-bot-api's default branch (`codegen.fetch_errors.latest_commit`: `commits?per_page=1`, one call). The
pin's commit: nothing more (the outcome as the docs alone say). A newer one: `make_pin` (DEC-156) fetches that
commit's sources into the run's temporary directory and `codegen.errors_catalogue.extract` (what the extractor's
CLI writes) gives the catalogue. Every network call is made before anything is written; a failure of any of them
(`OSError`, `HTTPException`, `PinError`, `ValueError`) prints `error: fetching the error sources failed: …` and exits
1, like a failed docs fetch. A `parser-failed` run ignores the sources: nothing is written. `update.yml` and
`scripts/update_pr.py` are unchanged: the outputs are the same four keys.

**A newer commit always moves the pin**, even when no error text changed: the new pin and catalogue are written and
the outcome is `changed`, so the PR (with the docs change, if any) carries them. Holding the pin until a text changes
was rejected: every daily run would fetch the 367 files (about 14 MB) again, and the catalogue's `sources` line
numbers would drift from the pinned commit. telegram-bot-api has few commits (mostly a Bot API release), so the
extra PRs are rare; such a PR's title says `0 changes`.

**The block.** The catalogue's part follows the spec diff (DEC-144) in the one `### Bot API changes` block, separated
by a blank line: an `Error sources:` line naming the old and new commits of telegram-bot-api and td (short hashes,
td's once when it did not move; not a change), then `Added errors:` and `Removed errors:` with one `- <code> <text>`
line per error text, the text as sent in backticks (by code and text; the texts of all entries compared as a set,
so a text moving between entries is no change). These lines are counted in the
title like DEC-144's. The version line comes from the spec diff only: a run with only error changes has none.

**A new error text fails codegen until it has a hint.** The item asks for it, while 944 entries still wait for the
hint batches of stage 11. `spec/error_hints_pending.txt` lists those (`<error_code> <pattern>` a line, by code and
pattern, `#` comments); the generator (`--pending`, by default next to the spec; a missing file means none) fails
when an uncovered entry has neither a hint nor a line, naming each with the class name the rules give it and the
`{entry, error_code, name, hint}` to add, and when a line names no entry waiting (hinted, covered, or no longer
sent: remove the line). So the file only shrinks: each hint batch removes its lines, and the item "Error catalogue
complete" deletes the file. The update PR is then a draft with the failing `codegen` check (DEC-146), and so it is
for a hinted entry that is gone or a kept name now taken (DEC-185). `render` / `error_plan` take `pending=None` (no
check), so the unit tests' small catalogues need none.

**Rejected.** The check in `codegen.update` only (`codegen=failure` set by the job while `python -m codegen` passes:
CI on the branch would be green and the maintainer could not reproduce it); a "first seen" field in the catalogue
(the extractor's output would depend on its history, not on the sources); the pending list in `overrides.yaml` (944
lines among the hand-written overrides, read by every override check); a token for the API (DEC-156: six calls on a
moving day, one otherwise).

## DEC-187. Nested errors: a class whose text wraps another error's text, and the entries nested under it — `active`

→ Batch 2a adds the second wrapper, `InvalidFileHttpUrlSpecified` (td's FileManager wraps its URL parser's texts,
none of them a catalogue entry): nothing nested under it, its rows first among the 400 rows as the rule says.
→ Batch 2b adds the third, `WrongRemoteFileIdentifierSpecified` (td's FileManager wraps its base64url decoder's
texts), with two entries whose own texts start with it ("Wrong remote file identifier specified: can't unserialize
it", "…: can't unserialize it. Wrong last symbol", sent whole by td): nested under it, an entry whose pattern already
starts with `"<wrapper pattern>: "` has that pattern as its one row (no prefix twice, no unwrapped row). Such a row
sorts among the wrappers' rows and, longer, before another wrapper's own: a text of a class nested under wrapper B inside
wrapper A's text raises that class, as B's own text inside A's raises B ("the longer pattern"). So the check allows a
class nested under B for a text A wraps only when B's text (`"<B pattern>: "`) is in that inner text; any other text
A wraps still raises A or a class nested under A (review round 1: allowing every nested class let one take A's text).
→ Batch 10a adds two more, found from the catalogue as the rule says: `CantParseJsonEncodedInlineQueryResults`
(Client.cpp wraps the JSON parser's reason for `results` of answerInlineQuery) and `FailedToParseInputPollMedia` (the
reason a `media` / `explanation_media` of sendPoll is no InputPollMedia); nothing nested under them, since their inner
texts are the JSON parser's (no catalogue entries) or shared with other paths. "Can't parse JSON encoded web view
query results <reason>" has no `": "` and stays a plain class (batch 7a's rule). "Failed to parse poll option media:
…" reaches a bot only inside "Can't parse InputPollOption: …", so it waits for batch 10b and its wrapper.
→ Batch 10b adds the 32 "Can't parse <X>: …" wrappers of Client.cpp's request parsing, whose patterns are the start
of longer texts of other classes ("can't parse sticker" of "Can't parse sticker JSON object"): a wrapper from the
catalogue matches `"<pattern>: "`, and the rows by hand come before the wrappers from the catalogue: DEC-189.
→ Among the wrappers from the catalogue the outermost wins, not the longer pattern: DEC-191.
→ A wrapper by hand's rows sort where its own row does among the rows by hand (10.5.0's order), no longer first:
DEC-192.
→ A class nested under a wrapper from the catalogue takes its text also behind an inner wrapper's text (its row
`"<wrapper pattern>: …<entry pattern>"`): DEC-194.

Stage 11 item "Error hints, batch 1a". Extends DEC-185 (the classes from the catalogue) and DEC-020 (the lookup order).

**The case.** td's HTML and Markdown parsers (`parse_html`, `parse_markdown_v2` in MessageEntity.cpp) fail with their
own 400 texts ("Unclosed start tag at byte offset …"), but `parseTextEntities` (SynchronousRequests.cpp:203) sends them
as "Can't parse entities: <text>", and that is what a bot gets. The catalogue lists the inner texts as entries of their
own (the extractor does not follow the wrapping). Matched as they are, a pattern longer than "can't parse entities" took
the full description from the hand-named `CantParseEntities`: `except CantParseEntities` would stop catching it, which
DEC-185 forbids, and the generator's check (on the catalogue's bare texts) did not see it.

**Wrappers.** A named class (by hand or from a hint) whose catalogue entry's texts all end with `"<pattern>: …"`, its
pattern one of its rows, is a wrapper; the generator finds them in the catalogue (`ErrorPlan.wrappers`). At 10.5 one,
`CantParseEntities`; the 37 other entries of that form ("can't parse InputMedia: …", …) become wrappers when they get a
hint. In `NAMED_ERRORS` a wrapper's row and the rows nested under it come first among the rows of their code (longer
first among them), before the longest-first rest: a text a wrapper wraps is never taken by a class not nested under it,
whatever its length. The generator checks it: every catalogue text of the code, wrapped in each wrapper's text, raises
the wrapper, a class nested under it, or another wrapper (a wrapper's own text inside another one: the longer pattern).

**Nested entries.** A hint for an entry gives `parent: <wrapper>` (`ErrorDef.parent`, with `entry` only): its class
subclasses the wrapper (`UnclosedStartTag(CantParseEntities)`), so `except CantParseEntities` still catches it and the
message ends with its own hint. Its rows: `"<wrapper pattern>: <entry pattern>"`, with `…` after `": "` when the entry's
texts do not start with its pattern (`"can't parse entities: …is reserved and must be escaped with the preceding '\"`),
in the wrapper's group; and its pattern alone, among the rest (InvalidCustomEmojiIdentifierSpecified is also sent
unwrapped, from entities and Client.cpp). A parent that is not a wrapper of the entry's code fails generation. A `…` in
a pattern stands for any text, its parts in order (`error_class` and the generator's lookup, `pattern_matches`); no
pattern had one before. Batch 1a nests 18 entries, every parser text of the messages area.

**What the generator cannot tell.** Whether an entry reaches a bot only wrapped is a fact of the call paths, which the
committed catalogue does not hold (the extractor would have to record it, from the sources, which `python -m codegen`
does not read). A hinted entry not declared nested still cannot take a wrapped text (the order above), so the failure
mode left is a hint that is never shown, not a class that shrinks; declaring `parent:` is part of writing the hint, from
the source context of the entry, as for this batch.

**The docs table.** The parser hints quote HTML and Markdown ("<b>", "*", "&lt;"), which the errors block of the docs
(`codegen/docs.py`) wrote as Markdown: a tag would have been HTML on the site. Its patterns and hints are now plain
text made safe (`_plain`: `\`, `` ` ``, `*` and `](` escaped, `&`, `<`, `>` as entities, `|` as before); one older
hint changed on the site with it, `send_<media>` of `MessageIsTooLong`, which was swallowed as a tag. Hints avoid
`[text](url)` all the same: the raw `llms/` files keep the docstrings unescaped, where it would read as a link.

**Rejected.** Hinting the parser texts as plain classes (narrows `CantParseEntities`); leaving them covered by
`CantParseEntities` with no class (the maintainer wants a hint for every error); a separate `WRAPPERS` table in
`errors.py` and a two-step lookup (the one ordered table and the substring test kept, with `…` as the one addition);
nested rows without the unwrapped one (the texts sent bare too, as the custom emoji one, would lose their class).

## DEC-188. The errors table of the docs: the hand-named errors only, a line pointing to the errors reference — `active`

Stage 11 item "Errors table: hand-named errors only". Amends DEC-185 / DEC-187 ("The docs table"); keeps DEC-177's
cap.

**The case.** The `errors` block (`codegen/docs.py`) filled the `## Errors` tables of the guide
(`src/tgforge/AGENTS.md`) and of `docs/pages/handling-updates.md` with a row per named class: 126 rows, about 35.8 KB,
after batch 1b. With 856 catalogue entries still to be hinted, the guide's `## Errors` section would pass DEC-177's
48 KB a `##` section during batch 1c and fail `python -m codegen`; and a table of a thousand rows is no guide.

**The table.** The rows are the named errors by hand only: the items of `errors:` in `spec/overrides.yaml` without
`entry` (DEC-185; 38 at 10.5), read by the block, in `errors.py`'s order as before. After the table, one generated
line: "The other N named errors, from Telegram's error catalogue, are in the errors reference, each with what to do",
N the classes from the catalogue (88 after batch 1b; no line while there are none), the link the site URL of
`reference/errors.md` (`https://tgforge.riadov.app/reference/errors/`): the site makes it relative (DEC-137), a
translation embeds the same block and gets it from the site root (DEC-142), and the raw `llms/` files keep the
absolute URL, which works for an agent; `llms.txt` names the `llms/reference-errors*.md` file of each class, and that
group splits in order like any other (DEC-177). The generated errors reference is unchanged: every named class, nested
ones included, has its entry there with its hint. The guide and the page lose their size problem for good: the section
no longer grows with the hints (`tests/test_error_hints.py` gives every pending entry a class and a long hint and checks
it stays under the cap), and `handling-updates.md`, back under 48 KB, is one `llms/` file again.

**No CHANGELOG line.** The released guide (10.5.0) listed the same hand-named errors; the catalogue classes and their
rows came after it, and the batch lines of `## Unreleased` name the new classes.

**Rejected.** Raising the cap or splitting a `##` section (DEC-177 makes a section over it an error on purpose); a
table per area in the guide (the same growth, spread over sections); the most common catalogue errors in the table too
(a choice to maintain by hand, and the reference already holds every class with its hint).

## DEC-189. Wrappers from the catalogue match "<pattern>: "; the rows by hand come before them — `active`

→ Among the wrappers from the catalogue the outermost wins, not the longer pattern ("Among the catalogue's wrappers
the longer pattern still wins" below no longer holds): DEC-191.
→ The rows by hand keep 10.5.0's order among themselves, a wrapper by hand's family included ("Order" below): DEC-192.
→ The parent of a text several wrappers send (its function's own wrapper, else the first in Client.cpp), and a class
nested under a wrapper from the catalogue taking its text behind an inner wrapper's: DEC-194.

Stage 11 item "Error hints, batch 10b". Amends DEC-187 (the order of the wrappers' rows); keeps DEC-185.

**The case.** Batch 10b hints the 32 "Can't parse <X>: …" texts of Client.cpp (`get_array`, `get_array_generic`
and the single-object parsers), each a wrapper (DEC-187). Most of their patterns are the start of a longer text of
batch 10a's classes: "can't parse sticker" of "Can't parse sticker JSON object" and "… stickers JSON object", "can't
parse botcommand" of "Can't parse BotCommandScope JSON object", "can't parse inputchecklist" of "Can't parse
InputChecklistTask: …". A wrapper's row comes first among its code's rows, so it took those texts, and the generator
failed (a hinted class losing its own text). And the wrapped inner texts include texts of the named errors by hand:
`get_formatted_text` sends a caption's parse error as "Can't parse entities: …" inside "Can't parse InputMedia: …"
(and the InlineQueryResult, InputChecklist, InputChecklistTask, InputPollOption ones), and `get_input_message_text`
"Message text is empty" inside "Can't parse InlineQueryResult: …". At 10.5.0 those raised `CantParseEntities` and
`MessageTextIsEmpty`; the new wrappers, longer and first, would have taken them, and `except CantParseEntities` would
have stopped catching a bad caption in `send_media_group`, which DEC-185 forbids. The generator's check (DEC-187)
wraps the catalogue's texts in each wrapper but allowed any wrapper for them, so it did not see it.

**Rows.** A wrapper from the catalogue (a hinted entry) has the row `"<pattern>: "` instead of its pattern: every
text it wraps holds it (DEC-187's definition of a wrapper), and a longer text that only starts with its words does
not; its docstring names that row. A wrapper by hand (`CantParseEntities`, released) keeps its pattern: a hand
pattern changes only by its own DEC. Nested rows are unchanged (`"<pattern>: <entry pattern>"`).

**Order.** Per code: a wrapper by hand's rows and the rows nested under it; the other rows by hand; the wrappers from
the catalogue and their nested rows; the rest; longer patterns first in each group (`Wrapper.by_hand`,
`_sorted_table`). So a text a class by hand caught at 10.5.0 (when the table held only rows by hand) still raises it,
wherever a wrapper from the catalogue wraps it; and since an entry a pattern by hand matches is covered (DEC-185), no
catalogue class's own text moves; DEC-185's failure "a hinted pattern would take a text of a class by hand" can no
longer happen (the order prevents it), and between catalogue classes it fails as before. Among the catalogue's wrappers the longer pattern still wins (DEC-187): "Can't parse
ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: …" raises
`CantParseShippingOptionPrices`.

**The check.** `_check_wrapped` also looks every wrapped catalogue text up in the rows by hand alone (in the order
above): when one of them takes it, the table must give that class or one nested under it, else generation fails
("a text a named error by hand caught stays its own"). The tests build a table in the wrong order and see it fail.
Batch 2a's and 2b's tests had "message is too long" inside a file wrapper raise the wrapper; a synthetic text, it now
raises `MessageIsTooLong`, as at 10.5.0.

**A class nested under two wrappers.** "sticker not found" comes inside "Can't parse sticker: …"
(`add_sticker_to_set`, `replace_sticker_in_set`) and "Can't parse InputSticker: …" (`create_new_sticker_set`). A
class has one parent (DEC-187): `StickerNotFound` is nested under `CantParseSticker`, and the other form raises
`CantParseInputSticker`, whose hint names it. Two parents (multiple inheritance) were rejected: `except
CantParseSticker` would also catch the text of `create_new_sticker_set`, a class that says it is a "Can't parse
sticker" when Telegram did not say so.

**Order of the classes.** A class nested under a wrapper from the catalogue whose pattern sorts before the wrapper's
would be defined before its base: `errors.py` defines it right after its wrapper instead (no class at 10b; the
classes' order is otherwise unchanged).

**Rejected.** Matching every wrapper with `": "`, the hand one too (changes a released pattern); the longer pattern
alone deciding between a wrapper by hand and one from the catalogue (DEC-187's rule, which let the new wrappers take
`CantParseEntities`'s texts); taking the 10a classes' texts into the wrappers as nested classes (they are no texts a
wrapper wraps: "Can't parse sticker JSON object" has no colon); and leaving the wrappers without a class.

## DEC-190. A parameter the Bot API server reads under another name is sent under both — `active`

Maintainer's decision, 2026-12-16 (Stage 11 item "repost_story sends story_id too").

**The case.** telegram-bot-api, the open-source Bot API server, reads `repostStory`'s story id from a parameter named
`story_id` (`Client.cpp`, `process_repost_story_query`, at the pinned 5df614c and on master, since the method was
added in 0503778a, 2025-08-19), while the Bot API docs, and so tgforge's generated `repost_story`, name it
`from_story_id`. A documented call sent 0 as the id and always failed with "Invalid story to repost specified".

**Decision.** `repost_story` keeps its signature (`from_story_id`, as the docs: ROADMAP API rules, no synonym) and
sends the value under both names. Generally: the section `wire_aliases` of `spec/overrides.yaml` maps a method (docs
name) and a parameter (docs name) to further wire names; the generated method adds one `params` entry per name, right
after its parameter, with the same value. It is a plain entry of `params`, so a JSON and a multipart request carry it
alike, `drop_none` drops it with its parameter, and `MockBot.calls` records it as sent. Shortcuts call the method and
get it too. `api.telegram.org` runs, as far as is known, the same code; a server that read `from_story_id` would
ignore the unknown `story_id` (telegram-bot-api ignores parameters it does not read), so the call works before and
after a fix.

**Checks.** `codegen.overrides` checks the form (names well formed, none given twice, none its parameter's own name);
`codegen.generator.wire_alias_parts` checks against the spec on every regeneration: an unknown method or parameter, or
a further name that is a parameter of the method, fails generation. So a daily Bot API update that renames or removes
`from_story_id`, or documents `story_id`, stops at codegen instead of silently dropping or clashing with the alias.

**Removal.** When the server reads the documented name (seen when the error sources' pin moves, `docs/dev/UPDATING.md`
step 3), the entry is removed with a CHANGELOG.md line, and the hint of "invalid story to repost specified", which
names the workaround, is rewritten. With no entry left the section stays, empty, for the next such case.

**Rejected.** A hand-written `repost_story` (the generated layer is never written by hand, DEC-001); a `story_id`
parameter in the signature (a name the docs do not give, and a call that the docs' own example would break); sending
`story_id` only (breaks once the server reads the documented name); special-casing the method in the transport (the
request building knows no method's parameters).

## DEC-191. The outermost wrapper from the catalogue wins; colliding catalogue names get hand names, never a number — `active`

→ The five classes no Bot API path raises are dropped; their entries are hinted with `inside:`: DEC-192.
→ A class nested under the outermost wrapper takes its text also behind an inner wrapper's text: DEC-194.

Stage 11 item "Error classes: outermost wrapper wins; hand names for colliding catalogue names" (the maintainer's
decision, 2026-12-16, after the batch 10b review). Amends DEC-187 / DEC-189 (which wrapper takes a text inside another)
and DEC-185 rule 4 (its last step); keeps DEC-189's rows by hand first and DEC-187's nested classes.

**The case.** Client.cpp's parsers nest: "Can't parse InlineQueryResult: Can't parse InlineKeyboardButton: …", "Can't
parse ShippingOption: Can't parse shipping option prices: Can't parse LabeledPrice: …", "Can't parse InputStoryArea:
can't parse ReactionType: …". Under DEC-187 / DEC-189 the longer pattern won among the wrappers from the catalogue, so
the class depended on the lengths of two names (`CantParseInputMedia` lost a bad caption entity to
`CantParseMessageEntity`, 27 > 24, but `CantParseInputPollOption` kept it, 29 > 27), and every hint had to say which
one, case by case. And the rules of DEC-185 named one pair only by a number: "can't parse keyboard button" /
"can't parse KeyboardButton" → `CantParseKeyboardButton` / `CantParseKeyboardButton2`, a name that says nothing.

**Outermost wins.** Among the rows of the wrappers from the catalogue and of the classes nested under them (DEC-189's
third group), the row found earliest in the description wins: the outermost wrapper, whose text comes first, as the
request's own structure (the item that was bad is the outer parameter; the inner text says where inside it). A tie
(two rows starting at the same place) goes to the first in the table, longer first, so a class nested under the
outermost wrapper still wins over its parent on its own text ("Can't parse sticker: sticker not found" →
`StickerNotFound`), while one nested under an inner wrapper does not ("Can't parse InputStoryArea: can't parse
ReactionType: invalid reaction type specified" → `CantParseInputStoryArea`). The rows by hand keep DEC-189's place
before them, so every text a class released in 10.5.0 caught still raises it ("Can't parse InputMedia: Can't parse
entities: …" → `CantParseEntities`, "Can't parse InlineQueryResult: Message text is empty" → `MessageTextIsEmpty`);
none of the classes whose texts move is released (10.5.0 had the 38 named errors by hand only).

**How.** `NAMED_ERRORS` keeps its shape and order (public; `MockBot` reads it). `errors.py` adds `_OUTERMOST`, the
`(error_code, pattern)` of those rows (`outermost_rows` in the generator, from DEC-189's groups; 43 at this batch),
and `error_class` scans the rows in order as before, except that among the `_OUTERMOST` rows, contiguous in the table,
it keeps the one whose match starts earliest (`_find`, the generator's `pattern_find`, gives where a pattern with `…`
starts) and returns it at the first row after them. The generator's lookup (`_lookup`) is the same code over the same
table, so its checks see what the runtime does; `_check_wrapped` now demands, for every catalogue text inside every
wrapper's text, the wrapper itself or a class nested under it (its own nested entry's class when that entry is
wrapped), no longer "any wrapper" (DEC-187's "the longer pattern"), and the tests show it fails with the longer pattern
winning instead. Deterministic: the rows and `_OUTERMOST` follow the table's order.

**What it changes.** Every "Can't parse <X>: …" inside another raises the outer class. Five classes are reached by no
Bot API path at the pinned telegram-bot-api (5df614c), as Client.cpp parses their objects only inside another:
`CantParseInputChecklistTask` (inside InputChecklist), `CantParseShippingOptionPrices` (inside ShippingOption),
`CantParseInputRichBlockListItem`, `CantParsePageBlockTableCell`, `CantParseRichMessageButton` (inside InputRichBlock).
They stay (a class is never dropped silently, DEC-185; a server that sends the text alone raises them), and their
hints say where the text arrives and which class it raises; the outer classes' hints list the inner reasons. The
other hints that named an inner class for a nested text were rewritten: `CantParseInputMedia`, `CantParseMessageEntity`,
`CantParseInlineQueryResult`, `CantParseInlineKeyboardButton`, `LoginUrlBotUsernameIsInvalid`,
`CantParseInputChecklist`, `CantParseLabeledPrice`, `CantParseShippingOption`, `CantParseInputRichBlock`,
`CantParseInputRichMessageMedia`, `CantParseSuggestedTipAmount`, `CantParseReactionType`,
`InvalidReactionTypeSpecified`, `CantParseInputStoryArea`.

**Hand names for colliding entries (DEC-185 rule 4 amended).** Rule 4's last step no longer numbers the entries the
other steps left alike: generation fails, naming them, until each one without a class gets a hint whose `name:` is a
hand name that says which it is (`codegen.error_names`). Such a name is kept like any other (rule 6). The pair at 10.5:
"Can't parse keyboard button: …" (Client.cpp:16293, the `button` of savePreparedKeyboardButton) →
`CantParsePreparedKeyboardButton`, "Can't parse KeyboardButton: …" (Client.cpp:11095, a button of a
ReplyKeyboardMarkup's `keyboard`) → `CantParseReplyKeyboardButton`; both unreleased, renamed before any release. A
newcomer alike to a kept name fails the same way instead of taking the next number. No numbered name is left; a test
checks that no name ends in a number its text does not hold.

**Rejected.** The innermost wrapper winning (the most specific reason, but `except CantParseInlineQueryResult` would
miss a bad button of a result, the parameter the bot passed; the maintainer chose the outermost); keeping the longer
pattern (DEC-187: a class by the lengths of two names); a fourth field or a second table instead of `_OUTERMOST`
(changes the public `NAMED_ERRORS`); ordering the rows so that a first match is the outermost (no order can: which
wrapper comes first is in the text, not in the patterns); dropping the five unreachable classes (rule 6, and a later
server may send their texts alone); names chosen freely for any entry (DEC-185: the rules' names stay the default; a
hand name only where the rules cannot tell two entries apart).

## DEC-192. Entries sent only inside another wrapper get no class; the rows by hand keep 10.5.0's order — `active`

Stage 11 item "Error classes: outermost wrapper wins; …", second change (the maintainer's decision, 2026-12-16, after
review round 1). Amends DEC-191 ("What it changes"), DEC-185 (the forms of a hint), DEC-187 / DEC-189 (the order of
the rows by hand); keeps DEC-186 (every entry hinted or pending).

**No class for a text that is never outermost.** Under DEC-191 five wrappers of batch 10b are raised by no Bot API path
at the pinned telegram-bot-api (5df614c): Client.cpp parses their objects only inside another wrapper's
(`get_input_checklist_task` only in `get_input_checklist`, `get_labeled_price_parts` of a ShippingOption only in
`get_shipping_option`, list items, table cells and block buttons only in `get_input_page_block`), so the outer class
always wins. A class that is never raised is noise in `errors.py` and the reference, and `except` on it would be a
trap. They are dropped (unreleased: 10.5.0 had the hand-named errors only): `CantParseInputChecklistTask`,
`CantParseShippingOptionPrices`, `CantParseInputRichBlockListItem`, `CantParsePageBlockTableCell`,
`CantParseRichMessageButton`. Their entries keep a hint (DEC-185/186: every entry has one), in a third form,
`{entry, error_code, inside: <outer wrapper class>, hint}`: no `name`, no `parent`, no class, no row; the hint goes into
the outer class's docstring ("Telegram sends “can't parse PageBlockTableCell: …” only inside this text, and it has no
class of its own: …"), so the reference still shows it. The entry counts as hinted, not pending. On its own its text
raises its code's class.

**Explicit per entry.** No generator can see the call paths (DEC-187, "What the generator cannot tell"), so the
decision is written in each hint. The generator checks what it can: `inside:` goes with `entry` only, without `name`
or `parent` (overrides check); the entry is a wrapper's text (“…: …”); the outer one is a wrapper from the catalogue
of the same code; and the entry's own texts raise no named class (else it would have one after all). A future wrapper
reachable only inside another is found the same way as these five, from the sources while hinting, and hinted with
`inside:`; a wrapper hinted with `name:` keeps its class.

**The rows by hand in 10.5.0's order.** DEC-187 put a wrapper by hand's rows (`CantParseEntities` and the classes
nested under it) first among all rows of their code, and DEC-189 kept them before the other rows by hand. 10.5.0's
table had the rows by hand longest first only, so a description holding both "can't parse entities" and a longer
pattern by hand ("Can't parse entities: … message is too long", or the same inside a catalogue wrapper such as "Can't
parse BotCommand: can't parse entities: group chat was upgraded to a supergroup chat") raised that longer class at
10.5.0 and `CantParseEntities` since batch 1a: 3192 such texts in the review's cross-product, synthetic (no parser
text holds them), but a released class losing a text, which DEC-185 forbids. Now the rows by hand sort as at 10.5.0
(per code, longer first, then by pattern), and a wrapper by hand's nested rows sit right before its own row, so they
take only texts it took at 10.5.0 (a subclass, still caught by `except CantParseEntities`); the wrappers from the
catalogue and the rest come after every row by hand, as before. A test compares every catalogue text, bare, inside
every wrapper's text and inside two of them, with the 10.5.0 table embedded as a fixture
(`tests/fixtures/errors_10_5_0.json`, no git at test time): each raises the class 10.5.0 gave it or a subclass, no
exception.

**Rejected.** Keeping the five classes with a hint saying they are never raised (DEC-191's first version: a class to
catch that never comes); mapping their texts to the outer class with a row of their own (a bare "Can't parse
PageBlockTableCell: …" would raise `CantParseInputRichBlock`, which Telegram did not say); a hint for the entry that
is shown nowhere (the hint rule is for the developer to read); detecting unreachability in the generator (the call
paths are not in the catalogue); leaving the synthetic gap as unreachable (DEC-185's rule is about what a released
class caught, not about what is likely).

## DEC-193. The `dev` group runs the whole test suite: it includes the `docs` group and the `redis` extra — `active`

Maintainer's decision, 2026-12-16 (Stage 11 item "The dev group runs the whole test suite"). Amends DEC-137 and
DEC-139 (the engine was kept out of `dev`).

**The case.** `uv run --group dev pytest -q` skipped tests by what happened to be installed: the 7 tests of
`tests/test_site.py` that run Zensical (only the `docs` job installed it), the Python-Markdown test of
`tests/test_rest.py` (Markdown comes with Zensical), and the redis-py test of `tests/test_state_redis.py` (the `redis`
extra was in no group). So the pass count of the same commit differed between a dev machine, the test jobs and the
`docs` job, and a regression in those tests showed only in the one job that installed their dependency.

**Decision.** The tests stay; `dev` carries what they need. `dev` lists `{ include-group = "docs" }` (PEP 735), so
Zensical stays pinned once, in `docs`, and `tgforge[redis]`, the project's own extra, so the redis-py version is the
extra's range, not a second one. `tests/test_site.py` checks the include and that `dev` names no Zensical of its own.
Zensical has abi3 wheels for Linux, macOS and Windows on x86-64 and arm64 from Python 3.11 (about 20 MB with
`zensical-ui`, less than pyright's Node.js); redis-py is pure Python. The redis test builds clients without
connecting: no server, nothing on the network (the rest use the fakes of the test module). The `importorskip` guards
stay, for someone running the suite in a narrower environment; the `docs` job still installs `docs` alone for the
build, and still runs the site tests with the engine required (`TGFORGE_REQUIRE_ZENSICAL=1`), which the test jobs now
also run. The receiver check of `tests/test_docstring_calls.py`, parametrized over calls on received objects that the
docs never write (decoded types are plain data), collected no case and was reported as skipped: it is one test over
the list now, failing on the first wrong call a docstring or page adds. Running the skipped tests found one stale:
the redis-py test still expected a storage built without `ttl=` to report no expiry, while the default had become 30
days (`DEFAULT_STATE_TTL`); it now expects the default.

**What may still skip.** In the dev group on Linux, nothing. Platform guards remain: `tests/test_deploy_site.py`
(directory symlinks, on Windows without the right to make them) and `tests/test_guide.py` / `tests/test_release.py`
(`uv` not on `PATH`, not the case where the documented commands run).

**Rejected.** Deleting the tests (they pin the engine's findings, DEC-139, and the redis client check); fakes in place
of Zensical, Markdown or redis-py (the tests exist to check the real packages); listing `zensical` and `redis` in
`dev` directly (a second pin to keep in step).

## DEC-194. A class nested under a wrapper from the catalogue takes its text anywhere inside the wrapper's — `active`

→ A reason read from a method's own parameter, and inside wrappers only as a field of their objects, or sent bare
where no wrapper names it, gets a plain class, not a parent ("Unsupported parse_mode"): DEC-195.
→ `InvalidUserIdSpecified`, nested under `CantParseBotCommandScope` here, is a plain class since DEC-197.

Stage 11 item "Error hints, batch 10c". Amends DEC-187 (the rows of a nested entry); extends DEC-189 (one parent for
a text several wrappers send); keeps DEC-191 (the outermost wrapper wins) and DEC-192.

**The case.** Batch 10c hints the texts of a parameter or an item of the wrong JSON type ("… must be an Object",
"Object expected as …", "… must be of type …"). Most reach a bot only inside a batch 10b wrapper, so they are nested
under it (DEC-187), under the wrapper whose text comes first (DEC-191). But Client.cpp's parsers nest: a table cell
that is no object comes as "Can't parse InputRichBlock: Can't parse PageBlockTableCell: RichBlockTableCell must be an
object", a list item as "Can't parse InputRichBlock: Can't parse InputRichBlockListItem: Object expected as
InputRichBlockListItem", a block button as "… Can't parse RichMessageButton: InlineButton must be an Object"; the
inner wrappers have no class (DEC-192), and the outer one is `CantParseInputRichBlock`. A nested row
`"can't parse inputrichblock: richblocktablecell must be an object"` (DEC-187) never matches such a text, so the
class nested under the outermost wrapper would never be raised: a class to catch that never comes, which DEC-192
rejected.

**Decision.** A class nested under a wrapper from the catalogue (not by hand) has the row `"<wrapper pattern>:
…<entry pattern>"`: the `…` (DEC-187: any text, also none) lets its text come directly after the wrapper's or behind
an inner wrapper's text. Among the outermost rows (DEC-191) it starts where its wrapper's row does and, longer, wins
the tie; a wrapper whose text comes earlier still wins ("Can't parse InlineQueryResult: Can't parse InputRichBlock: …
RichBlockTableCell must be an object" raises `CantParseInlineQueryResult`). The five classes nested so before (batch
10b: `FailedToParsePollOptionMedia`, `InvalidUserIdSpecified`, `LoginUrlBotUsernameIsInvalid`, `StickerNotFound`,
`InvalidReactionTypeSpecified`) get the same row, their texts as sent unchanged in class; their docstrings say
"directly or inside another text it wraps". A wrapper by hand's nested rows (`CantParseEntities`) are unchanged: td
wraps its parser's texts once, and those rows are released-order rows (DEC-192). An entry whose own text already
starts with its wrapper's (`WrongRemoteFileIdentifierSpecified…`, DEC-187) keeps its text as its row.

**One parent when several wrappers send a text.** As DEC-189 did for "sticker not found": an entry is nested under the
wrapper of the function that raises it when it has one (`get_sticker_emojis` → "Can't parse emoji list",
`get_mask_position` → "Can't parse mask position", `get_chat_administrator_rights` → "Can't parse
ChatAdministratorRights"), else under the first in Client.cpp (`get_new_sticker` → "Can't parse sticker",
Client.cpp:12277, before "Can't parse InputSticker" of `get_new_stickers`, as `StickerNotFound`; `get_keyboard_button` →
"Can't parse KeyboardButton"; "expected an Object" → "Can't parse BotCommand", its first source); the other wrappers'
texts raise their own classes, whose hints name the reason, and the nested class's hint names them.

**Rejected.** `inside:` for these entries (DEC-192 keeps it for a wrapper's text; a reason sent behind an inner
wrapper is still worth its own class, as the outermost wrapper's subclass); a nested row per inner wrapper (a field
naming the path in each hint, for a choice the `…` makes in one rule); the `…` for every nested row, the wrapper by
hand's too (changes released-order rows for no real text).

## DEC-195. A reason read from a method's own parameter, or sent bare where no wrapper names it, gets a plain class — `active`

Stage 11 item "Error hints, batch 10d" (and its review round 1). Narrows DEC-194's "one parent when several wrappers
send a text"; keeps DEC-187 (a plain class never takes a wrapper's text) and DEC-191.

**The case.** Batch 10d hints the texts of a missing, empty or unknown value. 16 of them come from a parser of an
object Client.cpp reads inside a wrapper (an emoji list, a BotCommandScope, a LabeledPrice, a ShippingOption, a
MenuButton, a StoryArea, a block of a rich message, an InlineQueryResult): they are nested by DEC-194's rule, also
those whose object a method sends alone as well (a RichText in quote_rich_texts of the reply_parameters, the one
result of save_prepared_inline_message, answer_web_app_query and answer_guest_query), as batch 10c did with "keyword
must be a string". Three are different:

- "Unsupported parse_mode": `get_formatted_text` raises it, which has no wrapper of its own and reads the parse_mode
  of every method that sends a text or a caption (send_message, send_photo, edit_message_text, the poll's question and
  explanation, …); only the objects that carry their own parse_mode (an InputMedia, an InputPollOption, an
  InputChecklist, an InlineQueryResult) send it inside their wrapper.
- "Invalid sticker format specified": `get_sticker_format` reads sticker_format of upload_sticker_file and format of
  set_sticker_set_thumbnail, the methods' own parameters; an InputSticker only reuses it for its format.
- "Invalid date-time format specified": `get_date_time_formatting_type` serves a MessageEntity (always inside "Can't
  parse MessageEntity: …") and a RichTextDateTime; its one bare path is a RichTextDateTime in quote_rich_texts, which
  names no MessageEntity.

**Decision.** Such a text gets a plain class (`UnsupportedParseMode`, `InvalidStickerFormatSpecified`,
`InvalidDateTimeFormatSpecified`, a `BadRequest` each). Nested under a wrapper, it would make `except
CantParseInputMedia`, `except CantParseSticker` or `except CantParseMessageEntity` catch an error of a send_message,
an upload_sticker_file or a quote that names no such object. Inside a wrapper's text the wrapper's row comes first
(DEC-187), so "Can't parse InputMedia: Unsupported parse_mode" raises `CantParseInputMedia`, "Can't parse sticker:
Invalid sticker format specified" `CantParseSticker`, and the hints say so; the wrappers' hints keep the reason.

**The rule** (restated in batch 10e's review as one): nest a reason under a wrapper W when every object the function
raising it parses is one W's text reports (at any depth), even if a method also sends such an object alone; give it a
plain class when the function also serves an object W never reports, or reads a method's own parameter. Nested, the
class takes its text bare and anywhere inside W's text; inside another wrapper's text the outermost wrapper still
wins (DEC-191). The 10d cases read so: `get_formatted_text` and `get_sticker_format` read the method's own
parse_mode, sticker_format and format (plain); `get_date_time_formatting_type` serves a MessageEntity and a
RichTextDateTime, and neither "Can't parse MessageEntity" reports a RichTextDateTime nor "Can't parse
InputRichBlock" a MessageEntity of a method's entities (plain); `get_rich_text` parses only RichTexts, all of which
"Can't parse InputRichBlock" reports, a RichText of quote_rich_texts being such an object sent alone
(`UnsupportedRichTextType`, `InvalidRichTextSpecified` nested); `get_inline_query_result` parses only
InlineQueryResults, the one result of save_prepared_inline_message, answer_web_app_query and answer_guest_query being
such an object sent alone (`IsUnsupportedForInlineQueryResult`, `InputMessageContentIsNotSpecified` nested). A text
two functions raise ("Unsupported type specified": a BotCommandScope and a MessageEntity) is judged by the function
of its parent's wrapper (DEC-194) when the other one's text always comes inside another wrapper's text
(`get_text_entity`'s only inside "Can't parse MessageEntity: …"), so the class never takes it.

**Rejected.** Nesting under one of the wrappers (a class that says "Can't parse InputMedia" for a send_message); one
class per wrapper (DEC-189: one parent; DEC-192: no class for a text that is never outermost); `inside:` (the texts
are sent bare too).

**Batch 10e** applies the rule to a function serving two objects. `get_inline_keyboard_button_type` reads the action of
an InlineKeyboardButton (reply_markup, "Can't parse InlineKeyboardButton: …") and of a RichMessageButton (a button of
a rich message block, or the button of a RichTextButton, also sent alone from quote_rich_texts). "Text buttons are
not allowed in the inline keyboard", raised for both, is a plain class: under `CantParseInlineKeyboardButton` it
would catch RichMessageButton errors that wrapper never reports, under `CantParseInputRichBlock` reply_markup's
InlineKeyboardButton errors; wrapped, it raises `CantParseInlineKeyboardButton` or `CantParseInputRichBlock`, whose
hints keep the reason. "Bot username must be empty for login_url buttons in rich messages", raised only for a
RichMessageButton, every one of which "Can't parse InputRichBlock" reports, is nested under `CantParseInputRichBlock`
like batch 10d's `UnsupportedRichTextType`. "Text is too long" (`get_formatted_text`) is plain like "Unsupported
parse_mode".

**Batch 10f** applies the rule to `get_array` / `get_array_generic`, which send "Expected an Array of <X>" for the
list itself, not inside "Can't parse <X>: …" (that wrapper is per item). So the text belongs to the function that
reads the list: a method's own parameter (commands, results, media, options, prices, reaction, areas, message_ids,
…), the reply_markup's rows (`get_reply_markup`, also a method's own parameter), the blocks and media of an
InputRichMessage (`get_input_rich_message`, a method's own rich_message) and the suggested_tip_amounts of an invoice:
plain classes, 23 of the 25 entries (two of them unreachable, below). The items of a list block and the rows of a table's cells are read by
`get_input_page_block`, which parses only blocks, every one of which "Can't parse InputRichBlock" reports: nested
under `CantParseInputRichBlock`. "Can't parse suggested tip amount as Number" (`get_suggested_tip_amount`, read only
through `get_array(…, "suggested tip amount", …)`) is nested under `CantParseSuggestedTipAmount`, whose every text
now raises a subclass; the three other "Can't parse … as (a) Number" texts read a method's own parameter (plain). Two
texts are unreachable at 5df614c, because the field is extracted with `extract_required_field(…, Array)` first
("Field "tasks" / "buttons" must be of type Array"): `ExpectedArrayOfInputChecklistTask`,
`ExpectedArrayOfRichMessageButton`, plain classes whose hints say the Bot API never returns them, as batch 10c's
`ObjectExpectedAsSuggestedPostPrice`; likewise the prices of a ShippingOption and an InputInvoiceMessageContent never
give "Expected an Array of LabeledPrice". With this batch `spec/error_hints_pending.txt` holds no entry; the file and
`--pending` stay until the item "Error catalogue complete", and the two tests that needed an entry without a hint
(`test_a_hint_never_renames_another_entry`, the CLI's pending-list test) now take three hints away or add a
simulated entry to a copy of the catalogue.

## DEC-196. The error catalogue complete: every entry has its hint, an entry without one fails generation — `active`

→ The extractor's misses named below are entries since DEC-197.

Stage 11 item "Error catalogue complete". Ends DEC-186's pending list; keeps DEC-185 (the names, the forms of a hint),
DEC-186's daily check and DEC-192 (`inside:` counts as hinted).

**The case.** The hint batches of stage 11 gave every entry of `spec/bot_api_errors.json` that no named error by hand
matches a hand-written hint (batch 10f the last): a class each, or, for a wrapper's text sent only inside another
wrapper's, a hint in the outer class (DEC-192). `spec/error_hints_pending.txt`, which only shrank, was empty.

**Decision.** The file and the generator's `--pending` go. `python -m codegen.generator` (so `python -m codegen`)
fails when a catalogue entry has no hint, naming each one with the class name the rules give it and the `{entry,
error_code, name, hint}` to add, as before for an entry missing from the list; a new error text of the daily job
therefore fails the update PR's `codegen` check until its hint is written (DEC-186). `render` / `error_plan` take
`complete=True` for that (the CLI's); the unit tests' small catalogues leave it out, so they need no hint for every
entry, and the update tests' copied repository gives each entry of its recorded catalogue a hint
(`tests/fake_github.py`). The count line keeps its "0 catalogue entries without a hint".

**The guide.** The errors section of `src/tgforge/AGENTS.md` (and the page `handling-updates.md`) says what holds now:
every error text found in the Bot API server's sources has a named class, a subclass of the class for its code, whose
message ends with what to do; any other text (an MTProto code the sources never name, a text the extractor misses)
raises the class for its code. Catch the class, never the text: a kept name never changes (DEC-185 rule 6), a text
may.

**What "complete" means.** Complete against the committed catalogue, that is against what the extractor (DEC-157)
finds in the pinned sources. It misses texts whose field name is a C++ default argument in `Client.h` (not among the
pinned files) or is passed through a helper's own parameter ("Can't parse message_ids JSON object", 'Parameter
"checklist" is required', 'Parameter "media" is required'); they raise `BadRequest` until the item "Error catalogue:
texts behind default and passed-through field names" adds them as entries with their hints. One missed source is of a
text the catalogue already has: "Invalid user_id specified" from `get_user_id`'s default (Client.cpp:14154), sent bare
by every method that reads user_id, raises `InvalidUserIdSpecified`, nested under `CantParseBotCommandScope`, so
`except CantParseBotCommandScope` catches a `ban_chat_member(user_id=0)`; that item makes it a plain class (DEC-195)
and must land before the next release, as the hierarchy of a released class never changes (DEC-185).

**Rejected.** Keeping an empty pending file (a second way to leave an entry without a hint, never needed again); a
`--pending` flag without the file (the same); hints generated for the extractor's misses without entries (a class the
catalogue does not back).

## DEC-197. The extractor reads a field name from Client.h's defaults and from a caller's parameter, one level up — `active`

Stage 11 item "Error catalogue: texts behind default and passed-through field names". Extends DEC-157's expansion of a
text built from a parameter (`PSLICE() << "Invalid " << field_name << " specified"`); keeps DEC-195's rule for the
classes and DEC-185 (a released class keeps its hierarchy).

**The case.** DEC-157 substituted a parameter only with the string literals the calls in the same file write for it.
It missed two forms, both at 5df614c (DEC-196): a call that leaves the parameter to its default, declared in
`Client.h`, which was not pinned (`get_message_ids(query.get(), 100)`, `get_user_id(query.get())`); and a caller that
passes its own parameter on (`get_required_string_arg(query, field_name)` inside `get_input_media`,
`get_input_message_contents`, `get_input_checklist`, `get_input_paid_media`, `get_paid_media`, each called with
"media", "checklist", "paid_media" or "extended_media").

**Decision.** `telegram-bot-api/Client.h` is pinned (`BOT_API_FILES` of `codegen.fetch_errors`; the pin keeps
5df614c / f10611e, only the file and its SHA-256 are added). A header is no source of its own: it gives the string
defaults of its declarations (`td::Slice field_name = td::Slice("message_ids")`, `= "sticker"`) to the `.cpp` of its
name, as the `.cpp`'s own declarations do. A call with fewer arguments takes a default when the call's argument count
fits a declaration (at least its parameters before the first default, fewer than all), so another overload's call is
not read as one. A call whose argument is a parameter of the function it is written in is followed one level up
(`PASS_THROUGH_LEVELS`): the literals and defaults the calls of that function pass for it count, anything else keeps
the placeholder form as before. At the pin, three levels give the same catalogue as one.

**td.** The same two forms checked over every pinned td file: the pass-through only adds texts of OptionManager.cpp
(`Option "…" must have integer value`, left out as a user-only file); no td function whose text is built from a
parameter is called with that parameter left to a default, so no td header is pinned. A td header is still no source:
texts in inline functions of td headers stay outside the catalogue, as before.

**The result.** 1041 entries (five new, all request parsing): "Can't parse message_ids JSON object" (forward_messages,
copy_messages, delete_messages, delete_business_messages), 'Parameter "checklist" is required' (send_checklist,
edit_message_checklist), 'Parameter "media" is required' (send_media_group, send_paid_media, edit_message_media,
edit_ephemeral_message_media), 'Parameter "paid_media" is required' and 'Parameter "extended_media" is required'
(sendInvoice / createInvoiceLink through bot.call(); Client.cpp reads them only when non-empty, so the hints say the
Bot API never returns them); and Client.cpp:14154 as one more source of "Invalid user_id specified", whose area becomes
request parsing. Each reads a method's own parameter, so each is a plain class (DEC-195); `InvalidUserIdSpecified`
(batch 10b, unreleased, nested under `CantParseBotCommandScope`) becomes plain too, its hint widened to every user_id
method, and "Can't parse BotCommandScope: Invalid user_id specified" now raises `CantParseBotCommandScope` (DEC-187).
The old/new `error_for` diff over every catalogue text, bare and inside every wrapper, moves no other real text: the
five new texts leave `BadRequest`; the other moves are of synthetic texts inside wrappers that are never outermost
(DEC-192) or inside "failed to parse poll option media", which a bot gets only inside "Can't parse InputPollOption:
…".

**Rejected.** Guessing the field name from the parameter's name (`field_name` says nothing); following a parameter any
number of levels (no text needs it, and each level widens what an overload's call can wrongly give); scanning headers
for error texts (a scope change of DEC-157, not needed by any miss found).

## DEC-198. A hand-written example for every method and shortcut; the generated one only a draft in the failure — `active`

Stage 11 item "Hand example for every method". Amends DEC-119 (the generated default for every method not hand-written);
keeps DEC-128's value and parameter rules, DEC-129 (the `examples` section, the async variant, the checks) and the
tests that run every example on `MockBot` / `AsyncMockBot`.

**The case.** The hand-example batches of stage 11 gave every method and shortcut of the spec and `overrides.yaml` an
entry under `examples:` (batch 9 the last), so no committed docstring holds a generated example any more. The
generated ones were placeholders (DEC-128: a one-item album, a sticker set named `example`, a reused file_id where the
docs want an upload), so a new method should not ship with one.

**Decision.** As for the error hints (DEC-196): `render(..., complete=True)`, the CLI's (so `python -m codegen`'s),
fails when a method or shortcut has no hand-written example, naming each one (`codegen.generator.missing_examples`).
A new method of the daily job therefore fails the update PR's `codegen` check until its example is written
(`docs/dev/UPDATING.md` step 3); a new shortcut fails in the commit that adds it. Without `complete` (the unit tests'
small specs) such a method still gets the generated example, so those tests need no example for each method.

**The draft.** The generated default is kept, only as a draft: the failure prints each missing one's generated call
(the sync variant, DEC-128's rules) in the YAML of `examples:` (`  name: |` and the code under it), so the
maintainer or the agent fixing the update PR starts from a call with the right parameters and positional order
(DEC-161), then makes it realistic as DEC-129 asks. The draft is in the failing check's log, where the work starts;
nothing else needs running.

**Rejected.** Removing the generated default (the value rules, the conditionally required parameters, the wrapping,
~250 lines with their tests): the unit tests of the generator render small specs with no examples and would each
need one, and a new method's author would start from nothing, looking the required parameters and their order up by
hand. A separate `python -m codegen.examples --draft NAME` (the same draft one command later, a second entry point to
keep; the failure already names every missing one). Leaving the generated example in place for a new method (it
would ship a placeholder the docs reject, which the batches removed).

## DEC-199. The daily job's REST API calls carry its default token, in a step of their own before any generated code — `active`

Amends DEC-148 (the token's reach), DEC-156 (no token) and DEC-186 (`codegen.update` fetches the sources).

**The case.** From 2026-12-16 the daily job failed every run with `error: fetching the error sources failed: HTTP
Error 403: rate limit exceeded` (run 50046620078). `codegen/fetch_errors.py` asked the GitHub REST API without a token:
60 calls an hour per IP address, and the hosted runners share their addresses, so other people's jobs use the budget
up. The 403 is the REST API's: the pin was the newest commit (`5df614c`), so the run made one call,
`latest_commit`, and no download; `raw.githubusercontent.com` takes no token and answers its own throttling with 429,
never "rate limit exceeded". So the raw downloads stay as they are, without retry or another route (a 429 there would
fail the run like any network error, and the next day's run tries again).

**Decision.** `fetch_url` sends `Authorization: Bearer <token>` when `GITHUB_TOKEN` (else `GH_TOKEN`, a blank one being
none) is set, and only to a URL whose host is exactly `api.github.com` (no port, no user part), as an unredirected
header: urllib copies ordinary headers to a redirect's target, this one it drops. Never to `raw.githubusercontent.com`,
never printed (an HTTP error names the URL and the reason only). Without a token nothing changes. The job's default
token reads public repositories with 1000 calls an hour per repository; no permission is added.

**Where the token goes.** Not into the `codegen.update` step: DEC-148's amendment keeps the token, which has
`contents: write` and more, out of every step that runs freshly generated code, and that step runs `python -m codegen`
(the generated package imported, in child processes that inherit the environment, and a process of the same user can
read the step's environment anyway). So the fetch is its own step, right before it and after the copy of
`scripts/update_pr.py`, the only other one with `github.token`, in its own `env`: `/usr/bin/python3 -I
codegen/fetch_errors.py --newest --output "$RUNNER_TEMP/error_sources"`. The system interpreter, isolated, runs the
committed script by path before any generated code or any `uv run` (no `.venv` yet); the script is standard library
only, so `-I` (no current directory, no script directory on `sys.path`) loses nothing (`tests/test_workflows.py`
checks its imports). `--newest` (`fetch_errors.newest`) asks for the newest commit and, when it is not the committed
pin, downloads that commit's sources and writes their pin beside them (`error_sources.json` in the output directory,
the committed pin untouched; a stale one removed first). `codegen.update --error-sources DIR`
(`read_error_sources`) then makes no call: no pin there means the pin is the newest; else every file is checked
against the new pin's SHA-256 (a changed one fails, it is not fetched again) and the catalogue extracted, as before. A
missing directory fails the run. Without the flag `codegen.update` fetches itself, as before, through the same two
functions (by hand, with a token if one is set).

**Rejected.** `GITHUB_TOKEN` in the `codegen.update` step (the asked-for fix, but it hands a write token to the step
DEC-148 keeps it out of); popping it from the environment before `python -m codegen` (the parent processes keep it in
their environment, readable by the same user); a second job with a read-only token passing the sources as an artifact
(DEC-148's "second job", more moving parts than one step running committed standard-library code before anything is
generated, which trusts no more than the last step already does); retrying the 403 (the limit is an hour's, a retry
waits it out or fails the same).

## DEC-200. A translated page shows the generated blocks in its language: fixed words in code, descriptions by hand — `active`

Stage 11 item "Translated generated tables, the mechanism" (the maintainer's request 2026-12-17). Amends DEC-142 and
DEC-153 ("translations take those blocks from English when placed"); keeps their fingerprint of a page (which still
leaves the blocks' bodies out), the hand-translation rule and DEC-143's translation-free daily update.

**The case.** The `<!-- generated -->` blocks (bot-options, switches, filters, filter-kinds, errors, shortcuts) were
placed in English on `/uk/`, `/ru/` and `/pl/`, so a translated page showed English headers and descriptions.

**Decision.** `codegen.site` renders each block again for each language (`codegen.docs.render_block`), with two
inputs:
- **The fixed words**, `BLOCK_TEXTS` of `codegen/docs.py`: per language the header of every table, the default cell
  of a required option ("required"), the word joining alternatives ("or", in the errors' texts and the shortcuts'
  types) and the errors' pointer line (`{count}`, `{link}`; the count in brackets, so no plural agreement is needed).
  Few, stable, written once by hand in code beside the English ones (`ENGLISH`); a language of `LANGUAGES` without
  them fails `python -m codegen`, a header with another number of cells fails too. These strings join DEC-142's
  exceptions to DEC-004 (the one non-English text in code), as the item asked for a table in the code.
- **The description cells**, `docs/i18n/<lang>/generated.yaml`, hand-written, one per language (required, may be
  empty): block → row key (the option, filter, error class or shortcut name) → `sha256` (the first 12 hex digits of
  the sha256 of the English text as written in the code, before Markdown escaping) and `text`. A translation is
  escaped like the English cell (`_markdown` or, for the hints, `_plain`), so it is written in the English cell's
  form. The switches share the `bot-options` entries (the same English text, translated once). The file is read with
  PyYAML's `BaseLoader` (every scalar a string: a key `on` stays `on`), a key twice is an error (pasting a stub entry
  beside its old one would otherwise silently keep the last).

**Missing and stale never fail the build.** No entry, an empty `text` or a fingerprint of another English text shows
the English cell. So a new row (a new filter kind, a new shortcut) needs no translation to build, and the daily job
stays translation-free: the descriptions are all hand-written in tgforge (the filters in the generator, the options in
`Bot`'s docstring, the hints and shortcuts in `spec/overrides.yaml`), never Bot API text. `tests/test_i18n.py` lists
every missing or unused entry by language, block and row as a warning, and fails on a stale one: whoever changes an
English description updates its entry in every language, as for a page. Identifiers, defaults, Telegram's error texts
and code spans stay as they are.

**The stub.** `python -m codegen.site --generated-stub <lang>` prints the entries a language lacks or has stale, as
YAML: the English as a comment, the current fingerprint, and the text to write (empty, or the old translation of a
stale entry to bring up to date), so a translator never computes a hash.

**Unchanged.** `llms*`, the guide as shipped (`src/tgforge/AGENTS.md`) and the English `docs/site/` keep the English
blocks; the English block of a page is still the one `python -m codegen.docs` writes. `translations()` skips the
`generated.yaml` files (not pages).

**Rejected.** Translating the blocks inside each translated page (the bodies would go stale with every regeneration,
and the fingerprint deliberately leaves them out); one file for all languages (three translators' edits in one file,
and a language's completeness harder to see); failing on a missing entry (the daily update would need a translation);
the full sha256 (12 hex digits tell texts apart here and keep the file readable); separate `switches` entries (the
same text translated twice, free to drift).

## DEC-200. The site's metadata: JSON-LD of the publisher, OpenGraph, absolute hreflang, robots.txt — `active`

Amends DEC-139 (the theme override requests nothing: it still does, with one more data block), DEC-142 (the hreflang
links) and DEC-143 (the release command sets one more file).

**The case.** A scan of tgforge.riadov.app by an AI-readiness checker (SagBot, 2026-12-17, the maintainer's) found no
JSON-LD, no author or date, no OpenGraph, relative hreflang links (the theme's, to each language's home, without the
page itself or `x-default`) and a `robots.txt` without any rule: the site has none, so Cloudflare, in front of the
VPS, serves its own text of comments only. The front page's title was `Home - tgforge`.

**Decision.** `docs/overrides/main.html` writes out the theme's `site_meta` block instead of extending it, so the
theme's relative hreflang links are gone, and adds: `<meta name="author">` (the publisher); on a page every language
has and that has a canonical URL, `<link rel="alternate" hreflang>` for each language to the same page (the switcher's
per-page links), absolute, with `x-default` → English; OpenGraph (`og:title` = the `<title>`, `og:description`,
`og:site_name` `tgforge`, `og:url` the canonical URL, `og:locale`, `og:image` one 1200×630 PNG) and
`twitter:card`; one JSON-LD block (`{{ … | tojson }}`, which escapes `<`, `>`, `&`): an `Organization` (the publisher:
`Riadov Systems`, `https://riadov.systems/`, a 512×512 PNG logo, `sameAs` its own profiles `https://riadov.app/` and
`https://github.com/riadovsystems`), the `WebSite` (`publisher` → the organization by `@id`) and, on each language's
home page, the package as `SoftwareSourceCode` (repository, PyPI as `sameAs`, MIT, `dateModified`). The front page's
title is `tgforge`, the entity's one name. These values are `extra.publisher`, `extra.package` and `extra.released` of
`mkdocs.yml`; every absolute URL starts with the origin of `site_url`. `extra.released`, the date of the newest
release, is set by `python -m codegen.changelog release X.Y.Z` (with the changelog, `project.version` and
`__version__`), so it is never edited by hand; a test keeps it equal to `CHANGELOG.md`. The footer shows it as
`<time datetime>` (`partials/copyright.html`, the theme's partial without the engine's credit, which was off). The
images are hand-written files of `docs/overrides/assets/images/` (`og.png`, `logo.png`: the favicon's book, drawn by a
browser once; a new design replaces the files). `codegen/site.py` writes `robots.txt` at the site root: every crawler
may read every page, `Content-Signal: search=yes, ai-input=yes, ai-train=yes` (the maintainer's choice: the better
models know tgforge, the better the bots they write with it), and the English sitemap.

**Rejected.** Extending `site_meta` with `super()` and adding absolute links (the theme's relative ones stay beside
them, which is what was flagged); an `Organization` named `tgforge` (the package is not an organization; the publisher
is the one of the footer and the about page, DEC-155); the release date read from an environment variable set by
`scripts/build_site.py` (`!ENV` in `mkdocs.yml`: a plain build would show none, and the configuration no longer loads
as YAML in the tests); the date as front matter of the generated home pages (the pages' text, its anchors and link
checks change for a value of the template); Zensical's social cards (an image per page, needing Cairo on every build
machine); `ai-train=no` (the maintainer allowed training).

## DEC-201. Markdown for agents: an `index.md` beside every page, served for `Accept: text/markdown` — `active`

Amends DEC-139 and DEC-142 (what a build holds) and DEC-138 (the vhost).

**The case.** The same scan as DEC-200: a request for `https://tgforge.riadov.app/` with `Accept: text/markdown` got
HTML. The maintainer's other sites already answer it with Markdown, by one convention of the stack: the build puts an
`index.md` beside every `index.html`, and the vhost (`riadov-agents.conf` of the stack: `.md` is `text/markdown`, the
`Accept` header maps to `$rs_want_md`, a directory URL's `Vary` to `Accept`) rewrites a directory URL to its
`index.md` when Markdown is asked for.

**Decision.** tgforge follows it. `scripts/build_site.py`, after every language is built, copies each page's source
from `docs/site/` (`<lang>/` for a translation) to `<page>/index.md` beside its `index.html` (`index.md` → the
language's root, `<name>.md` and `<dir>/<name>.md` → their directory, `<dir>/index.md` → `<dir>/`), the Markdown the
engine rendered, links to other pages as relative `.md` paths; a source page whose `index.html` is missing fails the
build. The vhost of the stack rewrites in `location /` and sends `Vary` from `$rs_md_vary`; `docs/dev/DEPLOY.md`
("Markdown for agents") names both halves, so a change of one keeps the other. The site's own `llms/` per-topic files
(DEC-163) stay as they are: they are the Markdown of topics, not of pages.

**Rejected.** Cloudflare's "Markdown for Agents" (converts the HTML at the edge, a setting outside the repository and
not on every plan); the `llms/` files as the Markdown of a page (they are cut by topic, not by page, and only in
English); the page's HTML converted to Markdown by the build (a converter dependency for text the build already has).
