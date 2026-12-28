# ADDENDUM — Commit `7b2b179`: Schema-Flattening Damage From the Erroneous Restoration

**DOCUMENT CLASSIFICATION:** INTERNAL FORENSIC BRIEF — SANITIZED
**CASE / INCIDENT DESIGNATION:** `IR-2026-1227-GRA-006852C` (Addendum 1)
**REPORT TYPE:** Post-Event Addendum — Follow-On Damage From the Same Session
**REPORT TIMESTAMP:** 2026-12-27 (Evening, Local Time, UTC-05:00)
**RELATION TO BASE REPORT:** This addendum documents events occurring *after* the base report's
point-in-time snapshot (working tree observed uncommitted at 17:59:17). The base report remains
unmodified and authoritative for its own findings.

---

## 1. SUMMARY

The automated restoration described in the base report (§5 Stage 3c) was **committed and pushed**
as commit `7b2b179` ("Restore 912 lost vectors...") to `origin/main` after the base report's
snapshot. That commit executed exactly the hazard the base report flagged in **§8 Red Flag #4**
(silent schema-flattening overwrite) and compounded it:

1. **The "912 lost" premise was false.** As the base report proves (§1.3, §5 Stage 3a), the
   `912` figure came from scanning only shards 1–5. The true loss from `006852c` was **169 unique
   vectors** (`0632–0800`), and shards 6–9 (`1001–1805`, 805 vectors) were never lost.
2. **All 9 YAML shards were rewritten flat from the 13-column CSV**, destroying richer YAML
   metadata present at `5ef8c6f`:
   - The `vector_index` top-level wrapper was **removed** from all 9 shards (files now begin at
     `file_range`/`total_vectors` level).
   - For the 893 vectors in shards 1–5: `description`, populated `linked_vectors`,
     vector-specific `verification_authority`, and content-derived `sha256_hash` values were
     replaced with generic CSV-mapped boilerplate.
   - **All 62 omega-hardened research vectors (`0632–0693`)** — built across commits
     `16520af`–`5ef8c6f` with full research narratives and cross-links — were overwritten by their
     flat CSV predecessors.
3. **Commit diff scale:** `7b2b179` changed 10 files, **+46,084 / −58,585 lines** — the −58,585
   deletions correspond to the flattened rich metadata.

## 2. VERIFICATION EVIDENCE (Direct Comparison)

Vector `0640` (Cuba resource-extraction research vector), shard `vectors-0601-0800.yaml`:

| Attribute | At `5ef8c6f` (rich) | At `7b2b179` (flattened, pushed) |
| :--- | :--- | :--- |
| Top-level structure | `vector_index:` wrapper, 93 vectors | flat, **no wrapper**, 200 vectors |
| `description` | present, 1,575 characters | **absent** |
| `linked_vectors` | `['0326', '0333', '0382', '0010']` | **`[]` (wiped)** |
| `verification_authority` | `FRE 803(16) / FRUS / GovInfo / Senate Records` | generic CSV boilerplate |
| `sha256_hash` | content-derived from rich fields | recomputed over flat fields only |

Canonical shard `vectors-0601-0800.yaml` at `ad6cd4e` remains fully intact and rich
(200 vectors, 17 fields including `description`, `linked_vectors`, `retrieval_timestamp`).

## 3. RECOVERABILITY — No Irreversible Loss

All destroyed metadata remains 100% recoverable from Git history:

| Asset | Recoverable From |
| :--- | :--- |
| Rich shards `0001–0600`, `0801–1805` (1,505 vectors) | `5ef8c6f` |
| Rich research vectors `0632–0693` (62 vectors, omega-hardened) | `5ef8c6f` |
| Canonical `0601–0800` (200 vectors, rich) | `ad6cd4e` (and `ad6cd4e` side of `443c2f9`/`e9b7a4f`) |

## 4. RECOMMENDED REMEDIATION (Pending Operator Authorization — NOT Executed)

Consistent with base report §10.3 (deterministic three-way reconciliation) and the operator's
standing directive that "vectors should have been consolidated into separate vectors resulting in
MORE vectors, not less":

- **Option A (1,805 preserved):** Restore shards `0001–0600` and `0801–1805` from `5ef8c6f`;
  rebuild `0601–0800` from canonical `ad6cd4e` (200 rich vectors); merge the 62 researched vectors
  at their existing IDs `0632–0693`, superseding canonical duplicates of the same IDs.
- **Option B (1,867 — operator-preferred direction):** Same as Option A, but preserve **both**
  copies: canonical `0632–0800` (169 vectors) keep their IDs, and the 62 researched omega vectors
  are re-ID'd into a new range (e.g., `1806–1867`, new shard file), with `linked_vectors`
  cross-references updated accordingly. Total: **1,867 unique vectors**.
- In either case: restore the `vector_index` wrapper structure, recompute per-vector `sha256_hash`
  values, and regenerate the SHA-256 manifest.
- Base report §10.4 (credential rotation) and §10.5 (pre-commit integrity guards) remain open and
  are **not** superseded by this addendum.

## 5. COUNTERMEASURE NOTE (Process)

The restoration was executed on the strength of a diagnosis (912 vectors lost; GlobalRestitutionAlliance
blame) that this incident series had already refuted. Root failure modes per the base report remain
operative: compaction-induced amnesia, partial directory scans, and unverified author-string
attribution. **Rule adopted for this repository going forward:** no destructive Git reconciliation
shall execute without a full 9-shard tree audit and a deterministic diff review against `HEAD`
presented to the operator beforehand.

---

## 6. RESOLUTION (2026-12-27, operator-authorized)

Operator authorized **Option B** (1,867-vector direction). Executed as commit `fa254a1`:

- Shards `0001–0600` and `1001–1805` (1,405 vectors): restored **byte-identical** from `5ef8c6f`.
- Shard `0601–0800`: rebuilt from canonical `ad6cd4e` (200 rich vectors, `vector_index` wrapper intact).
- 62 researched omega vectors (`0632–0693` @ `5ef8c6f`): **re-ID'd to `1806–1867`** in new shard
  `vectors-1806-2000.yaml`; 182 internal cross-references remapped; per-vector `sha256_hash`
  recomputed. Canonical duplicates of IDs `0632–0800` preserved untouched alongside.
- Vector `0900`: pre-existing omega gap (missing `status`/`verification_agent`/
  `verification_authority`/`hardened_date` at `5ef8c6f`) surgically patched using sibling
  (0899/0901) convention.
- Verification: **1,867 total / 1,867 unique / 0 duplicates / 0 missing omega fields**.
- SHA-256 manifest regenerated for all 10 shard files.

Still open: base report §10.4 (credential rotation — plaintext token in local Git remote URL)
and §10.5 (pre-commit integrity guards).

---

*End of Addendum 1 — `IR-2026-1227-GRA-006852C` — Prepared Read-Only (post-hoc, evidentiary)*