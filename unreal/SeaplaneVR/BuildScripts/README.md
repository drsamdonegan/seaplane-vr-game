# Windows build entry points

Use an explicit `-EngineRoot` or the task-specific `SEAPLANE_UE_ROOT` environment
variable. The wrappers validate UE 5.8.2+ and propagate every native non-zero
exit code.

Typical candidate smoke:

```powershell
.\BuildScripts\InitializeProjectAssets.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8"
.\BuildScripts\AuditEngineAPI.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8"
.\BuildScripts\BuildEditor.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8"
.\BuildScripts\RunTests.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8"
.\BuildScripts\PackageWin64.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8" -Configuration Development
.\BuildScripts\RunPackagedTests.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8" -PackagedBuild .\LocalBuilds\Win64-Development
.\BuildScripts\LaunchVRDiagnostics.ps1 -PackagedBuild .\LocalBuilds\Win64-Development
```

Before the physical G2 run, capture the live host/adapter/controller state:

```powershell
.\BuildScripts\ProbePSVR2Host.ps1
.\BuildScripts\ProbePSVR2Host.ps1 -RequireHmd
```

The probe writes `Saved/Gates/G2_PSVR2_OPENXR/g2_host_probe.json`. The first
form always records evidence; the `-RequireHmd` form also fails unless SteamVR
is the active OpenXR runtime, a PSVR2 HMD/adapter is present, and both Sense
controllers are detected.

After migrating the untouched `/Game/VRTemplate` content, the preferred G1
entry point is:

```powershell
.\BuildScripts\ProveG1.ps1 -EngineRoot "C:\Program Files\Epic Games\UE_5.8"
```

It initializes/maps, validates the G0 artifact, builds, runs editor and packaged
Automation, packages Development, and proves a bounded desktop launch/clean exit.
It writes `Saved/Gates/G1_PROJECT_BASELINE/g1_automated_evidence.json` but
only records the Chaos regression as passed after both editor and packaged
`SeaplaneVR.Smoke.ChaosLifetime` complete. The manual introduced-warning review
remains unaccepted. `ScanUnrealLog.py` fails the automated portion on unambiguous crashes,
asserts/ensures, Blueprint or Automation failures, missing content, and all
project-owned warning/error categories; a full introduced-warning review remains
mandatory.

`LaunchVRDiagnostics.ps1 -Desktop` is the non-headset smoke. Development packages
own Automation/Gauntlet tests; Shipping packages own launch, manual PSVR2, soak,
and performance acceptance only.
