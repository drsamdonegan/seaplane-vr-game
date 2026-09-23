param([Parameter(Mandatory)][ValidatePattern('^[a-z0-9-]{1,70}$')][string]$RunId,[ValidatePattern('^[a-z0-9-]{1,70}$')][string]$BuildRun='new-island-cliff-coverage-1')
$ErrorActionPreference='Stop'
$root='C:/Users/User/Desktop/seaplane-vr-game'
$run=Join-Path $root ('gates/journey-package/'+$RunId)
$package=Get-Content -LiteralPath (Join-Path $root ('gates/journey-package/build-'+$BuildRun+'/package.json')) -Raw | ConvertFrom-Json
if($package.result -ne 'PASS'){throw 'Verified current package required'}
if(@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}).Count){throw 'GPU owner must be free'}
if(Test-Path -LiteralPath (Join-Path $run 'launch.json')){throw 'Preserve existing launch'}
$plan=Get-Content -LiteralPath (Join-Path $run 'review-plan.json') -Raw | ConvertFrom-Json
$exe=Join-Path $package.archive 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
$arguments=@('-flat','-NoHMD','-RenderOffscreen','-nosound','-unattended','-nosplash','-d3d11','-sm5','-windowed','-ResX=1600','-ResY=900','-ForceRes','-FORCELOGFLUSH','-csvNoProcessingThread',"-abslog=$run/game.log","-userdir=$run/User",('-ExecCmds="EXEC '+$run+'/Binaries/commands.txt"'))
$process=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -PassThru
@{executable=$exe;arguments=$arguments;pid=$process.Id;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'launch.json')
$deadline=[DateTime]::UtcNow.AddMinutes(20)
while(-not $process.WaitForExit(1000)){
 if([DateTime]::UtcNow -gt $deadline){
  $live=Get-CimInstance Win32_Process -Filter "ProcessId=$($process.Id)"
  if([IO.Path]::GetFullPath($live.ExecutablePath) -ne [IO.Path]::GetFullPath($exe)){throw 'Unexpected process owner'}
  throw 'Observation deadline; owned process remains live. Poll same PID before any restart.'
 }
}
$process.Refresh()
$nativeLog=Get-Content -LiteralPath (Join-Path $run 'game.log') -Raw
$successes=[regex]::Matches($nativeLog,"Called 'SetInitialLocationAndRotation [^\r\n]*on 1 instance\(s\) of class '/Script/Engine.DebugCameraController' \(1 succeeded\)").Count
$shots=@($plan.views | ForEach-Object {Join-Path $run ($_.name+'.png')})
$pass=$process.ExitCode -eq 0 -and $successes -eq $plan.views.Count -and @($shots | Where-Object {-not(Test-Path -LiteralPath $_)}).Count -eq 0
@{result=$(if($pass){'PACKAGED_CAMERA_CAPTURE_PASS'}else{'FAIL'});pid=$process.Id;exit_code=$process.ExitCode;camera_calls=$successes;expected_views=$plan.views.Count;shots=$shots;scope=$plan.scope;ended_utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'result.json')
if(-not $pass){throw 'Capture/native camera receipts failed; inspect retained log'}
Write-Output 'Current packaged diagnostic views captured; inspect pixels and profiling evidence.'
