# Focused host controls only. No executable fixture is started and no engine is loaded.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'runtime_target.ps1')
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$script:checks = 0
function Check([bool]$Value, [string]$Label) {
    if (-not $Value) { throw "FAILED: $Label" }
    $script:checks++
}
function Reject([scriptblock]$Action, [string]$Label) {
    $rejected = $false
    try { & $Action | Out-Null } catch { $rejected = $true }
    Check $rejected $Label
}
$production = Get-SeaplaneRuntimeTarget
$legacy = Get-SeaplaneRuntimeTarget -Map '/Game/SeaplaneVR/Maps/L_Island'
Check ($production.Url -ceq '/Game/SeaplaneVR/Maps/L_IslandJourney_V1?game=/Script/SeaplaneVR.SeaplaneJourneyGameMode') 'default Journey URL'
Check ($production.MapRelativeFile -ceq 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap') 'production hash target'
Check ($production.CaptureRelativeDirectory -ceq 'renders/journey') 'separate production images'
Check (-not $production.PerformanceAcceptanceEligible) 'no unmeasured production perf acceptance'
Check ($legacy.Url -ceq '/Game/SeaplaneVR/Maps/L_Island?game=/Script/SeaplaneVR.SeaplaneFlightGameMode') 'explicit legacy flight URL'
Check ((Get-SeaplaneRuntimeTarget -Map $legacy.Map -LegacyInert).GameMode -ceq '/Script/SeaplaneVR.SeaplaneVRGameModeBase') 'legacy camera workload retained'
Check ((Get-SeaplaneRuntimeTarget -LegacyInert).GameMode -ceq $production.GameMode) 'production never silently selects inert mode'
Check ($legacy.CaptureRelativeDirectory -ceq 'renders/game') 'historical image path retained'
Check (-not $legacy.PerformanceAcceptanceEligible) 'legacy timing ineligible'
Reject { Get-SeaplaneRuntimeTarget -Map '/Game/SeaplaneVR/Maps/L_FlightTest' } 'unrecognized public target'
Reject { Get-SeaplaneRuntimeTarget -DiagnosticMode disabled } 'null diagnostics cannot implicitly change target'
Check ((Get-SeaplaneRuntimeTarget -Map $legacy.Map -DiagnosticMode disabled).LegacyDiagnostic) 'explicit old null scope retained'

$settings = Get-Content (Join-Path $root 'unreal/SeaplaneVR/Config/DefaultEngine.ini') -Raw
Assert-SeaplaneCaptureRendererSettings $settings
$script:checks++
Reject { Assert-SeaplaneCaptureRendererSettings ($settings.Replace('r.AntiAliasingMethod=3', 'r.AntiAliasingMethod=4')) } 'TSR config rejected'
Reject { Assert-SeaplaneCaptureRendererSettings ($settings.Replace('r.AntiAliasingMethod=3', 'r.DefaultFeature.AntiAliasing=3')) } 'obsolete AA key rejected'
Reject { Assert-SeaplaneCaptureRendererSettings ($settings + "`nr.AntiAliasingMethod=4`n") } 'conflicting AA override rejected'
Reject { Assert-SeaplaneCaptureRendererSettings ($settings.Replace('r.MSAACount=4', 'r.MSAACount=1')) } 'single sample request rejected'

# Dry-run the real public launcher against a private zero-byte executable sentinel.
$temporary = Join-Path ([IO.Path]::GetTempPath()) ('seaplane-target-host-' + [guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($temporary) | Out-Null
try {
    [IO.File]::WriteAllBytes((Join-Path $temporary 'SeaplaneVR.exe'), [byte[]]@())
    $flat = & (Join-Path $PSScriptRoot 'launch.ps1') -PackagedBuild $temporary -Flat -DryRun
    Check ($flat.Contains($production.Url) -and $flat.Contains('-flat') -and $flat.Contains('-NoHMD')) 'real launcher has correct flat URL and both flags'
    $vr = & (Join-Path $PSScriptRoot 'launch.ps1') -PackagedBuild $temporary -DryRun
    Check ($vr.Contains($production.Url) -and -not $vr.Contains('-flat') -and -not $vr.Contains('-NoHMD')) 'normal VR launcher retains headset path'
    $old = & (Join-Path $PSScriptRoot 'launch.ps1') -PackagedBuild $temporary -Map $legacy.Map -Flat -DryRun
    Check ($old.Contains($legacy.Url)) 'real launcher explicit legacy path'
} finally {
    $resolvedTemporary = [IO.Path]::GetFullPath($temporary)
    $temporaryRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
    if (-not $resolvedTemporary.StartsWith($temporaryRoot, [StringComparison]::OrdinalIgnoreCase) -or
        [IO.Path]::GetFileName($resolvedTemporary) -notlike 'seaplane-target-host-*') { throw 'Unsafe host fixture cleanup path' }
    Remove-Item -LiteralPath $resolvedTemporary -Recurse -Force
}

# Exercise the actual production refusal branch in a child PowerShell, before env/process/GPU
# inspection. This is a host script invocation, not an Unreal test or fourth client cycle.
$hostExe = (Get-Process -Id $PID).Path
$refusal = & $hostExe -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'perf_probe.ps1') 2>&1
Check ($LASTEXITCODE -eq 3 -and ($refusal -join "`n").Contains('production PERF is UNVERIFIED')) 'production perf refuses without measuring a substitute workload'

# Parse every changed PowerShell without invoking its main body.
foreach ($relative in @('scripts/game/runtime_target.ps1', 'scripts/game/launch.ps1',
    'scripts/game/capture_shots.ps1', 'scripts/game/perf_probe.ps1',
    'unreal/SeaplaneVR/BuildScripts/PackageWin64.ps1')) {
    $tokens = $null; $errors = $null
    [Management.Automation.Language.Parser]::ParseFile((Join-Path $root $relative), [ref]$tokens, [ref]$errors) | Out-Null
    Check ($errors.Count -eq 0) "PowerShell parse $relative"
}
Write-Output "RUNTIME_TARGET_HOST_PASS checks=$script:checks engines_started=0"
