# Pure host evidence checks. No process launch, focus manipulation or engine calls.
Set-StrictMode -Version Latest

function Assert-JourneyEvidence($Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
}

function Assert-JourneyFields($Value, [string[]]$Names) {
    foreach ($name in $Names) {
        Assert-JourneyEvidence ($null -ne $Value -and @($Value.PSObject.Properties.Name) -ccontains $name -and $null -ne $Value.$name) "Missing/null evidence field: $name"
    }
}

function Get-JourneyFileRow([string]$Path) {
    $item = Get-Item -LiteralPath $Path -ErrorAction Stop
    Assert-JourneyEvidence (-not $item.PSIsContainer) "Expected file: $Path"
    [pscustomobject]@{ path=$item.FullName; bytes=[int64]$item.Length; sha256=(Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash.ToLowerInvariant() }
}

function Start-JourneyOwnedProcess([string]$Executable, [string]$Arguments, [string]$WorkingDirectory,
        [string]$Stdout, [string]$Stderr, [switch]$Hidden) {
    # Own the actual process and both copy tasks. Start-Process's returned Process
    # did not own its redirect writers in the observed native cycle-1 failure.
    $process = New-Object System.Diagnostics.Process
    $streams = @()
    $started = $false
    try {
        foreach ($path in @($Stdout,$Stderr)) {
            $streams += [IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
        }
        $info = New-Object System.Diagnostics.ProcessStartInfo
        $info.FileName=$Executable; $info.Arguments=$Arguments; $info.WorkingDirectory=$WorkingDirectory
        $info.UseShellExecute=$false; $info.RedirectStandardOutput=$true; $info.RedirectStandardError=$true
        $info.CreateNoWindow=[bool]$Hidden
        $info.WindowStyle=if ($Hidden) { [Diagnostics.ProcessWindowStyle]::Hidden } else { [Diagnostics.ProcessWindowStyle]::Normal }
        $process.StartInfo=$info
        Assert-JourneyEvidence ($process.Start()) 'Owned child did not start'
        $started=$true
        $handle=$process.Handle # Retained before any wait; null native ExitCode is never accepted.
        $copies=@($process.StandardOutput.BaseStream.CopyToAsync($streams[0]),
                  $process.StandardError.BaseStream.CopyToAsync($streams[1]))
        return [pscustomobject]@{ Process=$process; Handle=$handle; Streams=$streams; Copies=$copies; RedirectsClosed=$false }
    } catch {
        if ($started -and -not $process.HasExited) { $process.Kill(); $null=$process.WaitForExit(10000) }
        foreach ($stream in $streams) { $stream.Dispose() }
        $process.Dispose()
        throw
    }
}

function Complete-JourneyRedirects($Owned) {
    if ($Owned.RedirectsClosed) { return }
    Assert-JourneyEvidence ($Owned.Process.HasExited) 'Cannot finalize redirects before native exit'
    # EOF plus both completed copy tasks proves that all redirected bytes were consumed.
    # A hung/faulted drain is a failure, never silently a complete log.
    $all=[Threading.Tasks.Task]::WhenAll([Threading.Tasks.Task[]]$Owned.Copies)
    Assert-JourneyEvidence ($all.Wait(10000)) 'Redirect drain exceeded 10 seconds after native exit'
    foreach ($stream in $Owned.Streams) { $stream.Flush(); $stream.Dispose() }
    $Owned.RedirectsClosed=$true
}

function Add-JourneyOutputEvidence($Manifest, [string[]]$Paths) {
    if (-not $Manifest.Contains('finalization_errors')) { $Manifest['finalization_errors']=@() }
    foreach ($path in $Paths) {
        try {
            if (Test-Path -LiteralPath $path -PathType Leaf) {
                $row=Get-JourneyFileRow $path
                if (@($Manifest.outputs | Where-Object { $_.path -ieq $row.path }).Count -eq 0) { $Manifest.outputs += $row }
            }
        } catch {
            $Manifest.result='FAIL'
            $Manifest.finalization_errors += [pscustomobject]@{path=$path;error=$_.Exception.Message}
            if (-not $Manifest.error) { $Manifest.error='One or more output files could not be retained; see finalization_errors' }
        }
    }
}

function Assert-JourneyFileCurrent($Row) {
    Assert-JourneyFields $Row @('path','bytes','sha256')
    $actual = Get-JourneyFileRow $Row.path
    Assert-JourneyEvidence ($actual.bytes -eq $Row.bytes -and $actual.sha256 -ceq $Row.sha256) "Bound input changed: $($Row.path)"
}

function Assert-JourneyFileFresh([string]$Path, [DateTime]$StartedUtc, [DateTime]$CompletedUtc) {
    $item = Get-Item -LiteralPath $Path -ErrorAction Stop
    Assert-JourneyEvidence (-not $item.PSIsContainer -and $item.LastWriteTimeUtc -ge $StartedUtc -and $item.LastWriteTimeUtc -le $CompletedUtc.AddSeconds(1)) "Missing/stale/future output: $Path"
}

function Assert-JourneyNativeLogClean([string]$Text) {
    Assert-JourneyEvidence ($Text -notmatch '(?im)(Fatal error:|Assertion failed:|Ensure condition failed:|Log[^\r\n]*:\s*Error:|Log[^\r\n]*:\s*Fatal:)') 'Native error/assertion log present'
}

function Assert-JourneyClientCompletion($Index, $Client, [string]$Log, $NativeExit, [int]$OwnedPid, [string]$ExpectedDirectory, [switch]$Gangway, [switch]$Teleport, [switch]$Recovery, [switch]$Unmoor, [switch]$Taxi) {
    Assert-JourneyEvidence (([int][bool]$Gangway+[int][bool]$Teleport+[int][bool]$Recovery+[int][bool]$Unmoor+[int][bool]$Taxi) -le 1) 'Choose one client scenario'
    $identity = 'SeaplaneVR.Journey.ClientBoarding'
    $map = '/Game/SeaplaneVR/Maps/L_JourneyClientFixture'
    $durationLimit = 45
    $terminalEvent = 'PASS_mapped_boarding_trim_both_directions_cancel_hold_context_reset_and_rearm'
    $completionMarker = 'JOURNEY_CLIENT_COMPLETE'
    if ($Gangway) {
        $identity = 'SeaplaneVR.Journey.ClientGangway'
        $map = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
        $durationLimit = 60
        $terminalEvent = 'PASS_real_obstruction_refusal_raise_and_actual_focus_stop_moored; window_not_restored'
        $completionMarker = 'JOURNEY_GANGWAY_COMPLETE'
    }
    if ($Unmoor) {
        $identity = 'SeaplaneVR.Journey.ClientUnmoor'
        $map = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
        $durationLimit = 60
        $terminalEvent = 'PASS_full_STOW_mapped_fixture_unmoor_hold_release_and_neutral_physics'
        $completionMarker = 'JOURNEY_UNMOOR_COMPLETE'
    }
    if ($Taxi) {
        $identity = 'SeaplaneVR.Journey.ClientTaxi'
        $map = '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture'
        $durationLimit = 150
        $terminalEvent = 'PASS_mapped_powered_taxi_berth_turn_runway_alignment_engine_off_water_stop'
        $completionMarker = 'JOURNEY_TAXI_COMPLETE'
    }
    if ($Teleport) {
        $identity = 'SeaplaneVR.Journey.ClientTeleport'
        $map = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
        $durationLimit = 60
        $terminalEvent = 'PASS_mapped_teleport_obstruction_fade_tracking_release_menu_and_actual_focus_stop'
        $completionMarker = 'JOURNEY_TELEPORT_COMPLETE'
    }
    if ($Recovery) {
        $identity = 'SeaplaneVR.Journey.ClientRecovery'
        $map = '/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture'
        $durationLimit = 75
        $terminalEvent = 'PASS_mapped_recovery_obstruction_capsize_three_returns_release_and_actual_focus_hold'
        $completionMarker = 'JOURNEY_RECOVERY_COMPLETE'
    }
    Assert-JourneyEvidence ($null -ne $NativeExit -and $NativeExit -is [int] -and $NativeExit -eq 0 -and $OwnedPid -gt 0) 'Successful native process exit/PID missing'
    Assert-JourneyFields $Index @('tests','succeeded','succeededWithWarnings','failed','notRun','inProcess')
    $tests = @($Index.tests)
    Assert-JourneyEvidence ($tests.Count -eq 1) 'Expected exactly one Automation identity'
    $row = $tests[0]
    Assert-JourneyFields $row @('fullTestPath','state','warnings','errors','duration','entries')
    Assert-JourneyEvidence ($row.fullTestPath -ceq $identity -and $row.state -ceq 'Success') 'Wrong/nonpassing Automation identity'
    foreach ($name in @('warnings','errors')) {
        Assert-JourneyEvidence ($row.$name -is [int] -or $row.$name -is [long]) "Nonintegral Automation $name"
    }
    Assert-JourneyEvidence ($row.errors -eq 0 -and $row.warnings -ge 0 -and [double]$row.duration -gt 0 -and [double]$row.duration -le ($durationLimit+1)) 'Automation errors/duration invalid'
    foreach ($name in @('succeeded','succeededWithWarnings','failed','notRun','inProcess')) {
        Assert-JourneyEvidence (($Index.$name -is [int] -or $Index.$name -is [long]) -and $Index.$name -ge 0) "Invalid Automation count: $name"
    }
    Assert-JourneyEvidence ($Index.failed -eq 0 -and $Index.notRun -eq 0 -and $Index.inProcess -eq 0 -and
        $Index.succeeded -eq [int]($row.warnings -eq 0) -and $Index.succeededWithWarnings -eq [int]($row.warnings -gt 0)) 'Automation aggregate counts disagree'
    foreach ($entry in @($row.entries)) {
        Assert-JourneyFields $entry @('event')
        Assert-JourneyFields $entry.event @('type','message')
        Assert-JourneyEvidence ($entry.event.type -cne 'Error' -and $entry.event.type -cne 'Fatal') 'Automation contains an error despite its success/counts'
    }
    Assert-JourneyFields $Client @('test','result','failure','map','pid','wall_elapsed_s','events',
        'whole_game_acceptance','physical_keyboard_or_psvr2_proof','prompt_pixel_or_headset_legibility_proof','shore_navigation_or_moor_exit_loop_proof')
    Assert-JourneyEvidence ($Client.test -ceq $identity -and $Client.map -ceq $map -and $Client.result -ceq 'PASS' -and
        $Client.failure -ceq '' -and ($Client.pid -is [int] -or $Client.pid -is [long]) -and
        $Client.pid -eq $OwnedPid -and [double]$Client.wall_elapsed_s -gt 0 -and [double]$Client.wall_elapsed_s -le $durationLimit) 'Client result identity/PID/outcome differs'
    foreach ($name in @('whole_game_acceptance','physical_keyboard_or_psvr2_proof','prompt_pixel_or_headset_legibility_proof','shore_navigation_or_moor_exit_loop_proof')) {
        Assert-JourneyEvidence ($Client.$name -is [bool] -and -not $Client.$name) "Unexpected broader acceptance claim: $name"
    }
    $events = @($Client.events)
    Assert-JourneyEvidence ($events.Count -gt 1) 'Client event proof missing'
    $names = @($events | ForEach-Object { Assert-JourneyFields $_ @('event'); $_.event })
    Assert-JourneyEvidence ($names -ccontains 'active_flat_water_provider_zero_cm_verified' -and
        $names[-1] -ceq $terminalEvent) 'Actual water/terminal boarding proof absent'
    if ($Gangway) {
        foreach ($required in @('actual_six_part_BOARD_mechanism_and_mapping_ready',
            'obstruction_refusal_verified_owned_control_removed',
            'actual_focus_loss_suspended_owner_stopped_mechanism_observed')) {
            Assert-JourneyEvidence ($names -ccontains $required) "Missing actual gangway event: $required"
        }
    }
    if ($Unmoor -or $Taxi) {
        $unmoorTerminal='PASS_full_STOW_mapped_fixture_unmoor_hold_release_and_neutral_physics'
        $ordered=@('actual_six_part_BOARD_mechanism_and_mapping_ready',
            'fresh_mapped_full_stow_press','actual_ninety_degree_STOW_all_ten_poses_clear_and_moored',
            'fresh_mapped_M_release_press_after_full_STOW','actual_fixture_constraint_released_observed',
            'held_M_no_recapture_new_epoch_completed_neutral_reset','mapped_M_release_after_observed_unmoor',$unmoorTerminal)
        $previous=-1
        foreach($event in $ordered) {
            $matches=@(for($i=0;$i -lt $events.Count;$i++){if($events[$i].event -ceq $event){$i}})
            Assert-JourneyEvidence ($matches.Count -eq 1 -and $matches[0] -gt $previous) "Missing/duplicate/out-of-order unmoor consequence: $event"
            $previous=$matches[0]
        }
        $stow=@($events | Where-Object event -CEQ 'actual_ninety_degree_STOW_all_ten_poses_clear_and_moored')[0]
        Assert-JourneyEvidence ($stow.gangway_state -eq 2 -and $stow.mooring_constraint_valid -is [bool] -and $stow.mooring_constraint_valid -and
            @($stow.six_scene_four_native_poses).Count -eq 10) 'Full STOW/native pose proof missing'
        $last=@($events | Where-Object event -CEQ $unmoorTerminal)[0]
        foreach($field in @('controls_ready','actual_client_focus','fixture_release_observed')) {
            Assert-JourneyEvidence ($last.$field -is [bool] -and $last.$field) "Missing native unmoor consequence: $field"
        }
        foreach($field in @('mooring_constraint_valid','engine_running','m_raw_down')) {
            Assert-JourneyEvidence ($last.$field -is [bool] -and -not $last.$field) "Invalid unmoor terminal condition: $field"
        }
        Assert-JourneyEvidence ($last.epoch -gt $last.pre_release_epoch -and $last.pre_release_epoch -gt 0 -and
            $last.released_completed_frames -ge 6 -and $last.gangway_state -eq 2 -and [Math]::Abs($last.throttle) -le 0.001) 'Unmoor completed reset/physics/neutral scope failed'
    }
    if ($Taxi) {
        $previous=[Array]::IndexOf($names,$unmoorTerminal)
        foreach ($event in @('mapped_I_engine_start_after_unmoor','actual_engine_running_mapped_throttle_and_rudder_taxi_begin',
            'runway_aligned_route_reached_mapped_engine_stop','actual_engine_off_zero_throttle_runway_water_stop',$terminalEvent)) {
            $matches=@(for($i=0;$i -lt $events.Count;$i++){if($events[$i].event -ceq $event){$i}})
            Assert-JourneyEvidence ($matches.Count -eq 1 -and $matches[0] -gt $previous) "Missing/duplicate/out-of-order taxi consequence: $event"
            $previous=$matches[0]
        }
        $last=$events[-1]
        Assert-JourneyEvidence ($last.controls_ready -eq $true -and $last.actual_client_focus -eq $true -and
            $last.engine_running -eq $false -and $last.mooring_constraint_valid -eq $false -and $last.gangway_state -eq 2 -and
            [Math]::Abs($last.throttle) -le 0.001 -and $last.speed_mps -ge 0 -and $last.speed_mps -lt 0.5 -and
            [Math]::Abs($last.heading_deg-90) -le 5 -and [Math]::Abs($last.aircraft_x_cm) -le 200 -and
            $last.taxi_progress_m -ge 100 -and $last.taxi_max_speed_mps -ge 1 -and $last.taxi_max_speed_mps -le 8 -and
            $last.taxi_max_cross_track_m -le 10) 'Taxi endpoint/control/route evidence failed'
        Assert-JourneyFields $Client @('taxi_samples')
        $samples=@($Client.taxi_samples)
        Assert-JourneyEvidence ($samples.Count -ge 100) 'Completed taxi trajectory missing'
        $prior=$null; $powered=$false; $steered=$false; $travel=0.0
        foreach ($sample in $samples) {
            foreach ($field in @('completed_s','sequence','x_cm','y_cm','z_cm','speed_mps','heading_deg','yaw_rate_dps',
                'wet_panels','throttle','rudder','path_progress_m','cross_track_m')) {
                Assert-JourneyFields $sample @($field)
                Assert-JourneyEvidence ($sample.$field -is [ValueType] -and -not [double]::IsNaN([double]$sample.$field) -and
                    -not [double]::IsInfinity([double]$sample.$field)) "Non-numeric taxi sample: $field"
            }
            Assert-JourneyEvidence ($sample.visual_collision -is [bool] -and -not $sample.visual_collision -and
                $sample.engine_running -is [bool] -and $sample.wet_panels -gt 0 -and $sample.speed_mps -ge 0 -and
                $sample.speed_mps -le 8 -and $sample.cross_track_m -ge 0 -and $sample.cross_track_m -le 10) 'Unsafe/non-wet native taxi sample'
            $powered=$powered -or ($sample.engine_running -and $sample.throttle -gt 0.01 -and $sample.speed_mps -gt 1)
            $steered=$steered -or ([Math]::Abs($sample.rudder) -gt 0.5)
            if ($null -ne $prior) {
                $dt=[double]$sample.completed_s-[double]$prior.completed_s
                $distance=[Math]::Sqrt([Math]::Pow($sample.x_cm-$prior.x_cm,2)+[Math]::Pow($sample.y_cm-$prior.y_cm,2))/100
                Assert-JourneyEvidence ($dt -gt 0 -and $sample.sequence -gt $prior.sequence -and $distance -le 8*$dt+0.01) 'Taxi sequence/clock regressed or pose jumped'
                $travel+=$distance
            }
            $prior=$sample
        }
        Assert-JourneyEvidence ($powered -and $steered -and $travel -ge 100) 'Actual powered/steered taxi displacement missing'
    }
    if ($Teleport) {
        foreach ($required in @('valid_actual_arc_and_destination_screenshot_requested',
            'blocked_commit_refused_control_removed_and_released','actual_transfer_fade_floor_and_tracking_verified',
            'held_aim_barrier_verified_actual_release_sent','menu_resume_barrier_verified_actual_release',
            'fresh_aim_before_actual_focus_loss','actual_focus_loss_cancelled_teleport')) {
            Assert-JourneyEvidence ($names -ccontains $required) "Missing actual teleport event: $required"
        }
        Assert-JourneyFields $Client @('preview_screenshot')
        $expectedPreview = Join-Path $ExpectedDirectory 'teleport-preview.png'
        Assert-JourneyEvidence ($Client.preview_screenshot.Replace('\','/') -ieq $expectedPreview.Replace('\','/') -and
            (Test-Path -LiteralPath $expectedPreview) -and (Get-Item -LiteralPath $expectedPreview).Length -gt 1000) 'Native preview screenshot missing/substituted'
    }
    if ($Recovery) {
        foreach ($required in @('blocked_recovery_refused_obstacle_removed_and_Reset_released',
            'actual_berth_obstruction_refused_and_removed',
            'actual_inverted_distant_moving_body_injected_under_fade','three_returns_complete_resume_for_capture',
            'native_recovered_shore_screenshot_requested','actual_focus_loss_holds_recovery_for_explicit_confirmation')) {
            Assert-JourneyEvidence ($names -ccontains $required) "Missing actual recovery event: $required"
        }
        $returns = @($events | Where-Object { $_.event -ceq 'actual_recovery_complete_rig_shore_neutral_generation_and_mooring_verified' })
        Assert-JourneyEvidence ($returns.Count -eq 3 -and ($returns.recoveries -join ',') -ceq '1,2,3') 'Three distinct native recoveries required'
        Assert-JourneyFields $Client @('shore_screenshot','automatic_hazard_detection_proof','focus_restore_proof')
        Assert-JourneyEvidence ($Client.automatic_hazard_detection_proof -eq $false -and $Client.focus_restore_proof -eq $false) 'Do not claim untested hazard/focus return'
        $expectedShore = Join-Path $ExpectedDirectory 'recovered-shore.png'
        Assert-JourneyEvidence ($Client.shore_screenshot.Replace('\','/') -ieq $expectedShore.Replace('\','/') -and
            (Test-Path -LiteralPath $expectedShore) -and (Get-Item -LiteralPath $expectedShore).Length -gt 1000) 'Native recovery screenshot missing/substituted'
    }
    $completed = [regex]::Matches($Log, 'LogAutomationController:.*Test Completed\. Result=\{([^}]+)\} Name=\{[^}]+\} Path=\{([^}]+)\}')
    Assert-JourneyEvidence ($completed.Count -eq 1 -and $completed[0].Groups[1].Value -ceq 'Success' -and
        $completed[0].Groups[2].Value -ceq $identity) 'Native log exact Automation completion missing/substituted'
    Assert-JourneyEvidence ($Log -match '\*\*\*\* TEST COMPLETE\. EXIT CODE: 0 \*\*\*\*') 'Native Automation exit marker missing'
    $marker = [regex]::Matches($Log, ('(?m)^.*'+$completionMarker+' result=(PASS|FAIL) evidence=([^\r\n]+)'))
    Assert-JourneyEvidence ($marker.Count -ge 1) 'Client completion log missing'
    foreach ($match in $marker) {
        Assert-JourneyEvidence ($match.Groups[1].Value -ceq 'PASS' -and
            $match.Groups[2].Value.Trim().Replace('\','/').TrimEnd('/') -ieq $ExpectedDirectory.Replace('\','/').TrimEnd('/')) 'Client completion log outcome/directory mismatch'
    }
    Assert-JourneyNativeLogClean $Log
    [pscustomobject]@{ identity=$identity; warnings=[int]$row.warnings; duration_seconds=[double]$row.duration; client_wall_seconds=[double]$Client.wall_elapsed_s }
}
