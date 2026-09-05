# One bounded graph edit through Unreal MCP; preserve all other material outputs.
param([Parameter(Mandatory)][string]$RunId)
$ErrorActionPreference = 'Stop'
if ($RunId -notmatch '^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$') { throw 'Invalid run ID' }
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$wrapper = Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$run = Join-Path $root ('gates/mcp/' + $RunId)
if (Test-Path -LiteralPath $run) { throw 'Run already exists' }
New-Item -ItemType Directory -Path $run | Out-Null
$cfgPath = Join-Path $PSScriptRoot 'surface_tunables.json'
$cfg = Get-Content -LiteralPath $cfgPath -Raw | ConvertFrom-Json
if ($cfg.schema_version -ne 1 -or $cfg.rock_dry_roughness -le 0 -or $cfg.rock_dry_roughness -gt 1) { throw 'Invalid surface configuration' }
$counter = 0
function Invoke-MaterialCall([string]$toolset, [string]$tool, [hashtable]$arguments) {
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
$material = @{refPath='/Game/SeaplaneVR/Environment/Materials/M_Rock_Island.M_Rock_Island'}
$before = Invoke-MaterialCall $matTools 'get_property_input' @{material=$material;material_property='MP_Roughness'}
$props = Invoke-MaterialCall $objTools 'list_properties' @{instance=$before.expression}
$isScalar = ($props | ConvertFrom-Json).PSObject.Properties.Name -contains 'parameterName'
if ($isScalar) {
    $data = (Invoke-MaterialCall $objTools 'get_properties' @{instance=$before.expression;properties=@('parameterName','defaultValue')}) | ConvertFrom-Json
    if ($data.parameterName -ne 'RockDryRoughness') { throw 'Unexpected roughness parameter' }
    $node = $before.expression
} else {
    $wiring = @(Invoke-MaterialCall $matTools 'get_expression_inputs' @{material_or_function=$material;expression=$before.expression})
    $albedoInput = @($wiring | Where-Object input_name -eq 'A')
    if ($albedoInput.Count -ne 1 -or $albedoInput[0].output_name -ne 'R') { throw 'Unexpected old roughness graph' }
    $null = Invoke-MaterialCall $objTools 'list_properties' @{instance=$albedoInput[0].expression}
    $source = (Invoke-MaterialCall $objTools 'get_properties' @{instance=$albedoInput[0].expression;properties=@('parameterName','texture')}) | ConvertFrom-Json
    if ($source.parameterName -ne 'RockBaseA') { throw 'Old roughness is not the inspected albedo path' }
    $classes = @(Invoke-MaterialCall $matTools 'list_expression_classes' @{material_or_function=$material;search='ScalarParameter'})
    $scalarClass = @($classes | Where-Object refPath -eq '/Script/Engine.MaterialExpressionScalarParameter')
    if ($scalarClass.Count -ne 1) { throw 'Scalar class unavailable' }
    $node = Invoke-MaterialCall $matTools 'add_expression' @{material_or_function=$material;expression_class=$scalarClass[0];x=-750;y=1000}
}
$null = Invoke-MaterialCall $objTools 'list_properties' @{instance=$node}
$values = @{parameterName='RockDryRoughness';defaultValue=[double]$cfg.rock_dry_roughness;sliderMin=0.0;sliderMax=1.0;desc='Dry limestone roughness independent of base colour'} | ConvertTo-Json -Compress
$set = Invoke-MaterialCall $objTools 'set_properties' @{instance=$node;values=$values}
if ($set -ne $true) { throw 'Could not set roughness parameter' }
$null = Invoke-MaterialCall $matTools 'get_expression_output_names' @{expression=$node}
$null = Invoke-MaterialCall $matTools 'connect_to_output' @{expression=$node;output_name='';material_property='MP_Roughness'}
$null = Invoke-MaterialCall $matTools 'recompile' @{material_or_function=$material}
$saved = Invoke-MaterialCall $assetTools 'save_assets' @{asset_paths=@($material.refPath)}
if ($saved -ne $true) { throw 'Material save failed' }
$after = Invoke-MaterialCall $matTools 'get_property_input' @{material=$material;material_property='MP_Roughness'}
if ($after.expression.refPath -ne $node.refPath) { throw 'Roughness wiring did not persist in editor' }
$readback = (Invoke-MaterialCall $objTools 'get_properties' @{instance=$node;properties=@('parameterName','defaultValue')}) | ConvertFrom-Json
if ([Math]::Abs($readback.defaultValue - $cfg.rock_dry_roughness) -gt 0.00001) { throw 'Roughness value differs' }
@{result='PASS';acceptance_eligible=$false;before=$before;after=$after;readback=$readback;
  script_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash;config_sha256=(Get-FileHash -LiteralPath $cfgPath).Hash;
  limitation='Compile/save and editor readback only; fresh-process graph check and current captures required'} |
    ConvertTo-Json -Depth 12 | Set-Content (Join-Path $run 'result.json')
Write-Output "ROCK_ROUGHNESS_MCP_PASS $run"
