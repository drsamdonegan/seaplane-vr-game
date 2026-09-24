$ErrorActionPreference='Stop'
$taskOwners=@(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^(UnrealEditor|UnrealEditor-Cmd|blender|SeaplaneVR|UnrealBuildTool).*\.exe$'} | Select-Object ProcessId,Name,CommandLine)
$taskListeners=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in @(8000,9876)} | Select-Object LocalAddress,LocalPort,OwningProcess)
if($taskOwners.Count -or $taskListeners.Count){throw 'Art owner or listener remains'}
@{result='ALL_ART_OWNERS_RELEASED';owners=$taskOwners;listeners=$taskListeners;observed_utc=[DateTime]::UtcNow.ToString('o');authoring_pids=@(23504,18968)} | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $PSScriptRoot 'ownership-released.json')
Write-Output 'All art owners and MCP listeners released'
