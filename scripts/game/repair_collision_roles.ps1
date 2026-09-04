# repair_collision_roles.ps1 -- exact-map, two-process render/COLQ/COLV migration.
[CmdletBinding()]
param(
    [string]$EvidencePath = ""
)

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "repair_collision_roles.py"
$auditScript = Join-Path $here "audit_collision_roles.py"
$auditPath = Join-Path $gameRoot "gates\collision_roles_audit.json"
$harnessScript = $MyInvocation.MyCommand.Path
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\collision_role_repair.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$evidenceDir = Split-Path -Parent $EvidencePath
$applyEvidence = Join-Path $evidenceDir "collision_role_apply.json"
$verifyEvidence = Join-Path $evidenceDir "collision_role_verify.json"
$mapPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$initialMapSha = "8ed6362de46af4976c2668f69cdedd53b57b80c8a9d72dac84c39896c06155a4"
$auditInventorySha = "29fbe2f4b9ef75f9eb15401831fa7ffc7794df5638c716bc76e0615abd628828"
$backupDir = Join-Path $gameRoot "gates\backups"
$backupPath = Join-Path $backupDir "L_Island.before-role-collision-8ed6362de46af497.umap"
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

function Invoke-CollisionRole([string]$Mode, [string]$OutputPath) {
    Remove-Item -LiteralPath $OutputPath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_COLLISION_ROLE_MODE = $Mode
    $env:SEAPLANE_COLLISION_ROLE_EVIDENCE = $OutputPath
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdoutLog = Join-Path $logDir "collision-role-$($Mode.ToLowerInvariant())-$stamp.stdout.log"
    $stderrLog = Join-Path $logDir "collision-role-$($Mode.ToLowerInvariant())-$stamp.stderr.log"
    $started = Get-Date
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-NullRHI", "-nohmd", "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> collision role $Mode"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(900 * 1000)) {
        try { $process.Kill() } catch {}
        $process.WaitForExit()
        throw "TIMEOUT during collision role $Mode; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|COLLISION_ROLE_REPAIR_FAIL|Out of video memory"
    if (($null -eq $exitCode) -or $exitCode -ne 0 -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "collision role $Mode failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "COLLISION_ROLE_REPAIR_PASS" -Quiet)) {
        throw "collision role $Mode emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $OutputPath -PathType Leaf) -or
        (Get-Item -LiteralPath $OutputPath).LastWriteTime -lt $started) {
        throw "collision role $Mode evidence was not written freshly: $OutputPath"
    }
    $evidence = Get-Content -LiteralPath $OutputPath -Raw | ConvertFrom-Json
    if (-not $evidence.ok -or $evidence.result -ne "PASS" -or $evidence.mode -ne $Mode -or
        $evidence.expected_component_count -ne 156 -or
        $evidence.audit.inventory_sha256 -ne $auditInventorySha -or
        $evidence.counts_by_role.visual -ne 109 -or
        $evidence.counts_by_role.traversal_query -ne 44 -or
        $evidence.counts_by_role.vehicle_safety -ne 3 -or
        -not $evidence.all_roles_satisfied -or -not $evidence.semantic_fields_preserved -or
        $evidence.semantic_sha256_before -ne $evidence.semantic_sha256_after -or
        @($evidence.after).Count -ne 156 -or
        @($evidence.after | Where-Object {
            $_.collision.enabled -ne $_.expected_collision_enabled -or
            $_.collision.profile -ne $_.expected_collision_profile
        }).Count -ne 0) {
        throw "collision role $Mode evidence is red or incomplete: $OutputPath"
    }
    return $evidence
}

