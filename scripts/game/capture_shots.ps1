# capture_shots.ps1 -- three graded framings through Unreal's game renderer (P0.A3).
#
# The three outputs are one transaction: old captures remain untouched unless every new shot
# completes, validates as 1920x1080, and its log is clean. -BuildSequences regenerates the
# camera assets; -Force explicitly replaces an already-fresh set.
param([switch]$BuildSequences, [switch]$Force,
      [ValidateSet('/Game/SeaplaneVR/Maps/L_IslandJourney_V1', '/Game/SeaplaneVR/Maps/L_Island')]
      [string]$Map = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1',
      [ValidateSet("disabled", "water_hidden", "vegetation_hidden", "rock_unlit", "flat_water", "physics_kinematic")]
      [string]$DiagnosticMode = "")
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
. (Join-Path $here 'runtime_target.ps1')
$target = Get-SeaplaneRuntimeTarget -Map $Map -DiagnosticMode $DiagnosticMode -LegacyInert
$config = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$shotsPath = Join-Path $here "shots.json"
$tunablesPath = Join-Path $here "game_tunables.json"
$shots = Get-Content $shotsPath -Raw | ConvertFrom-Json
$editor = Join-Path $config.ue "Binaries\Win64\UnrealEditor.exe"
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$expectedProject = Join-Path $gameRoot "unreal\SeaplaneVR\SeaplaneVR.uproject"
if (-not (Test-Path -LiteralPath $config.proj -PathType Leaf) -or
    -not [IO.Path]::GetFullPath((Resolve-Path -LiteralPath $config.proj).Path).Equals(
        [IO.Path]::GetFullPath($expectedProject), [StringComparison]::OrdinalIgnoreCase)) {
    throw "env.json project is not this workspace's SeaplaneVR.uproject: $($config.proj)"
}
$outDir = Join-Path $gameRoot $target.CaptureRelativeDirectory
$logDir = Join-Path $here "logs"
$nullBatch = $null
if ($DiagnosticMode) {
    if ($BuildSequences) { throw "Build canonical camera sequences separately before a diagnostic capture." }
    if ($DiagnosticMode -eq "physics_kinematic") {
        throw "Cinematic capture has no aircraft; use launch or autofly perf for physics_kinematic."
    }
    . (Join-Path $here "null_modes.ps1")
    $nullBatch = New-SeaplaneNullRun -GameRoot $gameRoot -Mode $DiagnosticMode -Purpose "capture" `
        -Sources @($MyInvocation.MyCommand.Path, (Join-Path $here 'runtime_target.ps1'), $editor,
                   (Join-Path $gameRoot "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll"))
    $outDir = Join-Path $nullBatch.directory "shots"
    $logDir = Join-Path $nullBatch.directory "logs"
}
New-Item -ItemType Directory -Force -Path $outDir, $logDir | Out-Null

function Get-FileBinding([string]$Label, [string]$Path) {
    $item = Get-Item -LiteralPath $Path -ErrorAction Stop
    return [ordered]@{
        label = $Label
        path = $item.FullName
        sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $item.FullName).Hash
        mtime_utc = $item.LastWriteTimeUtc.ToString("o")
    }
}

function Get-ContentFingerprint([string]$BundleId, [array]$Bindings) {
    [string[]]$pairs = @($Bindings | ForEach-Object {
        "$($_.label)=$($($_.sha256).ToUpperInvariant())"
    })
    [Array]::Sort($pairs, [StringComparer]::Ordinal)
    $lines = @("bundle_id=$BundleId") + $pairs
    $bytes = [Text.Encoding]::UTF8.GetBytes(($lines -join "`n"))
    $sha = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace("-", "") }
    finally { $sha.Dispose() }
}

$running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
if ($running.Count -gt 0) {
    Write-Output "REFUSED: UnrealEditor already running; capture requires exclusive project ownership"
    exit 3
}

# A live VR stack can reserve almost the entire 8 GiB card. With texture streaming disabled,
# starting a capture with less than 2 GiB free risks incomplete textures or an OOM result.
$nvidiaSmi = Get-Command "nvidia-smi" -ErrorAction SilentlyContinue
if ($nvidiaSmi) {
    $gpuLine = (& $nvidiaSmi.Source --query-gpu=memory.free --format=csv,noheader,nounits | Select-Object -First 1).Trim()
    if ([int]$gpuLine -lt 2048) {
        Write-Output "REFUSED: only $gpuLine MiB GPU memory is free; close VR/GPU workloads before an honest no-streaming capture"
        exit 3
    }
}

