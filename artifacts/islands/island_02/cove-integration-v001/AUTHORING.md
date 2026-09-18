# CoveIntegration01 — wooded rim and beach/lagoon balance

NI-AAA / AAA-07 working revision, 2026-09-19, from verified commit8346c419.
This is progress, not full visual, playable, performance or user acceptance.

## Saved scene

- Source: `DriftwoodCove_CoveIntegration.blend`, SHA `b750560d41cbcd5cb5bcc47c9210744603e073801ac02af389102cd914566b7d`, 6,448 objects.
- Parent: ArrivalCamp source SHA `535900c6c29a5cce029244041680804ebbb1628fa9afd9376eb7b7dd699a2ae7`.
- Runtime: `/Game/SeaplaneVR/Islands/Island02/CoveIntegration_V1Trial/L_Island02CoveIntegration01`, 584 actors.
- Map SHA `effd2d23784668e01e3710d4b8a536e4542e381d2edb61e5551799324204a6b6`.
- Only two new packages: the map and MI_CoveBeach01. No new tree meshes, textures, C++ or Blueprints.
- Actual review: `docs/audits/new-island/2026-09-19-cove-integration/README.md`.

## Canopy authoring

`source.py` uses official Blender MCP. `inspect()` opens the pinned parent and surveys the
actual Continuous69 terrain. `author()` adds340 linked instances of the18 approved mature
tree variants, using deterministic seed190927. Existing6,108 mesh geometries/poses remain
exact. Existing822 plants remain; mature trees now573, small plants589, total1,162.

Placement favors gaps in existing crown coverage. Heights vary6.6–10.3m; nonuniform XY
scale and yaw vary. Trunks avoid each other and existing plants. Terrain must be above18m,
normal Z>.91 and soil or nearly flat rock. An18m half-width strip over the arch approach
is reserved. All245,105 base-vertex samples are supported, with35mm minimum burial; steep
or overly uneven sites are rejected. No new root deformation or modifiers are introduced.
The approximate sampled crown-disc planning proxy rises69.1%→88.9%; this is not a measured
image coverage or an acceptance gate. See placements.json for all poses and rejections.

The source was saved and reopened. The initial1e-5m pose test failed because float32
spacing at coordinates above256m exceeds it. `verify_saved()` checked every position,
scale and rotation against the exact float32 conversion of authored values; maximum
position rounding was0.0000145068m. No object was changed to pass. The original6108-object
fingerprint remains exact. Source authoring now uses the correct exact-storage check.

## Native integration

Use serial official Unreal MCP, list_toolsets/describe_toolset first. Router prefix:
`ART_ROCK_PATCH_COVE_INTEGRATION1_`; implementation: native-pilot.py. Reproduction sequence
is OPEN, INSPECT, ADD_TREES, ADD_FILL, ADD_BEACH, review views, SAVE. Inputs and executed
helpers are archived in raw-evidence.zip. Never overwrite the retained revision blindly.

ADD_TREES appends to18 existing HISM components, with zero/zero custom root parameters.
Every original transform/custom parameter, component LOD scale, velocity setting and mesh
is preserved. Native pose readback passes the existing0.2mm position policy. All original
actors/components remain exact except the two declared beach material bindings.

lighting-config.json records one local movable diffuse fill, radius100m, intensity3,
falloff2, warm colour, no shadow/specular/volumetric/indirect contribution. It approximates
warm reflected light, not a calibrated GI solution. Existing sun/sky/caustic settings,
accepted cliff geometry AND material, water shader/physics, camp/jetty and home remain exact.
Trial intensity8 flattened the shaded wall and was rejected;1.2 with falloff8 was too weak.

MI_CoveBeach01 duplicates the current beach instance and changes four CoastWet parameters
from shore-config.json. Only beach slots1/3 are assigned; all masters/textures remain.
Its visible effect is subtle. Initial setter return checking failed: UE5.8's
MaterialEditingLibrary.cpp:1485–1493 sets the value but returns false unconditionally.
Recovery inspected native readback and completed the destination-only instance. Native
readback, explicit save and reopen verify the values. Original packages are unchanged.

## Review and remaining delivery

Matched aerial/arrival/beach stills, canopy/arch/overhead views and45 native moving-camera
frames were reviewed. Lossless WebP decoded pixels and captured timings verified; sampled
frames20/40 inspected. About3fps is insufficient to establish absence of temporal shimmer.
This is editor art review, not player motion, physics, gameplay, headset or final AAA proof.

Saved-map aerial A/B:1,026/831 measured frames; median GPU11.2075→13.8322ms (+2.6247),
draws720→724; Basepass4.1687→5.3954ms and ShadowDepths1.7879→2.4392ms. No velocity draws.
This exceeds the11.11ms/90Hz budget already in desktop testing; final performance remains
open. Keep this measured cost visible when optimizing the delivered scene.

Parent/canonical restored; Blender23692 and Unreal8536 closed; no pending callback or
GPU owner.261 protected files, including seven unrelated tracked edits, remain exact.
The final close RPC disconnected while the editor exited; receipt/log/empty process and
listener inventory establish successful shutdown. Engine CustomDepthWorldUnits debug-view
shader compilation warnings were logged during captures; they concern an Engine buffer
visualization shader, not these new assets. Lit views are the evidence used here.

Next: AAA-08 current playable delivery. Preserve this versioned map; promote its exact scene
to the production Journey map through MCP with rollback, package and launch it, then verify
actual arrival/arch/jetty movement and profile the current renderer. Public launchers still
use lagoon-ripples1-1. No further cliff or isolated camp/tree-variant pass before delivery.
