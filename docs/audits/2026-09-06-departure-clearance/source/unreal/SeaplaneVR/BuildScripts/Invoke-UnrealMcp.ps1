[CmdletBinding(DefaultParameterSetName = "List")]
param(
    [string]$Endpoint = "http://127.0.0.1:8000/mcp",
    [Parameter(ParameterSetName = "List")][switch]$ListToolsets,
    [Parameter(Mandatory = $true, ParameterSetName = "Describe")]
    [string]$DescribeToolset,
    [Parameter(Mandatory = $true, ParameterSetName = "Call")]
    [string]$Toolset,
    [Parameter(Mandatory = $true, ParameterSetName = "Call")]
    [string]$Tool,
    [Parameter(ParameterSetName = "Call")]
    [string]$ArgumentsJson = "{}"
)

. "$PSScriptRoot\Common.ps1"

$ErrorActionPreference = "Stop"
$commonHeaders = @{ Accept = "application/json, text/event-stream" }
$initializeBody = @{
    jsonrpc = "2.0"
    id = 1
    method = "initialize"
    params = @{
        protocolVersion = "2025-11-25"
        capabilities = @{}
        clientInfo = @{ name = "seaplane-vr-mcp"; version = "1.0.0" }
    }
} | ConvertTo-Json -Depth 8 -Compress
$initialize = Invoke-WebRequest -Uri $Endpoint -Method Post `
    -Headers $commonHeaders -ContentType "application/json" -Body $initializeBody
$sessionId = [string]$initialize.Headers["Mcp-Session-Id"]
if ([string]::IsNullOrWhiteSpace($sessionId)) {
    throw "Unreal MCP initialize response did not include Mcp-Session-Id."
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
Invoke-WebRequest -Uri $Endpoint -Method Post -Headers $sessionHeaders `
    -ContentType "application/json" -Body $initializedBody | Out-Null

$requestId = 2
if ($PSCmdlet.ParameterSetName -eq "Describe") {
    $metaTool = "describe_toolset"
    $arguments = @{ toolset_name = $DescribeToolset }
}
elseif ($PSCmdlet.ParameterSetName -eq "Call") {
    $metaTool = "call_tool"
    $arguments = @{
        toolset_name = $Toolset
        tool_name = $Tool
        arguments = ($ArgumentsJson | ConvertFrom-Json -AsHashtable)
    }
}
else {
    $metaTool = "list_toolsets"
    $arguments = @{}
}
$body = @{
    jsonrpc = "2.0"
    id = $requestId
    method = "tools/call"
    params = @{ name = $metaTool; arguments = $arguments }
} | ConvertTo-Json -Depth 30 -Compress
$response = Invoke-RestMethod -Uri $Endpoint -Method Post `
    -Headers $sessionHeaders -ContentType "application/json" -Body $body
if ($null -ne $response.PSObject.Properties['error'] -and $null -ne $response.error) {
    throw ($response.error | ConvertTo-Json -Depth 10 -Compress)
}
if ($null -ne $response.result.PSObject.Properties['isError'] -and $response.result.isError) {
    throw ($response.result | ConvertTo-Json -Depth 30 -Compress)
}
foreach ($content in @($response.result.content)) {
    if ($content.type -eq "text") {
        Write-Output ([string]$content.text)
    }
    else {
        Write-Output ($content | ConvertTo-Json -Depth 20)
    }
}
