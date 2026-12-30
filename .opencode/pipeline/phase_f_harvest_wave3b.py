import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
import requests

REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30b"
OUT_DIR.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; GRA-Evidentiary-Archiver/1.0)"}

# Dynamic Federal Register queries for historical Cuba executive docs (2017 NSPM-5, 2021 SSOT, 1996 Proc 6867)
FR_SEARCHES = [
    ("FR_2017_NSPM5", "https://www.federalregister.gov/api/v1/documents.json?conditions[term]=%22National+Security+Presidential+Memorandum%22+Cuba&conditions[publication_date][year]=2017&per_page=3"),
    ("FR_2021_SSOT", "https://www.federalregister.gov/api/v1/documents.json?conditions[term]=%22State+Sponsor+of+Terrorism%22+Cuba&conditions[publication_date][year]=2021&per_page=3"),
    ("FR_1996_PROC6867", "https://www.federalregister.gov/api/v1/documents.json?conditions[term]=6867+Cuba&conditions[publication_date][year]=1996&per_page=3"),
]

DIRECT_URLS = [
    # 2026 Landmark Supreme Court Slip / Official Preliminary Print PDFs
    ("SCOTUS_2026-02-20_Learning_Resources_v_Trump_607US229.pdf", "https://www.supremecourt.gov/opinions/25pdf/607us2r12_8nj9.pdf"),
    ("SCOTUS_2026-05-21_Havana_Docks_v_Royal_Caribbean_608US235.pdf", "https://www.supremecourt.gov/opinions/25pdf/608us1r33_fcgj.pdf"),
    # UN Official Document System (check exact PDF/HTML availability)
    ("UN_S_2026_1040_Cuba_Letter.pdf", "https://documents.un.org/api/symbol/access?j=S/2026/1040&t=pdf&l=E"),
    ("UN_S_PV_10314_Emergency_Meeting.pdf", "https://documents.un.org/api/symbol/access?j=S/PV.10314&t=pdf&l=E"),
    ("UN_GA_Res_47_19_1992_Embargo.pdf", "https://documents.un.org/api/symbol/access?j=A/RES/47/19&t=pdf&l=E"),
    ("UN_GA_Res_3314_1974_Aggression.pdf", "https://documents.un.org/api/symbol/access?j=A/RES/3314(XXIX)&t=pdf&l=E"),
    ("UN_GA_Res_1514_1960_Decolonization.pdf", "https://documents.un.org/api/symbol/access?j=A/RES/1514(XV)&t=pdf&l=E"),
    ("UN_GA_Res_2625_1970_Friendly_Relations.pdf", "https://documents.un.org/api/symbol/access?j=A/RES/2625(XXV)&t=pdf&l=E"),
    # Yale Avalon Project Treaties (1763, 1795, 1819, 1901 Platt, 1903 Reciprocity)
    ("AVALON_1763_Treaty_of_Paris.html", "https://avalon.law.yale.edu/18th_century/paris763.asp"),
    ("AVALON_1795_Pinckney_Treaty.html", "https://avalon.law.yale.edu/18th_century/sp1795.asp"),
    ("AVALON_1819_Adams_Onis_Treaty.html", "https://avalon.law.yale.edu/19th_century/sp1819.asp"),
    # U.S. National Archives Milestones (Platt Amendment 1901/1903)
    ("NARA_Milestone_Platt_Amendment_1903.html", "https://www.archives.gov/milestone-documents/platt-amendment"),
    # GovInfo Statutes at Large PDFs / HTML
    ("GOVINFO_1966_PLAW_89_732_Cuban_Adjustment_Act.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-80/pdf/STATUTE-80-Pg1161.pdf"),
    ("GOVINFO_1973_PLAW_93_148_War_Powers_Resolution.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-87/pdf/STATUTE-87-Pg555.pdf"),
    ("GOVINFO_2000_PLAW_106_387_TSRA_Title_IX.htm", "https://www.govinfo.gov/content/pkg/PLAW-106publ387/html/PLAW-106publ387.htm"),
    ("GOVINFO_1962_Proc_3447_27FR1085_ref.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-76/pdf/STATUTE-76-Pg1443.pdf"),
    ("GOVINFO_1934_Treaty_of_Relations_48Stat1682.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-48/pdf/STATUTE-48-Pg1682.pdf"),
    ("GOVINFO_1934_Jones_Costigan_48Stat670.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-48/pdf/STATUTE-48-Pg670.pdf"),
    ("GOVINFO_1903_Reciprocity_33Stat2136.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-33/pdf/STATUTE-33-Pg2136.pdf"),
    ("GOVINFO_1901_Platt_Amendment_31Stat895.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-31/pdf/STATUTE-31-Pg895.pdf"),
    ("GOVINFO_1899_Foraker_Amendment_30Stat1064.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-30/pdf/STATUTE-30-Pg1064.pdf"),
    ("GOVINFO_1898_Teller_Amendment_30Stat738.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-30/pdf/STATUTE-30-Pg738.pdf"),
    ("GOVINFO_1811_Secret_Act_3Stat471.pdf", "https://www.govinfo.gov/content/pkg/STATUTE-3/pdf/STATUTE-3-Pg471.pdf"),
    # Founders Online (Jefferson -> Madison 1809 & Jefferson -> Monroe 1823)
    ("FOUNDERS_1809-04-27_Jefferson_to_Madison.html", "https://founders.archives.gov/documents/Jefferson/03-01-02-0140"),
    ("FOUNDERS_1823-10-24_Jefferson_to_Monroe.html", "https://founders.archives.gov/documents/Jefferson/98-01-02-3832"),
    # National Security Archive (Operation Northwoods, March 13, 1962)
    ("NSARCHIVE_1962_Operation_Northwoods_Briefing.html", "https://nsarchive2.gwu.edu/news/20010430/"),
    # U.S. Supreme Court historical opinion text (Pearcy v. Stranahan 205 U.S. 257)
    ("JUSTIA_1907_Pearcy_v_Stranahan_205US257.html", "https://supreme.justia.com/cases/federal/us/205/257/"),
    # ILC ARSIWA 2001 official UN PDF
    ("UN_ILC_ARSIWA_2001.pdf", "https://legal.un.org/ilc/texts/instruments/english/draft_articles/9_6_2001.pdf"),
    # ICJ Nicaragua v. United States (1986) official ICJ PDF summary/case page
    ("ICJ_1986_Nicaragua_v_US_case_page.html", "https://www.icj-cij.org/case/70"),
    # Security Council Report Dec 2026 Cuba brief
    ("SCR_2026-12_Emergency_Cuba_Meeting.html", "https://www.securitycouncilreport.org/whatsinblue/"),
]

