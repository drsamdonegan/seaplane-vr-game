# run_flight_test.ps1 -- G-FLIGHT-0 (GAME-RUNBOOK P0.H1) and later flight gates.
#
# The flight tests carry EAutomationTestFlags::ClientContext, like the Chaos regression test, so
# they need a GAME client, not the editor commandlet. Two ways to get one:
#   default     the editor binary in -game mode (no packaging; NullRHI unless -Render)
#   -Packaged   BuildScripts\RunPackagedTests.ps1 against the newest LocalBuilds package (Gauntlet)
# Writes the automation report to Saved\AutomationReports\flight and prints every test's state.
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
Write-Output "> $exe $($args -join ' ')"
$p = Start-Process -FilePath $exe -ArgumentList $args -PassThru -NoNewWindow -RedirectStandardOutput $log
if (-not $p.WaitForExit($TimeoutSec * 1000)) { try { $p.Kill() } catch {}; Write-Output "TIMEOUT after ${TimeoutSec}s" }
Write-Output "exit=$($p.ExitCode) (not trusted; the report is the evidence)"

$idx = Join-Path $report "index.json"
if (Test-Path $idx) {
    $rep = Get-Content $idx -Raw | ConvertFrom-Json
    foreach ($t in @($rep.tests)) {
        Write-Output ("  {0,-8} {1}" -f $t.state, $t.fullTestPath)
        foreach ($e in @($t.entries)) { if ($e.event.type -in @("Error", "Warning", "Info")) { Write-Output ("           " + $e.event.type + ": " + $e.event.message) } }
    }
    Write-Output ("FLIGHT_TESTS succeeded=" + $rep.succeeded + " failed=" + $rep.failed + " notRun=" + $rep.notRun)
} else {
    Write-Output "NO REPORT at $idx -- check $log for 'Automation' lines (a ClientContext test that never ran shows nothing)"
    Select-String -Path $log -Pattern "Automation|LogAutomation" | Select-Object -Last 12 | ForEach-Object { $_.Line }
}
