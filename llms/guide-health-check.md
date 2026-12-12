## Health check

`bot.health()` tells whether long polling is alive, on both bots a plain method (never awaited) callable from any
thread. It returns a frozen `tgforge.health.HealthStatus`: `running` (`run_polling` is in its loop), `last_poll_at`
(the UTC time of the last answered `getUpdates`, `None` before the first), `age` (seconds since it) and `healthy`
(`running` and `age` within the window). Every answered `getUpdates` counts, an empty one too; a failed or retried one
does not. The default window is `2 * (timeout + 30)` seconds, 80 with the default long poll, so a network hiccup with
a backoff pause or two never flaps; `bot.health(window=…)` takes another. Webhooks have no health status.

`run_polling(health_port=8080)` also serves it over HTTP while polling runs (off by default): `GET /health` answers
200 `ok <age>` when healthy, otherwise 503 `stale <age>` (`stale never` before the first answer); any other path is
404, any other method 405, and nothing else is served (no token, no update). `health_window=` sets its window. It
listens on `127.0.0.1`, which is enough for Docker's `healthcheck`: it runs inside the container. Slim images have no
`curl`, so probe with Python, whose `urlopen` fails on the 503:

```yaml
services:
  bot:
    build: .
    restart: always
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=5)"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Docker then shows the container as unhealthy but does not restart it by itself; `restart: always` restarts a process
that exits, as one does when `run_polling` raises `Unauthorized` or `Conflict`. Never publish the health port (no
`ports:` entry, no firewall opening): nothing outside the container needs it. Pass `health_host="0.0.0.0"` only for a
probe from another container on the same Docker network; it binds every interface of the container, and the answer
says to anyone who reaches it whether the bot polls.
