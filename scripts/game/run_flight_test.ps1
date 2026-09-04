# run_flight_test.ps1 -- G-FLIGHT-0 (GAME-RUNBOOK P0.H1) and later flight gates.
#
# The flight tests carry EAutomationTestFlags::ClientContext, like the Chaos regression test, so
# they need a GAME client, not the editor commandlet. Two ways to get one:
#   default     the editor binary in -game mode (no packaging; NullRHI unless -Render)
#   -Packaged   BuildScripts\RunPackagedTests.ps1 against the newest LocalBuilds package (Gauntlet)
# Writes the automation report to Saved\AutomationReports\flight, writes fail-closed composite
# evidence to gates\flight_test.json, and prints every test's state. Unreal counts a successful
# test that emitted a warning in succeededWithWarnings rather than succeeded; both are green only
# when each requested test's own state is Success and its error count is zero.
# Refuses while another UnrealEditor process is alive (one project, one editor).
param(
    [string]$Filter = "SeaplaneVR.Flight",
    [string]$Map = "/Game/SeaplaneVR/Maps/L_FlightTest",
    [switch]$Packaged,
    [switch]$Render,
    [int]$TimeoutSec = 900
)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$G = (Resolve-Path (Join-Path $here "..\..")).Path
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$logDir = Join-Path $here "logs"; New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$report = Join-Path $G "unreal\SeaplaneVR\Saved\AutomationReports\flight"
$gatePath = Join-Path $G "gates\flight_test.json"
$dedicatedGatePath = $(if ($Filter -ceq "SeaplaneVR.Input.Pass0Replay") {
    Join-Path $G "gates\input_replay.json"
} else { $null })
New-Item -ItemType Directory -Force -Path (Split-Path $gatePath) | Out-Null
function Get-Sha256Shared([string]$Path) {
    # Unreal can leave an inherited redirect handle open briefly after the editor process exits.
    # Hash the completed bytes with read/write sharing instead of dropping provenance.
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($sha.ComputeHash($stream))).Replace("-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
        $stream.Dispose()
    }
}

if (@(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
    Write-Output "REFUSED: UnrealEditor already running -- another agent owns the project; wait."; exit 3
}
if (Test-Path $report) { Remove-Item $report -Recurse -Force }
New-Item -ItemType Directory -Force -Path $report | Out-Null

if ($Packaged) {
    $build = Get-ChildItem (Join-Path $G "unreal\SeaplaneVR\LocalBuilds") -Directory -ErrorAction SilentlyContinue |
             Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $build) { Write-Output "REFUSED: no package under unreal\SeaplaneVR\LocalBuilds"; exit 3 }
    $env:SEAPLANE_UE_ROOT = (Split-Path $env.ue -Parent)
    & (Join-Path $G "unreal\SeaplaneVR\BuildScripts\RunPackagedTests.ps1") -PackagedBuild $build.FullName -TestFilter $Filter 2>&1 |
        Tee-Object -FilePath (Join-Path $logDir "flight_test_packaged.log") | Out-Null
    Write-Output "packaged run done; Gauntlet writes its own report under the engine's GauntletTemp (see log)"
    exit 0
}

