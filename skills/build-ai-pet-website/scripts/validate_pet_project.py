#!/usr/bin/env python3
"""Run portable safety and structure checks on a generated static pet website."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


TEXT_SUFFIXES = {".html", ".css", ".js", ".mjs", ".json", ".md", ".yml", ".yaml"}
SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"(?i)(api[_-]?key|authorization)\s*[:=]\s*['\"][^'\"]{16,}['\"]"),
)


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    if not root.is_dir():
        return [f"Project directory does not exist: {root}"]
    if not (root / "index.html").is_file():
        errors.append("Missing index.html")
    text_files = [path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES]
    if not text_files:
        errors.append("No website source files found")
    for path in text_files:
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"Text file is not UTF-8: {path.relative_to(root)}")
            continue
        if any(pattern.search(content) for pattern in SECRET_PATTERNS):
            errors.append(f"Possible embedded secret: {path.relative_to(root)}")
    if not list(root.rglob("*.png")):
        errors.append("No PNG character assets found")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir", type=Path)
    args = parser.parse_args()
    errors = validate(args.project_dir)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {args.project_dir.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
