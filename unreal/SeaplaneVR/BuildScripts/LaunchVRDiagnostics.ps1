param(
    [Parameter(Mandatory = $true)][string]$PackagedBuild,
    [switch]$Desktop,
    [switch]$Wait,
    [switch]$AutoExit,
    [ValidateRange(1, 3600)][int]$TimeoutSeconds = 60,
    [string]$LogFile = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
$Build = [System.IO.Path]::GetFullPath($PackagedBuild)
$Executable = Get-ChildItem -LiteralPath $Build -Filter "SeaplaneVR.exe" -Recurse -File |
    Select-Object -First 1
if ($null -eq $Executable) {
    throw "SeaplaneVR.exe was not found under $Build"
}
$Arguments = @("/Game/SeaplaneVR/Maps/L_VRDiagnostics", "-log", "-stdout")
if ($Desktop) {
    $Arguments += @("-nohmd", "-windowed", "-ResX=1280", "-ResY=720")
}
if ($AutoExit) {
    $Arguments += "-ExecCmds=Quit"
}
if (-not [string]::IsNullOrWhiteSpace($LogFile)) {
    $ResolvedLog = [System.IO.Path]::GetFullPath($LogFile)
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $ResolvedLog) |
        Out-Null
    $Arguments += "-abslog=`"$ResolvedLog`""
}
$Process = Start-Process -FilePath $Executable.FullName -ArgumentList $Arguments -PassThru
Write-Host "VR_DIAGNOSTICS_LAUNCHED PID=$($Process.Id) $($Executable.FullName)"
if (-not $Wait) {
    return
}

if (-not $Process.WaitForExit($TimeoutSeconds * 1000)) {
    Stop-Process -Id $Process.Id -Force -ErrorAction SilentlyContinue
    throw "Packaged diagnostic launch did not exit within $TimeoutSeconds seconds."
}
if ($Process.ExitCode -ne 0) {
    throw "Packaged diagnostic process exited with code $($Process.ExitCode)."
}
Write-Host "VR_DIAGNOSTICS_EXITED_CLEANLY PID=$($Process.Id)"
