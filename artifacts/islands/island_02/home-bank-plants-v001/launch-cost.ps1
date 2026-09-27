param([ValidateSet("baseline","candidate")][string]$Variant)
$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$taskStage=$PSScriptRoot
$gate=Join-Path $taskStage ('cost-'+$Variant)
$commandFile=(Join-Path $gate 'Binaries/commands.txt').Replace('\','/')
if(-not (Test-Path -LiteralPath $commandFile)){throw 'Command file missing'}
$state=Get-Content -LiteralPath (Join-Path $taskRoot 'docs/goals/GAME-STATE.md') -Raw
if($state.Contains('Audio owns the native build/test/package slot')){throw 'Audio still owns the native slot; inspect its release before launching'}
if(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue){throw 'Native owner active'}
if(Test-Path -LiteralPath (Join-Path $gate 'launch.json')){throw 'Preserve existing run'}
$plan=Get-Content -LiteralPath (Join-Path $gate 'plan.json') -Raw | ConvertFrom-Json
$exe=Join-Path $plan.archive 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
$arguments=@('/Game/SeaplaneVR/Maps/L_IslandJourney_V1','-csvGpuStats','-flat','-NoHMD','-RenderOffscreen','-nosound','-unattended','-nosplash','-d3d11','-sm5','-windowed','-ResX=1600','-ResY=900','-ForceRes','-UseFixedTimeStep','-FPS=30',"-abslog=$gate/game.log","-userdir=$gate/User",('-ExecCmds="EXEC '+$commandFile+'"'))
$process=Start-Process -FilePath $exe -ArgumentList $arguments -WorkingDirectory (Split-Path -Parent $exe) -WindowStyle Hidden -PassThru
$null=$process.Handle
@{pid=$process.Id;executable=$exe;arguments=$arguments;scope=$plan.scope}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $gate 'launch.json') -Encoding utf8
Write-Output "Foliage control owner $($process.Id)"
$deadline=[DateTime]::UtcNow.AddMinutes(6)
while(-not $process.WaitForExit(1000)){if([DateTime]::UtcNow -ge $deadline){throw 'Inspect retained process; do not restart this run'}}
$process.Refresh()
@{pid=$process.Id;exit_code=$process.ExitCode;scope=$plan.scope}|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $gate 'result.json') -Encoding utf8
if($process.ExitCode -ne 0){throw 'Foliage control failed'}
Write-Output 'Foliage controls exited 0'
