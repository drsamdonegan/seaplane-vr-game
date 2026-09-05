# Engine-free adapter/negative controls. All generated data lives in a checked temporary root.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$nullTestHere = Split-Path -Parent $MyInvocation.MyCommand.Path
. (Join-Path $nullTestHere 'null_modes.ps1')
$temporaryBase = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
$fixtureRoot = Join-Path $temporaryBase ('seaplane-null-selftest-' + [Guid]::NewGuid().ToString('N'))
$safePrefix = $temporaryBase.TrimEnd('\') + '\seaplane-null-selftest-'
$fixtureRoot = [IO.Path]::GetFullPath($fixtureRoot)
if (-not $fixtureRoot.StartsWith($safePrefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe fixture root.' }
$script:nullChecks = 0
function Assert-NullTest([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw "SELFTEST: $Message" }
    $script:nullChecks++
}
function Reject-NullTest([scriptblock]$Action, [string]$Message) {
    $rejected = $false
    try { & $Action | Out-Null } catch { $rejected = $true }
    Assert-NullTest $rejected $Message
}
function Write-NullFixture([string]$Path, [string]$Text = 'fixture') {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Path) | Out-Null
    [IO.File]::WriteAllText($Path, $Text)
}
function New-NullFixtureEvidence($Run) {
    $config = $Run.config
    $rows = @()
    for ($i = 0; $i -lt $config.expected_components; $i++) {
        $snapshot = [ordered]@{
            visible = $true; hidden_in_game = $false; render_in_main_pass = $true
            owner_hidden = $false; registered = $true
            collision_enabled = 0; simulating_physics = $false; material_paths = @(); mesh_path = ''
            instance_count = 0
        }
        if ($config.Contains('material_paths')) { $snapshot.material_paths = @($config.material_paths[$i % $config.material_paths.Count]) }
        if ($config.Contains('mesh_paths')) { $snapshot.mesh_path = $config.mesh_paths[$i % $config.mesh_paths.Count] }
        if ($Run.mode -eq 'vegetation_hidden') {
            $snapshot.instance_count = if ($i -eq 0) { $config.expected_instances - $config.expected_components + 1 } else { 1 }
        }
        if ($Run.mode -eq 'physics_kinematic') { $snapshot.simulating_physics = $true }
        if ($Run.mode -in @('rock_unlit', 'flat_water')) {
            # Also preserve an unselected slot so material nulls cannot change the whole component.
            $snapshot.material_paths += '/Game/Unrelated.Unrelated'
        }
        $after = [ordered]@{}
        foreach ($key in $snapshot.Keys) {
            if ($snapshot[$key] -is [array]) { $after[$key] = @($snapshot[$key] | ForEach-Object { $_ }) }
            else { $after[$key] = $snapshot[$key] }
        }
        $selectedSlots = @()
        if ($Run.mode -in @('water_hidden', 'vegetation_hidden')) { $after.visible = $false }
        if ($Run.mode -eq 'physics_kinematic') { $after.simulating_physics = $false }
        if ($Run.mode -in @('rock_unlit', 'flat_water')) {
            $selectedSlots = @(0)
            $after.material_paths[0] = $config.replacement_material
        }
        $rows += [ordered]@{
            schema_version = 1; mode = $Run.mode; run_id = $Run.run_id; config_sha256 = $Run.config_sha256
            component = "/Game/SeaplaneVR/Maps/L_Island.L_Island:PersistentLevel.Actor$i.Mesh"
            selected_material_slots = $selectedSlots; before = $snapshot; after = $after
        }
    }
    $waterBefore = [ordered]@{
        provider = '/Game/SeaplaneVR/Maps/L_Island.L_Island.WaterSurfaceSubsystem.DefaultFlatWater'
        mpc_present = $true; wave_amplitude_present = $true; wave_amplitude = 0.37
        samples = @(foreach ($index in 0..2) {
            [ordered]@{ z_cm = 0; normal = 'X=0.000 Y=0.000 Z=1.000'; velocity_cm_s = 'X=0.000 Y=0.000 Z=0.000' }
        })
    }
    $waterAfter = $waterBefore | ConvertTo-Json -Depth 8 | ConvertFrom-Json
    if ($Run.mode -eq 'flat_water') {
        $waterAfter.provider = '/Game/SeaplaneVR/Maps/L_Island.L_Island.WaterSurfaceSubsystem.DiagnosticFlatWater'
        $waterAfter.wave_amplitude = 0
        foreach ($sample in $waterAfter.samples) { $sample.z_cm = $config.sea_level_cm }
    }
    return [ordered]@{
        components = $rows
        ack = [ordered]@{
            schema_version = 1; mode = $Run.mode; run_id = $Run.run_id; config_sha256 = $Run.config_sha256
            map = $config.expected_map; status = 'PASS'; expected_components = $config.expected_components
            applied_components = $config.expected_components; expected_instances = $config.expected_instances
            applied_instances = $config.expected_instances; component_records = $rows.Count; out_of_scope_changes = 0; error = ''
            comparison_batches = 1; component_comparisons = 100; acceptance_eligible = $false
            unselected_component_comparisons = 100 - $rows.Count
            observable_fields = 'visible,hidden_in_game,owner_hidden,render_in_main_pass,registered,collision_enabled,simulating_physics,mesh_path,instance_count,material_paths,provider_identity,three_fixed_time_provider_samples,mpc_wave_amplitude'
            water_before = $waterBefore; water_after = $waterAfter
        }
    }
}
function Write-NullFixtureLog($Evidence, [string]$Path) {
    $lines = @($Evidence.components | ForEach-Object { 'LogSeaplaneVR: SEAPLANE_NULL_COMPONENT ' + ($_ | ConvertTo-Json -Depth 8 -Compress) })
    $lines += 'LogSeaplaneVR: SEAPLANE_NULL_ACK ' + ($Evidence.ack | ConvertTo-Json -Depth 8 -Compress)
    [IO.File]::WriteAllLines($Path, [string[]]$lines)
}

try {
    $realRoot = [IO.Path]::GetFullPath((Join-Path $nullTestHere '../..'))
    foreach ($relative in @('scripts/game/game_tunables.json', 'scripts/game/null_modes.ps1', 'scripts/game/launch.ps1',
                            'scripts/game/author_null_materials_mcp.py', 'scripts/game/author_null_materials_mcp.ps1', 'gates/level_audit.json')) {
        $destination = Join-Path $fixtureRoot $relative
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destination) | Out-Null
        Copy-Item -LiteralPath (Join-Path $realRoot $relative) -Destination $destination
    }
    $tunablesFile = Join-Path $fixtureRoot 'scripts/game/game_tunables.json'
    $tunablesText = [IO.File]::ReadAllText($tunablesFile)
    $settings = ($tunablesText | ConvertFrom-Json).diagnostics.null_modes
    Write-NullFixture (Join-Path $fixtureRoot 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap')
    foreach ($mode in $settings.modes.PSObject.Properties) {
        foreach ($key in @('material_paths', 'mesh_paths', 'replacement_material', 'water_mpc')) {
            if ($key -in $mode.Value.PSObject.Properties.Name) {
                foreach ($path in @($mode.Value.$key)) {
                    Write-NullFixture (Join-Path $fixtureRoot ('unreal/SeaplaneVR/Content/' + $path.Substring(6).Split('.')[0] + '.uasset'))
                }
            }
        }
    }
    $materialProof = Get-Content -LiteralPath (Join-Path $realRoot 'gates/null_materials.json') -Raw | ConvertFrom-Json
    foreach ($row in @($materialProof.sources) + @($materialProof.outputs)) {
        $relative = $row.path.Substring($realRoot.Length).TrimStart('\', '/')
        $row.path = Join-Path $fixtureRoot $relative
        Write-NullFixture $row.path
        $row.sha256 = (Get-FileHash -LiteralPath $row.path -Algorithm SHA256).Hash
    }
    Write-SeaplaneNullJson $materialProof (Join-Path $fixtureRoot 'gates/null_materials.json')
    $canonical = @('perf/latest.json', 'renders/game/_manifest.json', 'renders/game/aerial.png')
    foreach ($path in $canonical) { Write-NullFixture (Join-Path $fixtureRoot $path) 'canonical sentinel' }

    $runs = @{}
    foreach ($mode in $settings.modes.PSObject.Properties.Name) {
        $run = New-SeaplaneNullRun -GameRoot $fixtureRoot -Mode $mode -Purpose 'selftest'
        $runs[$mode] = $run
        $arguments = @(Get-SeaplaneNullArguments $run)
        Assert-NullTest ($arguments.Count -eq 3 -and $arguments[0].Contains($run.config_path)) 'Runtime CLI binding failed.'
        Assert-NullTest ($run.directory.StartsWith((Join-Path $fixtureRoot 'diagnostics/null-modes')) -and
            $run.acceptance_eligible -eq $false) 'Diagnostic output isolation failed.'
        $log = Join-Path $run.directory 'runtime.log'
        Write-NullFixtureLog (New-NullFixtureEvidence $run) $log
        $ack = Complete-SeaplaneNullRun -Run $run -LogPaths @($log)
        Assert-NullTest ($ack.status -eq 'DIAGNOSTIC_COMPLETE' -and -not $ack.acceptance_eligible) "Valid $mode ACK rejected."
    }
    $run = $runs.water_hidden
    $log = Join-Path $run.directory 'runtime.log'
    foreach ($case in @('wrong_run', 'wrong_hash', 'wrong_map', 'wrong_count', 'scope_change', 'runtime_fail',
                        'duplicate_component', 'wrong_material', 'unmeasured_scope', 'acceptance_enabled')) {
        $evidence = New-NullFixtureEvidence $run
        switch ($case) {
            wrong_run { $evidence.ack.run_id = 'old-run' }
            wrong_hash { $evidence.ack.config_sha256 = '0' * 64 }
            wrong_map { $evidence.ack.map = '/Game/Wrong' }
            wrong_count { $evidence.ack.applied_components = 2 }
            scope_change { $evidence.ack.out_of_scope_changes = 1 }
            runtime_fail { $evidence.ack.status = 'FAIL' }
            duplicate_component { $evidence.components[1].component = $evidence.components[0].component }
            wrong_material { $evidence.components[0].before.material_paths = @('/Game/Wrong.Wrong') }
            unmeasured_scope { $evidence.ack.comparison_batches = 0 }
            acceptance_enabled { $evidence.ack.acceptance_eligible = $true }
        }
        Write-NullFixtureLog $evidence $log
        Reject-NullTest { Complete-SeaplaneNullRun -Run $run -LogPaths @($log) } "Accepted $case evidence."
    }

    # Each active mode must perform its observable effect; an ACK saying PASS is insufficient.
    foreach ($mode in @('water_hidden', 'vegetation_hidden', 'rock_unlit', 'flat_water', 'physics_kinematic')) {
        $effectRun = $runs[$mode]
        $effectLog = Join-Path $effectRun.directory 'runtime.log'
        $evidence = New-NullFixtureEvidence $effectRun
        $evidence.components[0].after = $evidence.components[0].before
        Write-NullFixtureLog $evidence $effectLog
        Reject-NullTest { Complete-SeaplaneNullRun -Run $effectRun -LogPaths @($effectLog) } "Accepted absent $mode effect."
        foreach ($field in @('collision_enabled', 'owner_hidden', 'registered', 'mesh_path', 'instance_count')) {
            $evidence = New-NullFixtureEvidence $effectRun
            switch ($field) {
                collision_enabled { $evidence.components[0].after.collision_enabled = 3 }
                owner_hidden { $evidence.components[0].after.owner_hidden = $true }
                registered { $evidence.components[0].after.registered = $false }
                mesh_path { $evidence.components[0].after.mesh_path = '/Game/Wrong.Wrong' }
                instance_count { $evidence.components[0].after.instance_count++ }
            }
            Write-NullFixtureLog $evidence $effectLog
            Reject-NullTest { Complete-SeaplaneNullRun -Run $effectRun -LogPaths @($effectLog) } "Accepted $mode out-of-scope $field change."
        }
    }
    foreach ($mode in @('rock_unlit', 'flat_water')) {
        $effectRun = $runs[$mode]; $effectLog = Join-Path $effectRun.directory 'runtime.log'
        foreach ($case in @('unselected_material', 'missing_selected_slot', 'duplicate_selected_slot')) {
            $evidence = New-NullFixtureEvidence $effectRun
            switch ($case) {
                unselected_material { $evidence.components[0].after.material_paths[1] = '/Game/Wrong.Wrong' }
                missing_selected_slot { $evidence.components[0].selected_material_slots = @() }
                duplicate_selected_slot { $evidence.components[0].selected_material_slots = @(0, 0) }
            }
            Write-NullFixtureLog $evidence $effectLog
            Reject-NullTest { Complete-SeaplaneNullRun -Run $effectRun -LogPaths @($effectLog) } "Accepted $mode $case."
        }
    }
    foreach ($case in @('provider', 'mpc', 'amplitude', 'sample_height', 'sample_normal', 'sample_velocity', 'sample_count')) {
        $effectRun = $runs.flat_water; $effectLog = Join-Path $effectRun.directory 'runtime.log'
        $evidence = New-NullFixtureEvidence $effectRun
        switch ($case) {
            provider { $evidence.ack.water_after.provider = $evidence.ack.water_before.provider }
            mpc { $evidence.ack.water_after.mpc_present = $false }
            amplitude { $evidence.ack.water_after.wave_amplitude = 0.37 }
            sample_height { $evidence.ack.water_after.samples[1].z_cm = 10 }
            sample_normal { $evidence.ack.water_after.samples[1].normal = 'X=0.100 Y=0.000 Z=1.000' }
            sample_velocity { $evidence.ack.water_after.samples[1].velocity_cm_s = 'X=1.000 Y=0.000 Z=0.000' }
            sample_count { $evidence.ack.water_after.samples = @($evidence.ack.water_after.samples[0..1]) }
        }
        Write-NullFixtureLog $evidence $effectLog
        Reject-NullTest { Complete-SeaplaneNullRun -Run $effectRun -LogPaths @($effectLog) } "Accepted flat_water $case tamper."
    }
    foreach ($mode in @('disabled', 'water_hidden', 'vegetation_hidden', 'rock_unlit', 'physics_kinematic')) {
        $effectRun = $runs[$mode]; $effectLog = Join-Path $effectRun.directory 'runtime.log'
        foreach ($case in @('provider', 'amplitude', 'sample')) {
            $evidence = New-NullFixtureEvidence $effectRun
            switch ($case) {
                provider { $evidence.ack.water_after.provider = '/Game/Wrong.Provider' }
                amplitude { $evidence.ack.water_after.wave_amplitude = 99 }
                sample { $evidence.ack.water_after.samples[0].z_cm = 99 }
            }
            Write-NullFixtureLog $evidence $effectLog
            Reject-NullTest { Complete-SeaplaneNullRun -Run $effectRun -LogPaths @($effectLog) } "Accepted $mode out-of-scope water $case change."
        }
    }
    $effectRun = $runs.water_hidden; $effectLog = Join-Path $effectRun.directory 'runtime.log'
    foreach ($case in @('string_boolean', 'missing_snapshot_field', 'unselected_accounting', 'missing_water', 'acceptance_integer')) {
        $evidence = New-NullFixtureEvidence $effectRun
        switch ($case) {
            string_boolean { $evidence.components[0].after.visible = 'false' }
            missing_snapshot_field { $evidence.components[0].after.Remove('registered') }
            unselected_accounting { $evidence.ack.unselected_component_comparisons = 100 }
            missing_water { $evidence.ack.Remove('water_after') }
            acceptance_integer { $evidence.ack.acceptance_eligible = 0 }
        }
        Write-NullFixtureLog $evidence $effectLog
        Reject-NullTest { Complete-SeaplaneNullRun -Run $effectRun -LogPaths @($effectLog) } "Accepted $case effect proof."
    }
    Write-NullFixture $log ''
    Assert-NullTest ($null -eq (Complete-SeaplaneNullRun -Run $run -LogPaths @($log) -AllowMissing)) 'Polling missing ACK must wait.'
    Reject-NullTest { Complete-SeaplaneNullRun -Run $run -LogPaths @($log) } 'Missing ACK accepted.'
    Write-NullFixtureLog (New-NullFixtureEvidence $run) $log
    Add-Content -LiteralPath $log -Value ((Get-Content -LiteralPath $log)[-1])
    Reject-NullTest { Complete-SeaplaneNullRun -Run $run -LogPaths @($log) } 'Duplicate ACK accepted.'
    Write-NullFixtureLog (New-NullFixtureEvidence $run) $log
    $originalConfig = [IO.File]::ReadAllBytes($run.config_path)
    Add-Content -LiteralPath $log -Value 'LogSeaplaneNullModes: Error: SEAPLANE_NULL_FAILED late aircraft scope change'
    Reject-NullTest { Complete-SeaplaneNullRun -Run $run -LogPaths @($log) } 'Late runtime failure accepted after PASS ACK.'
    Write-NullFixtureLog (New-NullFixtureEvidence $run) $log
    Add-Content -LiteralPath $run.config_path -Value ' '
    Reject-NullTest { Complete-SeaplaneNullRun -Run $run -LogPaths @($log) } 'Mutated config accepted.'
    [IO.File]::WriteAllBytes($run.config_path, $originalConfig)
    Add-Content -LiteralPath $tunablesFile -Value ' '
    Reject-NullTest { Complete-SeaplaneNullRun -Run $run -LogPaths @($log) } 'Mutated source accepted.'
    [IO.File]::WriteAllText($tunablesFile, $tunablesText)
    Reject-NullTest { New-SeaplaneNullRun -GameRoot $fixtureRoot -Mode 'water_hidden,rock_unlit' } 'Combined modes accepted.'
    Reject-NullTest { New-SeaplaneNullRun -GameRoot $fixtureRoot -Mode '' } 'Implicit mode accepted.'
    Reject-NullTest { New-SeaplaneNullRun -GameRoot $fixtureRoot -Mode 'disabled' -ParentDirectory (Join-Path $fixtureRoot 'perf') } 'Canonical output escape accepted.'
    foreach ($row in @($materialProof.sources[0], $materialProof.outputs[0])) {
        Add-Content -LiteralPath $row.path -Value 'changed'
        Reject-NullTest { New-SeaplaneNullRun -GameRoot $fixtureRoot -Mode 'rock_unlit' } 'Stale material source/output accepted.'
        Write-NullFixture $row.path
    }
    $package = Join-Path $fixtureRoot 'fake-package'
    Write-NullFixture (Join-Path $package 'SeaplaneVR.exe') 'Never executed: DryRun fixture only.'
    Write-NullFixture (Join-Path $package 'SeaplaneVR/Binaries/Win64/SeaplaneVR.exe') 'Never executed: DryRun renderer fixture only.'
    $baseline = & (Join-Path $fixtureRoot 'scripts/game/launch.ps1') -PackagedBuild $package -Flat -DryRun
    Assert-NullTest (($baseline -join '') -match 'args=-log -nohmd$') 'Default flat launcher arguments changed.'
    $diagnostic = & (Join-Path $fixtureRoot 'scripts/game/launch.ps1') -PackagedBuild $package -Flat -DiagnosticMode disabled -DryRun
    Assert-NullTest (($diagnostic -join '') -match 'SeaplaneNullConfigHash=[0-9A-F]{64}') 'Diagnostic launcher CLI missing.'
    # The real generator is pure Python; exercise its semantic freshness in the temporary tree.
    foreach ($name in @('make_shot_specs.py', 'shots.json')) {
        Copy-Item -LiteralPath (Join-Path $nullTestHere $name) -Destination (Join-Path $fixtureRoot ('scripts/game/' + $name))
    }
    $python = (Get-Content -LiteralPath (Join-Path $nullTestHere 'env.json') -Raw | ConvertFrom-Json).python
    $generator = Join-Path $fixtureRoot 'scripts/game/make_shot_specs.py'
    & $python $generator | Out-Null
    Assert-NullTest ($LASTEXITCODE -eq 0) 'Initial semantic shot generation failed.'
    $specFiles = @(Get-ChildItem -LiteralPath (Join-Path $fixtureRoot 'scripts/game/specs') -Filter 'LS_Shot_*.json' -File)
    Assert-NullTest ($specFiles.Count -eq 3) 'Expected three semantic shot specs.'
    $specBefore = @{}
    foreach ($file in $specFiles) {
        $specBefore[$file.FullName] = @((Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash, $file.LastWriteTimeUtc.Ticks)
    }
    $changedTunables = $tunablesText | ConvertFrom-Json
    $changedTunables.diagnostics.null_modes.modes.water_hidden.expected_components = 123
    Write-SeaplaneNullJson $changedTunables $tunablesFile
    & $python $generator | Out-Null
    Assert-NullTest ($LASTEXITCODE -eq 0) 'Diagnostic-only semantic shot generation failed.'
    foreach ($file in $specFiles) {
        $fresh = Get-Item -LiteralPath $file.FullName
        Assert-NullTest ((Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ceq $specBefore[$file.FullName][0] -and
            $fresh.LastWriteTimeUtc.Ticks -eq $specBefore[$file.FullName][1]) 'Diagnostic-only config edit changed shot bytes/mtime.'
    }
    $changedTunables.exposure.ev100 += 1.0
    Write-SeaplaneNullJson $changedTunables $tunablesFile
    & $python $generator | Out-Null
    Assert-NullTest ($LASTEXITCODE -eq 0) 'Exposure semantic shot generation failed.'
    foreach ($file in $specFiles) {
        $fresh = Get-Item -LiteralPath $file.FullName
        Assert-NullTest ((Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -cne $specBefore[$file.FullName][0] -and
            $fresh.LastWriteTimeUtc.Ticks -gt $specBefore[$file.FullName][1]) 'Exposure edit failed to update shot bytes/mtime.'
    }
    foreach ($path in $canonical) {
        Assert-NullTest ([IO.File]::ReadAllText((Join-Path $fixtureRoot $path)) -ceq 'canonical sentinel') 'Canonical evidence was modified.'
    }
    $stationary = [pscustomobject]@{ available = $true; samples = 5100; axes = [pscustomobject]@{
        x = [pscustomobject]@{ min_cm = 10.0; max_cm = 10.001; span_cm = 0.001 }
        y = [pscustomobject]@{ min_cm = 20.0; max_cm = 20.0; span_cm = 0.0 }
        z = [pscustomobject]@{ min_cm = 30.0; max_cm = 30.0; span_cm = 0.0 }
    } }
    Assert-NullTest ((Assert-SeaplaneNullStationaryCamera $stationary 5100).stationary_verified) 'Stationary kinematic camera rejected.'
    Reject-NullTest { Assert-SeaplaneNullStationaryCamera $stationary 5101 } 'Incomplete kinematic camera accepted.'
    Reject-NullTest { Assert-SeaplaneNullStationaryCamera $null 5100 } 'Missing kinematic camera accepted.'
    $stationary.axes.x.max_cm = 12.0; $stationary.axes.x.span_cm = 2.0
    Reject-NullTest { Assert-SeaplaneNullStationaryCamera $stationary 5100 } 'Moving kinematic camera accepted.'
    $stationary.axes.x.span_cm = [double]::NaN
    Reject-NullTest { Assert-SeaplaneNullStationaryCamera $stationary 5100 } 'Nonfinite kinematic camera accepted.'
    # Execute only the actual argument branch extracted from the wrapper; never invoke its launcher.
    $tokens = $null; $parseErrors = $null
    $perfAst = [Management.Automation.Language.Parser]::ParseFile((Join-Path $nullTestHere 'perf_probe.ps1'), [ref]$tokens, [ref]$parseErrors)
    $motionBranches = @($perfAst.FindAll({ param($node)
        $node -is [Management.Automation.Language.IfStatementAst] -and
        $node.Extent.Text -match 'summaryArgs \+= "--require-motion"'
    }, $true))
    Assert-NullTest ($motionBranches.Count -eq 1) 'Expected one perf motion-policy branch.'
    foreach ($case in @(@('autofly', '', $true), @('sequence', '', $true), @('static', '', $false),
                        @('autofly', 'disabled', $true), @('autofly', 'water_hidden', $true),
                        @('autofly', 'physics_kinematic', $false))) {
        $Mode = $case[0]; $DiagnosticMode = $case[1]; $summaryArgs = @()
        . ([scriptblock]::Create($motionBranches[0].Extent.Text))
        Assert-NullTest (($summaryArgs -contains '--require-motion') -eq $case[2]) "Wrong perf motion policy for $Mode/$DiagnosticMode."
    }
    foreach ($script in @('null_modes.ps1', 'null_modes_selftest.ps1', 'launch.ps1', 'capture_shots.ps1', 'perf_probe.ps1')) {
        $tokens = $null; $parseErrors = $null
        [Management.Automation.Language.Parser]::ParseFile((Join-Path $nullTestHere $script), [ref]$tokens, [ref]$parseErrors) | Out-Null
        Assert-NullTest ($parseErrors.Count -eq 0) "PowerShell syntax error in $script."
    }
    Write-Output "NULL_MODES_SELFTEST PASS checks=$script:nullChecks engines_started=0 acceptance_eligible=false"
} finally {
    if ((Test-Path -LiteralPath $fixtureRoot -PathType Container) -and
        $fixtureRoot.StartsWith($safePrefix, [StringComparison]::OrdinalIgnoreCase)) {
        Remove-Item -LiteralPath $fixtureRoot -Recurse -Force
    }
}
