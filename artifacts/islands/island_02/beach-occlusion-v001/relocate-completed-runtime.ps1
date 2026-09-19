$ErrorActionPreference='Stop'
$aoWorkspace=[IO.Path]::GetFullPath('C:/Users/User/Desktop/seaplane-vr-game')
$aoRoot=Join-Path $aoWorkspace 'gates/journey-package'
$aoDestination=[IO.Path]::GetFullPath('D:/SeaplaneVR-Authoring/new-island/runtime-receipts')
$aoNames=@('runtime-foliage-normals-review-1','runtime-shore-integration-review-1','runtime-reef-clusters-review-1','runtime-shore-pattern-review-1','runtime-shelf-transition-review-1')
$aoManifest=Join-Path $PSScriptRoot 'runtime-receipt-relocation.json'
if(Test-Path -LiteralPath $aoManifest){throw 'Existing relocation receipt; inspect first'}
$aoBefore=(Get-PSDrive C).Free
$aoRows=@()
foreach($aoName in $aoNames){
 $aoSource=[IO.Path]::GetFullPath((Join-Path $aoRoot $aoName))
 $aoTarget=[IO.Path]::GetFullPath((Join-Path $aoDestination $aoName))
 if(-not $aoSource.StartsWith($aoRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase) -or -not $aoTarget.StartsWith($aoDestination+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){throw 'Resolved relocation path escaped its declared root'}
 $aoItem=Get-Item -LiteralPath $aoSource
 if($aoItem.LinkType -or (Test-Path -LiteralPath $aoTarget)){throw 'Preserve existing link or destination'}
 $aoProof=Get-Content -LiteralPath (Join-Path $aoSource 'result.json') -Raw | ConvertFrom-Json
 if($aoProof.result -ne 'PACKAGED_CAMERA_CAPTURE_PASS' -or $aoProof.exit_code -ne 0){throw 'Completed successful runtime required'}
 $aoLive=@(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^SeaplaneVR.*\.exe$' -and $_.CommandLine -like ('*'+$aoName+'*') })
 if($aoLive.Count){throw 'Review process still owns this receipt'}
 $aoChildren=@(Get-ChildItem -LiteralPath $aoSource -Recurse)
 if(@($aoChildren | Where-Object {$_.Attributes -band [IO.FileAttributes]::ReparsePoint}).Count){throw 'Nested reparse point not allowed'}
 New-Item -ItemType Directory -Path $aoTarget | Out-Null
 $aoFiles=@()
 foreach($aoFile in @($aoChildren | Where-Object {-not $_.PSIsContainer})){
  $aoRelative=[IO.Path]::GetRelativePath($aoSource,$aoFile.FullName)
  $aoCopy=Join-Path $aoTarget $aoRelative
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $aoCopy) | Out-Null
  $aoHash=(Get-FileHash -LiteralPath $aoFile.FullName -Algorithm SHA256).Hash
  Copy-Item -LiteralPath $aoFile.FullName -Destination $aoCopy
  if((Get-FileHash -LiteralPath $aoCopy -Algorithm SHA256).Hash -ne $aoHash){throw 'Copy hash mismatch'}
  $aoFiles+=@{path=$aoRelative;sha256=$aoHash.ToLowerInvariant();bytes=$aoFile.Length}
 }
 $aoRows+=@{source=$aoSource;target=$aoTarget;files=$aoFiles;state='copied_verified'}
 @{result='IN_PROGRESS';rows=$aoRows} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $aoManifest
 foreach($aoFile in $aoFiles){
  $aoOriginal=Join-Path $aoSource $aoFile.path
  if((Get-FileHash -LiteralPath $aoOriginal -Algorithm SHA256).Hash.ToLowerInvariant() -ne $aoFile.sha256){throw 'Original changed before relocation'}
  Remove-Item -LiteralPath $aoOriginal
 }
 foreach($aoDirectory in @($aoChildren | Where-Object {$_.PSIsContainer} | Sort-Object {$_.FullName.Length} -Descending)){
  if(@(Get-ChildItem -LiteralPath $aoDirectory.FullName -Force).Count){throw 'Directory not empty'}
  Remove-Item -LiteralPath $aoDirectory.FullName
 }
 if(@(Get-ChildItem -LiteralPath $aoSource -Force).Count){throw 'Root not empty'}
 Remove-Item -LiteralPath $aoSource
 New-Item -ItemType Junction -Path $aoSource -Target $aoTarget | Out-Null
 foreach($aoFile in $aoFiles){if((Get-FileHash -LiteralPath (Join-Path $aoSource $aoFile.path) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $aoFile.sha256){throw 'Original path verification failed'}}
 $aoRows[-1].state='original_path_verified'
}
$aoResult=@{result='COMPLETED_RUNTIME_RECEIPTS_RELOCATED_EXACT';rows=$aoRows;free_before=$aoBefore;free_after=(Get-PSDrive C).Free;active_editor_content_untouched=$true}
$aoResult | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $aoManifest
Write-Output ('Relocated '+$aoRows.Count+' completed review folders with hashes and original paths exact; free C: '+[math]::Round($aoResult.free_after/1MB,1)+' MB')
