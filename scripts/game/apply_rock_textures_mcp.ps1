# Replace only four existing texture overrides, through native Unreal MCP.
param([Parameter(Mandatory)][string]$RunId)
$ErrorActionPreference = 'Stop'
if ($RunId -notmatch '^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$') { throw 'Invalid run ID' }
$root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$wrapper=Join-Path $root 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1'
$run=Join-Path $root ('gates/mcp/'+$RunId)
if(Test-Path -LiteralPath $run){throw 'Run already exists'}
New-Item -ItemType Directory -Path $run | Out-Null
$cfgPath=Join-Path $PSScriptRoot 'surface_tunables.json'
$cfg=Get-Content -LiteralPath $cfgPath -Raw | ConvertFrom-Json
$names=@('RockBaseA','RockBaseB','RockNrmA','RockNrmB')
if(@($cfg.rock_textures.PSObject.Properties).Count -ne 4){throw 'Expected exactly four texture overrides'}
$mi=@{refPath='/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island.MI_Rock_Island'}
$miTools='editor_toolset.toolsets.material_instance.MaterialInstanceTools'
$assetTools='editor_toolset.toolsets.asset.AssetTools'
& $wrapper -ListToolsets | Set-Content (Join-Path $run 'toolsets.txt')
& $wrapper -DescribeToolset $miTools | Set-Content (Join-Path $run 'instance-tools.json')
& $wrapper -DescribeToolset $assetTools | Set-Content (Join-Path $run 'asset-tools.json')
$before=@{}; $after=@{}; $bindings=@{}
foreach($name in $names){
    $target=[string]$cfg.rock_textures.$name
    if($target -notmatch '^/Game/Generated/Island/Materials/Textures/T_Limestone_Reference_(BaseColor|Normal)_v2\.T_Limestone_Reference_(BaseColor|Normal)_v2$'){throw 'Unexpected texture target'}
    $textureFile=Join-Path $root ('unreal/SeaplaneVR/Content/'+(($target -split '\.')[0] -replace '^/Game/','')+'.uasset')
    $bindings[$target]=(Get-FileHash -LiteralPath $textureFile).Hash
    $argsJson=@{instance=$mi;name=$name} | ConvertTo-Json -Depth 6 -Compress
    $raw=& $wrapper -Toolset $miTools -Tool get_texture_parameter -ArgumentsJson $argsJson
    $raw | Set-Content (Join-Path $run ($name+'-before.json'))
    $before[$name]=($raw | ConvertFrom-Json).returnValue
}
foreach($name in $names){
    $argsJson=@{instance=$mi;name=$name;value=@{refPath=$cfg.rock_textures.$name}} | ConvertTo-Json -Depth 6 -Compress
    & $wrapper -Toolset $miTools -Tool set_texture_parameter -ArgumentsJson $argsJson | Set-Content (Join-Path $run ($name+'-set.json'))
    $raw=& $wrapper -Toolset $miTools -Tool get_texture_parameter -ArgumentsJson (@{instance=$mi;name=$name} | ConvertTo-Json -Depth 6 -Compress)
    $raw | Set-Content (Join-Path $run ($name+'-after.json'))
    $after[$name]=($raw | ConvertFrom-Json).returnValue
    if($after[$name].refPath -ne $cfg.rock_textures.$name){throw "Texture did not read back: $name"}
}
$save=& $wrapper -Toolset $assetTools -Tool save_assets -ArgumentsJson (@{asset_paths=@($mi.refPath)} | ConvertTo-Json -Compress)
$save | Set-Content (Join-Path $run 'save.json')
if(($save | ConvertFrom-Json).returnValue -ne $true){throw 'Material instance save failed'}
@{result='PASS';acceptance_eligible=$false;before=$before;after=$after;texture_asset_sha256=$bindings;
  script_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash;config_sha256=(Get-FileHash -LiteralPath $cfgPath).Hash;
  limitation='Saved candidate; fresh renderer and image review required'} |
    ConvertTo-Json -Depth 12 | Set-Content (Join-Path $run 'result.json')
Write-Output "ROCK_TEXTURES_MCP_PASS $run"
