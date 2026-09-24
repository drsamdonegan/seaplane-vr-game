# One new Development archive. No editor tests or gameplay campaign is launched here.
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9_-]{1,80}$')][string]$RunId,
    [Parameter(Mandatory=$true)][string]$EngineRoot,
    [string]$ArchiveDirectory,
    [switch]$NoUba
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$env:TEMP='D:/SeaplaneVR-Authoring/new-island/editor-temp'
$env:TMP=$env:TEMP
$here='C:/Users/User/Desktop/seaplane-vr-game/scripts/game'
$gameRoot=[IO.Path]::GetFullPath((Join-Path $here '../..'))
. (Join-Path $here 'journey_client_evidence.ps1')
$python=(Get-Content -LiteralPath (Join-Path $here 'env.json') -Raw | ConvertFrom-Json).python
$checker=Join-Path $here 'journey_package_check.py'
$directory=Join-Path $gameRoot "gates/journey-package/build-$RunId"
Assert-JourneyEvidence (-not (Test-Path -LiteralPath $directory)) 'Build run already exists; preserve it'
$storage='D:/SeaplaneVR-Authoring/new-island/package-evidence/build-new-island-reflection-filter-1'
$null=New-Item -ItemType Directory -Path $storage
$null=New-Item -ItemType Junction -Path $directory -Target $storage
$archive=Join-Path $directory 'archive'
if ($ArchiveDirectory) {
    Assert-JourneyEvidence ([IO.Path]::IsPathFullyQualified($ArchiveDirectory)) 'External archive must use an absolute path'
    $archive=[IO.Path]::GetFullPath($ArchiveDirectory)
}
$manifestPath=Join-Path $directory 'build-process.json'
$manifest=[ordered]@{ schema='journey-package-build-process-v1'; run_id=$RunId; result='FAIL';
    native_exit_code=$null; redirects_drained=$false; timed_out=$false; finalization_errors=@();
    launch_utc=$null; pid=$null; error=$null; whole_game_acceptance=$false }
$owned=$null
$process=$null
try {
    Assert-JourneyEvidence (@(Get-Process -ErrorAction SilentlyContinue | Where-Object {
        $_.ProcessName -like 'UnrealEditor*' -or $_.ProcessName -like 'UnrealBuildTool*' -or $_.ProcessName -eq 'SeaplaneVR'
    }).Count -eq 0) 'Close active Unreal/build/game processes before the owned package build'
    $EngineRoot=[IO.Path]::GetFullPath($EngineRoot)
    & $python $checker prepare-build --directory $directory --engine $EngineRoot --archive $archive
    Assert-JourneyEvidence ($LASTEXITCODE -eq 0) 'Pre-package snapshot failed'
    $shellExe=(Get-Process -Id $PID).Path
    $script=Join-Path $gameRoot 'unreal/SeaplaneVR/BuildScripts/PackageWin64.ps1'
    $arguments=@('-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-File',$script,
        '-EngineRoot',$EngineRoot,'-Configuration','Development','-ArchiveDirectory',$archive,'-SkipTests','-LooseCookEvidence')
    if ($NoUba) { $arguments += '-NoUba' }
    $quoted=@($arguments | ForEach-Object {
        Assert-JourneyEvidence ($_ -notmatch '["\r\n]' -and -not $_.EndsWith('\')) 'Unsafe command argument'
        '"' + $_ + '"'
    })
    $manifest.arguments=$arguments
    $manifest.executable=$shellExe
    $manifest.launch_utc=[DateTime]::UtcNow.ToString('o')
    $owned=Start-JourneyOwnedProcess $shellExe ($quoted -join ' ') $gameRoot (Join-Path $directory 'build.log') (Join-Path $directory 'build.stderr.log') -Hidden
    $process=$owned.Process
    $manifest.pid=[int]$process.Id
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8
    $deadline=[DateTime]::UtcNow.AddHours(2)
    $progress=[DateTime]::UtcNow.AddSeconds(30)
    while (-not $process.WaitForExit(1000)) {
        if ([DateTime]::UtcNow -ge $deadline) { $manifest.timed_out=$true; break }
        if ([DateTime]::UtcNow -ge $progress) {
            Write-Output "Owned package build $($manifest.pid) is active; log: $directory/build.log"
            $progress=[DateTime]::UtcNow.AddSeconds(30)
        }
    }
    Assert-JourneyEvidence (-not $manifest.timed_out) 'Package build exceeded two hours'
    $process.WaitForExit()
    $process.Refresh()
    Assert-JourneyEvidence ($null -ne $process.ExitCode) 'Native package wrapper exit unavailable'
    $manifest.native_exit_code=[int]$process.ExitCode
    Complete-JourneyRedirects $owned
    $manifest.redirects_drained=$true
    Assert-JourneyEvidence ($manifest.native_exit_code -eq 0) 'BuildCookRun wrapper failed'
    $manifest.result='PASS'
} catch {
    $manifest.error=$_.Exception.Message
} finally {
    try {
        if ($null -ne $process) {
            if (-not $process.HasExited) {
                # A timed-out build remains explicitly active until its owner
                # shuts it down safely; never kill a broad process tree.
                $manifest.result='FAIL'
                $manifest.finalization_errors += 'Owned build remains active; no process-name/tree termination attempted'
            } else {
                $manifest.native_exit_code=[int]$process.ExitCode
                Complete-JourneyRedirects $owned
                $manifest.redirects_drained=$true
            }
        }
    } catch {
        $manifest.result='FAIL'
        $manifest.finalization_errors += $_.Exception.Message
    }
    if ($null -ne $process -and $process.HasExited) {
        foreach ($stream in $owned.Streams) { try { $stream.Dispose() } catch {} }
        $process.Dispose()
    }
    $manifest.completed_utc=[DateTime]::UtcNow.ToString('o')
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8
}
if ($manifest.result -cne 'PASS') { Write-Output $manifest.error; exit 1 }
& $python $checker finish-build --directory $directory
if ($LASTEXITCODE -ne 0) { exit 1 }
Write-Output "Current Journey package receipt: $directory/package.json"
