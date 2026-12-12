"""The primitives that differ between the flavours, a pair of hand-written modules with the same names (DEC-162).

``aio`` is over ``asyncio``, ``sync`` over ``threading``; the runtime under ``tgforge._async`` imports ``aio`` and its
generated copy under ``tgforge._sync`` imports ``sync`` (``codegen/unasync.py`` maps the one to the other). The two
export the same names with the same signatures, minus ``async`` (``tests/test_unasync.py``), and are the only runtime
code written twice. ``files`` holds the blocking ``.part`` file of a download, shared by both (``AsyncBot`` runs its
calls in a worker thread). Private; names here may change at any release.
"""
