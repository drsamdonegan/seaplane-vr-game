param(
    [string]$EngineRoot = "",
    [Parameter(Mandatory = $true)][string]$PackagedBuild,
    [string]$TestFilter = "SeaplaneVR.Smoke"
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
$ProjectRoot = Split-Path -Parent $Project
$Build = [System.IO.Path]::GetFullPath($PackagedBuild)
if (-not (Test-Path -LiteralPath $Build -PathType Container)) {
    throw "Packaged Development build directory does not exist: $Build"
}
$RunUat = Join-Path $ResolvedEngine "Engine\Build\BatchFiles\RunUAT.bat"

# Epic's Win64 staged-build discovery only examines directories whose names
# contain "Windows".  BuildCookRun archives are intentionally named
# Win64-Development in this project, so expose the same files through a local
# junction with the convention Gauntlet expects.  This avoids an expensive copy
# and lets the normal Game executable be classified as a Client role.
$GauntletBuildRoot = Join-Path $ProjectRoot "Saved\GauntletBuilds"
New-Item -ItemType Directory -Force -Path $GauntletBuildRoot | Out-Null
$GauntletBuild = Join-Path $GauntletBuildRoot `
    ("Windows-Development-{0}" -f ([Guid]::NewGuid().ToString("N")))
New-Item -ItemType Junction -Path $GauntletBuild -Target $Build | Out-Null
Write-Output "GAUNTLET_BUILD_ALIAS $GauntletBuild -> $Build"

try {
    Invoke-SeaplaneNative -Executable $RunUat -Arguments @(
        "RunUnreal",
        "-project=$Project",
        "-platform=Win64",
        "-configuration=Development",
        "-build=$GauntletBuild",
        "-test=UE.TargetAutomation",
        # The old smoke tests spawn their own aircraft. Never start them through the
        # public Journey default or a FlightGameMode that creates a second aircraft.
        "-map=/Game/SeaplaneVR/Maps/L_FlightTest?game=/Script/SeaplaneVR.SeaplaneVRGameModeBase",
        "-runtest=$TestFilter",
        "-unattended",
        "-utf8output"
    )
    Write-Output "PACKAGED_TESTS_DONE $TestFilter $Build"
} finally {
    if (Test-Path -LiteralPath $GauntletBuild) {
        $alias = Get-Item -LiteralPath $GauntletBuild -Force
        $expectedParent = [System.IO.Path]::GetFullPath($GauntletBuildRoot).TrimEnd('\') + '\'
        $actualAlias = [System.IO.Path]::GetFullPath($alias.FullName)
        $targets = @($alias.Target | ForEach-Object { [System.IO.Path]::GetFullPath($_) })
        if (-not $actualAlias.StartsWith($expectedParent, [System.StringComparison]::OrdinalIgnoreCase) -or
            $alias.LinkType -ne "Junction" -or
            -not ($targets -contains $Build)) {
            throw "Refusing to remove unexpected Gauntlet alias: $actualAlias"
        }
        Remove-Item -LiteralPath $actualAlias -Force
        Write-Output "GAUNTLET_BUILD_ALIAS_REMOVED $actualAlias"
    }
}
