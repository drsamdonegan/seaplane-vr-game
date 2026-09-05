# Physical gangway source candidate — 2026-09-05

This B-only candidate adds a real six-part lifting mechanism. It has not been built
with Unreal, authored in a map, or run in a client. No departure, XR, performance or
visual gate is promoted. The fixed-world mooring constraint remains a development
fixture; compliant mooring and a solver-acknowledged mooring transition are still gaps.

## Controls and interlocks

While seated, moored, engine off, neutral and with grips released, **UseLeft** toggles
raise/lower (desktop left mouse button; the existing OpenXR candidate left trigger).
**M** alone releases or captures mooring; **I** alone starts/stops the engine. Raising
never releases mooring. Return requires M capture under the existing actual bow-socket
50 cm, heading, speed and attitude limits, then UseLeft lower, then X exit.

Departure requires measured **STOW**, all four native query/vehicle body transforms
matching all six scene components, and a fresh clearance query. Boarding/exit require
measured **BOARD** plus the existing actual head, capsule and floor checks. Old reviewed
gangway booleans are retained only for asset serialization and never authorize release.
An older boarding-only fixture without a mechanism can still board but cannot depart.
Removing a gangway that was bound at BeginPlay does not enable that legacy fallback.

Loss of focus, tracking, seat ownership, neutral controls or stable mooring stops motion
at the last verified pose. A new UseLeft press is required to resume after conditions
recover. A pose/body/asset-definition mismatch faults the mechanism. No flight force,
Chaos callback, input asset, control-router ownership or player teleport path changes.

## MCP authoring seam

Use `/Script/SeaplaneVR.SeaplaneGangway`. Set `Aircraft` and the aircraft's `Gangway`
to each other. Place **HingeRoot** once at Unreal cm
`(8065.000152587891, -15219.999694824219, 120.00000476837158)`, identity rotation/unit scale.
**MovingRoot** attaches to HingeRoot; all six mesh components attach to MovingRoot
with identity local transforms in BOARD. Do not leave duplicate static moving meshes.

| Native component | `/Game/SeaplaneVR/Island/NavRuntime_V1/` mesh |
|---|---|
| CrossarmRender | SM_NAV_Dock_Crossarm |
| CrossarmQuery | COLQ_SM_NAV_Dock_Crossarm |
| CrossarmVehicle | COLV_SM_NAV_Dock_Crossarm |
| BoardingStepRender | SM_NAV_Dock_BoardingStep_Proposed |
| BoardingStepQuery | COLQ_SM_NAV_Dock_BoardingStep_Proposed |
| BoardingStepVehicle | COLV_SM_NAV_Dock_BoardingStep_Proposed |

Each component keeps tag `navruntime-part:<exact mesh name>`. Render parts are visible,
NoCollision. Query parts are hidden, QueryOnly, `IslandTraversalQuery`. Vehicle parts
are hidden, QueryAndPhysics, `IslandAircraftSafety`. All are movable, non-simulating,
non-welded and do not generate overlaps. Query/vehicle meshes have actual
UseComplexAsSimple collision and no simple shapes. The runtime checks the live channel
responses, native body presence, exact asset paths, rigid frames and matching bounds.

STOW uses the frozen column-vector matrix `[[0,0,-1],[0,1,0],[1,0,0]]`: +X rotates to
+Z. The source hinge profile is `7908d1c39fe4847d0f45cb2f6b6620462b8c3218b8ec26cfb498a1654c7d0c11`.
R scene source commit `42e179a5408215acd1e0e8a10099e2f77fea6487` matches this seam.
It proposes 101 fixed mesh actors plus this one actor with six meshes. Actual source
bindings and saved map/component readbacks remain responsibilities of the MCP recipe.

Complete Blueprint/SCS-reconstructing actor property changes before configuring
current components. Actual create5 proved that a final `MooringSocketSource`
assignment with notification **NEVER** only survived immediate inspection: save/reload
lost the pointer. It is not a persistence solution. The native
`ResolveMooringSocketSource()` now enumerates current owned components and requires
one canonical `seaplane-part:Hull`, exact name `Hull`, direct PhysicsBody parent,
registration, NoCollision, no simulation and no auto-weld. The old pointer is
transient/deprecated and ignored. The real socket and reviewed rigid/position/rotation
checks still apply. Use the getter for immediate and reloaded readback; never assign
or accept the raw instance pointer as evidence.

