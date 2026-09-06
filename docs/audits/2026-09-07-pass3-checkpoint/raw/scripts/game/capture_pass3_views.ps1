# Static Unreal MCP views for the unfinished Pass 3 audit; no runtime/stereo acceptance.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$gameRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$reviewDir = Join-Path $gameRoot 'gates/p3-current-package/views-game'
$mcp = Join-Path $gameRoot 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$prior = Get-Content -LiteralPath (Join-Path $gameRoot 'docs/audits/2026-09-06-pass2-exit/views/manifest.json') -Raw | ConvertFrom-Json
$owner = Get-Content -LiteralPath (Join-Path $reviewDir 'editor-process.json') -Raw | ConvertFrom-Json
$before = Get-Content -LiteralPath (Join-Path $gameRoot 'gates/mcp/p3-exit-review-before-1/receipt.json') -Raw | ConvertFrom-Json
$gameView = (Get-Content -LiteralPath (Join-Path $gameRoot 'gates/p3-current-package/game-view-on-1.json') -Raw | ConvertFrom-Json).returnValue | ConvertFrom-Json
if ($gameView.game_view -ne $true -or $gameView.scene_unchanged -ne $true -or $gameView.map -cne $owner.map) { throw 'Explicit native Game View verification required' }
if ($before.status -cne 'PASS' -or $before.pid -ne $owner.pid -or $before.after.map -cne $owner.map -or $before.after.dirty_packages.Count -ne 0) { throw 'Fresh native preflight mismatch' }
$editors = @(Get-Process | Where-Object { $_.ProcessName -like 'UnrealEditor*' })
if ($editors.Count -ne 1 -or $editors[0].Id -ne $owner.pid) { throw 'Review requires sole recorded editor' }
function ContentHashes {
    $hashes = [ordered]@{}
    Get-ChildItem -LiteralPath (Join-Path $gameRoot 'unreal/SeaplaneVR/Content') -Recurse -File |
        Where-Object { $_.Extension -in @('.uasset','.umap') } | Sort-Object FullName |
        ForEach-Object { $hashes[$_.FullName.Substring($gameRoot.Length + 1)] = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant() }
    return $hashes
}
$hashesBefore = ContentHashes
$hashesBefore | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath (Join-Path $reviewDir 'content-before.json')
$views = @()
foreach ($view in $prior.views) {
    $imagePath = Join-Path $reviewDir ($view.name + '.png')
    if (Test-Path -LiteralPath $imagePath) { throw "Refusing to overwrite $imagePath" }
    $arguments = $view.arguments
    $result = & $mcp -Toolset EditorToolset.EditorAppToolset -Tool CaptureViewport -ArgumentsJson ($arguments | ConvertTo-Json -Depth 12 -Compress)
    $native = $result | ConvertFrom-Json
    if (-not $native.returnValue.image.data -or $native.returnValue.image.mimeType -cne 'image/png') { throw "No native PNG for $($view.name)" }
    [IO.File]::WriteAllBytes($imagePath, [Convert]::FromBase64String($native.returnValue.image.data))
    $native.returnValue.image.PSObject.Properties.Remove('data')
    $native | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $reviewDir ($view.name + '.json'))
    $views += [pscustomobject]@{name=$view.name;arguments=$arguments;native=$native.returnValue;sha256=(Get-FileHash -LiteralPath $imagePath -Algorithm SHA256).Hash.ToLowerInvariant()}
    [pscustomobject]@{editor_pid=$owner.pid;map=$owner.map;map_sha256=$owner.map_sha256;scope='static native Unreal MCP editor Game View';acceptance_eligible=$false;views=$views} |
        ConvertTo-Json -Depth 15 | Set-Content -LiteralPath (Join-Path $reviewDir 'manifest.json')
    Write-Output "CAPTURED $($view.name)"
}
$hashesAfter = ContentHashes
if (($hashesBefore | ConvertTo-Json -Compress) -cne ($hashesAfter | ConvertTo-Json -Compress)) { throw 'Content changed during static captures' }
[pscustomobject]@{content_unchanged=$true;content_packages=$hashesAfter.Count;view_count=$views.Count;acceptance_eligible=$false} |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $reviewDir 'content-verification.json')
