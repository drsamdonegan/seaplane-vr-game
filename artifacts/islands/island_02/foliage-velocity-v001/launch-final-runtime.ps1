$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$gate=Join-Path $taskRoot 'gates/journey-package/runtime-aaa191-velocity-delivery-1'
if (Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue) { throw 'A native owner is still active' }
if (Test-Path -LiteralPath (Join-Path $gate 'launch.json')) { throw 'Preserve existing runtime record' }
$plan=Get-Content -LiteralPath (Join-Path $gate 'review-plan.json') -Raw | ConvertFrom-Json
$old=Get-Content -LiteralPath (Join-Path $taskRoot 'gates/journey-package/runtime-aaa186-home-approach-1/launch.json') -Raw | ConvertFrom-Json
$arguments=@($old.arguments | Where-Object { $_ -ne '-FORCELOGFLUSH' } | ForEach-Object { $_.Replace('runtime-aaa186-home-approach-1','runtime-aaa191-velocity-delivery-1') })
$old.executable='D:/SeaplaneVR-Builds/new-island-velocity-1/archive/Windows/SeaplaneVR/Binaries/Win64/SeaplaneVR.exe'
$process=Start-Process -FilePath $old.executable -ArgumentList $arguments -WorkingDirectory (Split-Path -Parent $old.executable) -WindowStyle Hidden -PassThru
@{pid=$process.Id;started=$process.StartTime.ToString('o');executable=$old.executable;arguments=$arguments;scope=$plan.scope} | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $gate 'launch.json') -Encoding utf8
Write-Output "Owned package PID $($process.Id)"
$deadline=[DateTime]::UtcNow.AddSeconds(420)
while (-not $process.WaitForExit(1000)) { if ([DateTime]::UtcNow -ge $deadline) { throw '420 second runtime watchdog expired; inspect retained PID before further action' } }
$process.Refresh()
@{pid=$process.Id;exit_code=$process.ExitCode;result='PACKAGED_DIAGNOSTIC_EXITED';scope=$plan.scope} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $gate 'result.json') -Encoding utf8
if ($process.ExitCode -ne 0) { throw 'Packaged diagnostic failed' }
Write-Output 'Packaged diagnostic exited 0'
