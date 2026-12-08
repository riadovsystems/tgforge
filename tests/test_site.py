"""The docs site (DEC-137, DEC-139): its pages written by ``python -m codegen.site``, ``mkdocs.yml`` and its build.

Every file under ``docs/site/`` is rendered by the step, and the committed pages must be exactly that (the command
itself is run twice in ``tests/test_regenerate.py``). ``mkdocs.yml`` is the only hand-written site file: its ``nav``
lists every page and nothing else, because the strict build of the pinned Zensical checks neither (DEC-139). The engine
is in the ``docs`` dependency group, not in ``dev``: the tests that run it skip when it is not installed.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

import pytest
import yaml
from codegen import site
from codegen.llms import REPOSITORY
from codegen.site import SITE_DIR, SiteError, render, render_index, write

ROOT = Path(__file__).resolve().parents[1]
MKDOCS = yaml.safe_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
BUILD = "uv run --group docs zensical build --strict"
"""The strict build command of DEC-139, used by the ``docs`` job and the deploy script."""

FIXTURE_README = """\
# tgforge

**The tagline.**

> ⚠️ A note, see [Testing](#testing).

## Why

- **One.** A [guide](#for-ai-agents) and [the docs](https://core.telegram.org/bots/api).

```python
## not a heading
```

<!-- generated: errors -->

A generated block.

<!-- /generated -->

## Calling the API

Not on the index.

## Testing

Neither.
"""
FIXTURE_INDEX = f"""\
# tgforge

**The tagline.**

> ⚠️ A note, see [Testing]({REPOSITORY}#testing).

## Why

- **One.** A [guide]({REPOSITORY}#for-ai-agents) and [the docs](https://core.telegram.org/bots/api).

```python
## not a heading
```

A generated block.
"""


def site_files(root: Path) -> dict[str, str]:
    """Every file under ``docs/site/`` of ``root``: path relative to it → text."""
    directory = root / SITE_DIR
    return {
        path.relative_to(directory).as_posix(): path.read_bytes().decode("utf-8")
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    }


# --- The pages --------------------------------------------------------------------------------------------------------


def test_committed_pages_are_current() -> None:
    assert site_files(ROOT) == render(ROOT), "docs/site/ is stale: rerun uv run --group dev python -m codegen"


def test_rendering_is_deterministic() -> None:
    assert render(ROOT) == render(ROOT)


def test_index_from_a_fixture_readme() -> None:
    assert render_index(FIXTURE_README) == FIXTURE_INDEX


def test_index_is_the_readme_top_and_why() -> None:
    index = render(ROOT)["index.md"]
    readme = (ROOT / "README.md").read_bytes().decode("utf-8")
    assert index.startswith("# tgforge\n\n**Telegram Bot API for Python")
    assert "> ⚠️ Early development" in index
    assert [line for line in index.splitlines() if line.startswith("## ")] == ["## Why"]
    assert "](#" not in index
    assert index.endswith("tested in CI.\n")
    assert "tested in CI." in readme


def test_a_readme_without_why_fails() -> None:
    with pytest.raises(SiteError, match="no '## Why' section"):
        render_index("# tgforge\n\n## Calling the API\n")


def test_write_removes_files_it_did_not_write(tmp_path: Path) -> None:
    directory = tmp_path / SITE_DIR
    (directory / "old" / "deeper").mkdir(parents=True)
    (directory / "old" / "deeper" / "renamed.md").write_bytes(b"# Renamed\n")
    (directory / "stray.md").write_bytes(b"# Stray\n")
    write(tmp_path, {"index.md": "# Index\n", "guide/page.md": "# Page\n"})
    assert site_files(tmp_path) == {"index.md": "# Index\n", "guide/page.md": "# Page\n"}
    assert not (directory / "old").exists()
    assert (directory / "index.md").read_bytes() == b"# Index\n"  # LF, no BOM


def test_main_writes_the_pages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "README.md").write_bytes(FIXTURE_README.encode())
    monkeypatch.setattr(site, "ROOT", tmp_path)
    assert site.main([]) == 0
    assert site_files(tmp_path) == {"index.md": FIXTURE_INDEX}


def test_main_fails_on_a_bad_readme(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "README.md").write_bytes(b"# tgforge\n")
    monkeypatch.setattr(site, "ROOT", tmp_path)
    assert site.main([]) == 1
    assert "no '## Why' section" in capsys.readouterr().err
    assert not (tmp_path / SITE_DIR).exists()


# --- mkdocs.yml -------------------------------------------------------------------------------------------------------


def nav_pages(nav: list[Any]) -> list[str]:
    """Every page path of a ``nav``, in order (sections flattened, external links skipped)."""
    pages: list[str] = []
    for entry in nav:
        value = next(iter(entry.values())) if isinstance(entry, dict) else entry
        if isinstance(value, list):
            pages += nav_pages(value)
        elif "://" not in value:
            pages.append(value)
    return pages


def nav_problems(nav: list[Any], pages: set[str]) -> list[str]:
    """What is wrong between a ``nav`` and the Markdown pages of the site."""
    listed = nav_pages(nav)
    problems = [f"{page}: in nav, no such page" for page in listed if page not in pages]
    problems += [f"{page}: listed twice in nav" for page in sorted({page for page in listed if listed.count(page) > 1})]
    problems += [f"{page}: a page outside nav" for page in sorted(pages - set(listed))]
    return problems


def test_nav_lists_every_page_once() -> None:
    pages = {name for name in render(ROOT) if name.endswith(".md")}
    assert nav_problems(MKDOCS["nav"], pages) == []
    assert nav_pages(MKDOCS["nav"])[0] == "index.md"


def test_nav_check_fails() -> None:
    nav = [{"Home": "index.md"}, {"Section": [{"A": "a.md"}, "gone.md", {"GitHub": "https://github.com"}]}, "a.md"]
    assert nav_problems(nav, {"index.md", "a.md", "new.md"}) == [
        "gone.md: in nav, no such page",
        "a.md: listed twice in nav",
        "new.md: a page outside nav",
    ]


def test_site_settings() -> None:
    assert MKDOCS["site_url"] == "https://tgforge.riadov.app/"
    assert MKDOCS["docs_dir"] == SITE_DIR
    assert MKDOCS["site_dir"] == "build/site"
    theme = MKDOCS["theme"]
    assert theme["language"] == "en"
    assert theme["font"] is False  # the default loads Google Fonts
    assert [entry["scheme"] for entry in theme["palette"]] == ["default", "slate"]
    assert all(entry["toggle"]["name"] for entry in theme["palette"])
    # No third-party requests (DEC-139): repo_url's widget fetches stars and forks from api.github.com.
    assert not {"repo_url", "google_analytics", "plugins", "extra_javascript", "extra_css"} & set(MKDOCS)
    assert "analytics" not in MKDOCS["extra"]
    assert [entry["link"] for entry in MKDOCS["extra"]["social"]] == [REPOSITORY]
    assert "build/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_zensical_is_pinned_in_its_own_group() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    groups = project["dependency-groups"]
    assert [re.fullmatch(r"zensical==[\d.]+", item) is not None for item in groups["docs"]] == [True]
    assert not any("zensical" in item for item in groups["dev"])
    version = groups["docs"][0].removeprefix("zensical==")
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    assert f'name = "zensical"\nversion = "{version}"\n' in lock
    assert '{ name = "zensical", specifier = "==' + version + '" }' in lock


def test_ci_builds_the_site_and_publishes_nothing() -> None:
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    workflow = yaml.safe_load(text)
    docs = workflow["jobs"]["docs"]
    runs = [step.get("run", "") for step in docs["steps"]]
    assert BUILD in runs
    assert "test -f build/site/index.html" in runs
    assert "matrix" not in docs.get("strategy", {})
    assert "--group docs" not in "\n".join(
        step.get("run", "") for name, job in workflow["jobs"].items() if name != "docs" for step in job["steps"]
    )
    actions = [step["uses"] for step in docs["steps"] if "uses" in step]
    assert actions == ["actions/checkout@v4", "astral-sh/setup-uv@v6"]
    assert workflow["permissions"] == {"contents": "read"}
    assert not re.search(r"deploy|publish|pages", text, re.I)


# --- The build (only where the docs group is installed) ---------------------------------------------------------------


def build(root: Path) -> subprocess.CompletedProcess[str]:
    """Zensical's strict build in ``root`` (the ``zensical`` command of :data:`BUILD`)."""
    return subprocess.run(  # noqa: S603 - fixed arguments
        [sys.executable, "-m", "zensical", "build", "--strict"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env={**{k: v for k, v in os.environ.items() if k != "FORCE_COLOR"}, "NO_COLOR": "1"},
        check=False,
    )


@pytest.fixture
def project(tmp_path: Path) -> Path:
    pytest.importorskip("zensical", reason="the docs group is not installed (uv sync --group docs)")
    shutil.copyfile(ROOT / "mkdocs.yml", tmp_path / "mkdocs.yml")
    shutil.copytree(ROOT / SITE_DIR, tmp_path / SITE_DIR)
    return tmp_path


def test_strict_build_of_the_site(project: Path) -> None:
    result = build(project)
    assert result.returncode == 0, result.stdout + result.stderr
    output = project / "build" / "site"
    assert (output / "index.html").is_file()
    assert (output / "search.json").is_file()
    html = (output / "index.html").read_text(encoding="utf-8")
    loaded = re.findall(r'<(?:link|script|img|iframe)[^>]+(?:src|href)="((?:https?:)?//[^"]*)"', html)
    assert [url for url in loaded if not url.startswith(MKDOCS["site_url"])] == [], "a third-party request"


@pytest.mark.parametrize(
    "link", ["[a](missing.md)", "[a](#no-such-anchor)", "[a](index.md#no-such-anchor)"], ids=["page", "anchor", "both"]
)
def test_strict_build_fails_on_a_broken_link(project: Path, link: str) -> None:
    page = project / SITE_DIR / "index.md"
    page.write_bytes(page.read_bytes() + f"\n{link}\n".encode())
    result = build(project)
    assert result.returncode != 0
    assert "does not exist" in result.stdout + result.stderr


def test_what_strict_build_does_not_catch(project: Path) -> None:
    """Pinned findings of DEC-139: these pass the strict build, so ``nav_problems`` and the link checker guard them."""
    (project / SITE_DIR / "outside.md").write_bytes(b"# Outside nav\n\n[file](missing.txt)\n")
    config = project / "mkdocs.yml"
    config.write_bytes(config.read_bytes() + b"  - Gone: gone.md\n")
    result = build(project)
    assert result.returncode == 0, result.stdout + result.stderr
