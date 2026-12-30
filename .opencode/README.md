# `.opencode/` — Repository-Local Hermetic Tooling (`latam-us-cu-cuba-master-litigation`)

**Scope:** this directory belongs to `latam-us-cu-cuba-master-litigation` and is self-contained. It contains no campaign
prose — only deterministic, repo-relative validation tooling used by maintainers and CI.

## Contents

| Path | Purpose |
| :--- | :--- |
| `.opencode/pipeline/generate_sha256_manifest.py` | Regenerate `VERIFICATION_KEYS/sha256_manifest.txt` (sorted, strict LF, sha256sum -c compatible). |
| `.opencode/pipeline/validate_repo.py` | Standalone validation suite: structure parity, hermeticity, status discipline, manifest integrity, internal links, audit log. |
| `.opencode/pipeline/smoke_test_tools.py` | Smoke test for `.antigravity/tools/*` (syntax, repo-relative roots, no absolute paths, registry referential integrity). |
| `.opencode/TASK_LEDGER.md` | Batch ledger for this repository. |

## Usage

Run from the repository root, or from anywhere (paths resolve from `__file__`):

```bash
python .opencode/pipeline/generate_sha256_manifest.py
python .opencode/pipeline/validate_repo.py
python .opencode/pipeline/smoke_test_tools.py
```

## Provenance

This repository is the Cuba exemplar and contains its own campaign-specific `.opencode/pipeline/` scripts
(e.g., wave builders, harvesters). Those scripts name absolute workspace paths and are not hermetic.
The hermetic validation tooling above (`generate_sha256_manifest.py`, `validate_repo.py`, `smoke_test_tools.py`)
is the **organization-standard pipeline contract** ported from the homogenization work order (2026-12-30),
rewritten to be repo-relative, campaign-agnostic, and standard-library only.

## Scope of the port (G03 interpretation)

The Cuba `.opencode/` tree contains campaign-specific scripts for the Cuba corpus. The homogenization
work order ports the *pipeline contract* — the two scripts above, plus the per-repo ledger — not the
27 campaign-specific scripts verbatim, which would create load-bearing cross-repo references prohibited
by the hermeticity contract.
