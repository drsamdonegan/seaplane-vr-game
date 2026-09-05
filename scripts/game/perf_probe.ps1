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
    [ValidateSet('/Game/SeaplaneVR/Maps/L_IslandJourney_V1', '/Game/SeaplaneVR/Maps/L_Island')]
    [string]$Map = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1',
    [string]$Label = "",
    [ValidateSet("disabled", "water_hidden", "vegetation_hidden", "rock_unlit", "flat_water", "physics_kinematic")]
    [string]$DiagnosticMode = "",
    [switch]$AllowBusyGpu
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
. (Join-Path $here 'runtime_target.ps1')
if ($Packaged -and -not $PSBoundParameters.ContainsKey("Mode")) { $Mode = "autofly" }
$target = Get-SeaplaneRuntimeTarget -Map $Map -DiagnosticMode $DiagnosticMode -LegacyInert:($Mode -ne 'autofly')
# The existing sequence/AutoFly routes exercise the legacy seated pawn. There is no
# verified production independent-aircraft workload or native loaded-map proof yet.
# Refuse before any renderer/process, output replacement, or ambient GPU sampling.
if (-not $target.LegacyDiagnostic) {
    Write-Output "REFUSED: production PERF is UNVERIFIED: independent-aircraft workload and native loaded-map/GameMode proof required for $($target.Url); acceptance_eligible=false"
    exit 3
}
$config = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json

if ($DiagnosticMode -and ($Map -cne "/Game/SeaplaneVR/Maps/L_Island" -or
    ($DiagnosticMode -eq "physics_kinematic" -and $Mode -ne "autofly"))) {
    throw "Null diagnostics require L_Island; physics_kinematic requires -Mode autofly."
}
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
$mapFile = Join-Path $gameRoot $target.MapRelativeFile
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

