from pathlib import Path
import json
def edit(path, pairs):
    p=Path(path);s=p.read_text()
    for a,b in pairs:
        assert a in s,(path,a)
        s=s.replace(a,b)
    p.write_text(s,encoding='utf-8',newline='')
edit('scripts/game/run_journey_client.ps1',[
    ("'Boarding','Gangway','Teleport','Recovery'", "'Boarding','Gangway','Teleport','Recovery','Unmoor'"),
    ("$Scenario -eq 'Gangway'", "$Scenario -in @('Gangway','Unmoor')"),
    ("@('Gangway','Teleport','Recovery')", "@('Gangway','Teleport','Recovery','Unmoor')"),
    ("-Gangway:($Scenario -in @('Gangway','Unmoor'))", "-Gangway:($Scenario -eq 'Gangway') -Unmoor:($Scenario -eq 'Unmoor')")])
edit('scripts/game/current_client_campaigns.ps1',[
    ("Gangway='L_JourneyGangwayFixture';", "Gangway='L_JourneyGangwayFixture';Unmoor='L_JourneyGangwayFixture';"),
    ("Gangway='journey-gangway-fixture-v1';", "Gangway='journey-gangway-fixture-v1';Unmoor='journey-gangway-fixture-v1';"),
    ("$Contract.scenario -ceq 'Gangway'", "$Contract.scenario -cin @('Gangway','Unmoor')"),
    ("-Gangway:($Scenario -ceq 'Gangway')", "-Gangway:($Scenario -ceq 'Gangway') -Unmoor:($Scenario -ceq 'Unmoor')")])
edit('scripts/game/journey_client_evidence.ps1',[
    ('[switch]$Gangway, [switch]$Teleport, [switch]$Recovery)', '[switch]$Gangway, [switch]$Teleport, [switch]$Recovery, [switch]$Unmoor)'),
    ('+[int][bool]$Recovery) -le 1)', '+[int][bool]$Recovery+[int][bool]$Unmoor) -le 1)'),
    ('    if ($Teleport) {\n        $identity', '''    if ($Unmoor) {
        $identity = 'SeaplaneVR.Journey.ClientUnmoor'
        $map = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
        $durationLimit = 60
        $terminalEvent = 'PASS_full_STOW_mapped_fixture_unmoor_hold_release_and_neutral_physics'
        $completionMarker = 'JOURNEY_UNMOOR_COMPLETE'
    }
    if ($Teleport) {
        $identity'''),
    ('    if ($Teleport) {\n        foreach ($required', '''    if ($Unmoor) {
        $ordered=@('actual_six_part_BOARD_mechanism_and_mapping_ready',
            'fresh_mapped_full_stow_press','actual_ninety_degree_STOW_all_ten_poses_clear_and_moored',
            'fresh_mapped_M_release_press_after_full_STOW','actual_fixture_constraint_released_observed',
            'held_M_no_recapture_new_epoch_completed_neutral_reset','mapped_M_release_after_observed_unmoor',$terminalEvent)
        $previous=-1
        foreach($event in $ordered) {
            $matches=@(for($i=0;$i -lt $events.Count;$i++){if($events[$i].event -ceq $event){$i}})
            Assert-JourneyEvidence ($matches.Count -eq 1 -and $matches[0] -gt $previous) "Missing/duplicate/out-of-order unmoor consequence: $event"
            $previous=$matches[0]
        }
        $stow=@($events | Where-Object event -CEQ 'actual_ninety_degree_STOW_all_ten_poses_clear_and_moored')[0]
        Assert-JourneyEvidence ($stow.gangway_state -eq 2 -and $stow.mooring_constraint_valid -is [bool] -and $stow.mooring_constraint_valid -and
            @($stow.six_scene_four_native_poses).Count -eq 10) 'Full STOW/native pose proof missing'
        $last=$events[-1]
        foreach($field in @('controls_ready','actual_client_focus','fixture_release_observed')) {
            Assert-JourneyEvidence ($last.$field -is [bool] -and $last.$field) "Missing native unmoor consequence: $field"
        }
        foreach($field in @('mooring_constraint_valid','engine_running','m_raw_down')) {
            Assert-JourneyEvidence ($last.$field -is [bool] -and -not $last.$field) "Invalid unmoor terminal condition: $field"
        }
        Assert-JourneyEvidence ($last.epoch -gt $last.pre_release_epoch -and $last.pre_release_epoch -gt 0 -and
            $last.released_completed_frames -ge 6 -and $last.gangway_state -eq 2 -and [Math]::Abs($last.throttle) -le 0.001) 'Unmoor completed reset/physics/neutral scope failed'
    }
    if ($Teleport) {
        foreach ($required''')])
