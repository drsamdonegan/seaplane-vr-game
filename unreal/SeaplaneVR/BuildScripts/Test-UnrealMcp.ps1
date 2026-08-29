[CmdletBinding()]
param(
    [string]$ProjectRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$Endpoint = "http://127.0.0.1:8000/mcp"
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "Common.ps1")

$projectFile = Join-Path $ProjectRoot "SeaplaneVR.uproject"
$editorSettings = Join-Path $ProjectRoot "Config\DefaultEditorPerProjectUserSettings.ini"
$workspaceRoot = Split-Path -Parent (Split-Path -Parent $ProjectRoot)
$codexConfig = Join-Path $workspaceRoot ".codex\config.toml"

if (-not (Test-Path -LiteralPath $projectFile)) {
    throw "Unreal project not found: $projectFile"
}

$project = Get-Content -Raw -LiteralPath $projectFile | ConvertFrom-Json
$requiredPlugins = @("PythonScriptPlugin", "ModelContextProtocol", "AllToolsets")
$pluginState = @{}
foreach ($plugin in $project.Plugins) {
    $pluginState[$plugin.Name] = [bool]$plugin.Enabled
}

$failed = $false
Write-Host "SeaplaneVR Unreal MCP configuration"
Write-Host "  Engine association: $($project.EngineAssociation)"

foreach ($pluginName in $requiredPlugins) {
    $enabled = $pluginState.ContainsKey($pluginName) -and $pluginState[$pluginName]
    $marker = if ($enabled) { "OK" } else { "MISSING" }
    Write-Host "  [$marker] Plugin: $pluginName"
    if (-not $enabled) { $failed = $true }
}

$autoStartConfigured = (Test-Path -LiteralPath $editorSettings) -and
    ((Get-Content -Raw -LiteralPath $editorSettings) -match "bAutoStartServer\s*=\s*True")
Write-Host "  [$(if ($autoStartConfigured) { 'OK' } else { 'MISSING' })] MCP auto-start defaults"
if (-not $autoStartConfigured) { $failed = $true }

$codexConfigured = (Test-Path -LiteralPath $codexConfig) -and
    ((Get-Content -Raw -LiteralPath $codexConfig) -match [regex]::Escape($Endpoint))
Write-Host "  [$(if ($codexConfigured) { 'OK' } else { 'MISSING' })] Codex MCP configuration"
if (-not $codexConfigured) { $failed = $true }

$endpointUri = [Uri]$Endpoint
$portOpen = Test-NetConnection -ComputerName $endpointUri.Host -Port $endpointUri.Port -InformationLevel Quiet -WarningAction SilentlyContinue
Write-Host "  [$(if ($portOpen) { 'OK' } else { 'OFFLINE' })] Unreal MCP endpoint: $Endpoint"

if (-not $portOpen) {
    Write-Host "  Start Unreal Editor with this project. The MCP server should start automatically."
}

if ($failed) {
    exit 1
}

if (-not $portOpen) {
    exit 2
}

try {
    $commonHeaders = @{ Accept = "application/json, text/event-stream" }
    $initializeBody = @{
        jsonrpc = "2.0"
        id = 1
        method = "initialize"
        params = @{
            protocolVersion = "2025-11-25"
            capabilities = @{}
            clientInfo = @{
                name = "seaplane-vr-mcp-check"
                version = "1.0.0"
            }
        }
    } | ConvertTo-Json -Depth 8 -Compress

    $initialize = Invoke-WebRequest `
        -Uri $Endpoint `
        -Method Post `
        -Headers $commonHeaders `
        -ContentType "application/json" `
        -Body $initializeBody

    $sessionId = [string]$initialize.Headers["Mcp-Session-Id"]
    if ([string]::IsNullOrWhiteSpace($sessionId)) {
        throw "The MCP initialize response did not provide a session ID."
    }

    $sessionHeaders = @{
        Accept = "application/json, text/event-stream"
        "Mcp-Session-Id" = $sessionId
    }
    $initializedBody = @{
        jsonrpc = "2.0"
        method = "notifications/initialized"
        params = @{}
    } | ConvertTo-Json -Depth 4 -Compress
    Invoke-WebRequest `
        -Uri $Endpoint `
        -Method Post `
        -Headers $sessionHeaders `
        -ContentType "application/json" `
        -Body $initializedBody | Out-Null

    $listBody = @{
        jsonrpc = "2.0"
        id = 2
        method = "tools/list"
        params = @{}
    } | ConvertTo-Json -Depth 4 -Compress
    $toolList = Invoke-RestMethod `
        -Uri $Endpoint `
        -Method Post `
        -Headers $sessionHeaders `
        -ContentType "application/json" `
        -Body $listBody

    $toolNames = @($toolList.result.tools | ForEach-Object { $_.name })
    $requiredMetaTools = @("list_toolsets", "describe_toolset", "call_tool")
    $missingMetaTools = @($requiredMetaTools | Where-Object { $_ -notin $toolNames })
    if ($missingMetaTools.Count -gt 0) {
        throw "Missing MCP discovery tools: $($missingMetaTools -join ', ')"
    }

    $toolsetBody = @{
        jsonrpc = "2.0"
        id = 3
        method = "tools/call"
        params = @{
            name = "list_toolsets"
            arguments = @{}
        }
    } | ConvertTo-Json -Depth 8 -Compress
    $toolsetResponse = Invoke-RestMethod `
        -Uri $Endpoint `
        -Method Post `
        -Headers $sessionHeaders `
        -ContentType "application/json" `
        -Body $toolsetBody

    $toolsetText = [string]$toolsetResponse.result.content[0].text
    $toolsetCount = ([regex]::Matches($toolsetText, "(?m)^- ")).Count
    if ($toolsetCount -lt 1) {
        throw "Unreal MCP returned no discoverable toolsets."
    }

    Write-Host "  [OK] MCP initialize and tools/list"
    Write-Host "  [OK] Discoverable Unreal toolsets: $toolsetCount"
}
catch {
    Write-Error "MCP protocol validation failed: $($_.Exception.Message)"
    exit 3
}

exit 0
