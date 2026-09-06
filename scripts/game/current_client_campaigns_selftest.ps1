# Synthetic host fixtures only; no native game acceptance and no engine launch.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'current_client_campaigns.ps1')
$script:checks=0;$script:proofAllowed=$true
# Only this isolated test scope substitutes the compiler validator. Production has no bypass.
function Assert-CampaignCompiledProvenance([string]$Root,[string]$Receipt,[string]$ExpectedSha,[string]$LaunchUtc) {
    Assert-JourneyEvidence $script:proofAllowed 'Synthetic compiled-proof rejection control'
}
$tokens=$null;$parseErrors=$null
$ast=[Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'journey_client_evidence_selftest.ps1'),[ref]$tokens,[ref]$parseErrors)
foreach($name in @('New-CompletionFixture','New-TeleportFixture','New-RecoveryFixture','New-UnmoorFixture','New-TaxiFixture')) {
    $nodes=@($ast.FindAll({param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name},$true))
    Assert-JourneyEvidence ($nodes.Count -eq 1) "Missing fixture factory $name"
    . ([scriptblock]::Create($nodes[0].Extent.Text))
}
$tempRoot=Join-Path ([IO.Path]::GetTempPath()) ('seaplane-campaign-reader-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tempRoot | Out-Null

function Write-ControlFile([string]$Path,[string]$Text='synthetic fixture') {
    New-Item -ItemType Directory -Path (Split-Path -Parent $Path) -Force | Out-Null
    [IO.File]::WriteAllText($Path,$Text,[Text.UTF8Encoding]::new($false))
}
function Write-ControlJson([string]$Path,$Value){Write-ControlFile $Path ($Value | ConvertTo-Json -Depth 20)}
function Refresh-Control($Fixture) {
    $Fixture.manifest.completed_utc=[DateTime]::UtcNow.ToString('o')
    Write-ControlJson $Fixture.path $Fixture.manifest
    $Fixture.selection.sha256=(Get-JourneyFileRow $Fixture.path).sha256
}
function Refresh-ControlOutput($Fixture,[string]$Path,$Value) {
    if($Value -is [string]){Write-ControlFile $Path $Value}else{Write-ControlJson $Path $Value}
    $Fixture.manifest.outputs=@($Fixture.manifest.outputs | Where-Object {$_.path -ine $Path})+@(Get-JourneyFileRow $Path)
    Refresh-Control $Fixture
}
function New-ReaderFixture([string]$Scenario) {
    $root=Join-Path $tempRoot ([Guid]::NewGuid().ToString('N'));$projectDir=Join-Path $root 'unreal/SeaplaneVR'
    $contract=Get-CampaignContract $Scenario;$campaign='host-'+$Scenario.ToLowerInvariant();$runId="$campaign-c1"
    $run=Join-Path $root "gates/journey-client/$campaign/cycle-1";$saved=Join-Path $projectDir "Saved/Automation/$($contract.saved)/$runId"
    $project=Join-Path $projectDir 'SeaplaneVR.uproject';$engine=Join-Path $root 'engine';$editor=Join-Path $engine 'Binaries/Win64/UnrealEditor.exe'
    $mapFile=Join-Path $projectDir ('Content/'+$contract.map.Substring(6)+'.umap')
    $files=@($project,$editor,$mapFile,(Join-Path $projectDir 'Source/Runtime.cpp'),(Join-Path $projectDir 'Config/DefaultEngine.ini'),
        (Join-Path $projectDir 'Plugins/SeaplaneVRGauntlet/Source/Control.cpp'),(Join-Path $root 'scripts/game/journey_client_evidence.ps1'),
        (Join-Path $root ('scripts/game/'+$contract.launcher)))
    foreach($name in @('UnrealEditor-SeaplaneVR.dll','UnrealEditor-SeaplaneVRTests.dll','UnrealEditor-SeaplaneVROpenXRDiagnostics.dll','UnrealEditor.modules','SeaplaneVREditor.target')){$files+=Join-Path $projectDir "Binaries/Win64/$name"}
    foreach($folder in @('Aircraft/S21_L1','Aircraft/Journey','Fixtures/Journey','Input/Journey')){$files+=Join-Path $projectDir "Content/SeaplaneVR/$folder/Control.uasset"}
    $dataFile=Join-Path $projectDir 'Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset';$files+=$dataFile
    $production=Join-Path $projectDir 'Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';$files+=$production
    foreach($file in @($files | Sort-Object -Unique)){Write-ControlFile $file}
    Write-ControlJson (Join-Path $root 'scripts/game/env.json') ([pscustomobject]@{ue=$engine;python='python'})
    $proof=Join-Path $root 'gates/test_build_provenance.json';Write-ControlJson $proof ([pscustomobject]@{generated_utc=[DateTime]::UtcNow.AddMinutes(-5).ToString('o')});$files+=$proof
    $scene=Join-Path $root 'gates/mcp/fixture/result.json'
    $schemas=@{Gangway='journey-gangway-fixture-v1';Unmoor='journey-gangway-fixture-v1';Taxi='journey-gangway-fixture-v1';Teleport='journey-teleport-assets-v1';Recovery='journey-recovery-scene-v1';Boarding='journey-client-fixture-v2';Chaos='unused'}
    $fixture=[ordered]@{schema=$schemas[$Scenario];result='VERIFIED';mode='AUDIT';map=$contract.map;pid=1234;protected_unchanged=$true;mutation_started=$false;
        input_sha256=[pscustomobject]@{};packages=[pscustomobject]@{};map_sha256=(Get-JourneyFileRow $mapFile).sha256;production_sha256=(Get-JourneyFileRow $production).sha256}
    if($Scenario -ceq 'Boarding'){$fixture.result='PASS';$fixture.ok=$true;$fixture.idempotent_noop=$true;$fixture.data_sha256=(Get-JourneyFileRow $dataFile).sha256;$fixture.derived_profile=[pscustomobject]@{frozen_files=[pscustomobject]@{};frozen_assets=[pscustomobject]@{}}}
    if($Scenario -ceq 'Recovery'){$fixture.map_sha256=[pscustomobject]@{$contract.map=(Get-JourneyFileRow $mapFile).sha256}}
    Write-ControlJson $scene $fixture;$files+=$scene
    $temporary=$saved;$previewPath=Join-Path $saved 'teleport-preview.png';$shorePath=Join-Path $saved 'recovered-shore.png'
    $native=switch($Scenario){Teleport{New-TeleportFixture} Recovery{New-RecoveryFixture} Unmoor{New-UnmoorFixture} Taxi{New-TaxiFixture} default{New-CompletionFixture}}
    if($Scenario -ceq 'Gangway') {
        $native.index.tests[0].fullTestPath=$contract.identity;$native.client.test=$contract.identity;$native.client.map=$contract.map
        $native.client.events=@('active_flat_water_provider_zero_cm_verified','actual_six_part_BOARD_mechanism_and_mapping_ready','obstruction_refusal_verified_owned_control_removed',
            'actual_focus_loss_suspended_owner_stopped_mechanism_observed','PASS_real_obstruction_refusal_raise_and_actual_focus_stop_moored; window_not_restored' | ForEach-Object {[pscustomobject]@{event=$_}})
    }
    $marker=@{Boarding='JOURNEY_CLIENT_COMPLETE';Gangway='JOURNEY_GANGWAY_COMPLETE';Unmoor='JOURNEY_UNMOOR_COMPLETE';Taxi='JOURNEY_TAXI_COMPLETE';Teleport='JOURNEY_TELEPORT_COMPLETE';Recovery='JOURNEY_RECOVERY_COMPLETE';Chaos='CHAOS_JOURNEY_COMPLETE'}[$Scenario]
    if($Scenario -ceq 'Chaos') {
        $native.index.tests[0].fullTestPath=$contract.identity
        $native.client=[pscustomobject]@{test=$contract.identity;run_id=$runId;pid=4321;result='PASS';failure='';whole_game_acceptance=$false;
            aircraft_class='/Script/SeaplaneVR.SeaplaneAircraft';body_class='/Script/SeaplaneVR.SeaplaneAircraftBodyComponent';physics_body_detached=$true;canonical_flight_smoke_unchanged=$true;
            aircraft_data_asset='/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft';mass_properties_valid=$true;mass_properties_version=1;body_mass_kg=1400;
            max_engine_rpm=1900;observed_engine_fuel_limited=$false;observed_engine_overspeed=$false;
            target_reached_s=35;circuit_completed_s=110;engine_cut_s=110;stable_landing_s=160;simulation_elapsed_s=160;wall_elapsed_s=100;
            max_speed_mps=50;max_altitude_m=120;min_altitude_m=0;max_pitch_deg=12;circuit_degrees=360;observed_completed_records=1000;last_callback_sequence=1001;max_physics_step_s=0.005}
    }
    $native.log="LogRHI: RHI D3D11 with Feature Level SM5 is supported and will be used.`nLogAutomationController: Display: Test Completed. Result={Success} Name={Control} Path={$($contract.identity)}`nLogAutomationCommandLine: Display: **** TEST COMPLETE. EXIT CODE: 0 ****`n$marker result=PASS evidence=$saved`n"
    $outputPaths=@((Join-Path $run 'report/index.json'),(Join-Path $run 'unreal.log'),(Join-Path $run 'stdout.log'),(Join-Path $run 'stderr.log'),(Join-Path $saved 'result.json'))
    Write-ControlJson $outputPaths[0] $native.index;Write-ControlFile $outputPaths[1] $native.log;Write-ControlFile $outputPaths[2] '';Write-ControlFile $outputPaths[3] '';Write-ControlJson $outputPaths[4] $native.client
    if($Scenario -ceq 'Teleport'){$outputPaths+=$previewPath;Write-ControlFile $previewPath ('synthetic PNG control '*100)}
    if($Scenario -ceq 'Recovery'){$outputPaths+=$shorePath;Write-ControlFile $shorePath ('synthetic PNG control '*100)}
    if($Scenario -ceq 'Chaos'){$trajectory=Join-Path $saved 'trajectory.csv';$outputPaths+=$trajectory;Write-ControlFile $trajectory ('synthetic trajectory '*100)}
    $runSwitch=if($Scenario -ceq 'Chaos'){'-SeaplaneChaosJourneyRunId='}else{'-SeaplaneJourneyRunId='}
    $m=[pscustomobject]@{schema='journey-client-launch-v1';campaign=$campaign;cycle=1;run_id=$runId;test=$contract.identity;scenario=$Scenario;result='PASS';
        project=$project;working_directory=$projectDir;fixture_audit=$scene;pid=4321;native_exit_code=0;process_started=$true;inputs_unchanged=$true;redirects_drained=$true;
        process_still_running=$false;timed_out=$false;acceptance_eligible=$false;finalization_errors=@();
        launch_utc=[DateTime]::UtcNow.AddSeconds(-20).ToString('o');native_start_utc=[DateTime]::UtcNow.AddSeconds(-19).ToString('o');native_end_utc=[DateTime]::UtcNow.AddSeconds(-1).ToString('o');completed_utc=[DateTime]::UtcNow.ToString('o');
        inputs=@($files | Sort-Object -Unique | ForEach-Object {Get-JourneyFileRow $_});outputs=@($outputPaths | ForEach-Object {Get-JourneyFileRow $_});executable=$editor;
        arguments=@($project,($contract.map+'?game='+$contract.game_mode),'-game','-NoHMD','-windowed',"-ExecCmds=Automation RunTests $($contract.identity);Quit",('-ReportExportPath='+(Join-Path $run 'report')),('-abslog='+(Join-Path $run 'unreal.log')),($runSwitch+$runId))}
    $path=Join-Path $run 'manifest.json';$selection=[pscustomobject]@{path=$path;sha256=''}
    $f=[pscustomobject]@{root=$root;project=$projectDir;path=$path;selection=$selection;manifest=$m;native=$native;outputs=$outputPaths;scene=$scene;saved=$saved;proof=$proof}
    Refresh-Control $f
    $f
}

try {
    foreach($scenario in @('Boarding','Gangway','Teleport','Recovery','Chaos','Unmoor','Taxi')) {
        $f=New-ReaderFixture $scenario;$answer=Read-CurrentClientCampaign $f.root $scenario $f.selection
        Assert-JourneyEvidence ($answer.state -ceq 'PASS') "$scenario positive control: $($answer.reason)";$script:checks++
    }
    $cases=@('hash','source_changed','source_added','missing_binding','duplicate_binding','string_exit','wrong_pid','cycle_four','null_rhi','missing_rhi','wrong_map','hidden_error','missing_screenshot','output_changed','whole_game','no_timezone','inputs_changed','compiled_stale','retained_wrong','scene_false','native_failure')
    foreach($case in $cases) {
        $f=New-ReaderFixture Recovery
        switch($case) {
            hash {$f.selection.sha256='0'*64}
            source_changed {Write-ControlFile (Join-Path $f.project 'Source/Runtime.cpp') 'changed'}
            source_added {Write-ControlFile (Join-Path $f.project 'Source/New.cpp') 'new'}
            missing_binding {$f.manifest.inputs=@($f.manifest.inputs | Select-Object -Skip 1);Refresh-Control $f}
            duplicate_binding {$f.manifest.inputs+= $f.manifest.inputs[0];Refresh-Control $f}
            string_exit {$f.manifest.native_exit_code='0';Refresh-Control $f}
            wrong_pid {$f.manifest.pid=12345;Refresh-Control $f}
            cycle_four {$f.manifest.cycle=4;Refresh-Control $f}
            null_rhi {$f.manifest.arguments+='-NullRHI';Refresh-Control $f}
            missing_rhi {Refresh-ControlOutput $f $f.outputs[1] ($f.native.log -replace 'LogRHI:.*used\.','')}
            wrong_map {$f.native.client.map='/Game/SeaplaneVR/Maps/L_Island';Refresh-ControlOutput $f $f.outputs[4] $f.native.client}
            hidden_error {$f.native.index.tests[0].entries=@([pscustomobject]@{event=[pscustomobject]@{type='Error';message='hidden native error'}});Refresh-ControlOutput $f $f.outputs[0] $f.native.index}
            missing_screenshot {Remove-Item -LiteralPath (Join-Path $f.saved 'recovered-shore.png')}
            output_changed {Write-ControlFile $f.outputs[1] 'changed log'}
            whole_game {$f.native.client.whole_game_acceptance=$true;Refresh-ControlOutput $f $f.outputs[4] $f.native.client}
            no_timezone {$f.manifest.launch_utc='2026-09-06T01:00:00';Refresh-Control $f}
            inputs_changed {$f.manifest.inputs_unchanged=$false;Refresh-Control $f}
            compiled_stale {$script:proofAllowed=$false}
            retained_wrong {$wrong=Join-Path $f.root 'wrong-proof.json';Write-ControlFile $wrong '{}';$f.selection | Add-Member retained_build_provenance $wrong}
            scene_false {$s=Get-Content $f.scene -Raw | ConvertFrom-Json;$s.protected_unchanged='true';Write-ControlJson $f.scene $s;$f.manifest.inputs=@($f.manifest.inputs|Where-Object {$_.path -ine $f.scene})+@(Get-JourneyFileRow $f.scene);Refresh-Control $f}
            native_failure {
                $f.manifest.result='FAIL';$f.manifest.native_exit_code=255;$f.native.client.result='FAIL';$f.native.client.failure='native control refusal';$f.native.index.succeeded=0;$f.native.index.failed=1;$f.native.index.tests[0].state='Fail';$f.native.index.tests[0].errors=1
                Refresh-ControlOutput $f $f.outputs[0] $f.native.index;Refresh-ControlOutput $f $f.outputs[4] $f.native.client
                Refresh-ControlOutput $f $f.outputs[1] ($f.native.log.Replace('Result={Success}','Result={Fail}').Replace('result=PASS','result=FAIL').Replace('EXIT CODE: 0','EXIT CODE: 255'))
            }
        }
        $answer=Read-CurrentClientCampaign $f.root Recovery $f.selection;$script:proofAllowed=$true
        Assert-JourneyEvidence ($answer.state -cne 'PASS') "Incorrect acceptance: $case"
        if($case -ceq 'native_failure'){Assert-JourneyEvidence ($answer.state -ceq 'FAIL' -and $answer.value -ceq 'CURRENT_FAIL') "Native failure lost: $($answer.reason)"}
        $script:checks++;Write-Output "PASS $case"
    }
    foreach($case in @('data_absent','data_substituted','mass_invalid','mass_version','mass_nonfinite','mass_zero','rpm_string','rpm_negative','fuel_limit','overspeed','data_unbound')) {
        $f=New-ReaderFixture Chaos
        switch($case) {
            data_absent {$f.native.client.PSObject.Properties.Remove('aircraft_data_asset')}
            data_substituted {$f.native.client.aircraft_data_asset='/Script/SourceDefaults'}
            mass_invalid {$f.native.client.mass_properties_valid=$false}
            mass_version {$f.native.client.mass_properties_version=0}
            mass_nonfinite {$f.native.client.body_mass_kg=[double]::NaN}
            mass_zero {$f.native.client.body_mass_kg=0}
            rpm_string {$f.native.client.max_engine_rpm='1900'}
            rpm_negative {$f.native.client.max_engine_rpm=-1}
            fuel_limit {$f.native.client.observed_engine_fuel_limited=$true}
            overspeed {$f.native.client.observed_engine_overspeed=$true}
            data_unbound {$f.manifest.inputs=@($f.manifest.inputs | Where-Object {$_.path -notlike '*DA_JourneyFixtureAircraft.uasset'})}
        }
        Refresh-ControlOutput $f $f.outputs[4] $f.native.client
        $answer=Read-CurrentClientCampaign $f.root Chaos $f.selection
        Assert-JourneyEvidence ($answer.state -cne 'PASS') "Incorrect Chaos acceptance: $case"
        $script:checks++;Write-Output "PASS Chaos $case"
    }
    $utc=Convert-CampaignUtc '2026-09-06T01:12:04Z';$typed=Convert-CampaignUtc ([DateTime]::SpecifyKind([DateTime]'2026-09-06T01:12:04',[DateTimeKind]::Utc))
    Assert-JourneyEvidence ($utc -eq $typed -and (Convert-CampaignUtc '2026-09-06T11:12:04+10:00') -eq $utc) 'UTC/string/typed/offset parsing differs';$script:checks++
    Write-Output "CURRENT_CAMPAIGN_HOST_PASS checks=$script:checks engines_started=0 synthetic_only=true"
} finally {
    $absolute=[IO.Path]::GetFullPath($tempRoot);$allowed=[IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')+'\'
    if(-not $absolute.StartsWith($allowed,[StringComparison]::OrdinalIgnoreCase) -or (Split-Path -Leaf $absolute) -notlike 'seaplane-campaign-reader-*'){throw 'Unsafe temporary cleanup target'}
    Remove-Item -LiteralPath $absolute -Recurse -Force
}
