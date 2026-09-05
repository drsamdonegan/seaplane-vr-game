# Opt-in runtime diagnostics only. Dot-source this adapter; it never starts an engine.
# Normal launch/capture/perf paths do not call it or acquire null-mode arguments.

function Write-SeaplaneNullJson($Value, [string]$Path) {
    [IO.File]::WriteAllText($Path, ($Value | ConvertTo-Json -Depth 14) + "`n", (New-Object Text.UTF8Encoding($false)))
}

function Assert-SeaplaneNullInteger($Value, [string]$Name, [int]$Minimum = 0) {
    if (($Value -isnot [int] -and $Value -isnot [long]) -or $Value -lt $Minimum) {
        throw "Null diagnostic $Name must be an integer >= $Minimum."
    }
}

function Assert-SeaplaneNullObjectPath($Value) {
    if ($Value -isnot [string] -or $Value -cnotmatch '^/Game/[A-Za-z0-9_/]+\.[A-Za-z0-9_]+$') {
        throw "Null diagnostic requires an exact /Game UObject path: $Value"
    }
}

function Assert-SeaplaneNullFields($Value, [string[]]$Expected, [string]$Name) {
    if ($null -eq $Value) { throw "Missing null diagnostic $Name." }
    $keys = if ($Value -is [Collections.IDictionary]) { @($Value.Keys) } else { @($Value.PSObject.Properties.Name) }
    if ($keys.Count -ne $Expected.Count -or @($Expected | Where-Object { $_ -cnotin $keys }).Count -ne 0) {
        throw "Null diagnostic $Name has an unexpected field inventory."
    }
}

function Assert-SeaplaneNullBoolean($Value, [string]$Name) {
    if ($Value -isnot [bool]) { throw "Null diagnostic $Name must be Boolean." }
}

function Assert-SeaplaneNullNumber($Value, [string]$Name) {
    if ($null -eq $Value -or $Value -is [string] -or $Value -is [bool] -or
        ($Value -isnot [int] -and $Value -isnot [long] -and $Value -isnot [double] -and $Value -isnot [decimal]) -or
        [double]::IsNaN([double]$Value) -or [double]::IsInfinity([double]$Value)) {
        throw "Null diagnostic $Name must be finite numeric data."
    }
}

function Get-SeaplaneNullVector($Value, [string]$Name) {
    $number = '([+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?)'
    if ($Value -isnot [string] -or $Value -cnotmatch "^X=$number Y=$number Z=$number`$") {
        throw "Null diagnostic $Name must be a finite Unreal XYZ vector."
    }
    foreach ($index in 1..3) {
        $coordinate = [double]::Parse($Matches[$index], [Globalization.CultureInfo]::InvariantCulture)
        Assert-SeaplaneNullNumber $coordinate $Name
        $coordinate
    }
}

function Assert-SeaplaneNullSnapshot($Snapshot) {
    Assert-SeaplaneNullFields $Snapshot @('visible', 'hidden_in_game', 'owner_hidden', 'render_in_main_pass',
        'registered', 'simulating_physics', 'collision_enabled', 'mesh_path', 'instance_count', 'material_paths') 'component snapshot'
    foreach ($key in @('visible', 'hidden_in_game', 'owner_hidden', 'render_in_main_pass', 'registered', 'simulating_physics')) {
        Assert-SeaplaneNullBoolean $Snapshot.$key $key
    }
    Assert-SeaplaneNullInteger $Snapshot.collision_enabled 'collision_enabled'
    Assert-SeaplaneNullInteger $Snapshot.instance_count 'instance_count'
    if ($Snapshot.mesh_path -isnot [string] -or $Snapshot.material_paths -isnot [array]) {
        throw 'Null diagnostic mesh/material snapshot types are invalid.'
    }
    foreach ($material in $Snapshot.material_paths) {
        if ($material -isnot [string]) { throw 'Null diagnostic material snapshot contains a non-string path.' }
    }
}

