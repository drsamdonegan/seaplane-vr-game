# One material setting through Unreal MCP. No graph, actor, light or physics changes.
param([Parameter(Mandatory)][string]$RunId, [switch]$RestoreVertexFog)
$ErrorActionPreference = 'Stop'
if ($RunId -notmatch '^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$') { throw 'Invalid run ID' }
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$wrapper = Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$run = Join-Path $root ('gates/mcp/' + $RunId)
if (Test-Path -LiteralPath $run) { throw 'Run already exists' }
$cfgPath = Join-Path $PSScriptRoot 'water_fog.json'
$cfg = Get-Content -LiteralPath $cfgPath -Raw | ConvertFrom-Json
if ($cfg.schema_version -ne 1 -or $cfg.compute_fog_per_pixel -isnot [bool] -or
    $cfg.material -cne '/Game/SeaplaneVR/Environment/Materials/M_Water_Island.M_Water_Island') {
    throw 'Invalid water fog configuration'
}
New-Item -ItemType Directory -Path $run | Out-Null
$materialFile = Join-Path $root 'unreal/SeaplaneVR/Content/SeaplaneVR/Environment/Materials/M_Water_Island.uasset'
Copy-Item -LiteralPath $materialFile -Destination (Join-Path $run 'M_Water_Island.before.uasset')
$counter = 0
function Invoke-WaterCall([string]$toolset, [string]$tool, [hashtable]$arguments) {
    $script:counter++
    $raw = & $wrapper -Toolset $toolset -Tool $tool -ArgumentsJson ($arguments | ConvertTo-Json -Depth 16 -Compress)
    $raw | Set-Content -LiteralPath (Join-Path $run ('{0:d2}-{1}.json' -f $script:counter,$tool))
    $response = $raw | ConvertFrom-Json
    if ($null -eq $response -or $response.error -or $response.isError) { throw "MCP failed: $tool" }
    return $response.returnValue
}
$matTools = 'editor_toolset.toolsets.material.MaterialTools'
$objTools = 'editor_toolset.toolsets.object.ObjectTools'
$assetTools = 'editor_toolset.toolsets.asset.AssetTools'
& $wrapper -ListToolsets | Set-Content (Join-Path $run 'toolsets.txt')
foreach ($ts in @($matTools,$objTools,$assetTools)) {
    & $wrapper -DescribeToolset $ts | Set-Content (Join-Path $run ($ts.Split('.')[-1] + '.json'))
}
$material = @{refPath=$cfg.material}
$properties = Invoke-WaterCall $objTools 'list_properties' @{instance=$material} | ConvertFrom-Json
if ($properties.PSObject.Properties.Name -notcontains 'bComputeFogPerPixel') { throw 'Setting unavailable' }
$fields = @('bComputeFogPerPixel','bUseTranslucencyVertexFog','bApplyCloudFogging')
$before = Invoke-WaterCall $objTools 'get_properties' @{instance=$material;properties=$fields} | ConvertFrom-Json
if ($before.bUseTranslucencyVertexFog -ne $true) { throw 'Expected existing water fog enabled' }
$target = if ($RestoreVertexFog) { $false } else { $cfg.compute_fog_per_pixel }
$changed = $before.bComputeFogPerPixel -ne $target
if ($changed) {
    $values = @{bComputeFogPerPixel=$target} | ConvertTo-Json -Compress
    $set = Invoke-WaterCall $objTools 'set_properties' @{instance=$material;values=$values}
    if ($set -ne $true) { throw 'Could not set per-pixel fog' }
    # Native MaterialTools.recompile raises on shader compile errors.
    $null = Invoke-WaterCall $matTools 'recompile' @{material_or_function=$material}
    $saved = Invoke-WaterCall $assetTools 'save_assets' @{asset_paths=@($cfg.material)}
    if ($saved -ne $true) { throw 'Material save failed' }
}
$after = Invoke-WaterCall $objTools 'get_properties' @{instance=$material;properties=$fields} | ConvertFrom-Json
if ($after.bComputeFogPerPixel -ne $target -or
    $after.bUseTranslucencyVertexFog -ne $before.bUseTranslucencyVertexFog -or
    $after.bApplyCloudFogging -ne $before.bApplyCloudFogging) { throw 'Fog readback differs' }
@{result='PASS';changed=$changed;acceptance_eligible=$false;before=$before;after=$after;
  script_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash;config_sha256=(Get-FileHash -LiteralPath $cfgPath).Hash;
  before_material_sha256=(Get-FileHash -LiteralPath (Join-Path $run 'M_Water_Island.before.uasset')).Hash;
  after_material_sha256=(Get-FileHash -LiteralPath $materialFile).Hash;
  limitation='Compile/save/readback only; matched pixels and fresh-editor verification are required. Device GPU cost is unmeasured.'} |
    ConvertTo-Json -Depth 12 | Set-Content (Join-Path $run 'result.json')
Write-Output "WATER_FOG_MCP_PASS $run"
