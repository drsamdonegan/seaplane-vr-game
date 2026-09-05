# Journey L1 visual assembly candidate

Source prepared 2026-09-05. Python syntax check only; engine execution is pending the
compiled Journey runtime and successful recovered-L1 import verification.

The fixed Unreal MCP operation `SeaplaneBuilderTools.make_journey_aircraft_visual` creates
`/Game/SeaplaneVR/Aircraft/Journey/BP_S21_Journey`, parent `SeaplaneJourneyAircraft`, with
28 tagged StaticMeshComponents. Tags are `seaplane-part:<canonical Model name>`; imported
asset names come from the pinned FBX Geometry connection profile. Source pivots are in
centimetres with Y reflected once. PropDisc retains its PropHub parent and local -10 cm X;
other parts attach to the native PhysicsBody at their source aircraft-space origins.

Each visual is movable, has unit scale and zero authored rest rotation, and disables
collision, simulation, welding and overlap generation. PropDisc is hidden in editor/game
pending a reviewed blurred-prop material. The recipe adds exactly one native
`SeaplaneAircraftPresentationComponent` to animate the visible controls and propeller
using completed telemetry. Its visual RPM remains a proxy, with no engine-RPM acceptance.
Runtime animation and rendering are still unverified.

Before mutation, source pins and all imported mesh bounds, triangle totals, section roles,
named UCX geometry and source metadata are checked. A new Blueprint is compiled explicitly,
then all 28 component references/transforms/parents/collision/visibility are read back before
save. An existing Blueprint is audited without replacement. Partial failures remain visible
and require inspection before repair. No map actor, traversal collider, data configuration,
input asset, reviewed anchor or gangway authorization is changed by this recipe.

Installed UE 5.8 source checked: `SubobjectDataSubsystem.h` exposes
`K2_GatherSubobjectDataForBlueprint`, `AddNewSubobject` and `RenameSubobject`;
`SubobjectDataBlueprintFunctionLibrary.h` exposes handle/data/template/parent queries;
`BlueprintEditorLibrary.h` exposes the boolean `CompileBlueprint` result. Runtime Python
readback and the rendered assembly still need verification. This is not a playability,
draw-call, headset or art-quality pass.
