[CmdletBinding()]
param(
    [string]$OutputFile = "",
    [switch]$RequireHmd
)

. "$PSScriptRoot\Common.ps1"

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Convert-PnpRecord {
    param([Parameter(Mandatory = $true)]$Device)

    return [ordered]@{
        status = [string]$Device.Status
        class = [string]$Device.Class
        friendlyName = [string]$Device.FriendlyName
        instanceId = [string]$Device.InstanceId
    }
}

function Get-AppManifestBuildId {
    param([Parameter(Mandatory = $true)][string]$ManifestPath)

    if (-not (Test-Path -LiteralPath $ManifestPath -PathType Leaf)) {
        return $null
    }
    $Match = Select-String -LiteralPath $ManifestPath -Pattern '^\s*"buildid"\s+"([0-9]+)"' |
        Select-Object -First 1
    if ($null -eq $Match) {
        return $null
    }
    return [string]$Match.Matches[0].Groups[1].Value
}

$ProjectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot ".."))
if ([string]::IsNullOrWhiteSpace($OutputFile)) {
    $OutputFile = Join-Path $ProjectRoot "Saved\Gates\G2_PSVR2_OPENXR\g2_host_probe.json"
}
$ResolvedOutput = [System.IO.Path]::GetFullPath($OutputFile)

