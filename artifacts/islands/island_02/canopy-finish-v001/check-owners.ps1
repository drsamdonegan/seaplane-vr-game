$ErrorActionPreference='Stop'
$owners=@(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^(UnrealEditor(?:-Cmd)?|Blender|SeaplaneVR|UnrealBuildTool|UnrealPak|ShaderCompileWorker)\.exe$'} | Select-Object ProcessId,Name,ExecutablePath)
$listeners=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in @(8000,9876)} | Select-Object LocalPort,OwningProcess)
if($owners.Count -or $listeners.Count){throw 'GPU/editor owner or MCP listener remains; preserve evidence and inspect'}
@{result='ALL_ART_OWNERS_RELEASED';owners=$owners;listeners=$listeners;checked_utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'ownership-released.json') -Encoding utf8
Write-Output 'All art owners and MCP listeners released.'
