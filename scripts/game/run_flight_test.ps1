# run_flight_test.ps1 -- one exact client-context Automation test with owned evidence.
#
# Every supported filter gets a separate report, stdout/stderr log, and schema-3 gate record.
# A completed failing product test is valid coverage evidence and remains FAIL; a missing,
# substituted, stale, timed-out, or unstarted test is incomplete evidence. The coverage composer
# makes that distinction when it assembles the full required-test inventory.
param(
    [string]$Filter = "SeaplaneVR.Flight.Smoke",
    [string]$Map = "/Game/SeaplaneVR/Maps/L_FlightTest",
    [switch]$Packaged,
    [switch]$Render,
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
$expectedMap = "/Game/SeaplaneVR/Maps/L_FlightTest"

function Get-ClientTestDefinition([string]$RequestedFilter) {
    switch -CaseSensitive ($RequestedFilter) {
        "SeaplaneVR.Flight.Smoke" {
            return [pscustomobject]@{
                key = "flight_smoke"
                source = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVRTests\Private\Flight\FlightSmokeTest.cpp"
                trajectory = Join-Path $gameRoot "gates\flight_smoke.csv"
            }
        }
        "SeaplaneVR.Input.Pass0Replay" {
            return [pscustomobject]@{
                key = "input_pass0_replay"
                source = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVRTests\Private\Input\InputContractTest.cpp"
                trajectory = $null
            }
        }
        "SeaplaneVR.Smoke.ChaosLifetime" {
            return [pscustomobject]@{
                key = "smoke_chaos_lifetime"
                source = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVRTests\Private\Physics\SeaplaneChaosRegressionTest.cpp"
                trajectory = $null
            }
        }
        default { throw "Unsupported client test filter '$RequestedFilter'. Use one exact identity from required_tests.json." }
    }
}

function Test-FileFresh([string]$Path, [DateTime]$StartedUtc) {
    return (Test-Path -LiteralPath $Path -PathType Leaf) -and
        (Get-Item -LiteralPath $Path).LastWriteTimeUtc -ge $StartedUtc
}

if ($TimeoutSec -lt 30 -or $TimeoutSec -gt 1800) {
    throw "TimeoutSec must be between 30 and 1800 seconds."
}
if ($Map -cne $expectedMap) {
    throw "Client coverage is bound to $expectedMap; received '$Map'."
}
if ($Packaged) {
    throw "-Packaged is not supported by this schema-3 editor-client evidence launcher; use the dedicated packaged-test harness."
}

$definition = Get-ClientTestDefinition $Filter
$key = $definition.key
$evidenceDir = Join-Path $gameRoot "gates\client_tests"
$evidencePath = Join-Path $evidenceDir "$key.json"
$reportDir = Join-Path $gameRoot "unreal\SeaplaneVR\Saved\AutomationReports\client_tests\$key"
$logDir = Join-Path $here "logs\client_tests"
$stdoutLog = Join-Path $logDir "$key.stdout.log"
$stderrLog = Join-Path $logDir "$key.stderr.log"
$ownedTrajectory = Join-Path $evidenceDir "$key.trajectory.csv"
$editor = Join-Path $uePath "Binaries\Win64\UnrealEditor.exe"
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
$mapAsset = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_FlightTest.umap"
$legacyEvidencePath = Join-Path $gameRoot "gates\flight_test.json"

New-Item -ItemType Directory -Force -Path $evidenceDir,$logDir | Out-Null
$legacyMarker = [ordered]@{
    schema_version = 1
    retired = $true
    result = "RETIRED"
    ok = $false
    retired_utc = [DateTime]::UtcNow.ToString("o")
    reason = "Legacy shared flight_test.json could misidentify Pass0Replay as Flight.Smoke. It is non-accepting."
    replacements = @(
        "gates/client_tests/flight_smoke.json",
        "gates/client_tests/input_pass0_replay.json",
        "gates/client_tests/smoke_chaos_lifetime.json"
    )
}
$legacyMarker | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $legacyEvidencePath -Encoding utf8
Remove-Item -LiteralPath $evidencePath,$stdoutLog,$stderrLog,$ownedTrajectory -Force -ErrorAction SilentlyContinue
if (Test-Path -LiteralPath $reportDir) { Remove-Item -LiteralPath $reportDir -Recurse -Force }
New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
if ($definition.trajectory) {
    Remove-Item -LiteralPath $definition.trajectory -Force -ErrorAction SilentlyContinue
}

$requiredInputs = @($requiredTestsPath,$configPath,$snapshotHarness,$buildProvenance,$projectPath,$editor,$testModule,$runtimeModule,
    $diagnosticsModule,$gauntletModule,$gauntletDescriptor,$projectModulesManifest,$gauntletModulesManifest,
    $gameTargetSource,$editorTargetSource,$editorBuildReceipt,
    $mapAsset,$definition.source)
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
    test_source = $null
    map_asset = $null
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
        $prelaunchInputs.test_source = New-FileRow $definition.source
        $prelaunchInputs.map_asset = New-FileRow $mapAsset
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

$args = @("`"$projectPath`"", $Map, "-game", "-unattended", "-nop4", "-nosplash", "-nosound",
    "-stdout", "-FullStdOutLogOutput", "-ExecCmds=`"Automation RunTests $Filter;Quit`"",
    "-ReportExportPath=`"$reportDir`"", "-TestExit=`"Automation Test Queue Empty`"", "-log")
if (-not $Render) { $args += "-NullRHI" } else { $args += @("-windowed", "-ResX=1280", "-ResY=720") }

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
$reportExact = $false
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
        $reportExact = $tests.Count -eq 1 -and $tests[0].path -ceq $Filter
        $reportTerminal = $reportExact -and @("Success", "Fail") -ccontains $tests[0].state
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

if ($definition.trajectory -and (Test-FileFresh $definition.trajectory $startedUtc)) {
    Copy-Item -LiteralPath $definition.trajectory -Destination $ownedTrajectory -Force
}

$logsFresh = (Test-FileFresh $stdoutLog $startedUtc) -and (Test-FileFresh $stderrLog $startedUtc)
$inputsUnchanged = -not $snapshotError -and $missingInputs.Count -eq 0 -and
    (Test-InputSnapshotUnchanged $prelaunchInputs $boundInputPaths)
$evidenceComplete = $processStarted -and -not $timedOut -and $null -ne $exitCode -and
    [string]::IsNullOrWhiteSpace($launchError) -and $reportExact -and $reportTerminal -and
    $reportCountsConsistent -and $logsFresh -and $inputsUnchanged

$trajectoryReady = -not $definition.trajectory -or (Test-FileFresh $ownedTrajectory $startedUtc)
$testPassed = $evidenceComplete -and $exitCode -eq 0 -and $tests.Count -eq 1 -and
    $tests[0].state -ceq "Success" -and $tests[0].errors -eq 0 -and
    [int]$reportObject.failed -eq 0 -and [int]$reportObject.notRun -eq 0 -and $trajectoryReady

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
        context = "client"
        filter = $Filter
        key = $key
        map = $Map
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
    trajectory = New-FileRow $ownedTrajectory
    tests = $tests
}

$evidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $evidencePath -Encoding utf8
if ($Filter -ceq "SeaplaneVR.Input.Pass0Replay") {
    Copy-Item -LiteralPath $evidencePath -Destination (Join-Path $gameRoot "gates\input_replay.json") -Force
}

$state = $(if ($testPassed) { "PASS" } elseif ($evidenceComplete) { "FAIL" } else { "INCOMPLETE" })
Write-Output "CLIENT_TEST_EVIDENCE $state $Filter $evidencePath"
if ($tests.Count -eq 1) {
    Write-Output ("  {0,-8} {1} errors={2} warnings={3}" -f $tests[0].state,$tests[0].path,$tests[0].errors,$tests[0].warnings)
}
if ($launchError) { Write-Output "  $launchError" }
if (-not $evidenceComplete) { exit 3 }
if (-not $testPassed) { exit 1 }
exit 0