$RuntimeRegistry = Get-ItemProperty -LiteralPath "HKLM:\SOFTWARE\Khronos\OpenXR\1" `
    -ErrorAction SilentlyContinue
$ActiveRuntime = if ($null -ne $RuntimeRegistry) {
    [string]$RuntimeRegistry.ActiveRuntime
}
else {
    ""
}
$SteamVrIsActiveRuntime = $ActiveRuntime -match '(?i)steamxr_win64\.json$'

$AllPresentPnp = @(Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue)
$PsvrCandidates = @($AllPresentPnp | Where-Object {
    $_.FriendlyName -match '(?i)PlayStation|PS\s*VR|PSVR|VR2|Sense' -or
    $_.InstanceId -match '(?i)VID_054C'
})
$SenseControllers = @($PsvrCandidates | Where-Object {
    $_.FriendlyName -match '(?i)Sense Controller'
})
$HmdCandidates = @($PsvrCandidates | Where-Object {
    $_.FriendlyName -match '(?i)(PlayStation|PS\s*VR|PSVR).*VR2|VR2.*(Headset|HMD)' -and
    $_.FriendlyName -notmatch '(?i)Sense Controller'
})
$AdapterCandidates = @($PsvrCandidates | Where-Object {
    $_.FriendlyName -match '(?i)(adapter|headset|hmd|PlayStation VR2)' -and
    $_.FriendlyName -notmatch '(?i)Sense Controller'
})

$VrProcesses = @(Get-Process vrserver, vrmonitor, vrcompositor -ErrorAction SilentlyContinue |
    Sort-Object ProcessName, Id | ForEach-Object {
        [ordered]@{
            processName = [string]$_.ProcessName
            id = [int]$_.Id
            startTime = if ($null -ne $_.StartTime) { $_.StartTime.ToUniversalTime().ToString("o") } else { $null }
        }
    })

$SteamRoot = "C:\Program Files (x86)\Steam"
$SteamVrManifest = Join-Path $SteamRoot "steamapps\appmanifest_250820.acf"
$Psvr2Manifest = Join-Path $SteamRoot "steamapps\appmanifest_2580190.acf"
$SteamVrBuildId = Get-AppManifestBuildId -ManifestPath $SteamVrManifest
$Psvr2BuildId = Get-AppManifestBuildId -ManifestPath $Psvr2Manifest

$DriverEvidence = [System.Collections.Generic.List[string]]::new()
$SteamLogDir = Join-Path $SteamRoot "logs"
if (Test-Path -LiteralPath $SteamLogDir -PathType Container) {
    $CandidateLogs = @(Get-ChildItem -LiteralPath $SteamLogDir -File -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^(vrserver|vrclient_psvr2_(overlay|dialog))' } |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 6)
    foreach ($Log in $CandidateLogs) {
        $Matches = @(Select-String -LiteralPath $Log.FullName -Pattern `
            'PlayStation VR2 HMD is not found|VRInitError_Init_HmdNotFound|VRInitError_Driver_Failed|playstation_vr2' `
            -ErrorAction SilentlyContinue | Select-Object -Last 8)
        foreach ($Match in $Matches) {
            $DriverEvidence.Add("$($Log.Name): $($Match.Line)")
        }
    }
}

$ComputerSystem = Get-CimInstance Win32_ComputerSystem
$OperatingSystem = Get-CimInstance Win32_OperatingSystem
$Processor = Get-CimInstance Win32_Processor | Select-Object -First 1
$VideoControllers = @(Get-CimInstance Win32_VideoController | ForEach-Object {
    [ordered]@{
        name = [string]$_.Name
        driverVersion = [string]$_.DriverVersion
        adapterRamBytes = [uint64]$_.AdapterRAM
    }
})
$Monitors = @($AllPresentPnp | Where-Object { $_.Class -eq 'Monitor' } | ForEach-Object {
    Convert-PnpRecord -Device $_
})

$HmdPresent = $HmdCandidates.Count -gt 0
$ControllerCount = $SenseControllers.Count
$ReadyForPhysicalG2 = $SteamVrIsActiveRuntime -and $HmdPresent -and $ControllerCount -ge 2

$Evidence = [ordered]@{
    schemaVersion = 1
    collectedAtUtc = [DateTime]::UtcNow.ToString("o")
    host = [ordered]@{
        computerName = [string]$env:COMPUTERNAME
        windowsCaption = [string]$OperatingSystem.Caption
        windowsVersion = [string]$OperatingSystem.Version
        windowsBuild = [string]$OperatingSystem.BuildNumber
        cpu = [string]$Processor.Name
        logicalProcessors = [int]$ComputerSystem.NumberOfLogicalProcessors
        ramBytes = [uint64]$ComputerSystem.TotalPhysicalMemory
        videoControllers = $VideoControllers
        monitors = $Monitors
    }
    openXr = [ordered]@{
        activeRuntime = $ActiveRuntime
        steamVrIsActiveRuntime = $SteamVrIsActiveRuntime
    }
    software = [ordered]@{
        steamVrBuildId = $SteamVrBuildId
        playStationVr2AppBuildId = $Psvr2BuildId
    }
    devices = [ordered]@{
        hmdPresent = $HmdPresent
        hmdCandidates = @($HmdCandidates | ForEach-Object { Convert-PnpRecord -Device $_ })
        adapterCandidates = @($AdapterCandidates | ForEach-Object { Convert-PnpRecord -Device $_ })
        senseControllerCount = $ControllerCount
        senseControllers = @($SenseControllers | ForEach-Object { Convert-PnpRecord -Device $_ })
        allPsvrCandidates = @($PsvrCandidates | ForEach-Object { Convert-PnpRecord -Device $_ })
    }
    steamVr = [ordered]@{
        running = $VrProcesses.Count -gt 0
        processes = $VrProcesses
        recentDriverEvidence = @($DriverEvidence)
    }
    gate = [ordered]@{
        readyForPhysicalG2 = $ReadyForPhysicalG2
        missing = @(
            if (-not $SteamVrIsActiveRuntime) { "SteamVRActiveOpenXRRuntime" }
            if (-not $HmdPresent) { "PSVR2HmdOrAdapter" }
            if ($ControllerCount -lt 2) { "TwoSenseControllers" }
        )
    }
}

New-Item -ItemType Directory -Force -Path (Split-Path -Parent $ResolvedOutput) | Out-Null
$Evidence | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $ResolvedOutput -Encoding utf8
Write-Host "PSVR2_HOST_PROBE_WRITTEN $ResolvedOutput"
Write-Host "PSVR2_HOST_PROBE_READY=$ReadyForPhysicalG2 HMD=$HmdPresent SENSE_CONTROLLERS=$ControllerCount STEAMVR_OPENXR=$SteamVrIsActiveRuntime"

if ($RequireHmd -and -not $ReadyForPhysicalG2) {
    throw "PSVR2 host is not ready for physical G2. Missing: $($Evidence.gate.missing -join ', ')"
}
