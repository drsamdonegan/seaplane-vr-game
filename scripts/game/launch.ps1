# Public Pass-0 launcher. Normal mode lets bStartInVR select OpenXR; -Flat is the explicit
# monitor/no-headset fallback. Neither path supplies a map, so GameDefaultMap plus
# LocalMapOptions owns the deterministic L_Island flight boot.
param(
    [string]$PackagedBuild = "",
    [switch]$Flat,
    [switch]$Wait,
    [ValidateRange(1, 3600)][int]$TimeoutSeconds = 120,
    [string]$LogFile = "",
    [string[]]$ExtraArgs = @(),
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = [System.IO.Path]::GetFullPath((Join-Path $here "..\.."))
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

$arguments = @("-log")
if ($Flat) {
    $arguments += "-nohmd"
}
if (-not [string]::IsNullOrWhiteSpace($LogFile)) {
    $resolvedLog = [System.IO.Path]::GetFullPath($LogFile)
    $logParent = Split-Path -Parent $resolvedLog
    New-Item -ItemType Directory -Force -Path $logParent | Out-Null
    $arguments += "-abslog=`"$resolvedLog`""
}
$arguments += @($ExtraArgs)

$mode = if ($Flat) { "flat" } else { "vr" }
$displayArguments = $arguments -join " "
if ($DryRun) {
    Write-Output "SEAPLANE_LAUNCH_DRY_RUN mode=$mode exe=$($executable.FullName) args=$displayArguments"
    return
}

# This is intentionally a visible, interactive process: it is the player's game launcher.
$process = Start-Process -FilePath $executable.FullName -ArgumentList $arguments -PassThru
Write-Output "SEAPLANE_LAUNCHED mode=$mode pid=$($process.Id) exe=$($executable.FullName) args=$displayArguments"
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
Write-Output "SEAPLANE_EXITED_CLEANLY mode=$mode pid=$($process.Id)"
