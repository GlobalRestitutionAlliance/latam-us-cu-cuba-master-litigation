from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "02_Discovery_and_Evidentiary" / "Wave_2026_12_30_FOIA_Requests"
OUT.mkdir(parents=True, exist_ok=True)

REQUESTER_BLOCK = (
    "**Requester:** `[INSERT FULL NAME / ORGANIZATION]`  \n"
    "**Address:** `[INSERT MAILING ADDRESS]`  \n"
    "**Email / Phone:** `[INSERT EMAIL]` · `[INSERT PHONE]`  \n"
    "**Fee-Waiver Category:** `[Public-interest / news-media / non-commercial researcher — customize per 5 U.S.C. § 552(a)(4)(A)(iii)]`  \n"
    "**Submission Status:** **`DRAFT ONLY — NOT SUBMITTED. Review, fill bracketed requester fields, sign, and submit via agency portal or FOIA.gov.`**"
)

HEADER_NOTE = (
    "> **Note on Presidential Records (`Kissinger v. Reporters Comm.`, 445 U.S. 136 (1980)):** The White House Office and "
    "National Security Council are **NOT** 'agencies' subject to FOIA. Requests below target **agency-held copies** "
    "(e.g., 48-hour War Powers letters, presidential directives, interagency memos) retained by DoD, State, DOJ, Treasury, "
    "DHS, FAA, and Commerce, plus NARA for historical Presidential Records."
)

