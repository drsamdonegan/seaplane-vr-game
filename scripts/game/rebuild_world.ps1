<#
GAME-RUNBOOK P0.B2: rebuild L_Island twice from the pinned Blender bundle and prove that the
normalized actor graph is identical.  Cleanup and construction run in separate editor processes
because deleting and respawning HISM actors in one UE 5.8 session has previously dropped batches.
#>
param(
    [switch]$PreflightOnly,
    [switch]$SkipPreflight,
    [int]$TimeoutSec = 3600,
    [string]$Bundle = ""
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$cmd = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$script = (Resolve-Path -LiteralPath (Join-Path $here "build_island_level.py")).Path
$diffScript = (Resolve-Path -LiteralPath (Join-Path $here "level_diff.py")).Path
$mapFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$gates = Join-Path $gameRoot "gates"
$logs = Join-Path $here "logs"
$bundlePath = if ($Bundle) { (Resolve-Path -LiteralPath $Bundle).Path } else {
    Join-Path $gameRoot "artifacts\island\island-6a94452fb58f8072"
}

New-Item -ItemType Directory -Force -Path $gates, $logs | Out-Null
if (-not (Test-Path -LiteralPath $cmd)) { throw "UnrealEditor-Cmd missing: $cmd" }
if (-not (Test-Path -LiteralPath $mapFile)) { throw "L_Island map missing: $mapFile" }
if (@(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
    Write-Output "REFUSED: UnrealEditor already running; one process may own this project at a time."
    exit 3
}

$manifestPath = Join-Path $bundlePath "manifest.json"
$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
if ($manifest.build_id -ne "island-6a94452fb58f8072") {
    throw "P0.B2 is pinned to island-6a94452fb58f8072; got $($manifest.build_id)"
}
& $config.python (Join-Path $gameRoot "scripts\validate_runtime_bundle.py") $bundlePath
if ($LASTEXITCODE -ne 0) { throw "runtime bundle validator rejected $bundlePath" }

# Never overwrite a different backup.  The saved baseline is dirty user/agent work, so git is
# not a safe rollback mechanism here.
$backupDir = Join-Path $gameRoot (("backups\{0}-b2-prebuild" -f (Get-Date -Format "yyyy-MM-dd")))
$backupMap = Join-Path $backupDir "L_Island.umap"
$workspace = (Resolve-Path -LiteralPath $gameRoot).Path
$resolvedBackupDir = [System.IO.Path]::GetFullPath($backupDir)
if (-not $resolvedBackupDir.StartsWith($workspace, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "backup target escaped workspace: $resolvedBackupDir"
}
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
if (Test-Path -LiteralPath $backupMap) {
    $sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash
    $backupHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $backupMap).Hash
    if ($sourceHash -ne $backupHash -and -not (Test-Path -LiteralPath (Join-Path $gates "world_build.json"))) {
        # A failed cleanup can still have saved its deliberately non-rendering legacy flags.
        # Resume only when its fresh phase report identifies this exact pinned bundle; otherwise
        # a differing map may be unrelated user work and must stop the transaction.
        $cleanupEvidence = Join-Path $gates "world_build_cleanup.json"
        $resumeCleanup = $false
        if (Test-Path -LiteralPath $cleanupEvidence) {
            $previousCleanup = Get-Content -LiteralPath $cleanupEvidence -Raw | ConvertFrom-Json
            $resumeCleanup = ($previousCleanup.phase -eq "cleanup" -and
                [System.IO.Path]::GetFullPath("$($previousCleanup.bundle_path)") -eq
                [System.IO.Path]::GetFullPath($bundlePath))
        }
        if (-not $resumeCleanup) {
            throw "existing prebuild backup differs before any accepted/resumable B2 build: $backupMap"
        }
        Write-Output "B2_RESUME previous cleanup changed the map; preserving the verified prebuild backup"
    }
} else {
    Copy-Item -LiteralPath $mapFile -Destination $backupMap
}
Write-Output ("B2_BACKUP {0} sha256={1}" -f $backupMap,
    (Get-FileHash -Algorithm SHA256 -LiteralPath $backupMap).Hash)

function Invoke-WorldPhase([string]$Phase, [string]$Evidence, [string]$Label) {
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdout = Join-Path $logs ("world-{0}-{1}.stdout.log" -f $Label, $stamp)
    $stderr = Join-Path $logs ("world-{0}-{1}.stderr.log" -f $Label, $stamp)
    $started = (Get-Date).ToUniversalTime()
    $oldPhase = $env:SEAPLANE_WORLD_PHASE
    $oldBundle = $env:SEAPLANE_ISLAND_BUNDLE
    $oldEvidence = $env:SEAPLANE_WORLD_EVIDENCE
    try {
        $env:SEAPLANE_WORLD_PHASE = $Phase
        $env:SEAPLANE_ISLAND_BUNDLE = $bundlePath
        $env:SEAPLANE_WORLD_EVIDENCE = $Evidence
        $args = @(
            "`"$($config.proj)`"", "-run=pythonscript", "-script=`"$script`"",
            "-unattended", "-nosplash", "-nop4", "-nosound", "-NullRHI",
            "-Interchange.FeatureFlags.Import.FBX=1", "-stdout", "-FullStdOutLogOutput", "-log"
        )
        Write-Output ("> {0} {1}" -f $cmd, ($args -join " "))
        $process = Start-Process -FilePath $cmd -ArgumentList $args -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput $stdout -RedirectStandardError $stderr
        if (-not $process.WaitForExit($TimeoutSec * 1000)) {
            try { $process.Kill() } catch {}
            throw "$Label timed out after $TimeoutSec seconds; inspect $stdout"
        }
        $process.Refresh()
        Write-Output ("WORLD_PHASE {0} exit={1} stdout={2}" -f $Label, $process.ExitCode, $stdout)
    } finally {
        $env:SEAPLANE_WORLD_PHASE = $oldPhase
        $env:SEAPLANE_ISLAND_BUNDLE = $oldBundle
        $env:SEAPLANE_WORLD_EVIDENCE = $oldEvidence
    }
    if (-not (Test-Path -LiteralPath $Evidence)) { throw "$Label produced no evidence: $Evidence" }
    $item = Get-Item -LiteralPath $Evidence
    if ($item.LastWriteTimeUtc -lt $started.AddSeconds(-2)) {
        throw "$Label evidence is stale: $Evidence"
    }
    $report = Get-Content -LiteralPath $Evidence -Raw | ConvertFrom-Json
    if (-not $report.ok -or $report.result -ne "PASS" -or $report.phase -ne $Phase -or
        $report.bundle.build_id -ne "island-6a94452fb58f8072") {
        throw "$Label evidence rejected: result=$($report.result) phase=$($report.phase) error=$($report.error)"
    }
    $fatal = @(Select-String -LiteralPath $stdout, $stderr -Pattern @(
        "WORLD_BUILD_FAILED", "Fatal error", "Assertion failed", "LogPython: Error", "Traceback \(most recent call last\)"
    ) -ErrorAction SilentlyContinue)
    if ($fatal.Count -gt 0) {
        $fatal | Select-Object -Last 12 | ForEach-Object { Write-Output $_.Line }
        throw "$Label log contains a fatal/Python marker"
    }
    return $report
}

$preflight = Join-Path $gates "world_build_preflight.json"
if (-not $SkipPreflight -or $PreflightOnly) {
    $report = Invoke-WorldPhase "preflight" $preflight "preflight"
    Write-Output ("WORLD_PREFLIGHT PASS actors={0} legacy_candidates={1}" -f
        $report.inventory.actor_count, @($report.inventory.legacy_candidates).Count)
}
if ($PreflightOnly) { exit 0 }

$cleanup = Join-Path $gates "world_build_cleanup.json"
$latest = Join-Path $gates "world_build.json"
$run1 = Join-Path $gates "world_build_run1.json"
$run2 = Join-Path $gates "world_build_run2.json"
$diff = Join-Path $gates "world_diff.json"

$null = Invoke-WorldPhase "cleanup" $cleanup "run1-cleanup"
$first = Invoke-WorldPhase "build" $latest "run1-build"
Copy-Item -LiteralPath $latest -Destination $run1 -Force
Write-Output ("WORLD_RUN1 PASS actors={0} foliage={1}" -f
    $first.verification.observed.generated_actor_count,
    $first.verification.observed.foliage_instance_count)

$null = Invoke-WorldPhase "cleanup" $cleanup "run2-cleanup"
$second = Invoke-WorldPhase "build" $latest "run2-build"
Copy-Item -LiteralPath $latest -Destination $run2 -Force
Write-Output ("WORLD_RUN2 PASS actors={0} foliage={1}" -f
    $second.verification.observed.generated_actor_count,
    $second.verification.observed.foliage_instance_count)

& $config.python $diffScript $run1 $run2 --output $diff
if ($LASTEXITCODE -ne 0) { throw "world rebuilds differ; inspect $diff" }
$engineConfig = Join-Path $gameRoot "unreal\SeaplaneVR\Config\DefaultEngine.ini"
$bootsIsland = Select-String -LiteralPath $engineConfig -SimpleMatch `
    "GameDefaultMap=/Game/SeaplaneVR/Maps/L_Island" -Quiet
if (-not $bootsIsland) {
    throw "DefaultEngine.ini does not boot L_Island"
}
Write-Output ("WORLD_REBUILD PASS build={0} map_sha256={1} diff={2}" -f
    $second.bundle.build_id, $second.map.sha256, $diff)
