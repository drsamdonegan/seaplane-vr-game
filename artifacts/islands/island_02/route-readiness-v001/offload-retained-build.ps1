$ErrorActionPreference = 'Stop'
$workspace = 'C:\Users\User\Desktop\seaplane-vr-game'
$source = [IO.Path]::GetFullPath((Join-Path $workspace 'gates\journey-package\build-cliff-foot10-1'))
$allowedSource = [IO.Path]::GetFullPath((Join-Path $workspace 'gates\journey-package')) + '\'
$targetRoot = [IO.Path]::GetFullPath('D:\SeaplaneVR-Authoring\new-island\retained-builds')
$target = [IO.Path]::GetFullPath((Join-Path $targetRoot 'build-cliff-foot10-1'))
if (-not $source.StartsWith($allowedSource, [StringComparison]::OrdinalIgnoreCase) -or
    -not $target.StartsWith($targetRoot+'\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Resolved target outside named roots' }
if (Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender','UnrealBuildTool*' -ErrorAction SilentlyContinue) { throw 'Native owner still active' }
if (Test-Path -LiteralPath $target) { throw 'Do not overwrite a retained build' }
$item = Get-Item -LiteralPath $source
if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Source is already offloaded' }
$links = @(Get-ChildItem -LiteralPath $source -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint })
if ($links.Count) { throw 'Inspect nested links before moving this tree' }
$before = @{}
foreach ($file in Get-ChildItem -LiteralPath $source -File -Recurse -Force) {
    $relative = $file.FullName.Substring($source.Length+1)
    $before[$relative] = @{bytes=$file.Length;sha256=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$freeBefore = (Get-PSDrive C).Free
@{source=$source;target=$target;files=$before;free_c_before=$freeBefore} | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'storage-before.json') -Encoding utf8
New-Item -ItemType Directory -Path $targetRoot -Force | Out-Null
# Both absolute trees are checked above; use native PowerShell end to end.
Move-Item -LiteralPath $source -Destination $target
New-Item -ItemType Junction -Path $source -Target $target | Out-Null
$after = @{}
foreach ($file in Get-ChildItem -LiteralPath $target -File -Recurse -Force) {
    $relative = $file.FullName.Substring($target.Length+1)
    $after[$relative] = @{bytes=$file.Length;sha256=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
}
if ($after.Count -ne $before.Count) { throw 'Moved file count differs' }
foreach ($key in $before.Keys) {
    if (-not $after.ContainsKey($key) -or $after[$key].bytes -ne $before[$key].bytes -or $after[$key].sha256 -ne $before[$key].sha256) { throw "Moved file differs: $key" }
}
@{result='HASH_IDENTICAL_RETAINED_BUILD_OFFLOAD';source=$source;target=$target;files=$after.Count;bytes=($before.Values | Measure-Object -Property bytes -Sum).Sum;free_c_before=$freeBefore;free_c_after=(Get-PSDrive C).Free} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'storage-result.json') -Encoding utf8
Get-Content -LiteralPath (Join-Path $PSScriptRoot 'storage-result.json')
