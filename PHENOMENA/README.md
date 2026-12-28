# PHENOMENA — Forensic Event Registry (GRA-Facing Repository)

**Purpose:** This folder is the permanent, chain-of-custody record of *phenomena* — significant
integrity events, forensic incident reports, attribution findings, and post-incident assessments —
concerning the history of this repository (`GlobalRestitutionAlliance/latam-us-cu-cuba-master-litigation`).

Each phenomenon receives its own incident-designated subfolder. Documents inside are preserved
**as issued** (sanitized forensic briefs); any follow-up findings are appended as dated addenda,
never by editing the original report.

## Conventions

- **Folder naming:** `IR-<YYYY-MMDD>-GRA-<commit-or-short-id>/`
- **Contents:**
  - `event_report.md` — the original forensic brief (immutable once committed)
  - `addendum_*.md` — subsequent dated findings, corrections, or follow-on events
- **Classification discipline:** Host identifiers, account IDs, filesystem paths, session IDs, and
  credentials must remain sanitized/redacted. The GitHub organization name is retained by
  authorization only.

## Registry

| Incident ID | Date | Subject | Status | Documents |
| :--- | :--- | :--- | :--- | :--- |
| `IR-2026-1227-GRA-006852C` | 2026-12-27 | Vector-Index data reduction (commit `006852c`), false attribution of the destructive commit, compaction-induced misdiagnosis ("912 lost vectors"), and subsequent automated rewrite activity | **Remediated** (`fa254a1`, 1,867 unique vectors); credential exposure **resolved** (Addendum 2; GRA re-authorized + pushed); omega integrity audit **CLEAN** (Addendum 3); CI guards still open | `event_report.md`, `addendum_7b2b179.md`, `addendum2_credential_rotation.md`, `addendum3_omega_audit.md` |

## Provenance

- Source of `IR-2026-1227-GRA-006852C/event_report.md`: local forensic investigation brief
  (sanitized), generated from read-only reconstruction across the repository Git object database,
  secondary AI assistant conversation logs, and the primary local agent's persistent session
  database. Collected strictly read-only; zero repository modifications by the investigating analyst.
- Committed to this GRA-facing repository on 2026-12-27 for permanent retention.