$ErrorActionPreference='Stop'
$taskStage=$PSScriptRoot
if(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue){throw 'Authoring owner remains'}
$editorExe='C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe'
$editorArgs=@('"C:/Users/User/Desktop/seaplane-vr-game/unreal/SeaplaneVR/SeaplaneVR.uproject"','/Game/SeaplaneVR/Maps/L_IslandJourney_V1','-NoHMD','-nosplash','-nosound','-unattended','-d3d11','-sm5',"-abslog=$taskStage/editor-integration.log")
$editorProc=Start-Process -FilePath $editorExe -ArgumentList $editorArgs -WindowStyle Hidden -PassThru
$null=$editorProc.Handle
@{pid=$editorProc.Id;exe=$editorExe;arguments=$editorArgs;started=$editorProc.StartTime.ToString('o')}|ConvertTo-Json -Depth 4|Set-Content "$taskStage/editor-integration-owner.json"
Write-Output "Editor owner $($editorProc.Id)"
$editorProc.WaitForExit();$editorProc.Refresh()
@{pid=$editorProc.Id;exit_code=$editorProc.ExitCode}|ConvertTo-Json|Set-Content "$taskStage/editor-integration-exit.json"
Write-Output "Editor exit $($editorProc.ExitCode)"
