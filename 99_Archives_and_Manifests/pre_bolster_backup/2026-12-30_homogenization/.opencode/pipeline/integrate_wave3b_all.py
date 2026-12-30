import csv
import hashlib
import json
import re
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import yaml

REPO = Path(r"W:\Legal\LATIN_AMERICA\US_CU_CUBA")
SHARD_DIR = REPO / ".antigravity" / "knowledge" / "vector-index"
LEDGER_B = REPO / "03_Evidentiary_Exhibits" / "Immutable_Ledger" / "wave_2026_12_30b"
KB_DIR = REPO / "00_Master_Knowledge_Base"
EXH_DIR = REPO / "03_Evidentiary_Exhibits"
BAK_DIR = REPO / "99_Archives_and_Manifests" / "pre_bolster_backup" / "wave_2026_12_30"

def vhash(v: dict) -> str:
    return hashlib.sha256("|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k]).encode("utf-8")).hexdigest()

# 1. Inspect Wave 3B captures and exclude SPA shells / invalid bodies
ok_b = {}
all_b_meta = []
for mf in sorted(LEDGER_B.glob("*.meta.json")):
    m = json.loads(mf.read_text(encoding="utf-8"))
    fn = m["filename"]
    if m.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED":
        fp = LEDGER_B / fn
        if fn in ("UN_S_2026_1040_docs_portal.html", "UN_S_PV_10314_docs_portal.html"):
            txt = fp.read_text(encoding="utf-8", errors="replace")
            if "s/2026/1040" not in txt.lower() and "10314" not in txt.lower() and len(txt) < 10000:
                m["evidentiary_status"] = "CAPTURE_SPA_SHELL_EXCLUDED"
                mf.write_text(json.dumps(m, indent=2), encoding="utf-8")
        elif fn == "UN_ILC_ARSIWA_2001_html.html":
            raw = fp.read_bytes()
            if raw[:5] != b"%PDF-":
                m["evidentiary_status"] = "CAPTURE_NON_PDF_CHECK_NEEDED"
                mf.write_text(json.dumps(m, indent=2), encoding="utf-8")
    all_b_meta.append(m)
    if m.get("evidentiary_status") == "PUBLIC_CAPTURE_UNAUTHENTICATED":
        ok_b[fn] = m

print(f"Wave 3B valid captures after content validation: {len(ok_b)}")

# Write Wave 3B intake log & CSV
with (EXH_DIR / "PRIMARY_PUBLIC_SOURCES_WAVE_2026_12_30B.csv").open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["filename", "evidentiary_status", "http_status", "bytes", "sha256", "requested_url", "final_url", "error"])
    for m in all_b_meta:
        w.writerow([m.get("filename",""), m.get("evidentiary_status",""), m.get("http_status",""), m.get("bytes",""), m.get("sha256",""), m.get("requested_url",""), m.get("final_url",""), m.get("error","")])

lines_b = [
    "# EVIDENCE INTAKE LOG — Wave 3B (SCOTUS 2026 PDFs, CourtListener, GovInfo, Avalon, NARA, NSArchive)",
    "",
    f"**Generated:** {datetime.now(timezone.utc).isoformat()}  ",
    f"**Valid Captures (`PUBLIC_CAPTURE_UNAUTHENTICATED`):** {len(ok_b)} · **Failed / Excluded / SPA-Shell:** {len(all_b_meta)-len(ok_b)} · **Total:** {len(all_b_meta)}",
    "",
    "| File | Bytes | SHA-256 (16) | Source URL |",
    "| :--- | ---: | :--- | :--- |",
]
for fn, m in sorted(ok_b.items()):
    lines_b.append(f"| `{fn}` | {m['bytes']:,} | `{m['sha256'][:16]}` | {m.get('final_url', m['requested_url'])} |")
lines_b += ["", "## Failed / Excluded / Retry Leads", "", "| File | Status | HTTP | Note / URL |", "| :--- | :--- | :---: | :--- |"]
for m in all_b_meta:
    if m["filename"] not in ok_b:
        lines_b.append(f"| `{m['filename']}` | `{m.get('evidentiary_status')}` | {m.get('http_status')} | {m.get('error','')} {m.get('requested_url','')} |")
(EXH_DIR / "EVIDENCE_INTAKE_LOG_WAVE_2026_12_30B.md").write_text("\n".join(lines_b) + "\n", encoding="utf-8", newline="\n")

# 2. Load all shards
shard_paths = sorted(SHARD_DIR.glob("*.yaml"))
shards_data = {}
id_to_ref = {}
for sp in shard_paths:
    d = yaml.safe_load(sp.read_text(encoding="utf-8"))
    shards_data[sp] = d
    for v in d["vector_index"]["vectors"]:
        id_to_ref[str(v["vector_id"]).zfill(4)] = (sp, v)

