[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$gameRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$config = Get-Content -LiteralPath (Join-Path $gameRoot 'scripts/game/env.json') -Raw | ConvertFrom-Json
$source = Join-Path $gameRoot 'gates/tooling-discovery/blender_mcp'
$venv = Join-Path $gameRoot '.runtime_logs/blender-mcp-venv'
$profile = Join-Path $gameRoot '.runtime_logs/blender-mcp-user'
$pin = '4309a39646e644261624bfcd2bca669b343b7621'
$listener = Get-NetTCPConnection -State Listen -LocalPort 9876 -ErrorAction SilentlyContinue
if ($listener) { throw 'Save and stop the owned Blender MCP session before reinstalling its addon.' }
$uv = (Get-Command uv -ErrorAction SilentlyContinue).Source
if (-not $uv) { $uv = Join-Path $env:USERPROFILE '.local/bin/uv.exe' }
if (-not (Test-Path -LiteralPath $uv)) { throw 'uv is required to create the isolated MCP environment.' }
if (-not (Test-Path -LiteralPath $config.blender)) { throw 'Blender from scripts/game/env.json is missing.' }
New-Item -ItemType Directory -Force -Path (Split-Path $source), (Split-Path $venv) | Out-Null
if (-not (Test-Path -LiteralPath $source)) {
    & git clone --no-checkout https://projects.blender.org/lab/blender_mcp.git $source
    if ($LASTEXITCODE -ne 0) { throw 'Blender MCP source clone failed.' }
    & git -C $source checkout --detach $pin
    if ($LASTEXITCODE -ne 0) { throw 'Blender MCP pinned checkout failed.' }
}
$actual = & git -C $source rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $actual.Trim() -ne $pin) { throw 'Existing MCP source is not the reviewed pin; preserve it and inspect.' }
$dirty = & git -C $source status --porcelain --untracked-files=no
if ($dirty) { throw 'Reviewed MCP source has tracked edits; preserve and inspect them.' }
if (-not (Test-Path -LiteralPath (Join-Path $venv 'Scripts/python.exe'))) {
    & $uv venv $venv --python python
    if ($LASTEXITCODE -ne 0) { throw 'MCP virtual environment creation failed.' }
}
# This source uses FastMCP from SDK v1; unconstrained installation currently selects incompatible v2.
& $uv pip install --python (Join-Path $venv 'Scripts/python.exe') (Join-Path $source 'mcp') 'mcp[cli]==1.29.0'
if ($LASTEXITCODE -ne 0) { throw 'MCP package installation failed.' }
$packageOutput = Split-Path $source
& $config.blender --background --factory-startup --command extension build "--source-dir=$source/addon/blender_mcp_addon" "--output-dir=$packageOutput"
if ($LASTEXITCODE -ne 0) { throw 'MCP addon build failed.' }
$previousProfile = $env:BLENDER_USER_RESOURCES
try {
    $env:BLENDER_USER_RESOURCES = $profile
    & $config.blender --online-mode --background --factory-startup --command extension install-file (Join-Path $packageOutput 'mcp-1.0.0.zip') --repo user_default --enable
    if ($LASTEXITCODE -ne 0) { throw 'MCP addon installation failed.' }
}
finally { $env:BLENDER_USER_RESOURCES = $previousProfile }
& (Join-Path $venv 'Scripts/python.exe') -c 'import blmcp; from mcp.client.stdio import stdio_client; print("Blender MCP imports OK")'
if ($LASTEXITCODE -ne 0) { throw 'MCP imports failed.' }
Write-Output "Blender Lab MCP $pin installed in isolated profile $profile"
