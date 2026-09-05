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

    Write-Output "TEST_INPUT_SNAPSHOT_SELFTEST PASS mutation-during-run rejected"
} finally {
    if ((Test-Path -LiteralPath $resolvedRoot -PathType Container) -and
        $resolvedRoot.StartsWith($safePrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        Remove-Item -LiteralPath $resolvedRoot -Recurse -Force
    }
}