for filename in ('required_client_campaigns.json','client_campaign_evidence.json'):
    p=Path('scripts/game')/filename;obj=json.loads(p.read_text())
    assert len(obj['campaigns'])==5
    row={'name':'SeaplaneVR.Journey.ClientUnmoor'}
    if filename.startswith('required'):
        row.update(context='client',key='journey_client_unmoor',contract='Rendered flat gangway fixture: mapped boarding, full ninety-degree STOW with all six scene/four native collision poses, actual fixed-fixture mooring release through M, held/released edge barrier, continuing completed neutral physics. Fresh separate-process scene audit required. No compliant production tether, taxi, full route, Sense or visual acceptance.')
    else: row['receipt']=None
    obj['campaigns'].append(row)
    p.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8',newline='')
edit('scripts/game/run_gates.ps1',[
    ("@('SeaplaneVR.Journey.ClientRecovery', 'journey_client_recovery')", "@('SeaplaneVR.Journey.ClientRecovery', 'journey_client_recovery'),\n        @('SeaplaneVR.Journey.ClientUnmoor', 'journey_client_unmoor')"),
    ('@($catalogue.campaigns).Count -ne 5','@($catalogue.campaigns).Count -ne 6'),
    ('@($selection.campaigns).Count -ne 5','@($selection.campaigns).Count -ne 6'),
    ("@('Teleport','Chaos','Boarding','Gangway','Recovery')", "@('Teleport','Chaos','Boarding','Gangway','Recovery','Unmoor')"),
    ('$current -eq 5','$current -eq 6'),('$current/5','$current/6'),('5/5 current campaigns','6/6 current campaigns'),('$passed/5','$passed/6'),
    ('All 35 identities','All 36 identities'),('these 5 campaigns','these 6 campaigns'),
    ('separate_required_current_client_campaigns -ne 5','separate_required_current_client_campaigns -ne 6'),
    ('five additional required current client campaigns','six additional required current client campaigns')])
edit('scripts/game/test_coverage.py', [('35-test coverage','36-test coverage'),('"separate_required_current_client_campaigns": 5','"separate_required_current_client_campaigns": 6'),('separate_required_current_client_campaigns=5','separate_required_current_client_campaigns=6')])
edit('scripts/game/client_campaign_gate_selftest.ps1',[
    ("'TEST.SeaplaneVR.Journey.ClientRecovery', 'TEST.journey_coverage'", "'TEST.SeaplaneVR.Journey.ClientRecovery', 'TEST.SeaplaneVR.Journey.ClientUnmoor', 'TEST.journey_coverage'"),
    ('@($Rows).Count -ne 6','@($Rows).Count -ne 7'),('$Rows[0..4]','$Rows[0..5]'),('$Rows[5]','$Rows[6]'),('$rows[0..4]','$rows[0..5]'),('0/5 current campaigns','0/6 current campaigns'),
    ("foreach($entry in $data.campaigns){$entry.receipt.sha256='0'*64}","foreach($entry in $data.campaigns){if($entry.receipt){$entry.receipt.sha256='0'*64}}")])
