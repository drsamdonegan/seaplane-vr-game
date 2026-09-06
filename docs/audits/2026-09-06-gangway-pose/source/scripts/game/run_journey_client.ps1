# One explicitly interactive flat client attempt. No automatic retry, focus override or builds.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]{0,59}$')][string]$Campaign,
    [Parameter(Mandatory=$true)][ValidateRange(1,3)][int]$Cycle,
    [Parameter(Mandatory=$true)][string]$FixtureAudit,
    [ValidateSet('Boarding','Gangway','Teleport','Recovery')][string]$Scenario = 'Boarding',
    [string]$EngineRoot = $env:SEAPLANE_UE_ENGINE_ROOT
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$gameRoot = (Resolve-Path (Join-Path $here '..\..')).Path
$projectDir = Join-Path $gameRoot 'unreal\SeaplaneVR'
$project = Join-Path $projectDir 'SeaplaneVR.uproject'
$helper = Join-Path $here 'journey_client_evidence.ps1'
. $helper
$runId = "$Campaign-c$Cycle"
$runDir = Join-Path $gameRoot "gates\journey-client\$Campaign\cycle-$Cycle"
$testIdentity = "SeaplaneVR.Journey.Client$Scenario"
$fixtureMap = if ($Scenario -eq 'Gangway') { '/Game/SeaplaneVR/Maps/L_JourneyGangwayFixture' } else { '/Game/SeaplaneVR/Maps/L_JourneyClientFixture' }
if ($Scenario -eq 'Teleport') { $fixtureMap = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1' }
if ($Scenario -eq 'Recovery') { $fixtureMap = '/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture' }
$savedDir = Join-Path $projectDir "Saved\Automation\JourneyClient$Scenario\$runId"
# Refuse rather than removing, overwriting or reusing any owned evidence directory.
Assert-JourneyEvidence (-not (Test-Path -LiteralPath $runDir) -and -not (Test-Path -LiteralPath $savedDir)) 'Attempt already exists; retain it and choose the next permitted cycle'
New-Item -ItemType Directory -Path $runDir | Out-Null
$manifestPath = Join-Path $runDir 'manifest.json'
$reportDir = Join-Path $runDir 'report'
$logPath = Join-Path $runDir 'unreal.log'
$stdout = Join-Path $runDir 'stdout.log'
$stderr = Join-Path $runDir 'stderr.log'
$manifest = [ordered]@{
    schema='journey-client-launch-v1'; result='INCOMPLETE'; acceptance_eligible=$false
    campaign=$Campaign; cycle=$Cycle; run_id=$runId; test=$testIdentity; scenario=$Scenario
    project=$project; fixture_audit=$FixtureAudit; process_started=$false; pid=$null
    native_exit_code=$null; timed_out=$false; launch_utc=$null; completed_utc=$null
    inputs=@(); outputs=@(); inputs_unchanged=$false; error=$null; finalization_errors=@(); redirects_drained=$false
    limits=@('Explicit flat software input/boarding fixture only; no PSVR2, shore, departure or visual-quality acceptance.',
             'The actual rendered window must be foreground and focused; the launcher does not manipulate focus.',
             'Sources and loaded assets are frozen during this attempt; compiled source provenance is also owned by the preceding build receipt.')
}
function Save-JourneyManifest {
    $manifest | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $manifestPath -Encoding UTF8
}
function Quote-JourneyArgument([string]$Value) {
    Assert-JourneyEvidence ($Value -notmatch '["\r\n]' -and -not $Value.EndsWith('\')) 'Unsupported command-line quoting character'
    return '"' + $Value + '"'
}
function Resolve-JourneyPath([string]$Value) {
    if (-not [IO.Path]::IsPathRooted($Value)) { $Value = Join-Path $gameRoot $Value }
    return [IO.Path]::GetFullPath($Value)
}
function Get-JourneyCodePaths {
    $rows = @()
    foreach ($relative in @('Source','Config')) {
        $folder = Join-Path $projectDir $relative
        Assert-JourneyEvidence (Test-Path -LiteralPath $folder -PathType Container) "Missing input tree: $folder"
        $rows += @(Get-ChildItem -LiteralPath $folder -Recurse -File | Where-Object { $_.Extension -in @('.h','.cpp','.cs','.ini') } | ForEach-Object { $_.FullName })
    }
    $plugin = Join-Path $projectDir 'Plugins\SeaplaneVRGauntlet'
    Assert-JourneyEvidence (Test-Path -LiteralPath $plugin -PathType Container) 'Project Gauntlet plugin missing'
    $rows += @(Get-ChildItem -LiteralPath $plugin -Recurse -File | Where-Object {
        $_.FullName -notmatch '[\\/]Intermediate[\\/]' -and $_.Extension -in @('.h','.cpp','.cs','.ini','.uplugin','.dll','.modules')
    } | ForEach-Object { $_.FullName })
    return @($rows | Sort-Object -Unique)
}
function Get-JourneyAssetPaths {
    $rows = @()
    if ($Scenario -in @('Gangway','Teleport','Recovery')) {
        # The copied populated map retains the entire island and all current dependencies.
        return @(Get-ChildItem -LiteralPath (Join-Path $projectDir 'Content') -Recurse -File |
            Where-Object { $_.Extension -in @('.umap','.uasset','.uexp','.ubulk') } |
            ForEach-Object { $_.FullName } | Sort-Object -Unique)
    }
    # All aircraft materials and mesh dependencies, plus canonical input and derivative
    # packages, are included even if the fixture receipt only names their owning meshes.
    foreach ($relative in @('Aircraft\S21_L1','Aircraft\Journey','Fixtures\Journey','Input\Journey')) {
        $folder = Join-Path $projectDir "Content\SeaplaneVR\$relative"
        Assert-JourneyEvidence (Test-Path -LiteralPath $folder -PathType Container) "Missing asset tree: $folder"
        $files = @(Get-ChildItem -LiteralPath $folder -Recurse -File | Where-Object { $_.Extension -in @('.uasset','.uexp','.ubulk') })
        Assert-JourneyEvidence ($files.Count -gt 0) "Empty asset tree: $folder"
        $rows += @($files | ForEach-Object { $_.FullName })
    }
    return @($rows | Sort-Object -Unique)
}
function Add-JourneyInput([string]$Path, [string]$ExpectedSha='') {
    $row = Get-JourneyFileRow (Resolve-JourneyPath $Path)
    Assert-JourneyEvidence ([string]::IsNullOrWhiteSpace($ExpectedSha) -or $row.sha256 -ceq $ExpectedSha.ToLowerInvariant()) "Authoring receipt no longer binds input: $Path"
    $script:bound[$row.path] = $row
}

$process = $null
$owned = $null
$ownedHandle = $null
$bound = @{}
$codePaths = @()
$assetPaths = @()
$started = $null
try {
    $envFile = Join-Path $here 'env.json'
    if ([string]::IsNullOrWhiteSpace($EngineRoot)) {
        $envConfig = Get-Content -LiteralPath $envFile -Raw | ConvertFrom-Json
        Assert-JourneyFields $envConfig @('ue','proj')
        Assert-JourneyEvidence ([IO.Path]::IsPathRooted($envConfig.ue) -and (Resolve-JourneyPath $envConfig.proj) -ieq $project) 'env.json must name this checkout project and an absolute Engine directory'
        $EngineRoot = $envConfig.ue
        Add-JourneyInput $envFile
    }
    Assert-JourneyEvidence ([IO.Path]::IsPathRooted($EngineRoot)) 'EngineRoot must be absolute'
    $editor = Join-Path ([IO.Path]::GetFullPath($EngineRoot)) 'Binaries\Win64\UnrealEditor.exe'
    Assert-JourneyEvidence (@(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like 'UnrealEditor*' -or $_.ProcessName -like 'UnrealBuildTool*' }).Count -eq 0) 'Another Unreal editor/client/build owns the engine window'
    $fixturePath = Resolve-JourneyPath $FixtureAudit
    $fixture = Get-Content -LiteralPath $fixturePath -Raw | ConvertFrom-Json
    if ($Scenario -eq 'Recovery') {
        Assert-JourneyFields $fixture @('schema','result','mode','map','map_sha256','protected_unchanged','mutation_started','input_sha256')
        Assert-JourneyEvidence ($fixture.schema -ceq 'journey-recovery-scene-v1' -and $fixture.result -ceq 'VERIFIED' -and
            $fixture.mode -ceq 'AUDIT' -and $fixture.map -ceq $fixtureMap -and $fixture.protected_unchanged -eq $true -and
            $fixture.mutation_started -eq $false) 'Fresh read-only recovery scene audit required'
        Add-JourneyInput $fixturePath
        foreach ($entry in $fixture.input_sha256.PSObject.Properties) { Add-JourneyInput $entry.Name $entry.Value }
        foreach ($entry in $fixture.map_sha256.PSObject.Properties) {
            Assert-JourneyEvidence ($entry.Name -cmatch '^/Game/SeaplaneVR/Maps/[A-Za-z0-9_]+$') 'Invalid recovery map binding'
            Add-JourneyInput (Join-Path $projectDir ('Content\' + $entry.Name.Substring(6) + '.umap')) $entry.Value
        }
        & python (Join-Path $here 'test_coverage.py') --game-root $gameRoot --manifest (Join-Path $here 'required_tests.json') --validate-build-provenance
        Assert-JourneyEvidence ($LASTEXITCODE -eq 0) 'Current compiled source provenance required'
        Add-JourneyInput (Join-Path $gameRoot 'gates\test_build_provenance.json')
    } elseif ($Scenario -eq 'Teleport') {
        Assert-JourneyFields $fixture @('schema','result','mode','map','map_sha256','protected_unchanged','mutation_started','input_sha256','packages')
        Assert-JourneyEvidence ($fixture.schema -ceq 'journey-teleport-assets-v1' -and $fixture.result -ceq 'VERIFIED' -and
            $fixture.mode -ceq 'AUDIT' -and $fixture.map -ceq $fixtureMap -and $fixture.protected_unchanged -eq $true -and
            $fixture.mutation_started -eq $false) 'Fresh read-only production teleport assets/map audit required'
        Add-JourneyInput $fixturePath
        foreach ($entry in $fixture.input_sha256.PSObject.Properties) { Add-JourneyInput $entry.Name $entry.Value }
        foreach ($entry in $fixture.packages.PSObject.Properties) { Add-JourneyInput $entry.Name $entry.Value }
        Add-JourneyInput (Join-Path $projectDir 'Content\SeaplaneVR\Maps\L_IslandJourney_V1.umap') $fixture.map_sha256
        & python (Join-Path $here 'test_coverage.py') --game-root $gameRoot --manifest (Join-Path $here 'required_tests.json') --validate-build-provenance
        Assert-JourneyEvidence ($LASTEXITCODE -eq 0) 'Current compiled source provenance required'
        Add-JourneyInput (Join-Path $gameRoot 'gates\test_build_provenance.json')
    } elseif ($Scenario -eq 'Gangway') {
        Assert-JourneyFields $fixture @('schema','result','mode','map','map_sha256','production_sha256','protected_unchanged','mutation_started','input_sha256')
        Assert-JourneyEvidence ($fixture.schema -ceq 'journey-gangway-fixture-v1' -and $fixture.result -ceq 'VERIFIED' -and
            $fixture.mode -ceq 'AUDIT' -and $fixture.map -ceq $fixtureMap -and $fixture.protected_unchanged -eq $true -and
            $fixture.mutation_started -eq $false) 'Fresh read-only gangway fixture audit required'
        Add-JourneyInput $fixturePath
        foreach ($entry in $fixture.input_sha256.PSObject.Properties) { Add-JourneyInput $entry.Name $entry.Value }
        Add-JourneyInput (Join-Path $projectDir 'Content\SeaplaneVR\Maps\L_JourneyGangwayFixture.umap') $fixture.map_sha256
        Add-JourneyInput (Join-Path $projectDir 'Content\SeaplaneVR\Maps\L_IslandJourney_V1.umap') $fixture.production_sha256
        & python (Join-Path $here 'test_coverage.py') --game-root $gameRoot --manifest (Join-Path $here 'required_tests.json') --validate-build-provenance
        Assert-JourneyEvidence ($LASTEXITCODE -eq 0) 'Current compiled source provenance required'
        Add-JourneyInput (Join-Path $gameRoot 'gates\test_build_provenance.json')
    } else {
    Assert-JourneyFields $fixture @('schema','ok','result','mode','idempotent_noop','map','map_sha256','data_sha256','derived_profile')
    Assert-JourneyEvidence ($fixture.schema -ceq 'journey-client-fixture-v2' -and $fixture.ok -is [bool] -and $fixture.ok -and $fixture.result -ceq 'PASS' -and
        $fixture.mode -ceq 'AUDIT' -and $fixture.idempotent_noop -is [bool] -and $fixture.idempotent_noop -and
        $fixture.map -ceq '/Game/SeaplaneVR/Maps/L_JourneyClientFixture') 'Current saved fixture AUDIT/no-op receipt required'
    Add-JourneyInput $fixturePath
    Add-JourneyInput (Join-Path $projectDir 'Content\SeaplaneVR\Maps\L_JourneyClientFixture.umap') $fixture.map_sha256
    Add-JourneyInput (Join-Path $projectDir 'Content\SeaplaneVR\Fixtures\Journey\DA_JourneyFixtureAircraft.uasset') $fixture.data_sha256
    foreach ($entry in $fixture.derived_profile.frozen_files.PSObject.Properties) { Add-JourneyInput $entry.Name $entry.Value }
    foreach ($entry in $fixture.derived_profile.frozen_assets.PSObject.Properties) {
        Assert-JourneyEvidence ($entry.Name -cmatch '^/Game/[A-Za-z0-9_/]+$') 'Invalid bound asset package'
        Add-JourneyInput (Join-Path $projectDir ('Content\' + $entry.Name.Substring(6) + '.uasset')) $entry.Value
    }
    }
    foreach ($path in @($MyInvocation.MyCommand.Path,$helper,$project,$editor,
        (Join-Path $projectDir 'Binaries\Win64\UnrealEditor-SeaplaneVR.dll'),
        (Join-Path $projectDir 'Binaries\Win64\UnrealEditor-SeaplaneVRTests.dll'),
        (Join-Path $projectDir 'Binaries\Win64\UnrealEditor-SeaplaneVROpenXRDiagnostics.dll'),
        (Join-Path $projectDir 'Binaries\Win64\UnrealEditor.modules'),
        (Join-Path $projectDir 'Binaries\Win64\SeaplaneVREditor.target'))) { Add-JourneyInput $path }
    $codePaths = @(Get-JourneyCodePaths)
    $assetPaths = @(Get-JourneyAssetPaths)
    foreach ($path in @($codePaths + $assetPaths)) { Add-JourneyInput $path }
    $manifest.inputs = @($bound.Values | Sort-Object path)
    $arguments = @($project, ($fixtureMap+'?game=/Script/SeaplaneVR.SeaplaneJourneyGameMode'),
        # PythonScriptPlugin.cpp IsPythonEnabled explicitly supports this flag.
        # Editor authoring scripts are not a client dependency; native errors remain fatal.
        '-game','-flat','-NoHMD','-DisablePython','-windowed','-ResX=1280','-ResY=720','-nosound','-nop4','-nosplash','-stdout','-FullStdOutLogOutput',
        "-SeaplaneJourneyFixtureMap=$fixtureMap","-SeaplaneJourneyRunId=$runId",
        "-ExecCmds=Automation RunTests $testIdentity;Quit",'-TestExit=Automation Test Queue Empty',
        "-ReportExportPath=$reportDir","-abslog=$logPath")
    $commandLine = ($arguments | ForEach-Object { Quote-JourneyArgument $_ }) -join ' '
    $manifest.executable = $editor
    $manifest.arguments = $arguments
    $manifest.command_line = $commandLine
    $manifest.working_directory = $projectDir
    foreach ($row in $manifest.inputs) { Assert-JourneyFileCurrent $row }
    Assert-JourneyEvidence (-not (Test-Path -LiteralPath $savedDir)) 'Client result directory appeared before launch'
    Assert-JourneyEvidence (@(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -like 'UnrealEditor*' -or $_.ProcessName -like 'UnrealBuildTool*' }).Count -eq 0) 'Engine ownership changed during preflight'
    $started = [DateTime]::UtcNow
    $manifest.launch_utc = $started.ToString('o')
    Save-JourneyManifest
    Write-Output "Opening explicit flat client $runId. The actual window must stay foreground with F/S released; focus is never synthesized."
    # This is the authorized interactive test window, so Normal is intentional.
    $owned = Start-JourneyOwnedProcess $editor $commandLine $projectDir $stdout $stderr
    $process = $owned.Process
    # Pin the handle BEFORE waiting, as required for reliable Windows PowerShell native ExitCode.
    $ownedHandle = $process.Handle
    $manifest.process_started = $true
    $manifest.pid = [int]$process.Id
    $manifest.native_start_utc = $process.StartTime.ToUniversalTime().ToString('o')
    Save-JourneyManifest
    $deadline = [DateTime]::UtcNow.AddSeconds(120)
    $nextProgress = [DateTime]::UtcNow.AddSeconds(15)
    while (-not $process.WaitForExit(1000)) {
        if ([DateTime]::UtcNow -ge $deadline) { $manifest.timed_out=$true; break }
        if ([DateTime]::UtcNow -ge $nextProgress) {
            Write-Output "Client $($manifest.pid) remains active; bounded native test/focus evidence is pending."
            $nextProgress=[DateTime]::UtcNow.AddSeconds(15)
        }
    }
    if ($manifest.timed_out) {
        # Only this retained child handle is terminated; never kill by process name.
        $process.Kill()
        Assert-JourneyEvidence ($process.WaitForExit(10000)) 'Owned timed-out client did not exit after termination'
    }
    # Record the native outcome before attempting any report or redirected-file read.
    $process.WaitForExit()
    $process.Refresh()
    Assert-JourneyEvidence ($process.HasExited -and $null -ne $process.ExitCode) 'Owned native exit code unavailable'
    $manifest.native_exit_code = [int]$process.ExitCode
    $manifest.native_end_utc = $process.ExitTime.ToUniversalTime().ToString('o')
    $manifest.completed_utc = [DateTime]::UtcNow.ToString('o')
    Save-JourneyManifest
    Complete-JourneyRedirects $owned
    $manifest.redirects_drained=$true
    $manifest.completed_utc=[DateTime]::UtcNow.ToString('o')
    Assert-JourneyEvidence (-not $manifest.timed_out) '120-second client wrapper timeout; retained failure'
    $afterCode = @(Get-JourneyCodePaths)
    $afterAssets = @(Get-JourneyAssetPaths)
    Assert-JourneyEvidence (($afterCode -join "`n") -ceq ($codePaths -join "`n") -and ($afterAssets -join "`n") -ceq ($assetPaths -join "`n")) 'Source or asset inventory changed during client'
    foreach ($row in $manifest.inputs) { Assert-JourneyFileCurrent $row }
    $manifest.inputs_unchanged = $true
    $indexPath = Join-Path $reportDir 'index.json'
    $clientPath = Join-Path $savedDir 'result.json'
    $completed = [DateTime]::Parse($manifest.completed_utc).ToUniversalTime()
    $nativeOutputs = @($indexPath,$clientPath,$logPath,$stdout,$stderr)
    if ($Scenario -eq 'Teleport') { $nativeOutputs += Join-Path $savedDir 'teleport-preview.png' }
    if ($Scenario -eq 'Recovery') { $nativeOutputs += Join-Path $savedDir 'recovered-shore.png' }
    foreach ($path in $nativeOutputs) {
        Assert-JourneyFileFresh $path $started $completed
        $manifest.outputs += Get-JourneyFileRow $path
    }
    $index = Get-Content -LiteralPath $indexPath -Raw | ConvertFrom-Json
    $client = Get-Content -LiteralPath $clientPath -Raw | ConvertFrom-Json
    $log = Get-Content -LiteralPath $logPath -Raw
    foreach ($path in @($stdout,$stderr)) { Assert-JourneyNativeLogClean ([IO.File]::ReadAllText($path)) }
    $manifest.validation = Assert-JourneyClientCompletion $index $client $log $manifest.native_exit_code $manifest.pid $savedDir -Gangway:($Scenario -eq 'Gangway') -Teleport:($Scenario -eq 'Teleport') -Recovery:($Scenario -eq 'Recovery')
    Copy-Item -LiteralPath $clientPath -Destination (Join-Path $runDir 'client-result.json')
    Assert-JourneyEvidence ((Get-JourneyFileRow $clientPath).sha256 -ceq (Get-JourneyFileRow (Join-Path $runDir 'client-result.json')).sha256) 'Client evidence copy differs'
    $manifest.result='PASS'
} catch {
    $manifest.error=$_.Exception.Message
    $manifest.result='FAIL'
} finally {
    try {
        if ($null -ne $process) {
            if (-not $process.HasExited) {
                $process.Kill()
                Assert-JourneyEvidence ($process.WaitForExit(10000)) 'Owned cleanup did not observe native exit'
            }
            if ($process.HasExited -and $null -ne $process.ExitCode) {
                $manifest.native_exit_code=[int]$process.ExitCode
                $manifest.native_end_utc=$process.ExitTime.ToUniversalTime().ToString('o')
            }
            $manifest.process_still_running=-not $process.HasExited
            Complete-JourneyRedirects $owned
            $manifest.redirects_drained=$true
        }
    } catch {
        $manifest.result='FAIL'
        $manifest.finalization_errors += [pscustomobject]@{path='owned child/redirects';error=$_.Exception.Message}
        if (-not $manifest.error) { $manifest.error=$_.Exception.Message }
    } finally {
        if ($null -ne $owned) {
            # Faulted drains stay failures; dispose owned handles without losing the native outcome.
            foreach ($stream in $owned.Streams) { try { $stream.Dispose() } catch {} }
        }
        if ($null -ne $process) { try { $process.Dispose() } catch {} }
        $manifest.completed_utc=[DateTime]::UtcNow.ToString('o')
        try {
            # Retain readable outputs even on native failure; never infer acceptance from existence.
            $retainedOutputs = @($logPath,$stdout,$stderr,(Join-Path $reportDir 'index.json'),(Join-Path $savedDir 'result.json'))
            if ($Scenario -eq 'Teleport') { $retainedOutputs += Join-Path $savedDir 'teleport-preview.png' }
            if ($Scenario -eq 'Recovery') { $retainedOutputs += Join-Path $savedDir 'recovered-shore.png' }
            Add-JourneyOutputEvidence $manifest $retainedOutputs
        } finally {
            Save-JourneyManifest
        }
    }
}
Write-Output "$($manifest.result): $manifestPath"
if ($manifest.error) { Write-Output $manifest.error }
if ($manifest.result -cne 'PASS') { exit 1 }
exit 0
