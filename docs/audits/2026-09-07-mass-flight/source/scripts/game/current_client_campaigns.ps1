# Read-only consumers for explicitly selected native campaign evidence.
# No engine launch, retry, focus operation, payload edit or historical re-stamping.
Set-StrictMode -Version Latest
. (Join-Path $PSScriptRoot 'journey_client_evidence.ps1')

function Test-CampaignInteger($Value) { ($Value -is [int] -or $Value -is [long]) }

function Convert-CampaignUtc($Value) {
    # New PowerShell JSON parsers return DateTime; parsing its culture-formatted
    # string again drops the zone and shifts Australian timestamps by ten hours.
    if($Value -is [DateTimeOffset]){return $Value.UtcDateTime}
    if($Value -is [DateTime]){
        Assert-JourneyEvidence ($Value.Kind -ne [DateTimeKind]::Unspecified) 'Timestamp has no time zone'
        return $Value.ToUniversalTime()
    }
    Assert-JourneyEvidence ($Value -is [string] -and $Value -match '(Z|[+-]\d{2}:\d{2})$') 'Timestamp needs an explicit time zone'
    [DateTimeOffset]::Parse($Value,[Globalization.CultureInfo]::InvariantCulture).UtcDateTime
}

function Get-CampaignContract([string]$Scenario) {
    $maps=@{Boarding='L_JourneyClientFixture';Gangway='L_JourneyGangwayFixture';Unmoor='L_JourneyGangwayFixture';Taxi='L_JourneyGangwayFixture';Teleport='L_IslandJourney_V1';Recovery='L_JourneyRecoveryFixture';Chaos='L_FlightTest'}
    Assert-JourneyEvidence ($maps.ContainsKey($Scenario)) 'Unsupported campaign scenario'
    $chaos=$Scenario -ceq 'Chaos'
    [pscustomobject]@{scenario=$Scenario;identity=$(if($chaos){'SeaplaneVR.Flight.ChaosJourney'}else{"SeaplaneVR.Journey.Client$Scenario"});
        map='/Game/SeaplaneVR/Maps/'+$maps[$Scenario];game_mode=$(if($chaos){'/Script/SeaplaneVRTests.SeaplaneFlightChaosJourneyGameMode'}else{'/Script/SeaplaneVR.SeaplaneJourneyGameMode'});
        saved=$(if($chaos){'FlightChaosJourney'}else{"JourneyClient$Scenario"});
        launcher=$(if($chaos){'run_chaos_client.ps1'}else{'run_journey_client.ps1'});timeout=$(if($chaos){630}elseif($Scenario -ceq 'Taxi'){210}else{120})}
}

function Get-CampaignCodePaths([string]$ProjectDir) {
    $paths=@()
    foreach($name in @('Source','Config')) {
        $paths+=@(Get-ChildItem -LiteralPath (Join-Path $ProjectDir $name) -Recurse -File -ErrorAction Stop |
            Where-Object {$_.Extension -in @('.h','.cpp','.cs','.ini')} | ForEach-Object FullName)
    }
    $paths+=@(Get-ChildItem -LiteralPath (Join-Path $ProjectDir 'Plugins/SeaplaneVRGauntlet') -Recurse -File -ErrorAction Stop |
        Where-Object {$_.FullName -notmatch '[\\/]Intermediate[\\/]' -and $_.Extension -in @('.h','.cpp','.cs','.ini','.uplugin','.dll','.modules')} | ForEach-Object FullName)
    @($paths | Sort-Object -Unique)
}

function Get-CampaignAssetPaths([string]$ProjectDir,[string]$Scenario) {
    $paths=@()
    $folders=if($Scenario -ceq 'Boarding'){@('SeaplaneVR/Aircraft/S21_L1','SeaplaneVR/Aircraft/Journey','SeaplaneVR/Fixtures/Journey','SeaplaneVR/Input/Journey')}else{@('')}
    foreach($folder in $folders) {
        $paths+=@(Get-ChildItem -LiteralPath (Join-Path (Join-Path $ProjectDir 'Content') $folder) -Recurse -File -ErrorAction Stop |
            Where-Object {$_.Extension -in @('.umap','.uasset','.uexp','.ubulk')} | ForEach-Object FullName)
    }
    Assert-JourneyEvidence ($paths.Count -gt 0) 'Empty campaign asset inventory'
    @($paths | Sort-Object -Unique)
}

