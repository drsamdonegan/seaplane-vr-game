param([string]$EngineRoot = "")

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
& (Join-Path $PSScriptRoot "BuildEditor.ps1") -EngineRoot $ResolvedEngine
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$EditorCmd = Join-Path $ResolvedEngine "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$Script = [System.IO.Path]::GetFullPath(
    (Join-Path $PSScriptRoot "InitializeProjectAssets.py"))
Invoke-SeaplaneNative -Executable $EditorCmd -Arguments @(
    $Project,
    "-unattended",
    "-nop4",
    "-nosplash",
    "-stdout",
    "-FullStdOutLogOutput",
    "-ExecutePythonScript=$Script"
)
Write-Host "PROJECT_ASSET_BOOTSTRAP_DONE"