AGENCIES = [
    ("01_FOIA_DoD_OSD_SOUTHCOM", "U.S. Department of Defense (OSD/JS) & U.S. Southern Command",
     "OSD/JS FOIA Requester Service Center, 1155 Defense Pentagon, Washington, DC 20301-1155 (or via https://www.esd.whs.mil/FOIA/)",
     "Vectors 1907, 1908, 1910, 1911, 1912, 1924, 1977",
     [
         "All unclassified or segregable battle-damage assessments (BDA), post-strike imagery, sortie counts, munition types/sub-variants (specifically GBU-39 SDB-I vs. GBU-53/B SDB-II), and target-selection packages concerning the December 28, 2026 U.S. airstrikes on the Casablanca naval shipyard / Port of Havana, Cuba.",
         "All Law of Armed Conflict (LOAC), distinction, proportionality, and civilian-casualty precaution reviews conducted prior to or after the December 28, 2026 strikes, including assessments of proximity to residential structures in Casablanca.",
         "Copies of any War Powers Resolution 48-hour notification (50 U.S.C. § 1543(a)) or draft thereof transmitted to Congress or held by DoD concerning December 28, 2026 Cuba operations or January 3, 2026 Operation Absolute Resolve (Caracas, Venezuela).",
         "DoD/SOUTHCOM cost ledgers, O&M obligations, and munitions-replenishment contract numbers (FY2026–Q1 FY2027) attributable to Caribbean Cuba-related deployments (Dec. 20–30, 2026) and the Dec. 28 strike.",
         "Any Guantánamo Bay Naval Station (GTMO) operational directives, staging orders, or maritime-drill logs dated December 18–30, 2026.",
     ], True),
    ("02_FOIA_DOJ_OLC", "U.S. Department of Justice — Office of Legal Counsel (OLC)",
     "Office of Legal Counsel, FOIA Officer, U.S. Department of Justice, 950 Pennsylvania Ave. NW, Washington, DC 20530 (via https://www.foia.gov/)",
     "Vectors 1907, 1908, 1910, 1924, 1980",
     [
         "All final written legal opinions, memoranda, advice letters, and non-exempt talking points issued between January 1, 2025, and December 30, 2026, analyzing Article II authority, War Powers Resolution obligations (50 U.S.C. §§ 1541–1548), UN Charter Article 2(4)/51 compliance, or IEEPA scope for: (a) the December 28, 2026 airstrikes on Port of Havana, Cuba; (b) Operation Absolute Resolve (Jan. 3, 2026, Caracas, Venezuela); and (c) maritime tanker interceptions in the Caribbean.",
         "Any OLC advice evaluating the Supreme Court's decision in Learning Resources, Inc. v. Trump, 607 U.S. 229 (Feb. 20, 2026), in connection with Executive Order 14380 (91 Fed. Reg. 5,085), Executive Order 14389 (91 Fed. Reg. 9,437), or Executive Order 14404 (91 Fed. Reg. 25,061).",
     ], True),
    ("03_FOIA_DOJ_NSD_USAO_DDC", "U.S. Department of Justice — Civil/Criminal Division, NSD & USAO D.D.C.",
     "DOJ Mail Referral Unit / Freedom of Information Act Offices, Washington, DC 20530 (via https://www.foia.gov/)",
     "Vectors 1918, 1924, 1976",
     [
         "All non-exempt seizure warrants, interdiction directives, case-tracking indexes, and custody/disposal ledgers concerning high-seas oil-tanker seizures linked to Venezuela, Iran, or Cuba between December 1, 2025, and December 30, 2026 (including United States v. Motor Tanker Skipper, No. 1:26-cv-00697-CJN (D.D.C., dismissed without prejudice Dec. 4, 2026), and related vessels).",
         "Any post-December 4, 2026 internal directives modifying forfeiture-venue practices under 28 U.S.C. §§ 1355(b)(2) and 1395(c) following Judge Carl J. Nichols's dismissal order in M/T Skipper.",
         "All non-sealed policy memoranda regarding federal enforcement actions against Cuba's state oil enterprise CUPET.",
     ], False),
    ("04_FOIA_US_Navy_MSC", "U.S. Department of the Navy / Military Sealift Command",
     "SECNAV/CNO FOIA Office (DNS-FOIA), 1000 Navy Pentagon, Washington, DC 20350-1000 (via https://www.secnav.navy.mil/foia/)",
     "Vectors 1912, 1913, 1950, 1977",
     [
         "Unclassified deck logs, navigation position tracks, AIS transmission logs (and any orders directing AIS deactivation), and helicopter flight-operations logs for USS Hershel 'Woody' Williams (ESB-4) covering December 18–30, 2026 — specifically including its December 24, 2026 transit past Playa Covarrubias, Cuba (~7.5 nm offshore).",
         "Any operational assessments, rules-of-engagement annexes, or navigational-regime determinations addressing innocent passage under UNCLOS Arts. 17–19 off Cuba's northern coast during December 2026.",
         "Non-exempt Guantánamo Bay Naval Station port/airfield log summaries documenting operational surge activity December 20–30, 2026.",
     ], True),
    ("05_FOIA_FAA", "Federal Aviation Administration (FAA)",
     "FAA National FOIA Staff, 800 Independence Ave. SW, Washington, DC 20591 (via https://www.faa.gov/foia/)",
     "Vectors 1905, 1912, 1977",
     [
         "All NOTAMs, Temporary Flight Restrictions (TFRs), Special Federal Aviation Regulations (SFARs), security advisories, and interagency air-space coordination records restricting U.S. civil carrier or general-aviation operations over Cuban airspace (Havana FIR) or Florida Straits/South Florida sectors dated December 20–30, 2026.",
         "Any FAA correspondence with the Department of State, DoD, or commercial U.S. air carriers regarding airspace deconfliction for the December 28, 2026 strike or evacuation flights for U.S. Embassy Havana personnel.",
     ], True),
    ("06_FOIA_DHS_USCG", "Department of Homeland Security — Headquarters & U.S. Coast Guard",
     "DHS Privacy Office / USCG FOIA Coordinator (CG-6P), 2703 Martin Luther King Jr. Ave. SE, Stop 7710, Washington, DC 20593-7710",
     "Vectors 1905, 1915, 1918, 1922, 1925",
     [
         "The complete administrative record, economic-impact analysis, reliance-interests review, and interagency comments for DHS's Termination of Family Reunification Parole Processes (91 Fed. Reg. 81,505, FR Doc. 2026-25224, Dec. 11, 2026) as applied to Cuban nationals.",
         "USCG Seventh District / Caribbean boarding logs, ship-intercept counts, vessel identities, flag-state notifications, and Proclamation 6867 enforcement records regarding oil/fuel cargoes bound for Cuba (Jan. 1–Dec. 30, 2026).",
         "Non-exempt records regarding suspension of U.S.-Cuba deportation-return flights following December 28, 2026.",
     ], True),
    ("07_FOIA_Treasury_OFAC", "Department of the Treasury — Office of Foreign Assets Control (OFAC)",
     "FOIA Office, U.S. Department of the Treasury, 1500 Pennsylvania Ave. NW, Washington, DC 20220 (via https://home.treasury.gov/footer/freedom-of-information-act)",
     "Vectors 1915, 1916, 1917, 1919, 1920, 1921, 1923, 1976, 1978",
     [
         "The complete non-exempt administrative record for the new Cuba Sanctions Regulations codified at 31 C.F.R. Part 516 (91 Fed. Reg. 61,748, Sept. 30, 2026), Web General License 1 (91 Fed. Reg. 73,139, Nov. 13, 2026), and the Nov. 5, 2026 determination adding the electronics, manufacturing, marine, and technology sectors (91 Fed. Reg. 79,497, Dec. 4, 2026).",
         "All records reflecting humanitarian-impact assessments, electricity-grid/hospital risk analyses, or correspondence with UN/OHCHR officials (including High Commissioner Volker Türk's June 2026 call) regarding E.O. 14380, E.O. 14404, and 31 C.F.R. pts. 515–516.",
         "Unredacted summaries of civil penalties collected and licensing denials issued for medical/energy/humanitarian transactions involving Cuba (2025–2026).",
         "OFAC operational guidance implementing E.O. 14389 (91 Fed. Reg. 9,437, Feb. 20, 2026) distinguishing terminated E.O. 14380 tariffs from surviving emergency authorities.",
     ], False),
    ("08_FOIA_Commerce_BIS_ITA", "Department of Commerce — BIS & International Trade Administration",
     "U.S. Department of Commerce, FOIA Officer, Room 6625, 1401 Constitution Ave. NW, Washington, DC 20230",
     "Vectors 1921, 1923, 1931, 1976",
     [
         "All records identifying foreign countries or entities examined as direct or indirect oil/petroleum suppliers to Cuba pursuant to Executive Order 14380 (91 Fed. Reg. 5,085, Jan. 29, 2026) prior to termination of IEEPA duties by Executive Order 14389 (91 Fed. Reg. 9,437, Feb. 20, 2026).",
         "Aggregate statistics and non-exempt denial rationales for BIS export/re-export license applications to Cuba involving power-grid, medical, water-sanitation, and humanitarian equipment (2025–2026).",
     ], False),
    ("09_FOIA_State_Department", "U.S. Department of State (Bureau of Western Hemisphere Affairs & L)",
     "Office of Information Programs and Services (A/GIS/IPS), U.S. Dept. of State, Washington, DC 20522-8100 (via https://foia.state.gov/)",
     "Vectors 1905, 1906, 1908, 1909, 1914, 1916, 1927, 1928, 1929",
     [
         "All non-exempt diplomatic notes, cables, demarchés, and UN-Mission talking points dated December 20–30, 2026, concerning the Dec. 28 Port of Havana strikes, Cuba's UNSC letter S/2026/1040, the 10314th UNSC meeting (S/PV.10314), Cuba's severance of diplomatic relations, and evacuation planning for U.S. Embassy Havana.",
         "All non-exempt records documenting the 'Donroe Doctrine' framing used in the December 28, 2026 White House Fact Sheet and Secretary Rubio's consultations preceding the strike.",
         "Agency-held records concerning President Biden's January 14, 2025 Cuba memoranda (SSOT rescission & NSPM-5 revocation) and their revocation six days later by E.O. 14148 (90 Fed. Reg. 8,237, cls. (xxx)–(yyy)).",
         "Complete evidentiary files supporting the November 23–24, 2026 State Department sanctions notices (FR Docs. 2026-23793, -23898, -23899, -23902).",
         "Copies of any War Powers Resolution 48-hour report or legal determination retained by the Office of the Legal Adviser (L).",
     ], True),
    ("10_FOIA_NARA_CIA_Historical", "NARA (Archival Pull & Declassification) & CIA (Historical Cuba Files)",
     "NARA Special Access/FOIA Staff, 8601 Adelphi Rd., College Park, MD 20740 | CIA Information and Privacy Coordinator, Washington, DC 20505",
     "Vectors 1937, 1938, 1947, 1948, 1951, 1958, 1963, 1970, 1974",
     [
         "[NARA RG 59] Certified scan of John Quincy Adams to Hugh Nelson (Apr. 28, 1823) ('ripe apple / laws of gravitation' — confirming 1823 date vs. legacy '1825' error in repo).",
         "[NARA RG 59 / LOC cross-check] Verification copy of Maj. Gen. Leonard Wood's Oct. 29, 1901 confidential dispatch (confirming addressee: Theodore Roosevelt vs. deceased William McKinley — legacy vectors 0005/0056).",
         "[NARA RG 59 / RG 127] Dispatches and USMC 1st Provisional Brigade logs regarding the May–July 1912 Partido Independiente de Color (PIC) crisis / Estenoz & Ivonnet (Vector 1947).",
         "[NARA RG 234] Foreign Claims Settlement Commission (FCSC) Title V docket ledgers & decisions cited in Vector 1852 (Moa Bay Mining $88,349,000 award; Cuban American Nickel $68M denial under § 505(a)).",
         "[NARA / JFK Act] Unredacted/remaining records of Operation Mongoose (1961–1963), Operation Northwoods (JCS Mar. 13, 1962), and CIA-officer files tied to Cuba/Miami/Mexico City (aligning with expansion_plan.md Domain A).",
         "[CIA] All segregable historical assessments on Cuba's 2025–2026 drone/missile posture released or referenced in support of the Dec. 28, 2026 strikes (expect Glomar/Exemption 1/3 assertion; preserve administrative appeal record).",
     ], False),
]

