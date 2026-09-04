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
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$gatesDir = Join-Path $gameRoot "gates"; New-Item -ItemType Directory -Force -Path $gatesDir | Out-Null
$gates = @()
function Gate($name, $state, $value, $need, $note) {
    $script:gates += [pscustomobject]@{ gate = $name; state = $state; value = "$value"; need = "$need"; note = "$note" }
}
function EditorBusy { return ((Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) }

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
    else { & (Join-Path $here "capture_shots.ps1") | Out-Null; Gate "LOOK.capture" "PASS" "" "" "capture_shots.ps1 ran" }
} else { Gate "LOOK.capture" "SKIP" "" "" "-SkipCapture" }
$pngs = Get-ChildItem $rendersDir -Filter "ue0*.png" -ErrorAction SilentlyContinue
if ($pngs.Count -lt 3) {
    Gate "LOOK.shot_stats" "SKIP" "$($pngs.Count) captures" "3" "renders\game has fewer than three ue0*.png"
} else {
    $lookJson = Join-Path $gatesDir "look.json"
    & $env.python (Join-Path $env.seaplanes "tools\shot_stats.py") --dir $rendersDir --gates-json $lookJson 2>&1 | Out-Null
    if (Test-Path $lookJson) {
        foreach ($lookGate in (Get-Content $lookJson -Raw | ConvertFrom-Json)) {
            Gate ("LOOK." + $lookGate.shot + " :: " + $lookGate.gate) $(if ($lookGate.pass) { "PASS" } else { "FAIL" }) "" "" $lookGate.detail
        }
        $oldest = ($pngs | Sort-Object LastWriteTime | Select-Object -First 1).LastWriteTime
        Gate "LOOK.capture_age" "PASS" $oldest.ToString("s") "" "oldest capture mtime -- check it postdates your last content change"
    } else { Gate "LOOK.shot_stats" "FAIL" "" "" "shot_stats.py wrote no --gates-json (is the flag present?)" }
}

# ---- 4. perf (G-PERF): emulated-stereo proxy vs GAME-PLAN section 5.K budget at 85% ----------
$perfJson = Join-Path $gameRoot "perf\latest.json"
if (-not $SkipPerf) {
    if (EditorBusy) { Gate "PERF.run" "SKIP" "" "" "another UnrealEditor is running" }
    else { $pa = @(); if ($Packaged) { $pa += "-Packaged" }; & (Join-Path $here "perf_probe.ps1") @pa | Out-Null; Gate "PERF.run" "PASS" "" "" "perf_probe.ps1 ran" }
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

# ---- 5. world / water / aircraft / flight / vr / loop gates arrive as automation tests (section 2) ----
# and as JSON files their steps write; list the ones the runbook names so their absence is visible:
foreach ($pair in @(@("WORLD.build", "gates\world_build.json"), @("WORLD.collision", "gates\world_collision.json"),
                    @("WATER.mpc", "gates\water_mpc.json"),
                    @("AIRCRAFT.import", "gates\aircraft_import.json"), @("FLIGHT.smoke", "gates\flight_smoke.csv"),
                    @("LEVEL.audit", "gates\level_audit.json"))) {
    $f = Join-Path $gameRoot $pair[1]
    if (-not (Test-Path $f)) { Gate $pair[0] "SKIP" "" "" ("not produced yet: " + $pair[1]) }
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
            $names = @($artifact.PSObject.Properties.Name)
            $artifactState = "INFO"
            if ($names -contains "ok") { $artifactState = if ($artifact.ok) { "PASS" } else { "FAIL" } }
            elseif ($names -contains "result" -and "$($artifact.result)" -match "^(PASS|FAIL)$") {
                $artifactState = "$($artifact.result)"
            }
            Gate $pair[0] $artifactState (Get-Item $f).LastWriteTime.ToString("s") "PASS" $pair[1]
        } catch {
            Gate $pair[0] "FAIL" "invalid JSON" "readable evidence" ("$($pair[1]): " + $_.Exception.Message)
        }
    } else { Gate $pair[0] "INFO" (Get-Item $f).LastWriteTime.ToString("s") "" "see file; its pass/fail is asserted by its automation test above" }
}

# ---- report --------------------------------------------------------------------------------------
$gates | Format-Table -Property gate, state, value, need, note -AutoSize | Out-String -Width 260 | Write-Output
$fails = ($gates | Where-Object { $_.state -eq "FAIL" }).Count
$skips = ($gates | Where-Object { $_.state -eq "SKIP" }).Count
[pscustomobject]@{ run_at = (Get-Date).ToString("s"); failing = $fails; skipped = $skips; gates = $gates } |
    ConvertTo-Json -Depth 5 | Set-Content (Join-Path $gatesDir "latest.json") -Encoding utf8
Write-Output "GATES failing=$fails skipped=$skips total=$($gates.Count)  ->  $gatesDir\latest.json"
