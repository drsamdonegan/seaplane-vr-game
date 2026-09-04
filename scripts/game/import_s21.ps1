# import_s21.ps1 -- exclusive, two-process P0.G1 Interchange import proof.
param(
    [string]$EvidencePath = ""
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$siblingRoot = (Resolve-Path (Join-Path $gameRoot "..\Seaplanes")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$pythonScript = Join-Path $here "import_s21.py"
$harnessScript = $MyInvocation.MyCommand.Path
$destinationDir = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Aircraft\S21"
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\aircraft_import.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
$evidenceDir = Split-Path -Parent $EvidencePath
$applyEvidence = Join-Path $evidenceDir "aircraft_import_apply.json"
$reloadEvidence = Join-Path $evidenceDir "aircraft_import_reload.json"
New-Item -ItemType Directory -Force -Path $logDir,$evidenceDir | Out-Null

$sourcePaths = [ordered]@{
    fbx = Join-Path $gameRoot "exports\aircraft\S21_L0.fbx"
    report = Join-Path $gameRoot "exports\aircraft\S21_L0.json"
    params = Join-Path $gameRoot "scripts\aircraft\s21_params.json"
    builder = Join-Path $gameRoot "scripts\aircraft\build_s21.py"
}

function Get-Sha256([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLowerInvariant()
}

function Get-SourceRows {
    $rows = [ordered]@{}
    foreach ($name in $sourcePaths.Keys) {
        $path = $sourcePaths[$name]
        $rows[$name] = [ordered]@{ path = $path; sha256 = Get-Sha256 $path }
    }
    return $rows
}

function Get-AssetFiles {
    $rows = @()
    if (Test-Path -LiteralPath $destinationDir -PathType Container) {
        $rows = @(Get-ChildItem -LiteralPath $destinationDir -Recurse -File -Filter "*.uasset" |
            Sort-Object FullName | ForEach-Object {
                [ordered]@{
                    relative = $_.FullName.Substring($destinationDir.Length).TrimStart('\').Replace('\','/')
                    path = $_.FullName
                    sha256 = Get-Sha256 $_.FullName
                    size = $_.Length
                }
            })
    }
    return @($rows)
}

function Get-GitFacts([string]$Repository) {
    $sha = (& git -C $Repository rev-parse HEAD 2>$null).Trim()
    $dirty = @(& git -C $Repository status --porcelain=v1 2>$null).Count
    return [ordered]@{ path = $Repository; sha = $sha; dirty_paths = $dirty }
}

function Write-AtomicJson([string]$Path, $Payload) {
    $temporary = "$Path.tmp"
    $Payload | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}

function Invoke-AircraftImport([string]$Label, [string]$OutputPath) {
    Remove-Item -LiteralPath $OutputPath -Force -ErrorAction SilentlyContinue
    $env:SEAPLANE_AIRCRAFT_IMPORT_EVIDENCE = $OutputPath
    $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
    $stdoutLog = Join-Path $logDir "aircraft-import-$Label-$stamp.stdout.log"
    $stderrLog = Join-Path $logDir "aircraft-import-$Label-$stamp.stderr.log"
    $started = Get-Date
    $arguments = @(
        "`"$($config.proj)`"", "-run=pythonscript", "-script=$pythonScript",
        "-NullRHI", "-nohmd",
        "-DisablePlugins=AllToolsets,ModelContextProtocol",
        "-unattended", "-nosound", "-nosplash", "-nop4",
        "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    Write-Host "> aircraft import $Label"
    $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(900 * 1000)) {
        try { $process.Kill() } catch {}
        throw "TIMEOUT during aircraft import $Label; inspect $stdoutLog"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|LogInterchange[^:]*: Error:|Traceback|S21_IMPORT_FAIL|Out of video memory|DXGI_ERROR_DEVICE"
    if (($null -ne $exitCode -and $exitCode -ne 0) -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
        throw "aircraft import $Label failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
    }
    $interchangeWarningCount = @(
        Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern "LogInterchange[^:]*: Warning:"
    ).Count
    if ($interchangeWarningCount -gt 0) {
        throw "aircraft import $Label emitted $interchangeWarningCount Interchange warnings; inspect $stdoutLog and $stderrLog"
    }
    if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "S21_IMPORT_PASS" -Quiet)) {
        throw "aircraft import $Label emitted no success marker; inspect $stdoutLog"
    }
    if (-not (Test-Path -LiteralPath $OutputPath -PathType Leaf) -or
        (Get-Item -LiteralPath $OutputPath).LastWriteTime -lt $started) {
        throw "aircraft import $Label evidence was not written freshly: $OutputPath"
    }
    $evidence = Get-Content -LiteralPath $OutputPath -Raw | ConvertFrom-Json
    if (-not $evidence.ok -or $evidence.result -ne "PASS") {
        throw "aircraft import $Label evidence is red: $OutputPath"
    }
    foreach ($property in $evidence.verification.checks.PSObject.Properties) {
        if (-not $property.Value) {
            throw "aircraft import $Label check is red: $($property.Name)"
        }
    }
    return [pscustomobject]@{
        Evidence = $evidence
        Stdout = $stdoutLog
        Stderr = $stderrLog
        WarningCount = @(
            Select-String -LiteralPath $stdoutLog,$stderrLog -SimpleMatch "Warning:"
        ).Count
    }
}

# The authoritative gate is absent until the entire two-process proof has closed.
Remove-Item -LiteralPath $EvidencePath -Force -ErrorAction SilentlyContinue
$runStartedUtc = [DateTime]::UtcNow.ToString("o")
$pythonSha = Get-Sha256 $pythonScript
$harnessSha = Get-Sha256 $harnessScript
$sourcesBefore = Get-SourceRows
$filesBefore = @(Get-AssetFiles)

try {
    $running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
    if ($running.Count -gt 0) {
        throw "UnrealEditor already running; aircraft import requires exclusive project ownership"
    }
    if (-not $pythonSha -or -not $harnessSha) {
        throw "aircraft import preflight is missing a harness source"
    }
    foreach ($sourceName in $sourcesBefore.Keys) {
        if (-not $sourcesBefore[$sourceName].sha256) {
            throw "aircraft import preflight is missing source: $sourceName"
        }
    }

    $applyRun = Invoke-AircraftImport "apply" $applyEvidence
    $apply = $applyRun.Evidence
    if ($apply.script_sha256 -ne $pythonSha) {
        throw "apply child did not execute the current Python importer"
    }
    if ($apply.action -notin @("imported", "reimported", "noop")) {
        throw "apply child reported an unknown action: $($apply.action)"
    }
    $filesAfterApply = @(Get-AssetFiles)
    if ($filesAfterApply.Count -lt 32) {
        throw "apply persisted only $($filesAfterApply.Count) assets; expected 28 meshes + 4 materials"
    }

    $reloadRun = Invoke-AircraftImport "reload-noop" $reloadEvidence
    $reload = $reloadRun.Evidence
    if ($reload.script_sha256 -ne $pythonSha) {
        throw "reload child did not execute the current Python importer"
    }
    if (-not $reload.idempotent_noop -or $reload.action -ne "noop") {
        throw "fresh-process verification was not a no-op: $reloadEvidence"
    }
    $filesAfterReload = @(Get-AssetFiles)
    $applyFingerprint = $filesAfterApply | Select-Object relative,sha256,size | ConvertTo-Json -Compress
    $reloadFingerprint = $filesAfterReload | Select-Object relative,sha256,size | ConvertTo-Json -Compress
    if ($applyFingerprint -ne $reloadFingerprint) {
        throw "asset inventory or hashes changed during the fresh-process no-op"
    }

    $sourcesAfter = Get-SourceRows
    foreach ($sourceName in $sourcesBefore.Keys) {
        if ($sourcesBefore[$sourceName].sha256 -ne $sourcesAfter[$sourceName].sha256) {
            throw "source changed during the import proof: $sourceName"
        }
    }

    $final = [ordered]@{
        schema_version = 2
        composite = $true
        result = "PASS"
        ok = $true
        started_utc = $runStartedUtc
        completed_utc = [DateTime]::UtcNow.ToString("o")
        command = "$commandlet `"$($config.proj)`" -run=pythonscript -script=$pythonScript -NullRHI"
        engine = [ordered]@{ version = $reload.engine_version; rhi = "NullRHI (pure asset gate)" }
        repositories = [ordered]@{
            game = Get-GitFacts $gameRoot
            specification = Get-GitFacts $siblingRoot
        }
        scripts = [ordered]@{
            importer = [ordered]@{ path = $pythonScript; sha256 = $pythonSha }
            harness = [ordered]@{ path = $harnessScript; sha256 = $harnessSha }
        }
        sources = $sourcesAfter
        children = [ordered]@{
            apply = [ordered]@{
                path = $applyEvidence
                sha256 = Get-Sha256 $applyEvidence
                action = $apply.action
                stdout = $applyRun.Stdout
                stderr = $applyRun.Stderr
                warning_count = $applyRun.WarningCount
            }
            reload = [ordered]@{
                path = $reloadEvidence
                sha256 = Get-Sha256 $reloadEvidence
                action = $reload.action
                stdout = $reloadRun.Stdout
                stderr = $reloadRun.Stderr
                warning_count = $reloadRun.WarningCount
            }
        }
        checks = [ordered]@{
            first_process_pass = $true
            fresh_process_noop = $true
            current_importer_hash = $true
            sources_stable = $true
            asset_inventory_hashes_stable = $true
            exact_28_mesh_names = [bool]$reload.verification.checks.exact_28_mesh_names
            exact_four_material_assets = [bool]$reload.verification.checks.exact_four_material_assets
            helpers_not_assets = [bool]$reload.verification.checks.helpers_not_assets
            wing_span_within_1pct = [bool]$reload.verification.checks.wing_span_within_1pct
            key_local_bounds_exact = [bool]$reload.verification.checks.key_local_bounds_exact
            hinge_pivots_at_local_x_zero = [bool]$reload.verification.checks.hinge_pivots_at_local_x_zero
            prop_axis_local_x = [bool]$reload.verification.checks.prop_axis_local_x
            handedness_sentinels = [bool]$reload.verification.checks.handedness_sentinels
            assembled_bounds_within_1pct = [bool]$reload.verification.checks.assembled_bounds_within_1pct
            named_ucx_collision_exact = [bool]$reload.verification.checks.named_ucx_collision_exact
            complex_as_simple_rejected = [bool]$reload.verification.checks.complex_as_simple_rejected
            exact_import_source = [bool]$reload.verification.checks.exact_import_source
            red_primary_materials = [bool]$reload.verification.checks.red_primary_materials
            one_lod_one_section = [bool]$reload.verification.checks.one_lod_one_section
            nanite_disabled = [bool]$reload.verification.checks.nanite_disabled
            provenance_metadata_current = [bool]$reload.verification.checks.provenance_metadata_current
        }
        preexisting_asset_count = $filesBefore.Count
        verification = $reload.verification
        asset_files = $filesAfterReload
    }
    foreach ($checkName in $final.checks.Keys) {
        if (-not $final.checks[$checkName]) {
            throw "composite aircraft proof contains a red check: $checkName"
        }
    }
    Write-AtomicJson $EvidencePath $final
    Write-Output "AIRCRAFT_IMPORT_DONE apply=$($apply.action) reload=noop meshes=$($reload.verification.static_mesh_count) span_cm=$($reload.verification.wing_span_cm) evidence=$EvidencePath"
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
            importer = [ordered]@{ path = $pythonScript; sha256 = Get-Sha256 $pythonScript }
            harness = [ordered]@{ path = $harnessScript; sha256 = Get-Sha256 $harnessScript }
        }
        sources = Get-SourceRows
        asset_files = @(Get-AssetFiles)
    }
    Write-AtomicJson $EvidencePath $failure
    throw
} finally {
    Remove-Item Env:SEAPLANE_AIRCRAFT_IMPORT_EVIDENCE -ErrorAction SilentlyContinue
}
