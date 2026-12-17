# Updating to a new Bot API version

The maintainer's runbook for the daily auto-update (DEC-143): what the job does, the one GitHub setting it needs,
keeping its schedule alive, the prompt for the review session, who may do what, releasing and the
parser-failure path.
`tests/test_updating_doc.py` checks the names in this file against the code.

## What the daily job does

`.github/workflows/update.yml` runs every day at 05:37 UTC and by hand ("Run workflow" in the Actions tab, or
`gh workflow run update.yml`), only in `riadovsystems/tgforge` (DEC-148). First `codegen/fetch_errors.py --newest`
checks the pinned sources of the error catalogue (DEC-156, DEC-186): it asks GitHub's REST API, with the job's default
token (DEC-199), for the newest commit of tdlib/telegram-bot-api's default branch, and when that is not the pin of
`spec/error_sources.json`, fetches the sources at that commit. Then `python -m codegen.update` fetches the Bot API
docs page and parses it (DEC-146) and re-extracts the catalogue from the fetched sources. Then `scripts/update_pr.py`, the GitHub side (DEC-147). One of four things happens:

- **unchanged**: the new spec is byte for byte `spec/bot_api.json` and the pin is the newest commit. Nothing is
  committed (a page that changed without changing the spec is not committed either). If a parser issue is open, it
  is commented and closed.
- **changed**: a changed spec rewrites the recorded page `tests/fixtures/bot_api.html` and `spec/bot_api.json`; a
  newer commit of the error sources moves the pin (`spec/error_sources.json`) and rewrites `spec/bot_api_errors.json`.
  `python -m codegen` regenerates every derived file, the spec diff (DEC-144) and the catalogue's (an `Error sources:`
  line with the old and new commits, then one line per added or removed error text) go into `CHANGELOG.md` under
  `## Unreleased` as one `### Bot API changes` block, and the checks run (codegen, `ruff format`, pytest, pyright, the site build, and
  the positional order: a method whose positional parameters, DEC-161, differ from the committed spec's is named
  under `### Positional order changed` in the body and fails the check). One
  commit by `github-actions[bot]` on the fixed branch `auto/bot-api-update`, rebuilt from `main`, and one PR with the
  label `bot-api-update`: opened, or its title and body updated. The body holds the same changelog block byte for
  byte and each check's result; any check that is not `success` makes the PR a draft. Then the job dispatches
  `ci.yml` on the branch (`gh workflow run ci.yml --ref auto/bot-api-update`), because a PR opened with the default
  token starts no CI by itself. Once someone else has committed on the branch of an open PR, the job pushes nothing
  and only comments on the PR that a newer docs change exists.
