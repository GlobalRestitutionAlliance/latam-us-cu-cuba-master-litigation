#!/usr/bin/env python3
"""Regenerate VERIFICATION_KEYS/sha256_manifest.txt for this repository.

Repo-relative and hermetic: reads only files inside the repository root, uses only the
Python standard library.

Manifest format (FIPS 180-4 / sha256sum -c compatible):
    <64-hex sha256>  <repo-relative POSIX path>
one entry per line, sorted by path, strict LF line endings.

Exclusions: the manifest file itself, VCS metadata (.git), compiled Python caches.
Everything else in the working tree is covered.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_REL = "VERIFICATION_KEYS/sha256_manifest.txt"
SKIP_DIRS = {".git", "__pycache__"}
SKIP_SUFFIXES = {".pyc", ".pyo"}


def iter_manifest_files(root: Path):
    for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if rel == MANIFEST_REL:
            continue
        parts = set(rel.split("/"))
        if parts & SKIP_DIRS:
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        yield path, rel


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    lines = [f"{sha256_file(p)}  {rel}" for p, rel in iter_manifest_files(REPO_ROOT)]
    target = REPO_ROOT / MANIFEST_REL
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"Wrote {MANIFEST_REL}: {len(lines)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