function Assert-SeaplaneNullWater($Water) {
    $fields = @('provider', 'mpc_present', 'wave_amplitude_present', 'samples')
    if ($null -ne $Water -and $Water.wave_amplitude_present -is [bool] -and $Water.wave_amplitude_present) {
        $fields += 'wave_amplitude'
    }
    Assert-SeaplaneNullFields $Water $fields 'water snapshot'
    Assert-SeaplaneNullBoolean $Water.mpc_present 'mpc_present'
    Assert-SeaplaneNullBoolean $Water.wave_amplitude_present 'wave_amplitude_present'
    if ($Water.provider -isnot [string] -or -not $Water.provider -or $Water.samples -isnot [array] -or
        $Water.samples.Count -ne 3 -or ($Water.wave_amplitude_present -and -not $Water.mpc_present)) {
        throw 'Null diagnostic water snapshot lacks its provider, three samples or consistent MPC flags.'
    }
    if ($Water.wave_amplitude_present) { Assert-SeaplaneNullNumber $Water.wave_amplitude 'wave_amplitude' }
    foreach ($sample in $Water.samples) {
        Assert-SeaplaneNullFields $sample @('z_cm', 'normal', 'velocity_cm_s') 'water sample'
        Assert-SeaplaneNullNumber $sample.z_cm 'water z_cm'
        $null = @(Get-SeaplaneNullVector $sample.normal 'water normal')
        $null = @(Get-SeaplaneNullVector $sample.velocity_cm_s 'water velocity')
    }
}

