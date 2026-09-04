# capture_shots.ps1 -- three graded framings through Unreal's game renderer (P0.A3).
#
# The three outputs are one transaction: old captures remain untouched unless every new shot
# completes, validates as 1920x1080, and its log is clean. -BuildSequences regenerates the
# camera assets; -Force explicitly replaces an already-fresh set.
param([switch]$BuildSequences, [switch]$Force)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$shotsPath = Join-Path $here "shots.json"
$tunablesPath = Join-Path $here "game_tunables.json"
$shots = Get-Content $shotsPath -Raw | ConvertFrom-Json
$editor = Join-Path $config.ue "Binaries\Win64\UnrealEditor.exe"
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$outDir = Join-Path $gameRoot "renders\game"
$logDir = Join-Path $here "logs"
New-Item -ItemType Directory -Force -Path $outDir, $logDir | Out-Null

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
foreach ($required in @(
    "r.ForwardShading=True",
    "r.DefaultFeature.AntiAliasing=3",
    "r.MSAACount=4",
    "r.DefaultFeature.AutoExposure=False"
)) {
    if ($engineSettings -notmatch [regex]::Escape($required)) {
        Write-Output "REFUSED: runtime render setting is absent: $required"
        exit 3
    }
}

$mapFile = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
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
        $process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
            -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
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

$sequenceInputs = @(
    Get-Item -LiteralPath $shotsPath
    Get-Item -LiteralPath $tunablesPath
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

$sourceFiles = @(
    Get-ChildItem (Join-Path $gameRoot "unreal\SeaplaneVR\Content") -Recurse -File -ErrorAction SilentlyContinue
    Get-ChildItem (Join-Path $gameRoot "unreal\SeaplaneVR\Config") -Recurse -File -ErrorAction SilentlyContinue
    Get-Item -LiteralPath $shotsPath
)
$latestSourceMtime = ($sourceFiles | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1).LastWriteTimeUtc
$destinations = @($shots.shots.PSObject.Properties.Name | ForEach-Object { Join-Path $outDir ("$_" + ".png") })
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
    status = "IN_PROGRESS"
    captured_at = (Get-Date).ToUniversalTime().ToString("o")
    settings = @{ width = [int]$shots.frame[0]; height = [int]$shots.frame[1]; msaa = 4; antialiasing = "MSAA"; auto_exposure = $false; hmd = $false }
    map = @{ path = $mapFile; sha256 = $mapHash }
    pre_capture_actor_proof = $actorProof
    shots = @{}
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
        "`"$($config.proj)`"", "/Game/SeaplaneVR/Maps/L_Island", "-game", "-nohmd",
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
    $command = "$editor $($arguments -join ' ')"
    Write-Output "> capture $name via $sequenceName"
    $started = Get-Date
    $process = Start-Process -FilePath $editor -ArgumentList $arguments -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    if (-not $process.WaitForExit(1200 * 1000)) {
        try { $process.Kill() } catch {}
        throw "TIMEOUT capturing $name; partial transaction retained at $workDir"
    }
    $process.WaitForExit()
    $process.Refresh()
    $exitCode = $process.ExitCode
    if (($null -ne $exitCode -and $exitCode -ne 0) -or
        (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern "Fatal error:|Assertion failed:|Ensure condition failed|Blueprint Runtime Error|LogBlueprint: Error|LogPython: Error|Traceback|Failed to load.*(asset|package)|Can't find file|Missing.*(asset|shader)|Missing cached shader map|Failed to compile Material|\bNaN\b|\bInf\b|Command not recognized|Out of video memory|DXGI_ERROR_DEVICE" -Quiet)) {
        throw "renderer/log failure for $name (exit $exitCode); old captures remain untouched; inspect $stdoutLog and $stderrLog"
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
}

if ((Get-FileHash -Algorithm SHA256 -LiteralPath $mapFile).Hash -ne $mapHash) {
    throw "L_Island changed during capture; old captures remain untouched"
}
foreach ($name in $manifest.shots.Keys) {
    Copy-Item -LiteralPath (Join-Path $workDir ($name + ".png")) -Destination (Join-Path $outDir ($name + ".png")) -Force
}
$manifest.status = "PASS"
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
Write-Output "CAPTURE_DONE $outDir"
