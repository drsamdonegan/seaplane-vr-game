param(
    [string]$EngineRoot = "",
    [ValidateSet("Development", "Test", "Shipping")][string]$Configuration = "Development",
    [string]$ArchiveDirectory = "",
    [switch]$SkipTests
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
if (-not $SkipTests -and $Configuration -ne "Shipping") {
    & (Join-Path $PSScriptRoot "RunTests.ps1") -EngineRoot $ResolvedEngine
}

if ([string]::IsNullOrWhiteSpace($ArchiveDirectory)) {
    $ArchiveDirectory = Join-Path $PSScriptRoot "..\LocalBuilds\Win64-$Configuration"
}
$ArchiveDirectory = [System.IO.Path]::GetFullPath($ArchiveDirectory)
New-Item -ItemType Directory -Force -Path $ArchiveDirectory | Out-Null
$RunUat = Join-Path $ResolvedEngine "Engine\Build\BatchFiles\RunUAT.bat"
$MapList = if ($Configuration -eq "Shipping") {
    "/Game/SeaplaneVR/Maps/L_Boot+/Game/SeaplaneVR/Maps/L_VRDiagnostics+/Game/SeaplaneVR/Maps/L_Island+/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
} else {
    "/Game/SeaplaneVR/Maps/L_Boot+/Game/SeaplaneVR/Maps/L_VRTemplateBaseline+/Game/SeaplaneVR/Maps/L_VRDiagnostics+/Game/SeaplaneVR/Maps/L_IslandTraversal+/Game/SeaplaneVR/Maps/L_FlightTest+/Game/SeaplaneVR/Maps/L_WaterTest+/Game/SeaplaneVR/Maps/L_IntegratedTest+/Game/SeaplaneVR/Maps/L_Island+/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
}

Invoke-SeaplaneNative -Executable $RunUat -Arguments @(
    "BuildCookRun",
    "-project=$Project",
    "-platform=Win64",
    "-clientarchitecture=x64",
    "-clientconfig=$Configuration",
    "-build",
    "-cook",
    "-stage",
    "-pak",
    "-iostore",
    "-prereqs",
    "-archive",
    "-archivedirectory=$ArchiveDirectory",
    "-map=$MapList",
    "-unattended",
    "-utf8output",
    "-nop4"
)
Write-Host "PACKAGE_WIN64_DONE $Configuration $ArchiveDirectory"