# 3. Map existing Wave 3 PENDING_PRIMARY_SOURCE vectors to newly captured Wave 3B artifacts
UPGRADE_MAP = {
    "1907": ["GOVINFO_1973_PLAW_93_148_War_Powers_Resolution.pdf"],
    "1921": ["SCOTUS_2026-02-20_Learning_Resources_v_Trump_607US229.pdf"],
    "1929": ["FR_2021_SSOT_2021-01416.json", "FR_2021_SSOT_2021-01416_body.html"],
    "1930": ["FR_2017_NSPM5_2017-24447.json", "FR_2017_NSPM5_2017-24447_body.html"],
    "1931": ["GOVINFO_2000_PLAW_106_387_TSRA_Title_IX.htm"],
    "1934": ["GOVINFO_1966_PLAW_89_732_Cuban_Adjustment_Act.pdf"],
    "1936": ["GOVINFO_1962_Proc_3447_27FR1085_ref.pdf"],
    "1937": ["NSARCHIVE_1962_Operation_Northwoods_Briefing.html"],
    "1940": ["GOVINFO_1934_Treaty_of_Relations_48Stat1682.pdf"],
    "1941": ["GOVINFO_1934_Jones_Costigan_48Stat670.pdf"],
    "1943": ["GOVINFO_1925_Hay_Quesada_44Stat1997.pdf"],
    "1949": ["GOVINFO_1903_Reciprocity_33Stat2136.pdf"],
    "1950": ["GOVINFO_1903_Treaty_Relations_33Stat2248.pdf"],
    "1951": ["NARA_Milestone_Platt_Amendment_1903.html", "GOVINFO_1901_Platt_Amendment_31Stat895.pdf"],
    "1953": ["GOVINFO_1899_Foraker_Amendment_30Stat1064.pdf"],
    "1954": ["GOVINFO_1898_Teller_Amendment_30Stat738.pdf"],
    "1964": ["AVALON_1819_Adams_Onis_Treaty.html"],
    "1965": ["GOVINFO_1811_Secret_Act_3Stat471.pdf"],
    "1967": ["AVALON_1795_Pinckney_Treaty.html"],
    "1970": ["AVALON_1763_Treaty_of_Paris.html"],
    "1976": ["FR_2021_SSOT_2021-01416.json", "FR_2017_NSPM5_2017-24447.json"],
    "1977": ["GOVINFO_1903_Treaty_Relations_33Stat2248.pdf", "GOVINFO_1934_Treaty_of_Relations_48Stat1682.pdf"],
    "1980": ["UN_GA_Res_3314_1974_legal.pdf", "ICJ_1986_Nicaragua_v_US_case_page.html"],
}

# Add verified CourtListener Pearcy v. Stranahan link to 1943 & M/T Skipper to 1918
modified_shards = set()
upgraded_cnt = 0
for vid, fns in UPGRADE_MAP.items():
    hits = [ok_b[fn] for fn in fns if fn in ok_b]
    if not hits:
        continue
    sp, v = id_to_ref[vid]
    corrob = list(v.get("corroborating_sources") or [])
    for h in hits:
        entry = f"Local capture (Wave 3B): 03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30b/{h['filename']} (sha256:{h['sha256']})"
        if entry not in corrob:
            corrob.append(entry)
    if vid == "1943":
        corrob.append("CourtListener verified: Pearcy v. Stranahan, 205 U.S. 257 (1907), https://www.courtlistener.com/opinion/96640/pearcy-v-stranahan/")
    if vid == "1921":
        v["description"] = v["description"].replace(
            "(note: verify concurrent Feb 20, 2026 Supreme Court/litigation context via CourtListener — PENDING_PRIMARY_SOURCE)",
            "(VERIFIED via CourtListener: Learning Resources, Inc. v. Trump, 607 U.S. 229, 146 S. Ct. 628 (Feb. 20, 2026) — struck down IEEPA tariffs 6-3; see Vector 1981)"
        )
    v["corroborating_sources"] = corrob
    if v["status"] == "PENDING_PRIMARY_SOURCE":
        v["status"] = "PUBLIC_CAPTURE_UNAUTHENTICATED"
        upgraded_cnt += 1
    cap_desc = "; ".join(f"{h['filename']} (sha256:{h['sha256'][:12]})" for h in hits[:3])
    v["verification_authority"] = f"Phase-F Wave 3/3B capture ({cap_desc}) — PUBLIC_CAPTURE_UNAUTHENTICATED; counsel verification required (Phase H)"
    v["sha256_hash"] = vhash(v)
    modified_shards.add(sp)

# Also enrich 1918 (M/T Skipper CourtListener docket) and 1906 (SCR capture) without mislabeling status
sp18, v18 = id_to_ref["1918"]
c18 = list(v18.get("corroborating_sources") or [])
skip_ref = "CourtListener RECAP verified: United States v. Motor Tanker Skipper, No. 1:26-cv-00697-CJN (D.D.C. dismissed w/o prejudice Dec. 4, 2026, Doc. 74), https://www.courtlistener.com/docket/72338658/"
if skip_ref not in c18:
    c18.append(skip_ref)
v18["corroborating_sources"] = c18
v18["sha256_hash"] = vhash(v18)
modified_shards.add(sp18)

