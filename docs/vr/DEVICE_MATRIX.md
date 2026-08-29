# Device matrix

Audit captured 2026-08-29 (Australia/Sydney). `G1_DESKTOP_BUILD` can proceed on
this machine; `G2_PSVR2_OPENXR` remains hardware-blocked until the headset is
connected and detected by the PlayStation VR2 SteamVR driver.

The repeatable host probe is `unreal/SeaplaneVR/BuildScripts/ProbePSVR2Host.ps1`.
Its latest machine-readable result is
`unreal/SeaplaneVR/Saved/Gates/G2_PSVR2_OPENXR/g2_host_probe.json`.

| ID | Platform | GPU / driver | Runtime | Headset / controllers | Status |
|---|---|---|---|---|---|
| DEV-WIN-01 | Windows 10 Home 22H2, build 19045.6466; Ryzen 7 5800X (8C/16T); 32 GB RAM | NVIDIA GeForce RTX 3070 8 GB; 560.94 / 32.0.15.6094 (2024-08-14) | SteamVR is the active system OpenXR runtime (`steamxr_win64.json`) | PS VR2 HMD not currently detected; both Sense controllers paired and reporting PnP OK | G1 development host ready; driver update recommended before G2 |
| DEV-MAC-01 | macOS 26.6.2 arm64 | Apple GPU / Metal | None | None | Blender and platform-independent validation only |

## Software and toolchain

| Component | Observed version / state | Gate impact |
|---|---|---|
| Unreal Engine | 5.8.2, CL 56702186, installed at `C:\Program Files\Epic Games\UE_5.8` | Selected candidate for G1/G2 |
| UE rollback | 5.7.4 not installed or otherwise identified on this workstation | Must be acquired only if 5.8.2 fails G2 |
| SteamVR | App 250820, build 23791826; stable branch; settings report 2.16.7 | Active OpenXR runtime |
| PlayStation VR2 App | App 2580190, build 19697519; product 3.2.0.3 | Installed |
| Visual Studio | Build Tools 2022 17.14.37 with MSVC and Windows 11 SDK 10.0.26100 | UE C++ builds available; full IDE Game Development with C++ / Visual Studio Tools for Unreal components are absent |
| Git LFS | Installed; repository objects pulled successfully | Source assets available |

## PS VR2 connection evidence

- SteamVR logs activate the `playstation_vr2` driver, then report
  `PlayStation VR2 HMD is not found` and `VRInitError_Driver_Failed (200)`.
- Historical USB device paths place the adapter/headset on the AMD USB root at
  `PCIROOT(0)#PCI(0801)#PCI(0003)#USBROOT(0)` (observed child ports 2, 4, and 6).
- The last known headset is PlayStation VR2 with a preferred 90 Hz refresh rate.
- HMD and controller firmware versions are not exposed while the headset is
  disconnected. Record them in the PlayStation VR2 App immediately before G2.
- Before G2, explicitly verify SteamVR resolution is manual 100% and motion
  smoothing is disabled; current disconnected state prevents an authoritative
  per-headset settings check.
- The 2026-08-29 20:29 AEST probe found SteamVR not running, no present HMD or
  adapter PnP candidate, both Sense controllers present, and SteamVR still set
  as the active OpenXR runtime. The gate reports only `PSVR2HmdOrAdapter` as
  missing.

## G2 reconnect checklist

1. Connect the PS VR2 adapter over DisplayPort and USB to the recorded AMD root;
   confirm the HMD appears in the PlayStation VR2 App.
2. Update the NVIDIA driver and record the installed version.
3. Record HMD and both Sense controller firmware versions.
4. Confirm SteamVR remains the active OpenXR runtime, stable branch, manual
   100% resolution, 90 Hz, and motion smoothing off.
5. Run `G2_PSVR2_OPENXR` and archive the OpenXR runtime, system, extension,
   interaction-profile, and recommended render-target diagnostics.
6. From `unreal/SeaplaneVR`, run
   `.\BuildScripts\ProbePSVR2Host.ps1 -RequireHmd` before launching either
   packaged G2 map. Do not proceed unless it passes.
