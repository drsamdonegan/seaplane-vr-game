# audit_collision_roles.ps1 -- fresh-process, read-only L_Island collision-role inventory.
[CmdletBinding()]
param(
    [string]$EvidencePath = ""
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "audit_collision_roles.py"
$mapPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\collision_roles_audit.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
New-Item -ItemType Directory -Force -Path $logDir,(Split-Path -Parent $EvidencePath) | Out-Null

function Get-Sha256([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

$started = Get-Date
$mapHashBefore = Get-Sha256 $mapPath
$pythonSha = Get-Sha256 $pythonScript
$stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
$stdoutLog = Join-Path $logDir "collision-role-audit-$stamp.stdout.log"
$stderrLog = Join-Path $logDir "collision-role-audit-$stamp.stderr.log"

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; collision audit requires exclusive project ownership"
    }
    foreach ($required in @($commandlet,$pythonScript,$mapPath)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
            throw "required file is missing: $required"
        }
    }
    Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_COLLISION_AUDIT_EVIDENCE = $EvidencePath
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-NullRHI", "-nohmd", "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> collision role audit"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(900 * 1000)) {
        try { $process.Kill() } catch {}
        $process.WaitForExit()
        throw "TIMEOUT during collision role audit; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|COLLISION_ROLE_AUDIT_FAIL|Out of video memory"
    if (($null -eq $exitCode) -or $exitCode -ne 0 -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "collision role audit failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "COLLISION_ROLE_AUDIT_PASS" -Quiet)) {
        throw "collision role audit emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $EvidencePath -PathType Leaf) -or
        (Get-Item -LiteralPath $EvidencePath).LastWriteTime -lt $started) {
        throw "collision role evidence was not written freshly: $EvidencePath"
    }
    $evidence = Get-Content -LiteralPath $EvidencePath -Raw | ConvertFrom-Json
    $mapHashAfter = Get-Sha256 $mapPath
    if (-not $evidence.ok -or $evidence.result -ne "PASS" -or
        $evidence.script.sha256 -ne $pythonSha -or
        $evidence.map_sha256_before -ne $mapHashBefore -or
        $evidence.map_sha256_after -ne $mapHashAfter -or
        $mapHashBefore -ne $mapHashAfter -or
        $evidence.component_count -le 0 -or
        @($evidence.components).Count -ne $evidence.component_count -or
        @($evidence.dirty_content_packages_before).Count -ne
            @($evidence.dirty_content_packages_after).Count) {
        throw "collision role evidence is stale, mutating, or incomplete: $EvidencePath"
    }
    Write-Output "COLLISION_ROLE_AUDIT_DONE components=$($evidence.component_count) violations=$($evidence.policy_violation_count) unclassified_colliders=$($evidence.unclassified_collider_count) map=$mapHashAfter evidence=$EvidencePath"
} finally {
    Remove-Item Env:SEAPLANE_COLLISION_AUDIT_EVIDENCE -ErrorAction SilentlyContinue
}
