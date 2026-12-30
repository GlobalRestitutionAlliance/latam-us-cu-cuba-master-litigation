# PENDING RESEARCH, MISSING PRIMARY FILES & ACCESS-ERROR HUB

**Updated:** `2026-12-30T11:12:05.120326+00:00`  
**Open `PENDING_PRIMARY_SOURCE` Vectors:** **`322`** (`P0=54`, `P1=268`)  
**Written Provisional Reference Exhibits:** **`6`** (`PROV_EXH_01` – `PROV_EXH_06`)  
**Logged Capture Failures Across Waves 3–6B:** `50` total (`21` resolved in Wave 3B/6B; **`29`** still open & covered by Provisional Exhibits)  
**Unsubmitted U.S. FOIA Drafts:** **`10`** (`DRAFT_NOT_SUBMITTED`)

> **How to use this folder:** Every blocked portal (`HTTP 401/403/404/SPA`), unpulled archival ledger, bulk dataset export, and unsubmitted FOIA request is tracked here in one place so volunteer researchers and counsel know **exactly what is still missing, why automated capture could not grab it, what corroborating files we already have, and how to pull the raw file.**

---

## 1. Folder Inventory

| File | Purpose |
| :--- | :--- |
| [`OPEN_PORTAL_ERRORS_AND_BLOCKED_CAPTURES.csv`](OPEN_PORTAL_ERRORS_AND_BLOCKED_CAPTURES.csv) | Every failed/gated HTTP capture across `wave_2026_12_30`..`wave_2026_12_30f`, showing which were resolved in Wave 6B vs. which remain open with exact `.meta.json` error receipts. |
| [`PENDING_VECTORS_RESEARCH_WORKLIST.csv`](PENDING_VECTORS_RESEARCH_WORKLIST.csv) | All **322** `PENDING_PRIMARY_SOURCE` vectors sorted `P0 -> P1`, tagged by `oppressor_nations`, `stratum_tags`, archive target, citation lead, and provisional exhibit. |
| [`UNSUBMITTED_FOIA_TRACKER_01_TO_10.csv`](UNSUBMITTED_FOIA_TRACKER_01_TO_10.csv) | Status & SHA-256 hashes of all 10 ready-to-send U.S. FOIA packages (`../Wave_2026_12_30_FOIA_Requests/`). |
| [`Provisional_Written_Reference_Exhibits/`](Provisional_Written_Reference_Exhibits/) | 6 written evidentiary reference dossiers (mirrored in `03_Evidentiary_Exhibits/Provisional_Written_Reference_Exhibits/`) documenting the error trail, existing local corroboration, and manual retrieval steps. |

---

## 2. Written Provisional Evidence Reference Dossiers (`PROV_EXH_01` – `PROV_EXH_06`)

| Exhibit | Gated Portal / Gap Covered | Boundary | Wired Vectors |
| :--- | :--- | :---: | :--- |
| [`PROV_EXH_01_EQUASIS_IMO_SHIP_REGISTRY_HTTP401_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_01_EQUASIS_IMO_SHIP_REGISTRY_HTTP401_REFERENCE.md) | Equasis IMO Vessel Ownership, Flag, ISM Manager & P&I Trees | `HTTP 401` (Login) | `1924`, `1984`, `2027`, `2028`, `2234` |
| [`PROV_EXH_02_SPAIN_PARES_AGI_SEVILLE_HTTP403_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_02_SPAIN_PARES_AGI_SEVILLE_HTTP403_REFERENCE.md) | Spain PARES & AGI Seville / AHN Madrid / AGS Simancas Colonial *Legajos* | `HTTP 403` (WAF) | `21` colonial vectors (`ES`/`PT`/`IT`/`DE`/`VA`) |
| [`PROV_EXH_03_FRANCE_ANOM_AND_PORT_ARCHIVES_HTTP404_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_03_FRANCE_ANOM_AND_PORT_ARCHIVES_HTTP404_REFERENCE.md) | France ANOM (Saint-Domingue / 1701 *Assiente*) & Nantes/Bordeaux/La Rochelle/Dieppe | `HTTP 404` | `11` French vectors (`FR`) |
| [`PROV_EXH_04_UN_ODS_S2026_1040_PV10314_AND_OHCHR_SPA_HTTP403_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_04_UN_ODS_S2026_1040_PV10314_AND_OHCHR_SPA_HTTP403_REFERENCE.md) | UN Docs `S/2026/1040`, `S/PV.10314` & OHCHR Special Procedures | `SPA` / `HTTP 403` | `1905`, `1910`, `1913`–`1919` |
| [`PROV_EXH_05_SLAVEVOYAGES_AND_EUROPEAN_COMPENSATION_BULK_CSVS_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_05_SLAVEVOYAGES_AND_EUROPEAN_COMPENSATION_BULK_CSVS_REFERENCE.md) | *SlaveVoyages* Cuba CSV, UCL LBS Estate Claims & Dutch 1863 Emancipation CSV | `JS Export` | `2009`, `2126`, `2156`, `2316`, `2317`, `2333`, `2351`, `2352` |
| [`PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md) | 1604 Treaty of London, 1651 Navigation Act, 1733 Molasses Act, 1848 Polk, 1898 McKinley | `HTTP 404/403/202` | `1954`, `1960`, `1969`, `1986`, `1988`, `1999`, `2006` |

---

## 3. Open `PENDING_PRIMARY_SOURCE` Count by Sister-Repo Power (`ISO-2`)

| Power (`ISO-2`) | Open Pending Vectors | Primary Archive Pull Targets |
| :---: | ---: | :--- |
| **`US`** | 224 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`ES`** | 184 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`GB`** | 145 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`FR`** | 54 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`NL`** | 33 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`PT`** | 18 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`IT`** | 17 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`VA`** | 9 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`RU`** | 8 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`CA`** | 8 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`DE`** | 6 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`BE`** | 4 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`MULTI`** | 2 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`DK`** | 2 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`SE`** | 2 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`BR`** | 1 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`CH`** | 1 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |
| **`AT`** | 1 | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |

---

## 4. Standard Researcher Promotion Workflow (Replacing a Pending / Provisional Item)

1. Pull the original PDF, scan, CSV, or certified copy using the instructions in `PROV_EXH_01`–`PROV_EXH_06` or `PENDING_VECTORS_RESEARCH_WORKLIST.csv`.
2. Save the raw file into `03_Evidentiary_Exhibits/Immutable_Ledger/wave_manual/` (never overwrite or delete prior captures).
3. Generate a `.meta.json` sidecar recording `requested_url`, `captured_at`, `bytes`, `sha256`, and `evidentiary_status: PUBLIC_CAPTURE_UNAUTHENTICATED`.
4. Update the linked vector's `status` and `corroborating_sources`, then run:
   ```powershell
   python .opencode/pipeline/build_pending_and_provisional_exhibits.py
   python .opencode/pipeline/regenerate_kb_wave3.py
   python 00_Master_Knowledge_Base/Modular_Sister_Repo_Toolkit/slice_sister_repo.py --all-europe
   python .opencode/pipeline/audit_and_manifest_wave3.py
   ```
