import csv, hashlib, json, shutil, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import yaml

# SCRATCH = Path("<REDACTED_LOCAL_PATH>")  # was absolute local path
sys.path.insert(0, str(SCRATCH))
from wave4_data import WAVE4_VECTORS

REPO = Path(__file__).resolve().parents[2]
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
LEDGER_C = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30c"
EXH_DIR = REPO / "03_Evidentiary_Exhibits"
KB_DIR = REPO / "00_Master_Knowledge_Base"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30c"
BAK_DIR.mkdir(parents=True, exist_ok=True)

def vhash(v: dict) -> str:
    return hashlib.sha256("|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k]).encode("utf-8")).hexdigest()

# 1. Load Wave 4 harvest summary & write Intake Log + CSV
harvest = json.loads((LEDGER_C / "_harvest_summary.json").read_text(encoding="utf-8"))
ok_c = {r["filename"]: r for r in harvest if r.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED"}
with (EXH_DIR / "PRIMARY_PUBLIC_SOURCES_WAVE_2026_12_30C.csv").open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["filename", "evidentiary_status", "http_status", "bytes", "sha256", "requested_url", "final_url", "error"])
    for r in harvest:
        w.writerow([r.get("filename",""), r.get("evidentiary_status",""), r.get("http_status",""), r.get("bytes",""), r.get("sha256",""), r.get("requested_url",""), r.get("final_url",""), r.get("error","")])

lns = [
    "# EVIDENCE INTAKE LOG — Wave 4 (1584–1764 Virginia Charters, Pirates/Merchants & FY26 USAspending)",
    "",
    f"**Generated:** {datetime.now(timezone.utc).isoformat()}  ",
    f"**Valid Captures (`PUBLIC_CAPTURE_UNAUTHENTICATED`):** {len(ok_c)} · **Failed:** {len(harvest)-len(ok_c)} · **Total:** {len(harvest)}",
    "",
    "| File | Bytes | SHA-256 (16) | Source URL |",
    "| :--- | ---: | :--- | :--- |",
]
for fn, r in sorted(ok_c.items()):
    lns.append(f"| `{fn}` | {r['bytes']:,} | `{r['sha256'][:16]}` | {r.get('final_url', r['requested_url'])} |")
lns += ["", "## Failed / Blocked Captures (Honest Gaps)", "", "| File | HTTP | URL |", "| :--- | :---: | :--- |"]
for r in harvest:
    if r["filename"] not in ok_c:
        lns.append(f"| `{r['filename']}` | {r.get('http_status')} | {r.get('requested_url','')} |")
(EXH_DIR / "EVIDENCE_INTAKE_LOG_WAVE_2026_12_30C.md").write_text("\n".join(lns) + "\n", encoding="utf-8", newline="\n")

# 2. Load all existing shards
shard_paths = sorted(SHARD_DIR.glob("*.yaml"))
shards_data = {}
id_to_ref = {}
for sp in shard_paths:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    shards_data[sp] = d
    for v in d["vector_index"]["vectors"]:
        id_to_ref[str(v["vector_id"]).zfill(4)] = (sp, v)

pre_count = len(id_to_ref)
sp_1806 = SHARD_DIR / "vectors-1806-2000.yaml"
sp_2001 = SHARD_DIR / "vectors-2001-2200.yaml"
if sp_2001 not in shards_data:
    shards_data[sp_2001] = {
        "vector_index": {
            "file_range": "2001-2034",
            "total_vectors": 0,
            "last_updated": "2026-12-30",
            "updated_by": "wave4_2026_12_30_virginia_pirates_merchants_affiliates",
            "vectors": [],
        }
    }

# Also load Wave 3B ok captures for 2031 (TSRA GovInfo file)
LEDGER_B = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30b"
ok_b = {}
for mf in LEDGER_B.glob("*.meta.json"):
    m = json.loads(mf.read_text(encoding="utf-8"))
    if m.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED":
        ok_b[m["filename"]] = (m, "wave_2026_12_30b")

new_ids = set(str(x["vector_id"]).zfill(4) for x in WAVE4_VECTORS)
for nv in WAVE4_VECTORS:
    vid = str(nv["vector_id"]).zfill(4)
    assert vid not in id_to_ref, f"Collision: {vid}"

modified = set()
for nv in WAVE4_VECTORS:
    vid = str(nv["vector_id"]).zfill(4)
    inum = int(vid)
    t_sp = sp_1806 if inum <= 2000 else sp_2001
    matched = []
    for k in nv.get("capture_keys", []):
        if k in ok_c:
            matched.append((ok_c[k], "wave_2026_12_30c"))
        elif k in ok_b:
            matched.append(ok_b[k])
    corrob = list(nv.get("corroborating_sources", []))
    if matched:
        status = "PUBLIC_CAPTURE_UNAUTHENTICATED"
        cap_desc = "; ".join(f"{m['filename']} (sha256:{m['sha256'][:12]})" for m, _ in matched[:3])
        auth = f"Phase-F Wave 4 capture ({cap_desc}) — PUBLIC_CAPTURE_UNAUTHENTICATED; counsel verification required (Phase H)"
        for m, folder in matched:
            corrob.append(f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/{folder}/{m['filename']} (sha256:{m['sha256']})")
    else:
        status = "PENDING_PRIMARY_SOURCE"
        auth = "PENDING_PRIMARY_SOURCE — archival/corporate/contract artifact not yet locally captured & authenticated; counsel verification required (Phase H)"

    links = []
    for lv in nv.get("linked_vectors", []):
        lvs = str(lv).zfill(4)
        if lvs != vid and (lvs in id_to_ref or lvs in new_ids) and lvs not in links:
            links.append(lvs)
    vec = {
        "vector_id": vid,
        "vector_name": nv["vector_name"],
        "historical_date": nv["historical_date"],
        "era": nv["era"],
        "category": nv["category"],
        "description": nv["description"],
        "primary_source": nv["primary_source"],
        "corroborating_sources": corrob,
        "bluebook_citation": nv["bluebook_citation"],
        "fre_admissibility": nv["fre_admissibility"],
        "linked_vectors": links,
        "status": status,
        "verification_agent": "antigravity-wave4-virginia-pirates-affiliates-builder",
        "verification_authority": auth,
        "hardened_date": "2026-12-30",
    }
    vec["sha256_hash"] = vhash(vec)
    shards_data[t_sp]["vector_index"]["vectors"].append(vec)
    id_to_ref[vid] = (t_sp, vec)
    modified.add(t_sp)

# Bidirectional wiring across all 11 shards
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
    vi["updated_by"] = "wave4_2026_12_30_virginia_pirates_merchants_affiliates"
    if sp == sp_1806: vi["file_range"] = "1806-2000"
    if sp == sp_2001: vi["file_range"] = "2001-2034"
    sp.write_text(yaml.safe_dump(shards_data[sp], sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

st4 = Counter(id_to_ref[vid][1]["status"] for vid in new_ids)
print(f"WAVE 4 COMPLETE: {pre_count} -> {len(id_to_ref)} vectors (+{len(new_ids)}) | statuses={dict(st4)} | rev_links={rev_added} | modified_shards={[p.name for p in sorted(modified)]}")

# 3. Also refresh the Leverage Action Matrix for ALL 2,034 vectors
all_sorted = sorted(id_to_ref.keys(), key=lambda x: int(x) if x.isdigit() else 99999)
mat_csv = KB_DIR / "Master_2034_Vector_Leverage_Action_Matrix.csv"
pri_cnt, trk_cnt = Counter(), Counter()
with mat_csv.open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["vector_id", "historical_date", "status", "priority", "claim_theory", "leverage_action", "vector_name"])
    for vid in all_sorted:
        _, v = id_to_ref[vid]
        inum = int(vid) if vid.isdigit() else 99999
        st = v.get("status", "")
        if 1985 <= inum <= 2034:
            pri = "P0" if inum in (1985,1986,1987,1989,1990,1993,1994,2003,2007,2009,2023,2024,2025,2026,2027,2033,2034) else "P1"
            trk = "WAVE4_VIRGINIA_PIRATES_AFFILIATES"
            act = "COUNSEL_REVIEW_PHASE_H" if st == "PUBLIC_CAPTURE_UNAUTHENTICATED" else "ARCHIVAL_CONTRACT_PRIMARY_SOURCE_CAPTURE"
        elif 1905 <= inum <= 1984:
            pri = "P0" if inum in (1906,1907,1908,1910,1913,1918,1920,1921,1923,1924,1980,1981,1982,1983,1984) else "P1"
            trk = "TITLE_III_2026_SCOTUS" if inum in (1982,1983) else "WAVE3_DECOLONIZATION_STRIKE"
            act = "COUNSEL_REVIEW_PHASE_H" if st == "PUBLIC_CAPTURE_UNAUTHENTICATED" else "PRIMARY_SOURCE_CAPTURE_AND_FOIA"
        elif 1868 <= inum <= 1904:
            pri = "P1"; trk = "TITLE_III_GAESA_LEGACY"; act = "RETAIN_IN_UNIFIED_CORPUS + SCOTUS_608_609_REVIEW"
        elif 1806 <= inum <= 1867:
            pri = "P1" if inum in (1806,1807,1808,1809,1810,1811,1812,1813,1852) else "P2"
            trk = "SHARED_HISTORICAL_NEXUS"; act = "ARCHIVAL_HASH_VERIFY + CROSS_LINK"
        else:
            pri = "P1" if inum in (1,2,3,4,5,6,12,13,14,15,37,56,57,58,59,60,63,88,94,95,113,205,208,249,1000) else "P2"
            trk = "LEGACY_DUAL_PURPOSE_ARCHIVE"; act = "LEGACY_PRIMARY_SOURCE_BACKFILL"
        pri_cnt[pri] += 1; trk_cnt[trk] += 1
        w.writerow([vid, v.get("historical_date",""), st, pri, trk, act, v.get("vector_name","")])

md_l = [
    "# MASTER 2,034-VECTOR LEVERAGE ACTION MATRIX (`1584–2026`, ALL VECTORS `0001`–`2034`)",
    "",
    f"**Generated:** 2026-12-30 | **Total Vectors:** **{len(all_sorted)}** | **Priorities:** `P0={pri_cnt['P0']}`, `P1={pri_cnt['P1']}`, `P2={pri_cnt['P2']}`",
    "",
    "> **Scope:** Unified evidence-gathering and litigation-draft matrix for counsel review (`0` determinations made here).",
    "",
    "| Claim Theory / Stratum | Vectors |",
    "| :--- | ---: |",
] + [f"| `{k}` | {c} |" for k, c in sorted(trk_cnt.items(), key=lambda x: -x[1])] + ["", "Full flat matrix: [`Master_2034_Vector_Leverage_Action_Matrix.csv`](Master_2034_Vector_Leverage_Action_Matrix.csv)"]
(KB_DIR / "Master_2034_Vector_Leverage_Action_Matrix.md").write_text("\n".join(md_l) + "\n", encoding="utf-8", newline="\n")
print("Wrote Master_2034_Vector_Leverage_Action_Matrix.{csv,md}")
