# apply_lighting.ps1 -- exclusive, rendered Unreal transaction for P0.C1.
param(
    [string]$BearingOverride = "",
    [string]$EvidencePath = ""
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here "..\..")).Path
$config = Get-Content -LiteralPath (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$commandlet = Join-Path $config.ue "Binaries\Win64\UnrealEditor-Cmd.exe"
$script = Join-Path $here "apply_lighting.py"
$tunables = Join-Path $here "game_tunables.json"
$logDir = Join-Path $here "logs"
if (-not $EvidencePath) { $EvidencePath = Join-Path $gameRoot "gates\lighting.json" }
$EvidencePath = [System.IO.Path]::GetFullPath($EvidencePath)
New-Item -ItemType Directory -Force -Path $logDir,(Split-Path -Parent $EvidencePath) | Out-Null

$running = @(Get-Process | Where-Object { $_.ProcessName -like "UnrealEditor*" })
if ($running.Count -gt 0) {
    Write-Output "REFUSED: UnrealEditor already running; lighting requires exclusive project ownership"
    exit 3
}

$ini = Get-Content -LiteralPath (Join-Path $gameRoot "unreal\SeaplaneVR\Config\DefaultEngine.ini") -Raw
$cfg = Get-Content -LiteralPath $tunables -Raw | ConvertFrom-Json
$requiredCsm = "r.Shadow.MaxCSMResolution=$([int]$cfg.sun.csm_resolution)"
if ($ini -notmatch [regex]::Escape($requiredCsm)) {
    Write-Output "REFUSED: DefaultEngine.ini does not contain $requiredCsm"
    exit 3
}

$env:SEAPLANE_LIGHTING_TUNABLES = $tunables
$env:SEAPLANE_LIGHTING_EVIDENCE = $EvidencePath
if ($BearingOverride) {
    $parsed = 0.0
    if (-not [double]::TryParse($BearingOverride, [ref]$parsed)) {
        Write-Output "REFUSED: -BearingOverride must be numeric"
        exit 3
    }
    $env:SEAPLANE_LIGHTING_BEARING_OVERRIDE = $BearingOverride
} else {
    Remove-Item Env:SEAPLANE_LIGHTING_BEARING_OVERRIDE -ErrorAction SilentlyContinue
}

$stamp = Get-Date -Format "yyyyMMdd-HHmmssfff"
$stdoutLog = Join-Path $logDir "lighting-$stamp.stdout.log"
$stderrLog = Join-Path $logDir "lighting-$stamp.stderr.log"
$started = Get-Date
$arguments = @(
    "`"$($config.proj)`"", "-run=pythonscript", "-script=$script",
    "-d3d11", "-sm5", "-nohmd", "-RenderOffscreen",
    "-DisablePlugins=AllToolsets,ModelContextProtocol",
    "-unattended", "-nosound", "-nosplash",
    "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH"
)
Write-Output "> apply one-sun lighting$(if ($BearingOverride) { " at diagnostic bearing $BearingOverride" })"
$process = Start-Process -FilePath $commandlet -ArgumentList $arguments -PassThru -NoNewWindow `
    -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog
if (-not $process.WaitForExit(900 * 1000)) {
    try { $process.Kill() } catch {}
    throw "TIMEOUT applying lighting; inspect $stdoutLog"
}
$process.WaitForExit()
$process.Refresh()
$exitCode = $process.ExitCode
$red = "Fatal error:|Assertion failed:|Ensure condition failed|LogPython: Error|Traceback|LIGHTING_BUILD_FAILED|Out of video memory|DXGI_ERROR_DEVICE"
if (($null -ne $exitCode -and $exitCode -ne 0) -or
    (Select-String -LiteralPath $stdoutLog,$stderrLog -Pattern $red -Quiet)) {
    throw "lighting transaction failed (exit $exitCode); inspect $stdoutLog and $stderrLog"
}
if (-not (Select-String -LiteralPath $stdoutLog -SimpleMatch "LIGHTING_BUILD_PASS" -Quiet)) {
    throw "lighting transaction emitted no success marker; inspect $stdoutLog"
}
if (-not (Test-Path -LiteralPath $EvidencePath) -or
    (Get-Item -LiteralPath $EvidencePath).LastWriteTime -lt $started) {
    throw "lighting evidence was not written freshly: $EvidencePath"
}
$evidence = Get-Content -LiteralPath $EvidencePath -Raw | ConvertFrom-Json
$mapPath = Join-Path $gameRoot "unreal\SeaplaneVR\Content\SeaplaneVR\Maps\L_Island.umap"
$mapHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $mapPath).Hash.ToLowerInvariant()
if (-not $evidence.ok -or $evidence.result -ne "PASS" -or
    $evidence.map.sha256.ToLowerInvariant() -ne $mapHash) {
    throw "lighting evidence is red or does not bind the saved map"
}
Write-Output "LIGHTING_DONE bearing=$($evidence.sun.effective_bearing_deg) map=$mapHash evidence=$EvidencePath"
