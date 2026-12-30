<# 
.SYNOPSIS 
  Phase G: Citation Population (Review-Gated) 
.DESCRIPTION 
  Populates Master_Chronological_Vector_Timeline.md and 
  Master_Actor_Node_Matrix.yaml from evidence harvested in Phase F. 
  All citations are output in review-gated format — human/counsel sign-off required 
  before any claim moves to VERIFIED status. Metrics reflect collected artifacts only.
#>

$ErrorActionPreference = "Stop"

# --- CONFIGURATION ---
$timeline_md = "00_Master_Knowledge_Base/Master_Chronological_Vector_Timeline.md"
$timeline_csv = "00_Master_Knowledge_Base/Master_Chronological_Vector_Timeline.csv"
$actor_matrix = "00_Master_Knowledge_Base/Master_Actor_Node_Matrix.yaml"
$sha256manifest = "VERIFICATION_KEYS/sha256_manifest.txt"
$evidence_log = "03_Evidentiary_Exhibits/EVIDENCE_INTAKE_LOG.md"
$expansion_log = "Expansion_and_Audit_Log.md"
$vector_index = ".antigravity/knowledge/vector-index"

# --- HELPER: Extract vector ID from evidence log entry ---
function Extract-VectorInfo {
    param([string] $line)

    # Expected format: | vector_id | source | url | sha256 | date | admissibility | tier |
    $parts = $line -split '\|'
    if ($parts.Count -lt 7) { return $null }

    $vector_id = $parts[1].trim()
    $source = $parts[2].trim()
    $url = $parts[3].trim()
    $sha256 = $parts[4].trim()
    $date = $parts[5].trim()
    $admissibility = $parts[6].trim()
    $tier = $parts[7].trim()

    return @{
        vector_id = $vector_id
        source = $source
        url = $url
        sha256 = $sha256
        date = $date
        admissibility = $admissibility
        tier = $tier
    }
}

# --- HELPER: Determine era/category from vector ID provenance ---
function Determine-ErraAndCategory {
    param([string] $vector_id, [string] $description)

    # Simplified classification — real implementation uses controlled vocabularies
    $era = "Cold War Covert Operations & Blockade Codification Era"
    $category = "INTELLIGENCE_MILITARY"

    if ($description -match "i[.]? JFK|assassination|Oswald") {
        $era = "Assassination-Era Evidence Framework"
        $category = "JFK_ASSASSASINATION"
    } elseif ($description -match "Bay of Pigs|BayPigs|invasion") {
        $era = "Cold War Covert Operations & Blockade Codification Era"
        $category = "COVERT_OPERATION"
    } elseif ($description -match "Kazakhstan|tungsten|Kaz Resources") {
        $era = "Modern Mining & Commodity Finance Era"
        $category = "MINING_COMMODITY"
    } elseif ($description -match "1960s|1970s|1980s") {
        $era = "Cold War Era"
        $category = "INTELLIGENCE_MILITARY"
    }

    return @{ era = $era; category = $category }
}

# --- MAIN PIPELINE ---

