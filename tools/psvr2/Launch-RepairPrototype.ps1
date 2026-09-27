[CmdletBinding()]
param(
    [string]$PackagedBuild = 'D:\SeaplaneVR-Builds\repair-prototype-2\archive\Windows',
    [switch]$Flat,
    [switch]$DryRun
)
$ErrorActionPreference='Stop'
$repairExe=Join-Path $PackagedBuild 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
if (!(Test-Path -LiteralPath $repairExe -PathType Leaf)) { throw "Repair prototype executable missing: $repairExe" }
if (!$DryRun -and @(Get-Process -Name 'SeaplaneVR','UnrealEditor*','blender' -ErrorAction SilentlyContinue).Count) {
    throw 'Close the running game/editor before starting the repair playtest.'
}
$repairRun=Join-Path $PSScriptRoot ('.local/repair-'+(Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$repairUser=Join-Path $repairRun 'User'
$repairArgs=@('/Game/SeaplaneVR/Maps/L_EngineWorkshop_Prototype?game=/Script/SeaplaneVR.SeaplaneWorkshopGameMode',
    "-userdir=`"$repairUser`"", "-abslog=`"$(Join-Path $repairRun 'game.log')`"", '-windowed','-ResX=1280','-ResY=720')
if ($Flat) { $repairArgs+=@('-flat','-NoHMD') }
if ($DryRun) { [pscustomobject]@{Executable=$repairExe;Arguments=$repairArgs;Flat=[bool]$Flat} | ConvertTo-Json;return }
$repairConfig=Join-Path $repairUser 'Saved/Config/Windows'
New-Item -ItemType Directory -Path $repairConfig -Force | Out-Null
@'
[/Script/EnhancedInput.EnhancedInputDeveloperSettings]
bEnableDefaultMappingContexts=False
'@ | Set-Content -LiteralPath (Join-Path $repairConfig 'Input.ini') -Encoding utf8
@'
[SystemSettings]
xr.SecondaryScreenPercentage.HMDRenderTarget=70
r.MSAACount=4
'@ | Set-Content -LiteralPath (Join-Path $repairConfig 'Engine.ini') -Encoding utf8
# This launcher is explicitly for the user's visible interactive VR/desktop playtest.
$repairProcess=Start-Process -FilePath $repairExe -ArgumentList $repairArgs -PassThru
[pscustomobject]@{pid=$repairProcess.Id;executable=$repairExe;arguments=$repairArgs;flat=[bool]$Flat} |
    ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $repairRun 'launch.json') -Encoding utf8
Write-Output "Repair playtest started. Log: $(Join-Path $repairRun 'game.log')"
