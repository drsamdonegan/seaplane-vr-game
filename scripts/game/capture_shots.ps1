# capture_shots.ps1 -- the three graded framings through the GAME renderer (GAME-RUNBOOK P0.A3).
#
# Reuses tools/unreal_art's mechanism (a Level Sequence rendered with -game and
# AutomatedLevelSequenceCapture), which reflects the project's runtime settings -- forward
# shading, MSAA 4x, no auto-exposure -- unlike the editor-viewport HighResShot path the stills
# used. Output: renders\game\<shot>.png named exactly as tools\shot_stats.py expects.
#
#   -BuildSequences   (re)build the three LS_Shot_* sequences from shots.json via mkseq.py (editor run)
#   -Force            overwrite captures newer than the last content change
param([switch]$BuildSequences, [switch]$Force)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$G = (Resolve-Path (Join-Path $here "..\..")).Path
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$shots = Get-Content (Join-Path $here "shots.json") -Raw | ConvertFrom-Json
$ue = Join-Path $env.ue "Binaries\Win64\UnrealEditor.exe"
$uecmd = Join-Path $env.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$outDir = Join-Path $G "renders\game"; New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$logDir = Join-Path $here "logs"; New-Item -ItemType Directory -Force -Path $logDir | Out-Null

if ((Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
    Write-Output "REFUSED: UnrealEditor already running -- another agent owns the project; wait."; exit 3
}

& $env.python (Join-Path $here "make_shot_specs.py") | Out-Null
$specs = Get-ChildItem (Join-Path $here "specs") -Filter "LS_Shot_*.json"

if ($BuildSequences) {
    foreach ($sp in $specs) {
        $env:SEAPLANE_SPEC = $sp.FullName
        $log = Join-Path $logDir ("mkseq_" + $sp.BaseName + ".log")
        Write-Output "> mkseq $($sp.Name)"
        $p = Start-Process -FilePath $uecmd -ArgumentList @("`"$($env.proj)`"", "-run=pythonscript", "-script=$($G)\tools\unreal_art\mkseq.py", "-unattended", "-nosplash", "-stdout", "-FORCELOGFLUSH") -PassThru -NoNewWindow -RedirectStandardOutput $log
        if (-not $p.WaitForExit(900 * 1000)) { try { $p.Kill() } catch {}; Write-Output "TIMEOUT building $($sp.BaseName)" }
        if (Select-String -Path $log -Pattern 'LogPython: Error|Traceback' -Quiet) { Write-Output "PYTHON ERRORS in $log" }
    }
}

$manifest = @{ captured_at = (Get-Date).ToString("s"); shots = @{} }
foreach ($sp in $specs) {
    $spec = Get-Content $sp.FullName -Raw | ConvertFrom-Json
    $name = $spec._shot; $seq = $spec.name
    $dst = Join-Path $outDir ($name + ".png")
    $tmp = Join-Path $G ("renders\game\_frames_" + $seq); if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }; New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    $rx = $shots.frame[0]; $ry = $shots.frame[1]
    $log = Join-Path $logDir ("capture_" + $seq + ".log")
    $args = @("`"$($env.proj)`"", "/Game/SeaplaneVR/Maps/L_Island", "-game",
              "-MovieSceneCaptureType=/Script/MovieSceneCapture.AutomatedLevelSequenceCapture",
              "-LevelSequence=/Game/SeaplaneVR/Cinematics/$seq.$seq",
              "-MovieFolder=`"$tmp`"", "-MovieName=f", "-MovieFormat=PNG", "-MovieFrameRate=$($shots.fps)",
              "-MovieQuality=100", "-MovieCinematicMode=yes", "-MovieWarmUpFrames=90",
              "-NoLoadingScreen", "-NoScreenMessages", "-NoTextureStreaming", "-Unattended",
              "-ResX=$rx", "-ResY=$ry", "-ForceRes", "-windowed", "-NoVSync", "-nosplash", "-nopause", "-stdout")
    Write-Output "> capture $name via $seq"
    $p = Start-Process -FilePath $ue -ArgumentList $args -PassThru -NoNewWindow -RedirectStandardOutput $log
    if (-not $p.WaitForExit(1200 * 1000)) { try { $p.Kill() } catch {}; Write-Output "TIMEOUT capturing $name" }
    $frames = Get-ChildItem $tmp -Filter *.png | Sort-Object Name
    if ($frames.Count -eq 0) { Write-Output "FAILED: no frames for $name (see $log)"; continue }
    # the pose is held for hold_frames; the LAST frame has had the longest to settle (skylight capture, streaming)
    Copy-Item $frames[-1].FullName $dst -Force
    $manifest.shots[$name] = @{ sequence = $seq; frames = $frames.Count; source = $frames[-1].Name; fov_deg = $shots.shots.$name.fov_deg; focal_mm = $spec.focal }
    Write-Output ("  wrote " + $dst + " (" + $frames.Count + " frames, last = " + $frames[-1].Name + ")")
}
# provenance for the stale-capture discipline: what the captures were rendered from
$manifest.git = @{ game = (& git -C $G rev-parse --short HEAD); seaplanes = (& git -C $env.seaplanes rev-parse --short HEAD) }
$manifest.tunables_sha = if (Test-Path (Join-Path $here "game_tunables.json")) { (Get-FileHash (Join-Path $here "game_tunables.json") -Algorithm SHA256).Hash.Substring(0, 12) } else { "" }
$manifest | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $outDir "_manifest.json") -Encoding utf8
Write-Output "CAPTURE_DONE $outDir"
