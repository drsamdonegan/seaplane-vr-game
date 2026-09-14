# Local storage maintenance only; no authored file bytes or project paths change.
$ErrorActionPreference='Stop'
$workspace=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$sourceRoot=[IO.Path]::GetFullPath((Join-Path $workspace 'artifacts/islands/island_02'))
$storageRoot=[IO.Path]::GetFullPath('D:/SeaplaneVR-SourceStorage/island_02')
$names=@('massing-v012','massing-v013','massing-v014','massing-v015','canopy-v008','canopy-v009')
$auditPath=Join-Path $workspace 'docs/audits/new-island/2026-09-14-adjoining-geology/source-storage.json'

function Assert-Child([string]$path,[string]$parent){
    $absolute=[IO.Path]::GetFullPath($path)
    if(-not $absolute.StartsWith($parent+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){
        throw "Path outside declared directory: $absolute"
    }
    return $absolute
}
function Inventory([string]$directory){
    $result=@{}
    foreach($entry in Get-ChildItem -LiteralPath $directory -Recurse -Force){
        if(($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw "Nested link is outside scope: $($entry.FullName)"}
        if(-not $entry.PSIsContainer){
            $relative=$entry.FullName.Substring($directory.Length+1)
            $result[$relative]=@{bytes=$entry.Length;sha256=(Get-FileHash -LiteralPath $entry.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
        }
    }
    return $result
}
function Verify([hashtable]$expected,[hashtable]$actual){
    if($expected.Count -ne $actual.Count){throw 'File count mismatch'}
    foreach($key in $expected.Keys){
        if(-not $actual.ContainsKey($key) -or $expected[$key].sha256 -ne $actual[$key].sha256 -or $expected[$key].bytes -ne $actual[$key].bytes){
            throw "Copied bytes differ: $key"
        }
    }
}

if(@(Get-CimInstance Win32_Process -Filter "Name = 'UnrealEditor.exe' OR Name = 'blender.exe' OR Name = 'SeaplaneVR.exe'").Count){throw 'Close scene owners first'}
if(Test-Path -LiteralPath $auditPath){throw 'Preserve existing storage receipt'}
if(-not $sourceRoot.StartsWith($workspace+[IO.Path]::DirectorySeparatorChar)){throw 'Source root outside workspace'}
if(-not (Test-Path -LiteralPath $storageRoot)){New-Item -ItemType Directory -Path $storageRoot | Out-Null}
$rows=@()
foreach($name in $names){
    $source=Assert-Child (Join-Path $sourceRoot $name) $sourceRoot
    $destination=Assert-Child (Join-Path $storageRoot $name) $storageRoot
    $backup=Assert-Child (Join-Path $sourceRoot ($name+'.storage-copy-verified')) $sourceRoot
    $item=Get-Item -LiteralPath $source
    if(($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){
        # Resume only an interrupted copy with its original duplicate still intact.
        if($item.LinkType -ne 'Junction' -or [IO.Path]::GetFullPath(@($item.Target)[0]) -ne $destination -or -not (Test-Path -LiteralPath $backup)){
            throw "Unrecognized existing link: $source"
        }
        if(((Get-Item -LiteralPath $backup).Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'Backup must be an ordinary directory'}
        $manifest=Inventory $backup
        Verify $manifest (Inventory $destination)
    }else{
        if((Test-Path -LiteralPath $destination) -or (Test-Path -LiteralPath $backup)){throw 'Existing destination or backup requires inspection'}
        $manifest=Inventory $source
        Copy-Item -LiteralPath $source -Destination $destination -Recurse -Force
        Verify $manifest (Inventory $destination)
        # Rename only the checked source directory, then restore its exact public path.
        $null=Assert-Child ((Resolve-Path -LiteralPath $source).Path) $sourceRoot
        Rename-Item -LiteralPath $source -NewName ($name+'.storage-copy-verified')
        New-Item -ItemType Junction -Path $source -Target $destination | Out-Null
    }
    $link=Get-Item -LiteralPath $source
    if($link.LinkType -ne 'Junction' -or [IO.Path]::GetFullPath(@($link.Target)[0]) -ne $destination){throw 'Unexpected junction target'}
    Verify $manifest (Inventory $source)
    Verify $manifest (Inventory $backup)
    # This is the verified duplicate on C, never the linked destination on D.
    $resolvedBackup=Assert-Child ((Resolve-Path -LiteralPath $backup).Path) $sourceRoot
    if($resolvedBackup -ne $backup -or ((Get-Item -LiteralPath $backup).Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'Unsafe duplicate deletion target'}
    Remove-Item -LiteralPath $backup -Recurse -Force
    Verify $manifest (Inventory $source)
    $rows+=@{source=$source;storage=$destination;files=$manifest.Count;manifest=$manifest;verified_duplicate_removed=$true}
    $rows|ConvertTo-Json -Depth 9|Set-Content -LiteralPath (Join-Path $storageRoot 'progress.json') -Encoding UTF8
    Write-Output "Verified unchanged source path: $name ($($manifest.Count) files)"
}
$receipt=@{result='SOURCE_STORAGE_VERIFIED';project_paths_unchanged=$true;directories=$rows;free_c_bytes=(Get-PSDrive C).Free}
$receipt|ConvertTo-Json -Depth 10|Set-Content -LiteralPath $auditPath -Encoding UTF8
Write-Output "Source storage verified; C free bytes: $($receipt.free_c_bytes)"