- **parser-failed**: Telegram changed the page layout and the parser raised `DocsParseError`. Nothing is committed and
  no PR is opened; one issue with the label `bot-api-parser` ("The Bot API docs parser failed") is opened, or
  commented with the new error and the run link. See [The parser failed](#the-parser-failed).
- **the run fails**: the page or the error sources could not be fetched (network, or GitHub's REST API limit, 1000
  calls an hour for the job's token). Nothing is written. GitHub e-mails the maintainer about the failed run; the next
  day's run tries again.

A new error text gets no class until it has a hand-written hint, and `python -m codegen` fails until it has one,
naming the entry and the class name to give it (DEC-196): every entry of the catalogue has its hint. A hinted entry
that is gone, or a kept class name that would change (a new Bot API type of that name), fails it too (DEC-185). A new
method fails it as well until it has a hand-written example, the failure printing a draft of it (DEC-198). So such a
PR opens as a draft with the failing `codegen` check, fixed on its branch.

You get a GitHub notification for each new PR, issue and comment. No Telegram notification: follow @BotNews for
announcements.

## One-time GitHub setting

In the repository: Settings → Actions → General → Workflow permissions: tick **"Allow GitHub Actions to create and
approve pull requests"** (without it the job cannot open the PR). The default workflow permissions stay **"Read
repository contents and packages permissions"**: every workflow asks for what it needs itself (DEC-143).

## Keeping the schedule alive: the 60-day pause

GitHub disables scheduled workflows in a public repository after 60 days without repository activity (no commit,
issue or PR activity). The job does not keep itself alive: that would need commits of its own on `main` or another
token (DEC-143).

How it shows:

- the Actions tab: the `update` workflow's last run is old, and its page shows a banner saying the scheduled
  workflow was disabled for lack of activity;
- GitHub's notice e-mail, sent shortly before it disables the workflow.

To re-enable: "Enable workflow" on the `update` workflow's page in the Actions tab, or

```sh
gh workflow enable update.yml
```

Then start one run by hand (`gh workflow run update.yml`) to catch up on any docs change missed meanwhile.

## Who does what

The review runs in Claude Desktop (the Code tab, the same Claude Code agent) opened in the repository, on the
maintainer's machine. Claude does the first column on its own; everything in the second waits for the maintainer's
explicit OK in that session, given for that step (an OK for one push is not an OK for the next).

| Claude alone | Only after the maintainer's explicit OK |
| --- | --- |
| Reading the PR, its body and its CI runs | Every `git push` (the PR branch, `main`) |
| Reviewing the generated diff | Marking the PR ready for review (`gh pr ready`) |
| Local edits and commits on `auto/bot-api-update` | Merging the PR, with squash (`gh pr merge --squash --delete-branch`) |
| The full checks (below) | The release commit: `python -m codegen.changelog release X.Y.Z` + `uv lock` |
| Drafting `CHANGELOG.md` lines under `## Unreleased` | The tag `vX.Y.Z` and its push (publishes to PyPI and creates the GitHub Release) |
| Dispatching CI on the branch after an approved push | The site deploy after the release run is green (DEPLOY.md, DEC-138) |

The release version follows DEC-002 and the tools check it: `X.Y` is the Bot API version of the spec; `Z` is `0` for a
new Bot API version, else the previous `Z` + 1 (a docs revision of the same version).

The site deploy runs on the VPS over the maintainer's SSH alias for it (e.g. `ssh vps`). On Windows, SSH runs from
PowerShell: the key is in the Windows ssh-agent, which Git Bash does not see. The command is DEPLOY.md's container
command with no `ARGS`, so the script deploys the newest `v*` tag (DEC-138). First, on the VPS, check out the new tag
(`cd /opt/stack/libs/tgforge && git fetch --tags origin && git checkout --detach vX.Y.Z`), because the checkout's own
copy of the script is the one that runs:

```sh
cd /opt/stack/libs/tgforge
docker run --rm \
  -v /opt/stack/libs/tgforge:/src -v /opt/stack/sites/tgforge.riadov.app:/site \
  -v tgforge_uv_cache:/root/.cache/uv -w /src -e UV_LINK_MODE=copy \
  ghcr.io/astral-sh/uv:python3.13-bookworm \
  sh -c 'git config --global --add safe.directory /src && python scripts/deploy_site.py --root /site ARGS'
```

with `ARGS` left out (the last line ends `--root /site'`). Agents never deploy without that OK (`AGENTS.md`); in the
review session Claude runs this only when the maintainer has said so for this release.

## The prompt for the auto PR

When the `bot-api-update` PR appears, open Claude Desktop, the Code tab, in the repository checkout, and paste:

```text
The daily auto-update opened a Bot API update PR on the branch auto/bot-api-update (label bot-api-update).
Work in this repository; read AGENTS.md, docs/dev/UPDATING.md, docs/dev/DECISIONS.md (DEC-002, DEC-012, DEC-138,
DEC-142, DEC-143 ... DEC-149, DEC-185, DEC-186, DEC-196) first. Commands go through `uv run --group dev ...`; on Windows a bare Python is
`py -3`, and SSH runs from PowerShell by the maintainer's SSH alias for the VPS (e.g. `ssh vps`).

1. Check out the branch: `git fetch origin` and `git switch auto/bot-api-update` (or `gh pr checkout` with the PR).
   Read the PR (`gh pr view auto/bot-api-update`): its body holds the CHANGELOG.md block and each check's result.
   Read the CI run the job started: `gh run list --workflow ci.yml --branch auto/bot-api-update`, then
   `gh run view <id> --log-failed`.
2. Review the generated diff against main (`git diff main...auto/bot-api-update`): spec/bot_api.json, the
   regenerated src/tgforge/_generated/, docs blocks, llms.txt / llms-full.txt and docs/site/. Derived files are
   never edited by hand: fix the generator, spec/overrides.yaml, the parser or a docstring, then run
   `uv run --group dev python -m codegen`.
3. Every new error text (the body's "Added errors") needs a hand-written hint, and every new method a hand-written
   example; the codegen check fails until the hint and the example exist. A hint goes under `errors:` in
   spec/overrides.yaml as `{entry, error_code, name, hint}` with the name the failing `python -m codegen` prints (never renaming a kept
   class: a newcomer colliding with one takes the longer name, DEC-185); it says what the error means and how to fix
   it, from the source context (the entry's `sources` in spec/bot_api_errors.json at the pinned commit). A hinted
   entry under "Removed errors" fails codegen too: remove its hint (and so its class) with a CHANGELOG.md line, or
   point the hint at the entry that replaces it, keeping the name. An example goes under `examples:` in
   spec/overrides.yaml: the failing `python -m codegen` prints a draft of each missing one from the method's required
   parameters (DEC-198), to make realistic as the others are (DEC-129) and to run with the tests. For each new method or type also decide and, where useful, add: shortcuts and conveniences
   (`shortcuts:` in spec/overrides.yaml, or the convenience layer), and guide / README text. List what you chose not
   to add, and why.
   If the body lists methods under "Positional order changed", pin each one's old list with an override under
   `positional:` in spec/overrides.yaml (DEC-161), so positional calls keep their meaning, then rewrite
   tests/fixtures/positional.txt with `uv run --group dev python -m codegen.positional -o
   tests/fixtures/positional.txt` and review its diff; a new method keeps the rule's list (or an override if it
   reads badly).
   Each entry under `wire_aliases:` in spec/overrides.yaml (DEC-190) works around a Bot API server that reads a
   parameter under another name than the docs give. When the error sources' pin moves, look the parameter up in the
   new Client.cpp: once the server reads the documented name, remove the entry with a CHANGELOG.md line (the hint
   that names it too); codegen fails by itself if the docs rename or remove the parameter.
4. Keep translations in sync (AGENTS.md, DEC-142): a change to the README or the guide src/tgforge/AGENTS.md is
   translated by hand into docs/i18n/uk/, docs/i18n/ru/ and docs/i18n/pl/, and each fingerprint line is taken from
   `uv run --group dev python -m codegen.site --source <page> -o <scratch file>`.
5. The DEC-012 cross-check (tests/test_cross_check.py) fails on a new Bot API version until its reference is
   refreshed. If PaulSonOfLars/telegram-bot-api-spec has a commit regenerating this version, refresh
   tests/fixtures/telegram-bot-api-spec/ from it (api.json, README.md: commit and SHA-256) and DEC-012; otherwise
   report that it does not exist yet and leave the test red.
6. Draft the hand-written CHANGELOG.md lines under `## Unreleased` (conveniences, fixes, deprecations, DEC-002);
   the `### Bot API changes` block is generated, do not edit it.
7. Run the full checks: `uv run --group dev ruff check --fix .`, `uv run --group dev ruff format .`,
   `uv run --group dev pytest -q`, `uv run --group dev pyright`, `uv run --group dev python -m codegen` with no
   diff afterwards (`git status` clean), and the site build `uv run --group docs python scripts/build_site.py`.
   A dependency change needs `uv lock` in the same commit: the workflows run `uv run --locked` (DEC-158), so a stale
   `uv.lock` fails them; `uv lock --check` tells.
8. Commit on auto/bot-api-update (local commits need no OK). Then report: what changed, what you added, the
   check results, open questions.

Gates. You may do steps 1-8 alone. Stop and ask the maintainer, and wait for an explicit OK for that step, before:
- every git push; after an approved push, if CI did not start, `gh workflow run ci.yml --ref auto/bot-api-update`;
- marking the PR ready (`gh pr ready`) and merging it (squash: `gh pr merge --squash --delete-branch`);
- the release commit on main: `uv run --group dev python -m codegen.changelog release X.Y.Z`, then `uv lock`
  (X.Y = the spec version; Z = 0 for a new Bot API version, else the previous Z + 1), and its push;
- the tag vX.Y.Z and its push, which publishes to PyPI and creates the GitHub Release (release.yml);
- the site deploy, only after the release run is green: docs/dev/DEPLOY.md's container command with no ARGS over
  the maintainer's SSH alias for the VPS, as docs/dev/UPDATING.md says.
Never tag, publish or deploy without that OK.
```

After the merge, the next daily run rebuilds `auto/bot-api-update` from `main` (the merged branch was deleted, or no
open PR uses it).

## Releasing

A release `X.Y.Z` (DEC-002: `X.Y` the spec's Bot API version, `Z` `0` for a new Bot API version, else the previous
`Z` + 1) is prepared on `main` by one commit "Release X.Y.Z prepared", after the `## Unreleased` lines of
`CHANGELOG.md` are checked against what landed (one line per user-visible change, DEC-145):
`python -m codegen.changelog release X.Y.Z` (which also sets `__version__` in `src/tgforge/__init__.py`, DEC-150,
and the site's release date, `extra.released` of the site configuration, DEC-201) and
`uv lock`. Nothing is published yet. (The first release, `10.5.0`, was prepared by the commit "Stage 10.8: first
release 10.5.0 prepared"; this section was "First release" until 10.5.1.) The maintainer's checklist, in order:

1. On PyPI, the project `tgforge` → Publishing: the Trusted Publisher is still owner `riadovsystems`, repository
   `tgforge`, workflow `release.yml`, environment `pypi`. On GitHub, Settings → Environments: `pypi` exists (with any
   protection rules you want, e.g. a required reviewer).
2. Push `main` (`git push origin main`) and wait for `ci.yml` to be green on it.
3. Tag the release commit and push the tag: `git tag vX.Y.Z` and `git push origin vX.Y.Z`. This runs `release.yml`.
4. The release run is green: `build` (tag check, notes, tests, `uv build`, `twine check --strict`), `publish` (PyPI),
   `github-release` (`gh run list --workflow release.yml`, `gh run view <id>`).
5. Check https://pypi.org/project/tgforge/X.Y.Z/ (the README renders, every link works, "Development Status ::
   3 - Alpha", the Documentation link) and the GitHub Release `vX.Y.Z` (its notes are the `## X.Y.Z` section of
   `CHANGELOG.md`, the sdist and the wheel attached).
6. In a fresh virtual environment: `pip install tgforge==X.Y.Z`, then
   `python -c "import tgforge; print(tgforge.__version__, tgforge.BOT_API_VERSION)"` prints `X.Y.Z X.Y`.
7. Deploy the site (on the VPS, first check out the new tag, then DEPLOY.md's container command with no `ARGS`, over
   `ssh vps`, as in [Who does what](#who-does-what)): it deploys the newest tag, `vX.Y.Z`.

## The parser failed

An open `bot-api-parser` issue means Telegram changed the docs page layout: the parser could not read it, so there is
no spec to review and no PR. The issue body holds the parser's error.

1. Record the new page outside the recorded fixture: `uv run --group dev python -m codegen.fetch_docs --output <scratch
   file>` (the committed `tests/fixtures/bot_api.html` stays the old page).
2. Reproduce: `uv run --group dev python -m codegen.parser --html <scratch file> --out <scratch spec>` fails with the
   issue's error.
3. Fix the parser (`codegen/parser.py`) with tests on a small piece of the new layout, keeping the recorded page
   parsing to the same spec (the parser tests and `python -m codegen` without diff stay green).
4. Check the whole update locally on a scratch branch: `uv run --group dev python -m codegen.update --html <scratch
   file>` now reports `changed` or `unchanged`, not `parser-failed`; discard those changes (the job makes them).
5. Commit the parser fix through a normal PR to `main` (the push and the merge are the maintainer's, as above).

The issue closes itself: the next good run of the job (`unchanged` or `changed`) comments and closes it, and on
`changed` opens the update PR. To not wait for the next day, start a run by hand (`gh workflow run update.yml`).
