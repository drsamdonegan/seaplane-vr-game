# run_editor_tests.ps1 -- exact editor/common Automation inventory with owned evidence.
param(
    [string]$Filter = "SeaplaneVR",
    [int]$TimeoutSec = 900
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$configPath = Join-Path $here "env.json"
$requiredTestsPath = Join-Path $here "required_tests.json"
$snapshotHarness = Join-Path $here "test_evidence_common.ps1"
$buildProvenance = Join-Path $gameRoot "gates\test_build_provenance.json"
$config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
. $snapshotHarness
if (@($config.PSObject.Properties.Name) -notcontains "ue" -or
    @($config.PSObject.Properties.Name) -notcontains "proj" -or
    -not ($config.ue -is [string]) -or -not [System.IO.Path]::IsPathRooted($config.ue) -or
    -not ($config.proj -is [string]) -or -not [System.IO.Path]::IsPathRooted($config.proj)) {
    throw "env.json ue and proj must be absolute string paths"
}
$uePath = [System.IO.Path]::GetFullPath($config.ue)
$projectPath = [System.IO.Path]::GetFullPath($config.proj)
$canonicalProjectPath = [System.IO.Path]::GetFullPath((Join-Path $gameRoot "unreal\SeaplaneVR\SeaplaneVR.uproject"))
if ($projectPath -ine $canonicalProjectPath) { throw "env.json proj is not the canonical checkout project: $projectPath" }
$expectedFilter = "SeaplaneVR"
$expectedTests = @(
    "SeaplaneVR.Audit.UsedMaterialsBridge",
    "SeaplaneVR.Content.RequiredMaps",
    "SeaplaneVR.Diagnostics.NullModes.ConfigContract",
    "SeaplaneVR.Diagnostics.NullModes.HashContract",
    "SeaplaneVR.Diagnostics.NullModes.ScopeContract",
    "SeaplaneVR.Input.Pass0Contract",
    "SeaplaneVR.Journey.AnalogReleaseContract",
    "SeaplaneVR.Journey.GangwayMath",
    "SeaplaneVR.Journey.MooringBinding",
    "SeaplaneVR.Journey.MooringPolicy",
    "SeaplaneVR.Journey.PresentationMath",
    "SeaplaneVR.Journey.RecoveryCollision",
    "SeaplaneVR.Journey.SeatTransformContract",
    "SeaplaneVR.Journey.TeleportCollision",
    "SeaplaneVR.Journey.TeleportTracking",
    "SeaplaneVR.Physics.AdapterExecution",
    "SeaplaneVR.Physics.CommandBridge.Epoch",
    "SeaplaneVR.Physics.CommandBridge.Queue",
    "SeaplaneVR.Physics.CommandBridge.ResetBarrier",
    "SeaplaneVR.Physics.CommandBridge.Retirement",
    "SeaplaneVR.Physics.CommandBridge.Validity",
    "SeaplaneVR.Physics.FlightComponent",
    "SeaplaneVR.Physics.TorqueComImpulse",
    "SeaplaneVR.Smoke.ModuleLoad",
    "SeaplaneVR.Smoke.RendererBaseline",
    "SeaplaneVR.Smoke.XRPluginPolicy",
    "SeaplaneVR.Water.FlatProvider"
)

function Test-FileFresh([string]$Path, [DateTime]$StartedUtc) {
    return (Test-Path -LiteralPath $Path -PathType Leaf) -and
        (Get-Item -LiteralPath $Path).LastWriteTimeUtc -ge $StartedUtc
}

if ($TimeoutSec -lt 30 -or $TimeoutSec -gt 1800) {
    throw "TimeoutSec must be between 30 and 1800 seconds."
}
if ($Filter -cne $expectedFilter) {
    throw "Editor coverage is bound to exact filter '$expectedFilter'; received '$Filter'."
}

$evidenceDir = Join-Path $gameRoot "gates\editor_tests"
$evidencePath = Join-Path $evidenceDir "editor.json"
$reportDir = Join-Path $gameRoot "unreal\SeaplaneVR\Saved\AutomationReports\editor_tests\editor"
$logDir = Join-Path $here "logs\editor_tests"
$stdoutLog = Join-Path $logDir "editor.stdout.log"
$stderrLog = Join-Path $logDir "editor.stderr.log"
$editor = Join-Path $uePath "Binaries\Win64\UnrealEditor-Cmd.exe"
$testModule = Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor-SeaplaneVRTests.dll"
$runtimeModule = Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor-SeaplaneVR.dll"
$diagnosticsModule = Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor-SeaplaneVROpenXRDiagnostics.dll"
$gauntletModule = Join-Path $gameRoot "unreal\SeaplaneVR\Plugins\SeaplaneVRGauntlet\Binaries\Win64\UnrealEditor-SeaplaneVRGauntlet.dll"
$gauntletDescriptor = Join-Path $gameRoot "unreal\SeaplaneVR\Plugins\SeaplaneVRGauntlet\SeaplaneVRGauntlet.uplugin"
$projectModulesManifest = Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor.modules"
$gauntletModulesManifest = Join-Path $gameRoot "unreal\SeaplaneVR\Plugins\SeaplaneVRGauntlet\Binaries\Win64\UnrealEditor.modules"
$gameTargetSource = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVR.Target.cs"
$editorTargetSource = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVREditor.Target.cs"
$editorBuildReceipt = Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\SeaplaneVREditor.target"
$editorSources = @(
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneAuditLibrary.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Input/InputContractTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneMooringBindingTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneGangwayMathTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneMooringPolicyTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplanePresentationMathTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneRecoveryTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneSeatMathTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneTeleportTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Diagnostics/NullModeTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneChaosAdapterSpikeTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneCommandBridgeTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneFlightRuntimeTest.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/SeaplaneVRTests.cpp"),
    (Join-Path $gameRoot "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Water/WaterProviderTest.cpp")
)

New-Item -ItemType Directory -Force -Path $evidenceDir,$logDir | Out-Null
Remove-Item -LiteralPath $evidencePath,$stdoutLog,$stderrLog -Force -ErrorAction SilentlyContinue
if (Test-Path -LiteralPath $reportDir) { Remove-Item -LiteralPath $reportDir -Recurse -Force }
New-Item -ItemType Directory -Force -Path $reportDir | Out-Null

$requiredInputs = @($requiredTestsPath,$configPath,$snapshotHarness,$buildProvenance,$projectPath,$editor,$testModule,$runtimeModule,
    $diagnosticsModule,$gauntletModule,$gauntletDescriptor,$projectModulesManifest,$gauntletModulesManifest,
    $gameTargetSource,$editorTargetSource,$editorBuildReceipt) + $editorSources
$missingInputs = @($requiredInputs | Where-Object { -not (Test-Path -LiteralPath $_ -PathType Leaf) })
$boundInputPaths = @()
$prelaunchInputs = [ordered]@{
    required_tests = $null
    snapshot_harness = $null
    build_provenance = $null
    harness = $null
    environment = $null
    project = $null
    runtime_module = $null
    diagnostics_module = $null
    gauntlet_module = $null
    gauntlet_descriptor = $null
    project_modules_manifest = $null
    gauntlet_modules_manifest = $null
    test_module = $null
    game_target_source = $null
    editor_target_source = $null
    editor_build_receipt = $null
    editor = $null
    test_sources = @()
    bound_inputs = @()
}
$snapshotError = $null
if ($missingInputs.Count -eq 0) {
    try {
        $boundInputPaths = @(Get-BoundInputPaths)
        $prelaunchInputs.required_tests = New-FileRow $requiredTestsPath
        $prelaunchInputs.snapshot_harness = New-FileRow $snapshotHarness
        $prelaunchInputs.build_provenance = New-FileRow $buildProvenance
        $prelaunchInputs.harness = New-FileRow $MyInvocation.MyCommand.Path
        $prelaunchInputs.environment = New-FileRow $configPath
        $prelaunchInputs.project = New-FileRow $projectPath
        $prelaunchInputs.runtime_module = New-FileRow $runtimeModule
        $prelaunchInputs.diagnostics_module = New-FileRow $diagnosticsModule
        $prelaunchInputs.gauntlet_module = New-FileRow $gauntletModule
        $prelaunchInputs.gauntlet_descriptor = New-FileRow $gauntletDescriptor
        $prelaunchInputs.project_modules_manifest = New-FileRow $projectModulesManifest
        $prelaunchInputs.gauntlet_modules_manifest = New-FileRow $gauntletModulesManifest
        $prelaunchInputs.test_module = New-FileRow $testModule
        $prelaunchInputs.game_target_source = New-FileRow $gameTargetSource
        $prelaunchInputs.editor_target_source = New-FileRow $editorTargetSource
        $prelaunchInputs.editor_build_receipt = New-FileRow $editorBuildReceipt
        $prelaunchInputs.editor = New-FileRow $editor
        $prelaunchInputs.test_sources = @(@($editorSources) |
            ForEach-Object { New-FileRow $_ })
        $prelaunchInputs.bound_inputs = @($boundInputPaths | ForEach-Object { New-FileRow $_ })
    } catch { $snapshotError = $_.Exception.Message }
}
$startedUtc = [DateTime]::UtcNow
$nonce = [Guid]::NewGuid().ToString("D")
$processStarted = $false
$timedOut = $false
$exitCode = $null
$launchError = $null
$processId = $null
$args = @("`"$projectPath`"", "-unattended", "-nop4", "-NullRHI", "-nosplash", "-stdout",
    "-FullStdOutLogOutput", "-ExecCmds=`"Automation RunTests $Filter;Quit`"",
    "-ReportExportPath=`"$reportDir`"", "-TestExit=`"Automation Test Queue Empty`"", "-log")

if ($missingInputs.Count -gt 0) {
    $launchError = "required input missing: " + ($missingInputs -join "; ")
} elseif ($snapshotError) {
    $launchError = "prelaunch input snapshot failed: $snapshotError"
} elseif (@(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
    $launchError = "UnrealEditor already running -- another process owns the project"
} else {
    Write-Output "> $editor $($args -join ' ')"
    try {
        $process = Start-Process -FilePath $editor -ArgumentList $args -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
        $processStarted = $true
        $processId = [int]$process.Id
        $finished = $process.WaitForExit([int]($TimeoutSec * 1000))
        if (-not $finished) {
            $timedOut = $true
            try { $process.Kill() } catch {
                $launchError = "timeout; failed to terminate child: $($_.Exception.Message)"
            }
            try {
                if (-not $process.WaitForExit(10000)) {
                    $launchError = "timeout; child remained alive 10 seconds after termination request"
                }
            } catch {
                $launchError = "timeout; bounded termination wait failed: $($_.Exception.Message)"
            }
        }
        $process.Refresh()
        if ($process.HasExited) { $exitCode = [int]$process.ExitCode }
        $process.Dispose()
    } catch {
        $launchError = $_.Exception.Message
    }
}

$completedUtc = [DateTime]::UtcNow
$indexPath = Join-Path $reportDir "index.json"
$tests = @()
$reportObject = $null
$identitySetExact = $false
$reportTerminal = $false
$reportCountsConsistent = $false
if (Test-FileFresh $indexPath $startedUtc) {
    try {
        $reportObject = Get-Content -LiteralPath $indexPath -Raw | ConvertFrom-Json
        $tests = @($reportObject.tests | ForEach-Object {
            [pscustomobject]@{
                path = "$($_.fullTestPath)"
                state = "$($_.state)"
                warnings = [int]$_.warnings
                errors = [int]$_.errors
                duration_seconds = [double]$_.duration
            }
        })
        $actualTests = @($tests | ForEach-Object { $_.path })
        $identitySetExact = $actualTests.Count -eq $expectedTests.Count -and
            @($expectedTests | Where-Object { $actualTests -cnotcontains $_ }).Count -eq 0 -and
            @($actualTests | Where-Object { $expectedTests -cnotcontains $_ }).Count -eq 0
        $reportTerminal = @($tests | Where-Object {
            @("Success", "Fail") -cnotcontains $_.state
        }).Count -eq 0
        $reportCountsConsistent =
            [int]$reportObject.succeeded -eq @($tests | Where-Object {
                $_.state -ceq "Success" -and $_.warnings -eq 0
            }).Count -and
            [int]$reportObject.succeededWithWarnings -eq @($tests | Where-Object {
                $_.state -ceq "Success" -and $_.warnings -gt 0
            }).Count -and
            [int]$reportObject.failed -eq @($tests | Where-Object { $_.state -ceq "Fail" }).Count -and
            [int]$reportObject.notRun -eq @($tests | Where-Object { $_.state -ceq "NotRun" }).Count -and
            [int]$reportObject.inProcess -eq @($tests | Where-Object { $_.state -ceq "InProcess" }).Count
    } catch {
        $launchError = $(if ($launchError) { "$launchError; invalid report: $($_.Exception.Message)" } else {
            "invalid report: $($_.Exception.Message)"
        })
    }
}

$logsFresh = (Test-FileFresh $stdoutLog $startedUtc) -and (Test-FileFresh $stderrLog $startedUtc)
$inputsUnchanged = -not $snapshotError -and $missingInputs.Count -eq 0 -and
    (Test-InputSnapshotUnchanged $prelaunchInputs $boundInputPaths)
$evidenceComplete = $processStarted -and -not $timedOut -and $null -ne $exitCode -and
    [string]::IsNullOrWhiteSpace($launchError) -and $identitySetExact -and $reportTerminal -and
    $reportCountsConsistent -and $logsFresh -and $inputsUnchanged
$redTests = @($tests | Where-Object { $_.state -cne "Success" -or $_.errors -ne 0 })
$testPassed = $evidenceComplete -and $exitCode -eq 0 -and $redTests.Count -eq 0 -and
    [int]$reportObject.failed -eq 0 -and [int]$reportObject.notRun -eq 0

$reportRow = New-FileRow $indexPath

$evidence = [ordered]@{
    schema_version = 3
    composite = $true
    evidence_complete = [bool]$evidenceComplete
    inputs_unchanged = [bool]$inputsUnchanged
    result = $(if ($testPassed) { "PASS" } else { "FAIL" })
    ok = [bool]$testPassed
    attempt = [ordered]@{
        nonce = $nonce
        started_utc = $startedUtc.ToString("o")
        completed_utc = $completedUtc.ToString("o")
        context = "editor"
        filter = $Filter
        key = "editor"
        map = $null
    }
    process = [ordered]@{
        started = [bool]$processStarted
        id = $processId
        exit_code = $exitCode
        timed_out = [bool]$timedOut
        launch_error = $launchError
    }
    inputs = $prelaunchInputs
    report = $reportRow
    log = New-FileRow $stdoutLog
    stderr_log = New-FileRow $stderrLog
    trajectory = $null
    tests = $tests
}

$evidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $evidencePath -Encoding utf8
$state = $(if ($testPassed) { "PASS" } elseif ($evidenceComplete) { "FAIL" } else { "INCOMPLETE" })
Write-Output "EDITOR_TEST_EVIDENCE $state $Filter $evidencePath"
foreach ($test in $tests) {
    Write-Output ("  {0,-8} {1} errors={2} warnings={3}" -f $test.state,$test.path,$test.errors,$test.warnings)
}
if ($launchError) { Write-Output "  $launchError" }
if (-not $evidenceComplete) { exit 3 }
if (-not $testPassed) { exit 1 }
exit 0
