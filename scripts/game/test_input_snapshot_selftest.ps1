# Editor-free negative control for the shared prelaunch/postlaunch input snapshot code.
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$temporaryBase = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
$gameRoot = Join-Path $temporaryBase ("seaplane-input-snapshot-" + [Guid]::NewGuid().ToString("N"))
$resolvedRoot = [System.IO.Path]::GetFullPath($gameRoot)
$safePrefix = $temporaryBase.TrimEnd('\') + '\seaplane-input-snapshot-'
if (-not $resolvedRoot.StartsWith($safePrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Refusing unsafe temporary self-test root: $resolvedRoot"
}

try {
    $fixtures = @(
        [pscustomobject]@{ path = "unreal\SeaplaneVR\Source\SeaplaneVR\Fixture.h"; value = "runtime" },
        [pscustomobject]@{ path = "unreal\SeaplaneVR\Source\SeaplaneVROpenXRDiagnostics\Fixture.cpp"; value = "diagnostics" },
        [pscustomobject]@{ path = "unreal\SeaplaneVR\Source\SeaplaneVRTests\Fixture.cs"; value = "tests" },
        [pscustomobject]@{ path = "unreal\SeaplaneVR\Config\Fixture.ini"; value = "config" },
        [pscustomobject]@{ path = "unreal\SeaplaneVR\Plugins\SeaplaneVRGauntlet\Source\SeaplaneVRGauntlet\Fixture.cpp"; value = "gauntlet" },
        [pscustomobject]@{ path = "unreal\SeaplaneVR\Content\Fixture.uasset"; value = "content" }
    )
    foreach ($fixture in $fixtures) {
        $path = Join-Path $gameRoot $fixture.path
        New-Item -ItemType Directory -Force -Path (Split-Path $path) | Out-Null
        Set-Content -LiteralPath $path -Value $fixture.value -Encoding utf8
    }

    . (Join-Path $here "test_evidence_common.ps1")
    $beforePaths = @(Get-BoundInputPaths)
    $inputs = [ordered]@{
        snapshot_harness = New-FileRow (Join-Path $here "test_evidence_common.ps1")
        bound_inputs = @($beforePaths | ForEach-Object { New-FileRow $_ })
    }
    if (-not (Test-InputSnapshotUnchanged $inputs $beforePaths)) {
        throw "unchanged baseline was rejected"
    }

    Add-Content -LiteralPath (Join-Path $gameRoot "unreal\SeaplaneVR\Content\Fixture.uasset") `
        -Value "mutated-during-run" -Encoding utf8
    if (Test-InputSnapshotUnchanged $inputs $beforePaths) {
        throw "mutation during run was accepted"
    }

    # Exercise the shared native-capture wrapper in Windows PowerShell 5.1 against an
    # actual missing-provenance validator result (stderr + exit 1). This is the exact
    # expected first-build condition that NativeCommandError used to abort.
    $fixtureManifest = Join-Path $gameRoot "scripts\game\required_tests.json"
    $fixtureEnvironment = Join-Path $gameRoot "scripts\game\env.json"
    New-Item -ItemType Directory -Force -Path (Split-Path $fixtureManifest) | Out-Null
    Copy-Item -LiteralPath (Join-Path $here "required_tests.json") -Destination $fixtureManifest -Force
    [ordered]@{
        ue = Join-Path $gameRoot "fake-engine\Engine"
        proj = Join-Path $gameRoot "unreal\SeaplaneVR\SeaplaneVR.uproject"
        python = "python"
    } | ConvertTo-Json | Set-Content -LiteralPath $fixtureEnvironment -Encoding utf8

    $pythonName = (Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json).python
    $pythonExe = (Get-Command -Name $pythonName -ErrorAction Stop).Source
    $validatorPath = Join-Path $here "test_coverage.py"
    $commonPath = Join-Path $here "test_evidence_common.ps1"
    $ps51Control = Join-Path $gameRoot "ps51_missing_provenance_control.ps1"
    @'
param(
    [string]$FixtureRoot,
    [string]$CommonPath,
    [string]$PythonExe,
    [string]$ValidatorPath,
    [string]$ManifestPath
)
Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$gameRoot = $FixtureRoot
. $CommonPath
$result = Invoke-NativeCapture $PythonExe @($ValidatorPath, "--game-root", $FixtureRoot,
    "--manifest", $ManifestPath, "--validate-build-provenance")
if ($result.exit_code -ne 1) { throw "expected validator exit 1, got $($result.exit_code)" }
if (@($result.output | Where-Object { $_ -match "build provenance is missing" }).Count -eq 0) {
    throw "missing-provenance stderr was not captured"
}
Write-Output "PS51_MISSING_PROVENANCE_CAPTURE PASS"
'@ | Set-Content -LiteralPath $ps51Control -Encoding utf8
    $powershellExe = Join-Path $env:SystemRoot "System32\WindowsPowerShell\v1.0\powershell.exe"
    $ps51Output = @(& $powershellExe -NoProfile -NonInteractive -ExecutionPolicy Bypass `
        -File $ps51Control -FixtureRoot $gameRoot -CommonPath $commonPath -PythonExe $pythonExe `
        -ValidatorPath $validatorPath -ManifestPath $fixtureManifest 2>&1)
    $ps51Exit = $LASTEXITCODE
    if ($ps51Exit -ne 0 -or
        @($ps51Output | ForEach-Object { "$_" } | Where-Object {
            $_ -ceq "PS51_MISSING_PROVENANCE_CAPTURE PASS"
        }).Count -ne 1) {
        throw "PowerShell 5.1 missing-provenance capture failed (exit=$ps51Exit): $($ps51Output -join '; ')"
    }

    Write-Output "TEST_INPUT_SNAPSHOT_SELFTEST PASS mutation and PS5.1 stderr controls rejected"
} finally {
    if ((Test-Path -LiteralPath $resolvedRoot -PathType Container) -and
        $resolvedRoot.StartsWith($safePrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        Remove-Item -LiteralPath $resolvedRoot -Recurse -Force
    }
}
