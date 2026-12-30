import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "GRA-Evidentiary-Archiver/1.0 (public-interest-research)"}

FR_DOCS = [
    ("FR_2026-02250_EO14380_Cuba_Emergency", "2026-02250"),
    ("FR_2026-03272_Cuba_Emergency_Continuation_2026", "2026-03272"),
    ("FR_2026-03832_Ending_Certain_Tariff_Actions_2026", "2026-03832"),
    ("FR_2026-09173_EO14404_Cuba_Sanctions_2026", "2026-09173"),
    ("FR_2026-17374_TWEA_Continuation_2026", "2026-17374"),
    ("FR_2026-19977_Cuba_Sanctions_Regulations_2026", "2026-19977"),
    ("FR_2026-23195_Cuba_Web_General_License_2026", "2026-23195"),
    ("FR_2026-23793_State_Sanctions_Nov23_2026", "2026-23793"),
    ("FR_2026-23898_State_Sanctions_Nov24a_2026", "2026-23898"),
    ("FR_2026-23899_State_Sanctions_Nov24b_2026", "2026-23899"),
    ("FR_2026-23902_State_Sanctions_Nov24c_2026", "2026-23902"),
    ("FR_2026-24611_Cuba_Determination_Dec04_2026", "2026-24611"),
    ("FR_2026-25224_Termination_Parole_Dec11_2026", "2026-25224"),
    ("FR_2026-25230_OFAC_Notice_Dec11_2026", "2026-25230"),
    ("FR_2025-01901_Initial_Rescissions_EO_2025", "2025-01901"),
    ("FR_2025-03103_Cuba_Emergency_Continuation_2025", "2025-03103"),
    ("FR_2025-17036_TWEA_Continuation_2025", "2025-17036"),
    ("FR_2025-23569_TIP_Determination_2025", "2025-23569"),
    ("FR_2025-23570_Entry_Restrictions_2025", "2025-23570"),
    ("FR_2026-24498_TIP_Determination_2026", "2026-24498"),
]

DIRECT_URLS = [
    ("AVALON_1823_Monroe_Doctrine.html", "https://avalon.law.yale.edu/19th_century/monroe.asp"),
    ("AVALON_1898_Treaty_of_Paris.html", "https://avalon.law.yale.edu/19th_century/sp1898.asp"),
    ("AVALON_1903_Guantanamo_Lease.html", "https://avalon.law.yale.edu/20th_century/dip_cuba001.asp"),
    ("AVALON_1903_Treaty_of_Relations_Platt.html", "https://avalon.law.yale.edu/20th_century/dip_cuba002.asp"),
    ("AVALON_1934_Treaty_of_Relations.html", "https://avalon.law.yale.edu/20th_century/dip_cuba003.asp"),
    ("FRUS_1960_Mallory_Memo_d499.html", "https://history.state.gov/historicaldocuments/frus1958-60v06/d499"),
    ("UCSB_1962_Proclamation_3447.html", "https://www.presidency.ucsb.edu/documents/proclamation-3447-embargo-all-trade-with-cuba"),
    ("CONGRESS_1996_PLAW_104_114_Helms_Burton.html", "https://www.congress.gov/104/plaws/publ114/PLAW-104publ114.htm"),
    ("FRUS_1958_60_Cuban_Oil_Context_index.html", "https://history.state.gov/historicaldocuments/frus1958-60v06"),
    ("CONGRESS_1992_PLAW_102_484_info.html", "https://www.govinfo.gov/content/pkg/STATUTE-106/html/STATUTE-106-Pg2315.htm"),
    ("NPS_Yorktown_Spanish_Connection.html", "https://www.nps.gov/articles/000/spanish-role-in-the-american-revolution.htm"),
    ("WH_2026-12-28_Fact_Sheet_Cuba_Strike.html", "https://www.whitehouse.gov/fact-sheets/2026/12/fact-sheet-president-trump-takes-decisive-action-to-eliminate-cubas-drone-and-missile-threat-to-the-american-homeland/"),
    ("UN_Press_2026-12-29_SC_10314.html", "https://press.un.org/en/2026/sc16266.doc.htm"),
    ("AVALON_1848_Polk_Message.html", "https://avalon.law.yale.edu/19th_century/polk1848.asp"),
    ("AVALON_1898_Teller_McKinley_War_Msg.html", "https://avalon.law.yale.edu/19th_century/mkinley1.asp"),
    ("GUTENBERG_1823_Adams_Nelson_Letter_ref.html", "https://history.state.gov/milestones/1801-1829/monroe"),
    ("HISTORY_STATE_GOV_1898_Spanish_American_War.html", "https://history.state.gov/milestones/1866-1898/spanish-american-war"),
    ("HISTORY_STATE_GOV_1901_Platt_Amendment.html", "https://history.state.gov/milestones/1899-1913/platt"),
    ("HISTORY_STATE_GOV_1961_Bay_of_Pigs.html", "https://history.state.gov/milestones/1961-1968/bay-of-pigs"),
    ("HISTORY_STATE_GOV_1962_Cuban_Missile_Crisis.html", "https://history.state.gov/milestones/1961-1968/cuban-missile-crisis"),
    ("HISTORY_STATE_GOV_1933_Good_Neighbor.html", "https://history.state.gov/milestones/1921-1936/good-neighbor"),
    ("FRUS_1961_63_v10_Mongoose_Index.html", "https://history.state.gov/historicaldocuments/frus1961-63v10"),
]

