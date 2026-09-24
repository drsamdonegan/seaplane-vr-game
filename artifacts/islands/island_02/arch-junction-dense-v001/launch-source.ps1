[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$gameRoot = (Resolve-Path 'C:/Users/User/Desktop/seaplane-vr-game').Path
$config = Get-Content -LiteralPath (Join-Path $gameRoot 'scripts/game/env.json') -Raw | ConvertFrom-Json
$activeVrProcesses = @(Get-Process -Name 'SeaplaneVR*' -ErrorAction SilentlyContinue)
if ($activeVrProcesses.Count -gt 0) {
    throw "SeaplaneVR test processes $($activeVrProcesses.Id -join ', ') own the GPU. Wait for the test handoff before starting Blender MCP."
}
if (Get-Process -Name 'UnrealEditor*','blender' -ErrorAction SilentlyContinue) {
    throw 'An editor or Blender already owns the authoring session. Inspect it before launching another.'
}
$logs = Join-Path $gameRoot 'gates/mcp/aaa166-arch-junction-dense-source-1'
$occupied = Get-NetTCPConnection -State Listen -LocalPort 9876 -ErrorAction SilentlyContinue
if ($occupied) { throw "Port 9876 is already owned by process $($occupied.OwningProcess); inspect or reuse that MCP session." }
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$env:TEMP='D:/SeaplaneVR-Authoring/new-island/editor-temp'
$env:TMP=$env:TEMP
$previousProfile = $env:BLENDER_USER_RESOURCES
try {
    $env:BLENDER_USER_RESOURCES = Join-Path $gameRoot '.runtime_logs/blender-mcp-user'
    $process = Start-Process -FilePath $config.blender -ArgumentList @('--online-mode', '--background', '--command', 'blender_mcp', '--host', '127.0.0.1', '--port', '9876') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logs 'blender-mcp.stdout.log') -RedirectStandardError (Join-Path $logs 'blender-mcp.stderr.log') -PassThru
    $process.Id | Set-Content -LiteralPath (Join-Path $logs 'blender-mcp.pid')
    [ordered]@{ pid = $process.Id; started = $process.StartTime.ToString('o'); endpoint = '127.0.0.1:9876'; profile = $env:BLENDER_USER_RESOURCES } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $logs 'blender-mcp-process.json')
}
finally { $env:BLENDER_USER_RESOURCES = $previousProfile }
Write-Output "Started Blender addon process $($process.Id). Verify readiness with blender_client.py before editing."