# 4. Append 4 NEW LANDMARK 2026 JUDICIAL VECTORS (1981–1984)
target_sp = SHARD_DIR / "vectors-1806-2000.yaml"
target_vs = shards_data[target_sp]["vector_index"]["vectors"]

NEW_JUDICIAL = [
    {
        "vector_id": "1981",
        "vector_name": "SCOTUS Landmark — Learning Resources, Inc. v. Trump, 607 U.S. 229 (Feb. 20, 2026): IEEPA Does Not Authorize Tariffs",
        "historical_date": "2026-02-20",
        "era": "2025–2026 Trump Escalation & Fuel Blockade Era",
        "category": "Judicial Precedents & Emergency-Powers Limits",
        "description": (
            "SUPREME COURT RULING (Feb. 20, 2026, 6–3, Roberts, C.J.; consolidated with Trump v. V.O.S. Selections, Inc., No. 25-250): "
            "Held that the International Emergency Economic Powers Act (IEEPA, 50 U.S.C. § 1702(a)(1)(B)) authority to 'regulate ... "
            "importation' does NOT authorize the President to impose tariffs. Concurrences: Gorsuch, Barrett, Kagan (joined by Sotomayor "
            "& Jackson), Jackson; Dissents: Kavanaugh (joined by Thomas & Alito), Thomas. DIRECT CUBA IMPACT: Hours later on Feb. 20, 2026, "
            "President Trump signed E.O. 14389 (91 FR 9437, Vector 1921) terminating E.O. 14380's Cuba oil-supplier additional ad valorem "
            "duties WHILE expressly preserving the underlying Cuba national emergency — directly precipitating the pivot to E.O. 14404 "
            "non-tariff blocking sanctions (31 C.F.R. pt. 516, Vector 1920), maritime tanker interdictions (1918), and Dec. 28 airstrikes "
            "(1910). ACTORS: Supreme Court of the United States, Chief Justice John Roberts, Learning Resources Inc., 12 States, "
            "Solicitor General D. John Sauer, Neal Katyal, Pratik Shah, U.S. Court of International Trade. MONEY TRAIL: Exposed billions "
            "in IEEPA-collected duties to CIT refund litigation; halted tariff collection on third-country Cuba oil suppliers. "
            "MOTIVE & QUID-PRO-QUO: Constitutional Article I taxing-power boundary checking emergency executive delegation. "
            "WHO PROFITED / WHO LOST: Importers & third-country states relieved of IEEPA duties; establishes major statutory-limits "
            "precedent for challenging overbroad E.O. 14404 secondary penalties in federal court (Draft 01, Count I)."
        ),
        "primary_source": "Learning Resources, Inc. v. Trump, 607 U.S. 229, 146 S. Ct. 628 (2026) (No. 24-1287) — local SCOTUS preliminary print PDF",
        "corroborating_sources": [
            "CourtListener: https://www.courtlistener.com/opinion/11454513/learning-resources-inc-v-trump/",
            f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30b/SCOTUS_2026-02-20_Learning_Resources_v_Trump_607US229.pdf (sha256:{ok_b['SCOTUS_2026-02-20_Learning_Resources_v_Trump_607US229.pdf']['sha256']})",
        ],
        "bluebook_citation": "Learning Res., Inc. v. Trump, 607 U.S. 229, 146 S. Ct. 628 (2026)",
        "fre_admissibility": "201 (published U.S. Supreme Court opinion)",
        "linked_vectors": ["1920", "1921", "1923", "1976", "1980"],
        "status": "PUBLIC_CAPTURE_UNAUTHENTICATED",
        "cap_name": "SCOTUS_2026-02-20_Learning_Resources_v_Trump_607US229.pdf",
    },
    {
        "vector_id": "1982",
        "vector_name": "SCOTUS Landmark — Exxon Mobil Corp. v. Corporación CIMEX, S.A. (Cuba), 609 U.S. 108 (June 23, 2026): Helms-Burton Abrogates FSIA Immunity",
        "historical_date": "2026-06-23",
        "era": "Helms-Burton Extraterritorial Sanctions & Modern Takings Era",
        "category": "Judicial Precedents & Sovereign Immunity",
        "description": (
            "SUPREME COURT RULING (June 23, 2026, 6–3, Kavanaugh, J.; Kagan, J. dissenting joined by Sotomayor & Jackson, JJ.; "
            "No. 24-699, rev'g 111 F.4th 12 (D.C. Cir.)): Held that Title III of the Helms-Burton Act (22 U.S.C. § 6082(a)(1)(A), "
            "defining 'person' to include 'any agency or instrumentality of a foreign state,' § 6023(11), and invoking § 1331 not "
            "FSIA § 1330) ITSELF abrogates the sovereign immunity of Cuban agencies and instrumentalities (e.g., CIMEX, CUPET) — "
            "plaintiffs do NOT need to separately satisfy an FSIA exception under 28 U.S.C. § 1605! NOTE ON REPO CONFLICT TRACK: "
            "Supersedes legacy FSIA-expropriation pleadings assuming separate § 1605(a)(3) proof; dramatically raises litigation "
            "exposure for Cuban state enterprises (Title III track) — NOT the anti-force decolonization track! Also note Sullivan & "
            "Cromwell LLP (Jeffrey B. Wall, Morgan L. Ratner — same historical law firm lineage as Vector 1974!) represented petitioner "
            "Exxon Mobil! ACTORS: Supreme Court, Justice Brett Kavanaugh, Exxon Mobil Corp. (Standard Oil/Esso successor, Vector 1973), "
            "Corporación CIMEX S.A., CUPET, Sullivan & Cromwell LLP, Rabinowitz Boudin (respondents). MONEY TRAIL: Exxon sought "
            ">$1B for confiscated refinery/terminals/100+ stations; unlocks Title III suits against Cuban state entities whenever "
            "suspension lapses. MOTIVE & QUID-PRO-QUO: Clarifying Congress's 1996 statutory design vs. FSIA exclusivity (28 U.S.C. "
            "§ 1604). WHO PROFITED / WHO LOST: Major win for U.S. Title III corporate claimants; sharp sovereign-immunity loss for "
            "Cuban state instrumentalities (CUPET, CIMEX)."
        ),
        "primary_source": "Exxon Mobil Corp. v. Corporación Cimex, S.A. (Cuba), 609 U.S. 108, 146 S. Ct. 1909 (2026) (No. 24-699) — local SCOTUS preliminary print PDF",
        "corroborating_sources": [
            "CourtListener: https://www.courtlistener.com/opinion/11454466/exxon-mobil-corp-v-corporacion-cimex-s-a-cuba/",
            f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30b/SCOTUS_2026-06-23_Exxon_Mobil_v_CIMEX_609US108.pdf (sha256:{ok_b['SCOTUS_2026-06-23_Exxon_Mobil_v_CIMEX_609US108.pdf']['sha256']})",
        ],
        "bluebook_citation": "Exxon Mobil Corp. v. Corporación Cimex, S.A., 609 U.S. 108, 146 S. Ct. 1909 (2026)",
        "fre_admissibility": "201 (published U.S. Supreme Court opinion)",
        "linked_vectors": ["1918", "1932", "1939", "1973", "1974", "1983", "1877", "1879"],
        "status": "PUBLIC_CAPTURE_UNAUTHENTICATED",
        "cap_name": "SCOTUS_2026-06-23_Exxon_Mobil_v_CIMEX_609US108.pdf",
    },
    {
        "vector_id": "1983",
        "vector_name": "SCOTUS Landmark — Havana Docks Corp. v. Royal Caribbean Cruises, Ltd., 608 U.S. 235 (May 21, 2026): 'Tainted Property' Title III Holding",
        "historical_date": "2026-05-21",
        "era": "Helms-Burton Extraterritorial Sanctions & Modern Takings Era",
        "category": "Judicial Precedents & Title III Trafficking",
        "description": (
            "SUPREME COURT RULING (May 21, 2026, 8–1, Thomas, J.; Sotomayor, J. concurring joined by Kavanaugh, J.; Kagan, J. dissenting; "
            "No. 24-983, rev'g 119 F.4th 1276/1287 (11th Cir.)): Held that under Helms-Burton Title III, 'property which was confiscated' "
            "refers to the PHYSICAL property itself (Port of Havana docks) — NOT merely the plaintiff's time-limited 1928–2004 "
            "concession! Therefore, Havana Docks (holding ~$9M FCSC-certified claim + 6% interest) could sue Royal Caribbean, Carnival, "
            "Norwegian, and MSC Cruises for 2016–2019 dock usage even though its lease would have expired in 2004. ERRATA UPDATE: "
            "Legacy README.md still cites outdated Eleventh Circuit `104 F.4th 1243 (11th Cir. 2024)` — MUST update README reference "
            "to `608 U.S. 235 (2026)`! Note Sotomayor concurrence warning on potentially unlimited damages/multiple recovery on remand. "
            "ACTORS: Supreme Court, Justice Clarence Thomas, Havana Docks Corp., Royal Caribbean, Carnival, Norwegian, MSC Cruises, "
            "U.S. Solicitor General (amicus supporting petitioner), Port of Havana. MONEY TRAIL: S.D. Fla. entered >$100M judgments "
            "against each cruise line (total >$400M+ on a ~$9M 1960 certified claim — remanded for remaining defenses!). "
            "MOTIVE & QUID-PRO-QUO: Deterrence of commercial tourism/port activity in Cuba via perpetual 'tainted property' liability. "
            "WHO PROFITED / WHO LOST: Massive windfall leverage for Title III claimants; chills foreign commercial port investment "
            "indefinitely (parallels Cuba's Casablanca/Port of Havana nexus, Vector 1910)."
        ),
        "primary_source": "Havana Docks Corp. v. Royal Caribbean Cruises, Ltd., 608 U.S. 235, 146 S. Ct. 1233 (2026) (No. 24-983) — local SCOTUS preliminary print PDF",
        "corroborating_sources": [
            "CourtListener: https://www.courtlistener.com/opinion/11454489/havana-docks-corp-v-royal-caribbean-cruises-ltd/",
            f"Local capture: 03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30b/SCOTUS_2026-05-21_Havana_Docks_v_Royal_Caribbean_608US235.pdf (sha256:{ok_b['SCOTUS_2026-05-21_Havana_Docks_v_Royal_Caribbean_608US235.pdf']['sha256']})",
        ],
        "bluebook_citation": "Havana Docks Corp. v. Royal Caribbean Cruises, Ltd., 608 U.S. 235, 146 S. Ct. 1233 (2026)",
        "fre_admissibility": "201 (published U.S. Supreme Court opinion)",
        "linked_vectors": ["1910", "1930", "1932", "1982", "1879", "1885", "1895"],
        "status": "PUBLIC_CAPTURE_UNAUTHENTICATED",
        "cap_name": "SCOTUS_2026-05-21_Havana_Docks_v_Royal_Caribbean_608US235.pdf",
    },
    {
        "vector_id": "1984",
        "vector_name": "D.D.C. Dismissal — United States v. Motor Tanker Skipper, No. 1:26-cv-00697-CJN (Dec. 4, 2026): High Seas Not a 'Foreign Country'",
        "historical_date": "2026-12-04",
        "era": "2025–2026 Trump Escalation & Fuel Blockade Era",
        "category": "Judicial Precedents & Maritime Forfeiture",
        "description": (
            "FEDERAL DISTRICT COURT RULING (D.D.C., filed Feb. 26, 2026; dismissed WITHOUT prejudice Dec. 4, 2026, Doc. 74; "
            "Judge Carl J. Nichols; RECAP docket 72338658): In rem civil forfeiture under 18 U.S.C. § 981 against VLCC "
            "M/T Skipper (IMO 9304667, formerly Adisa), seized on the high seas off Venezuela/Caribbean carrying crude linked to "
            "sanctioned Venezuelan/Iranian networks. Judge Nichols granted the motion to dismiss WITHOUT prejudice, rejecting "
            "DOJ's venue theory under 28 U.S.C. § 1355(b)(2) on textual grounds that the HIGH SEAS do NOT constitute a 'foreign "
            "country' — disrupting the government's first test case among ~10 similar high-seas tanker seizures! ACTORS: Judge "
            "Carl J. Nichols, U.S. Dept. of Justice (USAO D.D.C.), M/T Skipper (IMO 9304667), PDVSA/IRGC-QF alleged networks, "
            "Cuba/CUPET downstream energy-shortage impact (1918). MONEY TRAIL: High-value VLCC crude cargo held offshore pending "
            "refiling/district-port entry under 28 U.S.C. § 1395(c) or appeal. MOTIVE & QUID-PRO-QUO: Judicial check on executive "
            "extraterritorial forfeiture-venue expansion 24 days before the Dec. 28 Havana strike (1910)! WHO PROFITED / WHO LOST: "
            "Limits unchecked D.C. venue for high-seas oil interdictions; forces DOJ to physically bring tankers into a U.S. port "
            "district or appeal — directly informs FOIA Request 03."
        ),
        "primary_source": "United States v. Motor Tanker Skipper, No. 1:26-cv-00697-CJN, Order Doc. 74 (D.D.C. Dec. 4, 2026) — CourtListener RECAP docket 72338658",
        "corroborating_sources": [
            "CourtListener RECAP Docket: https://www.courtlistener.com/docket/72338658/united-states-v-motor-tanker-skipper-bearing-international-maritime-number/",
            "CourtListener Order Doc. 74: https://www.courtlistener.com/docket/72338658/74/united-states-v-motor-tanker-skipper-bearing-international-maritime-number/",
        ],
        "bluebook_citation": "United States v. Motor Tanker Skipper, No. 1:26-cv-00697-CJN (D.D.C. Dec. 4, 2026) (dismissed without prejudice; Order, ECF No. 74)",
        "fre_admissibility": "201 (federal court docket/order — RECAP PDF pending local download)",
        "linked_vectors": ["1910", "1918", "1924", "1976", "1981", "1891", "1892"],
        "status": "PENDING_PRIMARY_SOURCE",
        "cap_name": None,
    },
]

