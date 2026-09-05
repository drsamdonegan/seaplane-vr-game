[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$gameRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$scriptPath = Join-Path $PSScriptRoot 'author_null_materials_mcp.py'
$scriptHash = (Get-FileHash -LiteralPath $scriptPath -Algorithm SHA256).Hash.ToLowerInvariant()
$wrapperHash = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
$scriptText = Get-Content -LiteralPath $scriptPath -Raw
$outputPath = Join-Path $gameRoot 'gates/null_materials.json'
$mapPath = Join-Path $gameRoot 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap'
$mapHash = (Get-FileHash -LiteralPath $mapPath -Algorithm SHA256).Hash.ToLowerInvariant()
$sourceDir = Join-Path $gameRoot 'unreal/SeaplaneVR/Content/SeaplaneVR/Environment/Materials'
$sourceFacts = @('M_Rock_Island','MI_Rock_Island','M_Water_Island','MI_Water_Island') | ForEach-Object {
    $path = Join-Path $sourceDir ($_ + '.uasset')
    @{path=$path;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$expectedOutputPaths = @('M_NullRockUnlit','MI_NullRockUnlit','M_NullWaterFlat','MI_NullWaterFlat') | ForEach-Object {
    Join-Path $gameRoot ('unreal/SeaplaneVR/Content/SeaplaneVR/Diagnostics/Materials/' + $_ + '.uasset')
}
if (Test-Path -LiteralPath $outputPath) {
    $prior = Get-Content -LiteralPath $outputPath -Raw | ConvertFrom-Json
    $priorSources = @{}
    foreach ($fact in $prior.sources) {
        if ($priorSources.ContainsKey($fact.path)) { throw 'Duplicate prior source binding.' }
        $priorSources[$fact.path] = $fact.sha256
    }
    if ($priorSources.Count -ne $sourceFacts.Count -or @($sourceFacts | Where-Object {
        -not $priorSources.ContainsKey($_.path) -or $priorSources[$_.path] -cne $_.sha256
    }).Count -ne 0) {
        throw 'Production source materials changed. Recreate diagnostic copies in a reviewed MCP step before rebinding.'
    }
    $priorOutputs = @{}
    foreach ($fact in $prior.outputs) {
        if ($priorOutputs.ContainsKey($fact.path)) { throw 'Duplicate prior output binding.' }
        $priorOutputs[$fact.path] = $fact.sha256
    }
    if ($priorOutputs.Count -ne 4) { throw 'Expected exactly four prior diagnostic material bindings.' }
    foreach ($path in $expectedOutputPaths) {
        if (-not $priorOutputs.ContainsKey($path) -or -not (Test-Path -LiteralPath $path) -or
            (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $priorOutputs[$path]) {
            throw ('Diagnostic output missing or modified; review before rebinding: ' + $path)
        }
    }
    if ($prior.script_sha256 -ceq $scriptHash -and $prior.wrapper_sha256 -ceq $wrapperHash) {
        [pscustomobject]@{status='PASS';operation='verified_unchanged_files';acceptance_eligible=$false;outputs=4} | ConvertTo-Json
        return
    }
} elseif (@($expectedOutputPaths | Where-Object { Test-Path -LiteralPath $_ }).Count -gt 0) {
    throw 'Unbound diagnostic copies already exist. Inspect them through MCP before assigning provenance.'
}
$argsJson = @{script=$scriptText} | ConvertTo-Json -Compress
$response = & (Join-Path $gameRoot 'unreal/SeaplaneVR/BuildScripts/Invoke-UnrealMcp.ps1') `
    -Toolset editor_toolset.toolsets.programmatic.ProgrammaticToolset -Tool execute_tool_script -ArgumentsJson $argsJson
$result = (($response | ConvertFrom-Json).returnValue | ConvertFrom-Json)
if ($result.status -cne 'PASS') { throw 'MCP diagnostic material authoring did not pass.' }
if ((Get-FileHash -LiteralPath $scriptPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $scriptHash -or
    (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $wrapperHash) {
    throw 'Authoring script changed during MCP invocation.'
}
foreach ($fact in $sourceFacts) {
    if ((Get-FileHash -LiteralPath $fact.path -Algorithm SHA256).Hash.ToLowerInvariant() -cne $fact.sha256) {
        throw ('Production source changed unexpectedly: ' + $fact.path)
    }
}
if ((Get-FileHash -LiteralPath $mapPath -Algorithm SHA256).Hash.ToLowerInvariant() -cne $mapHash) {
    throw 'Production map changed unexpectedly during diagnostic material authoring.'
}
$outputs = @($result.saved_assets | ForEach-Object {
    $path = Join-Path $gameRoot ('unreal/SeaplaneVR/Content/' + $_.Substring(6) + '.uasset')
    @{path=$path;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
})
@{sources=$sourceFacts;outputs=$outputs;result=$result;map_sha256=$mapHash;script_sha256=$scriptHash;wrapper_sha256=$wrapperHash} |
    ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $outputPath -Encoding utf8
$result | ConvertTo-Json -Depth 5
