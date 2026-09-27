$ErrorActionPreference='Stop'
$root='C:/Users/User/Desktop/seaplane-vr-game'
$run=Join-Path $root 'gates/journey-package/runtime-aaa186-home-approach-1'
$plan=Get-Content -LiteralPath (Join-Path $run 'review-plan.json') -Raw | ConvertFrom-Json
$package=Get-Content -LiteralPath $plan.package_path -Raw | ConvertFrom-Json
if($package.result -ne 'PASS' -or (Get-FileHash -LiteralPath $plan.package_path).Hash.ToLower() -ne $plan.package_sha256){throw 'Current package mismatch'}
if(@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}).Count){throw 'GPU owner must be free'}
if(Test-Path -LiteralPath (Join-Path $run 'launch.json')){throw 'Preserve existing launch'}
$exe=Join-Path $package.archive 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
$arguments=@($plan.map,'-flat','-NoHMD','-RenderOffscreen','-nosound','-unattended','-nosplash','-d3d11','-sm5','-windowed','-ResX=1600','-ResY=900','-ForceRes','-FORCELOGFLUSH','-csvNoProcessingThread','-UseFixedTimeStep','-FPS=30',"-abslog=$run/game.log","-userdir=$run/User",('-ExecCmds="EXEC '+$run+'/Binaries/commands.txt"'))
$process=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path $exe) -WindowStyle Hidden -PassThru
@{executable=$exe;arguments=$arguments;pid=$process.Id;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'launch.json')
Write-Output "Owned packaged approach PID $($process.Id)"
$deadline=[DateTime]::UtcNow.AddMinutes(15)
$nextReport=[DateTime]::UtcNow.AddSeconds(30)
while(-not $process.WaitForExit(1000)){
 if([DateTime]::UtcNow -gt $nextReport){Write-Output "Packaged approach PID $($process.Id) is live";$nextReport=[DateTime]::UtcNow.AddSeconds(30)}
 if([DateTime]::UtcNow -gt $deadline){
  $live=Get-CimInstance Win32_Process -Filter "ProcessId=$($process.Id)"
  if([IO.Path]::GetFullPath($live.ExecutablePath) -ne [IO.Path]::GetFullPath($exe)){throw 'Unexpected process owner'}
  throw 'Observation deadline; native owner remains live. Poll the same PID before any restart.'
 }
}
$process.Refresh()
$log=Get-Content -LiteralPath (Join-Path $run 'game.log') -Raw
$calls=[regex]::Matches($log,"Called 'SetInitialLocationAndRotation [^\r\n]*on 1 instance\(s\) of class '/Script/Engine.DebugCameraController' \(1 succeeded\)").Count
$shots=@(Get-ChildItem -LiteralPath (Join-Path $run 'Frames') -File -Filter '*.png')
$pass=$process.ExitCode -eq 0 -and $calls -eq $plan.expected_camera_calls -and $shots.Count -eq $plan.expected_shots
@{result=$(if($pass){'PACKAGED_APPROACH_CAPTURE_PASS'}else{'FAIL'});pid=$process.Id;exit_code=$process.ExitCode;camera_calls=$calls;shots=$shots.Count;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -Encoding utf8 (Join-Path $run 'result.json')
if(-not $pass){throw 'Approach capture incomplete; inspect retained evidence'}
Write-Output "Packaged approach complete: $calls camera calls; $($shots.Count) images"
