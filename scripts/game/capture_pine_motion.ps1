# Serial native MCP viewport sequence; distinct from no-capture GPU diagnosis.
param([ValidatePattern('^pine-motion-visual-[a-z0-9-]+$')][string]$RunId='pine-motion-visual-3',
    [ValidateSet('diagnose_pine_forest_motion','review_pine_forest_final')][string]$Tool='diagnose_pine_forest_motion')
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$dest=Join-Path $root ('gates/mcp/'+$RunId)
if(Test-Path -LiteralPath $dest){throw 'Fresh sequence required'}
function Call-Native([string]$tool,$value){
    $reply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool $tool -ArgumentsJson ($value|ConvertTo-Json -Depth 15 -Compress)
    return ($reply|ConvertFrom-Json).returnValue
}
$options=(Get-Content -LiteralPath (Join-Path $root 'gates/pine-forest-trial/rim-views.json') -Raw|ConvertFrom-Json).views[0].arguments
& $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode='START_MOTION';run_id=$RunId}|ConvertTo-Json -Compress)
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
    & $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode='STATUS';run_id=$RunId}|ConvertTo-Json -Compress)
}
finally {
    # RESTORE is a no-op when the finite task has already restored itself.
    $restoreMode=if($Tool -eq 'review_pine_forest_final'){'RESTORE_DIAGNOSTIC'}else{'RESTORE'}
    & $mcp -Toolset seaplane_toolset.builders.SeaplaneBuilderTools -Tool $Tool -ArgumentsJson (@{mode=$restoreMode;run_id=$RunId}|ConvertTo-Json -Compress)
}
Write-Output "Native captures: $($frames.Count)"