results = []

def save_with_sidecar(filename: str, url: str, resp: requests.Response | None, err: str | None = None):
    rec = {
        "filename": filename,
        "requested_url": url,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "custodian": "GRA Automated Phase-F Public Harvester (Antigravity Session 2026-12-30)",
        "evidentiary_status": "CAPTURE_FAILED",
    }
    if resp is not None and resp.ok:
        data = resp.content
        sha = hashlib.sha256(data).hexdigest()
        target = OUT_DIR / filename
        target.write_bytes(data)
        rec.update({
            "final_url": resp.url,
            "http_status": resp.status_code,
            "content_type": resp.headers.get("content-type", ""),
            "bytes": len(data),
            "sha256": sha,
            "evidentiary_status": "PUBLIC_CAPTURE_UNAUTHENTICATED",
            "response_headers": {k: v for k, v in resp.headers.items() if k.lower() in ("date", "etag", "last-modified", "server", "content-type", "content-length")},
        })
        (OUT_DIR / f"{filename}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    else:
        rec["http_status"] = resp.status_code if resp is not None else None
        rec["error"] = err or (f"HTTP {resp.status_code}" if resp is not None else "no response")
        (OUT_DIR / f"{filename}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    results.append(rec)

for label, docnum in FR_DOCS:
    api_url = f"https://www.federalregister.gov/api/v1/documents/{docnum}.json"
    try:
        r = requests.get(api_url, timeout=20, headers=HEADERS)
        save_with_sidecar(f"{label}.json", api_url, r)
        if r.ok:
            meta = r.json()
            body_url = meta.get("body_html_url")
            if body_url:
                rb = requests.get(body_url, timeout=25, headers=HEADERS)
                save_with_sidecar(f"{label}_body.html", body_url, rb)
    except Exception as e:
        save_with_sidecar(f"{label}.json", api_url, None, str(e))
    time.sleep(0.15)

for filename, url in DIRECT_URLS:
    try:
        r = requests.get(url, timeout=25, allow_redirects=True, headers=HEADERS)
        save_with_sidecar(filename, url, r)
    except Exception as e:
        save_with_sidecar(filename, url, None, str(e))
    time.sleep(0.15)

summary_path = OUT_DIR / "_harvest_summary.json"
summary_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

ok = [r for r in results if r["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
fail = [r for r in results if r["evidentiary_status"] != "PUBLIC_CAPTURE_UNAUTHENTICATED"]
print(f"HARVEST COMPLETE: {len(ok)} OK / {len(fail)} FAILED / {len(results)} TOTAL")
for r in fail:
    print("  FAIL:", r["filename"], r.get("http_status"), r.get("error", ""))
print("Total bytes captured:", sum(r.get("bytes", 0) for r in ok))
