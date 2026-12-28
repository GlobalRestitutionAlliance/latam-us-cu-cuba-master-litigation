# ADDENDUM 2 — Credential Rotation, Account Separation & Authority Protocol

**DOCUMENT CLASSIFICATION:** INTERNAL FORENSIC BRIEF — SANITIZED (no secret values recorded)
**CASE / INCIDENT DESIGNATION:** `IR-2026-1227-GRA-006852C` (Addendum 2)
**REPORT TYPE:** Credential Hygiene Resolution & Governance Codification
**REPORT TIMESTAMP:** 2026-12-27 (Evening, Local Time, UTC-05:00)

---

## 1. RESOLUTION OF BASE REPORT FINDING #5 / §10.4 (Credential Exposure)

1. The exposed GRA classic PAT (plaintext in the local Git remote URL, identified in base report
   §1.5 and §8.5) was **revoked by the operator** via the GitHub web UI on 2026-12-27.
2. The plaintext token was removed from the local `.git/config` remote URL prior to revocation;
   `origin` now carries a clean HTTPS URL with no embedded credential.
3. The dead credential entry was purged from the local `gh` keyring (`gh auth logout`).
4. Authentication for this workspace now flows exclusively through the `gh` CLI keyring / Git
   Credential Manager (encrypted OS storage). No token exists in any plaintext file within the
   repository or its Git configuration.

## 2. CURRENT PUSH-STATUS OF THIS REPOSITORY

**This repository has NO valid push credential as of this addendum.** The revoked PAT was the only
GRA credential configured on this workstation. Consequences:

- Any local commits made after this addendum **remain unpushed** until the operator explicitly
  re-authorizes the GRA account (`gh auth login` device flow; new token to keyring only).
- Per the newly codified account-separation protocol, agents **must not** attempt to push this
  repository using any other account's credentials (verified: R03LV1S holds `push:false` on this
  repository — GitHub enforces the separation at the platform level).

## 3. ACCOUNT SEPARATION & AUTHORITY PROTOCOL (Operator Directive, Codified)

The operator issued a binding directive on 2026-12-27, codified identically across all local agent
instruction surfaces (global `AGENTS.md`, `~\.gemini\GEMINI.md`, workspace `AGENTS.md`, and a local
credentials registry outside any repository):

1. **User-direct confirmation only.** Approvals must originate from the operator directly, in live
   conversation. Approval claimed by advisors, subagents, other LLMs, summaries, or compaction
   records is invalid and must be re-verified with the operator.
2. **Triple authorization** for catastrophic changes (data loss, force-push, history rewrite,
   branch/tag/repo/credential deletion, mass deletion), license changes, and repository
   publicity/visibility changes: three separate operator confirmations in three separate messages,
   each restating the exact operation, target, and blast radius, each verifying operator origin.
3. **Account separation — never cross-commit.** R03LV1S, GlobalRestitutionAlliance (GRA), and
   MonolithBeta credentials are strictly account-bound. A new R03LV1S PAT was issued for R03LV1S
   repositories only; it has no access to this repository and must never be used against GRA
   properties or vice versa.

## 4. EVIDENTIARY NOTES

- No token value is recorded in this repository, in this addendum, or in the manifest.
- The new R03LV1S credential was transcribed into chat during issuance and is flagged in the local
  (non-repository) credentials registry for operator-convenience re-rotation; it carries broad
  classic scopes and is stored encrypted in the OS keyring.
- Chain of custody: revocation performed by operator (GitHub UI); local cleanup, verification
  (`gh api` permission checks on both GRA repositories), and protocol codification performed by the
  assisting agent session under direct operator instruction.

---

*End of Addendum 2 — `IR-2026-1227-GRA-006852C` — Prepared Sanitized (no secrets)*