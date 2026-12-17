"""Fetch the Bot API server sources the error catalogue is read from (DEC-156).

Usage::

    python -m codegen.fetch_errors [--output DIR]          # download the pinned files, check their SHA-256
    python -m codegen.fetch_errors --pin COMMIT [--output DIR]   # move the pin to a commit of telegram-bot-api
    python codegen/fetch_errors.py --newest --output DIR         # the daily job: the newest commit's sources, if newer

The sources are ``telegram-bot-api/Client.cpp`` and ``Client.h`` (read for the string defaults of its declarations,
DEC-157) of tdlib/telegram-bot-api at the pinned commit and every ``td/telegram/*.cpp`` and ``td/telegram/files/*.cpp``
of tdlib/td at the commit that commit's ``td`` submodule points to, so one pin covers both. The pin is
``spec/error_sources.json``; its paths are relative to a checkout of telegram-bot-api with its submodule, so a path
under ``td/`` is a file of tdlib/td. Files are downloaded from ``raw.githubusercontent.com`` by commit; moving the pin
also asks the GitHub REST API for the submodule commit and the file lists of ``td/telegram`` and
``td/telegram/files``. A token in ``GITHUB_TOKEN`` (or ``GH_TOKEN``) is sent to ``api.github.com`` only, as
``Authorization: Bearer``, never to another host and never printed (DEC-199): without one GitHub allows 60 calls an hour
per IP address, shared by the runners of the daily job. The downloaded files go to ``build/error_sources/`` (ignored
by git) and are never committed; only the pin and what the extractor writes are. Like :mod:`codegen.fetch_docs` this
runs by hand or in the daily job (``--newest``, :func:`newest`, read by ``codegen.update --error-sources``, DEC-186,
DEC-199), never in tests: they pass a fake ``opener`` (DEC-005). Standard library only, so the daily job runs it as a
script with the system Python before any generated code (DEC-199)."""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

__all__ = [
    "BOT_API_FILES",
    "BOT_API_REPOSITORY",
    "DEFAULT_OUTPUT",
    "PIN_PATH",
    "SUBMODULE",
    "Pin",
    "PinError",
    "download",
    "fetch_url",
    "latest_commit",
    "load_pin",
    "make_pin",
    "newest",
    "raw_url",
    "write_pin",
]

ROOT = Path(__file__).resolve().parents[1]
PIN_PATH = ROOT / "spec" / "error_sources.json"
DEFAULT_OUTPUT = ROOT / "build" / "error_sources"

BOT_API_REPOSITORY = "tdlib/telegram-bot-api"
BOT_API_FILES = ("telegram-bot-api/Client.cpp", "telegram-bot-api/Client.h")  # the header: its defaults (DEC-157)
SUBMODULE = "td"  # the submodule path in telegram-bot-api
TD_REPOSITORY = "tdlib/td"
TD_DIRECTORY = "td/telegram"  # in tdlib/td: its top-level *.cpp files are sources
TD_SUBDIRECTORIES = ("files",)  # and those of these subdirectories (file_id, uploads); not net/ or logevent/

API_HOST = "api.github.com"
ALLOWED_HOSTS = frozenset({"raw.githubusercontent.com", API_HOST})
TOKEN_VARIABLES = ("GITHUB_TOKEN", "GH_TOKEN")  # the first one set is sent to API_HOST only (DEC-199)
NEWEST_PIN = "error_sources.json"  # the pin :func:`newest` writes into its output directory
_COMMIT = re.compile(r"[0-9a-f]{40}")

Opener = Callable[[str], bytes]


class PinError(Exception):
    """The pin file is malformed, or a downloaded file does not match its SHA-256."""


def _token() -> str | None:
    for name in TOKEN_VARIABLES:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return None


