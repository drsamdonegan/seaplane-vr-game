param([ValidateRange(1,3)][int]$Cycle=1)
$ErrorActionPreference='Stop'
$clientRoot=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$clientOutput=Join-Path $PSScriptRoot "client-$Cycle"
$clientId="b-chaos-client-$Cycle"
$clientProject=Join-Path $clientRoot 'unreal/SeaplaneVR/SeaplaneVR.uproject'
$clientEditor='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
$clientRuntime=Join-Path $clientRoot "unreal/SeaplaneVR/Saved/Automation/FlightChaosJourney/$clientId"
if((Test-Path -LiteralPath $clientOutput)-or(Test-Path -LiteralPath $clientRuntime)){throw 'Refusing to replace client evidence'}
if(@(Get-Process -Name UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue).Count){throw 'Engine already owned'}
New-Item -ItemType Directory -Path $clientOutput|Out-Null
$clientPaths=@($clientProject,$clientEditor,$MyInvocation.MyCommand.Path,(Join-Path $clientRoot 'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_FlightTest.umap'))
$clientPaths+=@(Get-ChildItem -LiteralPath (Join-Path $clientRoot 'unreal/SeaplaneVR/Source'),(Join-Path $clientRoot 'unreal/SeaplaneVR/Config') -File -Recurse|ForEach-Object FullName)
$clientPaths+=@(Get-ChildItem -LiteralPath (Join-Path $clientRoot 'unreal/SeaplaneVR/Binaries/Win64') -File|Where-Object {$_.Name-match 'UnrealEditor-SeaplaneVR.*\.dll$|UnrealEditor.modules|SeaplaneVREditor.target'}|ForEach-Object FullName)
$clientInputs=@($clientPaths|ForEach-Object{[ordered]@{path=$_;sha256=(Get-FileHash -LiteralPath $_).Hash}})
$clientStart=[DateTime]::UtcNow
$clientArgs=@(('"'+$clientProject+'"'),'/Game/SeaplaneVR/Maps/L_FlightTest?game=/Script/SeaplaneVRTests.SeaplaneFlightChaosJourneyGameMode','-game','-unattended','-nop4','-nosplash','-nosound','-NoHMD','-NullRHI','-stdout','-FullStdOutLogOutput','-ExecCmds="Automation RunTests SeaplaneVR.Flight.ChaosJourney;Quit"','-TestExit="Automation Test Queue Empty"',('-SeaplaneChaosJourneyRunId='+$clientId),('-ReportExportPath="'+(Join-Path $clientOutput 'report')+'"'),('-abslog="'+(Join-Path $clientOutput 'unreal.log')+'"'))
$clientProcess=Start-Process -FilePath $clientEditor -ArgumentList $clientArgs -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $clientOutput 'stdout.log') -RedirectStandardError (Join-Path $clientOutput 'stderr.log')
[ordered]@{pid=$clientProcess.Id;started_utc=$clientStart.ToString('o');arguments=$clientArgs;inputs=$clientInputs}|ConvertTo-Json -Depth 6|Set-Content (Join-Path $clientOutput 'launch.json') -Encoding utf8
Write-Output "CLIENT_OWNED_PID=$($clientProcess.Id)"
$clientDeadline=[DateTime]::UtcNow.AddSeconds(630)
while(-not $clientProcess.WaitForExit(1000)-and[DateTime]::UtcNow-lt$clientDeadline){}
$clientTimedOut=-not $clientProcess.HasExited
if($clientTimedOut){$clientProcess.Kill();$null=$clientProcess.WaitForExit(10000)}
$clientProcess.Refresh();$clientExit=$clientProcess.ExitCode
$clientUnchanged=@($clientInputs|Where-Object{(Get-FileHash -LiteralPath $_.path).Hash-cne$_.sha256}).Count-eq0
$clientIndex=Join-Path $clientOutput 'report/index.json'
$clientFresh=(Test-Path -LiteralPath $clientIndex)-and(Get-Item -LiteralPath $clientIndex).LastWriteTimeUtc-ge$clientStart
$clientTests=@();$clientExact=$false
if($clientFresh){$clientReport=Get-Content -LiteralPath $clientIndex -Raw|ConvertFrom-Json;$clientTests=@($clientReport.tests|Select-Object fullTestPath,state,errors,warnings,duration);$clientExact=$clientTests.Count-eq1-and$clientTests[0].fullTestPath-ceq'SeaplaneVR.Flight.ChaosJourney'}
$clientResultPath=Join-Path $clientRuntime 'result.json'
$clientRuntimeFresh=(Test-Path -LiteralPath $clientResultPath)-and(Get-Item -LiteralPath $clientResultPath).LastWriteTimeUtc-ge$clientStart
$clientResult=$null
if($clientRuntimeFresh){$clientResult=Get-Content -LiteralPath $clientResultPath -Raw|ConvertFrom-Json;New-Item -ItemType Directory -Path (Join-Path $clientOutput 'runtime')|Out-Null;Get-ChildItem -LiteralPath $clientRuntime -File|Copy-Item -Destination (Join-Path $clientOutput 'runtime')}
$clientPass=-not$clientTimedOut-and$clientExit-eq0-and$clientUnchanged-and$clientFresh-and$clientExact-and$clientRuntimeFresh-and$clientResult.result-ceq'PASS'-and$clientTests[0].state-ceq'Success'-and$clientTests[0].errors-eq0
$clientVerification=[ordered]@{scope='ISOLATED_REAL_CLIENT_FLIGHT_NOT_SHORE_OR_VISUAL_ACCEPTANCE';status=$(if($clientPass){'PASS'}else{'FAIL'});pid=$clientProcess.Id;started_utc=$clientStart.ToString('o');completed_utc=[DateTime]::UtcNow.ToString('o');exit_code=$clientExit;timed_out=$clientTimedOut;inputs_unchanged=$clientUnchanged;report_fresh=$clientFresh;runtime_fresh=$clientRuntimeFresh;exact_identity=$clientExact;tests=$clientTests;runtime_result=$clientResult;runtime_directory=$clientRuntime;inputs=$clientInputs}
$clientVerification|ConvertTo-Json -Depth 8|Set-Content (Join-Path $clientOutput 'verification.json') -Encoding utf8
[pscustomobject]$clientVerification|Select-Object status,pid,exit_code,timed_out,inputs_unchanged,tests,runtime_result|ConvertTo-Json -Depth 5
if(-not$clientPass){exit 1}
