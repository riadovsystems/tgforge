"""The manual deploy script ``scripts/deploy_site.py`` (DEC-138), offline on every OS.

A temporary bare repository plays ``origin`` with ``v*`` tags (``v0.0.1`` without ``mkdocs.yml``, like the real one),
the VPS checkout is a clone of it, the build is a small Python command writing ``build/site/index.html`` from the
checked-out ``mkdocs.yml`` and an ``index.html`` per translated language (``build/site/uk/index.html``), and the
``current`` pointer is a plain file holding the release name, except in the one test of the real
:func:`switch_pointer`, which needs symlinks.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml
from codegen.site import LANGUAGES

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(__file__).parent.parent / "scripts" / "deploy_site.py"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("deploy_site", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["deploy_site"] = module
    spec.loader.exec_module(module)
    return module


deploy_site = _load()

# Isolated from the user's git configuration (signing, hooks, default branch).
GIT_ENV = {
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}

BUILD = """
import pathlib, sys
with open(sys.argv[1], "a") as log:
    log.write("built\\n")
site = pathlib.Path("build/site")
site.mkdir(parents=True)
(site / "index.html").write_text(pathlib.Path("mkdocs.yml").read_text())
for language in sys.argv[3].split(",") if sys.argv[3] else []:
    (site / language).mkdir()
    (site / language / "index.html").write_text(language)