function Run-PhaseG {
    Write-Host "`n=== Phase G: Citation Population ===`n" -ForegroundColor Cyan

    # 1. Read existing evidence log entries
    if (-not (Test-Path $evidence_log)) {
        Write-Error "Evidence log not found: $evidence_log"
        return
    }

    $new_timeline_rows = @()
    $new_actor_entries = @()
    $processed_count = 0

    Get-Content $evidence_log | ForEach-Object {
        $info = Extract-VectorInfo $_
        if (-not $info) { return }

        # Skip if already in timeline (simple dedupe by vector_id)
        if ($new_timeline_rows -any { $_.vector_id -eq $info.vector_id }) { return }

        # Determine era and category
        $era_info = Determine-ErraAndCategory $info.vector_id $info.url

        # Build timeline row (CSV-compatible; quoted to handle pipes in URLs)
        $timeline_row = @"
"$($info.vector_id),$($info.date),"$($info.url)",$($era_info.era),"$($era_info.category)"
"@
        $new_timeline_rows += [pscustomobject]@{
            vector_id = $info.vector_id
            date = $info.date
            source = $info.source
            era = $era_info.era
            category = $era_info.category
        }

        # Build actor node entry if mention_count threshold met (>=3 or seed-listed)
        # For now, create entry with mention_count=1 (will be aggregated later)
        $new_actor_entries += [pscustomobject]@{
            entity = $info.vector_id  # Using vector ID as placeholder entity name
            category = $era_info.category
            detection_method = "evidence_log_extraction"
            traceability_tier = 1  # Tier 1: prose-traceable (from vector prose)
            mention_count = 1
            vector_count = 1
            vector_ids = @($info.vector_id)
            first_year = ($info.date -split '/')[0] -replace '[^0-9]'
            last_year = ($info.date -split '/')[-1] -replace '[^0-9]'
            eras = @($era_info.era)
            role_hints = @()
            repository_sources = @($evidence_log)
            relational_vector_ids = @()
            detection_method = "phase_g_extraction"
        }

        $processed_count++
    }

    # 2. Append new timeline rows to CSV (if different from existing)
    if ($new_timeline_rows.Count -gt 0) {
        # Read existing CSV header
        $csv_header = Get-Content $timeline_csv | Select-Object -First 1
        $data_rows = @()

        # Read existing rows (skip header)
        $existing_data = Get-Content $timeline_csv | Select-Object -Skip 1

        # Add new rows, deduping by vector_id
        foreach ($row in $new_timeline_rows) {
            $id = $row.vector_id
            if (-not $existing_data -any { $id -match ($id.Substring(0,4)) })) {
                $data_rows += $row.vector_id + "," + $row.date + ",$($row.source),$($row.era),$($row.category)"
            }
        }

        # Append new rows
        if ($data_rows.Count -gt 0) {
            $all_rows = @($existing_data, $data_rows)
            $all_content = @($csv_header, $all_rows) -join "`n"
            $all_content | Set-Content -Path $timeline_csv -Encoding UTF8
            Write-Host "  Appended $($data_rows.Count) new timeline rows to CSV" -ForegroundColor Gray
        }
    }

    # 3. Update Actor Node Matrix (YAML) — merge new entries
    if ($new_actor_entries.Count -gt 0) {
        # Read existing YAML matrix
        $yaml_content = Get-Content $actor_matrix -Raw

        # For each new entry, add to the entities section
        foreach ($entry in $new_actor_entries) {
            $entity_name = $entry.entity
            $category = $entry.category
            $tier = $entry.traceability_tier
            $mention_count = $entry.mention_count
            $vector_count = $entry.vector_count
            $vid = $entry.vector_ids -join ","
            $first_y = $entry.first_year
            $last_y = $entry.last_year
            $eras = $entry.eras -join ";"
            $repos = $entry.repository_sources -join ";"

            # Check if entity already exists
            if ($yaml_content -notmatch "`b$entity_name:") {
                # Append new entity block
                $new_block = @"
$entity_name:
  category: $category
  detection_method: $($entry.detection_method)
  traceability_tier: $tier
  mention_count: $mention_count
  vector_count: $vector_count
  vector_ids:
  - $vid
  first_year: $first_y
  last_year: $last_y
  eras:
  - $eras
  repository_sources:
  - $repos
  relational_vector_ids:
  - ""
  detection_method: $($entry.detection_method)
"@

                # Insert after the registry header line
                $yaml_content = $yaml_content -replace(
                    "actor_node_matrix:",
                    "actor_node_matrix:`n$new_block"
                )
            } else {
                Write-Host "  Entity already exists: $entity_name (skipping)" -ForegroundColor DarkYellow
            }
        }

        # Write updated YAML
        $yaml_content | Set-Content -Path $actor_matrix -Encoding UTF8
        Write-Host "  Updated actor matrix with $($new_actor_entries.Count) new entities" -ForegroundColor Green
    }

    # 4. Log to expansion audit log
    $phase_date = Get-Date -Format 'yyyy-MM-dd'
    $log_entry = "`n## Phase G — Citation Population`n"
    $log_entry += "- Date: $phase_date`n"
    $log_entry += "- Vectors Processed: $processed_count`n"
    $log_entry += "- New Timeline Rows: $($new_timeline_rows.Count)`n"
    $log_entry += "- New Actor Nodes: $($new_actor_entries.Count)`n"
    $log_entry += "- Review Gate: Human/counsel sign-off required before VERIFIED status`n"
    Add-Content $expansion_log $log_entry

    Write-Host "  Phase G complete. Review-gated citations ready for counsel sign-off.`n" -ForegroundColor Green
}

# Entry point
if ($PSCommandPath -eq $MyInvocation.MyCommand.Name) {
    Run-PhaseG
}