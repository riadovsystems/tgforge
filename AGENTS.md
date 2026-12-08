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
  `<!-- generated: name -->` blocks of the docs, `llms.txt` / `llms-full.txt`) from the committed spec, overrides and
  code, without network; CI fails on any diff (DEC-120). Derived files are never edited by hand: change the generator,
  `spec/overrides.yaml`, the parser, a docstring, `codegen/docs.py` or `codegen/llms.py`, then regenerate. Regenerating
  without changes must produce no diff. A new derived file is one entry in `STEPS` of `codegen/__main__.py`; a new
  generated list one entry in `BLOCKS` of `codegen/docs.py`.
- Public names follow the Bot API docs in snake_case (ROADMAP, "API rules"). Do not invent synonyms.
- Every change comes with tests. Tests never touch the network: use recorded fixtures, `httpx.MockTransport` and
  `MockBot` / `AsyncMockBot` (`tgforge.testing`, DEC-115).
- Before committing: `uv run --group dev ruff check --fix .`, `uv run --group dev ruff format .`,
  `uv run --group dev pytest -q` — all green.
- Mark the item done in `docs/dev/BACKLOG.md`; record non-obvious choices in `docs/dev/DECISIONS.md`.
- English everywhere in the repository (DEC-004).
- Never publish releases or push tags; releases are made by the maintainer.
