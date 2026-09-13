[CmdletBinding()]
param(
    [string]$EngineRoot,
    [ValidateSet(8000)][int]$Port = 8000,
    [string]$EvidenceDirectory,
    [switch]$NoHmd,
    [switch]$Flat,
    [switch]$ImpostorBaker
)

$ErrorActionPreference = "Stop"

. (Join-Path $PSScriptRoot "Common.ps1")

$projectRoot = Split-Path -Parent $PSScriptRoot
$projectFile = Get-SeaplaneProjectPath
$resolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$editor = Join-Path $resolvedEngine "Engine\Binaries\Win64\UnrealEditor.exe"

$activeVrProcesses = @(Get-Process -Name 'SeaplaneVR*' -ErrorAction SilentlyContinue)
if ($activeVrProcesses.Count -gt 0) {
    throw "SeaplaneVR test processes $($activeVrProcesses.Id -join ', ') own the GPU. Wait for the test handoff before starting Unreal MCP."
}
if (Get-Process -Name 'UnrealEditor*','blender' -ErrorAction SilentlyContinue) {
    throw 'An editor or Blender already owns the authoring session. Inspect it before launching another.'
}
if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
    throw 'The MCP port is already in use.'
}
$record = $null
if ($EvidenceDirectory) {
    $workspaceRoot = [IO.Path]::GetFullPath((Join-Path $projectRoot '../..'))
    $evidenceRoot = [IO.Path]::GetFullPath($EvidenceDirectory)
    $allowedRoot = [IO.Path]::GetFullPath((Join-Path $workspaceRoot 'gates')) + [IO.Path]::DirectorySeparatorChar
    if (-not $evidenceRoot.StartsWith($allowedRoot, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Editor launch evidence must be inside this workspace gates directory.'
    }
    New-Item -ItemType Directory -Force -Path $evidenceRoot | Out-Null
    $record = Join-Path $evidenceRoot 'editor-process.json'
    if (Test-Path -LiteralPath $record) { throw 'Retain the previous editor launch record.' }
}

$arguments = @(
    ('"' + $projectFile + '"'),
    '/Game/SeaplaneVR/Maps/L_IslandJourney_V1',
    '-d3d11', '-sm5', '-NoSplash', '-NoSound', '-NoLiveCoding', '-unattended',
    "-ModelContextProtocolStartServer",
    "-ModelContextProtocolPort=$Port",
    '-ExecCmds=ModelContextProtocol.RefreshTools'
)
if ($record) { $arguments += '-abslog="' + (Join-Path $evidenceRoot 'editor.log') + '"' }
if ($NoHmd) { $arguments += '-nohmd' }
if ($Flat) { $arguments += '-flat' }
if ($ImpostorBaker) { $arguments += '-EnablePlugins=ImpostorBaker' }

Write-Host "Starting Unreal Editor: $editor"
Write-Host "MCP endpoint: http://127.0.0.1:$Port/mcp"
$process = Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory $projectRoot -WindowStyle Hidden -PassThru
if ($record) {
    @{pid=$process.Id; started=$process.StartTime.ToString('o'); editor=$editor; project=$projectFile;
      arguments=$arguments; endpoint="http://127.0.0.1:$Port/mcp"} |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $record -Encoding utf8
}
Write-Host "Owned editor PID: $($process.Id)"
