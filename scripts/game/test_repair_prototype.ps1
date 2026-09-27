[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Executable,
    [Parameter(Mandatory=$true)][string]$OutputDirectory,
    [switch]$Editor,
    [int]$TimeoutSeconds=300
)
$ErrorActionPreference='Stop'
$repairOutput=[IO.Path]::GetFullPath($OutputDirectory)
if(Test-Path -LiteralPath $repairOutput){throw 'Use a fresh repair evidence directory.'}
if(!(Test-Path -LiteralPath $Executable -PathType Leaf)){throw 'Executable missing.'}
if(@(Get-Process -Name 'UnrealEditor*','SeaplaneVR','blender' -ErrorAction SilentlyContinue).Count){throw 'Native authoring/game owner is still active.'}
New-Item -ItemType Directory -Path $repairOutput | Out-Null
$repairArgs=@()
if($Editor){$repairProject=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../unreal/SeaplaneVR/SeaplaneVR.uproject'));$repairArgs+=('"'+$repairProject+'"')}
$repairArgs+='/Game/SeaplaneVR/Maps/L_EngineWorkshop_Prototype?game=/Script/SeaplaneVR.SeaplaneWorkshopGameMode'
if($Editor){$repairArgs+='-game'}
$repairArgs+=@('-flat','-NoHMD','-RenderOffscreen','-NoLoadingScreen','-NoSplash','-unattended','-d3d11','-sm5',
    '-windowed','-ResX=1280','-ResY=900','-ForceRes',('-userdir="'+$repairOutput+'/User"'),
    ('-abslog="'+$repairOutput+'/game.log"'),('-ExecCmds="Seaplane.RepairReview '+$repairOutput.Replace('\','/')+'"'))
$repairProcess=Start-Process -FilePath $Executable -ArgumentList $repairArgs -WorkingDirectory (Split-Path $Executable) -WindowStyle Hidden -PassThru
@{pid=$repairProcess.Id;started=$repairProcess.StartTime.ToString('o');executable=$Executable;arguments=$repairArgs} |
    ConvertTo-Json -Depth 4 | Set-Content -LiteralPath ($repairOutput+'/owner.json')
$repairDeadline=[DateTime]::UtcNow.AddSeconds($TimeoutSeconds)
while(!$repairProcess.WaitForExit(1000)){
    if([DateTime]::UtcNow -gt $repairDeadline){throw "Review timed out; owned PID $($repairProcess.Id) remains active for inspection."}
}
$repairProcess.Refresh()
$repairReport=Get-Content -LiteralPath ($repairOutput+'/repair-review.json') -Raw | ConvertFrom-Json
$repairImages=@(Get-ChildItem -LiteralPath $repairOutput -Filter 'view-*.png')
$repairPass=$repairProcess.ExitCode -eq 0 -and $repairReport.result -eq 'PASS' -and $repairImages.Count -eq 8
@{result=$(if($repairPass){'PASS'}else{'FAIL'});exit_code=$repairProcess.ExitCode;images=$repairImages.Name;
    physical_headset_acceptance=$false;review=$repairReport} | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath ($repairOutput+'/host-result.json')
if(!$repairPass){throw 'Repair runtime review failed; inspect retained report and images.'}
Write-Output "REPAIR_RUNTIME_PASS $repairOutput"
