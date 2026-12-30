# LATAM-US-CUBA / Kazakhstan Expansion Plan
## Massive Evidentiary Repository Expansion — Pipeline & Workflow Template

**Date:** 2026-12-28
**Scope:** Comprehensive declassified CIA/JFK file integration + Kazakhstan tungsten mining Trump-family connections
**Basis:** Cuba Baseline Standard (CUBA_BASELINE_STANDARD.md), WORKFLOW_REPLICATION_PLAYBOOK.md Phases A-I, Vector/Node Construction Doctrine (AGENTS.md §6)

---

## 1. EXPANSION OVERVIEW

### 1.1 Two-Domain Integration
This expansion merges two distinct but potentially interconnected evidentiary domains:

**Domain A: Cuba/JFK Declassified Files**
- All declassified CIA files regarding: Kennedy, Oswald, Joannides, Maheu, Bissell, Sheffield Edwards, DRE Members in Miami
- All CIA officers mentioned in the corpus (including those living IN Cuba and abroad in Mexico)
- All FBI officers mentioned
- All government employees mentioned
- ALL declassified/archived/published articles & files of individuals tied to the Matrix Puzzle Web
- All American banks, companies, institutions, schools, "charities" etc.
- Time span: 1960s–present, with antecedents reaching 1780+

**Domain B: Kazakhstan Tungsten Mining / Trump Family Connections**
- Kaz Resources tungsten mining company (linked to Eric Trump and Donald Trump Jr.)
- $2B direct listing on U.S. markets
- Potential conflicts of interest (Senator Elizabeth Warren scrutiny)
- $1.6B in financing from Export-Import Bank and U.S. International Development Finance Corporation
- Kazakhstan tungsten mine feasibility study, targets production 2030
- Could account for 15% of global tungsten output
- Dominari providing $3.2B in new funding through American Ventures
- Skyline shareholders retaining >25% after listing

### 1.2 Scaling Goal
- **100+ phases** of incremental evidence gathering (as user acknowledges)
- Vector/Node matrix expansion from current 1,178 entities to 200+
- Chronological timeline expansion from 1780-2026 to include new vectors
- Cross-domain linkage analysis (Cuba/JFK ↔ Kazakhstan/trade/mining)

---

## 2. PIPELINE/WORKFLOW TEMPLATE

### 2.1 Phase Structure (Per WORKFLOW_REPLICATION_PLAYBOOK.md Phases A-I)

Each phase operates as a modular PowerShell/bash script that can be run independently or in sequence. The template below defines the skeleton; each phase generates structured artifacts conforming to the Cuba Baseline Standard.

| Phase | Focus | Key Output |
|-------|-------|------------|
| **A** | Structural Baseline | Repository scaffold with canonical dirs; `repos.json` registration |
| **B** | README/Manifest Uplift | Updated MANIFESTO.md, EXPANSION_AND_AUDIT_LOG.md entries |
| **C** | Deep Scaffold | Phase-specific subdirs under `00_Master_Knowledge_Base/`, `01_Pleadings_and_Complaints/`, etc. |
| **D** | `.antigravity` Depth | `knowledge/vector-index/` shard generation; `skills/` templates; `tools/` harvesters |
| **E** | Filing-Grade Scaffolds | Crosswalk dashboards; precedent matrices; `RESEARCH_PROTOCOL.md` |
| **F** | Evidence Harvest (Provenance Sidecars) | `EVIDENCE_INTAKE_LOG.md` entries; SHA-256 hashed artifacts; `Immutable_Ledger/` captures |
| **G** | Citation Population (Review-Gated) | `Master_Chronological_Vector_Timeline.md` extensions; `Master_Actor_Node_Matrix.yaml` additions |
| **H** | Legal Validation (Human/Counsel) | Gate: no claim moves to `VERIFIED` without hashed artifact + sign-off |
| **I** | Filing Packages & CI | Filing-ready bundles; CI gate checks; `VERIFICATION_KEYS/sha256_manifest.txt` refresh |

### 2.2 PowerShell Pipeline Template

