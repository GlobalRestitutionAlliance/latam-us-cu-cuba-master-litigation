from pathlib import Path
from docx import Document

REPO = Path(r"W:\Legal\LATIN_AMERICA\US_CU_CUBA")
OUT_DIR = REPO / "04_International_Tribunals" / "Modular_Multi_Power_Drafts"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BODY = """# DRAFT 07 — MODULAR EUROPEAN & MULTI-POWER COLONIAL-ERA LITIGATION FRAMEWORK
**(Template for ALL `<region>-<oppressing_nation>-cuba-master-litigation` Sister Repos — ES, PT, VA, FR, GB, NL, DE, IT, BE, DK, SE, US)**

**Status:** `SCAFFOLD` / Research & Drafting Template for Volunteer Researchers and Reviewing Counsel  
**Continuum Anchors:** Pre-1492 Indigenous Cuba (`2235`) → `1452` *Dum Diversas* (`2236`) → `1492-10-27/28` Bariay Landfall (`2244`) → `2026-12-30` (`2354`)  
**Modular Slicer:** `00_Master_Knowledge_Base/Modular_Sister_Repo_Toolkit/slice_sister_repo.py`

---

## 1. Modular Purpose & Plug-In Instructions

This draft serves as a **single, reusable structural skeleton** covering European and multilateral colonial involvement in Cuba (`1400/1452–2026`). For each sister repo (`latam-<iso2>-cu-cuba-master-litigation`), researchers swap the bracketed header fields below and attach that nation's exported pack (`exported_packs/<ISO2>/vectors_pack.yaml`, `timeline_slice.csv`, `actor_matrix_slice.csv`):

- `[OPPRESSOR_STATE_OR_ENTITY]`: e.g., Kingdom of Spain (`ES`) / Holy See (`VA`) / Portugal (`PT`) / France (`FR`) / United Kingdom (`GB`) / Netherlands (`NL`) / Germany (`DE`) / Italy (`IT`) / Belgium (`BE`) / Denmark (`DK`) / Sweden (`SE`)
- `[SISTER_REPO_SLUG]`: `latam-[iso2]-cu-cuba-master-litigation`
- `[VECTOR_SLICE_COUNT]`: populated from `REPLICATION_MANIFEST.json`
- `[KEY_PRIMARY_ARCHIVES]`: populated from `MODULAR_COLONIAL_STRATA_SCHEMA.yaml`

---

## 2. Power-by-Power Evidence & Draft Vector Map

| ISO-2 | Power / Lineage | Foundational Vectors | Key Instruments & Commercial Structures | Primary Archives for Pull |
| :---: | :--- | :--- | :--- | :--- |
| **`ES`** | Spain (Castile-Aragon / Habsburg / Bourbon / Modern) | `2037`, `2235`, `2240`–`2244`, `2253`, `2255`–`2266`, `2272`–`2289`, `2295`–`2296`, `2307`–`2312`, `2319`–`2326`, `2341`–`2342` | *Capitulations of Santa Fe*, *Casa de Contratación*, *Encomienda*, *Leyes de Burgos*, *Requerimiento*, *New Laws*, *7 Villas*, *El Cobre*, *Flota*, *Banco Hispano Colonial*, 1898 Cuban War Debt, modern tourism JVs | AGI Seville, AGS Simancas, AHN Madrid, PARES, ANC Havana |
| **`VA`** | Holy See / Papal States | `2035`, `2236`, `2237`, `2248`, `2260`, `2261`, `2280`, `2282`, `2283`, `2324`, `2331`, `2347` | *Dum Diversas* (1452), *Romanus Pontifex* (1455), *Alexandrine Bulls / Inter Caetera* (1493), *Sublimis Deus* (1537), religious-order plantations, Inquisition seizures, 2023 repudiation statement | Vatican Apostolic Archive, Holy See Press Office |
| **`PT`** | Portugal | `2036`, `2236`–`2239`, `2262`, `2267`, `2268`, `2292`, `2321`, `2322`, `2336` | *Alcáçovas* (1479), *Tordesillas* (1494), Madeira/São Tomé sugar-slave model, Angola/Luanda *asientos*, Iberian Union (1580–1640), Macau *coolie* transit | Torre do Tombo (Lisbon), AHU (Lisbon) |
| **`IT`** | Genoa / Florence / Venice | `2238`, `2242`–`2247`, `2250`–`2251`, `2257`, `2271`, `2289`, `2337`, `2346` | Columbus/Berardi/Pinelli syndicate, *Asiento de dinero* Habsburg loans, Grillo & Lomellino 1662 *asiento*, Antonelli fortifications, marine insurance origins | Archivio di Stato di Genova & Firenze |
| **`FR`** | France (Atlantic Ports & Saint-Domingue) | `2038`, `2285`–`2287`, `2293`, `2298`, `2301`, `2309`, `2314`–`2315`, `2327`, `2333`, `2338`, `2344` | Jean Fleury (1523), Le Clerc (1553), De Sores (1555), *Cateau-Cambrésis*, Tortuga *boucaniers*, *Ryswick* (1697), 1701 Guinea Co. *Asiento* (25% Louis XIV equity), Nantes/Bordeaux slavers, *refugiados*, Bouygues/Pernod Ricard, Taubira Law (2001) | ANOM (Aix-en-Provence), Nantes/La Rochelle/Bordeaux Archives |
| **`GB`** | England / Great Britain / UK | `1970`, `1985`–`2003`, `2039`–`2054`, `2140`, `2251`, `2302`–`2306`, `2313`, `2316`–`2318`, `2328`, `2332`, `2352` | Cabot (1496), Hawkins/Drake/Watts, Virginia/Sister Charters, *Treaty of Madrid* (1670), Bank of England (1694), Darien (1698), *Utrecht* 1713 *Asiento*, 1762 Havana capture, Liverpool/Bristol slavers, 1817 £400K treaty, Barings/Rothschild/Schroder/Kleinwort, Lloyd's, UCL 1833 registry | TNA (Kew), UK Parliament Archives, UCL LBS DB |
| **`NL`** | Dutch Republic / Netherlands | `1994`, `2066`, `2069`, `2291`, `2294`, `2297`, `2299`, `2328`, `2333`, `2337` | 80 Years' War salt raiders, Amsterdam *Wisselbank* (1609), WIC & 1628 Matanzas silver capture, *Münster/Westphalia* (1648), Curaçao slave transit, Damen/Unilever, Dec. 2022 apology & fund | Nationaal Archief (The Hague), Stadsarchief Amsterdam |
| **`DE`** | German Banking / Brandenburg / Modern Germany | `2270`, `2273`, `2305`, `2318`, `2329`, `2339` | Fuggers & Welsers (Almadén/Havana silver liens), Gaspar Loman (El Cobre copper), Brandenburg African Co. (St. Thomas), Schröder banking lineage, Daimler (MCV Comercial) | Fugger-Archiv (Dillingen), GStA PK (Berlin), Bundesarchiv |
| **`BE`** | Habsburg Flanders / Antwerp / Modern Belgium | `2262`, `2270`, `2328`, `2335` | Gouvenot 1518 license, Antwerp Bourse sugar/silver clearinghouse, AB InBev (Bucanero) | Stadsarchief Antwerpen, State Archives of Belgium |
| **`DK` / `SE`** | Denmark & Sweden (Neutral Transit) | `2339`, `2340`, `2351` | St. Thomas (Charlotte Amalie) & St. Barthélemy (Gustavia) free-port slave/smuggling depots | Rigsarkivet (DK), Riksarkivet (SE) |

---

## 3. Modular Cause-of-Action / Research Theory Buckets (For Reviewing Counsel)

Each bucket maps directly to standardized `stratum_tags` inside `MODULAR_COLONIAL_STRATA_SCHEMA.yaml` so counsel in any sister-repo can evaluate forum, standing, temporal rules, immunities, and remedies independently:

1. **Bucket A — Indigenous Sovereignty, *Discovery Doctrine* & Cultural/Archival Return** (`DISCOVERY_DOCTRINE`, `CONQUEST_AND_DISPOSSESSION`): Pre-1492 Taíno/Ciboney/Guanahatabey baseline (`2235`), Papal bulls (`2236`, `2237`, `2248`), *Requerimiento* (`2261`), 2023 Vatican Statement (`2331`), archive return (`2324`, `2350`). Potential forums: UNPFII, EMRIP, UNGA/ICJ Advisory tracks, bilateral cultural-restitution diplomacy.
2. **Bucket B — Transatlantic Slave Trade, *Asientos*, Indenture & *Coolie* Trafficking** (`TRANSATLANTIC_SLAVE_TRADE`, `ENCOMIENDA_AND_FORCED_LABOR`, `ASIENTO_AND_MONOPOLY_CHARTER`): Portuguese/Genoese/French/British/Dutch/Nordic/U.S. carriers and licenses (`2262`, `2267`, `2292`, `2306`, `2316`, `2317`, `2321`, `2322`, `2337`–`2340`, `2351`). Potential forums: CARICOM 10-Point Plan comparative alignment (`2332`), UN Permanent Forum on People of African Descent, domestic public-inquiry commissions (cf. Taubira Law 2001 / NL 2022–2023, `2333`), Durban frameworks (`2334`).
3. **Bucket C — Unjust Enrichment, Corporate Successors & Sovereign / Odious Debt** (`BANKING_DEBT_AND_FINANCE`, `INSURANCE_AND_MARITIME_RISK`, `SUBSIDIARY_AND_SUBCONTRACTOR`, `BULLION_AND_MINING_EXTRACTION`, `PLANTATION_AND_CASH_CROP`): Fugger/Welser/Genoese loans (`2270`, `2271`), Bank of England/Barings/Rothschild/Schroder/Kleinwort (`2303`, `2318`), Banco Hispano Colonial / Catalan *indianos* (`2319`, `2320`), 1898 Cuban War Debt (`2323`), Paris Club (`2330`), modern EU/CA/US JVs & contractor trees (`2023`–`2034`, `2326`–`2329`, `2353`).
4. **Bucket D — Maritime Raids, Treaties of Partition, Occupation & Extraterritorial Coercion** (`CORSAIR_PRIVATEER_PIRACY`, `TREATY_CARVE_UP`, `MILITARY_BASE_AND_OCCUPATION`, `TARIFF_AND_EMBARGO_COERCION`, `INFORMATION_AND_PRETEXT`): Corsairs/privateers (`2038`, `2285`–`2287`, `2297`), partition treaties (`2036`, `2239`, `2299`, `2301`, `2302`, `2306`, `2313`), Monroe/Donroe continuum (`2343`, `1920`), modern embargo/blockade/strike records (`1905`–`1984`).

---

## 4. Next Research Pulls (Open Worklist Across All Sister Repos)

1. Export vessel-level Cuba disembarkation CSV from *SlaveVoyages* (`2351`).
2. Cross-match UCL *Legacies of British Slavery* + Dutch/French compensation registries against Cuban estates (`2352`).
3. Pull AGI Seville / PARES catalog references for `2242`, `2250`, `2256`, `2262`, `2273`, `2292`, `2295`, `2337`, `2341`.
4. Pull UK TNA / Bank of England / Rothschild / Barings / Schroder / Kleinwort Cuba loan & bill finding aids (`2303`, `2318`).
5. Trace M&A genealogy for `2353` entities using public SEC / Companies House / Registro Mercantil / EUR-Lex records.
6. Pull USAspending, Senate/House LDA, DOJ FARA, OFAC CSV, and Equasis IMO trees (`2234`).

---

*Research draft generated by `build_wave6_modular_draft.py` on 2026-12-30. Prepared strictly for volunteer research organization and reviewing counsel.*
"""

md_path = OUT_DIR / "07_European_Colonial_Era_Framework_ES_PT_VA_FR_GB_NL_DE_DRAFT.md"
md_path.write_text(BODY, encoding="utf-8", newline="\n")

# Build clean .docx mirror
doc = Document()
for line in BODY.splitlines():
    if line.startswith("# "):
        doc.add_heading(line[2:].strip(), level=1)
    elif line.startswith("## "):
        doc.add_heading(line[3:].strip(), level=2)
    elif line.startswith("|") or line.strip() == "---":
        doc.add_paragraph(line)
    elif line.strip():
        doc.add_paragraph(line.replace("**", "").replace("`", ""))
docx_path = OUT_DIR / "07_European_Colonial_Era_Framework_ES_PT_VA_FR_GB_NL_DE_DRAFT.docx"
doc.save(docx_path)
print(f"Wrote {md_path.name} ({md_path.stat().st_size:,} B) & {docx_path.name} ({docx_path.stat().st_size:,} B)")
