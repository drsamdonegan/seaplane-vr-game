# One visible-sky texture substitution, using native Unreal MCP tools serially.
param([Parameter(Mandatory)][string]$RunId)
$ErrorActionPreference = 'Stop'
if ($RunId -notmatch '^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$') { throw 'Invalid run ID' }
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$wrapper = Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$run = Join-Path $root ('gates/mcp/' + $RunId)
if (Test-Path -LiteralPath $run) { throw 'Run already exists' }
New-Item -ItemType Directory -Path $run | Out-Null
$configPath = Join-Path $PSScriptRoot 'sky_texture_tunables.json'
$cfg = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
$source = (Resolve-Path (Join-Path $root $cfg.source_file)).Path
if ((Get-FileHash -LiteralPath $source).Hash -ne $cfg.source_sha256) { throw 'Sky source hash mismatch' }
$mi = @{refPath = [string]$cfg.material_instance}
$targetPath = $cfg.texture_folder + '/' + $cfg.texture_name + '.' + $cfg.texture_name
$target = @{refPath = $targetPath}
$mapFile = Join-Path $root 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap'
$mapBefore = (Get-FileHash -LiteralPath $mapFile).Hash
$miTools = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools'
$texTools = 'editor_toolset.toolsets.texture.TextureTools'
$objTools = 'editor_toolset.toolsets.object.ObjectTools'
$assetTools = 'editor_toolset.toolsets.asset.AssetTools'
function Invoke-SkyTool($toolset, $tool, $arguments, $name) {
    $raw = & $wrapper -Toolset $toolset -Tool $tool -ArgumentsJson ($arguments | ConvertTo-Json -Depth 15 -Compress)
    $raw | Set-Content (Join-Path $run ($name + '.json'))
    return ($raw | ConvertFrom-Json).returnValue
}
& $wrapper -ListToolsets | Set-Content (Join-Path $run 'toolsets.txt')
foreach ($toolset in @($miTools, $texTools, $objTools, $assetTools, 'seaplane_toolset.builders.SeaplaneBuilderTools')) {
    & $wrapper -DescribeToolset $toolset | Set-Content (Join-Path $run (($toolset -split '\.')[-1] + '.json'))
}
$editor = Invoke-SkyTool 'seaplane_toolset.builders.SeaplaneBuilderTools' 'inspect_editor' @{run_id = ($RunId + '-inspect')} 'editor-before'
$editor = $editor | ConvertFrom-Json
if ($editor.receipt.before.map -ne '/Game/SeaplaneVR/Maps/L_Island' -or $editor.receipt.before.dirty_packages.Count) { throw 'Expected clean island editor' }
$parameters = Invoke-SkyTool $miTools 'list_parameters' @{material = $mi} 'parameters'
$before = @{}
foreach ($p in $parameters) {
    $before[$p.name] = Invoke-SkyTool $miTools ('get_' + $p.type.ToLower() + '_parameter') @{instance = $mi; name = $p.name} ($p.name + '-before')
}
if (-not $before.ContainsKey($cfg.parameter)) { throw 'Sky texture parameter missing' }
$oldTexture = $before[$cfg.parameter]
$properties = @('sRGB', 'compressionSettings', 'lODGroup', 'neverStream', 'maxTextureSize', 'addressX', 'addressY')
$null = Invoke-SkyTool $objTools 'list_properties' @{instance = $oldTexture} 'old-texture-properties'
$settings = Invoke-SkyTool $objTools 'get_properties' @{instance = $oldTexture; properties = $properties} 'old-texture-settings'
if (Invoke-SkyTool $assetTools 'exists' @{path = $targetPath} 'target-exists') { throw 'Target exists; inspect it before a separate no-op verification' }
$imported = @(Invoke-SkyTool $texTools 'import_file' @{folder_path = $cfg.texture_folder; asset_name = $cfg.texture_name; source_file = $source} 'import')
if ($imported.Count -ne 1 -or $imported[0].refPath -ne $targetPath) { throw 'Unexpected texture import result' }
$null = Invoke-SkyTool $objTools 'list_properties' @{instance = $target} 'new-texture-properties'
if (-not (Invoke-SkyTool $objTools 'set_properties' @{instance = $target; values = $settings} 'texture-settings-set')) { throw 'Texture settings failed' }
$settingsAfter = Invoke-SkyTool $objTools 'get_properties' @{instance = $target; properties = $properties} 'new-texture-settings'
if ($settingsAfter -ne $settings) { throw 'Texture settings did not match original sky sampling' }
$size = Invoke-SkyTool $texTools 'get_size' @{texture = $target} 'texture-size'
if ($size.x -le 0 -or $size.y -le 0 -or $size.x -ne 2 * $size.y) { throw 'Invalid panorama dimensions' }
if (-not (Invoke-SkyTool $assetTools 'save_assets' @{asset_paths = @($targetPath)} 'texture-save')) { throw 'Texture save failed' }
$null = Invoke-SkyTool $miTools 'set_texture_parameter' @{instance = $mi; name = $cfg.parameter; value = $target} 'texture-override-set'
$after = @{}
foreach ($p in $parameters) {
    $after[$p.name] = Invoke-SkyTool $miTools ('get_' + $p.type.ToLower() + '_parameter') @{instance = $mi; name = $p.name} ($p.name + '-after')
    if ($p.name -eq $cfg.parameter) {
        if ($after[$p.name].refPath -ne $targetPath) { throw 'Sky texture override readback failed' }
    } elseif (($before[$p.name] | ConvertTo-Json -Compress) -ne ($after[$p.name] | ConvertTo-Json -Compress)) { throw ('Unselected parameter changed: ' + $p.name) }
}
if (-not (Invoke-SkyTool $assetTools 'save_assets' @{asset_paths = @($mi.refPath)} 'instance-save')) { throw 'Sky instance save failed' }
if ((Get-FileHash -LiteralPath $mapFile).Hash -ne $mapBefore) { throw 'Map unexpectedly changed' }
@{result = 'PASS'; acceptance_eligible = $false; before = $before; after = $after; texture_size = $size;
  map_sha256 = $mapBefore; source_sha256 = $cfg.source_sha256; texture_settings = ($settingsAfter | ConvertFrom-Json);
  script_sha256 = (Get-FileHash -LiteralPath $PSCommandPath).Hash; config_sha256 = (Get-FileHash -LiteralPath $configPath).Hash;
  limitation = 'Saved visible-sky candidate; fresh capture and sun/horizon review required'} |
    ConvertTo-Json -Depth 12 | Set-Content (Join-Path $run 'result.json')
Write-Output "SKY_TEXTURE_MCP_PASS $run"
