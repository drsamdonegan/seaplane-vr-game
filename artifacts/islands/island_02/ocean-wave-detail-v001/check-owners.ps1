$ErrorActionPreference='Stop'
$owners=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|blender|SeaplaneVR|UnrealBuildTool)'} | Select-Object Id,ProcessName)
$listeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,OwningProcess)
if($owners.Count -or $listeners.Count){throw 'Authoring/runtime owner or listener remains active'}
@{result='GPU_OWNERS_AND_AUTHORING_LISTENERS_ABSENT';checked_utc=[DateTime]::UtcNow.ToString('o');closed_editor_pids=@(18048,17288);closed_game_pid=8384;owners=$owners;listeners=$listeners}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'owners-released.json') -Encoding utf8
Write-Output 'All GPU owners and authoring listeners released.'
