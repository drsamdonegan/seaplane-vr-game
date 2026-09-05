# Targeted host-only controls. Extract only the pure PERF helpers; never execute run_gates.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$tokens = $null; $parseErrors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $here 'run_gates.ps1'), [ref]$tokens, [ref]$parseErrors)
if ($parseErrors.Count) { throw ($parseErrors | Out-String) }
foreach ($name in @('Get-PerfField', 'Get-PerfMetricGateRows')) {
    $functions = @($ast.FindAll({ param($node)
        $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -ceq $name
    }, $true))
    if ($functions.Count -ne 1) { throw "Expected one pure helper: $name" }
    . ([scriptblock]::Create($functions[0].Extent.Text))
}
$script:controls = 0
$identities = @('PERF.game.median', 'PERF.render.median', 'PERF.gpu.median', 'PERF.frame.p99')
function Fixture {
    return @'
{"status":"PASS","errors":[],"label":"synthetic historical checkpoint","ms":{
"game":{"median":4.0,"p95":4.5,"p99":5.0},
"render":{"median":5.0,"p95":5.5,"p99":6.0},
"gpu":{"median":6.0,"p95":6.5,"p99":7.0},
"frame":{"median":7.0,"p95":7.5,"p99":8.0}}}
'@ | ConvertFrom-Json
}
function Assert-Identities($Decision) {
    if ($Decision.rows.Count -ne 4 -or
        (@($Decision.rows | ForEach-Object { $_.gate }) -join '|') -cne ($identities -join '|')) {
        throw 'The exact four PERF identities were not retained'
    }
}
function Assert-Unverified([string]$Name, $Decision, [bool]$Historical = $true) {
    Assert-Identities $Decision
    if ($Decision.ready -or @($Decision.rows | Where-Object {
        $_.state -cne 'SKIP' -or $_.value -cne 'UNVERIFIED' -or [string]::IsNullOrWhiteSpace($_.note)
    }).Count) { throw "$Name promoted unverified performance evidence" }
    if ($Historical -and @($Decision.rows | Where-Object {
        $_.note -notlike '*historical only:*excluded from acceptance*'
    }).Count) { throw "$Name did not label retained measurements as historical only" }
    $script:controls++
}

# Reproduce the actual defect: the refused current launch leaves a passing older summary.
Assert-Unverified 'refused current launch with old PASS' (Get-PerfMetricGateRows -Summary (Fixture) `
    -RunAttempted $true -ChildExit 3 -SummaryFresh $false -UnavailableReason 'REFUSED: ambient GPU 18%')
foreach ($exitCode in @(1, 3, $null)) {
    Assert-Unverified "failed/missing exit $exitCode even with fresh PASS" (Get-PerfMetricGateRows `
        -Summary (Fixture) -RunAttempted $true -ChildExit $exitCode -SummaryFresh $true)
}
Assert-Unverified 'zero exit with stale summary' (Get-PerfMetricGateRows -Summary (Fixture) `
    -RunAttempted $true -ChildExit 0 -SummaryFresh $false)
Assert-Unverified 'editor busy' (Get-PerfMetricGateRows -Summary (Fixture) -UnavailableReason 'another UnrealEditor is running')
Assert-Unverified 'SkipPerf does not accept cached PASS' (Get-PerfMetricGateRows -Summary (Fixture) -Skipped $true)
Assert-Unverified 'SkipPerf overrides asserted freshness' (Get-PerfMetricGateRows -Summary (Fixture) `
    -Skipped $true -RunAttempted $true -ChildExit 0 -SummaryFresh $true)
Assert-Unverified 'missing summary preserves inventory' (Get-PerfMetricGateRows -Summary $null) $false
Assert-Unverified 'unreadable fresh summary' (Get-PerfMetricGateRows -Summary $null `
    -RunAttempted $true -ChildExit 0 -SummaryFresh $true) $false
foreach ($status in @('FAIL', 'DIAGNOSTIC_COMPLETE')) {
    $fixture = Fixture; $fixture.status = $status
    Assert-Unverified "ineligible summary status $status" (Get-PerfMetricGateRows -Summary $fixture `
        -RunAttempted $true -ChildExit 0 -SummaryFresh $true)
}
$fixture = Fixture; $fixture | Add-Member acceptance_eligible $false
Assert-Unverified 'explicit acceptance false' (Get-PerfMetricGateRows -Summary $fixture `
    -RunAttempted $true -ChildExit 0 -SummaryFresh $true)
$fixture = Fixture; $fixture | Add-Member diagnostic ([pscustomobject]@{mode='physics_kinematic'})
Assert-Unverified 'diagnostic cannot become ordinary PERF' (Get-PerfMetricGateRows -Summary $fixture `
    -RunAttempted $true -ChildExit 0 -SummaryFresh $true)
$fixture = Fixture; $fixture.errors = @('missing camera proof')
Assert-Unverified 'summary errors block numeric acceptance' (Get-PerfMetricGateRows -Summary $fixture `
    -RunAttempted $true -ChildExit 0 -SummaryFresh $true)

$decision = Get-PerfMetricGateRows -Summary (Fixture) -RunAttempted $true -ChildExit 0 -SummaryFresh $true
Assert-Identities $decision
if (-not $decision.ready -or @($decision.rows | Where-Object state -cne 'PASS').Count -or
    (@($decision.rows | ForEach-Object need) -join '|') -cne '<= 5.95 ms|<= 5.95 ms|<= 8.07 ms|<= 9.44 ms') {
    throw 'Valid current evidence or unchanged 85% budgets were not preserved'
}
$script:controls++
$fixture = Fixture; $fixture.ms.gpu.median = 20.0
$decision = Get-PerfMetricGateRows -Summary $fixture -RunAttempted $true -ChildExit 0 -SummaryFresh $true
Assert-Identities $decision
if ($decision.rows[2].state -cne 'FAIL' -or $decision.rows[2].value -cne '20 ms') {
    throw 'An actual current budget failure was not retained'
}
$script:controls++
foreach ($number in @($null, '1', $true, [double]::NaN, [double]::PositiveInfinity, -1.0)) {
    $fixture = Fixture; $fixture.ms.gpu.median = $number
    $decision = Get-PerfMetricGateRows -Summary $fixture -RunAttempted $true -ChildExit 0 -SummaryFresh $true
    Assert-Identities $decision
    if ($decision.rows[2].state -cne 'SKIP' -or $decision.rows[2].value -cne 'UNVERIFIED') {
        throw "Invalid numeric measurement was accepted: $number"
    }
    $script:controls++
}
$fixture = Fixture; $fixture.ms.PSObject.Properties.Remove('frame')
$decision = Get-PerfMetricGateRows -Summary $fixture -RunAttempted $true -ChildExit 0 -SummaryFresh $true
Assert-Identities $decision
if ($decision.rows[3].state -cne 'SKIP' -or $decision.rows[3].value -cne 'UNVERIFIED') {
    throw 'Missing frame data dropped or passed PERF.frame.p99'
}
$script:controls++
Write-Output "PERF_GATE_SELFTEST PASS controls=$controls identities=$($identities -join ',') engines=0"
