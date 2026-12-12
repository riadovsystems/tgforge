# Generated from src/tgforge/_async/__init__.py by `python -m codegen` (codegen.unasync). Do not edit by hand.
"""The runtime both bots run, written once (DEC-162): ``tgforge._async`` is hand-written async code, ``tgforge._sync``
is generated from it by ``codegen/unasync.py`` (``python -m codegen``) and never edited by hand.

- ``bot``: the request core, the base of the bot classes: the request with its retries and flood waits, the rate
  limiter's wait, uploads, downloads, broadcasts, ``deep_link`` and ``close_client`` (DEC-045, DEC-085, DEC-091,
  DEC-092).
- ``state``: the per-key locks, the ``bot.state(...)`` handle and the session of an update (DEC-070 … DEC-078).
- ``dispatch``: the dispatch chain, the base of the dispatchers: running an update through middleware, filters, the
  handler and the error handler, the write-back and the auto-answer, and ``process_update`` (DEC-043, DEC-044,
  DEC-087, DEC-089, DEC-168, DEC-181).
- ``receiving``: receiving updates, the base of the dispatchers: ``run_polling`` and ``run_webhook`` with their
  workers, ``stop_polling`` / ``stop_webhook``, the album timer and its hand-over, background work and the graceful
  shutdown (DEC-046, DEC-047, DEC-063, DEC-065, DEC-094, DEC-109, DEC-182, DEC-183).
- ``webhook_server``: ``run_webhook``'s server, a connection read and answered (DEC-065, DEC-159, DEC-183).
- ``health_server``: the health endpoint of ``run_polling(health_port=…)`` (DEC-152, DEC-183).
- ``mock``: the mock bots' base: feeding updates, the fed errors, the recorded call and the fake transport (DEC-115,
  DEC-126, DEC-184).
- ``redis``: the redis storages' commands over their client, and the client's protocol (DEC-080, DEC-184).

``tgforge.state`` is imported first: it re-exports the handles defined here, so it is loaded before them whichever of
the two is imported first. Private; names here may change at any release.
"""

import importlib

importlib.import_module("tgforge.state")  # loaded first: see the docstring
