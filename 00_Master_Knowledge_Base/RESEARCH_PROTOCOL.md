# RESEARCH PROTOCOL — US–Cuba Master Litigation Nexus

**Standard:** `CUBA_BASELINE_STANDARD.md` (permanent, binding) · `AGENTS.md` §6 (10-Point Vector/Node Construction Doctrine)  
**Updated:** 2026-12-30 (Wave 3 Retroactive Spine: Dec 24–30, 2026 → 1762 Root)

## 1. Full-Continuum Sweep & Retroactive Branching
Every investigation treats the entire **264-year continuum (1762–2026)** as ONE evidentiary field combining:
1. **Retroactive primary spine** — starting from the acute trigger event (Dec 24–30, 2026 Port of Havana / Casablanca airstrike & diplomatic rupture) and tracing continuously backward to the earliest documented North American colonial intervention (1762 Siege of Havana, British-American provincial regiments & slave-trade opening).
2. **Horizontal branching strata** — fanning out from every historical node into actors, banks, corporations, law firms, military installations, racial-subjugation continuums, sanctions architectures, humanitarian records, and pretext/information-operations patterns.
3. **Sequential AND correlating graphs** — maintaining both chronological/retroactive tables (`Master_Chronological_Vector_Timeline.{csv,md}`) and bidirectional cross-era correlation graphs (`linked_vectors` + `Master_Timeline_Matrix_Web.{json,html}`).

## 2. Ten-Point Vector/Node Construction Doctrine
Every new vector requires: (1) multi-actor completeness; (2) follow-the-money (origins, flows, instruments, holdings, custody); (3) motive & quid-pro-quo (promised vs. delivered); (4) explicit beneficiary analysis (winners/losers/successors); (5) timeline placement (antecedents → event → aftermath → modern successors); (6) bidirectional `linked_vectors` wiring; (7) evidentiary omega metadata (documented SHA-256 recipe, FRE hooks, Bluebook citations, status, agent/authority, hardened date); (8) completeness bias (node set strictly increases; duplicates become distinct nodes); (9) post-expansion audit gate (0 field gaps, 0 hash mismatches, 0 duplicate IDs); (10) Tier 1/2/3 traceability discipline.

## 3. Evidentiary Status & Verification Rules (No Fabrication)
- `PUBLIC_CAPTURE_UNAUTHENTICATED`: Official public record downloaded locally into `03_Evidentiary_Exhibits/Immutable_Ledger/` with `.meta.json` sidecar (URL, final URL, HTTP status, content-type, bytes, FIPS 180-4 SHA-256, UTC `captured_at`, custodian, headers). Content spot-checked to exclude soft-blocks/404s.
- `PENDING_PRIMARY_SOURCE`: Fact, statute, archival record, or press report lacking a locally captured, hashed primary artifact. Never upgraded to `VERIFIED` without capture + human/counsel sign-off.
- `VERIFIED` / `AUTHENTICATED`: Reserved exclusively for locally hashed artifacts **plus** documented human custodial/counsel review (Phase H).
- **Zero fabrication:** No invented quotes, docket numbers, Federal Register pages, dollar figures, vote counts, or future events. All dates outside Dec 24–30, 2026 in the acute-crisis window are excluded (no 2027 monitoring entries).

## 4. Source-Family Diversity
Corroborate across distinct source families before relying in filings: (a) official government gazettes (Federal Register, Congress.gov, GovInfo, Statutes at Large, CFR); (b) diplomatic archives (NARA RG 59, FRUS, Yale Avalon Project, AGI Seville); (c) judicial dockets (CourtListener/RECAP, ICJ, IACHR); (d) multilateral bodies (UNSC `S/PV` & letters, UNGA resolutions, OHCHR/CERD); (e) corporate/financial disclosures (SEC, Moody's Manuals, FCSC Title V dockets, USAspending.gov); (f) independent press, OSINT, & arms-control experts.

## 5. Known Legacy Errata Caught During Wave 3 (2026-12-30)
1. **`NARA_RG_59_Colonial_Intent_Compendium.md` Doc. 2:** erroneously dated John Quincy Adams's "ripe fruit" letter to Hugh Nelson as "August 1825." Primary letter is **April 28, 1823** (see Vector `1963`).
2. **`NARA_RG_59_Colonial_Intent_Compendium.md` Doc. 8:** erroneously attributed the March/April 1960 economic-deprivation memorandum to "Robert F. Kennedy." Author is **Lester D. Mallory** (April 6, 1960, `FRUS, 1958–1960, Vol. VI, Cuba, doc. 499`; Eisenhower Administration — see Vector `1938`).
3. **Legacy Vectors `0005`/`0056`:** reference Gen. Leonard Wood's "October 29, 1901 Dispatch to President McKinley" — McKinley died Sept. 14, 1901; counsel must verify recipient (Theodore Roosevelt) against the original Library of Congress manuscript before citation (flagged in Vector `1951`).
4. **White House Dec 28, 2026 Fact Sheet terminology:** press summaries paraphrased "Monroe Doctrine," whereas the captured official HTML verbatim brands it **"The Donroe Doctrine"** (see Vector `1908`).
5. **E.O. 14380 tariff status:** **E.O. 14389** (Feb 20, 2026, `91 Fed. Reg. 9,437`) terminated E.O. 14380's additional *ad valorem* IEEPA tariffs **while preserving the underlying national emergency** (see Vector `1921`), directly framing the pivot to **E.O. 14404** / new **31 C.F.R. Part 516** (Vectors `1916`, `1917`, `1920`).

## 6. Documented Vector SHA-256 Recipe
```python
"|".join(f"{k}:{v[k]}" for k in sorted(v) if k != "sha256_hash" and v[k])
```
UTF-8 encoded, hashed via FIPS 180-4 SHA-256 (hex lowercase). Verified across all shards after every write.
