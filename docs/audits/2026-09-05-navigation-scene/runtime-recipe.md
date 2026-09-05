# Fixed navigation scene recipe

`scripts/game/make_navigation_scene.py` prepares only
`/Game/SeaplaneVR/Maps/L_IslandJourney_V1`. It uses the actual archived clean
`L_Island` observation from editor PID31792, not the historical proposed actor
counts alone. Source preparation and the 15 host controls do not establish an
Unreal authoring or playable pass.

The source observation contains300 editable actors and7 supplemental world
actors. Replacement selects its exact136 generated terrain/dock/collider/foliage
paths plus the separately authorized `StaticMeshActor_2345` / `Hero_Seaplane`.
The existing `PlayerStart_0` moves to the source beach; it is not replaced.
The result is266 editable actors plus7 supplemental actors:300−137+101 static
mesh actors+one gangway+one Journey aircraft. The107 navigation mesh components
remain36 render,36 query and35 vehicle safety, with six on the native gangway.

The fixed source map SHA is
`7ad26db25263392381d7155b7e6d8d90f6ba68ef08ad397d18ad37dfb8ad343f`.
The source archive manifest SHA is
`32e95cfb763dd0d14035edf4a7e4a991b89dcebead65cac13caf6a14f67443f4`;
the actual actor/component observation SHA is
`c58dd0212593b2bc8ef1a8ea615df48bf02835790ec821ec53319aa895428a86`.
The helper binds all archive payloads and current referenced project packages.
The historical full107 import/fresh-process proof remains valid only while its
889 source files,107 packages, profile and native geometry helper source remain
unchanged. Today's execution DLL/source hashes are recorded separately.

## MCP registration and bounded operations

The entry point is `main(stage, run_id, previous_run_id, fixture_run_id)`, using
the usual fixed recipe execution under `__seaplane_mcp_builder__`. Only
`COPY`, `ASSEMBLE` and `AUDIT` are accepted. Run IDs use the existing safe80
character form; they cannot supply a path or choose another map/asset/profile.
`previous_run_id` is empty only for COPY. `fixture_run_id` identifies a completed
saved fixture **AUDIT**, after the durable Hull binding and persistent render
profile repair; a failed creation or REPAIR_RENDER operation cannot replace it.
The fixed accepted run is `p1j-repaired-fixture-fresh-audit-1`, builder SHA
`86e5332c0ac8489c6202f555646f30bfc8a46996721e107bc061de8b1cbb1ff8`.
It binds repaired fixture map SHA
`b5837cf3d802f423183484ee77339d58ca4cb58b9c1bec2fcda64c6dd0cf868d`.
The actual receipt-selection file is `gates/journey-fixture-bindings-v2.json`,
SHA `395d20b2e48a527d9e7d42b8389c9512481d7b85b72eca32fd7e0f99fc45fe6e`.
The recipe explicitly sets that fixed module input, ignoring the fixture
module's historical artifacts/ default. This editor AUDIT does not prove the
client's actual supported capsule spawn; that remains a runtime check.

The equivalent environment variables for the fixed wrapper are:

- `SEAPLANE_NAV_WORLD_STAGE`
- `SEAPLANE_NAV_WORLD_RUN_ID`
- `SEAPLANE_NAV_WORLD_PREVIOUS_RUN_ID`
- `SEAPLANE_NAV_WORLD_FIXTURE_RUN_ID`
- `SEAPLANE_NAV_WORLD_EVIDENCE`, exactly `gates/mcp/<run_id>/builder.json`

Root should register a fixed operation with these string arguments, bind this
recipe and `navigation_scene_contract.py`, `navigation_scene_profile.py`,
`navigation_import_profile.py`, `audit_navigation_scene.py`, the existing
fixture recipe/identity helpers and current execution module. Runtime preflight
expands the complete source/package binding set. No new native UFUNCTION or
engine build is needed for this recipe. Engine world changes are intentional in
COPY; a generic wrapper must not demand an unchanged active world for that stage.
All calls remain serial through Unreal MCP.

1. **COPY:** root loads the clean current `L_Island`. The destination must be
   absent both on disk and in the asset registry. Before mutation, every archived
   actor/component observation is read and compared. Postprocess settings,
   actual `enable_volumetric_fog` and world defaults receive additional current
   readbacks. `LevelEditorSubsystem.new_level_from_template` loads the source
   as an untitled template, saves only the destination, then reloads and verifies
   the entire copy. Installed UE source `LevelEditorSubsystem.cpp:468` confirms
   the load-as-template / destination SaveMap behavior. Result status:
   `SAVED_EXACT_COPY_VERIFIED`.
2. **ASSEMBLE:** the saved clean clone must match the successful COPY receipt's
   current map hash, authored identity and complete observed state. Root should
   retain the initial clone/checkpoint before this step. Retire exactly the137
   reviewed actor paths; add101 fixed static actors, one six-component gangway
   and one aircraft. Save only the candidate, reload, and verify. Result status:
   `SAVED_NAVIGATION_COMPOSITION_VERIFIED_RUNTIME_PENDING`.
