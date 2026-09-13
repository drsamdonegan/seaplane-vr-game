# Actual packaged viewport, including UI, after 300 rendered engine ticks.
# Uses the installed engine's DEFER queue and ordinary SHOT; no forced LOD or scene edits.
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-z0-9-]{1,70}$')][string]$BuildRun,
    [Parameter(Mandatory)][ValidatePattern('^[a-z0-9-]{1,70}$')][string]$RunId,
    [switch]$DiagnosticCamera
)
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$run=Join-Path $root ('gates/journey-package/'+$RunId)
if(Test-Path -LiteralPath $run){throw 'Preserve prior runtime evidence'}
if(@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}).Count){throw 'GPU owner must be free'}
$receipt=Join-Path $root ('gates/journey-package/build-'+$BuildRun+'/package.json')
$package=Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
if($package.result -ne 'PASS' -or [IO.Path]::GetFullPath($package.root) -ne $root){throw 'Successful package receipt for this project required'}
$exe=Join-Path $package.archive 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
if(-not(Test-Path -LiteralPath $exe)){throw 'Current package executable missing'}
$null=New-Item -ItemType Directory -Path $run
$shot=Join-Path $run 'startup.png'
$shotCommand=('DEFER '*300)+'SHOT SHOWUI filename='+$shot.Replace('\','/')+' -nosuffix'
$quitCommand=('DEFER '*360)+'QUIT'
$commands=$shotCommand+','+$quitCommand
if($DiagnosticCamera){$commands=(('DEFER '*60)+'ToggleDebugCamera,')+$commands}
$arguments=@('-flat','-NoHMD','-RenderOffscreen','-nosound','-unattended','-nosplash','-d3d11','-sm5','-windowed','-ResX=1600','-ResY=900','-FORCELOGFLUSH',"-abslog=$run/game.log","-userdir=$run/User",('-ExecCmds="'+$commands+'"'))
$process=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -PassThru
@{executable=$exe;arguments=$arguments;pid=$process.Id;diagnostic_camera=[bool]$DiagnosticCamera;scope='Offscreen desktop packaged viewport, native UI included. Optional debug camera is visual inspection only; no traversal, controls, flight or stereo acceptance.'}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'launch.json')
$deadline=[DateTime]::UtcNow.AddSeconds(120)
while(-not $process.WaitForExit(1000)){
    if([DateTime]::UtcNow -gt $deadline){
        $live=Get-CimInstance Win32_Process -Filter "ProcessId=$($process.Id)"
        if($live.ExecutablePath -ne $exe){throw 'Deadline reached with unexpected process owner'}
        Stop-Process -Id $process.Id
        throw 'Runtime capture deadline; owned process stopped, evidence retained'
    }
}
$process.Refresh()
@{pid=$process.Id;exit_code=$process.ExitCode;screenshot_exists=(Test-Path -LiteralPath $shot);ended_utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content -Encoding utf8 (Join-Path $run 'process.json')
if($process.ExitCode -ne 0 -or -not(Test-Path -LiteralPath $shot)){throw 'Native runtime exit or screenshot failed'}
$nativeLog=Get-Content -LiteralPath (Join-Path $run 'game.log') -Raw
$initialGangway=[regex]::Match($nativeLog,'GANGWAY_STATE state=(\d+) progress_deg=([-\d.]+) reason=([^\r\n]*)')
$contract=[ordered]@{
    result='FAIL'
    one_possessed_explorer_and_aircraft=$nativeLog.Contains('one_possessed_explorer=true one_independent_aircraft=true')
    initial_gangway_board=($initialGangway.Success -and $initialGangway.Groups[1].Value -eq '0')
    stale_berth_binding_fault=$nativeLog.Contains('Pinned hinge and bidirectional aircraft binding required')
    initial_gangway_log=$initialGangway.Value
    scope='Native packaged startup only; no traversal or flight acceptance'
}
if($contract.one_possessed_explorer_and_aircraft -and $contract.initial_gangway_board -and -not $contract.stale_berth_binding_fault){$contract.result='PASS'}
$contract | ConvertTo-Json | Set-Content -Encoding utf8 (Join-Path $run 'startup-contract.json')
if($contract.result -ne 'PASS'){throw 'Packaged startup has no valid initial boarding access; inspect startup-contract.json'}
Get-FileHash -LiteralPath $shot -Algorithm SHA256 | Select-Object Path,Hash
