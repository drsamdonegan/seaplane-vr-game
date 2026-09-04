# make_input.ps1 -- exclusive, two-process P0.I1 Enhanced Input asset proof.
param(
    [string]$EvidencePath = ""
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "make_input.py"
$harnessScript = $MyInvocation.MyCommand.Path
$assetDir = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Input"
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\input_contract.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$evidenceDir = Split-Path -Parent $EvidencePath
$applyEvidence = Join-Path $evidenceDir "input_contract_apply.json"
$noopEvidence = Join-Path $evidenceDir "input_contract_noop.json"
$auditEvidence = Join-Path $evidenceDir "input_contract_audit.json"
$expectedFiles = @(
    "IA_Pitch.uasset",
    "IA_Roll.uasset",
    "IA_Yaw.uasset",
    "IA_Throttle.uasset",
    "IA_Reset.uasset",
    "IA_EngineToggle.uasset",
    "IA_Recenter.uasset",
    "IMC_Gamepad.uasset"
)
New-Item -ItemType Directory -Force -Path $logDir,$evidenceDir | Out-Null

function Get-Sha256([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Get-InputAssetRows {
    $rows = @()
    foreach ($name in $expectedFiles) {
        $path = Join-Path $assetDir $name
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            throw "missing expected input asset: $path"
        }
        $item = Get-Item -LiteralPath $path
        $rows += [pscustomobject][ordered]@{
            name = $name
            path = $path
            sha256 = Get-Sha256 $path
            size = $item.Length
        }
    }
    $all = @(Get-ChildItem -LiteralPath $assetDir -File -Filter "*.uasset" | Sort-Object Name)
    if ($all.Count -ne $expectedFiles.Count) {
        throw "input asset inventory is $($all.Count); expected exactly $($expectedFiles.Count) UAssets"
    }
    return @($rows)
}

function Write-AtomicJson([string]$Path, $Payload) {
    $temporary = "$Path.tmp"
    $Payload | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}

function Invoke-InputBuild([string]$Label, [string]$OutputPath, [string]$Mode) {
    Remove-Item -LiteralPath $OutputPath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_INPUT_EVIDENCE = $OutputPath
    $env:SEAPLANE_INPUT_MODE = $Mode
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdoutLog = Join-Path $logDir "input-$Label-$stamp.stdout.log"
    $stderrLog = Join-Path $logDir "input-$Label-$stamp.stderr.log"
    $started = Get-Date
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-NullRHI", "-nohmd",
        "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> input contract $Label"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(600 * 1000)) {
        try { $process.Kill() } catch {}
        throw "TIMEOUT during input contract $Label; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|INPUT_ASSETS_FAIL|LogBlueprint: Error"
    if (($null -ne $exitCode -and $exitCode -ne 0) -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "input contract $Label failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "INPUT_ASSETS_PASS" -Quiet)) {
        throw "input contract $Label emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $OutputPath -PathType Leaf) -or
        (Get-Item -LiteralPath $OutputPath).LastWriteTime -lt $started) {
        throw "input contract $Label evidence was not written freshly: $OutputPath"
    }
    $evidence = Get-Content -LiteralPath $OutputPath -Raw | ConvertFrom-Json
    if (-not $evidence.ok -or $evidence.result -ne "PASS") {
        throw "input contract $Label evidence is red: $OutputPath"
    }
    foreach ($property in $evidence.verification.checks.PSObject.Properties) {
        if (-not $property.Value) {
            throw "input contract $Label check is red: $($property.Name)"
        }
    }
    return [pscustomobject]@{
        Evidence = $evidence
        Stdout = $stdoutLog
        Stderr = $stderrLog
    }
}

# A failed new run must never leave a stale authoritative PASS behind.
Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
$runStartedUtc = [DateTime]::UtcNow.ToString("o")
$pythonSha = Get-Sha256 $pythonScript
$harnessSha = Get-Sha256 $harnessScript

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; input generation requires exclusive project ownership"
    }
    if (-not $pythonSha -or -not $harnessSha) {
        throw "input contract preflight is missing a harness source"
    }

    $applyRun = Invoke-InputBuild "apply" $applyEvidence "APPLY"
    $apply = $applyRun.Evidence
    if ($apply.script_sha256 -ne $pythonSha) {
        throw "apply child did not execute the current Python generator"
    }
    $assetsAfterApply = @(Get-InputAssetRows)

    $noopRun = Invoke-InputBuild "apply-noop" $noopEvidence "APPLY"
    $noop = $noopRun.Evidence
    if ($noop.script_sha256 -ne $pythonSha) {
        throw "no-op child did not execute the current Python generator"
    }
    if (-not $noop.idempotent_noop -or $noop.action -ne "noop" -or $noop.mode -ne "APPLY" -or
        @($noop.changed_assets).Count -ne 0) {
        throw "fresh-process input generator was not an idempotent no-op: $noopEvidence"
    }
    $assetsAfterNoop = @(Get-InputAssetRows)
    $applyFingerprint = $assetsAfterApply | Select-Object name,sha256,size | ConvertTo-Json -Compress
    $noopFingerprint = $assetsAfterNoop | Select-Object name,sha256,size | ConvertTo-Json -Compress
    if ($applyFingerprint -ne $noopFingerprint) {
        throw "input asset inventory or hashes changed during the second-process no-op"
    }

    $auditRun = Invoke-InputBuild "reload-audit" $auditEvidence "AUDIT"
    $audit = $auditRun.Evidence
    if ($audit.script_sha256 -ne $pythonSha) {
        throw "audit child did not execute the current Python generator"
    }
    if (-not $audit.idempotent_noop -or $audit.action -ne "audit" -or $audit.mode -ne "AUDIT" -or
        @($audit.changed_assets).Count -ne 0) {
        throw "third-process input verification was not a read-only audit: $auditEvidence"
    }
    $assetsAfterAudit = @(Get-InputAssetRows)
    $auditFingerprint = $assetsAfterAudit | Select-Object name,sha256,size | ConvertTo-Json -Compress
    if ($noopFingerprint -ne $auditFingerprint) {
        throw "input asset inventory or hashes changed during the read-only audit"
    }

    $final = [ordered]@{
        schema_version = 2
        composite = $true
        result = "PASS"
        ok = $true
        started_utc = $runStartedUtc
        completed_utc = [DateTime]::UtcNow.ToString("o")
        engine = [ordered]@{ version = $audit.engine_version; rhi = "NullRHI (pure asset gate)" }
        scripts = [ordered]@{
            generator = [ordered]@{ path = $pythonScript; sha256 = $pythonSha }
            harness = [ordered]@{ path = $harnessScript; sha256 = $harnessSha }
        }
        children = [ordered]@{
            apply = [ordered]@{
                path = $applyEvidence
                sha256 = Get-Sha256 $applyEvidence
                action = $apply.action
                stdout = $applyRun.Stdout
                stderr = $applyRun.Stderr
            }
            noop = [ordered]@{
                path = $noopEvidence
                sha256 = Get-Sha256 $noopEvidence
                action = $noop.action
                stdout = $noopRun.Stdout
                stderr = $noopRun.Stderr
            }
            audit = [ordered]@{
                path = $auditEvidence
                sha256 = Get-Sha256 $auditEvidence
                action = $audit.action
                stdout = $auditRun.Stdout
                stderr = $auditRun.Stderr
            }
        }
        checks = [ordered]@{
            first_process_pass = $true
            second_process_noop = $true
            third_process_read_only_audit = $true
            current_generator_hash = $true
            exact_seven_actions = [bool]$audit.verification.checks.exact_seven_actions
            action_types_exact = [bool]$audit.verification.checks.action_types_exact
            action_stacks_exact = [bool]$audit.verification.checks.action_stacks_exact
            exact_20_mappings = [bool]$audit.verification.checks.exact_20_mappings
            gamepad_fallback_present = [bool]$audit.verification.checks.gamepad_fallback_present
            keyboard_fallback_present = [bool]$audit.verification.checks.keyboard_fallback_present
            mapping_profile_overrides_clear = [bool]$audit.verification.checks.mapping_profile_overrides_clear
            asset_inventory_hashes_stable = $true
        }
        verification = $audit.verification
        asset_files = $assetsAfterAudit
    }
    foreach ($checkName in $final.checks.Keys) {
        if (-not $final.checks[$checkName]) {
            throw "composite input proof contains a red check: $checkName"
        }
    }
    Write-AtomicJson $EvidencePath $final
    Write-Output "INPUT_CONTRACT_DONE apply=$($apply.action) second=noop third=audit actions=$($audit.verification.action_count) mappings=$($audit.verification.mapping_count) evidence=$EvidencePath"
} catch {
    $failure = [ordered]@{
        schema_version = 2
        composite = $true
        result = "FAIL"
        ok = $false
        started_utc = $runStartedUtc
        failed_utc = [DateTime]::UtcNow.ToString("o")
        error = $_.Exception.Message
        scripts = [ordered]@{
            generator = [ordered]@{ path = $pythonScript; sha256 = Get-Sha256 $pythonScript }
            harness = [ordered]@{ path = $harnessScript; sha256 = Get-Sha256 $harnessScript }
        }
    }
    Write-AtomicJson $EvidencePath $failure
    throw
} finally {
    Remove-Item Env:SEAPLANE_INPUT_EVIDENCE -ErrorAction SilentlyContinue
    Remove-Item Env:SEAPLANE_INPUT_MODE -ErrorAction SilentlyContinue
}