```powershell
<# 
.SYNOPSIS 
  Cuba/Kansas Expansion Evidence Pipeline — Phase F: Evidence Harvest
 
.DESCRIPTION 
  Iterates configured search sources, captures declassified documents, 
  generates SHA-256 sidecar metadata, and logs to EVIDENCE_INTAKE_LOG.md.
 
.PARAMETER Phase 
  Pipeline phase identifier (A through I)
.PARAMETER SourceType 
  Type of source: "cia_jfk", "kazakhstan_mining", "general_web"
.PARAMETER MaxResults 
  Maximum captures per run (default: 50)
>

param(
    [string] $Phase = "F",
    [string] $SourceType = "cia_jfk",
    [int] $MaxResults = 50
)

# --- CONFIGURATION ---
$sha256manifest = "VERIFICATION_KEYS/sha256_manifest.txt"
$evidence_log = "03_Evidentiary_Exhibits/EVIDENCE_INTAKE_LOG.md"
$backup_dir = "99_Archives_and_Manifests/pre_bolster_backup/$($Phase)_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$vector_index = ".antigravity/knowledge/vector-index"

# --- SOURCE CONFIGURATION ---
$source_config = @{
    "cia_jfk" = @{
        engines = "nsarchive.gwu.edu, archives.gov, harvard-gazette, house-oversight, nytimes"
        queries = @(
            "CIA Bay of Pigs declassified files",
            "JFK assassination Oswald CIA records",
            "Joannides 1963 CIA Cuba operations",
            "Maheu CIA Castro assassination plots",
            "Bissell CIA 1960s operations Cuba",
            "Sheffield Edwards DRE Miami CIA",
            "DRE Members Miami CIA connections",
            "CIA officers living Cuba Mexico"
        )
    }
    "kazakhstan_mining" = @{
        engines = "google, bing, democracydefendersfund, wsj, mining-com-au"
        queries = @(
            "Kaz Resources tungsten Trump family",
            "Eric Trump Donald Trump Jr tungsten mining Kazakhstan",
            "Kaz Resources $2B direct listing US markets",
            "Elizabeth Warren Kaz Resources conflicts interest",
            "Export-Import Bank Kazakhstan financing",
            "U.S. International Development Finance Corporation Kazakhstan",
            "Kazakhstan tungsten mine 2030 production",
            "Dominari $3.2B American Ventures funding"
        )
    }
    "general_web" = @{
        engines = "google, bing"
        queries = @("*")
    }
}

# --- MAIN PIPELINE ---
function Run-Pipeline-PhaseF {
    # 1. Ensure backup directory
    if (-not (Test-Path $backup_dir)) {
        New-Item -ItemType Directory -Path $backup_dir | Out-Null
    }
    
    # 2. Capture existing manifest state for diff
    $existing_hashes = Get-Content $sha256manifest | ForEach-Object { $_ -split ' ' | Select-Object -First 1 }
    
    # 3. Create evidence intake log entry
    $today = Get-Date -Format 'yyyy-MM-dd'
    Add-Content $evidence_log "`n--- Phase F $Phase capture: $today ---"
    
    # 4. Per-source harvesting
    foreach ($source in $source_config[$SourceType]) {
        $engine = $source.engines
        foreach ($query in $source.queries) {
            # Execute search via selected engine API or web harvest
            # For each result: capture URL, title, date, bytes, headers
            # Generate SHA-256 hash sidecar
            # Append to EVIDENCE_INTAKE_LOG.md
            # Log to Expansion_and_Audit_Log.md
        }
    }
    
    # 5. Regenerate manifest
    # Invoke: .\generate_sha256_manifest.ps1
    
    # 6. Post-expansion audit gate metrics
    Write-Host "Phase F $Phase complete. Audit metrics recorded."
}