$startedUtc = [DateTime]::UtcNow.ToString("o")

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; collision role migration requires exclusive project ownership"
    }
    foreach ($required in @($commandlet,$pythonScript,$auditScript,$auditPath,$harnessScript,$mapPath)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) {
            throw "required file is missing: $required"
        }
    }
    $audit = Get-Content -LiteralPath $auditPath -Raw | ConvertFrom-Json
    if (-not $audit.ok -or $audit.result -ne "PASS" -or
        $audit.script.sha256 -ne (Get-Sha256 $auditScript) -or
        $audit.map_sha256_before -ne $initialMapSha -or
        $audit.map_sha256_after -ne $initialMapSha -or
        $audit.inventory_sha256 -ne $auditInventorySha -or
        $audit.component_count -ne 156 -or $audit.policy_violation_count -ne 106 -or
        $audit.unclassified_collider_count -ne 0) {
        throw "pre-repair collision audit is stale or incomplete: $auditPath"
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
            throw "existing collision-role evidence is unreadable: $priorPath"
        }
    }
    if (Test-Path -LiteralPath $backupPath -PathType Leaf) {
        if ((Get-Sha256 $backupPath) -ne $initialMapSha) {
            throw "existing pre-role backup does not match the required input map: $backupPath"
        }
        if ($mapHashBefore -ne $initialMapSha -and $mapHashBefore -notin $priorBoundMapHashes) {
            throw "current map is neither the initial input nor a prior role-evidence output: $mapHashBefore"
        }
    } else {
        if ($mapHashBefore -ne $initialMapSha) {
            throw "refusing to create a misleading backup: current map is $mapHashBefore, expected $initialMapSha"
        }
        Copy-Item -LiteralPath $mapPath -Destination $backupPath
        if ((Get-Sha256 $backupPath) -ne $initialMapSha) {
            throw "pre-role backup is not byte-identical: $backupPath"
        }
    }

    Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
    $apply = Invoke-CollisionRole "APPLY" $applyEvidence
    if ($apply.script.sha256 -ne $pythonSha -or $apply.map_sha256_before -ne $mapHashBefore) {
        throw "APPLY evidence does not bind the current script and input map"
    }
    if ($mapHashBefore -eq $initialMapSha -and
        (-not $apply.changed -or $apply.changed_component_count -ne 106 -or
         $apply.changed_by_role.visual -ne 59 -or
         $apply.changed_by_role.traversal_query -ne 44 -or
         $apply.changed_by_role.vehicle_safety -ne 3)) {
        throw "first APPLY did not change the exact audited 59/44/3 role partition"
    }
    $mapHashAfterApply = Get-Sha256 $mapPath
    if ($apply.map_sha256_after -ne $mapHashAfterApply) {
        throw "APPLY evidence does not bind the saved output map"
    }

    $verify = Invoke-CollisionRole "VERIFY" $verifyEvidence
    $mapHashAfterVerify = Get-Sha256 $mapPath
    if ($verify.script.sha256 -ne $pythonSha -or -not $verify.idempotent_noop -or
        $verify.changed -or $verify.changed_component_count -ne 0 -or $verify.save_called -or
        $verify.map_sha256_before -ne $mapHashAfterApply -or
        $verify.map_sha256_after -ne $mapHashAfterVerify -or
        $apply.semantic_sha256_before -ne $verify.semantic_sha256_after -or
        $apply.semantic_sha256_after -ne $verify.semantic_sha256_before -or
        $mapHashAfterApply -ne $mapHashAfterVerify) {
        throw "fresh-process VERIFY was not a semantic and hash-stable no-op"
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
            audit = [ordered]@{ path = $auditScript; sha256 = (Get-Sha256 $auditScript) }
        }
        source_audit = [ordered]@{
            path = $auditPath
            sha256 = (Get-Sha256 $auditPath)
            inventory_sha256 = $auditInventorySha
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
        roles = [ordered]@{
            visual = [ordered]@{ count = 109; enabled = "NO_COLLISION"; profile = "NoCollision" }
            traversal_query = [ordered]@{ count = 44; enabled = "QUERY_ONLY"; profile = "IslandTraversalQuery" }
            vehicle_safety = [ordered]@{ count = 3; enabled = "QUERY_AND_PHYSICS"; profile = "IslandAircraftSafety" }
            changed_component_count = [int]$apply.changed_component_count
            semantic_sha256 = $verify.semantic_sha256_after
        }
        checks = [ordered]@{
            apply_pass = $true
            verify_pass = $true
            verify_noop = $true
            map_stable_across_fresh_verify = $true
            backup_byte_identical = ((Get-Sha256 $backupPath) -eq $initialMapSha)
            exact_audit_inventory = ($verify.audit.inventory_sha256 -eq $auditInventorySha)
            exact_role_partition = ($verify.counts_by_role.visual -eq 109 -and
                                    $verify.counts_by_role.traversal_query -eq 44 -and
                                    $verify.counts_by_role.vehicle_safety -eq 3)
            all_roles_satisfied = [bool]$verify.all_roles_satisfied
            semantic_fields_preserved = ([bool]$apply.semantic_fields_preserved -and
                                         $apply.semantic_sha256_before -eq $verify.semantic_sha256_after)
        }
    }
    if (@($final.checks.Values | Where-Object { -not $_ }).Count -gt 0) {
        throw "collision role composite contains a red check"
    }
    Write-AtomicJson $EvidencePath $final
    Write-Output "COLLISION_ROLE_REPAIR_DONE changed=$($apply.changed) components=$($apply.changed_component_count) map=$mapHashAfterVerify evidence=$EvidencePath"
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
    Remove-Item Env:SEAPLANE_COLLISION_ROLE_MODE -ErrorAction SilentlyContinue
    Remove-Item Env:SEAPLANE_COLLISION_ROLE_EVIDENCE -ErrorAction SilentlyContinue
}
