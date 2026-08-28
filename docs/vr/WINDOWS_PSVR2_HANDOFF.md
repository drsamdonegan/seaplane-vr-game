# Windows + PSVR2 execution handoff

This is the shortest safe path from the current source-complete Mac workspace to
the first hardware gate. Do not import the island or start gameplay tuning before
the untouched template passes.

## 1. Record the machine

Fill `DEVICE_MATRIX.md` with Windows build, CPU, RAM, GPU, driver, USB path,
DisplayPort path, Steam/SteamVR version/channel, PlayStation VR2 App version,
headset/controller firmware, and monitor topology. In SteamVR, select SteamVR as
the active OpenXR runtime, Direct Mode on, per-application resolution 100%, Auto
resolution off, and Motion Smoothing off for authoritative 90 Hz tests.

## 2. Install build prerequisites

- UE 5.8.2 candidate with C++ symbols/templates and Win64 support;
- identify that UE 5.7.4 can still be installed or built as the rollback scratch
  candidate; do not create production content in it;
- Visual Studio 2022: Desktop development with C++, Game development with C++,
  MSVC, current supported Windows SDK, and Unreal integration;
- Steam, stable SteamVR, and PlayStation VR2 App.

Set the task-specific engine location for the shell:

```powershell
$env:SEAPLANE_UE_ROOT = "C:\Program Files\Epic Games\UE_5.8"
```

## 3. Preserve the untouched VR Template

Create a temporary Blueprint VR Template project in UE 5.8.2. Migrate its entire
`/Game/VRTemplate` folder into `unreal/SeaplaneVR/Content`. Do not edit the source
template project or migrated assets. Then run:

```powershell
cd "<repo>\unreal\SeaplaneVR"
.\BuildScripts\InitializeProjectAssets.ps1
```

The editor script duplicates `VRTemplateMap` to immutable
`L_VRTemplateBaseline`, creates the seven project-owned blank maps at
`WorldToMeters=100`, and writes `Saved/Bootstrap/project_assets.json` with the
source-template and baseline SHA-256 values. A later run fails if either package
changed. Commit `.uasset`/`.umap` files through Git LFS only after the report is
reviewed.

Before building, require the generated maps and the exact G0 island bundle:

```powershell
py -3 .\BuildScripts\ValidateScaffold.py `
  --require-binary-assets `
  --artifact-dir ..\..\artifacts\island\island-893c4f9c0ecbbba7
```

## 4. Prove G1

The preferred all-in-one automated entry point is:

```powershell
.\BuildScripts\ProveG1.ps1
```

It stops on the first failed prerequisite/build/test/package/launch step and
writes `Saved/Gates/G1_PROJECT_BASELINE/g1_automated_evidence.json`. It
records the Chaos regression as passed only after
`SeaplaneVR.Smoke.ChaosLifetime` succeeds in editor and packaged Automation. The
introduced-warning log review still requires a human/agent decision.

The equivalent individual commands are:

```powershell
.\BuildScripts\BuildEditor.ps1
.\BuildScripts\RunTests.ps1
.\BuildScripts\PackageWin64.ps1 -Configuration Development
.\BuildScripts\RunPackagedTests.ps1 `
  -PackagedBuild .\LocalBuilds\Win64-Development
.\BuildScripts\LaunchVRDiagnostics.ps1 `
  -PackagedBuild .\LocalBuilds\Win64-Development `
  -Desktop -AutoExit -Wait -TimeoutSeconds 60
```

Attach command logs and Automation reports. Warnings introduced by the project,
Blueprint compile errors, missing maps, test discovery failure, package errors,
or a non-clean desktop launch keep G1 open.

`AuditEngineAPI.ps1` is only the preflight for the implemented Phase 1 Chaos
regression. On the exact installed patch, review its audited `FBodyInstance`,
physics write/barrier, mass/COM/inertia, and constraint APIs, then compile and run
the one-body `AddCustomPhysics` lifetime/recreation test required by section 1.5
of the main plan. Do not substitute the string-based API audit or static source
validation for the runtime result. Record the exact selected signatures in
`DECISIONS.md`.

## 5. Prove G2 on PSVR2

First launch `L_VRTemplateBaseline` from the package. Verify stereo/FOV, head pose,
floor, both controller Grip/Aim poses, grab, teleport, snap turn, dashboard focus,
controller reconnect, tracking loss/recovery, and clean exit. Use a fresh/default
SteamVR controller binding.

Only after the baseline passes, launch `L_VRDiagnostics`. Capture runtime name and
version, actual per-eye recommendation, session/focus transitions, left/right
interaction profile paths, all semantic inputs, Grip/Aim axes, vibration result,
and 90/120 Hz observations. Run ten cold launch/exit cycles. Save diagnostic JSON,
logs, and one short proof video.

If 5.8.2 has a reproducible engine-level failure in the untouched baseline, create
a separate 5.7.4 scratch VR Template and repeat only the smoke. Never open the 5.8
project in 5.7. If both engines fail, stop at G2 and diagnose the runtime/hardware.
