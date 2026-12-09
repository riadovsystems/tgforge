# Deploying the docs site

The site `https://tgforge.riadov.app` is static files on the maintainer's VPS, deployed by hand with
`scripts/deploy_site.py` (DEC-138). Nothing in GitHub deploys it, and agents never run the script on the VPS.

## Layout on the VPS

```text
~/tgforge/                 the repository checkout the script runs in (always detached after a deploy)
/srv/tgforge-site/         the root (--root, this is the default)
  releases/<commit>/       a built site; at most two are kept
  current -> releases/<commit>   the served directory, a symlink switched atomically
```

## One-time setup

1. Tools: `git`, Python 3.11 or newer (`python3`), and [uv](https://docs.astral.sh/uv/) on `PATH` (the build runs
   `uv run --group docs zensical build --strict`, which installs the pinned Zensical from `uv.lock`).
2. The checkout, read-only over HTTPS (no keys on the server):

   ```sh
   git clone https://github.com/riadovsystems/tgforge.git ~/tgforge
   ```

   Do not edit files in it: the script refuses a checkout with local changes.
3. The root, owned by the user who deploys:

   ```sh
   sudo mkdir -p /srv/tgforge-site
   sudo chown "$USER" /srv/tgforge-site
   ```

4. A static server on localhost serving `/srv/tgforge-site/current` (it follows the symlink on every request, so a
   switch needs no reload). With Caddy, in the `Caddyfile`:

   ```text
   http://:8080 {
       bind 127.0.0.1
       root * /srv/tgforge-site/current
       file_server
   }
   ```

   The site address has no host on purpose: a host there would add a Host matcher, and cloudflared forwards
   `Host: tgforge.riadov.app`. (nginx works the same: `root /srv/tgforge-site/current;` in a default `server`
   listening on `127.0.0.1:8080`.) `llms.txt` and `llms-full.txt` are at the site root and are served as text by
   their extension.
5. The existing Cloudflare tunnel (it already runs on the VPS): add an ingress rule to the existing tunnel's config,
   before its catch-all rule,

   ```yaml
   - hostname: tgforge.riadov.app
     service: http://127.0.0.1:8080
   ```

   add the DNS route and restart the existing cloudflared service:

   ```sh
   cloudflared tunnel route dns <tunnel> tgforge.riadov.app
   ```

## First deploy

The only release tag, `v0.0.1`, is older than the site (it has no `mkdocs.yml`) and the script refuses it. Until a
release tag contains the site, deploy a pushed branch (taken from `origin` after the fetch) or commit that has
`mkdocs.yml`. While the local `main` is not pushed yet, push it to a temporary branch from the maintainer's machine:

```sh
git push origin HEAD:site-preview
```

then on the VPS check that branch out first (the checkout's own `scripts/deploy_site.py` is the one that runs, and
the current one may not exist yet) and deploy it:

```sh
cd ~/tgforge
git fetch origin site-preview
git checkout --detach origin/site-preview
python3 scripts/deploy_site.py --ref site-preview
```

Delete the temporary branch (`git push origin --delete site-preview`) once `main` is pushed; later deploys use
`--ref main` or, from the first release that contains the site, no `--ref` at all.

## Every release

After pushing a `v*` tag:

```sh
cd ~/tgforge
python3 scripts/deploy_site.py
```

It fetches the tags, checks out the newest `v*` tag (version order), builds it strictly into `build/site/`, copies it
into `releases/<commit>/` and switches `current`. A ref already `current` is reported and left alone; a release still
on disk (the previous one) is switched to without building. Any refusal or failure (local changes, a ref without
`mkdocs.yml`, a failed build) prints `error: ...`, exits with 1 and leaves `current` as it was.

## Rollback

```sh
python3 scripts/deploy_site.py --rollback
```

swaps `current` and the previous release; running it again swaps back. Nothing is deleted. With only one release it
is an error.

## Cleanup

A run killed while copying may leave `releases/<commit>.tmp-<pid>/`; the script never touches another run's
directory, so remove it by hand when no deploy is running.
