$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$gate=Join-Path $taskRoot 'gates/journey-package/runtime-aaa219-scenery-1'
if(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue){throw 'Native owner still active'}
if(Test-Path -LiteralPath (Join-Path $gate 'launch.json')){throw 'Preserve existing run'}
$plan=Get-Content -LiteralPath (Join-Path $gate 'review-plan.json') -Raw | ConvertFrom-Json
$exe=Join-Path $plan.archive 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
$arguments=@('/Game/SeaplaneVR/Maps/L_IslandJourney_V1','-flat','-NoHMD','-RenderOffscreen','-nosound','-unattended','-nosplash','-d3d11','-sm5','-windowed','-ResX=1600','-ResY=900','-ForceRes','-UseFixedTimeStep','-FPS=30',"-abslog=$gate/game.log","-userdir=$gate/User",('-ExecCmds="EXEC '+$gate+'/Binaries/commands.txt"'))
$process=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path -Parent $exe) -WindowStyle Hidden -PassThru
$null=$process.Handle
@{pid=$process.Id;executable=$exe;arguments=$arguments;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $gate 'launch.json') -Encoding utf8
Write-Output "Scenery review PID $($process.Id)"
$deadline=[DateTime]::UtcNow.AddMinutes(6)
while(-not $process.WaitForExit(1000)){if([DateTime]::UtcNow -ge $deadline){throw 'Inspect the retained process; scenery review deadline exceeded'}}
$process.Refresh()
@{pid=$process.Id;exit_code=$process.ExitCode;scope=$plan.scope}|ConvertTo-Json -Depth 4|Set-Content -LiteralPath (Join-Path $gate 'result.json') -Encoding utf8
if($process.ExitCode -ne 0){throw 'Scenery review failed'}
Write-Output 'Scenery review exited 0'