added_judicial = []
for nv in NEW_JUDICIAL:
    vid = nv["vector_id"]
    if vid in id_to_ref:
        continue
    vec = {
        "vector_id": vid,
        "vector_name": nv["vector_name"],
        "historical_date": nv["historical_date"],
        "era": nv["era"],
        "category": nv["category"],
        "description": nv["description"],
        "primary_source": nv["primary_source"],
        "corroborating_sources": nv["corroborating_sources"],
        "bluebook_citation": nv["bluebook_citation"],
        "fre_admissibility": nv["fre_admissibility"],
        "linked_vectors": [x for x in nv["linked_vectors"] if x in id_to_ref or x in ("1981","1982","1983","1984")],
        "status": nv["status"],
        "verification_agent": "antigravity-wave3b-courtlistener-builder",
        "verification_authority": (
            f"CourtListener verified + Phase-F Wave 3B SCOTUS PDF ({nv['cap_name']}, sha256:{ok_b[nv['cap_name']]['sha256'][:12]}) — PUBLIC_CAPTURE_UNAUTHENTICATED"
            if nv["cap_name"] else
            "CourtListener RECAP docket 72338658 verified (PDF text available via RECAP; local PDF download pending) — PENDING_PRIMARY_SOURCE"
        ),
        "hardened_date": "2026-12-30",
    }
    vec["sha256_hash"] = vhash(vec)
    target_vs.append(vec)
    id_to_ref[vid] = (target_sp, vec)
    modified_shards.add(target_sp)
    added_judicial.append(vid)

