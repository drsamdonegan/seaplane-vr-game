[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$OutputDirectory,
    [ValidateRange(1,10)][int]$SettleSeconds=2,
    [string]$ViewManifest,
    [string]$ExtraViewArguments,
    [ValidatePattern('^[a-z0-9-]{1,40}$')][string]$ExtraViewName='deck-close'
)
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$dest=[IO.Path]::GetFullPath($OutputDirectory)
$allowed=(Join-Path $root 'gates')+[IO.Path]::DirectorySeparatorChar
if(-not $dest.StartsWith($allowed,[StringComparison]::OrdinalIgnoreCase)){throw 'Captures must be inside workspace gates'}
if(Test-Path -LiteralPath $dest){throw 'Use a fresh capture directory'}
New-Item -ItemType Directory -Path $dest | Out-Null
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
function Invoke-ViewTool([string]$name,$value){
    $json=$value|ConvertTo-Json -Depth 20 -Compress
    $reply=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool $name -ArgumentsJson $json
    return ($reply|ConvertFrom-Json).returnValue
}
$before=Invoke-ViewTool 'GetCameraTransform' @{}
$before|ConvertTo-Json -Depth 12|Set-Content -LiteralPath (Join-Path $dest 'camera-before.json')
$manifestPath=if($ViewManifest){[IO.Path]::GetFullPath($ViewManifest)}else{Join-Path $root 'docs/audits/2026-09-06-pass2-exit/views/manifest.json'}
$views=@((Get-Content -LiteralPath $manifestPath -Raw|ConvertFrom-Json).views)
if(-not $ViewManifest){$views=@($views|Where-Object {$_.name -in @('beach','pier','aerial','exterior')})}
if($ExtraViewArguments){$views+=@{name=$ExtraViewName;arguments=(Get-Content -LiteralPath $ExtraViewArguments -Raw|ConvertFrom-Json)}}
if($views.Count -lt 1 -or $views.Count -gt 8 -or @($views|Where-Object {$_.name -notmatch '^[a-z0-9-]{1,40}$'}).Count -or @($views.name|Select-Object -Unique).Count -ne $views.Count){throw 'Use one to eight uniquely named review views'}
try {
    foreach($view in $views){
        # CaptureViewport only draws one frame at a temporary pose. Hold the real
        # editor camera here first so streaming and temporal visibility can settle.
        Invoke-ViewTool 'SetCameraTransform' @{transform=$view.arguments.captureTransform}|Out-Null
        Start-Sleep -Seconds $SettleSeconds
        # A newly imported scene can still show an incomplete first drawn view.
        # Draw at the held pose before the retained capture, then let it settle.
        $warmup=Invoke-ViewTool 'CaptureViewport' $view.arguments
        $warmup.image.PSObject.Properties.Remove('data')
        $warmup|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest ($view.name+'-warmup.json'))
        Start-Sleep -Seconds $SettleSeconds
        # Explicit optional values are retained: this UE MCP binder rejects omission.
        $native=Invoke-ViewTool 'CaptureViewport' $view.arguments
        [IO.File]::WriteAllBytes((Join-Path $dest ($view.name+'.png')),[Convert]::FromBase64String($native.image.data))
        $native.image.PSObject.Properties.Remove('data')
        $native|Add-Member -NotePropertyName held_camera_seconds -NotePropertyValue $SettleSeconds
        $native|Add-Member -NotePropertyName warmup_capture_before_retained_image -NotePropertyValue $true
        $native|ConvertTo-Json -Depth 15|Set-Content -LiteralPath (Join-Path $dest ($view.name+'.json'))
    }
}
finally {Invoke-ViewTool 'SetCameraTransform' @{transform=$before}|Out-Null}