function Assert-SeaplaneNullEffects($Run, $Ack, [object[]]$Components) {
    $observable = 'visible,hidden_in_game,owner_hidden,render_in_main_pass,registered,collision_enabled,simulating_physics,mesh_path,instance_count,material_paths,provider_identity,three_fixed_time_provider_samples,mpc_wave_amplitude'
    if ($Ack.observable_fields -cne $observable) { throw 'Runtime null observable-field inventory is incomplete.' }
    Assert-SeaplaneNullInteger $Ack.unselected_component_comparisons 'unselected_component_comparisons'
    $expectedBatches = if ($Run.mode -eq 'physics_kinematic') { $Components.Count } else { 1 }
    if ($Ack.comparison_batches -ne $expectedBatches -or
        $Ack.component_comparisons -ne ($Ack.unselected_component_comparisons + $Components.Count)) {
        throw 'Runtime null comparison accounting does not cover selected and unselected components.'
    }
    $seenMaterials = @(); $seenMeshes = @(); $instances = 0
    foreach ($row in $Components) {
        Assert-SeaplaneNullFields $row @('schema_version', 'mode', 'run_id', 'config_sha256', 'component',
            'selected_material_slots', 'before', 'after') 'component record'
        Assert-SeaplaneNullSnapshot $row.before
        Assert-SeaplaneNullSnapshot $row.after
        if ($row.component -isnot [string] -or -not $row.component -or $row.selected_material_slots -isnot [array]) {
            throw 'Runtime null component identity or material-slot array is invalid.'
        }
        $before = $row.before; $after = $row.after
        $hide = $Run.mode -in @('water_hidden', 'vegetation_hidden')
        $physics = $Run.mode -eq 'physics_kinematic'
        $replace = $Run.mode -in @('rock_unlit', 'flat_water')
        if ($Run.mode -ne 'physics_kinematic' -and
            (-not $before.visible -or $before.hidden_in_game -or $before.owner_hidden -or
             -not $before.registered -or -not $before.render_in_main_pass)) {
            throw 'Runtime null selected a component that was not rendered before the effect.'
        }
        foreach ($key in @('hidden_in_game', 'owner_hidden', 'render_in_main_pass', 'registered',
                            'collision_enabled', 'mesh_path', 'instance_count')) {
            if ($before.$key -cne $after.$key) { throw "Runtime null changed out-of-scope component field: $key" }
        }
        if (($hide -and (-not $before.visible -or $after.visible)) -or
            (-not $hide -and $before.visible -ne $after.visible)) {
            throw 'Runtime null visibility effect is absent or out of scope.'
        }
        if (($physics -and (-not $before.simulating_physics -or $after.simulating_physics)) -or
            (-not $physics -and $before.simulating_physics -ne $after.simulating_physics)) {
            throw 'Runtime null physics effect is absent or out of scope.'
        }
        $expectedSlots = @()
        if ($Run.mode -in @('water_hidden', 'rock_unlit', 'flat_water')) {
            for ($slot = 0; $slot -lt $before.material_paths.Count; $slot++) {
                if ($before.material_paths[$slot] -cin $Run.config.material_paths) {
                    $seenMaterials += $before.material_paths[$slot]
                    if ($replace) { $expectedSlots += $slot }
                } elseif ($Run.mode -eq 'water_hidden' -and $before.material_paths[$slot]) {
                    throw 'Water hiding affects an out-of-scope material slot.'
                }
            }
        }
        foreach ($slot in $row.selected_material_slots) { Assert-SeaplaneNullInteger $slot 'selected_material_slot' }
        if ($row.selected_material_slots.Count -ne $expectedSlots.Count -or
            ($row.selected_material_slots -join ',') -cne ($expectedSlots -join ',')) {
            throw 'Runtime null selected-material-slot inventory is not exact.'
        }
        if ($before.material_paths.Count -ne $after.material_paths.Count) { throw 'Runtime null material-slot count changed.' }
        for ($slot = 0; $slot -lt $before.material_paths.Count; $slot++) {
            $expectedMaterial = if ($slot -in $expectedSlots) { $Run.config.replacement_material } else { $before.material_paths[$slot] }
            if ($after.material_paths[$slot] -cne $expectedMaterial) { throw 'Runtime null material replacement is absent or out of scope.' }
        }
        if ($Run.mode -eq 'vegetation_hidden') {
            if ($before.instance_count -le 0) { throw 'Runtime null vegetation scope has no instances.' }
            $seenMeshes += $before.mesh_path
            $instances += $before.instance_count
        }
    }
    foreach ($spec in @(@('material_paths', $seenMaterials), @('mesh_paths', $seenMeshes))) {
        $key = $spec[0]
        if ($key -in $Run.config.Keys) {
            $seen = @($spec[1] | Sort-Object -Unique)
            if ($seen.Count -ne @($Run.config[$key]).Count -or
                @($Run.config[$key] | Where-Object { $_ -cnotin $seen }).Count -ne 0) {
                throw "Runtime null observations do not cover every configured $key identity."
            }
        }
    }
    if ($instances -ne $Run.config.expected_instances) { throw 'Runtime null observed instance total does not match the request.' }
    Assert-SeaplaneNullWater $Ack.water_before
    Assert-SeaplaneNullWater $Ack.water_after
    $before = $Ack.water_before; $after = $Ack.water_after
    if ($Run.mode -eq 'flat_water') {
        if (-not $before.mpc_present -or -not $before.wave_amplitude_present -or
            -not $after.mpc_present -or -not $after.wave_amplitude_present -or $after.wave_amplitude -ne 0 -or
            $before.provider -ceq $after.provider -or -not $after.provider.EndsWith('.DiagnosticFlatWater', [StringComparison]::Ordinal)) {
            throw 'Flat-water provider/MPC effect is absent or invalid.'
        }
        foreach ($sample in $after.samples) {
            $normal = @(Get-SeaplaneNullVector $sample.normal 'flat normal')
            $velocity = @(Get-SeaplaneNullVector $sample.velocity_cm_s 'flat velocity')
            if ($sample.z_cm -ne $Run.config.sea_level_cm -or $normal[0] -ne 0 -or $normal[1] -ne 0 -or
                $normal[2] -ne 1 -or @($velocity | Where-Object { $_ -ne 0 }).Count -ne 0) {
                throw 'Flat-water samples are not the requested stationary level plane.'
            }
        }
    } else {
        foreach ($key in @('provider', 'mpc_present', 'wave_amplitude_present')) {
            if ($before.$key -cne $after.$key) { throw "Runtime null changed out-of-scope water field: $key" }
        }
        if ($before.wave_amplitude_present -and $before.wave_amplitude -ne $after.wave_amplitude) {
            throw 'Runtime null changed out-of-scope water amplitude.'
        }
        for ($index = 0; $index -lt 3; $index++) {
            foreach ($key in @('z_cm', 'normal', 'velocity_cm_s')) {
                if ($before.samples[$index].$key -cne $after.samples[$index].$key) {
                    throw 'Runtime null changed an out-of-scope water sample.'
                }
            }
        }
    }
}

