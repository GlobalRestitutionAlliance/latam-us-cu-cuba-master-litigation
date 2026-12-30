# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 01
## Equasis IMO Vessel Ownership, Flag, ISM Manager & P&I Insurer Trees (`HTTP 401` Login Boundary)

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Not the primary registry PDF; stands as documented evidentiary reference + error receipt until a registered researcher exports the vessel files)*
- **Generated:** `2026-12-30T11:12:05.120326+00:00`
- **Logged Capture Error Receipt:** [`03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30f/EQUASIS_IMO_Ship_Registry.meta.json`](../Immutable_Ledger/wave_2026_12_30f/EQUASIS_IMO_Ship_Registry.meta.json)
  - **Target URL:** `https://www.equasis.org/`
  - **Observed Boundary:** `HTTP 401` — `AUTH_ACCOUNT_REQUIRED` (Equasis requires a free registered user account and session cookie; automated unauthenticated scraping is blocked and credential boundaries are strictly respected).
- **Linked Corpus Vectors:** `1924` (Maritime Interdiction & Oil Blockade), `1984` (*United States v. Motor Tanker Skipper*, No. `1:26-cv-00697-CJN`, D.D.C. Dec. 4, 2026), `2027` (Flags-of-Convenience & Dark-Fleet Shuttle Lineage), `2028` (P&I Club & Lloyd's Sanctions-Exclusion Underwriting), `2234` (Sub-Tier & Maritime Registry Queue), plus legacy crosswalk vectors `1891`–`1893`.

### 1. Corroborating Hashed Files Already Captured Locally
1. **OFAC SDN Cuba Vessel & Shipping Entities Extract:** [`wave_2026_12_30f/OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv`](../Immutable_Ledger/wave_2026_12_30f/OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv) (SHA-256: `7c66cbdc78dc1063baeca0b8eab8ee051481019502de14345131710b6bd2a249`) — contains official Treasury SDN rows, vessel names, and program tags for Cuba-designated shipping entities.
2. **E.O. 14380, E.O. 14389, E.O. 14404 & `31 C.F.R. Part 516` Marine Sector Captures:** `wave_2026_12_30/` Federal Register captures (`91 Fed. Reg. 5,085`, `91 Fed. Reg. 9,437`, `91 Fed. Reg. 25,061`, `91 Fed. Reg. 61,748`, `91 Fed. Reg. 79,497` designating Cuba's `marine` sector on Nov. 5 / Dec. 4, 2026).
3. **D.D.C. Admiralty Precedent (*Motor Tanker Skipper*):** Vector `1984` (CourtListener docket `/docket/72338658/united-states-v-motor-tanker-skipper/`, ECF No. 74 dismissal without prejudice Dec. 4, 2026 under `28 U.S.C. § 1355(b)(2)`).

### 2. Evidentiary Data & Corporate Links Referenced Pending Raw Equasis PDFs
- **Multi-tier maritime structure:** Tankers and dry-cargo vessels serving Havana, Matanzas, Cienfuegos, and Mariel operate through separated (a) single-ship brass-plate **Registered Owners** (Panama, Liberia, Marshall Islands, Cameroon, St. Kitts), (b) **Commercial / ISM Technical Managers**, and (c) **International Group P&I Club / war-risk underwriters** enforcing sanctions-cancellation clauses.
- **Exact records needed from Equasis:** Per-vessel *Ship Particulars*, *Management History*, *Flag History*, *Classification Society status*, and *P&I Insurer* tables for every IMO number appearing in `OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv` and D.D.C. forfeiture dockets (including *Motor Tanker Skipper*).

### 3. Researcher Retrieval Instructions (To Replace This Provisional Reference)
1. Log in to a free registered researcher account at `https://www.equasis.org/`.
2. Query each IMO number from `OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv` and *Motor Tanker Skipper*.
3. Print/save each vessel profile PDF as `EQUASIS_IMO_<IMO_NUMBER>_<VESSEL_NAME>.pdf` into `03_Evidentiary_Exhibits/Immutable_Ledger/wave_manual/`, generate its `.meta.json` SHA-256 sidecar, and re-run `audit_and_manifest_wave3.py`.
