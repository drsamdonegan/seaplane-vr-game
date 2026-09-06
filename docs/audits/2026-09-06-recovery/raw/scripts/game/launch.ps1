# Public Journey launcher. Normal mode lets bStartInVR select OpenXR; -Flat selects the
# actual desktop Explorer path. The old seated-pawn world requires explicit -Map L_Island.
param(
    [string]$PackagedBuild = "",
    [ValidateSet('/Game/SeaplaneVR/Maps/L_IslandJourney_V1', '/Game/SeaplaneVR/Maps/L_Island')]
    [string]$Map = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1',
    [switch]$Flat,
    [switch]$Wait,
    [ValidateRange(1, 3600)][int]$TimeoutSeconds = 120,
    [string]$LogFile = "",
    [string[]]$ExtraArgs = @(),
    [ValidateSet("disabled", "water_hidden", "vegetation_hidden", "rock_unlit", "flat_water", "physics_kinematic")]
    [string]$DiagnosticMode = "",
    [ValidateRange(1, 120)][int]$DiagnosticAckTimeoutSeconds = 60,
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = [System.IO.Path]::GetFullPath((Join-Path $here "..\.."))
. (Join-Path $here 'runtime_target.ps1')
$target = Get-SeaplaneRuntimeTarget -Map $Map -DiagnosticMode $DiagnosticMode
if ([string]::IsNullOrWhiteSpace($PackagedBuild)) {
    $PackagedBuild = Join-Path $gameRoot "unreal\SeaplaneVR\LocalBuilds\Win64-Development"
}
$build = [System.IO.Path]::GetFullPath($PackagedBuild)
if (-not (Test-Path -LiteralPath $build -PathType Container)) {
    throw "Packaged build directory does not exist: $build"
}

$rootExecutable = Join-Path $build "SeaplaneVR.exe"
if (Test-Path -LiteralPath $rootExecutable -PathType Leaf) {
    $executable = Get-Item -LiteralPath $rootExecutable
} else {
    $executable = Get-ChildItem -LiteralPath $build -Filter "SeaplaneVR.exe" -Recurse -File |
        Sort-Object { $_.FullName.Length }, FullName |
        Select-Object -First 1
}
if ($null -eq $executable) {
    throw "SeaplaneVR.exe was not found under: $build"
}

$nullRun = $null
if ($ExtraArgs -match '(?i)SeaplaneNull') {
    throw "Use -DiagnosticMode for null diagnostics; raw null-mode arguments cannot bypass evidence isolation."
}
if ($DiagnosticMode) {
    if ($LogFile -or @($ExtraArgs).Count -gt 0) {
        throw "Diagnostic launch owns its unique log and runtime arguments; omit -LogFile/-ExtraArgs."
    }
    $rendererPath = Join-Path $build "SeaplaneVR/Binaries/Win64/SeaplaneVR.exe"
    if (-not (Test-Path -LiteralPath $rendererPath -PathType Leaf)) {
        throw "Diagnostic launch requires the packaged renderer at $rendererPath so ACK/timeout ownership cannot attach to a bootstrap process."
    }
    $executable = Get-Item -LiteralPath $rendererPath
    . (Join-Path $here "null_modes.ps1")
    $packageInputs = @(Get-ChildItem -LiteralPath $build -Recurse -File |
        Where-Object Extension -In @('.exe', '.pak', '.utoc', '.ucas') | ForEach-Object FullName)
    $nullRun = New-SeaplaneNullRun -GameRoot $gameRoot -Mode $DiagnosticMode -Purpose "launch" `
        -Sources (@($MyInvocation.MyCommand.Path, (Join-Path $here 'runtime_target.ps1')) + $packageInputs)
    $LogFile = Join-Path $nullRun.directory "runtime.log"
}
$arguments = @($target.Url, "-log")
if ($Flat) {
    $arguments += @('-flat', '-NoHMD')
}
if (-not [string]::IsNullOrWhiteSpace($LogFile)) {
    $resolvedLog = [System.IO.Path]::GetFullPath($LogFile)
    $logParent = Split-Path -Parent $resolvedLog
    New-Item -ItemType Directory -Force -Path $logParent | Out-Null
    $arguments += "-abslog=`"$resolvedLog`""
}
$arguments += @($ExtraArgs)
if ($nullRun) {
    $arguments += @(Get-SeaplaneNullArguments $nullRun)
    $arguments += "-FORCELOGFLUSH"
}

$mode = if ($Flat) { "flat" } else { "vr" }
$displayArguments = $arguments -join " "
if ($DryRun) {
    Write-Output "SEAPLANE_LAUNCH_DRY_RUN mode=$mode exe=$($executable.FullName) args=$displayArguments"
    return
}

# This is intentionally a visible, interactive process: it is the player's game launcher.
$process = Start-Process -FilePath $executable.FullName -ArgumentList $arguments -PassThru
Write-Output "SEAPLANE_LAUNCHED mode=$mode pid=$($process.Id) exe=$($executable.FullName) args=$displayArguments"
if ($nullRun) {
    try {
        $deadline = [DateTime]::UtcNow.AddSeconds($DiagnosticAckTimeoutSeconds)
        $ack = $null
        do {
            $ack = Complete-SeaplaneNullRun -Run $nullRun -LogPaths @($resolvedLog) -AllowMissing
            if ($ack) { break }
            $process.Refresh()
            if ($process.HasExited) { break }
            Start-Sleep -Milliseconds 250
        } while ([DateTime]::UtcNow -lt $deadline)
        if (-not $ack) { $ack = Complete-SeaplaneNullRun -Run $nullRun -LogPaths @($resolvedLog) }
        Write-Output "NULL_DIAGNOSTIC_ACKNOWLEDGED mode=$DiagnosticMode evidence=$($nullRun.directory) acceptance_eligible=false"
    } catch {
        if (-not $process.HasExited) { Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue }
        throw
    }
}
if (-not $Wait) {
    return
}

if (-not $process.WaitForExit($TimeoutSeconds * 1000)) {
    Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    throw "SeaplaneVR timed out after $TimeoutSeconds seconds."
}
$process.Refresh()
if ($process.ExitCode -ne 0) {
    throw "SeaplaneVR exited with code $($process.ExitCode)."
}
if ($nullRun) { Complete-SeaplaneNullRun -Run $nullRun -LogPaths @($resolvedLog) | Out-Null }
Write-Output "SEAPLANE_EXITED_CLEANLY mode=$mode pid=$($process.Id)"
