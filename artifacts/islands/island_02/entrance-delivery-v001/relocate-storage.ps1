$ErrorActionPreference='Stop'
$waterRoot='C:/Users/User/Desktop/seaplane-vr-game/unreal/SeaplaneVR/Content/SeaplaneVR/Environment'
$waterTarget='D:/SeaplaneVR-Authoring/new-island/native-environment-assets'
if(@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}).Count){throw 'Close all asset/GPU owners before physical relocation'}
$waterNames=@('ShoreRocks_V1','ForestFloor_V1','CliffMaterialFinish_V2','BeachSurface_V1','ScannedLighting_V1','CoastalCrown_V1','LagoonReshape_V1','CliffMaterialFinish_V4','CoastalTree_V1','ScannedCliffs_V1','BeachDetail_V1','BeachStonePatch_V1')
$waterRows=@(foreach($name in $waterNames){
 $src=[IO.Path]::GetFullPath((Join-Path $waterRoot $name));$dst=[IO.Path]::GetFullPath((Join-Path $waterTarget $name))
 if(-not $src.StartsWith([IO.Path]::GetFullPath($waterRoot)+[IO.Path]::DirectorySeparatorChar) -or -not $dst.StartsWith([IO.Path]::GetFullPath($waterTarget)+[IO.Path]::DirectorySeparatorChar)){throw 'Path escaped explicit storage roots'}
 $item=Get-Item -LiteralPath $src
 if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or (Test-Path -LiteralPath $dst)){throw 'Already relocated; inspect receipt before retry'}
 $files=@(Get-ChildItem -LiteralPath $src -File -Recurse | ForEach-Object { @{name=[IO.Path]::GetRelativePath($src,$_.FullName);sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant();bytes=$_.Length} })
 @{source=$src;target=$dst;files=$files}
})
@{folders=$waterRows;free_c=(Get-PSDrive C).Free}|ConvertTo-Json -Depth 7|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'storage-before.json')
foreach($row in $waterRows){
 Move-Item -LiteralPath $row.source -Destination $row.target
 New-Item -ItemType Junction -Path $row.source -Target $row.target | Out-Null
 foreach($f in $row.files){if((Get-FileHash -LiteralPath (Join-Path $row.source $f.name) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $f.sha256){throw 'Relocated byte mismatch'}}
}
@{result='BYTE_EXACT_LOGICAL_PATHS_RETAINED';folders=$waterRows;free_c=(Get-PSDrive C).Free;scope='Physical storage relocation with all editor/runtime owners closed. No asset bytes or logical Unreal paths changed.'}|ConvertTo-Json -Depth 7|Set-Content -LiteralPath (Join-Path $PSScriptRoot 'storage-after.json')
Write-Output ('C free after relocation: '+(Get-PSDrive C).Free)
