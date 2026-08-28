param(
    [string]$EngineRoot = "",
    [string]$ArtifactDirectory = "",
    [string]$ArchiveDirectory = ""
)

. (Join-Path $PSScriptRoot "Common.ps1")
$ResolvedEngine = Resolve-SeaplaneEngineRoot -EngineRoot $EngineRoot
$Project = Get-SeaplaneProjectPath
$ProjectRoot = Split-Path -Parent $Project
$RepoRoot = [System.IO.Path]::GetFullPath((Join-Path $ProjectRoot "..\.."))

if ([string]::IsNullOrWhiteSpace($ArtifactDirectory)) {
    $ArtifactDirectory = Join-Path $RepoRoot `
        "artifacts\island\island-893c4f9c0ecbbba7"
}
$ArtifactDirectory = [System.IO.Path]::GetFullPath($ArtifactDirectory)
if ([string]::IsNullOrWhiteSpace($ArchiveDirectory)) {
    $ArchiveDirectory = Join-Path $ProjectRoot "LocalBuilds\Win64-Development"
}
$ArchiveDirectory = [System.IO.Path]::GetFullPath($ArchiveDirectory)

$Python = Get-Command "py.exe" -ErrorAction SilentlyContinue
$PythonArguments = @("-3")
if ($null -eq $Python) {
    $Python = Get-Command "python.exe" -ErrorAction SilentlyContinue
    $PythonArguments = @()
}
if ($null -eq $Python) {
    throw "Python 3 is required for source/artifact validation."
}
$PythonExecutable = $Python.Source

$GateDirectory = Join-Path $ProjectRoot "Saved\Gates\G1_PROJECT_BASELINE"
$AutomationDirectory = Join-Path $GateDirectory "AutomationReports"
$LaunchLog = Join-Path $GateDirectory "PackagedDesktopSmoke.log"
New-Item -ItemType Directory -Force -Path $GateDirectory | Out-Null

Write-Host "G1_STEP initialize Unreal assets"
& (Join-Path $PSScriptRoot "InitializeProjectAssets.ps1") `
    -EngineRoot $ResolvedEngine

Write-Host "G1_STEP validate required binary assets and G0 artifact"
$ScaffoldValidator = Join-Path $PSScriptRoot "ValidateScaffold.py"
& $PythonExecutable @PythonArguments $ScaffoldValidator `
    --require-binary-assets --artifact-dir $ArtifactDirectory
if ($LASTEXITCODE -ne 0) {
    throw "Scaffold validation failed with exit code $LASTEXITCODE."
}
$RuntimeValidator = Join-Path $RepoRoot "scripts\validate_runtime_bundle.py"
& $PythonExecutable @PythonArguments $RuntimeValidator $ArtifactDirectory
if ($LASTEXITCODE -ne 0) {
    throw "Runtime bundle validation failed with exit code $LASTEXITCODE."
}

Write-Host "G1_STEP build editor and run command-line Automation"
& (Join-Path $PSScriptRoot "RunTests.ps1") `
    -EngineRoot $ResolvedEngine -ReportDirectory $AutomationDirectory

Write-Host "G1_STEP package Win64 Development"
& (Join-Path $PSScriptRoot "PackageWin64.ps1") `
    -EngineRoot $ResolvedEngine `
    -Configuration Development `
    -ArchiveDirectory $ArchiveDirectory `
    -SkipTests

Write-Host "G1_STEP run packaged Automation through Gauntlet"
& (Join-Path $PSScriptRoot "RunPackagedTests.ps1") `
    -EngineRoot $ResolvedEngine `
    -PackagedBuild $ArchiveDirectory `
    -TestFilter "SeaplaneVR.Smoke"

Write-Host "G1_STEP prove bounded packaged desktop launch and clean exit"
& (Join-Path $PSScriptRoot "LaunchVRDiagnostics.ps1") `
    -PackagedBuild $ArchiveDirectory `
    -Desktop `
    -AutoExit `
    -Wait `
    -TimeoutSeconds 60 `
    -LogFile $LaunchLog

Write-Host "G1_STEP scan packaged launch log for high-confidence failures"
$LogScanner = Join-Path $PSScriptRoot "ScanUnrealLog.py"
$LogScanReport = Join-Path $GateDirectory "packaged_log_scan.json"
& $PythonExecutable @PythonArguments $LogScanner $LaunchLog `
    --json-out $LogScanReport
if ($LASTEXITCODE -ne 0) {
    throw "Packaged log scan failed with exit code $LASTEXITCODE."
}

$Executable = Get-ChildItem -LiteralPath $ArchiveDirectory `
    -Filter "SeaplaneVR.exe" -Recurse -File | Select-Object -First 1
if ($null -eq $Executable) {
    throw "Packaged executable disappeared before evidence collection."
}
$EngineVersion = Get-Content -LiteralPath `
    (Join-Path $ResolvedEngine "Engine\Build\Build.version") -Raw |
    ConvertFrom-Json
$ArtifactManifest = Get-Content -LiteralPath `
    (Join-Path $ArtifactDirectory "manifest.json") -Raw | ConvertFrom-Json
$BootstrapReport = Get-Content -LiteralPath `
    (Join-Path $ProjectRoot "Saved\Bootstrap\project_assets.json") -Raw |
    ConvertFrom-Json
$GitCommit = (& git -C $RepoRoot rev-parse HEAD).Trim()
$GitStatus = @(& git -C $RepoRoot status --short)
$Evidence = [ordered]@{
    gate = "G1_PROJECT_BASELINE"
    result = "AUTOMATED_PORTION_PASSED"
    completed_utc = [DateTime]::UtcNow.ToString("o")
    engine = "$($EngineVersion.MajorVersion).$($EngineVersion.MinorVersion).$($EngineVersion.PatchVersion)"
    engine_root = $ResolvedEngine
    project = $Project
    git_commit = $GitCommit
    dirty_worktree = ($GitStatus.Count -gt 0)
    artifact_build_id = $ArtifactManifest.build_id
    artifact_directory = $ArtifactDirectory
    template_sha256 = $BootstrapReport.template_sha256
    baseline_sha256 = $BootstrapReport.baseline_sha256
    automation_reports = $AutomationDirectory
    packaged_build = $ArchiveDirectory
    packaged_executable = $Executable.FullName
    packaged_executable_sha256 = (Get-FileHash -Algorithm SHA256 `
        -LiteralPath $Executable.FullName).Hash.ToLowerInvariant()
    packaged_launch_log = $LaunchLog
    packaged_log_scan = $LogScanReport
    chaos_regression_required = $true
    chaos_regression_test = "SeaplaneVR.Smoke.ChaosLifetime"
    chaos_regression_editor_passed = $true
    chaos_regression_packaged_passed = $true
    manual_log_review_required = $true
}
$EvidencePath = Join-Path $GateDirectory "g1_automated_evidence.json"
$Evidence | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $EvidencePath `
    -Encoding UTF8
Write-Host "G1_AUTOMATED_PORTION_PASSED $EvidencePath"
Write-Warning `
    "G1 is not accepted until the complete introduced-warning/log review is recorded."
