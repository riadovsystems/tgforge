#!/usr/bin/env python3
"""Deploy the docs site on the maintainer's VPS, by hand (DEC-138; setup in ``docs/dev/DEPLOY.md``).

Run in the repository checkout on the VPS::

    python3 scripts/deploy_site.py [--ref REF] [--root DIR] [--rollback]

It fetches the tags, checks out (detached) ``--ref`` or the newest ``v*`` tag, builds the site in every language with
the one strict build command of DEC-142 (``scripts/build_site.py``) into ``build/site/``, copies it into
``<root>/releases/<commit>/`` and switches the ``<root>/current`` symlink to it atomically. Only the release
``current`` points to and the one before it are kept. ``--rollback`` swaps ``current`` and the previous release.
Standard library only.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

BUILD_COMMAND: tuple[str, ...] = (  # DEC-142, DEC-158
    "uv",
    "run",
    "--locked",
    "--group",
    "docs",
    "python",
    "scripts/build_site.py",
)
LANGUAGES = ("uk", "ru", "pl")  # the translated languages, each at build/site/<lang>/ (codegen.site.LANGUAGES, DEC-142)
BUILD_DIR = Path("build") / "site"
DEFAULT_ROOT = Path("/srv/tgforge-site")
REPOSITORY = Path(__file__).resolve().parent.parent
TMP_MARK = ".tmp-"
_VERSION_TAG = re.compile(r"v(\d+(?:\.\d+)*)")
_RELEASE = re.compile(r"[0-9a-f]{40}")  # a commit id: nothing else in releases/ is ours

Switch = Callable[[Path, str], None]
Read = Callable[[Path], str | None]


class DeployError(Exception):
    """A refusal or failure: the message is printed and nothing is switched."""


def switch_pointer(root: Path, release: str) -> None:
    """Points ``<root>/current`` at ``releases/<release>``: a new symlink renamed over it, atomic (DEC-138)."""
    new = root / f"current{TMP_MARK}{os.getpid()}"
    if new.is_symlink() or new.exists():
        new.unlink()
    os.symlink(Path("releases") / release, new, target_is_directory=True)
    os.replace(new, root / "current")


def read_pointer(root: Path) -> str | None:
    """The release name ``<root>/current`` points to, or ``None`` before the first deploy."""
    current = root / "current"
    if not current.is_symlink():
        return None
    return Path(os.readlink(current)).name


def _git(repo: Path, *args: str) -> str:
    result = subprocess.run(  # noqa: S603 - fixed git subcommands, refs passed after their options
        ["git", *args],  # noqa: S607 - git from PATH, as the maintainer runs it
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise DeployError(f"git {' '.join(args)} failed:\n{result.stderr.strip()}")
    return result.stdout


def _newest_tag(repo: Path) -> str:
    versions: list[tuple[tuple[int, ...], str]] = []
    for tag in _git(repo, "tag", "--list", "v*").split():
        match = _VERSION_TAG.fullmatch(tag)
        if match:
            versions.append((tuple(int(part) for part in match.group(1).split(".")), tag))
    if not versions:
        raise DeployError("no v* tag to deploy: pass --ref <a pushed branch or commit that has mkdocs.yml>")
    return max(versions)[1]


def _resolve(repo: Path, ref: str) -> str:
    """The commit of ``ref``; a branch name is taken from ``origin`` (just fetched), not from a stale local branch."""
    for candidate in (f"refs/remotes/origin/{ref}", ref):
        result = subprocess.run(  # noqa: S603 - a fixed git subcommand
            ["git", "rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}"],  # noqa: S607
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    raise DeployError(f"unknown ref {ref!r}")


def _releases(root: Path) -> list[str]:
    """The complete releases: directories named by a commit id (a ``.tmp-`` one is still being copied or was left by a
    killed run; anything else was put there by hand). Only these are ever removed or rolled back to."""
    folder = root / "releases"
    if not folder.is_dir():
        return []
    return sorted(path.name for path in folder.iterdir() if path.is_dir() and _RELEASE.fullmatch(path.name))


def _build(repo: Path, root: Path, commit: str, build_command: Sequence[str]) -> None:
    """Builds the checked-out commit and moves it into ``releases/<commit>/`` only when complete."""
    site = repo / BUILD_DIR
    shutil.rmtree(site, ignore_errors=True)
    print(f"building: {' '.join(build_command)}")
    returncode = subprocess.run(list(build_command), cwd=repo, check=False).returncode  # noqa: S603
    if returncode != 0:  # a failed strict build still leaves a partial build/site/ (DEC-139)
        raise DeployError(f"the build failed (exit code {returncode}); nothing deployed")
    for index in [Path("index.html"), *(Path(language) / "index.html" for language in LANGUAGES)]:
        if not (site / index).is_file():
            raise DeployError(f"the build wrote no {(BUILD_DIR / index).as_posix()}; nothing deployed")
    tmp = root / "releases" / f"{commit}{TMP_MARK}{os.getpid()}"
    try:
        shutil.copytree(site, tmp)
        tmp.rename(root / "releases" / commit)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)  # only our own directory, never a kept release
        raise


def deploy(
    ref: str | None,
    root: Path,
    *,
    repo: Path = REPOSITORY,
    build_command: Sequence[str] = BUILD_COMMAND,
    switch: Switch = switch_pointer,
    read: Read = read_pointer,
) -> None:
    """Deploys ``ref`` (default: the newest ``v*`` tag) to ``root``; see the module docstring."""
    if _git(repo, "status", "--porcelain").strip():
        raise DeployError("the checkout has local changes (git status --porcelain): commit or discard them first")
    _git(repo, "fetch", "--tags", "origin")
    ref = ref if ref is not None else _newest_tag(repo)
    commit = _resolve(repo, ref)
    if subprocess.run(  # noqa: S603 - a fixed git subcommand
        ["git", "cat-file", "-e", f"{commit}:mkdocs.yml"],  # noqa: S607
        cwd=repo,
        capture_output=True,
        check=False,
    ).returncode:
        raise DeployError(
            f"{ref} ({commit[:12]}) has no mkdocs.yml: it is older than the site; "
            "deploy --ref <a pushed branch or commit that has mkdocs.yml> until a release tag contains the site"
        )
    previous = read(root)
    if previous == commit:
        print(f"{ref} ({commit[:12]}) is already current: nothing to do")
        return
    (root / "releases").mkdir(parents=True, exist_ok=True)
    if (root / "releases" / commit).is_dir():
        print(f"reusing the built release {commit[:12]}")
    else:
        _git(repo, "checkout", "--quiet", "--detach", commit)
        _build(repo, root, commit, build_command)
    switch(root, commit)
    print(f"current -> releases/{commit} ({ref})")
    for release in _releases(root):  # retention: current and the one before it (DEC-138)
        if release not in (commit, previous):
            shutil.rmtree(root / "releases" / release)
            print(f"removed the old release {release[:12]}")


def rollback(root: Path, *, switch: Switch = switch_pointer, read: Read = read_pointer) -> None:
    """Swaps ``current`` and the previous release; a second rollback swaps back."""
    current = read(root)
    if current is None:
        raise DeployError(f"nothing is deployed in {root}")
    others = [release for release in _releases(root) if release != current]
    if not others:
        raise DeployError("no previous release to roll back to")
    if len(others) > 1:
        raise DeployError(f"more than one other release in {root / 'releases'}: {', '.join(others)}")
    switch(root, others[0])
    print(f"current -> releases/{others[0]} (was {current})")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deploy the docs site on the VPS (DEC-138).")
    parser.add_argument("--ref", help="a tag, branch or commit (default: the newest v* tag)")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help=f"served root (default: {DEFAULT_ROOT})")
    parser.add_argument("--rollback", action="store_true", help="swap current and the previous release")
    args = parser.parse_args(argv)
    root: Path = args.root
    ref: str | None = args.ref
    try:
        if args.rollback:
            if ref is not None:
                parser.error("--rollback takes no --ref")
            rollback(root)
        else:
            deploy(ref, root)
    except DeployError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
