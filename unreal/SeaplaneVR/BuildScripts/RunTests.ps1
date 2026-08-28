param(
    [string]$EngineRoot = "",
    [string]$Filter = "SeaplaneVR",
    [string]$ReportDirectory = "",
    [switch]$SkipBuild
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
if (-not $SkipBuild) {
    & (Join-Path $PSScriptRoot "BuildEditor.ps1") -EngineRoot $ResolvedEngine
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

if ([string]::IsNullOrWhiteSpace($ReportDirectory)) {
    $ReportDirectory = Join-Path $PSScriptRoot "..\Saved\AutomationReports"
}
$ReportDirectory = [System.IO.Path]::GetFullPath($ReportDirectory)
New-Item -ItemType Directory -Force -Path $ReportDirectory | Out-Null
$EditorCmd = Join-Path $ResolvedEngine "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"

Invoke-SeaplaneNative -Executable $EditorCmd -Arguments @(
    $Project,
    "-unattended",
    "-nop4",
    "-NullRHI",
    "-nosplash",
    "-stdout",
    "-FullStdOutLogOutput",
    "-ExecCmds=Automation RunTests $Filter;Quit",
    "-ReportExportPath=$ReportDirectory",
    "-TestExit=Automation Test Queue Empty"
)
Write-Host "AUTOMATION_TESTS_DONE $ReportDirectory"
