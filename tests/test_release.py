"""The first generated release (DEC-002, DEC-143, DEC-150): what PyPI gets, and the versions that must agree.

The wheel is built offline (``uv build --wheel --offline``, as in ``tests/test_guide.py``) and its ``METADATA`` read:
the version, the README as the Markdown description, the project URLs, ``Requires-Python`` and ``Requires-Dist``.
PyPI shows the README without the site's link rewriting, so every README link is absolute.
"""

import email.parser
import email.policy
import re
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path

import pytest
from codegen.changelog import main
from codegen.site import map_links
from codegen.spec import decode

import tgforge
from tgforge.__main__ import SITE_URL

ROOT = Path(__file__).resolve().parents[1]
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
VERSION: str = PROJECT["version"]


def test_the_versions_agree(capsys: pytest.CaptureFixture[str]) -> None:
    """``project.version`` is in ``uv.lock``, ``tgforge.__version__`` and the newest ``CHANGELOG.md`` section, which
    has notes; its ``X.Y`` is ``BOT_API_VERSION``, the spec's version."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    (locked,) = [package["version"] for package in lock["package"] if package["name"] == "tgforge"]
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    newest = re.findall(r"^## (\S+) — \d{4}-\d{2}-\d{2}$", changelog, re.M)[0]
    assert locked == tgforge.__version__ == newest == VERSION
    major, minor, _ = VERSION.split(".")
    spec = decode((ROOT / "spec" / "bot_api.json").read_bytes())
    assert tgforge.BOT_API_VERSION == f"{major}.{minor}" == spec.version
    assert main(["notes", VERSION]) == 0
    assert capsys.readouterr().out.strip()


def test_every_readme_link_is_absolute() -> None:
    """PyPI resolves neither a relative link nor an in-page anchor of the README: each is a site or GitHub URL."""
    links: list[str] = []

    def record(url: str) -> str:
        links.append(url)
        return url

    map_links((ROOT / "README.md").read_text(encoding="utf-8"), record)
    assert links
    assert [url for url in links if not url.startswith("https://")] == []


def test_wheel_metadata(tmp_path: Path) -> None:
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")
    result = subprocess.run(  # noqa: S603 - fixed arguments, the repository's own build
        [uv, "build", "--wheel", "--offline", "--no-progress", "--out-dir", str(tmp_path), str(ROOT)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    (wheel,) = tmp_path.glob("*.whl")
    assert wheel.name == f"tgforge-{VERSION}-py3-none-any.whl"
    with zipfile.ZipFile(wheel) as archive:
        raw = archive.read(f"tgforge-{VERSION}.dist-info/METADATA")
    metadata = email.parser.BytesParser(policy=email.policy.compat32).parsebytes(raw)
    assert metadata["Name"] == "tgforge"
    assert metadata["Version"] == VERSION
    assert metadata["Requires-Python"] == ">=3.11"
    assert metadata["Description-Content-Type"] == "text/markdown"
    payload = metadata.get_payload(decode=True)
    assert isinstance(payload, bytes)
    assert payload.decode("utf-8") == (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Development Status :: 3 - Alpha" in metadata.get_all("Classifier", [])
    urls = dict(line.split(", ", 1) for line in metadata.get_all("Project-URL", []))
    assert {name.lower(): url for name, url in urls.items()} == {
        name.lower(): url for name, url in PROJECT["urls"].items()
    }
    assert urls["Documentation"] == SITE_URL
    requires = metadata.get_all("Requires-Dist", [])
    assert sorted(requires) == sorted(
        [*PROJECT["dependencies"], *(f"{spec}; extra == 'redis'" for spec in PROJECT["optional-dependencies"]["redis"])]
    )
