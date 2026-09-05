# Exact12component identities after B runtime, D prompts and R presentation integration.
# Retains focused evidence under gates; never rewrites archived B runs.
param([ValidateRange(1,3)][int]$Cycle = 1)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$adapterRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$adapterProject = Join-Path $adapterRoot 'unreal/SeaplaneVR/SeaplaneVR.uproject'
$adapterEditor = 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$adapterOutput = Join-Path $adapterRoot "gates/journey-integration/focused-$Cycle"
if (Test-Path -LiteralPath $adapterOutput) { throw 'Refusing to overwrite focused evidence' }
if (@(Get-Process -Name UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue).Count) { throw 'Engine already owned' }
New-Item -ItemType Directory -Path $adapterOutput -Force | Out-Null
$adapterInputs = @($adapterProject, $adapterEditor, $MyInvocation.MyCommand.Path,
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll'),
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll'),
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVROpenXRDiagnostics.dll'),
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor.modules'),
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Binaries/Win64/SeaplaneVREditor.target'))
$adapterInputs += @(Get-ChildItem -LiteralPath (Join-Path $adapterRoot 'unreal/SeaplaneVR/Source'),
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Config'),
    (Join-Path $adapterRoot 'unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source') -File -Recurse | ForEach-Object FullName)
$adapterBefore = @($adapterInputs | ForEach-Object { [ordered]@{path=$_; sha256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash} })
$adapterStarted = [DateTime]::UtcNow
$adapterArgs = @('"' + $adapterProject + '"', '/Engine/Maps/Entry', '-unattended', '-nop4', '-NullRHI', '-NoHMD', '-nosplash',
    '-stdout', '-FullStdOutLogOutput', '-ExecCmds="Automation RunTests SeaplaneVR.Physics.+SeaplaneVR.Journey.;Quit"',
    '-ReportExportPath="' + (Join-Path $adapterOutput 'report') + '"', '-TestExit="Automation Test Queue Empty"',
    '-SeaplaneAdapterEvidence="' + (Join-Path $adapterOutput 'adapter.json') + '"',
    '-abslog="' + (Join-Path $adapterOutput 'unreal.log') + '"')
$adapterProcess = Start-Process -FilePath $adapterEditor -ArgumentList $adapterArgs -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $adapterOutput 'stdout.log') -RedirectStandardError (Join-Path $adapterOutput 'stderr.log')
$adapterPid = $adapterProcess.Id
[pscustomobject]@{pid=$adapterPid;started_utc=$adapterStarted.ToString('o');arguments=$adapterArgs} |
    ConvertTo-Json -Depth 3 | Set-Content -LiteralPath (Join-Path $adapterOutput 'launch.json') -Encoding utf8
$adapterDeadline = [DateTime]::UtcNow.AddSeconds(180)
while (-not $adapterProcess.WaitForExit(1000) -and [DateTime]::UtcNow -lt $adapterDeadline) {}
$adapterTimedOut = -not $adapterProcess.HasExited
if ($adapterTimedOut) { $adapterProcess.Kill(); $null = $adapterProcess.WaitForExit(10000) }
$adapterProcess.Refresh()
$adapterExit = if ($adapterProcess.HasExited) { [int]$adapterProcess.ExitCode } else { $null }
$adapterProcess.Dispose()
$adapterUnchanged = @($adapterBefore | Where-Object { (Get-FileHash -LiteralPath $_.path -Algorithm SHA256).Hash -cne $_.sha256 }).Count -eq 0
$adapterIndex = Join-Path $adapterOutput 'report/index.json'
$adapterFresh = (Test-Path -LiteralPath $adapterIndex) -and (Get-Item -LiteralPath $adapterIndex).LastWriteTimeUtc -ge $adapterStarted
$adapterTests = @()
$adapterCounts = $false
if ($adapterFresh) {
    $adapterReport = Get-Content -LiteralPath $adapterIndex -Raw | ConvertFrom-Json
    $adapterTests = @($adapterReport.tests | Select-Object fullTestPath,state,errors,warnings,duration)
    $adapterCounts = $adapterReport.succeeded -eq 12 -and $adapterReport.failed -eq 0 -and $adapterReport.notRun -eq 0 -and $adapterReport.inProcess -eq 0
}
$adapterExpected = @('SeaplaneVR.Journey.PresentationMath','SeaplaneVR.Journey.SeatTransformContract','SeaplaneVR.Journey.AnalogReleaseContract','SeaplaneVR.Journey.MooringPolicy','SeaplaneVR.Physics.FlightComponent','SeaplaneVR.Physics.TorqueComImpulse','SeaplaneVR.Physics.AdapterExecution','SeaplaneVR.Physics.CommandBridge.Queue',
    'SeaplaneVR.Physics.CommandBridge.Epoch','SeaplaneVR.Physics.CommandBridge.Validity',
    'SeaplaneVR.Physics.CommandBridge.ResetBarrier','SeaplaneVR.Physics.CommandBridge.Retirement')
