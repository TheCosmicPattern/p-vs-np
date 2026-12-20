#!/usr/bin/env python3
"""Compare the release manifest with the working files and, in a checkout, the Git index."""
from __future__ import annotations
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "docs" / "governance" / "MANIFEST.txt"
IGNORE_DIRS = {".git", ".lake", "_site", "__pycache__", "build"}
IGNORE_FILES = {".DS_Store"}


def collect_files() -> set[str]:
    found: set[str] = set()
    for directory, dirs, files in os.walk(ROOT):
        parent = Path(directory)
        dirs[:] = [name for name in dirs if name not in IGNORE_DIRS]
        # os.walk lists links to directories here even when it does not follow them.
        links = [name for name in dirs if (parent / name).is_symlink()]
        for name in files + links:
            if name in IGNORE_DIRS or name in IGNORE_FILES or Path(name).suffix == ".pyc":
                continue
            found.add((parent / name).relative_to(ROOT).as_posix())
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
    # Build products can be ignored while an explicitly shipped file in the
    # same directory still belongs to the release. Archives have no Git index.
    tracked = set()
    if (ROOT / ".git").exists():
        names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        tracked.update(os.fsdecode(name) for name in names.split(b"\0") if name)
    for name in tracked | listed:
        if Path(name).is_absolute() or ".." in Path(name).parts:
            continue
        path = ROOT / name
        if path.is_file() or path.is_symlink():
            actual.add(name)
    missing_from_manifest = sorted((actual | tracked) - listed)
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