function Get-CampaignPath([string]$Root,[string]$Path) {
    Assert-JourneyEvidence (-not [string]::IsNullOrWhiteSpace($Path)) 'Empty evidence path'
    if(-not [IO.Path]::IsPathRooted($Path)){$Path=Join-Path $Root $Path}
    [IO.Path]::GetFullPath($Path)
}

function Get-CampaignRowsByPath($Rows) {
    $found=@{}
    foreach($row in @($Rows)) {
        Assert-JourneyFields $row @('path','bytes','sha256')
        Assert-JourneyEvidence ([IO.Path]::IsPathRooted($row.path) -and $row.sha256 -cmatch '^[a-fA-F0-9]{64}$' -and
            ($row.bytes -is [long] -or $row.bytes -is [int]) -and $row.bytes -ge 0) 'Malformed file binding'
        $path=[IO.Path]::GetFullPath($row.path)
        Assert-JourneyEvidence (-not $found.ContainsKey($path)) "Duplicate file binding: $path"
        $found[$path]=$row
    }
    $found
}

function Assert-CampaignBound($Rows,[string]$Path,[string]$ExpectedSha='') {
    $path=[IO.Path]::GetFullPath($Path)
    Assert-JourneyEvidence ($Rows.ContainsKey($path)) "Required file binding missing: $path"
    if($ExpectedSha){Assert-JourneyEvidence ($Rows[$path].sha256 -ieq $ExpectedSha) "Scene/source binding differs: $path"}
}

function Assert-CampaignScene([string]$Root,$Manifest,$Contract,$Inputs) {
    $projectDir=Join-Path $Root 'unreal/SeaplaneVR'
    $mapPath=Join-Path $projectDir ('Content/'+$Contract.map.Substring(6)+'.umap')
    Assert-CampaignBound $Inputs $mapPath
    if($Contract.scenario -ceq 'Chaos') {
        Assert-CampaignBound $Inputs (Join-Path $projectDir 'Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset')
        return # Native test also verifies the loaded full mass profile and rejects unexpected simulation colliders.
    }
    $fixturePath=Get-CampaignPath $Root $Manifest.fixture_audit
    Assert-CampaignBound $Inputs $fixturePath
    $fixture=Get-Content -LiteralPath $fixturePath -Raw -ErrorAction Stop | ConvertFrom-Json
    if($Contract.scenario -ceq 'Boarding') {
        Assert-JourneyEvidence ($fixture.schema -ceq 'journey-client-fixture-v2' -and $fixture.result -ceq 'PASS' -and
            $fixture.ok -is [bool] -and $fixture.ok -and $fixture.mode -ceq 'AUDIT' -and
            $fixture.idempotent_noop -is [bool] -and $fixture.idempotent_noop -and $fixture.map -ceq $Contract.map) 'Boarding fixture is not a verified saved no-op audit'
        Assert-CampaignBound $Inputs $mapPath $fixture.map_sha256
        Assert-CampaignBound $Inputs (Join-Path $projectDir 'Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset') $fixture.data_sha256
        foreach($p in $fixture.derived_profile.frozen_files.PSObject.Properties){Assert-CampaignBound $Inputs (Get-CampaignPath $Root $p.Name) $p.Value}
        foreach($p in $fixture.derived_profile.frozen_assets.PSObject.Properties){
            Assert-JourneyEvidence ($p.Name -cmatch '^/Game/[A-Za-z0-9_/]+$') 'Invalid fixture package path'
            Assert-CampaignBound $Inputs (Join-Path $projectDir ('Content/'+$p.Name.Substring(6)+'.uasset')) $p.Value
        }
        return
    }
    $schemas=@{Gangway='journey-gangway-fixture-v1';Unmoor='journey-gangway-fixture-v1';Taxi='journey-gangway-fixture-v1';Teleport='journey-teleport-assets-v1';Recovery='journey-recovery-scene-v1'}
    Assert-JourneyEvidence ($fixture.schema -ceq $schemas[$Contract.scenario] -and $fixture.result -ceq 'VERIFIED' -and
        $fixture.mode -ceq 'AUDIT' -and $fixture.map -ceq $Contract.map -and $fixture.protected_unchanged -is [bool] -and
        $fixture.protected_unchanged -and $fixture.mutation_started -is [bool] -and -not $fixture.mutation_started -and
        $fixture.pid -ne $Manifest.pid) 'Fresh separate-process read-only scene audit required'
    foreach($p in $fixture.input_sha256.PSObject.Properties){Assert-CampaignBound $Inputs (Get-CampaignPath $Root $p.Name) $p.Value}
    if($Contract.scenario -ceq 'Recovery') {
        foreach($p in $fixture.map_sha256.PSObject.Properties){
            Assert-JourneyEvidence ($p.Name -cmatch '^/Game/SeaplaneVR/Maps/[A-Za-z0-9_]+$') 'Invalid recovery map path'
            Assert-CampaignBound $Inputs (Join-Path $projectDir ('Content/'+$p.Name.Substring(6)+'.umap')) $p.Value
        }
    } else {
        Assert-CampaignBound $Inputs $mapPath $fixture.map_sha256
        if($Contract.scenario -cin @('Gangway','Unmoor','Taxi')) {Assert-CampaignBound $Inputs (Join-Path $projectDir 'Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap') $fixture.production_sha256}
        else {foreach($p in $fixture.packages.PSObject.Properties){Assert-CampaignBound $Inputs (Get-CampaignPath $Root $p.Name) $p.Value}}
    }
}

