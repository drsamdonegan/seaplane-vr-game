param([string]$SessionName = 'aaa136-terrain-distance-native-1')
$ErrorActionPreference = 'Stop'
if ($SessionName -notmatch '^aaa136-terrain-distance-native-[0-9]+$') { throw 'Invalid session name' }
$root = 'C:\Users\User\Desktop\seaplane-vr-game'
$ownerPath = Join-Path $root ('gates\mcp\' + $SessionName + '\editor-process.json')
$firstOwner = Join-Path $root 'gates\mcp\aaa136-terrain-distance-native-1\editor-process.json'
$previousPath = if (Test-Path -LiteralPath $ownerPath) { $ownerPath } elseif (Test-Path -LiteralPath $firstOwner) { $firstOwner } else { Join-Path $root 'gates\mcp\aaa135-terrain-distance-native-2\editor-process.json' }
$previous = Get-Content -LiteralPath $previousPath -Raw | ConvertFrom-Json
if (Get-Process -Id $previous.pid -ErrorAction SilentlyContinue) { throw 'Previous editor still active' }
if (Get-Process UnrealEditor,blender,SeaplaneVR -ErrorAction SilentlyContinue) { throw 'Another GPU owner exists' }
if (Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue) { throw 'Authoring listener still active' }
$folder = Join-Path $root ('gates\mcp\' + $SessionName)
if (Test-Path -LiteralPath $folder) { throw 'Fresh owner folder already exists; inspect before retrying' }
$backing = 'D:\SeaplaneVR-Authoring\new-island\gates\' + $SessionName
New-Item -ItemType Directory -Path $backing | Out-Null
New-Item -ItemType Junction -Path $folder -Target $backing | Out-Null
$previous | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $folder 'previous-owner.json') -Encoding utf8
$arguments = @($previous.arguments | ForEach-Object { if ($_ -like '-abslog=*') { '-abslog="' + (Join-Path $folder 'editor.log') + '"' } else { $_ } })
$env:TEMP='D:\SeaplaneVR-Authoring\new-island\editor-temp'
$env:TMP=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force | Out-Null
$process = Start-Process -FilePath $previous.editor -ArgumentList $arguments -WorkingDirectory $root -WindowStyle Hidden -PassThru
$owner = @{ project=$previous.project; endpoint=$previous.endpoint; editor=$previous.editor; arguments=$arguments; pid=$process.Id; started=(Get-Date).ToUniversalTime().ToString('o'); previous_pid=$previous.pid }
$owner | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $ownerPath -Encoding utf8
$owner | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $folder 'editor-process.json') -Encoding utf8
$owner | ConvertTo-Json -Depth 8