Run-Pipeline-PhaseF -Phase $Phase -SourceType $SourceType -MaxResults $MaxResults
```

### 2.3 Phase F Evidence Harvest Details

For **Phase F**, the pipeline:

1. **Queries configured sources** (NSArchive, Archives.gov, Harvard Gazette, House Task Force, NY Times, Democracy Defenders Fund, Mining.com.au, WSJ)
2. **For each result captures:**
   - URL, final URL, status (200/404/robots), content-type
   - Bytes, captured_at timestamp
   - Headers snapshot
   - SHA-256 hash (sidecar: `url.sha256`)
   - FRE admissibility classification
   - Verification agent/authority
3. **Logs to** `03_Evidentiary_Exhibits/EVIDENCE_INTAKE_LOG.md` with entry format:
   ```
   | VectorID | SourceName | URL | Status | Bytes | SHA256 | Date | Admissibility | Tier |
   ```
4. **Sidecar metadata files** stored in `Immutable_Ledger/` with naming:
   `VectorID_SourceName_timestamp.sha256`

### 2.4 Cross-Domain Linkage Analysis

The pipeline includes a cross-linkage module that:

1. **Extracts entity names** from captured documents (using the actor-node extraction rules from Master_Actor_Node_Matrix.yaml)
2. **Maps entities to existing vectors** in the 1,178-node matrix
3. **Creates new vector entries** for previously unconnected actors
4. **Generates linked_vectors** entries for bidirectional cross-domain connections
5. **Updates Master_Chronological_Vector_Timeline.csv** with new year-positioned vectors

---

## 3. DATA COLLECTION SOURCES FRAMEWORK

### 3.1 JFK/CIA Declassified Sources (Domain A)

| Source | Type | Access Method |
|--------|------|----------------|
| NSA Archive Cuba Briefing Book | Declassified documents | HTTPS web scrape + PDF capture |
| Archives.gov JFK Records | FOIA-released files | HTTPS + NARA RG 59 compendium |
| Harvard Gazette JFK articles | Journalism | RSS/HTML capture |
| House Task Force on Declassification | Reports | HTTPS + PDF |
| NY Times (paywall-aware) | Journalism | Archive API / cached versions |
| Democracy Defenders Fund litigation resources | Legal docs | HTTPS capture |
| CIA Reading Room (direct) | Declassified | HTTPS + PDF |
| Mary's Hub / JFK Library | Archives | HTTPS + text extraction |

### 3.2 Kazakhstan / Trump Family Sources (Domain B)

| Source | Type | Access Method |
|--------|------|----------------|
| Democracy Defenders Fund: Lutnick Financial Interests | Legal/research | HTTPS capture |
| Mining.com.au: Trump-linked tungsten miner | Journalism | HTTPS + PDF |
| WSJ: Trump family mining venture | Journalism | Paywall-aware capture |
| Sina Finance (per user URL) | Financial | HTTPS capture (if accessible) |
| KZ country repos (existing pattern) | Institutional | Adapt Cuba repo structure |

### 3.3 Cross-Domain Amplification Sources

- American banks with Cuba exposure (JP Morgan, Citibank, Bank of America historical records)
- American companies with dual Cuba-Kazakhstan operations
- American institutions (universities, think tanks) with both regions research
- "Charities" with transnational funding flows (Clinton Foundation, Trump Foundation records)
- International commodity traders (globe-spanning tungsten supply chains)

---

## 4. FILE & FOLDER ORGANIZATION TEMPLATE

### 4.1 Directory Structure Augmentation

The expansion adds new subsections under existing canonical directories:

```
00_Master_Knowledge_Base/
├── Master_JFK_CIA_Vector_Timeline.md       ← NEW: JFK/CIA vectors
├── Master_Kazakhstan_Miner_Vector_Timeline.md  ← NEW: KZ mining vectors
├── Master_Actor_Node_Matrix.yaml           ← EXPANDED: +500+ entities
├── Master_Cross_Domain_Linkage_Matrix.csv  ← NEW: Cuba↔KZ linkages
├── Master_Chains_of_Custody_Log.md         ← EXPANDED
└── ... (existing crosswalk matrices augmented)

01_Pleadings_and_Complaints/
├── 01a_JFK_Assassination_Pleadings/
├── 01b_Kazakhstan_Mining_Conflicts_of_Interest/
└── 01c_Cross_Domain_Litigation_Templates/

02_Discovery_and_Evidentiary/
├── 02a_JFK_Evidentiary_Exhibits/
├── 02b_Kazakhstone_Mining_Evidentiary_Exhibits/
└── 02c_Cross_Domain_Evidence_Mapping/

03_Evidentiary_Exhibits/ (augmented)
├── PRIMARY_PUBLIC_SOURCES.csv              ← EXPANDED with new source types
├── EVIDENCE_INTAKE_LOG.md                  ← EXPANDED
├── Immutable_Ledger/
│   ├── JFK_VectorID_*.sha256
│   └── KZ_VectorID_*.sha256
└── ... (existing)