# Bidirectional wire for 1981–1984
rev_added = 0
for vid in added_judicial:
    _, u = id_to_ref[vid]
    for lv in list(u["linked_vectors"]):
        t = str(lv).zfill(4)
        if t in id_to_ref and t != vid:
            tsp, v = id_to_ref[t]
            ex = [str(x).zfill(4) for x in (v.get("linked_vectors") or [])]
            if vid not in ex:
                v["linked_vectors"] = list(v.get("linked_vectors") or []) + [vid]
                v["sha256_hash"] = vhash(v)
                modified_shards.add(tsp)
                rev_added += 1

for sp in sorted(modified_shards):
    vi = shards_data[sp]["vector_index"]
    vi["total_vectors"] = len(vi["vectors"])
    vi["last_updated"] = "2026-12-30"
    vi["updated_by"] = "wave3b_2026_12_30_scotus_courtlistener_govinfo_upgrade"
    if sp == target_sp:
        vi["file_range"] = "1806-1984"
    sp.write_text(yaml.safe_dump(shards_data[sp], sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

# 5. Update Draft 01 & Draft 06 with verified 2026 SCOTUS & D.D.C. holdings
d1_path = REPO / "01_Pleadings_and_Complaints" / "Wave_2026_12_30_Drafts" / "01_US_Federal_Complaint_WarPowers_IEEPA_APA_FOIA_DRAFT.md"
d1_txt = d1_path.read_text(encoding="utf-8")
if "Learning Resources, Inc. v. Trump" not in d1_txt:
    d1_txt = d1_txt.replace(
        "Counsel should verify whether the Feb. 20, 2026 events referenced in E.O. 14389 (`91 Fed. Reg. 9,437`) reflect intervening appellate/Supreme Court IEEPA rulings narrowing tariff or emergency authority (*check CourtListener before filing*).",
        "**VERIFIED (CourtListener + local SCOTUS PDF):** On Feb. 20, 2026, the Supreme Court held 6–3 in ***Learning Resources, Inc. v. Trump***, `607 U.S. 229`, `146 S. Ct. 628` (2026) (`Vector 1981`), that **IEEPA does NOT authorize tariffs** — directly causing E.O. 14389 (`91 Fed. Reg. 9,437`) to terminate E.O. 14380 duties while preserving the emergency. Additionally, on Dec. 4, 2026, Judge Carl J. Nichols dismissed DOJ's test tanker-forfeiture case in ***United States v. Motor Tanker Skipper***, No. `1:26-cv-00697-CJN` (D.D.C., Order ECF No. 74; `Vector 1984`), holding the high seas are **not** a 'foreign country' under `28 U.S.C. § 1355(b)(2)`!"
    )
    d1_path.write_text(d1_txt, encoding="utf-8", newline="\n")

d6_path = REPO / "07_Enforcement_and_Restitution" / "Wave_2026_12_30_Drafts" / "06_Sovereign_Restitution_and_Decolonization_Claims_Framework_DRAFT.md"
d6_txt = d6_path.read_text(encoding="utf-8")
if "609 U.S. 108" not in d6_txt:
    d6_txt = d6_txt.replace(
        "**Counsel MUST keep claimant classes, conflicts of interest (`Unified Evidence Corpus`), and legal postures strictly segregated before any engagement.**",
        "**Counsel MUST keep claimant classes, conflicts of interest (`Unified Evidence Corpus`), and legal postures strictly segregated before any engagement.**  \n> **2026 SCOTUS Title III Update (VERIFIED):** *Havana Docks Corp. v. Royal Caribbean Cruises, Ltd.*, `608 U.S. 235` (May 21, 2026, 8–1; `Vector 1983`, superseding legacy `README.md`'s `104 F.4th 1243`) and *Exxon Mobil Corp. v. Corporación Cimex, S.A.*, `609 U.S. 108` (June 23, 2026, 6–3; `Vector 1982`, holding Helms-Burton abrogates Cuban agency sovereign immunity without needing an FSIA exception) dramatically strengthen the **Title III track** against Cuba — underscoring why the two tracks require separate counsel."
    )
    d6_path.write_text(d6_txt, encoding="utf-8", newline="\n")

# 6. Build MASTER 1,984-VECTOR LEVERAGE ACTION MATRIX (CSV + MD)
all_ids_sorted = sorted(id_to_ref.keys(), key=lambda x: int(x) if x.isdigit() else 99999)
foia_map = {
    "1905": "05_FAA;06_DHS_USCG;09_State",
    "1906": "09_State (plus UN ODS S/2026/1040, S/PV.10314)",
    "1907": "01_DoD_SOUTHCOM;02_DOJ_OLC;09_State",
    "1908": "01_DoD_SOUTHCOM;02_DOJ_OLC;09_State",
    "1909": "09_State",
    "1910": "01_DoD_SOUTHCOM;02_DOJ_OLC",
    "1911": "01_DoD_SOUTHCOM (+ USAspending.gov)",
    "1912": "01_DoD_SOUTHCOM;04_Navy_MSC;05_FAA",
    "1913": "04_Navy_MSC",
    "1915": "06_DHS_USCG;07_Treasury_OFAC",
    "1916": "07_Treasury_OFAC;09_State",
    "1917": "07_Treasury_OFAC",
    "1918": "03_DOJ_NSD_USAO_DDC;06_DHS_USCG",
    "1919": "07_Treasury_OFAC",
    "1920": "07_Treasury_OFAC",
    "1921": "02_DOJ_OLC;07_Treasury_OFAC;08_Commerce_BIS",
    "1923": "07_Treasury_OFAC;08_Commerce_BIS",
    "1924": "01_DoD_SOUTHCOM;02_DOJ_OLC;03_DOJ_NSD_USAO_DDC",
    "1927": "09_State",
    "1928": "09_State",
    "1929": "09_State",
    "1937": "10_NARA_CIA_Historical",
    "1938": "10_NARA_CIA_Historical",
    "1947": "10_NARA_CIA_Historical",
    "1948": "10_NARA_CIA_Historical",
    "1951": "10_NARA_CIA_Historical (Wood 1901 check)",
    "1958": "10_NARA_CIA_Historical",
    "1963": "10_NARA_CIA_Historical (Adams 1823 scan)",
    "1970": "10_NARA_CIA_Historical (1762 rosters)",
    "1974": "10_NARA_CIA_Historical",
    "1981": "02_DOJ_OLC",
    "1984": "03_DOJ_NSD_USAO_DDC",
}

def classify_vector_action(vid: str, v: dict):
    inum = int(vid) if vid.isdigit() else 99999
    era = v.get("era", "")
    nm = (v.get("vector_name", "") + " " + v.get("description", "")).lower()
    st = v.get("status", "")
    if 1905 <= inum <= 1984:
        track = "TITLE_III_TRACK" if inum in (1982, 1983) else "WAVE3_COUNTER_FORCE_DECOLONIZATION"
        pri = "P0" if inum in (1906, 1907, 1908, 1910, 1913, 1918, 1920, 1921, 1923, 1924, 1980, 1981, 1982, 1983, 1984) else "P1"
        foia = foia_map.get(vid, "10_NARA_CIA_Historical" if "17" in str(v.get("historical_date",""))[:2] or "18" in str(v.get("historical_date",""))[:2] else "")
        if st == "PUBLIC_CAPTURE_UNAUTHENTICATED":
            action = "COUNSEL_AUTH_REVIEW_PHASE_H" + (f" + FOIA({foia})" if foia else "")
        else:
            action = ("PRIMARY_SOURCE_CAPTURE" + (f" + FOIA({foia})" if foia else ""))
        draft = "Draft 01–06 (Wave 3)" if inum not in (1982, 1983) else "Title III Segregation / Reconciliation (Draft 06)"
    elif 1868 <= inum <= 1904:
        track = "TITLE_III_GAESA_LEGACY"
        pri = "P1"
        foia = "07_Treasury_OFAC / CourtListener Title III"
        action = "RECONCILE_AGAINST_SCOTUS_608_US_235_AND_609_US_108 + RETAIN_IN_UNIFIED_CORPUS"
        draft = "Legacy Title III / GAESA Crosswalk (Separate Counsel)"
    elif 1806 <= inum <= 1867:
        track = "SHARED_HISTORICAL_NEXUS"
        pri = "P1" if inum in (1806,1807,1808,1809,1810,1811,1812,1813,1852) else "P2"
        foia = "10_NARA_CIA_Historical" if any(k in nm for k in ("cia","jfk","lansky","oswald","fcsc","ica","nara","mongoose")) else ""
        action = "ARCHIVAL_HASH_VERIFY" + (f" + FOIA({foia})" if foia else "") + " + LINK_TO_WAVE3_STRATA"
        draft = "Draft 06 (Offset/Pattern) / Historical Corpus"
    else:
        track = "LEGACY_DUAL_PURPOSE_ARCHIVE"
        pri = "P1" if inum in (1,2,3,4,5,6,12,13,14,15,37,56,57,58,59,60,63,88,94,95,113,205,208,249,1000) else "P2"
        foia = "10_NARA_CIA_Historical" if any(k in nm for k in ("nara","rg 59","cia","dispatches","memo","wood","platt","ostend","mallory","northwoods")) else ("07_Treasury_OFAC" if any(k in nm for k in ("ofac","515","sanction","embargo","twea","ieepa")) else "")
        action = ("PRIORITY_LEGACY_AUDIT_VERIFY_PRIMARY" if pri == "P1" else "BATCH_LEGACY_PRIMARY_SOURCE_BACKFILL") + (f" + FOIA({foia})" if foia else "")
        if inum in (5, 56):
            action += " [FLAG: VERIFY WOOD 1901 RECIPIENT ROOSEVELT VS MCKINLEY]"
        draft = "Draft 02/05/06 (Historical Continuum) / Segregated Legacy Complaints"
    return pri, track, foia, action, draft

mat_csv = KB_DIR / "Master_1984_Vector_Leverage_Action_Matrix.csv"
pri_cnt, trk_cnt = Counter(), Counter()
with mat_csv.open("w", encoding="utf-8", newline="\n") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["vector_id", "historical_date", "status", "priority", "claim_theory", "foia_target", "leverage_action", "draft_ref", "vector_name"])
    for vid in all_ids_sorted:
        _, v = id_to_ref[vid]
        pri, trk, foia, act, drf = classify_vector_action(vid, v)
        pri_cnt[pri] += 1; trk_cnt[trk] += 1
        w.writerow([vid, v.get("historical_date",""), v.get("status",""), pri, trk, foia, act, drf, v.get("vector_name","")])

md_l = [
    "# MASTER 1,984-VECTOR LEVERAGE ACTION MATRIX (ALL VECTORS `0001`–`1984`)",
    "",
    f"**Generated:** 2026-12-30  ",
    f"**Coverage:** ALL **{len(all_ids_sorted)}** vectors mapped (`0` omitted). Flat CSV: [`Master_1984_Vector_Leverage_Action_Matrix.csv`](Master_1984_Vector_Leverage_Action_Matrix.csv).",
    "",
    "## Priority Breakdown",
    "",
    "| Priority | Vectors | Meaning |",
    "| :-: | ---: | :--- |",
    f"| **P0** | {pri_cnt['P0']} | Immediate Wave 3/3B operational levers: Dec 2026 strike, 2026 SCOTUS/D.D.C. rulings, E.O. 14380/14389/14404, UNSC `S/2026/1040`, War Powers |",
    f"| **P1** | {pri_cnt['P1']} | High-value supporting spine, Title III GAESA crosswalk (segregated!), legacy smoking-gun primary audits |",
    f"| **P2** | {pri_cnt['P2']} | Batch archival backfill & cross-era corroboration |",
    "",
    "## Track Segregation (`Unified Evidence Corpus` Conflict Hygiene — Plain English)",
    "",
    "> **Why tracks are separated:** The same lawyer/team cannot represent *both* opposite sides of the Cuba dispute at the same time — (1) Americans suing Cuba's government/GAESA over 1959 seizures (`TITLE_III_*` tracks) vs. (2) claimants challenging the U.S. government over the 2026 bombing, blockade, and historical colonization (`WAVE3_COUNTER_FORCE_DECOLONIZATION`). Research stays unified; *court representation* stays strictly separate.",
    "",
    "| Track | Vectors | Counsel Posture |",
    "| :--- | ---: | :--- |",
]
for k, c in sorted(trk_cnt.items(), key=lambda x: -x[1]):
    posture = "Side A — Suing Cuba/GAESA (Title III / FCSC)" if "TITLE_III" in k else ("Side B — Challenging U.S. Force/Blockade/Colonization" if "WAVE3" in k else "Shared Historical Evidence Pool (Usable by Independent Counsel)")
    md_l.append(f"| `{k}` | {c} | {posture} |")

md_l += [
    "",
    "## P0 Immediate Leverage Queue",
    "",
    "| Vector | Date | Status | FOIA Target | Leverage Action | Name |",
    "| :--- | :--- | :--- | :--- | :--- | :--- |",
]
for vid in all_ids_sorted:
    _, v = id_to_ref[vid]
    pri, trk, foia, act, drf = classify_vector_action(vid, v)
    if pri == "P0":
        nm = v.get("vector_name","").replace("|","\\|")
        md_l.append(f"| `{vid}` | `{v.get('historical_date','')}` | `{v.get('status','')}` | `{foia}` | `{act}` | {nm} |")

(KB_DIR / "Master_1984_Vector_Leverage_Action_Matrix.md").write_text("\n".join(md_l) + "\n", encoding="utf-8", newline="\n")

print(f"WAVE 3B INTEGRATION COMPLETE: upgraded={upgraded_cnt} vectors to PUBLIC_CAPTURE_UNAUTHENTICATED | added={len(added_judicial)} SCOTUS/DDC vectors ({added_judicial}) | rev_links={rev_added} | total_vectors={len(id_to_ref)}")
print(f"Leverage matrix: {len(all_ids_sorted)} rows | priorities={dict(pri_cnt)} | tracks={dict(trk_cnt)}")
