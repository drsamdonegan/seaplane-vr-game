# One explicit rendered isolated-flight campaign attempt. Never called by run_gates.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]{0,59}$')][string]$Campaign,
    [Parameter(Mandatory=$true)][ValidateRange(1,3)][int]$Cycle
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'current_client_campaigns.ps1')
$gameRoot=(Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$projectDir=Join-Path $gameRoot 'unreal/SeaplaneVR';$project=Join-Path $projectDir 'SeaplaneVR.uproject'
$contract=Get-CampaignContract Chaos;$runId="$Campaign-c$Cycle"
$runDir=Join-Path $gameRoot "gates/journey-client/$Campaign/cycle-$Cycle"
$saved=Join-Path $projectDir "Saved/Automation/FlightChaosJourney/$runId"
Assert-JourneyEvidence (-not(Test-Path -LiteralPath $runDir) -and -not(Test-Path -LiteralPath $saved)) 'Attempt exists; retain its result and obey the campaign cap'
Assert-JourneyEvidence (@(Get-Process | Where-Object {$_.ProcessName -like 'UnrealEditor*' -or $_.ProcessName -like 'UnrealBuildTool*'}).Count -eq 0) 'Engine is already owned'
New-Item -ItemType Directory -Path $runDir | Out-Null
$path=Join-Path $runDir 'manifest.json';$report=Join-Path $runDir 'report'
$log=Join-Path $runDir 'unreal.log';$stdout=Join-Path $runDir 'stdout.log';$stderr=Join-Path $runDir 'stderr.log'
$m=[ordered]@{schema='journey-client-launch-v1';scenario='Chaos';test=$contract.identity;campaign=$Campaign;cycle=$Cycle;run_id=$runId;
    result='INCOMPLETE';acceptance_eligible=$false;project=$project;working_directory=$projectDir;fixture_audit=$null;
    process_started=$false;process_still_running=$false;pid=$null;native_exit_code=$null;timed_out=$false;redirects_drained=$false;inputs_unchanged=$false;
    launch_utc=$null;native_start_utc=$null;native_end_utc=$null;completed_utc=$null;inputs=@();outputs=@();error=$null;finalization_errors=@();
    limits=@('Isolated body using the saved journey DataAsset/full mass profile and feedback pilot; no populated lagoon, player flight, PSVR2, visual quality or performance acceptance.',
        'Rendered D3D11/SM5 client; native test rejects wrong map/GameMode, unexpected simulation colliders and nonflat water.')}
function Save-ChaosManifest {$m | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $path -Encoding UTF8}
$owned=$null
try {
    $config=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'env.json') -Raw | ConvertFrom-Json
    $editor=Join-Path $config.ue 'Binaries/Win64/UnrealEditor.exe'
    Assert-JourneyEvidence ((Get-CampaignPath $gameRoot $config.proj) -ieq $project) 'Configured project differs'
    $proofPath=Join-Path $gameRoot 'gates/test_build_provenance.json';$proofRow=Get-JourneyFileRow $proofPath
    Assert-CampaignCompiledProvenance $gameRoot $proofPath $proofRow.sha256 ([DateTime]::UtcNow.ToString('o'))
    $retained=Join-Path $runDir 'build-provenance.json';Copy-Item -LiteralPath $proofPath -Destination $retained
    Assert-JourneyEvidence ((Get-JourneyFileRow $retained).sha256 -ceq $proofRow.sha256) 'Original compiled receipt copy differs'
    $m.retained_build_provenance=$retained
    $files=@($MyInvocation.MyCommand.Path,$project,$editor,$proofPath,$retained,
        (Join-Path $PSScriptRoot 'journey_client_evidence.ps1'),(Join-Path $PSScriptRoot 'current_client_campaigns.ps1'),
        (Join-Path $PSScriptRoot 'campaign_build_provenance.py'),(Join-Path $PSScriptRoot 'env.json'))
    foreach($name in @('UnrealEditor-SeaplaneVR.dll','UnrealEditor-SeaplaneVRTests.dll','UnrealEditor-SeaplaneVROpenXRDiagnostics.dll','UnrealEditor.modules','SeaplaneVREditor.target')){$files+=Join-Path $projectDir "Binaries/Win64/$name"}
    $code=@(Get-CampaignCodePaths $projectDir);$assets=@(Get-CampaignAssetPaths $projectDir Chaos)
    $m.inputs=@(($files+$code+$assets) | Sort-Object -Unique | ForEach-Object {Get-JourneyFileRow $_})
    $launchArgs=@($project,($contract.map+'?game='+$contract.game_mode),'-game','-flat','-NoHMD','-DisablePython','-windowed','-ResX=1280','-ResY=720',
        '-d3d11','-sm5','-nosound','-nop4','-nosplash','-stdout','-FullStdOutLogOutput',"-SeaplaneChaosJourneyRunId=$runId",
        "-ExecCmds=Automation RunTests $($contract.identity);Quit",'-TestExit=Automation Test Queue Empty',"-ReportExportPath=$report","-abslog=$log")
    foreach($argument in $launchArgs){Assert-JourneyEvidence ($argument -notmatch '["\r\n]' -and -not $argument.EndsWith('\')) 'Unsupported argument quoting'}
    $m.executable=$editor;$m.arguments=$launchArgs;$m.command_line=($launchArgs | ForEach-Object {'"'+$_+'"'}) -join ' '
    foreach($row in $m.inputs){Assert-JourneyFileCurrent $row}
    Assert-JourneyEvidence (@(Get-Process | Where-Object {$_.ProcessName -like 'UnrealEditor*' -or $_.ProcessName -like 'UnrealBuildTool*'}).Count -eq 0) 'Engine ownership changed in preflight'
    $m.launch_utc=[DateTime]::UtcNow.ToString('o');Save-ChaosManifest
    # The user-visible flat game window supplies this explicit rendered test.
    $owned=Start-JourneyOwnedProcess $editor $m.command_line $projectDir $stdout $stderr
    $m.process_started=$true;$m.process_still_running=$true;$m.pid=$owned.Process.Id;$m.native_start_utc=$owned.Process.StartTime.ToUniversalTime().ToString('o');Save-ChaosManifest
    Write-Output "CHAOS_CLIENT_OWNED_PID=$($m.pid) RUN=$runId"
    $deadline=[DateTime]::UtcNow.AddSeconds($contract.timeout);$lastNotice=[DateTime]::UtcNow
    while(-not $owned.Process.WaitForExit(1000)) {
        if([DateTime]::UtcNow -ge $deadline){$m.timed_out=$true;$owned.Process.Kill();$null=$owned.Process.WaitForExit(10000);break}
        if(([DateTime]::UtcNow-$lastNotice).TotalSeconds -ge 45){Write-Output "CHAOS_CLIENT_LIVE pid=$($m.pid)";$lastNotice=[DateTime]::UtcNow}
    }
    $m.native_exit_code=[int]$owned.Process.ExitCode;$m.native_end_utc=$owned.Process.ExitTime.ToUniversalTime().ToString('o');$m.process_still_running=$false
    Complete-JourneyRedirects $owned;$m.redirects_drained=$true;$m.completed_utc=[DateTime]::UtcNow.ToString('o')
    Assert-JourneyEvidence (-not $m.timed_out) 'Bounded Chaos client timeout'
    Assert-JourneyEvidence (((Get-CampaignCodePaths $projectDir)-join "`n") -ceq ($code-join "`n") -and ((Get-CampaignAssetPaths $projectDir Chaos)-join "`n") -ceq ($assets-join "`n")) 'Input inventory changed during native client'
    foreach($row in $m.inputs){Assert-JourneyFileCurrent $row};$m.inputs_unchanged=$true
    $outputs=@((Join-Path $report 'index.json'),$log,$stdout,$stderr,(Join-Path $saved 'result.json'),(Join-Path $saved 'trajectory.csv'))
    foreach($output in $outputs){Assert-JourneyFileFresh $output (Convert-CampaignUtc $m.launch_utc) (Convert-CampaignUtc $m.completed_utc);$m.outputs+=Get-JourneyFileRow $output}
    $index=Get-Content -LiteralPath $outputs[0] -Raw | ConvertFrom-Json;$client=Get-Content -LiteralPath $outputs[4] -Raw | ConvertFrom-Json;$nativeLog=[IO.File]::ReadAllText($log)
    $m.result=if($m.native_exit_code -eq 0){'PASS'}else{'FAIL'}
    $outcome=Assert-CampaignNativeHeader $index $client $nativeLog ([pscustomobject]$m) $contract $saved
    Assert-JourneyEvidence ($outcome -ceq 'PASS') "Native flight failed: $($client.failure)"
    Assert-ChaosCampaignCompletion $index $client $nativeLog ([pscustomobject]$m) $saved
    foreach($stream in @($stdout,$stderr)){Assert-JourneyNativeLogClean ([IO.File]::ReadAllText($stream))}
} catch {$m.result='FAIL';$m.error=$_.Exception.Message}
finally {
    if($null -ne $owned) {
        try {
            if(-not $owned.Process.HasExited){$owned.Process.Kill();Assert-JourneyEvidence ($owned.Process.WaitForExit(10000)) 'Owned client cleanup failed'}
            $m.native_exit_code=[int]$owned.Process.ExitCode;$m.native_end_utc=$owned.Process.ExitTime.ToUniversalTime().ToString('o');$m.process_still_running=-not $owned.Process.HasExited
            Complete-JourneyRedirects $owned;$m.redirects_drained=$true
        } catch {$m.result='FAIL';$m.finalization_errors+= $_.Exception.Message}
        foreach($stream in $owned.Streams){try{$stream.Dispose()}catch{}};$owned.Process.Dispose()
    }
    $m.completed_utc=[DateTime]::UtcNow.ToString('o')
    Add-JourneyOutputEvidence $m @($log,$stdout,$stderr,(Join-Path $report 'index.json'),(Join-Path $saved 'result.json'),(Join-Path $saved 'trajectory.csv'))
    Save-ChaosManifest
}
Write-Output "$($m.result): $path"
if($m.error){Write-Output $m.error}
if($m.result -cne 'PASS'){exit 1}
exit 0