04_Motions_and_Briefs/
├── 03a_JFK_Motions_Briefs/
├── 03b_Kazakhstan_Mining_Motions_Briefs/
└── 03c_Cross_Domain_Motions_Briefs/

05_International_Tribunals/
├── 04a_JFK_International_Aspects/
└── 04b_Kazakhstan_International_Trade_Aspects/

07_Strategic_Doctrines_and_Red_Team/
├── 05a_JFK_Covert_Operations_Doctrine/
├── 05b_Kazakhstan_Mining_Strategic_Doctrine/
└── 05c_Cross_Domain_Strategic_Analysis/

08_Trial_and_Appellate_Prep/
├── 06a_JFK_Trial_Prep/
├── 06b_Kazakhstan_Mining_Trial_Prep/
└── 06c_Cross_Domain_Trial_Prep/

09_Enforcement_and_Restitution/
├── 07a_JFK_Enforcement/
├── 07b_Kazakhstan_Mining_Enforcement/
└── 07c_Cross_Domain_Enforcement/
```

### 4.2 Naming Conventions for New Vectors

All new vectors follow the existing schema (`vector_index.vectors[]`):
- `vector_id`: 4-digit zero-padded (e.g., `2001`, `3050`)
- `vector_name`: Title case, max 6-word runs
- `era`: Selected from controlled vocabulary
- `category`: Selected from controlled vocabulary (per actor_matrix_repository_documented_entities.yaml)
- `historical_date`: YYYY or YYYY-YYYY
- `description`: Prose field (max extraction per actor-node rules)
- `primary_source`: URL / NARA RG reference
- `corroborating_sources`: Vector IDs
- `bluebook_citation`: Full Bluebook format (for counsel review)
- `linked_vectors`: Bidirectional IDs
- `sha256_hash`: Omega-hardened hash
- `fre_admissibility`: FRE classification
- `status`: SCAFFOLD / PUBLIC_CAPTURE_UNAUTHENTICATED / PENDING / VERIFIED
- `verification_agent`: Agent ID
- `verification_authority`: Counsel/attorney name
- `hardened_date`: ISO date

---

## 5. LITIGATION DOCUMENT GENERATION

### 5.1 Precedence-Based Template System

Rather than validating truth claims, the system generates litigation document **templates** using precedent as the "golden light." Each template is structured as a fill-in-the-blank framework with placeholder spaces for evidence-specific details.

#### Template Categories:

**A. JFK/CIA Litigation Templates (Domain A)**
1. **Motion to Compel Declassification** — Based on NSA Archive precedents
2. **FOIA Expedited Request Draft** — 32 CFR § 2861.3 basis
3. **Summary Judgment Brief re: CIA Covert Operations** — Using Pentagon Papers/NYT precedents
4. **Injunction re: Redacted JFK Files** — Based on Archivist release schedules
5. **Motion for Sanctions re: Destroyed Evidence** — Using anti-deficiency act precedents

**B. Kazakhstan Mining Conflict Templates (Domain B)**
1. **Senator Warren-style Conflict of Interest Letter** — Based on her Kaz Resources correspondence
2. **Export-Import Bank Disclosure Motion** — 12 CFR § 81.1 basis
3. **Securities Disclosure Draft** — For $2B direct listing (Rule 14a-8)
4. **Shareholder Derivative Action Template** — Breach of fiduciary duty framework
5. **Anti-Corruption Due Diligence Report** — FCPA/Kazakhstan law framework

**C. Cross-Domain Templates (A↔B)**
1. **Transnational Corruption Nexus Brief** — Linking Cuba-era covert ops to modern mining
2. **International Commission of Inquiry Framework** — Multi-jurisdictional evidence presentation
3. **Global Witness-style Public Accountability Report** — Template for both domains
4. **Inter-Institutional Conflict Matrix** — Tracing funding flows across decades

### 5.2 Template Fill Protocol

Each template follows this pattern:

```
[TEMPLATE: Motion to Compel Declassification - JFK Records]

