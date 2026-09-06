@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
cl /nologo /std:c++17 /EHsc /O2 /W4 /I"C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Source\SeaplaneVR\Public" /I"C:\Users\User\Desktop\seaplane-vr-game\gates\p3-aircraft-balance\worksheet-2" "C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Source\SeaplaneVR\Private\Flight\SeaplaneFlightKernel.cpp" "C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\Source\SeaplaneVR\Private\Flight\SeaplanePowerplant.cpp" "C:\Users\User\Desktop\seaplane-vr-game\unreal\SeaplaneVR\BuildScripts\Engineering\balance_probe.cpp" /Fe:"C:\Users\User\Desktop\seaplane-vr-game\gates\p3-aircraft-balance\worksheet-2\balance-probe.exe"
