# Read-only cooked production shore readiness. No map argument, automation or input driver.
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]{1,80}$')][string]$RunId,
    [Parameter(Mandatory=$true)][string]$PackageReceipt
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$here=$PSScriptRoot
$gameRoot=[IO.Path]::GetFullPath((Join-Path $here '../..'))
. (Join-Path $here 'journey_client_evidence.ps1')
$python=(Get-Content -LiteralPath (Join-Path $here 'env.json') -Raw | ConvertFrom-Json).python
$checker=Join-Path $here 'journey_package_check.py'
$directory=Join-Path $gameRoot "gates/journey-package/boot-$RunId"
Assert-JourneyEvidence (-not (Test-Path -LiteralPath $directory)) 'Boot run exists; preserve previous evidence'
$null=New-Item -ItemType Directory -Path $directory
$manifestPath=Join-Path $directory 'launch.json'
$manifest=[ordered]@{ schema='journey-package-launch-v1'; run_id=$RunId; result='FAIL';
    pid=$null; native_exit_code=$null; redirects_drained=$false; timed_out=$false;
    finalization_errors=@(); error=$null; whole_game_acceptance=$false }
$owned=$null
$process=$null
try {
    Assert-JourneyEvidence (@(Get-Process -ErrorAction SilentlyContinue | Where-Object {
        $_.ProcessName -like 'UnrealEditor*' -or $_.ProcessName -like 'UnrealBuildTool*' -or $_.ProcessName -eq 'SeaplaneVR'
    }).Count -eq 0) 'Close active Unreal/build/game processes before the owned package smoke'
    $PackageReceipt=[IO.Path]::GetFullPath($PackageReceipt)
    & $python $checker prepare-run --directory $directory --package $PackageReceipt --run-id $RunId
    Assert-JourneyEvidence ($LASTEXITCODE -eq 0) 'Current package/source/cook preflight failed'
    $inputPath=Join-Path $directory 'run-inputs.json'
    $inputs=Get-Content -LiteralPath $inputPath -Raw | ConvertFrom-Json
    $manifest.input_sha256=(Get-JourneyFileRow $inputPath).sha256
    $executable=$inputs.runtime_executable.path
    $arguments=@('-SeaplaneJourneyBootObserver',"-SeaplaneJourneyBootRunId=$RunId",
        "-SeaplaneJourneyBootOutput=$($inputs.output_directory)",
        "-SeaplaneJourneyBootInputHash=$($manifest.input_sha256)",'-flat','-NoHMD',
        '-windowed','-ResX=1280','-ResY=720','-ForceRes','-nosound','-nop4','-nosplash',
        '-stdout','-FullStdOutLogOutput','-FORCELOGFLUSH',"-abslog=$(Join-Path $directory 'runtime.log')")
    $quoted=@($arguments | ForEach-Object {
        Assert-JourneyEvidence ($_ -notmatch '["\r\n]' -and -not $_.EndsWith('\')) 'Unsafe command argument'
        '"' + $_ + '"'
    })
    $manifest.arguments=$arguments
    $manifest.executable=$executable
    $manifest.launch_utc=[DateTime]::UtcNow.ToString('o')
    Write-Output 'Opening the packaged shore-readiness observer; no keys, resume, boarding or player movement are injected.'
    # Visible game window is intentional. Own the inner runtime, never a bootstrap.
    $owned=Start-JourneyOwnedProcess $executable ($quoted -join ' ') (Split-Path -Parent $executable) (Join-Path $directory 'stdout.log') (Join-Path $directory 'stderr.log')
    $process=$owned.Process
    $manifest.pid=[int]$process.Id
    $manifest.native_start_utc=$process.StartTime.ToUniversalTime().ToString('o')
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8
    $deadline=[DateTime]::UtcNow.AddSeconds(90)
    $progress=[DateTime]::UtcNow.AddSeconds(15)
    while (-not $process.WaitForExit(1000)) {
        if ([DateTime]::UtcNow -ge $deadline) { $manifest.timed_out=$true; break }
        if ([DateTime]::UtcNow -ge $progress) {
            Write-Output "Package observer $($manifest.pid): waiting for native startup evidence."
            $progress=[DateTime]::UtcNow.AddSeconds(15)
        }
    }
    Assert-JourneyEvidence (-not $manifest.timed_out) '90-second package observer watchdog expired'
    $process.WaitForExit()
    $process.Refresh()
    Assert-JourneyEvidence ($null -ne $process.ExitCode) 'Native exit unavailable'
    $manifest.native_exit_code=[int]$process.ExitCode
    Complete-JourneyRedirects $owned
    $manifest.redirects_drained=$true
    Assert-JourneyEvidence ($manifest.native_exit_code -eq 0) 'Native package observer failed'
    $manifest.result='PASS'
} catch {
    $manifest.error=$_.Exception.Message
} finally {
    try {
        if ($null -ne $process) {
            if (-not $process.HasExited) {
                $process.Kill() # Only the retained inner-runtime process.
                Assert-JourneyEvidence ($process.WaitForExit(10000)) 'Owned runtime did not exit after termination'
            }
            $manifest.native_exit_code=[int]$process.ExitCode
            $manifest.native_end_utc=$process.ExitTime.ToUniversalTime().ToString('o')
            Complete-JourneyRedirects $owned
            $manifest.redirects_drained=$true
        }
    } catch {
        $manifest.result='FAIL'
        $manifest.finalization_errors += $_.Exception.Message
    } finally {
        if ($null -ne $owned) { foreach ($stream in $owned.Streams) { try { $stream.Dispose() } catch {} } }
        if ($null -ne $process) { try { $process.Dispose() } catch {} }
        $manifest.completed_utc=[DateTime]::UtcNow.ToString('o')
        $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8
    }
}
& $python $checker finish-run --directory $directory
if ($LASTEXITCODE -ne 0 -or $manifest.result -cne 'PASS') { Write-Output $manifest.error; exit 1 }
Write-Output "Packaged shore readiness verified: $directory/verification.json"
