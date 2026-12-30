import csv
import hashlib
import json
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[2]
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
EXH_DIR = REPO / "03_Evidentiary_Exhibits"
KB_DIR = REPO / "00_Master_Knowledge_Base"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30f"
BAK_DIR.mkdir(parents=True, exist_ok=True)


def vhash(v: dict) -> str:
    return hashlib.sha256("|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k]).encode("utf-8")).hexdigest()


# 1. Write Wave 6B intake log & CSV
ld_f = EXH_DIR / "Immutable_Ledger" / "wave_2026_12_30f"
h6b = json.loads((ld_f / "_harvest_summary.json").read_text(encoding="utf-8"))
ok6b = {r["filename"]: r for r in h6b if r.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED"}

with (EXH_DIR / "PRIMARY_PUBLIC_SOURCES_WAVE_2026_12_30F.csv").open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["filename", "evidentiary_status", "http_status", "bytes", "sha256", "requested_url", "final_url", "error"])
    for r in h6b:
        w.writerow([r.get("filename", ""), r.get("evidentiary_status", ""), r.get("http_status", ""),
                    r.get("bytes", ""), r.get("sha256", ""), r.get("requested_url", ""), r.get("final_url", ""), r.get("error", "")])

lns = [
    "# EVIDENCE INTAKE LOG — Wave 6B (Gap Closure + Live Public Registry & Archive API Pulls)",
    "",
    f"**Generated:** {datetime.now(timezone.utc).isoformat()}  ",
    f"**Valid Captures (`PUBLIC_CAPTURE_UNAUTHENTICATED`):** {len(ok6b)} · **Gated/Failed:** {len(h6b) - len(ok6b)} · **Total:** {len(h6b)} · **Bytes:** {sum(r['bytes'] for r in ok6b.values()):,}",
    "",
    "| File | Bytes | SHA-256 (16) | Final Source URL |",
    "| :--- | ---: | :--- | :--- |",
]
for fn in sorted(ok6b):
    r = ok6b[fn]
    lns.append(f"| `{fn}` | {r['bytes']:,} | `{r['sha256'][:16]}` | {r.get('final_url', r['requested_url'])} |")
lns += ["", "## Gated / Failed Endpoints (Documented Access Boundaries)", "", "| File | Status | HTTP | URL | Reason |", "| :--- | :--- | :---: | :--- | :--- |"]
for r in h6b:
    if r.get("evidentiary_status") != "PUBLIC_CAPTURE_UNAUTHENTICATED":
        lns.append(f"| `{r['filename']}` | `{r.get('evidentiary_status')}` | {r.get('http_status')} | {r.get('requested_url', '')} | {r.get('error', '')} |")
(EXH_DIR / "EVIDENCE_INTAKE_LOG_WAVE_2026_12_30F.md").write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")

# 2. Map vector_id -> candidate Wave 6B capture filenames
VECTOR_CAPTURE_MAP = {
    "2169": ["LOC_SCOTUS_1841_Amistad_40US518.pdf"],
    "2185": ["LOC_SCOTUS_1895_EC_Knight_156US1.pdf"],
    "2186": ["GOVINFO_1890_McKinley_Tariff_26Stat567.pdf"],
    "2201": ["LOC_SCOTUS_1911_American_Tobacco_221US106.pdf"],
    "2221": ["GOVINFO_1930_Hawley_Smoot_46Stat590.pdf"],
    "2234": [
        "USASPENDING_FY17_26_CUBA_PLACE_OF_PERFORMANCE_PRIME_AWARDS.json",
        "USASPENDING_FY23_26_F35_SDB_GTMO_SUBAWARDS.json",
        "SENATE_LDA_CUBA_LOBBYING_FILINGS.json",
        "DOJ_FARA_CUBA_FOREIGN_PRINCIPALS_EXTRACT.csv",
        "OFAC_SDN_CUBA_ENTRIES_EXTRACT.csv",
    ],
    "2236": ["WARWICK_1452_Dum_Diversas_Translation.html", "EN_WIKIPEDIA_1452_Dum_Diversas.html"],
    "2237": ["PAPAL_1455_Romanus_Pontifex.html"],
    "2242": ["ES_WIKISOURCE_1492_Capitulaciones_de_Santa_Fe.html"],
    "2244": ["ES_WIKIPEDIA_1492_Bariay_Columbus_Cuba.html"],
    "2247": ["EN_WIKISOURCE_1493_Columbus_Letter_Santangel.html"],
    "2260": ["ES_WIKISOURCE_1512_Leyes_de_Burgos.html"],
    "2261": ["ES_WIKISOURCE_1513_Requerimiento.html"],
    "2278": ["ES_WIKISOURCE_1542_Leyes_Nuevas.html"],
    "2302": ["EN_WIKIPEDIA_1670_Treaty_of_Madrid.html"],
    "2305": ["EN_WIKIPEDIA_1713_Asiento_Treaty_Utrecht.html"],
    "2306": ["EN_WIKIPEDIA_1713_Asiento_Treaty_Utrecht.html", "UK_TNA_KEW_Havana_Asiento_South_Sea_Records.json"],
    "2316": ["UK_TNA_KEW_Cuba_FO84_Slave_Trade_Records.json", "UCL_LBS_Cuba_Estates_Claims_Search.html"],
    "2317": ["EN_WIKIPEDIA_1817_Anglo_Spanish_Slave_Trade_Treaty.html", "UK_TNA_KEW_Cuba_FO84_Slave_Trade_Records.json"],
    "2318": ["UK_TNA_KEW_Cuba_Baring_Rothschild_Schroder_Records.json"],
    "2319": ["ES_WIKIPEDIA_1855_Antonio_Lopez_Marques_Comillas.html"],
    "2320": ["ES_WIKIPEDIA_1835_Julian_de_Zulueta.html"],
    "2331": ["VATICAN_2023_Doctrine_of_Discovery_Statement.html"],
    "2341": ["ES_WIKIPEDIA_1713_Real_Astillero_La_Habana.html"],
    "2350": [
        "UK_TNA_KEW_Havana_Asiento_South_Sea_Records.json",
        "NL_NATIONAAL_ARCHIEF_OAI_Identify.xml",
        "SPAIN_PARES_AGI_Portal_Metadata.html",
        "FRANCE_ANOM_Portal_Metadata.html",
    ],
    "2351": ["SLAVEVOYAGES_Portal_Landing_Metadata.html", "UK_TNA_KEW_Cuba_FO84_Slave_Trade_Records.json"],
    "2352": ["UCL_LBS_Cuba_Estates_Claims_Search.html"],
    "2353": [
        "SEC_EDGAR_HELMS_BURTON_HAVANA_DOCKS_SEARCH.json",
        "SEC_CIK0000815097_Carnival_Corp_Submissions.json",
        "SEC_CIK0000884887_Royal_Caribbean_Submissions.json",
        "SEC_CIK0000034088_Exxon_Mobil_Submissions.json",
        "SEC_CIK0000831259_Freeport_McMoRan_Submissions.json",
        "SEC_CIK0000202058_ITT_Inc_Submissions.json",
    ],
}

shards = sorted(SHARD_DIR.glob("*.yaml"))
shards_data = {}
id_to_ref = {}
for sp in shards:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    shards_data[sp] = d
    for v in d["vector_index"]["vectors"]:
        id_to_ref[str(v["vector_id"]).zfill(4)] = (sp, v)

upgraded = 0
enriched = 0
modified = set()

for vid, fnames in VECTOR_CAPTURE_MAP.items():
    hits = [ok6b[fn] for fn in fnames if fn in ok6b]
    if not hits or vid not in id_to_ref:
        continue
    sp, v = id_to_ref[vid]
    was_pending = (v.get("status") != "PUBLIC_CAPTURE_UNAUTHENTICATED")
    v["status"] = "PUBLIC_CAPTURE_UNAUTHENTICATED"
    cd = "; ".join(f"{m['filename']} (sha256:{m['sha256'][:12]})" for m in hits[:3])
    v["verification_authority"] = f"Phase-F Wave 6B local capture ({cd}) — PUBLIC_CAPTURE_UNAUTHENTICATED; draft/research record for counsel review"
    corrob = list(v.get("corroborating_sources") or [])
    for m in hits:
        entry = f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30f/{m['filename']} (sha256:{m['sha256']})"
        if entry not in corrob:
            corrob.append(entry)
    v["corroborating_sources"] = corrob
    # Clean PENDING markers out of primary_source & description where upgraded
    v["primary_source"] = v.get("primary_source", "").replace("PENDING_PRIMARY_SOURCE", f"Wave 6B local capture: {hits[0]['filename']}")
    v["description"] = v.get("description", "").replace(
        "Archival/primary source lead logged (PENDING_PRIMARY_SOURCE) for volunteer researcher & counsel pull.",
        "Includes local hashed public reference file (PUBLIC_CAPTURE_UNAUTHENTICATED)."
    ).replace(
        "Archival/docket/primary artifact pending local capture (PENDING_PRIMARY_SOURCE); secondary/statutory context documented without fabricated figures.",
        "Backed by locally hashed Phase-F public capture (PUBLIC_CAPTURE_UNAUTHENTICATED)."
    )
    v["sha256_hash"] = vhash(v)
    modified.add(sp)
    if was_pending:
        upgraded += 1
    else:
        enriched += 1

for sp in sorted(modified):
    shutil.copy2(sp, BAK_DIR / sp.name)
    shards_data[sp]["vector_index"]["last_updated"] = "2026-12-30"
    shards_data[sp]["vector_index"]["updated_by"] = "wave6b_2026_12_30_gap_closure_and_registries"
    sp.write_text(yaml.safe_dump(shards_data[sp], sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

# Refresh Master_2354_Vector_Leverage_Action_Matrix.{csv,md}
all_sorted = sorted(id_to_ref.keys(), key=lambda x: int(x) if x.isdigit() else 99999)
pri_cnt, trk_cnt = Counter(), Counter()
with (KB_DIR / "Master_2354_Vector_Leverage_Action_Matrix.csv").open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["vector_id", "historical_date", "status", "priority", "claim_theory", "leverage_action", "vector_name"])
    for vid in all_sorted:
        _, v = id_to_ref[vid]
        inum = int(vid) if vid.isdigit() else 99999
        st = v.get("status", "")
        if 2235 <= inum <= 2354:
            pri = "P0" if inum in (2235,2236,2237,2239,2242,2244,2245,2246,2248,2253,2255,2256,2258,2260,2261,2262,2263,2267,2270,2271,2273,2278,2282,2285,2286,2287,2288,2292,2297,2299,2301,2302,2306,2313,2316,2317,2319,2320,2322,2323,2330,2331,2332,2334,2337,2338,2341,2343,2350,2351,2352,2353,2354) else "P1"
            trk = "WAVE6_EUROPEAN_MODULAR_1400_2026"
            act = "SISTER_REPO_PACK_AND_COUNSEL_DRAFT" if st == "PUBLIC_CAPTURE_UNAUTHENTICATED" else "ARCHIVE_PULL_AND_SISTER_REPO_QUEUE"
        elif 2035 <= inum <= 2234:
            pri = "P0" if inum in (2035,2038,2039,2048,2054,2065,2067,2070,2089,2094,2117,2124,2125,2126,2127,2130,2136,2141,2157,2169,2170,2173,2178,2184,2186,2192,2194,2204,2207,2219,2221,2227,2231,2232,2233,2234) else "P1"
            trk = "WAVE5_DEEP_1493_2026_SWEEP"
            act = "COUNSEL_DRAFT_QUEUE" if st == "PUBLIC_CAPTURE_UNAUTHENTICATED" else "ARCHIVAL_CONTRACT_REGISTRY_PULL"
        elif 1985 <= inum <= 2034:
            pri = "P0" if inum in (1985,1986,1987,1989,1990,1993,1994,2003,2007,2009,2023,2024,2025,2026,2027,2033,2034) else "P1"
            trk = "WAVE4_VIRGINIA_PIRATES_AFFILIATES"
            act = "COUNSEL_DRAFT_QUEUE" if st == "PUBLIC_CAPTURE_UNAUTHENTICATED" else "ARCHIVAL_CONTRACT_PRIMARY_SOURCE_CAPTURE"
        elif 1905 <= inum <= 1984:
            pri = "P0" if inum in (1906,1907,1908,1910,1913,1918,1920,1921,1923,1924,1980,1981,1982,1983,1984) else "P1"
            trk = "TITLE_III_2026_SCOTUS" if inum in (1982,1983) else "WAVE3_DECOLONIZATION_STRIKE"
            act = "COUNSEL_DRAFT_QUEUE" if st == "PUBLIC_CAPTURE_UNAUTHENTICATED" else "PRIMARY_SOURCE_CAPTURE_AND_FOIA"
        elif 1868 <= inum <= 1904:
            pri = "P1"; trk = "TITLE_III_GAESA_LEGACY"; act = "RETAIN_IN_UNIFIED_CORPUS"
        elif 1806 <= inum <= 1867:
            pri = "P1" if inum in (1806,1807,1808,1809,1810,1811,1812,1813,1852) else "P2"
            trk = "SHARED_HISTORICAL_NEXUS"; act = "ARCHIVAL_HASH_AND_CROSS_LINK"
        else:
            pri = "P1" if inum in (1,2,3,4,5,6,12,13,14,15,37,56,57,58,59,60,63,88,94,95,113,205,208,249,1000) else "P2"
            trk = "LEGACY_DUAL_PURPOSE_ARCHIVE"; act = "LEGACY_PRIMARY_SOURCE_BACKFILL"
        pri_cnt[pri] += 1; trk_cnt[trk] += 1
        w.writerow([vid, v.get("historical_date", ""), st, pri, trk, act, v.get("vector_name", "")])

print(f"WAVE 6B INTEGRATED: upgraded={upgraded} vectors to PUBLIC_CAPTURE_UNAUTHENTICATED | enriched={enriched} | modified_shards={[p.name for p in sorted(modified)]}")
