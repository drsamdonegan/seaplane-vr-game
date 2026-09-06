param(
    [string]$EngineRoot = "",
    [ValidateSet("Development", "DebugGame")][string]$Configuration = "Development",
    [switch]$Clean,
    [switch]$NoUba
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
$BuildBat = Join-Path $ResolvedEngine "Engine\Build\BatchFiles\Build.bat"

& (Join-Path $PSScriptRoot "AuditEngineAPI.ps1") -EngineRoot $ResolvedEngine

$BuildArguments = @(
    "SeaplaneVREditor",
    "Win64",
    $Configuration,
    $Project,
    "-WaitMutex",
    "-NoHotReloadFromIDE"
)
if ($NoUba) { $BuildArguments += "-NoUBA" }
if ($Clean) {
    Invoke-SeaplaneNative -Executable $BuildBat -Arguments ($BuildArguments + @("-clean"))
    Write-Host "EDITOR_CLEAN_DONE $Project"
}

Invoke-SeaplaneNative -Executable $BuildBat -Arguments $BuildArguments
Write-Host "EDITOR_BUILD_DONE $Project"