sys.exit(int(sys.argv[2]))
"""


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(  # noqa: S603 - fixed git subcommands in a temporary repository
        ["git", *args],  # noqa: S607
        cwd=repo,
        env={**os.environ, **GIT_ENV},
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def make_origin(path: Path, commits: list[tuple[str | None, str | None]]) -> Path:
    """A bare repository with one commit per ``(mkdocs.yml content or None, tag or None)``, branch ``main``."""
    work = path / "work"
    work.mkdir(parents=True)
    git(work, "init", "--quiet", "-b", "main")
    (work / ".gitignore").write_text("build/\n")  # as in the real repository: a build leaves the checkout clean
    for number, (mkdocs, tag) in enumerate(commits):
        (work / "README.md").write_text(f"commit {number}\n")
        if mkdocs is not None:
            (work / "mkdocs.yml").write_text(mkdocs)
        git(work, "add", "-A")
        git(work, "commit", "--quiet", "-m", f"commit {number}")
        if tag is not None:
            git(work, "tag", tag)
    origin = path / "origin.git"
    git(path, "clone", "--quiet", "--bare", str(work), str(origin))
    return origin


@dataclass
class Setup:
    checkout: Path
    root: Path
    builds: Path
    origin: Path

    def commit(self, ref: str) -> str:
        return git(self.origin, "rev-parse", f"{ref}^{{commit}}")

    def build_command(self, exit_code: int = 0, languages: tuple[str, ...] = LANGUAGES) -> list[str]:
        return [sys.executable, "-c", BUILD, str(self.builds), str(exit_code), ",".join(languages)]

    def build_count(self) -> int:
        return len(self.builds.read_text().splitlines()) if self.builds.exists() else 0

    def deploy(self, ref: str | None, exit_code: int = 0, languages: tuple[str, ...] = LANGUAGES) -> None:
        deploy_site.deploy(
            ref,
            self.root,
            repo=self.checkout,
            build_command=self.build_command(exit_code, languages),
            switch=fake_switch,
            read=fake_read,
        )

    def rollback(self) -> None:
        deploy_site.rollback(self.root, switch=fake_switch, read=fake_read)

    def current(self) -> str | None:
        return fake_read(self.root)

    def releases(self) -> list[str]:
        return sorted(path.name for path in (self.root / "releases").iterdir())

    def served(self) -> str:
        return (self.root / "releases" / str(self.current()) / "index.html").read_text()


def fake_switch(root: Path, release: str) -> None:
    (root / "current").write_text(release)


def fake_read(root: Path) -> str | None:
    current = root / "current"
    return current.read_text() if current.exists() else None


@pytest.fixture(scope="module")
def template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    base = tmp_path_factory.mktemp("deploy")
    origin = make_origin(
        base,
        [
            (None, "v0.0.1"),
            ("site 0.9.0\n", "v0.9.0"),
            ("site 0.10.0\n", "v0.10.0"),
            ("site main\n", None),
        ],
    )
    git(base, "clone", "--quiet", str(origin), "checkout")
    return base


@pytest.fixture
def setup(template: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Setup]:
    for name, value in GIT_ENV.items():
        monkeypatch.setenv(name, value)
    checkout = tmp_path / "checkout"
    shutil.copytree(template / "checkout", checkout)  # its origin is the shared bare repository; nobody pushes to it
    yield Setup(checkout, tmp_path / "root", tmp_path / "builds.log", template / "origin.git")


def test_the_newest_tag_in_version_order_is_deployed(setup: Setup) -> None:
    setup.deploy(None)
    assert setup.current() == setup.commit("v0.10.0")  # not v0.9.0, the newest by string order
    assert setup.served() == "site 0.10.0\n"
    assert git(setup.checkout, "rev-parse", "HEAD") == setup.commit("v0.10.0")
    assert setup.releases() == [setup.commit("v0.10.0")]


def test_ref_deploys_another_tag(setup: Setup) -> None:
    setup.deploy("v0.9.0")
    assert setup.current() == setup.commit("v0.9.0")
    assert setup.served() == "site 0.9.0\n"


def test_a_branch_is_taken_from_origin_after_the_fetch(tmp_path: Path, setup: Setup) -> None:
    # a commit pushed after the checkout was cloned: the local main is stale, origin/main is not
    pusher = tmp_path / "pusher"
    git(tmp_path, "clone", "--quiet", str(setup.origin), str(pusher))
    (pusher / "mkdocs.yml").write_text("site pushed\n")
    git(pusher, "commit", "--quiet", "-am", "pushed")
    origin = tmp_path / "own-origin.git"
    shutil.copytree(setup.origin, origin)  # the shared origin stays as it is for the other tests
    git(pusher, "push", "--quiet", str(origin), "main")
    git(setup.checkout, "remote", "set-url", "origin", str(origin))
    setup.deploy("main")
    assert setup.served() == "site pushed\n"


def test_a_ref_without_mkdocs_yml_is_refused(setup: Setup) -> None:
    setup.deploy("v0.9.0")
    with pytest.raises(deploy_site.DeployError, match="--ref <a pushed branch or commit that has mkdocs.yml>"):
        setup.deploy("v0.0.1")
    assert setup.current() == setup.commit("v0.9.0")
    assert setup.releases() == [setup.commit("v0.9.0")]
    assert setup.build_count() == 1


def test_a_dirty_checkout_is_refused(setup: Setup) -> None:
    (setup.checkout / "stray.txt").write_text("local change\n")
    with pytest.raises(deploy_site.DeployError, match="local changes"):
        setup.deploy("v0.9.0")
    assert setup.current() is None
    assert setup.build_count() == 0


def test_a_failing_build_deploys_nothing(setup: Setup) -> None:
    setup.deploy("v0.9.0")
    setup.deploy("v0.10.0")
    with pytest.raises(deploy_site.DeployError, match="exit code 1"):
        setup.deploy("main", exit_code=1)  # it wrote a build/site/index.html: only the exit code tells
    assert setup.current() == setup.commit("v0.10.0")
    assert setup.releases() == sorted([setup.commit("v0.9.0"), setup.commit("v0.10.0")])


def test_a_build_without_a_language_is_refused(setup: Setup) -> None:
    """The one build command builds every language (DEC-142): a build without ``build/site/uk/index.html`` deploys
    nothing, even with exit code 0."""
    setup.deploy("v0.9.0")
    setup.deploy("v0.10.0")
    with pytest.raises(deploy_site.DeployError, match="the build wrote no build/site/uk/index.html; nothing deployed"):
        setup.deploy("main", languages=("ru",))
    assert setup.current() == setup.commit("v0.10.0")
    assert setup.releases() == sorted([setup.commit("v0.9.0"), setup.commit("v0.10.0")])
    assert (setup.root / "releases" / setup.commit("v0.10.0") / "uk" / "index.html").read_text() == "uk"


def test_the_build_command_is_the_docs_jobs() -> None:
    """The deploy builds exactly what CI builds: the one command of every language (DEC-142), whose languages are the
    site step's."""
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    runs = [step.get("run") for step in workflow["jobs"]["docs"]["steps"]]
    assert " ".join(deploy_site.BUILD_COMMAND) in runs
    assert deploy_site.BUILD_COMMAND == ("uv", "run", "--locked", "--group", "docs", "python", "scripts/build_site.py")
    assert deploy_site.LANGUAGES == LANGUAGES
    assert (ROOT / "scripts" / "build_site.py").is_file()


def test_a_failing_copy_removes_only_its_own_tmp_directory(setup: Setup, monkeypatch: pytest.MonkeyPatch) -> None:
    setup.deploy("v0.9.0")
    other = setup.root / "releases" / f"{setup.commit('main')}.tmp-1"  # a concurrent or killed run's directory
    other.mkdir()

    copytree = shutil.copytree

    def failing_copy(source: Path, target: Path, *args: Any, **kwargs: Any) -> None:
        copytree(source, target, *args, **kwargs)
        if deploy_site.TMP_MARK in Path(target).name:  # the whole copy, not copytree's own call for build/site/uk/
            raise OSError("disk full")

    monkeypatch.setattr(deploy_site.shutil, "copytree", failing_copy)
    with pytest.raises(OSError, match="disk full"):
        setup.deploy("v0.10.0")
    assert setup.current() == setup.commit("v0.9.0")
    assert setup.releases() == sorted([setup.commit("v0.9.0"), other.name])


