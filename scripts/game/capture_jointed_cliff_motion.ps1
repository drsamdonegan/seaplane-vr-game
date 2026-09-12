# Serial native cliff approach captures; sparse mono samples, not headset or continuous video proof.
param([ValidateSet('jointed7-motion-1','jointed8-motion-1','jointed9-motion-1','jointed10-motion-1','jointed15-motion-1','jointed16-motion-1','jointed19-motion-1','jointed20-motion-1','jointed21-motion-1','jointed22-motion-1','jointed25-motion-1','jointed26-motion-1','jointed28-motion-1','jointed30-motion-1','jointed31-motion-1','jointed32-motion-1','jointed33-motion-1','jointed34-motion-1','jointed36-motion-1','jointed38-motion-1','jointed40-motion-1','jointed41-motion-1','jointed42-motion-1','jointed43-motion-1','jointed44-motion-1')][string]$RunId='jointed7-motion-1')
$Tool='environment_lighting_finish'
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$profile=Get-Content -LiteralPath (Join-Path $root 'scripts/game/continuous_cliff_native.json') -Raw|ConvertFrom-Json
$storage=if($profile.motion_storage_root){$profile.motion_storage_root}else{Join-Path $root 'gates/mcp'}
$dest=Join-Path $storage $RunId
if(Test-Path -LiteralPath $dest){throw 'Fresh sequence required'}
function Call-Native([string]$tool,$value){
    $reply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool $tool -ArgumentsJson ($value|ConvertTo-Json -Depth 15 -Compress)
    return ($reply|ConvertFrom-Json).returnValue
}
$options=(Get-Content -LiteralPath (Join-Path $root 'gates/pier-lod-review/views.json') -Raw|ConvertFrom-Json).views[0].arguments
& $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode='JOINTED_CLIFF_MOTION_START';run_id=$RunId}|ConvertTo-Json -Compress)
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
        Start-Sleep -Milliseconds 800
    }
    $frames|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest 'capture-times.json')
    Start-Sleep -Seconds 3
    & $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode='JOINTED_CLIFF_MOTION_STATUS';run_id=$RunId}|ConvertTo-Json -Compress)
}
finally {
    # RESTORE is a no-op when the finite task has already restored itself.
    $restoreMode='JOINTED_CLIFF_MOTION_CANCEL'
    & $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode=$restoreMode;run_id=$RunId}|ConvertTo-Json -Compress)
}
Write-Output "Native captures: $($frames.Count)"
