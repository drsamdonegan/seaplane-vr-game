from pathlib import Path
p=Path('scripts/game/journey_client_evidence_selftest.ps1');s=p.read_text()
insert='''function New-UnmoorFixture {
    $f=New-CompletionFixture
    $f.index.tests[0].fullTestPath='SeaplaneVR.Journey.ClientUnmoor'
    $f.client.test='SeaplaneVR.Journey.ClientUnmoor'
    $f.client.map='/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
    $f.client.events=@('active_flat_water_provider_zero_cm_verified',
        'actual_six_part_BOARD_mechanism_and_mapping_ready','fresh_mapped_full_stow_press',
        'actual_ninety_degree_STOW_all_ten_poses_clear_and_moored','fresh_mapped_M_release_press_after_full_STOW',
        'actual_fixture_constraint_released_observed','held_M_no_recapture_new_epoch_completed_neutral_reset',
        'mapped_M_release_after_observed_unmoor','PASS_full_STOW_mapped_fixture_unmoor_hold_release_and_neutral_physics' |
        ForEach-Object {[pscustomobject]@{event=$_}})
    $f.client.events[3] | Add-Member gangway_state 2
    $f.client.events[3] | Add-Member mooring_constraint_valid $true
    $f.client.events[3] | Add-Member six_scene_four_native_poses @(1..10)
    foreach($entry in @{controls_ready=$true;actual_client_focus=$true;fixture_release_observed=$true;mooring_constraint_valid=$false;
        engine_running=$false;m_raw_down=$false;epoch=5;pre_release_epoch=4;released_completed_frames=60;gangway_state=2;throttle=0}.GetEnumerator()) {
        $f.client.events[-1] | Add-Member $entry.Key $entry.Value
    }
    $f.log=$f.log.Replace('ClientBoarding','ClientUnmoor').Replace('JOURNEY_CLIENT_COMPLETE','JOURNEY_UNMOOR_COMPLETE')
    return $f
}
function Check-Unmoor($f) { Assert-JourneyClientCompletion $f.index $f.client $f.log 0 4321 'C:/fixture/saved/demo-c1' -Unmoor | Out-Null }
Check-Unmoor (New-UnmoorFixture); $script:checks++
foreach($case in @('partial_pose','still_moored','stale_epoch','missing_completion','held_M','engine_on','event_missing','event_duplicate','reordered')) {
    Expect-Rejection "unmoor $case" {
        $f=New-UnmoorFixture
        switch($case) {
            partial_pose {$f.client.events[3].six_scene_four_native_poses=@(1..9)}
            still_moored {$f.client.events[-1].mooring_constraint_valid=$true}
            stale_epoch {$f.client.events[-1].epoch=4}
            missing_completion {$f.client.events[-1].released_completed_frames=0}
            held_M {$f.client.events[-1].m_raw_down=$true}
            engine_on {$f.client.events[-1].engine_running=$true}
            event_missing {$f.client.events[5].event='release requested only'}
            event_duplicate {$f.client.events=@($f.client.events[0..7]) + @($f.client.events[5],$f.client.events[8])}
            reordered {$swap=$f.client.events[4];$f.client.events[4]=$f.client.events[5];$f.client.events[5]=$swap}
        }
        Check-Unmoor $f
    }
}
'''
anchor='function Check-Fixture('
assert s.count(anchor)==1
s=s.replace(anchor,insert+anchor)
p.write_text(s,encoding='utf-8',newline='')
p=Path('scripts/game/current_client_campaigns_selftest.ps1');s=p.read_text()
for a,b in [
    ("'New-RecoveryFixture')", "'New-RecoveryFixture','New-UnmoorFixture')"),
    ("Gangway='journey-gangway-fixture-v1';", "Gangway='journey-gangway-fixture-v1';Unmoor='journey-gangway-fixture-v1';"),
    ("Recovery{New-RecoveryFixture} default", "Recovery{New-RecoveryFixture} Unmoor{New-UnmoorFixture} default"),
    ("Gangway='JOURNEY_GANGWAY_COMPLETE';", "Gangway='JOURNEY_GANGWAY_COMPLETE';Unmoor='JOURNEY_UNMOOR_COMPLETE';"),
    ("'Boarding','Gangway','Teleport','Recovery','Chaos'", "'Boarding','Gangway','Teleport','Recovery','Chaos','Unmoor'")]:
    assert a in s,a
    s=s.replace(a,b)
p.write_text(s,encoding='utf-8',newline='')
