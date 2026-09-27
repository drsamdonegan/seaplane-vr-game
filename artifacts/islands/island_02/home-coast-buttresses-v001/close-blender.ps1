$ErrorActionPreference='Stop'
$taskStage=$PSScriptRoot
$taskOwner=Get-Content "$taskStage/blender-owner.json"|ConvertFrom-Json
$taskReady=Get-Content "$taskStage/blender-ready-to-close.json"|ConvertFrom-Json
$taskProcess=Get-Process -Id $taskOwner.pid
if($taskProcess.StartTime.ToUniversalTime().Ticks -ne ([datetime]$taskOwner.started).ToUniversalTime().Ticks){throw 'Owner identity changed'}
if($taskReady.pid -ne $taskOwner.pid -or $taskReady.dirty -or (Get-FileHash -LiteralPath $taskReady.source -Algorithm SHA256).Hash.ToLower() -ne $taskReady.sha256){throw 'Source proof failed'}
Stop-Process -Id $taskOwner.pid
@{result='CLEAN_SAVED_BLENDER_CLOSED';pid=$taskOwner.pid;source_sha256=$taskReady.sha256}|ConvertTo-Json|Set-Content "$taskStage/blender-closed.json"
