$ErrorActionPreference='Stop'
$gate='C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/runtime-aaa189-foliage-profile-1'
$owner=Get-Content -LiteralPath (Join-Path $gate 'launch.json') -Raw | ConvertFrom-Json
$process=Get-Process -Id $owner.pid -ErrorAction SilentlyContinue
if (-not $process) {
    $log=Get-Content -LiteralPath (Join-Path $gate 'game.log') -Raw
    if ($log -notmatch 'RequestExitWithStatus\(0, 0, UGameEngine::HandleExitCommand\)' -or $log -notmatch 'LogExit: Game engine shut down' -or $log -notmatch 'Log file closed') { throw 'Process absent without complete graceful shutdown evidence' }
    @{pid=$owner.pid;exit_code=$null;logged_requested_exit_status=0;result='PACKAGED_DIAGNOSTIC_LOGGED_SHUTDOWN_PROCESS_ABSENT';initial_watchdog_expired=$true;recovery='Runtime was still logging after launcher180second watchdog, then completed before a replacement process handle could be acquired. Normal engine shutdown and requested status0 are recorded, but native OS exit code is unavailable. No restart.';scope=$owner.scope} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $gate 'result.json') -Encoding utf8
    Write-Output 'Runtime absent; complete graceful shutdown log verified; OS exit code unavailable'
    exit 0
}
if ($process.StartTime.ToUniversalTime() -ne ([datetime]$owner.started).ToUniversalTime()) { throw 'PID identity changed' }
if ($process.Path -ne $owner.executable) { throw 'Runtime executable mismatch' }
$before=(Get-Item -LiteralPath (Join-Path $gate 'game.log')).Length
if (-not $process.WaitForExit(60000)) {
    $after=(Get-Item -LiteralPath (Join-Path $gate 'game.log')).Length
    @{result='VERIFIED_RUNTIME_STILL_LIVE';pid=$process.Id;log_bytes_before=$before;log_bytes_after=$after} | ConvertTo-Json
    exit 2
}
$process.Refresh()
@{pid=$process.Id;exit_code=$process.ExitCode;result='PACKAGED_DIAGNOSTIC_EXITED';initial_watchdog_expired=$true;recovery='Original runtime identity verified alive and still writing profile logs after the launcher 180second watchdog; waited on the same process, no restart.';scope=$owner.scope} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $gate 'result.json') -Encoding utf8
if ($process.ExitCode -ne 0) { throw 'Runtime exited with error' }
Write-Output 'Same owned packaged runtime completed, exit0'
