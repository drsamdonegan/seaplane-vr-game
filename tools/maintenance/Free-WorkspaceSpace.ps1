# User-run cleanup: automatic tool approval blocked deletion during the session.
# Preserves the main project, current playable build, branches and dirty worktrees.
[CmdletBinding(SupportsShouldProcess=$true)]
param()
$ErrorActionPreference='Stop'
$mainRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$desktopRoot=Split-Path -Parent $mainRoot
if($mainRoot -ne 'C:\Users\User\Desktop\seaplane-vr-game'){throw 'This reviewed cleanup is for the named project only.'}
$busy=@(Get-CimInstance Win32_Process | Where-Object {
    $_.Name -match '^(UnrealEditor.*|UnrealBuildTool|ShaderCompileWorker|blender|Unity|SeaplaneVR)\.exe$' -or
    ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'AutomationTool|UnrealBuildTool')
})
if($busy.Count){throw 'Close Unreal, Blender, Unity, games and builds before cleanup.'}
$source=Join-Path $desktopRoot 'Seaplanes'
$record=Get-Content -LiteralPath (Join-Path $mainRoot 'artifacts/retired-repositories/Seaplanes-2026-09-10.json') -Raw | ConvertFrom-Json
$archive=Join-Path $mainRoot $record.archive
if((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne $record.archive_sha256){throw 'Retirement archive hash differs.'}
foreach($name in @('GAME-PLAN.md','GAME-RUNBOOK.md','GAME-STATE.md')){
    if(-not (Test-Path -LiteralPath (Join-Path $mainRoot ('docs/goals/'+$name)) -PathType Leaf)){throw 'Local planning migration missing.'}
}
$targets=@($source,
    (Join-Path $desktopRoot 'seaplane-vr-playtest/tools/psvr2/.local/packages'),
    (Join-Path $desktopRoot 'seaplane-vr-playtest/unreal/SeaplaneVR/Intermediate'),
    (Join-Path $desktopRoot 'seaplane-vr-boarding-spike/unreal/SeaplaneVR/Intermediate'))
$resolvedTargets=@()
foreach($target in $targets){
    $expected=[IO.Path]::GetFullPath($target)
    if(-not (Test-Path -LiteralPath $expected)){continue}
    $resolved=(Resolve-Path -LiteralPath $expected).Path
    if($resolved -ne $expected -or -not $resolved.StartsWith($desktopRoot+'\',[StringComparison]::OrdinalIgnoreCase) -or $resolved.StartsWith($mainRoot+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Unexpected cleanup target.'}
    if((Get-Item -LiteralPath $resolved).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Cleanup root is a link.'}
    if(@(Get-ChildItem -LiteralPath $resolved -Recurse -Force -Attributes ReparsePoint).Count){throw 'Nested link requires separate inspection.'}
    $resolvedTargets+=$resolved
}
if(Test-Path -LiteralPath $source){
    $files=@(Get-ChildItem -LiteralPath $source -Recurse -File -Force | Where-Object {-not $_.FullName.StartsWith($source+'\Library\',[StringComparison]::OrdinalIgnoreCase)})
    if($files.Count -ne @($record.files.PSObject.Properties).Count){throw 'Retired repository changed since backup.'}
    foreach($file in $files){
        $name=$file.FullName.Substring($source.Length+1).Replace('\','/')
        $entry=$record.files.PSObject.Properties[$name]
        if($null -eq $entry -or (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant() -ne $entry.Value.sha256){throw ('Unarchived changes: '+$name)}
    }
}
$before=(Get-PSDrive C).Free
foreach($target in $resolvedTargets){
    if($PSCmdlet.ShouldProcess($target,'Remove reviewed obsolete directory')){Remove-Item -LiteralPath $target -Recurse -Force}
}
Write-Output ('Free space: {0:N2} GiB; recovered this run: {1:N2} GiB' -f ((Get-PSDrive C).Free/1GB),(((Get-PSDrive C).Free-$before)/1GB))
