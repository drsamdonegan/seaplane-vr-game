# Small real-process/redirect controls. Never launches Unreal or changes window focus.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'journey_client_evidence.ps1')
$temporary=Join-Path ([IO.Path]::GetTempPath()) ('journey-io-control-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $temporary | Out-Null
$owned=$null; $locked=$null; $checks=0
try {
    $child=Join-Path $temporary 'child.ps1'
    @'
for ($i=0; $i -lt 300; $i++) { [Console]::Out.WriteLine('out:'+ $i); [Console]::Error.WriteLine('err:'+ $i) }
[Console]::Error.WriteLine('LogControl: Error: deliberate native failure')
exit 255
'@ | Set-Content -LiteralPath $child -Encoding UTF8
    $out=Join-Path $temporary 'stdout.log'; $err=Join-Path $temporary 'stderr.log'
    $exe=(Get-Process -Id $PID).Path
    $owned=Start-JourneyOwnedProcess $exe ('-NoLogo -NoProfile -ExecutionPolicy Bypass -File "'+$child+'"') $temporary $out $err -Hidden
    Assert-JourneyEvidence ($owned.Handle -ne [IntPtr]::Zero -and $owned.Process.WaitForExit(10000)) 'Real hidden control did not exit'; $checks++
    $exitCode=$owned.Process.ExitCode
    Assert-JourneyEvidence ($null -ne $exitCode -and $exitCode -eq 255) 'Native 255 was lost/coerced'; $checks++
    Complete-JourneyRedirects $owned
    Assert-JourneyEvidence ($owned.RedirectsClosed -and @($owned.Copies | Where-Object { -not $_.IsCompleted -or $_.IsFaulted }).Count -eq 0) 'Copies did not complete'; $checks++
    # Ordinary exclusive-compatible reads now work: no shared-reader workaround.
    $stdoutRow=Get-JourneyFileRow $out; $stderrRow=Get-JourneyFileRow $err
    Assert-JourneyEvidence ($stdoutRow.bytes -gt 2000 -and $stderrRow.bytes -gt 2000 -and
        ([IO.File]::ReadAllLines($out)).Length -eq 300 -and ([IO.File]::ReadAllLines($err)).Length -eq 301) 'Redirect tail or bytes missing'; $checks++
    $rejected=$false
    try { Assert-JourneyNativeLogClean ([IO.File]::ReadAllText($err)) } catch { $rejected=$true }
    Assert-JourneyEvidence $rejected 'Native error was suppressed'; $checks++
    Complete-JourneyRedirects $owned # Idempotent only after actual completed EOF.
    $manifest=[ordered]@{result='FAIL';native_exit_code=$exitCode;outputs=@();error='native client failure'}
    $lockedPath=Join-Path $temporary 'locked.log'
    $locked=[IO.File]::Open($lockedPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    Add-JourneyOutputEvidence $manifest @($lockedPath,$out,$err)
    Assert-JourneyEvidence ($manifest.result -ceq 'FAIL' -and $manifest.native_exit_code -eq 255 -and
        $manifest.error -ceq 'native client failure' -and $manifest.finalization_errors.Count -eq 1 -and
        $manifest.outputs.Count -eq 2) 'Locked output escaped finalization or lost native evidence'; $checks++
    $manifestPath=Join-Path $temporary 'manifest.json'
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding UTF8
    $readback=Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    Assert-JourneyEvidence ($readback.native_exit_code -eq 255 -and $readback.result -ceq 'FAIL' -and $readback.outputs.Count -eq 2) 'Failure manifest was not retained'; $checks++
    $tokens=$null; $errors=$null
    $null=[Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'run_journey_client.ps1'),[ref]$tokens,[ref]$errors)
    Assert-JourneyEvidence ($errors.Count -eq 0) 'Launcher syntax is invalid'; $checks++
    Write-Output "PASS: $checks native host I/O controls; no Unreal or client acceptance."
} finally {
    if ($null -ne $locked) { $locked.Dispose() }
    if ($null -ne $owned) {
        if (-not $owned.Process.HasExited) { $owned.Process.Kill(); $null=$owned.Process.WaitForExit(10000) }
        foreach ($stream in $owned.Streams) { $stream.Dispose() }
        $owned.Process.Dispose()
    }
    # Only exact files in the just-created absolute temporary directory are removed.
    foreach ($name in @('child.ps1','stdout.log','stderr.log','locked.log','manifest.json')) {
        $path=Join-Path $temporary $name
        if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path }
    }
    Remove-Item -LiteralPath $temporary
}
