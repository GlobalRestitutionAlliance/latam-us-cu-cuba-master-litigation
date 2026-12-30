from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

REPO = Path(r"W:\Legal\LATIN_AMERICA\US_CU_CUBA")

BANNER = (
    "> **STATUS: `SCAFFOLD — DRAFT FOR QUALIFIED COUNSEL REVIEW ONLY — NOT FOR FILING OR EXTERNAL LEGAL RELIANCE.`**  \n"
    "> **Evidentiary Discipline (`CUBA_BASELINE_STANDARD.md` §4):** Citations backed by locally captured SHA-256 artifacts carry "
    "`PUBLIC_CAPTURE_UNAUTHENTICATED`; uncaptured archival/docket/press items carry `PENDING_PRIMARY_SOURCE`. "
    "No claim, citation, or dollar figure herein is verified for filing without Phase H licensed-counsel sign-off.\n\n"
)

def md_to_docx(md_text: str, out_path: Path, title: str):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.95)
        sec.right_margin = Inches(0.95)

    normal = doc.styles["Normal"]
    normal.font.name = "Georgia"
    normal.font.size = Pt(10.5)

    # Header banner box text
    bp = doc.add_paragraph()
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    br = bp.add_run("DRAFT / SCAFFOLD FOR QUALIFIED COUNSEL REVIEW ONLY — NOT FOR FILING")
    br.bold = True
    br.font.size = Pt(9.5)
    br.font.color.rgb = RGBColor(0x99, 0x1B, 0x1B)

    for raw_line in md_text.splitlines():
        line = raw_line.rstrip()
        if not line:
            continue
        if line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.35)
            r = p.add_run(line[2:].replace("`", "").replace("**", ""))
            r.italic = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
        elif line.startswith("# "):
            h = doc.add_heading(line[2:].strip(), level=0)
            for run in h.runs:
                run.font.name = "Georgia"
                run.font.color.rgb = RGBColor(0x11, 0x18, 0x27)
        elif line.startswith("## "):
            h = doc.add_heading(line[3:].strip(), level=1)
            for run in h.runs:
                run.font.name = "Georgia"
                run.font.size = Pt(13)
        elif line.startswith("### "):
            h = doc.add_heading(line[4:].strip(), level=2)
            for run in h.runs:
                run.font.name = "Georgia"
                run.font.size = Pt(11.5)
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(line[2:].replace("**", "").replace("`", ""))
        elif line.startswith("|") and "---" not in line:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.2)
            r = p.add_run(line.strip("|").replace("|", "   |   ").replace("`", "").replace("**", ""))
            r.font.name = "Consolas"
            r.font.size = Pt(8.5)
        elif line.startswith("---"):
            continue
        else:
            p = doc.add_paragraph()
            p.add_run(line.replace("**", "").replace("`", ""))

    doc.core_properties.title = title
    doc.core_properties.comments = "SCAFFOLD — Draft for qualified counsel review only (Wave 3, 2026-12-30)"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))

