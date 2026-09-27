@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\psvr2\Launch-RepairPrototype.ps1" -Flat
if errorlevel 1 pause
