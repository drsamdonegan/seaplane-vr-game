# Disable only the invalid sediment-mask-as-cavity multiplier through Unreal MCP.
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
if([double]$cfg.rock_cavity_amount -ne 0.0){throw 'This repair permits only bypassing the invalid cavity multiply'}
$mi=@{refPath='/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island.MI_Rock_Island'}
$miTools='editor_toolset.toolsets.material_instance.MaterialInstanceTools'
$assetTools='editor_toolset.toolsets.asset.AssetTools'
& $wrapper -ListToolsets | Set-Content (Join-Path $run 'toolsets.txt')
& $wrapper -DescribeToolset $miTools | Set-Content (Join-Path $run 'instance-tools.json')
& $wrapper -DescribeToolset $assetTools | Set-Content (Join-Path $run 'asset-tools.json')
$getArgs=@{instance=$mi;name='RockCavityAmount'} | ConvertTo-Json -Depth 6 -Compress
$before=& $wrapper -Toolset $miTools -Tool get_scalar_parameter -ArgumentsJson $getArgs
$before | Set-Content (Join-Path $run 'before.json')
if(($before | ConvertFrom-Json).returnValue -isnot [ValueType]){throw 'Scalar inspection failed'}
$setArgs=@{instance=$mi;name='RockCavityAmount';value=[double]$cfg.rock_cavity_amount} | ConvertTo-Json -Depth 6 -Compress
& $wrapper -Toolset $miTools -Tool set_scalar_parameter -ArgumentsJson $setArgs | Set-Content (Join-Path $run 'set.json')
$after=& $wrapper -Toolset $miTools -Tool get_scalar_parameter -ArgumentsJson $getArgs
$after | Set-Content (Join-Path $run 'after.json')
if(($after | ConvertFrom-Json).returnValue -ne 0.0){throw 'Cavity bypass did not read back'}
$save=& $wrapper -Toolset $assetTools -Tool save_assets -ArgumentsJson (@{asset_paths=@($mi.refPath)} | ConvertTo-Json -Compress)
$save | Set-Content (Join-Path $run 'save.json')
if(($save | ConvertFrom-Json).returnValue -ne $true){throw 'Material instance save failed'}
@{result='PASS';acceptance_eligible=$false;parameter='RockCavityAmount';before=($before|ConvertFrom-Json).returnValue;after=0.0;
  script_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash;config_sha256=(Get-FileHash -LiteralPath $cfgPath).Hash;
  limitation='Saved semantic correction; fresh renderer and image review required'} |
    ConvertTo-Json -Depth 8 | Set-Content (Join-Path $run 'result.json')
Write-Output "ROCK_CAVITY_MCP_PASS $run"
