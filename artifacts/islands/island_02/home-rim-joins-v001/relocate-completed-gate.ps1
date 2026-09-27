$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$taskOld=[IO.Path]::GetFullPath((Join-Path $taskRoot 'gates/journey-package/build-lagoon-compact-1'))
$taskStore=[IO.Path]::GetFullPath('D:/SeaplaneVR-Authoring/new-island/archived-build-gates/build-lagoon-compact-1')
$taskAllowed=[IO.Path]::GetFullPath((Join-Path $taskRoot 'gates/journey-package/'))
$taskStoreAllowed=[IO.Path]::GetFullPath('D:/SeaplaneVR-Authoring/new-island/archived-build-gates/')
if(-not $taskOld.StartsWith($taskAllowed) -or -not $taskStore.StartsWith($taskStoreAllowed)){throw 'Outside exact archive roots'}
if((Get-Item -LiteralPath $taskOld).LinkType -or (Test-Path -LiteralPath $taskStore)){throw 'Inspect existing relocation first'}
if((Get-Content -LiteralPath (Join-Path $taskOld 'package.json') -Raw | ConvertFrom-Json).result -ne 'PASS'){throw 'Historical build must be complete'}
if(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue){throw 'Close native owners before relocation'}
$taskRows=@(Get-ChildItem -LiteralPath $taskOld -File -Recurse | ForEach-Object {
 @{relative=[IO.Path]::GetRelativePath($taskOld,$_.FullName);bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
})
@{source=$taskOld;destination=$taskStore;files=$taskRows}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'completed-home-build-relocation-before.json')
Move-Item -LiteralPath $taskOld -Destination $taskStore
$null=New-Item -ItemType Junction -Path $taskOld -Target $taskStore
foreach($taskRow in $taskRows){
 $taskFile=Join-Path $taskOld $taskRow.relative
 if((Get-Item -LiteralPath $taskFile).Length -ne $taskRow.bytes -or (Get-FileHash -LiteralPath $taskFile -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskRow.sha256){throw 'Historical archive preservation mismatch'}
}
@{result='COMPLETED_BUILD_PRESERVED_AT_ORIGINAL_JUNCTION';source=$taskOld;destination=$taskStore;files=$taskRows.Count;bytes=($taskRows|Measure-Object -Property bytes -Sum).Sum}|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'completed-home-build-relocation.json')
Write-Output 'Completed historical build preserved on D; all file hashes match at original path.'
