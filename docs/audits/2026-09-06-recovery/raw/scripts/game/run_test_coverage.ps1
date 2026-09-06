# run_test_coverage.ps1 -- build once, run the exact editor/client inventory serially, compose evidence.
param(
    [switch]$SkipBuild,
    [switch]$ValidateOnly,
    [switch]$NoUba,
    [int]$TimeoutSec = 900
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$manifestPath = Join-Path $here "required_tests.json"
$validatorPath = Join-Path $here "test_coverage.py"
$configPath = Join-Path $here "env.json"
$snapshotHarnessPath = Join-Path $here "test_evidence_common.ps1"
$outputPath = Join-Path $gameRoot "gates\test_coverage.json"
$buildProvenancePath = Join-Path $gameRoot "gates\test_build_provenance.json"
$buildInputSnapshotPath = Join-Path $gameRoot "gates\test_build_inputs.pending.json"
$shellExe = (Get-Process -Id $PID).Path
Remove-Item -LiteralPath $outputPath -Force -ErrorAction SilentlyContinue

function Invoke-OwnedScript([string]$ScriptPath, [string[]]$Arguments) {
    $child = Invoke-NativeCapture $shellExe `
        (@("-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", $ScriptPath) + $Arguments)
    foreach ($line in $child.output) { Write-Host "$line" }
    return $child
}

function Resolve-OwnedPath([string]$RelativePath) {
    if ([System.IO.Path]::IsPathRooted($RelativePath)) { throw "Manifest evidence path must be relative: $RelativePath" }
    $resolved = [System.IO.Path]::GetFullPath((Join-Path $gameRoot $RelativePath))
    $prefix = $gameRoot.TrimEnd('\') + '\'
    if (-not $resolved.StartsWith($prefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Manifest evidence path escapes the game root: $RelativePath"
    }
    return $resolved
}

if ($TimeoutSec -lt 30 -or $TimeoutSec -gt 1800) { throw "TimeoutSec must be between 30 and 1800 seconds." }
foreach ($required in @($manifestPath,$validatorPath,$configPath,
        $snapshotHarnessPath,(Join-Path $here "run_editor_tests.ps1"),
        (Join-Path $here "run_flight_test.ps1"))) {
    if (-not (Test-Path -LiteralPath $required -PathType Leaf)) { throw "Required coverage input is missing: $required" }
}
. $snapshotHarnessPath

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
$config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
if (@($config.PSObject.Properties.Name) -notcontains "ue" -or
    @($config.PSObject.Properties.Name) -notcontains "proj" -or
    @($config.PSObject.Properties.Name) -notcontains "python" -or
    -not ($config.ue -is [string]) -or -not [System.IO.Path]::IsPathRooted($config.ue) -or
    -not ($config.proj -is [string]) -or -not [System.IO.Path]::IsPathRooted($config.proj) -or
    -not ($config.python -is [string]) -or [string]::IsNullOrWhiteSpace($config.python)) {
    throw "env.json ue/proj must be absolute strings and python must name an executable"
}
$canonicalProject = [System.IO.Path]::GetFullPath((Join-Path $gameRoot "unreal\SeaplaneVR\SeaplaneVR.uproject"))
if ([System.IO.Path]::GetFullPath($config.proj) -ine $canonicalProject) {
    throw "env.json proj is not the canonical checkout project: $($config.proj)"
}
$pythonCommand = Get-Command -Name $config.python -ErrorAction Stop
$configPython = $pythonCommand.Source
$expectedClients = @(
    [pscustomobject]@{ key = "flight_smoke"; filter = "SeaplaneVR.Flight.Smoke"; evidence = "gates/client_tests/flight_smoke.json" },
    [pscustomobject]@{ key = "input_pass0_replay"; filter = "SeaplaneVR.Input.Pass0Replay"; evidence = "gates/client_tests/input_pass0_replay.json" },
    [pscustomobject]@{ key = "smoke_chaos_lifetime"; filter = "SeaplaneVR.Smoke.ChaosLifetime"; evidence = "gates/client_tests/smoke_chaos_lifetime.json" }
)
$expectedEditorTests = @(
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
if ([int]$manifest.schema_version -ne 1 -or "$($manifest.editor.filter)" -cne "SeaplaneVR" -or
    "$($manifest.editor.evidence)" -cne "gates/editor_tests/editor.json" -or
    @($manifest.editor.tests).Count -ne 27 -or @($manifest.clients).Count -ne 3) {
    throw "required_tests.json does not contain the exact P1.A1 26-editor/3-legacy-client automated contract"
}
for ($index = 0; $index -lt $expectedEditorTests.Count; $index++) {
    if ("$($manifest.editor.tests[$index].name)" -cne $expectedEditorTests[$index]) {
        throw "required_tests.json editor test contract is not exact at index $index"
    }
}
foreach ($expectedClient in $expectedClients) {
    $matches = @($manifest.clients | Where-Object {
        $_.key -ceq $expectedClient.key -and $_.filter -ceq $expectedClient.filter -and
        $_.evidence -ceq $expectedClient.evidence -and $_.map -ceq "/Game/SeaplaneVR/Maps/L_FlightTest"
    })
    if ($matches.Count -ne 1) { throw "required_tests.json client contract is not exact for $($expectedClient.key)" }
}

if (-not $ValidateOnly) {
    $provenanceCheck = Invoke-NativeCapture $configPython @($validatorPath, "--game-root", $gameRoot,
        "--manifest", $manifestPath, "--validate-build-provenance")
    $provenanceCheckOutput = $provenanceCheck.output
    $provenanceCheckExit = $provenanceCheck.exit_code
    if ($provenanceCheckExit -eq 2) {
        throw "required_tests.json or build-provenance configuration is invalid: $($provenanceCheckOutput -join '; ')"
    }
    $provenanceCurrent = $provenanceCheckExit -eq 0

    # Deletion targets are fixed code constants. Never trust a manifest path for a destructive
    # operation before the strict Python manifest validator has had a chance to reject it.
    $ownedEvidence = @("gates/editor_tests/editor.json") + @($expectedClients | ForEach-Object { $_.evidence })
    foreach ($relativePath in $ownedEvidence) {
        Remove-Item -LiteralPath (Resolve-OwnedPath $relativePath) -Force -ErrorAction SilentlyContinue
    }
    $buildReady = $false
    if (-not $SkipBuild) {
        $engineRoot = Split-Path "$($config.ue)" -Parent
        $buildArguments = @("-EngineRoot", $engineRoot)
        if ($NoUba) { $buildArguments += "-NoUba" }
        $buildMode = "clean"
        $buildExit = 3
        $stampExit = 3
        Remove-Item -LiteralPath $buildInputSnapshotPath -Force -ErrorAction SilentlyContinue
        try {
            $snapshot = Invoke-NativeCapture $configPython @($validatorPath, "--game-root", $gameRoot,
                "--manifest", $manifestPath, "--write-build-input-snapshot",
                "--prebuild-snapshot", $buildInputSnapshotPath)
            foreach ($line in $snapshot.output) { Write-Output "$line" }
            if ($snapshot.exit_code -eq 0) {
                # Revalidate the old stamp against the just-snapshotted bytes. If anything changed
                # since the initial preflight, force a clean build before trusting new products.
                $atBuildCheck = Invoke-NativeCapture $configPython @($validatorPath, "--game-root", $gameRoot,
                    "--manifest", $manifestPath, "--validate-build-provenance")
                if ($atBuildCheck.exit_code -eq 0) {
                    $buildMode = "incremental"
                } else {
                    $buildArguments += "-Clean"
                    $buildMode = "clean"
                }
                if ($atBuildCheck.exit_code -eq 2) {
                    foreach ($line in $atBuildCheck.output) { Write-Output "$line" }
                    $stampExit = 2
                } else {
                    Remove-Item -LiteralPath $buildProvenancePath -Force -ErrorAction SilentlyContinue
                    $build = Invoke-OwnedScript (Join-Path $gameRoot "unreal\SeaplaneVR\BuildScripts\BuildEditor.ps1") `
                        $buildArguments
                    $buildExit = $build.exit_code
                    if ($build.exit_code -eq 0) {
                        $stamp = Invoke-NativeCapture $configPython @($validatorPath, "--game-root", $gameRoot,
                            "--manifest", $manifestPath, "--write-build-provenance",
                            "--prebuild-snapshot", $buildInputSnapshotPath)
                        $stampExit = $stamp.exit_code
                        foreach ($line in $stamp.output) { Write-Output "$line" }
                    }
                }
            } else {
                $stampExit = $snapshot.exit_code
            }
        } finally {
            Remove-Item -LiteralPath $buildInputSnapshotPath -Force -ErrorAction SilentlyContinue
        }
        $buildReady = $buildExit -eq 0 -and $stampExit -eq 0
        Write-Output "TEST_COVERAGE_BUILD exit=$buildExit mode=$buildMode provenance_exit=$stampExit"
    } else {
        $buildReady = $provenanceCurrent
        Write-Output "TEST_COVERAGE_BUILD exit=$(if ($buildReady) { 0 } else { 3 }) mode=skip provenance_exit=$provenanceCheckExit"
    }

    if ($buildReady) {
        $editorRun = Invoke-OwnedScript (Join-Path $here "run_editor_tests.ps1") `
            @("-Filter", "SeaplaneVR", "-TimeoutSec", "$TimeoutSec")
        Write-Output "TEST_COVERAGE_EDITOR exit=$($editorRun.exit_code)"

        foreach ($client in $expectedClients) {
            $clientRun = Invoke-OwnedScript (Join-Path $here "run_flight_test.ps1") `
                @("-Filter", "$($client.filter)", "-Map", "/Game/SeaplaneVR/Maps/L_FlightTest", "-TimeoutSec", "$TimeoutSec")
            Write-Output "TEST_COVERAGE_CLIENT $($client.key) exit=$($clientRun.exit_code)"
        }
    } else {
        Write-Output "TEST_COVERAGE_RUNS_SKIPPED build failed"
    }
}

