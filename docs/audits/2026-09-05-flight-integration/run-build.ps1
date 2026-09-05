param([ValidateRange(1,3)][int]$Cycle=1)
$ErrorActionPreference='Stop'
$integrationRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$integrationOutput=Join-Path $PSScriptRoot "build-$Cycle"
if(Test-Path -LiteralPath $integrationOutput){throw 'Refusing to overwrite build evidence'}
if(@(Get-Process -Name UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue).Count){throw 'Engine already owned'}
New-Item -ItemType Directory -Path $integrationOutput | Out-Null
$integrationInputs=@(Get-ChildItem -LiteralPath (Join-Path $integrationRoot 'unreal/SeaplaneVR/Source'),(Join-Path $integrationRoot 'unreal/SeaplaneVR/Config') -File -Recurse | ForEach-Object {[ordered]@{path=$_.FullName;sha256=(Get-FileHash -LiteralPath $_.FullName).Hash}})
$integrationStart=[DateTime]::UtcNow
$integrationProcess=Start-Process -FilePath powershell.exe -ArgumentList @('-NoProfile','-ExecutionPolicy','Bypass','-File',('"'+(Join-Path $integrationRoot 'unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1')+'"'),'-EngineRoot','"C:/Program Files/Epic Games/UE_5.8"','-Configuration','Development','-NoUba') -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $integrationOutput 'stdout.log') -RedirectStandardError (Join-Path $integrationOutput 'stderr.log')
[ordered]@{pid=$integrationProcess.Id;started_utc=$integrationStart.ToString('o');inputs=$integrationInputs}|ConvertTo-Json -Depth 5|Set-Content (Join-Path $integrationOutput 'launch.json') -Encoding utf8
Write-Output "BUILD_OWNED_PID=$($integrationProcess.Id)"
$integrationDeadline=[DateTime]::UtcNow.AddMinutes(10)
while(-not $integrationProcess.WaitForExit(1000)-and[DateTime]::UtcNow-lt$integrationDeadline){}
$integrationTimeout=-not $integrationProcess.HasExited
if($integrationTimeout){$integrationProcess.Kill();throw 'Build timeout; inspect owned descendants before retry'}
$integrationProcess.Refresh()
$integrationExit=$integrationProcess.ExitCode
$integrationUnchanged=@($integrationInputs|Where-Object{(Get-FileHash -LiteralPath $_.path).Hash-cne$_.sha256}).Count-eq0
[ordered]@{pid=$integrationProcess.Id;started_utc=$integrationStart.ToString('o');completed_utc=[DateTime]::UtcNow.ToString('o');exit_code=$integrationExit;inputs_unchanged=$integrationUnchanged}|ConvertTo-Json|Set-Content (Join-Path $integrationOutput 'result.json') -Encoding utf8
Get-Content (Join-Path $integrationOutput 'stdout.log') -Tail 45
Get-Content (Join-Path $integrationOutput 'stderr.log')
if($integrationExit-ne0-or-not$integrationUnchanged){exit 1}
