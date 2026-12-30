#!/usr/bin/env python3
"""Standalone validation suite for this repository.

Run from any working directory:
    python .opencode/pipeline/validate_repo.py

Hermetic by construction: standard library only, and every path is resolved relative to
REPO_ROOT derived from this file's location. Nothing outside the repository is read, no
network access is performed.

Checks
  1. structure_parity    canonical directories and files exist
  2. hermeticity         no absolute OS paths; no stale "planned remote" boilerplate
  3. status_discipline   anchor lines carry status tokens; no unearned VERIFIED claim
  4. manifest_integrity  sha256_manifest.txt matches the working tree
  5. internal_links      repo-relative markdown links resolve
  6. audit_log           Expansion_and_Audit_Log.md has a dated batch entry
Exit code 0 = all checks pass.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_REL = "VERIFICATION_KEYS/sha256_manifest.txt"
SKIP_DIRS = {".git", "__pycache__"}
SKIP_SUFFIXES = {".pyc", ".pyo"}
BACKUP_DIR = "99_Archives_and_Manifests/pre_bolster_backup/"
# Records that legitimately describe the retired dual 03/04 numbering.
NUMBERING_HISTORY_FILES = {
    "Expansion_and_Audit_Log.md",
    "Master_Chain_of_Custody_Log.md",
    "GOVERNANCE.md",
    "00_Master_Knowledge_Base/CUBA_BASELINE_STANDARD.md",
    "00_Master_Knowledge_Base/CROSS_REPO_LINKS.md",
}

TEXT_SUFFIXES = {
    ".md", ".txt", ".csv", ".yaml", ".yml", ".json", ".py", ".ps1",
    ".html", ".css", ".js", ".xml",
}
TEXT_NAMES = {"CODEOWNERS", ".gitignore", ".gitattributes"}

REQUIRED_DIRS = [
    ".antigravity/agents", ".antigravity/skills", ".antigravity/tools",
    ".antigravity/datasets", ".antigravity/workflows", ".antigravity/knowledge",
    ".antigravity/templates", ".antigravity/rules",
    ".github/ISSUE_TEMPLATE", ".github/workflows", ".opencode",
    "00_Master_Knowledge_Base", "01_Pleadings_and_Complaints",
    "02_Discovery_and_Evidentiary", "03_Evidentiary_Exhibits",
    "04_Motions_and_Briefs", "05_International_Tribunals",
    "06_Weaponized_Pleadings", "07_Strategic_Doctrines_and_Red_Team",
    "08_Trial_and_Appellate_Prep", "09_Enforcement_and_Restitution",
    "99_Archives_and_Manifests", "VERIFICATION_KEYS",
]

REQUIRED_FILES = [
    ".gitattributes", ".gitignore", ".github/CODEOWNERS",
    ".github/PULL_REQUEST_TEMPLATE.md", "README.md", "CONTRIBUTING.md",
    "GOVERNANCE.md", "LICENSE.md", "MANIFESTO.md", "SECURITY.md",
    "Master_Armory_Manifest.md", "Master_Chain_of_Custody_Log.md",
    "Expansion_and_Audit_Log.md", "VERIFICATION_KEYS/sha256_manifest.txt",
    "00_Master_Knowledge_Base/RESEARCH_PROTOCOL.md",
    "00_Master_Knowledge_Base/executive_summary_dossier.md",
    "00_Master_Knowledge_Base/CUBA_BASELINE_STANDARD.md",
    "00_Master_Knowledge_Base/CROSS_REPO_LINKS.md",
    "06_Weaponized_Pleadings/README.md",
    ".opencode/README.md", ".opencode/TASK_LEDGER.md",
    ".opencode/pipeline/generate_sha256_manifest.py",
    ".opencode/pipeline/validate_repo.py",
]

STATUS_TOKENS = (
    "PENDING_PRIMARY_SOURCE", "PUBLIC_CAPTURE_UNAUTHENTICATED",
    "PENDING_LEGAL_REVIEW", "USER_REPORTED_PENDING_VERIFICATION",
    "SCAFFOLD", "ACTIVE_SCAFFOLD", "DRAFT_FOR_COUNSEL_REVIEW",
)

WINPATH_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]")
STALE_BOILERPLATE_RE = re.compile(r"not yet created|Planned remote")
STALE_NUMBERING_RE = re.compile(
    r"03_Motions_and_Briefs|04_Weaponized_Pleadings|"
    r"04_International_Tribunals|05_Strategic_Doctrines_and_Red_Team|"
    r"06_Trial_and_Appellate_Prep|07_Enforcement_and_Restitution"
)
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
VERIFIED_RE = re.compile(r"\bVERIFIED\b")
NEGATION_RE = re.compile(
    r"(?i)\b(not|no|none|zero|never|without|cannot|absence)\b|\bNOT\b"
)
DATE_RE = re.compile(r"\b(19|20)\d{2}-\d{2}-\d{2}\b")


def walk_files(root: Path):
    for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if set(rel.split("/")) & SKIP_DIRS:
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        yield path, rel


def is_text(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check_structure():
    errs = []
    for d in REQUIRED_DIRS:
        if not (REPO_ROOT / d).is_dir():
            errs.append(f"missing directory: {d}")
    for f in REQUIRED_FILES:
        if not (REPO_ROOT / f).is_file():
            errs.append(f"missing file: {f}")
    for d in REQUIRED_DIRS:
        p = REPO_ROOT / d
        if p.is_dir() and not any(x.is_file() for x in p.rglob("*")):
            errs.append(f"empty directory (no files anywhere beneath): {d}")
    return errs


def check_hermeticity():
    errs = []
    for path, rel in walk_files(REPO_ROOT):
        if rel.startswith(BACKUP_DIR):
            continue
        if not is_text(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:  # pragma: no cover
            errs.append(f"unreadable: {rel} ({exc})")
            continue
        for i, line in enumerate(text.splitlines(), 1):
            m = WINPATH_RE.search(line)
            if m:
                snippet = line.strip()[:120]
                errs.append(f"absolute OS path at {rel}:{i}: {snippet}")
                break
        if rel == "README.md":
            for i, line in enumerate(text.splitlines(), 1):
                if STALE_BOILERPLATE_RE.search(line):
                    errs.append(f"stale remote boilerplate at README.md:{i}: {line.strip()[:120]}")
        if rel.endswith(".md") and rel not in NUMBERING_HISTORY_FILES:
            for i, line in enumerate(text.splitlines(), 1):
                if STALE_NUMBERING_RE.search(line):
                    errs.append(f"retired directory numbering at {rel}:{i}: {line.strip()[:120]}")
                    break
    return errs


def check_status_discipline():
    errs = []
    readme = REPO_ROOT / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8", errors="replace")
        heading = ""
        for i, line in enumerate(text.splitlines(), 1):
            if line.startswith("## "):
                heading = line.strip()
                continue
            if "Anchor" in heading and line.lstrip().startswith(("- ", "* ")):
                if not any(tok in line for tok in STATUS_TOKENS):
                    errs.append(
                        f"anchor line without status token at README.md:{i}: {line.strip()[:120]}"
                    )
            if VERIFIED_RE.search(line) and not NEGATION_RE.search(line):
                errs.append(
                    f"unearned VERIFIED claim at README.md:{i}: {line.strip()[:120]}"
                )
    status_re = re.compile(r"""(?i)\bstatus\b["']?\s*[:=]\s*["']?(VERIFIED|AUTHENTICATED)\b""")
    for path, rel in walk_files(REPO_ROOT):
        if rel.startswith(BACKUP_DIR):
            continue
        if path.suffix.lower() not in {".yaml", ".yml", ".json", ".csv", ".md"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if rel.endswith(".md"):
            # prose files: only the definitional negation form is allowed
            continue
        m = status_re.search(text)
        if m:
            errs.append(
                f"data file asserts status {m.group(1)} without sign-off gate: {rel}"
            )
    return errs


def check_manifest():
    errs = []
    manifest = REPO_ROOT / MANIFEST_REL
    if not manifest.is_file():
        return ["manifest missing"]
    raw = manifest.read_bytes().decode("utf-8")
    if "\r\n" in raw:
        errs.append("manifest has CRLF line endings (strict LF required)")
    if not raw.endswith("\n"):
        errs.append("manifest does not end with a newline")
    listed = {}
    order = []
    for n, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        m = re.match(r"^([0-9a-f]{64})  (.+)$", line)
        if not m:
            errs.append(f"manifest line {n} malformed: {line[:100]}")
            continue
        digest, rel = m.group(1), m.group(2)
        if rel in listed:
            errs.append(f"manifest duplicate path at line {n}: {rel}")
        listed[rel] = digest
        order.append(rel)
    if order != sorted(order):
        errs.append("manifest entries are not sorted by path")
    on_disk = {rel: p for p, rel in walk_files(REPO_ROOT) if rel != MANIFEST_REL}
    for rel, digest in listed.items():
        p = on_disk.get(rel)
        if p is None:
            errs.append(f"manifest lists missing file: {rel}")
            continue
        actual = sha256_file(p)
        if actual != digest:
            errs.append(f"hash mismatch: {rel}")
    for rel in sorted(set(on_disk) - set(listed)):
        errs.append(f"file not covered by manifest: {rel}")
    return errs


def check_links():
    errs = []
    for path in sorted(REPO_ROOT.rglob("*.md")):
        if set(path.parts) & SKIP_DIRS:
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        if rel.startswith(BACKUP_DIR):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for i, line in enumerate(text.splitlines(), 1):
            for target in LINK_RE.findall(line):
                t = target.strip()
                if t.startswith(("http://", "https://", "mailto:", "#", "data:")):
                    continue
                if any(c in t for c in "{}*`<>"):
                    continue
                t = t.split("#")[0].split("?")[0].strip()
                if not t:
                    continue
                if not (path.parent / t).exists():
                    errs.append(f"broken link at {rel}:{i}: {target}")
    return errs


def check_audit_log():
    log = REPO_ROOT / "Expansion_and_Audit_Log.md"
    if not log.is_file():
        return ["Expansion_and_Audit_Log.md missing"]
    text = log.read_text(encoding="utf-8", errors="replace")
    headings = [ln for ln in text.splitlines() if ln.startswith("## ")]
    if not headings:
        return ["audit log has no dated batch entries"]
    if not DATE_RE.search(headings[-1]):
        return [f"latest audit-log entry is not dated: {headings[-1][:100]}"]
    return []


CHECKS = [
    ("structure_parity", check_structure),
    ("hermeticity", check_hermeticity),
    ("status_discipline", check_status_discipline),
    ("manifest_integrity", check_manifest),
    ("internal_links", check_links),
    ("audit_log", check_audit_log),
]


def main() -> int:
    failed = 0
    for name, fn in CHECKS:
        errs = fn()
        if errs:
            failed += 1
            print(f"[FAIL] {name} ({len(errs)})")
            for e in errs[:25]:
                print(f"       - {e}")
            if len(errs) > 25:
                print(f"       ... {len(errs) - 25} more")
        else:
            print(f"[PASS] {name}")
    print("RESULT:", "PASS" if failed == 0 else f"FAIL ({failed} check groups)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
