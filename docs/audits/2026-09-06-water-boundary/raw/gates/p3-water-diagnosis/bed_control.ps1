# Diagnostic 1: hide only the observed render seabed, capture, restore. Never save.
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$target=@{refPath='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_219.StaticMeshComponent0'}
$output=Join-Path $PSScriptRoot 'bed-hidden'
if(Test-Path -LiteralPath $output){throw 'Retain diagnostic1'}
New-Item -ItemType Directory -Path $output | Out-Null
$before=(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'bed-before.json') -Raw | ConvertFrom-Json).returnValue | ConvertFrom-Json
if($before.bVisible -ne $true -or $before.bHiddenInGame -ne $false){throw 'Unexpected starting visibility'}
$props=@('bVisible','bHiddenInGame','StaticMesh','OverrideMaterials')
try {
    $response=& $mcp -Toolset editor_toolset.toolsets.object.ObjectTools -Tool set_properties -ArgumentsJson (@{instance=$target;values='{"bVisible":false}'} | ConvertTo-Json -Depth 5 -Compress)
    $response | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'bed-hidden-set.json')
    if(($response|ConvertFrom-Json).returnValue -ne $true){throw 'Visibility setter failed'}
    $read=& $mcp -Toolset editor_toolset.toolsets.object.ObjectTools -Tool get_properties -ArgumentsJson (@{instance=$target;properties=$props} | ConvertTo-Json -Depth 5 -Compress)
    $read | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'bed-hidden-value.json')
    if((($read|ConvertFrom-Json).returnValue|ConvertFrom-Json).bVisible -ne $false){throw 'Native hide readback failed'}
    $captures=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'capture-manifest.json') -Raw | ConvertFrom-Json
    foreach($view in $captures.views){
        $response=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson ($view.arguments | ConvertTo-Json -Depth 10 -Compress)
        $native=$response|ConvertFrom-Json
        if($native.returnValue.image.mimeType -cne 'image/png' -or -not $native.returnValue.image.data){throw 'Native capture failed'}
        [IO.File]::WriteAllBytes((Join-Path $output ($view.name+'.png')),[Convert]::FromBase64String($native.returnValue.image.data))
        $native.returnValue.image.PSObject.Properties.Remove('data')
        $native|ConvertTo-Json -Depth 10|Set-Content -LiteralPath (Join-Path $output ($view.name+'.json'))
    }
} finally {
    $response=& $mcp -Toolset editor_toolset.toolsets.object.ObjectTools -Tool set_properties -ArgumentsJson (@{instance=$target;values='{"bVisible":true}'} | ConvertTo-Json -Depth 5 -Compress)
    $response|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'bed-restored-set.json')
    if(($response|ConvertFrom-Json).returnValue -ne $true){throw 'Visibility restoration failed'}
    $read=& $mcp -Toolset editor_toolset.toolsets.object.ObjectTools -Tool get_properties -ArgumentsJson (@{instance=$target;properties=$props} | ConvertTo-Json -Depth 5 -Compress)
    $read|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'bed-restored-value.json')
    $restored=($read|ConvertFrom-Json).returnValue|ConvertFrom-Json
    if(($restored|ConvertTo-Json -Depth 8 -Compress) -cne ($before|ConvertTo-Json -Depth 8 -Compress)){throw 'Restored mesh/material/visibility values differ'}
}
Write-Output 'BED_DIAGNOSTIC1_CAPTURED_AND_RESTORED; static diagnostic only, no save or acceptance'
