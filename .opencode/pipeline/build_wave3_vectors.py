import csv
import glob
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
import yaml

# SCRATCH = Path("<REDACTED_LOCAL_PATH>")  # was absolute local path
sys.path.insert(0, str(SCRATCH))
from wave3_data_part1 import WAVE3_PART1
from wave3_data_part2 import WAVE3_PART2

REPO = Path(__file__).resolve().parents[2]
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
LEDGER_DIR = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30"
BAK_DIR.mkdir(parents=True, exist_ok=True)

def vector_sha256(v: dict) -> str:
    payload = "|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

# 1. Load Phase-F harvest summary (exclude known soft-block UN Press 1376-char response)
harvest = json.loads((LEDGER_DIR / "_harvest_summary.json").read_text(encoding="utf-8"))
SOFT_BLOCKED = {"UN_Press_2026-12-29_SC_10314.html"}
ok_caps = {}
for r in harvest:
    fn = r["filename"]
    if fn in SOFT_BLOCKED:
        r["evidentiary_status"] = "CAPTURE_SOFT_BLOCKED_OR_INVALID"
        continue
    if r["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED":
        ok_caps[fn] = r

# 2. Load ALL 10 shards into memory
shard_paths = sorted(SHARD_DIR.glob("*.yaml"))
shards_data = {}
id_to_ref = {}  # zfilled vector_id -> (shard_path, vector_dict)

for sp in shard_paths:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    shards_data[sp] = d
    for v in d["vector_index"]["vectors"]:
        vid = str(v["vector_id"]).zfill(4)
        id_to_ref[vid] = (sp, v)

pre_count = len(id_to_ref)
print(f"Loaded {len(shard_paths)} shards, {pre_count} existing vectors")

# Check no collision with 1905–1980
new_raw = WAVE3_PART1 + WAVE3_PART2
assert len(new_raw) == 76, f"Expected 76 new vectors, got {len(new_raw)}"
seen_new = set()
for nv in new_raw:
    vid = str(nv["vector_id"]).zfill(4)
    assert vid not in id_to_ref, f"ID collision: {vid}"
    assert vid not in seen_new, f"Duplicate new ID: {vid}"
    seen_new.add(vid)

# 3. Build omega-hardened vectors
target_shard_path = SHARD_DIR / "vectors-1806-2000.yaml"
target_vectors = shards_data[target_shard_path]["vector_index"]["vectors"]

for nv in new_raw:
    vid = str(nv["vector_id"]).zfill(4)
    cap_keys = nv.get("capture_keys", [])
    matched_caps = [ok_caps[k] for k in cap_keys if k in ok_caps]
    # Also include companion _body.html if .json matched
    expanded_caps = list(matched_caps)
    for mc in matched_caps:
        if mc["filename"].endswith(".json"):
            bfn = mc["filename"].replace(".json", "_body.html")
            if bfn in ok_caps and all(x["filename"] != bfn for x in expanded_caps):
                expanded_caps.append(ok_caps[bfn])

    corrob = list(nv.get("corroborating_sources", []))
    if expanded_caps:
        status = "PUBLIC_CAPTURE_UNAUTHENTICATED"
        cap_desc = "; ".join(f"{c['filename']} (sha256:{c['sha256'][:12]})" for c in expanded_caps[:3])
        if len(expanded_caps) > 3:
            cap_desc += f" (+{len(expanded_caps)-3} more)"
        auth = f"Phase-F local capture ({cap_desc}) — PUBLIC_CAPTURE_UNAUTHENTICATED; counsel verification required (Phase H)"
        for c in expanded_caps:
            corrob.append(f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30/{c['filename']} (sha256:{c['sha256']})")
    else:
        status = "PENDING_PRIMARY_SOURCE"
        auth = "PENDING_PRIMARY_SOURCE — primary archival/docket artifact not yet locally captured & authenticated; counsel verification required (Phase H)"

    # Filter linked_vectors strictly to IDs that exist in old or new corpus
    raw_links = [str(x).zfill(4) for x in nv.get("linked_vectors", [])]
    valid_links = []
    for lv in raw_links:
        if lv != vid and (lv in id_to_ref or lv in seen_new) and lv not in valid_links:
            valid_links.append(lv)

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
        "linked_vectors": valid_links,
        "status": status,
        "verification_agent": "antigravity-wave3-omega-builder",
        "verification_authority": auth,
        "hardened_date": "2026-12-30",
    }
    vec["sha256_hash"] = vector_sha256(vec)
    target_vectors.append(vec)
    id_to_ref[vid] = (target_shard_path, vec)

# 4. Bidirectional wiring: for every link u -> v from Wave 3 (1905–1980), add u to v.linked_vectors if absent
modified_shards = {target_shard_path}
reverse_links_added = 0
targets_touched = set()
for vid in sorted(seen_new):
    _, u = id_to_ref[vid]
    for lv in list(u["linked_vectors"]):
        tgt_shard, v = id_to_ref[lv]
        existing = [str(x).zfill(4) for x in (v.get("linked_vectors") or [])]
        if vid not in existing:
            v_links = list(v.get("linked_vectors") or [])
            v_links.append(vid)
            v["linked_vectors"] = v_links
            v["sha256_hash"] = vector_sha256(v)
            modified_shards.add(tgt_shard)
            reverse_links_added += 1
            targets_touched.add(lv)

# Re-hash all Wave 3 vectors (in case reverse-wiring added mutual links among 1905–1980)
for vid in seen_new:
    _, u = id_to_ref[vid]
    u["sha256_hash"] = vector_sha256(u)

# 5. Back up any legacy shard we are about to modify, then write modified shards (strict LF)
for sp in sorted(modified_shards):
    bak_name = f".antigravity__knowledge__vector-index__{sp.name}"
    bak_path = BAK_DIR / bak_name
    if not bak_path.exists():
        shutil.copy2(sp, bak_path)
        print(f"Backed up legacy shard: {sp.name}")
    vi = shards_data[sp]["vector_index"]
    vi["total_vectors"] = len(vi["vectors"])
    vi["last_updated"] = "2026-12-30"
    vi["updated_by"] = "wave3_2026_12_30_retroactive_cuba_colonization_and_port_strike"
    if sp == target_shard_path:
        vi["file_range"] = "1806-1980"
    text = yaml.safe_dump(shards_data[sp], sort_keys=False, allow_unicode=True, width=10000)
    sp.write_text(text, encoding="utf-8", newline="\n")

# 6. Emit Wave 3 PRIMARY_PUBLIC_SOURCES CSV & EVIDENCE_INTAKE_LOG MD
exhibits_dir = REPO / "03_Evidentiary_Exhibits"
exhibits_dir.mkdir(parents=True, exist_ok=True)
csv_path = exhibits_dir / "PRIMARY_PUBLIC_SOURCES_WAVE_2026_12_30.csv"
with csv_path.open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["filename", "evidentiary_status", "http_status", "bytes", "sha256", "requested_url", "final_url", "captured_at", "error"])
    for r in harvest:
        w.writerow([
            r.get("filename", ""),
            r.get("evidentiary_status", ""),
            r.get("http_status", ""),
            r.get("bytes", ""),
            r.get("sha256", ""),
            r.get("requested_url", ""),
            r.get("final_url", ""),
            r.get("captured_at", ""),
            r.get("error", ""),
        ])