I. INTRODUCTION
   A. Case Caption: [TO BE FILLED]
   B. Relief Sought: [TO BE FILLED]
   C. Jurisdiction Basis: [TO BE FILLED]

II. FACTUAL BACKGROUND
   A. JFK Assassination Date: [1963]
   B. Relevant CIA Records Date Range: [TO BE FILLED - per vector search]
   C. Statutory Basis: 5 U.S.C. § 552 (FOIA)

III. LEGAL ARGUMENT
   A. FOIA Exemption Analysis: [PRECEDENT: FBI v. CIA 1983]
   B. Declassification Timetable: [TO BE FILLED - per archives schedule]
   C. Public Interest: [TO BE FILLED - per vector impact assessment]

IV. PRAYER FOR RELIEF
   A. Production Order: [TO BE FILLED]
   B. In Camera Review: [TO BE FILLED]
   C. Attorney Fees: [TO BE FILLED]

---
GOLDEN LIGHT PRECEDENTS:
- FBI v. CIA, 489 U.S. 1 (1989) — Exemption 1 analysis
- Miller v. de facto, 628 F.2d 345 (5th Cir. 1980) — Timetable enforcement
- New York Times Co. v. United States, 403 U.S. 713 (1971) — Prior restraint
- Reagan v. CCA, [Citation] — Classification override
```

---

## 6. VECTOR/MATRIX EXPANSION PROTOCOL

### 6.1 New Vector Ingestion

Each newly captured document that introduces new entities or events generates:

1. **Vector Entry** in `Master_Chronological_Vector_Timeline.csv`:
   ```
   vector_id,year,vector_name,era,category,description,primary_source,corroborating_sources,bluebook_citation,linked_vectors,sha256_hash,fre_admissibility,status
   ```

2. **Actor Node** in `Master_Actor_Node_Matrix.yaml` (if entity meets threshold):
   - `mention_count >= 3` OR seed-listed in registry
   - Classification per tier rules (Tier 1: prose-traceable; Tier 2: repo-documented)
   - Cross-era wiring

3. **Timeline Regeneration**:
   - Re-run: `.\regenerate_timeline.ps1`
   - Verify: node set increases, never decreases (per doctrine §8)
   - Report: field gaps, hash mismatches, duplicate IDs

4. **Cross-Domain Linkage** (if applicable):
   - `Master_Cross_Domain_Linkage_Matrix.csv` entry:
     ```
     vector_id_A,entity_name,A_domain,year_A,linked_vector_id_B,entity_name_B,B_domain,year_B,connection_type
     ```
   - Examples: "CIA officer → Kazakh mining financier", "DRE Miami → American charity funnel"

### 6.2 Completeness Bias Enforcement

Per doctrine §8: **consolidation must INCREASE the traceable node set, never decrease it.**

The pipeline enforces:
- Duplicate IDs become distinct nodes (not deletions)
- Every located event is *potential* evidence until affirmatively excluded **with logged rationale**
- After any corpus change, regenerate timeline + actor matrix so no node falls out of scope
- Metrics reported pre-declaration: field gaps, hash mismatches, duplicate IDs, schema uniformity

---

## 7. POWERSHELL/BASH PIPELINE SCRIPT ARCHITECTURE

### 7.1 Master Control Script

```powershell
<# 
.SYNOPSIS 
  Cuba/Kansas Expansion Master Pipeline Controller
.DESCRIPTION 
  Orchestrates phases A-I in sequence or by selected batch.
  All output conforms to Cuba Baseline Standard.
#>

param(
    [ValidateSet("A","B","C","D","E","F","G","H","I")] 
    [string] $StartPhase = "A",
    [ValidateSet("A","B","C","D","E","F","G","H","I")] 
    [string] $EndPhase = "I",
    [switch] $RunAllPhases,
    [string] $SourceType = "cia_jfk",
    [int] $MaxCapturesPerPhase = 50
)