def fetch_url(url: str, timeout: float = 60.0) -> bytes:
    """Download one URL of GitHub (raw files or the REST API) and return the bytes.

    A REST API call carries the token of :data:`TOKEN_VARIABLES` when one is set (DEC-199), as an unredirected header,
    so a redirect elsewhere does not carry it; a raw file never does (``raw.githubusercontent.com`` takes no token)."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"only https URLs of {', '.join(sorted(ALLOWED_HOSTS))} are allowed: {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "tgforge-codegen"})  # noqa: S310
    token = _token()
    if token is not None and parts.netloc == API_HOST:
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return response.read()


@dataclass(frozen=True, slots=True)
class Pin:
    """``spec/error_sources.json``: the commit of telegram-bot-api, its ``td`` submodule commit, the files."""

    repository: str
    commit: str
    td_repository: str
    td_commit: str
    files: Mapping[str, str]  # path in the telegram-bot-api checkout → SHA-256 hex

    def to_json(self) -> str:
        data = {
            "repository": self.repository,
            "commit": self.commit,
            "submodules": {SUBMODULE: {"repository": self.td_repository, "commit": self.td_commit}},
            "files": dict(sorted(self.files.items())),
        }
        return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def raw_url(pin: Pin, path: str) -> str:
    """The raw.githubusercontent.com URL of a pinned path (a ``td/`` path is a file of the submodule)."""
    prefix = SUBMODULE + "/"
    if path.startswith(prefix):
        return f"https://raw.githubusercontent.com/{pin.td_repository}/{pin.td_commit}/{path[len(prefix) :]}"
    return f"https://raw.githubusercontent.com/{pin.repository}/{pin.commit}/{path}"


def _check_commit(value: object, where: str) -> str:
    if not isinstance(value, str) or not _COMMIT.fullmatch(value):
        raise PinError(f"{where}: expected a full 40-character commit hash, got {value!r}")
    return value


def _check_path(path: str) -> None:
    parts = path.split("/")
    if path.startswith("/") or "\\" in path or any(part in {"", ".", ".."} for part in parts):
        raise PinError(f"files: {path!r} is not a plain relative path")


def load_pin(path: Path = PIN_PATH) -> Pin:
    """Read and check the pin file."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise PinError(f"{path}: {error}") from error
    if not isinstance(data, dict) or set(data) != {"repository", "commit", "submodules", "files"}:
        raise PinError(f"{path}: expected the keys repository, commit, submodules, files")
    submodules = data["submodules"]
    if not isinstance(submodules, dict) or set(submodules) != {SUBMODULE}:
        raise PinError(f"{path}: submodules: expected exactly {SUBMODULE!r}")
    td = submodules[SUBMODULE]
    if not isinstance(td, dict) or set(td) != {"repository", "commit"}:
        raise PinError(f"{path}: submodules.{SUBMODULE}: expected the keys repository, commit")
    files = data["files"]
    if not isinstance(files, dict) or not files:
        raise PinError(f"{path}: files: expected a non-empty object of path to SHA-256")
    for file, digest in files.items():
        _check_path(file)
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise PinError(f"{path}: files.{file}: expected a SHA-256 hex digest, got {digest!r}")
    if not isinstance(data["repository"], str) or not isinstance(td["repository"], str):
        raise PinError(f"{path}: repository: expected text")
    return Pin(
        repository=data["repository"],
        commit=_check_commit(data["commit"], f"{path}: commit"),
        td_repository=td["repository"],
        td_commit=_check_commit(td["commit"], f"{path}: submodules.{SUBMODULE}.commit"),
        files=files,
    )


def write_pin(pin: Pin, path: Path = PIN_PATH) -> None:
    path.write_text(pin.to_json(), encoding="utf-8", newline="\n")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download(pin: Pin, output: Path = DEFAULT_OUTPUT, opener: Opener = fetch_url) -> list[Path]:
    """Download every pinned file into ``output`` (the checkout layout) and check its SHA-256.

    A file already there with the pinned digest is kept without a download. A mismatch raises :class:`PinError`
    naming the file, and nothing is written for it. Returns the paths of all pinned files.
    """
    paths: list[Path] = []
    for file, digest in sorted(pin.files.items()):
        target = output / file
        if not (target.is_file() and _sha256(target.read_bytes()) == digest):
            data = opener(raw_url(pin, file))
            actual = _sha256(data)
            if actual != digest:
                raise PinError(f"{file}: SHA-256 {actual} does not match the pinned {digest} (commit moved?)")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        paths.append(target)
    return paths


def _api(opener: Opener, path: str) -> object:
    return json.loads(opener(f"https://api.github.com/{path}"))


def latest_commit(opener: Opener = fetch_url) -> str:
    """The newest commit of telegram-bot-api's default branch (one GitHub REST API call): the daily job's check of
    the pin (``codegen.update``)."""
    listing = _api(opener, f"repos/{BOT_API_REPOSITORY}/commits?per_page=1")
    if not isinstance(listing, list) or not listing or not isinstance(listing[0], dict):
        raise PinError(f"{BOT_API_REPOSITORY}: the newest commit could not be read")
    return _check_commit(listing[0].get("sha"), f"{BOT_API_REPOSITORY}: the newest commit")


def _submodule_commit(opener: Opener, commit: str) -> str:
    entry = _api(opener, f"repos/{BOT_API_REPOSITORY}/contents/{SUBMODULE}?ref={commit}")
    if not isinstance(entry, dict) or entry.get("type") != "submodule":
        raise PinError(f"{BOT_API_REPOSITORY}@{commit}: {SUBMODULE!r} is not a submodule")
    return _check_commit(entry.get("sha"), f"{BOT_API_REPOSITORY}@{commit}: submodule {SUBMODULE}")