$validatorStartedUtc = [DateTime]::UtcNow
Remove-Item -LiteralPath $outputPath -Force -ErrorAction SilentlyContinue
$validator = Invoke-NativeCapture $configPython @($validatorPath, "--game-root", $gameRoot,
    "--manifest", $manifestPath, "--out", $outputPath)
$validatorOutput = $validator.output
$validatorExit = $validator.exit_code
foreach ($line in $validatorOutput) { Write-Output "$line" }
$markerValid = $false
if (Test-Path -LiteralPath $outputPath -PathType Leaf) {
    $outputItem = Get-Item -LiteralPath $outputPath
    $outputHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $outputPath).Hash.ToLowerInvariant()
    $expectedMarker = "TEST_COVERAGE_EVIDENCE $outputPath $outputHash"
    $markerMatches = @($validatorOutput | ForEach-Object { "$_" } | Where-Object { $_ -ceq $expectedMarker })
    $markerValid = $outputItem.LastWriteTimeUtc -ge $validatorStartedUtc -and $markerMatches.Count -eq 1
}
if ($validatorExit -in @(0, 1) -and -not $markerValid) {
    Remove-Item -LiteralPath $outputPath -Force -ErrorAction SilentlyContinue
    Write-Output "TEST_COVERAGE_COMPOSITE invalid fresh path/hash marker"
    $validatorExit = 2
}
Write-Output "TEST_COVERAGE_COMPOSITE exit=$validatorExit path=$outputPath"
exit $validatorExit
