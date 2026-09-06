param([Parameter(Mandatory)][ValidateSet('baseline','full','restored')][string]$Phase)
$ErrorActionPreference='Stop'
$mcp=Join-Path $PSScriptRoot '../../unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$target=Join-Path $PSScriptRoot ($Phase+'.png')
if(Test-Path -LiteralPath $target){throw 'Retain prior image'}
$args=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'canopy-close-arguments.json') -Raw
$r=(& $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson $args)|ConvertFrom-Json
if($r.returnValue.image.mimeType -cne 'image/png' -or -not $r.returnValue.image.data){throw 'Missing native PNG'}
[IO.File]::WriteAllBytes($target,[Convert]::FromBase64String($r.returnValue.image.data))
$r.returnValue.image.PSObject.Properties.Remove('data')
$r|ConvertTo-Json -Depth 10|Set-Content -LiteralPath (Join-Path $PSScriptRoot ($Phase+'.json'))
Write-Output ('Captured '+$Phase)