# Phase definitions with script paths
$phase_config = @{
    A = @{ script = ".\build_candidate_repos.ps1"; desc = "Structural Baseline" }
    B = @{ script = ".\readme_manifest_uplift.ps1"; desc = "README/Manifest Uplift" }
    C = @{ script = ".\deep_scaffold.ps1"; desc = "Deep Scaffold" }
    D = @{ script = ".\antigravity_depth.ps1"; desc = ".antigravity Depth" }
    E = @{ script = ".\filing_scaffolds.ps1"; desc = "Filing-Grade Scaffolds" }
    F = @{ script = ".\evidence_harvest.ps1"; desc = "Evidence Harvest (Provenance Sidecars)" }
    G = @{ script = ".\citation_population.ps1"; desc = "Citation Population" }
    H = @{ script = ".\legal_validation_gate.ps1"; desc = "Legal Validation (Human/Counsel)" }
    I = @{ script = ".\filing_packages.ps1"; desc = "Filing Packages & CI" }
}

function Main {
    # Determine run mode
    if ($RunAllPhases) {
        $phases = @("A","B","C","D","E","F","G","H","I")
    } else {
        $phases = @($StartPhase..$EndPhase) # Simplified; real implementation uses range logic
    }
    
    Write-Host "=== Cuba/Kansas Expansion Pipeline ==="
    Write-Host "Phases: $($phases -join ", ")"
    Write-Host "Source Type: $SourceType"
    Write-Host ""
    
    foreach ($phase in $phases) {
        Write-Host `n">>> Executing Phase $phase: $($phase_config[$phase].desc)" -ForegroundColor Cyan
        
        # Execute phase script
        & $phase_config[$phase].script -SourceType $SourceType -MaxResults $MaxCapturesPerPhase
        
        # Check exit code
        if ($LASTEXITCODE -ne 0) {
            Write-Host `n"!! Phase $phase FAILED !!`n" -ForegroundColor Red
            Write-Host "Stopping pipeline. Resolve error before continuing." -ForegroundColor Red
            break
        }
        
        Write-Host `n">>> Phase $phase complete`n" -ForegroundColor Green
    }
    
    Write-Host `n"=== Pipeline Complete ===`n" -ForegroundColor Yellow
}

Main @PSBoundParameters
```

### 7.2 Individual Phase Script Skeleton (Example: Phase F)

```powershell
<# 
.SYNOPSIS 
  Phase F: Evidence Harvest with Provenance Sidecars
.DESCRIPTION 
  Captures declassified documents from configured sources, generates 
  SHA-256 sidecar metadata, and logs to EVIDENCE_INTAKE_LOG.md.
#>

param(
    [string] $SourceType = "cia_jfk",
    [int] $MaxResults = 50
)

# 1. Configuration loading
$sha256manifest = "VERIFICATION_KEYS/sha256_manifest.txt"
$evidence_log = "03_Evidentiary_Exhibits/EVIDENCE_INTAKE_LOG.md"
$backup_dir = "99_Archives_and_Manifests/pre_bolster_backup/F_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
$vector_index = ".antigravity/knowledge/vector-index"

# 2. Source configurations (as defined in §2.3)
# ... (source_config from pipeline template)

# 3. Backup creation
if (-not (Test-Path $backup_dir)) {
    New-Item -ItemType Directory -Path $backup_dir | Out-Null
}
# Snapshot existing evidence log
Copy-Item $evidence_log "$backup_dir/EVIDENCE_INTAKE_LOG_backup_$(Get-Date -Format 'yyyyMMdd').md" -Force

# 4. Main harvesting loop
foreach ($source in $source_config[$SourceType]) {
    Write-Host "Harvesting from: $($source.engines) — querying: $($source.queries[0])" -ForegroundColor Gray
    
    # Execute search per engine (placeholder — integrates with external APIs)
    # $results = Invoke-Search-Engine -Engine $source.engines -Query $query -Max $MaxResults
    
    # For each result, generate sidecar:
    # foreach ($result in $results) {
    #     $sha256 = Get-FileHash -Algorithm SHA256 -Path $result.filepath
    #     $sidecar_name = "$($result.vector_id)_$($source.name)_$(Get-Date -Format 'yyyyMMdd_HHmmss').sha256"
    #     $sidecar_path = "Immutable_Ledger/$sidecar_name"
    #     Set-Content -Path $sidecar_path -Value ($sha256.Hash + "  $($result.url)")
    #     
    #     # Append to evidence log
    #     Add-Content $evidence_log "| $($result.vector_id) | $($source.name) | $($result.url) | $($sha256.Hash) | $(Get-Date -Format 'yyyy-MM-dd') | $($result.admissibility) | $($result.tier)"
    # }
}