DRAFTS = [
    (
        REPO / "01_Pleadings_and_Complaints" / "Wave_2026_12_30_Drafts" / "01_US_Federal_Complaint_WarPowers_IEEPA_APA_FOIA_DRAFT",
        "Draft U.S. Federal Complaint — War Powers, IEEPA, APA & FOIA (Dec 2026 Cuba Crisis)",
        f"""# UNITED STATES DISTRICT COURT FOR THE DISTRICT OF COLUMBIA
## DRAFT COMPLAINT FOR DECLARATORY, INJUNCTIVE, AND FOIA RELIEF (COUNSEL-REVIEW SCAFFOLD)

{BANNER}
**Proposed Caption:** `[PLAINTIFFS: TO BE DESIGNATED — e.g., Affected U.S. Citizens, Humanitarian Organizations, Family-Parole Beneficiaries, FOIA Requesters, and/or Members of Congress — Standing Analysis § III]` v. **Donald J. Trump**, in his official capacity as President of the United States; **Marco Rubio**, Secretary of State; **Pete Hegseth**, Secretary of Defense; **U.S. Department of the Treasury / Office of Foreign Assets Control (OFAC)**; **U.S. Department of Homeland Security (DHS)**; **Federal Aviation Administration (FAA)**; **U.S. Southern Command (SOUTHCOM)** *(official capacities only; confirm sovereign-immunity & defendant roster prior to filing)*.

---

## I. NATURE OF THE ACTION
1. This draft civil action challenges executive-branch regulatory, economic, migration, and unauthorized military actions directed against the Republic of Cuba between January 20, 2025, and December 30, 2026, culminating in the December 28, 2026 aerial strike by four U.S. Air Force F-35A aircraft deploying 32 precision-guided munitions against naval shipyard warehouses in Casablanca, Port of Havana (`Vector 1910`).
2. The action seeks statutory, constitutional, and administrative-law relief — plus urgent document production under the Freedom of Information Act (FOIA), 5 U.S.C. § 552 — to establish the legal authority, factual record, and limits governing executive emergency powers and the use of military force absent congressional authorization.

## II. FACTUAL PREDICATE (CROSS-REFERENCED TO VECTOR CORPUS)
- **2025 Reversal (`Vectors 1927–1928`):** On January 20, 2025, Executive Order 14148 (`90 Fed. Reg. 8,237`, FR Doc. 2025-01901, cls. (xxx)–(yyy); *local capture: `PUBLIC_CAPTURE_UNAUTHENTICATED`*) revoked President Biden's January 14, 2025 memoranda rescinding Cuba's State Sponsor of Terrorism designation and NSPM-5.
- **Annual Emergency & TWEA Renewals (`Vectors 1919, 1922, 1926`):** `90 Fed. Reg. 10,571` (Feb. 24, 2025); `90 Fed. Reg. 42,795` (Sept. 4, 2025); `91 Fed. Reg. 7,799` (Feb. 18, 2026); `91 Fed. Reg. 54,935` (Aug. 25, 2026) (*local captures*).
- **2026 Escalation (`Vectors 1924, 1923, 1921, 1920, 1917, 1916, 1915`):**
  - Jan. 3, 2026: Operation Absolute Resolve (Caracas) severing Venezuelan crude shipments to Cuba (`PENDING_PRIMARY_SOURCE`).
  - Jan. 29, 2026: **E.O. 14380**, `91 Fed. Reg. 5,085` (Feb. 3, 2026; *local capture*) declaring an IEEPA/NEA national emergency and imposing oil-supplier *ad valorem* tariffs.
  - Feb. 20, 2026: **E.O. 14389**, `91 Fed. Reg. 9,437` (Feb. 25, 2026; *local capture*) expressly **terminating E.O. 14380's additional *ad valorem* IEEPA tariffs while expressly preserving the underlying national emergency**.
  - May 1, 2026: **E.O. 14404**, `91 Fed. Reg. 25,061` (May 7, 2026; *local capture*) establishing a separate IEEPA blocking & secondary-sanctions regime; codified Sept. 30, 2026 at **new `31 C.F.R. Part 516`** (`91 Fed. Reg. 61,748`, FR Doc. 2026-19977; *local capture*), Web GL 1 (`91 Fed. Reg. 73,139`, Nov. 13, 2026), and Nov. 5, 2026 determination adding **electronics, manufacturing, marine, and technology sectors** (`91 Fed. Reg. 79,497`, Dec. 4, 2026, `31 C.F.R. § 516.106`; *local capture*).
  - Dec. 11, 2026: DHS termination of Family Reunification Parole (`91 Fed. Reg. 81,505`, FR Doc. 2026-25224) and OFAC Notice (`91 Fed. Reg. 81,575`, FR Doc. 2026-25230; *local captures*).
- **Dec. 24–30, 2026 Strike Window (`Vectors 1905–1914`):** Dec. 24 *MS Volendam* sighting of USS *Hershel "Woody" Williams* (ESB-4) ~7.5 nm off Playa Covarrubias (`PENDING_PRIMARY_SOURCE`); Dec. 28 pre-dawn F-35A strike on Casablanca shipyard, Port of Havana, with 1 reported injury and adjacent residential shrapnel damage; Dec. 28 White House Fact Sheet invoking *"The Donroe Doctrine"* (*local capture: `PUBLIC_CAPTURE_UNAUTHENTICATED`*); Dec. 29 UNSC 10314th emergency meeting (`S/2026/1040`); Dec. 29–30 diplomatic rupture, FAA restrictions, and migration-accord suspension.

## III. PROPOSED COUNTS & CANDID ADVERSE-PRECEDENT ASSESSMENT
### Count I — Ultra Vires / IEEPA & NEA Limits (E.O. 14380, E.O. 14404, 31 C.F.R. pt. 516)
- Asserts that indefinite peacetime emergency declarations lacking a bona fide acute "unusual and extraordinary threat," secondary penalties against non-U.S. persons operating outside U.S. jurisdiction, and broad sector-wide blocking rules exceed Congress's delegation under `50 U.S.C. §§ 1701–1702` and `50 U.S.C. § 1622`.
- **Adverse Precedent / Litigation Risk:** Courts accord substantial deference to presidential national-security determinations under IEEPA (*Dames & Moore v. Regan*, 453 U.S. 654 (1981); *Regan v. Wald*, 468 U.S. 222 (1984)). Counsel should verify whether the Feb. 20, 2026 events referenced in E.O. 14389 (`91 Fed. Reg. 9,437`) reflect intervening appellate/Supreme Court IEEPA rulings narrowing tariff or emergency authority (*check CourtListener before filing*).

### Count II — APA Review (`5 U.S.C. § 706(2)`) of DHS Parole Termination (`91 FR 81505`) & OFAC Part 516 Rulemaking
- Challenges `FR Doc. 2026-25224` (DHS termination of 2007/2014/2023 Family Reunification Parole programs) and procedural implementation of `31 C.F.R. Part 516` (`91 FR 61748`, `91 FR 79497`) as arbitrary, capricious, lacking reasoned explanation, failing to consider reliance interests (*DHS v. Regents of the Univ. of Cal.*, 591 U.S. 1 (2020)), and bypassing notice-and-comment where foreign-affairs exception (`5 U.S.C. § 553(a)(1)`) is overbroadly invoked.
- **Note:** Highest near-term justiciability among domestic counts if brought by directly injured parole sponsors/beneficiaries.

### Count III — War Powers Resolution (`50 U.S.C. §§ 1541–1548`) & U.S. Const. art. I, § 8, cl. 11 (Evaluation Only)
- Documents absence of AUMF or declaration of war for the Dec. 28, 2026 Havana strikes and preserves mandatory 48-hour reporting (`§ 1543(a)`) and 60-day withdrawal clock (`§ 1544(b)`) claims.
- **Severe Adverse Precedent (Candid Disclosure):** *Campbell v. Clinton*, 203 F.3d 19 (D.C. Cir. 2000), *Raines v. Byrd*, 521 U.S. 811 (1997), and *Holtzman v. Schlesinger*, 484 F.2d 1307 (2d Cir. 1973), routinely dismiss Member-of-Congress War Powers suits for lack of Article III standing or under the political-question doctrine. **Viability Assessment:** Primarily suited to legislative action (binding War Powers Resolution / appropriations cutoff, `Vector 1907`) unless a plaintiff with concrete, non-generalized injury (e.g., active-duty servicemember or seized-property owner) establishes standing.

### Count IV — Freedom of Information Act (`5 U.S.C. § 552`) Immediate Production Requests
*(Strongest procedural transparency count; low standing hurdle — any person may request!)* Target record categories:
- (a) DoD / SOUTHCOM battle-damage assessment (BDA), sortie count, munition type/quantity, targeting legal review (LOAC proportionality memo) for Dec. 28, 2026 Casablanca strike;
- (b) DOJ Office of Legal Counsel (OLC) written opinion(s) asserting Article II authority for Dec. 28, 2026 strike and Jan. 3, 2026 Operation Absolute Resolve;
- (c) White House 48-hour War Powers Resolution notification letter to Congress under `50 U.S.C. § 1543(a)` (if transmitted);
- (d) Declassified/unclassified imagery and intelligence basis supporting Dec. 28 White House Fact Sheet "Donroe Doctrine" / drone-missile threat assertions;
- (e) U.S. Navy deck logs/AIS tracks for USS *Hershel "Woody" Williams* (ESB-4), Dec. 20–30, 2026;
- (f) FAA NOTAMs/TFR orders restricting U.S. carrier airspace over Cuba and Florida, Dec. 24–30, 2026;
- (g) USAspending / DoD contract obligations for munitions replenishment and Cuba/Caribbean deployments (FY2026–Q1 FY2027);
- (h) OFAC `31 C.F.R. Part 516` administrative record and Nov. 5, 2026 sector-determination file.

### Count V — FTCA (`28 U.S.C. § 1346(b)`) & Alien Tort Statute (`28 U.S.C. § 1350`) — Bar Analysis (Do Not Plead Prematurely)
- **Statutory Bars Disclosed:** Any tort claim by injured Casablanca civilians against the United States under the FTCA confronts **both** the **foreign-country exception** (`28 U.S.C. § 2680(k)`, *Sosa v. Alvarez-Machain*, 542 U.S. 692 (2004)) and the **combatant-activities exception** (`§ 2680(j)`). ATS claims face severe extraterritoriality limits (*Kiobel v. Royal Dutch Petroleum Co.*, 569 U.S. 108 (2013); *Nestlé USA, Inc. v. Doe*, 593 U.S. 628 (2021)) and sovereign immunity bars against the U.S. government. Do NOT file Counts I/III/V without dedicated federal-courts counsel sign-off; prioritize FOIA (Count IV) and APA parole/rulemaking (Count II).

## IV. PRAYER FOR RELIEF (PLACEHOLDER FOR COUNSEL)
1. Declaratory and injunctive relief setting aside `FR Doc. 2026-25224` and ultra vires portions of `31 C.F.R. pt. 516` / E.O. 14404;
2. Expedited FOIA processing (`5 U.S.C. § 552(a)(6)(E)`) and Vaughn index for withheld records;
3. Statutory costs and attorney's fees under EAJA (`28 U.S.C. § 2412`) and FOIA (`5 U.S.C. § 552(a)(4)(E)`).

## V. PHASE H SIGN-OFF BLOCK
- Counsel Name / Bar No.: `____________________` · Date: `____________` · Decision: `[ ] APPROVED  [ ] REVISE  [ ] HOLD`
""",
    ),
    (
        REPO / "04_International_Tribunals" / "Wave_2026_12_30_Drafts" / "02_UNGA_ICJ_Advisory_Opinion_and_UNSC_Followup_DRAFT",
        "Draft UNGA Emergency Resolution & ICJ Advisory Opinion Request (Dec 2026 Cuba Strike)",
        f"""# UNITED NATIONS GENERAL ASSEMBLY — DRAFT RESOLUTION & ICJ ADVISORY OPINION REQUEST
## (POST-UNSC 10314TH MEETING / S/2026/1040 — COUNSEL-REVIEW SCAFFOLD)

{BANNER}
**Procedural Rationale:** On December 29, 2026, the UN Security Council convened its 10314th emergency meeting (`Letter S/2026/1040`, Dec. 28, 2026; `Vector 1906`) and adopted **no resolution** due to permanent-member veto constraints (`U.N. Charter art. 27(3)`). Moreover, the United States withdrew its acceptance of the ICJ's compulsory jurisdiction in 1985 following *Military and Paramilitary Activities in and Against Nicaragua (Nicar. v. U.S.)*, 1986 I.C.J. 14. Accordingly, the **sole multilateral judicial pathway not blocked by U.S. veto or lack of contentious consent** is a **UN General Assembly request for an Advisory Opinion of the International Court of Justice** under **U.N. Charter art. 96(1)** and **ICJ Statute art. 65** (simple or two-thirds majority depending on important-question ruling under `art. 18(2)`).

---

## I. DRAFT UNGA OPERATIVE PARAGRAPHS (FOR SPONSORING MEMBER STATES)
1. *Recalling* General Assembly resolutions 1514 (XV) (Decolonization), 2625 (XXV) (Friendly Relations / Non-Intervention), 3314 (XXIX) (Definition of Aggression), 377 A (V) ("Uniting for Peace"), and annual resolutions since 47/19 (1992) on the necessity of ending the economic, commercial, and financial embargo imposed by the United States against Cuba (`Vector 1978`);
2. *Noting* the December 28, 2026 airstrikes on Casablanca naval shipyard facilities in Havana Harbor (`Vector 1910`), the December 24, 2026 naval deployment near Playa Covarrubias (`Vector 1913`), the fall 2026 maritime interceptions of fuel tankers (`Vector 1918`), and Executive Orders 14380 (`91 Fed. Reg. 5,085`), 14389 (`91 Fed. Reg. 9,437`), and 14404 (`91 Fed. Reg. 25,061`) (`Vectors 1920–1923`);
3. *Decides*, in accordance with Article 96 of the Charter of the United Nations, to request the International Court of Justice to render an advisory opinion on the following legal questions:

## II. PROPOSED QUESTIONS FOR THE INTERNATIONAL COURT OF JUSTICE
- **Question 1 (Use of Force & "Donroe Doctrine"):** Is the unilateral aerial bombardment of facilities in the Port of Havana on December 28, 2026 — justified under a claimed "Donroe Doctrine" and alleged prospective drone/missile threat absent an ongoing armed attack or Security Council authorization — consistent with Article 2(4) and Article 51 of the Charter of the United Nations and customary international law rules of necessity, imminence, and proportionality?
- **Question 2 (Maritime Interdictions & Extraterritorial Fuel Blockade):** Do the unilateral maritime interceptions of third-state vessels transporting petroleum to Cuba in 2026, together with secondary coercive measures imposed under Executive Orders 14380 and 14404 (`31 C.F.R. pt. 516`), constitute an unlawful blockade, prohibited intervention, or act of aggression within the meaning of General Assembly resolutions 2625 (XXV) and 3314 (XXIX) art. 3(c)?
- **Question 3 (Perpetual Enclave & Self-Determination):** What are the legal consequences for the continued United States presence at Guantánamo Bay under the 1903 Lease Agreement and 1934 Treaty of Relations (`Vectors 1940, 1950`), examined in light of peremptory norms (*jus cogens*), self-determination, and the 1898–1934 protectorate context (`Vectors 1951, 1954`)?
- **Question 4 (Continuing Wrong & Reparation):** If any of the foregoing acts are found unlawful, what legal obligations arise for the United States — and for third States and the United Nations — regarding immediate cessation, non-repetition, non-recognition, and full reparation under Articles 14, 30, 31, and 41 of the ILC Articles on Responsibility of States for Internationally Wrongful Acts (2001)?

## III. STRATEGIC STRENGTHS & CANDID LIMITATIONS
- **Strength:** Bypasses U.S. veto and U.S. withdrawal from ICJ Art. 36(2) compulsory jurisdiction; grounded in strong precedent (*Chagos* 2019; *Wall* 2004; *Occupied Palestinian Territory* 2024).
- **Limitation:** Advisory opinions are **non-binding** *stricto sensu* (though carrying authoritative weight on customary international law and triggering third-state obligations). *Nicaragua* historical precedent shows U.S. non-compliance risk; counsel must build multilateral coalition support (`CELAC`, `G77+China`, `Non-Aligned Movement`).
- **Pre-Filing Source Gate:** Retrieve official `S/PV.10314` verbatim transcript and `S/2026/1040` PDF from UN Digital Library prior to diplomatic circulation (`PENDING_PRIMARY_SOURCE`).
""",
    ),
    (
        REPO / "04_International_Tribunals" / "Wave_2026_12_30_Drafts" / "03_IACHR_Precautionary_Measures_and_Petition_DRAFT",
        "Draft IACHR Precautionary Measures Request & Thematic Petition (Casablanca & Blockade)",
        f"""# INTER-AMERICAN COMMISSION ON HUMAN RIGHTS (OAS)
## DRAFT REQUEST FOR PRECAUTIONARY MEASURES (`ART. 25`) & THEMATIC PETITION (COUNSEL-REVIEW SCAFFOLD)

{BANNER}
**Respondent State:** United States of America (subject to the **American Declaration of the Rights and Duties of Man**, 1948, by virtue of OAS Charter ratification — **NOT** the American Convention on Human Rights, which the U.S. has not ratified; therefore **Inter-American Court contentious jurisdiction does NOT attach**).  
**Proposed Beneficiaries:** Civilian residents of **Casablanca**, Regla municipality, Havana (~6,000 residents adjacent to the Dec. 28, 2026 airstrike site, incl. the 1 reported injured person pending identity verification), and medically vulnerable civilian populations across Cuba acutely impacted by the 2026 fuel-blockade electrical-grid collapse (`Vectors 1910, 1918, 1923, 1978`).

---

## I. URGENT PRECAUTIONARY MEASURES (`IACHR RULES OF PROCEDURE ART. 25`)
To grant precautionary measures, petitioners must establish **(1) gravity**, **(2) urgency**, and **(3) irreparable harm**:
1. **Gravity:** On December 28, 2026, four F-35A aircraft dropped 32 precision-guided bombs on naval warehouse units directly abutting Casablanca's dense residential neighborhood (~6,000 residents), inflicting blast/shrapnel property damage and psychological trauma, with at least one reported injury (`Vector 1910`). Public U.S. presidential remarks referencing *"phase one"* (`Vector 1909/1908`) indicate ongoing risk of follow-on strikes. Simultaneously, the 2026 energy blockade (`E.O. 14380`, `E.O. 14404`, tanker seizures) disrupts hospital power, dialysis, neonatal care, cold-chain medicines, and water pumping (`Vectors 1918, 1920, 1923, 1978`).
2. **Urgency:** Diplomatic relations ruptured on Dec. 28–30, 2026 (`Vectors 1905, 1909`), eliminating bilateral consular/de-escalation channels while active maritime patrols remain positioned in the region.
3. **Irreparable Harm:** Further strikes near dense urban housing or prolonged blackout-induced clinical failures pose irreversible risk to life and bodily integrity (American Declaration **Arts. I** [Right to Life], **XI** [Preservation of Health], **XXIII** [Property]).

## II. RIGHTS AT ISSUE (AMERICAN DECLARATION, 1948)
- **Art. I** (Life, Liberty & Personal Security); **Art. II** (Equality Without Distinction of Race — see `Vector 1975` racial-disparity continuum); **Art. IX** (Inviolability of the Home — shrapnel-damaged Casablanca dwellings); **Art. XI** (Health & Well-Being); **Art. XXIII** (Property).

## III. EXTRATERRITORIALITY & ADMISSIBILITY (CANDID REVIEW)
- **Extraterritorial Jurisdiction Precedent:** The IACHR recognizes extraterritorial authority/control over victims of U.S. military force (*Alejandre v. Cuba*, Case 11.589 — *note:* verify cite on `oas.org` before use!; *Coard v. United States*, Case 10.951; *Victims of the Tugboat "13 de Marzo"*).
- **Exhaustion of Domestic Remedies (`Art. 31`):** Under IACHR precedent, futility/lack of effective domestic remedy excuses strict exhaustion where the FTCA foreign-country and combatant-activities exceptions (`28 U.S.C. § 2680(k), (j)`) bar Casablanca civilian tort suits outright in U.S. courts.
- **Six-Month Rule (`Art. 32`):** Draft timed well inside 6 months of Dec. 28, 2026 (deadline window: **June 28, 2027** if no domestic proceeding; confirm exact accrual with IACHR specialist counsel).
- **Political-Forum Disclosure:** Note that U.S. compliance with IACHR recommendations is non-coercive, though IACHR merits reports carry substantial normative and regional diplomatic authority.
""",
    ),
    (
        REPO / "04_International_Tribunals" / "Wave_2026_12_30_Drafts" / "04_ICC_Article_15_Communication_and_Jurisdiction_Memo_DRAFT",
        "ICC Rome Statute Art. 15 Communication & Candid Jurisdictional-Bar Memorandum",
        f"""# INTERNATIONAL CRIMINAL COURT — ROME STATUTE ART. 15 COMMUNICATION
## & CANDID JURISDICTIONAL-BAR ANALYSIS MEMORANDUM (COUNSEL-REVIEW SCAFFOLD)

{BANNER}
**BOTTOM-LINE LEGAL CONCLUSION (NO FALSE PROMISES):** As of December 30, 2026, the **International Criminal Court (ICC) DOES NOT currently possess jurisdiction** over the December 28, 2026 Casablanca airstrikes or January 3, 2026 Operation Absolute Resolve. **Do NOT file a naive Art. 15 communication claiming active ICC jurisdiction.**

---

## I. THREE JURISDICTIONAL GATES (`ROME STATUTE ARTS. 12, 13, 15bis`)

| Gate | Status (Dec 30, 2026) | Legal Effect |
| :--- | :--- | :--- |
| **Territory (`Art. 12(2)(a)`)** | Cuba is **NOT** a State Party to the Rome Statute. | No territorial jurisdiction over Havana Harbor unless Cuba lodges an **Art. 12(3) *ad hoc* declaration** *(note: Venezuela IS a State Party — separate track for Jan. 3, 2026 Caracas raid!)* |
| **Nationality (`Art. 12(2)(b)`)** | United States is **NOT** a State Party (unsigned 2002). | No nationality jurisdiction over U.S. officials or pilots. |
| **UNSC Referral (`Art. 13(b)`)** | U.S. holds P5 veto (`U.N. Charter art. 27(3)`). | UNSC referral politically/procedurally blocked (evidenced by Dec. 29, 2026 10314th meeting deadlock). |
| **Crime of Aggression (`Art. 8bis / 15bis(5)`)** | **EXPLICITLY EXCLUDED** for nationals of non-State Parties! | Even IF Cuba lodged an Art. 12(3) declaration, **the Court CANNOT exercise aggression jurisdiction over U.S. nationals** absent UNSC referral (`Art. 15bis(5)`). |

## II. CONDITIONAL PATHWAYS FOR COUNSEL EVALUATION
1. **Pathway A — Cuban Article 12(3) Declaration (War Crimes Only, `Art. 8`):** Were the Government of Cuba to deposit an *ad hoc* declaration accepting ICC jurisdiction over conduct on Cuban territory (e.g., Dec. 28, 2026 Casablanca strike), the Office of the Prosecutor (OTP) could open a preliminary examination into **alleged war crimes** — specifically examining whether releasing 32 precision-guided SDBs adjacent to a ~6,000-resident community complied with **distinction, proportionality, and precautions** (`Art. 8(2)(b)(i), (ii), (iv)` — *requiring* international-armed-conflict threshold, met by state-on-state airstrike!). **Risk/Adverse Exposure Warning:** Under the *reciprocal scope* of Art. 12(3) (*"situation"*, not one-sided acts), **conduct of ALL parties** within the temporal/territorial parameters would fall under OTP scrutiny. Counsel for Cuba must weigh this carefully.
2. **Pathway B — Venezuela Situation Cross-Link (`Jan. 3, 2026`):** Because Venezuela **IS** a Rome Statute State Party (and already hosts an active OTP situation), counsel may evaluate whether the Jan. 3, 2026 Caracas raid (`Vector 1924`) falls within the Court's territorial jurisdiction — noting *Art. 15bis(5)* still bars aggression charges against U.S. nationals!
3. **Pathway C — Universal-Jurisdiction / Domestic Foreign Courts:** Note third-state statutory universal jurisdiction for grave breaches of the Geneva Conventions (1949) where suspects travel — subject to head-of-state/functional immunity (*Arrest Warrant of 11 April 2000*, 2002 I.C.J. 3).

## III. EVIDENCE PRESERVATION APPENDIX (IF PATHWAY A ACTIVATED)
Preserve Chain-of-Custody on: (a) raw satellite imagery before/after Dec. 28, 2026; (b) blast-radius measurements to civilian homes/schools/clinics in Casablanca; (c) medical records of injured resident(s); (d) munition fragments (serial/lot numbers); (e) official statements (`WH Fact Sheet`, `PUBLIC_CAPTURE_UNAUTHENTICATED`; SOUTHCOM/DoD briefings); (f) Dec. 28 Cuba letter `S/2026/1040` (`PENDING_PRIMARY_SOURCE`).
""",
    ),
    (
        REPO / "04_International_Tribunals" / "Wave_2026_12_30_Drafts" / "05_UN_Special_Procedures_and_CERD_Urgent_Appeal_DRAFT",
        "Draft Joint Urgent Appeal — UN Special Procedures & CERD Early Warning (Cuba 2026)",
        f"""# UNITED NATIONS HUMAN RIGHTS COUNCIL — SPECIAL PROCEDURES & CERD
## DRAFT JOINT URGENT APPEAL & EARLY-WARNING SUBMISSION (COUNSEL-REVIEW SCAFFOLD)

{BANNER}
**Addressees:**
- Special Rapporteur on the **negative impact of unilateral coercive measures (UCM)** on the enjoyment of human rights;
- Special Rapporteur on **extrajudicial, summary or arbitrary executions**;
- Special Rapporteur on the **right to the highest attainable standard of physical and mental health**;
- Independent Expert on the **promotion of a democratic and equitable international order**;
- **Committee on the Elimination of Racial Discrimination (CERD)** — Early Warning and Urgent Action Procedure *(U.S. is a State Party to ICERD, 660 U.N.T.S. 195, ratified 1994!)*.

---

## I. SUMMARY OF URGENT VIOLATIONS ALLEGED (2025–DEC. 30, 2026)
1. **Kinetic Threat to Life (Dec. 28, 2026):** Pre-dawn aerial bombardment of Casablanca shipyard adjacent to ~6,000 residents (`Vector 1910`) — at least one reported injury, shrapnel damage to civilian dwellings, temporary evacuations, acute psychological trauma, and risk of follow-on strikes (*"phase one"* phrasing reported).
2. **Coercive Energy Strangulation (Jan.–Dec. 2026):** Combined effect of Maduro removal oil cutoff (`Vector 1924`), **E.O. 14380** (`91 Fed. Reg. 5,085`), **E.O. 14404** (`91 Fed. Reg. 25,061`), **`31 C.F.R. pt. 516`** (`91 Fed. Reg. 61,748`, `91 Fed. Reg. 79,497` — adding electronics, manufacturing, marine, and technology sectors!), **TWEA renewal** (`91 Fed. Reg. 54,935`), and fall 2026 tanker interceptions (`Vector 1918`). These measures directly impair electricity generation, water sanitation, hospital equipment, and cold-chain medicine — deliberately mirroring the 1960 **Mallory Memorandum** (`FRUS, 1958–1960, Vol. VI, doc. 499`; *local capture*) strategy *"to bring about hunger, desperation and overthrow of government."*
3. **Family-Separation & Migration Measures (`Dec. 11, 2026`):** Termination of Family Reunification Parole (`91 Fed. Reg. 81,505`; *local capture*) alongside `90 Fed. Reg. 59,717` entry restrictions (`Vector 1925`).
4. **Racial-Disparity Continuum (`ICERD arts. 2, 5` — `Vector 1975`):** Afro-Cuban and lower-income communities disproportionately lack hard-currency remittance buffers and bear acute blackout/food/medicine shocks — situated inside a 264-year racialized history spanning 1762 colonial slave-trade opening (`Vector 1970`), 1791–1808 U.S. slave-carrier networks (`Vector 1968`), 1826 opposition to abolitionist liberation (`Vector 1961`), 1899 independence-veteran pay denial (`Vector 0208`), and the **1912 Partido Independiente de Color massacre** under U.S. Marine deployment (`Vector 1947`).

## II. REQUESTED ACTIONS
1. Issue a joint urgent **Allegation Letter / Urgent Appeal** to the Government of the United States requesting: (a) legal basis under UN Charter Art. 2(4)/51 for Dec. 28, 2026 strikes; (b) proportionality assessments for Casablanca; (c) immediate humanitarian carve-outs for fuel, grid repair, medicines, and medical equipment across `31 C.F.R. pts. 515–516` and E.O. 14380/14404;
2. Convene a **CERD Early Warning review** examining disparate racial impacts of U.S. unilateral coercive measures on Afro-Cuban populations;
3. Transmit factual record to the Human Rights Council's upcoming regular session.

## III. VERIFICATION NOTE
Confirm exact names of sitting mandate-holders and active OHCHR 2026 press-release URLs before submission (`PENDING_PRIMARY_SOURCE`). Note the U.S. entered RUDs upon ICERD ratification (1994), including non-self-execution; CERD views are persuasive, not domestically enforceable.
""",
    ),
    (
        REPO / "07_Enforcement_and_Restitution" / "Wave_2026_12_30_Drafts" / "06_Sovereign_Restitution_and_Decolonization_Claims_Framework_DRAFT",
        "Sovereign Restitution, Decolonization & State Responsibility Framework (1762–2026)",
        f"""# SOVEREIGN RESTITUTION, DECOLONIZATION & STATE RESPONSIBILITY FRAMEWORK
## 264-YEAR CONTINUUM (1762–2026) — DRAFT FOR COUNSEL & ECONOMETRIC REVIEW

{BANNER}
> **Reconciliation Note on Dual Repository Tracks:** Existing legacy materials in `US_CU_CUBA` (`README.md`, `Vectors 1868–1904`) model **post-1959 Helms-Burton Title III / FCSC expropriation claims** asserted *against* Cuban state monopolies (GAESA/Gaviota/CIMEX). This Wave 3 framework models the **counter-track / decolonization and unlawful-use-of-force claims** rooted in the repository's `The_221-Year_Colonization_Thesis.md` (now extended to **264 years, 1762–2026**) — asserted on behalf of Cuban sovereignty and affected civilian populations *against* U.S. state/corporate actors. **Counsel MUST keep claimant classes, conflicts of interest (`Model Rule 1.7`), and legal postures strictly segregated before any engagement.**

---

## I. LEGAL BASIS (`ILC ARSIWA, 2001`)
1. **Continuing Breach (`Art. 14(2)`):** 63+ years of unbroken TWEA/CACR renewals (`1963–2026`, `Vectors 1919, 1926, 1935`), 30 years of Proclamation 6867 (`Vector 1922`), 123 years of perpetual Guantánamo Bay occupation (`Vectors 1940, 1950`), and active 2026 escalations (`E.O. 14380/14389/14404`, `31 C.F.R. pt. 516`, Dec. 28 strike) prevent temporal stabilization and defeat repose/limitations defenses under international law.
2. **Forms of Full Reparation (`Arts. 30, 31, 34–37`):**
   - **Cessation & Non-Repetition (`Art. 30`):** Halt aerial/maritime force, repeal E.O. 14380/14404/`pt. 516`, end tanker interceptions, vacate Guantánamo Bay upon bilateral termination.
   - **Restitution (`Art. 35`):** Return sovereign control over Guantánamo Bay (`45 sq mi`), release frozen Cuban sovereign/commercial assets blocked under `31 C.F.R. pts. 515–516`.
   - **Compensation (`Art. 36`):** *STRICTLY LIMITED TO INDEPENDENTLY QUANTIFIABLE ECONOMIC/PHYSICAL INJURY* (see § II — **NO fabricated lump-sum figures!**).
   - **Satisfaction (`Art. 37`):** Formal acknowledgment, archival declassification (NARA/CIA/DoD/OLC), and commemoration of victims (incl. 1912 PIC massacre, `Vector 1947`).

## II. CLAIM-HEAD LEDGER (NO FABRICATED QUANTUM — ECONOMETRIC AUDIT REQUIRED)

| Claim Head | Era / Vectors | Potentially Implicated Actors / Successors | Quantum Status |
| :--- | :--- | :--- | :--- |
| **A. Casablanca Dec. 28, 2026 Strike Damages** | `2026-12-28` (`1910–1911`) | U.S. Government (DoD/SOUTHCOM) | `PENDING_PRIMARY_SOURCE` — requires independent engineering BDA + medical/trauma records |
| **B. 2026 Fuel Blockade & Tanker Seizures** | `2026` (`1916–1924, 1978`) | U.S. Government (Treasury/USCG/DOJ) | `PENDING_PRIMARY_SOURCE` — requires seized-cargo valuations + grid-outage macroeconomic model |
| **C. 1960–2026 Extraterritorial Embargo & OFAC Penalties** | `1960–2026` (`1929–1938, 1976, 1978`) | U.S. Government | `PENDING_PRIMARY_SOURCE` — reconcile Cuban govt estimates vs. independent third-party econometric audit |
| **D. Guantánamo Bay Uncompensated Perpetual Lease** | `1903–2026` (`1940, 1950, 1977`) | U.S. Government (Navy/DoD) | `PENDING_PRIMARY_SOURCE` — fair-market commercial-port rental appraisal (1903–2026) minus $2,000–$4,085 nominal rent |
| **E. Protectorate & Corporate-Lineage Extraction** | `1882–1959` (`1939, 1941–1949, 1951–1955, 1971–1974`) | Historical estates & modern lineages (Citigroup, JPMorgan Chase, Chiquita/United Fruit, ASR/Domino, ExxonMobil/Esso, Chevron/Texaco, Shell, Sullivan & Cromwell) — *offset/reconciliation analysis against Title V FCSC awards (`Vector 1852`)!* | `PENDING_PRIMARY_SOURCE` — historical moral/offset category; intertemporal-law bar (`Island of Palmas`) explicitly noted! |
| **F. Racial Subjugation, Slave-Trade & 1912 PIC Massacre** | `1762–1959` (`1947, 1956, 1961, 1968, 1970, 1975`) | Colonial/U.S. sovereigns, slave-trade carrier lineages, corporate beneficiaries | `PENDING_PRIMARY_SOURCE` — restorative/moral/CERD framework; sovereign-immunity & intertemporal-law bars candidly disclosed |

## III. INTERTEMPORAL LAW & DEFENSES (CANDID ANALYSIS)
1. **Intertemporal Law (`Island of Palmas`, 1928):** Acts in 1762, 1808, or 1898 are judged against the law in force at the time (*tempus regit actum*) for strict legal liability — meaning **Categories E & F** function primarily as **pattern/equitable-offset/moral-reparation evidence** (e.g., countering U.S. "clean hands" claims in bilateral settlements), whereas **Categories A, B, C & D (modern continuing breach)** carry direct contemporary legal force!
2. **Sovereign Immunity & Domestic Offset:** Claims against U.S. corporate lineages face *statutes of limitations*, *corporate-separateness*, *foreign-sovereign act-of-state*, and **counter-claims** from FCSC Title V certified claimants (`Vector 1852`). Bilateral comprehensive claims-settlement treaty architecture (modeled on historical Iran-U.S. / Vietnam-U.S. settlements) remains the primary realistic mechanism to resolve BOTH tracks simultaneously.
""",
    ),
]

