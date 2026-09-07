# Interactive PSVR2 profile for a packaged SeaplaneVR build.
# Does not modify packaged content, editor settings, or the player's normal Saved directory.
[CmdletBinding()]
param(
    [string]$PackagedBuild = '',
    [ValidateRange(0.5, 1.0)][double]$PixelDensity = 0.70,
    [ValidateSet(2, 4)][int]$MSAASamples = 4,
    [string]$RunDirectory = '',
    [switch]$AllowBusyGpu,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$repo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
if ([string]::IsNullOrWhiteSpace($PackagedBuild)) {
    $machineConfig = Join-Path $PSScriptRoot '.local/machine.json'
    if (-not (Test-Path -LiteralPath $machineConfig -PathType Leaf)) {
        throw 'Supply -PackagedBuild with the Windows archive directory.'
    }
    $PackagedBuild = (Get-Content -LiteralPath $machineConfig -Raw | ConvertFrom-Json).packaged_build
}
$build = [IO.Path]::GetFullPath($PackagedBuild)
$renderer = Join-Path $build 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
if (-not (Test-Path -LiteralPath $renderer -PathType Leaf)) { throw "Packaged renderer missing: $renderer" }
if (-not $DryRun -and @(Get-Process -Name SeaplaneVR -ErrorAction SilentlyContinue).Count) {
    throw 'SeaplaneVR is already running. Close that game before starting another VR session.'
}
$busy = @(Get-Process -Name 'UnrealEditor*','ShaderCompileWorker','blender' -ErrorAction SilentlyContinue)
if ($busy.Count -and -not $AllowBusyGpu -and -not $DryRun) {
    throw 'Editor/asset processes are running. Wait for their saved checkpoint, or use -AllowBusyGpu for an explicitly unclean functional test.'
}
if ([string]::IsNullOrWhiteSpace($RunDirectory)) {
    $RunDirectory = Join-Path $PSScriptRoot ('.local/' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
}
$run = [IO.Path]::GetFullPath($RunDirectory)
if (Test-Path -LiteralPath $run) { throw "Run directory already exists; preserving evidence: $run" }
$renderPercent = ($PixelDensity * 100).ToString('0.0', [Globalization.CultureInfo]::InvariantCulture)
$userDir = Join-Path $run 'User'
$configDir = Join-Path $userDir 'Saved/Config/Windows'
$log = Join-Path $run 'game.log'
$input = @'
[/Script/EnhancedInput.EnhancedInputDeveloperSettings]
; This packaged player checks raw XR key release. Keep the engine raw-key path.
bEnableDefaultMappingContexts=False
'@
$engine = @"
[SystemSettings]
; UE 5.8 uses this setting; the removed vr.PixelDensity cvar silently does nothing.
; Scale both eye dimensions; 70 renders about 49% of the original pixels.
xr.SecondaryScreenPercentage.HMDRenderTarget=$renderPercent
; Preserve geometry, lighting, materials and MSAA unless explicitly changed.
r.MSAACount=$MSAASamples
"@
$extra = @("-userdir=`"$userDir`"", '-windowed', '-ResX=1280', '-ResY=720')
$manifest = [ordered]@{
    schema_version = 1; packaged_build = $build; renderer = $renderer
    pixel_density = $PixelDensity; stereo_pixel_fraction = $PixelDensity * $PixelDensity
    msaa_samples = $MSAASamples; log = $log; user_directory = $userDir
    busy_processes = @($busy | Select-Object ProcessName, Id)
    performance_acceptance_eligible = $false
    note = 'A launch profile is not a measured performance pass. Verify active headset and full route separately.'
}
if ($DryRun) {
    $manifest['engine_ini'] = $engine; $manifest['input_ini'] = $input
    $manifest | ConvertTo-Json -Depth 5
    return
}
New-Item -ItemType Directory -Path $configDir -Force | Out-Null
Set-Content -LiteralPath (Join-Path $configDir 'Engine.ini') -Value $engine -Encoding utf8
Set-Content -LiteralPath (Join-Path $configDir 'Input.ini') -Value $input -Encoding utf8
$manifest['renderer_sha256'] = (Get-FileHash -LiteralPath $renderer -Algorithm SHA256).Hash.ToLowerInvariant()
$manifest | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $run 'launch.json') -Encoding utf8
# The canonical launcher opens the visible interactive game requested by the player.
& (Join-Path $repo 'scripts/game/launch.ps1') -PackagedBuild $build -LogFile $log -ExtraArgs $extra
if (-not $?) { throw 'Canonical game launcher failed' }
Write-Output "PSVR2_PLAYTEST_LOG=$log"
