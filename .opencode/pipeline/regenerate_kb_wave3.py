import csv
import glob
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[2]
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
KB_DIR = REPO / "00_Master_Knowledge_Base"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30"

# 1. Load all vectors across all 10 shards
shards = sorted(SHARD_DIR.glob("*.yaml"))
vectors = []
for sp in shards:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    for v in d["vector_index"]["vectors"]:
        v_copy = dict(v)
        v_copy["_shard"] = sp.name
        v_copy["vector_id"] = str(v["vector_id"]).zfill(4)
        vectors.append(v_copy)

def parse_year(hd: str) -> int:
    s = str(hd or "")
    m = re.search(r"\b(14\d{2}|15\d{2}|16\d{2}|17\d{2}|18\d{2}|19\d{2}|20\d{2})\b", s)
    return int(m.group(1)) if m else 9999

def sort_key_chrono(v):
    hd = str(v.get("historical_date", ""))
    y = parse_year(hd)
    m = re.search(r"(14|15|16|17|18|19|20)\d{2}-(\d{2})(?:-(\d{2}))?", hd)
    mo = int(m.group(2)) if m else 0
    da = int(m.group(3)) if (m and m.group(3)) else 0
    return (y, mo, da, int(v["vector_id"]) if v["vector_id"].isdigit() else 99999)

vectors_chrono = sorted(vectors, key=sort_key_chrono)
years_valid = [parse_year(v["historical_date"]) for v in vectors if parse_year(v["historical_date"]) < 9999]
min_yr, max_yr = min(years_valid), max(years_valid)
print(f"Loaded {len(vectors)} vectors spanning {min_yr}–{max_yr} across {len(shards)} shards")

# 2. Emit Master_Chronological_Vector_Timeline.csv (all 1,980 vectors)
tl_csv = KB_DIR / "Master_Chronological_Vector_Timeline.csv"
with tl_csv.open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["year", "vector_id", "vector_name", "era", "category", "historical_date", "status", "linked_vectors", "shard"])
    for v in vectors_chrono:
        lvs = ";".join(str(x).zfill(4) for x in (v.get("linked_vectors") or []))
        w.writerow([
            parse_year(v.get("historical_date", "")),
            v["vector_id"],
            v.get("vector_name", ""),
            v.get("era", ""),
            v.get("category", ""),
            v.get("historical_date", ""),
            v.get("status", ""),
            lvs,
            v["_shard"],
        ])

# 3. Emit Master_Chronological_Vector_Timeline.md (Retroactive Spine 2026-12-30 -> 1400/1452 + Full Chronological Table)
wave3_spine_ids = [str(i) for i in range(1905, 2355)]
vec_by_id = {v["vector_id"]: v for v in vectors}
status_counts = Counter(v.get("status", "UNKNOWN") for v in vectors)

tl_md_lines = [
    f"# MASTER CHRONOLOGICAL VECTOR TIMELINE — US/EU–CUBA LITIGATION NEXUS ({min_yr}–{max_yr})",
    "",
    f"**Generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}  ",
    f"**Corpus:** {len(vectors)} vectors across {len(shards)} shards · Span: **{min_yr}–{max_yr} ({max_yr - min_yr} years)**  ",
    "**Status Distribution:** " + " · ".join(f"`{k}`: {c}" for k, c in sorted(status_counts.items())),
    "",
    "> **Collection & Status Note:** Vectors `1905`–`2354` (Waves 3–6) record `PUBLIC_CAPTURE_UNAUTHENTICATED` when backed by a SHA-256-hashed local public file and `PENDING_PRIMARY_SOURCE` for open archival leads. Legacy vectors `0001`–`1904` retain `VERIFIED_EVIDENTIARY_HOOK` unchanged. This corpus organizes research leads and drafts for volunteer researchers and reviewing counsel.",
    "",
    "---",
    "",
    "## Retroactive & Deep-Historical Spine — Waves 3–6 (`1905`–`2354`, Dec 30, 2026 → Pre-1492 / 1452)",
    "",
    "| Vector | Date | Name | Era | Status | Links |",
    "| :--- | :--- | :--- | :--- | :--- | ---: |",
]
for vid in wave3_spine_ids:
    v = vec_by_id[vid]
    name = v["vector_name"].replace("|", "\\|")
    tl_md_lines.append(f"| `{vid}` | `{v['historical_date']}` | {name} | {v['era']} | `{v['status']}` | {len(v.get('linked_vectors') or [])} |")

tl_md_lines += [
    "",
    "---",
    "",
    f"## Full Chronological Timeline ({min_yr}–{max_yr}, {len(vectors_chrono)} Vectors)",
    "",
    "| Year | Vector | Date | Name | Era | Category | Status |",
    "| :---: | :--- | :--- | :--- | :--- | :--- | :--- |",
]
for v in vectors_chrono:
    name = v["vector_name"].replace("|", "\\|")
    tl_md_lines.append(f"| {parse_year(v.get('historical_date',''))} | `{v['vector_id']}` | `{v.get('historical_date','')}` | {name} | {v.get('era','')} | {v.get('category','')} | `{v.get('status','')}` |")

(KB_DIR / "Master_Chronological_Vector_Timeline.md").write_text("\n".join(tl_md_lines) + "\n", encoding="utf-8", newline="\n")

# 4. Refresh Master_Actor_Node_Matrix — PRESERVE all existing 1,178 rows (incl. ICA!) + add curated Wave 3 Tier-1 nodes
existing_yaml_path = BAK_DIR / "00_Master_Knowledge_Base__Master_Actor_Node_Matrix.yaml"
if not existing_yaml_path.exists():
    existing_yaml_path = KB_DIR / "Master_Actor_Node_Matrix.yaml"
old_matrix = yaml.safe_load(existing_yaml_path.read_text(encoding="utf-8"))
old_entities = old_matrix["actor_node_matrix"]["entities"]

# Pre-build lowercase prose index for exact mention verification
prose_by_id = {v["vector_id"]: (v.get("vector_name", "") + " " + v.get("description", "")) for v in vectors}

def find_mentions(needle: str, aliases=None):
    terms = [needle] + (aliases or [])
    pat = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(t) for t in terms) + r")(?!\w)", re.I)
    vids = []
    total = 0
    for v in vectors_chrono:
        cnt = len(pat.findall(prose_by_id[v["vector_id"]]))
        if cnt > 0:
            vids.append(v["vector_id"])
            total += cnt
    return vids, total

