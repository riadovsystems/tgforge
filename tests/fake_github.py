"""The recorded error sources (``tests/fixtures/error_sources/``) served as GitHub would at two commits, for the daily
job's check of the error catalogue's pin (``codegen.update``, DEC-186); never the network.

:class:`FakeGitHub` answers the calls of :mod:`codegen.fetch_errors`: the newest commit of telegram-bot-api, the
``td`` submodule entry, the td tree one level at a time and the raw files. :func:`errors_repository` makes a copied
repository's pin and catalogue those of the recorded sources at :data:`OLD`, with the given hints.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path

from codegen.errors_catalogue import extract, read_catalogue
from codegen.fetch_errors import BOT_API_REPOSITORY, TD_REPOSITORY, Pin, raw_url, write_pin
from codegen.generator import error_plan
from codegen.overrides import load as load_overrides
from codegen.spec import decode

FIXTURES = Path(__file__).parent / "fixtures" / "error_sources"
CLIENT = "telegram-bot-api/Client.cpp"
OLD = "5df614c91dab8662cfbb24a501ec89949fdcfebb"
"""The commit the recorded sources are excerpts of (DEC-156)."""
NEW = "0123456789abcdef0123456789abcdef01234567"
"""A newer commit of telegram-bot-api, with the same td submodule commit."""
TD = "f10611ee1f03f91ddae8185483a1ccfd3d664668"
API = "https://api.github.com/repos"
LATEST = f"{API}/{BOT_API_REPOSITORY}/commits?per_page=1"
"""The one call made when the pin is the newest commit."""
# A line of the recorded Client.cpp inside a function a request reaches, where a test adds or removes a text.
ANCHOR = "            if (forum_topic_id == GENERAL_FORUM_TOPIC_ID) {\n"
REMOVED_LINE = '    return td::Status::Error(400, "Message identifiers are not specified");\n'


def recorded_sources() -> dict[str, bytes]:
    """The recorded sources (Client.h with them), path in the checkout → bytes."""
    paths = sorted([*FIXTURES.rglob("*.cpp"), *FIXTURES.rglob("*.h")])
    return {path.relative_to(FIXTURES).as_posix(): path.read_bytes() for path in paths}


def with_text(text: str) -> dict[str, bytes]:
    """The recorded sources with one more error text sent by Client.cpp (``Bad Request: …``)."""
    files = recorded_sources()
    client = files[CLIENT].decode()
    assert client.count(ANCHOR) == 1
    added = (
        "            if (forum_topic_id < 0) {\n"
        f'              return fail_query(400, "{text}", std::move(query));\n'
        "            }\n"
    )
    files[CLIENT] = client.replace(ANCHOR, added + ANCHOR).encode()
    return files


def without_message_identifiers() -> dict[str, bytes]:
    """The recorded sources without "Message identifiers are not specified"."""
    files = recorded_sources()
    client = files[CLIENT].decode()
    assert client.count(REMOVED_LINE) == 1
    files[CLIENT] = client.replace(REMOVED_LINE, "    return td::Status::OK();\n").encode()
    return files


def make_pin(commit: str, files: Mapping[str, bytes]) -> Pin:
    digests = {path: hashlib.sha256(data).hexdigest() for path, data in files.items()}
    return Pin(BOT_API_REPOSITORY, commit, TD_REPOSITORY, TD, digests)


def catalogue_text(pin: Pin, files: Mapping[str, bytes]) -> str:
    """The catalogue ``codegen.errors_catalogue`` writes for these sources and this pin."""
    return extract({path: data.decode() for path, data in files.items()}, json.loads(pin.to_json()))[1]


class FakeGitHub:
    """An opener of :mod:`codegen.fetch_errors`: ``latest`` is the newest commit, ``files`` its sources."""

    def __init__(self, latest: str = OLD, files: Mapping[str, bytes] | None = None) -> None:
        files = recorded_sources() if files is None else files
        pin = make_pin(latest, files)
        top = [p.rsplit("/", 1)[1] for p in files if p.startswith("td/td/telegram/") and p.count("/") == 3]
        nested = [p.rsplit("/", 1)[1] for p in files if p.startswith("td/td/telegram/files/")]
        telegram = [{"path": name, "type": "blob", "sha": "1" * 40} for name in top]
        telegram.append({"path": "files", "type": "tree", "sha": "c" * 40})
        answers: dict[str, object] = {
            LATEST: [{"sha": latest}],
            f"{API}/{BOT_API_REPOSITORY}/contents/td?ref={latest}": {"type": "submodule", "sha": TD},
            f"{API}/{TD_REPOSITORY}/git/trees/{TD}": {"tree": [{"path": "td", "type": "tree", "sha": "a" * 40}]},
            f"{API}/{TD_REPOSITORY}/git/trees/{'a' * 40}": {
                "tree": [{"path": "telegram", "type": "tree", "sha": "b" * 40}]
            },
            f"{API}/{TD_REPOSITORY}/git/trees/{'b' * 40}": {"tree": telegram},
            f"{API}/{TD_REPOSITORY}/git/trees/{'c' * 40}": {
                "tree": [{"path": name, "type": "blob", "sha": "1" * 40} for name in nested]
            },
        }
        self.answers = {url: json.dumps(answer).encode() for url, answer in answers.items()}
        self.answers |= {raw_url(pin, path): data for path, data in files.items()}
        self.urls: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.urls.append(url)
        return self.answers[url]


def hint_yaml(pattern: str, name: str, code: int = 400) -> str:
    return f"  - {{entry: {json.dumps(pattern)}, error_code: {code}, name: {name}, hint: Check it against the docs.}}\n"


def add_hints(root: Path, *hints: str) -> None:
    """Put ``hints`` (lines of :func:`hint_yaml`) first under ``errors:`` of the copy's ``spec/overrides.yaml``."""
    path = root / "spec" / "overrides.yaml"
    text = path.read_text(encoding="utf-8")
    assert text.count("\nerrors:\n") == 1
    path.write_text(text.replace("\nerrors:\n", "\nerrors:\n" + "".join(hints), 1), encoding="utf-8", newline="\n")