function Get-SeaplaneNullMaterialInputs([string]$GameRoot) {
    $proofPath = Join-Path $GameRoot 'gates/null_materials.json'
    $proof = Get-Content -LiteralPath $proofPath -Raw | ConvertFrom-Json
    $author = Join-Path $GameRoot 'scripts/game/author_null_materials_mcp.py'
    if ($proof.result.status -cne 'PASS' -or $proof.result.acceptance_eligible -ne $false -or
        (Get-FileHash -LiteralPath $author -Algorithm SHA256).Hash -ine $proof.script_sha256) {
        throw 'Null diagnostic material authoring evidence is missing, failed, or stale.'
    }
    $content = Join-Path $GameRoot 'unreal/SeaplaneVR/Content/SeaplaneVR'
    $expected = @('Environment/Materials/M_Rock_Island.uasset', 'Environment/Materials/MI_Rock_Island.uasset',
                  'Environment/Materials/M_Water_Island.uasset', 'Environment/Materials/MI_Water_Island.uasset',
                  'Diagnostics/Materials/M_NullRockUnlit.uasset', 'Diagnostics/Materials/MI_NullRockUnlit.uasset',
                  'Diagnostics/Materials/M_NullWaterFlat.uasset', 'Diagnostics/Materials/MI_NullWaterFlat.uasset') |
        ForEach-Object { [IO.Path]::GetFullPath((Join-Path $content $_)) }
    $rows = @($proof.sources) + @($proof.outputs)
    $actual = @($rows | ForEach-Object { [IO.Path]::GetFullPath($_.path) })
    if (@($proof.sources).Count -ne 4 -or @($proof.outputs).Count -ne 4 -or
        @($actual | Sort-Object -Unique).Count -ne 8 -or (Compare-Object $expected $actual)) {
        throw 'Null diagnostic material evidence must bind exactly four source and four output assets.'
    }
    foreach ($row in $rows) {
        if ($row.sha256 -notmatch '^[0-9a-fA-F]{64}$' -or
            (Get-FileHash -LiteralPath $row.path -Algorithm SHA256).Hash -ine $row.sha256) {
            throw "Stale null diagnostic material source/output: $($row.path)"
        }
    }
    return @($proofPath, $author, (Join-Path $GameRoot 'scripts/game/author_null_materials_mcp.ps1')) + $actual
}

