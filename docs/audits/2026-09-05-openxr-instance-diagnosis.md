# OpenXR instance diagnosis — 5 September 2026

Read-only source/log/config inspection. No project, runtime registry, device settings or engine state changed. Actual PSVR2 headset readiness was not established by this inspection.

## Correction to the earlier blocker

The earlier “OpenXR requests 1.1 while the runtime supports 1.0” checkpoint is historical. The current log proves a successful OpenXR 1.0 instance on SteamVR/OpenXR 2.16.7. It then fails UE's instance conformance check, before successful headset system/session evidence. A version-setting change is therefore not a supported explanation or demonstrated fix for the current failure.

Exact excerpt from `C:/Users/User/Desktop/seaplane-vr-game/gates/cockpit-instance-recovery-editor-2.log`, lines 1004–1007:

```text
[2026.09.05-10.58.43:835][  0]LogHMD: xrCreateInstance succeeded with XR_API_VERSION_1_0
[2026.09.05-10.58.43:835][  0]LogHMD: xrCreateInstance created: 2355067465248
[2026.09.05-10.58.43:835][  0]LogHMD: Initialized OpenXR on SteamVR/OpenXR runtime version 2.16.7
[2026.09.05-10.58.43:835][  0]LogHMD: Warning: Instance does not support expected usage of xrStringToPath. Instance is not viable.
```

The source log is 320,672 bytes, SHA-256 `4971c41eda97d9fa98635d3e2d3cd4bcdf980f1e895161f9611d866391d2eb41`, last written `2026-09-05T11:01:45.9326801Z`. The excerpt is historical evidence from that editor process, not a current device probe.

## Installed UE 5.8 evidence

Paths below are relative to `C:/Program Files/Epic Games/UE_5.8/Engine/`.

| File | Lines | Observed behavior |
|---|---|---|
| `Plugins/Runtime/OpenXR/Source/OpenXRHMD/Private/OpenXRHMDModule.cpp` | 1027–1063 | Both API versions default enabled; reads `bIsOpenXR1_1Enabled` and `bIsOpenXR1_0Enabled` from `[/Script/OpenXRHMD.OpenXRHMDSettings]`. On `XR_ERROR_API_VERSION_UNSUPPORTED`, retries with OpenXR 1.0. |
| Same file | 32–36 | `xr.CheckOpenXRInstanceConformance` defaults true. Help states: “Some runtimes fail without a system attached at instance creation time.” This describes a possible cause, not measured headset absence. |
| Same file | 976–995 | For a SteamVR/OpenXR runtime, calls `xrStringToPath(Instance, "/user/head", ...)`; a result other than `XR_SUCCESS` returns false. The actual error code is not included in this warning. Extension `PostCreateInstance` callbacks follow the check and are not reached on this failure. |
| Same file | 146–151 | Applies CVars from the OpenXR settings section during module startup. |
| `Plugins/Runtime/OpenXR/Source/OpenXRHMD/Public/OpenXRHMDSettings.h` | 12–41 | Project-configurable OpenXR 1.0 and 1.1 booleans are real installed settings, both enabled by default. |

`OpenXRHMDModule.cpp`: 51,919 bytes, SHA-256 `afe13d76a2b3c79c5c66e8ee948c9219649a0733730f590ff90e7ba334a88967`.

`OpenXRHMDSettings.h`: 4,314 bytes, SHA-256 `5b7c0ca202c92b8e76c13d9208a482772828034bf731f0e573e10010804cc11e`.

No explicit OpenXR version or conformance override was found in the project's `Config/` or `Saved/Config/WindowsEditor/` files. The project diagnostics extension starts recording instance information in `Source/SeaplaneVROpenXRDiagnostics/Private/SeaplaneVROpenXRDiagnostics.cpp:23`; it does not intercept `xrCreateInstance` or UE's earlier conformance check.

## Runtime identity observed read-only

- `HKLM\SOFTWARE\Khronos\OpenXR\1`, value `ActiveRuntime`: `C:\Program Files (x86)\Steam\steamapps\common\SteamVR\steamxr_win64.json`.
- No alternative `ActiveRuntime` entry was returned at the checked HKLM WOW6432Node or HKCU equivalents. No `XR_RUNTIME_JSON`, `XR_API_LAYER_PATH`, `XR_ENABLE_API_LAYERS` or `XR_LOADER_DEBUG` override was present in this inspecting process's environment; this does not prove the earlier editor process had identical environment variables.
- The manifest declares runtime name `SteamVR`, `VALVE_runtime_is_steamvr: true` and library `bin\vrclient_x64.dll`. Its `file_format_version: 1.0.0` is a manifest format, not the runtime's supported OpenXR API version.
- Manifest: 168 bytes, SHA-256 `10469bd078bff1b81e106de79d7fad3b4803a7a540997c59e576daec70a1f984`.
- Resolved `SteamVR/bin/vrclient_x64.dll`: 4,966,040 bytes, SHA-256 `baa0119dffe6fef1803409a2417aac348791b71e2c718c32954d10533a623feb`.

## Next action and remaining limit

Keep the conformance check enabled. Establish that PSVR2 is ready in SteamVR, then start a fresh project XR run and collect actual system/session creation, headset poses and both Sense interaction profiles/actions. If the same check fails with a ready headset, collect the actual `XrResult` and corresponding runtime diagnostics before selecting a remedy. The present evidence does not establish a configuration-only fix, working PSVR2 tracking or a playable headset journey.
