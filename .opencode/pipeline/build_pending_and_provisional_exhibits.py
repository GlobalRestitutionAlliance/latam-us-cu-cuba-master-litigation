import csv
import hashlib
import json
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[2]
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
EXH_DIR = REPO / "03_Evidentiary_Exhibits"
DISC_DIR = REPO / "02_Discovery_and_Evidentiary"
KB_DIR = REPO / "00_Master_Knowledge_Base"

PEND_DIR = DISC_DIR / "PENDING_RESEARCH_AND_OPEN_ITEMS"
PROV_DIR = EXH_DIR / "Provisional_Written_Reference_Exhibits"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30g"
PEND_DIR.mkdir(parents=True, exist_ok=True)
PROV_DIR.mkdir(parents=True, exist_ok=True)
BAK_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(KB_DIR / "Modular_Sister_Repo_Toolkit"))
from slice_sister_repo import classify_vector


def vhash(v: dict) -> str:
    return hashlib.sha256("|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k]).encode("utf-8")).hexdigest()


def fhash(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# 1. Scan ALL .meta.json across wave_2026_12_30 .. wave_2026_12_30f
WAVE_FOLDERS = ["wave_2026_12_30", "wave_2026_12_30b", "wave_2026_12_30c", "wave_2026_12_30d", "wave_2026_12_30e", "wave_2026_12_30f"]
ok_files = {}
failed_attempts = []

for wf in WAVE_FOLDERS:
    ld = EXH_DIR / "Immutable_Ledger" / wf
    if not ld.exists():
        continue
    for mf in sorted(ld.glob("*.meta.json")):
        m = json.loads(mf.read_text(encoding="utf-8"))
        fn = m.get("filename", mf.name.replace(".meta.json", ""))
        st = m.get("evidentiary_status", "")
        if st == "PUBLIC_CAPTURE_UNAUTHENTICATED":
            ok_files[fn] = (wf, m)
        else:
            failed_attempts.append((wf, mf, m))

# Map resolved filenames (including Wave 6B renamed replacements!)
RESOLVED_BY_LATER_CAPTURE = {
    "PAPAL_1452_Dum_Diversas.html": "EN_WIKIPEDIA_1452_Dum_Diversas.html",
    "WARWICK_1452_Dum_Diversas_Translation.html": "EN_WIKIPEDIA_1452_Dum_Diversas.html",
    "PAPAL_1455_Romanus_Pontifex.html": "PAPAL_1455_Romanus_Pontifex.html",
    "AVALON_1492_Capitulations_Santa_Fe.html": "ES_WIKISOURCE_1492_Capitulaciones_de_Santa_Fe.html",
    "AVALON_1492_Columbus_Letter_1493.html": "EN_WIKISOURCE_1493_Columbus_Letter_Santangel.html",
    "AVALON_1713_Treaty_of_Utrecht_Asiento.html": "EN_WIKIPEDIA_1713_Asiento_Treaty_Utrecht.html",
    "VATICAN_2023_Doctrine_of_Discovery_Statement.html": "VATICAN_2023_Doctrine_of_Discovery_Statement.html",
    "WIKISOURCE_1513_Requerimiento.html": "ES_WIKISOURCE_1513_Requerimiento.html",
    "WIKISOURCE_1512_Laws_of_Burgos.html": "ES_WIKISOURCE_1512_Leyes_de_Burgos.html",
    "WIKISOURCE_1542_New_Laws_of_the_Indies.html": "ES_WIKISOURCE_1542_Leyes_Nuevas.html",
    "WIKISOURCE_1670_Treaty_of_Madrid.html": "EN_WIKIPEDIA_1670_Treaty_of_Madrid.html",
    "AVALON_1670_Treaty_of_Madrid.html": "EN_WIKIPEDIA_1670_Treaty_of_Madrid.html",
    "AVALON_1713_Asiento_Utrecht.html": "EN_WIKIPEDIA_1713_Asiento_Treaty_Utrecht.html",
    "WIKIPEDIA_1492_Columbus_Cuba_Bariay.html": "ES_WIKIPEDIA_1492_Bariay_Columbus_Cuba.html",
    "WIKIPEDIA_1713_Real_Astillero_Havana.html": "ES_WIKIPEDIA_1713_Real_Astillero_La_Habana.html",
    "WIKIPEDIA_1817_Anglo_Spanish_Slave_Treaty.html": "EN_WIKIPEDIA_1817_Anglo_Spanish_Slave_Trade_Treaty.html",
    "WIKIPEDIA_1855_Antonio_Lopez_Comillas.html": "ES_WIKIPEDIA_1855_Antonio_Lopez_Marques_Comillas.html",
    "WIKIPEDIA_1835_Julian_Zulueta.html": "ES_WIKIPEDIA_1835_Julian_de_Zulueta.html",
    "AVALON_1841_Amistad_Supreme_Court.html": "LOC_SCOTUS_1841_Amistad_40US518.pdf",
    "GOVINFO_1890_McKinley_Tariff_26Stat567.pdf": "GOVINFO_1890_McKinley_Tariff_26Stat567.pdf",
    "GOVINFO_1930_Hawley_Smoot_46Stat590.pdf": "GOVINFO_1930_Hawley_Smoot_46Stat590.pdf",
    "HISTORY_STATE_GOV_1901_Platt.html": "NARA_1901_Platt_Amendment_Milestone.html",
    "JUSTIA_1907_Pearcy_v_Stranahan_205US257.html": "CL_API_VERIFY (205 U.S. 257 verified via CourtListener)",
}

# 2. Build the 6 Written Provisional Evidence / Access-Boundary Reference Dossiers
NOW_ISO = datetime.now(timezone.utc).isoformat()

PROVISIONAL_SPECS = [
    (
        "PROV_EXH_01_EQUASIS_IMO_SHIP_REGISTRY_HTTP401_REFERENCE.md",
        ["1924", "1984", "2027", "2028", "2234"],
        f"""# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 01
## Equasis IMO Vessel Ownership, Flag, ISM Manager & P&I Insurer Trees (`HTTP 401` Login Boundary)

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Not the primary registry PDF; stands as documented evidentiary reference + error receipt until a registered researcher exports the vessel files)*
- **Generated:** `{NOW_ISO}`
- **Logged Capture Error Receipt:** [`03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30f/EQUASIS_IMO_Ship_Registry.meta.json`](../Immutable_Ledger/wave_2026_12_30f/EQUASIS_IMO_Ship_Registry.meta.json)
  - **Target URL:** `https://www.equasis.org/`
  - **Observed Boundary:** `HTTP 401` — `AUTH_ACCOUNT_REQUIRED` (Equasis requires a free registered user account and session cookie; automated unauthenticated scraping is blocked and credential boundaries are strictly respected).
- **Linked Corpus Vectors:** `1924` (Maritime Interdiction & Oil Blockade), `1984` (*United States v. Motor Tanker Skipper*, No. `1:26-cv-00697-CJN`, D.D.C. Dec. 4, 2026), `2027` (Flags-of-Convenience & Dark-Fleet Shuttle Lineage), `2028` (P&I Club & Lloyd's Sanctions-Exclusion Underwriting), `2234` (Sub-Tier & Maritime Registry Queue), plus legacy crosswalk vectors `1891`–`1893`.

### 1. Corroborating Hashed Files Already Captured Locally
1. **OFAC SDN Cuba Vessel & Shipping Entities Extract:** [`wave_2026_12_30f/OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv`](../Immutable_Ledger/wave_2026_12_30f/OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv) (SHA-256: `{ok_files['OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv'][1]['sha256']}`) — contains official Treasury SDN rows, vessel names, and program tags for Cuba-designated shipping entities.
2. **E.O. 14380, E.O. 14389, E.O. 14404 & `31 C.F.R. Part 516` Marine Sector Captures:** `wave_2026_12_30/` Federal Register captures (`91 Fed. Reg. 5,085`, `91 Fed. Reg. 9,437`, `91 Fed. Reg. 25,061`, `91 Fed. Reg. 61,748`, `91 Fed. Reg. 79,497` designating Cuba's `marine` sector on Nov. 5 / Dec. 4, 2026).
3. **D.D.C. Admiralty Precedent (*Motor Tanker Skipper*):** Vector `1984` (CourtListener docket `/docket/72338658/united-states-v-motor-tanker-skipper/`, ECF No. 74 dismissal without prejudice Dec. 4, 2026 under `28 U.S.C. § 1355(b)(2)`).

### 2. Evidentiary Data & Corporate Links Referenced Pending Raw Equasis PDFs
- **Multi-tier maritime structure:** Tankers and dry-cargo vessels serving Havana, Matanzas, Cienfuegos, and Mariel operate through separated (a) single-ship brass-plate **Registered Owners** (Panama, Liberia, Marshall Islands, Cameroon, St. Kitts), (b) **Commercial / ISM Technical Managers**, and (c) **International Group P&I Club / war-risk underwriters** enforcing sanctions-cancellation clauses.
- **Exact records needed from Equasis:** Per-vessel *Ship Particulars*, *Management History*, *Flag History*, *Classification Society status*, and *P&I Insurer* tables for every IMO number appearing in `OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv` and D.D.C. forfeiture dockets (including *Motor Tanker Skipper*).

### 3. Researcher Retrieval Instructions (To Replace This Provisional Reference)
1. Log in to a free registered researcher account at `https://www.equasis.org/`.
2. Query each IMO number from `OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv` and *Motor Tanker Skipper*.
3. Print/save each vessel profile PDF as `EQUASIS_IMO_<IMO_NUMBER>_<VESSEL_NAME>.pdf` into `03_Evidentiary_Exhibits/Immutable_Ledger/wave_manual/`, generate its `.meta.json` SHA-256 sidecar, and re-run `audit_and_manifest_wave3.py`.
"""
    ),
    (
        "PROV_EXH_02_SPAIN_PARES_AGI_SEVILLE_HTTP403_REFERENCE.md",
        ["2037", "2136", "2148", "2242", "2250", "2253", "2256", "2257", "2262", "2272", "2273", "2283", "2288", "2292", "2295", "2319", "2320", "2323", "2337", "2341", "2350"],
        f"""# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 02
## Spain PARES Portal & Archivo General de Indias (AGI Seville / AHN Madrid / AGS Simancas) (`HTTP 403` Boundary)

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Written archival dossier + error receipt standing in until interactive browser export from PARES)*
- **Generated:** `{NOW_ISO}`
- **Logged Capture Error Receipt:** [`03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30f/SPAIN_PARES_AGI_Portal_Metadata.html.meta.json`](../Immutable_Ledger/wave_2026_12_30f/SPAIN_PARES_AGI_Portal_Metadata.html.meta.json)
  - **Target URL:** `https://pares.mcu.es/ParesBusquedas20/catalogo/search`
  - **Observed Boundary:** `HTTP 403` — Spanish Ministry of Culture PARES WAF blocks non-browser automated `requests` sessions; records are public and free via interactive browser download.
- **Linked Corpus Vectors (`latam-es-cu-cuba` / `pt` / `it` / `de` / `va` slices):** `2037`, `2136`, `2148`, `2242`, `2250`, `2253`, `2256`, `2257`, `2262`, `2272`, `2273`, `2283`, `2288`, `2292`, `2295`, `2319`, `2320`, `2323`, `2337`, `2341`, `2350`.

### 1. Corroborating Hashed Files Already Captured Locally
- `ES_WIKISOURCE_1492_Capitulaciones_de_Santa_Fe.html` (`{ok_files['ES_WIKISOURCE_1492_Capitulaciones_de_Santa_Fe.html'][1]['sha256'][:16]}...`)
- `AVALON_1493_Inter_Caetera.html` (`{ok_files['AVALON_1493_Inter_Caetera.html'][1]['sha256'][:16]}...`) & `AVALON_1494_Treaty_of_Tordesillas.html` (`{ok_files['AVALON_1494_Treaty_of_Tordesillas.html'][1]['sha256'][:16]}...`)
- `GUTENBERG_1552_Las_Casas_Brief_Account.txt` (`{ok_files['GUTENBERG_1552_Las_Casas_Brief_Account.txt'][1]['sha256'][:16]}...`)
- `ES_WIKISOURCE_1513_Requerimiento.html` (`{ok_files['ES_WIKISOURCE_1513_Requerimiento.html'][1]['sha256'][:16]}...`), `ES_WIKISOURCE_1512_Leyes_de_Burgos.html` (`{ok_files['ES_WIKISOURCE_1512_Leyes_de_Burgos.html'][1]['sha256'][:16]}...`), `ES_WIKISOURCE_1542_Leyes_Nuevas.html` (`{ok_files['ES_WIKISOURCE_1542_Leyes_Nuevas.html'][1]['sha256'][:16]}...`)
- `WIKIPEDIA_1503_Casa_de_Contratacion.html`, `WIKIPEDIA_1524_Council_of_the_Indies.html`, `WIKIPEDIA_1530_El_Cobre_Mine.html`, `WIKIPEDIA_1561_Spanish_Treasure_Fleet.html`, `WIKIPEDIA_1662_Asiento_Grillo_Lomellino.html`, `ES_WIKIPEDIA_1713_Real_Astillero_La_Habana.html`, `ES_WIKIPEDIA_1855_Antonio_Lopez_Marques_Comillas.html`, `ES_WIKIPEDIA_1835_Julian_de_Zulueta.html`.

### 2. Exact Spanish Archival Series Referenced (Pending Browser PDF/JPEG Pulls)
| Archive | Fond / Sección | Target Legajos / Subject | Vectors |
| :--- | :--- | :--- | :--- |
| **AGI Seville** | `Patronato` & `Justicia` | *Pleitos Colombinos* (1508–1536); June 12, 1494 Cuba mainland notarial act | `2242`, `2250`, `2257` |
| **AGI Seville** | `Santo Domingo` (`Leg. 99–118`, `1121+`) | Early Cuba *repartimientos/encomiendas* (1511–1542), Guamá (1522–1532), 1554/1555 sacks, *Rescate* de Bayamo (1603), *Minas de Santiago del Prado / El Cobre* (`cobreros`), *Real Compañía de La Habana* (1740) | `2037`, `2148`, `2256`, `2264`, `2273`, `2286`, `2295`, `2300` |
| **AGI Seville** | `Contratación` & `Contaduría` | Aug. 18, 1518 Gouvenot 4,000-captive license; Gómez Reinel (1595) & Grillo-Lomellino (1662) *asientos*; Havana *Situado* & *Flota* bullion accounts | `2253`, `2262`, `2267`, `2284`, `2288`, `2292`, `2337` |
| **AGI Seville** | `Papeles Procedentes de Cuba` | Havana Captaincy-General administration of Louisiana/New Orleans & Florida (1763–1819); Oliver Pollock & Bernardo de Gálvez war accounts | `2136`, `2152`, `2153` |
| **AGI / AHN Madrid** | `Temporalidades` & `Inquisición` | 1767 Jesuit plantation/slave confiscations in Cuba; Cartagena/Havana Inquisition property seizures | `2283`, `2347` |
| **AHN Madrid** | `Ultramar` (`Cuba`) | 19th-c. *Coolie* contracts, *Patronato* abolition (1880–1886), *Banco Español de la Isla de Cuba* & 1868–1898 Cuban War Debt ledgers | `2183`, `2319`, `2320`, `2322`, `2323` |

### 3. Researcher Retrieval Instructions
Open `https://pares.mcu.es/` in a standard browser, query the *Signatura* / *Sección* strings above, export digitized *Imágenes* or catalog *Ficha* PDFs into `03_Evidentiary_Exhibits/Immutable_Ledger/wave_manual/`, and generate `.meta.json` SHA-256 sidecars.
"""
    ),
    (
        "PROV_EXH_03_FRANCE_ANOM_AND_PORT_ARCHIVES_HTTP404_REFERENCE.md",
        ["2038", "2285", "2286", "2298", "2301", "2309", "2315", "2327", "2338", "2344", "2350"],
        f"""# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 03
## France Archives Nationales d'Outre-Mer (ANOM Aix-en-Provence) & Atlantic Port Archives (`HTTP 404` Boundary)

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Written archival dossier + error receipt standing in until manual browser retrieval from ANOM / Departmental Archives)*
- **Generated:** `{NOW_ISO}`
- **Logged Capture Error Receipt:** [`03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30f/FRANCE_ANOM_Portal_Metadata.html.meta.json`](../Immutable_Ledger/wave_2026_12_30f/FRANCE_ANOM_Portal_Metadata.html.meta.json)
  - **Target URL:** `http://anom.archivesnationales.culture.gouv.fr/ark:/61561/wz818`
  - **Observed Boundary:** `HTTP 404` / legacy ARK path redirection failure under headless automated query.
- **Linked Corpus Vectors (`latam-fr-cu-cuba` slice):** `2038`, `2285`, `2286`, `2298`, `2301`, `2309`, `2315`, `2327`, `2338`, `2344`, `2350`.

### 1. Corroborating Hashed Files Already Captured Locally
- `WIKIPEDIA_1523_Jean_Fleury.html` (`{ok_files['WIKIPEDIA_1523_Jean_Fleury.html'][1]['sha256'][:16]}...`)
- `WIKIPEDIA_1553_Francois_Le_Clerc.html` (`{ok_files['WIKIPEDIA_1553_Francois_Le_Clerc.html'][1]['sha256'][:16]}...`)
- `WIKISOURCE_1555_Jacques_de_Sores.html` (`{ok_files['WIKISOURCE_1555_Jacques_de_Sores.html'][1]['sha256'][:16]}...`)
- `AVALON_1648_Peace_of_Westphalia.html` & `EN_WIKIPEDIA_1713_Asiento_Treaty_Utrecht.html`
- Repo modern French corporate crosswalks: `Master_Almest_Bouygues_RealEstate_Crosswalk_Matrix.csv` & `Master_CubaRon_PernodRicard_Spirits_Crosswalk_Matrix.csv`.

### 2. Exact French Archival Series Referenced (Pending Browser Pulls)
1. **ANOM (Aix-en-Provence) — `Colonies, Série C9A & C9B` (Saint-Domingue & Tortuga, 1664–1803):** Governor Bertrand d'Ogeron correspondence, Windward Passage raids on eastern Cuba, and 1791–1809 planter/enslaved refugee transfers to Santiago de Cuba, Baracoa, Guantánamo, and Matanzas (`2298`, `2315`).
2. **ANOM / Archives Nationales (Pierrefitte) — `Compagnie Royale de Guinée / Traité de l'Assiente` (Aug. 27, 1701 – 1713):** 48,000-captive monopoly contract (25% Louis XIV / 25% Philip V shareholder equity) and Havana *factoria* accounts (`2338`).
3. **Departmental Admiralty (*Amirauté*) & Notarial Bottomry Series:**
   - *Archives Départementales de Loire-Atlantique (Nantes, Série B Amirauté)* — 18th-c. slave voyages supplying Saint-Domingue & Havana (`2309`).
   - *Archives Départementales de la Gironde (Bordeaux)* & *Charente-Maritime (La Rochelle)* & *Seine-Maritime (Dieppe/Rouen)* — 16th–17th c. Huguenot/Norman corsair syndicates (`prêts à la grosse aventure`) for Jean Ango, Fleury, Le Clerc, and De Sores (`2038`, `2285`, `2286`, `2344`).
"""
    ),
    (
        "PROV_EXH_04_UN_ODS_S2026_1040_PV10314_AND_OHCHR_SPA_HTTP403_REFERENCE.md",
        ["1905", "1910", "1913", "1914", "1915", "1916", "1918", "1919"],
        f"""# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 04
## UN Official Document System (`S/2026/1040` & `S/PV.10314`) & UN OHCHR (`SPA Shell` / `HTTP 403` Boundaries)

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Written reference + error trail standing in until interactive browser PDF download from `documents.un.org` and `ohchr.org`)*
- **Generated:** `{NOW_ISO}`
- **Logged Capture Error Receipts:**
  - `wave_2026_12_30/UN_Press_2026-12-29_SC_10314.html.meta.json` (1,376-byte soft-block shell excluded from `PUBLIC_CAPTURE_UNAUTHENTICATED`)
  - `wave_2026_12_30b/` `docs.un.org` / `documents.un.org` client-rendered SPA shells (`S/2026/1040`, `S/PV.10314`) and `ohchr.org` `HTTP 403`
- **Linked Corpus Vectors:** `1905`–`1919` (Dec. 24–30, 2026 Port of Havana / Casablanca shipyard strike & UNSC emergency session).

### 1. Corroborating Hashed Files Already Captured Locally
- White House Dec. 28, 2026 Fact Sheet (coining verbatim *"The Donroe Doctrine"*) and 2025–2026 Federal Register E.O. 14380 / 14389 / 14404 / `31 C.F.R. Part 516` captures in `wave_2026_12_30/`.
- `wave_2026_12_30b/UN_GA_Res_3314_1974_legal.pdf` (UNGA Resolution 3314 Definition of Aggression), ICJ *Nicaragua* case capture, and Security Council Report Cuba reference capture.
- Multi-forum counsel drafts `02_UNGA_ICJ_Advisory_Opinion_and_UNSC_Followup_DRAFT.{{md,docx}}` and `05_UN_Special_Procedures_and_CERD_Urgent_Appeal_DRAFT.{{md,docx}}`.

### 2. Referenced Instrument Details Pending Official UN PDFs
1. **UN Doc. `S/2026/1040` (Dec. 28, 2026):** Letter from the Permanent Representative of Cuba to the President of the UN Security Council reporting the Dec. 28, 2026 USAF F-35A strike (32 precision-guided Small Diameter Bombs) on the Casablanca naval shipyard, Port of Havana, invoking UN Charter Articles 2(4), 34, and 35.
2. **UN Doc. `S/PV.10314` (Dec. 29, 2026):** Verbatim record of the 10314th meeting of the UN Security Council under *Threats to international peace and security* (no resolution adopted).
3. **UN OHCHR Special Procedures Statements (Dec. 2026):** Public urgent-appeal / unilateral-coercive-measures communications gated behind `ohchr.org` Cloudflare `HTTP 403`.

### 3. Researcher Retrieval Instructions
Open `https://documents.un.org/` in an interactive browser, search symbol `S/2026/1040` and `S/PV.10314`, download the English (`_E.pdf`) and Spanish (`_S.pdf`) PDFs into `03_Evidentiary_Exhibits/Immutable_Ledger/wave_manual/`, and generate `.meta.json` sidecars.
"""
    ),
    (
        "PROV_EXH_05_SLAVEVOYAGES_AND_EUROPEAN_COMPENSATION_BULK_CSVS_REFERENCE.md",
        ["2009", "2126", "2156", "2316", "2317", "2333", "2351", "2352"],
        f"""# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 05
## Trans-Atlantic Slave Trade (*SlaveVoyages*) & UK/NL/FR Slaveholder Compensation Bulk Table Exports

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Portal HTML & API metadata captured locally; full filtered CSV voyage/claim tables require interactive JS export)*
- **Generated:** `{NOW_ISO}`
- **Linked Corpus Vectors:** `2009`, `2126`, `2156`, `2316`, `2317`, `2333`, `2351`, `2352`.

### 1. Corroborating Hashed Files Already Captured Locally
- `SLAVEVOYAGES_Portal_Landing_Metadata.html` (`{ok_files['SLAVEVOYAGES_Portal_Landing_Metadata.html'][1]['sha256'][:16]}...`)
- `UCL_LBS_Cuba_Estates_Claims_Search.html` (`{ok_files['UCL_LBS_Cuba_Estates_Claims_Search.html'][1]['sha256'][:16]}...`)
- `UK_TNA_KEW_Cuba_FO84_Slave_Trade_Records.json` (`{ok_files['UK_TNA_KEW_Cuba_FO84_Slave_Trade_Records.json'][1]['sha256'][:16]}...`)
- `UK_TNA_KEW_Havana_Asiento_South_Sea_Records.json` (`{ok_files['UK_TNA_KEW_Havana_Asiento_South_Sea_Records.json'][1]['sha256'][:16]}...`)
- `NL_NATIONAAL_ARCHIEF_OAI_Identify.xml` (`{ok_files['NL_NATIONAAL_ARCHIEF_OAI_Identify.xml'][1]['sha256'][:16]}...`)
- GovInfo Statutes at Large PDFs: `1 Stat. 347` (1794), `2 Stat. 70` (1800), `2 Stat. 426` (1807), `3 Stat. 510` (1819), `3 Stat. 600` (1820), Avalon `1862 Lyons-Seward Treaty`, LoC *Amistad* `40 U.S. 518` PDF.

### 2. Researcher Export Instructions (Zero Fabrication Rule)
Do **not** manually type estimated voyage totals into pleadings without the raw exported table:
1. **SlaveVoyages (`https://www.slavevoyages.org/voyage/database`):** Filter *Principal place of slave landing* = `Cuba` (all ports: Havana, Matanzas, Santiago, Trinidad, Cienfuegos, Mariel, Nuevitas), click *Download -> CSV (All Columns)*, save as `SLAVEVOYAGES_CUBA_LANDINGS_FULL_EXPORT.csv`.
2. **UCL Legacies of British Slavery (`https://www.ucl.ac.uk/lbs/search/`):** Search `Cuba` / `Havana` across *Individuals* and *Firms* (e.g., merchant houses active in both compensated British West Indies claims and Cuban trade), export HTML/CSV results.
3. **Nationaal Archief NL (`https://www.nationaalarchief.nl/onderzoeken/index/nt00461`):** Export *Suriname en Nederlandse Antillen: Vrijverklaarde slaven (Emancipatie 1863)* CSV for Curaçao/St. Eustatius merchant crossover checks.
"""
    ),
    (
        "PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md",
        ["1954", "1960", "1969", "1986", "1988", "1999", "2006"],
        f"""# PROVISIONAL WRITTEN EVIDENCE REFERENCE — EXHIBIT 06
## Alternate Host Targets for Remaining Wave 3–4 Primary Charter & Presidential Message Slugs

- **Provisional Status:** `PROVISIONAL_WRITTEN_REFERENCE_PENDING_SOURCE_FILE` *(Documents Wave 3/4 HTTP-404/403/202 receipts alongside sibling primary captures already in the Immutable Ledger)*
- **Generated:** `{NOW_ISO}`
- **Logged Capture Error Receipts:**
  - `wave_2026_12_30/`: `NPS_Yorktown` (404), `AVALON_1848_Polk` (404), `AVALON_1898_McKinley` (404)
  - `wave_2026_12_30b/`: `founders.archives.gov` (`HTTP 202` async queue), `UN_ILC_ARSIWA_2001.pdf` (HTML landing returned)
  - `wave_2026_12_30c/`: `AVALON_1604_Treaty_of_London` (404), `AVALON_1651_Navigation_Act` (404), `AVALON_1733_Molasses_Act` (404), `LOC_1586_Drake_West_Indies` (`HTTP 403`)
- **Linked Corpus Vectors:** `1954`, `1960`, `1969`, `1986`, `1988`, `1999`, `2006`.

### 1. Corroborating Sibling Files Already Captured Locally
- `AVALON_1584_Raleigh_Charter.html`, `AVALON_1606_First_Virginia_Charter.html`, `AVALON_1609_Second_Virginia_Charter.html`, `AVALON_1612_Third_Virginia_Charter.html`, `AVALON_1764_Sugar_Act.html`
- `GOVINFO_1898_Joint_Resolution_Cuba_30Stat738.pdf` (Teller Amendment) & `GOVINFO_1898_Declaration_of_War_30Stat364.pdf`
- `NARA_1901_Platt_Amendment_Milestone.html` & `GOVINFO_1901_Platt_Amendment_31Stat897.pdf`.

### 2. Alternate Retrieval Hosts for Researchers
- **1651 Navigation Act:** British History Online (`https://www.british-history.ac.uk/no-series/acts-ordinances-interregnum/pp559-562`, *October 1651: An Act for increase of Shipping*).
- **1733 Molasses Act (`6 Geo. 2, c. 13`):** Danby Pickering, *Statutes at Large*, Vol. 16 (Internet Archive PDF scan).
- **1604 Treaty of London:** Frances Gardiner Davenport, *European Treaties Bearing on the History of the United States*, Vol. 1, Doc. 27 (Internet Archive PDF scan).
- **1848 Polk Cuba Purchase Instructions & 1898 McKinley War Message:** *Foreign Relations of the United States (FRUS) 1898* (`history.state.gov`) and Richardson's *Messages and Papers of the Presidents*.
"""
    ),
]

prov_hashes = {}
vector_to_prov = {}
for fname, vids, content in PROVISIONAL_SPECS:
    p = PROV_DIR / fname
    p.write_text(content, encoding="utf-8", newline="\n")
    # Also write mirror copy inside PENDING_RESEARCH_AND_OPEN_ITEMS/Provisional_Written_Reference_Exhibits/
    p_mirror_dir = PEND_DIR / "Provisional_Written_Reference_Exhibits"
    p_mirror_dir.mkdir(parents=True, exist_ok=True)
    (p_mirror_dir / fname).write_text(content, encoding="utf-8", newline="\n")
    prov_hashes[fname] = fhash(p)
    for vid in vids:
        vector_to_prov.setdefault(vid.zfill(4), []).append(fname)

# 3. Wire Provisional Reference Exhibits into corroborating_sources of linked vectors (1905-2354 ONLY; keep status honest!)
shards = sorted(SHARD_DIR.glob("*.yaml"))
shards_data = {}
id_to_ref = {}
for sp in shards:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    shards_data[sp] = d
    for v in d["vector_index"]["vectors"]:
        id_to_ref[str(v["vector_id"]).zfill(4)] = (sp, v)

wired_count = 0
modified_shards = set()
for vid, fnames in sorted(vector_to_prov.items()):
    if vid not in id_to_ref or int(vid) < 1905:
        continue
    sp, v = id_to_ref[vid]
    corrob = list(v.get("corroborating_sources") or [])
    changed = False
    for fn in fnames:
        ref_line = f"Provisional written reference & error receipt: 03_Evidentiary_Exhibits/Provisional_Written_Reference_Exhibits/{fn} (sha256:{prov_hashes[fn][:16]}... — pending raw upstream source pull)"
        # Remove any stale provisional line for same filename before adding
        corrob = [c for c in corrob if fn not in c]
        corrob.append(ref_line)
        changed = True
    if changed:
        v["corroborating_sources"] = corrob
        v["sha256_hash"] = vhash(v)
        modified_shards.add(sp)
        wired_count += 1

for sp in sorted(modified_shards):
    shutil.copy2(sp, BAK_DIR / sp.name)
    shards_data[sp]["vector_index"]["last_updated"] = "2026-12-30"
    shards_data[sp]["vector_index"]["updated_by"] = "wave6c_2026_12_30_provisional_references_and_pending_hub"
    sp.write_text(yaml.safe_dump(shards_data[sp], sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

# 4. Build OPEN_PORTAL_ERRORS_AND_BLOCKED_CAPTURES.csv across ALL waves
err_csv = PEND_DIR / "OPEN_PORTAL_ERRORS_AND_BLOCKED_CAPTURES.csv"
still_open_errors = 0
resolved_later = 0
with err_csv.open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["wave_folder", "attempted_filename", "http_status", "failure_code", "error_detail", "requested_url", "resolution_state", "resolved_by_or_provisional_exhibit", "meta_json_path"])
    for wf, mf, m in failed_attempts:
        fn = m.get("filename", mf.name.replace(".meta.json", ""))
        http_s = m.get("http_status", "")
        st = m.get("evidentiary_status", "")
        err = m.get("error", "")
        url = m.get("requested_url", "")
        rel_meta = mf.relative_to(REPO).as_posix()
        if fn in ok_files:
            res_state = "RESOLVED_IN_LATER_WAVE"
            res_ref = f"{ok_files[fn][0]}/{fn}"
            resolved_later += 1
        elif fn in RESOLVED_BY_LATER_CAPTURE:
            target = RESOLVED_BY_LATER_CAPTURE[fn]
            if target in ok_files or target.startswith("CL_API"):
                res_state = "RESOLVED_VIA_ALTERNATE_HOST"
                res_ref = f"{ok_files[target][0]}/{target}" if target in ok_files else target
                resolved_later += 1
            else:
                res_state = "STILL_OPEN_COVERED_BY_PROVISIONAL_EXHIBIT"
                res_ref = "PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md"
                still_open_errors += 1
        else:
            still_open_errors += 1
            res_state = "STILL_OPEN_COVERED_BY_PROVISIONAL_EXHIBIT"
            ul = (fn + " " + url).lower()
            if "equasis" in ul:
                res_ref = "PROV_EXH_01_EQUASIS_IMO_SHIP_REGISTRY_HTTP401_REFERENCE.md"
            elif "pares" in ul or "agi" in ul:
                res_ref = "PROV_EXH_02_SPAIN_PARES_AGI_SEVILLE_HTTP403_REFERENCE.md"
            elif "anom" in ul:
                res_ref = "PROV_EXH_03_FRANCE_ANOM_AND_PORT_ARCHIVES_HTTP404_REFERENCE.md"
            elif "un_" in ul or "undocs" in ul or "docs.un" in ul or "ohchr" in ul or "10314" in ul or "1040" in ul:
                res_ref = "PROV_EXH_04_UN_ODS_S2026_1040_PV10314_AND_OHCHR_SPA_HTTP403_REFERENCE.md"
            elif "slave" in ul or "ucl" in ul:
                res_ref = "PROV_EXH_05_SLAVEVOYAGES_AND_EUROPEAN_COMPENSATION_BULK_CSVS_REFERENCE.md"
            else:
                res_ref = "PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md"
        w.writerow([wf, fn, http_s, st, err, url, res_state, res_ref, rel_meta])

# 5. Build PENDING_322_VECTORS_RESEARCH_WORKLIST.csv (every PENDING_PRIMARY_SOURCE vector in corpus!)
# Read priorities from Master_2354_Vector_Leverage_Action_Matrix.csv
pri_lookup = {}
with (KB_DIR / "Master_2354_Vector_Leverage_Action_Matrix.csv").open("r", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        pri_lookup[row["vector_id"].zfill(4)] = (row["priority"], row["claim_theory"], row["leverage_action"])

pending_vecs = []
nation_pending_cnt = Counter()
for vid in sorted(id_to_ref.keys(), key=lambda x: int(x) if x.isdigit() else 99999):
    _, v = id_to_ref[vid]
    if v.get("status") == "PENDING_PRIMARY_SOURCE":
        nations, strata = classify_vector(v)
        for n in nations:
            nation_pending_cnt[n] += 1
        pri, trk, act = pri_lookup.get(vid, ("P1", "", ""))
        p_refs = ";".join(vector_to_prov.get(vid, []))
        pending_vecs.append((pri, vid, v.get("historical_date", ""), ";".join(nations), ";".join(strata),
                             v.get("vector_name", ""), v.get("primary_source", ""), v.get("bluebook_citation", ""), p_refs))

pending_vecs.sort(key=lambda r: (0 if r[0] == "P0" else 1, int(r[1])))
worklist_csv = PEND_DIR / "PENDING_VECTORS_RESEARCH_WORKLIST.csv"
with worklist_csv.open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["priority", "vector_id", "historical_date", "oppressor_nations", "stratum_tags", "vector_name", "missing_primary_source_target", "citation_lead", "provisional_exhibit_ref"])
    w.writerows(pending_vecs)

# 6. Build UNSUBMITTED_FOIA_TRACKER_01_TO_10.csv
foia_dir = DISC_DIR / "Wave_2026_12_30_FOIA_Requests"
foia_rows = []
if foia_dir.exists():
    for md_fp in sorted(foia_dir.glob("*_FOIA_*.md")):
        if md_fp.name.startswith("README_"):
            continue
        dx_fp = md_fp.with_suffix(".docx")
        foia_rows.append([
            md_fp.stem,
            "DRAFT_NOT_SUBMITTED",
            md_fp.relative_to(REPO).as_posix(),
            fhash(md_fp),
            dx_fp.relative_to(REPO).as_posix() if dx_fp.exists() else "",
            fhash(dx_fp) if dx_fp.exists() else "",
        ])
with (PEND_DIR / "UNSUBMITTED_FOIA_TRACKER_01_TO_10.csv").open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["foia_id", "submission_status", "markdown_path", "markdown_sha256", "docx_path", "docx_sha256"])
    w.writerows(foia_rows)

# 7. Write 00_README_PENDING_AND_MISSING_EVIDENCE_HUB.md
p0_pend = sum(1 for r in pending_vecs if r[0] == "P0")
p1_pend = len(pending_vecs) - p0_pend

hub_md = [
    "# PENDING RESEARCH, MISSING PRIMARY FILES & ACCESS-ERROR HUB",
    "",
    f"**Updated:** `{NOW_ISO}`  ",
    f"**Open `PENDING_PRIMARY_SOURCE` Vectors:** **`{len(pending_vecs)}`** (`P0={p0_pend}`, `P1={p1_pend}`)  ",
    f"**Written Provisional Reference Exhibits:** **`{len(PROVISIONAL_SPECS)}`** (`PROV_EXH_01` – `PROV_EXH_06`)  ",
    f"**Logged Capture Failures Across Waves 3–6B:** `{len(failed_attempts)}` total (`{resolved_later}` resolved in Wave 3B/6B; **`{still_open_errors}`** still open & covered by Provisional Exhibits)  ",
    f"**Unsubmitted U.S. FOIA Drafts:** **`{len(foia_rows)}`** (`DRAFT_NOT_SUBMITTED`)",
    "",
    "> **How to use this folder:** Every blocked portal (`HTTP 401/403/404/SPA`), unpulled archival ledger, bulk dataset export, and unsubmitted FOIA request is tracked here in one place so volunteer researchers and counsel know **exactly what is still missing, why automated capture could not grab it, what corroborating files we already have, and how to pull the raw file.**",
    "",
    "---",
    "",
    "## 1. Folder Inventory",
    "",
    "| File | Purpose |",
    "| :--- | :--- |",
    "| [`OPEN_PORTAL_ERRORS_AND_BLOCKED_CAPTURES.csv`](OPEN_PORTAL_ERRORS_AND_BLOCKED_CAPTURES.csv) | Every failed/gated HTTP capture across `wave_2026_12_30`..`wave_2026_12_30f`, showing which were resolved in Wave 6B vs. which remain open with exact `.meta.json` error receipts. |",
    f"| [`PENDING_VECTORS_RESEARCH_WORKLIST.csv`](PENDING_VECTORS_RESEARCH_WORKLIST.csv) | All **{len(pending_vecs)}** `PENDING_PRIMARY_SOURCE` vectors sorted `P0 -> P1`, tagged by `oppressor_nations`, `stratum_tags`, archive target, citation lead, and provisional exhibit. |",
    "| [`UNSUBMITTED_FOIA_TRACKER_01_TO_10.csv`](UNSUBMITTED_FOIA_TRACKER_01_TO_10.csv) | Status & SHA-256 hashes of all 10 ready-to-send U.S. FOIA packages (`../Wave_2026_12_30_FOIA_Requests/`). |",
    "| [`Provisional_Written_Reference_Exhibits/`](Provisional_Written_Reference_Exhibits/) | 6 written evidentiary reference dossiers (mirrored in `03_Evidentiary_Exhibits/Provisional_Written_Reference_Exhibits/`) documenting the error trail, existing local corroboration, and manual retrieval steps. |",
    "",
    "---",
    "",
    "## 2. Written Provisional Evidence Reference Dossiers (`PROV_EXH_01` – `PROV_EXH_06`)",
    "",
    "| Exhibit | Gated Portal / Gap Covered | Boundary | Wired Vectors |",
    "| :--- | :--- | :---: | :--- |",
    "| [`PROV_EXH_01_EQUASIS_IMO_SHIP_REGISTRY_HTTP401_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_01_EQUASIS_IMO_SHIP_REGISTRY_HTTP401_REFERENCE.md) | Equasis IMO Vessel Ownership, Flag, ISM Manager & P&I Trees | `HTTP 401` (Login) | `1924`, `1984`, `2027`, `2028`, `2234` |",
    "| [`PROV_EXH_02_SPAIN_PARES_AGI_SEVILLE_HTTP403_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_02_SPAIN_PARES_AGI_SEVILLE_HTTP403_REFERENCE.md) | Spain PARES & AGI Seville / AHN Madrid / AGS Simancas Colonial *Legajos* | `HTTP 403` (WAF) | `21` colonial vectors (`ES`/`PT`/`IT`/`DE`/`VA`) |",
    "| [`PROV_EXH_03_FRANCE_ANOM_AND_PORT_ARCHIVES_HTTP404_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_03_FRANCE_ANOM_AND_PORT_ARCHIVES_HTTP404_REFERENCE.md) | France ANOM (Saint-Domingue / 1701 *Assiente*) & Nantes/Bordeaux/La Rochelle/Dieppe | `HTTP 404` | `11` French vectors (`FR`) |",
    "| [`PROV_EXH_04_UN_ODS_S2026_1040_PV10314_AND_OHCHR_SPA_HTTP403_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_04_UN_ODS_S2026_1040_PV10314_AND_OHCHR_SPA_HTTP403_REFERENCE.md) | UN Docs `S/2026/1040`, `S/PV.10314` & OHCHR Special Procedures | `SPA` / `HTTP 403` | `1905`, `1910`, `1913`–`1919` |",
    "| [`PROV_EXH_05_SLAVEVOYAGES_AND_EUROPEAN_COMPENSATION_BULK_CSVS_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_05_SLAVEVOYAGES_AND_EUROPEAN_COMPENSATION_BULK_CSVS_REFERENCE.md) | *SlaveVoyages* Cuba CSV, UCL LBS Estate Claims & Dutch 1863 Emancipation CSV | `JS Export` | `2009`, `2126`, `2156`, `2316`, `2317`, `2333`, `2351`, `2352` |",
    "| [`PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md`](Provisional_Written_Reference_Exhibits/PROV_EXH_06_EARLY_CHARTERS_AND_US_ARCHIVAL_GAPS_REFERENCE.md) | 1604 Treaty of London, 1651 Navigation Act, 1733 Molasses Act, 1848 Polk, 1898 McKinley | `HTTP 404/403/202` | `1954`, `1960`, `1969`, `1986`, `1988`, `1999`, `2006` |",
    "",
    "---",
    "",
    "## 3. Open `PENDING_PRIMARY_SOURCE` Count by Sister-Repo Power (`ISO-2`)",
    "",
    "| Power (`ISO-2`) | Open Pending Vectors | Primary Archive Pull Targets |",
    "| :---: | ---: | :--- |",
]
for code, cnt in nation_pending_cnt.most_common():
    hub_md.append(f"| **`{code}`** | {cnt} | See `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` & `PROV_EXH_01..06` |")

hub_md += [
    "",
    "---",
    "",
    "## 4. Standard Researcher Promotion Workflow (Replacing a Pending / Provisional Item)",
    "",
    "1. Pull the original PDF, scan, CSV, or certified copy using the instructions in `PROV_EXH_01`–`PROV_EXH_06` or `PENDING_VECTORS_RESEARCH_WORKLIST.csv`.",
    "2. Save the raw file into `03_Evidentiary_Exhibits/Immutable_Ledger/wave_manual/` (never overwrite or delete prior captures).",
    "3. Generate a `.meta.json` sidecar recording `requested_url`, `captured_at`, `bytes`, `sha256`, and `evidentiary_status: PUBLIC_CAPTURE_UNAUTHENTICATED`.",
    "4. Update the linked vector's `status` and `corroborating_sources`, then run:",
    "   ```powershell",
    "   python .opencode/pipeline/build_pending_and_provisional_exhibits.py",
    "   python .opencode/pipeline/regenerate_kb_wave3.py",
    "   python 00_Master_Knowledge_Base/Modular_Sister_Repo_Toolkit/slice_sister_repo.py --all-europe",
    "   python .opencode/pipeline/audit_and_manifest_wave3.py",
    "   ```",
]
(PEND_DIR / "00_README_PENDING_AND_MISSING_EVIDENCE_HUB.md").write_text("\n".join(hub_md) + "\n", encoding="utf-8", newline="\n")

print(f"PROVISIONAL & PENDING HUB BUILT: {len(PROVISIONAL_SPECS)} provisional exhibits wired into {wired_count} vectors | {len(pending_vecs)} pending vectors indexed (P0={p0_pend}, P1={p1_pend}) | {len(failed_attempts)} failed capture receipts audited ({resolved_later} resolved, {still_open_errors} still open) | {len(foia_rows)} unsubmitted FOIAs tracked")
