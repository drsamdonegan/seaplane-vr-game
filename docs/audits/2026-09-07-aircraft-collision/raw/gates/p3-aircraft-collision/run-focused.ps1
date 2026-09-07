param([ValidateRange(1,3)][int]$Cycle=1)
$ErrorActionPreference='Stop'
$scope=$PSScriptRoot
$gameRoot=[IO.Path]::GetFullPath((Join-Path $scope '../..'))
$output=Join-Path $scope "focused-$Cycle"
if(Test-Path -LiteralPath $output){throw 'Retain previous focused evidence'}
if(Get-Process -Name 'UnrealEditor*' -ErrorAction SilentlyContinue){throw 'An editor is active'}
New-Item -ItemType Directory -Path $output | Out-Null
$files=@(Get-ChildItem -LiteralPath "$gameRoot/unreal/SeaplaneVR/Source" -File -Recurse)
$files+=Get-Item -LiteralPath "$gameRoot/unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll","$gameRoot/unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll"
$before=@($files|ForEach-Object{[ordered]@{path=$_.FullName;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash}})
$arguments=@('"'+$gameRoot+'/unreal/SeaplaneVR/SeaplaneVR.uproject"','/Engine/Maps/Entry','-unattended','-nop4','-NullRHI','-NoHMD','-nosplash','-stdout','-FullStdOutLogOutput',
 '-ExecCmds="Automation RunTests SeaplaneVR.Journey.MooringPolicy;Quit"',
 '-ReportExportPath="'+$output+'/report"','-TestExit="Automation Test Queue Empty"','-abslog="'+$output+'/unreal.log"')
$start=[DateTime]::UtcNow
$p=Start-Process -FilePath 'C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe' -ArgumentList $arguments -WindowStyle Hidden -PassThru -RedirectStandardOutput "$output/stdout.log" -RedirectStandardError "$output/stderr.log"
[ordered]@{pid=$p.Id;started_utc=$start.ToString('o');arguments=$arguments;inputs=$before}|ConvertTo-Json -Depth 5|Set-Content -LiteralPath "$output/launch.json" -Encoding utf8
$deadline=$start.AddSeconds(180)
while(-not $p.WaitForExit(1000) -and [DateTime]::UtcNow -lt $deadline){}
$timedOut=-not $p.HasExited
if($timedOut){$p.Kill();$p.WaitForExit()}
$p.Refresh();$nativeExit=$p.ExitCode
$unchanged=@($before|Where-Object{(Get-FileHash -LiteralPath $_.path -Algorithm SHA256).Hash -cne $_.sha256}).Count -eq 0
$report=Get-Content -LiteralPath "$output/report/index.json" -Raw|ConvertFrom-Json
$tests=@($report.tests|Select-Object fullTestPath,state,errors,warnings,duration)
$pass=-not $timedOut -and $nativeExit -eq 0 -and $unchanged -and $tests.Count -eq 1 -and $tests[0].fullTestPath -ceq 'SeaplaneVR.Journey.MooringPolicy' -and $tests[0].state -ceq 'Success' -and $tests[0].errors -eq 0 -and $tests[0].warnings -eq 0
$result=[ordered]@{result=$(if($pass){'PASS'}else{'FAIL'});pid=$p.Id;native_exit=$nativeExit;timed_out=$timedOut;inputs_unchanged=$unchanged;seconds=([DateTime]::UtcNow-$start).TotalSeconds;tests=$tests}
$result|ConvertTo-Json -Depth 5|Set-Content -LiteralPath "$output/verification.json" -Encoding utf8
$result|ConvertTo-Json -Depth 5
if(-not $pass){exit 1}
