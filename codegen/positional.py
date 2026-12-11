"""``python -m codegen.positional``: print the positional part of every method and shortcut (DEC-161).

Read-only, for review: one line per Bot API method in spec order, then one per shortcut of ``overrides.yaml``, each
with the call's positional parameters (Python names) in order. A parameter is written ``name`` when it is required,
``name?`` when it is optional but has no default (it must be passed, ``None`` allowed) and ``name=None`` when it has
the default ``None``; everything else is keyword-only. The second column says where a method's list comes from:
``rule`` or ``override`` (the ``positional`` section of ``overrides.yaml``). ``tests/test_positional.py`` pins the
whole output in ``tests/fixtures/positional.txt``, so every change to the table is a reviewed diff; after a reviewed
change, rewrite it with ``python -m codegen.positional -o tests/fixtures/positional.txt`` (not a shell redirect, which
in PowerShell writes UTF-16).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import msgspec

from codegen.generator import (
    GenerationError,
    Positional,
    positional_parameters,
    positional_parts,
    python_name,
    shortcut_object_name,
    shortcut_plans,
    shortcut_positional,
)
from codegen.overrides import Overrides, OverridesError
from codegen.overrides import load as overrides_load
from codegen.spec import Spec, decode

__all__ = ["main", "table"]

ROOT = Path(__file__).resolve().parents[1]


def _entry(item: Positional) -> str:
    if item.default:
        return f"{item.python_name}=None"
    return item.python_name if item.parameter.required else f"{item.python_name}?"


def table(spec: Spec, overrides: Overrides) -> str:
    """The printed table: methods (spec order), then a blank line and the shortcuts (file order), if any; LF line
    ends."""
    parts = positional_parts(spec, overrides)
    methods = {method.name: method for method in spec.methods}
    rows: list[tuple[str, str, str]] = []
    for method in spec.methods:
        names = parts[method.name]
        source = "override" if method.name in overrides.positional else "rule"
        entries = ", ".join(_entry(item) for item in positional_parameters(method, names))
        rows.append((method.name, source, f"{python_name(method.name)}({entries})"))
    width = max((len(name) for name, _, _ in rows), default=0)
    lines = [f"{name:<{width}}  {source:<8}  {call}" for name, source, call in rows]
    shortcuts: list[tuple[str, str, str]] = []
    for plan in shortcut_plans(spec, overrides):
        method = methods[plan.method.name]
        names = shortcut_positional(plan, parts[method.name])
        entries = [shortcut_object_name(plan), *(_entry(item) for item in positional_parameters(method, names))]
        shortcuts.append((plan.name, method.name, f"{plan.name}({', '.join(entries)})"))
    if shortcuts:
        name_width = max(len(name) for name, _, _ in shortcuts)
        method_width = max(len(method) for _, method, _ in shortcuts)
        lines.append("")
        lines += [f"{name:<{name_width}}  {method:<{method_width}}  {call}" for name, method, call in shortcuts]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """CLI: ``python -m codegen.positional [--spec F] [--overrides F] [-o tests/fixtures/positional.txt]``."""
    cli = argparse.ArgumentParser(prog="codegen.positional", description="Print every method's positional part.")
    cli.add_argument("--spec", type=Path, default=ROOT / "spec" / "bot_api.json", help="spec file")
    cli.add_argument("--overrides", type=Path, help="overrides file (default: overrides.yaml next to the spec)")
    cli.add_argument("-o", "--out", type=Path, help="write the table to this file (UTF-8, LF) instead of stdout")
    args = cli.parse_args(argv)
    try:
        spec = decode(args.spec.read_bytes())
        text = table(spec, overrides_load(args.overrides or args.spec.with_name("overrides.yaml")))
    except (OSError, msgspec.DecodeError, GenerationError, OverridesError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.out is None:
        sys.stdout.buffer.write(text.encode("utf-8"))
    else:
        args.out.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
