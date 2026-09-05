# Client Chaos flight journey — source candidate, 2026-09-05

New exact test identity: `SeaplaneVR.Flight.ChaosJourney` (`ClientContext | ProductFilter`).
The four new files under `SeaplaneVRTests/Private/Flight/FlightChaosJourney*` depend on B's
compiled `1cdb36c` runtime seam. They do not modify the aircraft, plant, adapter, explorer,
existing `Flight.Smoke`, accepted thresholds, or exact coverage inventory. B already has
the required Engine/Json/SeaplaneVR dependencies. No Unreal build or engine test was run
while preparing this source. No host surrogate can pass this test.

The test opens `L_FlightTest` with its own test-only spectator GameMode to prevent a second
default aircraft/input writer. It requires an obstacle-free real client physics scene,
flat water at zero metres, full 3D degrees of freedom and an unlocked managed physics body.
It spawns the production `ASeaplaneAircraft` at Z=1m with an explicit instance of unchanged
production Data defaults. It never modifies mass, inertia, forces, lift or hydrodynamics.
The ordinary ScriptedPilot stays stopped. No transform/velocity edits occur after spawn.
The normal game world tick runs Chaos; the test never ticks or integrates the solver itself.

`FlightChaosJourneyPilot.h` copies the feedback driver from reviewed candidate `47c98dc`.
The new client test supplies measured completed body pose/velocity/Euler rates and elapsed
completed-physics time. It drives only `UFlightInputRouterComponent`. Once the circuit is
complete, approach/rollout force the driver command to throttle zero and engine off. This
retains the original unpowered landing requirement and may expose a plant/pilot failure;
there is no powered rescue, hidden reset, kinematic movement or time-schedule fallback.

The test waits for `bControlsReady`, checks completed scene/callback/identity/fault evidence
and consumes each new completed record once. The origin is the first observed completed
boundary before applying engine power. Controller integration and all flight deadlines use
that same completed simulation clock. Wall time only bounds startup (30s), stale output
(5s) and the whole attempt (600s). Lost readiness, generation/epoch changes, rejected output
or invalid deltas stop the run without reconfiguration or retry.

Required results retain or strengthen the previous smoke:

- Actual speed at least 40m/s and altitude at least 100m together by 60 simulation seconds.
- Nose-up attitude exceeds 5 degrees; real callback sequence exceeds 100.
- CG never below -3m; no nonfinite values or water-panel force clamps.
- An observed airborne 360-degree heading circuit, maintaining at least 75m and 35m/s.
- Engine-off return by 170 simulation seconds, with two continuous seconds of wet contact,
  |vertical speed| <=1.5m/s and |roll| <=10 degrees; engine cut precedes landing by >=5s.

This is a flight-plant/client regression, not shore boarding, Sense device input, authored
lagoon navigation, wave parity, visual quality or whole-game acceptance. The previous smoke
remains independently failing until actually fixed and rerun. The candidate feedback pilot
has not yet demonstrated this route in real Chaos 6DOF; engine-off flare, turn coordination
and the 170s landing deadline remain measured risks.

## Next bounded integration

Cherry-pick this test-only source commit onto B after `1cdb36c`. Build the editor target
with root's current flags, then run only the new exact client identity. Do not cherry-pick
the older pilot commit merely for this test: all driver code is test-local. The strict
canonical `run_flight_test.ps1` inventory does not yet contain the new identity; do not
loosen it or relabel the result as `Flight.Smoke`.

Illustrative root-owned direct client invocation after a successful build, using a new
run ID and a separate report directory (no call was made here):

```powershell
& $editor $project '/Game/SeaplaneVR/Maps/L_FlightTest' -game -unattended -nop4 -nosplash -nosound -nohmd -NullRHI -stdout -FullStdOutLogOutput '-ExecCmds=Automation RunTests SeaplaneVR.Flight.ChaosJourney;Quit' '-TestExit=Automation Test Queue Empty' '-SeaplaneChaosJourneyRunId=chaos-journey-01' '-ReportExportPath=<absolute separate report folder>' -log
```

The test itself reloads the isolated GameMode. Do not pass AutoFly, the legacy immediate
physics diagnostic, the old diagnostic pilot, waves or a null-mode configuration. Repeat
only after inspecting the first full trajectory and making a bounded source correction.

Evidence is under `Saved/Automation/FlightChaosJourney/<run-id>/`: `trajectory.csv` contains
every observed completed state plus the **next** router command; `result.json` contains
criteria times, extrema, actual engine version, PID, production Data properties and body/
physics settings. The command columns apply to the next world frame, not the just-completed
force sample. Source and binary hash binding belongs to the root-owned launch receipt.
Preserve the full Automation result, logs and files even on failure. Existing output
directories are refused; the test never overwrites earlier attempts.

## First actual client attempt and bounded preflight correction

B compiled the new test on its first build, then ran frozen source `494d594`. Attempt
`b-chaos-client-1` stopped before spawning any aircraft: the preflight treated
`GameplayDebuggerCategoryReplicator_0.RenderingComp`'s default collision flag as a physical
obstacle. The saved result has zero trajectory records, so it supplies no flight evidence.
The full attempt remains in B's `docs/audits/2026-09-05-chaos-client-execution/client-1`.

The corrected check follows installed UE 5.8 APIs: registered physics state, all component
physics objects, a scene read lock, and `VisitEveryShape` over actual particles' shapes.
Only a shape with `GetSimEnabled()` is an obstacle. It has no actor-name exclusions and
still detects static, dynamic and multi-body collision shapes. The spawned production
aircraft must itself have a simulation shape, providing a positive in-run consequence for
the same query. The source signatures are in `PhysicsObjectExternalInterface.h` and
`Chaos/PhysicsObjectInterface.h`; the engine's `PostProcessComponent.cpp` uses the same
external visitor pattern. Flight/pilot criteria and production physics are unchanged.
