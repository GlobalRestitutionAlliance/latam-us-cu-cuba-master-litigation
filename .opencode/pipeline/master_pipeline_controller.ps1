<# 
.SYNOPSIS 
  Cuba/Kansas Expansion Master Pipeline Controller 
.DESCRIPTION 
  Orchestrates phases A-I in sequence, with per-phase configuration. All output 
  conforms to Cuba Baseline Standard. Designed for batch execution with 
  checkpointing between phases.
#>

$ErrorActionPreference = "Stop"

# Phase definitions with script paths and descriptions
$phase_config = @{
    A = @{
        script = ".\generate_sha256_manifest.ps1"
        desc = "Structural Baseline: Manifest generation"
        requires = @()
    }
    B = @{
        script = ".\readme_manifest_uplift.ps1"
        desc = "README/Manifest Uplift"
        requires = @("A")
    }
    C = @{
        script = ".\deep_scaffold.ps1"
        desc = "Deep Scaffold: Directory structure expansion"
        requires = @("B")
    }
    D = @{
        script = ".\antigravity_depth.ps1"
        desc = ".antigravity Depth: Vector index, skills, tools registry"
        requires = @("C")
    }
    E = @{
        script = ".\filing_scaffolds.ps1"
        desc = "Filing-Grade Scaffolds: Crosswalk dashboards, precedent matrices"
        requires = @("D")
    }
    F = @{
        script = ".\phase_f_evidence_harvest.ps1"
        desc = "Evidence Harvest (Provenance Sidecars)"
        requires = @("E")
        domain = "cia_jfk"  # default; can override
        max_results = 50
    }
    G = @{
        script = ".\phase_g_citation_population.ps1"
        desc = "Citation Population: Timeline + actor matrix updates"
        requires = @("F")
        max_vectors = 0  # 0 = all
    }
    H = @{
        script = ".\phase_h_legal_validation_gate.ps1"
        desc = "Legal Validation Gate: Counsel sign-off required"
        requires = @("G")
    }
    I = @{
        script = ".\phase_i_filing_packages.ps1"
        desc = "Filing Packages & CI: Filing-ready bundles, gate checks"
        requires = @("H")
    }
}

# --- PIPELINE ORCHESTRATION ---

function Main {
    Write-Host "`n=== Cuba/Kansas Expansion Master Pipeline ===" -ForegroundColor Cyan
    Write-Host "Orchestrating Phases A through I per Cuba Baseline Standard`n" -ForegroundColor White

    # Phase A: Always run first (manifest generation)
    Write-Host ">>> Phase A: $( $phase_config[A].desc )" -ForegroundColor Cyan
    & $phase_config[A].script
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Phase A failed. Aborting pipeline."
        return
    }

    # Phases B-I: Run in sequence, each waiting for prerequisites
    foreach ($phase_id in @("B","C","D","E","F","G","H","I")) {
        $phase = $phase_config[$phase_id]

        # Check prerequisites
        $prereqs_met = $true
        if ($phase.requires) {
            Write-Host "  Prerequisites: $($phase.requires -join ", ")" -ForegroundColor DarkGray
            foreach ($req in $phase.requires) {
                if (!($phase_config[$req].completed -eq $true)) {
                    Write-Host "  !! Prerequisite $req not yet complete. Skipping phase $phase_id.`n" -ForegroundColor Red
                    $prereqs_met = $false
                    break
                }
            }
        }

        if (-not $prereqs_met) {
            continue
        }

        Write-Host ">>> Phase $phase_id: $( $phase.desc )" -ForegroundColor Cyan

        # Execute phase script with domain/max_results args if phase F
        $args = @()
        if ($phase_id -eq "F") {
            $args += $phase.domain
            $args += $phase.max_results
        }

        & $phase.script @args
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Phase $phase_id failed. Stopping pipeline."
            Write-Host "  Pipeline stopped at phase $phase_id. Resolve error and restart from this phase.`n" -ForegroundColor Red
            return
        }

        # Mark phase as completed
        $phase_config[$phase_id].completed = $true
        Write-Host "  Phase $phase_id complete.`n" -ForegroundColor Green
    }

    Write-Host `n=== Pipeline Complete: All Phases A-I Finished ===`n`ForegroundColor Yellow
}

# Entry point
if ($PSCommandPath -eq $MyInvocation.MyCommand.Name) {
    Main
}