$packageRoot = Join-Path $gameRoot "unreal\SeaplaneVR\LocalBuilds\Win64-Development"
if ($Packaged) {
    # Launch the renderer itself, never the small BootstrapPackagedGame at the archive root.
    # Owning the real process makes timeout and native-exit evidence unambiguous.
    $packagedRenderer = Join-Path $packageRoot "SeaplaneVR\Binaries\Win64\SeaplaneVR.exe"
    if (-not (Test-Path -LiteralPath $packagedRenderer -PathType Leaf)) {
        Write-Output "REFUSED: canonical packaged renderer is absent: $packagedRenderer"
        exit 3
    }
    $exe = (Resolve-Path -LiteralPath $packagedRenderer).Path
    $launchArgs = @($target.Url)
} else {
    $exe = Join-Path $config.ue "Binaries\Win64\UnrealEditor.exe"
    $launchArgs = @("`"$($config.proj)`"", $target.Url, "-game")
}

$probeId = [guid]::NewGuid().ToString("N")
$launchArgs += @(
    "-emulatestereo", "-ResX=$ResX", "-ResY=$ResY", "-ForceRes", "-windowed", "-novsync",
    "-nosound", "-NoLoadingScreen", "-NoScreenMessages", "-unattended", "-nosplash", "-nopause",
    "-log", "-stdout", "-FullStdOutLogOutput", "-csvCaptureFrames=$Frames", "-csvGpuStats",
    "-csvMetadata=seaplaneprobeid=$probeId", "-ExitAfterCsvProfiling"
)
if ($Packaged) {
    # UE 5.8's packaged D3D11 CSV processing-thread teardown terminates this build with
    # ECrashExitCodes::CrashReporterCrashed (777003). The official single-threaded profiler
    # switch preserves the finalized CSV and makes the renderer return its real clean status.
    $launchArgs += "-csvNoProcessingThread"
}
if ($Mode -eq "autofly") {
    $autoFly = (Resolve-Path (Join-Path $here "autofly.json")).Path
    $launchArgs += "-AutoFly=`"$autoFly`""
}

$projectCsv = Join-Path $gameRoot "unreal\SeaplaneVR\Saved\Profiling\CSV"
$engineCsv = Join-Path $env:LOCALAPPDATA "UnrealEngine\5.8\Saved\Profiling\CSV"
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

$outDir = Join-Path $gameRoot 'perf/legacy'
$nullRun = $null
if ($DiagnosticMode) {
    . (Join-Path $here "null_modes.ps1")
    $runtimeInputs = @($MyInvocation.MyCommand.Path, (Join-Path $here 'runtime_target.ps1'), $exe, (Join-Path $here "perf_summarise.py"))
    if ($Packaged) {
        $runtimeInputs += @(Get-ChildItem -LiteralPath $packageRoot -Recurse -File |
            Where-Object Extension -In @('.exe', '.pak', '.utoc', '.ucas') | ForEach-Object FullName)
    } else {
        $runtimeInputs += Join-Path $gameRoot "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll"
    }
    $nullRun = New-SeaplaneNullRun -GameRoot $gameRoot -Mode $DiagnosticMode -Purpose "perf" -Sources $runtimeInputs
    $outDir = Join-Path $nullRun.directory "perf"
    $launchArgs += @(Get-SeaplaneNullArguments $nullRun)
    $launchArgs += "-FORCELOGFLUSH"
}
$logDir = Join-Path $outDir "logs"
New-Item -ItemType Directory -Force -Path $outDir, $logDir | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
$stdoutLog = Join-Path $logDir "probe-$stamp.stdout.log"
$stderrLog = Join-Path $logDir "probe-$stamp.stderr.log"
$command = "$exe $($launchArgs -join ' ')"
Write-Output "> $command"
$started = Get-Date
$startInfo = New-Object System.Diagnostics.ProcessStartInfo
$startInfo.FileName = $exe
$startInfo.Arguments = $launchArgs -join " "
$startInfo.WorkingDirectory = Split-Path -Parent $exe
$startInfo.UseShellExecute = $false
$startInfo.CreateNoWindow = $true
$startInfo.RedirectStandardOutput = $true
$startInfo.RedirectStandardError = $true
$process = New-Object System.Diagnostics.Process
$process.StartInfo = $startInfo
$processStarted = $false
$stdoutTask = $null
$stderrTask = $null
$timedOut = $false
$exitCode = $null
$runError = $null
try {
    if (-not $process.Start()) { throw "Process.Start returned false" }
    $processStarted = $true
    # Begin both reads before waiting: either redirected pipe can otherwise fill and deadlock.
    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()

    # At this resolution a slow baseline can be well below 30 fps. A timeout is always a failed
    # capture: a partial CSV is retained for diagnosis but can never become latest.json.
    $budgetSec = [int]([math]::Max(720, $Frames / 8 + 180))
    $timedOut = -not $process.WaitForExit($budgetSec * 1000)
    if ($timedOut) {
        try { $process.Kill() } catch { if (-not $process.HasExited) { throw } }
    }
    # The timed overload can return before redirected streams close. Bound that drain too.
    $process.WaitForExit()
    $streamTasks = [System.Threading.Tasks.Task[]]@($stdoutTask, $stderrTask)
    if (-not [System.Threading.Tasks.Task]::WaitAll($streamTasks, 30000)) {
        throw "renderer exited but redirected streams did not close within 30 seconds"
    }
    $stdoutText = $stdoutTask.GetAwaiter().GetResult()
    $stderrText = $stderrTask.GetAwaiter().GetResult()
    [System.IO.File]::WriteAllText($stdoutLog, [string]$stdoutText)
    [System.IO.File]::WriteAllText($stderrLog, [string]$stderrText)
    $exitCode = [int]$process.ExitCode
} catch {
    $runError = $_.Exception.Message
    if ($processStarted) {
        try {
            if (-not $process.HasExited) { $process.Kill() }
            $process.WaitForExit()
        } catch {}
    }
} finally {
    $process.Dispose()
}
$elapsed = [int]((Get-Date) - $started).TotalSeconds
Write-Output "run took $elapsed s, exit=$exitCode"
if ($runError) {
    Write-Output "FAILED: renderer launch or evidence collection failed: $runError"
    exit 1
}
if ($timedOut) {
    Write-Output "FAILED: profiling exceeded ${budgetSec}s; partial output retained, never accepted"
    exit 1
}
if ($null -eq $exitCode -or $exitCode -ne 0) {
    Write-Output "FAILED: renderer status was unavailable or nonzero; inspect $stdoutLog and $stderrLog"
    exit 1
}

$nullAck = $null
if ($nullRun) { $nullAck = Complete-SeaplaneNullRun -Run $nullRun -LogPaths @($stdoutLog, $stderrLog) }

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
if ($Mode -ne "static" -and $DiagnosticMode -ne "physics_kinematic") { $summaryArgs += "--require-motion" }
if ($nullRun) { & $config.python @summaryArgs | Out-Null }
else { & $config.python @summaryArgs }
$summaryExit = $LASTEXITCODE
if (-not (Test-Path -LiteralPath $summary)) {
    Write-Output "FAILED: summariser did not produce fresh output"
    exit 1
}
if ($nullRun) {
    $diagnosticSummary = Get-Content -LiteralPath $summary -Raw | ConvertFrom-Json
    $diagnosticSummary | Add-Member -NotePropertyName acceptance_eligible -NotePropertyValue $false
    $diagnosticSummary | Add-Member -NotePropertyName diagnostic -NotePropertyValue @{
        mode = $DiagnosticMode; run_id = $nullRun.run_id; config_sha256 = $nullRun.config_sha256
        acknowledgement = (Join-Path $nullRun.directory "acknowledgement.json"); status = $nullAck.status
    }
    if ($DiagnosticMode -eq "physics_kinematic") {
        try {
            $diagnosticSummary.diagnostic.stationary_camera = Assert-SeaplaneNullStationaryCamera `
                -CameraPath $diagnosticSummary.camera_path -ExpectedSamples ($Frames - 300)
        } catch {
            $summaryExit = 1
            $diagnosticSummary.errors = @($diagnosticSummary.errors) + $_.Exception.Message
        }
    }
    $diagnosticSummary.status = if ($summaryExit -eq 0) { "DIAGNOSTIC_COMPLETE" } else { "DIAGNOSTIC_FAILED" }
    Write-SeaplaneNullJson $diagnosticSummary $summary
} else {
    $legacySummary = Get-Content -LiteralPath $summary -Raw | ConvertFrom-Json
    $legacySummary | Add-Member -NotePropertyName acceptance_eligible -NotePropertyValue $false
    $legacySummary | Add-Member -NotePropertyName runtime_target -NotePropertyValue @{
        requested_url = $target.Url; requested_game_mode = $target.GameMode
        legacy_diagnostic = $true; native_loaded_map_verified = $false
        workload = 'legacy sequence/static/seated-pawn AutoFly; not production independent aircraft'
    }
    $legacySummary | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $summary -Encoding UTF8
    Copy-Item -LiteralPath $summary -Destination $latest
}
if ($summaryExit -ne 0) {
    Write-Output "FAILED: capture summary rejected; evidence retained at $summary"
    exit $summaryExit
}
if ($nullRun) { Write-Output "NULL_DIAGNOSTIC_PERF_DONE $summary acceptance_eligible=false" }
else { Write-Output "LEGACY_DIAGNOSTIC_PERF_DONE $latest acceptance_eligible=false" }
