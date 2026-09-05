# Host-only LOOK reconciliation. No image grading, engine launches or evidence writes.
function Get-LookGateCatalogue([string]$Path) {
    $catalogue = Get-Content -LiteralPath $Path -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
    if ($catalogue.schema_version -ne 1) { throw "Unsupported LOOK catalogue schema" }
    $shotCounts = [ordered]@{
        "ue01-cove-from-water" = 20
        "ue02-island-from-sea" = 14
        "ue03-aerial-into-cove" = 21
    }
    $properties = @($catalogue.shots.PSObject.Properties)
    if ($properties.Count -ne $shotCounts.Count) { throw "LOOK catalogue shot inventory is not exact" }
    $seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($shot in $shotCounts.Keys) {
        $property = @($properties | Where-Object { $_.Name -ceq $shot })
        if ($property.Count -ne 1 -or @($property[0].Value).Count -ne $shotCounts[$shot]) {
            throw "LOOK catalogue metric inventory is invalid for $shot"
        }
        foreach ($metric in $property[0].Value) {
            if ($metric -isnot [string] -or [string]::IsNullOrWhiteSpace($metric)) {
                throw "LOOK catalogue contains an invalid metric name"
            }
            $identity = "LOOK.$shot :: $metric"
            if (-not $seen.Add($identity)) { throw "Duplicate LOOK catalogue identity: $identity" }
            [pscustomobject]@{ shot = $shot; metric = $metric; gate = $identity }
        }
    }
}

function Resolve-LookMetricEvidence {
    param(
        [object[]]$Catalogue,
        [AllowNull()][string]$JsonText,
        [bool]$EvidenceReady = $false,
        [string]$UnavailableReason = "current source-bound captures are unavailable"
    )
    $errors = @()
    $byIdentity = [System.Collections.Generic.Dictionary[string,object]]::new([System.StringComparer]::Ordinal)
    $expected = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($entry in $Catalogue) { [void]$expected.Add($entry.gate) }
    if (-not $EvidenceReady) {
        # Deliberately never parse previous results when provenance/freshness was refused.
        $errors += $UnavailableReason
    } else {
        try {
            if ([string]::IsNullOrWhiteSpace($JsonText) -or -not $JsonText.TrimStart().StartsWith("[")) {
                throw "grading output must be a JSON array"
            }
            # Assign first: Windows PowerShell 5.1 emits a JSON array as one pipeline
            # object, whereas PowerShell 7 enumerates it. Both must see the same rows.
            $decoded = $JsonText | ConvertFrom-Json -ErrorAction Stop
            $actual = @($decoded)
            if ($actual.Count -ne $Catalogue.Count) {
                $errors += "grading inventory has $($actual.Count)/$($Catalogue.Count) rows"
            }
            foreach ($row in $actual) {
                if ($null -eq $row) { $errors += "grading output contains a null row"; continue }
                $keys = @($row.PSObject.Properties.Name)
                if ($keys.Count -ne 4 -or @(@("shot", "gate", "pass", "detail") |
                        Where-Object { $_ -cnotin $keys }).Count -ne 0) {
                    $errors += "grading row fields are not exactly shot/gate/pass/detail"
                    continue
                }
                if ($row.shot -isnot [string] -or $row.gate -isnot [string] -or
                    $row.pass -isnot [bool] -or $row.detail -isnot [string]) {
                    $errors += "grading row has an invalid identity, non-Boolean pass or non-string detail"
                    continue
                }
                $identity = "LOOK.$($row.shot) :: $($row.gate)"
                if (-not $expected.Contains($identity)) {
                    $errors += "unexpected grading identity: $identity"
                } elseif ($byIdentity.ContainsKey($identity)) {
                    $errors += "duplicate grading identity: $identity"
                } else { $byIdentity.Add($identity, $row) }
            }
            foreach ($entry in $Catalogue) {
                if (-not $byIdentity.ContainsKey($entry.gate)) {
                    $errors += "missing grading identity: $($entry.gate)"
                }
            }
        } catch { $errors += "invalid grading output: $($_.Exception.Message)" }
    }
    $complete = $errors.Count -eq 0
    $reason = $errors -join "; "
    $rows = @(foreach ($entry in $Catalogue) {
        if ($complete) {
            $measurement = $byIdentity[$entry.gate]
            [pscustomobject]@{
                gate = $entry.gate
                state = $(if ($measurement.pass) { "PASS" } else { "FAIL" })
                value = ""; need = ""
                note = $measurement.detail
            }
        } else {
            [pscustomobject]@{
                gate = $entry.gate; state = "SKIP"; value = "UNVERIFIED"
                need = "current complete historical look diagnostics"; note = $reason
            }
        }
    })
    [pscustomobject]@{ complete = $complete; errors = $errors; rows = $rows }
}

function Complete-LookGateInventory {
    param([object[]]$Catalogue, [object[]]$Rows,
          [string]$Reason = "runner stopped before this LOOK identity could be evaluated")
    $seen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::Ordinal)
    foreach ($row in $Rows) { [void]$seen.Add($row.gate); $row }
    foreach ($stage in @("LOOK.capture", "LOOK.manifest", "LOOK.shot_stats", "LOOK.capture_age")) {
        if (-not $seen.Contains($stage)) {
            [pscustomobject]@{
                gate = $stage; state = $(if ($stage -eq "LOOK.manifest") { "FAIL" } else { "SKIP" })
                value = "UNVERIFIED"; need = "current capture evidence"; note = $Reason
            }
        }
    }
    foreach ($entry in $Catalogue) {
        if (-not $seen.Contains($entry.gate)) {
            [pscustomobject]@{
                gate = $entry.gate; state = "SKIP"; value = "UNVERIFIED"
                need = "current complete historical look diagnostics"; note = $Reason
            }
        }
    }
}
