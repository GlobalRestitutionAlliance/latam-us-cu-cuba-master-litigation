import hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30d"
OUT.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (compatible; GRA-Evidentiary-Archiver/1.0)"}

URLS = [
    ("AVALON_1629_Massachusetts_Bay_Charter.html", "https://avalon.law.yale.edu/17th_century/mass03.asp"),
    ("AVALON_1632_Maryland_Charter.html", "https://avalon.law.yale.edu/17th_century/ma01.asp"),
    ("AVALON_1663_Carolina_Charter.html", "https://avalon.law.yale.edu/17th_century/nc01.asp"),
    ("AVALON_1663_Rhode_Island_Charter.html", "https://avalon.law.yale.edu/17th_century/ri04.asp"),
    ("AVALON_1662_Connecticut_Charter.html", "https://avalon.law.yale.edu/17th_century/ct03.asp"),
    ("AVALON_1681_Pennsylvania_Charter.html", "https://avalon.law.yale.edu/17th_century/pa01.asp"),
    ("AVALON_1641_Mass_Body_of_Liberties.html", "https://avalon.law.yale.edu/17th_century/mass06.asp"),
    ("AVALON_1776_Continental_Assn_1774.html", "https://avalon.law.yale.edu/18th_century/contcong_10-20-74.asp"),
    ("AVALON_1841_Amistad_Supreme_Court.html", "https://avalon.law.yale.edu/19th_century/amistad.asp"),
    ("AVALON_1862_Lyons_Seward_Treaty.html", "https://avalon.law.yale.edu/19th_century/br1862.asp"),
    ("GOVINFO_1794_Slave_Trade_Act_1Stat347.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-1/pdf/STATUTE-1-Pg347.pdf"),
    ("GOVINFO_1800_Slave_Trade_Act_2Stat70.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-2/pdf/STATUTE-2-Pg70.pdf"),
    ("GOVINFO_1807_Slave_Import_Ban_2Stat426.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-2/pdf/STATUTE-2-Pg426.pdf"),
    ("GOVINFO_1818_Neutrality_Act_3Stat447.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-3/pdf/STATUTE-3-Pg447.pdf"),
    ("GOVINFO_1819_Piracy_Act_3Stat510.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-3/pdf/STATUTE-3-Pg510.pdf"),
    ("GOVINFO_1820_Piracy_Act_3Stat600.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-3/pdf/STATUTE-3-Pg600.pdf"),
    ("GOVINFO_1822_West_India_Squadron_3Stat720.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-3/pdf/STATUTE-3-Pg720.pdf"),
    ("GOVINFO_1847_Mail_Steamship_9Stat187.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-9/pdf/STATUTE-9-Pg187.pdf"),
    ("GOVINFO_1890_McKinley_Tariff_26Stat567.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-26/pdf/STATUTE-26-Pg567.pdf"),
    ("GOVINFO_1898_Declaration_of_War_30Stat364.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-30/pdf/STATUTE-30-Pg364.pdf"),
    ("GOVINFO_1930_Hawley_Smoot_46Stat590.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-46/pdf/STATUTE-46-Pg590.pdf"),
    ("GOVINFO_1919_Volstead_Act_41Stat305.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-41/pdf/STATUTE-41-Pg305.pdf"),
]

# Skip huge 100+ page statutes if timeout/size > 15MB? Cap download check cleanly via stream=True
results = []
for fn, url in URLS:
    try:
        r = requests.get(url, timeout=25, allow_redirects=True, headers=H, stream=True)
        chunks = []; total = 0; truncated = False
        for ch in r.iter_content(65536):
            chunks.append(ch); total += len(ch)
            if total > 12_000_000:
                truncated = True; break
        data = b"".join(chunks)
        r.close()
        ctype = (r.headers.get("content-type") or "").lower()
        ok = r.ok and (not truncated) and len(data) >= 512 and (not fn.endswith(".pdf") or data[:5] == b"%PDF-")
        rec = {
            "filename": fn, "requested_url": url, "final_url": r.url,
            "http_status": r.status_code, "content_type": ctype, "bytes": len(data),
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "custodian": "GRA Phase-F Wave 5 (2026-12-30)",
            "evidentiary_status": "PUBLIC_CAPTURE_UNAUTHENTICATED" if ok else ("CAPTURE_SKIPPED_OVER_12MB" if truncated else "CAPTURE_FAILED"),
        }
        if ok:
            rec["sha256"] = hashlib.sha256(data).hexdigest()
            (OUT / fn).write_bytes(data)
        (OUT / f"{fn}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
        results.append(rec)
    except Exception as e:
        rec = {"filename": fn, "requested_url": url, "evidentiary_status": "CAPTURE_FAILED", "error": str(e)}
        (OUT / f"{fn}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
        results.append(rec)
    time.sleep(0.1)

(OUT / "_harvest_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
ok = [r for r in results if r["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
fail = [r for r in results if r["evidentiary_status"] != "PUBLIC_CAPTURE_UNAUTHENTICATED"]
print(f"WAVE 5 HARVEST: {len(ok)} OK / {len(fail)} FAIL-SKIP / {len(results)} TOTAL | bytes={sum(r.get('bytes',0) for r in ok):,}")
for r in ok: print(f"  OK  {r['filename']:50s} {r['bytes']:9,d} B  {r['sha256'][:12]}")
for r in fail: print(f"  ERR {r['filename']:50s} {r['evidentiary_status']} {r.get('http_status')}")
