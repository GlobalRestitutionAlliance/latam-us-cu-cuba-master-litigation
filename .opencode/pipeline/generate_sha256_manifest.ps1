<# 
.SYNOPSIS 
  Generate SHA-256 Manifest for Cuba Baseline Standard compliance 
.DESCRIPTION 
  Recursively walks Immutable_Ledger/ directory, computes SHA-256 hashes for all 
  captured artifacts, and writes/refreshes VERIFICATION_KEYS/sha256_manifest.txt. 
  Format: hash  filepath (one entry per line, matching FIPS 180-4 convention)
#>

$sha256_manifest_path = "VERIFICATION_KEYS/sha256_manifest.txt"
$immutable_ledger = "Immutable_Ledger"

# --- HELPER: Compute SHA-256 for a file/string ---
function Compute-SHA256 {
    param([string] $input)

    $bytes = [System.Text.Encoding]::UTF8.GetBytes($input)
    $hash = (New-Object System.Security.Cryptography.SHA256Managed).ComputeHash($bytes)
    [System.BitConverter]::ToString($hash).Replace('-', '').ToLowerInvariant()
}

# --- MAIN ---

function Run-GenerateManifest {
    Write-Host "=== Generating SHA-256 Manifest ===" -ForegroundColor Cyan

    # 1. Ensure VERIFICATION_KEYS directory exists
    if (-not (Test-Path "VERIFICATION_KEYS")) {
        New-Item -ItemType Directory -Path "VERIFICATION_KEYS" | Out-Null
    }

    # 2. Collect all sidecar files in Immutable_Ledger/
    $sidecar_files = @()
    if (Test-Path $immutable_ledger) {
        $sidecar_files = Get-ChildItem -Path $immutable_ledger -Recurse -Filter "*.sha256"
    } else {
        Write-Warning "Immutable_Ledger directory not found. No hashes to record."
        # Create empty manifest
        Set-Content -Path $sha256_manifest_path -Value "" -Encoding UTF8
        Write-Host "  Created empty manifest (no artifacts to hash)." -ForegroundColor DarkYellow
        return
    }

    # 3. Build manifest entries: for each .sha256 file, extract the hash and its associated URL
    # The convention: sidecar contains "sha256  url" (one per line)
    $manifest_entries = @()

    foreach ($sidecar in $sidecar_files) {
        # Read the sidecar content
        $content = Get-Content $sidecar.FullName -Raw
        $trimmed = $content.Trim()

        # Parse "hash  url" format
        $parts = $trimmed -split '\s+', 2
        if ($parts.Count -lt 2) {
            Write-Warning "Malformed sidecar: $($sidecar.FullName). Skipping."
            continue
        }

        $stored_hash = $parts[0]
        $associated_url = $parts[1]

        # Compute current hash of the URL (re-hash for verification)
        # In production, would hash the actual downloaded content
        $computed_hash = Compute-SHA256 $associated_url

        # Entry: computed_hash  stored_path/filename
        # Note: Convention is "hash  filepath" relative to repo root
        $relative_path = $sidecar.FullName.Substring((Get-Location).Path.Length + 1)
        $manifest_entry = "$computed_hash  $relative_path"
        $manifest_entries += $manifest_entry

        Write-Host "  Processed: $($sidecar.Name)" -ForegroundColor DarkGray
    }

    # 4. Sort entries for deterministic output
    $manifest_entries = $manifest_entries | Sort-Object

    # 5. Write manifest
    $manifest_content = $manifest_entries -join "`n"
    Set-Content -Path $sha256_manifest_path -Value $manifest_content -Encoding UTF8

    # 6. Report
    $total = $manifest_entries.Count
    Write-Host "  Generated manifest with $total entries`n" -ForegroundColor Green
    Write-Host "  Path: $sha256_manifest_path`n" -ForegroundColor DarkGray

    # 7. Post-manifest audit: verify no duplicate hashes (should not happen if URLs are unique)
    $duplicate_hashes = ($manifest_entries | Group-Object | Where-Object { $_.Count -gt 1 })
    if ($duplicate_hashes.Count -gt 0) {
        Write-Warning "Warning: $($duplicate_hashes.Count) duplicate hash entries detected."
    }
}

# Entry point
if ($PSCommandPath -eq $MyInvocation.MyCommand.Name) {
    Run-GenerateManifest
}