def drop_catalogue_hints(root: Path) -> None:
    """Remove the hints for catalogue entries (``- entry: …`` items, DEC-185) from the copy's ``spec/overrides.yaml``:
    they name entries of the committed catalogue, which the recorded sources' small one does not have."""
    path = root / "spec" / "overrides.yaml"
    kept: list[str] = []
    skipping = False
    for line in path.read_text(encoding="utf-8").splitlines(keepends=True):
        if line.startswith("  - "):
            skipping = line.startswith("  - entry:")
        elif not line.startswith("    "):
            skipping = False
        if not skipping:
            kept.append(line)
    path.write_text("".join(kept), encoding="utf-8", newline="\n")
    assert not any(error.entry for error in load_overrides(path).errors)


def hint_the_rest(root: Path) -> None:
    """Every entry of the copy's catalogue without a hint gets one, under the class name the rules give it, as
    ``python -m codegen`` wants (DEC-196)."""
    spec = decode((root / "spec" / "bot_api.json").read_bytes())
    overrides = load_overrides(root / "spec" / "overrides.yaml")
    catalogue = read_catalogue((root / "spec" / "bot_api_errors.json").read_bytes())
    plan = error_plan(overrides, spec, catalogue)
    add_hints(root, *(hint_yaml(entry.pattern, plan.names[entry], entry.error_code) for entry in plan.without_hint))


def errors_repository(root: Path, *hints: str) -> None:
    """The copy's pin and catalogue those of the recorded sources at :data:`OLD`, ``hints`` added (instead of the
    committed hints for catalogue entries), the rest with a hint each."""
    files = recorded_sources()
    pin = make_pin(OLD, files)
    write_pin(pin, root / "spec" / "error_sources.json")
    (root / "spec" / "bot_api_errors.json").write_text(catalogue_text(pin, files), encoding="utf-8", newline="\n")
    drop_catalogue_hints(root)
    add_hints(root, *hints)
    hint_the_rest(root)
