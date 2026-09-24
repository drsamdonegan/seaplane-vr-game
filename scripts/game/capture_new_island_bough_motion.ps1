param([Parameter(Mandatory=$true)][ValidateSet('candidate')][string]$Condition,
      [ValidateSet(3,6,7)][int]$RecipeVersion=3,
      [switch]$Family,
      [switch]$Broad,
      [switch]$Rim,
      [switch]$SmallPlants,
      [ValidateSet(1,2)][int]$BroadVersion=1)
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
if(@($Family,$Broad,$Rim,$SmallPlants | Where-Object { $_ }).Count -gt 1){throw 'Select one declared tree family'}
$recipeFile=if($SmallPlants){'new_island_small_plants_runtime_v1.json'}elseif($Rim){'new_island_bough_rim_runtime_v1.json'}elseif($Broad){"new_island_bough_broad_runtime_v$BroadVersion.json"}elseif($Family){'new_island_bough_family_runtime_v1.json'}else{"new_island_bough_crown_runtime_v$RecipeVersion.json"}
$prefix=if($SmallPlants){'ART_SMALL_PLANTS_RUNTIME_'}elseif($Rim){'ART_CROWN_BOUGH_RIM_RUNTIME_'}elseif($Broad){if($BroadVersion -eq 1){'ART_CROWN_BOUGH_BROAD_RUNTIME_'}else{'ART_CROWN_BOUGH_BROAD2_RUNTIME_'}}elseif($Family){'ART_CROWN_BOUGH_FAMILY_RUNTIME_'}else{"ART_CROWN_BOUGH${RecipeVersion}_RUNTIME_"}
$recipe=Get-Content (Join-Path $PSScriptRoot $recipeFile) -Raw | ConvertFrom-Json
$mode='MOTION_'+$Condition.ToUpperInvariant()
$runId=$recipe.runs.$mode
$dest=Join-Path 'D:/SeaplaneVR-Authoring/new-island/art-native' $runId
if(Test-Path -LiteralPath $dest){throw 'Retain previous motion evidence'}
function Tree-Review([string]$operation){
    $argsJson=@{mode=$prefix+$operation;run_id=$runId}|ConvertTo-Json -Compress
    $reply=& $mcp -Toolset seaplane_toolset.new_island.NewIslandTools -Tool operate -ArgumentsJson $argsJson
    return (($reply|ConvertFrom-Json).returnValue|ConvertFrom-Json)
}
$start=Tree-Review $mode
if($start.result -ne 'RUNNING'){throw 'Motion did not start'}
$start | ConvertTo-Json -Compress
$watch=[Diagnostics.Stopwatch]::StartNew()
$frames=@()
try {
    Start-Sleep -Seconds 4
    for($i=0;$i -lt 160 -and $watch.Elapsed.TotalSeconds -lt 33;$i++){
        $requested=$watch.Elapsed.TotalSeconds
        # This engine's registry requires explicit values for optional struct inputs.
        $cameraReply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool GetCameraTransform -ArgumentsJson '{}'
        $options=@{captureTransform=($cameraReply|ConvertFrom-Json).returnValue;bShowUI=$false;annotations=@{gridSpacing=0;gridExtent=0;gridHeight=0;maxLabelDistance=0;maxLabels=0;classFilter=@{refPath=''}}}
        $reply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson ($options|ConvertTo-Json -Depth 15 -Compress)
        $native=($reply|ConvertFrom-Json).returnValue
        if(-not $native.image.data){throw 'Native viewport image missing'}
        $name='native-{0:d3}' -f $i
        [IO.File]::WriteAllBytes((Join-Path $dest ($name+'.png')),[Convert]::FromBase64String($native.image.data))
        $native.image.PSObject.Properties.Remove('data')
        $native|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest ($name+'.json'))
        $frames+=@{name=$name;request_host_seconds=$requested;complete_host_seconds=$watch.Elapsed.TotalSeconds;camera=$native.cameraLocation}
        Start-Sleep -Milliseconds 120
    }
    $frames|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest 'capture-times.json')
    $deadline=[DateTime]::UtcNow.AddSeconds(25)
    do {
        $receipt=Get-Content (Join-Path $dest 'result.json') -Raw|ConvertFrom-Json
        if($receipt.result -ne 'RUNNING'){break}
        Start-Sleep -Seconds 2
    } while([DateTime]::UtcNow -lt $deadline)
    Tree-Review 'STATUS' | ConvertTo-Json -Compress
}
finally {Tree-Review 'CANCEL' | ConvertTo-Json -Compress}
Write-Output "Native sparse motion frames: $($frames.Count)"