$exe = Join-Path $env.ue "Binaries\Win64\UnrealEditor.exe"
$args = @("`"$($env.proj)`"", $Map, "-game", "-unattended", "-nop4", "-nosplash", "-nosound", "-stdout", "-FullStdOutLogOutput",
          "-ExecCmds=`"Automation RunTests $Filter;Quit`"", "-ReportExportPath=`"$report`"", "-TestExit=`"Automation Test Queue Empty`"", "-log")
if (-not $Render) { $args += "-NullRHI" } else { $args += @("-windowed", "-ResX=1280", "-ResY=720") }
$log = Join-Path $logDir "flight_test.log"
$stderrLog = Join-Path $logDir "flight_test.stderr.log"
Write-Output "> $exe $($args -join ' ')"
$deadline = [DateTime]::UtcNow.AddSeconds($TimeoutSec)
$p = Start-Process -FilePath $exe -ArgumentList $args -PassThru -NoNewWindow -RedirectStandardOutput $log -RedirectStandardError $stderrLog
$seenEditor = $false
do {
    $liveEditors = @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($liveEditors.Count -gt 0) { $seenEditor = $true }
    if ($seenEditor -and $liveEditors.Count -eq 0) { break }
    Start-Sleep -Milliseconds 250
} while ([DateTime]::UtcNow -lt $deadline)
$timedOut = $liveEditors.Count -gt 0 -or -not $seenEditor
if ($timedOut) {
    foreach ($editor in $liveEditors) { try { $editor.Kill() } catch {} }
    Write-Output "TIMEOUT after ${TimeoutSec}s"
}
$p.Refresh()
$exitCode = $null
if ($p.HasExited) {
    try { $p.WaitForExit(); $exitCode = [int]$p.ExitCode } catch {}
}
$p.Dispose()
Write-Output "exit=$exitCode (not trusted; the report is the evidence)"

$idx = Join-Path $report "index.json"
if (Test-Path $idx) {
    $rep = Get-Content $idx -Raw | ConvertFrom-Json
    $tests = @($rep.tests)
    foreach ($t in $tests) {
        Write-Output ("  {0,-8} {1}" -f $t.state, $t.fullTestPath)
        foreach ($e in @($t.entries)) { if ($e.event.type -in @("Error", "Warning", "Info")) { Write-Output ("           " + $e.event.type + ": " + $e.event.message) } }
    }
    $success = [int]$rep.succeeded + [int]$rep.succeededWithWarnings
    $redTests = @($tests | Where-Object { "$($_.state)" -notmatch '^Success$' -or [int]$_.errors -ne 0 })
    $ok = -not $timedOut -and ($null -eq $exitCode -or $exitCode -eq 0) -and
          $tests.Count -gt 0 -and $redTests.Count -eq 0 -and
          [int]$rep.failed -eq 0 -and [int]$rep.notRun -eq 0 -and $success -eq $tests.Count
    $testEvidence = @($tests | ForEach-Object {
        [pscustomobject]@{
            path = $_.fullTestPath
            state = $_.state
            warnings = [int]$_.warnings
            errors = [int]$_.errors
        }
    })
    [pscustomobject]@{
        schema_version = 2
        composite = $true
        result = $(if ($ok) { "PASS" } else { "FAIL" })
        ok = $ok
        completed_utc = (Get-Date).ToUniversalTime().ToString("o")
        filter = $Filter
        map = $Map
        render = [bool]$Render
        process = [pscustomobject]@{ exit_code = $exitCode; timed_out = $timedOut }
        harness = [pscustomobject]@{
            path = $MyInvocation.MyCommand.Path
            sha256 = Get-Sha256Shared $MyInvocation.MyCommand.Path
        }
        report = [pscustomobject]@{
            path = $idx
            sha256 = Get-Sha256Shared $idx
            succeeded = [int]$rep.succeeded
            succeeded_with_warnings = [int]$rep.succeededWithWarnings
            failed = [int]$rep.failed
            not_run = [int]$rep.notRun
        }
        log = [pscustomobject]@{
            path = $log
            sha256 = Get-Sha256Shared $log
        }
        stderr_log = [pscustomobject]@{
            path = $stderrLog
            sha256 = Get-Sha256Shared $stderrLog
        }
        tests = $testEvidence
    } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $gatePath -Encoding utf8
    if ($dedicatedGatePath) { Copy-Item -LiteralPath $gatePath -Destination $dedicatedGatePath -Force }
    Write-Output ("FLIGHT_TESTS passed=" + $success + " failed=" + $rep.failed + " notRun=" + $rep.notRun + " result=" + $(if ($ok) { "PASS" } else { "FAIL" }))
    Write-Output "FLIGHT_TEST_EVIDENCE $gatePath"
    if (-not $ok) { exit 1 }
} else {
    Write-Output "NO REPORT at $idx -- check $log for 'Automation' lines (a ClientContext test that never ran shows nothing)"
    Select-String -Path $log -Pattern "Automation|LogAutomation" | Select-Object -Last 12 | ForEach-Object { $_.Line }
    [pscustomobject]@{
        schema_version = 2
        composite = $true
        result = "FAIL"
        ok = $false
        completed_utc = (Get-Date).ToUniversalTime().ToString("o")
        filter = $Filter
        map = $Map
        render = [bool]$Render
        process = [pscustomobject]@{ exit_code = $exitCode; timed_out = $timedOut }
        harness = [pscustomobject]@{
            path = $MyInvocation.MyCommand.Path
            sha256 = Get-Sha256Shared $MyInvocation.MyCommand.Path
        }
        reason = "automation report missing"
        expected_report = $idx
        log = [pscustomobject]@{
            path = $log
            sha256 = $(if (Test-Path $log) { Get-Sha256Shared $log } else { $null })
        }
        stderr_log = [pscustomobject]@{
            path = $stderrLog
            sha256 = $(if (Test-Path $stderrLog) { Get-Sha256Shared $stderrLog } else { $null })
        }
    } | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $gatePath -Encoding utf8
    if ($dedicatedGatePath) { Copy-Item -LiteralPath $gatePath -Destination $dedicatedGatePath -Force }
    exit 1
}
