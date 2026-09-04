# repair_water_collision.ps1 -- exact-map, two-process visual-water collision migration.
[CmdletBinding()]
param(
    [string]$EvidencePath = ""
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "repair_water_collision.py"
$harnessScript = $MyInvocation.MyCommand.Path
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\water_collision_repair.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$evidenceDir = Split-Path -Parent $EvidencePath
$applyEvidence = Join-Path $evidenceDir "water_collision_apply.json"
$verifyEvidence = Join-Path $evidenceDir "water_collision_verify.json"
$mapPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
New-Item -ItemType Directory -Force -Path $logDir,$evidenceDir | Out-Null

function Get-Sha256([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Write-AtomicJson([string]$Path, $Payload) {
    $temporary = "$Path.tmp"
    $Payload | ConvertTo-Json -Depth 14 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}

function Invoke-WaterCollision([string]$Mode, [string]$OutputPath) {
    Remove-Item -LiteralPath $OutputPath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_WATER_COLLISION_MODE = $Mode
    $env:SEAPLANE_WATER_COLLISION_EVIDENCE = $OutputPath
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdoutLog = Join-Path $logDir "water-collision-$($Mode.ToLowerInvariant())-$stamp.stdout.log"
    $stderrLog = Join-Path $logDir "water-collision-$($Mode.ToLowerInvariant())-$stamp.stderr.log"
    $started = Get-Date
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-NullRHI", "-nohmd", "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> water collision $Mode"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(900 * 1000)) {
        try { $process.Kill() } catch {}
        $process.WaitForExit()
        throw "TIMEOUT during water collision $Mode; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|WATER_COLLISION_FAIL|Out of video memory"
    if (($null -eq $exitCode) -or $exitCode -ne 0 -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "water collision $Mode failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "WATER_COLLISION_PASS" -Quiet)) {
        throw "water collision $Mode emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $OutputPath -PathType Leaf) -or
        (Get-Item -LiteralPath $OutputPath).LastWriteTime -lt $started) {
        throw "water collision $Mode evidence was not written freshly: $OutputPath"
    }
    $evidence = Get-Content -LiteralPath $OutputPath -Raw | ConvertFrom-Json
    if (-not $evidence.ok -or $evidence.result -ne "PASS" -or $evidence.mode -ne $Mode -or
        $evidence.after.collision_enabled -ne "NO_COLLISION" -or
        $evidence.after.collision_profile -ne "NoCollision" -or
        -not $evidence.semantic_fields_preserved) {
        throw "water collision $Mode evidence is red or incomplete: $OutputPath"
    }
    return $evidence
}

Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
$startedUtc = [DateTime]::UtcNow.ToString("o")

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; water collision migration requires exclusive project ownership"
    }
    foreach ($required in @($commandlet,$pythonScript,$harnessScript,$mapPath)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
            throw "required file is missing: $required"
        }
    }

    $pythonSha = Get-Sha256 $pythonScript
    $harnessSha = Get-Sha256 $harnessScript
    $mapHashBefore = Get-Sha256 $mapPath
    $apply = Invoke-WaterCollision "APPLY" $applyEvidence
    if ($apply.script.sha256 -ne $pythonSha -or $apply.map_sha256_before -ne $mapHashBefore) {
        throw "APPLY evidence does not bind the current script and input map"
    }
    $mapHashAfterApply = Get-Sha256 $mapPath
    if ($apply.map_sha256_after -ne $mapHashAfterApply) {
        throw "APPLY evidence does not bind the saved output map"
    }

    $verify = Invoke-WaterCollision "VERIFY" $verifyEvidence
    $mapHashAfterVerify = Get-Sha256 $mapPath
    if ($verify.script.sha256 -ne $pythonSha -or -not $verify.idempotent_noop -or
        $verify.changed -or $verify.save_called -or
        $verify.map_sha256_before -ne $mapHashAfterApply -or
        $verify.map_sha256_after -ne $mapHashAfterVerify -or
        $mapHashAfterApply -ne $mapHashAfterVerify) {
        throw "fresh-process VERIFY was not a hash-stable no-op"
    }

    $final = [ordered]@{
        schema_version = 1
        composite = $true
        result = "PASS"
        ok = $true
        started_utc = $startedUtc
        completed_utc = [DateTime]::UtcNow.ToString("o")
        scripts = [ordered]@{
            python = [ordered]@{ path = $pythonScript; sha256 = $pythonSha }
            harness = [ordered]@{ path = $harnessScript; sha256 = $harnessSha }
        }
        children = [ordered]@{
            apply = [ordered]@{ path = $applyEvidence; sha256 = (Get-Sha256 $applyEvidence) }
            verify = [ordered]@{ path = $verifyEvidence; sha256 = (Get-Sha256 $verifyEvidence) }
        }
        map = [ordered]@{
            path = $mapPath
            sha256_before = $mapHashBefore
            sha256_after = $mapHashAfterVerify
            changed_on_apply = [bool]$apply.changed
            stable_across_fresh_verify = $true
        }
        ocean = [ordered]@{
            label = $verify.actor_label
            mesh = $verify.after.mesh
            collision_enabled = $verify.after.collision_enabled
            collision_profile = $verify.after.collision_profile
            semantic_fields_preserved = [bool]$apply.semantic_fields_preserved
        }
        checks = [ordered]@{
            apply_pass = $true
            verify_pass = $true
            verify_noop = $true
            map_stable_across_fresh_verify = $true
            exact_actor_and_mesh = ($verify.actor_label -eq "A_Island_Ocean" -and
                                    $verify.after.mesh -eq "/Game/Generated/Island/Geometry/SM_Island_Ocean.SM_Island_Ocean")
            collision_disabled = ($verify.after.collision_enabled -eq "NO_COLLISION" -and
                                  $verify.after.collision_profile -eq "NoCollision")
            semantic_fields_preserved = [bool]$apply.semantic_fields_preserved
        }
    }
    if (@($final.checks.Values | Where-Object { -not $_ }).Count -gt 0) {
        throw "water collision composite contains a red check"
    }
    Write-AtomicJson $EvidencePath $final
    Write-Output "WATER_COLLISION_DONE changed=$($apply.changed) map=$mapHashAfterVerify evidence=$EvidencePath"
} catch {
    $failure = [ordered]@{
        schema_version = 1
        composite = $true
        result = "FAIL"
        ok = $false
        started_utc = $startedUtc
        completed_utc = [DateTime]::UtcNow.ToString("o")
        error = $_.Exception.Message
        map = [ordered]@{ path = $mapPath; sha256 = (Get-Sha256 $mapPath) }
        scripts = [ordered]@{
            python = [ordered]@{ path = $pythonScript; sha256 = (Get-Sha256 $pythonScript) }
            harness = [ordered]@{ path = $harnessScript; sha256 = (Get-Sha256 $harnessScript) }
        }
    }
    Write-AtomicJson $EvidencePath $failure
    throw
} finally {
    Remove-Item Env:SEAPLANE_WATER_COLLISION_MODE -ErrorAction SilentlyContinue
    Remove-Item Env:SEAPLANE_WATER_COLLISION_EVIDENCE -ErrorAction SilentlyContinue
}
