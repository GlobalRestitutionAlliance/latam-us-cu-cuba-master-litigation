<# 
.SYNOPSIS 
  Phase B: README/Manifest Uplift 
.DESCRIPTION 
  Updates MANIFESTO.md, EXPANSION_AND_AUDIT_LOG.md, and root doc suite 
  to reflect expansion additions. Conforms to Cuba Baseline Standard §2 
  (Canonical Repository Structure) and §7 (Verification Gates).
#>

function Run-PhaseB {
    Write-Host "=== Phase B: README/Manifest Uplift ===" -ForegroundColor Cyan

    # 1. Update MANIFESTO.md with expansion note
    $manifesto_path = "MANIFESTO.md"
    if (Test-Path $manifesto_path) {
        $existing = Get-Content $manifesto_path -Raw
        $today = Get-Date -Format 'yyyy-MM-dd'

        if ($existing -notmatch "Expansion Plan") {
            $update = @"
# Expansion Plan

This repository is undergoing a massive evidentiary expansion per the Cuba Baseline Standard, 
integrating JFK/CIA declassified files and Kazakhstan tungsten mining / Trump family connections. 
See Expansion_and_Audit_Log.md for phase-by-phase progress.

**Date:** $today

*This expansion follows the Vector/Node Construction Doctrine (AGENTS.md §6) and the Research 
Thoroughness Doctrine (CUBA_BASELINE_STANDARD.md §5). All metrics reflect collected/organized 
artifacts only; no truth validity determinations are made or implied.*
"@

            $existing | Set-Content -Path $manifesto_path -Value ($existing + "`n" + $update) -Encoding UTF8
            Write-Host "  Updated MANIFESTO.md with expansion section." -ForegroundColor Green
        } else {
            Write-Host "  MANIFESTO.md already has expansion section." -ForegroundColor DarkYellow
        }
    } else {
        Write-Host "  MANIFESTO.md not found — creating." -ForegroundColor DarkYellow
        "# Cuba/Kansas Expansion Repository`n`n" | Set-Content -Path $manifesto_path -Encoding UTF8
    }

    # 2. Update Expansion_and_Audit_Log.md header if needed
    $audit_path = "Expansion_and_Audit_Log.md"
    if (Test-Path $audit_path) {
        $audit_header = @"
# Expansion and Audit Log

This log tracks all evidentiary additions, pipeline phases, and audit metrics for the 
Cuba/Kansas expansion of the Latam-US-CUBA repository. Conforms to CUBA_BASELINE_STANDARD.md.

"@
        if (-not ($audit -match "^# Expansion")) {
            $audit_header | Set-Content -Path $audit_path -Encoding UTF8
            Write-Host "  Created Expansion_and_Audit_Log.md scaffold." -ForegroundColor Green
        }
    } else {
        $audit_header | Set-Content -Path $audit_path -Encoding UTF8
        Write-Host "  Created Expansion_and_Audit_Log.md." -ForegroundColor Green
    }

    # 3. Ensure root doc suite exists
    $doc_suite = @("README.md", "MANIFESTO.md", "GOVERNANCE.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE.md")
    foreach ($doc in $doc_suite) {
        if (-not (Test-Path $doc)) {
            "# $doc" | Out-File -Path $doc -Encoding UTF8
            Write-Host "  Created missing root doc: $doc" -ForegroundColor Gray
        }
    }

    Write-Host "=== Phase B Complete ===" -ForegroundColor Green
}

if ($PSCommandPath -eq $MyInvocation.MyCommand.Name) {
    Run-PhaseB
}