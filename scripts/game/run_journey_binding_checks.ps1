# Focused native consequence checks for durable mooring binding and gangway motion math.
param([ValidateRange(1,3)][int]$Cycle = 1)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$checkRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$checkProjectDir = Join-Path $checkRoot 'unreal/SeaplaneVR'
$checkProject = Join-Path $checkProjectDir 'SeaplaneVR.uproject'
$checkEditor = 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$checkOutput = Join-Path $checkRoot "gates/journey-binding/cycle-$Cycle"
if (Test-Path -LiteralPath $checkOutput) { throw 'Preserve existing evidence; choose the next permitted cycle' }
if (@(Get-Process -Name UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue).Count) { throw 'An editor already owns the project' }
$checkExpected = @('SeaplaneVR.Journey.GangwayMath','SeaplaneVR.Journey.MooringBinding')
$checkPaths = @($checkProject, $checkEditor, $MyInvocation.MyCommand.Path,
    (Join-Path $checkProjectDir 'Binaries/Win64/UnrealEditor-SeaplaneVR.dll'),
    (Join-Path $checkProjectDir 'Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll'),
    (Join-Path $checkProjectDir 'Binaries/Win64/UnrealEditor-SeaplaneVROpenXRDiagnostics.dll'),
    (Join-Path $checkProjectDir 'Binaries/Win64/UnrealEditor.modules'),
    (Join-Path $checkProjectDir 'Binaries/Win64/SeaplaneVREditor.target'))
$checkPaths += @(Get-ChildItem -LiteralPath (Join-Path $checkProjectDir 'Source'),
    (Join-Path $checkProjectDir 'Config') -File -Recurse | ForEach-Object FullName)
$checkBefore = @($checkPaths | Sort-Object -Unique | ForEach-Object {
    [ordered]@{path=$_;sha256=(Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash.ToLowerInvariant()}
})
New-Item -ItemType Directory -Path $checkOutput | Out-Null
$checkStarted = [DateTime]::UtcNow
$checkArguments = @('"' + $checkProject + '"', '/Engine/Maps/Entry', '-unattended', '-nop4',
    '-NullRHI', '-NoHMD', '-nosplash', '-stdout', '-FullStdOutLogOutput',
    '-ExecCmds="Automation RunTests SeaplaneVR.Journey.GangwayMath+SeaplaneVR.Journey.MooringBinding;Quit"',
    '-ReportExportPath="' + (Join-Path $checkOutput 'report') + '"',
    '-TestExit="Automation Test Queue Empty"', '-abslog="' + (Join-Path $checkOutput 'unreal.log') + '"')
$checkProcess = $null
$checkHandle = $null
$checkExit = $null
$checkTimedOut = $false
$checkError = $null
$checkPid = $null
try {
    $checkProcess = Start-Process -FilePath $checkEditor -ArgumentList $checkArguments -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $checkOutput 'stdout.log') -RedirectStandardError (Join-Path $checkOutput 'stderr.log')
    # Retain the actual process handle before waiting; a PID-only reopened process loses ExitCode.
    $checkHandle = $checkProcess.Handle
    $checkPid = $checkProcess.Id
    @{pid=$checkPid;started_utc=$checkStarted.ToString('o');arguments=$checkArguments} |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $checkOutput 'launch.json') -Encoding utf8
    $checkDeadline = [DateTime]::UtcNow.AddSeconds(180)
    while (-not $checkProcess.WaitForExit(1000) -and [DateTime]::UtcNow -lt $checkDeadline) {}
    $checkTimedOut = -not $checkProcess.HasExited
    if ($checkTimedOut) { $checkProcess.Kill(); $null = $checkProcess.WaitForExit(10000) }
    if ($checkProcess.HasExited) { $checkExit = [int]$checkProcess.ExitCode }
} catch { $checkError = $_.Exception.Message }
finally { if ($null -ne $checkProcess) { $checkProcess.Dispose() } }
$checkUnchanged = @($checkBefore | Where-Object {
    -not (Test-Path -LiteralPath $_.path -PathType Leaf) -or
    (Get-FileHash -LiteralPath $_.path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $_.sha256
}).Count -eq 0
$checkIndex = Join-Path $checkOutput 'report/index.json'
$checkFresh = (Test-Path -LiteralPath $checkIndex) -and (Get-Item -LiteralPath $checkIndex).LastWriteTimeUtc -ge $checkStarted
$checkTests = @()
$checkCounts = $false
if ($checkFresh) {
    $checkReport = Get-Content -LiteralPath $checkIndex -Raw | ConvertFrom-Json
    $checkTests = @($checkReport.tests | Select-Object fullTestPath,state,errors,warnings,duration)
    $checkCounts = $checkReport.succeeded -eq 2 -and $checkReport.failed -eq 0 -and $checkReport.notRun -eq 0 -and $checkReport.inProcess -eq 0
}
$checkExact = $checkTests.Count -eq 2 -and @($checkExpected | Where-Object { $checkTests.fullTestPath -cnotcontains $_ }).Count -eq 0
$checkPass = $null -eq $checkError -and -not $checkTimedOut -and $checkExit -eq 0 -and $checkFresh -and $checkUnchanged -and
    $checkExact -and $checkCounts -and @($checkTests | Where-Object { $_.state -cne 'Success' -or $_.errors -ne 0 -or $_.warnings -ne 0 }).Count -eq 0
$checkResult = [ordered]@{schema='journey-binding-native-checks-v1';status=$(if($checkPass){'PASS'}else{'FAIL'});
    acceptance_eligible=$false;pid=$checkPid;started_utc=$checkStarted.ToString('o');completed_utc=[DateTime]::UtcNow.ToString('o');
    project=$checkProject;arguments=$checkArguments;native_exit_code=$checkExit;timed_out=$checkTimedOut;error=$checkError;
    report_fresh=$checkFresh;inputs_unchanged=$checkUnchanged;exact_identities=$checkExact;counts_consistent=$checkCounts;
    tests=$checkTests;inputs=$checkBefore;limitations=@('Native component binding and math only; no rendered boarding or physical gangway fixture',
    'No production island, complete flight journey, PSVR2 input or visual/performance acceptance')}
$checkResult | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $checkOutput 'verification.json') -Encoding utf8
[pscustomobject]$checkResult | Select-Object status,pid,native_exit_code,timed_out,error,report_fresh,inputs_unchanged,tests | ConvertTo-Json -Depth 4
if (-not $checkPass) { exit 1 }
