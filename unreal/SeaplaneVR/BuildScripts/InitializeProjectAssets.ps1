param([string]$EngineRoot = "")

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
& (Join-Path $PSScriptRoot "BuildEditor.ps1") -EngineRoot $ResolvedEngine

$EditorCmd = Join-Path $ResolvedEngine "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$Script = [System.IO.Path]::GetFullPath(
    (Join-Path $PSScriptRoot "InitializeProjectAssets.py"))
$Report = Join-Path (Split-Path -Parent $Project) "Saved\Bootstrap\project_assets.json"
$StartedAtUtc = [DateTime]::UtcNow
Invoke-SeaplaneNative -Executable $EditorCmd -Arguments @(
    $Project,
    "-unattended",
    "-nop4",
    "-nosplash",
    "-stdout",
    "-FullStdOutLogOutput",
    "-ExecutePythonScript=$Script"
)
$ReportInfo = Get-Item -LiteralPath $Report -ErrorAction SilentlyContinue
if ($null -eq $ReportInfo -or $ReportInfo.LastWriteTimeUtc -lt $StartedAtUtc) {
    throw "Unreal asset bootstrap did not produce a fresh report: $Report"
}
Write-Host "PROJECT_ASSET_BOOTSTRAP_DONE"