# Curated canonical Wave 3 entities (name, category, aliases)
WAVE3_SEEDS = [
    ("Donald J. Trump", "PERSON_POLITICAL_GOVERNMENT", ["Donald Trump", "President Trump"]),
    ("Pete Hegseth", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Marco Rubio", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Mike Waltz", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Francis L. Donovan", "PERSON_INTELLIGENCE_MILITARY", ["Gen. Francis L. Donovan"]),
    ("Miguel Díaz-Canel", "PERSON_POLITICAL_GOVERNMENT", ["Díaz-Canel", "Diaz-Canel"]),
    ("Bruno Rodríguez Parrilla", "PERSON_POLITICAL_GOVERNMENT", ["Bruno Rodríguez"]),
    ("Ernesto Soberón Guzmán", "PERSON_POLITICAL_GOVERNMENT", []),
    ("António Guterres", "PERSON_POLITICAL_GOVERNMENT", ["Guterres"]),
    ("Vassily Nebenzia", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Hakeem Jeffries", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Chuck Schumer", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Gregory Meeks", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Nicolás Maduro", "PERSON_POLITICAL_GOVERNMENT", ["Maduro"]),
    ("Cilia Flores", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Joe Biden", "PERSON_POLITICAL_GOVERNMENT", ["President Biden"]),
    ("Antony Blinken", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Mike Pompeo", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Lester D. Mallory", "PERSON_POLITICAL_GOVERNMENT", ["Mallory Memo", "Mallory Memorandum"]),
    ("Roy R. Rubottom Jr.", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Edward Lansdale", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Lyman Lemnitzer", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Elihu Root", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Orville H. Platt", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Joseph B. Foraker", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Henry M. Teller", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Calixto García", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Valeriano Weyler", "PERSON_INTELLIGENCE_MILITARY", []),
    ("José Martí", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Antonio Maceo", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Máximo Gómez", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Evaristo Estenoz", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Pedro Ivonnet", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Jesús Monteagudo", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Charles E. Magoon", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Sumner Welles", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Ramón Grau San Martín", "PERSON_POLITICAL_GOVERNMENT", ["Grau San Martín"]),
    ("Edwin F. Atkins", "PERSON_BUSINESS_FINANCE", ["Central Soledad"]),
    ("Manuel Rionda", "PERSON_BUSINESS_FINANCE", ["Czarnikow-Rionda"]),
    ("Alfred Jaretzki", "PERSON_BUSINESS_FINANCE", []),
    ("William Van Horne", "PERSON_BUSINESS_FINANCE", ["Sir William Van Horne"]),
    ("John A. Quitman", "PERSON_POLITICAL_GOVERNMENT", []),
    ("John Slidell", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Pierre Soulé", "PERSON_POLITICAL_GOVERNMENT", []),
    ("John Y. Mason", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Romulus M. Saunders", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Hugh Nelson", "PERSON_POLITICAL_GOVERNMENT", []),
    ("John Quincy Adams", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Henry Clay", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Simón Bolívar", "PERSON_POLITICAL_GOVERNMENT", []),
    ("George Mathews", "PERSON_INTELLIGENCE_MILITARY", []),
    ("James Madison", "PERSON_POLITICAL_GOVERNMENT", []),
    ("James Wilkinson", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Juan de Miralles", "PERSON_BUSINESS_FINANCE", []),
    ("Francisco de Saavedra y Sangronis", "PERSON_POLITICAL_GOVERNMENT", ["Francisco de Saavedra"]),
    ("Phineas Lyman", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Israel Putnam", "PERSON_INTELLIGENCE_MILITARY", []),
    ("U.S. Southern Command (SOUTHCOM)", "AGENCY_US_INTELLIGENCE", ["SOUTHCOM"]),
    ("USS Hershel 'Woody' Williams (ESB-4)", "GOVERNMENT_US", ["USS Hershel", "ESB-4"]),
    ("MS Volendam", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Volendam"]),
    ("Lockheed Martin Corp.", "CORPORATION_INDUSTRIAL", ["Lockheed Martin"]),
    ("Boeing Co.", "CORPORATION_INDUSTRIAL", ["Boeing"]),
    ("Casablanca Naval Shipyard", "LOCATION_NODE", ["Casablanca"]),
    ("Port of Havana", "LOCATION_NODE", ["Havana Harbor"]),
    ("Guantánamo Bay Naval Station", "LOCATION_NODE", ["Guantánamo Bay", "GTMO"]),
    ("Isle of Pines (Isla de la Juventud)", "LOCATION_NODE", ["Isle of Pines", "Isla de la Juventud"]),
    ("Amelia Island", "LOCATION_NODE", []),
    ("CUPET (Unión Cuba-Petróleo)", "STATE_ENTERPRISE_CUBA", ["CUPET"]),
    ("PDVSA", "CORPORATION_INDUSTRIAL", []),
    ("MINREX (Cuban Ministry of Foreign Affairs)", "GOVERNMENT_CUBA", ["MINREX"]),
    ("UN Security Council", "MULTILATERAL_ORGANIZATION", ["Security Council"]),
    ("UN General Assembly", "MULTILATERAL_ORGANIZATION", ["UNGA"]),
    ("UN OHCHR", "MULTILATERAL_ORGANIZATION", ["OHCHR"]),
    ("Organization of American States (OAS)", "MULTILATERAL_ORGANIZATION", ["OAS"]),
    ("International Court of Justice (ICJ)", "MULTILATERAL_ORGANIZATION", ["ICJ"]),
    ("International Criminal Court (ICC)", "MULTILATERAL_ORGANIZATION", ["ICC"]),
    ("Partido Independiente de Color (PIC)", "OTHER_UNCLASSIFIED", ["Partido Independiente de Color"]),
    ("Sullivan & Cromwell", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("Cuba Cane Sugar Corporation", "CORPORATION_INDUSTRIAL", ["Cuba Cane Sugar", "Cuba Cane"]),
    ("The Cuba Company", "CORPORATION_INDUSTRIAL", ["Cuba Railroad"]),
    ("Citigroup (National City Bank lineage)", "BANK_FINANCIAL_INSTITUTION", ["Citigroup", "National City Bank"]),
    ("JPMorgan Chase (Chase National lineage)", "BANK_FINANCIAL_INSTITUTION", ["JPMorgan Chase", "Chase National Bank", "J.P. Morgan"]),
    ("United Fruit Company (Chiquita lineage)", "CORPORATION_INDUSTRIAL", ["United Fruit"]),
    ("American Sugar Refining Company", "CORPORATION_INDUSTRIAL", ["American Sugar Refining"]),
    ("Freeport Sulphur / Moa Bay Mining", "CORPORATION_INDUSTRIAL", ["Freeport Sulphur", "Moa Bay Mining"]),
    ("ExxonMobil (Standard Oil / Esso lineage)", "CORPORATION_INDUSTRIAL", ["ExxonMobil", "Standard Oil", "Esso"]),
    ("Chevron (Texaco lineage)", "CORPORATION_INDUSTRIAL", ["Chevron", "Texaco"]),
    ("Royal Dutch Shell", "CORPORATION_INDUSTRIAL", ["Shell"]),
    ("Executive Order 14380", "LEGAL_POLICY_INSTRUMENT", ["E.O. 14380", "14380"]),
    ("Executive Order 14389", "LEGAL_POLICY_INSTRUMENT", ["E.O. 14389", "14389"]),
    ("Executive Order 14404", "LEGAL_POLICY_INSTRUMENT", ["E.O. 14404", "14404"]),
    ("Executive Order 14148", "LEGAL_POLICY_INSTRUMENT", ["E.O. 14148", "14148"]),
    ("31 C.F.R. Part 516", "LEGAL_POLICY_INSTRUMENT", ["516.106", "Part 516"]),
    ("Donroe Doctrine", "LEGAL_POLICY_INSTRUMENT", ["Donroe"]),
    ("Monroe Doctrine", "LEGAL_POLICY_INSTRUMENT", []),
    ("UN Doc. S/2026/1040", "LEGAL_POLICY_INSTRUMENT", ["S/2026/1040"]),
    ("Operation Absolute Resolve", "LEGAL_POLICY_INSTRUMENT", ["Absolute Resolve"]),
    ("War Powers Resolution of 1973", "LEGAL_POLICY_INSTRUMENT", ["War Powers Resolution", "War Powers"]),
    ("IEEPA", "LEGAL_POLICY_INSTRUMENT", []),
    ("Trading With the Enemy Act (TWEA)", "LEGAL_POLICY_INSTRUMENT", ["TWEA"]),
    ("Proclamation 6867", "LEGAL_POLICY_INSTRUMENT", []),
    ("Proclamation 3447", "LEGAL_POLICY_INSTRUMENT", []),
    ("NSPM-5", "LEGAL_POLICY_INSTRUMENT", []),
    ("Helms-Burton Act (LIBERTAD Act)", "LEGAL_POLICY_INSTRUMENT", ["Helms-Burton", "Pub. L. 104-114"]),
    ("Cuban Democracy Act (Torricelli Act)", "LEGAL_POLICY_INSTRUMENT", ["Torricelli Act", "Cuban Democracy Act"]),
    ("TSRA (Pub. L. 106-387)", "LEGAL_POLICY_INSTRUMENT", ["TSRA"]),
    ("Cuban Adjustment Act", "LEGAL_POLICY_INSTRUMENT", []),
    ("Treaty of Relations (1934)", "LEGAL_POLICY_INSTRUMENT", ["1934 Treaty of Relations", "1934 Treaty"]),
    ("Jones-Costigan Sugar Act", "LEGAL_POLICY_INSTRUMENT", ["Jones-Costigan"]),
    ("Hay-Quesada Treaty", "LEGAL_POLICY_INSTRUMENT", ["Hay-Quesada"]),
    ("Guantánamo Bay Lease Agreement (1903)", "LEGAL_POLICY_INSTRUMENT", ["Guantánamo Bay Lease"]),
    ("Foraker Amendment (1899)", "LEGAL_POLICY_INSTRUMENT", ["Foraker Amendment"]),
    ("Platt Amendment (1901)", "LEGAL_POLICY_INSTRUMENT", ["Platt Amendment"]),
    ("Teller Amendment (1898)", "LEGAL_POLICY_INSTRUMENT", ["Teller Amendment"]),
    ("Treaty of Paris (1898)", "LEGAL_POLICY_INSTRUMENT", ["Treaty of Paris"]),
    ("Ostend Manifesto (1854)", "LEGAL_POLICY_INSTRUMENT", ["Ostend Manifesto"]),
    ("Adams-Onís Treaty (1819)", "LEGAL_POLICY_INSTRUMENT", ["Adams-Onís"]),
    ("East Florida Patriot War", "LEGAL_POLICY_INSTRUMENT", ["Patriot War"]),
    ("Morúa Amendment (1910)", "LEGAL_POLICY_INSTRUMENT", ["Morúa Amendment"]),
    ("Operation Mongoose", "LEGAL_POLICY_INSTRUMENT", []),
    ("Operation Northwoods", "LEGAL_POLICY_INSTRUMENT", []),
    ("Siege of Havana (1762)", "LOCATION_NODE", ["Siege of Havana"]),
    ("UNGA Resolution 3314", "LEGAL_POLICY_INSTRUMENT", ["Res. 3314", "3314"]),
    ("ARSIWA Article 14", "LEGAL_POLICY_INSTRUMENT", ["ARSIWA Art. 14", "ARSIWA Arts. 14"]),
    ("Rome Statute Article 8bis", "LEGAL_POLICY_INSTRUMENT", ["Rome Statute"]),
    ("International Claims Settlement Act (ICA)", "LEGAL_POLICY_INSTRUMENT", ["International Claims Settlement Act", "ICA"]),
    ("Learning Resources, Inc. v. Trump (607 U.S. 229)", "LEGAL_POLICY_INSTRUMENT", ["Learning Resources"]),
    ("Havana Docks Corp. v. Royal Caribbean (608 U.S. 235)", "LEGAL_POLICY_INSTRUMENT", ["Havana Docks"]),
    ("Exxon Mobil Corp. v. Corporación CIMEX (609 U.S. 108)", "LEGAL_POLICY_INSTRUMENT", ["Exxon Mobil"]),
    ("United States v. Motor Tanker Skipper (1:26-cv-00697)", "LEGAL_POLICY_INSTRUMENT", ["Motor Tanker Skipper", "Skipper"]),
    ("Pearcy v. Stranahan (205 U.S. 257)", "LEGAL_POLICY_INSTRUMENT", ["Pearcy v. Stranahan"]),
    ("John G. Roberts", "PERSON_POLITICAL_GOVERNMENT", ["Chief Justice John Roberts", "Roberts, C.J."]),
    ("Brett Kavanaugh", "PERSON_POLITICAL_GOVERNMENT", ["Justice Brett Kavanaugh", "Kavanaugh, J."]),
    ("Clarence Thomas", "PERSON_POLITICAL_GOVERNMENT", ["Justice Clarence Thomas", "Thomas, J."]),
    ("Carl J. Nichols", "PERSON_POLITICAL_GOVERNMENT", ["Judge Carl J. Nichols"]),
    ("Sir Walter Raleigh", "PERSON_POLITICAL_GOVERNMENT", ["Walter Raleigh"]),
    ("Queen Elizabeth I", "PERSON_POLITICAL_GOVERNMENT", ["Elizabeth I"]),
    ("Sir Francis Drake", "PERSON_INTELLIGENCE_MILITARY", ["Francis Drake"]),
    ("Sir John Hawkins", "PERSON_BUSINESS_FINANCE", ["John Hawkins"]),
    ("Christopher Newport", "PERSON_INTELLIGENCE_MILITARY", ["Capt. Christopher Newport"]),
    ("John Watts", "PERSON_BUSINESS_FINANCE", []),
    ("John Smith", "PERSON_POLITICAL_GOVERNMENT", ["Capt. John Smith"]),
    ("Virginia Company of London", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Virginia Company"]),
    ("Plymouth Company", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("Sir Thomas Smythe", "PERSON_BUSINESS_FINANCE", ["Thomas Smythe"]),
    ("Somers Isles Company", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Somers Isles"]),
    ("Earl of Warwick (Robert Rich)", "PERSON_BUSINESS_FINANCE", ["Earl of Warwick", "Robert Rich"]),
    ("Providence Island Company", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("John Pym", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Dutch West India Company (WIC)", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Dutch West India Company"]),
    ("Piet Hein", "PERSON_INTELLIGENCE_MILITARY", []),
    ("White Lion (privateer)", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["White Lion"]),
    ("Royal African Company (RAC)", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Royal African Company"]),
    ("Christopher Myngs", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Henry Morgan", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Benjamin Fletcher", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Robert Livingston", "PERSON_BUSINESS_FINANCE", []),
    ("Frederick Philipse", "PERSON_BUSINESS_FINANCE", []),
    ("Thomas Tew", "PERSON_CRIME_ORGANIZED", []),
    ("William Kidd", "PERSON_CRIME_ORGANIZED", ["Captain Kidd"]),
    ("South Sea Company", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("Asiento de Negros", "LEGAL_POLICY_INSTRUMENT", ["Asiento"]),
    ("Henry Jennings", "PERSON_CRIME_ORGANIZED", []),
    ("Edward Teach (Blackbeard)", "PERSON_CRIME_ORGANIZED", ["Blackbeard", "Edward Teach"]),
    ("Charles Vane", "PERSON_CRIME_ORGANIZED", []),
    ("Stede Bonnet", "PERSON_CRIME_ORGANIZED", []),
    ("Lawrence Washington", "PERSON_INTELLIGENCE_MILITARY", []),
    ("Edward Vernon", "PERSON_INTELLIGENCE_MILITARY", ["Adm. Edward Vernon"]),
    ("Gooch's Marines / American Regiment", "GOVERNMENT_US", ["Gooch's Marines"]),
    ("Molasses Act of 1733", "LEGAL_POLICY_INSTRUMENT", ["Molasses Act"]),
    ("Sugar Act of 1764", "LEGAL_POLICY_INSTRUMENT", ["Sugar Act"]),
    ("Navigation Acts", "LEGAL_POLICY_INSTRUMENT", ["Navigation Act"]),
    ("James DeWolf", "PERSON_BUSINESS_FINANCE", ["DeWolf"]),
    ("Simeon Potter", "PERSON_BUSINESS_FINANCE", []),
    ("Aaron Lopez", "PERSON_BUSINESS_FINANCE", []),
    ("John Hancock", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Stephen Girard", "PERSON_BUSINESS_FINANCE", []),
    ("Henry Laurens", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Nathaniel Gordon", "PERSON_CRIME_ORGANIZED", []),
    ("David Porter", "PERSON_INTELLIGENCE_MILITARY", ["Commodore David Porter"]),
    ("Moses Taylor", "PERSON_BUSINESS_FINANCE", ["Moses Taylor & Co."]),
    ("Havemeyer", "PERSON_BUSINESS_FINANCE", []),
    ("George Law", "PERSON_BUSINESS_FINANCE", []),
    ("Charles J. Helm", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Fraser, Trenholm & Co.", "BANK_FINANCIAL_INSTITUTION", ["Fraser Trenholm"]),
    ("Virginius (steamer)", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Virginius"]),
    ("Juragua Iron Co.", "CORPORATION_INDUSTRIAL", ["Juragua Iron"]),
    ("Bethlehem Steel", "CORPORATION_INDUSTRIAL", ["Bethlehem Iron"]),
    ("Armour & Co.", "CORPORATION_INDUSTRIAL", ["Armour"]),
    ("Swift & Co.", "CORPORATION_INDUSTRIAL", ["Swift"]),
    ("Speyer & Co.", "BANK_FINANCIAL_INSTITUTION", []),
    ("McGivney & Rokeby", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("Northrop Grumman Corp.", "CORPORATION_INDUSTRIAL", ["Northrop Grumman"]),
    ("BAE Systems plc", "CORPORATION_INDUSTRIAL", ["BAE Systems"]),
    ("RTX Corp. / Pratt & Whitney", "CORPORATION_INDUSTRIAL", ["Pratt & Whitney", "RTX"]),
    ("Collins Aerospace", "CORPORATION_INDUSTRIAL", []),
    ("Woodward, Inc. (Woodward HRT)", "CORPORATION_INDUSTRIAL", ["Woodward"]),
    ("General Dynamics NASSCO", "CORPORATION_INDUSTRIAL", ["NASSCO", "General Dynamics"]),
    ("Carnival Corp. & plc", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Carnival"]),
    ("Holland America Line", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("International Group of P&I Clubs", "BANK_FINANCIAL_INSTITUTION", ["P&I Clubs"]),
    ("Lloyd's of London", "BANK_FINANCIAL_INSTITUTION", ["Lloyd's"]),
    ("Chevron Corp.", "CORPORATION_INDUSTRIAL", ["Chevron"]),
    ("ADM / Cargill / Bunge / Tyson", "CORPORATION_INDUSTRIAL", ["Cargill", "Tyson"]),
    ("BNY Mellon", "BANK_FINANCIAL_INSTITUTION", []),
    ("Bank of America", "BANK_FINANCIAL_INSTITUTION", []),
    ("Treaty of London (1604)", "LEGAL_POLICY_INSTRUMENT", ["Treaty of London"]),
    ("Treaty of Madrid (1670)", "LEGAL_POLICY_INSTRUMENT", ["Treaty of Madrid"]),
    ("First Charter of Virginia (1606)", "LEGAL_POLICY_INSTRUMENT", ["First Charter of Virginia"]),
    ("Second Charter of Virginia (1609)", "LEGAL_POLICY_INSTRUMENT", ["Second Charter"]),
    ("Third Charter of Virginia (1612)", "LEGAL_POLICY_INSTRUMENT", ["Third Charter"]),
    ("Jamestown, Virginia", "LOCATION_NODE", ["Jamestown"]),
    ("Roanoke Island", "LOCATION_NODE", ["Roanoke"]),
    ("Matanzas Bay", "LOCATION_NODE", []),
    ("Puerto Príncipe (Camagüey)", "LOCATION_NODE", ["Puerto Príncipe"]),
    ("Newport, Rhode Island", "LOCATION_NODE", ["Newport"]),
    ("Charleston, SC", "LOCATION_NODE", ["Charleston"]),
    ("Bristol, RI", "LOCATION_NODE", ["Bristol"]),
    ("Key West", "LOCATION_NODE", []),
    # --- Wave 5 canonical seeds (1493–2026: colonial charters, ports, pirates, merchants, universities, trusts, statutes) ---
    ("Inter Caetera (1493)", "LEGAL_POLICY_INSTRUMENT", ["Inter Caetera"]),
    ("Treaty of Tordesillas (1494)", "LEGAL_POLICY_INSTRUMENT", ["Tordesillas"]),
    ("Diego Velázquez de Cuéllar", "PERSON_POLITICAL_GOVERNMENT", ["Diego Velázquez", "Velázquez"]),
    ("Jacques de Sores", "PERSON_CRIME_ORGANIZED", []),
    ("François l'Olonnais", "PERSON_CRIME_ORGANIZED", ["l'Olonnais", "Lolonnais"]),
    ("Roche Brasiliano", "PERSON_CRIME_ORGANIZED", []),
    ("Edward Mansvelt", "PERSON_CRIME_ORGANIZED", ["Mansvelt"]),
    ("Bartholomew Sharp", "PERSON_CRIME_ORGANIZED", []),
    ("Laurens de Graaf", "PERSON_CRIME_ORGANIZED", ["de Graaf"]),
    ("Henry Every", "PERSON_CRIME_ORGANIZED", ["Every"]),
    ("Adam Baldridge", "PERSON_CRIME_ORGANIZED", ["Baldridge"]),
    ("Benjamin Hornigold", "PERSON_CRIME_ORGANIZED", ["Hornigold"]),
    ("Samuel Bellamy", "PERSON_CRIME_ORGANIZED", ["Bellamy"]),
    ("Paulsgrave Williams", "PERSON_CRIME_ORGANIZED", []),
    ("Olivier Levasseur", "PERSON_CRIME_ORGANIZED", ["Levasseur"]),
    ("John Rackham (Calico Jack)", "PERSON_CRIME_ORGANIZED", ["Rackham", "Calico Jack"]),
    ("Anne Bonny", "PERSON_CRIME_ORGANIZED", []),
    ("Mary Read", "PERSON_CRIME_ORGANIZED", []),
    ("Bartholomew Roberts", "PERSON_CRIME_ORGANIZED", []),
    ("Edward Low", "PERSON_CRIME_ORGANIZED", []),
    ("George Lowther", "PERSON_CRIME_ORGANIZED", ["Lowther"]),
    ("Francis Spriggs", "PERSON_CRIME_ORGANIZED", ["Spriggs"]),
    ("Richard Worley", "PERSON_CRIME_ORGANIZED", ["Worley"]),
    ("William Fly", "PERSON_CRIME_ORGANIZED", ["William Fly"]),
    ("Woodes Rogers", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Robert Maynard", "PERSON_INTELLIGENCE_MILITARY", ["Lt. Robert Maynard"]),
    ("William Rhett", "PERSON_INTELLIGENCE_MILITARY", ["Col. William Rhett"]),
    ("John Quelch", "PERSON_CRIME_ORGANIZED", ["Quelch"]),
    ("Jean Lafitte", "PERSON_CRIME_ORGANIZED", ["Lafitte"]),
    ("Gregor MacGregor", "PERSON_CRIME_ORGANIZED", ["MacGregor"]),
    ("Luis Aury", "PERSON_CRIME_ORGANIZED", ["Aury"]),
    ("Massachusetts Bay Charter (1629)", "LEGAL_POLICY_INSTRUMENT", ["Massachusetts Bay"]),
    ("Maryland Charter (1632)", "LEGAL_POLICY_INSTRUMENT", ["Maryland Charter"]),
    ("Connecticut Charter (1662)", "LEGAL_POLICY_INSTRUMENT", ["Connecticut Charter"]),
    ("Rhode Island Charter (1663)", "LEGAL_POLICY_INSTRUMENT", ["Rhode Island Charter"]),
    ("Carolina Charter (1663)", "LEGAL_POLICY_INSTRUMENT", ["Carolina Charter"]),
    ("Pennsylvania Charter (1681)", "LEGAL_POLICY_INSTRUMENT", ["Pennsylvania Charter"]),
    ("Massachusetts Body of Liberties (1641)", "LEGAL_POLICY_INSTRUMENT", ["Body of Liberties"]),
    ("Company of Royal Adventurers", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Royal Adventurers"]),
    ("Board of Trade (1696)", "GOVERNMENT_US", ["Board of Trade"]),
    ("Piracy Act of 1698", "LEGAL_POLICY_INSTRUMENT", ["1698 Piracy Act", "Piracy Act 1698"]),
    ("Piracy Act of 1721", "LEGAL_POLICY_INSTRUMENT", ["1721 Piracy Act", "Piracy Act 1721"]),
    ("Boston, MA", "LOCATION_NODE", ["Boston"]),
    ("Salem, MA", "LOCATION_NODE", ["Salem"]),
    ("Providence, RI", "LOCATION_NODE", ["Providence"]),
    ("Philadelphia, PA", "LOCATION_NODE", ["Philadelphia"]),
    ("Baltimore, MD", "LOCATION_NODE", ["Baltimore"]),
    ("Norfolk, VA", "LOCATION_NODE", ["Norfolk"]),
    ("Savannah, GA", "LOCATION_NODE", ["Savannah"]),
    ("New Orleans, LA", "LOCATION_NODE", ["New Orleans"]),
    ("Peter Faneuil", "PERSON_BUSINESS_FINANCE", ["Faneuil"]),
    ("Brown University (Nicholas Brown & Co.)", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Brown Univ", "Nicholas Brown"]),
    ("Harvard University / Harvard Law School", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Harvard", "Isaac Royall"]),
    ("Yale University", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Yale"]),
    ("Willing & Morris", "CORPORATION_COMMERCIAL_INDUSTRIAL", []),
    ("Robert Morris", "PERSON_BUSINESS_FINANCE", []),
    ("George Peabody", "PERSON_BUSINESS_FINANCE", []),
    ("Real Compañía de Comercio de La Habana", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Royal Havana Company", "Real Compañía"]),
    ("Continental Association (1774)", "LEGAL_POLICY_INSTRUMENT", ["Continental Association"]),
    ("Oliver Pollock", "PERSON_BUSINESS_FINANCE", []),
    ("Bernardo de Gálvez", "PERSON_INTELLIGENCE_MILITARY", ["Gálvez"]),
    ("Slave Trade Act of 1794 (1 Stat. 347)", "LEGAL_POLICY_INSTRUMENT", ["1 Stat. 347"]),
    ("Slave Trade Act of 1800 (2 Stat. 70)", "LEGAL_POLICY_INSTRUMENT", ["2 Stat. 70"]),
    ("Slave Importation Ban of 1807 (2 Stat. 426)", "LEGAL_POLICY_INSTRUMENT", ["2 Stat. 426"]),
    ("Neutrality Act of 1818 (3 Stat. 447)", "LEGAL_POLICY_INSTRUMENT", ["3 Stat. 447", "Neutrality Act of 1818"]),
    ("Piracy Act of 1819 (3 Stat. 510)", "LEGAL_POLICY_INSTRUMENT", ["3 Stat. 510"]),
    ("Piracy Act of 1820 (3 Stat. 600)", "LEGAL_POLICY_INSTRUMENT", ["3 Stat. 600"]),
    ("West India Squadron Act (3 Stat. 720)", "LEGAL_POLICY_INSTRUMENT", ["3 Stat. 720"]),
    ("Mail-Steamship Act of 1847 (9 Stat. 187)", "LEGAL_POLICY_INSTRUMENT", ["9 Stat. 187"]),
    ("United States v. The Amistad (40 U.S. 518)", "LEGAL_POLICY_INSTRUMENT", ["Amistad"]),
    ("Nicholas P. Trist", "PERSON_POLITICAL_GOVERNMENT", ["Nicholas Trist"]),
    ("Black Warrior Affair (1854)", "LEGAL_POLICY_INSTRUMENT", ["Black Warrior"]),
    ("Wanderer (slave yacht)", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Wanderer"]),
    ("Lyons-Seward Treaty (1862)", "LEGAL_POLICY_INSTRUMENT", ["Lyons-Seward", "Lyons–Seward"]),
    ("John W. Foster", "PERSON_POLITICAL_GOVERNMENT", ["Foster–Cánovas"]),
    ("Henry O. Havemeyer / Sugar Trust", "PERSON_BUSINESS_FINANCE", ["Sugar Trust"]),
    ("McKinley Tariff Act (26 Stat. 567)", "LEGAL_POLICY_INSTRUMENT", ["McKinley Tariff", "26 Stat. 567"]),
    ("Redfield Proctor", "PERSON_POLITICAL_GOVERNMENT", []),
    ("Declaration of War Against Spain (30 Stat. 364)", "LEGAL_POLICY_INSTRUMENT", ["30 Stat. 364"]),
    ("Henry B. Plant / Plant System", "PERSON_BUSINESS_FINANCE", ["Henry B. Plant", "Plant System"]),
    ("John R. Brooke", "PERSON_INTELLIGENCE_MILITARY", ["John R. Brooke"]),
    ("Frank Steinhart", "PERSON_BUSINESS_FINANCE", ["Steinhart"]),
    ("American Tobacco Co.", "CORPORATION_INDUSTRIAL", ["American Tobacco"]),
    ("United Railways of Havana", "CORPORATION_INDUSTRIAL", []),
    ("International Ocean Telegraph / Western Union", "CORPORATION_INDUSTRIAL", ["International Ocean Telegraph", "Western Union"]),
    ("Cuban-American Sugar Co.", "CORPORATION_INDUSTRIAL", ["Cuban-American Sugar"]),
    ("Behn Brothers / ITT Corp.", "CORPORATION_INDUSTRIAL", ["Behn Brothers", "Cuban Telephone"]),
    ("Nipe Bay Co.", "CORPORATION_INDUSTRIAL", ["Nipe Bay"]),
    ("Federal Reserve Act § 25 (1913)", "LEGAL_POLICY_INSTRUMENT", ["Federal Reserve Act"]),
    ("Punta Alegre Sugar Co.", "CORPORATION_INDUSTRIAL", ["Punta Alegre"]),
    ("U.S. Sugar Equalization Board", "AGENCY_US_INTELLIGENCE", ["Sugar Equalization Board"]),
    ("Volstead Act (41 Stat. 305)", "LEGAL_POLICY_INSTRUMENT", ["Volstead Act", "41 Stat. 305"]),
    ("Royal Bank of Canada", "BANK_FINANCIAL_INSTITUTION", []),
    ("Enoch H. Crowder", "PERSON_POLITICAL_GOVERNMENT", ["Crowder"]),
    ("Electric Bond & Share / American & Foreign Power", "CORPORATION_INDUSTRIAL", ["Electric Bond & Share", "American & Foreign Power"]),
    ("Hershey Corp. / Central Hershey", "CORPORATION_INDUSTRIAL", ["Central Hershey", "Hershey Chocolate"]),
    ("Vertientes-Camagüey Sugar Co.", "CORPORATION_INDUSTRIAL", ["Vertientes-Camagüey"]),
    ("Warren Brothers Co.", "CORPORATION_INDUSTRIAL", ["Warren Brothers"]),
    ("Pan American Airways", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Pan American Airways", "Pan Am"]),
    ("Hawley-Smoot Tariff Act (46 Stat. 590)", "LEGAL_POLICY_INSTRUMENT", ["Hawley-Smoot", "Hawley–Smoot", "46 Stat. 590"]),
    ("Chadbourne Plan (1931)", "LEGAL_POLICY_INSTRUMENT", ["Chadbourne Plan", "Thomas L. Chadbourne"]),
    ("Nicaro Nickel Co. / Defense Plant Corp.", "CORPORATION_INDUSTRIAL", ["Nicaro Nickel", "Defense Plant Corp"]),
    ("Meyer Lansky", "PERSON_CRIME_ORGANIZED", ["Lansky"]),
    ("Law-Decree 2074 (1955)", "LEGAL_POLICY_INSTRUMENT", ["Law-Decree 2074", "Ley-Decreto No. 2074"]),
    ("CIA JMWAVE / Double-Check Corp.", "AGENCY_US_INTELLIGENCE", ["JMWAVE", "Double-Check Corp"]),
    ("Sugar Act Amendments of 1960 (Pub. L. 86-592)", "LEGAL_POLICY_INSTRUMENT", ["86-592"]),
    # --- Wave 6 canonical seeds (Pre-1492–2026: Indigenous, Papal, Spanish, Portuguese, French, Dutch, British, German, Italian, Belgian, Nordic) ---
    ("Taíno / Ciboney / Guanahatabey Nations", "OTHER_UNCLASSIFIED", ["Taíno", "Guanahatabey", "Ciboney"]),
    ("Hatuey", "PERSON_POLITICAL_GOVERNMENT", ["Hatuey"]),
    ("Guamá", "PERSON_POLITICAL_GOVERNMENT", ["Guamá"]),
    ("Dum Diversas (1452)", "LEGAL_POLICY_INSTRUMENT", ["Dum Diversas"]),
    ("Romanus Pontifex (1455)", "LEGAL_POLICY_INSTRUMENT", ["Romanus Pontifex"]),
    ("Sublimis Deus (1537)", "LEGAL_POLICY_INSTRUMENT", ["Sublimis Deus"]),
    ("Treaty of Alcáçovas (1479)", "LEGAL_POLICY_INSTRUMENT", ["Alcáçovas"]),
    ("Capitulations of Santa Fe (1492)", "LEGAL_POLICY_INSTRUMENT", ["Santa Fe"]),
    ("Christopher Columbus", "PERSON_POLITICAL_GOVERNMENT", ["Columbus", "Cristóbal Colón"]),
    ("Gianotto Berardi / Francesco Pinelli", "BANK_FINANCIAL_INSTITUTION", ["Berardi", "Pinelli"]),
    ("Bartolomé de las Casas", "PERSON_POLITICAL_GOVERNMENT", ["Las Casas"]),
    ("Juan Ginés de Sepúlveda", "PERSON_POLITICAL_GOVERNMENT", ["Sepúlveda"]),
    ("Casa de Contratación (Seville/Cádiz)", "GOVERNMENT_US", ["Casa de Contratación"]),
    ("Council of the Indies (Consejo de Indias)", "GOVERNMENT_US", ["Council of the Indies", "Consejo de Indias"]),
    ("Laws of Burgos (1512)", "LEGAL_POLICY_INSTRUMENT", ["Laws of Burgos"]),
    ("El Requerimiento (1513)", "LEGAL_POLICY_INSTRUMENT", ["Requerimiento"]),
    ("New Laws of the Indies (1542)", "LEGAL_POLICY_INSTRUMENT", ["New Laws", "Leyes Nuevas"]),
    ("Recopilación de Leyes de los Reinos de las Indias (1680)", "LEGAL_POLICY_INSTRUMENT", ["Recopilación"]),
    ("Sebastián de Ocampo", "PERSON_INTELLIGENCE_MILITARY", ["Ocampo"]),
    ("Pánfilo de Narváez", "PERSON_INTELLIGENCE_MILITARY", ["Narváez"]),
    ("Hernán Cortés", "PERSON_INTELLIGENCE_MILITARY", ["Cortés"]),
    ("Hernando de Soto", "PERSON_INTELLIGENCE_MILITARY", ["De Soto"]),
    ("Fugger & Welser Banking Houses (Augsburg)", "BANK_FINANCIAL_INSTITUTION", ["Fugger", "Welser"]),
    ("Grillo & Lomellino (Genoa)", "BANK_FINANCIAL_INSTITUTION", ["Grillo", "Lomellino"]),
    ("Giovanni Battista Antonelli", "PERSON_INTELLIGENCE_MILITARY", ["Antonelli"]),
    ("El Cobre / Santiago del Prado Mine", "LOCATION_NODE", ["El Cobre", "Cobreros"]),
    ("Jean Fleury", "PERSON_CRIME_ORGANIZED", ["Jean Fleury", "Juan Florín"]),
    ("François Le Clerc (Jambe de Bois)", "PERSON_CRIME_ORGANIZED", ["Le Clerc", "Jambe de Bois"]),
    ("Pedro Menéndez de Avilés", "PERSON_INTELLIGENCE_MILITARY", ["Menéndez de Avilés"]),
    ("Treaty of Cateau-Cambrésis (1559)", "LEGAL_POLICY_INSTRUMENT", ["Cateau-Cambrésis"]),
    ("Treaty of Vervins (1598)", "LEGAL_POLICY_INSTRUMENT", ["Vervins"]),
    ("Amsterdam Wisselbank (1609)", "BANK_FINANCIAL_INSTITUTION", ["Wisselbank"]),
    ("Peace of Westphalia / Münster (1648)", "LEGAL_POLICY_INSTRUMENT", ["Westphalia", "Münster"]),
    ("Treaty of Ryswick (1697)", "LEGAL_POLICY_INSTRUMENT", ["Ryswick"]),
    ("Treaty of Utrecht (1713)", "LEGAL_POLICY_INSTRUMENT", ["Utrecht"]),
    ("Bank of England (1694)", "BANK_FINANCIAL_INSTITUTION", ["Bank of England"]),
    ("Scottish Darien / Company of Scotland", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Darien", "Company of Scotland"]),
    ("Compagnie Royale de Guinée", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Guinea Company", "Compagnie Royale de Guinée"]),
    ("Danish West India Co. / St. Thomas", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["Danish West India", "St. Thomas"]),
    ("Swedish West India Co. / St. Barthélemy", "CORPORATION_COMMERCIAL_INDUSTRIAL", ["St. Barthélemy", "Gustavia"]),
    ("Real Astillero de La Habana (Havana Shipyard)", "LOCATION_NODE", ["Real Astillero", "Havana Shipyard"]),
    ("Real Junta de Fomento", "GOVERNMENT_CUBA", ["Junta de Fomento"]),
    ("Anglo-Spanish Slave Trade Treaties (1817/1835)", "LEGAL_POLICY_INSTRUMENT", ["Anglo-Spanish Slave"]),
    ("Baring Brothers / Rothschild / Schröder / Kleinwort", "BANK_FINANCIAL_INSTITUTION", ["Baring", "Rothschild", "Schröder", "Kleinwort"]),
    ("Antonio López y López (Marquess of Comillas)", "PERSON_BUSINESS_FINANCE", ["Antonio López", "Comillas"]),
    ("Banco Hispano Colonial", "BANK_FINANCIAL_INSTITUTION", ["Banco Hispano Colonial"]),
    ("Julián Zulueta", "PERSON_BUSINESS_FINANCE", ["Zulueta"]),
    ("Joan Güell / Eusebi Güell", "PERSON_BUSINESS_FINANCE", ["Güell"]),
    ("Pedro Blanco", "PERSON_CRIME_ORGANIZED", ["Pedro Blanco"]),
    ("Banco Español de la Isla de Cuba", "BANK_FINANCIAL_INSTITUTION", ["Banco Español"]),
    ("Bouygues (Almest JV)", "CORPORATION_INDUSTRIAL", ["Bouygues"]),
    ("Pernod Ricard (Cuba Ron JV)", "CORPORATION_INDUSTRIAL", ["Pernod Ricard"]),
    ("Damen Shipyards (Caribbean Drydock)", "CORPORATION_INDUSTRIAL", ["Damen"]),
    ("Unilever (Suchel)", "CORPORATION_INDUSTRIAL", ["Unilever"]),
    ("AB InBev (Bucanero)", "CORPORATION_INDUSTRIAL", ["AB InBev", "Bucanero"]),
    ("Daimler / Mercedes-Benz (MCV Comercial)", "CORPORATION_INDUSTRIAL", ["Daimler", "MCV Comercial"]),
    ("Paris Club", "MULTILATERAL_ORGANIZATION", ["Paris Club"]),
    ("EU–Cuba PDCA (2016)", "LEGAL_POLICY_INSTRUMENT", ["PDCA", "2271/96"]),
    ("Vatican 2023 Doctrine of Discovery Statement", "LEGAL_POLICY_INSTRUMENT", ["Dicastery", "Doctrine of Discovery"]),
    ("CARICOM Ten-Point Plan (2014)", "LEGAL_POLICY_INSTRUMENT", ["CARICOM", "Ten-Point Plan"]),
    ("Taubira Law (France, 2001)", "LEGAL_POLICY_INSTRUMENT", ["Taubira"]),
    ("UNGA Resolution 1514 (1960)", "LEGAL_POLICY_INSTRUMENT", ["1514"]),
    ("SlaveVoyages Database", "OTHER_UNCLASSIFIED", ["SlaveVoyages"]),
    ("UCL Legacies of British Slavery", "OTHER_UNCLASSIFIED", ["Legacies of British Slavery"]),
    ("Antwerp Bourse", "BANK_FINANCIAL_INSTITUTION", ["Antwerp Bourse", "Antwerp"]),
    ("AGI Seville (Archivo General de Indias)", "LOCATION_NODE", ["AGI Seville", "AGI"]),
]

merged_entities = []
existing_keys = set()
for ent in old_entities:
    e_copy = dict(ent)
    # Deduplicate vector_ids cleanly while preserving order & verifying existence
    vids = []
    for x in (e_copy.get("vector_ids") or []):
        xs = str(x).zfill(4)
        if xs in vec_by_id and xs not in vids:
            vids.append(xs)
    e_copy["vector_ids"] = vids
    e_copy["vector_count"] = len(vids)
    merged_entities.append(e_copy)
    existing_keys.add(e_copy["entity"].strip().lower())

added_wave3_entities = 0
updated_existing_entities = 0
for name, cat, aliases in WAVE3_SEEDS:
    vids, total_m = find_mentions(name, aliases)
    if not vids:
        continue
    yrs = [parse_year(vec_by_id[vid]["historical_date"]) for vid in vids if parse_year(vec_by_id[vid]["historical_date"]) < 9999]
    eras = sorted(set(vec_by_id[vid]["era"] for vid in vids))
    low = name.lower()
    if low in existing_keys:
        for e in merged_entities:
            if e["entity"].strip().lower() == low:
                prev = set(e.get("vector_ids") or [])
                comb = sorted(prev | set(vids), key=lambda x: int(x) if x.isdigit() else 99999)
                e["vector_ids"] = comb
                e["vector_count"] = len(comb)
                e["mention_count"] = max(int(e.get("mention_count", 0)), total_m)
                if yrs:
                    e["first_year"] = min(int(e.get("first_year", min(yrs))), min(yrs))
                    e["last_year"] = max(int(e.get("last_year", max(yrs))), max(yrs))
                e["eras"] = sorted(set(e.get("eras") or []) | set(eras))
                updated_existing_entities += 1
                break
    else:
        # Also skip exact alias collision with existing ICA row to avoid duplicate
        if name.startswith("International Claims Settlement Act") and any("international claims settlement act" in k or k == "ica" for k in existing_keys):
            for e in merged_entities:
                kl = e["entity"].strip().lower()
                if "international claims settlement act" in kl or kl == "ica":
                    comb = sorted(set(e.get("vector_ids") or []) | set(vids), key=lambda x: int(x) if x.isdigit() else 99999)
                    e["vector_ids"] = comb
                    e["vector_count"] = len(comb)
                    e["mention_count"] = max(int(e.get("mention_count", 0)), total_m)
                    if yrs:
                        e["first_year"] = min(int(e.get("first_year", min(yrs))), min(yrs))
                        e["last_year"] = max(int(e.get("last_year", max(yrs))), max(yrs))
                    e["eras"] = sorted(set(e.get("eras") or []) | set(eras))
                    updated_existing_entities += 1
            continue
        merged_entities.append({
            "entity": name,
            "category": cat,
            "detection_method": "wave3-canonical-curated",
            "traceability_tier": 1,
            "mention_count": total_m,
            "vector_count": len(vids),
            "vector_ids": vids,
            "first_year": min(yrs) if yrs else None,
            "last_year": max(yrs) if yrs else None,
            "eras": eras,
            "role_hints": {"wave3_curated": 1},
            "repository_sources": [],
            "relational_vector_ids": [],
            "relational_vector_note": "",
        })
        existing_keys.add(low)
        added_wave3_entities += 1

t1 = sum(1 for e in merged_entities if int(e.get("traceability_tier", 1)) == 1)
t2 = sum(1 for e in merged_entities if int(e.get("traceability_tier", 1)) == 2)

new_matrix = {
    "actor_node_matrix": {
        **old_matrix["actor_node_matrix"],
        "generated": "2026-12-30",
        "corpus": {
            "vectors": len(vectors),
            "shards": len(shards),
            "year_span": f"{min_yr}-{max_yr}",
        },
        "entity_count": len(merged_entities),
        "entity_count_tier1_prose": t1,
        "entity_count_tier2_repo_documented": t2,
        "wave3_note": f"Preserved all {len(old_entities)} pre-existing entities (incl. 2026-12-28 ICA = International Claims Settlement Act resolution); added {added_wave3_entities} curated canonical Waves 3–6 Tier-1 entities; refreshed {updated_existing_entities} overlapping rows across {len(vectors)} vectors.",
        "entities": merged_entities,
    }
}

(KB_DIR / "Master_Actor_Node_Matrix.yaml").write_text(
    yaml.safe_dump(new_matrix, sort_keys=False, allow_unicode=True, width=10000),
    encoding="utf-8", newline="\n"
)

with (KB_DIR / "Master_Actor_Node_Matrix.csv").open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["entity", "category", "detection_method", "traceability_tier", "mention_count", "vector_count", "vector_ids", "first_year", "last_year", "eras", "repository_sources", "relational_vector_ids", "relational_vector_note"])
    for e in merged_entities:
        w.writerow([
            e.get("entity", ""),
            e.get("category", ""),
            e.get("detection_method", ""),
            e.get("traceability_tier", 1),
            e.get("mention_count", 0),
            e.get("vector_count", 0),
            ";".join(str(x).zfill(4) for x in (e.get("vector_ids") or [])),
            e.get("first_year", ""),
            e.get("last_year", ""),
            ";".join(e.get("eras") or []),
            ";".join(e.get("repository_sources") or []),
            ";".join(str(x).zfill(4) for x in (e.get("relational_vector_ids") or [])),
            e.get("relational_vector_note", ""),
        ])

# Dashboard MD
cat_counts = Counter(e.get("category", "OTHER_UNCLASSIFIED") for e in merged_entities)
dash_lines = [
    "# MASTER ACTOR/NODE MATRIX — US-CUBA LITIGATION NEXUS",
    "",
    f"**Generated:** 2026-12-30 | **Corpus:** {len(vectors)} vectors ({min_yr}–{max_yr}, {max_yr - min_yr} years) | **Entities:** {len(merged_entities)} (Tier 1 prose-traceable: {t1} · Tier 2 repo-documented: {t2})",
    "",
    f"> **Waves 3–6 Refresh (2026-12-30):** All {len(old_entities)} pre-existing entities preserved (including the 2026-12-28 **ICA = International Claims Settlement Act** resolution); **+{added_wave3_entities}** curated canonical Waves 3–6 Tier-1 entities added (spanning Pre-1492 Indigenous Cuba, 1452–1493 Papal Bulls, Columbus 1492, Spanish/Portuguese/French/Dutch/British/German/Italian/Belgian/Nordic colonial networks, American colonies/pirates/merchants/ports/universities, modern EU/CA/US corporate & contractor trees, SCOTUS 2026 rulings, E.O. 14380/14389/14404/14148, and the Dec 24–30, 2026 Casablanca port strike); **{updated_existing_entities}** overlapping rows updated.",
    "",
    "> **Integrity framing:** Inclusion is NOT an assertion of guilt or verified fact. Counts are corpus statistics. Every node is traceable (`Tier 1`: `vector_ids`; `Tier 2`: `repository_sources` + `relational_vector_ids`; `Tier 3`: user-confirmation gate).",
    "",
    "**Companion artifacts:** `Master_Actor_Node_Matrix.csv` · `Master_Actor_Node_Matrix.yaml` · `Master_Chronological_Vector_Timeline.{csv,md}` · `Master_Timeline_Matrix_Web.{json,html}`",
    "",
    "---",
    "",
    "## Category Summary",
    "",
    "| Category | Entities |",
    "| :--- | ---: |",
]
for cat, cnt in sorted(cat_counts.items(), key=lambda x: (-x[1], x[0])):
    dash_lines.append(f"| {cat} | {cnt} |")

dash_lines += [
    "",
    "---",
    "",
    "## Wave 3 Curated Canonical Nodes (`wave3-canonical-curated`)",
    "",
    "| Entity | Category | Mentions | Vectors | Span |",
    "| :--- | :--- | ---: | ---: | :--- |",
]
for e in sorted([x for x in merged_entities if x.get("detection_method") == "wave3-canonical-curated"], key=lambda x: (-x["vector_count"], x["entity"])):
    dash_lines.append(f"| {e['entity']} | {e['category']} | {e['mention_count']} | {e['vector_count']} | {e['first_year']}–{e['last_year']} |")

(KB_DIR / "Master_Actor_Node_Matrix_Dashboard.md").write_text("\n".join(dash_lines) + "\n", encoding="utf-8", newline="\n")

# 5. Emit Master_Timeline_Matrix_Web.json (complete web graph)
edges_vv = []
seen_edge = set()
for v in vectors:
    u = v["vector_id"]
    for lv in (v.get("linked_vectors") or []):
        t = str(lv).zfill(4)
        if t in vec_by_id:
            pair = (u, t)
            if pair not in seen_edge:
                seen_edge.add(pair)
                edges_vv.append({"source": u, "target": t})

web_data = {
    "meta": {
        "generated": "2026-12-30",
        "title": f"US-Cuba Master Litigation Timeline & Actor/Node Matrix Web ({min_yr}–{max_yr})",
        "vectors": len(vectors),
        "entities": len(merged_entities),
        "vector_edges": len(edges_vv),
        "year_span": [min_yr, max_yr],
        "status_counts": dict(status_counts),
        "wave3_range": ["1905", "2354"],
    },
    "vectors": [
        {
            "id": v["vector_id"],
            "name": v.get("vector_name", ""),
            "year": parse_year(v.get("historical_date", "")),
            "date": str(v.get("historical_date", "")),
            "era": v.get("era", ""),
            "category": v.get("category", ""),
            "status": v.get("status", ""),
            "desc": v.get("description", ""),
            "primary": v.get("primary_source", ""),
            "cite": v.get("bluebook_citation", ""),
            "fre": v.get("fre_admissibility", ""),
            "sha256": v.get("sha256_hash", ""),
            "links": [str(x).zfill(4) for x in (v.get("linked_vectors") or []) if str(x).zfill(4) in vec_by_id],
            "wave3": v["vector_id"] in wave3_spine_ids,
        }
        for v in vectors_chrono
    ],
    "entities": [
        {
            "name": e["entity"],
            "cat": e.get("category", ""),
            "tier": int(e.get("traceability_tier", 1)),
            "method": e.get("detection_method", ""),
            "mentions": int(e.get("mention_count", 0)),
            "vids": [str(x).zfill(4) for x in (e.get("vector_ids") or [])],
            "span": [e.get("first_year"), e.get("last_year")],
        }
        for e in merged_entities
    ],
}

(KB_DIR / "Master_Timeline_Matrix_Web.json").write_text(json.dumps(web_data, ensure_ascii=False), encoding="utf-8", newline="\n")

# 6. Emit self-contained OFFLINE Interactive HTML Explorer (Master_Timeline_Matrix_Web.html)
# Zero external CDN requests — pure HTML/CSS/JS/SVG.
embedded_json = json.dumps(web_data, ensure_ascii=False).replace("</", "<\\/")

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>US–Cuba Master Litigation Timeline &amp; Actor Matrix Web ({min_yr}–{max_yr})</title>
<style>
:root {{
  --bg: #0f1115; --panel: #161922; --panel2: #1c202c; --border: #2a3040;
  --text: #e6e9ef; --muted: #98a2b3; --accent: #d97706; --accent2: #38bdf8;
  --ok: #22c55e; --warn: #f59e0b; --legacy: #64748b; --danger: #ef4444;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font-size: 13px; }}
header {{ padding: 14px 20px; border-bottom: 1px solid var(--border); background: #0c0e13; display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between; }}
h1 {{ margin: 0; font-size: 16px; font-weight: 600; letter-spacing: 0.2px; }}
.sub {{ color: var(--muted); font-size: 12px; margin-top: 2px; }}
.stats {{ display: flex; gap: 10px; flex-wrap: wrap; }}
.pill {{ padding: 4px 10px; border: 1px solid var(--border); border-radius: 999px; background: var(--panel); font-size: 11px; color: var(--muted); }}
.pill b {{ color: var(--text); font-variant-numeric: tabular-nums; }}
.controls {{ padding: 10px 20px; border-bottom: 1px solid var(--border); background: var(--panel); display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
input, select, button {{ background: var(--panel2); color: var(--text); border: 1px solid var(--border); border-radius: 4px; padding: 6px 9px; font-size: 12px; }}
input {{ min-width: 240px; flex: 1; }}
button {{ cursor: pointer; }}
button.active {{ background: var(--accent); color: #0f1115; border-color: var(--accent); font-weight: 600; }}
.grid {{ display: grid; grid-template-columns: 1.15fr 1fr 390px; height: calc(100vh - 118px); }}
.pane {{ overflow-y: auto; border-right: 1px solid var(--border); padding: 12px 14px; }}
.pane:last-child {{ border-right: none; }}
.pane h2 {{ margin: 0 0 10px; font-size: 12px; text-transform: uppercase; letter-spacing: 0.7px; color: var(--muted); display: flex; justify-content: space-between; }}
.row {{ padding: 8px 10px; border: 1px solid transparent; border-bottom-color: var(--border); cursor: pointer; border-radius: 4px; }}
.row:hover {{ background: var(--panel2); }}
.row.selected {{ background: #1f2638; border-color: var(--accent); }}
.row-top {{ display: flex; gap: 8px; align-items: baseline; justify-content: space-between; }}
.vid {{ font-family: ui-monospace, Consolas, monospace; color: var(--accent2); font-size: 11px; }}
.dt {{ font-family: ui-monospace, Consolas, monospace; color: var(--muted); font-size: 11px; white-space: nowrap; }}
.title {{ font-weight: 500; margin-top: 2px; line-height: 1.35; }}
.tags {{ margin-top: 4px; display: flex; gap: 6px; flex-wrap: wrap; }}
.badge {{ font-size: 10px; padding: 1px 6px; border-radius: 3px; border: 1px solid var(--border); color: var(--muted); }}
.b-cap {{ border-color: #166534; color: #86efac; background: #052e16; }}
.b-pend {{ border-color: #854d0e; color: #fde68a; background: #2a1d04; }}
.b-w3 {{ border-color: #0369a1; color: #7dd3fc; background: #082f49; }}
.detail h3 {{ margin: 0 0 6px; font-size: 15px; line-height: 1.35; }}
.kv {{ margin: 8px 0; }}
.kv label {{ display: block; font-size: 10px; text-transform: uppercase; color: var(--muted); letter-spacing: 0.6px; margin-bottom: 2px; }}
.kv .val {{ background: var(--panel); padding: 7px 9px; border-radius: 4px; border: 1px solid var(--border); line-height: 1.45; word-break: break-word; }}
.mono {{ font-family: ui-monospace, Consolas, monospace; font-size: 11px; }}
.chip {{ display: inline-block; padding: 2px 7px; margin: 2px 3px 2px 0; border: 1px solid var(--border); border-radius: 3px; background: var(--panel2); cursor: pointer; font-family: ui-monospace, Consolas, monospace; font-size: 11px; color: var(--accent2); }}
.chip:hover {{ border-color: var(--accent); }}
svg {{ width: 100%; height: 260px; background: #0c0e13; border: 1px solid var(--border); border-radius: 4px; margin-top: 6px; }}
.notice {{ padding: 8px 10px; background: #1e180c; border: 1px solid #854d0e; border-radius: 4px; font-size: 11px; color: #fde68a; margin-bottom: 10px; line-height: 1.4; }}
@media (max-width: 1100px) {{ .grid {{ grid-template-columns: 1fr; height: auto; }} .pane {{ border-right: none; border-bottom: 1px solid var(--border); max-height: 55vh; }} }}
</style>
</head>
<body>
<header>
  <div>
    <h1>US–Cuba Master Litigation Timeline &amp; Actor/Node Matrix Web ({min_yr}–{max_yr})</h1>
    <div class="sub">Global Restitution Alliance · Waves 3–6 Deep-Historical Spine (Dec 24–30, 2026 → {min_yr}) + Multi-Power Sister-Repo Corpus · Offline Self-Contained</div>
  </div>
  <div class="stats" id="stats"></div>
</header>
<div class="controls">
  <input id="q" placeholder="Search vectors, events, actors, statutes, citations (e.g., 14380, Donroe, Casablanca, Atkins, 1762, ICA)…">
  <select id="eraSel"><option value="">All Eras</option></select>
  <select id="statusSel"><option value="">All Statuses</option></select>
  <button id="btnWave3">Waves 3–6 Spine (1905–2354)</button>
  <button id="btnOrder" class="active">Order: Retroactive ({max_yr} → {min_yr})</button>
</div>
<div class="grid">
  <div class="pane">
    <h2><span>Timeline Vectors</span><span id="vCount">0</span></h2>
    <div id="vList"></div>
  </div>
  <div class="pane">
    <h2><span>Actor / Institution / Instrument Matrix</span><span id="eCount">0</span></h2>
    <div id="eList"></div>
  </div>
  <div class="pane detail">
    <h2><span>Node Inspector &amp; Link Graph</span><span id="selTag">Select a vector</span></h2>
    <div class="notice"><b>Status Discipline:</b> <code>PUBLIC_CAPTURE_UNAUTHENTICATED</code> = hashed local public capture pending counsel authentication. <code>PENDING_PRIMARY_SOURCE</code> = archival/docket artifact not yet locally captured. Inclusion is not an assertion of guilt or verified fact.</div>
    <div id="inspector"></div>
  </div>
</div>
<script>
const DATA = {embedded_json};
const vMap = new Map(DATA.vectors.map(v => [v.id, v]));
let retro = true, wave3Only = false, selVecId = '1910';

const statsEl = document.getElementById('stats');
statsEl.innerHTML = [
  ['Vectors', DATA.meta.vectors],
  ['Entities', DATA.meta.entities],
  ['Edges', DATA.meta.vector_edges],
  ['Span', DATA.meta.year_span[0] + '–' + DATA.meta.year_span[1]]
].map(([k,v]) => `<span class="pill">${{k}}: <b>${{v.toLocaleString()}}</b></span>`).join('');

const eras = [...new Set(DATA.vectors.map(v => v.era))].sort();
const eraSel = document.getElementById('eraSel');
eras.forEach(e => {{ const o = document.createElement('option'); o.value = e; o.textContent = e; eraSel.appendChild(o); }});
const sts = [...new Set(DATA.vectors.map(v => v.status))].sort();
const statusSel = document.getElementById('statusSel');
sts.forEach(s => {{ const o = document.createElement('option'); o.value = s; o.textContent = s; statusSel.appendChild(o); }});

function esc(s) {{ return String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}

function statusBadge(st) {{
  if (st === 'PUBLIC_CAPTURE_UNAUTHENTICATED') return `<span class="badge b-cap">${{esc(st)}}</span>`;
  if (st === 'PENDING_PRIMARY_SOURCE') return `<span class="badge b-pend">${{esc(st)}}</span>`;
  return `<span class="badge">${{esc(st)}}</span>`;
}}

function render() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const era = eraSel.value;
  const st = statusSel.value;

  let vs = DATA.vectors.filter(v => {{
    if (wave3Only && !v.wave3) return false;
    if (era && v.era !== era) return false;
    if (st && v.status !== st) return false;
    if (q) {{
      const hay = (v.id + ' ' + v.name + ' ' + v.date + ' ' + v.era + ' ' + v.category + ' ' + v.desc + ' ' + v.cite).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  vs = retro ? [...vs].reverse() : vs;
  document.getElementById('vCount').textContent = vs.length + ' shown';
  const vList = document.getElementById('vList');
  vList.innerHTML = vs.slice(0, 400).map(v => `
    <div class="row ${{v.id===selVecId?'selected':''}}" data-vid="${{v.id}}">
      <div class="row-top"><span class="vid">#${{v.id}}${{v.wave3?' · W3-6':''}}</span><span class="dt">${{esc(v.date)}}</span></div>
      <div class="title">${{esc(v.name)}}</div>
      <div class="tags">${{v.wave3?'<span class="badge b-w3">Waves 3–6</span>':''}}${{statusBadge(v.status)}}<span class="badge">${{esc(v.links.length)}} links</span></div>
    </div>`).join('') + (vs.length > 400 ? `<div class="sub" style="padding:8px">Showing first 400 of ${{vs.length}} matches — narrow search to inspect more.</div>` : '');
  vList.querySelectorAll('.row').forEach(el => el.onclick = () => {{ selVecId = el.dataset.vid; renderInspector(); render(); }});

  let es = DATA.entities.filter(e => {{
    if (wave3Only && e.method !== 'wave3-canonical-curated') return false;
    if (q) {{
      const hay = (e.name + ' ' + e.cat + ' ' + e.vids.join(' ')).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }}).sort((a,b) => (b.vids.length - a.vids.length) || a.name.localeCompare(b.name));
  document.getElementById('eCount').textContent = es.length + ' shown';
  const eList = document.getElementById('eList');
  eList.innerHTML = es.slice(0, 300).map(e => `
    <div class="row" data-ev="${{esc(e.vids[0]||'')}}" data-ename="${{esc(e.name)}}">
      <div class="row-top"><b>${{esc(e.name)}}</b><span class="dt">T${{e.tier}} · ${{e.vids.length}} vec</span></div>
      <div class="tags"><span class="badge">${{esc(e.cat)}}</span><span class="badge">${{e.span[0]||''}}–${{e.span[1]||''}}</span><span class="badge">${{esc(e.mentions)}} mentions</span></div>
    </div>`).join('');
  eList.querySelectorAll('.row').forEach(el => el.onclick = () => {{
    if (el.dataset.ev && vMap.has(el.dataset.ev)) {{ selVecId = el.dataset.ev; renderInspector(); }}
    document.getElementById('q').value = el.dataset.ename;
    render();
  }});
}}

function renderInspector() {{
  const v = vMap.get(selVecId);
  if (!v) return;
  document.getElementById('selTag').textContent = '#' + v.id;
  const links = v.links.slice(0, 24);
  const cx = 180, cy = 130, r = 92;
  const nodesSvg = links.map((lid, i) => {{
    const ang = (2 * Math.PI * i) / Math.max(links.length, 1);
    const x = cx + r * Math.cos(ang), y = cy + r * Math.sin(ang);
    const lv = vMap.get(lid);
    const col = lv && lv.wave3 ? '#38bdf8' : '#94a3b8';
    return `<line x1="${{cx}}" y1="${{cy}}" x2="${{x.toFixed(1)}}" y2="${{y.toFixed(1)}}" stroke="#334155" stroke-width="1"/>` +
           `<g style="cursor:pointer" data-jump="${{lid}}"><circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="11" fill="#1e293b" stroke="${{col}}" stroke-width="1.5"/>` +
           `<text x="${{x.toFixed(1)}}" y="${{(y+3.5).toFixed(1)}}" text-anchor="middle" fill="#e2e8f0" font-size="7.5" font-family="monospace">${{lid}}</text></g>`;
  }}).join('');
  const ins = document.getElementById('inspector');
  ins.innerHTML = `
    <h3>#${{v.id}} — ${{esc(v.name)}}</h3>
    <div class="tags">${{statusBadge(v.status)}}<span class="badge">${{esc(v.date)}}</span><span class="badge">${{esc(v.category)}}</span></div>
    <svg viewBox="0 0 360 260">${{nodesSvg}}<circle cx="${{cx}}" cy="${{cy}}" r="18" fill="#d97706" stroke="#fde68a" stroke-width="2"/><text x="${{cx}}" y="${{cy+4}}" text-anchor="middle" fill="#0f1115" font-size="9" font-weight="700" font-family="monospace">${{v.id}}</text></svg>
    <div class="kv"><label>Era</label><div class="val">${{esc(v.era)}}</div></div>
    <div class="kv"><label>Description (10-Point Doctrine)</label><div class="val">${{esc(v.desc)}}</div></div>
    <div class="kv"><label>Primary Source</label><div class="val">${{esc(v.primary)}}</div></div>
    <div class="kv"><label>Bluebook Citation</label><div class="val">${{esc(v.cite)}}</div></div>
    <div class="kv"><label>FRE Admissibility</label><div class="val">${{esc(v.fre)}}</div></div>
    <div class="kv"><label>SHA-256 (Documented Recipe)</label><div class="val mono">${{esc(v.sha256)}}</div></div>
    <div class="kv"><label>Linked Vectors (${{v.links.length}})</label><div class="val">${{v.links.map(l => `<span class="chip" data-jump="${{l}}">#${{l}}</span>`).join('')}}</div></div>`;
  ins.querySelectorAll('[data-jump]').forEach(el => el.onclick = () => {{ selVecId = el.dataset.jump; renderInspector(); render(); }});
}}

document.getElementById('q').oninput = render;
eraSel.onchange = render;
statusSel.onchange = render;
document.getElementById('btnWave3').onclick = e => {{ wave3Only = !wave3Only; e.target.classList.toggle('active', wave3Only); render(); }};
document.getElementById('btnOrder').onclick = e => {{ retro = !retro; e.target.textContent = retro ? 'Order: Retroactive ({max_yr} → {min_yr})' : 'Order: Chronological ({min_yr} → {max_yr})'; render(); }};
renderInspector();
render();
</script>
</body>
</html>
"""
(KB_DIR / "Master_Timeline_Matrix_Web.html").write_text(html, encoding="utf-8", newline="\n")

print(f"KB REGEN COMPLETE: {len(vectors)} vectors ({min_yr}–{max_yr}), {len(merged_entities)} entities (T1={t1}, T2={t2}, +{added_wave3_entities} new, {updated_existing_entities} updated), {len(edges_vv)} directed edges")
