# perf_probe.ps1 -- the stereo denominator (GAME-RUNBOOK P0.A2 / P0.K1).
#
# Runs the real renderer in emulated stereo at 2 x 2000 x 2040, captures an exact frame
# count, and emits raw/log/summary evidence. The summary rejects incomplete or mismatched CSVs.
param(
    [ValidateSet("static", "sequence", "autofly")][string]$Mode = "sequence",
    [switch]$Packaged,
    [int]$Frames = 5400,
    [int]$ResX = 4000,
    [int]$ResY = 2040,
    [string]$Map = "/Game/SeaplaneVR/Maps/L_Island",
    [string]$Label = "",
    [switch]$AllowBusyGpu
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json

if ($Packaged -and -not $PSBoundParameters.ContainsKey("Mode")) { $Mode = "autofly" }
if ($Frames -le 300) { Write-Output "REFUSED: Frames must exceed the 300-frame warm-up"; exit 3 }
if ($ResX -ne 4000 -or $ResY -ne 2040) {
    Write-Output "REFUSED: P0.A2 denominator is fixed at 4000x2040"
    exit 3
}

$others = Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }
if ($others) {
    Write-Output ("REFUSED: UnrealEditor already running (pid " + (($others | ForEach-Object { $_.Id }) -join ",") + ").")
    exit 3
}

$backgroundGpuPercent = $null
$nvidiaSmi = Get-Command "nvidia-smi" -ErrorAction SilentlyContinue
if ($nvidiaSmi) {
    $utilSamples = @()
    1..5 | ForEach-Object {
        $reading = & $nvidiaSmi.Source --query-gpu=utilization.gpu --format=csv,noheader,nounits
        $utilSamples += [int](($reading | Select-Object -First 1).Trim())
        Start-Sleep -Milliseconds 500
    }
    $orderedUtil = @($utilSamples | Sort-Object)
    $backgroundGpuPercent = $orderedUtil[[int][math]::Floor($orderedUtil.Count / 2)]
    if ($backgroundGpuPercent -gt 10 -and -not $AllowBusyGpu) {
        Write-Output "REFUSED: background GPU utilisation median is ${backgroundGpuPercent}% (>10%); close GPU/VR workloads and retry"
        exit 3
    }
}

$actorEvidencePath = Join-Path $gameRoot "gates\perf_actor.json"
$mapFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$sequenceFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Cinematics\LS_IslandFlythrough.uasset"
$specFile = Join-Path $gameRoot "tools\unreal_art\spec_fly.json"
if ($Mode -eq "sequence") {
    if (-not (Test-Path -LiteralPath $actorEvidencePath)) {
        Write-Output "REFUSED: gates\perf_actor.json is absent; run make_perf_actor.py first"
        exit 3
    }
    $actorEvidence = Get-Content -LiteralPath $actorEvidencePath -Raw | ConvertFrom-Json
    if (-not $actorEvidence.ok -or $actorEvidence.verified_count -ne 1 -or
        $actorEvidence.actors[0].loop_count -ne -1 -or
        [math]::Abs([double]$actorEvidence.sequence_timing.duration_seconds - 60.0) -gt 0.001) {
        Write-Output "REFUSED: perf actor/closed 60 s sequence evidence is not green"
        exit 3
    }
    foreach ($entry in @(@("map", $mapFile), @("sequence", $sequenceFile), @("spec", $specFile))) {
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $entry[1]).Hash
        $expected = $actorEvidence.artifacts.($entry[0]).sha256
        if ($actual -ne $expected) {
            Write-Output "REFUSED: $($entry[0]) changed since perf actor verification"
            exit 3
        }
    }
}

