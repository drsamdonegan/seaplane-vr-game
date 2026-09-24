$ErrorActionPreference='Stop'
$taskRoot=(Resolve-Path -LiteralPath 'C:/Users/User/Desktop/seaplane-vr-game').Path
$taskSource=(Resolve-Path -LiteralPath (Join-Path $taskRoot 'unreal/SeaplaneVR/Saved/Autosaves')).Path
$taskTarget=[IO.Path]::GetFullPath('D:/SeaplaneVR-Authoring/new-island/preserved-autosaves-aaa45')
if($taskSource -ne (Join-Path $taskRoot 'unreal/SeaplaneVR/Saved/Autosaves') -or -not $taskSource.StartsWith($taskRoot+[IO.Path]::DirectorySeparatorChar)){throw 'Unexpected source'}
if($taskTarget -ne 'D:\SeaplaneVR-Authoring\new-island\preserved-autosaves-aaa45' -or (Test-Path -LiteralPath $taskTarget)){throw 'Unexpected target'}
if((Get-Item -LiteralPath $taskSource).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Already linked'}
if(@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}).Count){throw 'Owner active'}
$taskItems=@(Get-ChildItem -LiteralPath $taskSource -Recurse -Force)
if(@($taskItems | Where-Object {$_.Attributes -band [IO.FileAttributes]::ReparsePoint}).Count){throw 'Nested link requires inspection'}
$taskFreeBefore=(Get-PSDrive C).Free
$taskRows=@($taskItems | Where-Object {-not $_.PSIsContainer} | ForEach-Object {@{path=$_.FullName.Substring($taskSource.Length+1);bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}})
if($taskRows.Count -ne 234){throw 'Inventory changed'}
Move-Item -LiteralPath $taskSource -Destination $taskTarget
New-Item -ItemType Junction -Path $taskSource -Target $taskTarget | Out-Null
foreach($taskRow in $taskRows){if((Get-FileHash -LiteralPath (Join-Path $taskSource $taskRow.path) -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskRow.sha256){throw ('Hash mismatch '+$taskRow.path)}}
$taskReceipt=@{result='AUTOSAVE_STORAGE_RELOCATED_EXACT';source=$taskSource;target=$taskTarget;rows=$taskRows;bytes=($taskRows|Measure-Object bytes -Sum).Sum;all_original_paths_preserved=$true;free_before=$taskFreeBefore;free_after=(Get-PSDrive C).Free}
$taskReceipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'autosave-relocation.json')
$taskReceipt | Select-Object result,bytes,free_before,free_after | ConvertTo-Json
