param(
    [string]$EngineRoot = "",
    [Parameter(Mandatory = $true)][string]$PackagedBuild,
    [string]$TestFilter = "SeaplaneVR.Smoke"
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
$Build = [System.IO.Path]::GetFullPath($PackagedBuild)
if (-not (Test-Path -LiteralPath $Build -PathType Container)) {
    throw "Packaged Development build directory does not exist: $Build"
}
$RunUat = Join-Path $ResolvedEngine "Engine\Build\BatchFiles\RunUAT.bat"

Invoke-SeaplaneNative -Executable $RunUat -Arguments @(
    "RunUnreal",
    "-project=$Project",
    "-platform=Win64",
    "-configuration=Development",
    "-build=$Build",
    "-test=UE.TargetAutomation",
    "-runtest=$TestFilter",
    "-unattended",
    "-utf8output"
)
Write-Host "PACKAGED_TESTS_DONE $TestFilter $Build"
