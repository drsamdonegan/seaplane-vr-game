# Shared fail-closed input snapshot helpers for the P1.A1 Automation launchers.
# The caller must define $gameRoot before dot-sourcing this file.

function Invoke-NativeCapture([string]$Executable, [string[]]$Arguments = @()) {
    # Windows PowerShell 5.1 promotes redirected native stderr to NativeCommandError when
    # the caller uses Stop. Expected nonzero validator/test exits must remain inspectable.
    $previousErrorAction = $ErrorActionPreference
    $captured = @()
    $nativeExit = $null
    try {
        $ErrorActionPreference = "Continue"
        $captured = @(& $Executable @Arguments 2>&1)
        $nativeExit = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousErrorAction
    }
    if ($null -eq $nativeExit) { throw "Native command produced no exit code: $Executable" }
    return [pscustomobject]@{
        exit_code = [int]$nativeExit
        output = @($captured | ForEach-Object { "$_" })
    }
}

function Get-Sha256Shared([string]$Path) {
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($sha.ComputeHash($stream))).Replace("-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
        $stream.Dispose()
    }
}

function New-FileRow([string]$Path) {
    if ([string]::IsNullOrWhiteSpace($Path) -or -not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        return $null
    }
    $item = Get-Item -LiteralPath $Path
    return [pscustomobject]@{
        path = $item.FullName
        sha256 = Get-Sha256Shared $item.FullName
        bytes = [int64]$item.Length
    }
}

function Get-BoundInputPaths {
    $roots = @(
        [pscustomobject]@{ path = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVR"; extensions = @(".h", ".cpp", ".cs") },
        [pscustomobject]@{ path = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVROpenXRDiagnostics"; extensions = @(".h", ".cpp", ".cs") },
        [pscustomobject]@{ path = Join-Path $gameRoot "unreal\SeaplaneVR\Source\SeaplaneVRTests"; extensions = @(".h", ".cpp", ".cs") },
        [pscustomobject]@{ path = Join-Path $gameRoot "unreal\SeaplaneVR\Config"; extensions = @(".ini") },
        [pscustomobject]@{ path = Join-Path $gameRoot "unreal\SeaplaneVR\Plugins\SeaplaneVRGauntlet\Source\SeaplaneVRGauntlet"; extensions = @(".h", ".cpp", ".cs") },
        [pscustomobject]@{ path = Join-Path $gameRoot "unreal\SeaplaneVR\Content"; extensions = @(".uasset", ".umap") }
    )
    $paths = @()
    foreach ($root in $roots) {
        if (-not (Test-Path -LiteralPath $root.path -PathType Container)) {
            throw "Bound input root is missing: $($root.path)"
        }
        $matches = @(Get-ChildItem -LiteralPath $root.path -Recurse -File | Where-Object {
            $root.extensions -ccontains $_.Extension.ToLowerInvariant()
        })
        if ($matches.Count -eq 0) { throw "Bound input root has no matching files: $($root.path)" }
        $paths += @($matches | ForEach-Object { $_.FullName })
    }
    $ordered = @($paths | Sort-Object -Unique)
    if ($ordered.Count -ne $paths.Count) { throw "Bound input roots overlap or contain duplicate paths" }
    return $ordered
}

function Test-FileRowCurrent($Row) {
    if ($null -eq $Row -or -not (Test-Path -LiteralPath "$($Row.path)" -PathType Leaf)) { return $false }
    try {
        $current = New-FileRow "$($Row.path)"
        return $current.path -ieq "$($Row.path)" -and
            $current.sha256 -ceq "$($Row.sha256)" -and
            $current.bytes -eq [int64]$Row.bytes
    } catch { return $false }
}

function Test-InputSnapshotUnchanged($Inputs, [string[]]$BeforeBoundPaths) {
    try {
        $afterBoundPaths = @(Get-BoundInputPaths)
        if ($afterBoundPaths.Count -ne $BeforeBoundPaths.Count) { return $false }
        for ($index = 0; $index -lt $BeforeBoundPaths.Count; $index++) {
            if ($afterBoundPaths[$index] -ine $BeforeBoundPaths[$index]) { return $false }
        }
        foreach ($property in $Inputs.GetEnumerator()) {
            if ($property.Key -in @("bound_inputs", "test_sources")) { continue }
            if (-not (Test-FileRowCurrent $property.Value)) { return $false }
        }
        if ($Inputs.Contains("test_sources")) {
            foreach ($row in @($Inputs.test_sources)) {
                if (-not (Test-FileRowCurrent $row)) { return $false }
            }
        }
        foreach ($row in @($Inputs.bound_inputs)) {
            if (-not (Test-FileRowCurrent $row)) { return $false }
        }
        return $true
    } catch { return $false }
}