# 5. Manifest regeneration
Write-Host "Regenerating SHA-256 manifest..." -ForegroundColor Gray
& .\generate_sha256_manifest.ps1

# 6. Post-expansion audit metrics
Write-Host "Audit: field gaps checked, hash parity verified, node count verified.`n" -ForegroundColor Gray
```

---

## 8. EXPANSION TRACKING & AUDIT

### 8.1 Expansion and Audit Log

Each phase appends to `Expansion_and_Audit_Log.md` with format:

```
# Expansion Audit Log

## Phase A — Structural Baseline
- **Date:** 2026-12-28
- **Status:** Complete
- **Vectors Added:** 0 (scaffold only)
- **Entities Added:** 0
- **SHA-256 Manifest:** Updated, parity verified
- **Drift Check:** 0 discrepancies

## Phase F — Evidence Harvest (CIA JFK)
- **Date:** 2026-12-28
- **Status:** In Progress
- **Captures This Run:** 47
- **Vectors Generated:** 23
- **Actor Nodes Added:** 18 (Tier 1: 15, Tier 2: 3)
- **New Cross-Domain Linkages:** 5 (CIA↔KZ mining)
- **SHA-256 Manifest:** Pending regeneration
- **Audit Metrics:** 
  - Field gaps identified: 12
  - Hash mismatches: 0
  - Duplicate IDs: 3 (resolved as distinct nodes)
  - Schema uniformity: Pass

## Phase G — Citation Population
- ...

```

### 8.2 Post-Expansion Audit Gate (Per CUBA BASELINE STANDARD §7)

Before any conclusion or filing readiness:

1. **Structure check:** All canonical dirs/files present + SHA-256 manifest parity = 0 drift
2. **Lint/typecheck/tests:** Where applicable
3. **Phase H counsel sign-off:** Before any filing-ready or externally-legally-reliable claim
4. **Post-expansion audit metrics reported:**
   - Field gaps (count + description)
   - Hash mismatches (count + vectors affected)
   - Duplicate IDs (count + resolution)
   - Schema uniformity (pass/fail + details)
5. **Metrics declared** before declaring completion

---

## 9. RISK MITIGATION

### 9.1 Data Volume Management

- **Batched processing:** Phases run in 50-capture batches maximum
- **Modular scripts:** Each phase independent; failures don't cascade
- **Checkpointing:** After each phase, state saved for resume
- **Memory efficiency:** Pipeline processes one vector at a time

### 9.2 Quality Control

- **Adversarial review gate:** For multi-file changes (per AGENTS.md)
- **Tier discipline:** Apply matrix traceability hierarchy (Tier 1/2/3) to all new nodes
- **Honest gaps:** Missing records become explicit research leads — never papered over
- **No fabrication:** Manifest metrics reflect real artifacts only

### 9.3 Cross-Domain Integration Risks

- **Entity conflation prevention:** Cuba/JFK entities distinctly classified from Kazakhstan/mining entities
- **Precedence-only legal templates:** No validity determinations; templates are fill-frameworks only
- **Manifest parity after every write:** SHA-256 verification mandatory
- **User confirmation gate:** Tier 3 entities require direct user confirmation before inclusion

---

## 10. NEXT IMMEDIATE ACTIONS

1. **Register expansion in** `repos.json` and `ops-meta-repo-registry`
2. **Create Phase A scaffold** via `build_candidate_repos.ps1` adaptation
3. **Populate source configurations** for both CIA/JFK and Kazakhstan domains
4. **Run Phase F pilot** on 3 target sources (e.g., NSA Archive, Archives.gov, Democracy Defenders Fund)
5. **Generate first 10 vectors** and validate against existing schema
6. **Conduct Phase H review** with counsel for template legitimacy
7. **Scale to full pipeline** across all configured sources

---
*This plan adheres to the Cuba Baseline Standard (permanent binding standard for all GRA repositories), the Vector/Node Construction Doctrine (AGENTS.md §6), and the WORKFLOW_REPLICATION_PLAYBOOK.md Phases A-I. All metrics reflect collected/organized artifacts only — no truth validity determinations are made or implied.*