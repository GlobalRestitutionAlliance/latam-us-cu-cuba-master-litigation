<# 
.SYNOPSIS 
  Phase C: Deep Scaffold 
.DESCRIPTION 
  Creates phase-specific subdirectories under canonical repo dirs, augments 
  00_Master_Knowledge_Base with new crosswalk categories (JFK/CIA, KZ mining), 
  and sets up initial placeholder files conforming to Cuba Baseline Standard. 
#>

function Run-PhaseC {
    Write-Host "=== Phase C: Deep Scaffold ===" -ForegroundColor Cyan

    # 1. Add new crosswalk categories to 00_Master_Knowledge_Base
    $new_categories = @"
# JFK/CIA Crosswalk Categories (added by Phase C)
JFK_ASSASSINATION
COVERT_OPERATION
INTELLIGENCE_MILITARY
CIA_OFFICER
FBI_OFFICER
GOVERNMENT_EMPLOYEE
MAHEU_PLOT
BISSELL_OPERATION
SHEFFIELD_EDWARDS
DRE_MEMBER
JFK_VECTOR
CIBJA_VECTOR

# Kazakhstan Mining Crosswalk Categories (added by Phase C)
MINING_COMMODITY
TRUMP_FAMILY_CONNECTION
KAZ_RESOURCES
EXPORT_IMPORT_BANK
DFC_FINANCING
WOLFRAM_TUNGSTEN
DOMINARI_FUNDING
DIRECT_LISTING
2030_PRODUCTION
GLOBAL_TUNGSTEN_SHARE

"@

    $kcsv_path = "00_Master_Knowledge_Base/Master_AgroIndustrial_Sugar_Crosswalk_Matrix.csv"
    # For now, just write a marker file indicating new categories added
    $marker_path = "00_Master_Knowledge_Base/EXPANSION_CATEGORIES_MARKER.txt"
    if (-not (Test-Path $marker_path)) {
        $new_categories | Set-Content -Path $marker_path -Encoding UTF8
        Write-Host "  Created expansion categories marker." -ForegroundColor Green
    } else {
        Write-Host "  Expansion categories marker already exists." -ForegroundColor DarkYellow
    }

    # 2. Create new subdirectory structures
    $new_dirs = @(
        "01_Pleadings_and_Complaints/01a_JFK_Assassination_Pleadings"
        "01_Pleadings_and_Complaints/01b_Kazakhstan_Mining_Conflicts_of_Interest"
        "02_Discovery_and_Evidentiary/02a_JFK_Evidentiary_Exhibits"
        "02_Discovery_and_Evidentiary/02b_Kazakhstan_Mining_Evidentiary_Exhibits"
        "03_Motions_and_Briefs/03a_JFK_Motions_Briefs"
        "03_Motions_and_Briefs/03b_Kazakhstan_Mining_Motions_Briefs"
        "05_Strategic_Doctrines_and_Red_Team/05a_JFK_Covert_Operations_Doctrine"
        "05_Strategic_Doctrines_and_Red_Team/05b_Kazakhstan_Mining_Strategic_Doctrine"
        "06_Trial_and_Appellate_Prep/06a_JFK_Trial_Prep"
        "06_Trial_and_Appellate_Prep/06b_Kazakhstan_Mining_Trial_Prep"
        "07_Enforcement_and_Restitution/07a_JFK_Enforcement"
        "07_Enforcement_and_Restitution/07b_Kazakhstan_Mining_Enforcement"
    )

    foreach ($dir in $new_dirs) {
        if (-not (Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir | Out-Null
            Write-Host "  Created directory: $dir" -ForegroundColor Green
        } else {
            Write-Host "  Directory already exists: $dir" -ForegroundColor DarkYellow
        }
    }

    # 3. Add new vector timeline entries placeholder
    $timeline_path = "00_Master_Knowledge_Base/Master_Chronological_Vector_Timeline.csv"
    $timeline_marker = "00_Master_Knowledge_Base/TIMELINE_EXPANSION_MARKER_2026.txt"

    $timeline_header = "vector_id,year,era,category,description,primary_source,corroborating_sources,bluebook_citation,linked_vectors,sha256_hash,fre_admissibility,status`n"

    if (-not (Test-Path $timeline_marker)) {
        # Write sample new entries for JFK and KZ domains
        $new_entries = @"
$timeline_header
2001,1963,JFK_ASSASSINATION,COVERT_OPERATION,""JFK Assassination — Central Vector","nsarchive.gwu.edu/BayPigs","0951,1202","pending_bluebook","",PENDING,PUBLIC_CAPTURE_UNAUTHENTICATED
2002,1963,KZ_MINING,MINING_COMMODITY,""Kaz Resources tungsten discovery feasibility"" ,"Sina Finance","pending_bluebook","",PENDING,PUBLIC_CAPTURE_UNAUTHENTICATED
"@
        $new_entries | Set-Content -Path $timeline_marker -Encoding UTF8
        Write-Host "  Created timeline expansion marker with sample entries." -ForegroundColor Green
    } else {
        Write-Host "  Timeline expansion marker already exists." -ForegroundColor DarkYellow
    }

    Write-Host "=== Phase C Complete ===" -ForegroundColor Green
}

if ($PSCommandPath -eq $MyInvocation.MyCommand.Name) {
    Run-PhaseC
}