# Modular Sister-Repo Playbook (`<region>-<oppressing_nation>-<victim>-master-litigation`)

**Purpose:** Turn the `US_CU_CUBA` master continuum (`1400/1452–2026`, `2,354` vectors) into a reusable research, entity-association, and drafting toolkit for **every** Cuba oppressor-nation sister repo (`ES`, `GB`, `FR`, `NL`, `PT`, `VA`, `DE`, `IT`, `BE`, `DK`, `SE`, `US`) and future regional campaigns.

> **Operating scope:** Gather, label, link, scrub, ingest, document, and draft potential litigation frameworks for volunteer researchers and counsel. No legal determinations or adjudications are made by the toolkit.

## Quick Start (1 Command)

```powershell
# Export starter packs for all 11 European / Papal colonial powers
python 00_Master_Knowledge_Base/Modular_Sister_Repo_Toolkit/slice_sister_repo.py --all-europe

# Or export one target power to a custom staging directory
python 00_Master_Knowledge_Base/Modular_Sister_Repo_Toolkit/slice_sister_repo.py --offender ES --out X:\scratch\es_cu_pack
```

## What Each Exported Pack Contains

| File | Contents |
| :--- | :--- |
| `vectors_pack.yaml` | Filtered vectors matching `oppressor_nations` + `MULTI`, with cross-slice links and `stratum_tags`. |
| `timeline_slice.csv` | Chronologically ordered slice (`year`, `vector_id`, `oppressor_nations`, `stratum_tags`, `era`, `status`). |
| `actor_matrix_slice.csv` | Subset of `Master_Actor_Node_Matrix.yaml` linked to the slice vectors. |
| `REPLICATION_MANIFEST.json` | Vector count, actor count, year span, strata breakdown, archive list, SHA-256 of pack files. |
| `README.md` | Quick-reference index for volunteers opening the new sister repo. |

## Adapting to a Non-Cuba `<region>-<offender>-<victim>` Campaign

1. Scaffold canonical dirs using `W:\Legal\.opencode\build_candidate_repos.py` (`CUBA_BASELINE_STANDARD.md`).
2. Copy `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` and update `oppressor_nations` / `key_archives`.
3. Replace `NATION_PATTERNS` in `slice_sister_repo.py` with the target victim/offender keywords (or tag new vectors directly with `[OPPRESSOR_NATIONS: ...]` and `[STRATA: ...]`).
4. Copy `05_International_Tribunals/Modular_Multi_Power_Drafts/07_European_Colonial_Era_Framework_ES_PT_VA_FR_GB_NL_DE_DRAFT.md` as the starting multi-forum template for counsel review.
5. Copy `02_Discovery_and_Evidentiary/PENDING_RESEARCH_AND_OPEN_ITEMS/` and `03_Evidentiary_Exhibits/Provisional_Written_Reference_Exhibits/` (or re-run `.opencode/pipeline/build_pending_and_provisional_exhibits.py`) so volunteer researchers immediately see open `PENDING_PRIMARY_SOURCE` items, HTTP/login access-error receipts, and manual retrieval steps.
6. Note: Creating or publishing new GitHub repos still follows the workspace authorization rules in `W:\Legal\AGENTS.md`.