def save_docx(md_text: str, out_path: Path, title: str):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.8); sec.bottom_margin = Inches(0.8)
        sec.left_margin = Inches(0.9); sec.right_margin = Inches(0.9)
    doc.styles["Normal"].font.name = "Georgia"
    doc.styles["Normal"].font.size = Pt(10)
    bp = doc.add_paragraph(); bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    br = bp.add_run("DRAFT FOIA REQUEST — DO NOT SEND WITHOUT REQUESTER IDENTITY, SIGNATURE & COUNSEL REVIEW")
    br.bold = True; br.font.size = Pt(9); br.font.color.rgb = RGBColor(0x99, 0x1B, 0x1B)
    for raw in md_text.splitlines():
        line = raw.rstrip()
        if not line or line.startswith("---"): continue
        if line.startswith("# "): doc.add_heading(line[2:], level=0)
        elif line.startswith("## "): doc.add_heading(line[3:], level=1)
        elif line.startswith("> "):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.3)
            r = p.add_run(line[2:].replace("`","").replace("**","")); r.italic = True; r.font.size = Pt(9)
        elif line.startswith("- ") or line[0:3] in ("1. ","2. ","3. ","4. ","5. ","6. "):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(line.lstrip("- ").replace("**","").replace("`",""))
        else:
            doc.add_paragraph(line.replace("**","").replace("`",""))
    doc.core_properties.title = title
    doc.save(str(out_path))

