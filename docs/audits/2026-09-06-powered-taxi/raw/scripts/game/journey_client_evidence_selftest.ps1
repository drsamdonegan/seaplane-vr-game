# Pure host negative controls only. Does not launch Unreal or manipulate windows.
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'journey_client_evidence.ps1')
$script:checks=0
function Expect-Rejection([string]$Name,[scriptblock]$Action) {
    $rejected=$false
    try { & $Action } catch { $rejected=$true }
    if (-not $rejected) { throw "Negative control was accepted: $Name" }
    $script:checks++
}
function New-CompletionFixture {
    $index=[pscustomobject]@{succeeded=1;succeededWithWarnings=0;failed=0;notRun=0;inProcess=0;tests=@(
        [pscustomobject]@{fullTestPath='SeaplaneVR.Journey.ClientBoarding';state='Success';warnings=0;errors=0;duration=7.5;entries=@()})}
    $client=[pscustomobject]@{test='SeaplaneVR.Journey.ClientBoarding';result='PASS';failure='';map='/Game/SeaplaneVR/Maps/L_JourneyClientFixture';pid=4321;wall_elapsed_s=7.4;
        whole_game_acceptance=$false;physical_keyboard_or_psvr2_proof=$false;prompt_pixel_or_headset_legibility_proof=$false;shore_navigation_or_moor_exit_loop_proof=$false;
        events=@([pscustomobject]@{event='active_flat_water_provider_zero_cm_verified'},[pscustomobject]@{event='PASS_mapped_boarding_trim_both_directions_cancel_hold_context_reset_and_rearm'})}
    $log=@'
LogAutomationController: Display: Test Completed. Result={Success} Name={ClientBoarding} Path={SeaplaneVR.Journey.ClientBoarding}
LogAutomationCommandLine: Display: **** TEST COMPLETE. EXIT CODE: 0 ****
LogAutomationController: Display: JOURNEY_CLIENT_COMPLETE result=PASS evidence=C:/fixture/saved/demo-c1
'@
    return [pscustomobject]@{index=$index;client=$client;log=$log}
}
function New-UnmoorFixture {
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
function New-TaxiFixture {
    $f=New-UnmoorFixture
    $f.index.tests[0].fullTestPath='SeaplaneVR.Journey.ClientTaxi';$f.index.tests[0].duration=80
    $f.client.test='SeaplaneVR.Journey.ClientTaxi';$f.client.wall_elapsed_s=80
    foreach ($name in @('mapped_I_engine_start_after_unmoor','actual_engine_running_mapped_throttle_and_rudder_taxi_begin',
        'runway_aligned_route_reached_mapped_engine_stop','actual_engine_off_zero_throttle_runway_water_stop',
        'PASS_mapped_powered_taxi_berth_turn_runway_alignment_engine_off_water_stop')) {
        $event=$f.client.events[8] | ConvertTo-Json -Depth 10 | ConvertFrom-Json
        $event.event=$name
        $f.client.events+=@($event)
    }
    foreach ($entry in @{taxi_progress_m=140;taxi_max_speed_mps=3.5;taxi_max_cross_track_m=1;speed_mps=0.1;heading_deg=90;aircraft_x_cm=0}.GetEnumerator()) {
        $f.client.events[-1] | Add-Member $entry.Key $entry.Value
    }
    $samples=@(for($i=0;$i -lt 150;$i++) {
        [pscustomobject]@{completed_s=10+$i*0.4;sequence=1000+$i;x_cm=8600*(1-$i/149.0);y_cm=-15600+10600*$i/149.0;z_cm=10;
            speed_mps=3.5;heading_deg=90;yaw_rate_dps=0;wet_panels=8;throttle=0.15;rudder=1;path_progress_m=$i;
            cross_track_m=0;visual_collision=$false;engine_running=$true;hit_component='None'}
    })
    $f.client | Add-Member taxi_samples $samples
    $f.log=$f.log.Replace('ClientUnmoor','ClientTaxi').Replace('JOURNEY_UNMOOR_COMPLETE','JOURNEY_TAXI_COMPLETE')
    return $f
}
function Check-Taxi($f) { Assert-JourneyClientCompletion $f.index $f.client $f.log 0 4321 'C:/fixture/saved/demo-c1' -Taxi | Out-Null }
Check-Taxi (New-TaxiFixture); $script:checks++
foreach ($case in @('no_samples','collision','clock','jump','no_power','no_steering','endpoint','missing_turn','bad_number')) {
    Expect-Rejection "taxi $case" {
        $f=New-TaxiFixture
        switch($case) {
            no_samples {$f.client.taxi_samples=@()}
            collision {$f.client.taxi_samples[50].visual_collision=$true}
            clock {$f.client.taxi_samples[50].completed_s=0}
            jump {$f.client.taxi_samples[50].x_cm=100000}
            no_power {foreach($s in $f.client.taxi_samples){$s.engine_running=$false}}
            no_steering {foreach($s in $f.client.taxi_samples){$s.rudder=0}}
            endpoint {$f.client.events[-1].aircraft_x_cm=300}
            missing_turn {$f.client.events[11].event='turn requested only'}
            bad_number {$f.client.taxi_samples[50].speed_mps='unknown'}
        }
        Check-Taxi $f
    }
}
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
function Check-Fixture($Fixture,$ExitCode=0,[int]$OwnedPid=4321) {
    Assert-JourneyClientCompletion $Fixture.index $Fixture.client $Fixture.log $ExitCode $OwnedPid 'C:/fixture/saved/demo-c1' | Out-Null
}
Check-Fixture (New-CompletionFixture); $script:checks++
$f=New-CompletionFixture; $f.index.tests[0].warnings=1; $f.index.succeeded=0; $f.index.succeededWithWarnings=1
Check-Fixture $f; $script:checks++
Expect-Rejection 'null native exit must not cast to zero' { Check-Fixture (New-CompletionFixture) $null }
Expect-Rejection 'nonzero native exit' { Check-Fixture (New-CompletionFixture) 1 }
Expect-Rejection 'string exit code' { Check-Fixture (New-CompletionFixture) '0' }
Expect-Rejection 'wrong owned PID' { Check-Fixture (New-CompletionFixture) 0 4322 }
Expect-Rejection 'missing errors' { $f=New-CompletionFixture; $f.index.tests[0].PSObject.Properties.Remove('errors'); Check-Fixture $f }
Expect-Rejection 'null errors' { $f=New-CompletionFixture; $f.index.tests[0].errors=$null; Check-Fixture $f }
Expect-Rejection 'positive errors despite Success' { $f=New-CompletionFixture; $f.index.tests[0].errors=1; Check-Fixture $f }
Expect-Rejection 'error entry despite zero count' { $f=New-CompletionFixture; $f.index.tests[0].entries=@([pscustomobject]@{event=[pscustomobject]@{type='Error';message='failure'}}); Check-Fixture $f }
Expect-Rejection 'second Automation identity' { $f=New-CompletionFixture; $f.index.tests+= $f.index.tests[0]; Check-Fixture $f }
Expect-Rejection 'substituted Automation identity' { $f=New-CompletionFixture; $f.index.tests[0].fullTestPath='SeaplaneVR.Flight.Smoke'; Check-Fixture $f }
Expect-Rejection 'test still in progress' { $f=New-CompletionFixture; $f.index.tests[0].state='InProcess'; Check-Fixture $f }
Expect-Rejection 'aggregate failed count' { $f=New-CompletionFixture; $f.index.failed=1; Check-Fixture $f }
Expect-Rejection 'missing aggregate notRun' { $f=New-CompletionFixture; $f.index.PSObject.Properties.Remove('notRun'); Check-Fixture $f }
Expect-Rejection 'unattributed warnings' { $f=New-CompletionFixture; $f.index.tests[0].warnings=1; Check-Fixture $f }
Expect-Rejection 'client actual focus failure' { $f=New-CompletionFixture; $f.client.result='FAIL'; $f.client.failure='foreground prerequisite unavailable'; Check-Fixture $f }
Expect-Rejection 'client map substituted' { $f=New-CompletionFixture; $f.client.map='/Game/SeaplaneVR/Maps/L_Island'; Check-Fixture $f }
Expect-Rejection 'client failure nonempty despite PASS' { $f=New-CompletionFixture; $f.client.failure='guard rejected'; Check-Fixture $f }
Expect-Rejection 'client watchdog exceeded' { $f=New-CompletionFixture; $f.client.wall_elapsed_s=46; Check-Fixture $f }
Expect-Rejection 'water event missing' { $f=New-CompletionFixture; $f.client.events[0].event='default object found'; Check-Fixture $f }
Expect-Rejection 'final consequence missing' { $f=New-CompletionFixture; $f.client.events[-1].event='started'; Check-Fixture $f }
Expect-Rejection 'fake whole game PASS' { $f=New-CompletionFixture; $f.client.whole_game_acceptance=$true; Check-Fixture $f }
Expect-Rejection 'native marker only without exact test' { $f=New-CompletionFixture; $f.log=$f.log -replace 'Test Completed.','Test Started.'; Check-Fixture $f }
Expect-Rejection 'missing native exit marker' { $f=New-CompletionFixture; $f.log=$f.log -replace 'TEST COMPLETE','NOT COMPLETE'; Check-Fixture $f }
Expect-Rejection 'wrong client completion directory' { $f=New-CompletionFixture; $f.log=$f.log -replace 'demo-c1','old-c1'; Check-Fixture $f }
Expect-Rejection 'native error log despite success reports' { $f=New-CompletionFixture; $f.log+="`nLogStreaming: Error: missing fixture package"; Check-Fixture $f }
Expect-Rejection 'stderr assertion despite clean main log' { Assert-JourneyNativeLogClean 'Assertion failed: false' }

$temporary=Join-Path ([IO.Path]::GetTempPath()) ('journey-evidence-control-'+[Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $temporary | Out-Null
$inputPath=Join-Path $temporary 'input.txt'
$freshPath=Join-Path $temporary 'result.json'
$previewPath=Join-Path $temporary 'teleport-preview.png'
try {
    # Synthetic bytes exercise path/freshness guards only; they are never runtime evidence.
    [IO.File]::WriteAllBytes($previewPath,[byte[]]::new(1024))
    function New-TeleportFixture {
        $f=New-CompletionFixture
        $f.index.tests[0].fullTestPath='SeaplaneVR.Journey.ClientTeleport'
        $f.client.test='SeaplaneVR.Journey.ClientTeleport'
        $f.client.map='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
        $f.client.events=@('active_flat_water_provider_zero_cm_verified',
            'valid_actual_arc_and_destination_screenshot_requested',
            'blocked_commit_refused_control_removed_and_released',
            'actual_transfer_fade_floor_and_tracking_verified',
            'held_aim_barrier_verified_actual_release_sent',
            'menu_resume_barrier_verified_actual_release',
            'fresh_aim_before_actual_focus_loss','actual_focus_loss_cancelled_teleport',
            'PASS_mapped_teleport_obstruction_fade_tracking_release_menu_and_actual_focus_stop' |
            ForEach-Object { [pscustomobject]@{event=$_} })
        $f.client | Add-Member -NotePropertyName preview_screenshot -NotePropertyValue $previewPath
        $f.log=$f.log.Replace('ClientBoarding','ClientTeleport').Replace('JOURNEY_CLIENT_COMPLETE','JOURNEY_TELEPORT_COMPLETE').Replace('C:/fixture/saved/demo-c1',$temporary)
        return $f
    }
    function Check-Teleport($f) { Assert-JourneyClientCompletion $f.index $f.client $f.log 0 4321 $temporary -Teleport | Out-Null }
    Check-Teleport (New-TeleportFixture); $script:checks++
    Expect-Rejection 'teleport missing focus consequence' { $f=New-TeleportFixture; $f.client.events[7].event='minimize requested only'; Check-Teleport $f }
    Expect-Rejection 'teleport substituted screenshot path' { $f=New-TeleportFixture; $f.client.preview_screenshot=$freshPath; Check-Teleport $f }
    Expect-Rejection 'teleport cannot satisfy boarding scenario' { Check-Fixture (New-TeleportFixture) }
    Expect-Rejection 'ambiguous client scenario' { $f=New-TeleportFixture; Assert-JourneyClientCompletion $f.index $f.client $f.log 0 4321 $temporary -Teleport -Gangway }
    Remove-Item -LiteralPath $previewPath
    Expect-Rejection 'teleport missing native screenshot' { Check-Teleport (New-TeleportFixture) }
    $shorePath=Join-Path $temporary 'recovered-shore.png'
    [IO.File]::WriteAllBytes($shorePath,[byte[]]::new(1024))
    function New-RecoveryFixture {
        $f=New-CompletionFixture
        $f.index.tests[0].fullTestPath='SeaplaneVR.Journey.ClientRecovery'
        $f.client.test='SeaplaneVR.Journey.ClientRecovery'
        $f.client.map='/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture'
        $f.client.events=@('active_flat_water_provider_zero_cm_verified',
            'blocked_recovery_refused_obstacle_removed_and_Reset_released',
            'actual_inverted_distant_moving_body_injected_under_fade',
            'three_returns_complete_resume_for_capture','native_recovered_shore_screenshot_requested',
            'actual_focus_loss_holds_recovery_for_explicit_confirmation' |
            ForEach-Object { [pscustomobject]@{event=$_} })
        $f.client.events += [pscustomobject]@{event='actual_berth_obstruction_refused_and_removed'}
        foreach ($count in 1..3) { $f.client.events += [pscustomobject]@{
            event='actual_recovery_complete_rig_shore_neutral_generation_and_mooring_verified'; recoveries=$count } }
        $f.client.events += [pscustomobject]@{event='PASS_mapped_recovery_obstruction_capsize_three_returns_release_and_actual_focus_hold'}
        $f.client | Add-Member -NotePropertyName shore_screenshot -NotePropertyValue $shorePath
        $f.client | Add-Member -NotePropertyName automatic_hazard_detection_proof -NotePropertyValue $false
        $f.client | Add-Member -NotePropertyName focus_restore_proof -NotePropertyValue $false
        $f.log=$f.log.Replace('ClientBoarding','ClientRecovery').Replace('JOURNEY_CLIENT_COMPLETE','JOURNEY_RECOVERY_COMPLETE').Replace('C:/fixture/saved/demo-c1',$temporary)
        return $f
    }
    function Check-Recovery($f) { Assert-JourneyClientCompletion $f.index $f.client $f.log 0 4321 $temporary -Recovery | Out-Null }
    Check-Recovery (New-RecoveryFixture); $script:checks++
    Expect-Rejection 'recovery missing focus consequence' { $f=New-RecoveryFixture; $f.client.events[5].event='minimize requested only'; Check-Recovery $f }
    Expect-Rejection 'recovery repeated completion count' { $f=New-RecoveryFixture; $f.client.events[8].recoveries=1; Check-Recovery $f }
    Expect-Rejection 'recovery missing berth obstruction control' { $f=New-RecoveryFixture; $f.client.events[6].event='query assigned'; Check-Recovery $f }
    Expect-Rejection 'recovery substituted screenshot' { $f=New-RecoveryFixture; $f.client.shore_screenshot=$freshPath; Check-Recovery $f }
    Expect-Rejection 'recovery claims automatic crash detection' { $f=New-RecoveryFixture; $f.client.automatic_hazard_detection_proof=$true; Check-Recovery $f }
    Expect-Rejection 'recovery claims focus restoration' { $f=New-RecoveryFixture; $f.client.focus_restore_proof=$true; Check-Recovery $f }
    Expect-Rejection 'recovery cannot pass another campaign' { $f=New-RecoveryFixture; Check-Teleport $f }
    Remove-Item -LiteralPath $shorePath
    Expect-Rejection 'recovery screenshot missing' { Check-Recovery (New-RecoveryFixture) }
    Set-Content -LiteralPath $inputPath -Value 'frozen source' -Encoding UTF8
    $row=Get-JourneyFileRow $inputPath
    Assert-JourneyFileCurrent $row; $script:checks++
    Set-Content -LiteralPath $inputPath -Value 'mutated source' -Encoding UTF8
    Expect-Rejection 'source bytes changed' { Assert-JourneyFileCurrent $row }
    Remove-Item -LiteralPath $inputPath
    Expect-Rejection 'source disappeared' { Assert-JourneyFileCurrent $row }
    $started=[DateTime]::UtcNow.AddSeconds(-2); $completed=[DateTime]::UtcNow.AddSeconds(2)
    Set-Content -LiteralPath $freshPath -Value '{}' -Encoding UTF8
    Assert-JourneyFileFresh $freshPath $started $completed; $script:checks++
    (Get-Item -LiteralPath $freshPath).LastWriteTimeUtc=$started.AddSeconds(-1)
    Expect-Rejection 'stale result' { Assert-JourneyFileFresh $freshPath $started $completed }
    (Get-Item -LiteralPath $freshPath).LastWriteTimeUtc=$completed.AddSeconds(3)
    Expect-Rejection 'future result' { Assert-JourneyFileFresh $freshPath $started $completed }
} finally {
    foreach ($path in @($inputPath,$freshPath,$previewPath,(Join-Path $temporary 'recovered-shore.png'))) { if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path } }
    Remove-Item -LiteralPath $temporary
}
foreach ($name in @('run_journey_client.ps1','journey_client_evidence.ps1','journey_client_evidence_selftest.ps1')) {
    $tokens=$null; $parseErrors=$null
    $null=[System.Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot $name),[ref]$tokens,[ref]$parseErrors)
    Assert-JourneyEvidence ($parseErrors.Count -eq 0) "PowerShell syntax errors in $name"
    $script:checks++
}
# Exercise real Windows native handle/exit retention with tiny non-engine children.
foreach ($expectedExit in @(0,7)) {
    $child=$null
    try {
        $child=Start-Process -FilePath $env:ComSpec -ArgumentList @('/d','/c',"exit $expectedExit") -PassThru -WindowStyle Hidden
        $retainedHandle=$child.Handle
        Assert-JourneyEvidence ($child.WaitForExit(5000)) 'Native exit control timed out'
        $child.WaitForExit(); $child.Refresh()
        Assert-JourneyEvidence ($child.HasExited -and $null -ne $child.ExitCode -and [int]$child.ExitCode -eq $expectedExit) 'Native retained handle did not preserve actual exit'
        $script:checks++
    } finally {
        if ($null -ne $child) {
            if (-not $child.HasExited) { $child.Kill(); $null=$child.WaitForExit(5000) }
            $child.Dispose()
        }
    }
}
Write-Output "PASS $script:checks host controls, including native exits 0/7; no Unreal process was launched."