log_lines = [
    "# EVIDENCE INTAKE LOG — Wave 3 (2026-12-30 Retroactive Spine & Port Strike)",
    "",
    f"**Generated:** {datetime.now(timezone.utc).isoformat()}  ",
    "**Custodian:** GRA Automated Phase-F Public Harvester (`phase_f_harvest_wave3.py`)  ",
    "**Status Rule:** Per `CUBA_BASELINE_STANDARD.md` §4, NO web capture is marked `VERIFIED` or `AUTHENTICATED` without human custodial/counsel sign-off. Valid HTTP 200 captures carry `PUBLIC_CAPTURE_UNAUTHENTICATED`; HTTP 404 or soft-blocked items are explicitly logged below.",
    "",
    f"**Summary:** {len(ok_caps)} valid captures · {len(harvest) - len(ok_caps)} failed/soft-blocked · {len(harvest)} total attempts  ",
    f"**Valid bytes captured:** {sum(r.get('bytes', 0) for r in ok_caps.values()):,} bytes",
    "",
    "## Valid Local Captures (`PUBLIC_CAPTURE_UNAUTHENTICATED`)",
    "",
    "| File | Bytes | SHA-256 (first 16) | Source URL |",
    "| :--- | ---: | :--- | :--- |",
]
for fn, r in sorted(ok_caps.items()):
    log_lines.append(f"| `{fn}` | {r['bytes']:,} | `{r['sha256'][:16]}` | {r.get('final_url', r['requested_url'])} |")

log_lines += [
    "",
    "## Failed / Soft-Blocked Captures (Honest Gaps — Research Leads)",
    "",
    "| File | Status | HTTP | Requested URL | Note |",
    "| :--- | :--- | :---: | :--- | :--- |",
]
for r in harvest:
    if r["filename"] not in ok_caps:
        note = "Soft-block / invalid short body (1,376 chars, no Cuba text); excluded from vector evidence" if r["filename"] in SOFT_BLOCKED else r.get("error", "")
        log_lines.append(f"| `{r['filename']}` | `{r['evidentiary_status']}` | {r.get('http_status')} | {r['requested_url']} | {note} |")

(exhibits_dir / "EVIDENCE_INTAKE_LOG_WAVE_2026_12_30.md").write_text("\n".join(log_lines) + "\n", encoding="utf-8", newline="\n")

# Summary metrics
st_counts = {}
for vid in seen_new:
    st = id_to_ref[vid][1]["status"]
    st_counts[st] = st_counts.get(st, 0) + 1

print(f"WAVE 3 COMPLETE: {pre_count} -> {len(id_to_ref)} vectors (+{len(seen_new)})")
print(f"Wave 3 statuses: {st_counts}")
print(f"Bidirectional wiring: {reverse_links_added} reverse links added across {len(targets_touched)} target vectors")
print(f"Modified shards: {[p.name for p in sorted(modified_shards)]}")
