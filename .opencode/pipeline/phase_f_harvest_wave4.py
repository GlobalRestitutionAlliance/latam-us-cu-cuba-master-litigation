import hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30c"
OUT.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (compatible; GRA-Evidentiary-Archiver/1.0)"}

URLS = [
    ("AVALON_1584_Raleigh_Charter.html", "https://avalon.law.yale.edu/16th_century/raleigh.asp"),
    ("AVALON_1606_First_Virginia_Charter.html", "https://avalon.law.yale.edu/17th_century/va01.asp"),
    ("AVALON_1609_Second_Virginia_Charter.html", "https://avalon.law.yale.edu/17th_century/va02.asp"),
    ("AVALON_1612_Third_Virginia_Charter.html", "https://avalon.law.yale.edu/17th_century/va03.asp"),
    ("AVALON_1606_Instructions_Virginia_Co.html", "https://avalon.law.yale.edu/17th_century/va04.asp"),
    ("AVALON_1651_Navigation_Act_ref.html", "https://avalon.law.yale.edu/17th_century/nav1651.asp"),
    ("AVALON_1733_Molasses_Act_ref.html", "https://avalon.law.yale.edu/18th_century/molasses_act_1733.asp"),
    ("AVALON_1764_Sugar_Act.html", "https://avalon.law.yale.edu/18th_century/sugar_act_1764.asp"),
    ("AVALON_1713_Asiento_Treaty_Utrecht.html", "https://avalon.law.yale.edu/18th_century/asiento.asp"),
    ("AVALON_1670_Treaty_of_Madrid.html", "https://avalon.law.yale.edu/17th_century/madrid1670.asp"),
    ("AVALON_1604_Treaty_of_London.html", "https://avalon.law.yale.edu/17th_century/london1604.asp"),
    ("AVALON_1621_Dutch_West_India_Co_Charter.html", "https://avalon.law.yale.edu/17th_century/westind.asp"),
    ("AVALON_1620_Mayflower_Compact_ctx.html", "https://avalon.law.yale.edu/17th_century/mayflower.asp"),
    ("AVALON_1776_Declaration_ref.html", "https://avalon.law.yale.edu/18th_century/declare.asp"),
    ("NPS_Fort_Raleigh_Drake_1586.html", "https://www.nps.gov/fora/learn/historyculture/sir-francis-drake.htm"),
    ("NPS_Jamestown_Christopher_Newport.html", "https://www.nps.gov/jame/learn/historyculture/a-short-history-of-jamestown.htm"),
    ("LOC_Drake_1585_1586_Collection.html", "https://www.loc.gov/collections/sir-francis-drake/about-this-collection/"),
    ("BRITANNICA_Asiento_1713.html", "https://www.britannica.com/topic/Asiento-de-Negros"),
    ("WIKI_Christopher_Newport.html", "https://en.wikipedia.org/wiki/Christopher_Newport"),
    ("WIKI_War_of_Jenkins_Ear.html", "https://en.wikipedia.org/wiki/War_of_Jenkins%27_Ear"),
    ("WIKI_DeWolf_family.html", "https://en.wikipedia.org/wiki/DeWolf_family"),
    ("USASPENDING_F35_ctx_api.json", "https://api.usaspending.gov/api/v2/autocomplete/funding_agency/"),
]

# Also check USAspending public contractor summary (Lockheed Martin / General Dynamics NASSCO / Boeing) - read-only public API!
def fetch_usaspending():
    out = []
    for name in ["LOCKHEED MARTIN", "GENERAL DYNAMICS", "BOEING", "NORTHROP GRUMMAN", "RTX", "WOODWARD"]:
        try:
            r = requests.post(
                "https://api.usaspending.gov/api/v2/search/spending_by_award/",
                json={
                    "fields": ["Award ID", "Recipient Name", "Award Amount", "Awarding Agency", "Awarding Sub Agency", "Start Date", "Description"],
                    "filters": {
                        "recipient_search_text": [name],
                        "time_period": [{"start_date": "2025-10-01", "end_date": "2026-12-30"}],
                        "award_type_codes": ["A", "B", "C", "D"],
                        "agencies": [{"type": "awarding", "tier": "toptier", "name": "Department of Defense"}],
                    },
                    "limit": 5, "page": 1, "sort": "Award Amount", "order": "desc",
                },
                timeout=20, headers={"User-Agent": "GRA-Evidentiary-Archiver/1.0", "Content-Type": "application/json"}
            )
            fn = f"USASPENDING_DoD_{name.replace(' ', '_')}_FY26.json"
            ok = r.ok and len(r.content) > 100
            rec = {"filename": fn, "requested_url": "https://api.usaspending.gov/api/v2/search/spending_by_award/", "http_status": r.status_code, "bytes": len(r.content), "captured_at": datetime.now(timezone.utc).isoformat(), "custodian": "GRA Phase-F Wave 4 (2026-12-30)", "evidentiary_status": "PUBLIC_CAPTURE_UNAUTHENTICATED" if ok else "CAPTURE_FAILED", "query_recipient": name}
            if ok:
                rec["sha256"] = hashlib.sha256(r.content).hexdigest()
                (OUT / fn).write_bytes(r.content)
            (OUT / f"{fn}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
            out.append(rec)
        except Exception as e:
            out.append({"filename": f"USASPENDING_DoD_{name}.json", "evidentiary_status": "CAPTURE_FAILED", "error": str(e)})
    return out

results = []
for fn, url in URLS:
    try:
        r = requests.get(url, timeout=20, allow_redirects=True, headers=H)
        ok = r.ok and len(r.content) >= 512 and "page not found" not in r.text[:2000].lower()
        rec = {"filename": fn, "requested_url": url, "final_url": r.url, "http_status": r.status_code, "content_type": (r.headers.get("content-type") or "").lower(), "bytes": len(r.content), "captured_at": datetime.now(timezone.utc).isoformat(), "custodian": "GRA Phase-F Wave 4 (2026-12-30)", "evidentiary_status": "PUBLIC_CAPTURE_UNAUTHENTICATED" if ok else "CAPTURE_FAILED"}
        if ok:
            rec["sha256"] = hashlib.sha256(r.content).hexdigest()
            (OUT / fn).write_bytes(r.content)
        (OUT / f"{fn}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
        results.append(rec)
    except Exception as e:
        results.append({"filename": fn, "requested_url": url, "evidentiary_status": "CAPTURE_FAILED", "error": str(e)})
        (OUT / f"{fn}.meta.json").write_text(json.dumps(results[-1], indent=2), encoding="utf-8")
    time.sleep(0.1)

results.extend(fetch_usaspending())
(OUT / "_harvest_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
ok = [r for r in results if r["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
fail = [r for r in results if r["evidentiary_status"] != "PUBLIC_CAPTURE_UNAUTHENTICATED"]
print(f"WAVE 4 HARVEST: {len(ok)} OK / {len(fail)} FAILED / {len(results)} TOTAL | bytes={sum(r.get('bytes',0) for r in ok):,}")
for r in ok: print(f"  OK  {r['filename']:50s} {r['bytes']:8,d} B  {r['sha256'][:12]}")
for r in fail: print(f"  ERR {r['filename']:50s} {r.get('http_status')} {r.get('error','')}")
