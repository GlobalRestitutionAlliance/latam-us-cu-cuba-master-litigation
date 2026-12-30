<# 
.SYNOPSIS 
  Phase H: Legal Validation Gate (Human/Counsel Sign-Off) 
.DESCRIPTION 
  Per Cuba Baseline Standard §7: No claim moves to VERIFIED/AUTHENTICATED status 
  without a local hashed artifact + human/counsel sign-off. This phase: 
  1. Reviews all Phase G citations 
  2. Generates sign-off required log 
  3. Moves vetted entries to VERIFIED status 
  4. Records all unresolved gaps for Phase I filing preparation
#>

$ErrorActionPreference = "Stop"

# --- CONFIGURATION ---
$evidence_log = "03_Evidentiary_Exhibits/EVIDENCE_INTAKE_LOG.md"
$timeline_csv = "00_Master_Knowledge_Base/Master_Chronological_Vector_Timeline.csv"
$actor_matrix = "00_Master_Knowledge_Base/Master_Actor_Node_Matrix.yaml"
$sha256manifest = "VERIFICATION_KEYS/sha256_manifest.txt"
$expansion_log = "Expansion_and_Audit_Log.md"
$verified_dir = "03_Evidentiary_Exhibits/VERIFIED_Entries"
$phase_h_log = "99_Archives_and_Manifests/phase_h_signoff_log.md"

# --- HELPER FUNCTIONS ---

function Get-UnverifiedEntries {
    # Read evidence log and return entries not yet signed off
    if (-not (Test-Path $evidence_log)) { return @() }

    $entries = @()
    Get-Content $evidence_log | ForEach-Object {
        # Skip header lines and blank lines
        if ($_ -match '^---|^\|.*vector_id|^$') { continue }
        if ($_ -notmatch '^\|') { continue }

        $parts = $_.Split('|')
        if ($parts.Count -lt 7) { continue }

        $vector_id = $parts[1].Trim()
        $admissibility = $parts[6].Trim()
        $tier = $parts[7].Trim()

        # Only process PENDING / UNAUTHENTICATED entries
        if ($admissibility -in @("PUBLIC_CAPTURE_UNAUTHENTICATED", "PENDING")) {
            $entries += @{
                vector_id = $vector_id
                admissibility = $admissibility
                tier = $tier
            }
        }
    }
    return $entries
}

function Generate-SignoffRequirements {
    param([array] $entries)

    $requirements = @()
    foreach ($entry in $entries) {
        $requirements += @{
            vector_id = $entry.vector_id
            requires_hash = "SHA-256 sidecar in Immutable_Ledger/ must exist"
            requires_counsel_signoff = "Yes — per CUBA BASELINE STANDARD §7"
            signoff_note = "Counsel to verify: primary source, bluebook citation, FRE admissibility"
            status = "PENDING_SIGNOFF"
        }
    }
    return $requirements
}

function Move-To-Verified {
    param([string] $vector_id)

    # Create verified entry directory
    $verified_path = Join-Path $verified_dir "$vector_id verified"
    if (-not (Test-Path $verified_path)) {
        New-Item -ItemType Directory -Path $verified_path | Out-Null
    }

    # Move sidecar if exists
    $sidecar = Get-ChildItem "Immutable_Ledger" -Filter "$vector_id*.sha256" -ErrorAction SilentlyContinue
    if ($sidecar) {
        Copy-Item $sidecar $verified_path -Force
    }

    # Update timeline CSV status column (if applicable)
    # Update actor matrix tier to VERIFIED
    Write-Host "  Moved vector $vector_id to VERIFIED status" -ForegroundColor Green
}

# --- MAIN PIPELINE ---

function Run-PhaseH {
    Write-Host "`n=== Phase H: Legal Validation Gate ===`n" -ForegroundColor Cyan

    # 1. Get all unverified entries
    $unverified = Get-UnverifiedEntries

    if ($unverified.Count -eq 0) {
        Write-Host "  No unverified entries found. All citations already processed." -ForegroundColor Yellow
        return
    }

    Write-Host "  Found $($unverified.Count) entries requiring counsel sign-off`n" -ForegroundColor Yellow

    # 2. Generate sign-off requirements document
    $signoff_reqs = Generate-SignoffRequirements $unverified

    # Write sign-off log
    $signoff_log_path = $phase_h_log
    $today = Get-Date -Format 'yyyy-MM-dd'
    $log_content = "# Phase H: Legal Validation Sign-Off Requirements`n"
    $log_content += "- Date: $today`n"
    $log_content += "- Total Entries Requiring Review: $($signoff_reqs.Count)`n`n"

    foreach ($req in $signoff_reqs) {
        $log_content += @"
---
Vector ID: $($req.vector_id)
Requires SHA-256 Sidecar: $($req.requires_hash)
Counsel Sign-Off Required: $($req.requires_counsel_signoff)
Sign-Off Note: $($req.signoff_note)
Current Status: $($req.status)
Admissibility: $($req.admissibility)
Tier: $($req.tier)
"@
    }

    Add-Content $signoff_log_path $log_content
    Write-Host "  Sign-off requirements logged to: $signoff_log_path" -ForegroundColor Gray

    # 3. Present to user (in real environment, this would be a review interface)
    Write-Host "  === COUNSEL REVIEW REQUIRED ===`n" -ForegroundColor Red
    Write-Host "  The following entries need counsel sign-off before VERIFIED status:`n" -ForegroundColor Red

    $signoff_reqs | ForEach-Object {
        Write-Host "  - Vector ID: $($_.vector_id)" -ForegroundColor White
        Write-Host "    Admissibility: $($_.admissibility) | Tier: $($_.tier)" -ForegroundColor DarkGray
        Write-Host "    Action: Verify SHA-256 sidecar exists in Immutable_Ledger/`n" -ForegroundColor DarkGray
    }

    # 4. Instruct user/counsel
    Write-Host `n"  When counsel has sign-ed, run: .\phase_i_filing_packages.ps1 -verified_ids @("`
    Write-Host "    "$($signoff_reqs[0].vector_id)" `")`n" -ForegroundColor Yellow

    # 5. For any entries where hash sidecar exists AND counsel marks verified, move to verified
    # (In automated mode, we check hash presence as proxy; real mode requires explicit sign-off)
    foreach ($entry in $unverified) {
        $sidecar = Get-ChildItem "Immutable_Ledger" -Filter "$($entry.vector_id)*.sha256" -ErrorAction SilentlyContinue
        if ($sidecar) {
            # Check if user wants to auto-verify (not recommended without counsel sign-off)
            # Move-To-Verified $entry.vector_id
            Write-Host "  Vector $($entry.vector_id): SHA-256 sidecar present at $($sidecar.Name)`n" -ForegroundColor DarkGray
        }
    }
}

# Entry point
if ($PSCommandPath -eq $MyInvocation.MyCommand.Name) {
    Run-PhaseH
}