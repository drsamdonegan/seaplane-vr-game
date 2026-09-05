Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$boardingRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$boardingProject = Join-Path $boardingRoot 'unreal/SeaplaneVR/SeaplaneVR.uproject'
$boardingEditor = 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$boardingOutput = Join-Path $PSScriptRoot 'focused-1'
if (Test-Path -LiteralPath $boardingOutput) { throw 'Refusing to overwrite focused evidence' }
if (@(Get-Process -Name UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue).Count) { throw 'Engine already owned' }
New-Item -ItemType Directory -Path $boardingOutput | Out-Null
$boardingInputs = @($boardingProject, $boardingEditor, $MyInvocation.MyCommand.Path,
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll'),
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll'),
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVROpenXRDiagnostics.dll'),
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor.modules'),
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Binaries/Win64/SeaplaneVREditor.target'))
$boardingInputs += @(Get-ChildItem -LiteralPath (Join-Path $boardingRoot 'unreal/SeaplaneVR/Source'),
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Config'),
    (Join-Path $boardingRoot 'unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source') -File -Recurse | ForEach-Object FullName)
$boardingBefore = @($boardingInputs | ForEach-Object { [ordered]@{path=$_; sha256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash} })
$boardingStarted = [DateTime]::UtcNow
$boardingArgs = @('"' + $boardingProject + '"', '/Engine/Maps/Entry', '-unattended', '-nop4', '-NullRHI', '-NoHMD', '-nosplash',
    '-stdout', '-FullStdOutLogOutput', '-ExecCmds="Automation RunTests SeaplaneVR.Journey.;Quit"',
    '-ReportExportPath="' + (Join-Path $boardingOutput 'report') + '"', '-TestExit="Automation Test Queue Empty"',
    '-abslog="' + (Join-Path $boardingOutput 'unreal.log') + '"')
$boardingProcess = Start-Process -FilePath $boardingEditor -ArgumentList $boardingArgs -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $boardingOutput 'stdout.log') -RedirectStandardError (Join-Path $boardingOutput 'stderr.log')
$boardingDeadline = [DateTime]::UtcNow.AddSeconds(180)
while (-not $boardingProcess.WaitForExit(1000) -and [DateTime]::UtcNow -lt $boardingDeadline) {}
$boardingTimedOut = -not $boardingProcess.HasExited
if ($boardingTimedOut) { $boardingProcess.Kill(); $null = $boardingProcess.WaitForExit(10000) }
$boardingProcess.Refresh()
$boardingExit = if ($boardingProcess.HasExited) { [int]$boardingProcess.ExitCode } else { $null }
$boardingProcess.Dispose()
$boardingUnchanged = @($boardingBefore | Where-Object { (Get-FileHash -LiteralPath $_.path -Algorithm SHA256).Hash -cne $_.sha256 }).Count -eq 0
$boardingIndex = Join-Path $boardingOutput 'report/index.json'
$boardingFresh = (Test-Path -LiteralPath $boardingIndex) -and (Get-Item -LiteralPath $boardingIndex).LastWriteTimeUtc -ge $boardingStarted
$boardingTests = @()
$boardingCounts = $false
if ($boardingFresh) {
    $boardingReport = Get-Content -LiteralPath $boardingIndex -Raw | ConvertFrom-Json
    $boardingTests = @($boardingReport.tests | Select-Object fullTestPath,state,errors,warnings,duration)
    $boardingCounts = $boardingReport.succeeded -eq 2 -and $boardingReport.failed -eq 0 -and $boardingReport.notRun -eq 0 -and $boardingReport.inProcess -eq 0
}
$boardingExpected = @('SeaplaneVR.Journey.SeatTransformContract','SeaplaneVR.Journey.AnalogReleaseContract')
$boardingExact = $boardingTests.Count -eq 2 -and @($boardingExpected | Where-Object { $boardingTests.fullTestPath -cnotcontains $_ }).Count -eq 0
$boardingPass = -not $boardingTimedOut -and $boardingExit -eq 0 -and $boardingFresh -and $boardingUnchanged -and $boardingExact -and $boardingCounts -and
    @($boardingTests | Where-Object { $_.state -cne 'Success' -or $_.errors -ne 0 -or $_.warnings -ne 0 }).Count -eq 0
$boardingEvidence = [ordered]@{scope='FOCUSED_EDITOR_AUTOMATION_ONLY'; status=$(if($boardingPass){'PASS'}else{'FAIL'});
    started_utc=$boardingStarted.ToString('o'); completed_utc=[DateTime]::UtcNow.ToString('o'); project=$boardingProject;
    arguments=$boardingArgs; exit_code=$boardingExit; timed_out=$boardingTimedOut; report_fresh=$boardingFresh;
    inputs_unchanged=$boardingUnchanged; exact_identities=$boardingExact; counts_consistent=$boardingCounts; tests=$boardingTests;
    inputs=$boardingBefore; limitations=@('No actual PSVR2 mappings or headset','No boarding map/PIE','No required-test inventory change','No product gate promotion')}
$boardingEvidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $boardingOutput 'verification.json') -Encoding utf8
$boardingEvidence | Select-Object status,exit_code,timed_out,report_fresh,inputs_unchanged,exact_identities,tests | ConvertTo-Json -Depth 4
if (-not $boardingPass) { exit 1 }
