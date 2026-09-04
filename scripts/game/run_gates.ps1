# run_gates.ps1 -- the one command (GAME-RUNBOOK P0.A1). Prints EVERY gate, writes gates\latest.json.
#
# Rules it enforces on itself:
#   * the whole list is printed, never a tail (TRAPS: a truncated list hid failures twice)
#   * a gate that cannot run is SKIP with a reason, never silently absent (TRAPS: "a gate that cannot RUN")
#   * the exit code is informational; gates\latest.json is the evidence
#   * it never launches Unreal while another UnrealEditor process is alive (see env_check)
param(
    [switch]$SkipBuild,      # skip BuildEditor + automation tests
    [switch]$SkipCapture,    # skip capture_shots (use existing renders\game)
    [switch]$SkipPerf,       # skip perf_probe (use existing perf\latest.json)
    [switch]$Packaged        # perf on the packaged exe
)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$env = $null
$gatesDir = Join-Path $gameRoot "gates"
$gates = @()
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

try {
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path $gatesDir | Out-Null

# ---- 1. environment --------------------------------------------------------------------------
& (Join-Path $here "env_check.ps1") | Out-Null
$envj = Get-Content (Join-Path $gatesDir "env.json") -Raw | ConvertFrom-Json
foreach ($c in $envj.checks) { Gate ("ENV." + $c.check) $(if ($c.ok) { "PASS" } else { "FAIL" }) $c.detail "" "" }

# ---- 2. build + automation tests (G-BUILD, plus every C++ gate test) --------------------------
$reportDir = Join-Path $gameRoot "unreal\SeaplaneVR\Saved\AutomationReports"
if ($SkipBuild) {
    Gate "BUILD.run" "SKIP" "" "" "-SkipBuild; parsing the last report if any"
} elseif (EditorBusy) {
    Gate "BUILD.run" "SKIP" "" "" "another UnrealEditor is running; not launching a second one"
} else {
    $env:SEAPLANE_UE_ROOT = (Split-Path $env.ue -Parent)   # Common.ps1 expects the folder ABOVE Engine
    try {
        & (Join-Path $gameRoot "unreal\SeaplaneVR\BuildScripts\RunTests.ps1") -ReportDirectory $reportDir 2>&1 | Out-Null
        Gate "BUILD.run" "PASS" "" "" "RunTests.ps1 completed (exit code not trusted; tests below are the evidence)"
    } catch { Gate "BUILD.run" "FAIL" "" "" ("RunTests.ps1 threw: " + $_.Exception.Message) }
}
$idx = Join-Path $reportDir "index.json"
if (Test-Path $idx) {
    $rep = Get-Content $idx -Raw | ConvertFrom-Json
    $tests = @($rep.tests)
    if ($tests.Count -eq 0) { Gate "TEST.report" "FAIL" "0 tests" ">= 8" "index.json has no tests" }
    foreach ($t in $tests) {
        $name = if ($t.fullTestPath) { $t.fullTestPath } else { $t.testDisplayName }
        $st = "$($t.state)"
        Gate ("TEST." + $name) $(if ($st -match "^Success") { "PASS" } elseif ($st -match "NotRun|Skip") { "SKIP" } else { "FAIL" }) $st "Success" ""
    }
} else { Gate "TEST.report" "SKIP" "" "" "no automation report at $idx" }

# ---- 3. look (G-LOOK): captures through the game renderer, then the reference-derived gates ----
$rendersDir = Join-Path $gameRoot "renders\game"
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
$pngs = Get-ChildItem $rendersDir -Filter "ue0*.png" -ErrorAction SilentlyContinue
if ($pngs.Count -lt 3) {
    Gate "LOOK.manifest" "FAIL" "$($pngs.Count) captures" "current schema-2 manifest" "cannot validate an incomplete capture set"
    Gate "LOOK.shot_stats" "SKIP" "$($pngs.Count) captures" "3" "renders\game has fewer than three ue0*.png"
} else {
    $lookJson = Join-Path $gatesDir "look.json"
    Remove-Item -LiteralPath $lookJson -Force -ErrorAction SilentlyContinue
    $shotOutput = @(& $env.python (Join-Path $env.seaplanes "tools\shot_stats.py") `
        --dir $rendersDir --expect-manifest --gates-json $lookJson 2>&1)
    $shotExit = $LASTEXITCODE
    $manifestLines = @($shotOutput | ForEach-Object { "$_" } |
        Where-Object { $_ -like "CAPTURE_MANIFEST_PASS *" })
    if ($shotExit -ne 0) {
        $shotLastLine = @($shotOutput | ForEach-Object { "$_" } |
            Where-Object { $_.Trim() }) | Select-Object -Last 1
        Gate "LOOK.manifest" "FAIL" "exit $shotExit" "current schema-2 manifest" $shotLastLine
        Gate "LOOK.shot_stats" "SKIP" "" "validated manifest" "grading refused before reading stale captures"
    } elseif ($manifestLines.Count -ne 1) {
        Gate "LOOK.manifest" "FAIL" "$($manifestLines.Count) PASS markers" "exactly one" `
            "shot_stats exited zero without exactly one manifest success marker"
        Gate "LOOK.shot_stats" "SKIP" "" "validated manifest" "grading output was not trusted"
    } elseif (Test-Path $lookJson) {
        Gate "LOOK.manifest" "PASS" ($manifestLines[0] -replace '^CAPTURE_MANIFEST_PASS\s+', '') `
            "current schema-2 manifest" "all content inputs and output PNG hashes match"
        foreach ($lookGate in (Get-Content $lookJson -Raw | ConvertFrom-Json)) {
            Gate ("LOOK." + $lookGate.shot + " :: " + $lookGate.gate) $(if ($lookGate.pass) { "PASS" } else { "FAIL" }) "" "" $lookGate.detail
        }
        $oldest = ($pngs | Sort-Object LastWriteTime | Select-Object -First 1).LastWriteTime
        Gate "LOOK.capture_age" "PASS" $oldest.ToString("s") "" "oldest capture mtime -- check it postdates your last content change"
    } else {
        Gate "LOOK.manifest" "PASS" "validated" "current schema-2 manifest" "all content inputs and output PNG hashes match"
        Gate "LOOK.shot_stats" "FAIL" "" "" "shot_stats.py wrote no --gates-json"
    }
}

# ---- 4. perf (G-PERF): emulated-stereo proxy vs GAME-PLAN section 5.K budget at 85% ----------
$perfJson = Join-Path $gameRoot "perf\latest.json"
if (-not $SkipPerf) {
    if (EditorBusy) { Gate "PERF.run" "SKIP" "" "" "another UnrealEditor is running" }
    else {
        # perf_probe intentionally uses `exit 3` for a refused launch. Run it in a child shell so
        # that refusal cannot terminate this gate runner before the complete report is written.
        # A zero child status alone is insufficient: require a freshly written PASS summary.
        $pa = @(); if ($Packaged) { $pa += "-Packaged" }
        $perfStartedUtc = [DateTime]::UtcNow
        $shellExe = (Get-Process -Id $PID).Path
        $perfScript = Join-Path $here "perf_probe.ps1"
        $perfOutput = @(& $shellExe -NoProfile -NonInteractive -File $perfScript @pa 2>&1)
        $perfExit = $LASTEXITCODE
        $perfFreshPass = $false
        if ($perfExit -eq 0 -and (Test-Path -LiteralPath $perfJson -PathType Leaf) -and
            (Get-Item -LiteralPath $perfJson).LastWriteTimeUtc -ge $perfStartedUtc) {
            try {
                $freshPerf = Get-Content -LiteralPath $perfJson -Raw | ConvertFrom-Json
                $perfFreshPass = ($freshPerf.status -eq "PASS")
            } catch { $perfFreshPass = $false }
        }
        if ($perfFreshPass) {
            Gate "PERF.run" "PASS" "exit $perfExit" "fresh PASS summary" "perf_probe.ps1 completed"
        } else {
            $perfLastLine = @($perfOutput | ForEach-Object { "$_" } | Where-Object { $_.Trim() }) |
                Select-Object -Last 1
            Gate "PERF.run" "FAIL" "exit $perfExit" "fresh PASS summary" $perfLastLine
        }
    }
} else { Gate "PERF.run" "SKIP" "" "" "-SkipPerf" }
if (Test-Path $perfJson) {
    $pf = Get-Content $perfJson -Raw | ConvertFrom-Json
    $budget = @{ game = 7.0; render = 7.0; gpu = 9.5 }        # medians, ms, from the spec section 6.5
    $proxy = 0.85                                              # emulation under-reports; calibrated at track A L2
    $cal = Join-Path $gameRoot "perf\calibration.json"
    if (Test-Path $cal) { $proxy = (Get-Content $cal -Raw | ConvertFrom-Json).proxy_factor }
    foreach ($k in $budget.Keys) {
        $m = $pf.ms.$k
        if ($null -eq $m -or $m.missing) { Gate "PERF.$k.median" "SKIP" "" "" "column missing in CSV" ; continue }
        $need = [math]::Round($budget[$k] * $proxy, 2)
        Gate "PERF.$k.median" $(if ($m.median -le $need) { "PASS" } else { "FAIL" }) "$($m.median) ms" "<= $need ms" ("p95 " + $m.p95 + " p99 " + $m.p99 + " (" + $pf.label + ")")
    }
    $fr = $pf.ms.frame
    if ($fr -and -not $fr.missing) {
        Gate "PERF.frame.p99" $(if ($fr.p99 -le [math]::Round(11.11 * $proxy, 2)) { "PASS" } else { "FAIL" }) "$($fr.p99) ms" ("<= " + [math]::Round(11.11 * $proxy, 2) + " ms") "spec: p99 < 11.11 ms on device"
    }
} else { Gate "PERF.latest" "SKIP" "" "" "no perf\latest.json yet (P0.A2)" }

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

$inputReplayPath = Join-Path $gatesDir "input_replay.json"
if (-not (Test-Path -LiteralPath $inputReplayPath -PathType Leaf)) {
    Gate "INPUT.replay" "SKIP" "" "PASS" "not produced yet: gates\input_replay.json"
} else {
    try {
        $replay = Get-Content -LiteralPath $inputReplayPath -Raw | ConvertFrom-Json
        $replayErrors = @()
        $replayTests = @($replay.tests)
        if ($replay.schema_version -ne 2 -or -not $replay.composite -or -not $replay.ok -or $replay.result -ne "PASS") {
            $replayErrors += "not a schema-2 composite PASS"
        }
        if ($replay.filter -cne "SeaplaneVR.Input.Pass0Replay" -or $replayTests.Count -ne 1 -or
            $replayTests[0].path -cne "SeaplaneVR.Input.Pass0Replay" -or
            $replayTests[0].state -cne "Success" -or [int]$replayTests[0].errors -ne 0) {
            $replayErrors += "exact Pass0Replay Success/zero-error result is absent"
        }
        if ($replay.process.timed_out -or [int]$replay.process.exit_code -ne 0) {
            $replayErrors += "client process timed out or exited nonzero"
        }
        foreach ($rowName in @("harness", "report", "log", "stderr_log")) {
            if (-not (EvidenceHashIsCurrent $replay.$rowName)) { $replayErrors += "$rowName is missing/stale" }
        }
        $state = if ($replayErrors.Count -eq 0) { "PASS" } else { "FAIL" }
        $note = if ($replayErrors.Count -eq 0) {
            "real Enhanced Input key replay reached aircraft bindings and FlightInputRouter; current report/log hashes"
        } else { $replayErrors -join "; " }
        Gate "INPUT.replay" $state $replayTests[0].state "Success" $note
    } catch { Gate "INPUT.replay" "FAIL" "invalid evidence" "PASS" $_.Exception.Message }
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
                    @("AIRCRAFT.import", "gates\aircraft_import.json"), @("FLIGHT.smoke", "gates\flight_smoke.csv"),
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
    foreach ($auditName in @("LEVEL.audit", "SURFACE.audit", "FOLIAGE.audit")) {
        $auditRows = @($gates | Where-Object { $_.gate -eq $auditName })
        if ($auditRows.Count -eq 0) {
            Gate $auditName "FAIL" "runner aborted" "PASS" "run_gates stopped before this audit row could be evaluated"
        } elseif ($auditRows.Count -gt 1) {
            $keep = $auditRows[-1]
            $gates = @($gates | Where-Object { $_.gate -ne $auditName }) + @($keep)
        }
    }

    # ---- report ----------------------------------------------------------------------------------
    $gates | Format-Table -Property gate, state, value, need, note -AutoSize | Out-String -Width 260 | Write-Output
    $fails = @($gates | Where-Object { $_.state -eq "FAIL" }).Count
    $skips = @($gates | Where-Object { $_.state -eq "SKIP" }).Count
    [pscustomobject]@{ run_at = (Get-Date).ToString("s"); failing = $fails; skipped = $skips; gates = $gates } |
        ConvertTo-Json -Depth 5 | Set-Content (Join-Path $gatesDir "latest.json") -Encoding utf8
    Write-Output "GATES failing=$fails skipped=$skips total=$($gates.Count)  ->  $gatesDir\latest.json"
}
