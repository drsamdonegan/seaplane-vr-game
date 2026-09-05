# Production navigation scene candidate

This source-only candidate targets `/Game/SeaplaneVR/Maps/L_IslandJourney_V1`.
Create it by duplicating the saved current `L_Island` through Unreal MCP, then
make bounded changes in the duplicate. Keep `L_Island`, the isolated
`L_JourneyClientFixture`, default launch configuration, sky, water, lighting and
material assets unchanged. There is no scene mutation or playable/visual pass in
this preparation.

`navigation_scene_profile.py` derives `source-plan.json` from the frozen navigation
and boarding profiles. It plans **101 StaticMeshActors plus one gangway actor**,
holding exactly **107 mesh components: 36 render, 36 COLQ and 35 COLV**. Aircraft,
PlayerStart, route markers and future foliage are additional actors; 102 is not
the total map actor count.

The old `build_island_level.py` cannot assemble this candidate: it hardcodes the
old 22 sectors/26 props/44 COLQ/3 COLV, deletes every `gen:*` actor in cleanup and
recreates water/foliage. Do not run its cleanup/build or reuse its broad legacy
retirement logic. The candidate instead needs a current MCP snapshot identifying
each old terrain/prop/collider/foliage actor by exact UObject path, tags, mesh,
transform and component state. The last generated contract expects136 such
actors (22+26+44+3+41), with the two `gen:sea` actors retained. Reconcile any
current difference before mutation. This count is a preflight expectation, not
permission to select arbitrary actors by tag or to delete unlisted actors.

The concrete next authoring sequence is:

1. Finish the full107 saved-package and fresh-editor correspondence collection.
   Bind its receipt and current107 package hashes. In the loaded source map,
   capture the exact retirement set and every protected actor/component state,
   including sky sphere, sky/light actors, postprocess, GEN_Sea/GEN_DeepOcean,
   their material overrides and any MPC state. Record source map and all affected
   material package hashes. Treat any active diagnostic pawn/old aircraft/start
   as a separate reviewed selection; do not let it silently coexist with the
   new Journey aircraft. The old level audit is historical and cannot supply
   these current selections.
2. Duplicate the source map to the fixed candidate destination, save explicitly,
   reload and prove the copy contains the expected state. Refuse a pre-existing
   unrelated candidate or partial authoring state. The recipe must not edit
   source packages or their provenance. Retain the initial duplicate as a
   checkpoint before replacing the recorded old actor set.
3. In the copy, retire exactly the audited136 old world actors. Spawn the101
   fixed records at identity transform, scale1. Their saved vertices already
   contain final world coordinates in centimetres. Assign current limestone and
   sand material instances by exact imported source slot names. Supply an
   explicitly reviewed wood material for `MAT_Dock_Wood`; there is no Bark
   fallback and the candidate deliberately leaves that binding unresolved.
   Preserve material assets; use component overrides. Read actual slot counts
   and names before any assignment.
4. Spawn B's world-anchored gangway actor and bind exactly the six moving
   records. These are Crossarm and BoardingStep render/COLQ/COLV peers, with
   identity local transforms. Apply the hinge only once on the actor at
   `(8065.0001526,-15219.9996948,120.0000048)`cm. All six components must follow
   the same BOARD/STOW pose. B owns `/Script/SeaplaneVR.SeaplaneGangway`: actor
   root `HingeRoot`, child `MovingRoot`, then CrossarmRender/Query/Vehicle and
   BoardingStepRender/Query/Vehicle. The plan names all six native components and
   matching `navruntime-part:<mesh>` tags. Bind gangway.Aircraft and
   aircraft.Gangway bidirectionally. Class compilation, occupancy/sweeps and
   actual runtime readback remain pending. UseLeft requests the seated/moored,
   hands-free toggle; M requests mooring separately. No reviewed-state boolean
   substitutes for this actor's measured state.
5. Reuse the reviewed Journey visual derivative, traversal mesh, input config,
   anchors and real MooringSocket from the current boarding recipe. Place the
   physics body at `(8665.0001526,-15569.9996948,11.6670009)`cm, yaw90, from the
   boarding profile. Start moored with BOARD deployed and departure blocked.
   Move the PlayerStart to the source beach floor marker plus its88cm capsule
   half-height: approximately `(7965,-19000,211.1)`cm, yaw90. Set only the copy's
   WorldSettings to JourneyGameMode/world-to-metres100. Actual floor and capsule
   sweeps must validate this source-derived starting pose.
6. Save/reload the candidate, verify each component's mesh, transform, slot
   assignment, visibility, shadow/collision responses, mobility and membership.
   Verify every protected source asset hash and every unselected copied actor
   state stayed unchanged. A subsequent fresh-editor audit must prove saved
   state. Do not promote the new map to the default until the actual shore,
   boarding, gangway, fullworld flight/return and visual checks are complete.

Static COLQ is hidden/non-rendering, nonsimulating UseComplexAsSimple with
`IslandTraversalQuery`: QueryOnly, blocking Pawn/Visibility/VRHand and ignoring
AircraftBody/PhysicsBody/Camera. COLV uses `IslandAircraftSafety`: QueryAndPhysics,
blocking AircraftBody/PhysicsBody and ignoring Pawn/Visibility/VRHand/Camera.
Render components have NoCollision. Read back each explicit channel; a profile
name alone previously failed to establish actual component collision. Gangway
components are Movable and nonsimulating, while the other101 remain Static.

The pinned STOW matrix maps local+X to world+Z: a deck point510cm beyond the hinge
rises510cm, rather than folding below water. Avoid guessing Euler handedness.
Source and native contracts provide bounds in both poses. Runtime departure must
use B's current pose/occupancy readback. The old editor boolean
`bReviewedGangwayStowed` cannot substitute for actual BOARD→retract→STOW motion.
Any occupant/head/hand entering the swept region must block/reverse or safely
stop retraction according to the native policy. Moor release remains unavailable
until STOW, clear volume, seated controls and neutral-reset conditions hold.

The source shore route is43.6831m along the pinned waypoints, from the beach through
BeachRamp/Neck/HingeApron/Crossarm to boarding. Check the entire capsule path,
seams and height transitions with actual COLQ, then the return/exit path. The
departure lane is900m long,30m wide, with a measured source minimum depth7.23118m
against a6m requirement. Those source measurements do not prove a fullworld
Chaos takeoff, obstacle clearance or a safe return; the earlier flat-water
flight fixture does not supply that proof.

The frozen navigation bundle contains no foliage/scatter. Old tree positions
belong to a different landform and must not be preserved as visible floating or
submerged trees. Source relocation/rescatter must sample the new terrain while
preserving actual tree/prototype scale and the current bark/leaf material work.
Use separate new HISM batches and source-bound placements; do not scale trees to
fill the expanded island. Coast props/camp also need placement review. The
13 dock meshes are still coarse functional geometry, and129 lower-LOD overlap
pairs remain visually unaccepted. The first geometry-only scene is a navigation
integration checkpoint, not the requested finished environment.

Regenerate the source plan with a new output path:

```powershell
python scripts/game/navigation_scene_profile.py --bundle artifacts/navigation/island-nav-900x30-runtime-v1 --profile scripts/game/navigation_profiles/island_nav_runtime_v1.json --boarding-profile artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json --output <new-source-plan.json>
```

The helper validates source pins, the exact actor partition, shared hinge,
unchanged physical scales and upward STOW direction. It never imports Unreal or
updates G. Actual native authoring remains with the main owner through MCP.
