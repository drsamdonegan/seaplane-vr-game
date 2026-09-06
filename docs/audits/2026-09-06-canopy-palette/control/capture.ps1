param([Parameter(Mandatory)][ValidateSet('baseline','palette','restored','fresh')][string]$Phase)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$mcp=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$directory=Join-Path $PSScriptRoot $Phase
if(Test-Path -LiteralPath $directory){throw 'Retain earlier phase'}
New-Item -ItemType Directory -Path $directory|Out-Null
$cameras=Get-Content -LiteralPath (Join-Path $root 'docs/audits/2026-09-06-pass2-exit/views/manifest.json') -Raw|ConvertFrom-Json
$views=@($cameras.views|Where-Object {$_.name -in @('pier','exterior','aerial')})
if($views.Count -ne 3){throw 'Expected three fixed camera poses'}
$rows=@()
foreach($view in $views){
    $raw=& $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson ($view.arguments|ConvertTo-Json -Depth 10 -Compress)
    $native=$raw|ConvertFrom-Json
    if($native.returnValue.image.mimeType -cne 'image/png' -or -not $native.returnValue.image.data){throw 'Missing native PNG'}
    $file=Join-Path $directory ($view.name+'.png')
    [IO.File]::WriteAllBytes($file,[Convert]::FromBase64String($native.returnValue.image.data))
    $native.returnValue.image.PSObject.Properties.Remove('data')
    $native|ConvertTo-Json -Depth 10|Set-Content -LiteralPath (Join-Path $directory ($view.name+'.json'))
    $rows+=@{name=$view.name;arguments=$view.arguments;sha256=(Get-FileHash -LiteralPath $file).Hash.ToLowerInvariant()}
}
@{phase=$Phase;scope='Native static Game View; no visual/PSVR2/performance acceptance';views=$rows}|ConvertTo-Json -Depth 10|Set-Content -LiteralPath (Join-Path $directory 'manifest.json')
Write-Output ('Captured '+$Phase+' three native views')