idx_rows = []
for slug, agency, addr, vecs, items, expedited in AGENCIES:
    exp_sec = (
        "## IV. REQUEST FOR EXPEDITED PROCESSING (`5 U.S.C. § 552(a)(6)(E)`)\n"
        "Requester seeks expedited processing because there is an **urgency to inform the public concerning actual or alleged "
        "Federal Government activity** (`28 C.F.R. § 16.5(e)(1)(ii)` / agency equivalent) following the December 28, 2026 "
        "U.S. military airstrikes in Havana, Cuba, ongoing diplomatic rupture, and imminent January 2027 congressional War Powers proceedings.\n\n"
    ) if expedited else ""
    bullets = "\n".join(f"{i+1}. {it}" for i, it in enumerate(items))
    md = f"""# FOIA REQUEST — {agency}
**Date:** December 30, 2026 *(Update upon actual submission)*  
**To:** {addr}  
**Re:** Freedom of Information Act Request (`5 U.S.C. § 552`) — Cuba 2025–2026 Policy, Dec. 28, 2026 Port of Havana Strikes & Related Historical Records ({vecs})

{REQUESTER_BLOCK}

{HEADER_NOTE}

---

## I. REQUESTED RECORDS
Pursuant to the Freedom of Information Act, 5 U.S.C. § 552, please produce copies of all non-exempt, reasonably segregable records (electronic format preferred, native/searchable PDF or CSV) responsive to the following items:

{bullets}

## II. FEE WAIVER REQUEST (`5 U.S.C. § 552(a)(4)(A)(iii)`)
Requester seeks a full fee waiver (or alternatively a cost cap of **`$25.00`** pending written approval). Disclosure is in the public interest because it is likely to contribute significantly to public understanding of core sovereign operations — unilateral armed force, economic sanctions, maritime seizures, and executive emergency authorities — and is **not** primarily in the commercial interest of the requester.

## III. SEGREGABILITY & VAUGHN INDEX (`5 U.S.C. § 552(b)`)
If any record or portion is withheld under any FOIA exemption, please release all reasonably segregable non-exempt portions, identify the specific statutory exemption(s) invoked, and provide an itemized log of withheld records sufficient for administrative appeal.

{exp_sec}## V. SIGNATURE & STATUTORY 20-DAY RESPONSE CLOCK
Please acknowledge receipt and confirm the statutory 20-business-day determination window (`5 U.S.C. § 552(a)(6)(A)(i)`).

Sincerely,  
`______________________________`  
`[REQUESTER SIGNATURE / PRINTED NAME / DATE]`
"""
    (OUT / f"{slug}.md").write_text(md, encoding="utf-8", newline="\n")
    save_docx(md, OUT / f"{slug}.docx", f"FOIA Request — {agency}")
    idx_rows.append((slug, agency, vecs, len(items), "YES" if expedited else "Standard"))

# Index README
lines = [
    "# WAVE 3B FOIA REQUEST SUITE — 10 FEDERAL AGENCIES (DRAFT / NOT SUBMITTED)",
    "",
    "**Generated:** 2026-12-30  ",
    "**Status:** **`DRAFT ONLY — NOT SUBMITTED.`** Requester must insert identity/address, sign, verify fee-waiver category, and submit via each agency's official portal / FOIA.gov.",
    "",
    "> **Kissinger v. Reporters Comm. Rule:** White House Office and NSC are exempt from FOIA; agency-held copies are routed to DoD, State, DOJ, Navy, FAA, DHS, Treasury, Commerce, and NARA/CIA.",
    "",
    "| # | Agency | Vectors | Items | Expedited? | Files |",
    "| :-: | :--- | :--- | :-: | :-: | :--- |",
]
for i, (slug, agency, vecs, cnt, exp) in enumerate(idx_rows, 1):
    lines.append(f"| {i} | {agency} | `{vecs}` | {cnt} | {exp} | `{slug}.{{md,docx}}` |")
(OUT / "README_FOIA_SUBMISSION_INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print(f"Wrote {len(idx_rows)} FOIA requests (.md + .docx) + submission index")