results = []

def save(fn: str, url: str, resp: requests.Response | None, err: str | None = None):
    rec = {
        "filename": fn,
        "requested_url": url,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "custodian": "GRA Automated Phase-F Public Harvester Wave 3B (2026-12-30)",
        "evidentiary_status": "CAPTURE_FAILED",
    }
    if resp is not None and resp.ok and len(resp.content) >= 512:
        ctype = (resp.headers.get("content-type") or "").lower()
        # Reject PDF requests that actually returned short HTML error pages
        if fn.endswith(".pdf") and not (resp.content[:5] == b"%PDF-" or "pdf" in ctype):
            rec["http_status"] = resp.status_code
            rec["bytes"] = len(resp.content)
            rec["content_type"] = ctype
            rec["error"] = f"Soft-fail: expected PDF, got {ctype} ({len(resp.content)} B)"
            rec["evidentiary_status"] = "CAPTURE_SOFT_BLOCKED_OR_INVALID"
        else:
            data = resp.content
            sha = hashlib.sha256(data).hexdigest()
            (OUT_DIR / fn).write_bytes(data)
            rec.update({
                "final_url": resp.url,
                "http_status": resp.status_code,
                "content_type": ctype,
                "bytes": len(data),
                "sha256": sha,
                "evidentiary_status": "PUBLIC_CAPTURE_UNAUTHENTICATED",
                "response_headers": {k: v for k, v in resp.headers.items() if k.lower() in ("date", "etag", "last-modified", "server", "content-type", "content-length")},
            })
    else:
        rec["http_status"] = resp.status_code if resp is not None else None
        rec["bytes"] = len(resp.content) if resp is not None else 0
        rec["error"] = err or (f"HTTP {resp.status_code} ({len(resp.content)} B)" if resp is not None else "no response")
    (OUT_DIR / f"{fn}.meta.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
    results.append(rec)

for label, url in FR_SEARCHES:
    try:
        r = requests.get(url, timeout=20, headers=HEADERS)
        if r.ok:
            res = r.json().get("results", [])
            save(f"{label}_search.json", url, r)
            for it in res[:1]:
                dn = it.get("document_number")
                if dn:
                    du = f"https://www.federalregister.gov/api/v1/documents/{dn}.json"
                    rd = requests.get(du, timeout=20, headers=HEADERS)
                    save(f"{label}_{dn}.json", du, rd)
        else:
            save(f"{label}_search.json", url, r)
    except Exception as e:
        save(f"{label}_search.json", url, None, str(e))
    time.sleep(0.15)

for fn, url in DIRECT_URLS:
    try:
        r = requests.get(url, timeout=30, allow_redirects=True, headers=HEADERS)
        save(fn, url, r)
    except Exception as e:
        save(fn, url, None, str(e))
    time.sleep(0.15)

(OUT_DIR / "_harvest_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
ok = [r for r in results if r["evidentiary_status"] == "PUBLIC_CAPTURE_UNAUTHENTICATED"]
fail = [r for r in results if r["evidentiary_status"] != "PUBLIC_CAPTURE_UNAUTHENTICATED"]
print(f"WAVE 3B HARVEST COMPLETE: {len(ok)} OK / {len(fail)} FAILED / {len(results)} TOTAL")
print(f"Total bytes captured: {sum(r.get('bytes',0) for r in ok):,}")
for r in ok:
    print(f"  OK  {r['filename']:60s} {r['bytes']:9,d} B  {r['sha256'][:12]}")
for r in fail:
    print(f"  ERR {r['filename']:60s} {r.get('http_status')}  {r.get('error','')}")
