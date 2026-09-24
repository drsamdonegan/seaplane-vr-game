param([Parameter(Mandatory=$true)][ValidatePattern('^[a-z0-9-]{1,70}$')][string]$RunId,[ValidateSet('MOTION_START','MOTION_CAP_START')][string]$ViewMode='MOTION_START')
$ErrorActionPreference='Stop'
$root='C:/Users/User/Desktop/seaplane-vr-game'
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$dest=Join-Path 'D:/SeaplaneVR-Authoring/new-island/art-native' $RunId
if(Test-Path -LiteralPath $dest){throw 'Retain existing motion evidence'}
function Geology-Review([string]$mode){
    $value=@{mode='ART_ROCK_PATCH_RIM_QUALIFY_'+$mode;run_id=$RunId}|ConvertTo-Json -Compress
    $reply=& $mcp -Toolset seaplane_toolset.new_island.NewIslandTools -Tool operate -ArgumentsJson $value
    return (($reply|ConvertFrom-Json).returnValue|ConvertFrom-Json)
}
Geology-Review $ViewMode | ConvertTo-Json -Compress
$watch=[Diagnostics.Stopwatch]::StartNew();$frames=@()
try {
    Start-Sleep -Seconds 4
    for($i=0;$i -lt 100 -and $watch.Elapsed.TotalSeconds -lt 33;$i++){
        $requested=$watch.Elapsed.TotalSeconds
        $cameraReply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool GetCameraTransform -ArgumentsJson '{}'
        $options=@{captureTransform=($cameraReply|ConvertFrom-Json).returnValue;bShowUI=$false;annotations=@{gridSpacing=0;gridExtent=0;gridHeight=0;maxLabelDistance=0;maxLabels=0;classFilter=@{refPath=''}}}
        $reply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson ($options|ConvertTo-Json -Depth 15 -Compress)
        $native=($reply|ConvertFrom-Json).returnValue
        if(-not $native.image.data){throw 'Native viewport capture missing'}
        $name='native-{0:d3}' -f $i
        [IO.File]::WriteAllBytes((Join-Path $dest ($name+'.png')),[Convert]::FromBase64String($native.image.data))
        $native.image.PSObject.Properties.Remove('data')
        $native|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest ($name+'.json'))
        $frames+=@{name=$name;request_host_seconds=$requested;complete_host_seconds=$watch.Elapsed.TotalSeconds;camera=$native.cameraLocation}
        Start-Sleep -Milliseconds 150
    }
    $frames|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest 'capture-times.json')
    Start-Sleep -Seconds 4
    Geology-Review 'MOTION_STATUS' | ConvertTo-Json -Compress
}
finally {Geology-Review 'MOTION_CANCEL' | ConvertTo-Json -Compress}
Write-Output "Native sparse motion captures: $($frames.Count)"
