"""``python -m codegen``: regenerate every derived file of the repository, without network (DEC-120).

Runs the :data:`STEPS` in order, each in a fresh Python process started in the repository root, so a later step
imports what an earlier one wrote (the docs blocks read the regenerated package; ``llms.txt``, ``llms/`` and
``llms-full.txt`` read the filled docs; the site's pages in ``docs/site/`` read all of them, DEC-139). Stops at the
first failing step. Fetching and parsing the Bot API docs page stay separate commands (``codegen.fetch_docs``,
``codegen.parser``), and so does fetching the server sources of the error catalogue (``codegen.fetch_errors``,
DEC-156).

A new derived file is one entry in :data:`STEPS` (a module run with ``python -m`` and its arguments).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

STEPS: tuple[tuple[str, ...], ...] = (
    ("codegen.generator", "--spec", "spec/bot_api.json", "--out", "src/tgforge/_generated"),
    ("codegen.unasync", "--source", "src/tgforge/_async", "--out", "src/tgforge/_sync"),
    ("codegen.docs",),
    ("codegen.llms",),
    ("codegen.site",),
)
"""Module and arguments of each step, paths relative to the repository root."""


def main(argv: list[str] | None = None) -> int:
    """Run every step; the exit code of the first failing one, else 0."""
    cli = argparse.ArgumentParser(prog="codegen", description="Regenerate every derived file (DEC-120).")
    cli.parse_args(argv)
    # The repository's own code first, so the steps read this checkout (also when another one is installed).
    path = [str(ROOT / "src"), str(ROOT), *filter(None, [os.environ.get("PYTHONPATH")])]
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(path)}
    for step in STEPS:
        result = subprocess.run([sys.executable, "-m", *step], cwd=ROOT, env=env, check=False)  # noqa: S603
        if result.returncode:
            print(f"error: step {step[0]} failed (exit code {result.returncode})", file=sys.stderr)
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