function Assert-CampaignNativeHeader($Index,$Client,[string]$Log,$Manifest,$Contract,[string]$Saved) {
    $tests=@($Index.tests)
    Assert-JourneyEvidence ($tests.Count -eq 1 -and $tests[0].fullTestPath -ceq $Contract.identity -and
        $tests[0].state -cin @('Success','Fail')) 'Missing/substituted/nonterminal native test'
    Assert-JourneyEvidence ($Client.test -ceq $Contract.identity -and $Client.pid -eq $Manifest.pid -and
        (Test-CampaignInteger $Client.pid) -and $Client.whole_game_acceptance -is [bool] -and -not $Client.whole_game_acceptance) 'Native identity/PID/scope mismatch'
    $expectedResult=if($tests[0].state -ceq 'Success'){'PASS'}else{'FAIL'}
    Assert-JourneyEvidence ($Client.result -ceq $expectedResult -and $Manifest.result -ceq $expectedResult) 'Native/host outcomes disagree'
    Assert-JourneyEvidence ($Log -match 'LogRHI: RHI D3D11 with Feature Level SM5 is supported and will be used\.') 'Actual D3D11/SM5 initialization is missing'
    Assert-JourneyEvidence ($Log -notmatch '(?i)(?:\s|\")-NullRHI(?:\s|\")') 'NullRHI cannot satisfy a rendered campaign'
    $completions=[regex]::Matches($Log,'LogAutomationController:.*Test Completed\. Result=\{([^}]+)\} Name=\{[^}]+\} Path=\{([^}]+)\}')
    Assert-JourneyEvidence ($completions.Count -eq 1 -and $completions[0].Groups[2].Value -ceq $Contract.identity -and
        $completions[0].Groups[1].Value -ceq $tests[0].state) 'Native exact completion differs'
    if($Contract.scenario -ceq 'Chaos'){Assert-JourneyEvidence ($Client.run_id -ceq $Manifest.run_id) 'Native Chaos run ID differs'}
    else {Assert-JourneyEvidence ($Client.map -ceq $Contract.map) 'Native loaded map differs'}
    if($expectedResult -ceq 'FAIL') {
        Assert-JourneyEvidence ((Test-CampaignInteger $Manifest.native_exit_code) -and $Manifest.native_exit_code -ne 0 -and
            $Index.failed -eq 1 -and $Index.succeeded -eq 0 -and $Index.succeededWithWarnings -eq 0 -and
            $Index.notRun -eq 0 -and $Index.inProcess -eq 0 -and $tests[0].errors -gt 0) 'Native failure is incomplete or contradictory'
    }
    $expectedResult
}

