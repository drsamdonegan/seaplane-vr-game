$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$taskControl=Join-Path $taskRoot 'gates/mcp/aaa111-entrance-package-1'
$rows=Get-Content -LiteralPath (Join-Path $taskControl 'unrelated-before.json') -Raw | ConvertFrom-Json
foreach($row in $rows){
 $file=Join-Path $taskRoot $row.path
 if($row.path -in @('unreal/SeaplaneVR/Build/Windows/FileOpenOrder/CookerOpenOrder.log','unreal/SeaplaneVR/Build/Windows/FileOpenOrder/EditorOpenOrder.log')){
  $backup=Join-Path $taskControl ('preserved/'+$row.path)
  if((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw 'Backup changed'}
  if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){
   # A mapped reader can prevent truncation while allowing atomic name replacement.
   # Preserve the generated output as the replacement backup; never kill its reader.
   $generated=Join-Path $taskControl ('postcook-'+[IO.Path]::GetFileName($file))
   $replacement=Join-Path $taskControl ('restore-'+[IO.Path]::GetFileName($file))
   if((Test-Path -LiteralPath $generated) -or (Test-Path -LiteralPath $replacement)){throw 'Inspect existing replacement evidence before retrying'}
   Copy-Item -LiteralPath $backup -Destination $replacement
   if((Get-FileHash -LiteralPath $replacement -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw 'Replacement mismatch'}
   [IO.File]::Replace([IO.Path]::GetFullPath($replacement),[IO.Path]::GetFullPath($file),[IO.Path]::GetFullPath($generated),$true)
  }
 }
 if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw "Unrelated file changed: $($row.path)"}
}
@{result='ALL_19_UNRELATED_FILES_EXACT';rows=$rows}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $taskControl 'unrelated-restored.json')
Write-Output 'All19unrelated files match their prebuild hashes'
