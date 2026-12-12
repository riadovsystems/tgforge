# Generated from src/tgforge/_async/__init__.py by `python -m codegen` (codegen.unasync). Do not edit by hand.
"""The runtime both bots run, written once (DEC-162): ``tgforge._async`` is hand-written async code, ``tgforge._sync``
is generated from it by ``codegen/unasync.py`` (``python -m codegen``) and never edited by hand.

- ``state``: the per-key locks, the ``bot.state(...)`` handle and the session of an update (DEC-070 … DEC-078).

``tgforge.state`` is imported first: it re-exports the handles defined here, so it is loaded before them whichever of
the two is imported first. Private; names here may change at any release.
"""

import importlib

importlib.import_module("tgforge.state")  # loaded first: see the docstring
