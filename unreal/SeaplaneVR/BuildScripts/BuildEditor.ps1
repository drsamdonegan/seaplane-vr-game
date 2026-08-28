param(
    [string]$EngineRoot = "",
    [ValidateSet("Development", "DebugGame")][string]$Configuration = "Development"
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
$BuildBat = Join-Path $ResolvedEngine "Engine\Build\BatchFiles\Build.bat"

& (Join-Path $PSScriptRoot "AuditEngineAPI.ps1") -EngineRoot $ResolvedEngine
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Invoke-SeaplaneNative -Executable $BuildBat -Arguments @(
    "SeaplaneVREditor",
    "Win64",
    $Configuration,
    $Project,
    "-WaitMutex",
    "-NoHotReloadFromIDE"
)
Write-Host "EDITOR_BUILD_DONE $Project"