$engineIni = Join-Path $gameRoot "unreal\SeaplaneVR\Config\DefaultEngine.ini"
$engineSettings = Get-Content -LiteralPath $engineIni -Raw
try { Assert-SeaplaneCaptureRendererSettings $engineSettings }
catch {
    Write-Output "REFUSED: $($_.Exception.Message)"
    exit 3
}

$mapFile = Join-Path $gameRoot $target.MapRelativeFile
$mapHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash
$actorProof = $null
$removedEvidencePath = Join-Path $gameRoot "gates\perf_actor_removed.json"
if (Test-Path -LiteralPath $removedEvidencePath) {
    $removedEvidence = Get-Content -LiteralPath $removedEvidencePath -Raw | ConvertFrom-Json
    if ($removedEvidence.ok -and @($removedEvidence.remaining).Count -eq 0 -and
        $removedEvidence.map.sha256 -eq $mapHash) {
        $actorProof = @{ kind = "perf_actor_removed"; path = $removedEvidencePath }
    }
}
$lightingEvidencePath = Join-Path $gameRoot "gates\lighting.json"
if (-not $actorProof -and (Test-Path -LiteralPath $lightingEvidencePath)) {
    $lightingEvidence = Get-Content -LiteralPath $lightingEvidencePath -Raw | ConvertFrom-Json
    if ($lightingEvidence.ok -and @($lightingEvidence.validation.remaining_gen_perf).Count -eq 0 -and
        $lightingEvidence.map.sha256 -eq $mapHash) {
        $actorProof = @{ kind = "lighting"; path = $lightingEvidencePath }
    }
}
if (-not $actorProof) {
    Write-Output "REFUSED: no fresh evidence proves gen:perf is absent from this exact map"
    exit 3
}

& $config.python (Join-Path $here "make_shot_specs.py") | Out-Null
if ($LASTEXITCODE -ne 0) { throw "Shot spec generation failed (exit $LASTEXITCODE)." }
$specs = @(Get-ChildItem (Join-Path $here "specs") -Filter "LS_Shot_*.json" | Sort-Object Name)
if ($specs.Count -ne 3) {
    Write-Output "REFUSED: expected exactly three generated shot specs, found $($specs.Count)"
    exit 3
}

