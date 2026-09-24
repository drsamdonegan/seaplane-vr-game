# Serial native water approach captures; sparse mono samples, not headset or continuous video proof.
param([ValidateSet('lagoonripple1-motion-1','shorewash1-motion-2','shorewash1-motion-1','ridge1-motion-1','depthwater1-motion-1','wavelets1-motion-1','cliff-material15-motion-1','scatter1-motion-1','surface1-motion-1','optics1-motion-1','froth2-motion-1','dressing2-motion-1','shallow5-motion-1','caustics1-motion-1','dressing1-motion-1','water-contact1-motion-1','sediment1-motion-1','bed2-motion-1','shallow2-motion-1','shallow3-motion-1','shallow4-motion-1','submerged-rock1-motion-1')][string]$RunId='shallow2-motion-1')
$Tool='environment_lighting_finish'
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$dest=Join-Path $root ('gates/mcp/'+$RunId)
$profilePath=if($RunId -eq 'bed2-motion-1'){'scripts/game/submerged_ground_spec.json'}elseif($RunId -eq 'submerged-rock1-motion-1'){'scripts/game/submerged_limestone.json'}elseif($RunId -eq 'shallow4-motion-1'){'scripts/game/water_ripple_finish.json'}else{'scripts/game/shallow_water_native.json'}
$modePrefix=if($RunId -eq 'bed2-motion-1'){'SHALLOW_SHELF_GROUND_'}elseif($RunId -eq 'submerged-rock1-motion-1'){'SHALLOW_SHELF_ROCK_'}elseif($RunId -eq 'shallow4-motion-1'){'SHALLOW_SHELF_RIPPLE_'}else{'SHALLOW_WATER_'}
$profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
if($RunId -eq 'cliff-material15-motion-1'){
    $profilePath='scripts/game/cliff_material_cost_finish.json'
    $modePrefix='SHALLOW_SHELF_CLIFFCOST_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'scatter1-motion-1'){
    $profilePath='scripts/game/water_scatter_finish.json'
    $modePrefix='SHALLOW_SHELF_SCATTER_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'surface1-motion-1'){
    $profilePath='scripts/game/water_surface_finish.json'
    $modePrefix='SHALLOW_SHELF_PATCHES_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'sediment1-motion-1'){
    $profilePath='scripts/game/submerged_sediment.json'
    $modePrefix='SHALLOW_SHELF_SEDIMENT_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'water-contact1-motion-1'){
    $profilePath='scripts/game/water_contact_finish.json'
    $modePrefix='SHALLOW_SHELF_SURFACE_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -in @('dressing1-motion-1','dressing2-motion-1')){
    $profilePath='scripts/game/shallow_dressing.json'
    $modePrefix='SHALLOW_SHELF_DRESSING_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'caustics1-motion-1'){
    $profilePath='scripts/game/shallow_caustics.json'
    $modePrefix='SHALLOW_SHELF_CAUSTICS_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'froth2-motion-1'){
    $profilePath='scripts/game/shallow_froth_finish.json'
    $modePrefix='SHALLOW_SHELF_FROTH_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'optics1-motion-1'){
    $profilePath='scripts/game/shallow_optics_finish.json'
    $modePrefix='SHALLOW_SHELF_OPTICS_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'depthwater1-motion-1'){
    $profilePath='scripts/game/lagoon_depth_water.json'
    $modePrefix='SHALLOW_SHELF_DEPTHWATER_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'wavelets1-motion-1'){
    $profilePath='scripts/game/water_wavelets_finish.json'
    $modePrefix='SHALLOW_SHELF_WAVELETS_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -in @('shorewash1-motion-1','shorewash1-motion-2')){
    $profilePath='scripts/game/shore_wash.json'
    $modePrefix='SHOREWASH_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($RunId -eq 'ridge1-motion-1'){
    $profilePath='scripts/game/upper_ridge_finish.json'
    $modePrefix='SHALLOW_SHELF_RIDGEMATERIAL_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
}
if($profile.native_evidence_storage_root){$dest=Join-Path $profile.native_evidence_storage_root $RunId}
if($RunId -eq 'shallow5-motion-1'){
    $profile=Get-Content -LiteralPath (Join-Path $root 'scripts/game/shallow_foam.json') -Raw|ConvertFrom-Json
    $modePrefix='SHALLOW_SHELF_FOAM_'
    $dest=Join-Path $profile.native_evidence_storage_root $RunId
}
if($RunId -eq 'lagoonripple1-motion-1'){
    $profilePath='scripts/game/lagoon_ripple_balance.json'
    $modePrefix='LAGOONRIPPLE_'
    $profile=Get-Content -LiteralPath (Join-Path $root $profilePath) -Raw|ConvertFrom-Json
    $dest=Join-Path $profile.native_evidence_storage_root $RunId
}
if(Test-Path -LiteralPath $dest){throw 'Fresh sequence required'}
function Call-Native([string]$tool,$value){
    $reply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool $tool -ArgumentsJson ($value|ConvertTo-Json -Depth 15 -Compress)
    return ($reply|ConvertFrom-Json).returnValue
}
$options=(Get-Content -LiteralPath (Join-Path $root 'gates/pier-lod-review/views.json') -Raw|ConvertFrom-Json).views[0].arguments
& $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode=$modePrefix+'MOTION_START';run_id=$RunId}|ConvertTo-Json -Compress)
$watch=[Diagnostics.Stopwatch]::StartNew()
$frames=@()
try {
    Start-Sleep -Seconds 4
    for($i=0;$i -lt 100 -and $watch.Elapsed.TotalSeconds -lt 34;$i++){
        $camera=Call-Native 'GetCameraTransform' @{}
        $options.captureTransform=$camera
        $requested=$watch.Elapsed.TotalSeconds
        $native=Call-Native 'CaptureViewport' $options
        $name='native-{0:d3}' -f $i
        [IO.File]::WriteAllBytes((Join-Path $dest ($name+'.png')),[Convert]::FromBase64String($native.image.data))
        $native.image.PSObject.Properties.Remove('data')
        $native|ConvertTo-Json -Depth 20|Set-Content -LiteralPath (Join-Path $dest ($name+'.json'))
        $frames+=@{name=$name;request_host_seconds=$requested;complete_host_seconds=$watch.Elapsed.TotalSeconds;requested_camera=$camera}
        Start-Sleep -Milliseconds 150
    }
    $frames|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest 'capture-times.json')
    Start-Sleep -Seconds 3
    & $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode=$modePrefix+'MOTION_STATUS';run_id=$RunId}|ConvertTo-Json -Compress)
}
finally {
    # RESTORE is a no-op when the finite task has already restored itself.
    $restoreMode=$modePrefix+'MOTION_CANCEL'
    & $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode=$restoreMode;run_id=$RunId}|ConvertTo-Json -Compress)
}
Write-Output "Native captures: $($frames.Count)"
