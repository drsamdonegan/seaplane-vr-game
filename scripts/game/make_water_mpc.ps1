# make_water_mpc.ps1 -- exclusive, two-process P0.E1 material-binding proof.
param(
    [string]$EvidencePath = ""
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "make_water_mpc.py"
$harnessScript = $MyInvocation.MyCommand.Path
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\water_mpc.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$evidenceDir = Split-Path -Parent $EvidencePath
$applyEvidence = Join-Path $evidenceDir "water_mpc_apply.json"
$reloadEvidence = Join-Path $evidenceDir "water_mpc_reload.json"
New-Item -ItemType Directory -Force -Path $logDir,$evidenceDir | Out-Null

$mapPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$mpcPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Water\MPC_Water.uasset"
$materialPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Environment\Materials\M_Water_Island.uasset"
$instancePath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Environment\Materials\MI_Water_Island.uasset"

function Get-Sha256([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Write-AtomicJson([string]$Path, $Payload) {
    $temporary = "$Path.tmp"
    $Payload | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}

function Invoke-WaterBinding([string]$Label, [string]$OutputPath) {
    Remove-Item -LiteralPath $OutputPath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_WATER_MPC_EVIDENCE = $OutputPath
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdoutLog = Join-Path $logDir "water-mpc-$Label-$stamp.stdout.log"
    $stderrLog = Join-Path $logDir "water-mpc-$Label-$stamp.stderr.log"
    $started = Get-Date
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-d3d11", "-sm5", "-nohmd", "-RenderOffscreen",
        "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> water MPC $Label"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(900 * 1000)) {
        try { $process.Kill() } catch {}
        throw "TIMEOUT during water MPC $Label; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|WATER_MPC_FAIL|Out of video memory|DXGI_ERROR_DEVICE"
    if (($null -ne $exitCode -and $exitCode -ne 0) -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "water MPC $Label failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "WATER_MPC_PASS" -Quiet)) {
        throw "water MPC $Label emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $OutputPath) -or
        (Get-Item -LiteralPath $OutputPath).LastWriteTime -lt $started) {
        throw "water MPC $Label evidence was not written freshly: $OutputPath"
    }
    $evidence = Get-Content -LiteralPath $OutputPath -Raw | ConvertFrom-Json
    if (-not $evidence.ok -or $evidence.result -ne "PASS" -or
        -not $evidence.map_unchanged -or -not $evidence.material.topology_exact) {
        throw "water MPC $Label evidence is red or incomplete: $OutputPath"
    }
    return $evidence
}

# Remove the authoritative gate before doing any work. A failure can never leave an earlier
# PASS behind for run_gates.ps1 to trust.
Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
$runStartedUtc = [DateTime]::UtcNow.ToString("o")
$pythonSha = Get-Sha256 $pythonScript
$harnessSha = Get-Sha256 $harnessScript
$mapHashBefore = Get-Sha256 $mapPath
$instanceHashBefore = Get-Sha256 $instancePath

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; water binding requires exclusive project ownership"
    }
    if (-not $mapHashBefore -or -not $instanceHashBefore -or -not $pythonSha -or -not $harnessSha) {
        throw "water binding preflight is missing a required source or asset"
    }

    $apply = Invoke-WaterBinding "apply" $applyEvidence
    if (-not (Test-Path -LiteralPath $mpcPath)) {
        throw "water MPC apply reported success but no asset exists: $mpcPath"
    }
    if ($apply.script_sha256 -ne $pythonSha) {
        throw "apply child did not execute the current Python script"
    }
    $mpcHashAfterApply = Get-Sha256 $mpcPath
    $materialHashAfterApply = Get-Sha256 $materialPath
    $instanceHashAfterApply = Get-Sha256 $instancePath

    $reload = Invoke-WaterBinding "reload-noop" $reloadEvidence
    if ($reload.script_sha256 -ne $pythonSha) {
        throw "reload child did not execute the current Python script"
    }
    $mpcHashAfterReload = Get-Sha256 $mpcPath
    $materialHashAfterReload = Get-Sha256 $materialPath
    $instanceHashAfterReload = Get-Sha256 $instancePath
    $mapHashAfter = Get-Sha256 $mapPath

    if (-not $reload.idempotent_noop -or $reload.action -ne "noop") {
        throw "fresh-process verification was not a no-op: $reloadEvidence"
    }
    if ($mpcHashAfterApply -ne $mpcHashAfterReload -or
        $materialHashAfterApply -ne $materialHashAfterReload) {
        throw "asset hashes changed during fresh-process no-op verification"
    }
    if ($instanceHashBefore -ne $instanceHashAfterApply -or
        $instanceHashBefore -ne $instanceHashAfterReload) {
        throw "MI_Water_Island changed even though the binding edits only its parent"
    }
    if ($mapHashBefore -ne $mapHashAfter) {
        throw "L_Island changed during the water binding proof"
    }

    $final = [ordered]@{
        schema_version = 2
        composite = $true
        result = "PASS"
        ok = $true
        started_utc = $runStartedUtc
        completed_utc = [DateTime]::UtcNow.ToString("o")
        scripts = [ordered]@{
            python = [ordered]@{ path = $pythonScript; sha256 = $pythonSha }
            harness = [ordered]@{ path = $harnessScript; sha256 = $harnessSha }
        }
        children = [ordered]@{
            apply = [ordered]@{ path = $applyEvidence; sha256 = (Get-Sha256 $applyEvidence); action = $apply.action }
            reload = [ordered]@{ path = $reloadEvidence; sha256 = (Get-Sha256 $reloadEvidence); action = $reload.action }
        }
        checks = [ordered]@{
            apply_pass = $true
            reload_pass = $true
            reload_noop = $true
            topology_exact = [bool]$reload.material.topology_exact
            five_required_bindings = (@($reload.material.reachable_mpc_bindings).Count -eq 5)
            compile_errors_zero = (@($reload.compile_errors).Count -eq 0)
            asset_hashes_stable_across_reload = $true
            instance_unchanged = $true
            map_unchanged = $true
            pass0_visible_displacement_cm = [double]$reload.pass0_visible_displacement_cm
        }
        assets = [ordered]@{
            mpc = [ordered]@{ path = $mpcPath; sha256 = $mpcHashAfterReload }
            material = [ordered]@{ path = $materialPath; sha256 = $materialHashAfterReload }
            instance = [ordered]@{ path = $instancePath; sha256 = $instanceHashAfterReload }
            map = [ordered]@{ path = $mapPath; sha256 = $mapHashAfter }
        }
    }
    if (-not $final.checks.topology_exact -or -not $final.checks.five_required_bindings -or
        -not $final.checks.compile_errors_zero -or
        $final.checks.pass0_visible_displacement_cm -ne 0.0) {
        throw "composite water proof contains a red material check"
    }
    Write-AtomicJson $EvidencePath $final
    Write-Output "WATER_MPC_DONE apply=$($apply.action) reload=noop bindings=$(@($reload.material.reachable_mpc_bindings).Count) map=$mapHashAfter evidence=$EvidencePath"
} catch {
    $failure = [ordered]@{
        schema_version = 2
        composite = $true
        result = "FAIL"
        ok = $false
        started_utc = $runStartedUtc
        completed_utc = [DateTime]::UtcNow.ToString("o")
        error = $_.Exception.Message
        scripts = [ordered]@{
            python = [ordered]@{ path = $pythonScript; sha256 = (Get-Sha256 $pythonScript) }
            harness = [ordered]@{ path = $harnessScript; sha256 = (Get-Sha256 $harnessScript) }
        }
        assets = [ordered]@{
            mpc = [ordered]@{ path = $mpcPath; sha256 = (Get-Sha256 $mpcPath) }
            material = [ordered]@{ path = $materialPath; sha256 = (Get-Sha256 $materialPath) }
            instance = [ordered]@{ path = $instancePath; sha256 = (Get-Sha256 $instancePath) }
            map = [ordered]@{ path = $mapPath; sha256 = (Get-Sha256 $mapPath) }
        }
    }
    Write-AtomicJson $EvidencePath $failure
    throw
} finally {
    Remove-Item Env:SEAPLANE_WATER_MPC_EVIDENCE -ErrorAction SilentlyContinue
}