if ($BuildSequences) {
    foreach ($specFile in $specs) {
        $env:SEAPLANE_SPEC = $specFile.FullName
        $sequenceName = $specFile.BaseName
        $assetFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Cinematics\$sequenceName.uasset"
        $beforeMtime = if (Test-Path -LiteralPath $assetFile) { (Get-Item -LiteralPath $assetFile).LastWriteTimeUtc } else { [datetime]::MinValue }
        $stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
        $stdoutLog = Join-Path $logDir "mkseq-$sequenceName-$stamp.stdout.log"
        $stderrLog = Join-Path $logDir "mkseq-$sequenceName-$stamp.stderr.log"
        $arguments = @(
            "`"$($config.proj)`"", "-run=pythonscript",
            "-script=$gameRoot\tools\unreal_art\mkseq.py", "-NullRHI", "-nohmd",
            "-DisablePlugins=AllToolsets,ModelContextProtocol",
            "-unattended", "-nosound", "-nosplash",
            "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
        )
        Write-Output "> build $sequenceName"
        $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
        $null = $process.Handle
        if (-not $process.WaitForExit(900 * 1000)) {
            try { $process.Kill() } catch {}
            throw "TIMEOUT building $sequenceName"
        }
        # A second, parameterless wait drains redirected stdout/stderr before ExitCode is read.
        # On Windows PowerShell 5.1, reading immediately after WaitForExit(timeout) has
        # intermittently surfaced a stale nonzero status despite UE logging result 0.
        $process.WaitForExit()
        $process.Refresh()
        $exitCode = $process.ExitCode
        if (($null -ne $exitCode -and $exitCode -ne 0) -or
            (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern "LogPython: Error|Traceback|Fatal error:|Assertion failed:" -Quiet)) {
            throw "sequence build failed for $sequenceName (exit $exitCode); inspect $stdoutLog and $stderrLog"
        }
        if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "SEQ_OK /Game/SeaplaneVR/Cinematics/$sequenceName" -Quiet)) {
            throw "sequence build did not emit its success marker for $sequenceName"
        }
        if (-not (Test-Path -LiteralPath $assetFile) -or (Get-Item -LiteralPath $assetFile).LastWriteTimeUtc -le $beforeMtime) {
            throw "sequence asset was not freshly saved: $assetFile"
        }
    }
}

# Generated specs encode the complete camera/exposure inputs and retain mtime when unchanged.
# Raw shots/tunables remain bound in contentInputs below, including diagnostic-only edits.
$sequenceInputs = @(
    Get-Item -LiteralPath (Join-Path $here "make_shot_specs.py")
    Get-Item -LiteralPath (Join-Path $gameRoot "tools\unreal_art\mkseq.py")
) + $specs
$sequenceInputMtime = ($sequenceInputs | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1).LastWriteTimeUtc
foreach ($specFile in $specs) {
    $assetFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Cinematics\$($specFile.BaseName).uasset"
    if (-not (Test-Path -LiteralPath $assetFile) -or
        (Get-Item -LiteralPath $assetFile).LastWriteTimeUtc -lt $sequenceInputMtime) {
        Write-Output "REFUSED: missing/stale $($specFile.BaseName); rerun with -BuildSequences"
        exit 3
    }
}

# A capture is evidence for a specific content build, not merely three PNG mtimes. Bind the
# island bundle, current map/tunables, material builders, renderer settings, shot generators and
# generated camera assets into one deterministic fingerprint that shot_stats can verify later.
$bundleManifestPath = Join-Path $gameRoot "artifacts\island\island-6a94452fb58f8072\manifest.json"
$bundleManifest = Get-Content -LiteralPath $bundleManifestPath -Raw | ConvertFrom-Json
if ([string]::IsNullOrWhiteSpace("$($bundleManifest.build_id)")) {
    throw "island bundle manifest has no build_id: $bundleManifestPath"
}
$contentInputs = @(
    Get-FileBinding "bundle_manifest" $bundleManifestPath
    Get-FileBinding "capture_script" $MyInvocation.MyCommand.Path
    Get-FileBinding "runtime_target" (Join-Path $here 'runtime_target.ps1')
    Get-FileBinding "editor_exe" $editor
    Get-FileBinding "engine_ini" $engineIni
    Get-FileBinding "engine_build_version" (Join-Path $config.ue "Build\Build.version")
    Get-FileBinding "environment" (Join-Path $here "env.json")
    Get-FileBinding "game_tunables" $tunablesPath
    Get-FileBinding "island_map" $mapFile
    Get-FileBinding "make_shot_specs" (Join-Path $here "make_shot_specs.py")
    Get-FileBinding "material_build_foliage" (Join-Path $gameRoot "tools\unreal_art\build_foliage.py")
    Get-FileBinding "material_build_rock" (Join-Path $gameRoot "tools\unreal_art\build_rock.py")
    Get-FileBinding "material_build_water" (Join-Path $gameRoot "tools\unreal_art\build_water2.py")
    Get-FileBinding "project" $expectedProject
    Get-FileBinding "runtime_module" (Join-Path $gameRoot "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor-SeaplaneVR.dll")
    Get-FileBinding "shot_stats" (Join-Path $config.seaplanes "tools\shot_stats.py")
    Get-FileBinding "shots" $shotsPath
    Get-FileBinding "water_mpc_builder" (Join-Path $here "make_water_mpc.py")
)
$contentRoot = Join-Path $gameRoot "unreal\SeaplaneVR\Content"
# Python writes bytecode on module import; bind the authored .py sources, assets
# and other content, not regenerated interpreter caches.
$contentFiles = @(Get-ChildItem -LiteralPath $contentRoot -Recurse -File |
    Where-Object { $_.Extension -notin @('.pyc', '.pyo') } | Sort-Object FullName)
if ($contentFiles.Count -eq 0) { throw "no Unreal content files found under $contentRoot" }
foreach ($contentFile in $contentFiles) {
    $relative = $contentFile.FullName.Substring($contentRoot.Length).TrimStart("\").Replace("\", "/")
    $contentInputs += Get-FileBinding ("content/" + $relative) $contentFile.FullName
}
$configRoot = Join-Path $gameRoot "unreal\SeaplaneVR\Config"
$configFiles = @(Get-ChildItem -LiteralPath $configRoot -Recurse -File -Filter "*.ini" |
    Sort-Object FullName)
if ($configFiles.Count -eq 0) { throw "no Unreal configuration files found under $configRoot" }
foreach ($configFile in $configFiles) {
    $relative = $configFile.FullName.Substring($configRoot.Length).TrimStart("\").Replace("\", "/")
    $contentInputs += Get-FileBinding ("config/" + $relative) $configFile.FullName
}
foreach ($specFile in $specs) {
    $contentInputs += Get-FileBinding ("shot_spec_" + $specFile.BaseName) $specFile.FullName
    $contentInputs += Get-FileBinding ("shot_sequence_" + $specFile.BaseName) `
        (Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Cinematics\$($specFile.BaseName).uasset")
}
foreach ($shotName in @($shots.shots.PSObject.Properties.Name | Sort-Object)) {
    $referencePath = Join-Path $config.seaplanes "docs\reference\ideal\$($shots.shots.$shotName.ref_file)"
    $contentInputs += Get-FileBinding ("shot_reference_" + $shotName) $referencePath
}
$contentFingerprint = Get-ContentFingerprint "$($bundleManifest.build_id)" $contentInputs

$sourceFiles = @(
    $contentFiles
    Get-ChildItem (Join-Path $gameRoot "unreal\SeaplaneVR\Config") -Recurse -File -ErrorAction SilentlyContinue
    Get-Item -LiteralPath $shotsPath
)
$latestSourceMtime = ($sourceFiles | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1).LastWriteTimeUtc
$destinations = @($shots.shots.PSObject.Properties.Name | ForEach-Object { Join-Path $outDir ("$_" + ".png") })
$expectedPngNames = @($destinations | ForEach-Object { [IO.Path]::GetFileName($_) } | Sort-Object)
$unexpectedPngs = @(Get-ChildItem -LiteralPath $outDir -Filter "*.png" -File |
    Where-Object { $_.Name -notin $expectedPngNames })
if ($unexpectedPngs.Count -gt 0) {
    Write-Output "REFUSED: unbound root PNG(s) would make the capture set ambiguous: $(@($unexpectedPngs.Name) -join ', ')"
    exit 3
}
$freshDestinations = @($destinations | Where-Object {
    (Test-Path -LiteralPath $_) -and (Get-Item -LiteralPath $_).LastWriteTimeUtc -ge $latestSourceMtime
})
if ($freshDestinations.Count -gt 0 -and -not $Force) {
    Write-Output "REFUSED: $($freshDestinations.Count) capture(s) are newer than their inputs; use -Force to replace fresh evidence"
    exit 3
}

$runStamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
$workDir = Join-Path $outDir "_capture-$runStamp"
New-Item -ItemType Directory -Force -Path $workDir | Out-Null
$manifest = @{
    schema_version = 2
    status = "IN_PROGRESS"
    captured_at = (Get-Date).ToUniversalTime().ToString("o")
    content_identity = [ordered]@{
        bundle_id = "$($bundleManifest.build_id)"
        sha256 = $contentFingerprint
        content_root = $contentRoot
        content_file_count = $contentFiles.Count
        config_root = $configRoot
        config_file_count = $configFiles.Count
        inputs = $contentInputs
    }
    # Requested config/command values only: effective FSceneView method and unresolved
    # scene-target NumSamples are not observed by this capture runner.
    settings = @{ width = [int]$shots.frame[0]; height = [int]$shots.frame[1]; msaa = 4; antialiasing = "MSAA"; auto_exposure = $false; hmd = $false; selection_scope = 'requested'; effective_view_aa_verified = $false; target_samples_verified = $false }
    map = @{ path = $mapFile; sha256 = $mapHash; requested_url = $target.Url; requested_game_mode = $target.GameMode; native_loaded_map_verified = $false }
    acceptance_eligible = $false
    limitation = 'Fixed-camera visual evidence only; current framing, native loaded-map/GameMode, effective AA, and production visual review remain unverified.'
    pre_capture_actor_proof = $actorProof
    shots = @{}
}
if ($nullBatch) {
    $manifest.acceptance_eligible = $false
    $manifest.diagnostic = @{ mode = $DiagnosticMode; run_id = $nullBatch.run_id; request = $nullBatch }
}

foreach ($specFile in $specs) {
    $spec = Get-Content $specFile.FullName -Raw | ConvertFrom-Json
    $name = $spec._shot
    $sequenceName = $spec.name
    $frameDir = Join-Path $workDir $sequenceName
    New-Item -ItemType Directory -Force -Path $frameDir | Out-Null
    $candidate = Join-Path $workDir ($name + ".png")
    $stdoutLog = Join-Path $logDir "capture-$sequenceName-$runStamp.stdout.log"
    $stderrLog = Join-Path $logDir "capture-$sequenceName-$runStamp.stderr.log"
    $width = [int]$shots.frame[0]
    $height = [int]$shots.frame[1]
    $arguments = @(
        "`"$($config.proj)`"", $target.Url, "-game", "-flat", "-NoHMD",
        "-DisablePlugins=AllToolsets,ModelContextProtocol,PythonScriptPlugin",
        "-MovieSceneCaptureType=/Script/MovieSceneCapture.AutomatedLevelSequenceCapture",
        "-LevelSequence=/Game/SeaplaneVR/Cinematics/$sequenceName.$sequenceName",
        "-MovieFolder=`"$frameDir`"", "-MovieName=f", "-MovieFormat=PNG", "-MovieFrameRate=$($shots.fps)",
        "-MovieQuality=100", "-MovieCinematicMode=yes", "-MovieWarmUpFrames=90",
        "-ExecCmds=`"r.MSAACount 4,r.AntiAliasingMethod 3,r.DefaultFeature.AutoExposure 0,r.EyeAdaptationQuality 0`"",
        "-NoLoadingScreen", "-NoScreenMessages", "-NoTextureStreaming", "-Unattended", "-nosound",
        "-ResX=$width", "-ResY=$height", "-ForceRes", "-windowed", "-NoVSync", "-nosplash", "-nopause",
        "-log", "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
    )
    $nullRun = $null
    if ($nullBatch) {
        $nullRun = New-SeaplaneNullRun -GameRoot $gameRoot -Mode $DiagnosticMode -Purpose "shot" `
            -ParentDirectory $nullBatch.directory -Sources @($contentInputs | ForEach-Object path)
        $arguments += @(Get-SeaplaneNullArguments $nullRun)
    }
    $command = "$editor $($arguments -join ' ')"
    Write-Output "> capture $name via $sequenceName"
    $started = Get-Date
    $process = Start-Process -FilePath $editor -ArgumentList $arguments -PassThru -WindowStyle Hidden `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    # Cache the native process handle while alive so Windows PowerShell retains
    # the actual exit status after redirected output and process teardown.
    $null = $process.Handle
    if (-not $process.WaitForExit(1200 * 1000)) {
        try { $process.Kill() } catch {}
        throw "TIMEOUT capturing $name; partial transaction retained at $workDir"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    $nullAck = $null
    if (($null -eq $exitCode -or $exitCode -isnot [int] -or $exitCode -ne 0) -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern "Fatal error:|Assertion failed:|Ensure condition failed|Blueprint Runtime Error|LogBlueprint: Error|LogPython: Error|Traceback|Failed to load.*(asset|package)|Can't find file|Missing.*(asset|shader)|Missing cached shader map|Failed to compile Material|\bNaN\b|\bInf\b|Command not recognized|Out of video memory|DXGI_ERROR_DEVICE" -Quiet)) {
        throw "renderer/log failure for $name (exit $exitCode); old captures remain untouched; inspect $stdoutLog and $stderrLog"
    }
    if ($nullRun) {
        $nullAck = Complete-SeaplaneNullRun -Run $nullRun -LogPaths @($stdoutLog, $stderrLog)
    }
    $frames = @(Get-ChildItem -LiteralPath $frameDir -Filter "*.png" -File | Sort-Object Name)
    if ($frames.Count -ne [int]$spec.hold) {
        throw "$name produced $($frames.Count) frames, expected $($spec.hold); old captures remain untouched"
    }
    $lastFrame = $frames[-1]
    if ($lastFrame.LastWriteTime -lt $started) { throw "stale frame selected for $name" }
    Copy-Item -LiteralPath $lastFrame.FullName -Destination $candidate
    Add-Type -AssemblyName System.Drawing
    $image = [System.Drawing.Image]::FromFile($candidate)
    try {
        if ($image.Width -ne $width -or $image.Height -ne $height) {
            throw "$name is $($image.Width)x$($image.Height), expected ${width}x${height}"
        }
    } finally { $image.Dispose() }
    $sequenceAsset = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Cinematics\$sequenceName.uasset"
    $manifest.shots[$name] = @{
        sequence = $sequenceName
        frames = $frames.Count
        source = $lastFrame.Name
        fov_deg = [double]$shots.shots.$name.fov_deg
        focal_mm = [double]$spec.focal
        sensor_width_mm = [double]$spec.sensor_width
        reference = $shots.shots.$name.ref
        reference_file = $shots.shots.$name.ref_file
        command = $command
        stdout_log = $stdoutLog
        stderr_log = $stderrLog
        sequence_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $sequenceAsset).Hash
        png_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $candidate).Hash
        reference_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $config.seaplanes "docs\reference\ideal\$($shots.shots.$name.ref_file)")).Hash
    }
    if ($nullRun) {
        $manifest.shots[$name].diagnostic = @{
            run_id = $nullRun.run_id; config_sha256 = $nullRun.config_sha256
            acknowledgement = (Join-Path $nullRun.directory "acknowledgement.json")
            status = $nullAck.status; acceptance_eligible = $false
        }
    }
}

$currentContentPaths = @(Get-ChildItem -LiteralPath $contentRoot -Recurse -File | Sort-Object FullName |
    ForEach-Object { $_.FullName })
$boundContentPaths = @($contentInputs | Where-Object { $_.label -like "content/*" } |
    ForEach-Object { $_.path } | Sort-Object)
if (Compare-Object $boundContentPaths $currentContentPaths) {
    throw "the Unreal content inventory changed during capture; old captures remain untouched"
}
$currentConfigPaths = @(Get-ChildItem -LiteralPath $configRoot -Recurse -File -Filter "*.ini" |
    Sort-Object FullName | ForEach-Object { $_.FullName })
$boundConfigPaths = @($contentInputs | Where-Object { $_.label -like "config/*" } |
    ForEach-Object { $_.path } | Sort-Object)
if (Compare-Object $boundConfigPaths $currentConfigPaths) {
    throw "the Unreal config inventory changed during capture; old captures remain untouched"
}
$changedInputs = @($contentInputs | Where-Object {
    -not (Test-Path -LiteralPath $_.path -PathType Leaf) -or
    (Get-FileHash -Algorithm SHA256 -LiteralPath $_.path).Hash -ine $_.sha256
})
if ($changedInputs.Count -gt 0) {
    throw "content inputs changed during capture: $(@($changedInputs.label) -join ', '); old captures remain untouched"
}
$unexpectedPngs = @(Get-ChildItem -LiteralPath $outDir -Filter "*.png" -File |
    Where-Object { $_.Name -notin $expectedPngNames })
if ($unexpectedPngs.Count -gt 0) {
    throw "unbound root PNG(s) appeared during capture: $(@($unexpectedPngs.Name) -join ', '); old captures remain untouched"
}
foreach ($name in $manifest.shots.Keys) {
    Copy-Item -LiteralPath (Join-Path $workDir ($name + ".png")) -Destination (Join-Path $outDir ($name + ".png")) -Force
}
$publishedPngNames = @(Get-ChildItem -LiteralPath $outDir -Filter "*.png" -File |
    ForEach-Object { $_.Name } | Sort-Object)
if (Compare-Object $expectedPngNames $publishedPngNames) {
    throw "published PNG inventory is not the exact configured shot set"
}
$manifest.status = "PASS"
if ($nullBatch) { $manifest.status = "DIAGNOSTIC_COMPLETE" }
$manifest.completed_at = (Get-Date).ToUniversalTime().ToString("o")
$manifest.git = @{
    game = (& git -C $gameRoot rev-parse HEAD)
    game_dirty = [bool](& git -C $gameRoot status --porcelain)
    seaplanes = (& git -C $config.seaplanes rev-parse HEAD)
    seaplanes_dirty = [bool](& git -C $config.seaplanes status --porcelain)
}
$manifest.sources = @{
    capture_script_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $MyInvocation.MyCommand.Path).Hash
    shots_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $shotsPath).Hash
    game_tunables_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $tunablesPath).Hash
    engine_ini_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $engineIni).Hash
    shot_stats_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $config.seaplanes "tools\shot_stats.py")).Hash
    engine = "5.8.2"
    rhi = "D3D11 SM5"
}
$manifestPath = Join-Path $outDir "_manifest.json"
$manifest | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $manifestPath -Encoding utf8
if ($nullBatch) { Write-Output "NULL_DIAGNOSTIC_CAPTURE_DONE $outDir acceptance_eligible=false" }
else { Write-Output "CAPTURE_DONE $outDir" }
