<#
.SYNOPSIS
    The single interface for driving this project. One task, one verified result.

.DESCRIPTION
    Every operation here is:
      - invoked from the command line, never by a human clicking a menu item,
      - logged to Artifacts\Logs\<task>.log,
      - verified by EVIDENCE (log grep, NUnit XML, file size) and never by exit code alone.

    Unity.exe -batchmode exit codes are not reliably distinguishable, so nothing in this
    script trusts one. The official `unity` CLI does define its codes, and is preferred when
    it is on PATH, but it is not required.

    The editor version is read from ProjectSettings\ProjectVersion.txt, which is the ONLY
    place it is written down. A document that disagrees with the project is a preflight
    failure, not a comment.

    Windows PowerShell 5.1. Do not use pwsh-only syntax; pwsh is not installed here.

.EXAMPLE
    powershell -File tools\harness.ps1 -Task preflight
.EXAMPLE
    powershell -File tools\harness.ps1 -Task scene
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('preflight','compile','scene','shots','export','editmode','all','clean')]
    [string]$Task,

    [string]$Project = '',
    [string]$ExportRoot = '',
    [int]$TimeoutMin = 45,
    [switch]$Quiet
)

$ErrorActionPreference = 'Stop'

# $PSScriptRoot is not populated inside a param block under Windows PowerShell 5.1,
# so the project root is resolved here instead of as a parameter default.
if ([string]::IsNullOrWhiteSpace($Project)) {
    $here = Split-Path -Parent $MyInvocation.MyCommand.Path
    $Project = Split-Path -Parent $here
}

function Head([string]$t) { if (-not $Quiet) { Write-Host ''; Write-Host $t -ForegroundColor Cyan; Write-Host ('-' * $t.Length) -ForegroundColor DarkGray } }
function Ok  ([string]$t) { if (-not $Quiet) { Write-Host "  PASS  $t" -ForegroundColor Green } }
function Bad ([string]$t) { Write-Host "  FAIL  $t" -ForegroundColor Red }
function Note([string]$t) { if (-not $Quiet) { Write-Host "        $t" -ForegroundColor DarkGray } }
function Warn([string]$t) { Write-Host "  WARN  $t" -ForegroundColor Yellow }

$script:failed = $false
function Fail([string]$t) { Bad $t; $script:failed = $true }

$Artifacts = Join-Path $Project 'Artifacts'
$LogDir    = Join-Path $Artifacts 'Logs'
$ShotDir   = Join-Path $Artifacts 'Screenshots'
$TestDir   = Join-Path $Artifacts 'TestResults'
# Where the Unreal side reads the world from. One place, named here, so no C# file has to
# know anybody's directory layout -- the builder takes it on the command line.
if (-not $ExportRoot) {
    $ExportRoot = Join-Path (Split-Path -Parent $Project) 'seaplane-vr-game\exports\unity'
}
foreach ($d in @($Artifacts, $LogDir, $ShotDir, $TestDir)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Force -Path $d | Out-Null }
}

function Get-EditorVersion {
    $pv = Join-Path $Project 'ProjectSettings\ProjectVersion.txt'
    if (-not (Test-Path $pv)) { throw "No ProjectVersion.txt at $pv - is this a Unity project?" }
    $line = Select-String -Path $pv -Pattern '^m_EditorVersion:\s*(\S+)' | Select-Object -First 1
    if (-not $line) { throw "Could not parse m_EditorVersion from $pv" }
    return $line.Matches[0].Groups[1].Value
}

function Get-EditorExe {
    $v = Get-EditorVersion
    $exe = "C:\Program Files\Unity\Hub\Editor\$v\Editor\Unity.exe"
    if (-not (Test-Path $exe)) { throw "Editor $v is not installed at $exe" }
    return $exe
}

function Clear-StaleLock {
    # A batchmode run that dies leaves Temp\UnityLockfile with no process attached, and every
    # later task then fails a precondition claiming the editor is open. Unattended, that
    # wedges the whole run. Tell stale from real by whether a Unity process actually exists.
    $lock = Join-Path $Project 'Temp\UnityLockfile'
    if (-not (Test-Path $lock)) { return $true }
    $live = Get-Process Unity -ErrorAction SilentlyContinue
    if ($live) {
        Fail 'The Unity editor is OPEN on this project. Batchmode cannot take the lock. Quit Unity first.'
        return $false
    }
    Remove-Item $lock -Force -ErrorAction SilentlyContinue
    Warn 'Stale lockfile from a dead batchmode run; removed.'
    return $true
}