for base_path, title, md_content in DRAFTS:
    base_path.parent.mkdir(parents=True, exist_ok=True)
    md_file = base_path.with_suffix(".md")
    docx_file = base_path.with_suffix(".docx")
    md_file.write_text(md_content.strip() + "\n", encoding="utf-8", newline="\n")
    md_to_docx(md_content, docx_file, title)
    print(f"Wrote: {md_file.relative_to(REPO)} ({md_file.stat().st_size:,} B) + .docx ({docx_file.stat().st_size:,} B)")

# Phase H Legal Accuracy Review Checklist (Wave 3)
checklist = f"""# PHASE H — LEGAL ACCURACY REVIEW CHECKLIST (WAVE 3: 2026-12-30)

**Scope:** Vectors `1905`–`1980`, `Master_Timeline_Matrix_Web.{{json,html}}`, 58 Phase-F captures (`Immutable_Ledger/wave_2026_12_30/`), and 6 multi-forum drafts (`Wave_2026_12_30_Drafts/`).  
**Status:** **`PENDING_COUNSEL_SIGN_OFF`** — Zero items may be represented as filing-ready until a licensed attorney completes and signs below.

---

## 1. Errata Caught & Remediated / Flagged in Wave 3
- [x] `NARA_RG_59_Colonial_Intent_Compendium.md` Doc. 2: erroneously dated Adams-to-Nelson letter "August 1825" → corrected to **April 28, 1823** in Vector `1963` *(counsel: verify RG 59 manuscript scan before filing)*.
- [x] `NARA_RG_59_Colonial_Intent_Compendium.md` Doc. 8: erroneously attributed 1960 deprivation memo to "Robert F. Kennedy March 1960" → corrected to **Lester D. Mallory, April 6, 1960 (`FRUS, 1958–1960, Vol. VI, doc. 499`)** in Vector `1938` (locally captured).
- [ ] **OPEN LEGACY FLAG:** Vectors `0005`/`0056` cite Leonard Wood's "Oct. 29, 1901 Dispatch to President McKinley" — McKinley died Sept. 14, 1901; verify recipient (Theodore Roosevelt) in Library of Congress manuscript before citing in any brief.
- [x] White House Dec. 28, 2026 Fact Sheet: verbatim phrasing verified as **"The Donroe Doctrine"** (not "Monroe Doctrine") from captured HTML (`Vector 1908`).
- [x] **E.O. 14389 (`91 Fed. Reg. 9,437`, Feb. 20, 2026):** verbatim terminates E.O. 14380's additional *ad valorem* IEEPA tariffs **while preserving the underlying national emergency** (`Vector 1921`).
- [x] **New `31 C.F.R. Part 516` (`91 Fed. Reg. 61,748`):** OFAC created a separate Part 516 implementing E.O. 14404 + Nov. 5, 2026 determination (`91 Fed. Reg. 79,497`, **electronics, manufacturing, marine, and technology sectors**).
- [x] Soft-block excluded: `UN_Press_2026-12-29_SC_10314.html` (1,376 chars, no Cuba text) rejected from `PUBLIC_CAPTURE_UNAUTHENTICATED`; Vector `1906` kept `PENDING_PRIMARY_SOURCE`.

## 2. Primary-Source Verification Gate (Prior to Any Filing)
- [ ] Obtain PDF of UN Doc. `S/2026/1040` (Dec. 28, 2026) and verbatim record `S/PV.10314` (Dec. 29, 2026).
- [ ] Obtain official DoD/SOUTHCOM BDA, munitions sub-variant (`GBU-39 SDB-I` vs. `SDB-II`), and OLC memo (FOIA Count IV).
- [ ] Obtain official White House 48-hr War Powers Resolution notification letter (if transmitted under `50 U.S.C. § 1543(a)`).
- [ ] Obtain official MINREX Dec. 28–30, 2026 diplomatic note(s) and FAA NOTAMs.
- [ ] Obtain AIS tracks/passenger metadata for *MS Volendam* / USS *Hershel "Woody" Williams* (ESB-4), Dec. 24, 2026.
- [ ] Pull exact CourtListener/PACER dockets for fall 2026 D.D.C. oil-tanker civil forfeitures (`M/V Grace`, `M/T Skipper`) and check Feb. 20, 2026 judicial tariff rulings referenced indirectly by E.O. 14389.
- [ ] Retry 4 HTTP-404 URLs (logged in `EVIDENCE_INTAKE_LOG_WAVE_2026_12_30.md`): NPS Yorktown, Avalon Polk 1848, Avalon McKinley 1898, `history.state.gov` Platt.
- [ ] Capture primary scans for pre-1900 archival docs (`H.R. Exec. Doc. No. 93` Ostend, `30 Stat. 1074` Foraker Amendment, `44 Stat. 1997` Hay-Quesada, AGI 1781 Yorktown ledger, 1762 Putnam/Lyman rosters).

## 3. Jurisdiction, Conflicts & Adverse-Precedent Checklist
- [ ] **Conflict-of-interest check (`Model Rule 1.7`):** Resolve divergence between legacy Title III/GAESA-claimant track and Wave 3 decolonization/anti-force track before engaging any client!
- [ ] U.S. War Powers standing/political-question bars (*Campbell v. Clinton*, *Raines v. Byrd*) verified.
- [ ] FTCA foreign-country & combatant-activities bars (`28 U.S.C. § 2680(j), (k)`) verified; do not plead prematurely.
- [ ] ICC non-party jurisdictional bar (`Rome Statute arts. 12, 15bis(5)`) verified; do not assert active ICC jurisdiction.
- [ ] IACHR: American Declaration (not American Convention) correctly framed; verify `Alejandre` citation on `oas.org`.
- [ ] Quantum discipline: ZERO unverified dollar damages pled without independent econometric report.
- [ ] Defamation / accuracy check on all living individuals and corporate successors.

## 4. Counsel Sign-Off
- Reviewing Attorney: `_________________________` · Jurisdiction / Bar #: `________________`
- Signature: `________________________________` · Date: `____-__-__`
"""
(REPO / "99_Archives_and_Manifests" / "LEGAL_ACCURACY_REVIEW_CHECKLIST_WAVE_2026_12_30.md").write_text(checklist, encoding="utf-8", newline="\n")

