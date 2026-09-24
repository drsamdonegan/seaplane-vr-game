$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$taskControl=Join-Path $taskRoot 'gates/mcp/aaa44-lagoon-readability-package-1'
$rows=Get-Content -LiteralPath (Join-Path $taskControl 'unrelated-before.json') -Raw | ConvertFrom-Json
foreach($row in $rows){
 $file=Join-Path $taskRoot $row.path
 if($row.path -in @('unreal/SeaplaneVR/Build/Windows/FileOpenOrder/CookerOpenOrder.log','unreal/SeaplaneVR/Build/Windows/FileOpenOrder/EditorOpenOrder.log')){
  $backup=Join-Path $taskControl ('preserved/'+$row.path)
  if((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw 'Backup changed'}
  if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){Copy-Item -LiteralPath $backup -Destination $file}
 }
 if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw "Unrelated file changed: $($row.path)"}
}
@{result='ALL_SEVEN_UNRELATED_FILES_EXACT';rows=$rows}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $taskControl 'unrelated-restored.json')
Write-Output 'All seven unrelated files match their prebuild hashes'
