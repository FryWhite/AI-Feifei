#!/usr/bin/env python3
"""Inspect numerically ordered PNG animation actions and emit a JSON manifest."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path


def numeric_key(path: Path) -> tuple[tuple[int, ...], str]:
    numbers = tuple(int(value) for value in re.findall(r"\d+", path.stem))
    return numbers or (0,), path.name.casefold()


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as stream:
        header = stream.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError(f"Not a valid PNG header: {path}")
    return struct.unpack(">II", header[16:24])


def inspect(root: Path) -> dict[str, object]:
    if not root.is_dir():
        raise ValueError(f"Asset directory does not exist: {root}")
    actions: dict[str, list[dict[str, object]]] = {}
    for path in root.rglob("*.png"):
        relative = path.relative_to(root)
        action = relative.parts[0] if len(relative.parts) > 1 else "default"
        width, height = png_size(path)
        actions.setdefault(action, []).append(
            {"file": relative.as_posix(), "width": width, "height": height}
        )
    if not actions:
        raise ValueError(f"No PNG animation frames found in {root}")
    for frames in actions.values():
        frames.sort(key=lambda frame: numeric_key(Path(str(frame["file"]))))
    return {"root": str(root.resolve()), "actions": dict(sorted(actions.items()))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset_dir", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = inspect(args.asset_dir)
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
