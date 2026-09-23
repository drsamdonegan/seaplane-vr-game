param([Parameter(Mandatory)][ValidateSet('control','trial')][string]$Kind)
$ErrorActionPreference='Stop'
$root='C:/Users/User/Desktop/seaplane-vr-game'
$run=Join-Path $root ('gates/journey-package/runtime-aaa178-'+$Kind+'-movie-1')
$plan=Get-Content -LiteralPath (Join-Path $run 'review-plan.json') -Raw | ConvertFrom-Json
$package=Get-Content -LiteralPath $plan.package_path -Raw | ConvertFrom-Json
if($package.result -ne 'PASS' -or (Get-FileHash -LiteralPath $plan.package_path).Hash.ToLower() -ne $plan.package_sha256){throw 'Current package mismatch'}
if(@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}).Count){throw 'GPU owner must be free'}
if(Test-Path -LiteralPath (Join-Path $run 'launch.json')){throw 'Preserve existing launch'}
$exe='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$project=Join-Path $root 'unreal/SeaplaneVR/SeaplaneVR.uproject'
$arguments=@(('"'+$project+'"'),$plan.map,'-game','-NoLiveCoding','-flat','-NoHMD','-RenderOffscreen','-nosound','-unattended','-nosplash','-d3d11','-sm5','-windowed','-ResX=1600','-ResY=900','-ForceRes','-FORCELOGFLUSH','-csvNoProcessingThread','-DUMPMOVIE','-UseFixedTimeStep','-FPS=30',"-abslog=$run/game.log","-userdir=$run/User",('-ExecCmds="EXEC '+$run+'/Binaries/commands.txt"'))
$process=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -PassThru
@{executable=$exe;arguments=$arguments;pid=$process.Id;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'launch.json')
$deadline=[DateTime]::UtcNow.AddMinutes(20)
while(-not $process.WaitForExit(1000)){
 if([DateTime]::UtcNow -gt $deadline){
  $live=Get-CimInstance Win32_Process -Filter "ProcessId=$($process.Id)"
  if([IO.Path]::GetFullPath($live.ExecutablePath) -ne [IO.Path]::GetFullPath($exe)){throw 'Unexpected process owner; inspect before any further action'}
  @{result='OBSERVATION_DEADLINE_NATIVE_STILL_LIVE';pid=$process.Id;executable=$exe}|ConvertTo-Json|Set-Content -Encoding utf8 (Join-Path $run 'observation-timeout.json')
  throw 'Observation deadline; native owner remains live. Poll the same PID; do not restart solely because observation expired.'
 }
}
$process.Refresh();$log=Get-Content -LiteralPath (Join-Path $run 'game.log') -Raw
$calls=[regex]::Matches($log,"Called 'SetInitialLocationAndRotation [^\r\n]*on 1 instance\(s\) of class '/Script/Engine.DebugCameraController' \(1 succeeded\)").Count
$frames=@(Get-ChildItem -LiteralPath (Join-Path $run 'User') -Recurse -File -Filter 'MovieFrame*.png')
$pass=$process.ExitCode -eq 0 -and $calls -eq $plan.expected_camera_calls -and $frames.Count -ge $plan.poses.Count
@{result=$(if($pass){'UNCOOKED_MOVIE_CAPTURE_PASS'}else{'FAIL'});pid=$process.Id;exit_code=$process.ExitCode;camera_calls=$calls;expected_camera_calls=$plan.expected_camera_calls;movie_frames=$frames.Count;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'result.json')
if(-not $pass){throw 'Native movie capture incomplete; inspect retained evidence'}
Write-Output "Consecutive native movie frames: $($frames.Count); camera calls: $calls"
