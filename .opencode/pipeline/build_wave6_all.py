import csv
import hashlib
import json
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import yaml

# SCRATCH = Path("<REDACTED_LOCAL_PATH>")  # was absolute local path
sys.path.insert(0, str(SCRATCH))
from wave6_part1 import WAVE6_PART1
from wave6_part2 import WAVE6_PART2

REPO = Path(__file__).resolve().parents[2]
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
EXH_DIR = REPO / "03_Evidentiary_Exhibits"
KB_DIR = REPO / "00_Master_Knowledge_Base"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30e"
BAK_DIR.mkdir(parents=True, exist_ok=True)


def vhash(v: dict) -> str:
    return hashlib.sha256("|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k]).encode("utf-8")).hexdigest()


# 1. Index captures across all wave folders (30, 30b, 30c, 30d, 30e)
cap_lookup = {}
for folder in ["wave_2026_12_30", "wave_2026_12_30b", "wave_2026_12_30c", "wave_2026_12_30d", "wave_2026_12_30e"]:
    ld = EXH_DIR / "Immutable_Ledger" / folder
    if not ld.exists():
        continue
    for mf in ld.glob("*.meta.json"):
        m = json.loads(mf.read_text(encoding="utf-8"))
        if m.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED":
            cap_lookup[m["filename"]] = (m, folder)

# Write Wave 6 intake log & CSV
ld_e = EXH_DIR / "Immutable_Ledger" / "wave_2026_12_30e"
h6_path = ld_e / "_harvest_summary.json"
if h6_path.exists():
    h6 = json.loads(h6_path.read_text(encoding="utf-8"))
    ok6 = [r for r in h6 if r.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
    with (EXH_DIR / "PRIMARY_PUBLIC_SOURCES_WAVE_2026_12_30E.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["filename", "evidentiary_status", "http_status", "bytes", "sha256", "requested_url", "final_url", "error"])
        for r in h6:
            w.writerow([r.get("filename", ""), r.get("evidentiary_status", ""), r.get("http_status", ""),
                        r.get("bytes", ""), r.get("sha256", ""), r.get("requested_url", ""), r.get("final_url", ""), r.get("error", "")])
    lns = [
        "# EVIDENCE INTAKE LOG — Wave 6 (Pre-1492 to 1898+ European Colonization, Papal Bulls & Multi-Power Texts)",
        "",
        f"**Generated:** {datetime.now(timezone.utc).isoformat()}  ",
        f"**Valid Captures (`PUBLIC_CAPTURE_UNAUTHENTICATED`):** {len(ok6)} · **Failed/Skipped:** {len(h6) - len(ok6)} · **Total:** {len(h6)}",
        "",
        "| File | Bytes | SHA-256 (16) | Source URL |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for r in sorted(ok6, key=lambda x: x["filename"]):
        lns.append(f"| `{r['filename']}` | {r['bytes']:,} | `{r['sha256'][:16]}` | {r.get('final_url', r['requested_url'])} |")
    lns += ["", "## Failed / Skipped (Research Leads)", "", "| File | Status | HTTP | URL | Detail |", "| :--- | :--- | :---: | :--- | :--- |"]
    for r in h6:
        if r.get("evidentiary_status") != "PUBLIC_CAPTURE_UNAUTHENTICATED":
            lns.append(f"| `{r['filename']}` | `{r.get('evidentiary_status')}` | {r.get('http_status')} | {r.get('requested_url', '')} | {r.get('error', '')} |")
    (EXH_DIR / "EVIDENCE_INTAKE_LOG_WAVE_2026_12_30E.md").write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")

# 2. Load all 12 existing shards
shard_paths = sorted(SHARD_DIR.glob("*.yaml"))
shards_data = {}
id_to_ref = {}
for sp in shard_paths:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    shards_data[sp] = d
    for v in d["vector_index"]["vectors"]:
        id_to_ref[str(v["vector_id"]).zfill(4)] = (sp, v)

pre_count = len(id_to_ref)
sp_2201 = SHARD_DIR / "vectors-2201-2400.yaml"

all_tuples = WAVE6_PART1 + WAVE6_PART2
assert len(all_tuples) == 120, f"Expected 120 Wave 6 vectors, got {len(all_tuples)}"
new_ids = set()
for tup in all_tuples:
    vid = str(tup[0]).zfill(4)
    assert vid not in id_to_ref, f"ID collision: {vid}"
    assert vid not in new_ids, f"Duplicate ID: {vid}"
    new_ids.add(vid)

modified = set()
for vid_raw, name, hdate, era, cat, nations, strata, actors, money, motive, outcome, src, cite, fre, raw_links, caps in all_tuples:
    vid = str(vid_raw).zfill(4)
    matched = [cap_lookup[k] for k in caps if k in cap_lookup]
    n_tag = ", ".join(nations)
    s_tag = ", ".join(strata)
    desc = (
        f"[OPPRESSOR_NATIONS: {n_tag}] [STRATA: {s_tag}] "
        f"EVENT / STRATUM ({hdate}): {name}. "
        f"ACTORS: {actors}. "
        f"MONEY TRAIL: {money}. "
        f"MOTIVE & QUID-PRO-QUO: {motive}. "
        f"WHO PROFITED / OUTCOME: {outcome}. "
        f"RESEARCH NOTE: {'Includes local hashed public reference file (PUBLIC_CAPTURE_UNAUTHENTICATED).' if matched else 'Archival/primary source lead logged (PENDING_PRIMARY_SOURCE) for volunteer researcher & counsel pull.'}"
    )
    corrob = [f"Repo cross-link cluster: {', '.join(raw_links[:8])}"]
    if matched:
        status = "PUBLIC_CAPTURE_UNAUTHENTICATED"
        cd = "; ".join(f"{m['filename']} (sha256:{m['sha256'][:12]})" for m, _ in matched[:3])
        auth = f"Phase-F local capture ({cd}) — PUBLIC_CAPTURE_UNAUTHENTICATED; draft/research record for counsel review"
        for m, fold in matched:
            corrob.append(f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/{fold}/{m['filename']} (sha256:{m['sha256']})")
    else:
        status = "PENDING_PRIMARY_SOURCE"
        auth = "PENDING_PRIMARY_SOURCE — research lead / draft record; primary archive pull assigned to sister-repo researchers & counsel"

    links = []
    for lv in raw_links:
        lvs = str(lv).zfill(4)
        if lvs != vid and (lvs in id_to_ref or lvs in new_ids) and lvs not in links:
            links.append(lvs)
    vec = {
        "vector_id": vid,
        "vector_name": name,
        "historical_date": hdate,
        "era": era,
        "category": cat,
        "description": desc,
        "primary_source": src,
        "corroborating_sources": corrob,
        "bluebook_citation": cite,
        "fre_admissibility": fre,
        "linked_vectors": links,
        "status": status,
        "verification_agent": "antigravity-wave6-european-modular-builder",
        "verification_authority": auth,
        "hardened_date": "2026-12-30",
    }
    vec["sha256_hash"] = vhash(vec)
    shards_data[sp_2201]["vector_index"]["vectors"].append(vec)
    id_to_ref[vid] = (sp_2201, vec)
    modified.add(sp_2201)

# Bidirectional wiring across ALL shards
rev_added = 0
for vid in sorted(new_ids):
    _, u = id_to_ref[vid]
    for lv in list(u["linked_vectors"]):
        t_sp, v = id_to_ref[lv]
        ex = [str(x).zfill(4) for x in (v.get("linked_vectors") or [])]
        if vid not in ex:
            v["linked_vectors"] = list(v.get("linked_vectors") or []) + [vid]
            v["sha256_hash"] = vhash(v)
            modified.add(t_sp)
            rev_added += 1

for vid in new_ids:
    _, u = id_to_ref[vid]
    u["sha256_hash"] = vhash(u)

for sp in sorted(modified):
    if sp.exists():
        shutil.copy2(sp, BAK_DIR / sp.name)
    vi = shards_data[sp]["vector_index"]
    vi["total_vectors"] = len(vi["vectors"])
    vi["last_updated"] = "2026-12-30"
    vi["updated_by"] = "wave6_2026_12_30_european_1400_2026_modular"
    if sp == sp_2201:
        vi["file_range"] = "2201-2354"
    sp.write_text(yaml.safe_dump(shards_data[sp], sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

st6 = Counter(id_to_ref[vid][1]["status"] for vid in new_ids)
print(f"WAVE 6 COMPLETE: {pre_count} -> {len(id_to_ref)} vectors (+{len(new_ids)}) | statuses={dict(st6)} | rev_links={rev_added} | modified_shards={[p.name for p in sorted(modified)]}")

# 3. Master 2,354-Vector Multi-Power Leverage Action Matrix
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

md_l = [
    "# MASTER 2,354-VECTOR LEVERAGE ACTION MATRIX (`1400/1452–2026`, ALL VECTORS `0001`–`2354`)",
    "",
    f"**Generated:** 2026-12-30 | **Total Vectors:** **{len(all_sorted)}** | **Priorities:** `P0={pri_cnt['P0']}`, `P1={pri_cnt['P1']}`, `P2={pri_cnt['P2']}`",
    "",
    "| Claim Theory / Stratum | Vectors |",
    "| :--- | ---: |",
] + [f"| `{k}` | {c} |" for k, c in sorted(trk_cnt.items(), key=lambda x: -x[1])] + [
    "",
    "- Flat CSV: [`Master_2354_Vector_Leverage_Action_Matrix.csv`](Master_2354_Vector_Leverage_Action_Matrix.csv)",
    "- Multi-Power Sister-Repo Toolkit: [`Modular_Sister_Repo_Toolkit/`](Modular_Sister_Repo_Toolkit/)",
]
(KB_DIR / "Master_2354_Vector_Leverage_Action_Matrix.md").write_text("\n".join(md_l) + "\n", encoding="utf-8", newline="\n")
print("Wrote Master_2354_Vector_Leverage_Action_Matrix.{csv,md}")
