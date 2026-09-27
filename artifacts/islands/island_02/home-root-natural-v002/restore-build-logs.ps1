$ErrorActionPreference='Stop'
$taskRoot='C:/Users/User/Desktop/seaplane-vr-game'
$taskControl=Join-Path $taskRoot 'artifacts/islands/island_02/home-root-natural-v002'
$priorControl=Join-Path $taskRoot 'artifacts/islands/island_02/two-island-art-v001'
$rows=Get-Content -LiteralPath (Join-Path $priorControl 'unrelated-before.json') -Raw | ConvertFrom-Json
foreach($row in $rows){
 $file=Join-Path $taskRoot $row.path
 if($row.path -in @('unreal/SeaplaneVR/Build/Windows/FileOpenOrder/CookerOpenOrder.log','unreal/SeaplaneVR/Build/Windows/FileOpenOrder/EditorOpenOrder.log')){
  $backup=Join-Path $priorControl ('preserved/'+$row.path)
  if((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw 'Backup changed'}
  if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){
   # A mapped reader can prevent truncation while allowing atomic name replacement.
   # Preserve the generated output as the replacement backup; never kill its reader.
   $generated=Join-Path $taskControl ('postcook-'+[IO.Path]::GetFileName($file))
   # ReplaceFile requires a same-volume replacement. The control folder is a
   # D-backed junction while these two project logs remain on C.
   $replacement=$file+'.aaa214-replacement'
   $localGenerated=$file+'.aaa214-postcook'
   foreach($candidatePath in @($replacement,$localGenerated)){
    if(-not [IO.Path]::GetFullPath($candidatePath).StartsWith([IO.Path]::GetFullPath((Join-Path $taskRoot 'unreal/SeaplaneVR/Build/Windows/FileOpenOrder/')))){throw 'Unexpected restore path'}
   }
   if((Test-Path -LiteralPath $generated) -or (Test-Path -LiteralPath $replacement) -or (Test-Path -LiteralPath $localGenerated)){throw 'Inspect existing replacement evidence before retrying'}
   $generatedHash=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
   Copy-Item -LiteralPath $backup -Destination $replacement
   if((Get-FileHash -LiteralPath $replacement -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw 'Replacement mismatch'}
   [IO.File]::Replace([IO.Path]::GetFullPath($replacement),[IO.Path]::GetFullPath($file),[IO.Path]::GetFullPath($localGenerated),$true)
   if((Get-FileHash -LiteralPath $localGenerated -Algorithm SHA256).Hash -ne $generatedHash){throw 'Generated log mismatch'}
   # Retain the same-volume backup. Optional duplicate cleanup was blocked in
   # H211; restoring protected files does not require retrying that deletion.
   Copy-Item -LiteralPath $localGenerated -Destination $generated
   if((Get-FileHash -LiteralPath $generated -Algorithm SHA256).Hash -ne $generatedHash){throw 'Copied log mismatch'}
   @{result='GENERATED_LOG_DUPLICATE_RETAINED';local=$localGenerated;copy=$generated;sha256=$generatedHash.ToLowerInvariant();reason='Protected log restored; optional duplicate cleanup not attempted'} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $taskControl ('retained-'+[IO.Path]::GetFileName($file)+'.json'))
  }
 }
 if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.sha256){throw "Unrelated file changed: $($row.path)"}
}
@{result='ALL_19_UNRELATED_FILES_EXACT';rows=$rows}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath (Join-Path $taskControl 'unrelated-restored.json')
Write-Output 'All19unrelated files match their prebuild hashes'