function Invoke-Unity {
    param([string]$Name, [string[]]$ExtraArgs)

    if (-not (Clear-StaleLock)) { return $null }

    $log = Join-Path $LogDir "$Name.log"
    if (Test-Path $log) { Remove-Item $log -Force }

    # No -nographics. Anything that renders produces a 4 KB black frame without a graphics
    # device, and a black frame looks exactly like a capture that ran.
    $a = @('-batchmode', '-projectPath', $Project, '-logFile', $log, '-accept-apiupdate') + $ExtraArgs

    Note "Unity $Name ..."
    $sw = [Diagnostics.Stopwatch]::StartNew()
    $proc = Start-Process -FilePath (Get-EditorExe) -ArgumentList $a -PassThru
    if (-not $proc.WaitForExit($TimeoutMin * 60 * 1000)) {
        try { $proc.Kill() } catch {}
        $sw.Stop()
        Fail "$Name timed out after $TimeoutMin min"
        return $log
    }
    $sw.Stop()
    Note ("{0} finished in {1}s (exit {2}, not trusted)" -f $Name, [int]$sw.Elapsed.TotalSeconds, $proc.ExitCode)
    return $log
}

function Assert-NoCompileErrors {
    param([string]$Log)
    if (-not (Test-Path $Log)) { Fail 'no log produced'; return }
    $errs = Select-String -Path $Log -Pattern 'error CS\d+' -ErrorAction SilentlyContinue
    if ($errs) {
        $uniq = $errs | ForEach-Object { $_.Line.Trim() } | Select-Object -Unique
        Fail ("{0} compile error(s):" -f $uniq.Count)
        $uniq | Select-Object -First 15 | ForEach-Object { Note $_ }
    } else {
        Ok 'compile     zero error CS'
    }
}

function Show-BuilderReport {
    param([string]$Log)
    # The builders print their derived numbers. Surface them: TRAPS says log the value
    # actually used, not the one you meant to set.
    $lines = Select-String -Path $Log -Pattern '\[island\]' -ErrorAction SilentlyContinue
    if ($lines) { $lines | ForEach-Object { Note ($_.Line -replace '^.*\[island\]\s*', '  ') } }
    $warn = Select-String -Path $Log -Pattern '\[island-warn\]' -ErrorAction SilentlyContinue
    if ($warn) { $warn | ForEach-Object { Warn ($_.Line -replace '^.*\[island-warn\]\s*', '') } }
}

# --------------------------------------------------------------------------- tasks

function Task-Preflight {
    Head 'preflight'
    $v = Get-EditorVersion
    if (Test-Path "C:\Program Files\Unity\Hub\Editor\$v\Editor\Unity.exe") { Ok "editor      $v installed" }
    else { Fail "editor      $v NOT installed" }

    # Licence. The old ProgramData\Unity_lic.ulf path is stale on current Personal licensing.
    $lic = Join-Path $env:LOCALAPPDATA 'Unity\licenses'
    if (Test-Path $lic) { Ok 'licence     local licence store present' }
    else { Warn 'No licence store found. If batchmode fails on licensing, sign into Unity Hub once.' }

    if (Get-Command unity -ErrorAction SilentlyContinue) {
        Ok 'unity CLI   on PATH'
    } else {
        Warn 'unity CLI not on PATH - using Unity.exe -batchmode for every task (supported, just noisier).'
    }

    Clear-StaleLock | Out-Null

    $manifest = Join-Path $Project 'Packages\manifest.json'
    if (Test-Path $manifest) {
        $m = Get-Content $manifest -Raw
        if ($m -match 'com\.unity\.render-pipelines\.universal') { Ok 'packages    URP in manifest' }
        else { Fail 'packages    URP missing from manifest' }
    } else { Fail 'packages    no manifest.json' }

    $cfg = Join-Path $Project 'Assets\Seaplanes\Settings\IslandConfig.asset'
    if (Test-Path $cfg) { Ok 'config      IslandConfig.asset present' }
    else { Warn 'config      IslandConfig.asset not built yet (the bootstrap task creates it)' }

    # The audit loop compares PAIRS. Without the frames on disk there is nothing to pair against.
    $refs = Join-Path $Project 'docs\reference'
    $n = 0
    if (Test-Path $refs) { $n = (Get-ChildItem $refs -Filter *.png -ErrorAction SilentlyContinue).Count }
    if ($n -ge 5) { Ok "reference   $n frame(s) on disk" }
    else { Warn "reference   only $n frame(s) in docs\reference - the paired audit cannot run without them" }

    $free = (Get-PSDrive -Name ($Project.Substring(0,1))).Free / 1GB
    if ($free -gt 8) { Ok ("disk        {0:F1} GB free" -f $free) }
    else { Fail ("disk        only {0:F1} GB free" -f $free) }
}

