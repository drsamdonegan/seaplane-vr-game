[CmdletBinding()]
param(
    [string]$EngineRoot,
    [int]$Port = 8000
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "Common.ps1")

$projectRoot = Split-Path -Parent $PSScriptRoot
$projectFile = Get-SeaplaneProjectPath
$resolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$editor = Join-Path $resolvedEngine "Engine\Binaries\Win64\UnrealEditor.exe"

$arguments = @(
    $projectFile,
    "-ModelContextProtocolStartServer",
    "-ModelContextProtocolPort=$Port",
    "-log"
)

Write-Host "Starting Unreal Editor: $editor"
Write-Host "MCP endpoint: http://127.0.0.1:$Port/mcp"
Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory $projectRoot