def test_an_existing_release_is_reused_without_a_build(setup: Setup) -> None:
    setup.deploy("v0.9.0")
    setup.deploy("v0.10.0")
    setup.deploy("v0.9.0")
    assert setup.build_count() == 2
    assert setup.current() == setup.commit("v0.9.0")
    assert setup.served() == "site 0.9.0\n"


def test_a_second_run_is_a_no_op(setup: Setup, capsys: pytest.CaptureFixture[str]) -> None:
    setup.deploy(None)
    setup.deploy(None)
    assert setup.build_count() == 1
    assert "already current" in capsys.readouterr().out
    assert setup.releases() == [setup.commit("v0.10.0")]


def test_retention_keeps_current_and_the_one_before(setup: Setup) -> None:
    setup.deploy("v0.9.0")
    setup.deploy("v0.10.0")
    setup.deploy("main")
    assert setup.current() == setup.commit("main")
    assert setup.releases() == sorted([setup.commit("v0.10.0"), setup.commit("main")])


def test_rollback_toggles(setup: Setup) -> None:
    setup.deploy("v0.9.0")
    setup.deploy("v0.10.0")
    setup.rollback()
    assert setup.current() == setup.commit("v0.9.0")
    setup.rollback()
    assert setup.current() == setup.commit("v0.10.0")
    assert setup.releases() == sorted([setup.commit("v0.9.0"), setup.commit("v0.10.0")])


def test_a_foreign_directory_in_releases_is_never_touched(setup: Setup) -> None:
    foreign = setup.root / "releases" / "notes"  # put there by hand: not a commit id
    foreign.mkdir(parents=True)
    (foreign / "keep.txt").write_text("mine")
    setup.deploy("v0.9.0")
    with pytest.raises(deploy_site.DeployError, match="no previous release"):
        setup.rollback()  # the foreign directory is not a release to roll back to
    setup.deploy("v0.10.0")
    setup.deploy("main")
    setup.rollback()  # exactly one other release, the foreign directory not counted
    assert setup.current() == setup.commit("v0.10.0")
    assert (foreign / "keep.txt").read_text() == "mine"
    assert setup.releases() == sorted([setup.commit("v0.10.0"), setup.commit("main"), "notes"])


def test_rollback_without_a_previous_release_is_an_error(setup: Setup) -> None:
    with pytest.raises(deploy_site.DeployError, match="nothing is deployed"):
        setup.rollback()
    setup.deploy("v0.9.0")
    with pytest.raises(deploy_site.DeployError, match="no previous release"):
        setup.rollback()
    assert setup.current() == setup.commit("v0.9.0")


def test_no_tag_and_no_ref_is_an_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in GIT_ENV.items():
        monkeypatch.setenv(name, value)
    origin = make_origin(tmp_path / "repo", [("site main\n", None)])
    git(tmp_path, "clone", "--quiet", str(origin), "checkout")
    with pytest.raises(deploy_site.DeployError, match="pass --ref <a pushed branch or commit that has mkdocs.yml>"):
        deploy_site.deploy(None, tmp_path / "root", repo=tmp_path / "checkout", switch=fake_switch, read=fake_read)
    assert not (tmp_path / "root").exists()


def test_main_prints_the_error_and_exits_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert deploy_site.main(["--rollback", "--root", str(tmp_path / "root")]) == 1
    assert "error: nothing is deployed" in capsys.readouterr().err


def _symlinks_work(folder: Path) -> bool:
    """Whether this OS lets us do what ``switch_pointer`` does: a directory symlink renamed over another.

    Windows may refuse ``os.symlink`` (no privilege) and refuses ``os.replace`` over a directory symlink even when it
    allows symlinks (DEC-138), so the probe tries both, here, rather than naming a platform.
    """
    (folder / "target").mkdir()
    try:
        os.symlink("target", folder / "first", target_is_directory=True)
        os.symlink("target", folder / "second", target_is_directory=True)
        os.replace(folder / "second", folder / "first")
    except OSError:
        return False
    return True


def test_switch_pointer_replaces_a_real_symlink(tmp_path: Path) -> None:
    probe = tmp_path / "probe"
    probe.mkdir()
    if not _symlinks_work(probe):
        pytest.skip("directory symlinks cannot be created or replaced here")
    root = tmp_path / "root"
    for name in ("a", "b"):
        (root / "releases" / name).mkdir(parents=True)
        (root / "releases" / name / "index.html").write_text(name)
    assert deploy_site.read_pointer(root) is None
    deploy_site.switch_pointer(root, "a")
    assert deploy_site.read_pointer(root) == "a"
    assert (root / "current" / "index.html").read_text() == "a"
    deploy_site.switch_pointer(root, "b")
    assert deploy_site.read_pointer(root) == "b"
    assert (root / "current" / "index.html").read_text() == "b"
    assert os.readlink(root / "current") == os.path.join("releases", "b")  # relative: the root can move
    assert sorted(path.name for path in root.iterdir()) == ["current", "releases"]  # no leftover temporary link
