Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Resolve-SeaplaneEngineRoot {
    param([string]$EngineRoot)

    $Candidate = $EngineRoot
    if ([string]::IsNullOrWhiteSpace($Candidate)) {
        $Candidate = $env:SEAPLANE_UE_ROOT
    }
    if ([string]::IsNullOrWhiteSpace($Candidate)) {
        throw "Pass -EngineRoot or set the task-specific SEAPLANE_UE_ROOT variable."
    }

    $Resolved = [System.IO.Path]::GetFullPath($Candidate)
    $BuildBat = Join-Path $Resolved "Engine\Build\BatchFiles\Build.bat"
    $RunUat = Join-Path $Resolved "Engine\Build\BatchFiles\RunUAT.bat"
    $EditorCmd = Join-Path $Resolved "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
    $VersionFile = Join-Path $Resolved "Engine\Build\Build.version"
    foreach ($Required in @($BuildBat, $RunUat, $EditorCmd, $VersionFile)) {
        if (-not (Test-Path -LiteralPath $Required -PathType Leaf)) {
            throw "Engine root is incomplete; missing $Required"
        }
    }

    $Version = Get-Content -LiteralPath $VersionFile -Raw | ConvertFrom-Json
    if ($Version.MajorVersion -ne 5 -or $Version.MinorVersion -ne 8) {
        throw "Expected the UE 5.8 candidate; found $($Version.MajorVersion).$($Version.MinorVersion).$($Version.PatchVersion)."
    }
    if ($Version.PatchVersion -lt 2) {
        throw "UE 5.8.2 or newer hotfix is required for the candidate smoke."
    }
    Write-Host "UE candidate: $($Version.MajorVersion).$($Version.MinorVersion).$($Version.PatchVersion) at $Resolved"
    return $Resolved
}

function Get-SeaplaneProjectPath {
    $Project = [System.IO.Path]::GetFullPath(
        (Join-Path $PSScriptRoot "..\SeaplaneVR.uproject"))
    if (-not (Test-Path -LiteralPath $Project -PathType Leaf)) {
        throw "Project descriptor not found: $Project"
    }
    return $Project
}

function Invoke-SeaplaneNative {
    param(
        [Parameter(Mandatory = $true)][string]$Executable,
        [Parameter(Mandatory = $true)][string[]]$Arguments
    )
    Write-Host "> $Executable $($Arguments -join ' ')"
    & $Executable @Arguments
    $ExitCode = $LASTEXITCODE
    if ($ExitCode -ne 0) {
        throw "Native command failed with exit code ${ExitCode}: $Executable"
    }
}
