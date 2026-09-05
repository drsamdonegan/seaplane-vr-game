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

function Assert-JourneyClientCompletion($Index, $Client, [string]$Log, $NativeExit, [int]$OwnedPid, [string]$ExpectedDirectory) {
    $identity = 'SeaplaneVR.Journey.ClientBoarding'
    $map = '/Game/SeaplaneVR/Maps/L_JourneyClientFixture'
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
    Assert-JourneyEvidence ($row.errors -eq 0 -and $row.warnings -ge 0 -and [double]$row.duration -gt 0 -and [double]$row.duration -le 46) 'Automation errors/duration invalid'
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
        $Client.pid -eq $OwnedPid -and [double]$Client.wall_elapsed_s -gt 0 -and [double]$Client.wall_elapsed_s -le 45) 'Client result identity/PID/outcome differs'
    foreach ($name in @('whole_game_acceptance','physical_keyboard_or_psvr2_proof','prompt_pixel_or_headset_legibility_proof','shore_navigation_or_moor_exit_loop_proof')) {
        Assert-JourneyEvidence ($Client.$name -is [bool] -and -not $Client.$name) "Unexpected broader acceptance claim: $name"
    }
    $events = @($Client.events)
    Assert-JourneyEvidence ($events.Count -gt 1) 'Client event proof missing'
    $names = @($events | ForEach-Object { Assert-JourneyFields $_ @('event'); $_.event })
    Assert-JourneyEvidence ($names -ccontains 'active_flat_water_provider_zero_cm_verified' -and
        $names[-1] -ceq 'PASS_authored_fixture_mapped_boarding_calibration_and_neutral_control_release') 'Actual water/terminal boarding proof absent'
    $completed = [regex]::Matches($Log, 'LogAutomationController:.*Test Completed\. Result=\{([^}]+)\} Name=\{[^}]+\} Path=\{([^}]+)\}')
    Assert-JourneyEvidence ($completed.Count -eq 1 -and $completed[0].Groups[1].Value -ceq 'Success' -and
        $completed[0].Groups[2].Value -ceq $identity) 'Native log exact Automation completion missing/substituted'
    Assert-JourneyEvidence ($Log -match '\*\*\*\* TEST COMPLETE\. EXIT CODE: 0 \*\*\*\*') 'Native Automation exit marker missing'
    $marker = [regex]::Matches($Log, '(?m)^.*JOURNEY_CLIENT_COMPLETE result=(PASS|FAIL) evidence=([^\r\n]+)')
    Assert-JourneyEvidence ($marker.Count -ge 1) 'Client completion log missing'
    foreach ($match in $marker) {
        Assert-JourneyEvidence ($match.Groups[1].Value -ceq 'PASS' -and
            $match.Groups[2].Value.Trim().Replace('\','/').TrimEnd('/') -ieq $ExpectedDirectory.Replace('\','/').TrimEnd('/')) 'Client completion log outcome/directory mismatch'
    }
    Assert-JourneyNativeLogClean $Log
    [pscustomobject]@{ identity=$identity; warnings=[int]$row.warnings; duration_seconds=[double]$row.duration; client_wall_seconds=[double]$Client.wall_elapsed_s }
}
