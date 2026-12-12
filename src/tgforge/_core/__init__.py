"""The runtime logic both bots share and that does no I/O (DEC-162, step 1: sans-IO).

No socket, no HTTP call, no sleep or wait, no thread or task (a lock held for a moment around shared bookkeeping
excepted): what is left of the dispatcher, the bot and the servers is the part that waits or runs user code, per flavour
(``tgforge._async``, generated into ``tgforge._sync``, and the ``tgforge._io`` pair). Private; names here may change
at any release.

- ``log``: the ``tgforge.dispatcher`` and ``tgforge.bot`` loggers, and how the dispatcher's records name an update.
- ``context``: building an update's ``Context``, its author, chat and state key, and the slot holding an update's
  ``Context`` and session (DEC-067, DEC-068, DEC-077).
- ``registry``: a registered handler or middleware, the arity checks, the ``admin_only=`` answers, the one call of
  ``call_next`` (DEC-052, DEC-057, DEC-059).
- ``checks``: the check of what a ``Bot`` call of the user's function returned (DEC-052).
- ``albums``: album grouping (DEC-089, DEC-109).
- ``updates``: the update-id window of ``process_update`` (DEC-168) and a batch's undecodable updates (DEC-044).
- ``receiving``: the defaults of ``run_polling`` / ``run_webhook``, the polling offset and backoff (DEC-062, DEC-063).
- ``dispatcher``: ``DispatcherCore``, the base of both dispatchers: the handler registry and the registration checks,
  the receiving options, album collection, the batch and webhook work, the skipped-update and error logging.
- ``requests``: building a request, its body, files and timeouts (DEC-025, DEC-027, DEC-160).
- ``defaults``: the bot's defaults and how they fill a call (DEC-084); ``splitting``: the requests of ``split=True``
  (DEC-088, DEC-106).
- ``answers``: decoding the envelope, the result and a ``getUpdates`` batch, a download's error (DEC-029, DEC-165).
- ``retry``: the retry decisions as pure functions: result, retry after N s, or raise (DEC-045, DEC-085, DEC-092).
- ``limiter``: the rate limiter's bookkeeping, given the time (DEC-085, DEC-101).
- ``broadcast``: a broadcast's scope, checks and report (DEC-092, DEC-113); ``downloads``: the checks of
  ``download()`` and the file URL (DEC-091); ``deep_links``: the payload check and the link (DEC-110).
- ``bot``: ``BotCore``, the base of both bots: the options, the callback tracking, the state key and the above.
- ``webhook`` / ``health``: the head parsing, the answers, the endpoint check, the limits and deadlines, ``Slots`` and
  ``client_key`` of the webhook server and the health endpoint (DEC-065, DEC-152, DEC-159, DEC-183).
- ``mock``: ``MockCore``, the base of both mock bots: the recorded ``Call``, the answers and defaults, the made-up
  updates, the fake transport's answer (DEC-115, DEC-125, DEC-126).

The redis storages' part that does no I/O is ``tgforge.state._redis`` (``RedisCore``), beside the state layer's own
(``tgforge.state._session``, DEC-178).
"""