function Assert-ChaosCampaignCompletion($Index,$Client,[string]$Log,$Manifest,[string]$Saved) {
    $row=$Index.tests[0]
    Assert-JourneyEvidence ((Test-CampaignInteger $Manifest.native_exit_code) -and $Manifest.native_exit_code -eq 0 -and
        $row.state -ceq 'Success' -and $row.errors -eq 0 -and $row.warnings -eq 0 -and $row.duration -gt 0 -and
        $Index.succeeded -eq 1 -and $Index.succeededWithWarnings -eq 0 -and $Index.failed -eq 0 -and
        $Index.notRun -eq 0 -and $Index.inProcess -eq 0) 'Chaos native success/counts/zero-warning contract failed'
    foreach($entry in @($row.entries)){Assert-JourneyEvidence ($entry.event.type -cnotin @('Error','Fatal')) 'Native Chaos event error'}
    Assert-JourneyNativeLogClean $Log
    Assert-JourneyEvidence ($Log -match '\*\*\*\* TEST COMPLETE\. EXIT CODE: 0 \*\*\*\*') 'Missing native exit marker'
    $marker=[regex]::Matches($Log,'CHAOS_JOURNEY_COMPLETE result=(PASS|FAIL) evidence=([^\r\n]+)')
    Assert-JourneyEvidence ($marker.Count -ge 1) 'Missing native Chaos completion'
    foreach($m in $marker){Assert-JourneyEvidence ($m.Groups[1].Value -ceq 'PASS' -and $m.Groups[2].Value.Trim().Replace('\','/') -ieq $Saved.Replace('\','/')) 'Chaos completion path differs'}
    foreach($key in @('target_reached_s','circuit_completed_s','engine_cut_s','stable_landing_s','simulation_elapsed_s','wall_elapsed_s','max_speed_mps','max_altitude_m','min_altitude_m','max_pitch_deg','circuit_degrees','observed_completed_records','last_callback_sequence','max_physics_step_s')) {
        Assert-JourneyEvidence (-not [double]::IsNaN([double]$Client.$key) -and -not [double]::IsInfinity([double]$Client.$key)) "Nonfinite Chaos evidence: $key"
    }
    Assert-JourneyEvidence ($Client.failure -ceq '' -and $Client.physics_body_detached -is [bool] -and $Client.physics_body_detached -and
        $Client.canonical_flight_smoke_unchanged -is [bool] -and $Client.canonical_flight_smoke_unchanged -and
        $Client.aircraft_class -ceq '/Script/SeaplaneVR.SeaplaneAircraft' -and
        $Client.body_class -ceq '/Script/SeaplaneVR.SeaplaneAircraftBodyComponent') 'Chaos production body/teardown mismatch'
    Assert-JourneyFields $Client @('aircraft_data_asset','mass_properties_valid','mass_properties_version','body_mass_kg',
        'max_engine_rpm','observed_engine_fuel_limited','observed_engine_overspeed')
    Assert-JourneyEvidence ($Client.aircraft_data_asset -ceq '/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft' -and
        $Client.mass_properties_valid -is [bool] -and $Client.mass_properties_valid -and
        (Test-CampaignInteger $Client.mass_properties_version) -and $Client.mass_properties_version -eq 1) 'Chaos saved production mass profile missing/invalid'
    foreach($key in @('body_mass_kg','max_engine_rpm')) {
        $value=$Client.$key
        Assert-JourneyEvidence (($value -is [double] -or $value -is [long] -or $value -is [int] -or $value -is [decimal]) -and
            -not [double]::IsNaN([double]$value) -and -not [double]::IsInfinity([double]$value) -and $value -gt 0) "Invalid Chaos mass/powerplant evidence: $key"
    }
    foreach($key in @('observed_engine_fuel_limited','observed_engine_overspeed')) {
        Assert-JourneyEvidence ($Client.$key -is [bool] -and -not $Client.$key) "Chaos completed observations reported engine intervention: $key"
    }
    # The native test owns the flight assertions; retain its actual completed trajectory as a required producer.
    Assert-JourneyEvidence ($Client.target_reached_s -gt 0 -and $Client.circuit_completed_s -gt $Client.target_reached_s -and
        $Client.engine_cut_s -ge $Client.circuit_completed_s -and $Client.stable_landing_s -gt $Client.engine_cut_s -and
        $Client.simulation_elapsed_s -ge $Client.stable_landing_s -and $Client.circuit_degrees -ge 360 -and
        $Client.observed_completed_records -gt 0 -and $Client.last_callback_sequence -gt 100 -and $Client.wall_elapsed_s -gt 0) 'Chaos flight milestones are absent/inconsistent'
    Assert-JourneyEvidence ((Get-Item -LiteralPath (Join-Path $Saved 'trajectory.csv')).Length -gt 1000) 'Completed Chaos trajectory missing'
}

function Assert-CampaignCompiledProvenance([string]$Root,[string]$Receipt,[string]$ExpectedSha,[string]$LaunchUtc) {
    $config=Get-Content -LiteralPath (Join-Path $Root 'scripts/game/env.json') -Raw | ConvertFrom-Json
    $result=@(& $config.python (Join-Path $Root 'scripts/game/campaign_build_provenance.py') --game-root $Root `
        --receipt $Receipt --expected-sha $ExpectedSha --not-after $LaunchUtc 2>&1)
    Assert-JourneyEvidence ($LASTEXITCODE -eq 0) ('Current compiled source provenance refused: '+($result -join '; '))
}

function Read-CurrentClientCampaign([string]$Root,[string]$Scenario,$Selection) {
    $contract=Get-CampaignContract $Scenario
    $answer=[ordered]@{identity=$contract.identity;state='SKIP';value='UNVERIFIED';reason='No explicitly selected native receipt';historical_result=$null;evidence=$null;acceptance_eligible=$false}
    if($null -eq $Selection){return [pscustomobject]$answer}
    $stage='integrity'
    try {
        Assert-JourneyFields $Selection @('path','sha256')
        $path=Get-CampaignPath $Root $Selection.path
        $binding=Get-JourneyFileRow $path
        Assert-JourneyEvidence ($binding.sha256 -ieq $Selection.sha256) 'Selected receipt hash differs; do not silently select another run'
        $answer.evidence=$binding
        $m=Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
        if($Scenario -ceq 'Chaos' -and @($m.PSObject.Properties.Name) -contains 'scope') {
            $answer.historical_result=$m.status
            throw 'Historical isolated Chaos verification has no current owned rendered-client manifest; foreign/NullRHI evidence cannot pass'
        }
        $answer.historical_result=$m.result
        Assert-JourneyEvidence ($m.schema -ceq 'journey-client-launch-v1' -and $m.test -ceq $contract.identity -and
            $m.result -cin @('PASS','FAIL') -and $m.campaign -cmatch '^[A-Za-z0-9][A-Za-z0-9_-]{0,59}$' -and
            (Test-CampaignInteger $m.cycle) -and $m.cycle -ge 1 -and $m.cycle -le 3 -and $m.run_id -ceq "$($m.campaign)-c$($m.cycle)") 'Wrong/incomplete campaign identity or cycle'
        if(@($m.PSObject.Properties.Name) -contains 'scenario'){Assert-JourneyEvidence ($m.scenario -ceq $Scenario) 'Scenario differs'}
        $projectDir=Join-Path $Root 'unreal/SeaplaneVR'
        $project=Join-Path $projectDir 'SeaplaneVR.uproject'
        Assert-JourneyEvidence ((Get-CampaignPath $Root $m.project) -ieq $project -and $m.working_directory -ieq $projectDir) 'Foreign project/working directory'
        foreach($key in @('process_started','inputs_unchanged','redirects_drained')){Assert-JourneyEvidence ($m.$key -is [bool] -and $m.$key) "Incomplete process/input evidence: $key"}
        foreach($key in @('process_still_running','timed_out','acceptance_eligible')){Assert-JourneyEvidence ($m.$key -is [bool] -and -not $m.$key) "Invalid process/scope flag: $key"}
        Assert-JourneyEvidence ((Test-CampaignInteger $m.pid) -and $m.pid -gt 0 -and $m.pid -le [int]::MaxValue -and
            (Test-CampaignInteger $m.native_exit_code) -and $m.native_exit_code -ge [int]::MinValue -and $m.native_exit_code -le [int]::MaxValue -and
            @($m.finalization_errors).Count -eq 0) 'Missing integral PID/exit or redirect finalization error'
        $start=Convert-CampaignUtc $m.launch_utc;$end=Convert-CampaignUtc $m.completed_utc
        $nativeStart=Convert-CampaignUtc $m.native_start_utc;$nativeEnd=Convert-CampaignUtc $m.native_end_utc
        Assert-JourneyEvidence ($start -le $nativeStart -and $nativeStart -lt $nativeEnd -and $nativeEnd -le $end -and
            $end -le [DateTime]::UtcNow.AddSeconds(1) -and ($nativeEnd-$nativeStart).TotalSeconds -le ($contract.timeout+10)) 'Invalid owned process time interval'
        $inputs=Get-CampaignRowsByPath $m.inputs;$outputs=Get-CampaignRowsByPath $m.outputs
        $runDir=Join-Path $Root "gates/journey-client/$($m.campaign)/cycle-$($m.cycle)"
        Assert-JourneyEvidence ($path -ieq (Join-Path $runDir 'manifest.json')) 'Receipt is not in its canonical owned run directory'
        $saved=Join-Path $projectDir "Saved/Automation/$($contract.saved)/$($m.run_id)"
        $envConfig=Get-Content -LiteralPath (Join-Path $Root 'scripts/game/env.json') -Raw | ConvertFrom-Json
        $editor=Join-Path $envConfig.ue 'Binaries/Win64/UnrealEditor.exe'
        $fixed=@($project,$editor,(Join-Path $Root ('scripts/game/'+$contract.launcher)),(Join-Path $Root 'scripts/game/journey_client_evidence.ps1'),(Join-Path $Root 'gates/test_build_provenance.json'))
        foreach($name in @('UnrealEditor-SeaplaneVR.dll','UnrealEditor-SeaplaneVRTests.dll','UnrealEditor-SeaplaneVROpenXRDiagnostics.dll','UnrealEditor.modules','SeaplaneVREditor.target')){$fixed+=Join-Path $projectDir "Binaries/Win64/$name"}
        foreach($required in @($fixed+(Get-CampaignCodePaths $projectDir)+(Get-CampaignAssetPaths $projectDir $Scenario))){Assert-CampaignBound $inputs $required}
        Assert-CampaignScene $Root $m $contract $inputs
        $stage='freshness'
        $proofPath=Join-Path $Root 'gates/test_build_provenance.json'
        $proofBinding=$inputs[[IO.Path]::GetFullPath($proofPath)]
        $proofReadPath=$proofPath
        if(@($Selection.PSObject.Properties.Name) -contains 'retained_build_provenance') {
            $proofReadPath=Get-CampaignPath $Root $Selection.retained_build_provenance
            $retained=Get-JourneyFileRow $proofReadPath
            Assert-JourneyEvidence ($retained.sha256 -ieq $proofBinding.sha256 -and $retained.bytes -eq $proofBinding.bytes) 'Retained build receipt is not the exact launch-bound bytes'
        }
        $stale=@()
        foreach($row in $inputs.Values){
            if($row.path -ieq $proofPath -and $proofReadPath -ine $proofPath){continue}
            try{Assert-JourneyFileCurrent $row}catch{$stale+=$row.path}
        }
        Assert-JourneyEvidence ($stale.Count -eq 0) ("Stale/missing bound inputs ($($stale.Count)): "+(($stale | Select-Object -First 6)-join '; '))
        $proof=Get-Content -LiteralPath $proofReadPath -Raw | ConvertFrom-Json
        Assert-JourneyEvidence ((Convert-CampaignUtc $proof.generated_utc) -le $start) 'Build provenance postdates this native run'
        Assert-CampaignCompiledProvenance $Root $proofReadPath $proofBinding.sha256 $start.ToString('o')
        $stage='native'
        $requiredOutputs=@((Join-Path $runDir 'report/index.json'),(Join-Path $runDir 'unreal.log'),(Join-Path $runDir 'stdout.log'),(Join-Path $runDir 'stderr.log'),(Join-Path $saved 'result.json'))
        if($Scenario -ceq 'Teleport'){$requiredOutputs+=Join-Path $saved 'teleport-preview.png'}
        if($Scenario -ceq 'Recovery'){$requiredOutputs+=Join-Path $saved 'recovered-shore.png'}
        if($Scenario -ceq 'Chaos'){$requiredOutputs+=Join-Path $saved 'trajectory.csv'}
        foreach($required in $requiredOutputs){Assert-CampaignBound $outputs $required}
        foreach($row in $outputs.Values){Assert-JourneyFileCurrent $row;Assert-JourneyFileFresh $row.path $start $end}
        ${launchArgs}=@($m.arguments)
        Assert-JourneyEvidence ($m.executable -ieq $editor -and ${launchArgs}[0] -ieq $project -and
            ${launchArgs}[1] -ceq ($contract.map+'?game='+$contract.game_mode) -and ${launchArgs} -ccontains '-game' -and
            ${launchArgs} -ccontains '-NoHMD' -and ${launchArgs} -ccontains '-windowed' -and
            ${launchArgs} -ccontains "-ExecCmds=Automation RunTests $($contract.identity);Quit" -and
            ${launchArgs} -ccontains ('-ReportExportPath='+ (Join-Path $runDir 'report')) -and
            ${launchArgs} -ccontains ('-abslog='+ (Join-Path $runDir 'unreal.log')) -and
            @(${launchArgs} | Where-Object {$_ -match '(?i)-NullRHI|-RenderOffscreen'}).Count -eq 0) 'Native launch is not the exact rendered client/map/test'
        $runSwitch=if($Scenario -ceq 'Chaos'){'-SeaplaneChaosJourneyRunId='}else{'-SeaplaneJourneyRunId='}
        Assert-JourneyEvidence (${launchArgs} -ccontains ($runSwitch+$m.run_id)) 'Run ID launch binding differs'
        $index=Get-Content -LiteralPath $requiredOutputs[0] -Raw | ConvertFrom-Json
        $log=[IO.File]::ReadAllText($requiredOutputs[1]);$client=Get-Content -LiteralPath (Join-Path $saved 'result.json') -Raw | ConvertFrom-Json
        $outcome=Assert-CampaignNativeHeader $index $client $log $m $contract $saved
        if($outcome -ceq 'FAIL'){$answer.state='FAIL';$answer.value='CURRENT_FAIL';$answer.reason="Exact current native failure: $($client.failure)"}
        else {
            foreach($file in @($requiredOutputs[2],$requiredOutputs[3])){Assert-JourneyNativeLogClean ([IO.File]::ReadAllText($file))}
            if($Scenario -ceq 'Chaos'){Assert-ChaosCampaignCompletion $index $client $log $m $saved}
            else {$null=Assert-JourneyClientCompletion $index $client $log ([int]$m.native_exit_code) ([int]$m.pid) $saved -Gangway:($Scenario -ceq 'Gangway') -Unmoor:($Scenario -ceq 'Unmoor') -Taxi:($Scenario -ceq 'Taxi') -Teleport:($Scenario -ceq 'Teleport') -Recovery:($Scenario -ceq 'Recovery')}
            Assert-JourneyEvidence ($index.tests[0].warnings -eq 0) 'Native warnings require review; no current campaign PASS'
            $answer.state='PASS';$answer.value='CURRENT_PASS';$answer.reason="Current exact native $Scenario scope; no whole-journey, visual or PSVR2 acceptance"
        }
    } catch {$answer.reason="$stage`: $($_.Exception.Message)";if($stage -ceq 'freshness'){$answer.value='STALE'}}
    [pscustomobject]$answer
}
