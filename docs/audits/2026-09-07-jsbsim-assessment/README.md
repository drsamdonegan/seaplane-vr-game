# JSBSim fallback assessment — 2026-09-07

The library builds and its public model API can produce changing forces without
integrating another pose. **The fallback is not integrated or ready for the game.**
The stock Unreal wrapper did not build locally, and a control-filter timestep
mismatch prevents accepting it under our variable Chaos substeps. This is progress
on the overdue D-G5 assessment, with no new flight, PSVR2 or visual acceptance.

The [previous package and visual audit](../2026-09-07-pass3-checkpoint/README.md)
remains the current product assessment. The complete shore/flight/return journey,
realistic envelope, six visual rows and physical Sense/native90Hz acceptance remain
open. No production source, configuration, asset or scene changed in this assessment.
There was no Blender/Unreal scene mutation, new startup attempt or flight retry.

## Local results

Official upstream is pinned at
[`506773ad3790a5a621445631613faf51a15284e7`](https://github.com/JSBSim-Team/jsbsim/tree/506773ad3790a5a621445631613faf51a15284e7),
dated 2026-08-27. The clean upstream checkout is separate under
`gates/p3-jsbsim-assessment/upstream`; none of it is installed in the production project.

| Check | Result and limits |
|---|---|
| Official Windows DLL build | Release/x64, native0, 18.494s. 4,807 warning lines, principally DLL interface warnings; this is not a warning-free build. |
| Staging | All135 headers and416 aircraft/engine/system files match the source bytes. This is source staging, not UE cooking or a packaged-plugin pass. |
| UE5.8.2 wrapper attempt1 | Native6 at UHT: `FEngineCommand` collides with the installed engine's `UEngineCommand`. No C++ wrapper compile reached. |
| Wrapper attempt2 | Namespaced that reflected struct in three wrapper files. Native6: explicit property/function categories required in BuildPlugin's engine-module context. |
| Wrapper attempt3 | Added categories. Native6 because our patch changed an empty declaration to `UPROPERTY(Category = "JSBSim", )`. This last failure is our patch defect, not an upstream compatibility finding. |
| Fixed-step force probe | Native0 twice; two independent instances,10,800 steps each at1/180s. Same-step forces and moments match the arithmetic fixture; maximum force discrepancy2.8422e-14lbf. JSBSim location, attitude, velocity and rates remain exactly unchanged. |
| Variable-step diagnostic | Construct filter at1/180s, change executive step to1/360s, then execute180steps. Executive time0.5s but lag0.863911454 versus continuous reference0.632120559; absolute error0.231790895. Variable-step compatibility **fails**. |
| Production preservation | All130 active native source bindings,1081 Content packages and six unrelated tracked changes preserved. Strict current source/config/content/cooked/archive package verification passes. No package launch or acceptance implied. |

The wrapper sequence is **PARKED3/3**. The actual three failures and two attempted
source variants are retained. A separate
[corrected but unbuilt patch](raw/wrapper-next-pass-unbuilt.patch) restores the empty
`UPROPERTY()`; it has not passed UHT, C++ compilation, loading or packaging. Do not
call it compatible, apply it to production or run an unchanged fourth attempt.
The correction changes a reflected struct name; any later adoption must account
for serialized Blueprint references or redirects. No upstream demo assets were imported.

## Integration findings

The [stock movement component](https://github.com/JSBSim-Team/jsbsim/blob/506773ad3790a5a621445631613faf51a15284e7/UnrealEngine/Plugins/JSBSimFlightDynamicsModel/Source/JSBSimFlightDynamicsModel/Private/JSBSimMovementComponent.cpp)
runs an accumulated120Hz loop on the game tick and calls
`SetActorLocationAndRotation`. Its ground callback calls back into its Unreal
component/world. Attaching this as a second movement owner would conflict with
our Chaos integration and cannot satisfy the physics-thread contract.

The probe instead loads a resident `FGFDMExec` once, initializes once, and calls
the public auxiliary, control and aerodynamic models directly with supplied
kinematics. It does not call the full executive's `Run`, the propagator, propulsion,
ground reactions, accelerations or output in the evaluated loop. `IncrTime` advances
the executive clock. A deliberately simple, independently authored arithmetic XML
fixture tests dependencies and signs; it is **not an aircraft model or S.21 data**.
Atmosphere and location are fixed in this fixture. No Chaos callback or moving
world integration was tested, and no allocation instrumentation was enabled.
The0.017896s probe wall time is a diagnostic, not a VR performance measurement.

The direct API is a feasible integration route to investigate, not yet an accepted
production implementation. The retained source establishes these requirements:

- **One motion owner:** Chaos continues to integrate the body. Supply completed
  body kinematics and the shared water/wind sample to the resident air-model state;
  do not feed back an independently propagated JSBSim position.
- **One force sum:** export only aerodynamic forces and moments. Preserve our
  hydrodynamics, mass/inertia, powerplant, physical propeller moments, command
  arbitration and lifecycle barriers. Gravity, thrust, ground reaction and water
  buoyancy must not be added twice. Decide explicitly who owns each propwash term.
- **Axes and units:** JSBSim body coordinates are forward/right/down. Convert
  polar force `(x,y,z)` to `(x,y,-z)` and axial moment/rate to `(-x,-y,z)` for our
  forward/right/up basis. Use4.4482216152605N/lbf and1.3558179483314004Nm/(lbf ft).
  The probe verifies the reflected cross-product identity. Actual Unreal impulse
  and orientation tests are still required at the adapter boundary.
- **Moment reference:** `FGAerodynamics::GetMoments()` already adds the aero
  reference-point-to-CG arm. Configure the same physical CG or perform one explicit
  reference conversion; do not add our old aero arm a second time.
- **Time:** `SuspendIntegration()` sets executive dt to zero; it is not a suitable
  way to advance controls while merely disabling pose integration. The filter
  component caches dt at construction. A production XML/control design must avoid
  those incompatible cached-time components or update them correctly; changing
  executive dt alone is insufficient. Do not silently force a different Chaos clock.
- **Lifetime and thread work:** initialize/load/cache on the game thread, then give
  exclusive mutable model ownership to the solver context behind existing
  generation/epoch barriers. No XML load, property-string lookup, engine callback,
  logging, dynamic allocation or deletion belongs in a substep. This has not yet
  been instrumented or proven for an authored S.21 model.

The library ships with [LGPL2.1 text](raw/upstream-build-source.zip); the Unreal wrapper
contains an MIT notice. Model-resource notices are separate (the inspected c172x
model declares GPL and its own note). No generic aircraft resource is selected for
the game. A later dependency integration needs explicit notices/source/staging and
an independently authored, calibrated S.21 definition. The assessment retains the
exact source used for the local DLL; it makes no release-license acceptance claim.

## Evidence and continuation

[assessment.json](assessment.json) records scope and outcomes. The60 raw payloads
contain21,363,171bytes, including303 pinned upstream source files in a ZIP, exact
DLL/import library, native MSBuild/UAT logs, attempted wrappers, probe sources and
executables, staging manifests and the unchanged-production check. See
[payloads.json](payloads.json) for hashes. Raw attempt1's executable/log are historical;
the retained probe source includes the added timestep diagnostic used by attempt2.

The probe can be inspected/rebuilt independently with the included CMake project,
MSVC19.44.35228/Windows SDK10.0.26100 and the pinned staged library. Its archived
executable can be invoked with the absolute `raw/probe` directory as its sole
argument; `JSBSim.dll` must remain beside it. Do not interpret a passing arithmetic
probe as flying the production aircraft.

Follow GAME-RUNBOOK: this bounded fallback assessment is recorded before any more
custom-air tuning. Continue independent zone/player/clearance/recovery work while
preserving all existing caps. The later explicit integration work boundary must
resolve the diagnosed wrapper/timestep issues and prove the resident force provider,
actual Chaos lifetime/units, authored S.21 envelope and package before promoting the
fallback. No pass exit or cap reset is granted by this assessment. The user goal stays active.
