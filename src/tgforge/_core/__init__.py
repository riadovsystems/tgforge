"""The runtime logic both bots share and that does no I/O (DEC-162, step 1: sans-IO).

No socket, no HTTP call, no sleep or wait, no thread or task (a lock held for a moment around shared bookkeeping
excepted): what is left of the dispatcher and the bot is the part that waits or runs user code, per flavour
(``tgforge.dispatcher``, ``tgforge.bot``). Private; names here may change at any release.

- ``log``: the ``tgforge.dispatcher`` logger and how its records name an update.
- ``context``: building an update's ``Context``, its author, chat and state key (DEC-067, DEC-068).
- ``registry``: a registered handler or middleware, the arity checks, the ``admin_only=`` answers (DEC-052, DEC-057).
- ``checks``: filter evaluation on ``Bot`` and the check of what a ``Bot`` call returned (DEC-052, DEC-053).
- ``albums``: album grouping (DEC-089, DEC-109).
- ``updates``: the update-id window of ``process_update`` (DEC-168) and a batch's undecodable updates (DEC-044).
- ``receiving``: the defaults of ``run_polling`` / ``run_webhook``, the polling offset and backoff (DEC-062, DEC-063).
- ``dispatcher``: ``DispatcherCore``, the base of both dispatchers: the handler registry and the registration checks,
  the receiving options, album collection, the batch and webhook work, the skipped-update and error logging.
"""