3. **AUDIT:** after a normal editor restart, root loads the saved candidate.
   Require a successful ASSEMBLE/AUDIT predecessor, exactly its saved map hash
   and authored identity, and a different native PID. Read, reload and compare;
   do not save. The status is the same composition status with
   `fresh_process_from_predecessor=true`. `ok=true`, `result=PASS` and
   `acceptance_eligible=false` distinguish this editor proof from gameplay.

Every stage requires a fresh output path and records current input hashes. A
failed mutation is parked; neither a rerun nor a later stage deletes/rebuilds a
partial candidate. The predecessor guard does not accept a differently saved
map. The recipe never calls legacy `build_island_level` cleanup/build, does not
delete assets, and cannot modify the default launch map.

## Authored scene details

World-baked geometry is placed at actor identity in centimetres. The six
hinge-local components attach at identity to native `MovingRoot`, with
`HingeRoot` at `(8065.0001526,-15219.9996948,120.0000048)`cm. The class is
`SeaplaneGangway`; component names/tags match the compiled native contract.
Initial BOARD is identity. The runtime's pinned STOW matrix, occupancy sweeps and
completed collision-body poses authorize release; no reviewed editor flag does.

Render components use the persistent `NoCollision` profile and explicit
nonwelded/nonsimulating BodyInstance settings. This avoids the actual saved
fixture defect where setting only collision-enabled left a `Custom` profile
that reloaded as QueryAndPhysics. The dormant response fields in engine
NoCollision may contain Block; collision is disabled and the profile is kept
intact. COLQ uses `IslandTraversalQuery`; COLV uses `IslandAircraftSafety`.
All six relevant custom/default channels are read explicitly. Installed
`CollisionProfile.cpp` derives Python ScriptName from configured channel names,
so those custom enum entries are `ECC_VR_HAND` and `ECC_AIRCRAFT_BODY`.
Enum/API prerequisites are checked before a map or actor is changed.

All material changes are component overrides by exact source slot name.
Limestone and sand retain the current `MI_Rock_Island` / `MI_Sand_Island`.
Dock wood explicitly uses the measured existing
`/Game/Generated/Island/Materials/M_Island_Timber.M_Island_Timber`, package SHA
`732268b4e9d61ce0f5e5dd99b2b7993a76294774f59cc9e18e1c0085538ae89d`.
Its observed constant color(.18,.075,.025), roughness.72 and no WPO are a
placeholder visual binding. No material package is edited or declared AAA.

Aircraft assets, source anchors, actual bow socket and simple traversal collider
come from the current saved fixture's independently bound prerequisites. The
fixture map and DataAsset are reused as immutable inputs. Actor references and
properties are set before final component configuration. Canonical Hull lookup
is checked immediately and after reload; no serialized SCS instance pointer is
authored. The aircraft starts at the source berth, yaw90, moored with BOARD.
The existing PlayerStart moves to beach floor plus its88cm capsule half-height,
approximately `(7965,-19000,211.1)`cm, yaw90. Only candidate WorldSettings changes
to JourneyGameMode,100 units/metre and its stable authored identity tag.

The original source map, water, sky, lighting, retained actor/component fields,
all existing material/mesh/Blueprint packages and current fixture inputs are
checked after the operation. Retained HISM local instance transforms and custom
data are compared. Additional postprocess/fog fields are compared from COPY.
The historical audit's unavailable `volumetric_fog` getter remains explicitly
unavailable; the separate correctly named `enable_volumetric_fog` readback
covers that setting. Python does not attest `IsRegistered`; native runtime
contracts own actual collision/body readiness.

## Required product checks after composition

Run actual beach-floor/capsule and complete shore-route sweeps, boarding,
seated controls, gangway BOARD→STOW occupancy protection, mooring release,
fullworld takeoff, circuit/return and reboarding. The flat-water Chaos flight
fixture is useful plant evidence but is not this terrain's acceptance.
The source lane900m×30m/depth survey does not prove obstacle clearance at runtime.
Initial foliage replacement is deliberately separate: all41 retired old
generated batches are removed; A's fixed21-batch18,367-instance relocation and
future exact-prototype LOD work need their own reviewed integration.
Source lower-LOD overlap quality, materials/lighting, graphics, frame time,
headset comfort and actual PSVR2/Sense acceptance remain open.

Host validation:

```powershell
python scripts/game/navigation_scene_contract_selftest.py --root C:/Users/User/Desktop/seaplane-vr-game
```

All15 controls passed against the real archived bytes, including wrong/duplicate
retirement, protected water material/visibility and HISM changes, map-prefix
scope, exact PlayerStart hierarchy math, and stale/wrong-stage predecessor
rejection. Python syntax and diff checks passed. No Unreal call or asset/scene
mutation was performed while preparing this source.
