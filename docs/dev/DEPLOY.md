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
   http://127.0.0.1:8080 {
       root * /srv/tgforge-site/current
       file_server
   }
   ```

   (nginx works the same: `root /srv/tgforge-site/current;` in a `server` listening on `127.0.0.1:8080`.) `llms.txt`
   and `llms-full.txt` are at the site root and are served as text by their extension.
5. A Cloudflare tunnel from `tgforge.riadov.app` to that server:

   ```sh
   cloudflared tunnel login
   cloudflared tunnel create tgforge-site
   cloudflared tunnel route dns tgforge-site tgforge.riadov.app
   ```

   and in `~/.cloudflared/config.yml`:

   ```yaml
   tunnel: tgforge-site
   credentials-file: /home/<user>/.cloudflared/<tunnel id>.json
   ingress:
     - hostname: tgforge.riadov.app
       service: http://127.0.0.1:8080
     - service: http_status:404
   ```

   then `sudo cloudflared service install` so it runs at boot.

## First deploy

The only release tag, `v0.0.1`, is older than the site (it has no `mkdocs.yml`) and the script refuses it. Until a
release tag contains the site, deploy the branch (taken from `origin` after the fetch) or a commit:

```sh
cd ~/tgforge
python3 scripts/deploy_site.py --ref main
```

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