function Get-SeaplaneNullScope([string]$GameRoot, [string]$Mode) {
    if ($Mode -cnotin @('disabled', 'water_hidden', 'vegetation_hidden', 'rock_unlit', 'flat_water', 'physics_kinematic')) {
        throw "Choose exactly one explicit null diagnostic mode; got '$Mode'."
    }
    $tunables = Get-Content -LiteralPath (Join-Path $GameRoot 'scripts/game/game_tunables.json') -Raw | ConvertFrom-Json
    $settings = $tunables.diagnostics.null_modes
    if ($settings.schema_version -ne 1 -or $settings.default_mode -cne 'disabled' -or
        $settings.acceptance_eligible -ne $false -or $settings.expected_map -cne '/Game/SeaplaneVR/Maps/L_Island') {
        throw 'Invalid null diagnostic policy/schema/map.'
    }
    $scope = $settings.modes.$Mode
    if ($Mode -in @('water_hidden', 'flat_water') -and $settings.PSObject.Properties.Name -contains 'water_scope_audit') {
        $waterAudit = $settings.water_scope_audit
        $fixedWaterAudit = 'docs/audits/2026-09-05-water-scope/engine/gates/mcp/water-current-scope-1/builder.json'
        if ($waterAudit.path -cne $fixedWaterAudit -or $waterAudit.sha256 -notmatch '^[0-9a-fA-F]{64}$' -or
            (Get-FileHash -LiteralPath (Join-Path $GameRoot $waterAudit.path) -Algorithm SHA256).Hash -ine $waterAudit.sha256) {
            throw 'Current water scope observation is missing or changed.'
        }
        $waterFacts = Get-Content -LiteralPath (Join-Path $GameRoot $waterAudit.path) -Raw | ConvertFrom-Json
        $waterMapRelative = 'unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap'
        $waterObservedScope = $waterFacts.scopes.$Mode
        if ($waterFacts.status -cne 'OBSERVABLE_WATER_SCOPE_AUDIT_COMPLETE' -or $waterFacts.acceptance_eligible -ne $false -or
            $waterFacts.expected_map -cne $settings.expected_map -or @($waterFacts.observation.enumeration_errors).Count -ne 0 -or
            (Get-FileHash -LiteralPath (Join-Path $GameRoot $waterMapRelative) -Algorithm SHA256).Hash -ine $waterFacts.input_sha256.$waterMapRelative -or
            @($waterObservedScope.unknown_observable_components).Count -ne 0 -or
            @($waterObservedScope.water_hide_mixed_material_components).Count -ne 0 -or
            $scope.expected_components -ne $waterObservedScope.observable_candidate_count -or
            (Compare-Object @($scope.material_paths | Sort-Object) @($waterObservedScope.candidate_material_paths | Sort-Object))) {
            throw 'Water scope must match the measured candidate identities on the unchanged saved map.'
        }
        # Registration remains unknown in Python. The native diagnostic still
        # validates its full rendered predicate, counts and coverage before effect.
    }
    elseif ($settings.scope_audit -cne 'gates/level_audit.json' -or
        $settings.scope_audit_sha256 -notmatch '^[0-9a-fA-F]{64}$' -or
        (Get-FileHash -LiteralPath (Join-Path $GameRoot $settings.scope_audit) -Algorithm SHA256).Hash -ine $settings.scope_audit_sha256) {
        throw 'Null diagnostic scope inventory hash changed; reconcile the explicit tunables scopes first.'
    }
    Assert-SeaplaneNullInteger $scope.expected_components 'expected_components'
    Assert-SeaplaneNullInteger $scope.expected_instances 'expected_instances'
    if (($Mode -eq 'disabled' -and $scope.expected_components -ne 0) -or
        ($Mode -ne 'disabled' -and $scope.expected_components -le 0) -or
        ($Mode -eq 'vegetation_hidden' -and $scope.expected_instances -le 0) -or
        ($Mode -ne 'vegetation_hidden' -and $scope.expected_instances -ne 0)) {
        throw 'Invalid null diagnostic component/instance scope.'
    }
    $config = [ordered]@{ schema_version = 1; mode = $Mode; expected_map = $settings.expected_map }
    $allowed = @('expected_components', 'expected_instances')
    if ($Mode -in @('water_hidden', 'rock_unlit', 'flat_water')) { $allowed += 'material_paths' }
    if ($Mode -eq 'vegetation_hidden') { $allowed += 'mesh_paths' }
    if ($Mode -in @('rock_unlit', 'flat_water')) { $allowed += 'replacement_material' }
    if ($Mode -eq 'flat_water') { $allowed += @('water_mpc', 'sea_level_cm') }
    if (@($scope.PSObject.Properties.Name | Where-Object { $_ -notin $allowed }).Count -gt 0) {
        throw 'Unexpected fields in null diagnostic scope; modes cannot be combined.'
    }
    foreach ($key in $allowed) {
        if ($key -notin $scope.PSObject.Properties.Name) { throw "Missing null diagnostic scope field: $key" }
        $config[$key] = $scope.$key
    }
    foreach ($key in @('material_paths', 'mesh_paths')) {
        if ($config.Contains($key)) {
            $paths = @($config[$key])
            if ($config[$key] -isnot [array] -or $paths.Count -eq 0 -or
                @($paths | Sort-Object -Unique).Count -ne $paths.Count) { throw "Invalid/duplicate $key." }
            foreach ($path in $paths) { Assert-SeaplaneNullObjectPath $path }
        }
    }
    foreach ($key in @('replacement_material', 'water_mpc')) {
        if ($config.Contains($key)) { Assert-SeaplaneNullObjectPath $config[$key] }
    }
    if ($Mode -eq 'flat_water' -and
        ($config.sea_level_cm -is [string] -or $null -eq $config.sea_level_cm -or
         [double]::IsNaN([double]$config.sea_level_cm) -or [double]::IsInfinity([double]$config.sea_level_cm))) {
        throw 'sea_level_cm must be finite numeric centimetres.'
    }
    return $config
}

