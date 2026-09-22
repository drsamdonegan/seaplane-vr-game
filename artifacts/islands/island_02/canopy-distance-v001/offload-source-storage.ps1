$ErrorActionPreference='Stop'
$taskRoot='C:\Users\User\Desktop\seaplane-vr-game'
$taskSource=Join-Path $taskRoot 'blender'
$taskDestination='D:\SeaplaneVR-Authoring\workspace-storage\blender-aaa137'
$taskReceipt=Join-Path $taskRoot 'artifacts\islands\island_02\canopy-distance-v001\storage-offload.json'
if ([System.IO.Path]::GetFullPath($taskSource) -ne 'C:\Users\User\Desktop\seaplane-vr-game\blender') { throw 'Source outside named workspace folder' }
if ([System.IO.Path]::GetFullPath($taskDestination) -ne 'D:\SeaplaneVR-Authoring\workspace-storage\blender-aaa137') { throw 'Unexpected destination' }
if ((Get-Item -LiteralPath $taskSource).LinkType) { throw 'Inspect existing link before proceeding' }
if (Test-Path -LiteralPath $taskDestination) { throw 'Destination already exists; inspect before retry' }
if (Get-Process blender,UnrealEditor,git,SeaplaneVR -ErrorAction SilentlyContinue) { throw 'Concurrent owner active' }
if (@(Get-ChildItem -LiteralPath $taskSource -Recurse -Attributes ReparsePoint).Count) { throw 'Nested links require separate review' }
$taskFiles=@(Get-ChildItem -LiteralPath $taskSource -Recurse -File -Force)
if ($taskFiles.Count -ne 14) { throw 'Source inventory differs' }
$taskRows=@(foreach ($taskFile in $taskFiles) { [pscustomobject]@{relative=$taskFile.FullName.Substring($taskSource.Length+1);length=$taskFile.Length;sha256=(Get-FileHash -LiteralPath $taskFile.FullName -Algorithm SHA256).Hash.ToLowerInvariant()} })
[pscustomobject]@{result='HASHED_BEFORE_COPY';source=$taskSource;destination=$taskDestination;files=$taskRows} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $taskReceipt -Encoding utf8
New-Item -ItemType Directory -Path (Split-Path $taskDestination) -Force | Out-Null
Copy-Item -LiteralPath $taskSource -Destination $taskDestination -Recurse -Force
foreach ($taskRow in $taskRows) { if ((Get-FileHash -LiteralPath (Join-Path $taskDestination $taskRow.relative) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskRow.sha256) { throw 'Copied checksum differs' } }
if (@(Get-ChildItem -LiteralPath $taskDestination -Recurse -File -Force).Count -ne $taskRows.Count) { throw 'Copied inventory differs' }
foreach ($taskRow in $taskRows) { if ((Get-FileHash -LiteralPath (Join-Path $taskSource $taskRow.relative) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskRow.sha256) { throw 'Source changed during copy' } }
# Remove only the explicitly checked, fully copied workspace source. Its verified
# replacement is retained on D:, and the original path is restored immediately.
if ((Resolve-Path -LiteralPath $taskSource).Path -ne 'C:\Users\User\Desktop\seaplane-vr-game\blender') { throw 'Resolved source changed' }
if ((Resolve-Path -LiteralPath $taskDestination).Path -ne 'D:\SeaplaneVR-Authoring\workspace-storage\blender-aaa137') { throw 'Resolved destination changed' }
Remove-Item -LiteralPath $taskSource -Recurse -Force
New-Item -ItemType Junction -Path $taskSource -Target $taskDestination | Out-Null
foreach ($taskRow in $taskRows) { if ((Get-FileHash -LiteralPath (Join-Path $taskSource $taskRow.relative) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskRow.sha256) { throw 'Junction checksum differs' } }
$taskResult=[pscustomobject]@{result='BLENDER_SOURCE_OFFLOAD_HASH_VERIFIED';source=$taskSource;destination=$taskDestination;files=$taskRows;bytes=($taskRows | Measure-Object length -Sum).Sum;C_free_bytes=(Get-PSDrive C).Free;file_contents_changed=$false;original_path_preserved=$true}
$taskResult | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $taskReceipt -Encoding utf8
$taskResult | Select-Object result,bytes,C_free_bytes,file_contents_changed,original_path_preserved | ConvertTo-Json