function Task-Compile {
    Head 'compile'
    $log = Invoke-Unity -Name 'compile' -ExtraArgs @('-quit')
    Assert-NoCompileErrors $log
}

function Task-Scene {
    Head 'scene'
    $log = Invoke-Unity -Name 'scene' -ExtraArgs @('-quit','-executeMethod','Seaplanes.EditorBuild.IslandSceneBuilder.BuildAll')
    Assert-NoCompileErrors $log
    if (-not (Test-Path $log)) { return }

    Show-BuilderReport $log
    if (Select-String -Path $log -Pattern 'ISLAND BUILD COMPLETE' -Quiet) { Ok 'scene       builder reported completion' }
    else { Fail 'scene       builder did not report completion' }

    $scene = Join-Path $Project 'Assets\Seaplanes\Scenes\Island.unity'
    if (Test-Path $scene) {
        $kb = [int]((Get-Item $scene).Length / 1KB)
        if ($kb -gt 4) { Ok "scene       Island.unity written ($kb KB)" } else { Fail "scene       Island.unity suspiciously small ($kb KB)" }
    } else { Fail 'scene       Island.unity missing' }
}

function Task-Export {
    Head 'export'
    # The export is an output of the config, like the scene is. It regenerates rather than
    # reading Island.unity, so it cannot go stale behind a scene nobody rebuilt.
    if (-not (Test-Path $ExportRoot)) { New-Item -ItemType Directory -Path $ExportRoot -Force | Out-Null }
    Get-ChildItem $ExportRoot -Recurse -File -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue

    $log = Invoke-Unity -Name 'export' -ExtraArgs @('-quit','-executeMethod','Seaplanes.EditorBuild.ExportBuilder.ExportAll','-exportRoot',$ExportRoot)
    Assert-NoCompileErrors $log
    if (-not (Test-Path $log)) { return }

    Show-BuilderReport $log
    if (Select-String -Path $log -Pattern 'ISLAND EXPORT COMPLETE' -Quiet) { Ok 'export      builder reported completion' }
    else { Fail 'export      builder did not report completion' }

    # Every payload checked for existence AND for a plausible size. A zero-byte glb is the
    # export equivalent of a black frame: it looks exactly like a run that worked.
    $want = @(
        @{ Name = 'island.glb';         MinKB = 1024 },
        @{ Name = 'seabed_height.exr';  MinKB = 256  },
        @{ Name = 'seabed_height.json'; MinKB = 0    },
        @{ Name = 'bedding_lut.exr';    MinKB = 8    },
        @{ Name = 'config_echo.json';   MinKB = 0    }
    )
    foreach ($f in $want) {
        $p = Join-Path $ExportRoot $f.Name
        if (-not (Test-Path $p)) { Fail ("export      {0} missing" -f $f.Name); continue }
        $kb = [int]((Get-Item $p).Length / 1KB)
        if ($kb -ge $f.MinKB) { Ok ("export      {0} ({1} KB)" -f $f.Name, $kb) }
        else { Fail ("export      {0} is only {1} KB, expected >= {2} KB" -f $f.Name, $kb, $f.MinKB) }
    }

    $csv = @(Get-ChildItem (Join-Path $ExportRoot 'scatter') -Filter *.csv -ErrorAction SilentlyContinue)
    if ($csv.Count -gt 0) {
        $rows = 0
        foreach ($c in $csv) { $rows += ((Get-Content $c.FullName | Measure-Object -Line).Lines - 1) }
        Ok ("export      {0} scatter CSVs, {1} instances" -f $csv.Count, $rows)
    } else { Fail 'export      no scatter CSVs written' }
}

