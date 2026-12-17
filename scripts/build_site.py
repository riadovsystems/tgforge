#!/usr/bin/env python3
"""Build the docs site in every language, strictly (DEC-139, DEC-142): the one build command.

Run in the repository with the ``docs`` dependency group::

    uv run --group docs python scripts/build_site.py

It runs Zensical's strict build of ``mkdocs.yml`` (English, into ``build/site/``, which that build empties first),
then of ``mkdocs.<lang>.yml`` for each translated language (into ``build/site/<lang>/``), and stops at the first
failure with its exit code: a failed strict build still leaves a partial ``build/site/``, so only the exit code says
it failed. Then it copies the per-topic files ``docs/site/llms/`` into ``build/site/llms/`` as they are (DEC-163):
``mkdocs.yml`` excludes them, since the engine would turn a ``.md`` file into a page. Last it writes, beside every
page's ``index.html`` of every language, the page's source as ``index.md`` (DEC-201): the vhost serves it for a request
with ``Accept: text/markdown`` (``docs/dev/DEPLOY.md``, "Markdown for agents"). The ``docs`` job of ``ci.yml`` and
``scripts/deploy_site.py`` run this command. Standard library only.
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


def markdown_target(name: str) -> str:
    """The built ``index.md`` of the source page ``name`` (a path under a language's ``docs_dir``): ``index.md`` and
    ``<dir>/index.md`` stay, ``<name>.md`` becomes ``<name>/index.md``, as the engine's directory URLs place pages."""
    stem = name.removesuffix(".md")
    return name if stem == "index" or stem.endswith("/index") else f"{stem}/index.md"


def write_markdown(repo: Path) -> list[str]:
    """Copy every page source of every language beside its built ``index.html`` as ``index.md`` (DEC-201); return the
    problems (a page without its ``index.html``), empty when every page got its Markdown."""
    problems: list[str] = []
    roots = [(repo / SOURCES, repo / BUILD), *((repo / SOURCES / lang, repo / BUILD / lang) for lang in LANGUAGES)]
    skipped = {LLMS.as_posix(), *LANGUAGES}  # English's docs_dir holds the other languages and the llms/ files
    for source_root, build_root in roots:
        for source in sorted(source_root.rglob("*.md")):
            name = source.relative_to(source_root).as_posix()
            if source_root == repo / SOURCES and name.split("/", 1)[0] in skipped:
                continue
            target = build_root / markdown_target(name)
            if not target.with_name("index.html").is_file():
                problems.append(f"{(BUILD / target.relative_to(repo / BUILD)).as_posix()}: no index.html beside it")
                continue
            target.write_bytes(source.read_bytes())
    return problems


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
    problems = write_markdown(repo)
    if problems:
        print("error: a page's Markdown has no page:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    print("wrote index.md beside every page", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
