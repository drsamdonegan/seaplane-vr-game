# Extract only a pure reporting helper. Never invoke run_gates or a client campaign.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$tokens = $null; $errors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'run_gates.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw ($errors | Out-String) }
$helpers = @($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and
    $n.Name -ceq 'Get-RequiredClientCampaignGateRows'}, $true))
if ($helpers.Count -ne 1) { throw 'One pure client campaign helper required' }
. ([scriptblock]::Create($helpers[0].Extent.Text))
$expected = @('TEST.SeaplaneVR.Journey.ClientTeleport', 'TEST.SeaplaneVR.Flight.ChaosJourney', 'TEST.SeaplaneVR.Journey.ClientBoarding',
    'TEST.SeaplaneVR.Journey.ClientGangway', 'TEST.SeaplaneVR.Journey.ClientRecovery', 'TEST.SeaplaneVR.Journey.ClientUnmoor', 'TEST.SeaplaneVR.Journey.ClientTaxi', 'TEST.journey_coverage')
$script:checks = 0
function Check-Rows($Rows, [bool]$CatalogueError) {
    if (@($Rows).Count -ne 8 -or (@($Rows.gate) -join '|') -cne ($expected -join '|')) { throw 'Dropped or substituted required identity' }
    if (@($Rows[0..6] | Where-Object { $_.state -cne 'SKIP' -or $_.value -cne 'UNVERIFIED' }).Count -or
        $Rows[7].state -cne 'FAIL' -or $Rows[7].value -cne '0/7 current campaigns') { throw 'Invented client acceptance' }
    if ($CatalogueError -and @($Rows[0..6] | Where-Object { $_.note -notlike '*catalogue error:*' }).Count) { throw 'Missing catalogue failure cause' }
    $script:checks++
}
$canonical = Join-Path $PSScriptRoot 'required_client_campaigns.json'
Check-Rows @(Get-RequiredClientCampaignGateRows $canonical) $false
Check-Rows @(Get-RequiredClientCampaignGateRows (Join-Path $PSScriptRoot 'absent-client-campaign-catalogue.json')) $true
$temporary = Join-Path ([IO.Path]::GetTempPath()) ('seaplane-campaign-host-' + [guid]::NewGuid().ToString('N') + '.json')
try {
    foreach ($mutation in @('missing', 'duplicate', 'context', 'auto', 'forged_pass')) {
        $data = Get-Content -LiteralPath $canonical -Raw | ConvertFrom-Json
        switch ($mutation) {
            'missing' { $data.campaigns = @($data.campaigns[0..1]) }
            'duplicate' { $data.campaigns[2] = $data.campaigns[1] }
            'context' { $data.campaigns[0].context = 'editor' }
            'auto' { $data.automatic_launch = $true }
            'forged_pass' { $data | Add-Member evidence_complete $true; $data | Add-Member result 'PASS' }
        }
        $data | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $temporary -Encoding UTF8
        Check-Rows @(Get-RequiredClientCampaignGateRows $temporary) ($mutation -ne 'forged_pass')
    }
    $root=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
    $selectionPath=Join-Path $PSScriptRoot 'client_campaign_evidence.json'
    foreach ($mutation in @('missing','duplicate','wrong_scope','auto','string_false','forged_pass')) {
        $data=Get-Content -LiteralPath $selectionPath -Raw | ConvertFrom-Json
        switch ($mutation) {
            'missing' { $data.campaigns=@($data.campaigns[0..3]) }
            'duplicate' { $data.campaigns[2]=$data.campaigns[1] }
            'wrong_scope' { $data.scope='whole-game-PASS' }
            'auto' { $data.automatic_launch=$true }
            'string_false' { $data.automatic_launch='false' }
            'forged_pass' {
                $data | Add-Member result 'PASS'
                foreach($entry in $data.campaigns){if($entry.receipt){$entry.receipt.sha256='0'*64}}
            }
        }
        $data | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $temporary -Encoding UTF8
        $rows=@(Get-RequiredClientCampaignGateRows $canonical $root $temporary)
        Check-Rows $rows $false
        if($mutation -cne 'forged_pass' -and @($rows[0..6] | Where-Object {$_.note -notlike '*selection error:*'}).Count) {
            throw 'Invalid selection lost its explicit refusal'
        }
    }
} finally { if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary } }
Write-Output "CLIENT_CAMPAIGN_GATE_HOST_PASS checks=$script:checks engines_started=0"