def _tree(opener: Opener, sha: str, where: str) -> list[dict[str, str]]:
    listing = _api(opener, f"repos/{TD_REPOSITORY}/git/trees/{sha}")
    if not isinstance(listing, dict) or listing.get("truncated") or not isinstance(listing.get("tree"), list):
        raise PinError(f"{TD_REPOSITORY}: the tree of {where} could not be listed in full")
    return listing["tree"]


def _subtree(entries: list[dict[str, str]], name: str, where: str) -> str:
    found = [e["sha"] for e in entries if e.get("path") == name and e.get("type") == "tree"]
    if len(found) != 1:
        raise PinError(f"{TD_REPOSITORY}: no directory {name!r} in {where}")
    return found[0]


def _cpp_files(entries: list[dict[str, str]], directory: str) -> list[str]:
    names = [e["path"] for e in entries if e.get("type") == "blob" and e["path"].endswith(".cpp")]
    return [f"{SUBMODULE}/{directory}/{name}" for name in names]


def _td_sources(opener: Opener, td_commit: str) -> list[str]:
    """The ``*.cpp`` files of ``td/telegram`` and its :data:`TD_SUBDIRECTORIES` at the td commit, walking the git
    tree one level at a time (small answers, never truncated)."""
    entries = _tree(opener, td_commit, td_commit)
    where = ""
    for name in TD_DIRECTORY.split("/"):
        where = f"{where}/{name}" if where else name
        entries = _tree(opener, _subtree(entries, name, where), where)
    files = _cpp_files(entries, TD_DIRECTORY)
    for name in TD_SUBDIRECTORIES:
        directory = f"{TD_DIRECTORY}/{name}"
        files += _cpp_files(_tree(opener, _subtree(entries, name, TD_DIRECTORY), directory), directory)
    return sorted(files)


def make_pin(commit: str, output: Path = DEFAULT_OUTPUT, opener: Opener = fetch_url) -> Pin:
    """Pin a commit of telegram-bot-api: resolve its ``td`` submodule, list the sources, download them and hash them."""
    commit = _check_commit(commit, "--pin")
    td_commit = _submodule_commit(opener, commit)
    files = [*BOT_API_FILES, *_td_sources(opener, td_commit)]
    unhashed = Pin(BOT_API_REPOSITORY, commit, TD_REPOSITORY, td_commit, {})
    digests: dict[str, str] = {}
    for file in files:
        data = opener(raw_url(unhashed, file))
        digests[file] = _sha256(data)
        target = output / file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return Pin(BOT_API_REPOSITORY, commit, TD_REPOSITORY, td_commit, digests)


def newest(output: Path, pin_file: Path = PIN_PATH, opener: Opener = fetch_url) -> Pin | None:
    """The daily job's fetch (DEC-186, DEC-199): ``None`` when the pin is the newest commit of telegram-bot-api (one
    REST API call); else that commit's sources, downloaded into ``output`` by :func:`make_pin`, and their pin, written
    to ``output`` / :data:`NEWEST_PIN` (the committed pin is not touched). ``output`` is made and a stale
    :data:`NEWEST_PIN` in it removed first, so the directory always says what was found."""
    output.mkdir(parents=True, exist_ok=True)
    (output / NEWEST_PIN).unlink(missing_ok=True)
    commit = latest_commit(opener)
    if commit == load_pin(pin_file).commit:
        return None
    pin = make_pin(commit, output, opener)
    write_pin(pin, output / NEWEST_PIN)
    return pin


def main(argv: list[str] | None = None, opener: Opener = fetch_url) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="where the sources go")
    parser.add_argument("--pin-file", type=Path, default=PIN_PATH, help=argparse.SUPPRESS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pin", metavar="COMMIT", help="move the pin to this commit of telegram-bot-api")
    mode.add_argument(
        "--newest", action="store_true", help=f"fetch the newest commit's sources and pin into --output/{NEWEST_PIN}"
    )
    args = parser.parse_args(argv)
    try:
        if args.newest:
            found = newest(args.output, args.pin_file, opener)
            if found is None:
                print("the pin is the newest commit")
            else:
                print(f"newer {found.repository}@{found.commit} (td {found.td_commit}), {len(found.files)} files")
        elif args.pin is not None:
            pin = make_pin(args.pin, args.output, opener)
            write_pin(pin, args.pin_file)
            print(f"pinned {pin.repository}@{pin.commit} (td {pin.td_commit}), {len(pin.files)} files")
        else:
            pin = load_pin(args.pin_file)
            paths = download(pin, args.output, opener)
            print(f"{len(paths)} files of {pin.repository}@{pin.commit} in {args.output}")
    except (PinError, OSError, http.client.HTTPException) as error:  # a network error names the URL, no header
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