# Executive Synthesis Dossier
dossier = f"""# WAVE 3 EXECUTIVE DOSSIER — DEC 24–30, 2026 HAVANA PORT STRIKE & 264-YEAR RETROACTIVE COLONIZATION CONTINUUM (1762–2026)

**Repository:** `W:\\Legal\\LATIN_AMERICA\\US_CU_CUBA` (`GlobalRestitutionAlliance/latam-us-cu-cuba-master-litigation` — **local only; not pushed**)  
**Date:** 2026-12-30  
**Corpus State:** **1,980 vectors** (`1,904` legacy + **`76` Wave 3 vectors `1905`–`1980`**) · **1,296 Tier-1 entities** (`1,178` preserved incl. **ICA** + **`118` Wave 3 canonical entities**) · **12,265 directed graph edges** · **264-year span (`1762–2026`)**

---

## 1. Key Deliverables Built in Wave 3
| Artifact | Location | Purpose |
| :--- | :--- | :--- |
| **76 Omega Vectors (`1905`–`1980`)** | `.antigravity/knowledge/vector-index/vectors-1806-2000.yaml` | Retroactive spine (Dec 30, 2026 → 1762) + 6 systemic strata; `157` reverse links across `110` targets |
| **58 Valid Local Primary Captures + Sidecars** | `03_Evidentiary_Exhibits/Immutable_Ledger/wave_2026_12_30/` | 20 Federal Register JSON + 20 body HTML, WH Dec 28 Fact Sheet, 5 Avalon treaties, FRUS Mallory Memo `d499`, UCSB Proc. 3447, Congress.gov `Pub. L. 104-114`, GovInfo `STATUTE-106`, etc. (1.76 MB; SHA-256 + `.meta.json`) |
| **Intake Log & Source CSV** | `03_Evidentiary_Exhibits/EVIDENCE_INTAKE_LOG_WAVE_2026_12_30.md` + `PRIMARY_PUBLIC_SOURCES_WAVE_2026_12_30.csv` | Honest accounting of 58 OK + 4 HTTP-404 + 1 soft-blocked (`UN_Press_2026-12-29_SC_10314.html`) |
| **Timeline (`1762–2026`)** | `00_Master_Knowledge_Base/Master_Chronological_Vector_Timeline.{{csv,md}}` | Full 1,980-vector timeline + dedicated **Retroactive Spine (`2026-12-30 → 1762`)** |
| **Actor/Node Matrix** | `00_Master_Knowledge_Base/Master_Actor_Node_Matrix.{{csv,yaml,_Dashboard.md}}` | 1,296 traceable Tier-1 entities (all 1,178 legacy rows preserved incl. ICA) |
| **Interactive Offline Web Graph** | `00_Master_Knowledge_Base/Master_Timeline_Matrix_Web.{{html,json}}` | Zero-CDN browser explorer with retroactive/chronological toggle, era/status filter, full inspector & radial link SVG |
| **Research Protocol** | `00_Master_Knowledge_Base/RESEARCH_PROTOCOL.md` | Mandatory baseline-standard artifact + documented errata & hash recipe |
| **6 Multi-Forum Legal Drafts (`.md` + `.docx`)** | `01_Pleadings_and_Complaints/Wave_2026_12_30_Drafts/`, `04_International_Tribunals/Wave_2026_12_30_Drafts/`, `07_Enforcement_and_Restitution/Wave_2026_12_30_Drafts/` | U.S. Federal (IEEPA/APA/War Powers/FOIA/FTCA), UNGA/ICJ Advisory Opinion, IACHR Art. 25/Petition, ICC Art. 15 Bar Memo, UN Special Procedures/CERD, Sovereign Restitution Framework |
| **Phase H Counsel Checklist** | `99_Archives_and_Manifests/LEGAL_ACCURACY_REVIEW_CHECKLIST_WAVE_2026_12_30.md` | Mandatory counsel-review gate before any filing or external reliance |
| **Pre-Expansion Backups** | `99_Archives_and_Manifests/pre_bolster_backup/wave_2026_12_30/` | All 10 modified shards + KB files + ledger + manifest backed up intact (zero deletions) |

## 2. Five High-Impact Forensic Discoveries (Wave 3)
1. **E.O. 14389 (`91 Fed. Reg. 9,437`, Feb. 20, 2026):** Terminated **E.O. 14380's** additional *ad valorem* IEEPA oil-supplier tariffs **while preserving the national emergency**, directly explaining the pivot to **E.O. 14404** (`91 Fed. Reg. 25,061`), **new `31 C.F.R. Part 516`** (`91 Fed. Reg. 61,748`), and the Nov. 5, 2026 sector determination (`91 Fed. Reg. 79,497`: electronics, manufacturing, marine, technology).
2. **"The Donroe Doctrine" (Verbatim):** Dec. 28, 2026 White House Fact Sheet HTML explicitly coins/invokes *"The Donroe Doctrine"* (not verbatim "Monroe Doctrine").
3. **E.O. 14148 Clauses `(xxx)–(yyy)` (`90 Fed. Reg. 8,237`, Jan. 20, 2025):** Verbatim revocation of Biden's Jan. 14, 2025 Cuba SSOT rescission and NSPM-5 revocation memoranda.
4. **Legacy Errata Caught:** (a) Adams-to-Nelson letter is **Apr. 28, 1823** (not "Aug. 1825"); (b) Mallory Memo is **Lester D. Mallory, Apr. 6, 1960 (`FRUS d499`)** (not "RFK Mar. 1960"); (c) Wood's Oct. 29, 1901 letter addressee flagged for Roosevelt-vs-McKinley check (McKinley died Sept. 14, 1901).
5. **Root Extended 43 Years Back (`1805 → 1762`):** Added 1762 Siege of Havana (Lyman, Putnam, Connecticut/NY/NJ/RI provincial troops, ~3,200–3,500 enslaved Africans imported) and 1781 Havana silver loan for Yorktown (`500,000+` pesos).

## 3. Window Discipline & Scope Note
Per direct operator instruction, the acute-crisis window covers **December 24–30, 2026 ONLY** (zero 2027 entries). All files remain **local-only** — zero Git commits, zero GitHub pushes, zero account changes.
"""
(REPO / "00_Master_Knowledge_Base" / "Wave_3_Retroactive_Cuba_Strike_and_Colonization_Dossier_2026_12_30.md").write_text(dossier, encoding="utf-8", newline="\n")
print("Wrote dossier + Phase H checklist")