Set the gangway/aircraft actor references after reconstructing edits and read them
back. Those actor references are distinct from SCS component instance pointers. The
saved create5 ClientBoarding scene is retained for an exact-byte, read-only legacy
identity audit after the native fix; no fourth scene generation or retagging is
authorized by that audit. `SeaplaneVR.Journey.MooringBinding` is the focused native
resolver test. Build, fresh editor reload and actual client proof are still required.

Motion is 30 degrees/s, at most 1.5 degrees per tick after a hitch. Each move is queried
in intervals no larger than 0.5 degrees using conservatively inflated midpoint boxes.
The source survey's 180-interval continuous bound is preserved. All actual object
colliders, plus each explorer head and tracked grip envelope, participate. The only
joint exception requires a whole static component to lie behind the hinge plane while
both moving solids remain in front throughout the arc (20 micrometre boundary tolerance).
There are no aircraft, apron-name or broad actor exclusions. These boxes can conservatively
refuse a tight but valid gap; actual imported geometry still needs client verification.

## Focused evidence and next execution

`SeaplaneVR.Journey.GangwayMath` checks matrix orientation, the complete sweep bound,
hinge separation, sphere clearance, hitch limits and authority/obstruction stops.
The same C++ compiled on the host passed **47/47** checks; wrong rotation, missing arc
inflation and authority bypass mutations each failed. See the archived
[host report](../audits/2026-09-05-gangway-source/host-math.json). This is not an Unreal build.

`SeaplaneVR.Journey.ClientGangway` is a separate rendered `ClientContext` identity.
It reuses ClientBoarding's mapped F release/re-press/calibration/pitch sequence, then
inserts a real owned query box, requires the prompt to identify that exact obstruction,
checks all six scene/four native poses remain fixed, removes the box and presses UseLeft
again. Every part must physically rotate. It then minimizes only its own actual game
window, observes real focus loss, Suspended explorer and Blocked gangway, and checks all
ten poses remain fixed for at least 1.5 seconds and three distinct frames while the real
mooring constraint remains valid. It never forges focus/state or restores the window.
Minimized-client timing is not a flight-clock/performance proof. All events retain numeric
poses, focus, states, mooring and completed physics sequence. Pose order is component-table
order, scene first and native immediately after each query/vehicle scene pose.

The current `L_JourneyClientFixture` lacks the physical gangway. Author a **separate**
gangway fixture with the same valid near-approach start, aircraft/input/water/clearance
contracts and the actual mechanism. The test refuses absent parts; it spawns only its
obstruction control. It does not create or repair the fixture. Preserve production shore
start and L_Island. Require a genuinely foreground/focused standalone window at startup.

After an authorized editor build, launch the exact authored map using:

```text
UnrealEditor.exe <project> <actual-fixture-package>?game=/Script/SeaplaneVR.SeaplaneJourneyGameMode -game -flat -NoHMD -windowed -ResX=1280 -ResY=720 -SeaplaneJourneyFixtureMap=<actual-fixture-package> -SeaplaneJourneyRunId=<new-safe-id> -ExecCmds="Automation RunTests SeaplaneVR.Journey.ClientGangway; Quit" -TestExit="Automation Test Queue Empty" -ReportExportPath=<new-report-dir> -log -abslog=<new-log-file>
```

Use a fresh evidence directory; native watchdog is 60 seconds and the process wrapper
should cap 120 seconds. Preserve actual exit/errors and the exact single test report
plus `Saved/Automation/JourneyClientGangway/<id>/result.json`. Do not use the unchanged
`run_journey_client.ps1` boarding validator for this different identity. The client emits
`JOURNEY_GANGWAY_COMPLETE`, not the boarding marker. No -NullRHI, unattended or focus override.

Integration requires G's already merged native prompt/HUD sources and existing HeadMountedDisplay
test dependency. This candidate adds SlateCore for `SWindow::Minimize`; preserve G's other
test module dependencies when merging. Installed UE5.8 APIs inspected: `GameViewportClient.h:362`,
`SWindow.h:929`, `BodyInstance.h:1187`, plus live collision/profile APIs. B deliberately does
not duplicate G's newer prompt files. Required-test manifests remain unchanged. Endpoint
STOW/BOARD, return/lower/exit, interruption recovery, physical Sense input and in-world visuals
still need separate actual client checks after the obstruction/focus test.
