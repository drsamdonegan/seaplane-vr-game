param([Parameter(Mandatory=$true)][string]$Phase, [string[]]$Views=@('close','pier','exterior','aerial'))
$ErrorActionPreference='Stop'
$taskOut=Join-Path $PSScriptRoot ('views/'+$Phase)
if (Test-Path -LiteralPath $taskOut) { throw 'Retain prior views' }
New-Item -ItemType Directory -Path $taskOut | Out-Null
$taskManifest=Get-Content -LiteralPath 'docs/audits/2026-09-06-pass2-exit/views/manifest.json' -Raw | ConvertFrom-Json
$taskRows=@()
foreach ($taskView in $Views) {
    $taskArguments=if ($taskView -eq 'close') { Get-Content -LiteralPath 'gates/p3-canopy-palette/canopy-close-arguments.json' -Raw | ConvertFrom-Json } else { ($taskManifest.views | Where-Object name -eq $taskView).arguments }
    if (-not $taskArguments) { throw 'Unknown fixed view' }
    $taskArgsJson=$taskArguments | ConvertTo-Json -Depth 12 -Compress
    $taskRaw=& 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1' -Toolset 'EditorToolset.EditorAppToolset' -Tool CaptureViewport -ArgumentsJson $taskArgsJson
    $taskResult=($taskRaw | ConvertFrom-Json).returnValue
    if ($taskResult.image.mimeType -ne 'image/png' -or -not $taskResult.image.data) { throw 'Native image missing' }
    $taskPNG=Join-Path $taskOut ($taskView+'.png')
    [IO.File]::WriteAllBytes($taskPNG,[Convert]::FromBase64String($taskResult.image.data))
    $taskResult.image.PSObject.Properties.Remove('data')
    $taskRows+=@{view=$taskView;arguments=$taskArguments;native=$taskResult;sha256=(Get-FileHash -LiteralPath $taskPNG -Algorithm SHA256).Hash.ToLowerInvariant()}
}
@{phase=$Phase;scope='Static native Unreal MCP Game Views; no runtime/stereo acceptance';views=$taskRows} | ConvertTo-Json -Depth 15 | Set-Content -LiteralPath (Join-Path $taskOut 'manifest.json')
Write-Output "Captured $($taskRows.Count) native views to $taskOut"
