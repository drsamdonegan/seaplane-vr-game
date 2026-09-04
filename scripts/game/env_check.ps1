# env_check.ps1 -- GAME-RUNBOOK section 1.3 as assertions. Writes gates\env.json. Exit 0 = all ok.
# Never kills anything: an UnrealEditor process is reported with its start time and command
# line so the agent can decide whether it is an orphan or another agent's live session.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$G = (Resolve-Path (Join-Path $here "..\..")).Path
$env = Get-Content (Join-Path $here "env.json") -Raw | ConvertFrom-Json
$checks = @()
function Check($name, $ok, $detail) { $script:checks += [pscustomobject]@{ check = $name; ok = [bool]$ok; detail = "$detail" } }

Check "ue.editor"   (Test-Path (Join-Path $env.ue "Binaries\Win64\UnrealEditor.exe"))     $env.ue
Check "ue.cmd"      (Test-Path (Join-Path $env.ue "Binaries\Win64\UnrealEditor-Cmd.exe")) ""
$ver = Join-Path $env.ue "Build\Build.version"
if (Test-Path $ver) { $v = Get-Content $ver -Raw | ConvertFrom-Json; Check "ue.version" ($v.MajorVersion -eq 5 -and $v.MinorVersion -eq 8) "$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion)" } else { Check "ue.version" $false "Build.version missing" }
Check "project"     (Test-Path $env.proj) $env.proj
Check "blender"     (Test-Path $env.blender) $env.blender
Check "seaplanes"   (Test-Path (Join-Path $env.seaplanes "tools\shot_stats.py")) $env.seaplanes
$py = & $env.python -c "import numpy, PIL, sys; print(sys.version.split()[0])" 2>&1
Check "python.numpy.pil" ($LASTEXITCODE -eq 0) "$py"
$lfs = & git lfs version 2>&1
Check "git.lfs"     ($LASTEXITCODE -eq 0) "$lfs"
$oxr = (Get-ItemProperty -Path 'HKLM:\SOFTWARE\Khronos\OpenXR\1' -ErrorAction SilentlyContinue).ActiveRuntime
Check "openxr.steamvr" ("$oxr" -like "*steamxr_win64.json") "$oxr"

# @() everywhere: in PowerShell 5.1 a null or single-object result has no reliable .Count
$procs = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -like "UnrealEditor*" })
$plist = @()
foreach ($p in $procs) { $plist += [pscustomobject]@{ pid = $p.ProcessId; started = $p.CreationDate; cmd = ($p.CommandLine -replace '"', '') } }
Check "ue.no_other_editor" ($procs.Count -eq 0) $(if ($procs.Count -gt 0) { "RUNNING: " + (($plist | ForEach-Object { "$($_.pid) $($_.cmd)" }) -join " | ") } else { "none" })

foreach ($repo in @($G, $env.seaplanes)) {
    $dirty = (& git -C $repo status --porcelain 2>$null | Measure-Object -Line).Lines
    $branch = & git -C $repo rev-parse --abbrev-ref HEAD 2>$null
    Check ("git." + (Split-Path $repo -Leaf)) $true "branch=$branch dirty=$dirty (dirty you did not make = another agent's work; log it, do not revert it)"
}

$checks | Format-Table -AutoSize | Out-String -Width 220 | Write-Output
New-Item -ItemType Directory -Force -Path (Join-Path $G "gates") | Out-Null
[pscustomobject]@{ checked_at = (Get-Date).ToString("s"); checks = $checks; unreal_processes = $plist } |
    ConvertTo-Json -Depth 5 | Set-Content (Join-Path $G "gates\env.json") -Encoding utf8
$bad = @($checks | Where-Object { -not $_.ok }).Count
Write-Output "ENV_CHECK failing=$bad"
exit $(if ($bad -eq 0) { 0 } else { 1 })
