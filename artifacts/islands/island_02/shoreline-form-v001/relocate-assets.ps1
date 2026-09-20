$ErrorActionPreference='Stop'
if(@(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^(UnrealEditor|UnrealEditor-Cmd|blender|SeaplaneVR).*\.exe$'}).Count){throw 'Native owner remains'}
$formRepo=[IO.Path]::GetFullPath('C:/Users/User/Desktop/seaplane-vr-game')
$formSource=[IO.Path]::GetFullPath((Join-Path $formRepo 'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShorelineForm_V1Trial'))
$formTarget=[IO.Path]::GetFullPath('D:/SeaplaneVR-Authoring/new-island/assets/ShorelineForm_V1Trial')
if(-not $formSource.StartsWith($formRepo+[IO.Path]::DirectorySeparatorChar) -or $formSource -ne [IO.Path]::GetFullPath('C:/Users/User/Desktop/seaplane-vr-game/unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShorelineForm_V1Trial')){throw 'Unexpected source'}
if(-not $formTarget.StartsWith([IO.Path]::GetFullPath('D:/SeaplaneVR-Authoring/new-island/assets')+[IO.Path]::DirectorySeparatorChar) -or (Test-Path -LiteralPath $formTarget)){throw 'Unexpected or existing destination'}
if((Get-Item -LiteralPath $formSource).LinkType){throw 'Already linked; inspect first'}
$formBefore=@(Get-ChildItem -LiteralPath $formSource -File | ForEach-Object {@{name=$_.Name;sha256=(Get-FileHash -LiteralPath $_.FullName).Hash.ToLowerInvariant();bytes=$_.Length}})
if($formBefore.Count -ne 9){throw 'Expected exact nine asset files'}
Move-Item -LiteralPath $formSource -Destination $formTarget
New-Item -ItemType Junction -Path $formSource -Target $formTarget | Out-Null
foreach($formRow in $formBefore){if((Get-FileHash -LiteralPath (Join-Path $formSource $formRow.name)).Hash.ToLowerInvariant() -ne $formRow.sha256){throw 'Moved asset changed'}}
@{result='NATIVE_ASSET_STORAGE_RELOCATED_EXACT';source=$formSource;target=$formTarget;files=$formBefore;reason='New namespace was created on C by importer; relocate closed-editor files onto existing D authoring volume without changing project paths.'} | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $PSScriptRoot 'storage-relocated.json')
