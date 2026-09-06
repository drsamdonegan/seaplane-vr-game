# Matched native MCP Game Views; no compositing, scene save or runtime acceptance.
param([Parameter(Mandatory=$true)][ValidateSet('before','after','fresh')][string]$Phase)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$output=Join-Path $root "gates/p3-dock-views/$Phase"
if(Test-Path -LiteralPath $output){throw 'Retain existing capture phase'}
New-Item -ItemType Directory -Path $output | Out-Null
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$prior=Get-Content (Join-Path $root 'docs/audits/2026-09-06-pass2-exit/views/manifest.json') -Raw | ConvertFrom-Json
$views=@($prior.views | Where-Object {$_.name -in @('pier','cockpit')})
$close=$views[0] | ConvertTo-Json -Depth 12 | ConvertFrom-Json
$close.name='deck-close'
$close.arguments.captureTransform.location=[pscustomobject]@{x=7965;y=-17600;z=280}
$close.arguments.captureTransform.rotation=[pscustomobject]@{pitch=-35;yaw=90;roll=0}
$views+= $close
$receipts=@()
foreach($view in $views){
    $result=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson ($view.arguments | ConvertTo-Json -Depth 10 -Compress)
    $native=$result | ConvertFrom-Json
    if($native.returnValue.image.mimeType -cne 'image/png' -or -not $native.returnValue.image.data){throw 'Native PNG missing'}
    $file=Join-Path $output ($view.name+'.png')
    [IO.File]::WriteAllBytes($file,[Convert]::FromBase64String($native.returnValue.image.data))
    $native.returnValue.image.PSObject.Properties.Remove('data')
    $native | ConvertTo-Json -Depth 12 | Set-Content (Join-Path $output ($view.name+'.json'))
    $receipts+=[pscustomobject]@{name=$view.name;arguments=$view.arguments;sha256=(Get-FileHash -LiteralPath $file).Hash.ToLowerInvariant()}
    Write-Output "Native capture $Phase/$($view.name)"
}
[pscustomobject]@{scope='static Unreal MCP Game Views';whole_game_acceptance=$false;phase=$Phase;views=$receipts} |
    ConvertTo-Json -Depth 12 | Set-Content (Join-Path $output 'manifest.json')