$adapterExact = $adapterTests.Count -eq 12 -and @($adapterExpected | Where-Object { $adapterTests.fullTestPath -cnotcontains $_ }).Count -eq 0
$adapterSpikePath = Join-Path $adapterOutput 'adapter.json'
$adapterSpikeFresh = (Test-Path -LiteralPath $adapterSpikePath) -and (Get-Item -LiteralPath $adapterSpikePath).LastWriteTimeUtc -ge $adapterStarted
$adapterSpikePass = $false
if ($adapterSpikeFresh) {
    $adapterSpike = Get-Content -LiteralPath $adapterSpikePath -Raw | ConvertFrom-Json
    $adapterSpikePass = $adapterSpike.status -ceq 'PASS' -and @($adapterSpike.cases).Count -eq 4 -and
        @($adapterSpike.cases | Where-Object { $_.status -cne 'PASS' -or $_.body_recreations -ne 2 -or -not $_.retired_after_world_destroy }).Count -eq 0 -and
        $adapterSpike.immediate_registration_teardown -eq $true
}
$adapterPass = -not $adapterTimedOut -and $adapterExit -eq 0 -and $adapterFresh -and $adapterUnchanged -and $adapterExact -and $adapterCounts -and
    $adapterSpikeFresh -and $adapterSpikePass -and @($adapterTests | Where-Object { $_.state -cne 'Success' -or $_.errors -ne 0 -or $_.warnings -ne 0 }).Count -eq 0
$adapterEvidence = [pscustomobject][ordered]@{scope='POPULATED_CHECKOUT_COMPONENT_INTEGRATION';status=$(if($adapterPass){'PASS'}else{'FAIL'});
    pid=$adapterPid;started_utc=$adapterStarted.ToString('o');completed_utc=[DateTime]::UtcNow.ToString('o');project=$adapterProject;
    arguments=$adapterArgs;exit_code=$adapterExit;timed_out=$adapterTimedOut;report_fresh=$adapterFresh;spike_fresh=$adapterSpikeFresh;
    spike_pass=$adapterSpikePass;inputs_unchanged=$adapterUnchanged;exact_identities=$adapterExact;counts_consistent=$adapterCounts;tests=$adapterTests;
    inputs=$adapterBefore;limitations=@('Commandlet component tests only; no prompt rendering, compositor visibility or production-map smoke','No full suite or required-test inventory change',
    'No rendered frame pacing/headset or production map acceptance','No allocation trace or PSVR2 proof')}
$adapterEvidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $adapterOutput 'verification.json') -Encoding utf8
$adapterEvidence | Select-Object status,pid,exit_code,timed_out,report_fresh,spike_fresh,inputs_unchanged,exact_identities,tests | ConvertTo-Json -Depth 4
if (-not $adapterPass) { exit 1 }
