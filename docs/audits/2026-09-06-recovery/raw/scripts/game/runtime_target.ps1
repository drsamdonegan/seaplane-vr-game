# Host-only launch contract. A requested URL is not native loaded-map or gameplay proof.
function Get-SeaplaneRuntimeTarget {
    param(
        [ValidateSet('/Game/SeaplaneVR/Maps/L_IslandJourney_V1', '/Game/SeaplaneVR/Maps/L_Island')]
        [string]$Map = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1',
        [string]$DiagnosticMode = '',
        [switch]$LegacyInert
    )
    $legacy = $Map -ceq '/Game/SeaplaneVR/Maps/L_Island'
    if ($DiagnosticMode -and -not $legacy) {
        throw 'Null-mode evidence is bound to legacy L_Island; select -Map /Game/SeaplaneVR/Maps/L_Island explicitly.'
    }
    $gameMode = if ($legacy) { '/Script/SeaplaneVR.SeaplaneFlightGameMode' }
                else { '/Script/SeaplaneVR.SeaplaneJourneyGameMode' }
    if ($legacy -and $LegacyInert) { $gameMode = '/Script/SeaplaneVR.SeaplaneVRGameModeBase' }
    [pscustomobject]@{
        Map = $Map
        GameMode = $gameMode
        Url = "${Map}?game=$gameMode"
        MapRelativeFile = ('unreal/SeaplaneVR/Content/' + $Map.Substring('/Game/'.Length) + '.umap')
        LegacyDiagnostic = $legacy
        CaptureRelativeDirectory = $(if ($legacy) { 'renders/game' } else { 'renders/journey' })
        # Neither the historical seated-pawn workload nor an unmeasured replacement qualifies.
        PerformanceAcceptanceEligible = $false
    }
}

function Assert-SeaplaneCaptureRendererSettings {
    param([Parameter(Mandatory = $true)][string]$Text)
    if ($Text -match '(?m)^\s*r\.DefaultFeature\.AntiAliasing\s*=') {
        throw 'Obsolete r.DefaultFeature.AntiAliasing must be removed; use r.AntiAliasingMethod.'
    }
    foreach ($setting in @(
        @('r.ForwardShading', 'True'), @('r.AntiAliasingMethod', '3'),
        @('r.MSAACount', '4'), @('r.DefaultFeature.AutoExposure', 'False')
    )) {
        $rows = [regex]::Matches($Text, '(?m)^\s*' + [regex]::Escape($setting[0]) + '\s*=\s*([^\r\n]+)\s*$')
        # RendererSettings and SystemSettings intentionally repeat MSAACount=4. Every
        # occurrence must agree; a later conflicting setting cannot pass this guard.
        if ($rows.Count -eq 0 -or @($rows | Where-Object { $_.Groups[1].Value.Trim() -cne $setting[1] }).Count) {
            throw "Expected consistent runtime render setting $($setting[0])=$($setting[1])."
        }
    }
}