if ($Packaged) {
    $exe = Get-ChildItem (Join-Path $gameRoot "unreal\SeaplaneVR\LocalBuilds") -Recurse -Filter "SeaplaneVR.exe" -ErrorAction SilentlyContinue |
           Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
    if (-not $exe) {
        Write-Output "REFUSED: no packaged SeaplaneVR.exe under unreal\SeaplaneVR\LocalBuilds"
        exit 3
    }
    $launchArgs = @()
} else {
    $exe = Join-Path $config.ue "Binaries\Win64\UnrealEditor.exe"
    $launchArgs = @("`"$($config.proj)`"", $Map, "-game")
}

$probeId = [guid]::NewGuid().ToString("N")
$launchArgs += @(
    "-emulatestereo", "-ResX=$ResX", "-ResY=$ResY", "-ForceRes", "-windowed", "-novsync",
    "-nosound", "-NoLoadingScreen", "-NoScreenMessages", "-unattended", "-nosplash", "-nopause",
    "-log", "-stdout", "-FullStdOutLogOutput", "-csvCaptureFrames=$Frames", "-csvGpuStats",
    "-csvMetadata=seaplaneprobeid=$probeId", "-ExitAfterCsvProfiling"
)
if ($Mode -eq "autofly") {
    $autoFly = (Resolve-Path (Join-Path $here "autofly.json")).Path
    $launchArgs += "-AutoFly=`"$autoFly`""
}

$projectCsv = Join-Path $gameRoot "unreal\SeaplaneVR\Saved\Profiling\CSV"
$engineCsv = Join-Path $env:LOCALAPPDATA "UnrealEngine\5.8\Saved\Profiling\CSV"
$packageRoot = Join-Path $gameRoot "unreal\SeaplaneVR\LocalBuilds"
function Get-ProfileCsvs {
    $roots = @($projectCsv, $engineCsv)
    if ($Packaged) { $roots += $packageRoot }
    $files = @()
    foreach ($root in ($roots | Select-Object -Unique)) {
        if (Test-Path -LiteralPath $root) {
            $files += Get-ChildItem -LiteralPath $root -Recurse -Filter "*.csv" -File -ErrorAction SilentlyContinue
        }
    }
    return @($files)
}

$before = @{}
foreach ($file in (Get-ProfileCsvs)) { $before[$file.FullName] = $true }
$mapHashBefore = (Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash
$sequenceHashBefore = (Get-FileHash -Algorithm SHA256 -LiteralPath $sequenceFile).Hash
$specHashBefore = (Get-FileHash -Algorithm SHA256 -LiteralPath $specFile).Hash

$outDir = Join-Path $gameRoot "perf"
$logDir = Join-Path $outDir "logs"
New-Item -ItemType Directory -Force -Path $outDir, $logDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
$stdoutLog = Join-Path $logDir "probe-$stamp.stdout.log"
$stderrLog = Join-Path $logDir "probe-$stamp.stderr.log"
$command = "$exe $($launchArgs -join ' ')"
Write-Output "> $command"
$started = Get-Date
$process = Start-Process -FilePath $exe -ArgumentList $launchArgs -PassThru -NoNewWindow `
    -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog

# At this resolution a slow baseline can be well below 30 fps. A timeout is always a failed
# capture: a partial CSV is retained for diagnosis but can never become latest.json.
$budgetSec = [int]([math]::Max(720, $Frames / 8 + 180))
$timedOut = -not $process.WaitForExit($budgetSec * 1000)
if ($timedOut) {
    try { $process.Kill() } catch {}
    Start-Sleep -Seconds 3
    Write-Output "FAILED: profiling exceeded ${budgetSec}s; partial output retained, never accepted"
    exit 1
}
$process.Refresh()
$elapsed = [int]((Get-Date) - $started).TotalSeconds
Write-Output "run took $elapsed s, exit=$($process.ExitCode)"
if ($process.ExitCode -ne 0) {
    Write-Output "FAILED: renderer returned nonzero; inspect $stdoutLog and $stderrLog"
    exit 1
}

$newCsvs = @(Get-ProfileCsvs | Where-Object {
    -not $before.ContainsKey($_.FullName) -and $_.LastWriteTime -ge $started.AddSeconds(-2)
} | Sort-Object LastWriteTime -Descending)
$csv = $newCsvs | Where-Object {
    Select-String -LiteralPath $_.FullName -SimpleMatch $probeId -Quiet
} | Select-Object -First 1
if (-not $csv) {
    Write-Output "FAILED: no finalized CSV carrying probe id $probeId under project, engine, or packaged profiling roots"
    exit 1
}

$mapHashAfter = (Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash
$sequenceHashAfter = (Get-FileHash -Algorithm SHA256 -LiteralPath $sequenceFile).Hash
$specHashAfter = (Get-FileHash -Algorithm SHA256 -LiteralPath $specFile).Hash
if ($mapHashAfter -ne $mapHashBefore -or $sequenceHashAfter -ne $sequenceHashBefore -or $specHashAfter -ne $specHashBefore) {
    Write-Output "FAILED: map, sequence, or route spec changed during the capture"
    exit 1
}

$capture = Join-Path $outDir "capture-$stamp.csv"
$summary = Join-Path $outDir "summary-$stamp.json"
$latest = Join-Path $outDir "latest.json"
Copy-Item -LiteralPath $csv.FullName -Destination $capture
if (Test-Path -LiteralPath $summary) { Remove-Item -LiteralPath $summary }
if (Test-Path -LiteralPath $latest) { Remove-Item -LiteralPath $latest }
$runLabel = if ($Label) { $Label } else { "$Mode $(if ($Packaged) {'packaged'} else {'editor-game'}) ${ResX}x${ResY}" }
$summaryArgs = @(
    (Join-Path $here "perf_summarise.py"), $capture, $summary,
    "--warmup", "300", "--frames", "$Frames", "--res-x", "$ResX", "--res-y", "$ResY",
    "--label", $runLabel, "--mode", $Mode, "--emulated", "--command", $command,
    "--map", $mapFile, "--sequence", $sequenceFile, "--spec", $specFile,
    "--actor-evidence", $actorEvidencePath, "--probe-id", $probeId
)
if ($null -ne $backgroundGpuPercent) {
    $summaryArgs += @("--background-gpu-percent", "$backgroundGpuPercent")
}
if ($Mode -eq "sequence") { $summaryArgs += "--require-motion" }
& $config.python @summaryArgs
$summaryExit = $LASTEXITCODE
if (-not (Test-Path -LiteralPath $summary)) {
    Write-Output "FAILED: summariser did not produce fresh output"
    exit 1
}
Copy-Item -LiteralPath $summary -Destination $latest
if ($summaryExit -ne 0) {
    Write-Output "FAILED: capture summary rejected; evidence retained at $summary"
    exit $summaryExit
}
Write-Output "PERF_DONE $latest"