function Task-Shots {
    Head 'shots'
    # Clear first. The vantage list changes, and PNGs from an older framing sit in the folder
    # looking exactly like current evidence.
    if (Test-Path $ShotDir) { Get-ChildItem $ShotDir -Filter *.png | Remove-Item -Force -ErrorAction SilentlyContinue }

    $log = Invoke-Unity -Name 'shots' -ExtraArgs @('-quit','-executeMethod','Seaplanes.EditorBuild.SceneScreenshotter.CaptureAll')
    Assert-NoCompileErrors $log
    if (-not (Test-Path $log)) { return }
    Show-BuilderReport $log

    $expected = 0
    $exp = Select-String -Path $log -Pattern 'VANTAGE COUNT (\d+)' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($exp) { $expected = [int]$exp.Matches[0].Groups[1].Value }

    $pngs = @(Get-ChildItem $ShotDir -Filter *.png -ErrorAction SilentlyContinue)
    if ($expected -gt 0 -and $pngs.Count -ne $expected) {
        Fail "shots       expected $expected PNG(s), found $($pngs.Count)"
    } elseif ($pngs.Count -eq 0) {
        Fail 'shots       no PNGs captured'
    } else {
        Ok "shots       $($pngs.Count) PNG(s) captured"
    }

    # A PNG under 20 KB is a black frame. It means the render had no graphics device, and it
    # is indistinguishable from a real capture until you open it.
    $black = @($pngs | Where-Object { $_.Length -lt 20KB })
    if ($black.Count -gt 0) {
        Fail "shots       $($black.Count) frame(s) under 20 KB - these are black, not renders"
        $black | Select-Object -First 8 | ForEach-Object { Note ("{0}  {1} KB" -f $_.Name, [int]($_.Length/1KB)) }
    } else {
        Ok 'shots       every frame over 20 KB'
    }
}

function Task-EditMode {
    Head 'editmode'
    $xml = Join-Path $TestDir 'editmode.xml'
    if (Test-Path $xml) { Remove-Item $xml -Force }
    $log = Invoke-Unity -Name 'editmode' -ExtraArgs @('-runTests','-testPlatform','EditMode','-testResults',$xml)
    Assert-NoCompileErrors $log

    # Parse the NUnit XML. The exit code from a batchmode test run is not something to trust.
    if (-not (Test-Path $xml)) { Fail 'editmode    no NUnit XML produced'; return }
    [xml]$r = Get-Content $xml
    $run = $r.'test-run'
    if (-not $run) { Fail 'editmode    NUnit XML has no test-run element'; return }
    $total  = [int]$run.total
    $passed = [int]$run.passed
    $failed = [int]$run.failed
    if ($failed -gt 0) {
        Fail "editmode    $failed of $total failed"
        $r.SelectNodes('//test-case[@result="Failed"]') | Select-Object -First 12 | ForEach-Object {
            Note ("{0}" -f $_.fullname)
            if ($_.failure -and $_.failure.message) { Note ("    {0}" -f ($_.failure.message.InnerText -replace '\s+',' ').Trim()) }
        }
    } elseif ($total -eq 0) {
        Fail 'editmode    zero tests ran - the filter or the asmdef is wrong'
    } else {
        Ok "editmode    $passed/$total passed"
    }
}

function Task-Clean {
    Head 'clean'
    foreach ($d in @('Library','Temp','obj')) {
        $p = Join-Path $Project $d
        if (Test-Path $p) { Remove-Item $p -Recurse -Force -ErrorAction SilentlyContinue; Note "removed $d" }
    }
    Ok 'clean       done'
}

switch ($Task) {
    'preflight' { Task-Preflight }
    'compile'   { Task-Compile }
    'scene'     { Task-Scene }
    'shots'     { Task-Shots }
    'export'    { Task-Export }
    'editmode'  { Task-EditMode }
    'clean'     { Task-Clean }
    'all'       { Task-Preflight; if (-not $script:failed) { Task-Compile }; if (-not $script:failed) { Task-Scene }; if (-not $script:failed) { Task-EditMode }; if (-not $script:failed) { Task-Shots } }
}

Write-Host ''
if ($script:failed) { Write-Host "RESULT: FAIL ($Task)" -ForegroundColor Red; exit 1 }
Write-Host "RESULT: PASS ($Task)" -ForegroundColor Green
exit 0
