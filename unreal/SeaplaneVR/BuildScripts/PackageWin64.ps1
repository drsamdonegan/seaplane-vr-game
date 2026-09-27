param(
    [string]$EngineRoot = "",
    [ValidateSet("Development", "Test", "Shipping")][string]$Configuration = "Development",
    [string]$ArchiveDirectory = "",
    [switch]$SkipTests,
    [switch]$LooseCookEvidence,
    [switch]$NoUba,
    [switch]$IncludeRepairPrototype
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

$CookArguments = @(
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
if ($IncludeRepairPrototype) {
    # Opt-in prototype delivery; the normal island package catalogue stays intact.
    $CookArguments = @($CookArguments | ForEach-Object {
        if ($_ -like '-map=*') { $_ + '+/Game/SeaplaneVR/Maps/L_EngineWorkshop_Prototype' } else { $_ }
    })
}
if ($LooseCookEvidence) {
    # UE5.8 CookCommandlet explicitly supports SkipZenStore. Keep loose cooked
    # package bytes available for the current archive provenance checker; this
    # changes cook storage only, not runtime rendering or project defaults.
    $CookArguments += "-AdditionalCookerOptions=-SkipZenStore"
}
if ($NoUba) {
    # UE 5.8 BuildCookRun places UbtArgs inside the game target string. NoUBA is
    # a global BuildConfiguration switch, so that does not disable detouring
    # for the combined editor/game build. Build both targets explicitly first.
    $BuildBat = Join-Path $ResolvedEngine "Engine\Build\BatchFiles\Build.bat"
    Invoke-SeaplaneNative -Executable $BuildBat -Arguments @(
        "SeaplaneVREditor", "Win64", "Development", $Project,
        "-WaitMutex", "-NoHotReloadFromIDE", "-NoUBA"
    )
    Invoke-SeaplaneNative -Executable $BuildBat -Arguments @(
        "SeaplaneVR", "Win64", $Configuration, $Project,
        "-WaitMutex", "-NoHotReloadFromIDE", "-NoUBA"
    )
    $CookArguments = @($CookArguments | ForEach-Object {
        if ($_ -eq '-build') { '-skipbuild' } else { $_ }
    })
}
Invoke-SeaplaneNative -Executable $RunUat -Arguments $CookArguments
Write-Host "PACKAGE_WIN64_DONE $Configuration $ArchiveDirectory"
