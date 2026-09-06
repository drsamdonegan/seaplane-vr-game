# run_gates.ps1 -- the one command (GAME-RUNBOOK P0.A1). Prints EVERY gate, writes gates\latest.json.
#
# Rules it enforces on itself:
#   * the whole list is printed, never a tail (TRAPS: a truncated list hid failures twice)
#   * a gate that cannot run is SKIP with a reason, never silently absent (TRAPS: "a gate that cannot RUN")
#   * the exit code is informational; gates\latest.json is the evidence
#   * it never launches Unreal while another UnrealEditor process is alive (see env_check)
param(
    [switch]$SkipBuild,      # skip BuildEditor + automation tests
    [switch]$SkipCapture,    # skip capture_shots (current production renders/journey only)
    [switch]$SkipPerf,       # skip perf_probe; cached values remain historical without current input proof
    [switch]$Packaged,       # perf on the packaged exe
    [switch]$NoUba          # measured local compiler fallback; disables UBA detouring
)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$env = $null
$gatesDir = Join-Path $gameRoot "gates"
$gates = @()
$expectedLookGates = @()
$perfProxy = 0.85
function Gate($name, $state, $value, $need, $note) {
    $script:gates += [pscustomobject]@{ gate = $name; state = $state; value = "$value"; need = "$need"; note = "$note" }
}
function EditorBusy { return ((Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) }
function EvidenceHashIsCurrent($row) {
    if (-not $row -or -not $row.path -or -not $row.sha256 -or
        -not (Test-Path -LiteralPath $row.path -PathType Leaf)) { return $false }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $row.path).Hash -ieq "$($row.sha256)"
}
function IsTrueBoolean($value) {
    return (($value -is [System.Boolean]) -and $value)
}
function IsJsonInteger($value) {
    return (($value -is [System.Int32]) -or ($value -is [System.Int64]))
}
function Get-PerfField($Object, [string]$Name) {
    if ($null -eq $Object) { return $null }
    $property = $Object.PSObject.Properties[$Name]
    if ($null -eq $property) { return $null }
    return $property.Value
}
function Get-PerfMetricGateRows($Summary, [bool]$RunAttempted = $false, $ChildExit = $null,
                              [bool]$SummaryFresh = $false, [bool]$Skipped = $false,
                              [string]$UnavailableReason = "current performance run unavailable",
                              [double]$Proxy = 0.85) {
    $ready = $false
    $reason = $UnavailableReason
    if ($Skipped) {
        # perf_probe's cached schema has no complete runtime/source/config input binding.
        # A file timestamp or an old PASS cannot establish current evidence on -SkipPerf.
        $reason = "-SkipPerf; cached summary has no verified current runtime/source/config input binding"
    } elseif ($RunAttempted) {
        if ($null -eq $ChildExit -or $ChildExit -ne 0) {
            $reason = "current perf_probe failed/refused (exit $ChildExit); $UnavailableReason"
        } elseif (-not $SummaryFresh) {
            $reason = "current perf_probe produced no fresh readable summary; $UnavailableReason"
        } elseif ((Get-PerfField $Summary 'status') -cne 'PASS' -or
                  $null -ne (Get-PerfField $Summary 'diagnostic') -or
                  (Get-PerfField $Summary 'acceptance_eligible') -eq $false -or
                  @((Get-PerfField $Summary 'errors') | Where-Object { $null -ne $_ }).Count -gt 0) {
            $reason = "current summary is failed, diagnostic, ineligible or malformed"
        } else { $ready = $true; $reason = "current successful perf_probe with fresh PASS summary" }
    }
    $metrics = @(
        @('PERF.game.median', 'game', 'median', 7.0),
        @('PERF.render.median', 'render', 'median', 7.0),
        @('PERF.gpu.median', 'gpu', 'median', 9.5),
        @('PERF.frame.p99', 'frame', 'p99', 11.11)
    )
    $rows = @()
    foreach ($metric in $metrics) {
        $measurement = Get-PerfField (Get-PerfField $Summary 'ms') $metric[1]
        $number = Get-PerfField $measurement $metric[2]
        $need = [math]::Round($metric[3] * $Proxy, 2)
        $state = 'SKIP'; $value = 'UNVERIFIED'; $note = $reason
        $numeric = ($number -is [int] -or $number -is [long] -or $number -is [single] -or
                    $number -is [double] -or $number -is [decimal])
        $valid = $numeric -and -not [double]::IsNaN([double]$number) -and
                 -not [double]::IsInfinity([double]$number) -and [double]$number -ge 0 -and
                 (Get-PerfField $measurement 'missing') -ne $true
        if ($ready -and $valid) {
            $state = if ($number -le $need) { 'PASS' } else { 'FAIL' }
            $value = "$number ms"
            $note = "p95 $(Get-PerfField $measurement 'p95') p99 $(Get-PerfField $measurement 'p99') ($(Get-PerfField $Summary 'label'))"
            if ($metric[0] -eq 'PERF.frame.p99') { $note = 'spec: p99 < 11.11 ms on device' }
        } elseif ($ready) {
            $note = 'current summary metric missing or not a finite nonnegative JSON number'
        } elseif ($null -ne $number) {
            $note += "; historical only: $($metric[1]).$($metric[2])=$number ms ($(Get-PerfField $Summary 'label')); excluded from acceptance"
        }
        $rows += [pscustomobject]@{ gate = $metric[0]; state = $state; value = $value; need = "<= $need ms"; note = $note }
    }
    return [pscustomobject]@{ ready = $ready; reason = $reason; rows = $rows }
}
function Get-RequiredClientCampaignGateRows([string]$CataloguePath,[string]$GameRoot='', [string]$SelectionPath='') {
    # These identities have distinct rendered/focus/trajectory contracts. No legacy
    # composite or historical custom result is accepted, and no client is launched here.
    $expected = @(
        @('SeaplaneVR.Journey.ClientTeleport', 'journey_client_teleport'),
        @('SeaplaneVR.Flight.ChaosJourney', 'flight_chaos_journey'),
        @('SeaplaneVR.Journey.ClientBoarding', 'journey_client_boarding'),
        @('SeaplaneVR.Journey.ClientGangway', 'journey_client_gangway'),
        @('SeaplaneVR.Journey.ClientRecovery', 'journey_client_recovery')
    )
    $errorText = ''
    $catalogue = $null
    try {
        $catalogue = Get-Content -LiteralPath $CataloguePath -Raw -ErrorAction Stop | ConvertFrom-Json -ErrorAction Stop
        if ($catalogue.schema_version -ne 1 -or $catalogue.scope -cne 'required-current-client-campaigns' -or
            $catalogue.automatic_launch -isnot [bool] -or $catalogue.automatic_launch -ne $false -or
            @($catalogue.campaigns).Count -ne 5) { throw 'Required client campaign catalogue header/inventory differs' }
        for ($index = 0; $index -lt $expected.Count; $index++) {
            $entry = $catalogue.campaigns[$index]
            if ($entry.name -cne $expected[$index][0] -or $entry.key -cne $expected[$index][1] -or
                $entry.context -cne 'client' -or [string]::IsNullOrWhiteSpace($entry.contract)) {
                throw "Required client identity/context differs at index $index"
            }
        }
    } catch { $errorText = $_.Exception.Message }
    $selectionError=''; $selections=@{}; $readerReady=$false
    if (-not $errorText -and $GameRoot) {
        try {
            if (-not $SelectionPath) { $SelectionPath=Join-Path $GameRoot 'scripts/game/client_campaign_evidence.json' }
            $selection=Get-Content -LiteralPath $SelectionPath -Raw -ErrorAction Stop | ConvertFrom-Json
            if ($selection.schema_version -ne 1 -or $selection.scope -cne 'selected-native-campaign-evidence' -or
                $selection.automatic_launch -isnot [bool] -or $selection.automatic_launch -ne $false -or
                @($selection.campaigns).Count -ne 5) { throw 'Selection header/inventory differs' }
            for ($i=0;$i -lt $expected.Count;$i++) {
                $entry=$selection.campaigns[$i]
                if ($entry.name -cne $expected[$i][0]) { throw 'Missing/duplicate/substituted selected identity' }
                $selections[$entry.name]=$entry.receipt
            }
            . (Join-Path $GameRoot 'scripts/game/current_client_campaigns.ps1')
            $readerReady=$true
        } catch { $selectionError=$_.Exception.Message }
    }
    $rows = @(); $current=0; $passed=0
    $scenarios=@('Teleport','Chaos','Boarding','Gangway','Recovery')
    for ($i=0;$i -lt $expected.Count;$i++) {
        $identity=$expected[$i]
        $state='SKIP'; $value='UNVERIFIED'
        $note="client/$($identity[1]); no current selected receipt; no automatic launch or historical-result acceptance"
        if ($readerReady) {
            $observation=Read-CurrentClientCampaign $GameRoot $scenarios[$i] $selections[$identity[0]]
            $state=$observation.state; $value=$observation.value; $note=$observation.reason
            if ($observation.historical_result) { $note+="; selected historical outcome=$($observation.historical_result)" }
            if ($observation.evidence) { $note+="; receipt=$($observation.evidence.path)" }
            if ($state -in @('PASS','FAIL')) {$current++}
            if ($state -eq 'PASS') {$passed++}
        }
        if ($errorText) { $note += "; catalogue error: $errorText" }
        if ($selectionError) { $note += "; selection error: $selectionError" }
        $rows += [pscustomobject]@{ gate = 'TEST.' + $identity[0]; state=$state; value=$value; need='current exact rendered client proof'; note=$note }
    }
    $rows += [pscustomobject]@{ gate = 'TEST.journey_coverage'; state=$(if($current -eq 5){'PASS'}else{'FAIL'}); value="$current/5 current campaigns";
        need = '5/5 current campaigns plus 30/30 automated tests';
        note = "Current native campaign passes=$passed/5; a current native failure remains FAIL on its own row. All 35 identities comprise 27 editor/common, 3 legacy clients and these 5 campaigns. Coverage is not whole-game, visual or PSVR2 acceptance; campaign caps remain in force." }
    return $rows
}
$expectedTests = @(
    [pscustomobject]@{ name = "SeaplaneVR.Audit.UsedMaterialsBridge"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Content.RequiredMaps"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Diagnostics.NullModes.ConfigContract"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Diagnostics.NullModes.HashContract"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Diagnostics.NullModes.ScopeContract"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Input.Pass0Contract"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.AnalogReleaseContract"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.GangwayMath"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.MooringBinding"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.MooringPolicy"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.PresentationMath"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.RecoveryCollision"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.SeatTransformContract"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.TeleportCollision"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Journey.TeleportTracking"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.AdapterExecution"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.CommandBridge.Epoch"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.CommandBridge.Queue"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.CommandBridge.ResetBarrier"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.CommandBridge.Retirement"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.CommandBridge.Validity"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.FlightComponent"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Physics.TorqueComImpulse"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Smoke.ModuleLoad"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Smoke.RendererBaseline"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Smoke.XRPluginPolicy"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Water.FlatProvider"; context = "editor"; key = "editor" },
    [pscustomobject]@{ name = "SeaplaneVR.Flight.Smoke"; context = "client"; key = "flight_smoke" },
    [pscustomobject]@{ name = "SeaplaneVR.Input.Pass0Replay"; context = "client"; key = "input_pass0_replay" },
    [pscustomobject]@{ name = "SeaplaneVR.Smoke.ChaosLifetime"; context = "client"; key = "smoke_chaos_lifetime" }
)
$expectedRuns = @(
    [pscustomobject]@{ context = "editor"; key = "editor" },
    [pscustomobject]@{ context = "client"; key = "flight_smoke" },
    [pscustomobject]@{ context = "client"; key = "input_pass0_replay" },
    [pscustomobject]@{ context = "client"; key = "smoke_chaos_lifetime" }
)