function New-SeaplaneNullRun {
    param([Parameter(Mandatory)][string]$GameRoot, [Parameter(Mandatory)][string]$Mode,
          [ValidatePattern('^[a-z0-9_-]{1,32}$')][string]$Purpose = 'launch',
          [string[]]$Sources = @(), [string]$ParentDirectory = '')
    $scope = Get-SeaplaneNullScope $GameRoot $Mode
    $base = [IO.Path]::GetFullPath((Join-Path $GameRoot 'diagnostics/null-modes'))
    if (-not $ParentDirectory) { $ParentDirectory = $base }
    $parent = [IO.Path]::GetFullPath($ParentDirectory)
    if (-not $parent.Equals($base, [StringComparison]::OrdinalIgnoreCase) -and
        -not $parent.StartsWith($base.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Null diagnostic outputs must stay under diagnostics/null-modes.'
    }
    $runId = $Purpose + '-' + [Guid]::NewGuid().ToString('N')
    $directory = Join-Path $parent $runId
    $sourcePaths = @(
        (Join-Path $GameRoot 'scripts/game/game_tunables.json'),
        (Join-Path $GameRoot 'scripts/game/null_modes.ps1'),
        (Join-Path $GameRoot 'gates/level_audit.json'),
        (Join-Path $GameRoot 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap')
    ) + $Sources
    foreach ($key in @('material_paths', 'mesh_paths', 'replacement_material', 'water_mpc')) {
        if ($scope.Contains($key)) {
            foreach ($objectPath in @($scope[$key])) {
                $package = $objectPath.Substring(6).Split('.')[0]
                $sourcePaths += Join-Path $GameRoot ("unreal/SeaplaneVR/Content/" + $package + '.uasset')
            }
        }
    }
    if ($Mode -in @('rock_unlit', 'flat_water')) { $sourcePaths += @(Get-SeaplaneNullMaterialInputs $GameRoot) }
    $configDirectory = Join-Path $GameRoot 'unreal/SeaplaneVR/Config'
    if (Test-Path -LiteralPath $configDirectory -PathType Container) {
        $sourcePaths += @(Get-ChildItem -LiteralPath $configDirectory -Filter '*.ini' -File | ForEach-Object FullName)
    }
    $runtimeSource = Join-Path $GameRoot 'unreal/SeaplaneVR/Source/SeaplaneVR'
    if (Test-Path -LiteralPath $runtimeSource -PathType Container) {
        $sourcePaths += @(Get-ChildItem -LiteralPath $runtimeSource -Recurse -File |
            Where-Object Extension -In @('.h', '.cpp', '.cs') | ForEach-Object FullName)
    }
    $bindings = @($sourcePaths | Sort-Object -Unique | ForEach-Object {
        $file = Get-Item -LiteralPath $_ -ErrorAction Stop
        [ordered]@{ path = $file.FullName; sha256 = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash }
    })
    New-Item -ItemType Directory -Force -Path $parent | Out-Null
    New-Item -ItemType Directory -Path $directory | Out-Null
    $configPath = Join-Path $directory 'runtime-config.json'
    Write-SeaplaneNullJson $scope $configPath
    $run = [pscustomobject]@{
        schema_version = 1; status = 'DIAGNOSTIC_REQUESTED'; acceptance_eligible = $false
        run_id = $runId; mode = $Mode; directory = $directory; config_path = $configPath
        config_sha256 = (Get-FileHash -LiteralPath $configPath -Algorithm SHA256).Hash
        config = $scope; inputs = $bindings; created_utc = [DateTime]::UtcNow.ToString('o')
    }
    Write-SeaplaneNullJson $run (Join-Path $directory 'request.json')
    return $run
}

function Get-SeaplaneNullArguments($Run) {
    return @("-SeaplaneNullConfig=`"$($Run.config_path)`"", "-SeaplaneNullRunId=$($Run.run_id)",
             "-SeaplaneNullConfigHash=$($Run.config_sha256)")
}

function Assert-SeaplaneNullStationaryCamera($CameraPath, [int]$ExpectedSamples) {
    # Kinematic perf is a stationary control: every post-warmup XYZ sample is required.
    # CSV positions are centimetres; allow at most 1 cm span on each axis (rounding tolerance).
    $toleranceCm = 1.0
    if ($null -eq $CameraPath -or $CameraPath.available -ne $true -or $ExpectedSamples -le 0 -or
        $CameraPath.samples -ne $ExpectedSamples) { throw 'Kinematic diagnostic lacks complete camera-path samples.' }
    $spans = @()
    foreach ($axis in @('x', 'y', 'z')) {
        $range = $CameraPath.axes.$axis
        foreach ($key in @('min_cm', 'max_cm', 'span_cm')) {
            $value = $range.$key
            if ($null -eq $value -or $value -is [string] -or $value -is [bool] -or
                [double]::IsNaN([double]$value) -or [double]::IsInfinity([double]$value)) {
                throw 'Kinematic diagnostic camera bounds must be finite numeric centimetres.'
            }
        }
        if ($range.max_cm -lt $range.min_cm -or $range.span_cm -lt 0 -or $range.span_cm -gt $toleranceCm -or
            [Math]::Abs(($range.max_cm - $range.min_cm) - $range.span_cm) -gt 0.002) {
            throw 'Kinematic diagnostic camera moved beyond the 1 cm per-axis tolerance.'
        }
        $spans += [double]$range.span_cm
    }
    return @{ stationary_verified = $true; tolerance_cm_per_axis = $toleranceCm
              samples = $ExpectedSamples; max_span_cm = ($spans | Measure-Object -Maximum).Maximum }
}

function Complete-SeaplaneNullRun {
    param([Parameter(Mandatory)]$Run, [Parameter(Mandatory)][string[]]$LogPaths, [switch]$AllowMissing)
    $acks = @(); $components = @(); $runtimeFailures = @()
    foreach ($path in $LogPaths) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { continue }
        foreach ($line in @(Get-Content -LiteralPath $path)) {
            if ($line.Contains('SEAPLANE_NULL_FAILED')) { $runtimeFailures += $line }
            foreach ($marker in @('SEAPLANE_NULL_ACK ', 'SEAPLANE_NULL_COMPONENT ')) {
                $index = $line.IndexOf($marker, [StringComparison]::Ordinal)
                if ($index -ge 0) {
                    $row = $line.Substring($index + $marker.Length) | ConvertFrom-Json -ErrorAction Stop
                    if ($marker -eq 'SEAPLANE_NULL_ACK ') { $acks += $row } else { $components += $row }
                }
            }
        }
    }
    if ($acks.Count -eq 0 -and $AllowMissing -and $runtimeFailures.Count -eq 0) { return $null }
    $result = [ordered]@{
        schema_version = 1; status = 'DIAGNOSTIC_FAILED'; acceptance_eligible = $false
        run_id = $Run.run_id; mode = $Run.mode; config_sha256 = $Run.config_sha256
        logs = $LogPaths; acknowledgement = $acks; components = $components; error = ''
    }
    try {
        if ($runtimeFailures.Count -gt 0) { throw "Runtime null failure marker: $($runtimeFailures -join ' | ')" }
        if ($acks.Count -ne 1) { throw "Expected exactly one runtime null ACK; found $($acks.Count)." }
        $ack = $acks[0]
        Assert-SeaplaneNullFields $ack @('schema_version', 'mode', 'run_id', 'config_sha256', 'map', 'status', 'error',
            'acceptance_eligible', 'expected_components', 'applied_components', 'component_records', 'expected_instances',
            'applied_instances', 'comparison_batches', 'component_comparisons', 'unselected_component_comparisons',
            'out_of_scope_changes', 'observable_fields', 'water_before', 'water_after') 'ACK'
        Assert-SeaplaneNullBoolean $ack.acceptance_eligible 'acceptance_eligible'
        foreach ($row in @($ack) + $components) {
            if ($row.schema_version -ne 1 -or $row.mode -cne $Run.mode -or
                $row.run_id -cne $Run.run_id -or $row.config_sha256 -ine $Run.config_sha256) {
                throw 'Runtime null evidence identity does not match this request.'
            }
        }
        if ($ack.status -cne 'PASS' -or $ack.map -cne $Run.config.expected_map -or $ack.error) {
            throw "Runtime null ACK failed or has wrong map: $($ack.error)"
        }
        foreach ($key in @('expected_components', 'applied_components', 'expected_instances', 'applied_instances',
                            'component_records', 'out_of_scope_changes')) { Assert-SeaplaneNullInteger $ack.$key $key }
        Assert-SeaplaneNullInteger $ack.comparison_batches 'comparison_batches' 1
        Assert-SeaplaneNullInteger $ack.component_comparisons 'component_comparisons' 1
        if ($ack.component_comparisons -lt $ack.applied_components -or $ack.acceptance_eligible -ne $false) {
            throw 'Runtime null ACK lacks measured scope coverage or wrongly permits acceptance.'
        }
        if ($ack.expected_components -ne $Run.config.expected_components -or
            $ack.applied_components -ne $Run.config.expected_components -or
            $ack.expected_instances -ne $Run.config.expected_instances -or
            $ack.applied_instances -ne $Run.config.expected_instances -or
            $ack.out_of_scope_changes -ne 0 -or $ack.component_records -ne $components.Count -or
            $components.Count -ne $Run.config.expected_components) { throw 'Runtime null scope/count/readback mismatch.' }
        if (@($components | ForEach-Object component | Sort-Object -Unique).Count -ne $components.Count) {
            throw 'Duplicate runtime null component records.'
        }
        foreach ($row in $components) {
            if (-not $row.component -or $null -eq $row.before -or $null -eq $row.after) {
                throw 'Runtime null component readback is incomplete.'
            }
            if ($Run.mode -eq 'vegetation_hidden' -and $row.before.mesh_path -cnotin $Run.config.mesh_paths) {
                throw 'Runtime null vegetation component is outside the configured mesh scope.'
            }
            if ($Run.mode -in @('water_hidden', 'rock_unlit', 'flat_water') -and
                @($row.before.material_paths | Where-Object { $_ -cin $Run.config.material_paths }).Count -eq 0) {
                throw 'Runtime null component is outside the configured material scope.'
            }
        }
        Assert-SeaplaneNullEffects -Run $Run -Ack $ack -Components $components
        if ((Get-FileHash -LiteralPath $Run.config_path -Algorithm SHA256).Hash -ine $Run.config_sha256) {
            throw 'Runtime null config snapshot changed during the run.'
        }
        foreach ($inputFile in $Run.inputs) {
            if ((Get-FileHash -LiteralPath $inputFile.path -Algorithm SHA256).Hash -ine $inputFile.sha256) {
                throw "Null diagnostic input changed during the run: $($inputFile.path)"
            }
        }
        $result.status = 'DIAGNOSTIC_COMPLETE'
    } catch { $result.error = $_.Exception.Message }
    Write-SeaplaneNullJson $result (Join-Path $Run.directory 'acknowledgement.json')
    if ($result.status -ne 'DIAGNOSTIC_COMPLETE') { throw $result.error }
    return $result
}
