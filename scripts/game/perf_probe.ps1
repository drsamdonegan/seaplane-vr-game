# perf_probe.ps1 -- the stereo denominator (GAME-RUNBOOK P0.A2 / P0.K1).
#
# Launches the game (editor -game, or the packaged exe with -Packaged) in EMULATED STEREO at the
# PSVR2's per-eye size side by side (2 x 2000 x 2040), captures the CSV profiler for N frames,
# and summarises medians / p95 / p99 into perf\latest.json. -emulatestereo is verified present
# in the installed 5.8 source (GameViewportClient.cpp:1599). It renders both views without the
# compositor, so it under-reports device cost; the ratio is calibrated once at the first headset
# checkpoint (GAME-PLAN track A, L2) and stored in perf\calibration.json.
#
# Modes:
#   -Mode static    fixed spawn, no motion (always available)
#   -Mode sequence  a LevelSequenceActor tagged gen:perf auto-plays LS_IslandFlythrough
#                   (created once by make_perf_actor.py in the editor)
#   -Mode autofly   the aircraft's scripted pilot flies the 60 s loop (P0.K1 onward; needs -AutoFly support)
#
# REFUSES to run while another UnrealEditor process is alive on this machine: two editors on one
# project corrupt saves (ART_MATCH_GOAL.md, Session 2) and a second renderer skews the timing.
param(
    [ValidateSet("static", "sequence", "autofly")][string]$Mode = "sequence",
    [switch]$Packaged,
    [int]$Frames = 5400,
    [int]$ResX = 4000,
    [int]$ResY = 2040,
    [string]$Map = "/Game/SeaplaneVR/Maps/L_Island",
    [string]$Label = ""
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$G = (Resolve-Path (Join-Path $here "..\..")).Path
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json

$others = Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }
if ($others) {
    Write-Output ("REFUSED: UnrealEditor already running (pid " + (($others | ForEach-Object { $_.Id }) -join ",") + "). Another agent owns the project; wait.")
    exit 3
}

$proj = $env.proj
if ($Packaged) {
    $exe = Get-ChildItem (Join-Path $G "unreal\SeaplaneVR\LocalBuilds") -Recurse -Filter "SeaplaneVR.exe" -ErrorAction SilentlyContinue |
           Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
    if (-not $exe) { Write-Output "REFUSED: no packaged SeaplaneVR.exe under unreal\SeaplaneVR\LocalBuilds (run BuildScripts\PackageWin64.ps1)"; exit 3 }
    $args = @()
} else {
    $exe = Join-Path $env.ue "Binaries\Win64\UnrealEditor.exe"
    $args = @("`"$proj`"", $Map, "-game")
}
$args += @("-emulatestereo", "-ResX=$ResX", "-ResY=$ResY", "-ForceRes", "-windowed", "-novsync", "-nosound",
           "-NoLoadingScreen", "-NoScreenMessages", "-unattended", "-nosplash", "-nopause", "-log",
           "-csvCaptureFrames=$Frames", "-csvGpuStats", "-ExitAfterCsvProfiling")
if ($Mode -eq "autofly") { $args += "-AutoFly" }

$csvDir = Join-Path $G "unreal\SeaplaneVR\Saved\Profiling\CSV"
$before = @{}
if (Test-Path $csvDir) { Get-ChildItem $csvDir -Filter *.csv | ForEach-Object { $before[$_.FullName] = $true } }

Write-Output "> $exe $($args -join ' ')"
$t0 = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $args -PassThru -NoNewWindow
# -ExitAfterCsvProfiling should end the run; if 5.8 ignores it, kill after a generous budget
$budgetSec = [int]([math]::Max(240, $Frames / 30 + 120))
if (-not $p.WaitForExit($budgetSec * 1000)) {
    Write-Output "note: run exceeded ${budgetSec}s (ExitAfterCsvProfiling not honoured?) -- terminating"
    try { $p.Kill() } catch {}
    Start-Sleep -Seconds 3
}
Write-Output ("run took " + [int]((Get-Date) - $t0).TotalSeconds + " s, exit=" + $p.ExitCode + " (exit codes are not trusted; the CSV is the evidence)")

$csv = Get-ChildItem $csvDir -Filter *.csv -ErrorAction SilentlyContinue | Where-Object { -not $before.ContainsKey($_.FullName) } |
       Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $csv) { Write-Output "FAILED: no new CSV under $csvDir"; exit 1 }
$outDir = Join-Path $G "perf"; New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
Copy-Item $csv.FullName (Join-Path $outDir "capture-$stamp.csv")
$lbl = if ($Label) { $Label } else { "$Mode $(if ($Packaged) {'packaged'} else {'editor-game'}) ${ResX}x${ResY}" }
& python (Join-Path $here "perf_summarise.py") $csv.FullName (Join-Path $outDir "latest.json") --warmup 300 --label $lbl
Copy-Item (Join-Path $outDir "latest.json") (Join-Path $outDir "summary-$stamp.json")
Write-Output "PERF_DONE $outDir\latest.json"
