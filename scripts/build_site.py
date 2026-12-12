#!/usr/bin/env python3
"""Build the docs site in every language, strictly (DEC-139, DEC-142): the one build command.

Run in the repository with the ``docs`` dependency group::

    uv run --group docs python scripts/build_site.py

It runs Zensical's strict build of ``mkdocs.yml`` (English, into ``build/site/``, which that build empties first),
then of ``mkdocs.<lang>.yml`` for each translated language (into ``build/site/<lang>/``), and stops at the first
failure with its exit code: a failed strict build still leaves a partial ``build/site/``, so only the exit code says
it failed. Then it copies the per-topic files ``docs/site/llms/`` into ``build/site/llms/`` as they are (DEC-163):
``mkdocs.yml`` excludes them, since the engine would turn a ``.md`` file into a page. The ``docs`` job of ``ci.yml``
and ``scripts/deploy_site.py`` run this command. Standard library only.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

LANGUAGES = ("uk", "ru", "pl")  # codegen.site.LANGUAGES, kept equal by tests/test_site.py
REPOSITORY = Path(__file__).resolve().parent.parent
LLMS = Path("llms")  # codegen.llms.LLMS_DIR: served as it is, not as pages (DEC-163)
SOURCES = Path("docs") / "site"  # the docs_dir of mkdocs.yml
BUILD = Path("build") / "site"  # its site_dir


def config_files() -> list[str]:
    """The configuration of each build, in build order: English first, as its build empties ``build/site/``."""
    return ["mkdocs.yml", *(f"mkdocs.{language}.yml" for language in LANGUAGES)]


def main(repo: Path = REPOSITORY, python: str = sys.executable) -> int:
    for config in config_files():
        command = [python, "-m", "zensical", "build", "--strict", "--config-file", config]
        print(f"building {config}", flush=True)
        returncode = subprocess.run(command, cwd=repo, check=False).returncode  # noqa: S603 - fixed arguments
        if returncode != 0:
            print(f"error: the strict build of {config} failed (exit code {returncode})", file=sys.stderr)
            return returncode
    source, target = repo / SOURCES / LLMS, repo / BUILD / LLMS
    if not source.is_dir():
        print(f"error: no {(SOURCES / LLMS).as_posix()}/; run python -m codegen first", file=sys.stderr)
        return 1
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(source, target)
    print(f"copied {(SOURCES / LLMS).as_posix()}/ to {(BUILD / LLMS).as_posix()}/", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
