# repair_foliage_collision.ps1 -- exact-map, two-process visual-HISM collision migration.
[CmdletBinding()]
param(
    [string]$EvidencePath = ""
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "repair_foliage_collision.py"
$harnessScript = $MyInvocation.MyCommand.Path
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\foliage_collision_repair.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$evidenceDir = Split-Path -Parent $EvidencePath
$applyEvidence = Join-Path $evidenceDir "foliage_collision_apply.json"
$verifyEvidence = Join-Path $evidenceDir "foliage_collision_verify.json"
$mapPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$initialMapSha = "1907204da447967ff8b25e85343e009728e8df5abcd96d0a77a1c9e3c32914cc"
$backupDir = Join-Path $gameRoot "gates\backups"
$backupPath = Join-Path $backupDir "L_Island.before-foliage-collision-1907204da447967f.umap"
New-Item -ItemType Directory -Force -Path $logDir,$evidenceDir,$backupDir | Out-Null

function Get-Sha256([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Write-AtomicJson([string]$Path, $Payload) {
    $temporary = "$Path.tmp"
    $Payload | ConvertTo-Json -Depth 14 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}

function Invoke-FoliageCollision([string]$Mode, [string]$OutputPath) {
    Remove-Item -LiteralPath $OutputPath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_FOLIAGE_COLLISION_MODE = $Mode
    $env:SEAPLANE_FOLIAGE_COLLISION_EVIDENCE = $OutputPath
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdoutLog = Join-Path $logDir "foliage-collision-$($Mode.ToLowerInvariant())-$stamp.stdout.log"
    $stderrLog = Join-Path $logDir "foliage-collision-$($Mode.ToLowerInvariant())-$stamp.stderr.log"
    $started = Get-Date
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-NullRHI", "-nohmd", "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> foliage collision $Mode"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(900 * 1000)) {
        try { $process.Kill() } catch {}
        $process.WaitForExit()
        throw "TIMEOUT during foliage collision $Mode; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|FOLIAGE_COLLISION_FAIL|Out of video memory"
    if (($null -eq $exitCode) -or $exitCode -ne 0 -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "foliage collision $Mode failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "FOLIAGE_COLLISION_PASS" -Quiet)) {
        throw "foliage collision $Mode emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $OutputPath -PathType Leaf) -or
        (Get-Item -LiteralPath $OutputPath).LastWriteTime -lt $started) {
        throw "foliage collision $Mode evidence was not written freshly: $OutputPath"
    }
    $evidence = Get-Content -LiteralPath $OutputPath -Raw | ConvertFrom-Json
    if (-not $evidence.ok -or $evidence.result -ne "PASS" -or $evidence.mode -ne $Mode -or
        $evidence.expected_component_count -ne 49 -or $evidence.expected_instance_count -ne 8086 -or
        $evidence.inventory_sha256 -ne "39089f7f2bce94530ee4c95a88347f856ea397c453dfbb530e077f4e4ad7f48e" -or
        -not $evidence.all_collision_disabled -or -not $evidence.semantic_fields_preserved -or
        $evidence.semantic_sha256_before -ne $evidence.semantic_sha256_after -or
        @($evidence.after | Where-Object {
            $_.collision.enabled -ne "NO_COLLISION" -or $_.collision.profile -ne "NoCollision"
        }).Count -ne 0) {
        throw "foliage collision $Mode evidence is red or incomplete: $OutputPath"
    }
    return $evidence
}

$startedUtc = [DateTime]::UtcNow.ToString("o")

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; foliage collision migration requires exclusive project ownership"
    }
    foreach ($required in @($commandlet,$pythonScript,$harnessScript,$mapPath)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
            throw "required file is missing: $required"
        }
    }

    $pythonSha = Get-Sha256 $pythonScript
    $harnessSha = Get-Sha256 $harnessScript
    $mapHashBefore = Get-Sha256 $mapPath
    $priorBoundMapHashes = @()
    foreach ($priorPath in @($EvidencePath,$applyEvidence,$verifyEvidence)) {
        if (-not (Test-Path -LiteralPath $priorPath -PathType Leaf)) { continue }
        try {
            $prior = Get-Content -LiteralPath $priorPath -Raw | ConvertFrom-Json
            if ($prior.ok -and $prior.result -eq "PASS") {
                if ($prior.composite -and $prior.map.sha256_after) {
                    $priorBoundMapHashes += [string]$prior.map.sha256_after
                } elseif ($prior.map_sha256_after) {
                    $priorBoundMapHashes += [string]$prior.map_sha256_after
                }
            }
        } catch {
            throw "existing foliage evidence is unreadable: $priorPath"
        }
    }
    if (Test-Path -LiteralPath $backupPath -PathType Leaf) {
        if ((Get-Sha256 $backupPath) -ne $initialMapSha) {
            throw "existing pre-foliage backup does not match the required input map: $backupPath"
        }
        if ($mapHashBefore -ne $initialMapSha -and $mapHashBefore -notin $priorBoundMapHashes) {
            throw "current map is neither the initial input nor a prior foliage-evidence output: $mapHashBefore"
        }
    } else {
        if ($mapHashBefore -ne $initialMapSha) {
            throw "refusing to create a misleading backup: current map is $mapHashBefore, expected $initialMapSha"
        }
        Copy-Item -LiteralPath $mapPath -Destination $backupPath
        if ((Get-Sha256 $backupPath) -ne $initialMapSha) {
            throw "pre-foliage backup is not byte-identical: $backupPath"
        }
    }

    Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
    $apply = Invoke-FoliageCollision "APPLY" $applyEvidence
    if ($apply.script.sha256 -ne $pythonSha -or $apply.map_sha256_before -ne $mapHashBefore) {
        throw "APPLY evidence does not bind the current script and input map"
    }
    if ($mapHashBefore -eq $initialMapSha -and
        (-not $apply.changed -or $apply.changed_component_count -ne 49)) {
        throw "first APPLY did not change exactly the expected 49 components"
    }
    $mapHashAfterApply = Get-Sha256 $mapPath
    if ($apply.map_sha256_after -ne $mapHashAfterApply) {
        throw "APPLY evidence does not bind the saved output map"
    }

    $verify = Invoke-FoliageCollision "VERIFY" $verifyEvidence
    $mapHashAfterVerify = Get-Sha256 $mapPath
    if ($verify.script.sha256 -ne $pythonSha -or -not $verify.idempotent_noop -or
        $verify.changed -or $verify.changed_component_count -ne 0 -or $verify.save_called -or
        $verify.map_sha256_before -ne $mapHashAfterApply -or
        $verify.map_sha256_after -ne $mapHashAfterVerify -or
        $apply.semantic_sha256_before -ne $verify.semantic_sha256_after -or
        $apply.semantic_sha256_after -ne $verify.semantic_sha256_before -or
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
        backup = [ordered]@{
            path = $backupPath
            sha256 = (Get-Sha256 $backupPath)
            byte_identical_to_initial_map = ((Get-Sha256 $backupPath) -eq $initialMapSha)
        }
        map = [ordered]@{
            path = $mapPath
            sha256_before = $mapHashBefore
            sha256_after = $mapHashAfterVerify
            changed_on_apply = [bool]$apply.changed
            stable_across_fresh_verify = $true
        }
        foliage = [ordered]@{
            component_count = 49
            instance_count = 8086
            inventory_sha256 = $verify.inventory_sha256
            changed_component_count = [int]$apply.changed_component_count
            collision_enabled = "NO_COLLISION"
            collision_profile = "NoCollision"
            semantic_fields_preserved = [bool]$apply.semantic_fields_preserved
            semantic_sha256 = $verify.semantic_sha256_after
        }
        checks = [ordered]@{
            apply_pass = $true
            verify_pass = $true
            verify_noop = $true
            map_stable_across_fresh_verify = $true
            backup_byte_identical = ((Get-Sha256 $backupPath) -eq $initialMapSha)
            exact_inventory = ($verify.inventory_sha256 -eq "39089f7f2bce94530ee4c95a88347f856ea397c453dfbb530e077f4e4ad7f48e" -and
                               @($verify.after).Count -eq 49 -and
                               (($verify.after | Measure-Object -Property instance_count -Sum).Sum -eq 8086))
            collision_disabled = [bool]$verify.all_collision_disabled
            semantic_fields_preserved = ([bool]$apply.semantic_fields_preserved -and
                                         $apply.semantic_sha256_before -eq $verify.semantic_sha256_after)
        }
    }
    if (@($final.checks.Values | Where-Object { -not $_ }).Count -gt 0) {
        throw "foliage collision composite contains a red check"
    }
    Write-AtomicJson $EvidencePath $final
    Write-Output "FOLIAGE_COLLISION_DONE changed=$($apply.changed) components=$($apply.changed_component_count) map=$mapHashAfterVerify evidence=$EvidencePath"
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
        backup = [ordered]@{ path = $backupPath; sha256 = (Get-Sha256 $backupPath) }
        scripts = [ordered]@{
            python = [ordered]@{ path = $pythonScript; sha256 = (Get-Sha256 $pythonScript) }
            harness = [ordered]@{ path = $harnessScript; sha256 = (Get-Sha256 $harnessScript) }
        }
    }
    Write-AtomicJson $EvidencePath $failure
    throw
} finally {
    Remove-Item Env:SEAPLANE_FOLIAGE_COLLISION_MODE -ErrorAction SilentlyContinue
    Remove-Item Env:SEAPLANE_FOLIAGE_COLLISION_EVIDENCE -ErrorAction SilentlyContinue
}
