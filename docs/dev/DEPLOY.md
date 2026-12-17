# Deploying the docs site

The site `https://tgforge.riadov.app` is static files on the maintainer's VPS, deployed by hand with
`scripts/deploy_site.py` (DEC-138). Nothing in GitHub deploys it, and agents never run the script on the VPS.

## Layout on the VPS

The VPS runs everything in Docker (the maintainer's `stack`, `/opt/stack`): the `nginx` container serves
`/opt/stack/sites` as `/var/www`, and the `cloudflared` container routes every `*.riadov.app` host to `nginx:8080`.

```text
/opt/stack/libs/tgforge/                 the repository checkout the script runs in (detached after a deploy)
/opt/stack/sites/tgforge.riadov.app/     the root (--root)
  releases/<commit>/                     a built site; at most two are kept
  current -> releases/<commit>           the served directory, a relative symlink switched atomically
/opt/stack/docker/nginx/conf.d/tgforge.riadov.app.conf   the vhost (kept in the stack repository)
```

The host has no Python 3.11 and no uv, so the script runs in the `ghcr.io/astral-sh/uv:python3.13-bookworm` image
(it has git, Python and uv; the build installs the pinned Zensical from `uv.lock`). The build is one command for every
language, `uv run --locked --group docs python scripts/build_site.py` (DEC-142): English into `build/site/`, Ukrainian,
Russian and Polish into `build/site/uk/`, `build/site/ru/` and `build/site/pl/`, so a release holds all four and nginx
serves `/uk/`, `/ru/` and `/pl/`
from the same `current` with no change to the vhost. The symlink is relative, so the path inside the container does
not matter.

## One-time setup (done 2026-12-09)

1. The checkout, read-only over HTTPS (no keys on the server). Do not edit files in it: the script refuses a checkout
   with local changes.

   ```sh
   git clone https://github.com/riadovsystems/tgforge.git /opt/stack/libs/tgforge
   mkdir -p /opt/stack/sites/tgforge.riadov.app
   ```

2. The vhost `tgforge.riadov.app.conf` in the stack's `docker/nginx/conf.d/`: `listen 8080`,
   `server_name tgforge.riadov.app`, `root /var/www/tgforge.riadov.app/current`, `error_page 404 /404.html`.
   nginx follows the symlink on every request, so a switch needs no reload. Then
   `docker exec nginx nginx -t && docker exec nginx nginx -s reload`.
3. Cloudflare: nothing to do, the tunnel already sends `*.riadov.app` to nginx.

## Markdown for agents

A request for a page with `Accept: text/markdown` gets the page's Markdown instead of its HTML, with `Content-Type:
text/markdown` and `Vary: Accept` (DEC-202); a browser, which never asks for it, gets the HTML. Two halves, kept
together:

- the build: `scripts/build_site.py` writes, next to every built `<page>/index.html` of every language, the page's
  source from `docs/site/` as `<page>/index.md` (`tests/test_site.py` fails on a page without one);
- the vhost (the stack repository, as for the stack's other sites): `riadov-agents.conf` serves `.md` as
  `text/markdown` and maps the `Accept` header to `$rs_want_md`; `tgforge.riadov.app.conf` rewrites a directory URL
  to its `index.md` in `location /` when `$rs_want_md` is set (`if ($rs_want_md) { rewrite ^(.*/)$ $1index.md last;
  }`) and sends `add_header Vary $rs_md_vary always;`.

A change of the site's layout (a page that is not `<dir>/index.html`, another engine) keeps both, or changes both in
the same step. Check after a deploy: `curl -sI -H 'Accept: text/markdown' https://tgforge.riadov.app/` answers
`content-type: text/markdown; charset=utf-8` and `vary: Accept`, and the same request without the header still
`text/html`.

## Running the script

Every run is the same container command; only the arguments after `deploy_site.py` change:

```sh
cd /opt/stack/libs/tgforge
docker run --rm \
  -v /opt/stack/libs/tgforge:/src -v /opt/stack/sites/tgforge.riadov.app:/site \
  -v tgforge_uv_cache:/root/.cache/uv -w /src -e UV_LINK_MODE=copy \
  ghcr.io/astral-sh/uv:python3.13-bookworm \
  sh -c 'git config --global --add safe.directory /src && python scripts/deploy_site.py --root /site ARGS'
```

The checkout's own `scripts/deploy_site.py` is the one that runs, so check out the ref you deploy first when the
script itself changed (`git fetch origin && git checkout --detach origin/main`).

## Deploys

- After every release (from `v10.5.0`, the first one that contains the site): no `ARGS`, once the release run of the
  `v*` tag is green (`docs/dev/UPDATING.md`). The script fetches the tags, checks out the newest `v*` tag (version
  order), builds every language strictly into `build/site/`, copies it into `releases/<commit>/` and switches
  `current`. So the site always documents the version on PyPI, not unreleased `main`.
- Until `v10.5.0` is pushed (prepared on `main`, tagged and published by the maintainer): `ARGS` = `--ref main`. The
  only tag so far, `v0.0.1`, is older than the site (it has no `mkdocs.yml`) and the script refuses it.
- A docs fix between releases: `--ref main` (or a pushed branch, `--ref <branch>`, taken from `origin` after the
  fetch; the first deploy went from a temporary branch `site-preview`). Then `current` documents `main`, possibly ahead
  of PyPI, until the next release's deploy with no `ARGS`.

A ref already `current` is reported and left alone; a release still on disk (the previous one) is switched to without
building. Any refusal or failure (local changes, a ref without `mkdocs.yml`, a failed build of any language, a build
missing `index.html` of a language) prints `error: ...`, exits with 1 and leaves `current` as it was. A commit older than
`scripts/build_site.py` (before the translated site) fails at the build step the same way: deploy a newer ref.

## Rollback

`ARGS` = `--rollback` swaps `current` and the previous release; running it again swaps back. Nothing is deleted. With
only one release it is an error.

## Cleanup

A run killed while copying may leave `releases/<commit>.tmp-<pid>/`; the script never touches another run's
directory, so remove it by hand when no deploy is running.

## Elsewhere

On a plain server without Docker: git, Python 3.11 or newer and uv on `PATH`, run
`python3 scripts/deploy_site.py --root <dir>` in the checkout, and serve `<dir>/current` with any static server that
follows symlinks. The script's default root is `/srv/tgforge-site`.
