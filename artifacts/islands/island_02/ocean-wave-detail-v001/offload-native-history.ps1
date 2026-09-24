$ErrorActionPreference='Stop'
$taskWorkspace='C:/Users/User/Desktop/seaplane-vr-game'
$taskSourceRoot=[IO.Path]::GetFullPath((Join-Path $taskWorkspace 'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'))
$taskStorageRoot=[IO.Path]::GetFullPath('D:/SeaplaneVR-SourceStorage/native/Island02')
$taskReceipt=Join-Path $PSScriptRoot 'native-history-storage.json'
if(Test-Path -LiteralPath $taskReceipt){throw 'Inspect existing migration receipt'}
if(Get-Process UnrealEditor,UnrealEditor-Cmd,UnrealBuildTool,SeaplaneVR -ErrorAction SilentlyContinue){throw 'Native owners must be absent'}
$taskRows=@()
foreach($taskName in @('Massing_V20','Massing_V21','Massing_V15','Massing_V14','Massing_V11','Massing_V8','Massing_V7','Massing_V5')){
 $taskSource=[IO.Path]::GetFullPath((Join-Path $taskSourceRoot $taskName))
 $taskDestination=[IO.Path]::GetFullPath((Join-Path $taskStorageRoot $taskName))
 if(-not $taskSource.StartsWith($taskSourceRoot+[IO.Path]::DirectorySeparatorChar) -or -not $taskDestination.StartsWith($taskStorageRoot+[IO.Path]::DirectorySeparatorChar)){throw 'Migration outside intended roots'}
 $taskItem=Get-Item -LiteralPath $taskSource
 if($taskItem.LinkType -or (Test-Path -LiteralPath $taskDestination)){throw 'Inspect existing source link or destination'}
 $taskFiles=@(Get-ChildItem -LiteralPath $taskSource -File -Recurse | ForEach-Object {
  @{relative=[IO.Path]::GetRelativePath($taskSource,$_.FullName);sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant();bytes=$_.Length}
 })
 if(-not $taskFiles.Count){throw 'Empty migration target'}
 # Both resolved absolute roots and exact named directories were checked above.
 Move-Item -LiteralPath $taskSource -Destination $taskDestination
 New-Item -ItemType Junction -Path $taskSource -Target $taskDestination | Out-Null
 foreach($taskFile in $taskFiles){
  if((Get-FileHash -LiteralPath (Join-Path $taskSource $taskFile.relative) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskFile.sha256){throw 'Migrated file hash mismatch'}
 }
 $taskRows+=@{source=$taskSource;storage=$taskDestination;files=$taskFiles}
 @{result='IN_PROGRESS';rows=$taskRows}|ConvertTo-Json -Depth 8|Set-Content -LiteralPath $taskReceipt -Encoding utf8
}
@{result='NATIVE_HISTORY_RELOCATED_EXACTLY';rows=$taskRows;free_c=(Get-PSDrive C).Free}|ConvertTo-Json -Depth 8|Set-Content -LiteralPath $taskReceipt -Encoding utf8
Write-Output 'Historical island assets retained exactly through D-backed junctions.'
