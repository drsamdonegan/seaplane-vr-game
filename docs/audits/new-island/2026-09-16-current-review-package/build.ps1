$ErrorActionPreference='Stop'
$repo='C:/Users/User/Desktop/seaplane-vr-game'
$control=$PSScriptRoot
$buildRoot='D:/SeaplaneVR-Builds/new-island-v35-c26-review-1'
if(Test-Path -LiteralPath $buildRoot){throw 'Preserve existing build root'}
New-Item -ItemType Directory -Path $buildRoot | Out-Null
$scratch=Join-Path $buildRoot 'temp'
$cache=Join-Path $buildRoot 'cache'
New-Item -ItemType Directory -Path $scratch,$cache | Out-Null
$paths=@(
 'scripts/game/continuous_cliff_native.json',
 'scripts/game/lagoon_flight_review.py',
 'scripts/game/new_island_flight_review.py',
 'scripts/game/summarize_new_island_flight.py',
 'scripts/game/verify_eastern_cliff_native.py',
 'unreal/SeaplaneVR/Build/Windows/FileOpenOrder/CookerOpenOrder.log',
 'unreal/SeaplaneVR/Build/Windows/FileOpenOrder/EditorOpenOrder.log'
)
$rows=@(foreach($relative in $paths){
 $file=Join-Path $repo $relative
 $backup=Join-Path $control ('preserved/'+$relative)
 New-Item -ItemType Directory -Force -Path (Split-Path -Parent $backup) | Out-Null
 Copy-Item -LiteralPath $file -Destination $backup
 @{path=$relative;sha256=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()}
})
$rows | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $control 'unrelated-before.json')
$original=@{}
foreach($name in @('TEMP','TMP','UE-LocalDataCachePath')){$original[$name]=[Environment]::GetEnvironmentVariable($name,'Process')}
try {
 [Environment]::SetEnvironmentVariable('TEMP',$scratch,'Process')
 [Environment]::SetEnvironmentVariable('TMP',$scratch,'Process')
 [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$cache,'Process')
 @{scratch=$scratch;cache=$cache;source_head=(& git -C $repo rev-parse HEAD);started_utc=[DateTime]::UtcNow.ToString('o');process_environment_only=$true} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $control 'launch-environment.json')
 & (Join-Path $repo 'scripts/game/build_journey_package.ps1') -RunId new-island-v35-c26-review-1 -EngineRoot 'C:/Program Files/Epic Games/UE_5.8' -ArchiveDirectory (Join-Path $buildRoot 'archive') -NoUba
 if($LASTEXITCODE -ne 0){throw "Package wrapper failed: $LASTEXITCODE"}
} finally {
 foreach($name in $original.Keys){[Environment]::SetEnvironmentVariable($name,$original[$name],'Process')}
}
