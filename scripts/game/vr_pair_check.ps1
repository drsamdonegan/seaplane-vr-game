# vr_pair_check.ps1 -- strict G-VR-0 (GAME-RUNBOOK P0.I1).
# Launches one real D3D11/SM5 render in fake stereo, requests a GUID-owned screenshot from
# ASeaplaneFlightGameMode, and binds the process/log/build/source/image provenance into one
# schema-2 composite. L_Island is the Pass-0 scene; L_FlightTest is intentionally asset-minimal
# and currently contains nothing visible enough for a meaningful pixel gate.
param(
    [string]$Map = "/Game/SeaplaneVR/Maps/L_Island",
    [int]$DelaySec = 5,
    [int]$ResX = 2000,
    [int]$ResY = 1020,
    [int]$TimeoutSec = 240
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$G = (Resolve-Path (Join-Path $here "..\..")).Path
$machine = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$gatesDir = Join-Path $G "gates"
$logDir = Join-Path $here "logs"
$shotDir = Join-Path $G "unreal\SeaplaneVR\Saved\Screenshots\WindowsEditor"
$compositePath = Join-Path $gatesDir "vr_pair.json"
$analysisPath = Join-Path $gatesDir "vr_pair_analysis.json"
$canonicalImage = Join-Path $gatesDir "vr_pair.png"
New-Item -ItemType Directory -Force -Path $gatesDir, $logDir, $shotDir | Out-Null

function Hash-File([string]$Path) {
    # PowerShell's Start-Process redirect handle may remain open briefly after Unreal exits.
    # Read sharing is intentional; the process has already exited before evidence is hashed.
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        return ([System.BitConverter]::ToString($sha.ComputeHash($stream))).Replace("-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
        $stream.Dispose()
    }
}
function File-Evidence([string]$Label, [string]$Path) {
    $item = Get-Item -LiteralPath $Path
    return [pscustomobject][ordered]@{
        label = $Label
        path = $item.FullName
        sha256 = Hash-File $item.FullName
        bytes = $item.Length
        modified_utc = $item.LastWriteTimeUtc.ToString("o")
    }
}
function Read-TextShared([string]$Path) {
    $stream = [System.IO.File]::Open($Path, [System.IO.FileMode]::Open,
        [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    $reader = New-Object System.IO.StreamReader($stream)
    try { return $reader.ReadToEnd() } finally { $reader.Dispose(); $stream.Dispose() }
}
function Write-AtomicJson([string]$Path, $Value) {
    $temporary = "$Path.tmp"
    $Value | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $temporary -Encoding utf8
    Move-Item -LiteralPath $temporary -Destination $Path -Force
}

$startedUtc = [DateTime]::UtcNow
$token = [Guid]::NewGuid().ToString("N")
$shotName = "StereoPair_$token"
$expectedShot = Join-Path $shotDir "$shotName.png"
$stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
$stdoutLog = Join-Path $logDir "vr-pair-$stamp-$token.stdout.log"
$stderrLog = Join-Path $logDir "vr-pair-$stamp-$token.stderr.log"
$result = [ordered]@{
    schema_version = 2
    composite = $true
    result = "FAIL"
    ok = $false
    started_utc = $startedUtc.ToString("o")
    completed_utc = $null
    token = $token
    failure = $null
}
$exitCode = $null
$timedOut = $false
$analysis = $null
$redMatches = @()
$knownHostDiagnostics = @()

try {
    foreach ($old in @($compositePath, $analysisPath, $canonicalImage)) {
        if (Test-Path -LiteralPath $old -PathType Leaf) { Remove-Item -LiteralPath $old -Force }
    }
    if ($ResX -ne 2000 -or $ResY -ne 1020) {
        throw "G-VR-0 requires exact ResX=2000 and ResY=1020 (received ${ResX}x${ResY})"
    }
    if ($DelaySec -lt 5) { throw "G-VR-0 requires DelaySec >= 5 so the rendered world is settled" }
    if (@(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like "UnrealEditor*" }).Count -gt 0) {
        throw "UnrealEditor already running; one process may own this project at a time"
    }

    $mapPackage = ($Map.Split("?")[0] -replace '^/Game/', '')
    $mapFile = Join-Path $G ("unreal\SeaplaneVR\Content\" + $mapPackage.Replace('/', '\') + ".umap")
    $projectDll = Join-Path $G "unreal\SeaplaneVR\Binaries\Win64\UnrealEditor-SeaplaneVR.dll"
    $gameModeSource = Join-Path $G "unreal\SeaplaneVR\Source\SeaplaneVR\Private\Core\SeaplaneFlightGameMode.cpp"
    $gameModeHeader = Join-Path $G "unreal\SeaplaneVR\Source\SeaplaneVR\Public\Core\SeaplaneFlightGameMode.h"
    $defaultEngine = Join-Path $G "unreal\SeaplaneVR\Config\DefaultEngine.ini"
    $defaultGame = Join-Path $G "unreal\SeaplaneVR\Config\DefaultGame.ini"
    $uproject = Join-Path $G "unreal\SeaplaneVR\SeaplaneVR.uproject"
    $analyzerScript = Join-Path $here "vr_pair_check.py"
    foreach ($required in @($mapFile, $projectDll, $gameModeSource, $gameModeHeader,
                            $defaultEngine, $defaultGame, $uproject, $analyzerScript, $MyInvocation.MyCommand.Path)) {
        if (-not (Test-Path -LiteralPath $required -PathType Leaf)) { throw "required provenance file missing: $required" }
    }
    $mapHashBefore = Hash-File $mapFile

    $exe = Join-Path $machine.ue "Binaries\Win64\UnrealEditor.exe"
    $url = "${Map}?game=/Script/SeaplaneVR.SeaplaneFlightGameMode"
    $args = @(
        "`"$uproject`"", $url, "-game", "-d3d11", "-sm5", "-nohmd", "-emulatestereo",
        "-ResX=$ResX", "-ResY=$ResY", "-ForceRes", "-windowed", "-novsync", "-nosound",
        "-NoLoadingScreen", "-NoScreenMessages", "-unattended", "-nosplash", "-nopause",
        "-nop4", "-DisablePython", "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH", "-log",
        "-ExecCmds=`"r.Screenshot.TextureArrayMode 1`"", "-StereoShot=$DelaySec", "-StereoShotName=$shotName"
    )
    $command = '"' + $exe + '" ' + ($args -join ' ')
    Write-Output "> $command"
    $process = Start-Process -FilePath $exe -ArgumentList $args -PassThru -NoNewWindow `
        -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
    $timedOut = -not $process.WaitForExit($TimeoutSec * 1000)
    if ($timedOut) {
        # The preflight gives this process exclusive ownership. Never kill an editor that may
        # have been started independently after launch; only terminate the exact process we own.
        try { $process.Kill(); $process.WaitForExit() } catch {}
    } else {
        # Drain the redirected stdout/stderr streams before hashing their completed bytes.
        $process.WaitForExit()
    }
    $process.Refresh()
    if ($process.HasExited) {
        try { $process.WaitForExit(); $exitCode = [int]$process.ExitCode } catch {}
    }
    $process.Dispose()

    $stdout = if (Test-Path $stdoutLog) { Read-TextShared $stdoutLog } else { "" }
    $stderr = if (Test-Path $stderrLog) { Read-TextShared $stderrLog } else { "" }
    $combinedLog = $stdout + "`n" + $stderr
    $redPattern = 'Fatal error:|Assertion failed:|Unhandled Exception|Access violation|Ensure condition failed|Out of memory|\bOOM\b|GPU Crashed|DXGI_ERROR_DEVICE_(REMOVED|HUNG|RESET)|D3D device (being )?lost|Blueprint Runtime Error|xrCreateInstance called with invalid API version|Log[A-Za-z0-9_]+: Error:|^Error \[|LogShaderCompilers:.*(?:Error|failed)|LogMaterial:.*(?:Error|failed)|Failed to compile (?:material|shader)|Missing (?:asset|package)|Can''t find file|Failed to load (?:map|package|asset)|could not be loaded|Message dialog|Command not recognized|\b(?:NaN|[-+]?Inf(?:inity)?)\b'
    $knownOpenXRPattern = '^Error \[GENERAL \| xrCreateInstance \| OpenXR-Loader\] : xrCreateInstance called with invalid API version 1\.1\.  Max supported version is 1\.0$'
    $logLines = @($combinedLog -split "`r?`n")
    $knownHostDiagnostics = @($logLines | Where-Object { $_ -match $knownOpenXRPattern })
    $redMatches = @($logLines | Where-Object { $_ -match $redPattern -and $_ -notmatch $knownOpenXRPattern })
    $scheduledMarker = "-StereoShot: scheduled name=$shotName delay_wall="
    $requestedMarker = "-StereoShot: requested name=$shotName"
    $processedMarker = "-StereoShot: processed name=$shotName"
    $elapsedMatch = [regex]::Match($combinedLog,
        ([regex]::Escape("-StereoShot: requested name=$shotName elapsed_wall=") + '([0-9]+(?:\.[0-9]+)?)'))
    $elapsedWallSeconds = $(if ($elapsedMatch.Success) {
        [double]::Parse($elapsedMatch.Groups[1].Value, [System.Globalization.CultureInfo]::InvariantCulture)
    } else { 0.0 })
    $ownedShots = @(Get-ChildItem -LiteralPath $shotDir -Filter "$shotName*.png" -ErrorAction SilentlyContinue)
    $shot = $ownedShots | Where-Object { $_.Name -ceq "$shotName.png" } | Select-Object -First 1
    $freshShot = $null -ne $shot -and $shot.LastWriteTimeUtc -ge $startedUtc.AddSeconds(-1)

    if ($freshShot) {
        $analysisOutput = & $machine.python $analyzerScript $shot.FullName $analysisPath 2>&1
        $analysisExit = $LASTEXITCODE
        $analysisOutput | ForEach-Object { Write-Output $_ }
        if (Test-Path $analysisPath) { $analysis = Get-Content -LiteralPath $analysisPath -Raw | ConvertFrom-Json }
    } else {
        $analysisExit = 1
    }

    $checks = [ordered]@{
        exact_requested_resolution = $ResX -eq 2000 -and $ResY -eq 1020
        real_d3d11_sm5 = $combinedLog -match 'LogRHI: Using (?:Default|Forced) RHI: D3D11' -and
                         $combinedLog -match 'LogRHI: Using (?:Highest Feature Level of D3D11|Forced Feature Level in Editor): SM5'
        not_null_rhi = $combinedLog -notmatch 'NullRHI'
        fake_stereo_commanded = $command -match '-emulatestereo' -and $command -match '-nohmd'
        openxr_loader_fallback_proved = $knownHostDiagnostics.Count -le 1 -and
            ($knownHostDiagnostics.Count -eq 0 -or
             ($combinedLog -match 'xrCreateInstance succeeded with XR_API_VERSION_1_0' -and
              $combinedLog -match 'Initialized OpenXR on .* runtime version'))
        screenshot_texture_array_mode_one = $combinedLog -match 'r\.Screenshot\.TextureArrayMode = "1"'
        launch_scheduled_marker = $combinedLog.Contains($scheduledMarker)
        screenshot_requested_marker = $combinedLog.Contains($requestedMarker)
        screenshot_processed_marker = $combinedLog.Contains($processedMarker)
        wall_settle_delay_met = $elapsedMatch.Success -and $elapsedWallSeconds -ge [double]$DelaySec
        process_completed = -not $timedOut
        process_exit_zero = $exitCode -eq 0
        exact_one_owned_screenshot = $ownedShots.Count -eq 1 -and $null -ne $shot
        screenshot_fresh = $freshShot
        red_log_signatures_zero = $redMatches.Count -eq 0
        pixel_analyzer_exit_zero = $analysisExit -eq 0
        pixel_analyzer_schema2_pass = $null -ne $analysis -and $analysis.schema_version -eq 2 -and
                                      $analysis.ok -and $analysis.result -eq "PASS"
        analyzer_bound_to_owned_source = $null -ne $analysis -and $null -ne $shot -and
            [System.StringComparer]::OrdinalIgnoreCase.Equals(
                [string]$analysis.source, [System.IO.Path]::GetFullPath($shot.FullName))
        analyzer_image_hash_matches = $null -ne $analysis -and $null -ne $shot -and
                                      $analysis.image.sha256 -eq (Hash-File $shot.FullName)
        analyzer_exact_dimensions = $null -ne $analysis -and
            (@($analysis.image.size) -join 'x') -eq '2000x1020' -and
            (@($analysis.image.half_size) -join 'x') -eq '1000x1020'
        analyzer_named_checks_all_true = $null -ne $analysis -and
            $analysis.checks.decode_rgb -and $analysis.checks.even_width -and
            $analysis.checks.exact_2000x1020 -and $analysis.checks.exact_1000x1020_halves -and
            $analysis.checks.left_mean_luma_gt_10 -and $analysis.checks.right_mean_luma_gt_10 -and
            $analysis.checks.mean_abs_diff_gt_2
        project_module_current = (Get-Item -LiteralPath $projectDll).LastWriteTimeUtc -ge
                                 (Get-Item -LiteralPath $gameModeSource).LastWriteTimeUtc -and
                                 (Get-Item -LiteralPath $projectDll).LastWriteTimeUtc -ge
                                 (Get-Item -LiteralPath $gameModeHeader).LastWriteTimeUtc
        map_unchanged = (Hash-File $mapFile) -eq $mapHashBefore
    }
    $preCopyOk = @($checks.Values | Where-Object { -not $_ }).Count -eq 0
    if ($preCopyOk) { Copy-Item -LiteralPath $shot.FullName -Destination $canonicalImage -Force }
    $checks.canonical_hash_matches_source = $preCopyOk -and (Test-Path -LiteralPath $canonicalImage) -and
                                            (Hash-File $canonicalImage) -eq (Hash-File $shot.FullName)
    $ok = @($checks.Values | Where-Object { -not $_ }).Count -eq 0

    $result.command = [pscustomobject][ordered]@{ executable = $exe; arguments = $args; display = $command }
    $result.scene = [pscustomobject][ordered]@{
        map = $Map
        map_file = $mapFile
        map_hash_before = $mapHashBefore
        map_hash_after = Hash-File $mapFile
    }
    $result.process = [pscustomobject][ordered]@{ exit_code = $exitCode; timed_out = $timedOut }
    $result.timing = [pscustomobject][ordered]@{
        required_wall_seconds = $DelaySec
        measured_wall_seconds = $elapsedWallSeconds
    }
    $result.logs = [pscustomobject][ordered]@{
        stdout = File-Evidence "stdout" $stdoutLog
        stderr = File-Evidence "stderr" $stderrLog
        red_pattern = $redPattern
        red_matches = $redMatches
        known_host_diagnostic_pattern = $knownOpenXRPattern
        known_host_diagnostics = $knownHostDiagnostics
    }
    $result.provenance = @(
        File-Evidence "harness" $MyInvocation.MyCommand.Path
        File-Evidence "analyzer" $analyzerScript
        File-Evidence "game_mode_source" $gameModeSource
        File-Evidence "game_mode_header" $gameModeHeader
        File-Evidence "project_module" $projectDll
        File-Evidence "map" $mapFile
        File-Evidence "default_engine" $defaultEngine
        File-Evidence "default_game" $defaultGame
        File-Evidence "uproject" $uproject
    )
    $result.screenshot = $(if ($null -ne $shot) { File-Evidence "launch_owned_png" $shot.FullName } else { $null })
    $result.analysis = $analysis
    $result.analysis_evidence = $(if (Test-Path $analysisPath) { File-Evidence "pixel_analysis" $analysisPath } else { $null })
    $result.canonical_image = $(if ($ok) { File-Evidence "canonical_png" $canonicalImage } else { $null })
    $result.checks = [pscustomobject]$checks
    $result.ok = $ok
    $result.result = $(if ($ok) { "PASS" } else { "FAIL" })
    if (-not $ok) {
        $result.failure = (@($checks.Keys | Where-Object { -not $checks[$_] }) -join ", ")
    }
} catch {
    $result.failure = $_.Exception.Message
}

$result.completed_utc = [DateTime]::UtcNow.ToString("o")
Write-AtomicJson $compositePath ([pscustomobject]$result)
Write-Output "VR_PAIR result=$($result.result) evidence=$compositePath"
if (-not $result.ok) { Write-Output "FAILED: $($result.failure)"; exit 1 }