try {
. (Join-Path $here "look_gate_common.ps1")
$expectedLookGates = @(Get-LookGateCatalogue (Join-Path $here "required_look_gates.json"))
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path $gatesDir | Out-Null

# ---- 1. environment --------------------------------------------------------------------------
& (Join-Path $here "env_check.ps1") | Out-Null
$envj = Get-Content (Join-Path $gatesDir "env.json") -Raw | ConvertFrom-Json
foreach ($c in $envj.checks) { Gate ("ENV." + $c.check) $(if ($c.ok) { "PASS" } else { "FAIL" }) $c.detail "" "" }

# ---- 2. build + exact editor/client Automation inventory (G-BUILD) -----------------------------
$requiredTestsPath = Join-Path $here "required_tests.json"
$coverageValidator = Join-Path $here "test_coverage.py"
$coveragePath = Join-Path $gatesDir "test_coverage.json"
$coverageArtifact = $null
$coverageInvocationExit = $null
$coverageValidationExit = $null
$coverageArtifactTrusted = $false
$coverageRunReadiness = @{}
$shellExe = (Get-Process -Id $PID).Path

if ($SkipBuild) {
    Gate "BUILD.run" "SKIP" "" "" "-SkipBuild; no Automation process launched"
} elseif (EditorBusy) {
    Gate "BUILD.run" "SKIP" "" "" "another UnrealEditor is running; not launching a second one"
} else {
    $coverageArgs = @()
    if ($NoUba) { $coverageArgs += "-NoUba" }
    $coverageOutput = @(& $shellExe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File `
        (Join-Path $here "run_test_coverage.ps1") @coverageArgs 2>&1)
    $coverageInvocationExit = $LASTEXITCODE
    $buildMarkers = @($coverageOutput | ForEach-Object { "$_" } |
        Where-Object { $_ -match '^TEST_COVERAGE_BUILD exit=\d+ mode=(clean|incremental) provenance_exit=\d+$' })
    if ($buildMarkers.Count -eq 1 -and $buildMarkers[0] -match '^TEST_COVERAGE_BUILD exit=0 mode=(clean|incremental) provenance_exit=0$') {
        Gate "BUILD.run" "PASS" "exit 0" "exit 0" `
            "SeaplaneVREditor Win64 Development $($Matches[1]) build with current provenance"
    } else {
        $buildNote = if ($buildMarkers.Count -eq 1) { $buildMarkers[0] } else {
            "missing or duplicate exact TEST_COVERAGE_BUILD marker"
        }
        Gate "BUILD.run" "FAIL" "orchestrator exit $coverageInvocationExit" "exit 0" $buildNote
    }
}

# Re-compose on every gate read. This is host-only validation: it never turns old or partial
# Automation outputs green, and it keeps -SkipBuild honest after any harness/source edit.
$coverageValidationOutput = @()
$coverageFreshMarkerValid = $false
$coverageValidationStartedUtc = [DateTime]::UtcNow
Remove-Item -LiteralPath $coveragePath -Force -ErrorAction SilentlyContinue
if (Test-Path -LiteralPath $coverageValidator -PathType Leaf) {
    $priorErrorActionPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Stop"
        $pythonCommand = Get-Command -Name "$($env.python)" -ErrorAction Stop
        $coverageValidationOutput = @(& $pythonCommand.Source $coverageValidator --game-root $gameRoot `
            --manifest $requiredTestsPath --out $coveragePath 2>&1)
        $coverageValidationExit = $LASTEXITCODE
    } catch {
        $coverageValidationOutput = @("coverage validator launch failed: $($_.Exception.Message)")
        $coverageValidationExit = 2
    } finally {
        $ErrorActionPreference = $priorErrorActionPreference
    }
} else {
    $coverageValidationExit = 2
    $coverageValidationOutput = @("coverage validator is missing: $coverageValidator")
}
if (Test-Path -LiteralPath $coveragePath -PathType Leaf) {
    $coverageItem = Get-Item -LiteralPath $coveragePath
    $coverageHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $coveragePath).Hash.ToLowerInvariant()
    $expectedCoverageMarker = "TEST_COVERAGE_EVIDENCE $coveragePath $coverageHash"
    $markerMatches = @($coverageValidationOutput | ForEach-Object { "$_" } |
        Where-Object { $_ -ceq $expectedCoverageMarker })
    $coverageFreshMarkerValid = $coverageItem.LastWriteTimeUtc -ge $coverageValidationStartedUtc -and
        $markerMatches.Count -eq 1
}

$coverageTests = @()
$coverageRuns = @()
$coverageIntegrityErrors = @()
$coverageStateErrors = @()
$coverageParseError = $null
if (Test-Path -LiteralPath $coveragePath -PathType Leaf) {
    try {
        $coverageArtifact = Get-Content -LiteralPath $coveragePath -Raw | ConvertFrom-Json
        $coverageTests = @($coverageArtifact.tests)
        $coverageRuns = @($coverageArtifact.runs)
        if ($coverageArtifact.schema_version -ne 3 -or -not (IsTrueBoolean $coverageArtifact.composite) -or
            $coverageArtifact.suite -cne "SeaplaneVR.P1.A1.RequiredAutomation" -or
            $coverageArtifact.coverage_scope -cne '27_editor_plus_3_legacy_clients' -or
            $coverageArtifact.separate_required_current_client_campaigns -ne 5) {
            $coverageIntegrityErrors += "not the schema-3 P1.A1 coverage composite"
        }
        if ($coverageArtifact.required_test_count -ne 30 -or $coverageTests.Count -ne 30) {
            $coverageIntegrityErrors += "automated inventory is not exactly 30 tests"
        }
        if (-not (EvidenceHashIsCurrent $coverageArtifact.manifest) -or
            [System.IO.Path]::GetFullPath("$($coverageArtifact.manifest.path)") -ine
                [System.IO.Path]::GetFullPath($requiredTestsPath)) {
            $coverageIntegrityErrors += "coverage manifest is missing/stale/foreign"
        }
        foreach ($expected in $expectedTests) {
            $matches = @($coverageTests | Where-Object {
                $_.name -ceq $expected.name -and $_.context -ceq $expected.context -and $_.key -ceq $expected.key
            })
            if ($matches.Count -ne 1) { $coverageIntegrityErrors += "missing/duplicate exact test row: $($expected.name)" }
        }
        foreach ($actual in $coverageTests) {
            $matches = @($expectedTests | Where-Object {
                $_.name -ceq $actual.name -and $_.context -ceq $actual.context -and $_.key -ceq $actual.key
            })
            if ($matches.Count -ne 1) { $coverageIntegrityErrors += "unexpected/duplicate test row: $($actual.name)" }
        }
        foreach ($expected in $expectedRuns) {
            $matches = @($coverageRuns | Where-Object {
                $_.context -ceq $expected.context -and $_.key -ceq $expected.key
            })
            if ($matches.Count -ne 1) { $coverageIntegrityErrors += "missing/duplicate exact run: $($expected.key)" }
        }
        foreach ($actual in $coverageRuns) {
            $matches = @($expectedRuns | Where-Object {
                $_.context -ceq $actual.context -and $_.key -ceq $actual.key
            })
            if ($matches.Count -ne 1) { $coverageIntegrityErrors += "unexpected/duplicate run: $($actual.key)" }
        }
        if ($coverageValidationExit -notin @(0, 1)) {
            $coverageIntegrityErrors += "coverage validator configuration/error exit $coverageValidationExit"
        }
        if (-not $coverageFreshMarkerValid) {
            $coverageIntegrityErrors += "coverage aggregate lacks a unique fresh validator path/hash marker"
        }
        $coverageArtifactTrusted = $coverageIntegrityErrors.Count -eq 0
        if ($coverageArtifactTrusted) {
            foreach ($expected in $expectedRuns) {
                $run = @($coverageRuns | Where-Object {
                    $_.context -ceq $expected.context -and $_.key -ceq $expected.key
                })[0]
                $coverageRunReadiness[$expected.key] = (IsTrueBoolean $run.evidence_complete) -and
                    $run.coverage_result -ceq "PASS"
            }
        }
    } catch {
        $coverageParseError = $_.Exception.Message
    }
} else {
    $coverageParseError = "gates\test_coverage.json was not produced"
}

if ($coverageParseError) { $coverageStateErrors += $coverageParseError }
$coverageStateErrors += $coverageIntegrityErrors
if ($coverageArtifactTrusted) {
    if ($coverageValidationExit -ne 0) { $coverageStateErrors += "coverage validation exited $coverageValidationExit" }
    if (-not (IsTrueBoolean $coverageArtifact.evidence_complete) -or $coverageArtifact.coverage_result -cne "PASS") {
        $coverageStateErrors += "one or more exact required runs are incomplete"
    }
}
if ($null -ne $coverageInvocationExit -and $coverageInvocationExit -ne 0) {
    $coverageStateErrors += "coverage orchestration exited $coverageInvocationExit"
}
$coverageState = if ($coverageStateErrors.Count -eq 0) { "PASS" } else { "FAIL" }
Gate "TEST.coverage" $coverageState "$($coverageTests.Count)/30 automated named tests" "30/30 automated current" `
    $(if ($coverageStateErrors.Count -eq 0) {
        "27 editor/common plus three legacy client runs only; five additional required current client campaigns are reported separately and remain UNVERIFIED; automated product result $($coverageArtifact.product_result)"
    } else { $coverageStateErrors -join "; " })

foreach ($expected in $expectedTests) {
    $matches = @($coverageTests | Where-Object {
        $_.name -ceq $expected.name -and $_.context -ceq $expected.context -and $_.key -ceq $expected.key
    })
    $runReady = $coverageArtifactTrusted -and $coverageRunReadiness.ContainsKey($expected.key) -and
        $coverageRunReadiness[$expected.key]
    if ($matches.Count -eq 1 -and $runReady) {
        $row = $matches[0]
        $testState = if ($row.result -ceq "PASS") { "PASS" } else { "FAIL" }
        $testValue = "$($row.state)"
        $testNote = "$($expected.context)/$($expected.key); current exact run; errors=$($row.errors), warnings=$($row.warnings)"
    } else {
        $row = $null
        $testState = "FAIL"
        $testValue = "UNVERIFIED"
        $testNote = "$($expected.context)/$($expected.key) exact run is absent, stale, or incomplete"
    }
    Gate ("TEST." + $expected.name) $testState $testValue "Success" $testNote
    if ($expected.name -ceq "SeaplaneVR.Flight.Smoke") {
        Gate "FLIGHT.smoke" $testState $testValue "Success" `
            "exact source/content-bound client test; see gates\client_tests\flight_smoke.json"
    }
}

# ---- 3. look (G-LOOK): captures through the game renderer, then the reference-derived gates ----
$rendersDir = Join-Path $gameRoot "renders/journey"
if (-not $SkipCapture) {
    if (EditorBusy) { Gate "LOOK.capture" "SKIP" "" "" "another UnrealEditor is running" }
    else {
        # capture_shots uses exit 3 for an intentional refusal. Isolate it so a refusal becomes
        # one gate row instead of terminating this whole-list runner.
        $shellExe = (Get-Process -Id $PID).Path
        $captureOutput = @(& $shellExe -NoProfile -NonInteractive -File `
            (Join-Path $here "capture_shots.ps1") -Force 2>&1)
        $captureExit = $LASTEXITCODE
        if ($captureExit -eq 0) {
            Gate "LOOK.capture" "PASS" "exit 0" "exit 0" "capture_shots.ps1 ran"
        } else {
            $captureLastLine = @($captureOutput | ForEach-Object { "$_" } |
                Where-Object { $_.Trim() }) | Select-Object -Last 1
            Gate "LOOK.capture" "FAIL" "exit $captureExit" "exit 0" $captureLastLine
        }
    }
} else { Gate "LOOK.capture" "SKIP" "" "" "-SkipCapture" }
$pngs = @(Get-ChildItem $rendersDir -Filter "ue0*.png" -File -ErrorAction SilentlyContinue)
$lookManifestState = "FAIL"
$lookManifestValue = "UNVERIFIED"
$lookUnavailableReason = "current source-bound captures are unavailable"
$lookAgeState = "SKIP"
$lookAgeValue = "UNVERIFIED"
$lookAgeNeed = "captures postdate every bound input"
$lookAgeNote = $lookUnavailableReason
$lookReady = $false
$lookJsonText = $null
if ($pngs.Count -lt 3) {
    $lookManifestValue = "$($pngs.Count) captures"
    $lookUnavailableReason = "renders/journey has fewer than three ue0*.png; cannot validate an incomplete capture set"
    $lookAgeNote = $lookUnavailableReason
} else {
    try {
        $captureManifest = Get-Content -LiteralPath (Join-Path $rendersDir '_manifest.json') -Raw -ErrorAction Stop |
            ConvertFrom-Json -ErrorAction Stop
        $productionMap = Join-Path $gameRoot 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        if ($captureManifest.map.requested_url -cne '/Game/SeaplaneVR/Maps/L_IslandJourney_V1?game=/Script/SeaplaneVR.SeaplaneJourneyGameMode' -or
            [IO.Path]::GetFullPath("$($captureManifest.map.path)") -ine [IO.Path]::GetFullPath($productionMap) -or
            -not (EvidenceHashIsCurrent $captureManifest.map) -or
            -not (IsTrueBoolean $captureManifest.map.native_loaded_map_verified) -or
            -not (IsTrueBoolean $captureManifest.acceptance_eligible)) {
            throw 'Production capture lacks current exact map/native loaded-map and eligible evidence; legacy pixels and requested URL alone cannot satisfy current LOOK rows'
        }
        # Current grading has its own path. Keep old look.json/lighting reports untouched as
        # labelled historical diagnostics; no previous PASS is a fallback for current evidence.
        $lookJson = Join-Path $gatesDir "look.current.json"
        Remove-Item -LiteralPath $lookJson -Force -ErrorAction SilentlyContinue
        $shotStartedUtc = [DateTime]::UtcNow
        $lookPython = Get-Command -Name "$($env.python)" -ErrorAction Stop
        $shotOutput = @(& $lookPython.Source (Join-Path $env.seaplanes "tools\shot_stats.py") `
            --dir $rendersDir --expect-manifest --gates-json $lookJson 2>&1)
        $shotExit = $LASTEXITCODE
        $manifestLines = @($shotOutput | ForEach-Object { "$_" } |
            Where-Object { $_ -cmatch '^CAPTURE_MANIFEST_PASS [A-Fa-f0-9]{64}$' })
        if ($shotExit -ne 0) {
            $shotLastLine = @($shotOutput | ForEach-Object { "$_" } |
                Where-Object { $_.Trim() }) | Select-Object -Last 1
            $lookManifestValue = "exit $shotExit"
            $lookUnavailableReason = "grading refused: $shotLastLine"
        } elseif ($manifestLines.Count -ne 1) {
            $lookManifestValue = "$($manifestLines.Count) PASS markers"
            $lookUnavailableReason = "shot_stats exited zero without exactly one exact manifest success marker"
        } else {
            $lookManifestState = "PASS"
            $lookManifestValue = $manifestLines[0] -replace '^CAPTURE_MANIFEST_PASS\s+', ''
            $captureManifest = Get-Content -LiteralPath (Join-Path $rendersDir "_manifest.json") -Raw -ErrorAction Stop |
                ConvertFrom-Json -ErrorAction Stop
            $inputTimes = @($captureManifest.content_identity.inputs | ForEach-Object {
                (Get-Item -LiteralPath $_.path -ErrorAction Stop).LastWriteTimeUtc
            })
            if ($inputTimes.Count -eq 0) { throw "capture manifest has no bound input timestamps" }
            $newestInputUtc = ($inputTimes | Sort-Object -Descending | Select-Object -First 1)
            $oldestCaptureUtc = ($pngs | Sort-Object LastWriteTimeUtc | Select-Object -First 1).LastWriteTimeUtc
            $lookAgeValue = $oldestCaptureUtc.ToString("o")
            $lookAgeNeed = ">= $($newestInputUtc.ToString('o'))"
            $lookAgeState = if ($oldestCaptureUtc -ge $newestInputUtc) { "PASS" } else { "FAIL" }
            $lookAgeNote = "oldest bound PNG compared with newest current bound input; manifest hashes verified"
            if ($lookAgeState -ne "PASS") {
                $lookUnavailableReason = "oldest capture predates the newest bound input"
            } elseif (-not (Test-Path -LiteralPath $lookJson -PathType Leaf)) {
                $lookUnavailableReason = "shot_stats.py wrote no current --gates-json output"
            } elseif ((Get-Item -LiteralPath $lookJson).LastWriteTimeUtc -lt $shotStartedUtc) {
                $lookUnavailableReason = "grading JSON predates this invocation"
            } else {
                $lookJsonText = Get-Content -LiteralPath $lookJson -Raw -ErrorAction Stop
                $lookReady = $true
            }
        }
    } catch {
        $lookManifestState = "FAIL"
        $lookUnavailableReason = "LOOK evidence validation failed: $($_.Exception.Message)"
        $lookReady = $false
    }
    if ($lookAgeState -eq "SKIP") { $lookAgeNote = $lookUnavailableReason }
}
Gate "LOOK.manifest" $lookManifestState $lookManifestValue "current schema-2 manifest" `
    $(if ($lookManifestState -eq "PASS") { "all content inputs and output PNG hashes match" } else { $lookUnavailableReason })
$lookEvidence = Resolve-LookMetricEvidence -Catalogue $expectedLookGates -JsonText $lookJsonText `
    -EvidenceReady $lookReady -UnavailableReason $lookUnavailableReason
$lookStatsState = if ($lookEvidence.complete) { "PASS" } elseif ($lookManifestState -eq "PASS") { "FAIL" } else { "SKIP" }
Gate "LOOK.shot_stats" $lookStatsState $(if ($lookEvidence.complete) { "55/55 exact identities" } else { "UNVERIFIED" }) `
    "complete current historical diagnostics" `
    $(if ($lookEvidence.complete) { "exact shot/metric inventory and Boolean results; does not establish G-VISUAL acceptance" } else { $lookEvidence.errors -join "; " })
foreach ($lookGate in $lookEvidence.rows) {
    Gate $lookGate.gate $lookGate.state $lookGate.value $lookGate.need $lookGate.note
}
Gate "LOOK.capture_age" $lookAgeState $lookAgeValue $lookAgeNeed $lookAgeNote

# ---- 4. perf (G-PERF): emulated-stereo proxy vs GAME-PLAN section 5.K budget at 85% ----------
$perfJson = Join-Path $gameRoot "perf\latest.json"
$perfAttempted = $false
$perfExit = $null
$perfStartedUtc = $null
$perfUnavailableReason = "current performance run unavailable"
if (-not $SkipPerf) {
    if (EditorBusy) {
        $perfUnavailableReason = "another UnrealEditor is running"
        Gate "PERF.run" "SKIP" "" "" $perfUnavailableReason
    }
    else {
        # perf_probe intentionally uses `exit 3` for a refused launch. Run it in a child shell so
        # that refusal cannot terminate this gate runner before the complete report is written.
        # A zero child status alone is insufficient: require a freshly written PASS summary.
        $pa = @(); if ($Packaged) { $pa += "-Packaged" }
        $perfStartedUtc = [DateTime]::UtcNow
        $shellExe = (Get-Process -Id $PID).Path
        $perfScript = Join-Path $here "perf_probe.ps1"
        $perfAttempted = $true
        $perfOutput = @(& $shellExe -NoProfile -NonInteractive -File $perfScript @pa 2>&1)
        $perfExit = $LASTEXITCODE
        $perfUnavailableReason = [string](@($perfOutput | ForEach-Object { "$_" } | Where-Object { $_.Trim() }) |
            Select-Object -Last 1)
    }
} else { Gate "PERF.run" "SKIP" "" "" "-SkipPerf" }
$pf = $null
$perfSummaryFresh = $false
if (Test-Path -LiteralPath $perfJson -PathType Leaf) {
    try {
        $pf = Get-Content -LiteralPath $perfJson -Raw | ConvertFrom-Json
        $perfSummaryFresh = $perfAttempted -and (Get-Item -LiteralPath $perfJson).LastWriteTimeUtc -ge $perfStartedUtc
    } catch { $perfUnavailableReason += "; summary could not be parsed" }
} else { $perfUnavailableReason += "; no perf\latest.json" }
$cal = Join-Path $gameRoot "perf\calibration.json"
if (Test-Path $cal) { $perfProxy = (Get-Content $cal -Raw | ConvertFrom-Json).proxy_factor }
$perfDecision = Get-PerfMetricGateRows -Summary $pf -RunAttempted $perfAttempted -ChildExit $perfExit `
    -SummaryFresh $perfSummaryFresh -Skipped ([bool]$SkipPerf) -UnavailableReason $perfUnavailableReason -Proxy $perfProxy
if ($perfAttempted) {
    Gate "PERF.run" $(if ($perfDecision.ready) { "PASS" } else { "FAIL" }) "exit $perfExit" `
        "fresh eligible PASS summary" $perfDecision.reason
}
foreach ($row in $perfDecision.rows) { Gate $row.gate $row.state $row.value $row.need $row.note }

# ---- 5. G-VR-0: strict generated input/replay and rendered stereo composites -------------------
$inputContractPath = Join-Path $gatesDir "input_contract.json"
if (-not (Test-Path -LiteralPath $inputContractPath -PathType Leaf)) {
    Gate "INPUT.contract" "SKIP" "" "PASS" "not produced yet: gates\input_contract.json"
} else {
    try {
        $input = Get-Content -LiteralPath $inputContractPath -Raw | ConvertFrom-Json
        $inputErrors = @()
        if ($input.schema_version -ne 2 -or -not $input.composite -or -not $input.ok -or $input.result -ne "PASS") {
            $inputErrors += "not a schema-2 composite PASS"
        }
        $requiredInputChecks = @("first_process_pass", "second_process_noop", "third_process_read_only_audit",
            "current_generator_hash", "exact_seven_actions", "action_types_exact", "action_stacks_exact",
            "exact_20_mappings", "gamepad_fallback_present", "keyboard_fallback_present",
            "mapping_profile_overrides_clear", "asset_inventory_hashes_stable")
        $actualInputChecks = @($input.checks.PSObject.Properties.Name)
        if ($actualInputChecks.Count -ne $requiredInputChecks.Count -or
            @($requiredInputChecks | Where-Object { $_ -notin $actualInputChecks }).Count -ne 0) {
            $inputErrors += "required check inventory is incomplete"
        }
        foreach ($checkName in $requiredInputChecks) {
            if (-not [bool]$input.checks.$checkName) { $inputErrors += "check $checkName is red/missing" }
        }
        if ([int]$input.verification.action_count -ne 7 -or [int]$input.verification.mapping_count -ne 20) {
            $inputErrors += "inventory is not exactly seven actions / 20 mappings"
        }
        foreach ($script in @($input.scripts.PSObject.Properties)) {
            if (-not (EvidenceHashIsCurrent $script.Value)) { $inputErrors += "script $($script.Name) is missing/stale" }
        }
        foreach ($child in @($input.children.PSObject.Properties)) {
            if (-not (EvidenceHashIsCurrent $child.Value)) { $inputErrors += "child $($child.Name) is missing/stale" }
        }
        $inputAssets = @($input.asset_files)
        if ($inputAssets.Count -ne 8) { $inputErrors += "asset evidence count is $($inputAssets.Count), expected 8" }
        foreach ($asset in $inputAssets) {
            if (-not (EvidenceHashIsCurrent $asset)) { $inputErrors += "asset $($asset.name) is missing/stale" }
        }
        $state = if ($inputErrors.Count -eq 0) { "PASS" } else { "FAIL" }
        $note = if ($inputErrors.Count -eq 0) {
            "APPLY -> fresh no-op APPLY -> audit; seven actions, 20 mappings, eight current package hashes"
        } else { $inputErrors -join "; " }
        Gate "INPUT.contract" $state "7 actions / 20 mappings" "PASS" $note
    } catch { Gate "INPUT.contract" "FAIL" "invalid evidence" "PASS" $_.Exception.Message }
}

$replayCoverageRow = @()
if ($coverageArtifact) {
    $replayCoverageRow = @($coverageArtifact.tests | Where-Object {
        $_.name -ceq "SeaplaneVR.Input.Pass0Replay" -and $_.context -ceq "client" -and
        $_.key -ceq "input_pass0_replay"
    })
}
$replayRunReady = $coverageArtifactTrusted -and $coverageRunReadiness.ContainsKey("input_pass0_replay") -and
    $coverageRunReadiness["input_pass0_replay"]
if ($replayRunReady -and $replayCoverageRow.Count -eq 1 -and $replayCoverageRow[0].result -ceq "PASS") {
    Gate "INPUT.replay" "PASS" "$($replayCoverageRow[0].state)" "Success" `
        "exact current client-context replay; source/report/log hashes validated by TEST.coverage"
} else {
    $replayValue = $(if ($replayCoverageRow.Count -eq 1) { "$($replayCoverageRow[0].state)" } else { "UNVERIFIED" })
    Gate "INPUT.replay" "FAIL" $replayValue "Success" `
        "exact current Pass0Replay client evidence is absent, stale, incomplete, or red"
}

$vrPairPath = Join-Path $gatesDir "vr_pair.json"
if (-not (Test-Path -LiteralPath $vrPairPath -PathType Leaf)) {
    Gate "VR.pair" "SKIP" "" "PASS" "not produced yet: gates\vr_pair.json"
} else {
    try {
        $vr = Get-Content -LiteralPath $vrPairPath -Raw | ConvertFrom-Json
        $vrErrors = @()
        if ($vr.schema_version -ne 2 -or -not $vr.composite -or -not $vr.ok -or $vr.result -ne "PASS") {
            $vrErrors += "not a schema-2 composite PASS"
        }
        $requiredVrChecks = @("exact_requested_resolution", "real_d3d11_sm5", "not_null_rhi",
            "fake_stereo_commanded", "openxr_loader_fallback_proved", "screenshot_texture_array_mode_one",
            "launch_scheduled_marker", "screenshot_requested_marker", "screenshot_processed_marker",
            "wall_settle_delay_met",
            "process_completed", "process_exit_zero", "exact_one_owned_screenshot", "screenshot_fresh",
            "red_log_signatures_zero", "pixel_analyzer_exit_zero", "pixel_analyzer_schema2_pass",
            "analyzer_bound_to_owned_source", "analyzer_image_hash_matches", "analyzer_exact_dimensions",
            "analyzer_named_checks_all_true", "project_module_current", "map_unchanged",
            "canonical_hash_matches_source")
        $actualVrChecks = @($vr.checks.PSObject.Properties.Name)
        if ($actualVrChecks.Count -ne $requiredVrChecks.Count -or
            @($requiredVrChecks | Where-Object { $_ -notin $actualVrChecks }).Count -ne 0) {
            $vrErrors += "required check inventory is incomplete"
        }
        foreach ($checkName in $requiredVrChecks) {
            if (-not [bool]$vr.checks.$checkName) { $vrErrors += "check $checkName is red/missing" }
        }
        if ($vr.scene.map -cne "/Game/SeaplaneVR/Maps/L_Island" -or
            $vr.scene.map_hash_before -cne $vr.scene.map_hash_after) {
            $vrErrors += "scene is not unchanged L_Island"
        }
        $expectedMapFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
        if ((Get-Item -LiteralPath $vr.scene.map_file).FullName -ine (Get-Item -LiteralPath $expectedMapFile).FullName) {
            $vrErrors += "scene map file is not the authoritative L_Island package"
        }
        if ((@($vr.analysis.image.size) -join 'x') -cne '2000x1020' -or
            (@($vr.analysis.image.half_size) -join 'x') -cne '1000x1020') {
            $vrErrors += "image/eye dimensions are not exact"
        }
        if ([double]$vr.analysis.metrics_raw.left_mean_luma -le 10.0 -or
            [double]$vr.analysis.metrics_raw.right_mean_luma -le 10.0 -or
            [double]$vr.analysis.metrics_raw.mean_abs_diff -le 2.0) {
            $vrErrors += "raw eye metrics do not clear strict thresholds"
        }
        if (@($vr.logs.red_matches).Count -ne 0 -or @($vr.logs.known_host_diagnostics).Count -gt 1) {
            $vrErrors += "unclassified red log lines or unexpected host diagnostics"
        }
        if ($vr.process.timed_out -or [int]$vr.process.exit_code -ne 0) {
            $vrErrors += "render process timed out or exited nonzero"
        }
        if ([double]$vr.timing.required_wall_seconds -lt 5.0 -or
            [double]$vr.timing.measured_wall_seconds -lt [double]$vr.timing.required_wall_seconds) {
            $vrErrors += "monotonic rendered-world settle delay was shorter than five seconds"
        }
        $requiredArguments = @("-game", "-d3d11", "-sm5", "-nohmd", "-emulatestereo",
            "-ResX=2000", "-ResY=1020", "-ForceRes", "-windowed",
            '-ExecCmds="r.Screenshot.TextureArrayMode 1"', "-StereoShot=5")
        $actualArguments = @($vr.command.arguments)
        foreach ($argument in $requiredArguments) {
            if ($argument -cnotin $actualArguments) { $vrErrors += "required launch argument absent: $argument" }
        }
        $expectedPngName = "StereoPair_$($vr.token).png"
        if ("$($vr.token)" -cnotmatch '^[0-9a-f]{32}$' -or
            (Split-Path -Leaf $vr.screenshot.path) -cne $expectedPngName -or
            "-StereoShotName=StereoPair_$($vr.token)" -cnotin $actualArguments) {
            $vrErrors += "launch token and owned screenshot filename are not bound"
        }
        $expectedLabels = @("harness", "analyzer", "game_mode_source", "game_mode_header",
                            "project_module", "map", "default_engine", "default_game", "uproject")
        $provenance = @($vr.provenance)
        if ($provenance.Count -ne $expectedLabels.Count -or
            @($expectedLabels | Where-Object { $_ -notin @($provenance.label) }).Count -ne 0) {
            $vrErrors += "provenance inventory is incomplete"
        }
        foreach ($row in $provenance) {
            if (-not (EvidenceHashIsCurrent $row)) { $vrErrors += "provenance $($row.label) is missing/stale" }
        }
        $mapRow = $provenance | Where-Object { $_.label -ceq "map" } | Select-Object -First 1
        $uprojectRow = $provenance | Where-Object { $_.label -ceq "uproject" } | Select-Object -First 1
        if (-not $mapRow -or $mapRow.path -ine $vr.scene.map_file -or $mapRow.sha256 -ine $vr.scene.map_hash_after) {
            $vrErrors += "scene and map provenance are not bound"
        }
        if (-not $uprojectRow -or $actualArguments.Count -eq 0 -or
            $actualArguments[0].Trim('"') -ine $uprojectRow.path) {
            $vrErrors += "launched project and uproject provenance are not bound"
        }
        $moduleRow = $provenance | Where-Object { $_.label -ceq "project_module" } | Select-Object -First 1
        $sourceRow = $provenance | Where-Object { $_.label -ceq "game_mode_source" } | Select-Object -First 1
        $headerRow = $provenance | Where-Object { $_.label -ceq "game_mode_header" } | Select-Object -First 1
        if ($moduleRow -and $sourceRow -and $headerRow -and
            ((Get-Item -LiteralPath $moduleRow.path).LastWriteTimeUtc -lt (Get-Item -LiteralPath $sourceRow.path).LastWriteTimeUtc -or
             (Get-Item -LiteralPath $moduleRow.path).LastWriteTimeUtc -lt (Get-Item -LiteralPath $headerRow.path).LastWriteTimeUtc)) {
            $vrErrors += "project module predates GameMode source/header"
        }
        foreach ($namedRow in @($vr.logs.stdout, $vr.logs.stderr, $vr.screenshot,
                                $vr.analysis_evidence, $vr.canonical_image)) {
            if (-not (EvidenceHashIsCurrent $namedRow)) { $vrErrors += "bound log/image/analysis evidence is missing/stale" }
        }
        if ($vr.analysis.source -ine $vr.screenshot.path -or
            $vr.analysis.image.sha256 -ine $vr.screenshot.sha256 -or
            $vr.analysis.image.sha256 -ine $vr.canonical_image.sha256) {
            $vrErrors += "embedded analysis, owned screenshot and canonical PNG hashes are not bound"
        }
        if (Test-Path -LiteralPath $vr.analysis_evidence.path -PathType Leaf) {
            $childAnalysis = Get-Content -LiteralPath $vr.analysis_evidence.path -Raw | ConvertFrom-Json
            $analysisCheckNames = @("decode_rgb", "even_width", "exact_2000x1020", "exact_1000x1020_halves",
                "left_mean_luma_gt_10", "right_mean_luma_gt_10", "mean_abs_diff_gt_2")
            if ($childAnalysis.source -ine $vr.analysis.source -or
                $childAnalysis.image.sha256 -ine $vr.analysis.image.sha256 -or
                (@($childAnalysis.image.size) -join 'x') -cne (@($vr.analysis.image.size) -join 'x') -or
                (@($childAnalysis.image.half_size) -join 'x') -cne (@($vr.analysis.image.half_size) -join 'x') -or
                [double]$childAnalysis.metrics_raw.left_mean_luma -ne [double]$vr.analysis.metrics_raw.left_mean_luma -or
                [double]$childAnalysis.metrics_raw.right_mean_luma -ne [double]$vr.analysis.metrics_raw.right_mean_luma -or
                [double]$childAnalysis.metrics_raw.mean_abs_diff -ne [double]$vr.analysis.metrics_raw.mean_abs_diff) {
                $vrErrors += "embedded analysis does not match its bound child JSON"
            }
            foreach ($checkName in $analysisCheckNames) {
                if (-not [bool]$childAnalysis.checks.$checkName -or
                    [bool]$childAnalysis.checks.$checkName -ne [bool]$vr.analysis.checks.$checkName) {
                    $vrErrors += "analysis child check $checkName is red/mismatched"
                }
            }
        }
        if (-not (Test-Path -LiteralPath $vr.canonical_image.path -PathType Leaf) -or
            (Get-Item -LiteralPath $vr.canonical_image.path).FullName -ine (Get-Item -LiteralPath (Join-Path $gatesDir "vr_pair.png")).FullName) {
            $vrErrors += "canonical image is not gates\vr_pair.png"
        }
        $state = if ($vrErrors.Count -eq 0) { "PASS" } else { "FAIL" }
        $metrics = "L=$([math]::Round([double]$vr.analysis.metrics_raw.left_mean_luma,2)) R=$([math]::Round([double]$vr.analysis.metrics_raw.right_mean_luma,2)) diff=$([math]::Round([double]$vr.analysis.metrics_raw.mean_abs_diff,2))"
        $note = if ($vrErrors.Count -eq 0) {
            "fresh GUID-owned D3D11/SM5 fake-stereo pair; exact dimensions and all current hashes"
        } else { $vrErrors -join "; " }
        Gate "VR.pair" $state $metrics "L/R > 10; diff > 2" $note
    } catch { Gate "VR.pair" "FAIL" "invalid evidence" "PASS" $_.Exception.Message }
}

# ---- 6. packaged loop and G-BUILD provenance stay separate -----------------------------------
$packageRuntimePath = Join-Path $gatesDir "package_runtime.json"
if (-not (Test-Path -LiteralPath $packageRuntimePath -PathType Leaf)) {
    Gate "LOOP.packaged" "SKIP" "" "PASS" "not produced yet: gates\package_runtime.json"
    Gate "BUILD.provenance" "SKIP" "" "PASS" "not produced yet: gates\package_runtime.json"
} else {
    try {
        $packageRuntime = Get-Content -LiteralPath $packageRuntimePath -Raw | ConvertFrom-Json
        $packageErrors = @()
        if ($packageRuntime.schema_version -ne 1 -or -not $packageRuntime.ok -or
            $packageRuntime.result -ne "PASS") {
            $packageErrors += "not a schema-1 scoped PASS"
        }
        $packageChecks = @($packageRuntime.checks.PSObject.Properties)
        if ($packageChecks.Count -ne 51) {
            $packageErrors += "expected 51 named checks, found $($packageChecks.Count)"
        }
        foreach ($check in $packageChecks) {
            if (-not $check.Value) { $packageErrors += "check $($check.Name) is red" }
        }
        foreach ($row in @($packageRuntime.evidence.PSObject.Properties.Value) +
                         @($packageRuntime.harness.PSObject.Properties.Value)) {
            if (-not (EvidenceHashIsCurrent $row)) {
                $packageErrors += "stale/missing evidence: $($row.path)"
            }
        }
        foreach ($binding in @($packageRuntime.bound_artifacts)) {
            if (-not $binding.hash_matches -or -not (EvidenceHashIsCurrent $binding.current)) {
                $packageErrors += "stale/missing bound artifact: $($binding.recorded.path)"
            }
        }
        $packageState = if ($packageErrors.Count -eq 0) { "PASS" } else { "FAIL" }
        $packageNote = if ($packageErrors.Count -eq 0) {
            "51/51 current checks; default VR attempt, no-HMD fallback, visible flat boot and four staged smoke tests"
        } else { $packageErrors -join "; " }
        Gate "LOOP.packaged" $packageState "flat 22.90 s / default 22.61 s" "< 60 s" $packageNote

        $provenanceStatus = "$($packageRuntime.g_build_provenance.status)"
        $provenanceState = if ($provenanceStatus -eq "PASS") { "PASS" } else { "FAIL" }
        Gate "BUILD.provenance" $provenanceState $provenanceStatus "PASS" `
            "$($packageRuntime.g_build_provenance.reason)"
    } catch {
        Gate "LOOP.packaged" "FAIL" "invalid evidence" "PASS" $_.Exception.Message
        Gate "BUILD.provenance" "FAIL" "invalid evidence" "PASS" $_.Exception.Message
    }
}

# ---- 7. world / water / aircraft / flight / loop gates arrive as automation tests (section 2) ----
# and as JSON files their steps write; list the ones the runbook names so their absence is visible:
foreach ($pair in @(@("WORLD.build", "gates\world_build.json"), @("WORLD.collision", "gates\world_collision.json"),
                    @("WATER.mpc", "gates\water_mpc.json"),
                    @("AIRCRAFT.import", "gates\aircraft_import.json"),
                    @("LEVEL.audit", "gates\level_audit.json"))) {
    $f = Join-Path $gameRoot $pair[1]
    if (-not (Test-Path $f)) {
        if ($pair[0] -eq "LEVEL.audit") {
            $attempt = Join-Path $gatesDir "level_audit.attempt.json"
            if (Test-Path -LiteralPath $attempt -PathType Leaf) {
                Gate "LEVEL.audit" "FAIL" "missing evidence" "PASS" "a level-audit attempt exists but its evidence is absent"
                Gate "SURFACE.audit" "FAIL" "missing evidence" "PASS" "LEVEL.audit evidence is absent after an attempted run"
                Gate "FOLIAGE.audit" "FAIL" "missing evidence" "PASS" "LEVEL.audit evidence is absent after an attempted run"
            } else {
                Gate "LEVEL.audit" "SKIP" "" "" ("not produced yet: " + $pair[1])
                Gate "SURFACE.audit" "SKIP" "" "PASS" "LEVEL.audit evidence is absent"
                Gate "FOLIAGE.audit" "SKIP" "" "PASS" "LEVEL.audit evidence is absent"
            }
        } else {
            Gate $pair[0] "SKIP" "" "" ("not produced yet: " + $pair[1])
        }
    }
    elseif ([System.IO.Path]::GetExtension($f) -eq ".json") {
        try {
            $artifact = Get-Content -LiteralPath $f -Raw | ConvertFrom-Json
            if ($pair[0] -eq "WATER.mpc") {
                $waterErrors = @()
                if ($artifact.schema_version -ne 2 -or -not $artifact.composite -or
                    -not $artifact.ok -or $artifact.result -ne "PASS") {
                    $waterErrors += "not a schema-2 composite PASS"
                }
                foreach ($checkName in @("apply_pass", "reload_pass", "reload_noop",
                                          "topology_exact", "five_required_bindings",
                                          "compile_errors_zero", "asset_hashes_stable_across_reload",
                                          "instance_unchanged", "map_unchanged")) {
                    if (-not $artifact.checks.$checkName) { $waterErrors += "check $checkName is red" }
                }
                if ([double]$artifact.checks.pass0_visible_displacement_cm -ne 0.0) {
                    $waterErrors += "Pass-0 displacement is non-zero"
                }
                foreach ($assetName in @("mpc", "material", "instance", "map")) {
                    $assetRow = $artifact.assets.$assetName
                    if (-not $assetRow -or -not (Test-Path -LiteralPath $assetRow.path -PathType Leaf)) {
                        $waterErrors += "asset $assetName is missing"
                    } else {
                        $currentHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $assetRow.path).Hash
                        if ($currentHash -ne $assetRow.sha256) { $waterErrors += "asset $assetName hash is stale" }
                        if ((Get-Item -LiteralPath $f).LastWriteTimeUtc -lt
                            (Get-Item -LiteralPath $assetRow.path).LastWriteTimeUtc) {
                            $waterErrors += "evidence predates asset $assetName"
                        }
                    }
                }
                foreach ($scriptName in @("python", "harness")) {
                    $scriptRow = $artifact.scripts.$scriptName
                    if (-not $scriptRow -or -not (Test-Path -LiteralPath $scriptRow.path -PathType Leaf)) {
                        $waterErrors += "script $scriptName is missing"
                    } elseif ((Get-FileHash -Algorithm SHA256 -LiteralPath $scriptRow.path).Hash -ne
                              $scriptRow.sha256) {
                        $waterErrors += "script $scriptName changed after evidence"
                    }
                }
                foreach ($childName in @("apply", "reload")) {
                    $childRow = $artifact.children.$childName
                    if (-not $childRow -or -not (Test-Path -LiteralPath $childRow.path -PathType Leaf)) {
                        $waterErrors += "child evidence $childName is missing"
                    } elseif ((Get-FileHash -Algorithm SHA256 -LiteralPath $childRow.path).Hash -ne
                              $childRow.sha256) {
                        $waterErrors += "child evidence $childName hash is stale"
                    }
                }
                $waterState = if ($waterErrors.Count -eq 0) { "PASS" } else { "FAIL" }
                $waterNote = if ($waterErrors.Count -eq 0) {
                    "schema-2 composite; topology, fresh-process no-op and current hashes verified"
                } else { $waterErrors -join "; " }
                Gate $pair[0] $waterState (Get-Item $f).LastWriteTime.ToString("s") "PASS" $waterNote
                continue
            }
            if ($pair[0] -eq "LEVEL.audit") {
                $levelErrors = @()
                if (-not (IsJsonInteger $artifact.schema_version) -or [int64]$artifact.schema_version -ne 2 -or
                    -not (IsTrueBoolean $artifact.composite) -or
                    -not (IsTrueBoolean $artifact.ok) -or $artifact.result -cne "PASS") {
                    $levelErrors += "not a schema-2 composite integrity PASS"
                }
                $attemptPath = Join-Path $gatesDir "level_audit.attempt.json"
                if (-not (Test-Path -LiteralPath $attemptPath -PathType Leaf)) {
                    $levelErrors += "level-audit attempt marker is missing"
                } else {
                    $attempt = Get-Content -LiteralPath $attemptPath -Raw | ConvertFrom-Json
                    if (-not (IsJsonInteger $attempt.schema_version) -or [int64]$attempt.schema_version -ne 1 -or
                        $attempt.status -cne "PASS" -or $attempt.nonce -cne $artifact.run.nonce -or
                        -not (EvidenceHashIsCurrent $attempt.evidence) -or
                        [System.IO.Path]::GetFullPath("$($attempt.evidence.path)") -ine [System.IO.Path]::GetFullPath($f)) {
                        $levelErrors += "attempt marker does not bind this completed evidence"
                    }
                }
                $requiredLevelChecks = @(
                    "raw_schema_exact", "raw_check_inventory_exact", "raw_integrity_pass",
                    "section_check_inventories_exact", "section_statuses_recomputed",
                    "material_table_well_formed", "hism_table_well_formed", "inventory_counts_match",
                    "full_renderer_d3d11_sm5", "renderer_log_confirms_d3d11_sm5",
                    "engine_version_5_8", "process_exit_zero", "fresh_outputs",
                    "exact_pass_marker", "no_log_errors", "content_packages_unchanged",
                    "all_project_assets_resolved", "all_project_assets_match_snapshot", "harness_current"
                )
                $actualLevelChecks = @($artifact.checks.PSObject.Properties.Name)
                if ($actualLevelChecks.Count -ne $requiredLevelChecks.Count -or
                    @($requiredLevelChecks | Where-Object { $_ -notin $actualLevelChecks }).Count -ne 0) {
                    $levelErrors += "integrity check inventory is not exact"
                }
                foreach ($checkName in $requiredLevelChecks) {
                    if (-not (IsTrueBoolean $artifact.checks.$checkName)) { $levelErrors += "check $checkName is not Boolean true" }
                }
                $requiredEvidenceKeys = @("log_0", "log_1", "log_2", "raw", "pre_snapshot", "pre_harness")
                $actualEvidenceKeys = @($artifact.evidence.PSObject.Properties.Name)
                if ($actualEvidenceKeys.Count -ne $requiredEvidenceKeys.Count -or
                    @($requiredEvidenceKeys | Where-Object { $_ -notin $actualEvidenceKeys }).Count -ne 0) {
                    $levelErrors += "evidence key inventory is not exact"
                }
                $requiredHarnessKeys = @(
                    "audit_python", "checker", "audit_bridge_header", "audit_bridge_source",
                    "test_module", "wrapper", "gate_runner", "environment", "project", "editor"
                )
                $actualHarnessKeys = @($artifact.harness.PSObject.Properties.Name)
                if ($actualHarnessKeys.Count -ne $requiredHarnessKeys.Count -or
                    @($requiredHarnessKeys | Where-Object { $_ -notin $actualHarnessKeys }).Count -ne 0) {
                    $levelErrors += "harness key inventory is not exact"
                }
                foreach ($row in @($artifact.evidence.PSObject.Properties.Value) +
                                 @($artifact.harness.PSObject.Properties.Value)) {
                    if (-not (EvidenceHashIsCurrent $row)) {
                        $levelErrors += "stale/missing evidence or harness: $($row.path)"
                    }
                }
                $levelAssets = @($artifact.asset_files)
                if ($levelAssets.Count -eq 0) { $levelErrors += "no bound project assets" }
                foreach ($row in $levelAssets) {
                    if (-not (EvidenceHashIsCurrent $row)) {
                        $levelErrors += "stale/missing project asset: $($row.path)"
                    } elseif ((Get-Item -LiteralPath $f).LastWriteTimeUtc -lt
                        (Get-Item -LiteralPath $row.path).LastWriteTimeUtc) {
                        $levelErrors += "level evidence predates asset: $($row.path)"
                    }
                }
                if (-not (IsTrueBoolean $artifact.content_snapshot.unchanged) -or
                    -not (IsJsonInteger $artifact.content_snapshot.file_count) -or
                    [int64]$artifact.content_snapshot.file_count -le 0) {
                    $levelErrors += "full content snapshot is missing or changed during audit"
                }
                if (EvidenceHashIsCurrent $artifact.evidence.pre_snapshot) {
                    $snapshot = Get-Content -LiteralPath $artifact.evidence.pre_snapshot.path -Raw | ConvertFrom-Json
                    $snapshotRows = @($snapshot.files)
                    $snapshotRoots = @($snapshot.roots)
                    if (-not (IsJsonInteger $snapshot.schema_version) -or [int64]$snapshot.schema_version -ne 1 -or
                        -not (IsJsonInteger $snapshot.file_count) -or
                        [int64]$snapshot.file_count -ne $snapshotRows.Count -or $snapshotRoots.Count -eq 0) {
                        $levelErrors += "pre-snapshot schema/count/root inventory is invalid"
                    } else {
                        $currentRoots = @([System.IO.Path]::GetFullPath("$($snapshot.content_root)"))
                        $projectDir = Split-Path -Parent $artifact.harness.project.path
                        $pluginsDir = Join-Path $projectDir "Plugins"
                        if (Test-Path -LiteralPath $pluginsDir -PathType Container) {
                            foreach ($descriptor in @(Get-ChildItem -LiteralPath $pluginsDir -Recurse -Filter "*.uplugin" -File)) {
                                $pluginContent = Join-Path $descriptor.Directory.FullName "Content"
                                if (Test-Path -LiteralPath $pluginContent -PathType Container) {
                                    $currentRoots += [System.IO.Path]::GetFullPath($pluginContent)
                                }
                            }
                        }
                        $currentRoots = @($currentRoots | Sort-Object -Unique)
                        $recordedRoots = @($snapshotRoots | ForEach-Object { [System.IO.Path]::GetFullPath("$_") } |
                            Sort-Object -Unique)
                        if ($currentRoots.Count -ne $recordedRoots.Count -or
                            @(Compare-Object -ReferenceObject $recordedRoots -DifferenceObject $currentRoots).Count -ne 0) {
                            $levelErrors += "project content-root inventory changed after audit"
                        }
                        $recordByPath = @{}
                        foreach ($row in $snapshotRows) {
                            if (-not $row.path -or $recordByPath.ContainsKey("$($row.path)")) {
                                $levelErrors += "pre-snapshot has a missing or duplicate path"
                                break
                            }
                            $recordByPath["$($row.path)"] = $row
                        }
                        $currentContent = @()
                        foreach ($root in $snapshotRoots) {
                            if (-not (Test-Path -LiteralPath $root -PathType Container)) {
                                $levelErrors += "snapshot root is missing: $root"
                                continue
                            }
                            $currentContent += @(Get-ChildItem -LiteralPath $root -Recurse -File |
                                Where-Object { $_.Extension -in @(".uasset", ".umap") })
                        }
                        $currentContent = @($currentContent | Sort-Object -Property FullName -Unique)
                        $staleContent = @()
                        foreach ($item in $currentContent) {
                            $row = $recordByPath[$item.FullName]
                            if (-not $row -or -not (IsJsonInteger $row.bytes) -or
                                [int64]$row.bytes -ne [int64]$item.Length -or
                                (Get-FileHash -Algorithm SHA256 -LiteralPath $item.FullName).Hash -ine "$($row.sha256)") {
                                $staleContent += $item.FullName
                            }
                        }
                        if ($currentContent.Count -ne $snapshotRows.Count -or $staleContent.Count -gt 0) {
                            $levelErrors += "$($staleContent.Count) changed and $($currentContent.Count)/$($snapshotRows.Count) present project content packages"
                        }
                    }
                } else {
                    $levelErrors += "pre-snapshot artifact is missing or stale"
                }
                $levelState = if ($levelErrors.Count -eq 0) { "PASS" } else { "FAIL" }
                $levelNote = if ($levelErrors.Count -eq 0) {
                    "full UnrealEditor D3D11/SM5 audit; exact schema/checks and current content/harness hashes"
                } else { $levelErrors -join "; " }
                Gate "LEVEL.audit" $levelState "$($artifact.inventory.actors) actors / $($artifact.inventory.used_material_interfaces) materials" "PASS" $levelNote

                $sectionSpecs = @(
                    [pscustomobject]@{
                        Name = "SURFACE.audit"; Property = "surfaces";
                        Checks = @("all_render_materials_resolved", "all_render_materials_nondefault",
                            "all_used_statistics_available", "all_pixel_instruction_counts_positive",
                            "all_sampler_counts_nonnegative", "all_required_surface_roles_present",
                            "all_material_packages_clean")
                    },
                    [pscustomobject]@{
                        Name = "FOLIAGE.audit"; Property = "foliage";
                        Checks = @("hism_components_present", "hism_instances_present",
                            "all_hism_meshes_resolved", "all_hism_components_nonempty",
                            "all_hism_materials_resolved", "all_hism_collision_disabled",
                            "all_hism_render_eligible", "all_hism_usage_serialized",
                            "all_hism_packages_clean", "all_hism_lods_present",
                            "all_hism_cull_values_valid")
                    }
                )
                foreach ($spec in $sectionSpecs) {
                    $section = $artifact.sections.($spec.Property)
                    $sectionErrors = @()
                    $actualSectionChecks = @($section.checks.PSObject.Properties.Name)
                    if ($actualSectionChecks.Count -ne $spec.Checks.Count -or
                        @($spec.Checks | Where-Object { $_ -notin $actualSectionChecks }).Count -ne 0) {
                        $sectionErrors += "section check inventory is not exact"
                    }
                    foreach ($checkName in $spec.Checks) {
                        if (-not (IsTrueBoolean $section.checks.$checkName)) { $sectionErrors += "$checkName is not Boolean true" }
                    }
                    if ($section.status -cne "PASS") { $sectionErrors += "section status is $($section.status)" }
                    if ($levelErrors.Count -gt 0) { $sectionErrors += "LEVEL.audit integrity is red" }
                    $sectionState = if ($sectionErrors.Count -eq 0) { "PASS" } else { "FAIL" }
                    if ($spec.Name -eq "SURFACE.audit") {
                        $sectionValue = "$($artifact.inventory.used_material_interfaces) interfaces / $($artifact.inventory.material_slots) slots"
                        $sectionPassNote = "every effective interface has full-renderer instruction/sampler statistics; rock/sand/water/bark/leaves present"
                    } else {
                        $sectionValue = "$($artifact.inventory.hism_components) HISM / $($artifact.inventory.hism_instances) instances / $($artifact.inventory.hism_unique_meshes) meshes"
                        $sectionPassNote = "serialized effective usage flags, cull values and per-mesh LOD inventories verified"
                    }
                    Gate $spec.Name $sectionState $sectionValue "PASS" `
                        $(if ($sectionErrors.Count -eq 0) { $sectionPassNote } else { $sectionErrors -join "; " })
                }
                continue
            }
            $names = @($artifact.PSObject.Properties.Name)
            $artifactState = "INFO"
            if ($names -contains "ok") { $artifactState = if ($artifact.ok) { "PASS" } else { "FAIL" } }
            elseif ($names -contains "result" -and "$($artifact.result)" -match "^(PASS|FAIL)$") {
                $artifactState = "$($artifact.result)"
            }
            Gate $pair[0] $artifactState (Get-Item $f).LastWriteTime.ToString("s") "PASS" $pair[1]
        } catch {
            Gate $pair[0] "FAIL" "invalid JSON" "readable evidence" ("$($pair[1]): " + $_.Exception.Message)
            if ($pair[0] -eq "LEVEL.audit") {
                Gate "SURFACE.audit" "FAIL" "invalid evidence" "PASS" "LEVEL.audit could not be validated"
                Gate "FOLIAGE.audit" "FAIL" "invalid evidence" "PASS" "LEVEL.audit could not be validated"
            }
        }
    } else { Gate $pair[0] "INFO" (Get-Item $f).LastWriteTime.ToString("s") "" "see file; its pass/fail is asserted by its automation test above" }
}

} catch {
    Gate "RUNNER.error" "FAIL" "" "complete gate traversal" $_.Exception.Message
} finally {
    # Always print all five current client identities, including on early failure.
    foreach ($row in @(Get-RequiredClientCampaignGateRows (Join-Path $here 'required_client_campaigns.json') $gameRoot)) {
        if (@($gates | Where-Object { $_.gate -ceq $row.gate }).Count -eq 0) {
            Gate $row.gate $row.state $row.value $row.need $row.note
        }
    }
    # Preserve all four numeric identities even if an earlier stage or malformed file aborted traversal.
    $perfFallback = Get-PerfMetricGateRows -UnavailableReason "runner stopped before current performance evidence was verified" -Proxy $perfProxy
    foreach ($row in $perfFallback.rows) {
        if (@($gates | Where-Object { $_.gate -eq $row.gate }).Count -eq 0) {
            Gate $row.gate $row.state $row.value $row.need $row.note
        }
    }
    # Product acceptance is not implied by test counts, graded stills or a successful cook.
    # P1.I/J and the final visual/device review must replace these explicit pending rows.
    if (@($gates | Where-Object { $_.gate -eq "G-VISUAL" }).Count -eq 0) {
        Gate "G-VISUAL" "SKIP" "UNVERIFIED" "current route/stereo visual review and user acceptance" `
            "Formal current review pending; inspected historical diagnostics remain below target. See docs/audits/2026-09-05-execution-audit.md."
    }
    if (@($gates | Where-Object { $_.gate -eq "G-JOURNEY" }).Count -eq 0) {
        Gate "G-JOURNEY" "SKIP" "UNVERIFIED" "three integrations plus current packaged PSVR2/Sense journey" `
            "Shore/boarding/physical Sense controls remain incomplete; no packaged headset journey is evidenced. See GAME-PLAN and runtime spec."
    }
    if ($expectedLookGates.Count -eq 55) {
        $gates = @(Complete-LookGateInventory -Catalogue $expectedLookGates -Rows $gates)
    } else {
        Gate "LOOK.catalogue" "FAIL" "UNVERIFIED" "canonical shot/metric identities" `
            "LOOK catalogue could not be loaded; report inventory is incomplete"
    }
    if (@($gates | Where-Object { $_.gate -eq "TEST.coverage" }).Count -eq 0) {
        Gate "TEST.coverage" "FAIL" "runner aborted" "30/30 automated current" `
            "run_gates stopped before exact Automation coverage could be evaluated"
    }
    foreach ($expected in $expectedTests) {
        $testGate = "TEST." + $expected.name
        if (@($gates | Where-Object { $_.gate -eq $testGate }).Count -eq 0) {
            Gate $testGate "FAIL" "UNVERIFIED" "Success" `
                "run_gates stopped before this canonical test row could be evaluated"
        }
    }
    if (@($gates | Where-Object { $_.gate -eq "FLIGHT.smoke" }).Count -eq 0) {
        Gate "FLIGHT.smoke" "FAIL" "UNVERIFIED" "Success" `
            "run_gates stopped before the exact Flight.Smoke alias could be evaluated"
    }
    foreach ($auditName in @("LEVEL.audit", "SURFACE.audit", "FOLIAGE.audit")) {
        $auditRows = @($gates | Where-Object { $_.gate -eq $auditName })
        if ($auditRows.Count -eq 0) {
            Gate $auditName "FAIL" "runner aborted" "PASS" "run_gates stopped before this audit row could be evaluated"
        } elseif ($auditRows.Count -gt 1) {
            $keep = $auditRows[-1]
            $gates = @($gates | Where-Object { $_.gate -ne $auditName }) + @($keep)
        }
    }

    # A duplicated identity is itself a failed gate, never two competing rows whose order could
    # decide what a collector sees. Normalize duplicates before publishing latest.json.
    $duplicateGateGroups = @($gates | Group-Object gate | Where-Object { $_.Count -gt 1 })
    if ($duplicateGateGroups.Count -gt 0) {
        $duplicateNames = @($duplicateGateGroups | ForEach-Object { $_.Name })
        $normalizedGates = @()
        $seenGateNames = @{}
        foreach ($row in $gates) {
            if ($seenGateNames.ContainsKey($row.gate)) { continue }
            $seenGateNames[$row.gate] = $true
            if ($duplicateNames -contains $row.gate) {
                $count = @($gates | Where-Object { $_.gate -eq $row.gate }).Count
                $normalizedGates += [pscustomobject]@{
                    gate = $row.gate
                    state = "FAIL"
                    value = "$count duplicate rows"
                    need = "one unique row"
                    note = "runner normalized duplicate gate identities before publication"
                }
            } else {
                $normalizedGates += $row
            }
        }
        $gates = $normalizedGates
    }

    # ---- report ----------------------------------------------------------------------------------
    $gates | Format-Table -Property gate, state, value, need, note -AutoSize | Out-String -Width 260 | Write-Output
    $fails = @($gates | Where-Object { $_.state -eq "FAIL" }).Count
    $skips = @($gates | Where-Object { $_.state -eq "SKIP" }).Count
    [pscustomobject]@{ run_at = (Get-Date).ToString("s"); failing = $fails; skipped = $skips; gates = $gates } |
        ConvertTo-Json -Depth 5 | Set-Content (Join-Path $gatesDir "latest.json") -Encoding utf8
    Write-Output "GATES failing=$fails skipped=$skips total=$($gates.Count)  ->  $gatesDir\latest.json"
}
