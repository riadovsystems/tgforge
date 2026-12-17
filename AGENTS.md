# AGENTS.md

Guide for AI agents working **on** tgforge. Agents writing bots **with** tgforge read `src/tgforge/AGENTS.md`, shipped in
the package and printed by `python -m tgforge agents` (DEC-117).

## Read first

- `docs/dev/ROADMAP.md` — requirements, layout, API rules, stages.
- `docs/dev/DECISIONS.md` — before any architectural choice; add a DEC entry for new ones.
- `docs/dev/BACKLOG.md` — take the first open item. "Split stage N into items" is an item too: write the items into
  the backlog (no code), commit, and the next iteration takes the first new one.

## Rules

- Regenerate with `uv run --group dev python -m codegen`: it rewrites every derived file (`src/tgforge/_generated/`, the
  `<!-- generated: name -->` blocks of the docs, `llms.txt` / `llms/` / `llms-full.txt`, `docs/site/`) from the
  committed spec, overrides and code, without network; CI fails on any diff (DEC-120). Derived files are never edited by
  hand: change the generator, `spec/overrides.yaml`, the parser, a docstring, `codegen/docs.py`, `codegen/llms.py` or
  `codegen/site.py`, then regenerate. Regenerating without changes must produce no diff. A new derived file is one
  entry in `STEPS` of `codegen/__main__.py`; a new generated list one entry in `BLOCKS` of `codegen/docs.py`.
- The runtime is written once (DEC-162, DEC-178, DEC-184): async code under `src/tgforge/_async/` (hand-written:
  the bot's requests, state, dispatch, polling and webhook, the servers, the mock bots, the redis commands) and
  `src/tgforge/_sync/`, derived from it by `codegen/unasync.py` (a step of `python -m codegen`), never edited by hand: a
  change to the sync runtime is made in its `_async/` source, then regenerate. A name the sync code needs renamed is
  one entry in `RENAMES` of `codegen/unasync.py`; a primitive that differs between the flavours is one name in both
  `src/tgforge/_io/aio.py` and `src/tgforge/_io/sync.py`, the only runtime code written twice
  (`tests/test_parallel_code.py` fails on any other twin). Docstrings and comments are copied as they are, so they are
  written for both bots. The sans-IO logic both use lives in `src/tgforge/_core/` (and `src/tgforge/state/_session.py`,
  `_redis.py`); the public modules (`bot.py`, `dispatcher.py`, `testing.py`, `state/redis.py`) keep only the class
  docstrings, the constructors and what differs in signature.
- The docs site (DEC-137 … DEC-139, DEC-142): every file under `docs/site/` is derived (written by `codegen/site.py`,
  the last step of `python -m codegen`, which removes any file there it did not write), never edited by hand; change the
  README (the front page, the site's index), the guide, a page of `docs/pages/`, a docstring, an example or
  `codegen/site.py`. `docs/pages/<page>.md` are the site's own hand-written English pages (the topic pages of
  `TOPIC_PAGES` in `codegen/docs.py`, once the README's sections, DEC-163; `about.md`: the publisher and the privacy
  note, kept true to the site, DEC-155), each placed at the site root and translated like the README. `mkdocs.yml` (theme, `nav`, `site_url`),
  the language configs `mkdocs.uk.yml` / `mkdocs.ru.yml` / `mkdocs.pl.yml` (inheriting it, for `docs/site/<lang>/`), the
  theme override `docs/overrides/` and the translations `docs/i18n/<lang>/<page>` (each starting with the fingerprint
  line of its English source, written by `uv run --group dev python -m codegen.site --source <page> -o <path>`, not a
  shell redirect, which in PowerShell adds a BOM or writes UTF-16) are hand-written; a new page must be listed in its
  language's `nav`. Check a site change with the one strict build of every language, `uv run --group docs python
  scripts/build_site.py` (into `build/site/`, ignored by git).
- Translations (DEC-142, DEC-153): changing an English hand-written page (the README, the guide `src/tgforge/AGENTS.md`,
  a page of `docs/pages/`) means updating every translation, `docs/i18n/uk/<page>`, `docs/i18n/ru/<page>` and
  `docs/i18n/pl/<page>`, and their fingerprint lines in the same commit: translate the change by hand (never
  machine-translated by code or CI), then take the new first line from `uv run --group dev python -m codegen.site
  --source <page> -o <scratch file>`; `tests/test_i18n.py` fails on a stale fingerprint and names the new line. A new
  hand-written page (a new file of `docs/pages/`) gets every translation, started with `--source <page> -o
  docs/i18n/<lang>/<page>`, and its `nav` entry in every language config; `python -m codegen` fails while one is
  missing. A generated block is rendered in each language (DEC-200): its headers from `BLOCK_TEXTS` of
  `codegen/docs.py`, its description cells from `docs/i18n/<lang>/generated.yaml` (hand-written; the entries to fill,
  with the English and the fingerprints, from `uv run --group dev python -m codegen.site --generated-stub <lang>`). A
  new or changed English row shows in English until translated; changing the English text of a translated row (a
  `Bot(...)` option, a filter, a named error's hint, a shortcut) makes its entry stale, which `tests/test_i18n.py`
  fails on until every language's entry is updated.
- The site is deployed by the maintainer only, by hand on his VPS with `scripts/deploy_site.py` (`docs/dev/DEPLOY.md`,
  DEC-138). Agents may change and test the script offline, never run it against the VPS, and never deploy, except the
  post-release deploy in `docs/dev/UPDATING.md` after the maintainer's explicit OK for that release (DEC-143).
- Public names follow the Bot API docs in snake_case (ROADMAP, "API rules"). Do not invent synonyms.
- Every change comes with tests. Tests never touch the network: use recorded fixtures, `httpx.MockTransport` and
  `MockBot` / `AsyncMockBot` (`tgforge.testing`, DEC-115).
- Before committing: `uv run --group dev ruff check --fix .`, `uv run --group dev ruff format .`,
  `uv run --group dev pytest -q` — all green. The `dev` group includes the `docs` group and the `redis` extra, so the
  whole suite runs and nothing skips (DEC-193); keep it so when a test needs a new package.
- A dependency change (`pyproject.toml`) comes with `uv lock` in the same commit: the workflows run `uv run --locked`
  (DEC-158), so a stale `uv.lock` fails CI. `uv lock --check` tells.
- Mark the item done in `docs/dev/BACKLOG.md`; record non-obvious choices in `docs/dev/DECISIONS.md`.
- A user-visible change made by hand (a new or changed public name or behaviour, a fix, a deprecation, a convenience)
  adds one line under `## Unreleased` of `CHANGELOG.md` in the same commit (DEC-143, DEC-145): it becomes the release
  notes. Never edit a released `## X.Y.Z` section or the daily job's `### Bot API changes` block, and never rename
  `## Unreleased` by hand (`python -m codegen.changelog release X.Y.Z` does it, in the maintainer's release commit).
- English everywhere in the repository (DEC-004), except `docs/i18n/`, the one place not in English (with the
  translated labels of the language configs, DEC-142, and the blocks' fixed words in `BLOCK_TEXTS` of
  `codegen/docs.py`, DEC-200).
- Never publish releases or push tags; releases are made by the maintainer. The one exception: in the
  `docs/dev/UPDATING.md` review session the release tag is pushed only after the maintainer's explicit OK (DEC-143).
- The daily Bot API update PR, the parser issue and the release steps: `docs/dev/UPDATING.md` (DEC-143), whose gates
  are the maintainer's OK.
