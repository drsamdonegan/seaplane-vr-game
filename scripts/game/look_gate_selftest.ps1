# Pure host controls for canonical identities and fail-closed LOOK reconciliation.
# Does not invoke run_gates, shot_stats, Blender or Unreal, and writes no evidence.
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $here "look_gate_common.ps1")
$catalogue = @(Get-LookGateCatalogue (Join-Path $here "required_look_gates.json"))
$canonicalNames = @($catalogue | ForEach-Object { $_.gate })

# Independently pinned to the exact ordered identities in BOTH preserved lighting cycles.
# No historical measured values or pass states are imported into a current fixture.
$algorithm = [System.Security.Cryptography.SHA256]::Create()
try {
    $identityBytes = [Text.Encoding]::UTF8.GetBytes(($canonicalNames -join "`n"))
    $identityHash = ([BitConverter]::ToString($algorithm.ComputeHash($identityBytes))).Replace('-', '').ToLowerInvariant()
} finally { $algorithm.Dispose() }
if ($identityHash -cne "beb86e082b56d90b9ca1cfc98541a0071272b885b0dd62846ca60726c254a921") {
    throw "Canonical LOOK identities changed; compare with the historical catalogue before changing this pin"
}

$fixture = @($catalogue | ForEach-Object {
    [pscustomobject]@{ shot = $_.shot; gate = $_.metric; pass = $true; detail = "synthetic measurement" }
})
$validJson = ConvertTo-Json -InputObject $fixture -Depth 5
$controlCount = 0
function Assert-Names($rows) {
    $actual = @($rows | ForEach-Object { $_.gate })
    if ($actual.Count -ne $canonicalNames.Count -or
        ($actual -join "`n") -cne ($canonicalNames -join "`n")) {
        throw "Output identities/order differ from the independently pinned catalogue"
    }
}
function Assert-Rejected([string]$Name, [AllowNull()][string]$JsonText,
                         [bool]$Ready = $true, [string]$Reason = "fixture unavailable") {
    $result = Resolve-LookMetricEvidence -Catalogue $catalogue -JsonText $JsonText `
        -EvidenceReady $Ready -UnavailableReason $Reason
    Assert-Names $result.rows
    if ($result.complete -or $result.errors.Count -eq 0 -or
        @($result.rows | Where-Object { $_.state -cne "SKIP" -or $_.value -cne "UNVERIFIED" -or
            [string]::IsNullOrWhiteSpace($_.note) }).Count -ne 0) {
        throw "$Name accepted unavailable/invalid evidence"
    }
    if (-not $Ready -and @($result.rows | Where-Object { $_.note -cne $Reason }).Count -ne 0) {
        throw "$Name did not retain the actual unavailability cause"
    }
    $script:controlCount++
}

$result = Resolve-LookMetricEvidence -Catalogue $catalogue -JsonText $validJson -EvidenceReady $true
Assert-Names $result.rows
if (-not $result.complete -or @($result.rows | Where-Object { $_.state -cne "PASS" }).Count -ne 0) {
    throw "Valid complete synthetic evidence was rejected: $($result.errors -join '; ')"
}
$controlCount++

$failedFixture = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
$failedFixture[0].pass = $false
$failedFixture[0].detail = "synthetic observed failure"
$result = Resolve-LookMetricEvidence -Catalogue $catalogue `
    -JsonText (ConvertTo-Json -InputObject $failedFixture -Depth 5) -EvidenceReady $true
Assert-Names $result.rows
if (-not $result.complete -or $result.rows[0].state -cne "FAIL" -or
    $result.rows[0].note -cne "synthetic observed failure" -or
    @($result.rows | Where-Object { $_.state -ceq "PASS" }).Count -ne 54) {
    throw "Valid product failure was confused with incomplete evidence: $($result.errors -join '; '); first=$($result.rows[0].state) $($result.rows[0].note)"
}
$controlCount++

# Old all-PASS values are deliberately supplied to prove they cannot leak through refusal.
foreach ($reason in @("missing capture manifest", "stale runtime module hash", "fewer than three PNGs",
                      "missing grading output", "grading output predates invocation", "runner aborted")) {
    Assert-Rejected $reason $validJson $false $reason
}
Assert-Rejected "malformed JSON" '{broken'
Assert-Rejected "wrong JSON shape" '{"pass":true}'
Assert-Rejected "empty array" '[]'
Assert-Rejected "omitted metric" (ConvertTo-Json -InputObject @($fixture[0..53]) -Depth 5)

$mutated = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
$mutated[54] = $mutated[0]
Assert-Rejected "duplicate replacing missing identity" (ConvertTo-Json -InputObject $mutated -Depth 5)
$mutated = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
$mutated[54].gate = "unrelated extra metric"
Assert-Rejected "unexpected replacing missing identity" (ConvertTo-Json -InputObject $mutated -Depth 5)
$mutated = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
$mutated[0].shot = $mutated[0].shot.ToUpperInvariant()
Assert-Rejected "case-substituted identity" (ConvertTo-Json -InputObject $mutated -Depth 5)
foreach ($invalidPass in @("true", "false", 1)) {
    $mutated = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
    $mutated[0].pass = $invalidPass
    Assert-Rejected "non-Boolean pass $invalidPass" (ConvertTo-Json -InputObject $mutated -Depth 5)
}
$mutated = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
$mutated[0].PSObject.Properties.Remove("detail")
Assert-Rejected "missing row field" (ConvertTo-Json -InputObject $mutated -Depth 5)
$mutated = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
$mutated[0] = $null
Assert-Rejected "null row" (ConvertTo-Json -InputObject $mutated -Depth 5)

$reverse = @($validJson | ConvertFrom-Json | ForEach-Object { $_ })
[array]::Reverse($reverse)
$result = Resolve-LookMetricEvidence -Catalogue $catalogue `
    -JsonText (ConvertTo-Json -InputObject $reverse -Depth 5) -EvidenceReady $true
Assert-Names $result.rows
if (-not $result.complete) { throw "Complete reordered identities were rejected" }
$controlCount++

# The same pure function runs in run_gates.finally: even an early exception must expose
# every expected metric plus all four stages, while retaining unrelated evidence.
$prior = [pscustomobject]@{ gate = "TEST.synthetic"; state = "PASS"; value = "kept"; need = ""; note = "" }
$completed = @(Complete-LookGateInventory -Catalogue $catalogue -Rows @($prior) -Reason "synthetic early abort")
$metricRows = @($completed | Where-Object { $_.gate -clike "LOOK.ue* :: *" })
Assert-Names $metricRows
if (@($metricRows | Where-Object { $_.state -cne "SKIP" -or $_.value -cne "UNVERIFIED" -or
        $_.note -cne "synthetic early abort" }).Count -ne 0 -or
    @($completed | Where-Object { $_.gate -ceq "TEST.synthetic" -and $_.value -ceq "kept" }).Count -ne 1) {
    throw "Early-abort backfill lost identities, evidence or cause"
}
foreach ($stage in @("LOOK.capture", "LOOK.manifest", "LOOK.shot_stats", "LOOK.capture_age")) {
    if (@($completed | Where-Object { $_.gate -ceq $stage }).Count -ne 1) { throw "Missing stage: $stage" }
}
$again = @(Complete-LookGateInventory -Catalogue $catalogue -Rows $completed)
if (($again | ConvertTo-Json -Depth 5) -cne ($completed | ConvertTo-Json -Depth 5)) {
    throw "Inventory backfill is not idempotent"
}
$controlCount++

Write-Output "LOOK_GATE_SELFTEST PASS controls=$controlCount identities_sha256=$identityHash"
