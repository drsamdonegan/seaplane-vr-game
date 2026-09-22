$ErrorActionPreference='Stop'
$workspaceRoot=[IO.Path]::GetFullPath('C:/Users/User/Desktop/seaplane-vr-game')
$nativeRoot=[IO.Path]::GetFullPath('D:/SeaplaneVR-SourceStorage/native/Island02')
$rows=@()
foreach($name in @('BeachRemesh_V1Trial','BeachRemeshWater_V1Trial')){
 $source=[IO.Path]::GetFullPath((Join-Path $workspaceRoot ('unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/'+$name)))
 $target=[IO.Path]::GetFullPath((Join-Path $nativeRoot $name))
 if(-not $source.StartsWith($workspaceRoot+'\') -or -not $target.StartsWith($nativeRoot+'\')){throw 'Offload target outside declared roots'}
 $item=Get-Item -LiteralPath $source
 if($item.LinkType -or (Test-Path -LiteralPath $target)){throw 'Inspect existing source link or target before retrying'}
 $files=@(Get-ChildItem -LiteralPath $source -File)
 if(@(Get-ChildItem -LiteralPath $source -Directory).Count){throw 'Unexpected subdirectory'}
 $pins=@($files | ForEach-Object {@{name=$_.Name;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}})
 Move-Item -LiteralPath $source -Destination $target
 New-Item -ItemType Junction -Path $source -Target $target | Out-Null
 foreach($pin in $pins){if((Get-FileHash -LiteralPath (Join-Path $source $pin.name) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $pin.sha256){throw 'Offloaded asset changed'}}
 $rows+=@{source=$source;target=$target;files=$pins}
}
@{result='NATIVE_ASSET_OFFLOAD_EXACT';rows=$rows}|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $workspaceRoot 'artifacts/islands/island_02/beach-remesh-integration-v001/offload-native.json') -Encoding utf8
$rows|ConvertTo-Json -Depth 8
