param([int]$EditorNumber,[string]$GuardRun)
$ErrorActionPreference='Stop'
$scope='C:/Users/User/Desktop/seaplane-vr-game/gates/p3-current-package'
$receipt=Get-Content -LiteralPath "$scope/editor-$EditorNumber/editor-process.json" -Raw | ConvertFrom-Json
$guard=Get-Content -LiteralPath "C:/Users/User/Desktop/seaplane-vr-game/gates/mcp/$GuardRun/receipt.json" -Raw | ConvertFrom-Json
if($guard.status -ne 'PASS' -or $guard.after.dirty_packages.Count -ne 0 -or $guard.pid -ne $receipt.pid) { throw 'No matching clean editor receipt' }
$owned=Get-Process -Id $receipt.pid -ErrorAction Stop
if($owned.Path -ne $receipt.editor) { throw 'Editor binary mismatch' }
if([Math]::Abs(($owned.StartTime.ToUniversalTime()-$receipt.started.ToUniversalTime()).TotalSeconds) -gt 1) { throw 'Editor owner start mismatch' }
$normal=$owned.CloseMainWindow();$exited=$owned.WaitForExit(10000);$forced=$false
if(-not $exited) { Stop-Process -Id $owned.Id -ErrorAction Stop; $owned.WaitForExit();$forced=$true }
@{pid=$owned.Id;clean=$true;normal_requested=$normal;forced=$forced;exited=$owned.HasExited;guard=$GuardRun} | ConvertTo-Json | Set-Content -LiteralPath "$scope/editor-close-$EditorNumber.json"


