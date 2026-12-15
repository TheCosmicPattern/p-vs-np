#!/usr/bin/env python3
"""tools/check_manifest.py -- Verify every tracked repo file is listed in docs/governance/MANIFEST.txt."""
from __future__ import annotations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "governance" / "MANIFEST.txt"
IGNORE_DIRS = {".git", ".lake", "_site", "__pycache__", "build"}
IGNORE_FILES = {".DS_Store"}


def collect_files() -> set[str]:
    found: set[str] = set()
    for p in ROOT.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(ROOT)
        if any(part in IGNORE_DIRS for part in rel.parts):
            continue
        if rel.name in IGNORE_FILES or rel.suffix == ".pyc":
            continue
        found.add(rel.as_posix())
    return found


def main() -> int:
    if not MANIFEST.exists():
        print(f"FAIL: missing {MANIFEST}", file=sys.stderr)
        return 1
    listed = {
        line.strip()
        for line in MANIFEST.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    }
    actual = collect_files()
    missing_from_manifest = sorted(actual - listed)
    missing_from_disk = sorted(listed - actual)
    if missing_from_manifest or missing_from_disk:
        if missing_from_manifest:
            print("FAIL: unlisted files:", missing_from_manifest, file=sys.stderr)
        if missing_from_disk:
            print("FAIL: listed files missing on disk:", missing_from_disk, file=sys.stderr)
        return 1
    print(f"MANIFEST PASS: {len(actual)}/{len(actual)} files accounted for.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
