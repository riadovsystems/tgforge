"""Record the Bot API documentation page into a fixture.

Usage: ``python codegen/fetch_docs.py [--url URL] [--output PATH]``

This is the only code that touches the network; tests read the recorded fixture (DEC-005).
"""

from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

DOCS_URL = "https://core.telegram.org/bots/api"
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "bot_api.html"


def fetch(url: str = DOCS_URL, timeout: float = 30.0) -> bytes:
    """Download the page and return the raw bytes."""
    if not url.startswith("https://"):
        raise ValueError(f"only https URLs are allowed: {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "tgforge-codegen"})  # noqa: S310
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return response.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DOCS_URL)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)
    data = fetch(args.url)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    print(f"saved {len(data)} bytes to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
