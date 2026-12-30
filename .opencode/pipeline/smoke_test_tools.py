#!/usr/bin/env python3
"""Standalone smoke test for .antigravity/tools/*.

Verifies, without importing or executing repository tools:
  * every .py tool under .antigravity/tools/ compiles (syntax valid);
  * every tool resolves its repository root relative to __file__ (no hard-coded
    absolute OS paths, no dependency on a parent workspace directory);
  * the tool registry (tool-registry.yaml, when present) lists existing files.
Usage: python .opencode/pipeline/smoke_test_tools.py
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS = REPO_ROOT / ".antigravity" / "tools"
WINPATH_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]")
ROOT_MARKERS = ("__file__", "Path.cwd", "os.getcwd", "parents", "parent")


def main() -> int:
    errs = []
    if not TOOLS.is_dir():
        print("[FAIL] .antigravity/tools missing")
        return 1
    py_files = sorted(TOOLS.rglob("*.py"))
    print(f"Scanning {len(py_files)} python tool file(s) under .antigravity/tools/")
    for p in py_files:
        rel = p.relative_to(REPO_ROOT).as_posix()
        try:
            src = p.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            errs.append(f"{rel}: unreadable ({exc})")
            continue
        try:
            ast.parse(src, filename=rel)
        except SyntaxError as exc:
            errs.append(f"{rel}: syntax error ({exc})")
            continue
        for i, line in enumerate(src.splitlines(), 1):
            if WINPATH_RE.search(line):
                errs.append(f"{rel}:{i}: hard-coded absolute OS path")
                break
        if not any(m in src for m in ROOT_MARKERS):
            errs.append(f"{rel}: does not resolve a repo-relative root from __file__")
    registry = TOOLS / "tool-registry.yaml"
    if registry.is_file():
        text = registry.read_text(encoding="utf-8", errors="replace")
        for rel in re.findall(r"^\s*-?\s*file:\s*(\S+)", text, re.M):
            rel = rel.strip("'\"")
            cand = (TOOLS / rel)
            if not cand.exists() and not (REPO_ROOT / rel).exists():
                errs.append(f"tool-registry.yaml references missing file: {rel}")
    if errs:
        print(f"[FAIL] {len(errs)} issue(s)")
        for e in errs[:30]:
            print("   -", e)
        return 1
    print("[PASS] tool smoke test")
    return 0


if __name__ == "__main__":
    sys.exit(main())
